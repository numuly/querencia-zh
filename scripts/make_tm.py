#!/usr/bin/env python3
"""Build translation memory tm.json from canonical po/**/zh.po."""
import glob, json, os, re, sys
ROOT=os.environ.get('QUERENCIA_ZH_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT,'scripts'))
from tools_parse import parse

def domain_of(po):
    podir=os.path.dirname(po)
    pots=glob.glob(os.path.join(podir,'*.pot'))
    if pots:
        return os.path.basename(pots[0])[:-4]
    if po.endswith('/querencia-anmeldung/po/zh.po'):
        return 'querencia-anmeldung'
    return os.path.basename(os.path.dirname(podir))

def main():
    entries=[]
    for po in sorted(glob.glob(ROOT+'/po/**/zh.po',recursive=True)):
        dom=domain_of(po)
        for e in parse(po):
            if not e['id']: continue
            entries.append({
                'domain': dom,
                'ctxt': e['ctxt'],
                'msgid': e['id'],
                'plural': e['plural'],
                'zh': e['strs'][0] if e['strs'] else '',
            })
    data={'format': 1, 'updated': '2026-12-15', 'count': len(entries), 'entries': entries}
    out=os.path.join(ROOT,'tm.json')
    json.dump(data,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(f'tm.json: {len(entries)} entries -> {out}')
if __name__=='__main__': main()
