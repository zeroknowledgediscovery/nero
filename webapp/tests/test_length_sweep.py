"""Offline length-sweep fixtures: no model artifact, external files or native calls."""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import length_sweep as sweep


def profiles():
    return {c: [1.0 + i/50] * 41 for i, c in enumerate(sweep.LETTERS)}


class LengthSweepTests(unittest.TestCase):
    def test_sample_is_fixed_balanced_and_only_80k(self):
        records = [dict(document=f"{label}-{i}", label=label, cohort="test",
                        archive_length=80000 if i < 4 else 5000,
                        normalized_length=80000 if i < 4 else 5000)
                   for label in (0, 1) for i in range(5)]
        a = sweep.select_rows(records, 3, 42, None)
        b = sweep.select_rows(list(reversed(records)), 3, 42, None)
        self.assertEqual(a, b)
        self.assertEqual(sum(r["label"] == 1 for r in a), 3)
        self.assertTrue(all(r["archive_length"] == 80000 for r in a))
        with self.assertRaises(ValueError):
            sweep.select_rows(records, 5, 42, None)
        # Full fold retains all eligible documents, even unequal class sizes.
        records = [r for r in records if r["document"] != "0-0"]
        all_rows = sweep.select_rows(records, None, 42, None)
        self.assertEqual(len(all_rows), 7)
        self.assertEqual(sum(r["label"] == 1 for r in all_rows), 4)
        self.assertEqual(all_rows, sweep.select_rows(list(reversed(records)), None, 77, None))

    def test_prefixes_resume_baseline_and_source_verification(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            raw = b"abcdefghijklmnopqrstuvwxyz " * 4000
            path = out/"text.txt"
            path.write_bytes(raw)
            normalized = sweep.normalize_input(raw, "normalized")
            crop = normalized[10:80010]
            archive = out/"archive.json"
            archive.write_text(json.dumps({"profiles": profiles()}))
            row = dict(document="doc", source_path=str(path), kind="normalized",
                       raw_sha256=sweep.digest(raw), normalized_length=len(normalized),
                       archive_start=10, archive_window_sha256=sweep.digest(crop),
                       checkpoint=str(archive))
            self.assertEqual(sweep.verify_source(row, []), crop)
            with patch.object(sweep, "score_window", return_value=profiles()) as mock:
                result = sweep.compute_profiles(row, crop, [1000, 4000, 80000], None, 120, out)
                self.assertEqual([c.args[0] for c in mock.call_args_list],
                                 [crop[:1000], crop[:4000]])
                self.assertEqual(len(result), 3)
            with patch.object(sweep, "score_window", side_effect=AssertionError("must reuse cache")):
                self.assertEqual(result, sweep.compute_profiles(row, crop, [1000, 4000, 80000], None, 120, out))
            # Reuse only verified compatible profiles from a separate prior run.
            (out/"protocol.json").write_text(json.dumps(dict(
                archive_sha256=sweep.EXPECTED, model_sha256="model",
                binary_sha256="binary", crop_policy=sweep.CROP_POLICY,
                baseline_policy=sweep.BASELINE_POLICY, script_sha256=sweep.LEGACY_PROFILE_SCRIPT_SHA)))
            model = SimpleNamespace(metadata={"model_sha256": "model"})
            cache, protocol_hash = sweep.verify_reuse_directory(out, model, "binary")
            self.assertEqual(cache, out/"profiles")
            self.assertEqual(len(protocol_hash), 64)
            reused = out/"second"
            with patch.object(sweep, "score_window", side_effect=AssertionError("must reuse prior run")):
                self.assertEqual(result, sweep.compute_profiles(
                    row, crop, [1000,4000,80000], None,120,reused,[cache]))
            self.assertEqual(len(list((reused/"profiles").glob("*.json"))),3)
            with self.assertRaises(ValueError):
                sweep.verify_reuse_directory(out, model, "different-binary")
            path.write_bytes(raw + b"x")
            with self.assertRaises(ValueError):
                sweep.verify_source(row, [])

    def test_status_and_exact_feature_path(self):
        row = dict(document="a", label=1, cohort="ai", generator="ai", cv_group=1,
                   normalized_length=90000, archive_start=0)
        full = profiles()
        incomplete = profiles()
        incomplete["q"] = [None]*41
        model = SimpleNamespace(predict=lambda x: .8 if x.shape == (5599,) else None,
                                calibration={"threshold": .5})
        results = sweep.score_results(row, [
            ({"length": 1000, "window_sha256": "a"}, incomplete, ""),
            ({"length": 4000, "window_sha256": "b"}, None, "test error"),
            ({"length": 80000, "window_sha256": "c"}, full, "")], model)
        self.assertEqual([r["status"] for r in results], ["incomplete_profile", "error", "scored"])
        self.assertIsNone(results[0]["score"])
        self.assertEqual(results[2]["decision"], "AI-generated")

    def test_paired_auc_and_abstention_denominator(self):
        def make(doc, y, score, group, length):
            return dict(document=doc, label=y, score=score, cv_group=group,
                        length=length, valid_letters=26 if score is not None else 20,
                        status="scored" if score is not None else "incomplete_profile",
                        decision=None if score is None else ("AI-generated" if score > .5 else "Human"))
        base = [make("h0",0,.1,0,80000), make("h1",0,.3,1,80000),
                make("a0",1,.9,2,80000), make("a1",1,.8,2,80000)]
        short = [make("h0",0,.7,0,1000), make("h1",0,None,1,1000),
                 make("a0",1,.6,2,1000), make("a1",1,.4,2,1000)]
        m = sweep.metrics(short)
        self.assertEqual(m["coverage_human"], .5)
        self.assertEqual(m["sensitivity_scored"], .5)
        self.assertEqual(m["auc"], 0.)
        a = sweep.paired_auc(short, {r["document"]:r for r in base}, 30, 42)
        self.assertEqual(a["auc_80k_paired"], 1.)
        self.assertEqual(a["auc_delta"], -1.)
        self.assertEqual(a["n_paired_human"], 1)
        self.assertGreater(a["bootstrap_valid"], 0)
        ci = sweep.rate_intervals(short, 200, 42)
        self.assertEqual(ci, sweep.rate_intervals(short, 200, 42))
        self.assertGreater(ci["sensitivity_scored_bootstrap_valid"], 0)
        # Both AI observations belong to one connected group; draw weights
        # cannot separate them, yielding sensitivity .5 in every valid draw.
        self.assertEqual(ci["sensitivity_scored_ci_low"], .5)
        self.assertEqual(ci["sensitivity_scored_ci_high"], .5)
        self.assertTrue(ci["sensitivity_scored_ci_degenerate"])
        self.assertEqual(ci["coverage_human_ci_low"], 0.)
        self.assertEqual(ci["coverage_human_ci_high"], 1.)
        missing = [make("h0",0,None,0,1000), make("a0",1,None,1,1000)]
        ci = sweep.rate_intervals(missing, 30, 42)
        self.assertIsNone(ci["specificity_scored_ci_low"])
        self.assertEqual(ci["specificity_scored_bootstrap_valid"], 0)
        self.assertEqual(ci["coverage_ci_low"], 0.)
        self.assertTrue(ci["coverage_ci_degenerate"])
        self.assertIsNone(sweep.rate_intervals(short, 0, 42)["coverage_ci_low"])


if __name__ == "__main__":
    unittest.main()
