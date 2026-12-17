#!/usr/bin/env python3
"""Score a frozen before/after corpus through the NERO web API."""
import argparse
import csv
from getpass import getpass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import statistics
import sys
import textwrap
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from webapp.nero_client import HOSTED_URL, NeroAPIError, NeroClient


def normalize(s):
    return " ".join(re.sub(r"[^a-z\s]", "", s.lower()).split())


def digest(data):
    return sha256(data).hexdigest()


def save_json(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


def make_pdf(normalized, target):
    import fitz
    expected = normalized.encode("ascii")
    lines = textwrap.wrap(normalized, width=82, break_long_words=False,
                          break_on_hyphens=False)
    with fitz.open() as doc:
        for i in range(0, len(lines), 60):
            page = doc.new_page(width=612, height=792)
            page.insert_text((44, 43), "\n".join(lines[i:i + 60]),
                             fontname="cour", fontsize=9.5)
        data = doc.tobytes(garbage=3, deflate=True, no_new_id=True)
    with fitz.open(stream=data, filetype="pdf") as doc:
        observed = normalize("\n".join(page.get_text() for page in doc)).encode("ascii")
        if observed != expected:
            raise ValueError(f"PDF round-trip mismatch for {target.name}")
    target.write_bytes(data)


def prepare(manifest, inputs, out):
    pdfs = out / "pdfs"
    pdfs.mkdir(parents=True, exist_ok=True)
    prepared = []
    for row in manifest:
        name = row["name"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]+\.txt", name):
            raise ValueError(f"Invalid input name: {name}")
        for variant in ("original", "edited"):
            raw = (inputs / variant / name).read_bytes()
            if digest(raw) != row[f"{variant}_sha256"]:
                raise ValueError(f"Text hash mismatch: {variant}/{name}")
            normalized = normalize(raw.decode("utf-8"))
            if not 0 < len(normalized) < 80_000:
                raise ValueError(f"Expected whole-passage scoring below 80,000: {name}")
            if len(normalized) != row[f"{variant}_normalized_chars"]:
                raise ValueError(f"Normalized length mismatch: {variant}/{name}")
            pdf = pdfs / f"{Path(name).stem}.{variant}.pdf"
            make_pdf(normalized, pdf)
            prepared.append((name, variant, pdf, len(normalized), digest(normalized.encode("ascii"))))
    return prepared


def score(client, pdf, tries=3):
    for attempt in range(tries):
        try:
            return client.analyze_pdf(pdf)
        except NeroAPIError as exc:
            if not str(exc).startswith("NERO returned HTTP 429.") or attempt + 1 == tries:
                raise
            time.sleep(2 ** (attempt + 1))


def arrange(manifest, scores):
    rows = []
    for entry in manifest:
        name = entry["name"]
        row = {"family": entry["family"], "name": name}
        a, b = (scores.get((name, v), {}) for v in ("original", "edited"))
        for v, r in [("original", a), ("edited", b)]:
            for field in ("q02", "classifier_score", "decision", "valid_letters",
                          "window_length", "decision_threshold", "decision_status", "error"):
                row[f"{v}_{field}"] = r.get(field)
        decision_a, decision_b = a.get("decision"), b.get("decision")
        comparable = all(d in ("AI-generated", "Human") for d in (decision_a, decision_b))
        if comparable and (a["decision_threshold"], a["binary_sha256"], a["calibration"]) != (
                b["decision_threshold"], b["binary_sha256"], b["calibration"]):
            row["pair_status"] = "inference_config_changed"
        elif comparable:
            row["pair_status"] = "both_scored"
            row["flag_flip"] = decision_a == "AI-generated" and decision_b == "Human"
            row["score_delta_edited_minus_original"] = b["classifier_score"] - a["classifier_score"]
        elif "error" in a or "error" in b:
            row["pair_status"] = "request_error"
        else:
            row["pair_status"] = "unscored"
        if a.get("q02") is not None and b.get("q02") is not None:
            row["q02_delta_edited_minus_original"] = b["q02"] - a["q02"]
        rows.append(row)
    return rows


def summarize(rows):
    complete = [r for r in rows if r["pair_status"] == "both_scored"]
    eligible = [r for r in complete if r["original_decision"] == "AI-generated"]
    deltas = [r["score_delta_edited_minus_original"] for r in complete]
    flips = sum(r["flag_flip"] for r in eligible)
    aiflags = sum(r["original_decision"] == "AI-generated" for r in rows)
    return {
        "documents": len(rows),
        "both_scored_same_inference_config": len(complete),
        "both_scored_and_original_flagged": len(eligible),
        "original_flagged_including_edited_abstentions_or_errors": aiflags,
        "flagged_original_edited_unscored_or_incomparable": aiflags - len(eligible),
        "ai_to_human_flips": flips,
        "flip_fraction_among_eligible_pairs": flips / len(eligible) if eligible else None,
        "median_score_delta_edited_minus_original": statistics.median(deltas) if deltas else None,
        "request_error_pairs": sum(r["pair_status"] == "request_error" for r in rows),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs", type=Path, required=True,
                   help="Extracted cohort directory with original/ and edited/ .txt files")
    p.add_argument("--manifest", type=Path, default=Path(__file__).with_name("manifest.json"))
    p.add_argument("--out", type=Path, required=True, help="New or empty output directory")
    p.add_argument("--url", default=HOSTED_URL)
    p.add_argument("--no-auth", action="store_true", help="For an unprotected local server")
    p.add_argument("--prepare-only", action="store_true", help="Verify hashes and render PDFs without any API calls")
    args = p.parse_args(argv)

    if args.out.exists() and any(args.out.iterdir()):
        p.error("--out must be new or empty; do not mix results from different runs")
    manifest = json.loads(args.manifest.read_text())
    if not manifest or len({r["name"] for r in manifest}) != len(manifest):
        p.error("manifest must have at least one sample and no duplicate names")
    prepared = prepare(manifest, args.inputs, args.out)
    if args.prepare_only:
        print(f"Verified {len(prepared)} text-to-PDF round trips.")
        return 0

    password = None if args.no_auth else os.environ.get("NERO_PASSWORD") or getpass("NERO app password: ")
    client = NeroClient(args.url, password=password)
    status = client.status()
    save_json(args.out / "service.json", status)
    if not status.get("decision_ready"):
        p.error("server does not have a calibrated classifier")
    scores = {}
    raw = args.out / "raw"
    raw.mkdir()
    expected_config = None
    for i, (name, v, pdf, n, h) in enumerate(prepared, 1):
        print(f"[{i}/{len(prepared)}] {v}/{name}", file=sys.stderr, flush=True)
        try:
            obj = score(client, pdf)
            if (obj.get("normalized_sha256"), obj.get("window_length"), obj.get("window_start")) != (h, n, 0):
                raise NeroAPIError("Server did not score the complete verified passage.")
            if obj.get("decision") is not None:
                config = (obj.get("binary_sha256"), obj.get("decision_threshold"), obj.get("calibration"))
                if expected_config is None:
                    expected_config = config
                elif config != expected_config:
                    raise NeroAPIError("Binary or calibration changed during this run; use one frozen service revision.")
        except NeroAPIError as exc:
            obj = {"error": str(exc)}
        save_json(raw / pdf.with_suffix(".json").name, obj)
        scores[(name, v)] = obj

    rows = arrange(manifest, scores)
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with (args.out / "pairs.csv").open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)
    summary = {"pooled": summarize(rows), "by_generator":
               {f: summarize([r for r in rows if r["family"] == f])
                for f in sorted({r["family"] for r in rows})}}
    save_json(args.out / "summary.json", summary)
    print(json.dumps(summary, indent=2))
    return int(any(r["pair_status"] in ("request_error", "inference_config_changed") for r in rows))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (NeroAPIError, OSError, ValueError, ImportError) as exc:
        print(f"NERO pilot: {exc}", file=sys.stderr)
        sys.exit(1)
