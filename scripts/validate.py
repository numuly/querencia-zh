#!/usr/bin/env python3
"""Strict validation of all Querencia zh catalogs + workspace metadata."""
import glob, json, os, re, subprocess, sys
ROOT=os.environ.get('QUERENCIA_ZH_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT,'scripts'))
from tools_parse import parse

def src_of(e): return e['plural'] if e.get('plural') else e['id']
def is_url(s): return s.startswith('http://') or s.startswith('https://')
def is_format(s): return ('%' in s and not re.search(r'[a-z]{3,}',s)) or not re.search(r'[A-Za-z]',s)
def is_kw(s): return bool(re.match(r'^[A-Za-z0-9+.-]+(?:;[A-Za-z0-9+.-]+)*;$',s))
def mn(s): return len(re.findall(r'(?<!_)_(?=[^_\s])',s))
def ph(s): return sorted(re.findall(r'\{[A-Za-z0-9_]+\}',s))
def real_mnemonic(s):
    if s.count('_')!=1: return False
    if '%' in s: return False
    if '{' in s and re.search(r'\{[^}]*_',s): return False
    if re.search(r'</?[a-z]|LABWC_PID|zwlr_|_v\d',s): return False
    return bool(re.search(r'(?<!_)_(?=[A-Za-z])',s))

def check_pair(dom, s, t, errs):
    if not t or not t.strip(): errs.append(f'{dom}: EMPTY {s!r}'); return
    if is_url(s) or is_format(s):
        if t!=s: errs.append(f'{dom}: KEEP {s!r} -> {t!r}')
        return
    if is_kw(s):
        if not re.match(r'^[^;]+(?:;[^;]+)*;$',t) or '；' in t:
            errs.append(f'{dom}: KW {s!r} -> {t!r}')
        return
    if ph(s)!=ph(t): errs.append(f'{dom}: PLACEHOLDER {s!r} -> {t!r}')
    if mn(s)!=mn(t): errs.append(f'{dom}: MNEMONIC {s!r} -> {t!r}')
    if s.endswith('\n')!=t.endswith('\n'): errs.append(f'{dom}: NEWLINE {s!r}')
    if s.startswith(' ')!=t.startswith(' ') or s.endswith(' ')!=t.endswith(' '): errs.append(f'{dom}: SPACE {s!r}')
    if real_mnemonic(s):
        markers=re.findall(r'\(_[A-Za-z]\)',t)
        rest=re.sub(r'\(_[A-Za-z]\)','',t)
        if len(markers)!=1 or '_' in rest:
            errs.append(f'{dom}: MNEMONIC-STYLE {s!r} -> {t!r}')

def domain_of(po):
    podir=os.path.dirname(po); pots=glob.glob(os.path.join(podir,'*.pot'))
    if pots: return os.path.basename(pots[0])[:-4]
    if po.endswith('/querencia-anmeldung/po/zh.po'): return 'querencia-anmeldung'
    return os.path.basename(os.path.dirname(podir))

def main():
    errs=[]; warns=[]; total=0; nodes=0
    for po in sorted(glob.glob(ROOT+'/po/**/zh.po',recursive=True)):
        dom=domain_of(po); nodes+=1
        podir=os.path.dirname(po); pots=glob.glob(os.path.join(podir,'*.pot'))
        tmpl=parse(pots[0]) if pots else parse(os.path.join(ROOT,'po/querencia-anmeldung/po/de.po'))
        zs=parse(po); zmap={}
        for e in zs:
            if e['fuzzy']: errs.append(f'{dom}: FUZZY {e["id"]!r}')
            key=(e['ctxt'],e['id'])
            if key in zmap: errs.append(f'{dom}: DUPLICATE {key!r}')
            zmap[key]=e
        for te in tmpl:
            if not te['id']: continue
            total+=1
            key=(te['ctxt'],te['id']); ze=zmap.get(key)
            if not ze:
                errs.append(f'{dom}: MISSING {te["id"]!r}'); continue
            t=ze['strs'][0] if ze['strs'] else ''
            s=src_of(te)
            check_pair(dom,s,t,errs)
        # unknown extra entries
        tmpl_keys={(e['ctxt'],e['id']) for e in tmpl if e['id']}
        for k in zmap:
            if k not in tmpl_keys: warns.append(f'{dom}: EXTRA {k!r}')
        r=subprocess.run(['msgfmt','--check','-o','/dev/null',po],capture_output=True,text=True)
        if r.returncode!=0: errs.append(f'{dom}: msgfmt --check failed: {r.stderr.strip()}')
    # workspace metadata
    mp=os.path.join(ROOT,'manifest.json')
    if os.path.exists(mp):
        m=json.load(open(mp))
        if m.get('node_count')!=nodes: errs.append(f'manifest node_count {m.get("node_count")} != {nodes}')
        if m.get('total_strings')!=total: errs.append(f'manifest total_strings {m.get("total_strings")} != {total}')
        def _sha(path):
            import hashlib
            h=hashlib.sha256()
            with open(path,'rb') as f:
                for b in iter(lambda:f.read(65536), b''): h.update(b)
            return h.hexdigest()
        for n in m.get('nodes',[]):
            po=os.path.join(ROOT,n['zh_po_path'])
            if not os.path.exists(po):
                errs.append(f'manifest missing po: {n["zh_po_path"]}'); continue
            if n.get('zh_po_sha256') and _sha(po)!=n['zh_po_sha256']:
                warns.append(f'{n["id"]}: manifest zh_po_sha256 stale (run ops.sh build)')
            mo=os.path.join(ROOT,'mo/zh/LC_MESSAGES',n['id']+'.mo')
            if not os.path.exists(mo):
                errs.append(f'{n["id"]}: missing mo {mo}')
            elif n.get('mo_sha256') and _sha(mo)!=n['mo_sha256']:
                warns.append(f'{n["id"]}: manifest mo_sha256 stale (run ops.sh build)')
    else: warns.append('manifest.json missing')
    tmf=os.path.join(ROOT,'tm.json')
    if os.path.exists(tmf):
        tm=json.load(open(tmf))
        if tm.get('count')!=total: errs.append(f'tm.json count {tm.get("count")} != {total}')
    else: warns.append('tm.json missing')
    if not os.path.exists(os.path.join(ROOT,'desktop_map.json')): warns.append('desktop_map.json missing')
    for w in warns[:20]: print('WARN',w)
    for e in errs[:80]: print('FAIL',e)
    print(f'validated {nodes} nodes / {total} entries; errors={len(errs)} warnings={len(warns)}')
    return 1 if errs else 0
if __name__=='__main__': sys.exit(main())
