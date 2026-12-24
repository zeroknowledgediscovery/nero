"""Reconstruct the 40 original human API excerpts from locally authorized Gutenberg files."""
import argparse,csv,hashlib,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--source-root',required=True,type=Path,help='Local nero-data directory containing table_data/');p.add_argument('--out',required=True,type=Path);a=p.parse_args()
 src={r['document']:r for r in csv.DictReader(open(ROOT/'data/human_archive_selection.csv'))}
 rows=list(csv.DictReader(open(ROOT/'data/human_sample_manifest.csv')));assert len(rows)==40
 a.out.mkdir(parents=True,exist_ok=True)
 for r in rows:
  s=src[r['document']];raw=(a.source_root/s['source_relpath']).read_bytes();assert H(raw)==r['raw_sha256']==s['sha256']
  t=raw.decode('utf-8-sig')
  t=re.split(r'\*\*\* START OF [^\r\n]*\*\*\*',t,maxsplit=1)[-1]
  t=re.split(r'\*\*\* END OF [^\r\n]*\*\*\*',t,maxsplit=1)[0]
  chars=[];pos=[];pending=None
  for i,c in enumerate(t):
   for ch in c.lower():
    if ch.isspace():
     if chars and pending is None:pending=i
    elif 'a'<=ch<='z':
     if pending is not None:chars.append(' ');pos.append(pending);pending=None
     chars.append(ch);pos.append(i)
  start=int(r['source_start']);n=int(r['normalized_chars'])
  w=''.join(chars[start:start+n]).encode();assert H(w)==r['normalized_sha256']
  text=t[pos[start]:pos[start+n-1]+1].encode('utf-8');assert H(text)==r['sha256']
  (a.out/r['name']).write_bytes(text)
 print('Verified and reconstructed',len(rows),'original human excerpts')
if __name__=='__main__':main()
