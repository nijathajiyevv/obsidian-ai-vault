"""Break a copy of the sample vault in one way at a time and check that the linter sees it."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import vault_lint  # noqa: E402

IDEAS = "💡 Ideas & Links/🗂️ Notes"
BUCKETS = f"{IDEAS}/🧭 Three Buckets.md"


class VaultLintTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.vault = Path(folder.name) / "vault"
        shutil.copytree(ROOT / "vault", self.vault)
        self.rules = json.loads((ROOT / "tools/rules.json").read_text(encoding="utf-8"))

    def edit(self, name, old, new):
        path = self.vault / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def problems(self):
        return vault_lint.Vault(self.vault, self.rules).run()

    def assert_only(self, check, part):
        found = self.problems()
        self.assertTrue(found, "the linter found nothing")
        self.assertEqual({p.check for p in found}, {check}, found)
        self.assertTrue(any(part in p.message for p in found), found)

    def test_sample_vault_is_clean(self):
        self.assertEqual(self.problems(), [])

    def test_status_outside_the_list(self):
        self.edit(BUCKETS, "status: In progress", "status: in progress")
        self.assert_only("frontmatter", "is not allowed")

    def test_missing_field(self):
        self.edit(BUCKETS, "created: 2026-12-26\n", "")
        self.assert_only("frontmatter", "'created' is missing")

    def test_date_that_does_not_exist(self):
        self.edit(BUCKETS, "created: 2026-12-26", "created: 2026-02-30")
        self.assert_only("frontmatter", "not a YYYY-MM-DD date")

    def test_title_differs_from_file_name(self):
        self.edit(BUCKETS, "title: 🧭 Three Buckets", "title: 🧭 Buckets")
        self.assert_only("frontmatter", "is not the file name")

    def test_broken_link(self):
        self.edit(BUCKETS, "## Then choose one", "[[🧭 Gone#Part|label]]\n\n## Then choose one")
        self.assert_only("links", "[[🧭 Gone]]")

    def test_link_inside_code_is_ignored(self):
        self.edit(BUCKETS, "## Then choose one", "`[[🧭 Gone]]`\n\n## Then choose one")
        self.assertEqual(self.problems(), [])

    def test_new_note_missing_from_index(self):
        text = (self.vault / BUCKETS).read_text(encoding="utf-8")
        copy = text.replace("title: 🧭 Three Buckets", "title: 🧪 New Idea")
        (self.vault / IDEAS / "🧪 New Idea.md").write_text(copy, encoding="utf-8")
        self.assert_only("index", "not listed")

    def test_log_date_goes_backwards(self):
        with (self.vault / "Setting/log.md").open("a", encoding="utf-8") as log:
            log.write("2026-12-01 Setup: a line in the wrong place\n")
        self.assert_only("log", "goes backwards")

    def test_name_without_emoji(self):
        (self.vault / "Drafts").mkdir()
        (self.vault / "Drafts/photo.png").write_bytes(b"")
        self.assert_only("names", "emoji")

    def test_base_filters_on_missing_folder(self):
        self.edit("💡 Ideas & Links/Ideas & Links.base", "/🗂️ Notes", "/🗂️ Old name")
        self.assert_only("bases", "missing folder")

    def test_secret_is_found_and_not_printed(self):
        value = "ghp_" + "a1B2" * 9
        self.edit(BUCKETS, "## Then choose one", f"{value}\n\n## Then choose one")
        self.assert_only("secrets", "GitHub token")
        self.assertNotIn(value, str(self.problems()))

    def test_possible_password_is_a_warning(self):
        self.edit(BUCKETS, "## Then choose one", "password: correcthorse\n\n## Then choose one")
        self.assert_only("secrets", "check by hand")
        self.assertEqual({p.level for p in self.problems()}, {"warning"})

    def test_token_in_a_web_address_is_ignored(self):
        self.edit(BUCKETS, "## Then choose one", "https://example.com/?token=abcdefgh1\n\n## Then choose one")
        self.assertEqual(self.problems(), [])

    def test_merge_marker(self):
        self.edit(BUCKETS, "## Then choose one", "<<<<<<< HEAD\n\n## Then choose one")
        self.assert_only("conflict", "merge marker")


if __name__ == "__main__":
    unittest.main()
