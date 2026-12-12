#!/usr/bin/env python3
"""Translate all staged English excerpts with local Argos weights. No network calls."""
import argparse
import csv
import hashlib
import json
import os
import platform
import re
from pathlib import Path

SOURCE_CHARS = 80_000
SEGMENTS = re.compile(r'(?<=[.!?])\s+|\n+')
ENGINE = 'argos-ct2-beam2-128-rescue-v3'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def atom(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'.{path.name}.{os.getpid()}.tmp')
    tmp.write_bytes(data)
    tmp.replace(path)


def checksum_model(root):
    paths = [root / 'sentencepiece.model', *sorted((root / 'model').glob('*'))]
    result = hashlib.sha256()
    for path in paths:
        if path.is_file():
            with path.open('rb') as stream:
                result.update(str(path.relative_to(root)).encode() + b'\0')
                result.update(hashlib.file_digest(stream, 'sha256').digest())
    return result.hexdigest()


def translate_all(inputs, root, out, target, threads):
    import ctranslate2 as ct
    import sentencepiece as sp
    meta = json.loads((root / 'metadata.json').read_text())
    if (meta['from_code'], meta['to_code']) != ('en', target):
        raise ValueError(f'Wrong translation direction in {root}')
    tokenizer = sp.SentencePieceProcessor(model_file=str(root / 'sentencepiece.model'))
    model = ct.Translator(str(root / 'model'), device='cpu', compute_type='int8',
                          inter_threads=1, intra_threads=threads)
    settings = dict(engine=ENGINE, target=target, model_sha256=checksum_model(root),
                    package_version=meta['package_version'], ct2=ct.__version__,
                    sentencepiece=sp.__version__)
    cpu = platform.processor() or platform.machine()
    cpuinfo = Path('/proc/cpuinfo')
    if cpuinfo.is_file():
        cpu = next((line.partition(':')[2].strip() for line in cpuinfo.read_text().splitlines()
                    if line.startswith('model name')), cpu)
    runtime_context = dict(machine=platform.machine(), cpu=cpu, threads=threads,
                           compute_type='int8', cpu_isa=os.environ.get('CT2_FORCE_CPU_ISA','auto'))
    with inputs.open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        key = row['key']
        if not re.fullmatch(r'[A-Za-z0-9_-]+', key):
            raise ValueError(f'Invalid source key {key!r}')
        raw = (inputs.parent / row['path']).read_bytes()
        if digest(raw) != row['sha256']:
            raise ValueError(f'English source digest mismatch for {key}')
        passage = raw.decode('utf-8')
        if len(passage) != SOURCE_CHARS:
            raise ValueError(f'{key} is not a staged {SOURCE_CHARS}-character excerpt')
        record = out / f'{key}_{target}.json'
        output = out / f'{key}_{target}.txt'
        signature = dict(settings, source_sha256=digest(raw), key=key)
        if record.exists() and output.exists():
            old = json.loads(record.read_text())
            compatible = old.get('engine') in {ENGINE, 'argos-ct2-beam2-128-split-overlength-v2', 'argos-ct2-beam2-128-256-v1'}
            if compatible and old.get('runtime_context',runtime_context)==runtime_context and all(old.get(k) == v for k,v in signature.items() if k!='engine') and digest(output.read_bytes()) == old.get('sha256'):
                # Older runs only returned completed documents when no new rescue rule was needed.
                continue
        tokenized = [tokenizer.encode(p, out_type=str) for p in SEGMENTS.split(passage) if p.strip()]
        chunks = [seq[i:i+128] for seq in tokenized for i in range(0, len(seq), 128)]
        if not chunks or sum(map(len, chunks)) != sum(map(len, tokenized)):
            raise ValueError(f'Lost input in segmentation of {key}')
        def decode(batch):
            return model.translate_batch(batch, batch_type='tokens', max_batch_size=512,
                    beam_size=2, num_hypotheses=1, max_input_length=128, max_decoding_length=256)

        rescue = {'single_token_retries':0, 'source_tokens_copied':0}
        def finish(tokens, result):
            pieces = result.hypotheses[0]
            if len(pieces) < 256:
                return [tokenizer.decode(pieces).replace('▁', ' ')]
            if len(tokens) < 2:
                rescue['single_token_retries'] += 1
                trial = model.translate_batch([tokens], beam_size=1, max_input_length=1,
                          max_decoding_length=256, repetition_penalty=1.2, no_repeat_ngram_size=3)
                pieces = trial[0].hypotheses[0]
                if pieces and len(pieces)<256:
                    return [tokenizer.decode(pieces).replace('▁',' ')]
                # Preserve this irreducible source token and expose the intervention in the manifest.
                rescue['source_tokens_copied'] += 1
                return [tokenizer.decode(tokens).replace('▁',' ')]
            mid = len(tokens)//2
            halves = [tokens[:mid], tokens[mid:]]
            return [text for half, prediction in zip(halves, decode(halves), strict=True)
                    for text in finish(half, prediction)]

        segments = [text for chunk, pred in zip(chunks, decode(chunks), strict=True)
                    for text in finish(chunk, pred)]
        # Keep blank lines for empty output chunks and record their count, as in the four-excerpt pilot.
        data = '\n'.join(segments).encode('utf-8')
        if not data.strip():
            raise ValueError(f'Empty translation for {key}')
        atom(output, data)
        atom(record, (json.dumps(dict(signature, runtime_context=runtime_context, sha256=digest(data), chunks=len(chunks), decoded_segments=len(segments),
             empty_chunks=sum(not s.strip() for s in segments), **rescue), sort_keys=True)+'\n').encode())
        print(key, target, len(passage), len(data), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('inputs', type=Path, help='CSV with key,path,sha256 for staged UTF-8 excerpts')
    p.add_argument('model', type=Path, help='extracted Argos package containing metadata.json')
    p.add_argument('out', type=Path)
    p.add_argument('--target', required=True, choices=('fr','de'))
    p.add_argument('--threads', type=int, default=3)
    a = p.parse_args()
    translate_all(a.inputs, a.model, a.out, a.target, a.threads)
