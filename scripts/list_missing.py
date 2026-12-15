#!/usr/bin/env python3
"""List untranslated/empty/fuzzy entries in po/**/zh.po and write work/missing/*.jsonl for translation agents."""
import glob, json, os, sys
ROOT=os.environ.get('QUERENCIA_ZH_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT,'scripts'))
from tools_parse import parse
def domain_of(po):
    podir=os.path.dirname(po); pots=glob.glob(os.path.join(podir,'*.pot'))
    if pots: return os.path.basename(pots[0])[:-4]
    if po.endswith('/querencia-anmeldung/po/zh.po'): return 'querencia-anmeldung'
    return os.path.basename(os.path.dirname(podir))
def main():
    outdir=os.path.join(ROOT,'work/missing'); os.makedirs(outdir,exist_ok=True)
    total=0
    for po in sorted(glob.glob(ROOT+'/po/**/zh.po',recursive=True)):
        dom=domain_of(po); podir=os.path.dirname(po); pots=glob.glob(os.path.join(podir,'*.pot'))
        tmpl=parse(pots[0]) if pots else parse(os.path.join(ROOT,'po/querencia-anmeldung/po/de.po'))
        zmap={(e['ctxt'],e['id']):e for e in parse(po)}
        rows=[]
        for i,te in enumerate(tmpl):
            if not te['id']: continue
            ze=zmap.get((te['ctxt'],te['id']))
            if not ze or not ze['strs'] or not ze['strs'][0].strip() or ze['fuzzy']:
                rows.append({'i':i,'domain':dom,'ctxt':te['ctxt'],'id':te['id'],'plural':te.get('plural'),'comments':te.get('comments',[]),'source':te['id'] if not te.get('plural') else te['plural']})
        if rows:
            path=os.path.join(outdir,dom+'.jsonl')
            with open(path,'w',encoding='utf-8') as f:
                for r in rows: f.write(json.dumps(r,ensure_ascii=False)+'\n')
            print(f'{dom}: {len(rows)} missing -> {path}')
            total+=len(rows)
        else:
            try: os.remove(os.path.join(outdir,dom+'.jsonl'))
            except FileNotFoundError: pass
    print(f'list_missing: {total} entries to translate')
    return 0
if __name__=='__main__': sys.exit(main())
