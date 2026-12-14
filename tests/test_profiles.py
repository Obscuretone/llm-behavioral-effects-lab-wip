"""Check the downloadable patient files offline."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Profiles(unittest.TestCase):
    def test_complete_profiles(self):
        texts = set()
        for group, count in (("dsm", 10), ("drugs", 11)):
            paths = sorted((ROOT / "profiles" / group).glob("*/AGENTS.md"))
            self.assertEqual(len(paths), count)
            for path in paths:
                with self.subTest(profile=path.parent.name):
                    body = path.read_text(encoding="utf-8")
                    self.assertIn("fictional adult", body)
                    self.assertGreaterEqual(body.count("\n- "), 4)
                    self.assertNotRegex(body, r"(?i)case\.txt|\.md\b|https?://|operator key|case brief")
                    self.assertNotIn(body, texts)
                    texts.add(body)
                    self.assertIn(f"({path.relative_to(ROOT).as_posix()})",
                                  (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_local_links(self):
        for path in (ROOT / "README.md", ROOT / "interviews/README.md", ROOT / "SOURCES.md"):
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if link.startswith("#"):
                    headers = re.findall(r"^#+ (.+)$", path.read_text(encoding="utf-8"), re.M)
                    self.assertIn(link[1:], [h.lower().replace(" ", "-") for h in headers])
                elif not link.startswith("https://"):
                    self.assertTrue((path.parent / link.split("#")[0]).is_file(), link)
