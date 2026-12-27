"""The pre-specified analysis and the wording it is allowed to use.

One rule is applied by hand. The tables do not record who started block 2, so the code
cannot check attrition. See ``ATTRITION_RULE``.
"""
from __future__ import annotations

import numpy as np

from .design import DRAFTS_PER_SET
from .estimator import effect, interval
from .simulate import EVEN, KIND, TO_DRAFT, outcomes

ATTRITION_RULE = (
    "Not checked by this code. If more than 10% of the reviewers who started block 2 did not "
    "finish it, report the primary result as exploratory."
)


def _block_means(d):
    b, blind = d[2], ~d["pointed"]
    rows = {
        "defects_per_draft": (b["missed"].sum(-1) + b["added"].sum(-1)) / DRAFTS_PER_SET,
        "introduced_errors_per_draft": b["added"].mean(-1),
        "missed_blind_spots": (b["missed"] & blind).sum(-1) / blind.sum(-1),
        "seconds_per_draft": b["seconds"].mean(-1),
        "clean_drafts_rejected": b["rejected"].mean(-1),
    }
    return {k: {"control": float(v[~d["flags"]].mean()), "flags": float(v[d["flags"]].mean())}
            for k, v in rows.items()}


def _sensitivity(d):
    """Primary outcome without the baseline adjustment and leaving out one draft at a time."""
    f, s, b = d["flags"], d["second"], d[2]
    missed, added = b["missed"] @ TO_DRAFT / DRAFTS_PER_SET, b["added"] / DRAFTS_PER_SET
    flat = np.zeros(len(f))
    plain, _, _ = effect([(missed, KIND), (added, EVEN)], f, s, flat)
    base = ((d[1]["missed"] @ TO_DRAFT).sum(-1) + d[1]["added"].sum(-1)) / DRAFTS_PER_SET
    drops = []
    for draft in range(DRAFTS_PER_SET):
        for which in (1, 2):
            keep = np.ones((len(f), DRAFTS_PER_SET))
            keep[s == which, draft] = 0
            est, _, _ = effect([(missed * keep, KIND), (added * keep, EVEN)], f, s, base)
            drops.append(float(est))
    return {"without_baseline_adjustment": float(plain),
            "leave_one_draft_out_range": [min(drops), max(drops)]}


def analyze(d, time_margin_seconds: float):
    """``time_margin_seconds`` must be fixed before any outcome is seen."""
    if not time_margin_seconds > 0:
        raise ValueError("the time margin must be a positive number of seconds")
    if min(d["flags"].sum(), (~d["flags"]).sum()) < 6 or len(set(d["second"])) < 2:
        raise ValueError("too few complete reviewers for this analysis")
    effects, ci = {}, {}
    for name, (est, se, df) in outcomes(d).items():
        lo, hi = interval(est, se, df)
        ci[name] = (lo, hi)
        effects[name] = {"flags_minus_control": float(est), "ci95": [float(lo), float(hi)], "df": int(df)}

    lo, hi = ci["defects_per_draft"]
    primary = ("fewer defects with flags" if hi < 0 else
               "more defects with flags" if lo > 0 else "no conclusion about defects")
    lo, hi = ci["missed_blind_spots"]
    blind = ("reviewers missed more of what the tool overlooked" if lo > 0 else
             "reviewers missed fewer of what the tool overlooked" if hi < 0 else
             "blind-spot harm neither shown nor ruled out")
    lo, hi = ci["seconds_per_draft"]
    within = hi < time_margin_seconds
    time = ("extra time is below the margin" if within else "no conclusion about the time margin")
    time += "; flags are slower" if lo > 0 else "; flags are faster" if hi < 0 else ""
    return {
        "complete_reviewers": {"control": int((~d["flags"]).sum()), "flags": int(d["flags"].sum())},
        "excluded_reviewers": d["excluded"],
        "block_2_means": _block_means(d),
        "effects": effects,
        "sensitivity_defects_per_draft": _sensitivity(d),
        "time_margin_seconds": time_margin_seconds,
        "allowed_statements": {"primary": primary, "blind_spots": blind, "time": time},
        "manual_check_before_reporting": ATTRITION_RULE,
    }

