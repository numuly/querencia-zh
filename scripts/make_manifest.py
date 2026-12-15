#!/usr/bin/env python3
"""Generate manifest.json (single source of truth for translation nodes)."""
import glob, hashlib, json, os, re, subprocess, sys, datetime
ROOT=os.environ.get('QUERENCIA_ZH_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT,'scripts'))
from tools_parse import parse

MANUAL_DESKTOP={
 'querencia-kuerzel':['org.querencia.Kuerzel.desktop'],
 'querencia-lautstaerke':['org.querencia.Lautstaerke.desktop'],
}
SPECIAL={
 'querencia-anmeldung':'No .pot upstream: template is po/de.po (greeter patch uses tr()). Needs tests/sprache-texte.txt column for upstream.',
 'querencia-software':'POT lives under programm/po/querencia-software.pot.',
 'querencia-schnatter':'Optional add-on package; translated but not installed in the test VM.',
 'querencia-kuerzel':'Desktop Name=Tastenkürzel is German default; desktop_map has manual entries.',
 'querencia-lautstaerke':'Desktop Name=Lautstärkeregler is German default; desktop_map has manual entries.',
}
SHELL_DOMAINS={'querencia-shell':['querencia-dateien','querencia-dateiarbeit','querencia-desktop','querencia-kuerzel','querencia-lautstaerke','querencia-netzwerk','querencia-oberflaeche','querencia-panel']}

def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(65536), b''): h.update(b)
    return h.hexdigest()

def domain_of(po):
    podir=os.path.dirname(po)
    pots=glob.glob(os.path.join(podir,'*.pot'))
    if pots: return os.path.basename(pots[0])[:-4]
    return 'querencia-anmeldung'

def fetch_commit(repo):
    try:
        out=subprocess.check_output(['gh','api',f'repos/querencia-desktop/{repo}/commits/main','-q','.sha'],stderr=subprocess.DEVNULL,text=True,timeout=20).strip()
        return out or None
    except Exception:
        return None

def main():
    fetch='--fetch-commits' in sys.argv
    existing={}
    mp=os.path.join(ROOT,'manifest.json')
    if os.path.exists(mp):
        try:
            for n in json.load(open(mp)).get('nodes',[]): existing[n['id']]=n
        except Exception: pass
    commits={}
    nodes=[]
    for po in sorted(glob.glob(ROOT+'/po/**/zh.po',recursive=True)):
        dom=domain_of(po)
        pot=glob.glob(os.path.dirname(po)+'/*.pot')
        pot=pot[0] if pot else None
        rel=os.path.relpath(po,ROOT)
        parts=rel.split(os.sep) # po, repo, ...
        repo=parts[1]
        po_in_repo=os.sep.join(parts[2:])
        po_dir_in_repo=os.path.dirname(po_in_repo)
        entries=parse(po); pot_entries=parse(pot) if pot else entries
        translations={(e['ctxt'],e['id']):e for e in entries}
        same=0
        for pe in pot_entries:
            te=translations.get((pe['ctxt'],pe['id']))
            if te and te['strs'] and te['strs'][0]==(pe['plural'] or pe['id']): same+=1
        desktops=set()
        if pot:
            for e in parse(pot):
                for r in e['refs']:
                    for m in re.findall(r'(org\.querencia\.[A-Za-z0-9_.-]+\.desktop)\.in', r): desktops.add(m)
        desktops.update(MANUAL_DESKTOP.get(dom,[]))
        mo=os.path.join(ROOT,'mo/zh/LC_MESSAGES',dom+'.mo')
        if fetch or repo not in commits:
            if fetch: commits[repo]=fetch_commit(repo)
            else:
                commits[repo]=existing.get(dom,{}).get('source_commit')
        node={
            'id': dom,
            'repo': repo,
            'domain': dom,
            'source_kind': 'gettext-pot' if pot else 'greeter-de-po-template',
            'pot_path': os.path.relpath(pot,ROOT) if pot else None,
            'de_po_path': os.path.join(os.path.dirname(os.path.relpath(po,ROOT)),'de.po') if not pot else None,
            'zh_po_path': rel,
            'po_rel_in_repo': po_in_repo,
            'po_dir_rel_in_repo': po_dir_in_repo,
            'linguas_rel_in_repo': os.path.join(po_dir_in_repo,'LINGUAS') if pot else None,
            'mo_target': '/usr/share/locale/zh/LC_MESSAGES/'+dom+'.mo',
            'strings': len(pot_entries),
            'translated': len(entries),
            'unchanged_equal_source': same,
            'desktop_files': sorted(desktops),
            'source_commit': commits.get(repo),
            'zh_po_sha256': sha256(po),
            'mo_sha256': sha256(mo) if os.path.exists(mo) else None,
            'status': 'polished', 'last_verified': '2026-12-15',
            'special': SPECIAL.get(dom),
        }
        nodes.append(node)
    nodes.sort(key=lambda n:n['id'])
    total=sum(n['strings'] for n in nodes)
    out={
        'format': 1,
        'updated': datetime.date.today().isoformat(),
        'project': 'Querencia Desktop / Querencia OS Alpha 3.6 (Ubuntu 26.04 base)',
        'upstream_org': 'querencia-desktop',
        'locale': 'zh',
        'upstream_target_locale': 'zh_CN',
        'workdir': ROOT,
        'node_count': len(nodes),
        'total_strings': total,
        'repos': sorted(set(n['repo'] for n in nodes)),
        'shell_domains': SHELL_DOMAINS,
        'nodes': nodes,
    }
    json.dump(out,open(mp,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(f'manifest.json: {len(nodes)} nodes, {total} strings, {len(out["repos"])} repos -> {mp}')
if __name__=='__main__': main()
