"""Exercise the card index CLI without changes to the checkout"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "card_index.py"
MARKER = "<!-- card-index: generated -->"
INTRO = "# Logic\n\nRead a card when a premise needs a test\n\n"


class CardIndexTest(unittest.TestCase):
    def setUp(self):
        space = tempfile.TemporaryDirectory(prefix="card-index-")
        self.addCleanup(space.cleanup)
        self.root = Path(space.name)
        self.script = self.root / "tools" / SCRIPT.name
        self.script.parent.mkdir()
        if SCRIPT.is_file():
            shutil.copyfile(SCRIPT, self.script)
        self.references = self.root / "skills" / "critical-thinking" / "references"
        self.topic = self.references / "logic"
        self.topic.mkdir(parents=True)
        self.guide = self.references / "guide-logic.md"
        self.guide.write_text(INTRO + MARKER + "\n", encoding="utf-8")
        self.card("alpha", "First title", "First observation", 20)
        self.card("beta", "Second title", "Second observation", 10)

    def card(self, slug, title, observation, order):
        metadata = json.dumps({"observation": observation, "order": order})
        path = self.topic / f"{slug}.md"
        path.write_text(f"# {title}\n\n<!-- card-index: {metadata} -->\n\nCard text\n", encoding="utf-8")

    def run_index(self, option):
        return subprocess.run(
            [sys.executable, self.script, option], cwd=self.root / "tools",
            capture_output=True, text=True, check=False,
        )

    def write_index(self):
        result = self.run_index("--write")
        self.assertEqual(result.returncode, 0, result.stderr)
        return self.guide.read_text(encoding="utf-8")

    def assert_rejected(self, reason, option="--check"):
        before = self.guide.read_bytes()
        result = self.run_index(option)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(reason, result.stderr)
        self.assertEqual(self.guide.read_bytes(), before)

    def test_write_preserves_intro_and_orders_links_from_cards(self):
        guide = self.write_index()
        self.assertTrue(guide.startswith(INTRO + MARKER))
        self.assertIn("First observation | [First title](logic/alpha.md)", guide)
        second = "Second observation | [Second title](logic/beta.md)"
        self.assertIn(second, guide)
        self.assertLess(guide.index(second), guide.index("First observation"))
        result = self.run_index("--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.guide.read_text(encoding="utf-8"), guide)
        self.assertEqual(self.write_index(), guide)

    def test_check_reports_stale_guide_without_repair(self):
        self.write_index()
        self.card("beta", "Changed title", "Second observation", 10)
        self.assert_rejected("guide-logic.md")
        self.assertIn("[Changed title](logic/beta.md)", self.write_index())

    def test_check_reports_old_flat_card(self):
        self.write_index()
        (self.topic / "beta.md").rename(self.references / "beta.md")
        self.assert_rejected("beta.md")

    def test_check_reports_missing_topic_guide(self):
        self.write_index()
        extra = self.references / "unguided"
        extra.mkdir()
        (self.topic / "beta.md").rename(extra / "beta.md")
        self.assert_rejected("unguided/beta.md")

    def test_write_rejects_duplicate_order(self):
        self.write_index()
        self.card("beta", "Second title", "Second observation", 20)
        self.assert_rejected("duplicate order", "--write")

    def test_write_rejects_duplicate_slug_in_another_topic(self):
        self.write_index()
        extra = self.references / "other"
        extra.mkdir()
        shutil.copyfile(self.guide, self.references / "guide-other.md")
        shutil.copyfile(self.topic / "beta.md", extra / "beta.md")
        self.assert_rejected("duplicate card ID", "--write")

    def test_write_rejects_duplicate_metadata_keys(self):
        self.write_index()
        card = self.topic / "beta.md"
        content = card.read_text(encoding="utf-8").replace('"order": 10', '"order": 10, "order": 30')
        card.write_text(content, encoding="utf-8")
        self.assert_rejected("duplicate metadata key", "--write")

    def test_write_rejects_metadata_that_cannot_form_a_table_row(self):
        self.write_index()
        self.card("beta", "Second title", "Second | observation", 10)
        self.assert_rejected("observation", "--write")

    def test_write_rejects_guide_without_table_boundary(self):
        self.guide.write_text(INTRO, encoding="utf-8")
        self.assert_rejected("generated marker", "--write")
