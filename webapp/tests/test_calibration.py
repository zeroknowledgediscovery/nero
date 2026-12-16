import unittest

import numpy as np

from calibration import (calibrate_99sp, calibration_split, predict_class,
                         validate_calibration)


class CalibrationTests(unittest.TestCase):
    def test_exact_empirical_specificity_and_sensitivity(self):
        h = np.linspace(0.0, 0.99, 100)
        a = np.array([0.1, 0.98, 0.981, 0.99, 1.0])
        cal = calibrate_99sp(np.r_[h, a], np.r_[np.zeros(len(h)), np.ones(len(a))])
        self.assertAlmostEqual(cal["threshold"], .98)
        self.assertEqual(cal["false_positives"], 1)
        self.assertAlmostEqual(cal["specificity"], .99)
        self.assertAlmostEqual(cal["sensitivity"], .6)
        self.assertEqual(predict_class(cal["threshold"], cal), "Human")
        self.assertEqual(predict_class(np.nextafter(cal["threshold"], 1), cal), "AI-generated")
        self.assertEqual(validate_calibration(cal), cal)

    def test_ties_are_conservative(self):
        h = np.r_[np.linspace(0, .5, 197), [.9, .9, .9]]
        a = np.array([.9, .99])
        cal = calibrate_99sp(np.r_[h, a], np.r_[np.zeros(len(h)), np.ones(len(a))])
        self.assertEqual(cal["threshold"], .9)
        self.assertEqual(cal["false_positives"], 0)
        self.assertEqual(cal["specificity"], 1.0)
        self.assertEqual(cal["sensitivity"], .5)

    def test_non_multiple_of_100(self):
        h = np.linspace(0, 1, 1039)
        cal = calibrate_99sp(np.r_[h, .999], np.r_[np.zeros(len(h)), 1])
        self.assertEqual(cal["false_positives"], 10)
        self.assertGreaterEqual(cal["specificity"], .99)
        self.assertLess(cal["specificity"], .991)

    def test_invalid_metadata_rejected(self):
        h = np.linspace(0, .99, 100)
        cal = calibrate_99sp(np.r_[h, 1], np.r_[np.zeros(len(h)), 1])
        for bad in ({"threshold": 2}, {"false_positives": 2}, {"specificity": .9},
                    {"comparator": "score >= threshold"}, {"target_specificity": .95}):
            with self.assertRaises(ValueError):
                validate_calibration({**cal, **bad})
        with self.assertRaises(ValueError):
            calibrate_99sp([.1, .4, .9], [0, 0, 1])

    def test_preselected_fold_is_group_disjoint(self):
        y = np.r_[np.zeros(600), np.ones(300)]
        groups = np.repeat(np.arange(450), 2)
        tr, cal = calibration_split(y, groups)
        tr2, cal2 = calibration_split(y, groups)
        self.assertFalse(set(groups[tr]) & set(groups[cal]))
        self.assertEqual(len(tr) + len(cal), len(y))
        self.assertTrue(np.array_equal(cal, cal2))
        self.assertTrue(np.array_equal(tr, tr2))
        self.assertGreaterEqual(sum(y[cal] == 0), 100)


if __name__ == "__main__":
    unittest.main()
