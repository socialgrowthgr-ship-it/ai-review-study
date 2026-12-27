"""Fixed design constants and the balanced assignment.

Block 1 is the same for everyone: review without flags. Block 2 is randomised: the
same kind of review with the tool's flags hidden (control) or shown (flags). Nobody
moves from flagged to unflagged review, so a habit learned from the flags cannot leak
into the comparison condition.
"""
from __future__ import annotations

import random

ARMS = ("control", "flags")

# Seeded errors in each of the eight drafts of a set. Two drafts are clean, so a
# reviewer cannot assume that something is always wrong.
ERRORS_PER_DRAFT = (0, 0, 1, 2, 3, 3, 4, 5)
# Flags on passages with nothing wrong in them. Both clean drafts carry one.
FALSE_FLAGS_PER_DRAFT = (1, 1, 0, 1, 0, 1, 1, 1)
# Three flag masks. Mask m hides one third of the errors from the tool, and every
# error is a blind spot under exactly one mask.
MASKS = 3

DRAFTS_PER_SET = len(ERRORS_PER_DRAFT)
CLEAN_DRAFTS = tuple(i for i, k in enumerate(ERRORS_PER_DRAFT) if k == 0)
ERRORS_PER_SET = sum(ERRORS_PER_DRAFT)
BLIND_SPOTS_PER_SET = ERRORS_PER_SET // MASKS
FLAGGED_PER_SET = ERRORS_PER_SET - BLIND_SPOTS_PER_SET
TOOL_RECALL = FLAGGED_PER_SET / ERRORS_PER_SET
TOOL_PRECISION = FLAGGED_PER_SET / (FLAGGED_PER_SET + sum(FALSE_FLAGS_PER_DRAFT))

# arm x draft set used in block 2 x flag mask
CELLS = tuple((arm, s, m) for arm in ARMS for s in (1, 2) for m in range(MASKS))


def draft_of_error():
    """Draft index of each of the seeded errors in a set."""
    return [d for d, k in enumerate(ERRORS_PER_DRAFT) for _ in range(k)]


def is_flagged(error_index: int, mask: int) -> bool:
    """Would the tool flag this error under this mask? Defined for both arms."""
    return error_index % MASKS != mask


def assign(n_reviewers: int, seed: int) -> list[dict]:
    """Randomise reviewers to the twelve cells in shuffled blocks of twelve.

    Returns one row per reviewer x draft. Control reviewers get a mask too. They never
    see it, but it defines the matching errors for the blind-spot comparison.
    """
    if n_reviewers <= 0 or n_reviewers % len(CELLS):
        raise ValueError(f"n_reviewers must be a positive multiple of {len(CELLS)}")
    rng = random.Random(seed)
    order: list[tuple] = []
    for _ in range(n_reviewers // len(CELLS)):
        cells = list(CELLS)
        rng.shuffle(cells)
        order.extend(cells)

    rows = []
    for r, (arm, second_set, mask) in enumerate(order, start=1):
        for block, draft_set in ((1, 3 - second_set), (2, second_set)):
            drafts = list(range(DRAFTS_PER_SET))
            rng.shuffle(drafts)
            for position, d in enumerate(drafts, start=1):
                rows.append({
                    "reviewer_id": f"R{r:03d}", "arm": arm, "mask": mask, "block": block,
                    "position": position, "draft_id": f"S{draft_set}-D{d + 1}",
                    "flags_shown": int(arm == "flags" and block == 2),
                })
    return rows


assert ERRORS_PER_SET % MASKS == 0
assert len(FALSE_FLAGS_PER_DRAFT) == DRAFTS_PER_SET
