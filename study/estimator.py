"""One estimator for every outcome, used by the simulation and by the real analysis.

The unit of randomisation is the reviewer, but several reviewers judge the same draft.
Rows therefore depend on each other in two ways. The standard error adds the variation
between reviewers and the variation between drafts (two-way clustering), so the result
speaks about more reviewers *and* more drafts like these, not only about this sample.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

DRAFT_DF = 14  # sixteen drafts in two sets, one mean removed per set


def _weights(flags, second_set, baseline):
    """OLS weights that turn reviewer means into the adjusted arm effect."""
    n = baseline.shape[-1]
    lead = baseline.shape[:-1]
    x = np.stack([
        np.ones(lead + (n,)),
        np.broadcast_to(np.where(np.asarray(second_set) == 1, 1.0, -1.0), lead + (n,)),
        np.broadcast_to(np.asarray(flags, float), lead + (n,)),
        baseline - baseline.mean(-1, keepdims=True),
    ], axis=-1)
    inv = np.linalg.pinv(np.swapaxes(x, -1, -2) @ x)
    return x, inv @ np.swapaxes(x, -1, -2)


def effect(parts, flags, second_set, baseline):
    """Adjusted difference, flags minus control, in block 2.

    ``parts`` is a list of ``(y, share)``. ``y`` has shape (..., reviewers, drafts) and is
    summed over drafts and parts. ``share`` says how a common effect is spread over the
    drafts: by number of seeded errors for missed errors, evenly otherwise. Returns the
    estimate, its two-way clustered standard error and the degrees of freedom.
    """
    flags, second_set = np.asarray(flags), np.asarray(second_set)
    baseline = np.asarray(baseline, float)
    x, w = _weights(flags, second_set, baseline)
    arm_w = w[..., 2, :]
    n = flags.shape[0]
    estimate, resid = 0.0, 0.0
    for y, share in parts:
        y = np.asarray(y, float)
        share = np.asarray(share, float) / np.sum(share)
        total = y.sum(-1)
        beta = np.einsum("...pr,...r->...p", w, total)
        estimate = estimate + beta[..., 2]
        fitted_common = (np.einsum("...rp,...p->...r", x[..., 2:], beta[..., 2:]))
        u = y - fitted_common[..., None] * share
        for s in (1, 2):
            rows = second_set == s
            u[..., rows, :] -= u[..., rows, :].mean(-2, keepdims=True)
        resid = resid + u
    score = arm_w[..., None] * resid
    drafts = np.concatenate([score[..., second_set == s, :].sum(-2) for s in (1, 2)], -1)
    by_reviewer = (score.sum(-1) ** 2).sum(-1) * n / (n - 4)
    by_draft = (drafts ** 2).sum(-1) * 16 / DRAFT_DF
    both = (score ** 2).sum((-1, -2))
    variance = np.maximum(by_reviewer + by_draft - both, np.maximum(by_reviewer, by_draft))
    return estimate, np.sqrt(variance), min(n - 4, DRAFT_DF)


def interval(est, se, df, level=0.95):
    q = stats.t.ppf(0.5 + level / 2, df)
    return est - q * se, est + q * se
