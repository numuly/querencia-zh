#!/usr/bin/env python3
"""Add/update [zh] Name/GenericName/Comment/Keywords in Querencia .desktop files.

Usage: patch_desktop.py [--root /] [--map /root/querencia-zh/desktop_map.json]
  --root /mnt/ubu  # patch an offline-mounted VM root
  --root /         # patch the running system (inside VM)
"""
import argparse, glob, json, os, re
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--root', default='/')
    ap.add_argument('--map', default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'desktop_map.json'))
    args=ap.parse_args()
    m=json.load(open(args.map,encoding='utf-8'))
    root=args.root.rstrip('/')
    files=sorted(glob.glob(root+'/usr/share/applications/org.querencia.*.desktop'))
    if not files:
        raise SystemExit(f'no org.querencia.*.desktop under {root}/usr/share/applications')
    patched=0
    for f in files:
        lines=open(f,encoding='utf-8').read().splitlines(); out=[]
        for line in lines:
            if re.match(r'^(Name|GenericName|Comment|Keywords)\[zh(_CN)?\]=',line):
                continue
            out.append(line)
            mm=re.match(r'^(Name|GenericName|Comment|Keywords)=(.*)$',line)
            if mm:
                k,v=mm.group(1),mm.group(2); t=m.get(v)
                if t and t!=v:
                    out.append(f'{k}[zh]={t}')
        open(f,'w',encoding='utf-8').write('\n'.join(out)+'\n')
        patched+=1
    print(f'patched {patched} desktop files under {root}/usr/share/applications')
if __name__=='__main__': main()
