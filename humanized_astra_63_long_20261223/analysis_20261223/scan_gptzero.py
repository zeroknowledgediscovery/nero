"""Optional OFFLINE input verification or explicitly authorized paid API re-scoring.

No requests are made without --send. An API response may change between versions;
the saved results are the reproducibility source of truth. Never retry an uncertain request.
"""
import argparse,csv,json,hashlib,os,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('cohort',choices=['ai','human']);p.add_argument('--texts',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--send',action='store_true');a=p.parse_args()
 rows=list(csv.DictReader(open(ROOT/'results'/f'gptzero_{a.cohort}.csv')))
 assert len(rows)==40
 inputs=[]
 for r in rows:
  name=r['name']+'.txt' if a.cohort=='ai' else r['document'].split(':')[1]
  b=(a.texts/name).read_bytes();assert H(b)==r['sha256'] and len(b.decode('utf-8'))<=150000
  inputs.append((name,b,r['gptzero_version']))
 print('Verified 40 exact inputs. Approximate word count:',sum(len(b.decode().split()) for _,b,_ in inputs))
 if not a.send:return
 key=os.environ['GPTZERO_API_KEY'];a.out.mkdir(parents=True,exist_ok=True)
 for name,b,version in inputs:
  f=a.out/(name+'.json');attempt=a.out/(name+'.attempt')
  if f.exists():
   j=json.loads(f.read_text());assert H(j['documents'][0]['inputText'].encode())==H(b);continue
  if attempt.exists():raise RuntimeError('Uncertain prior attempt; do not retry '+name)
  attempt.write_text(json.dumps(dict(name=name,sha256=H(b),version=version,timestamp=time.time())))
  payload=json.dumps(dict(document=b.decode(),modelVersion=version),ensure_ascii=False).encode()
  proc=subprocess.run(['curl','-sS','--max-time','180','--request','POST','https://api.gptzero.me/v2/predict/text','-H','Content-Type: application/json','-H','x-api-key: '+key,'--data-binary','@-','-w','\n%{http_code}'],input=payload,capture_output=True)
  if proc.returncode:raise RuntimeError('Uncertain request; no retry: '+name)
  body,status=proc.stdout.rsplit(b'\n',1)
  if status!=b'200':raise RuntimeError('HTTP '+status.decode()+'; no retry')
  j=json.loads(body);d=j['documents'][0];assert H(d['inputText'].encode())==H(b) and d['version']==version
  f.write_bytes(body)
 print('Completed all 40')
if __name__=='__main__':main()
