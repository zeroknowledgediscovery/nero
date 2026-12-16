import json
import math
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import fitz
import numpy as np
from calibration import calibrate_99sp, predict_class

from engine import (FEATURE_COUNT, FEATURE_SHA, BINARY_SHA, MODEL_NAME, ROOT,
                    SEED, LETTERS, InputError, IncompleteProfile, FullProfileModel,
                    choose_window, extract_pdf, feature_vector, feature_sha,
                    analyze_pdf, sha256)


def profiles(scale=1.0):
    return {c: [0.0 if j % 5 == 0 else scale * (0.2 + i / 30 + j / 100)
                for j in range(41)] for i, c in enumerate(LETTERS)}


def pdf_bytes():
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_text((50, 50), "NERO: A Quick Brown Fox\nJumps over the lazy dog 123!")
        return doc.tobytes()


class EngineTests(unittest.TestCase):
    def test_feature_schema_and_q02(self):
        p = profiles()
        x, names, a = feature_vector(p)
        self.assertEqual(x.shape, (5599,))
        self.assertEqual(x.dtype, np.float32)
        self.assertEqual(feature_sha(names), FEATURE_SHA)
        self.assertAlmostEqual(a["q02"], (a["letter_medians"]["a"] + a["letter_medians"]["b"]) / 2)
        self.assertEqual(a["rank1"], "a")
        self.assertEqual(a["rank2"], "b")
        self.assertEqual(x[names.index("nb012_a_nzero")], 9)
        self.assertEqual(x[names.index("nb012_a_absent_count")], 0)

    def test_incomplete_letter_not_redefined(self):
        p = profiles()
        p["z"] = [0.] * 41
        with self.assertRaises(IncompleteProfile):
            feature_vector(p)

    def test_crop_is_paper_stream(self):
        txt = b"abcdefghijklmnopqrstuvwxyz " * 4000
        crop, start, key = choose_window(txt)
        expected = int(random.Random(f"nero-lower-tail-v1:{SEED}:{key}").random()
                       * (len(txt) - 80_000 + 1))
        self.assertEqual(key, sha256(txt))
        self.assertEqual(start, expected)
        self.assertEqual(crop, txt[start:start + 80_000])
        self.assertEqual(choose_window(b"abc")[0:2], (b"abc", 0))

    def test_pdf_extraction_normalization_and_missing_model(self):
        data = pdf_bytes()
        text, pages = extract_pdf(data)
        self.assertEqual(pages, 1)
        self.assertIn("Quick Brown", text)
        with patch("engine.score_window", return_value=profiles()) as runner:
            r = analyze_pdf(data, ROOT / "bin/nero_new")
            self.assertEqual(r["classifier_status"], "model_unavailable")
            self.assertIsNone(r["classifier_score"])
            self.assertIsNone(r["decision"])
            self.assertEqual(r["decision_status"], "model_unavailable")
            self.assertIsNotNone(r["q02"])
            self.assertEqual(r["valid_letters"], 26)
            self.assertEqual(runner.call_args.args[0], b"nero a quick brown fox jumps over the lazy dog")
        with self.assertRaises(InputError):
            extract_pdf(b"not a PDF")
        with fitz.open() as doc:
            doc.new_page()
            with self.assertRaises(InputError):
                analyze_pdf(doc.tobytes(), ROOT / "bin/nero_new")

    def test_incomplete_pdf_response(self):
        p = profiles()
        p["z"] = [None] * 41
        with patch("engine.score_window", return_value=p):
            r = analyze_pdf(pdf_bytes(), ROOT / "bin/nero_new")
        self.assertEqual(r["valid_letters"], 25)
        self.assertIsNone(r["q02"])
        self.assertIsNone(r["classifier_score"])
        self.assertEqual(r["classifier_status"], "incomplete_profile")
        self.assertIsNone(r["decision"])
        self.assertEqual(r["decision_status"], "incomplete_profile")

    def test_native_model_roundtrip(self):
        # Test only: tiny synthetic model, never a production classifier.
        try:
            import lightgbm as lgb
        except ImportError:
            self.skipTest("LightGBM not installed")
        X = np.stack([feature_vector(profiles(0.4 + i / 30))[0] for i in range(60)])
        y = np.array([int(i < 30) for i in range(60)])
        clf = lgb.LGBMClassifier(n_estimators=5, min_child_samples=2, n_jobs=1, verbosity=-1)
        clf.fit(X, y)
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "test_model.txt"
            clf.booster_.save_model(str(path))
            meta = dict(model_name=MODEL_NAME, feature_count=FEATURE_COUNT,
                        feature_sha256=FEATURE_SHA, binary_sha256=BINARY_SHA, positive_label=1,
                        model_sha256=sha256(path.read_bytes()))
            path.with_suffix(".json").write_text(json.dumps(meta))
            model = FullProfileModel(path)
            self.assertAlmostEqual(model.predict(X[11]), clf.predict_proba(X[11:12])[0, 1])
            with patch("engine.score_window", return_value=profiles()):
                r = analyze_pdf(pdf_bytes(), ROOT / "bin/nero_new", model)
            self.assertEqual(r["classifier_status"], "scored")
            self.assertTrue(math.isfinite(r["classifier_score"]))
            self.assertIsNone(r["decision"])
            self.assertEqual(r["decision_status"], "calibration_unavailable")
            # Synthetic calibration metadata exercises the production inference path.
            cal = calibrate_99sp(np.r_[np.linspace(0, .99, 100), .999],
                                 np.r_[np.zeros(100), 1])
            meta["calibration"] = cal
            path.with_suffix(".json").write_text(json.dumps(meta))
            model = FullProfileModel(path)
            with patch("engine.score_window", return_value=profiles()):
                r = analyze_pdf(pdf_bytes(), ROOT / "bin/nero_new", model)
            self.assertEqual(r["decision_status"], "scored")
            self.assertEqual(r["decision"], predict_class(r["classifier_score"], cal))
            self.assertEqual(r["decision_threshold"], cal["threshold"])
            self.assertEqual(r["calibration"], cal)
            meta["model_sha256"] = "incorrect"
            path.with_suffix(".json").write_text(json.dumps(meta))
            with self.assertRaises(ValueError):
                FullProfileModel(path)


if __name__ == "__main__":
    unittest.main()
