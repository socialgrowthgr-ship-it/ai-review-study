"""Simulated reviewers. Every number in ``World`` is an assumption, not a finding."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .design import (CELLS, CLEAN_DRAFTS, DRAFTS_PER_SET, ERRORS_PER_DRAFT, ERRORS_PER_SET,
                     draft_of_error, is_flagged)
from .estimator import effect, interval

KIND = np.array(ERRORS_PER_DRAFT, float)
EVEN = np.ones(DRAFTS_PER_SET)
ERROR_DRAFT = np.array(draft_of_error())
TO_DRAFT = np.eye(DRAFTS_PER_SET)[ERROR_DRAFT]  # errors x drafts


@dataclass(frozen=True)
class World:
    """Probabilities are for an average reviewer on an average error or clean draft.

    Times are medians. Simulated times are skewed, so their means are higher by
    ``mean_time_factor``. The analysis and the time margin use means.
    """
    miss_control: float = 0.45
    miss_flagged: float = 0.45        # flags arm, errors the tool points at
    miss_blind_spot: float = 0.45     # flags arm, errors the tool overlooks
    introduced_control: float = 0.10  # new errors a reviewer adds, per draft
    introduced_flags: float = 0.10
    reject_clean_control: float = 0.10
    reject_clean_flags: float = 0.10
    seconds: float = 300.0            # median, per draft
    extra_seconds: float = 0.0        # flags arm, added to the median, per draft
    sd_reviewer: float = 0.5          # logit scale
    sd_reviewer_arm: float = 0.3
    sd_error: float = 0.8
    sd_draft_arm: float = 0.25        # the flags help more on some drafts than others
    sd_time_reviewer: float = 0.30    # log scale
    sd_time_reviewer_block: float = 0.12
    sd_time_draft: float = 0.30
    sd_time_noise: float = 0.35

    @property
    def mean_time_factor(self) -> float:
        """Mean of the log-normal time multiplier, whose median is 1."""
        sds = (self.sd_time_reviewer, self.sd_time_reviewer_block, self.sd_time_draft, self.sd_time_noise)
        return float(np.exp(sum(s * s for s in sds) / 2))

    @property
    def mean_extra_seconds(self) -> float:
        return self.extra_seconds * self.mean_time_factor


def _logit(p):
    return np.log(p / (1 - p))


def _expit(x):
    return 1 / (1 + np.exp(-x))


def draw(world: World, cells, sims: int, rng):
    """Outcome arrays with shape (sims, reviewers, drafts) for both blocks."""
    n = len(cells)
    flags = np.array([c[0] == "flags" for c in cells])
    second = np.array([c[1] for c in cells])
    mask = np.array([c[2] for c in cells])
    pointed = np.array([[is_flagged(e, m) for e in range(ERRORS_PER_SET)] for m in mask])

    ability = rng.normal(0, world.sd_reviewer, (sims, n, 1))
    slope = rng.normal(0, world.sd_reviewer_arm, (sims, n, 1))
    hard = rng.normal(0, world.sd_error, (sims, 2, ERRORS_PER_SET))
    draft_arm = rng.normal(0, world.sd_draft_arm, (sims, 2, DRAFTS_PER_SET))
    pace = rng.normal(0, world.sd_time_reviewer, (sims, n, 1))
    length = rng.normal(0, world.sd_time_draft, (sims, 2, DRAFTS_PER_SET))

    out = {"flags": flags, "second": second, "pointed": pointed}
    for block in (1, 2):
        sets = (second if block == 2 else 3 - second) - 1
        treated = flags[:, None] if block == 2 else np.zeros((n, 1), bool)
        base = np.where(treated, np.where(pointed, _logit(world.miss_flagged),
                                          _logit(world.miss_blind_spot)), _logit(world.miss_control))
        eta = base + hard[:, sets] + ability + treated * (slope + draft_arm[:, sets][..., ERROR_DRAFT])
        missed = rng.random(eta.shape) < _expit(eta)
        rate = np.where(treated, world.introduced_flags, world.introduced_control)
        added = rng.poisson(np.broadcast_to(rate * np.exp(0.3 * ability), (sims, n, DRAFTS_PER_SET)))
        p_reject = np.where(treated, world.reject_clean_flags, world.reject_clean_control)
        rejected = rng.random((sims, n, len(CLEAN_DRAFTS))) < _expit(_logit(p_reject) + 0.5 * ability)
        log_t = (length[:, sets] + pace + rng.normal(0, world.sd_time_reviewer_block, (sims, n, 1))
                 + rng.normal(0, world.sd_time_noise, (sims, n, DRAFTS_PER_SET)))
        seconds = (world.seconds + treated * world.extra_seconds) * np.exp(log_t)
        out[block] = {"missed": missed, "added": added, "rejected": rejected, "seconds": seconds}
    return out


def outcomes(d):
    """The four estimates the protocol names, from drawn or real arrays."""
    b1, b2 = d[1], d[2]
    f, s = d["flags"], d["second"]
    base_miss = b1["missed"].mean(-1)
    base_defects = ((b1["missed"] @ TO_DRAFT).sum(-1) + b1["added"].sum(-1)) / DRAFTS_PER_SET
    missed = b2["missed"] @ TO_DRAFT / DRAFTS_PER_SET
    blind = ~d["pointed"]
    k = blind.sum(-1)[0]
    clean = np.zeros(b2["added"].shape)
    clean[..., list(CLEAN_DRAFTS)] = b2["rejected"] / len(CLEAN_DRAFTS)
    clean_share = np.isin(np.arange(DRAFTS_PER_SET), CLEAN_DRAFTS).astype(float)
    return {
        "defects_per_draft": effect([(missed, KIND), (b2["added"] / DRAFTS_PER_SET, EVEN)],
                                    f, s, base_defects),
        "missed_blind_spots": effect([((b2["missed"] & blind) @ TO_DRAFT / k, KIND)], f, s, base_miss),
        "seconds_per_draft": effect([(b2["seconds"] / DRAFTS_PER_SET, EVEN)], f, s,
                                    b1["seconds"].mean(-1)),
        "clean_drafts_rejected": effect([(clean, clean_share)], f, s, base_defects),
    }


def operating_characteristics(world: World, n: int, sims: int, seed: int, margin: float):
    cells = list(CELLS) * (n // len(CELLS))
    d = draw(world, cells, sims, np.random.default_rng(seed))
    res = outcomes(d)
    ci = {k: interval(*v) for k, v in res.items()}
    half = {k: float(np.median((hi - lo) / 2)) for k, (lo, hi) in ci.items()}
    f = d["flags"]
    b2 = d[2]
    defects = (b2["missed"].sum(-1) + b2["added"].sum(-1)) / DRAFTS_PER_SET

    def r(a):
        return round(float(a), 3)

    return {
        "reviewers": n,
        "defects_control": r(defects[:, ~f].mean()), "defects_flags": r(defects[:, f].mean()),
        "p_fewer_defects": r((ci["defects_per_draft"][1] < 0).mean()),
        "p_more_blind_spot_misses": r((ci["missed_blind_spots"][0] > 0).mean()),
        "p_time_within_margin": r((ci["seconds_per_draft"][1] < margin).mean()),
        "p_time_not_significant": r(((ci["seconds_per_draft"][0] < 0) & (ci["seconds_per_draft"][1] > 0)).mean()),
        "halfwidth_defects": r(half["defects_per_draft"]),
        "halfwidth_blind_spots": r(half["missed_blind_spots"]),
        "halfwidth_seconds": round(half["seconds_per_draft"], 1),
        "halfwidth_clean_rejected": r(half["clean_drafts_rejected"]),
    }

