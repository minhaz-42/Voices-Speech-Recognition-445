"""Tests for support/stats.py: every expected value is worked out by hand in the docstring."""

import unittest

from support import stats


def clips(n):
    """``n`` true labels alternating between two phrases."""
    return ["P01" if i % 2 else "P02" for i in range(n)]


def wrong(label):
    """A phrase that is not ``label``."""
    return "P99" if label != "P99" else "P98"


class TestMcNemar(unittest.TestCase):
    def test_b1_c9(self):
        """20 clips: A alone is right on 1, B alone is right on 9, both right on the other 10.

        Exact two-sided p = 2 × P(X ≤ 1) for X ~ Binomial(10, 0.5)
                          = 2 × (C(10,0) + C(10,1)) / 2¹⁰ = 2 × (1 + 10) / 1024 = 22/1024 = 0.021484375.
        """
        y = clips(20)
        a = [y[i] if i < 1 or i >= 10 else wrong(y[i]) for i in range(20)]   # wrong on clips 1..9
        b = [y[i] if i >= 1 else wrong(y[i]) for i in range(20)]             # wrong on clip 0
        r = stats.mcnemar_test(y, a, b)
        self.assertEqual((r["n"], r["b"], r["c"]), (20, 1, 9))
        self.assertAlmostEqual(r["p_value"], 0.021484375, places=12)
        self.assertEqual(r["better"], "B")

    def test_identical_predictions(self):
        """The same predictions: no clip separates the models, b = c = 0, p = 1, a tie."""
        y = clips(8)
        a = [y[0], wrong(y[1])] + y[2:]
        r = stats.mcnemar_test(y, a, list(a))
        self.assertEqual((r["b"], r["c"], r["p_value"], r["better"]), (0, 0, 1.0, "tie"))

    def test_a_better_and_symmetry(self):
        """b = 3, c = 0: p = 2 × (1/2)³ = 0.25; swapping the models gives the same p and 'B'."""
        y = clips(6)
        a = list(y)
        b = [wrong(v) for v in y[:3]] + y[3:]
        r = stats.mcnemar_test(y, a, b)
        self.assertEqual((r["b"], r["c"], r["better"]), (3, 0, "A"))
        self.assertAlmostEqual(r["p_value"], 0.25, places=12)
        swapped = stats.mcnemar_test(y, b, a)
        self.assertAlmostEqual(swapped["p_value"], 0.25, places=12)
        self.assertEqual(swapped["better"], "B")

    def test_bad_input_raises(self):
        with self.assertRaises(ValueError):
            stats.mcnemar_test(["P01"], ["P01"], ["P01", "P02"])
        with self.assertRaises(ValueError):
            stats.mcnemar_test([], [], [])


class TestWilcoxon(unittest.TestCase):
    B = [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.80]
    A = [b + 0.01 * (i + 1) for i, b in enumerate(B)]

    def test_a_better_on_every_speaker(self):
        """10 speakers, A better by 0.01, 0.02, …, 0.10: all differences are positive and distinct.

        The negative ranks sum to 0, so the statistic is 0. Of the 2¹⁰ equally likely sign
        patterns only "all positive" and "all negative" are this extreme:
        exact two-sided p = 2 / 2¹⁰ = 0.001953125. The median difference is (0.05 + 0.06)/2 = 0.055.
        """
        r = stats.wilcoxon_speakers(self.A, self.B)
        self.assertEqual(r["n"], 10)
        self.assertEqual(r["statistic"], 0.0)
        self.assertAlmostEqual(r["p_value"], 0.001953125, places=12)
        self.assertAlmostEqual(r["median_difference"], 0.055, places=9)

    def test_dicts_are_paired_by_speaker(self):
        """Dicts in a different speaker order give the same result as aligned lists."""
        speakers = [f"S{i:02d}" for i in range(10)]
        a = dict(zip(speakers, self.A))
        b = dict(zip(reversed(speakers), reversed(self.B)))
        self.assertEqual(stats.wilcoxon_speakers(a, b), stats.wilcoxon_speakers(self.A, self.B))

    def test_mismatched_speakers_raise(self):
        with self.assertRaises(ValueError):
            stats.wilcoxon_speakers({"S1": 0.5, "S2": 0.6}, {"S1": 0.5, "S3": 0.6})
        with self.assertRaises(ValueError):
            stats.wilcoxon_speakers([0.5, 0.6], [0.5])
        with self.assertRaises(ValueError):
            stats.wilcoxon_speakers([], [])
        with self.assertRaises(ValueError):
            stats.wilcoxon_speakers({"S1": 0.5}, [0.5])

    def test_equal_models(self):
        """No speaker differs: the test is undefined, reported as statistic 0 and p = 1."""
        r = stats.wilcoxon_speakers(self.B, self.B)
        self.assertEqual((r["statistic"], r["p_value"], r["median_difference"]), (0.0, 1.0, 0.0))


class TestMannWhitney(unittest.TestCase):
    def test_complete_separation_two_sided(self):
        """a = [0.1, 0.2, 0.3], b = [0.4, 0.5, 0.6]: no value of a exceeds any of b, so U = 0.

        There are C(6, 3) = 20 equally likely ways to choose which three values belong to a;
        only the two extreme ones (a lowest, a highest) are this far apart: p = 2/20 = 0.1.
        """
        r = stats.mannwhitney_speakers([0.1, 0.2, 0.3], [0.4, 0.5, 0.6])
        self.assertEqual((r["n_a"], r["n_b"], r["statistic"], r["alternative"]), (3, 3, 0.0, "two-sided"))
        self.assertAlmostEqual(r["p_value"], 0.1, places=12)
        self.assertAlmostEqual(r["median_a"], 0.2)
        self.assertAlmostEqual(r["median_b"], 0.5)

    def test_one_sided_greater(self):
        """Groups swapped, alternative "greater": every value of a exceeds every value of b,
        U = 3 × 3 = 9, and only 1 of the 20 arrangements is this extreme: p = 1/20 = 0.05."""
        r = stats.mannwhitney_speakers([0.4, 0.5, 0.6], [0.1, 0.2, 0.3], alternative="greater")
        self.assertEqual(r["statistic"], 9.0)
        self.assertAlmostEqual(r["p_value"], 0.05, places=12)

    def test_dicts_and_unequal_groups(self):
        """Dicts work like lists; a = 2 values, b = 3 values, all of a above b:
        U = 6, one of C(5, 2) = 10 arrangements, one-sided p = 0.1."""
        r = stats.mannwhitney_speakers({"x": 0.9, "y": 0.8}, {"p": 0.1, "q": 0.2, "r": 0.3}, "greater")
        self.assertEqual((r["n_a"], r["n_b"], r["statistic"]), (2, 3, 6.0))
        self.assertAlmostEqual(r["p_value"], 0.1, places=12)

    def test_bad_input_raises(self):
        with self.assertRaises(ValueError):
            stats.mannwhitney_speakers([], [0.1])
        with self.assertRaises(ValueError):
            stats.mannwhitney_speakers([0.1], [0.2], alternative="bigger")


class TestBootstrap(unittest.TestCase):
    def test_all_correct(self):
        """Every clip right: every resample is all right too, so the interval is (1, 1)."""
        y = clips(50)
        r = stats.bootstrap_accuracy_ci(y, y)
        self.assertEqual((r["accuracy"], r["ci_low"], r["ci_high"]), (1.0, 1.0, 1.0))
        self.assertEqual((r["n"], r["n_boot"], r["confidence"]), (50, 10_000, 0.95))

    def test_interval_contains_accuracy_and_is_repeatable(self):
        """70 of 100 clips right: accuracy 0.7 lies inside the interval; the standard error is
        √(0.7 × 0.3 / 100) ≈ 0.046, so the 95% interval is about 0.61 to 0.79."""
        y = clips(100)
        p = [v if i < 70 else wrong(v) for i, v in enumerate(y)]
        r = stats.bootstrap_accuracy_ci(y, p)
        self.assertAlmostEqual(r["accuracy"], 0.7)
        self.assertLessEqual(r["ci_low"], 0.7)
        self.assertGreaterEqual(r["ci_high"], 0.7)
        self.assertAlmostEqual(r["ci_low"], 0.61, delta=0.02)
        self.assertAlmostEqual(r["ci_high"], 0.79, delta=0.02)
        self.assertEqual(r, stats.bootstrap_accuracy_ci(y, p))
        self.assertNotEqual(r, stats.bootstrap_accuracy_ci(y, p, seed=7, n_boot=999))

    def test_narrower_with_lower_confidence(self):
        y = clips(100)
        p = [v if i < 70 else wrong(v) for i, v in enumerate(y)]
        wide = stats.bootstrap_accuracy_ci(y, p, confidence=0.95)
        narrow = stats.bootstrap_accuracy_ci(y, p, confidence=0.5)
        self.assertLess(narrow["ci_high"] - narrow["ci_low"], wide["ci_high"] - wide["ci_low"])

    def test_bad_input_raises(self):
        with self.assertRaises(ValueError):
            stats.bootstrap_accuracy_ci(["P01", "P02"], ["P01"])
        with self.assertRaises(ValueError):
            stats.bootstrap_accuracy_ci([], [])
        with self.assertRaises(ValueError):
            stats.bootstrap_accuracy_ci(["P01"], ["P01"], confidence=1.5)
        with self.assertRaises(ValueError):
            stats.bootstrap_accuracy_ci(["P01"], ["P01"], n_boot=0)


if __name__ == "__main__":
    unittest.main()
