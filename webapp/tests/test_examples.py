"""Authentic example checkpoints and protected API regression tests."""
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from examples import IDS, analyze_example, load_examples
from engine import FEATURE_COUNT
from calibration import calibrate_99sp
import numpy as np

try:
    from fastapi.testclient import TestClient
except (ImportError, RuntimeError):
    TestClient = None


class ExampleTests(unittest.TestCase):
    def test_all_four_real_profiles(self):
        expected = (0.7454086561343243, 1.0048348248913248,
                    1.2460521259965622, 0.9034881443124878)
        self.assertEqual(tuple(load_examples()), IDS)
        for key, q02 in zip(IDS, expected):
            r = analyze_example(key, None)
            self.assertEqual(r["q02"], q02)
            self.assertEqual(r["valid_letters"], 26)
            self.assertEqual(r["window_length"], 80000)
            self.assertEqual(r["profile_origin"], "frozen_manuscript_reconstruction")
            self.assertIsNone(r["pages"])
            self.assertIsNone(r["classifier_score"])
            self.assertEqual(r["decision_status"], "model_unavailable")

    def test_examples_score_against_live_model(self):
        from unittest.mock import Mock
        cal = calibrate_99sp(np.r_[np.linspace(0, .99, 100), .999],
                             np.r_[np.zeros(100), 1])
        model = SimpleNamespace(predict=Mock(return_value=1.0), calibration=cal)
        for key in IDS:
            r = analyze_example(key, model)
            self.assertEqual(r["classifier_score"], 1.0)
            self.assertEqual(r["decision"], "AI-generated")
            self.assertEqual(r["decision_threshold"], .30)
            self.assertEqual(model.predict.call_args.args[0].shape, (FEATURE_COUNT,))
        self.assertEqual(model.predict.call_count, 4)

    def test_serving_cutoff_counts_ties_as_human(self):
        from calibration import build_score_tails, validate_score_tails
        scores = np.r_[[.2] * 98, .3, .8, .3, .5]
        labels = np.r_[[0] * 100, 1, 1]
        cal = calibrate_99sp(scores, labels)
        tails = validate_score_tails(build_score_tails(scores, labels, range(102)), cal)
        for score, label in [(.3, "Human"), (.300001, "AI-generated"), (.35, "AI-generated")]:
            model = SimpleNamespace(predict=lambda _: score, calibration=cal, score_tails=tails)
            result = analyze_example(IDS[0], model)
            self.assertEqual(result["decision"], label)
            self.assertEqual(result["decision_threshold"], .30)
            self.assertEqual(result["operating_point"]["specificity"], .99)
            self.assertEqual(result["operating_point"]["sensitivity"], .50)
        self.assertEqual(result["calibration"], cal)
        scores[97] = .4
        cal = calibrate_99sp(scores, labels)
        tails = validate_score_tails(build_score_tails(scores, labels, range(102)), cal)
        model = SimpleNamespace(predict=lambda _: .35, calibration=cal, score_tails=tails)
        result = analyze_example(IDS[0], model)
        self.assertEqual(result["calibration"]["threshold"], .4)
        self.assertEqual(result["operating_point"]["specificity"], .98)
        first_pv = result["predictive_value"]
        model.predict = lambda _: .65
        another = analyze_example(IDS[0], model)
        self.assertEqual(another["decision"], result["decision"])
        self.assertEqual(another["decision_threshold"], .30)
        self.assertEqual(another["operating_point"], result["operating_point"])
        self.assertEqual(first_pv["score"], .35)
        self.assertEqual(another["predictive_value"]["score"], .65)
        self.assertNotEqual(first_pv["lower"], another["predictive_value"]["lower"])


@unittest.skipIf(TestClient is None, "Install requirements-dev.txt for HTTP integration tests.")
class ExampleAPI(unittest.TestCase):
    def test_list_analysis_invalid_and_busy(self):
        import app
        with patch.object(app, "AUTH", None), patch.object(app, "REQUIRE_MODEL", False), \
             patch.object(app, "get_model", side_effect=FileNotFoundError):
            with TestClient(app.app) as client:
                data = client.get("/api/examples").json()["examples"]
                self.assertEqual([e["id"] for e in data], list(IDS))
                self.assertTrue(all("profiles" not in e for e in data))
                for e in data:
                    r = client.post(f"/api/examples/{e['id']}/analyze")
                    self.assertEqual(r.status_code, 200)
                    self.assertEqual(r.json()["example"], e)
                    self.assertEqual(r.json()["valid_letters"], 26)
                self.assertEqual(client.post("/api/examples/invalid/analyze").status_code, 404)
                self.assertTrue(app.SLOT.acquire(blocking=False))
                try:
                    self.assertEqual(client.post("/api/examples/gutenberg/analyze").status_code, 429)
                finally:
                    app.SLOT.release()


if __name__ == "__main__":
    unittest.main()
