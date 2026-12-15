#!/usr/bin/env python3
"""Export per-repo upstream-ready files (zh_CN.po) and notes into export/."""
import json, os, shutil
ROOT=os.environ.get('QUERENCIA_ZH_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def main():
    m=json.load(open(ROOT+'/manifest.json'))
    outroot=os.path.join(ROOT,'export')
    shutil.rmtree(outroot,ignore_errors=True)
    notes={}
    for n in m['nodes']:
        repo=n['repo']; rel=n['po_rel_in_repo']
        dst_rel=rel[:-len('zh.po')]+'zh_CN.po'
        dst=os.path.join(outroot,repo,dst_rel)
        os.makedirs(os.path.dirname(dst),exist_ok=True)
        text=open(os.path.join(ROOT,n['zh_po_path']),encoding='utf-8').read()
        text=text.replace('"Language: zh\\n"','"Language: zh_CN\\n"',1)
        open(dst,'w',encoding='utf-8').write(text)
        nt=notes.setdefault(repo,{'nodes':[],'linguases':[],'desktops':[]})
        nt['nodes'].append(f"{n['domain']} ({n['strings']} strings) -> {dst_rel}")
        if n.get('linguas_rel_in_repo'): nt['linguases'].append(n['linguas_rel_in_repo']+'  (+ zh_CN)')
        nt['desktops'] += n.get('desktop_files',[])
    for repo,nt in notes.items():
        lines=[f'# Upstream export: {repo}','',f'Source commits: see manifest.json in https://github.com/numuly/querencia-zh','',
               '## Catalogs to add/replace','']+['- '+x for x in nt['nodes']]+['',
               '## LINGUAS to update (add zh_CN)','']+['- '+x for x in sorted(set(nt['linguases'])) or ['(none: greeter installs all po/*.po)']]+['']
        if nt['desktops']:
            lines+=['## Desktop files to regenerate with werkzeug/i18n.py desktop','']+['- '+x for x in sorted(set(nt['desktops']))]+['']
        lines+=['## Required non-translation changes',f'See https://github.com/numuly/querencia-zh/blob/main/docs/UPSTREAM.md','']
        open(os.path.join(outroot,repo,'NOTES.md'),'w',encoding='utf-8').write('\n'.join(lines))
    print(f'exported {len(m["nodes"])} catalogs into {outroot}')
if __name__=='__main__': main()
