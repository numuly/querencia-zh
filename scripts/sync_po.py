#!/usr/bin/env python3
"""Merge latest upstream .pot into local zh.po safely (uses msgmerge + tm.json for new strings).

Usage: sync_po.py [--apply]  (default: dry-run report only)
"""
import glob, json, os, shutil, subprocess, sys, tempfile
ROOT=os.environ.get('QUERENCIA_ZH_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT,'scripts'))
from tools_parse import parse, unq
def domain_of(po):
    podir=os.path.dirname(po); pots=glob.glob(os.path.join(podir,'*.pot'))
    if pots: return os.path.basename(pots[0])[:-4]
    return 'querencia-anmeldung'
def main():
    apply='--apply' in sys.argv
    tm={}
    if os.path.exists(ROOT+'/tm.json'):
        for e in json.load(open(ROOT+'/tm.json'))['entries']:
            tm[(e['domain'],e['ctxt'],e['msgid'])]=e['zh']
    total_new=0; total_filled=0
    for po in sorted(glob.glob(ROOT+'/po/**/zh.po',recursive=True)):
        dom=domain_of(po); podir=os.path.dirname(po); pots=glob.glob(os.path.join(podir,'*.pot'))
        if not pots:
            print(f'{dom:30} special (no .pot; template de.po) - manual update needed'); continue
        with tempfile.TemporaryDirectory() as td:
            merged=os.path.join(td,'merged.po')
            r=subprocess.run(['msgmerge','--no-fuzzy-matching','--quiet','-o',merged,po,pots[0]],capture_output=True,text=True)
            if r.returncode!=0:
                print(f'{dom}: msgmerge FAILED: {r.stderr.strip()}'); continue
            es=parse(merged)
            empty=[]; filled=0
            for e in es:
                if not e['id']: continue
                if not e['strs'] or not e['strs'][0].strip():
                    empty.append(e['id'])
            new_count=0
            texts={}
            for line in open(merged,encoding='utf-8'):
                pass
            # fill empty msgstr from tm by rewriting via msgattrib? simpler: patch po text block by block
            raw=open(merged,encoding='utf-8').read()
            if empty:
                # use tm to patch simple entries: reload blocks via regex splitting and replace first empty msgstr
                blocks=raw.strip('\n').split('\n\n')
                out=[]
                for b in blocks:
                    m=re.search(r'^msgid "((?:[^"\\\\]|\\\\.)*)"$',b,re.M)
                    mid=None
                    if m:
                        mid=unq(m.group(1))
                    mct=re.search(r'^msgctxt "((?:[^"\\\\]|\\\\.)*)"$',b,re.M)
                    ctxt=unq(mct.group(1)) if mct else None
                    if mid is not None and (dom,ctxt,mid) in tm:
                        val=tm[(dom,ctxt,mid)].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
                        nb, nsub = re.subn(r'^msgstr ""$', 'msgstr "'+val+'"', b, count=1, flags=re.M)
                        if nsub:
                            b=nb; filled+=1
                    out.append(b)
                patched='\n\n'.join(out)+'\n'
            else:
                patched=raw
            # count still empty in merged before fill minus exact replacements
            before_empty=len([e for e in parse(merged) if e['id'] and (not e['strs'] or not e['strs'][0].strip())])
            remaining=max(0, before_empty - filled)
            total_new+=remaining; total_filled+=filled
            print(f'{dom:30} entries={len([e for e in es if e["id"]])} tm_filled={filled} remaining_empty={remaining}')
            if apply:
                open(po,'w',encoding='utf-8').write(patched)
    print(f'sync_po: {"APPLIED" if apply else "DRY-RUN"}; remaining new entries={total_new}, tm filled={total_filled}')
if __name__=='__main__': main()
