"""GitHub Desktop Description -> Release body -> Studio update panel."""
import queue
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from studio_version import RELEASE_NOTE, VERSION
from studio_update import _release_from_json, ASSET_NAME
from studio_update_panel import UpdatePanel

SCRIPT = Path(__file__).resolve().parents[1] / "studio_release_pack.py"
DESCRIPTION = (
    "Újdonságok:\n"
    "- A fejezetfelismerés és a képösszefűzés javítása.\n"
    "- Ő és ű, ékezetes szöveg.\n"
    "\n"
    'Példa: $(Write-Output "teszt") és `git status` szó szerint.'
)


class ReleaseNotesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Studio test")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "tag.gpgsign", "false")
        self.git("config", "i18n.commitEncoding", "UTF-8")

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.root, check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )

    def commit(self, description=None):
        message = "Padlizsán Studio ALPHA 17 – Summary\n"
        if description is not None:
            message += "\n" + description + "\n"
        # Write UTF-8 bytes directly to avoid terminal and shell encoding.
        path = self.root / "commit-message.txt"
        path.write_bytes(message.encode("utf-8"))
        self.git("commit", "-q", "--allow-empty", "--cleanup=verbatim", "-F", str(path))

    def notes(self):
        path = self.root / "notes.md"
        subprocess.run(
            [sys.executable, str(SCRIPT), "notes-file", str(path)],
            cwd=self.root, check=True, stdout=subprocess.PIPE,
        )
        return path.read_text(encoding="utf-8")

    def test_description_and_hungarian_multiline_content(self):
        self.commit(DESCRIPTION)
        self.assertEqual(self.notes(), RELEASE_NOTE + "\n\n" + DESCRIPTION + "\n")

    def test_summary_only_fallback(self):
        self.commit()
        self.assertEqual(self.notes(), RELEASE_NOTE + "\n")

    def test_blank_description_fallback(self):
        self.commit("  \n\t  ")
        self.assertEqual(self.notes(), RELEASE_NOTE + "\n")

    def test_identical_note_not_duplicated(self):
        self.commit(RELEASE_NOTE)
        self.assertEqual(self.notes(), RELEASE_NOTE + "\n")

    def test_tagged_commit_not_latest_main_or_tag_annotation(self):
        self.commit(DESCRIPTION)
        tag = "v" + VERSION
        self.git("tag", "-a", tag, "-m", "Annotation, not the Description")
        self.commit("Unrelated later commit")
        self.git("checkout", "-q", "--detach", tag)
        self.assertEqual(self.notes(), RELEASE_NOTE + "\n\n" + DESCRIPTION + "\n")

    def test_release_body_reaches_update_panel(self):
        self.commit(DESCRIPTION)
        notes = self.notes()
        repo = "padlizsanfansub-design/Padlizsan_Studio"
        tag = "v" + VERSION
        title = "Padlizsán Studio " + tag
        release = _release_from_json(repo, {
            "tag_name": tag, "name": title, "body": notes,
            "assets": [{
                "name": ASSET_NAME, "state": "uploaded", "size": 20_000_000,
                "digest": "sha256:" + "a" * 64,
                "browser_download_url": f"https://github.com/{repo}/releases/download/{tag}/{ASSET_NAME}",
            }],
        })
        self.assertIsNotNone(release)
        self.assertEqual(release.notes, notes)
        panel = UpdatePanel.__new__(UpdatePanel)
        panel.root = Mock()
        panel.events = queue.Queue()
        panel.available = Mock()
        panel.status = Mock()
        panel.detail = Mock()
        panel.notes = Mock()
        panel._buttons = Mock()
        panel.auto_notice = False
        panel.events.put(("checked", release))
        panel.poll()
        panel.notes.insert.assert_called_once_with("1.0", title + "\n\n" + notes)


if __name__ == "__main__":
    unittest.main()
