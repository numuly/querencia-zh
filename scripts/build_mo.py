#!/usr/bin/env python3
"""Compile all canonical zh.po files into mo/zh/LC_MESSAGES/<domain>.mo."""
import glob, os, subprocess, sys
ROOT=os.environ.get('QUERENCIA_ZH_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def domain_of(po):
    podir=os.path.dirname(po)
    pots=glob.glob(os.path.join(podir,'*.pot'))
    if pots: return os.path.basename(pots[0])[:-4]
    if po.endswith('/querencia-anmeldung/po/zh.po'): return 'querencia-anmeldung'
    return os.path.basename(os.path.dirname(podir))
def main():
    outdir=os.path.join(ROOT,'mo/zh/LC_MESSAGES')
    os.makedirs(outdir,exist_ok=True)
    pos=sorted(glob.glob(ROOT+'/po/**/zh.po',recursive=True))
    ok=0
    for po in pos:
        dom=domain_of(po)
        out=os.path.join(outdir,dom+'.mo')
        r=subprocess.run(['msgfmt','--check','-o',out,po],capture_output=True,text=True)
        if r.returncode!=0:
            print(f'FAIL {dom}: {r.stderr.strip()}'); continue
        ok+=1
    print(f'build_mo: {ok}/{len(pos)} catalogs -> {outdir}')
    return 0 if ok==len(pos) else 1
if __name__=='__main__': sys.exit(main())
