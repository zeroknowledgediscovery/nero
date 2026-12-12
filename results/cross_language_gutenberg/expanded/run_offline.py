#!/usr/bin/env python3
"""Replay the cutoff analysis, rescore frozen texts, or regenerate and score translations offline."""
import argparse
import json
import subprocess
import sys
import zipfile
from pathlib import Path

from fetch_runtime import PACKAGES
from report import figure_data, paired_themes, summarize
from score import BINARY_SHA, csvrows, replay, writecsv
from translate import digest, translate_all


def local_models(runtime, cache):
    models = {}
    for lang, (package, expected) in PACKAGES.items():
        archive = runtime / package
        if not archive.is_file() or digest(archive.read_bytes()) != expected:
            raise ValueError(f'Missing or mismatched Argos package: {archive}')
        folder = cache / lang
        marker = folder / '.package-sha256'
        if not marker.is_file() or marker.read_text() != expected:
            with zipfile.ZipFile(archive) as z:
                for member in z.namelist():
                    if not (folder / member).resolve().is_relative_to(folder.resolve()):
                        raise ValueError('Invalid package member')
                z.extractall(folder)
            marker.write_text(expected)
        matches = list(folder.rglob('metadata.json'))
        if len(matches) != 1:
            raise ValueError(f'Expected one model under {folder}')
        models[lang] = matches[0].parent
    return models


def regenerate(data, report, runtime, out, threads):
    from prepare import COLS, generated
    input_rows = csvrows(data / 'inputs.csv')
    work = out / 'regenerated'
    for row in input_rows:
        row['path'] = str((data / row['path']).resolve())
    writecsv(work / 'inputs.csv', list(input_rows[0]), input_rows)
    rows = [r for r in csvrows(report / 'manifest.csv') if r['cohort'] == 'published']
    for row in rows:
        for side in ('en', 'target'):
            row[side + '_path'] = str((data / row[side + '_path']).resolve())
    checks = []
    reference = {(r['key'], r['target']): r for r in csvrows(report / 'translation_audit.csv')}
    for lang, model in local_models(runtime, out / 'models').items():
        translate_all(work / 'inputs.csv', model, work / 'translations', lang, threads)
        subset = work / lang
        generated(work, lang, subset)
        for row in csvrows(subset / 'manifest.csv'):
            for side in ('en', 'target'):
                row[side + '_path'] = str((subset / row[side + '_path']).resolve())
            rows.append(row)
        for record in (work / 'translations').glob(f'*_{lang}.json'):
            meta = json.loads(record.read_text())
            saved = reference[meta['key'], lang]['sha256']
            checks.append(dict(key=meta['key'], target=lang, recorded=saved, regenerated=meta['sha256'],
                               identical=int(saved == meta['sha256'])))
    writecsv(out / 'translation_checks.csv', list(checks[0]), checks)
    manifest = out / 'regenerated_manifest.csv'
    writecsv(manifest, COLS, rows)
    print(f"{sum(r['identical'] for r in checks)}/{len(checks)} regenerated texts match the frozen digests", flush=True)
    return manifest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=('replay', 'estimate', 'full'))
    p.add_argument('--results', type=Path, default=Path(__file__).resolve().parent / 'results')
    p.add_argument('--data', type=Path, help='Directory containing inputs.csv and texts/ in the offline kit')
    p.add_argument('--runtime', type=Path, help='Directory containing both pinned .argosmodel packages')
    p.add_argument('--binary', type=Path, help='Linux nero_new executable, bundled in the kit or repository bin/')
    p.add_argument('--out', type=Path, required=True, help='Separate output folder. NERO checkpoints can be resumed.')
    p.add_argument('--jobs', type=int, default=4)
    p.add_argument('--translation-threads', type=int, default=3)
    args = p.parse_args()
    report, out = args.results.resolve(), args.out.resolve()
    if report == out or report.is_relative_to(out):
        p.error('Choose a separate output folder')
    if args.jobs < 1 or args.translation_threads < 1:
        p.error('Worker and thread counts must be positive')
    out.mkdir(parents=True, exist_ok=True)
    if args.mode == 'replay':
        replay(csvrows(report / 'cutoffs.csv.gz'), out / 'pairs.csv')
    else:
        if not args.data or not args.binary:
            p.error('estimate and full require --data and --binary')
        data, binary = args.data.resolve(), args.binary.resolve()
        if digest(binary.read_bytes()) != BINARY_SHA:
            p.error('NERO executable checksum differs from the published run')
        if args.mode == 'full':
            if not args.runtime:
                p.error('full requires --runtime')
            manifest = regenerate(data, report, args.runtime.resolve(), out, args.translation_threads)
        else:
            rows = csvrows(report / 'manifest.csv')
            for row in rows:
                for side in ('en', 'target'):
                    row[side + '_path'] = str((data / row[side + '_path']).resolve())
            manifest = out / 'frozen_manifest.csv'
            writecsv(manifest, list(rows[0]), rows)
        subprocess.run([sys.executable, str(Path(__file__).with_name('score.py')), 'run', str(manifest),
                        str(binary), str(out), '--seeds', '20261212', '20261213', '--jobs', str(args.jobs)], check=True)
    docs, summaries = summarize(out / 'pairs.csv', report / 'source_frame.csv', report / 'catalog_candidates.csv', out)
    figure_data(docs, summaries, out / 'figure_data')
    paired_themes(docs, report / 'theme_map.csv', out)
    tables = ['pairs.csv', 'summary.csv', 'repeatability.csv', 'language_concordance.csv',
              'theme_summary.csv', 'theme_pairs.csv']
    secondary = report / 'decoder_replay_cutoffs.csv.gz'
    if args.mode == 'replay' and secondary.exists():
        import shutil
        from compare_decodes import compare
        other = out / 'independent_decodes'
        replay(csvrows(secondary), other / 'pairs.csv')
        shutil.copyfile(report / 'decoder_replay_manifest.csv', other / 'manifest.csv')
        compare(report, other, out)
        tables.extend(['decoder_replay.csv', 'decoder_replay_summary.csv'])
    for name in tables:
        frozen = report / name
        if frozen.exists():
            status = 'matches' if (out / name).read_bytes() == frozen.read_bytes() else 'differs from'
            print(f'{name} {status} the frozen reference')
            if args.mode == 'replay' and status != 'matches':
                raise ValueError('Replay disagrees with the frozen reference')
    print(f'{len(docs)} work-language-seed estimates in {out}')


if __name__ == '__main__':
    main()
