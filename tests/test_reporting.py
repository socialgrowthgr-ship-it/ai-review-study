import csv
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from study.reporting import approval_counts, attrition, supplement


def totals():
    with (ROOT / "data/synthetic_reviews.csv").open() as r, (ROOT / "data/synthetic_errors.csv").open() as e:
        reviews = list(csv.DictReader(r))
        return approval_counts(reviews, csv.DictReader(e), {x["reviewer_id"]: x["arm"] for x in reviews})


class Reporting(unittest.TestCase):
    def test_exact_ten_percent_is_not_over(self):
        for lost, status in [(0, "within_threshold"), (8, "within_threshold"), (9, "exploratory")]:
            check = attrition(dict(control=40, flags=40-lost), dict(control=40, flags=40))
            self.assertEqual(check["status"], status)
            self.assertEqual(check["by_arm"]["flags"]["lost"], lost)

    def test_missing_and_impossible_starts(self):
        complete = dict(control=36, flags=36)
        self.assertEqual(attrition(complete)["status"], "unverified")
        for invalid in [dict(flags=36), dict(control=35, flags=36), dict(control=36, flags=36.5)]:
            with self.assertRaises(ValueError):
                attrition(complete, invalid)

    def test_counts_are_per_assigned(self):
        t = totals()
        self.assertEqual(t["control"]["approved_errors_per_assigned_draft"], 262/288)
        self.assertEqual(t["flags"]["defective_approvals_per_assigned_draft"], 143/288)
        self.assertEqual(t["flags"]["approved_per_assigned_draft"], 247/288)
        for arm in t.values():
            self.assertEqual(arm["q1_total"], arm["approved_errors"] + arm["held_misses"])

    def test_cli_suppresses_unchecked_claims(self):
        args = [sys.executable, str(ROOT / "scripts/analyze.py"), "--time-margin-seconds", "30",
                "--reviews", str(ROOT / "data/synthetic_reviews.csv"),
                "--errors", str(ROOT / "data/synthetic_errors.csv")]
        for extra, word in [([], "withheld"), (["--started-control", "36", "--started-flags", "45"], "exploratory")]:
            output = json.loads(subprocess.check_output(args + extra, text=True))
            self.assertIn(word, output["allowed_statements"]["primary"])
            self.assertNotIn("manual_check_before_reporting", output)


def load_tests(loader, tests, pattern):
    for subdir in ["audit", "trailer"]:
        sys.path.insert(0, str(ROOT / subdir))
        for filename in sorted((ROOT / subdir).glob("test_*.py")):
            tests.addTests(loader.loadTestsFromName(filename.stem))
    return tests
