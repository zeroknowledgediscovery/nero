#!/usr/bin/env python3
"""Reproduce exploratory source/genre and prompt-template AUCs from frozen CSVs.
No binary runs, classifier training, or test-set selection.
"""
import csv
import json
import math
import re
from bisect import bisect_left, bisect_right
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))

def write(name, rows):
    with (HERE / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def auc(neg, pos, key, sign=1):
    v = sorted(sign * float(x[key]) for x in neg)
    s = [sign * float(x[key]) for x in pos]
    assert all(map(math.isfinite, v + s))
    return sum((bisect_left(v, x) + bisect_right(v, x)) / 2 for x in s) / (len(v) * len(s)) if v and s else None

def family(s):
    if s.startswith("When "): return "Life challenge"
    if s.startswith("The hero"): return "Hero vs nemesis"
    if s.startswith("In a world"): return "Speculative world"
    if "is delighted when" in s: return "Competition"
    if "falls in love" in s: return "Romance"
    if "knows " in s and "stop" in s: return "Antagonist pursuit"
    return "Unclassified"

def english():
    a = read(HERE / "rank_summary.csv")
    assert len(a) == 50 and len({x["document"] for x in a}) == 50
    groups = {k: [x for x in a if x["category"] == k] for k in dict.fromkeys(x["category"] for x in a)}
    groups["arXiv ML"] = [x for x in a if re.match(r"arxiv(1910|2005|2204)", x["document"])]
    groups["arXiv astronomy"] = [x for x in a if re.match(r"arxiv(0704|1502|1303)", x["document"])]
    groups["All human"] = [x for x in a if x["group"] == "human"]
    groups["All AI"] = [x for x in a if x["group"] == "AI"]
    complete = lambda v: [x for x in v if x["q_complete"] == "1"]
    rows = []
    for k, v in groups.items():
        c = complete(v)
        q = [float(x["q_median_rate"]) for x in c]
        rows.append(dict(category=k,n=len(v),complete=len(c),q_first=sum(x["q_rank"]=="1" for x in c),median_q=median(q),min_q=min(q),max_q=max(q),median_anchors=median(int(x["q_anchors"]) for x in v),q_followed_by_u=sum(int(x["q_followed_by_u"]) for x in v),q_anchors=sum(int(x["q_anchors"]) for x in v)))
    write("genre_q_summary.csv", rows)
    rows = []
    for k in ["Gutenberg fiction","Gutenberg nonfiction","arXiv","arXiv ML","arXiv astronomy","All human"]:
        for g in ["Claude Sonnet 4","Gemini 2.5 Pro","GPT-5","All AI"]:
            h, a = complete(groups[k]), complete(groups[g])
            rows.append(dict(human_category=k,ai_generator=g,n_human=len(h),n_ai=len(a),auc=auc(h,a,"q_median_rate",-1)))
    write("genre_q_auc.csv", rows)

def heldout():
    a = read(ROOT / "notebooks/results012/test_predictions.csv")
    assert len(a) == 4179 and len({x["row_id"] for x in a}) == 4179
    assert all(x["split"] == "test" for x in a)
    topics = json.loads((ROOT / "api_data_collection/ai_data/topics.json").read_text())
    cats = ["Antagonist pursuit","Competition","Life challenge","Hero vs nemesis","Romance","Speculative world"]
    cohorts = ["claude","gemini","gpt5","gpt4o_api","gpt40_api"]
    assert len(topics) == 1000 and all(family(x) in cats for x in topics)
    human = [x for x in a if x["label"] == "0"]
    ai = [x for x in a if x["label"] == "1" and x["cohort"] in cohorts]
    for x in ai:
        m = re.fullmatch(r"topic:(\d+)", x["natural_group"])
        assert m and int(m[1]) < len(topics)
        x["topic"] = int(m[1])
        x["family"] = family(topics[x["topic"]])
    def paired(v):
        return [x for x in v if x["binoculars_ai"] and math.isfinite(float(x["binoculars_ai"]))]
    hp = paired(human)
    assert (len(human), len(ai), len(hp)) == (2734,1326,2666)
    rows = []
    for f in cats + ["All mapped"]:
        for c in cohorts + ["all"]:
            g = [x for x in ai if (c=="all" or x["cohort"]==c) and (f=="All mapped" or x["family"]==f)]
            gp = paired(g)
            row = dict(family=f,generator=c,n_ai=len(g),n_topics=len({x["topic"] for x in g}),n_human=len(human),n_ai_paired=len(gp),n_human_paired=len(hp))
            for name,h,p,k in [("zero",human,g,"nero_zero_shot"),("tuned",human,g,"nero_tuned"),("paired_zero",hp,gp,"nero_zero_shot"),("paired_tuned",hp,gp,"nero_tuned"),("binoculars",hp,gp,"binoculars_ai")]:
                z = auc(h,p,k)
                row[name] = f"{z:.8f}" if z is not None else ""
            rows.append(row)
    write("heldout_topic_auc.csv", rows)

if __name__ == "__main__":
    english()
    heldout()
