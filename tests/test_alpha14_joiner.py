"""A beépített képösszefűző és az ALPHA 13 együttműködésének helyi tesztjei."""
import json
import os
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch, Mock

from PIL import Image
import studio_joiner as j
import translator_app as studio


class JoinerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "forras"
        self.source.mkdir()
        self.chapter = self.source / "Sorozat" / "CH125"
        self.chapter.mkdir(parents=True)
        self.destination = self.root / "cel"
        self.db = self.root / "data"
        self.settings = j.DEFAULT_SETTINGS | {
            "folder": str(self.source), "destination": str(self.destination), "per_group": 2
        }
        self.stop_event = threading.Event()
        patcher = patch.object(j, "data_dir", return_value=self.db)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.events = []

    def make(self, name, size=(5, 3), color=(20, 40, 60), chapter=None):
        target = (chapter or self.chapter) / name
        with Image.new("RGB" if len(color)==3 else "RGBA", size, color) as image:
            image.save(target)
        return target

    def plan(self, **kw):
        return j.plan_jobs(self.settings | kw, self.stop_event)

    def run_plan(self, plan, skip=True, emit=None):
        return j.run_plan(plan, skip, self.stop_event,
                          emit or (lambda kind, data: self.events.append((kind, data))))

    def test_all_grouping_modes(self):
        for i in range(1, 12):
            self.make(f"{i}.png")
        specs = [
            ("max", {"max_outputs": 3}, [4,4,3]),
            ("fixed", {"per_group": 5}, [5,5,1]),
            ("ashura", {}, [2,2,2,2,2,1]),
            ("four", {}, [4,4,3]),
        ]
        for mode, settings, expected in specs:
            with self.subTest(mode=mode):
                plan = self.plan(mode=mode, **settings)
                result = self.run_plan(plan)
                self.assertEqual(list(map(len, plan.jobs[0].groups)), expected)
                self.assertEqual(result.outputs, len(expected))
                self.assertEqual(result.errors, [])
                self.assertEqual(sorted(p.name for p in plan.jobs[0].output.iterdir()),
                                 [f"{i:03d}.png" for i in range(1,len(expected)+1)])
                self.assertEqual([p.name for g in plan.jobs[0].groups for p in g],
                                 [f"{i}.png" for i in range(1,12)])

    def test_natural_order_mixed_dimensions_and_alpha(self):
        originals = [self.make("10.png", (6,2), (0,0,255)),
                     self.make("2.png", (3,2), (255,0,0)),
                     self.make("1.png", (6,3), (0,255,0,0))]
        before = {p: p.read_bytes() for p in originals}
        plan = self.plan(per_group=20)
        result = self.run_plan(plan)
        self.assertEqual(result.good, ["Sorozat" + os.sep + "CH125"])
        with Image.open(plan.jobs[0].output / "001.png") as im:
            self.assertEqual(im.size, (6,9)) # 3 + 4 + 2
            self.assertEqual(im.getpixel((1,1)), (255,255,255))
            self.assertEqual(im.getpixel((1,4)), (255,0,0))
            self.assertEqual(im.getpixel((1,8)), (0,0,255))
        self.assertEqual(before, {p: p.read_bytes() for p in originals})

    def test_auto_output_hierarchy_and_skip(self):
        self.make("1.png")
        another = self.source/"Másik"/"CH2"
        another.mkdir(parents=True)
        self.make("02.png", chapter=another)
        plan = self.plan(destination="")
        self.assertEqual(plan.output, self.source/j.OUTPUT_FOLDER)
        self.assertEqual(len(plan.jobs),2)
        result = self.run_plan(plan)
        self.assertEqual(len(result.good),2)
        again = self.plan(destination="")
        self.assertEqual(len(again.jobs),2) # own output excluded
        result = self.run_plan(again)
        self.assertEqual(len(result.skipped),2)
        self.assertEqual(result.good, [])
        self.assertTrue((plan.output/"Másik"/"CH2"/"001.png").exists())

    def test_direct_chapter_and_subfolder_toggle(self):
        self.make("1.png")
        with self.assertRaises(ValueError):
            self.plan(process_subfolders=False)
        plan = self.plan(folder=str(self.chapter), process_subfolders=False)
        self.assertEqual(plan.jobs[0].output, self.destination/"CH125")
        self.assertEqual(self.run_plan(plan).outputs,1)

    def test_different_custom_nested_output_not_rescanned(self):
        self.make("1.png")
        target = self.source/"kész képek"
        self.run_plan(self.plan(destination=str(target)))
        self.assertEqual(len(self.plan(destination=str(target)).jobs),1)

    def test_skip_rebuild_after_source_edit_and_bad_output(self):
        image = self.make("1.png")
        plan = self.plan()
        self.run_plan(plan)
        out = plan.jobs[0].output/"001.png"
        old = out.read_bytes()
        self.make("1.png", color=(7,8,9))
        self.assertEqual(len(self.run_plan(plan).good),1)
        self.assertNotEqual(out.read_bytes(),old)
        out.write_bytes(b"corrupt")
        self.assertEqual(len(self.run_plan(plan).good),1)
        with Image.open(out) as im:
            self.assertEqual(im.getpixel((0,0)),(7,8,9))

    def test_skip_disabled_rebuilds(self):
        self.make("1.png")
        plan=self.plan()
        self.run_plan(plan)
        with patch.object(j,"merge_vertical",wraps=j.merge_vertical) as merge:
            result=self.run_plan(plan,skip=False)
            self.assertEqual(merge.call_count,1)
            self.assertEqual(len(result.good),1)

    def test_legacy_marker_migrates(self):
        self.make("1.png")
        plan = self.plan()
        self.run_plan(plan)
        out=plan.jobs[0].output
        data=j.load_state(out)
        with closing(sqlite3.connect(self.db/"state.sqlite3")) as db, db:
            db.execute("DELETE FROM chapters")
        marker=out/".padli_complete.json"
        marker.write_text(json.dumps(data),encoding="utf-8")
        result=self.run_plan(plan)
        self.assertEqual(len(result.skipped),1)
        self.assertFalse(marker.exists())
        self.assertEqual(j.load_state(out),data)

    def test_old_standalone_settings_only_read(self):
        self.db.mkdir()
        file=self.db/"settings.json"
        file.write_text(json.dumps({"folder":"abc","destination":"def","mode":"max","max_outputs":12,
                                    "per_group":4,"process_subfolders":False,"skip_existing":False,"geometry":"900x800"}))
        before=file.read_bytes()
        result=j.legacy_settings()
        self.assertEqual(result["mode"],"max")
        self.assertEqual(result["max_outputs"],12)
        self.assertEqual(result["per_group"],4)
        self.assertFalse(result["skip_existing"])
        self.assertNotIn("geometry",result)
        self.assertEqual(file.read_bytes(),before)
        self.assertEqual(j.normalize_settings({"per_group":999,"max_outputs":0,"skip_existing":"no"})["per_group"],20)
        self.assertEqual(j.normalize_settings({"per_group":999,"max_outputs":0,"skip_existing":"no"})["max_outputs"],1)

    def test_stop_before_commit_preserves_previous(self):
        self.make("1.png"); self.make("2.png")
        plan=self.plan(per_group=2)
        self.run_plan(plan)
        out=plan.jobs[0].output/"001.png"
        old=out.read_bytes()
        changed=self.plan(per_group=1)
        def emit(kind,data):
            if kind=="progress":
                self.stop_event.set()
        result=self.run_plan(changed,emit=emit)
        self.assertTrue(result.stopped)
        self.assertEqual(result.good,[])
        self.assertEqual(out.read_bytes(),old)
        self.assertFalse((out.parent/"002.png").exists())
        self.assertEqual(list(out.parent.parent.glob(".padli-*")),[])

    def test_failed_merge_leaves_old_images(self):
        self.make("1.png")
        plan=self.plan()
        self.run_plan(plan)
        out=plan.jobs[0].output/"001.png"
        old=out.read_bytes()
        (self.chapter/"2.png").write_bytes(b"not an image")
        result=self.run_plan(self.plan())
        self.assertEqual(len(result.errors),1)
        self.assertEqual(out.read_bytes(),old)

    def test_database_write_failure_rolls_back(self):
        self.make("1.png")
        plan=self.plan()
        self.run_plan(plan)
        out=plan.jobs[0].output/"001.png"
        old=out.read_bytes()
        self.make("1.png",color=(255,255,0))
        with patch.object(j,"save_state",side_effect=OSError("database unavailable")):
            result=self.run_plan(self.plan())
        self.assertEqual(len(result.errors),1)
        self.assertEqual(out.read_bytes(),old)

    def test_foreign_output_protected_and_unexpected_file_protected(self):
        self.make("1.png")
        plan=self.plan()
        target=plan.jobs[0].output
        target.mkdir(parents=True)
        foreign=target/"other.png"; foreign.write_bytes(b"unknown data")
        result=self.run_plan(plan)
        self.assertEqual(len(result.errors),1)
        self.assertEqual(foreign.read_bytes(),b"unknown data")
        foreign.unlink()
        self.run_plan(plan)
        foreign.write_bytes(b"other")
        result=self.run_plan(plan)
        self.assertEqual(len(result.errors),1)
        self.assertEqual(foreign.read_bytes(),b"other")

    def test_source_destination_collision(self):
        self.make("1.png")
        for path in (self.source, self.source.parent):
            with self.assertRaises(ValueError):
                self.plan(destination=str(path))

    def test_nested_image_folders_collision(self):
        self.make("1.png")
        nested=self.chapter/"inner"
        nested.mkdir()
        self.make("1.png",chapter=nested)
        with self.assertRaises(ValueError):
            self.plan()

    def test_no_symlink_traversal(self):
        if os.name=="nt":
            self.skipTest("Junction-védelem külön Windows alatt ellenőrizhető.")
        self.make("1.png")
        foreign=self.root/"outside"
        foreign.mkdir()
        (self.chapter/"linked").symlink_to(foreign,target_is_directory=True)
        self.make("hidden.png",chapter=foreign)
        self.assertEqual(self.plan().input_count,1)
        self.destination.mkdir()
        (self.destination/"Sorozat").symlink_to(foreign,target_is_directory=True)
        with self.assertRaises(ValueError):
            self.plan()

    def test_stop_scan(self):
        self.make("1.png")
        self.stop_event.set()
        with self.assertRaises(j.ProcessingStopped):
            self.plan()

    def test_studio_guard(self):
        obj=studio.PadlizsanStudio.__new__(studio.PadlizsanStudio)
        obj.joiner=Mock(busy=True)
        obj.root=Mock()
        obj.queue=[]
        with patch.object(studio.messagebox,"showwarning") as warn:
            obj._start()
            obj._retry_failed_images()
            obj._rename_chapters()
            obj._renumber_images()
            self.assertEqual(warn.call_count,4)
        with patch.object(studio.messagebox,"showinfo"):
            obj._close_studio()
        obj.joiner.stop.assert_called_once()
        obj.root.destroy.assert_not_called()


if __name__=="__main__":
    unittest.main()
