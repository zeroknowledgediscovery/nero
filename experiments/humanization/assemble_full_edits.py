#!/usr/bin/env python3
"""Assemble full-length experimental editions from fixed editorial components.

Inputs: original archive, original manifest, prior opening line edits, fixed
interior passage plan, and the two interior line-edit files for each story.
No detector or classifier is called by this script.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
RULES = [
    (r"\bin order to\b", "to"),
    (r"\bfor the purpose of\b", "for"),
    (r"\bat the present time\b", "now"),
    (r"\bat that particular moment\b", "then"),
    (r"\beach and every\b", "every"),
    (r"\bthe entirety of\b", "all of"),
    (r"\bthe vast majority of\b", "most of"),
    (r"\bdue to the fact that\b", "because"),
    (r"\bby virtue of the fact that\b", "because"),
    (r"\btook a moment to pause\b", "paused"),
    (r"\bmade his way back to\b", "went back to"),
    (r"\bmade her way back to\b", "went back to"),
    (r"\bmade their way back to\b", "went back to"),
    (r"\bshook his head from side to side\b", "shook his head"),
    (r"\bshook her head from side to side\b", "shook her head"),
    (r"\bnodded his head\b", "nodded"),
    (r"\bnodded her head\b", "nodded"),
    (r"\bwhispered softly\b", "whispered"),
    (r"\breturned back to\b", "returned to"),
    (r"\bthe (?:very )?same exact\b", "the exact same"),
    (r"\bthe rest of the remainder of\b", "the rest of"),
    (r"\b(?:could not|would not|should not)\b", None),
    (r"\b(?:did not|does not|do not)\b", None),
    (r"\b(?:had not|have not|has not)\b", None),
    (r"\b(?:was not|were not|is not|are not)\b", None),
    (r"\bI am(?= (?:not |still |going |just |sure |sorry |afraid |fine |here\b|ready\b))", "I’m"),
    (r"\bI have been\b", "I’ve been"),
    (r"\bI will (?=(?:not |be |do |go |take |see |ask |tell |try |come |get |call |find |wait |stay |bring ))", "I’ll "),
    (r"\bwe are (?=(?:not |still |going |just |here\b|ready\b))", "we’re "),
    (r"\bthey are (?=(?:not |still |going |just |here\b|ready\b))", "they’re "),
]
NEG = dict(zip("could would should did does do had have has was were is are".split(),
               "couldn wouldn shouldn didn doesn don hadn haven hasn wasn weren isn aren".split()))
COMPILED = [(re.compile(pat, re.I), val) for pat, val in RULES]
HASH = lambda x: sha256(x).hexdigest()
NORMAL = lambda t: " ".join(re.sub(r"[^a-z\s]", "", t.lower()).split())


def line_pass(para, counts):
    original = para
    for i, (pat, val) in enumerate(COMPILED):
        def replace(m):
            old = m[0]
            if val is None:
                # Leave explicit emphatic constructions uncontracted.
                if re.match(r"\s+(?:only|just|so much|simply)\b", para[m.end():], re.I):
                    return old
                new = NEG[old.split()[0].lower()] + "’t"
            else:
                new = m.expand(val)
            if old.isupper():
                new = new.upper()
            elif old[0].isupper():
                new = new[0].upper() + new[1:]
            return new
        updated = pat.sub(replace, para)
        if updated != para:
            counts[str(i)] += 1
            para = updated
    # Preserve explicit formatting and all untouched narrative.
    return para, para != original


def paras(s):
    return re.split(r"\n\s*\n", s.strip())


def main():
    rows = json.loads((ROOT/"manifest.json").read_text())
    plan = json.loads((ROOT/"full_passage_plan.json").read_text())
    out = ROOT/"full_edits"
    out.mkdir(exist_ok=True)
    score_manifest = []
    audit = []
    for row in rows:
        name = row["name"]
        raw = (ROOT/"archive"/name).read_bytes()
        assert HASH(raw) == row["full_archive_sha256"]
        text = raw.decode("utf-8-sig")
        original = paras(text)
        end0 = row["excerpt_paragraphs"]
        spans = [[0,end0], *plan[name]]
        paths = [ROOT/"edited"/name, *[ROOT/"full_passages_edited"/f"{Path(name).stem}.{i}.txt" for i in (1,2)]]
        assert all(spans[i][1] <= spans[i+1][0] for i in range(2))
        counters = Counter()
        paragraphs_copyedited = 0
        current = 0
        new = []
        details = []
        for (i,j), path in zip(spans,paths):
            for p in original[current:i]:
                replacement, changed = line_pass(p,counters)
                paragraphs_copyedited += int(changed)
                new.append(replacement)
            edited = path.read_text().strip()
            orig_words = sum(len(s.split()) for s in original[i:j])
            edit_words = len(edited.split())
            assert .70 <= edit_words / orig_words <= 1.12, (name, path, orig_words, edit_words)
            assert NORMAL(edited)!=NORMAL(" ".join(original[i:j]))
            current_prefix = NORMAL("\n\n".join(new))
            start = len(current_prefix) + bool(current_prefix)
            new.extend(paras(edited))
            details.append(dict(original_para_start=i+1, original_para_end=j,
                                edit_normalized_start=start, edit_normalized_end=start+len(NORMAL(edited)),
                                original_words=orig_words, edited_words=edit_words))
            current = j
        for p in original[current:]:
            replacement, changed = line_pass(p,counters)
            paragraphs_copyedited += int(changed)
            new.append(replacement)
        b = ("\n\n".join(new)+"\n").encode("utf-8")
        (out/name).write_bytes(b)
        before, after = len(NORMAL(text)), len(NORMAL(b.decode()))
        assert 80_000 < after and .85 < after/before < 1.10 and HASH(b)!=HASH(raw)
        score_manifest.append(dict(name=name,family=row["family"],full_archive_sha256=HASH(b)))
        audit.append(dict(name=name, family=row["family"], source_sha256=HASH(raw),
                          edit_sha256=HASH(b), original_normalized_chars=before, edited_normalized_chars=after,
                          original_words=len(text.split()), edited_words=len(b.decode().split()),
                          deep_edit_spans=details, other_paragraphs_light_copyedited=paragraphs_copyedited,
                          rule_paragraph_counts=dict(counters)))
        print(name,before,after,paragraphs_copyedited)
    (ROOT/"full_edit_manifest.json").write_text(json.dumps(score_manifest,indent=2)+"\n")
    (ROOT/"full_edit_audit.json").write_text(json.dumps(audit,indent=2)+"\n")


if __name__=="__main__":
    main()
