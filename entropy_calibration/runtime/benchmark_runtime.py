"""Run from the repository root with Python 3 on Linux."""
import csv, hashlib, json, os, platform, re, subprocess, tempfile, time
from pathlib import Path
from statistics import median
import sys

root = Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve()
binary = root / "bin/nero_new"
source = root / "api_data_collection/generated_txt/api_gpt5.0/gpt_five0.txt"
sample = re.sub("[^a-z ]","",re.sub(r"\s+"," ",source.read_text().lower()))[:80000]
assert len(sample)==80000
print(platform.platform(), platform.python_version(),hashlib.sha256(binary.read_bytes()).hexdigest(),hashlib.sha256(sample.encode()).hexdigest(),flush=True)
env = dict(os.environ, OMP_NUM_THREADS="1", OMP_THREAD_LIMIT="1")
def run(shared, letters):
    start = time.perf_counter()
    profiles = []
    for anchor in letters:
        args=[str(binary),"-f",str(inp),"-w",str(anchor),"-d","200000","-M","40","-x","0","-R","1","-o",str(out)]
        subprocess.run(args + (["--shared-counts"] if shared else []), check=True,env=env,stdout=subprocess.DEVNULL)
        prof=json.loads(out.read_text())["entropy_rate"]
        assert len(prof)==41
        profiles.append(prof)
    estimates = sorted(median(x for x in prof if x>0) for prof in profiles)
    summary=median(estimates[:2])
    return time.perf_counter()-start,profiles,summary
with tempfile.TemporaryDirectory() as td,open("runtime.csv","w") as csvfile:
    inp=Path(td)/"input.txt"
    out=Path(td)/"profile.json"
    inp.write_text(sample)
    writer=csv.writer(csvfile)
    writer.writerow(["trial","q_shared_s","q_separate_s","all_shared_s","q02"])
    rows=[]
    for i in range(5):
        pair={v:run(v,[16]) for v in ([True,False] if i%2==0 else [False,True])}
        assert pair[True][1]==pair[False][1]
        duration,profiles,q02=run(True,range(26))
        assert profiles[16]==pair[True][1][0]
        row=[i+1,pair[True][0],pair[False][0],duration,q02]
        print(row,flush=True)
        rows.append(row)
        writer.writerow(row)
        csvfile.flush()
    print("Medians",list(map(median,zip(*rows))))
