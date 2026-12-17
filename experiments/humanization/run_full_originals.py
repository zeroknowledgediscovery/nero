#!/usr/bin/env python3
"""Send full, unedited archive documents to the hosted NERO PDF API."""
import argparse
from collections import Counter
import csv
from getpass import getpass
import json
import os
from pathlib import Path
import sys

from run import HOSTED_URL, NeroClient, NeroAPIError, digest, make_pdf, normalize, save_json, score
from run_length_control import original_bytes

HERE = Path(__file__).resolve().parent
FIELDS = ("decision", "decision_status", "classifier_score", "decision_threshold", "q02",
          "valid_letters", "normalized_length", "window_start", "window_length", "error")
AI = "AI-generated"
HUMAN = "Human"


def summarize(rows):
    n = Counter(r.get("decision") for r in rows)
    errors = sum(bool(r.get("error")) for r in rows)
    return dict(total=len(rows), identified_as_ai=n[AI], mislabeled_human=n[HUMAN],
                unscored=len(rows)-n[AI]-n[HUMAN]-errors, request_errors=errors)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=HERE.parents[1] / "api_data_collection" / "generated_txt",
                        help="Synced repo's generated_txt folder, flat folder, or private originals ZIP")
    parser.add_argument("--manifest", type=Path, default=HERE / "manifest.json")
    parser.add_argument("--out", type=Path, default=Path("full_originals_scores"),
                        help="New or empty output directory")
    parser.add_argument("--prepare-only", action="store_true", help="Verify PDFs without calling the API")
    args = parser.parse_args(argv)
    if args.out.exists() and any(args.out.iterdir()):
        parser.error("--out must be new or empty")
    entries = json.loads(args.manifest.read_text())
    if not entries or len({r["name"] for r in entries}) != len(entries):
        parser.error("manifest must have rows with unique names")
    pdfs = args.out / "pdfs"
    pdfs.mkdir(parents=True)
    items = []
    for row in entries:
        normalized = normalize(original_bytes(args.sources, row).decode("utf-8-sig"))
        if len(normalized) <= 80_000:
            raise ValueError(f"Expected a complete long document: {row['name']}")
        pdf = pdfs / (Path(row["name"]).stem + ".pdf")
        make_pdf(normalized, pdf)  # no crop here: let the unchanged server choose its window
        items.append((row, pdf, len(normalized), digest(normalized.encode("ascii"))))
    if args.prepare_only:
        print(f"Verified {len(items)} complete originals and full PDF round trips; no API calls.")
        return 0
    password = os.environ.get("NERO_PASSWORD") or getpass("NERO app password: ")
    client = NeroClient(HOSTED_URL, password=password)
    status = client.status()
    save_json(args.out / "service.json", status)
    if not status.get("decision_ready"):
        raise NeroAPIError("The hosted API does not report a calibrated classifier.")
    raw = args.out / "raw"
    raw.mkdir()
    results = []
    frozen = None
    for i, (row, pdf, n, sha) in enumerate(items, 1):
        print(f"[{i}/{len(items)}] {row['name']} ({n:,} input characters)", file=sys.stderr, flush=True)
        try:
            obj = score(client, pdf)
        except NeroAPIError as exc:
            obj = {"error": str(exc)}
        if "error" not in obj:
            if (obj.get("normalized_sha256"), obj.get("normalized_length"), obj.get("window_length")) != (sha, n, 80_000):
                raise NeroAPIError(f"Unexpected full-document hash, length or server analysis window for {pdf.name}")
            offset = obj.get("window_start")
            if not isinstance(offset, int) or not 0 <= offset <= n - 80_000:
                raise NeroAPIError(f"Unexpected server window offset for {pdf.name}")
            if obj.get("decision") is not None:
                config = (obj["binary_sha256"], obj["decision_threshold"], obj["calibration"])
                if frozen is not None and frozen != config:
                    raise NeroAPIError("Hosted binary or calibration changed during this run.")
                frozen = config
        save_json(raw / pdf.with_suffix(".json").name, obj)
        result = dict(name=row["name"], family=row["family"], **{f: obj.get(f) for f in FIELDS})
        results.append(result)
        print(f"  {result['decision'] or result['decision_status'] or result['error'] or 'unscored'}", file=sys.stderr)
    with (args.out / "full_originals.csv").open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    out = {"pooled": summarize(results), "by_generator": {
        f: summarize([r for r in results if r["family"] == f])
        for f in sorted({r["family"] for r in results})}}
    save_json(args.out / "summary.json", out)
    print(json.dumps(out, indent=2))
    return int(bool(out["pooled"]["request_errors"]))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (NeroAPIError, OSError, ValueError, KeyError, ImportError) as exc:
        print(f"NERO full originals: {exc}", file=sys.stderr)
        sys.exit(1)
