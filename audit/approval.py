"""Reproduce the v0.1.1 synthetic approval audit. Run from the repository root."""
from __future__ import annotations

import csv
import hashlib
import io
import itertools
import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

# Only audit the two published, invented inputs. Normalise checkout line endings.
DIGEST = {
    "reviews": "37455abee4fb18eee816e40d6141f1c89b07d94b7cddd9c19019c22c8a226d2a",
    "errors": "e190921ad2144a76e775d546e5c81181e114e9bd277388780a81e27ad01a4fb5",
}


def table(name, folder=Path("data")):
    text = (folder / f"synthetic_{name}.csv").read_text(encoding="utf-8")
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != DIGEST[name]:
        raise ValueError(f"Expected the v0.1.1 synthetic {name} table")
    return csv.DictReader(io.StringIO(text))


@dataclass(frozen=True)
class Review:
    reviewer: str
    draft: str
    seeded: int
    missed: int
    added: int
    held: bool

    @property
    def score(self):
        return self.missed + self.added


def load_block_two():
    errors = defaultdict(list)
    for row in table("errors"):
        errors[row["reviewer_id"], row["draft_id"]].append(int(row["missed"]))
    arms = defaultdict(list)
    for row in table("reviews"):
        if row["block"] == "2":
            who, draft = row["reviewer_id"], row["draft_id"]
            codes = errors[who, draft]
            arms[row["arm"]].append(Review(who, draft, len(codes), sum(codes),
                                           int(row["introduced_errors"]),
                                           row["decision"] == "send_back"))
    return arms


def totals(rows):
    return {
        "assigned": len(rows),
        "approved": sum(not r.held for r in rows),
        "defective_approvals": sum(not r.held and r.score > 0 for r in rows),
        "approved_errors": sum(r.score for r in rows if not r.held),
        "held_misses": sum(r.missed for r in rows if r.held),
        "q1_total": sum(r.score for r in rows),
    }


def approved_range(rows, *, fix_drafts=False, fix_all_missed=False):
    """Exact minimum and maximum approved errors, plus number of decision patterns.

    Keep each reviewer's number of returns fixed. Never move a clean decision
    or return a draft with an introduced error. Optional restrictions preserve
    each draft's return count or freeze decisions where every seed was missed.
    """
    strata = defaultdict(lambda: defaultdict(list))
    fixed_approved = 0
    for r in rows:
        if r.held and r.added:
            raise ValueError("A returned draft cannot release an introduced error")
        if not r.seeded or r.added or (fix_all_missed and r.missed == r.seeded):
            if not r.held:
                fixed_approved += r.score
        else:
            strata[r.draft.split("-")[0]][r.reviewer].append(r)

    low = high = fixed_approved
    patterns = 1
    for people in strata.values():
        drafts = sorted({r.draft for group in people.values() for r in group}) if fix_drafts else []
        target = tuple(sum(r.held and r.draft == d for group in people.values() for r in group)
                       for d in drafts)
        # Each state is the vector of draft return counts so far. The empty
        # vector suffices when only the reviewer counts are constrained.
        states = {(0,) * len(drafts): (0, 0, 1)}
        for group in people.values():
            next_states = {}
            total = sum(r.score for r in group)
            for held in itertools.combinations(group, sum(r.held for r in group)):
                keep = total - sum(r.score for r in held)
                selected = {r.draft for r in held}
                delta = tuple(int(d in selected) for d in drafts)
                for key, (lo, hi, n) in states.items():
                    new = tuple(a + b for a, b in zip(key, delta))
                    if any(a > b for a, b in zip(new, target)):
                        continue
                    a, b, count = next_states.get(new, (lo + keep, hi + keep, 0))
                    next_states[new] = (min(a, lo + keep), max(b, hi + keep), count + n)
            states = next_states
        lo, hi, n = states[target]
        low += lo
        high += hi
        patterns *= n
    return low, high, patterns


def run():
    arms = load_block_two()
    summary = {"input": "Invented v0.1.1 reviews only. No participants or treatment findings.",
               "block_2": {arm: totals(rows) for arm, rows in arms.items()}}
    for label, kwargs in [
        ("reviewer", {}),
        ("reviewer_and_freeze_all_missed", {"fix_all_missed": True}),
        ("reviewer_and_draft", {"fix_drafts": True}),
    ]:
        out = {arm: approved_range(rows, **kwargs) for arm, rows in arms.items()}
        c, f = out["control"], out["flags"]
        summary[label] = {
            "approved_errors": {arm: [lo, hi] for arm, (lo, hi, n) in out.items()},
            "decision_patterns": {arm: n for arm, (lo, hi, n) in out.items()},
            "flags_minus_control": [f[0] - c[1], f[1] - c[0]],
        }
    return summary


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
