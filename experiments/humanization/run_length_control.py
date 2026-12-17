#!/usr/bin/env python3
"""Score the same unedited NERO cohort openings at two lengths."""
import argparse
from collections import Counter
import csv
from getpass import getpass
import json
import math
import os
from pathlib import Path
import re
from statistics import median
import sys
from urllib.parse import urlsplit
from zipfile import ZipFile

from run import NeroClient, NeroAPIError, digest, make_pdf, normalize, save_json, score

HERE = Path(__file__).resolve().parent
AI = "AI-generated"
HUMAN = "Human"
VARIANTS = ("short", "long")


def original_bytes(source, manifest_entry):
    name = manifest_entry["name"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.txt", name):
        raise ValueError(f"Invalid source name: {name}")
    if source.is_file():
        with ZipFile(source) as z:
            raw = z.read(name)
    else:
        path = source / name
        if not path.is_file():
            model_dir = {"gpt5": "api_gpt5.0", "gemini": "api_gemini_2.5_pro"}
            path = source / model_dir[manifest_entry["family"]] / name
        raw = path.read_bytes()
    if digest(raw) != manifest_entry["full_archive_sha256"]:
        raise ValueError(f"Frozen original SHA-256 mismatch: {name}")
    return raw


def prepare(source, manifest, output):
    pdf_dir = output / "pdfs"
    pdf_dir.mkdir(parents=True)
    objects = []
    for row in manifest:
        src = original_bytes(source, row).decode("utf-8-sig")
        pars = re.split(r"\n\s*\n", src.strip())
        short_raw = "\n\n".join(pars[:row["excerpt_paragraphs"]]) + "\n"
        short = normalize(short_raw)
        full = normalize(src)
        if digest(short_raw.encode()) != row["original_sha256"] or len(short) != row["original_normalized_chars"]:
            raise ValueError(f"Short passage does not reproduce the first pilot: {row['name']}")
        if len(full) < 80_000 or not full.startswith(short + " "):
            raise ValueError(f"Need a nested opening prefix of at least 80,000 characters: {row['name']}")
        long = full[:80_000].rstrip()  # normalization would strip a trailing space
        for v, normalized in zip(VARIANTS, (short, long)):
            pdf = pdf_dir / f"{Path(row['name']).stem}.{v}.pdf"
            make_pdf(normalized, pdf)
            objects.append((row, v, pdf, len(normalized), digest(normalized.encode("ascii"))))
    return objects


def decisions(rows):
    counts = Counter((r.get("short_decision"), r.get("long_decision")) for r in rows)
    deltas = [r["long_minus_short_score"] for r in rows if r["long_minus_short_score"] is not None]
    return {
        "n": len(rows),
        "short_scored": sum(n for (s, _), n in counts.items() if s in (AI, HUMAN)),
        "long_scored": sum(n for (_, l), n in counts.items() if l in (AI, HUMAN)),
        "short_flagged_ai": sum(n for (s, _), n in counts.items() if s == AI),
        "long_flagged_ai": sum(n for (_, l), n in counts.items() if l == AI),
        "short_human_to_long_ai": counts[HUMAN, AI],
        "short_ai_to_long_human": counts[AI, HUMAN],
        "short_human_to_long_human": counts[HUMAN, HUMAN],
        "short_ai_to_long_ai": counts[AI, AI],
        "pairs_missing_a_decision": sum(n for (s, l), n in counts.items() if s not in (AI, HUMAN) or l not in (AI, HUMAN)),
        "median_long_minus_short_score": median(deltas) if deltas else None,
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources", type=Path, required=True, help="Private originals ZIP or the synced generated_txt folder")
    p.add_argument("--manifest", type=Path, default=HERE / "manifest.json")
    p.add_argument("--out", type=Path, required=True, help="Use a fresh output directory")
    p.add_argument("--url", default="http://127.0.0.1:8000", help="Same NERO API for both lengths; offline by default")
    p.add_argument("--auth", action="store_true", help="Read NERO_PASSWORD or prompt if the selected app requires it")
    p.add_argument("--expect-threshold", type=float, help="Fail if a scored response uses another cutoff")
    p.add_argument("--prepare-only", action="store_true")
    args = p.parse_args(argv)
    if args.out.exists() and any(args.out.iterdir()):
        p.error("--out must be new or empty")
    manifest = json.loads(args.manifest.read_text())
    if not manifest or len({r["name"] for r in manifest}) != len(manifest):
        p.error("manifest must have rows with unique names")
    inputs = prepare(args.sources, manifest, args.out)
    if args.prepare_only:
        print(f"Verified {len(inputs)} PDF round trips and the exact short inputs. No API calls.")
        return 0

    use_auth = args.auth or urlsplit(args.url).hostname not in ("localhost", "127.0.0.1", "::1")
    password = (os.environ.get("NERO_PASSWORD") or getpass("NERO app password: ")) if use_auth else None
    client = NeroClient(args.url, password=password)
    status = client.status()
    save_json(args.out / "service.json", status)
    if not status.get("decision_ready"):
        raise NeroAPIError("NERO server must have the calibrated classifier loaded.")
    raw_dir = args.out / "raw"
    raw_dir.mkdir()
    outputs = {}
    expected_config = None
    fields = ("decision", "decision_status", "classifier_score", "q02", "valid_letters",
              "window_length", "decision_threshold", "error")
    request_errors = 0
    for i, (row, variant, pdf, n, sha) in enumerate(inputs, 1):
        print(f"[{i}/{len(inputs)}] {variant} {row['name']} ({n:,} characters)", file=sys.stderr, flush=True)
        try:
            res = score(client, pdf)
        except NeroAPIError as exc:
            request_errors += 1
            res = {"error": str(exc)}
        if "error" not in res:
            if (res.get("normalized_sha256"), res.get("window_length"), res.get("window_start")) != (sha, n, 0):
                raise NeroAPIError(f"NERO did not score the whole verified prefix: {pdf.name}")
            if res.get("decision") is not None:
                current = (res["binary_sha256"], res["decision_threshold"], res["calibration"])
                if not current[1] or (args.expect_threshold is not None and
                        not math.isclose(current[1], args.expect_threshold, rel_tol=0, abs_tol=1e-10)):
                    raise NeroAPIError("Classifier cutoff did not match the expected threshold.")
                if expected_config is not None and current != expected_config:
                    raise NeroAPIError("Binary or calibration changed during the run.")
                expected_config = current
        save_json(raw_dir / pdf.with_suffix(".json").name, res)
        outputs[(row["name"], variant)] = res
    rows = []
    for entry in manifest:
        name = entry["name"]
        row = dict(name=name, family=entry["family"])
        for v in VARIANTS:
            obj = outputs[(name, v)]
            row.update({f"{v}_{key}": obj.get(key) for key in fields})
        s, l = (row[v + "_classifier_score"] for v in VARIANTS)
        row["long_minus_short_score"] = l - s if l is not None and s is not None else None
        rows.append(row)
    with (args.out / "length_pairs.csv").open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    out = {"pooled": decisions(rows), "request_errors": request_errors, "by_generator": {
        f: decisions([r for r in rows if r["family"] == f])
        for f in sorted({r["family"] for r in rows})}}
    save_json(args.out / "summary.json", out)
    print(json.dumps(out, indent=2))
    return int(bool(request_errors))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (NeroAPIError, OSError, ValueError, KeyError, ImportError) as exc:
        print(f"NERO length control: {exc}", file=sys.stderr)
        sys.exit(1)
