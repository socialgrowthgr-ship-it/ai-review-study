"""Descriptive block-2 delivery measures and an aggregate attrition reporting check."""
from collections import Counter
import csv

ARMS = ("control", "flags")


def approval_counts(reviews, errors, included):
    """Call after study.data.load has validated draft and seeded-error membership."""
    misses = Counter()
    for e in errors:
        if e["missed"] == "1":
            misses[e["reviewer_id"], e["draft_id"]] += 1
    counts = {a: dict(assigned=0, approved=0, defective_approvals=0,
                      approved_errors=0, held_misses=0, q1_total=0) for a in ARMS}
    for r in reviews:
        who = r["reviewer_id"]
        if who not in included or r["block"] != "2":
            continue
        row = counts[r["arm"]]
        n = misses[who, r["draft_id"]] + int(r["introduced_errors"])
        row["assigned"] += 1
        row["q1_total"] += n
        if r["decision"] == "approve":
            row["approved"] += 1
            row["defective_approvals"] += int(n > 0)
            row["approved_errors"] += n
        else:
            row["held_misses"] += n
    for a, row in counts.items():
        total = row["assigned"]
        if not total or total != 8 * sum(arm == a for arm in included.values()):
            raise ValueError("unexpected number of complete block 2 drafts")
        for key in ("approved", "defective_approvals", "approved_errors"):
            row[key + "_per_assigned_draft"] = row[key] / total
    return counts


def attrition(completed, started=None):
    """Counts come from independently reconciled session logs. Never infer starts from rows."""
    if started is None:
        return {"status": "unverified", "reason": "Supply both block 2 starter counts before reporting."}
    if set(started) != set(ARMS) or set(completed) != set(ARMS):
        raise ValueError("both group counts required")
    by_arm = {}
    for a in ARMS:
        s, c = started[a], completed[a]
        if any(type(x) is not int for x in (s, c)) or not 0 <= c <= s or s <= 0:
            raise ValueError("starter counts must be positive integers at least as large as completions")
        by_arm[a] = {"started": s, "finished": c, "lost": s - c, "fraction_lost": (s - c) / s}
    s, c = sum(started.values()), sum(completed.values())
    return {"by_arm": by_arm, "pooled_fraction_lost": (s - c) / s,
            "status": "exploratory" if 10 * (s - c) > s else "within_threshold"}


def supplement(reviews_path, errors_path, d, report, started):
    arms = dict(zip(d["reviewers"], ("flags" if f else "control" for f in d["flags"]), strict=True))
    with open(reviews_path, newline="", encoding="utf-8") as r, open(
            errors_path, newline="", encoding="utf-8") as e:
        counts = approval_counts(csv.DictReader(r), csv.DictReader(e), arms)
    for a, row in counts.items():
        expected = report["block_2_means"]["defects_per_draft"][a]
        if abs(row["q1_total"] / row["assigned"] - expected) > 1e-10:
            raise ValueError("approval and review totals disagree")
    audit = attrition(report["complete_reviewers"], started)
    report["descriptive_approvals"] = counts
    report["attrition"] = audit
    if audit["status"] != "within_threshold":
        report["allowed_statements"]["primary"] = (
            "exploratory only, attrition above 10%" if audit["status"] == "exploratory"
            else "withheld pending verification of block 2 starts")
    report.pop("manual_check_before_reporting", None)
    return report
