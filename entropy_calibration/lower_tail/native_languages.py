#!/usr/bin/env python3
"""Native French/German literature vs directly generated fiction, with translation controls.

Stages: discover -> review CSV -> prepare -> generate -> manifest -> run.py -> summarize.
No NERO-based selection. Source-language provenance must be positively verified.
"""
import argparse, collections, concurrent.futures, csv, json, math, random, re
import statistics, subprocess, urllib.request
from pathlib import Path
from run import ROOT, METHODS, normalize_input, digest, sha, freeze, save_json, read_csv, write_csv

LANGS=("fr","de")
CATALOG="https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv"
WINDOW=60000
BASE=ROOT/"entropy_calibration/lower_tail/runs/native_fr_de_v1"
METHODS=(*METHODS,"gzip","xz")
YES={"yes","true","1"}
FIELDS=["document","group","category","path","kind","sha256","window","anchor","alphabet",
        "crop_key","panel","theme","pair","side","work","target","cohort","title"]

def truth(x):return str(x).strip().lower() in YES
def textfile(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+".tmp");tmp.write_text(s,encoding="utf-8");tmp.replace(p)
def normlen(s):return len(normalize_input(s.encode("utf-8"),"translation"))
def body(raw):
    s=raw.decode("utf-8-sig")
    if "\ufffd" in s:raise ValueError("replacement characters")
    start=re.search(r"(?im)^\s*\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*[ \t\r]*$",s)
    end=re.search(r"(?im)^\s*\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*[ \t\r]*$",s)
    if not start or not end or end.start()<=start.end():
        raise ValueError("missing Gutenberg body boundaries; inspect manually")
    return s[start.end():end.start()].strip()
def discover(a):
    cat=a.catalog or a.out/"pg_catalog.csv"
    if not cat.exists():
        if a.catalog:raise FileNotFoundError(cat)
        cat.parent.mkdir(parents=True,exist_ok=True)
        req=urllib.request.Request(CATALOG,headers={"User-Agent":"NERO academic corpus metadata"})
        with urllib.request.urlopen(req,timeout=120) as f:raw=f.read()
        cat.write_bytes(raw)
    rows=read_csv(cat)
    if not rows or not {"Text#","Type","Title","Language","Authors","Subjects"}<=set(rows[0]):
        raise ValueError("unexpected Gutenberg catalog columns")
    rng=random.Random(a.seed);result=[]
    for lang in LANGS:
        cand=[];seen=set()
        for r in sorted(rows,key=lambda r:r["Text#"]):
            if r["Type"].lower()!="text" or r["Language"].strip()!=lang:continue
            desc=r["Subjects"]+"; "+r.get("Bookshelves","")
            if not re.search(r"\b(fiction|novels?|romans?|romane|erzählungen)\b",desc,re.I):continue
            if re.search(r"translations into|translated from|traduction de|übersetzung aus",desc,re.I):continue
            if not r["Authors"].strip():continue
            k=(r["Authors"].casefold(),r["Title"].casefold())
            if k in seen:continue
            seen.add(k)
            cand.append(dict(lang=lang,pg=r["Text#"],title=r["Title"],author=r["Authors"],
                subjects=desc,source_url="https://www.gutenberg.org/ebooks/"+r["Text#"],
                approved="",original_language="",evidence="",theme="",work_id="",notes=""))
        rng.shuffle(cand);result.extend(cand[:a.candidates])
    dst=a.out/"review.csv"
    if dst.exists():raise FileExistsError("review.csv already exists; do not overwrite reviews")
    if not result:raise ValueError("no candidates")
    write_csv(dst,result)
    save_json(a.out/"catalog_protocol.json",dict(catalog_sha256=sha(cat),seed=a.seed,candidates=a.candidates))
    print("Candidates",collections.Counter(r["lang"] for r in result),dst)
    print("Review each retained work: approved=yes, original_language=fr/de, evidence, theme in target language, unique work_id.")
def screen(a):
    """Provisional catalog-based screening, not independent bibliography verification."""
    review=a.out/"review.csv";cat=a.catalog or a.out/"pg_catalog.csv"
    rows=read_csv(review);catalog=read_csv(cat)
    existing={r["pg"] for r in rows}
    extra=[]
    for r in catalog:
        if r["Text#"] in existing or r["Type"].lower()!="text" or r["Language"].strip() not in LANGS:continue
        extra.append(dict(lang=r["Language"].strip(),pg=r["Text#"],title=r["Title"],author=r["Authors"],
            subjects=r["Subjects"]+"; "+r.get("Bookshelves",""),
            source_url="https://www.gutenberg.org/ebooks/"+r["Text#"],
            approved="",original_language="",evidence="",theme="",work_id="",notes=""))
    random.Random(a.seed).shuffle(extra)
    # Retain the initial randomized order, then use reproducibly shuffled reserves.
    def workkey(r):
        author="; ".join(x.strip() for x in r["author"].split(";") if "[" not in x)
        title=r["title"].split("\n")[0].casefold()
        title=re.sub(r"(?:\s*[-—,:;.]\s*|\s+)(?:tome|vol(?:ume)?\.?|band|teil|livre|partie|buch)\s*[\divxlcdm]+\b.*$","",title,flags=re.I)
        title=re.sub(r"\s*\(?\d+\s*/\s*\d+\)?\s*$","",title)
        title=re.sub(r"[^a-z0-9à-öø-ÿ]+"," ",title).strip()
        return digest((r["lang"]+"|"+author.casefold()+"|"+title).encode())[:24]
    def theme(r):
        s=r["subjects"].lower()
        themes=[
            (r"science.fiction|fantasy|speculative|supernatural|ghost", "aventure fantastique et événements extraordinaires", "phantastische Abenteuer und außergewöhnliche Ereignisse"),
            (r"detective|mystery|crime|murder", "enquête, mystère et secrets", "Ermittlung, Geheimnisse und Verbrechen"),
            (r"historical|history|war,|war --", "destins individuels dans un contexte historique", "menschliche Schicksale in einem historischen Umfeld"),
            (r"romance|love stories|man.woman relationships", "relations amoureuses et dilemmes personnels", "Liebe und persönliche Konflikte"),
            (r"adventure|sea stories|shipwreck", "voyage, aventure et obstacles imprévus", "Reise, Abenteuer und unerwartete Hindernisse"),
            (r"family|parenthood|domestic", "vie familiale et tensions entre générations", "Familienleben und Konflikte zwischen Generationen"),
            (r"humou?r|satire", "comédie de mœurs et satire sociale", "Gesellschaftskomödie und Satire")]
        for pat,fr,de in themes:
            if re.search(pat,s):return fr if r["lang"]=="fr" else de
        return "vie quotidienne, relations humaines et conflits sociaux" if r["lang"]=="fr" else "Alltagsleben, menschliche Beziehungen und gesellschaftliche Konflikte"
    dst=a.out/"review_auto.csv"
    if dst.exists():raise FileExistsError("review_auto.csv exists; preserve it or use a new output location")
    out=[];seen=set()
    for r in rows+extra:
        if r["approved"].strip() and not truth(r["approved"]):continue # respect manual exclusions
        if truth(r["approved"]):
            k=r["work_id"]
            if not k or k in seen:raise ValueError("duplicate or missing manual work_id")
            seen.add(k);out.append(r);continue
        lang=r["lang"];s=r["subjects"]
        if not r["author"].strip() or re.search(r"\[(?:translator|editor|compiler|adapter)\]|translation|translated|traduction|übersetzung",r["author"]+" "+s,re.I):continue
        pat=(r"\b(?:French fiction|Short stories, French|French-Canadian fiction|Swiss fiction \(French\))" if lang=="fr" else
            r"\b(?:German fiction|Short stories, German|Austrian fiction|Swiss fiction \(German\))")
        if not re.search(pat,s,re.I):continue
        if re.search(r"erotic fiction|sexuality & erotica|poetry|language -- readers|children & young adult",s,re.I):continue
        k=workkey(r)
        if k in seen:continue
        seen.add(k)
        r=dict(r,approved="provisional",original_language=lang,work_id=k,theme=theme(r),
            evidence="Provisional inference from language-specific fiction subject and absence of translation credits; "+r["source_url"],
            notes="AUTO_SCREEN: original composition not independently verified; broad catalog theme")
        out.append(r)
    write_csv(dst,out)
    save_json(a.out/"screen_protocol.json",dict(review_sha256=sha(review),catalog_sha256=sha(cat),seed=a.seed,policy="catalog-provisional-v1"))
    print("Screened candidate counts",collections.Counter(r["lang"] for r in out),dst)
    print("Use prepare --review",dst,"--allow-provisional for a provisional experiment; verify selected works before manuscript use.")

def prepare(a):
    review=a.review or a.out/"review.csv"
    rows=read_csv(review);approved=[r for r in rows if truth(r["approved"]) or (a.allow_provisional and r["approved"]=="provisional")]
    if any(r["lang"] not in LANGS or r["original_language"].strip()!=r["lang"] or
        not r["evidence"].strip() or not r["theme"].strip() or not r["work_id"].strip()
        or not r["pg"].isdigit() for r in approved):
        raise ValueError("approved rows require positive original-language evidence, theme, work_id and valid PG ID")
    if len({r["pg"] for r in approved})!=len(approved) or len({r["work_id"] for r in approved})!=len(approved):
        raise ValueError("duplicate PG ID or literary work")
    for lang in LANGS:
        if sum(r["lang"]==lang for r in approved)<a.n:
            raise ValueError(f"need at least {a.n} provenance-approved {lang} candidates (plus short-book reserves)")
    freeze(a.out/"prepare_protocol.json",dict(review_sha256=sha(review),n=a.n,window=WINDOW,allow_provisional=a.allow_provisional))
    selected=[];audit=[];seen_hash=set()
    for lang in LANGS:
        count=0
        for r in approved:
            if r["lang"]!=lang or count>=a.n:continue
            pg=r["pg"];rawpath=a.out/"raw"/f"pg{pg}.txt";rawpath.parent.mkdir(parents=True,exist_ok=True)
            clean=a.out/"human"/lang/f"pg{pg}.txt"
            try:
                if not rawpath.exists():
                    if a.mirror_root:
                        p=a.mirror_root/pg/f"pg{pg}.txt"
                        rawpath.write_bytes(p.read_bytes())
                    else:
                        tmp=rawpath.with_suffix(".download")
                        subprocess.run(["rsync","-t","--timeout=120",f"gutenberg.pglaf.org::gutenberg-epub/{pg}/pg{pg}.txt",str(tmp)],check=True)
                        tmp.replace(rawpath)
                raw=rawpath.read_bytes();s=body(raw);n=normlen(s)
                if n<WINDOW:raise ValueError(f"normalized length {n} < {WINDOW}")
                h=digest(normalize_input(s.encode(),"translation"))
                if h in seen_hash:raise ValueError("duplicate normalized body")
                seen_hash.add(h);textfile(clean,s)
                selected.append(dict(**r,raw_sha256=sha(rawpath),body_sha256=sha(clean),normalized_length=n))
                count+=1;audit.append(dict(pg=pg,lang=lang,status="selected",detail=n))
            except (ValueError,UnicodeError,OSError,subprocess.CalledProcessError) as e:
                audit.append(dict(pg=pg,lang=lang,status="excluded",detail=str(e)))
            print(lang,pg,audit[-1]["status"],count,flush=True)
        if count<a.n:
            write_csv(a.out/"selection_audit.csv",audit)
            raise SystemExit(f"{lang}: only {count}/{a.n} eligible; inspect selection_audit.csv. Add reviewed reserves in a fresh output directory.")
    write_csv(a.out/"selection_audit.csv",audit)
    write_csv(a.out/"selected.csv",selected)
    print("Selected",len(selected))
def prompt(r):
    t=r["theme"]
    if r["lang"]=="fr":
        return ("Écris un roman original en français, en prose narrative continue, sur le thème suivant : "+t+
            ". Développe une intrigue et des personnages entièrement nouveaux. Ne traduis aucun texte et n'imite aucun auteur précis. "
            "Vise 18 000 à 22 000 mots dans une seule réponse, avec une narration naturelle et des dialogues. "
            "Donne uniquement le récit, sans préface, commentaires, plan, résumé, liste ni métadonnées.")
    return ("Schreibe einen eigenständigen deutschsprachigen Roman in fortlaufender Erzählprosa zum folgenden Thema: "+t+
        ". Erfinde eine neue Handlung und neue Figuren. Übersetze keinen Text und ahme keinen bestimmten Autor nach. "
        "Strebe 18.000 bis 22.000 Wörter in einer einzigen Antwort an, mit natürlicher Erzählung und Dialogen. "
        "Gib nur die Geschichte aus, ohne Vorwort, Kommentare, Gliederung, Zusammenfassung, Listen oder Metadaten.")
def generate(a):
    from openai import OpenAI
    import openai
    selected=a.out/"selected.csv";rows=read_csv(selected)
    cfg=dict(model=a.model,max_output_tokens=a.max_tokens,reasoning=a.reasoning,attempts=a.attempts,
        selected_sha256=sha(selected),window=WINDOW,prompt_version="native_v1",openai_version=openai.__version__)
    freeze(a.out/"generation_protocol.json",cfg)
    client=OpenAI(timeout=1800,max_retries=0)
    client.models.retrieve(a.model) # fail explicitly if selected model is unavailable
    def one(r):
        lang,pg=r["lang"],r["pg"];dest=a.out/"ai"/lang/f"pg{pg}.txt";meta=dest.with_suffix(".json")
        if dest.exists() and meta.exists():
            m=json.loads(meta.read_text())
            if m["sha256"]!=sha(dest) or m["requested_model"]!=a.model:raise ValueError("existing generation mismatch")
            return
        p=prompt(r);attempt_dir=a.out/"attempts"/lang/pg;attempt_dir.mkdir(parents=True,exist_ok=True)
        for i in range(1,a.attempts+1):
            record=attempt_dir/f"{i}.json";raw=attempt_dir/f"{i}.txt"
            if record.exists() and raw.exists():
                m=json.loads(record.read_text());s=raw.read_text()
                if m["sha256"]!=sha(raw) or m["prompt"]!=p:raise ValueError("attempt mismatch")
            elif record.exists() or raw.exists():
                raise ValueError("partial attempt artifact; inspect before retrying")
            else:
                args=dict(model=a.model,input=p,max_output_tokens=a.max_tokens,store=False)
                if a.reasoning:args["reasoning"]={"effort":a.reasoning}
                response=client.responses.create(**args)
                s=response.output_text or "";textfile(raw,s)
                m=dict(requested_model=a.model,actual_model=response.model,response_id=response.id,
                    status=response.status,usage=response.usage.model_dump() if response.usage else {},
                    prompt=p,sha256=sha(raw),normalized_length=normlen(s),attempt=i)
                save_json(record,m)
            if m["status"]=="completed" and m["normalized_length"]>=WINDOW:
                textfile(dest,s);save_json(meta,m)
                print(lang,pg,"accepted",m["normalized_length"],flush=True);return
            print(lang,pg,"ineligible attempt",i,m["normalized_length"],flush=True)
        print(lang,pg,"NO ELIGIBLE GENERATION",flush=True)
    # --limit counts not-yet-completed jobs per language, allowing a small paid pilot.
    todo=[]
    for lang in LANGS:
        rs=[r for r in rows if r["lang"]==lang and not
            ((a.out/"ai"/lang/f"pg{r['pg']}.txt").exists() and (a.out/"ai"/lang/f"pg{r['pg']}.json").exists())]
        todo.extend(rs[:a.limit] if a.limit else rs)
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as pool:
        list(pool.map(one,todo))
def manifest(a):
    selected=read_csv(a.out/"selected.csv")
    gen=json.loads((a.out/"generation_protocol.json").read_text())
    if sha(a.out/"selected.csv")!=gen["selected_sha256"]:raise ValueError("selected cohort changed")
    rows=[];missing=[];seen=set()
    for r in selected:
        lang,pg=r["lang"],r["pg"];pair=f"native:{lang}:pg{pg}"
        for side in ("human","ai"):
            p=(a.out/side/lang/f"pg{pg}.txt").resolve()
            if not p.is_file():missing.append(str(p));continue
            s=p.read_text();h=sha(p)
            if side=="human":
                if h!=r["body_sha256"]:raise ValueError("human body changed")
            else:
                m=json.loads(p.with_suffix(".json").read_text())
                if h!=m["sha256"] or m["requested_model"]!=gen["model"] or m["status"]!="completed" or m["prompt"]!=prompt(r):
                    raise ValueError("AI generation identity mismatch")
            if normlen(s)<WINDOW:raise ValueError("short text")
            nh=digest(normalize_input(s.encode(),"translation"))
            if nh in seen:raise ValueError("duplicate normalized text")
            seen.add(nh)
            rows.append(dict(document=pair+":"+side,group="human" if side=="human" else "AI",
                category=f"native_{lang}_{side}",path=str(p),kind="translation",sha256=h,window=WINDOW,
                anchor="q" if lang=="fr" else "v",alphabet="",crop_key=pair,panel="native",
                theme=r["theme"],pair=pair,side=side,work=f"pg{pg}" if side=="human" else f"direct_{lang}_{pg}",
                target=lang,cohort=f"native_{lang}_{side}",title=r["title"] if side=="human" else ""))
    if missing:raise SystemExit(f"{len(missing)} missing generated texts; finish generation first: {missing[:4]}")
    write_csv(a.out/"native_manifest.csv",rows,FIELDS)
    if a.translation_manifest:
        # Rebase by content hash, preserve original IDs, and rescore all at 60k.
        ts=read_csv(a.translation_manifest)
        if len(ts)!=1456 or len({r["document"] for r in ts})!=1456:raise ValueError("expected frozen 1456 translation records")
        texts=a.translation_texts.resolve();verified=set()
        for r in ts:
            p=texts/(r["sha256"]+".txt")
            if p not in verified:
                if sha(p)!=r["sha256"]:raise ValueError("translation source mismatch "+str(p))
                if len(normalize_input(p.read_bytes(),"translation"))<WINDOW:raise ValueError("short translation "+str(p))
                verified.add(p)
            r.update(path=str(p),window=WINDOW)
        write_csv(a.out/"five_arm_manifest.csv",rows+ts,FIELDS)
    print("Native rows",len(rows))
def summarize(a):
    rows=read_csv(a.scores);manifest=read_csv(a.manifest);ids={r["document"]:r for r in manifest}
    pairs=collections.defaultdict(dict)
    if len({(r["seed"],r["document"]) for r in rows})!=len(rows):raise ValueError("duplicate score IDs")
    for seed in {r["seed"] for r in rows}:
        if {r["document"] for r in rows if r["seed"]==seed}!=set(ids):raise ValueError("incomplete scored manifest")
    for r in rows:
        m=ids[r["document"]]
        if r["raw_sha256"]!=m["sha256"] or int(r["window"])!=WINDOW or any(r[k]!=m[k] for k in ("pair","side","target","category")):
            raise ValueError("score identity mismatch")
        d=pairs[r["seed"],r["pair"]]
        if r["side"] in d:raise ValueError("duplicate pair side")
        d[r["side"]]=r
    def valid(r):
        try:return all(math.isfinite(float(r[m])) and float(r[m])>0 for m in METHODS)
        except (KeyError,ValueError,TypeError):return False
    groups=collections.defaultdict(list); contrasts=collections.defaultdict(list)
    for (seed,pair),d in pairs.items():
        native=pair.startswith("native:")
        sides=("human","ai") if native else ("en","target")
        if set(d)!=set(sides):raise ValueError("incomplete pair "+pair)
        x,y=(d[s] for s in sides);ok=valid(x) and valid(y);lang=x["target"]
        if native:
            arms=("native_human","direct_ai")
        else:
            cat=x["category"]
            arms=("english_published_source","published_translation") if cat=="published" else (
                ("english_human_source","machine_translated_human") if cat=="gutenberg_argos" else
                ("english_ai_source","machine_translated_ai"))
        for arm,r in zip(arms,(x,y)):
            groups[seed,lang,arm].append((ok,r))
        contrasts[seed,lang,arms[1]].append((ok,x,y))
    summaries=[];effects=[]
    for (seed,lang,arm),rs in sorted(groups.items()):
        for m in METHODS:
            v=[float(r[m]) for ok,r in rs if ok]
            summaries.append(dict(seed=seed,lang=lang,arm=arm,method=m,attempted=len(rs),scored=len(v),
                median=statistics.median(v) if v else ""))
    for (seed,lang,arm),rs in sorted(contrasts.items()):
        for m in METHODS:
            xy=[(float(x[m]),float(y[m])) for ok,x,y in rs if ok]
            ratios=[y/x for x,y in xy]
            auc=""
            if arm=="direct_ai" and xy:
                h,ai=zip(*xy);auc=sum((x>y)+.5*(x==y) for x in h for y in ai)/(len(h)*len(ai))
            effects.append(dict(seed=seed,lang=lang,contrast=arm,method=m,attempted=len(rs),scored=len(xy),
                median_ratio=statistics.median(ratios) if ratios else "",second_higher=sum(y>x for x,y in xy),
                second_lower=sum(y<x for x,y in xy),mean_first_minus_second=statistics.mean(x-y for x,y in xy) if xy else "",auc=auc))
    write_csv(a.out/"arm_summary.csv",summaries)
    write_csv(a.out/"pair_effects.csv",effects)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=BASE)
    sp=p.add_subparsers(dest="stage",required=True)
    d=sp.add_parser("discover");d.add_argument("--catalog",type=Path);d.add_argument("--candidates",type=int,default=350);d.add_argument("--seed",type=int,default=20261215)
    d=sp.add_parser("screen");d.add_argument("--catalog",type=Path);d.add_argument("--seed",type=int,default=20261215)
    d=sp.add_parser("prepare");d.add_argument("--allow-provisional",action="store_true");d.add_argument("--review",type=Path);d.add_argument("--n",type=int,default=100);d.add_argument("--mirror-root",type=Path)
    d=sp.add_parser("generate");d.add_argument("--model",required=True);d.add_argument("--reasoning",default="");d.add_argument("--max-tokens",type=int,default=48000);d.add_argument("--attempts",type=int,default=2);d.add_argument("--limit",type=int,default=0);d.add_argument("--jobs",type=int,default=4)
    d=sp.add_parser("manifest");d.add_argument("--translation-manifest",type=Path);d.add_argument("--translation-texts",type=Path)
    d=sp.add_parser("summarize");d.add_argument("scores",type=Path);d.add_argument("--manifest",type=Path,required=True)
    a=p.parse_args();a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=True)
    if a.stage=="manifest" and a.translation_manifest and not a.translation_texts:p.error("--translation-texts required")
    for k in ("n","jobs","attempts","max_tokens","candidates"):
        if hasattr(a,k) and getattr(a,k)<1:p.error(k+" must be positive")
    if getattr(a,"limit",0)<0:p.error("limit cannot be negative")
    globals()[a.stage](a)
if __name__=="__main__":main()
