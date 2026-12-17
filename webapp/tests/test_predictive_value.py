import unittest

from calibration import build_score_tails, calibrate_99sp, validate_score_tails, score_predictive_value


class PredictiveValueTests(unittest.TestCase):
    def setUp(self):
        self.scores = [0.2] * 98 + [.62, .72, .2, .61, .72, .9]
        self.labels = [0] * 100 + [1] * 4
        self.groups = list(range(len(self.labels)))
        self.cal = calibrate_99sp(self.scores, self.labels)
        self.tails = validate_score_tails(build_score_tails(self.scores, self.labels, self.groups), self.cal)

    def test_different_scores_different_values_and_inclusive_ties(self):
        self.assertAlmostEqual(score_predictive_value(.65, "AI-generated", self.tails)["value"], 2 / 3)
        low = score_predictive_value(.72, "AI-generated", self.tails)
        self.assertAlmostEqual(low["value"], 2 / 3)
        high = score_predictive_value(.73, "AI-generated", self.tails)
        self.assertEqual(high["value"], 1)
        self.assertLess(high["lower"], .5)
        self.assertEqual(high["upper"], 1)
        self.assertAlmostEqual(score_predictive_value(.2, "Human", self.tails)["value"], 98 / 99)
        self.assertAlmostEqual(score_predictive_value(.62, "Human", self.tails)["value"], 99 / 101)

    def test_no_observed_tail_and_missing_metadata(self):
        self.assertIsNone(score_predictive_value(.95, "AI-generated", self.tails))
        self.assertIsNone(score_predictive_value(.19, "Human", self.tails))
        self.assertIsNone(score_predictive_value(.65, "AI-generated", None))

    def test_grouping_widens_uncertainty_and_no_counts_exposed(self):
        gp = [0] * 98 + list(range(1, 7))
        tails = validate_score_tails(build_score_tails(self.scores, self.labels, gp), self.cal)
        clustered = score_predictive_value(.2, "Human", tails)
        individual = score_predictive_value(.2, "Human", self.tails)
        self.assertEqual(clustered["value"], individual["value"])
        self.assertLess(clustered["lower"], individual["lower"])
        self.assertNotIn("total", clustered)
        self.assertNotIn("count", clustered)

    def test_reject_calibration_mismatch(self):
        with self.assertRaisesRegex(ValueError, "Invalid score-specific"):
            validate_score_tails(self.tails, dict(self.cal, false_positives=0))


class ExistingModelCalibrationTests(unittest.TestCase):
    def test_enriches_only_sidecar_and_checks_operating_point(self):
        import json
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from unittest.mock import patch
        import numpy as np
        from build_model import EXPECTED, calibrate_existing

        scores = np.array([.2] * 99 + [.8, .5, .9])
        y = np.array([0] * 100 + [1] * 2)
        cal = np.arange(len(y))
        train = np.array([], dtype=int)
        calibration = calibrate_99sp(scores, y)
        frozen = SimpleNamespace(calibration=calibration, score_tails=None,
                                 metadata=dict(archive_sha256=EXPECTED, n_train=0, n_calibration=len(cal),
                                               class_counts={"0": 0, "1": 0}, calibration=calibration),
                                 booster=SimpleNamespace(predict=lambda X, num_threads: scores))
        with tempfile.TemporaryDirectory() as td, \
             patch("build_model.FullProfileModel", return_value=frozen), \
             patch("build_model.load_training_data", return_value=(np.zeros((len(y), 2)), y, np.arange(len(y)))), \
             patch("build_model.calibration_split", return_value=(train, cal)), \
             patch("importlib.metadata.version", return_value="1.9.0"):
            model = Path(td) / "model.txt"
            model.write_bytes(b"frozen weights")
            meta = model.with_suffix(".json")
            meta.write_text(json.dumps(frozen.metadata))
            calibrate_existing(model, Path(td), Path(td))
            result = json.loads(meta.read_text())
            self.assertEqual(model.read_bytes(), b"frozen weights")
            self.assertEqual(result["calibration"], calibration)
            self.assertIn("score_predictive_values", result)
            old = meta.read_bytes()
            frozen.calibration = dict(calibration, threshold=calibration["threshold"] + .01)
            with self.assertRaisesRegex(ValueError, "did not reproduce"):
                calibrate_existing(model, Path(td), Path(td))
            self.assertEqual(meta.read_bytes(), old)
