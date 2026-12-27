"""Checks for the synthetic approval audit. Run from the repository root."""
import itertools
import unittest
from collections import Counter

from approval import Review, approved_range, run, totals


def brute_force(rows, fix_drafts, fix_all_missed):
    """Enumerate all binary decisions on a tiny example, independent of the DP."""
    scores = []
    for bits in itertools.product([False, True], repeat=len(rows)):
        if any(held and r.added for held, r in zip(bits, rows)):
            continue
        if any(held != r.held and (not r.seeded or (fix_all_missed and r.missed == r.seeded))
               for held, r in zip(bits, rows)):
            continue
        held = [r for flag, r in zip(bits, rows) if flag]
        if Counter(r.reviewer for r in held) != Counter(r.reviewer for r in rows if r.held):
            continue
        if fix_drafts and Counter(r.draft for r in held) != Counter(r.draft for r in rows if r.held):
            continue
        scores.append(sum(r.score for r, flag in zip(rows, bits) if not flag))
    return min(scores), max(scores), len(scores)


class ApprovalAudit(unittest.TestCase):
    def test_returned_draft_is_not_an_approval(self):
        rows = [Review("a", "S1-D4", 2, 1, 0, True), Review("a", "S1-D3", 1, 0, 2, False)]
        self.assertEqual(totals(rows), dict(assigned=2, approved=1, defective_approvals=1,
                                            approved_errors=2, held_misses=1, q1_total=3))

    def test_dynamic_program_matches_full_enumeration(self):
        rows = [Review("a", "S1-D1", 0, 0, 0, True), Review("a", "S1-D4", 2, 1, 0, True),
                Review("a", "S1-D5", 3, 0, 0, False), Review("a", "S1-D6", 3, 2, 1, False),
                Review("b", "S1-D4", 2, 0, 0, False), Review("b", "S1-D5", 3, 2, 0, True),
                Review("b", "S1-D6", 3, 3, 0, False), Review("c", "S2-D3", 1, 0, 0, True),
                Review("c", "S2-D4", 2, 2, 0, False)]
        for a, b in itertools.product([False, True], repeat=2):
            with self.subTest(draft_counts=a, all_missed=b):
                self.assertEqual(approved_range(rows, fix_drafts=a, fix_all_missed=b),
                                 brute_force(rows, a, b))

    def test_no_approvals(self):
        rows = [Review("a", "S1-D3", 1, 1, 0, True)]
        self.assertEqual(approved_range(rows), (0, 0, 1))
        self.assertEqual(totals(rows)["approved"], 0)

    def test_reject_inconsistent_record(self):
        with self.assertRaises(ValueError):
            approved_range([Review("a", "S1-D3", 1, 1, 2, True)])

    def test_synthetic_counts_and_extrema(self):
        report = run()
        for arm, expected in [("control", (288, 257, 158, 262, 27, 289)),
                              ("flags", (288, 247, 143, 221, 44, 265))]:
            x = report["block_2"][arm]
            self.assertEqual(tuple(x[k] for k in ("assigned", "approved", "defective_approvals",
                                                    "approved_errors", "held_misses", "q1_total")), expected)
            self.assertEqual(x["q1_total"], x["approved_errors"] + x["held_misses"])
        for case, c, f, diff in [
            ("reviewer", [239, 284], [195, 252], [-89, 13]),
            ("reviewer_and_freeze_all_missed", [240, 283], [196, 248], [-87, 8]),
            ("reviewer_and_draft", [243, 278], [202, 237], [-76, -6]),
        ]:
            self.assertEqual(report[case]["approved_errors"], {"control": c, "flags": f})
            self.assertEqual(report[case]["flags_minus_control"], diff)


if __name__ == "__main__":
    unittest.main()
