"""Small deterministic tests for the planning example."""

import itertools
from random import Random
from statistics import mean
import unittest

import trailer_plan as plan


class CheckPlanningModel(unittest.TestCase):
    def test_briefs_do_not_overlap(self):
        self.assertEqual(len(set(plan.CALIBRATION + plan.EVALUATION)), 8)

    def test_two_balanced_calibration_halves(self):
        for seed in range(50):
            rows = plan.calibration_design(Random(seed))
            self.assertEqual([sum(c) for c in zip(*rows)], [6] * 4)
            self.assertTrue(all(sum(r[:2]) == sum(r[2:]) == 1 for r in rows))

    def test_randomised_holdout_covers_each_schedule_twice(self):
        expected = sorted(list(itertools.combinations(range(4), 2)) * 2)
        for seed in range(50):
            rows = plan.evaluation_design(Random(seed))
            self.assertEqual([sum(c) for c in zip(*rows)], [6] * 4)
            self.assertEqual(sorted(tuple(i for i, x in enumerate(r) if x)
                                    for r in rows), expected)

    def test_learn_from_only_the_specified_columns_with_ties(self):
        rows = [[1, 0, 0, 1]] * 12
        raw = [[117, 120, 81, 180]] * 10 + [[123, 120, 81, 180], [120] * 4]
        decision = plan.learn(rows, raw, (0, 1))
        self.assertEqual(decision.fixed, plan.SHOTS)
        self.assertEqual(decision.personal, (0,) * 10 + (1, 0))
        self.assertEqual(plan.learn(rows, raw).fixed, plan.CONCEPT)
        tied = plan.learn(rows, [[180] * 4] * 12)
        self.assertEqual(tied, plan.Decision(plan.CONCEPT, (1,) * 12))

    def test_contrast_in_points_cancels_creator_and_brief_levels(self):
        rows = plan.evaluation_design(Random(7))
        scores = [[3 * (50 + i + b + 4 * x) for b, x in enumerate(row)]
                  for i, row in enumerate(rows)]
        self.assertEqual(plan.contrast(rows, scores), 4)

    def test_oracle_and_contrast_on_a_known_world(self):
        # Concept leads by six points for the first half, shots by two for the rest.
        draws = ([0] * 4, [[(0, (0, 0))] * 4] * 12)
        choice = plan.Decision(1, (1,) * 6 + (0,) * 6)
        args = (choice, plan.evaluation_design(Random(9)),
                [0] * 12, [4] * 6 + [-4] * 6, draws)
        self.assertEqual(plan.evaluate(*args, 1), plan.Result(1, 1, 0, 1))
        self.assertEqual(plan.evaluate(*args, 0), plan.Result(-1, -1, 1, 0))
        self.assertEqual(plan.evaluate(*args, -1), plan.Result(-3, -3, 4, 1))

    def test_equal_rules_have_zero_expected_gain_even_with_different_noise(self):
        rng = Random(23)
        same = plan.Decision(0, (0,) * 12)
        result = plan.evaluate(same, plan.evaluation_design(rng), [0] * 12,
                               [-4, 4] * 6, plan.noise(rng), 1)
        self.assertEqual(result.expected_gain, 0)
        self.assertEqual(result.personal_regret, result.fixed_regret)

    def test_diagnostics_cannot_replace_the_randomised_estimate(self):
        rng = Random(27)
        runs = [plan.simulate(rng) for _ in range(400)]
        for disagreement, changed, results in runs:
            self.assertTrue(0 <= disagreement <= 1 and 0 <= changed <= 1)
            for x in results:
                self.assertGreaterEqual(min(x.fixed_regret, x.personal_regret), 0)
                self.assertAlmostEqual(x.fixed_regret - x.personal_regret, x.expected_gain)
        for group in zip(*(row[2] for row in runs)):
            self.assertLess(abs(mean(x.estimate - x.expected_gain for x in group)), .25)

    def test_report_repeats_and_rejects_one_trial(self):
        self.assertEqual(plan.report(20, 1), plan.report(20, 1))
        with self.assertRaises(ValueError):
            plan.report(1)


if __name__ == "__main__":
    unittest.main()
