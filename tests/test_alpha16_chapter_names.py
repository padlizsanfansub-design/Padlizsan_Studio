"""A fejezetjelölés elsőbbsége és a sorozatkezelő valódi mappatranzakciói."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
import translator_app as studio


def value(v):
    return SimpleNamespace(get=lambda: v)


def instance(root=None, scope="batch", prefix="CH", fmt="1", space=False):
    app = studio.PadlizsanStudio.__new__(studio.PadlizsanStudio)
    app.series_folder = value(str(root) if root is not None else "")
    app.series_scope = value(scope)
    app.chapter_prefix = value(prefix)
    app.chapter_number_format = value(fmt)
    app.chapter_space_after_prefix = value(space)
    return app


class ChapterNamesTest(unittest.TestCase):
    def test_eight_requested_variants(self):
        app = instance()
        for suffix in ("Chapter 164", "Chapter164", "Ch 164", "Ch164",
                       "CH164", "CH 164", "Ch. 164", "Ch.164"):
            for name in (suffix, "Seniors of Class 005 Raw " + suffix):
                with self.subTest(name=name):
                    self.assertTrue(app._looks_like_chapter(name))
                    self.assertEqual(app._chapter_number(name), 164)
                    self.assertEqual(app._format_chapter_name(name), "CH164")

    def test_other_prefixes_and_leading_zeroes(self):
        app = instance()
        for name in ("86 - Chapter 164", "Volume 003 CH 0164", "Seniors_005_Chapter164",
                     "Seniors-005-CH.164", "Class 005 Raw cHaPtEr164", "Sorozat 05 Fejezet 0164"):
            with self.subTest(name=name):
                self.assertEqual(app._format_chapter_name(name), "CH164")

    def test_official_title_and_fraction_regression(self):
        app = instance()
        for name, result in (
            ("Seniors of Class 005 Raw Chapter 164 (Official)", "CH164"),
            ("Seniors of Class 005 Raw Ch.164 Official", "CH164"),
            ("Chapter 061 - The Old Man's Three Principles, Clause 3", "CH61"),
            ("Chapter 344 - Side Story 2 The Demon God's Day Off (2)", "CH344"),
            ("Chapter 164 - A Chapter 5 Reference", "CH164"),
            ("Seniors Raw Chapter 164 - A Chapter 5 Reference", "CH164"),
            ("Chapter 0164.5", "CH164.5"),
            ("Seniors 005 CH164_5 (Official)", "CH164.5"),
            ("001", "CH1"),
            ("001_5", "CH1.5"),
            ("125 (Official)", "CH125"),
            ("61 - 3 things", "CH61"),
        ):
            with self.subTest(name=name):
                self.assertTrue(app._looks_like_chapter(name))
                self.assertEqual(app._format_chapter_name(name), result)

    def test_unrelated_numbers_and_ambiguous_names_skipped(self):
        app = instance()
        for name in ("Seniors of Class 005 Raw", "Volume 2", "Cover 005", "March164",
                     "Search164", "Chapter164abc", "Chapter164.5.6",
                     "Seniors Chapter 5 Raw Chapter 164", "Chapter 5 Chapter 164"):
            with self.subTest(name=name):
                self.assertFalse(app._looks_like_chapter(name))
                self.assertIsNone(app._format_chapter_name(name))

    def test_other_format_options(self):
        s = "Seniors of Class 005 Raw Ch. 7"
        self.assertEqual(instance(prefix="Chapter",fmt="0001",space=True)._format_chapter_name(s), "Chapter 0007")
        self.assertEqual(instance(prefix="Semmi",fmt="001")._format_chapter_name(s), "007")
        self.assertEqual(instance(prefix="Fejezet",fmt="01",space=True)._format_chapter_name(s), "Fejezet 07")

    def test_real_batch_preview_rename_order_and_collisions(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            series = root / "Seniors of Class 5 Raw"
            series.mkdir()
            names = ["Seniors of Class 005 Raw Chapter 164",
                     "Seniors of Class 005 Raw Ch. 163 (Official)",
                     "Seniors of Class 005 Raw Ch165",
                     "CH165", "Cover 005"]
            for name in names:
                chapter = series / name
                chapter.mkdir()
                (chapter / "001.png").write_bytes(name.encode())
            app = instance(root)
            actions, summary, lines = app._chapter_rename_plan()
            self.assertEqual([(src.name,dst.name) for src,dst in actions],
                             [(names[1],"CH163"),(names[0],"CH164")])
            self.assertIn("Felismert fejezetek: 4", summary)
            self.assertIn("Kihagyás: 2",summary)
            self.assertTrue(any("névütközés" in line and "Ch165" in line for line in lines))
            self.assertTrue((series/names[0]).exists(), "Az előnézet nem változtat fájlt.")
            for src,dst in actions:
                app._apply_chapter_rename(src,dst)
            self.assertTrue(series.is_dir())
            self.assertEqual((series/"CH164"/"001.png").read_bytes(),names[0].encode())
            self.assertEqual((series/"CH163"/"001.png").read_bytes(),names[1].encode())
            self.assertTrue((series/names[2]).exists())
            self.assertTrue((series/"CH165").exists())
            self.assertTrue((series/"Cover 005").exists())

    def test_single_scope_identifies_chapter_and_ignores_arbitrary_title_number(self):
        with tempfile.TemporaryDirectory() as work:
            root=Path(work)
            (root/"Seniors of Class 005 Raw Chapter 164").mkdir()
            (root/"Other 007").mkdir()
            app=instance(root,scope="single")
            actions,summary,_=app._chapter_rename_plan()
            self.assertEqual([(a.name,b.name) for a,b in actions],[("Seniors of Class 005 Raw Chapter 164","CH164")])
            self.assertIn("Kihagyás: 1",summary)

    def test_single_scope_safeguard_does_not_rename_series_parent(self):
        with tempfile.TemporaryDirectory() as work:
            root=Path(work)
            series=root/"A Series Chapter 4"
            (series/"Seniors Raw Ch.164").mkdir(parents=True)
            app=instance(root,scope="single")
            actions,_,lines=app._chapter_rename_plan()
            self.assertEqual(actions,[])
            self.assertTrue(any("sorozatnak tűnik" in line for line in lines))


if __name__ == "__main__":
    unittest.main()
