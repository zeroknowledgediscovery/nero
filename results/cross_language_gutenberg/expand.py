"""Run from this directory with python expand.py /path/to/nero_new raw/
Supply the text files named <id>.txt listed in sources.csv, UTF-8, preserving line endings.
"""
import csv, hashlib, json, math, os, random, re, statistics, subprocess, sys, tempfile, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PAIRS = [
    ('fr','The Picture of Dorian Gray',174,14192),
    ('fr',"Gulliver's Travels",829,17640),
    ('fr','The Jungle Book',236,54183),
    ('fr','The War of the Worlds',36,60656),
    ('de','The Picture of Dorian Gray',174,44238),
    ('de','A Christmas Carol',46,22465),
    ('de','Adventures of Huckleberry Finn',76,64482),
    ('de','Tom Sawyer Abroad',91,65346),
]
N = 80000
binary = Path(sys.argv[1]).resolve()
assert hashlib.sha256(binary.read_bytes()).hexdigest() == '9f8f5e4b128e3c6bcf96c8930f74de430bc2c42cffb322f9d8b7ff9346a20486'
env = dict(os.environ, OMP_NUM_THREADS='1', OMP_THREAD_LIMIT='1')

def measure(args):
    target,title,lang,gid = args
    raw = (Path(sys.argv[2])/f'{gid}.txt').read_bytes()
    t = raw.decode('utf-8-sig').replace('\r\n','\n')
    assert 'Language: '+{'fr':'French','en':'English','de':'German'}[lang] in t
    t = re.split(r'\*\*\*\s*START OF (?:THIS|THE) PROJECT GUTENBERG EBOOK .*?\*\*\*',t,maxsplit=1,flags=re.S|re.I)[1]
    t,_ = re.split(r'\*\*\*\s*END OF (?:THIS|THE) PROJECT GUTENBERG EBOOK',t,maxsplit=1,flags=re.I)
    if gid == 65346:  # First of two works in this volume.
        t,_ = t.split('\nTom, der kleine Detektiv.\n')
        t = t[t.index('_Tom Sawyer_ im _Luftballon_.'):]
    t = t.lower().replace('œ','oe').replace('æ','ae').replace('ß','ss')
    t = ''.join(c for c in unicodedata.normalize('NFKD',t) if not unicodedata.combining(c))
    doc = ' '.join(re.sub(r'[^a-z\s]','',t).split()).encode('ascii')
    assert len(doc) >= N
    anchor = 'v' if target=='de' else 'q'
    rng = random.Random('20261211:en'+target+':'+title)
    rows, rates = [], []
    with tempfile.TemporaryDirectory() as tmp:
        inp,out = Path(tmp)/'text.txt',Path(tmp)/'rate.json'
        for m in range(41):
            start = int(rng.random()*(len(doc)-N+1))
            inp.write_bytes(doc[start:start+N])
            out.unlink(missing_ok=True)
            subprocess.run([binary,'-f',inp,'-w',str(ord(anchor)-97),'-x','0','-R','1','-d','200000','-M',str(m),'--shared-counts','-o',out],check=True,timeout=90,env=env,capture_output=False)
            rate = json.loads(out.read_text())['entropy_rate'][m]
            if rate and math.isfinite(rate) and rate>0:
                rates.append(rate)
            rows.append([target,anchor,gid,m,start,rate])
    result = [target,anchor,title,lang,gid,len(doc),len(rates),statistics.median(rates),hashlib.sha256(raw).hexdigest()]
    print(result[:-1],flush=True)
    return result,rows

with ThreadPoolExecutor(6) as pool:
    data = list(pool.map(measure,[(l,t,s,i) for l,t,e,a in PAIRS for s,i in [('en',e),(l,a)]]))
for name,header,body in [
    ('new_texts','target anchor title language gutenberg_ids normalized_symbols usable_cutoffs rate raw_sha256',[x for x,_ in data]),
    ('new_cutoffs','target anchor id cutoff start rate',[r for _,rows in data for r in rows])]:
    with open(name+'.csv','w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(body)
