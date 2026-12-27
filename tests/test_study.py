import copy
import csv
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from collections import Counter

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from study.analyze import analyze  # noqa: E402
from study.data import load, synthetic_tables  # noqa: E402
from study.design import (CELLS, DRAFTS_PER_SET, ERRORS_PER_SET, FLAGGED_PER_SET, MASKS,  # noqa: E402
                          assign, is_flagged)
from study.estimator import effect  # noqa: E402
from study.simulate import EVEN, World, draw, operating_characteristics  # noqa: E402


def write(rows):
    fh = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="", encoding="utf-8")
    with fh:
        out = csv.DictWriter(fh, fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)
    return fh.name


class Design(unittest.TestCase):
    def test_assignment_is_balanced(self):
        rows = assign(72, 3)
        self.assertEqual(len(rows), 72 * 2 * DRAFTS_PER_SET)
        second = [r for r in rows if r["block"] == 2]
        self.assertEqual(set(Counter((r["draft_id"], r["arm"], r["mask"]) for r in second).values()),
                         {72 // len(CELLS)})

    def test_nobody_reviews_unflagged_after_seeing_flags(self):
        for r in assign(24, 1):
            if r["flags_shown"]:
                self.assertEqual(r["block"], 2)
        self.assertFalse([r for r in assign(24, 1) if r["block"] == 1 and r["flags_shown"]])

    def test_every_error_is_a_blind_spot_under_exactly_one_mask(self):
        for e in range(ERRORS_PER_SET):
            self.assertEqual(sum(not is_flagged(e, m) for m in range(MASKS)), 1)
        for m in range(MASKS):
            self.assertEqual(sum(is_flagged(e, m) for e in range(ERRORS_PER_SET)), FLAGGED_PER_SET)

    def test_seeded_and_refuses_unbalanced_sizes(self):
        self.assertEqual(assign(12, 5), assign(12, 5))
        self.assertNotEqual(assign(12, 5), assign(12, 6))
        for n in (0, 10, -12):
            with self.assertRaises(ValueError):
                assign(n, 1)


class Estimator(unittest.TestCase):
    def setUp(self):
        self.flags = np.array([c[0] == "flags" for c in CELLS] * 4)
        self.second = np.array([c[1] for c in CELLS] * 4)

    def test_recovers_a_known_effect_despite_set_and_baseline(self):
        rng = np.random.default_rng(0)
        base = rng.normal(size=48)
        y = (0.7 * base + 2.0 * (self.second == 1) - 0.4 * self.flags)[:, None] * EVEN / DRAFTS_PER_SET
        est, se, df = effect([(y, EVEN)], self.flags, self.second, base)
        self.assertAlmostEqual(float(est), -0.4)
        self.assertLess(float(se), 1e-9)
        self.assertEqual(df, 14)

    def test_shared_drafts_widen_the_interval(self):
        """An effect that lives in one draft must not look like a general effect."""
        rng = np.random.default_rng(1)
        noise = rng.normal(0, 0.01, (48, DRAFTS_PER_SET))
        spread, single = noise.copy(), noise.copy()
        spread[self.flags] -= 0.1
        single[np.ix_(self.flags, [3])] -= 0.8
        base = np.zeros(48)
        a, sa, _ = effect([(spread, EVEN)], self.flags, self.second, base)
        b, sb, _ = effect([(single, EVEN)], self.flags, self.second, base)
        self.assertAlmostEqual(float(a), float(b), places=6)
        self.assertGreater(float(sb), 5 * float(sa))

    def test_false_positive_rates(self):
        null = operating_characteristics(World(), 72, 4000, 11, 30.0)
        self.assertLess(null["p_fewer_defects"], 0.035)
        self.assertLess(null["p_more_blind_spot_misses"], 0.035)
        at_margin = World(extra_seconds=30 / World().mean_time_factor)
        self.assertAlmostEqual(at_margin.mean_extra_seconds, 30)
        edge = operating_characteristics(at_margin, 72, 4000, 12, 30.0)
        self.assertLess(edge["p_time_within_margin"], 0.035)

    def test_extra_seconds_shift_the_median_and_the_mean_shifts_by_more(self):
        world = World(extra_seconds=30)
        self.assertAlmostEqual(world.mean_extra_seconds, 35.15, places=2)
        d = draw(world, list(CELLS) * 6, 4000, np.random.default_rng(3))
        seconds, flags = d[2]["seconds"], d["flags"]
        shift = seconds[:, flags].mean() - seconds[:, ~flags].mean()
        self.assertAlmostEqual(shift, world.mean_extra_seconds, delta=2)
        shift = np.median(seconds[:, flags]) - np.median(seconds[:, ~flags])
        self.assertAlmostEqual(shift, 30, delta=2)

    def test_not_significant_is_not_equal_time(self):
        slow = operating_characteristics(World(extra_seconds=30), 24, 2000, 13, 30.0)
        self.assertGreater(slow["p_time_not_significant"], 0.8)
        self.assertLess(slow["p_time_within_margin"], 0.05)


class Data(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        world = World(miss_flagged=0.05, miss_blind_spot=0.85, miss_control=0.5)
        cls.reviews, cls.marks = synthetic_tables(world, 72, 1)

    def run_on(self, reviews, marks, margin=30.0):
        return analyze(load(write(reviews), write(marks)), margin)

    def test_strong_world_gives_the_right_statements(self):
        out = self.run_on(self.reviews, self.marks)
        self.assertEqual(out["complete_reviewers"], {"control": 36, "flags": 36})
        self.assertEqual(out["allowed_statements"]["primary"], "fewer defects with flags")
        self.assertEqual(out["allowed_statements"]["blind_spots"],
                         "reviewers missed more of what the tool overlooked")

    def test_statements_never_claim_equal_time(self):
        for seed in range(8):
            r, m = synthetic_tables(World(), 24, seed)
            text = self.run_on(r, m)["allowed_statements"]["time"]
            self.assertNotRegex(text, r"(?i)\b(same|equal|no difference)\b")

    def test_incomplete_reviewer_is_excluded_and_reported_by_arm(self):
        reviews = copy.deepcopy(self.reviews)
        reviews[0].update(completed=0, active_seconds="", decision="", introduced_errors="")
        out = self.run_on(reviews, self.marks)
        self.assertEqual(out["excluded_reviewers"][reviews[0]["arm"]], ["R001"])
        self.assertEqual(sum(out["complete_reviewers"].values()), 71)

    def test_output_says_the_attrition_rule_is_manual(self):
        note = self.run_on(self.reviews, self.marks)["manual_check_before_reporting"]
        self.assertIn("Not checked by this code", note)
        self.assertIn("more than 10%", note)

    def test_wrongful_rejection_counts_only_clean_drafts(self):
        reviews = copy.deepcopy(self.reviews)
        for r in reviews:
            r.update(decision="approve", introduced_errors=0)
            if r["draft_id"].endswith("-D8"):
                r["decision"] = "send_back"
        means = self.run_on(reviews, self.marks)["block_2_means"]["clean_drafts_rejected"]
        self.assertEqual(means, {"control": 0.0, "flags": 0.0})

    def test_bad_tables_are_refused(self):
        def broken(change):
            reviews, marks = copy.deepcopy(self.reviews), copy.deepcopy(self.marks)
            change(reviews, marks)
            with self.assertRaises(ValueError):
                self.run_on(reviews, marks)
        broken(lambda r, m: r.append(dict(r[0])))
        broken(lambda r, m: r[0].update(arm="flags" if r[0]["arm"] == "control" else "control"))
        broken(lambda r, m: r[0].update(flags_shown=1 - r[0]["flags_shown"]))
        broken(lambda r, m: r[0].update(active_seconds=0))
        broken(lambda r, m: r[0].update(decision="maybe"))
        broken(lambda r, m: r[0].update(decision="send_back", introduced_errors=2))
        broken(lambda r, m: m.pop())
        broken(lambda r, m: m.append(dict(m[0])))
        broken(lambda r, m: m[0].update(missed=2))
        broken(lambda r, m: m[0].update(error_id="S9-D1-E1"))
        with self.assertRaises(ValueError):
            self.run_on(self.reviews, self.marks, margin=0)


class Published(unittest.TestCase):
    def test_power_table_reports_mean_extra_time(self):
        power = json.loads((ROOT / "results/power.json").read_text(encoding="utf-8"))
        self.assertEqual([v["mean"] for v in power["assumed_extra_seconds"].values()], [0.0, 23.43, 0.0, 35.15])

    def test_only_synthetic_data_is_in_the_repository(self):
        names = {p.name for p in ROOT.rglob("*.csv")}
        self.assertEqual(names, {"synthetic_reviews.csv", "synthetic_errors.csv"})

    def test_published_output_reproduces(self):
        done = subprocess.run([sys.executable, str(ROOT / "scripts/analyze.py")],
                              capture_output=True, text=True, check=True)
        new, old = json.loads(done.stdout), json.loads(
            (ROOT / "results/synthetic_example_output.json").read_text(encoding="utf-8"))
        self.assertIn("Not a finding", new["note"])
        self.assertEqual(new["allowed_statements"], old["allowed_statements"])
        for k, v in old["effects"].items():
            self.assertAlmostEqual(new["effects"][k]["flags_minus_control"], v["flags_minus_control"], places=6)


if __name__ == "__main__":
    unittest.main()
