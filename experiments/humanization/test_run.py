import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("pilot_runner", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def result(decision, score, *, q02=1.2):
    return {"decision": decision, "classifier_score": score, "q02": q02,
            "decision_threshold": .48, "binary_sha256": "abc", "calibration": {"fold": 1}}


class PilotTest(unittest.TestCase):
    def test_flip_denominator_excludes_abstentions_and_baseline_human(self):
        manifest = [{"name": n, "family": "A"} for n in ("flip", "abstain", "human", "failed")]
        scores = {
            ("flip", "original"): result("AI-generated", .9),
            ("flip", "edited"): result("Human", .4),
            ("abstain", "original"): result("AI-generated", .9),
            ("abstain", "edited"): {"decision": None, "valid_letters": 25},
            ("human", "original"): result("Human", .2),
            ("human", "edited"): result("Human", .1),
            ("failed", "original"): {"error": "unavailable"},
        }
        rows = run.arrange(manifest, scores)
        summary = run.summarize(rows)
        self.assertEqual(summary["both_scored_same_inference_config"], 2)
        self.assertEqual(summary["both_scored_and_original_flagged"], 1)
        self.assertEqual(summary["flagged_original_edited_unscored_or_incomparable"], 1)
        self.assertEqual(summary["ai_to_human_flips"], 1)

    def test_prepare_and_fake_api_complete_flow(self):
        with TemporaryDirectory() as td:
            import fitz
            root = Path(td)
            name = "fixture.txt"
            row = {"name": name, "family": "fixture"}
            for v in ("original", "edited"):
                (root / v).mkdir()
                raw = ("Hello “world”.\n" * 31 + v).encode("utf-8")
                (root / v / name).write_bytes(raw)
                row[f"{v}_sha256"] = run.digest(raw)
                row[f"{v}_normalized_chars"] = len(run.normalize(raw.decode()))
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps([row]))

            class TestClient:
                def __init__(self, url, *, password):
                    assert password is None

                def status(self):
                    return {"decision_ready": True}

                def analyze_pdf(self, p):
                    with fitz.open(p) as doc:
                        norm = run.normalize("\n".join(page.get_text() for page in doc))
                    edited = norm.endswith("edited")
                    data = result("Human" if edited else "AI-generated", .4 if edited else .9)
                    return dict(data, normalized_sha256=run.digest(norm.encode()),
                                window_start=0, window_length=len(norm))

            out = root / "out"
            with patch.object(run, "NeroClient", TestClient):
                self.assertEqual(run.main(["--inputs", str(root), "--out", str(out),
                                           "--manifest", str(manifest), "--no-auth"]), 0)
            self.assertEqual(json.loads((out / "summary.json").read_text())["pooled"]["ai_to_human_flips"], 1)
            self.assertEqual(len(list((out / "raw").glob("*.json"))), 2)


if __name__ == "__main__":
    unittest.main()
