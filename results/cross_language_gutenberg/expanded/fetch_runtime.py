#!/usr/bin/env python3
"""One-time online preparation of an offline CPU translation kit for the active Python platform."""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path
from urllib.request import urlopen

PACKAGES = {
    'fr':('translate-en_fr-1_9.argosmodel','3a65ed83364f4e7b06e30f9dd823db1934899ed3ce839e63f46dc7b09dc797b4'),
    'de':('translate-en_de-1_3.argosmodel','6cd847f0c06c9c66013e6b0932e07fd54a6d90894659c02bf6c5247b72fb25b1'),
}

def fetch(out):
    out.mkdir(exist_ok=True,parents=True)
    for lang,(name,expected) in PACKAGES.items():
        dst=out/name
        if dst.is_file() and hashlib.sha256(dst.read_bytes()).hexdigest()==expected:continue
        tmp=dst.with_suffix('.part')
        for base in ('https://argos-net.com/v1/','https://data.argosopentech.com/argospm/v1/'):
            try:
                with urlopen(base+name,timeout=90) as stream,tmp.open('wb') as f:
                    while block:=stream.read(1024*1024):f.write(block)
                if hashlib.sha256(tmp.read_bytes()).hexdigest()!=expected:raise ValueError('Unexpected checksum')
                tmp.replace(dst)
                break
            except (OSError,ValueError) as exc:
                tmp.unlink(missing_ok=True)
                print(name,exc,flush=True)
        else:raise RuntimeError(f'Cannot stage the identified {lang} package')
    subprocess.run([sys.executable,'-m','pip','download','--only-binary=:all:', '--dest',str(out/'wheels'),
        'ctranslate2==4.9.2','sentencepiece==0.2.3','numpy==2.4.6','PyYAML==6.0.4'],check=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('out',type=Path)
    fetch(p.parse_args().out)
