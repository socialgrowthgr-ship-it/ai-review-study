"""Planning simulation for a proposed trailer-editing pilot. All scores are invented."""

import argparse
from itertools import combinations
from random import Random
from statistics import mean, stdev
from typing import NamedTuple

N = 12
CREATORS = range(N)
BRIEFS = range(4)
SHOTS, CONCEPT = 0, 1
CALIBRATION = ("C1", "C2", "C3", "C4")
EVALUATION = ("E1", "E2", "E3", "E4")
SCENARIOS = (("Persists", 1), ("Disappears", 0), ("Reverses", -1))
DEFAULT_SEED = 20261227
DEFAULT_TRIALS = 5000


class Decision(NamedTuple):
    fixed: int
    personal: tuple


class Result(NamedTuple):
    estimate: float
    expected_gain: float
    personal_regret: float
    fixed_regret: float


def calibration_design(rng):
    """Two independent halves. Each creator edits one concept and one shot list per half."""
    rows = [[] for _ in CREATORS]
    for _ in range(2):
        first = [1, 0] * (N // 2)
        rng.shuffle(first)
        for row, stage in zip(rows, first):
            row.extend([stage, 1 - stage])
    return rows


def evaluation_design(rng):
    """1 assigns the personal rule, 0 the fixed rule. Equal margins in both directions."""
    schedules = list(combinations(BRIEFS, 2)) * 2
    rng.shuffle(schedules)
    return [[int(b in pair) for b in BRIEFS] for pair in schedules]


def learn(design, scores, columns=BRIEFS):
    """Learn only from observed calibration scores, in integer sums of three ratings."""
    # Equal counts by stage for each creator make a difference in sums sufficient.
    gaps = [sum((2 * design[i][b] - 1) * scores[i][b] for b in columns)
            for i in CREATORS]
    fixed = int(sum(gaps) >= 0)
    return Decision(fixed, tuple(int(g > 0) if g else fixed for g in gaps))


def contrast(design, scores):
    """The pilot could compute this from its 48 observed holdout scores alone."""
    # 2 scores per rule per creator, each stored as a sum of 3 individual ratings.
    return sum((2 * design[i][b] - 1) * scores[i][b]
               for i in CREATORS for b in BRIEFS) / (N * 2 * 3)


def noise(rng):
    """Draw all disturbances before looking at which rule will be assigned."""
    # One common brief intercept per column, one creator-brief intercept per cell.
    level = [rng.randint(-4, 4) for _ in BRIEFS]
    task = [-2, 0, 0, 2]
    rng.shuffle(task)

    def stage_error():
        # One model-output shock shared by all judges, then three independent errors.
        return 3 * rng.randint(-6, 6) + sum(rng.randint(-6, 6) for _ in range(3))

    cells = [[(level[b] + rng.randint(-3, 3), (stage_error(), stage_error()))
              for b in BRIEFS] for _ in CREATORS]
    return task, cells


def evaluate(choice, assignment, ability, speciality, draws, persistence):
    """Choose stages without the oracle. The simulated world also knows expected scores."""
    task, cells = draws
    observed = [[] for _ in CREATORS]
    expected_gain = personal_loss = fixed_loss = 0
    for i, row in enumerate(observed):
        for b in BRIEFS:
            base, errors = cells[i][b]
            gap = 2 + persistence * speciality[i] + task[b]  # concept minus shots
            stage = choice.personal[i] if assignment[i][b] else choice.fixed
            level = 60 + ability[i] + base
            row.append(3 * (level + (2 * stage - 1) * (gap // 2)) + errors[stage])

            # Diagnostic only. No realised judge or model noise enters the benchmark.
            expected_gain += gap * (choice.personal[i] - choice.fixed)
            personal_loss += max(0, gap) - gap * choice.personal[i]
            fixed_loss += max(0, gap) - gap * choice.fixed
    n = N * len(BRIEFS)
    return Result(contrast(assignment, observed), expected_gain / n,
                  personal_loss / n, fixed_loss / n)


def simulate(rng):
    ability = [rng.randint(-5, 5) for _ in CREATORS]
    speciality = [-8, -4, -2, 2, 4, 8] * 2
    rng.shuffle(speciality)
    calibration = calibration_design(rng)
    task, cells = noise(rng)
    observed = [[] for _ in CREATORS]
    for i, row in enumerate(observed):
        for b in BRIEFS:
            stage = calibration[i][b]
            base, errors = cells[i][b]
            gap = 2 + speciality[i] + task[b]
            row.append(3 * (60 + ability[i] + base + (2 * stage - 1) * (gap // 2))
                       + errors[stage])

    # The complete decision is frozen before generating any evaluation observations.
    choice = learn(calibration, observed)
    left = learn(calibration, observed, (0, 1))
    right = learn(calibration, observed, (2, 3))
    disagreement = sum(x != choice.fixed for x in choice.personal) / N
    instability = sum(a != b for a, b in zip(left.personal, right.personal)) / N
    assignment = evaluation_design(rng)
    draws = noise(rng)
    # Same calibration, assignment and evaluation shocks in all three worlds.
    results = [evaluate(choice, assignment, ability, speciality, draws, p)
               for _, p in SCENARIOS]
    return disagreement, instability, results


def report(trials=DEFAULT_TRIALS, seed=DEFAULT_SEED):
    if trials < 2:
        raise ValueError("use at least two trials")
    rng = Random(seed)
    disagreements, changes, results = zip(*(simulate(rng) for _ in range(trials)))
    lines = [
        f"Simulated pilots only · {trials:,} runs · seed {seed}",
        "",
        f"Personal and fixed stage differ for {mean(disagreements):.1%} of creators.",
        f"Stage changes between calibration halves for {mean(changes):.1%} of creators.",
        "",
        "| Creator advantage | Mean estimate | Mean expected gain | SD | "
        "Positive estimates | Personal regret | Fixed regret |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for (name, _), group in zip(SCENARIOS, zip(*results)):
        est, gain, personal, fixed = zip(*group)
        lines.append(f"| {name} | {mean(est):+.3f} | {mean(gain):+.3f} | "
                     f"{stdev(est):.3f} | {mean(e > 0 for e in est):.1%} | "
                     f"{mean(personal):.3f} | {mean(fixed):.3f} |")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=DEFAULT_TRIALS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    print(report(args.trials, args.seed))
