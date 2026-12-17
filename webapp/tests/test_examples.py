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
            self.assertEqual(r["decision_threshold"], cal["threshold"])
            self.assertEqual(model.predict.call_args.args[0].shape, (FEATURE_COUNT,))
        self.assertEqual(model.predict.call_count, 4)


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
