"""Kreditmentes regressziós tesztek: nincs hálózati kérés és nincs valódi fordítás."""
import tempfile
import threading
import time
import unittest
from collections import Counter
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import translator_app as app


class RetryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.source = base / "input"
        self.source.mkdir()
        self.dest = base / "output"
        self.images = [self.source / f"{n}.png" for n in range(4)]
        for img in self.images:
            img.touch()
        self.item = app.QueueItem(self.source, self.dest, "Teszt")
        self.studio = app.PadlizsanStudio.__new__(app.PadlizsanStudio)
        s = self.studio
        s.stop_flag = False
        s._auto_retry_requested = False
        s.failed_images = []
        s._total_done = s._total_failed = s._total_skipped = s._retry_pending_count = 0
        s._log = Mock()
        s._set_progress = Mock()
        s._resolve_workers = Mock(return_value=1)
        s.resume_enabled = SimpleNamespace(get=lambda: True)
        s._wait_auto_retry = Mock(side_effect=lambda delay: s._auto_retry_requested and not s.stop_flag)
        s._history_credit_lock = threading.Lock()
        s._stats_lock = threading.Lock()
        s._session_gpt_usage = s._empty_gpt_usage()
        s._begin_history_credit()
        self.calls = Counter()

    def process(self, failures, change=None):
        s = self.studio
        def fake(img, base_in, base_out):
            self.calls[img] += 1
            s._count_history_request()
            if change:
                change(img, self.calls[img])
            seq = failures.get(img, [])
            n = self.calls[img] - 1
            if n < len(seq) and seq[n] is not None:
                raise seq[n]
            s._count_history_result({"metadata":{"credits_used":"1.5"}})
        s._process_image = fake

    def test_default_off_keeps_only_failed(self):
        self.process({self.images[1]: [RuntimeError("hiba")]})
        r = self.studio._run_project(self.item, self.images)
        self.assertEqual(r, {"ok":3,"fail":1,"skip":0})
        self.assertEqual(len(self.studio.failed_images), 1)
        self.assertEqual(self.calls[self.images[1]], 1)
        self.studio._wait_auto_retry.assert_not_called()

    def test_auto_recovers_over_multiple_rounds_without_double_count(self):
        s = self.studio
        s._auto_retry_requested = True
        self.dest.mkdir()
        (self.dest / self.images[3].name).touch()
        self.process({self.images[1]: [RuntimeError("hiba")],
                      self.images[2]: [RuntimeError("hiba"), RuntimeError("még hiba")]})
        r = s._run_project(self.item, self.images)
        self.assertEqual(r, {"ok":3,"fail":0,"skip":1})
        self.assertEqual([self.calls[i] for i in self.images], [1,2,3,0])
        self.assertEqual(s.failed_images, [])
        self.assertEqual((s._total_done,s._total_failed,s._total_skipped), (4,0,1))
        self.assertEqual([c.args[0] for c in s._wait_auto_retry.call_args_list], [5,10])
        self.assertEqual(s._retry_pending_count,0)
        usage = s._end_history_credit()
        self.assertEqual(usage["credits_requests"], 6)
        self.assertEqual(usage["credits_used"], "4.5")
        self.assertEqual(usage["credits_unknown_requests"], 3)

    def test_turn_off_during_retry_keeps_remaining(self):
        s = self.studio
        s._auto_retry_requested = True
        def change(img, attempt):
            if img == self.images[0] and attempt == 2:
                s._auto_retry_requested = False
        self.process({self.images[0]: [RuntimeError("hiba")],
                      self.images[1]: [RuntimeError("hiba")]}, change)
        r = s._run_project(self.item, self.images)
        self.assertEqual(r, {"ok":3,"fail":1,"skip":0})
        self.assertEqual([entry[0] for entry in s.failed_images], [self.images[1]])
        self.assertEqual(self.calls[self.images[1]], 1)
        self.assertFalse(s.stop_flag)

    def test_stop_during_cooldown(self):
        s = self.studio
        s._auto_retry_requested = True
        def stop(delay):
            s.stop_flag = True
            return False
        s._wait_auto_retry.side_effect = stop
        self.process({self.images[0]: [RuntimeError("hiba")]})
        r = s._run_project(self.item, self.images)
        self.assertEqual(r, {"ok":3,"fail":1,"skip":0})
        self.assertEqual(self.calls[self.images[0]], 1)
        self.assertEqual(len(s.failed_images), 1)
        self.assertEqual(s._retry_pending_count, 0)

    def test_retry_progress_does_not_show_100_while_pending(self):
        s=self.studio
        s._total_count=s._total_done=4
        s._total_failed=s._retry_pending_count=2
        s._total_started=time.monotonic()
        s.total_progress=Mock()
        s.total_progress_label=Mock()
        s.total_time_label=Mock()
        s._total_render()
        s.total_progress.configure.assert_called_once_with(value=50)
        self.assertIn("Hátralévő képek: 2",s.total_time_label.configure.call_args.kwargs["text"])

    def test_credit_error_during_retry(self):
        s = self.studio
        s._auto_retry_requested = True
        self.process({self.images[0]: [RuntimeError("hiba"), app.TokenError("kredit")],
                      self.images[1]: [RuntimeError("hiba")]})
        r = s._run_project(self.item, self.images)
        self.assertEqual(r, {"ok":2,"fail":2,"skip":0})
        self.assertTrue(s.stop_flag)
        self.assertEqual(self.calls[self.images[1]], 1)
        self.assertEqual(len(s.failed_images), 2)

    def test_credit_error_on_initial_pass(self):
        s = self.studio
        s._auto_retry_requested = True
        self.process({self.images[0]: [app.TokenError("kredit")]})
        r = s._run_project(self.item, self.images[:1])
        self.assertEqual(r, {"ok":0,"fail":1,"skip":0})
        self.assertTrue(s.stop_flag)
        self.assertEqual(len(s.failed_images), 1)
        s._wait_auto_retry.assert_not_called()

    def test_retry_cooldown_is_interruptible(self):
        s = self.studio
        s._auto_retry_requested = True
        s._wait_auto_retry = app.PadlizsanStudio._wait_auto_retry.__get__(s)
        timer = threading.Timer(0.03, lambda: setattr(s, "_auto_retry_requested", False))
        timer.start()
        self.addCleanup(timer.join)
        started = time.monotonic()
        self.assertFalse(s._wait_auto_retry(5))
        self.assertLess(time.monotonic()-started, 1)

    def run_manual(self, auto, fail_sequences, change=None):
        s = self.studio
        s._auto_retry_requested = auto
        s.failed_images = [(i,self.source,self.dest) for i in self.images[:2]]
        s._is_translation_running = Mock(return_value=False)
        s._finish = Mock()
        s._refresh_credit_after_project = Mock()
        s.credit_value = None
        s.start_btn = Mock()
        s.stop_btn = Mock()
        s._append_history = Mock()
        s.root = Mock()
        self.process(fail_sequences, change)
        class ImmediateThread:
            def __init__(self, target, daemon):
                self.target=target
            def start(self):
                self.target()
        with patch.object(app.messagebox, "askyesno", return_value=True), patch.object(app.threading,"Thread",ImmediateThread):
            s._retry_failed_images()
        s._finish.assert_called_once()
        return s._append_history.call_args.args[0]

    def test_manual_off_single_round(self):
        r=self.run_manual(False,{self.images[0]: [RuntimeError("hiba")]})
        self.assertEqual((r["ok"],r["fail"]), (1,1))
        self.assertEqual(self.calls[self.images[0]],1)
        self.assertEqual(len(self.studio.failed_images),1)

    def test_manual_on_repeats_remaining(self):
        r=self.run_manual(True,{self.images[0]: [RuntimeError("hiba"),RuntimeError("hiba")]})
        self.assertEqual((r["ok"],r["fail"]), (2,0))
        self.assertEqual(self.calls[self.images[0]],3)
        self.assertEqual(self.calls[self.images[1]],1)
        self.assertEqual(self.studio.failed_images,[])

    def test_manual_stop_does_not_discard_unattempted(self):
        def stop(img, attempt):
            self.studio.stop_flag=True
        r=self.run_manual(False,{},stop)
        self.assertEqual((r["ok"],r["fail"]), (1,0))
        self.assertEqual([entry[0] for entry in self.studio.failed_images], [self.images[1]])


class CostTests(unittest.TestCase):
    def setUp(self):
        self.s = app.PadlizsanStudio.__new__(app.PadlizsanStudio)
        self.s._torii_unit_huf = Mock(return_value=Decimal("2"))
    def test_missing_values(self):
        s=self.s
        g=s._empty_gpt_usage()
        s._add_gpt_usage(g,None,None)
        self.assertEqual(s._gpt_display(g),"0 / 0 Ft")
        self.assertEqual(s._torii_display(None),"0 / 0 Ft")
        self.assertEqual(s._stat_amount(Decimal(0),0,1),"0")
        self.assertEqual(g["cost_missing"],1)

    def test_partial_amounts_preserved(self):
        s=self.s
        g=s._empty_gpt_usage()
        s._add_gpt_usage(g,Decimal(50),(Decimal("2"),Decimal("3")))
        s._add_gpt_usage(g,None,None)
        self.assertEqual(s._gpt_display(g),"50 / ≈2,00–3,00 Ft")
        self.assertEqual(s._torii_display(Decimal("1.5"),partial=True),"1.5 / ≈3,00 Ft")
        self.assertEqual(s._stat_amount(Decimal(50),1,2),"50")
        self.assertEqual(g["incomplete"],1)
    def test_unknown_exchange_or_package_does_not_hide_known_credits(self):
        self.s._torii_unit_huf.return_value=None
        self.assertEqual(self.s._torii_display("12.5"),"12.5 / 0 Ft")
    def test_official_chapter_regression(self):
        s=self.s
        s.chapter_number_format=SimpleNamespace(get=lambda:"1")
        s.chapter_prefix=SimpleNamespace(get=lambda:"CH")
        s.chapter_space_after_prefix=SimpleNamespace(get=lambda:False)
        self.assertTrue(s._looks_like_chapter("Ch. 125 (Official)"))
        self.assertEqual(s._format_chapter_name("Ch. 125 (Official)"),"CH125")


if __name__ == "__main__":
    unittest.main()
