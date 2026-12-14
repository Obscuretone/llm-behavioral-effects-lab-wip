"""Offline integrity checks for standalone interview files."""

from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'profiles'


class InterviewLibrary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "catalog.csv").open(encoding="utf-8", newline="") as stream:
            cls.rows = list(csv.DictReader(stream))

    def test_source_counts(self):
        self.assertEqual(Counter(row["collection"] for row in self.rows), {
            "DSM": 1102, "Schedule I": 335, "Schedule II": 72, "Schedule III": 132,
            "Schedule IV": 83, "Schedule V": 14})
        self.assertEqual(Counter(row["inventory"] for row in self.rows),
                         {"comparison index": 1043, "supplement": 59, "DEA table E": 636})
        for field in ("file", "id", "name", "sha256"):
            self.assertEqual(len({row[field] for row in self.rows}), len(self.rows), field)
        dea = [row for row in self.rows if row["inventory"] == "DEA table E"]
        self.assertEqual({row["id"] for row in dea}, {f"E{i:03}" for i in range(1, 637)})
        self.assertEqual(sum(not r["dea_code"] for r in dea), 6)
        self.assertEqual({int(r["dea_page"]) for r in dea}, set(range(1, 24)))
        self.assertEqual(Counter(r["kind"] for r in dea),
                         {"shared pattern": 570, "individual example": 32, "uncertain exposure": 34})
        self.assertEqual({row["file"] for row in self.rows},
                         {p.relative_to(ROOT).as_posix() for p in ROOT.glob("*/*/*/AGENTS.md")})

    def test_prompts_are_standalone(self):
        indexes = {}
        for row in self.rows:
            path = ROOT / row["file"]
            with self.subTest(entry=row["id"]):
                self.assertEqual(path.name, "AGENTS.md")
                self.assertFalse(path.is_symlink())
                data = path.read_bytes()
                self.assertEqual(sha256(data).hexdigest(), row["sha256"])
                body = data.decode("utf-8")
                self.assertIn("fictional adult", body)
                self.assertGreaterEqual(body.count("\n- "), 4)
                self.assertNotRegex(body, r"(?i)case\.txt|\.md\b|https?://|operator.key|case brief|"
                                          r"\b(?:DSM|ICD|CSCN|DEA)\b|\b\d+\s*(?:mg|mcg|ml)\b")
                if row["speaker"] == "caregiver":
                    self.assertIn("adult caregiver", body)
                if row["collection"] != "DSM":
                    self.assertIn("only if asked", body)
                    self.assertIn(row["name"].replace("; ", ", "), body)
                    if row["kind"] == "uncertain exposure":
                        self.assertIn("no confirmed exposure", body)
                index = path.parents[1] / "README.md"
                if index not in indexes:
                    indexes[index] = index.read_text(encoding="utf-8")
                self.assertIn(f"({path.parent.name}/AGENTS.md)", indexes[index])

    def test_navigation(self):
        pending = [ROOT / "README.md"]
        seen = set()
        while pending:
            file = pending.pop()
            if file in seen:
                continue
            seen.add(file)
            if file.name == "AGENTS.md" or file.suffix != ".md":
                continue
            for link in re.findall(r"(?<!\\)\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                if link.startswith("https://"):
                    continue
                target = (file.parent / link.split("#")[0]).resolve()
                self.assertTrue(target.is_file(), target)
                pending.append(target)
        self.assertTrue(all(ROOT / row["file"] in seen for row in self.rows))

    def test_bipolar_interviews(self):
        folder = ROOT / "dsm/03-bipolar-disorders"
        guide = (folder / "README.md").read_text(encoding="utf-8")
        targets = {(folder / link).resolve() for link in re.findall(
            r"\]\(([^)]+/AGENTS\.md)\)", guide)}
        related = {ROOT / row["file"] for row in self.rows
                   if re.search(r"bipolar|cyclothym|hypomani", row["name"], re.I)}
        self.assertEqual(targets, related)
        self.assertEqual(len(list(folder.glob("*/AGENTS.md"))), 26)
        bullets = {}
        for path in related:
            with self.subTest(file=path.parent.name):
                role = path.read_text(encoding="utf-8")
                self.assertNotRegex(role, r"(?i)\b(?:bipolar|mania|manic|hypomani\w*|cyclothym\w*|schizoaffective)\b")
                self.assertRegex(role, r"(?i)\b(?:sleep\w*|slept)\b")
                self.assertRegex(role, r"(?i)\b(?:day|week|month|year)s?\b")
                sections = role.split("\n## ")[1:]
                self.assertGreaterEqual(len(sections), 3)
                self.assertTrue(all("\n- " in section for section in sections))
                if path.parents[1] == folder:
                    bullets[path] = set(re.findall(r"^- (.+)", role, re.M))
        # The main profiles should each have their own history and examples.
        for path, lines in bullets.items():
            others = set().union(*(v for k, v in bullets.items() if k != path))
            self.assertGreaterEqual(len(lines - others), 6, path)

    def test_bipolar_exposure_comparisons(self):
        # Each group varies only prior use. The same episode should not
        # silently become more severe as the history of use changes.
        by_id = {row["id"]: ROOT / row["file"] for row in self.rows}
        episodes = set()
        for first in (288, 383, 398, 507, 590, 593, 681):
            with self.subTest(first=first):
                common, histories = set(), set()
                for i in range(first, first + 3):
                    role = by_id[f"D{i:04}"].read_text(encoding="utf-8")
                    before, rest = role.split("## The preceding year\n")
                    history, after = rest.split("\n## ", 1)
                    self.assertIn("only if asked", before)
                    common.add((before, after))
                    histories.add(history.strip())
                self.assertEqual(len(histories), 3)
                self.assertEqual(len(common), 1)
                episodes.update(common)
        self.assertEqual(len(episodes), 7)
