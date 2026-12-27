"""An invented review pattern, run in every cell. No text or participant keys."""
import csv
from pathlib import Path
import tempfile
import unittest

from study.data import load, REVIEW_FIELDS, ERROR_FIELDS, error_ids
from study.design import assign
from study.reporting import approval_counts


def exercise(move=None):
    """Use IDs from the published design. No texts or private materials needed."""
    reviews, labels = [], []
    for row in assign(12, seed=2701):
        draft = row["draft_id"]
        d = int(draft[-1])
        # Return one clean draft and one draft with a residual error.
        # In a selected arm in block 2, swap only which non-clean draft is held.
        swap = row["block"] == 2 and row["arm"] == move
        returned = d in (2, 5 if swap else 4)
        reviews.append(dict(row, completed=1, active_seconds=86 + row["position"],
                            decision="send_back" if returned else "approve",
                            introduced_errors=int(d == 8)))
        for key, eid in error_ids(int(draft[1])):
            if key == draft:
                missed = d == 3 or (d == 4 and eid.endswith("-E2"))
                labels.append(dict(reviewer_id=row["reviewer_id"], draft_id=draft,
                                   error_id=eid, missed=int(missed)))
    return reviews, labels


def read_checked(root, reviews, labels):
    paths = []
    for name, headers, rows in (("reviews", REVIEW_FIELDS, reviews),
                                ("errors", ERROR_FIELDS, labels)):
        path = root / (name + ".csv")
        with path.open("w", newline="", encoding="utf-8") as file:
            table = csv.DictWriter(file, fieldnames=headers)
            table.writeheader()
            table.writerows(rows)
        paths.append(path)
    cohort = load(*paths)
    groups = dict(zip(cohort["reviewers"], ("flags" if x else "control"
                                           for x in cohort["flags"]), strict=True))
    with paths[0].open() as r, paths[1].open() as e:
        totals = approval_counts(csv.DictReader(r), csv.DictReader(e), groups)
    return cohort, totals


class DryRun(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_equal_arms(self):
        reviews, labels = exercise()
        self.assertEqual((len(reviews), len(labels)), (192, 432))
        cohort, counts = read_checked(self.root, reviews, labels)
        self.assertEqual(len(cohort["reviewers"]), 12)
        for block in (1, 2):
            b = cohort[block]
            self.assertTrue(((b["missed"].sum(1) + b["added"].sum(1)) == 3).all())
            self.assertTrue((b["rejected"].sum(1) == 1).all())
            self.assertTrue((b["seconds"].sum(1) == 724).all())
            blind = ~cohort["pointed"]
            self.assertTrue((blind.sum(1) == 6).all())
            self.assertEqual(sorted((b["missed"] & blind).sum(1)), [0]*4 + [1]*8)
        for row in counts.values():
            self.assertEqual([row[k] for k in ("assigned", "approved", "defective_approvals",
                              "approved_errors", "held_misses", "q1_total")],
                             [48, 36, 12, 12, 6, 18])

    def test_approval_contrast_can_flip_at_fixed_scores(self):
        base, _ = read_checked(self.root, *exercise())
        for move, expected in (("flags", 6), ("control", -6)):
            cohort, totals = read_checked(self.root, *exercise(move))
            for block in (1, 2):
                for key in ("missed", "added", "seconds", "rejected"):
                    self.assertTrue((cohort[block][key] == base[block][key]).all())
            for key in ("assigned", "approved", "q1_total"):
                self.assertEqual(totals["flags"][key], totals["control"][key])
            gap = totals["flags"]["approved_errors"] - totals["control"]["approved_errors"]
            self.assertEqual(gap, expected)

    def test_seed_label_cannot_disappear(self):
        reviews, labels = exercise()
        with self.assertRaisesRegex(ValueError, "no mark for error"):
            read_checked(self.root, reviews, labels[1:])

    def test_return_cannot_release_an_introduced_error(self):
        reviews, labels = exercise()
        next(row for row in reviews if row["decision"] == "send_back")["introduced_errors"] = 1
        with self.assertRaisesRegex(ValueError, "sent back"):
            read_checked(self.root, reviews, labels)


if __name__ == "__main__":
    unittest.main()
