# test_bayes.py
# Unit tests for bayes.py. The expected values were worked out by hand.
# Run with:  python -m unittest test_bayes

import unittest

import bayes


class TestJoint(unittest.TestCase):

    def test_four_parts_add_to_one(self):
        joint = bayes.joint_probabilities(0.1, 0.9, 0.8)
        total = joint["TP"] + joint["FN"] + joint["FP"] + joint["TN"]
        self.assertAlmostEqual(total, 1.0)

    def test_values(self):
        joint = bayes.joint_probabilities(0.1, 0.9, 0.8)
        self.assertAlmostEqual(joint["TP"], 0.09)
        self.assertAlmostEqual(joint["FN"], 0.01)
        self.assertAlmostEqual(joint["FP"], 0.18)
        self.assertAlmostEqual(joint["TN"], 0.72)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            bayes.joint_probabilities(1.5, 0.9, 0.8)
        with self.assertRaises(ValueError):
            bayes.joint_probabilities(0.1, -0.1, 0.8)


class TestTotalProbability(unittest.TestCase):

    def test_positive(self):
        # 0.9 * 0.1 + 0.2 * 0.9 = 0.27
        value = bayes.probability_positive(0.1, 0.9, 0.8)
        self.assertAlmostEqual(value, 0.27)

    def test_positive_and_negative_add_to_one(self):
        positive = bayes.probability_positive(0.004, 0.951, 0.979)
        negative = bayes.probability_negative(0.004, 0.951, 0.979)
        self.assertAlmostEqual(positive + negative, 1.0)


class TestPosterior(unittest.TestCase):

    def test_simple(self):
        # 0.09 / 0.27 = 1/3
        value = bayes.posterior_positive(0.1, 0.9, 0.8)
        self.assertAlmostEqual(value, 1 / 3)

    def test_negative(self):
        # 0.72 / 0.73
        value = bayes.posterior_negative(0.1, 0.9, 0.8)
        self.assertAlmostEqual(value, 0.72 / 0.73)

    def test_routine_screening(self):
        # 0.003804 / (0.003804 + 0.020916) = 0.15388...
        value = bayes.posterior_positive(0.004, 0.951, 0.979)
        self.assertAlmostEqual(value, 0.1539, places=4)

    def test_outbreak(self):
        # 0.23775 / (0.23775 + 0.01575) = 0.93787...
        value = bayes.posterior_positive(0.25, 0.951, 0.979)
        self.assertAlmostEqual(value, 0.9379, places=4)

    def test_perfect_test(self):
        value = bayes.posterior_positive(0.01, 1.0, 1.0)
        self.assertAlmostEqual(value, 1.0)

    def test_useless_test_gives_back_the_prior(self):
        # A test that is positive half the time for everything tells nothing.
        value = bayes.posterior_positive(0.2, 0.5, 0.5)
        self.assertAlmostEqual(value, 0.2)

    def test_no_positive_possible(self):
        value = bayes.posterior_positive(0.0, 0.9, 1.0)
        self.assertIsNone(value)

    def test_higher_prevalence_gives_higher_posterior(self):
        low = bayes.posterior_positive(0.01, 0.95, 0.98)
        high = bayes.posterior_positive(0.20, 0.95, 0.98)
        self.assertLess(low, high)


class TestBatchCounts(unittest.TestCase):

    def test_exact_counts(self):
        counts = bayes.batch_counts(0.1, 0.9, 0.8, 1000)
        self.assertEqual(counts, {"TP": 90, "FN": 10, "FP": 180, "TN": 720})

    def test_always_adds_to_total(self):
        prevalences = [0.001, 0.004, 0.037, 0.25, 0.5, 0.999]
        for prevalence in prevalences:
            counts = bayes.batch_counts(prevalence, 0.951, 0.979, 1000)
            total = (counts["TP"] + counts["FN"] + counts["FP"]
                     + counts["TN"])
            self.assertEqual(total, 1000)

    def test_routine_screening_counts(self):
        # Exact values: TP 3.804, FN 0.196, FP 20.916, TN 975.084
        counts = bayes.batch_counts(0.004, 0.951, 0.979, 1000)
        self.assertEqual(counts, {"TP": 4, "FN": 0, "FP": 21, "TN": 975})


class TestSecondTest(unittest.TestCase):

    def test_first_step_matches_single_test(self):
        first, second = bayes.second_test(0.004, 0.951, 0.979, 0.951, 0.979)
        single = bayes.posterior_positive(0.004, 0.951, 0.979)
        self.assertAlmostEqual(first, single)

    def test_second_positive_raises_belief(self):
        first, second = bayes.second_test(0.004, 0.951, 0.979, 0.951, 0.979)
        self.assertGreater(second, first)
        # 0.15388 * 0.951 / (0.15388 * 0.951 + 0.84612 * 0.021) = 0.8917...
        self.assertAlmostEqual(second, 0.8917, places=4)

    def test_same_as_one_combined_update(self):
        # Two independent positives: multiply the likelihoods.
        first, second = bayes.second_test(0.1, 0.9, 0.8, 0.9, 0.8)
        combined = (0.1 * 0.9 * 0.9) / (0.1 * 0.9 * 0.9 + 0.9 * 0.2 * 0.2)
        self.assertAlmostEqual(second, combined)


class TestCurve(unittest.TestCase):

    def test_curve_goes_up(self):
        xs, ys = bayes.posterior_curve(0.951, 0.979)
        self.assertEqual(len(xs), len(ys))
        for i in range(1, len(ys)):
            self.assertGreaterEqual(ys[i], ys[i - 1])
        self.assertAlmostEqual(ys[-1], 1.0)


if __name__ == "__main__":
    unittest.main()
