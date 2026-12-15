#!/usr/bin/env python3
import json, os, sys
ROOT=os.environ.get('QUERENCIA_ZH_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m=json.load(open(ROOT+'/manifest.json'))
print(f"Querencia zh maintenance status ({m['updated']})")
print(f"nodes={m['node_count']} strings={m['total_strings']} repos={len(m['repos'])} target={m['upstream_target_locale']} (local install dir: {m['locale']})")
print(f"{'node':30} {'strings':>7} {'mo':>4} {'commit':>10}  desktop")
for n in m['nodes']:
    mo=os.path.exists(os.path.join(ROOT,'mo/zh/LC_MESSAGES',n['id']+'.mo'))
    print(f"{n['id']:30} {n['strings']:7} {'yes' if mo else 'NO':>4} {str(n.get('source_commit') or '-')[:10]:>10}  {','.join(n.get('desktop_files') or [])}")
st=os.path.join(ROOT,'state/deploy.json')
if os.path.exists(st):
    d=json.load(open(st))
    print('\nVM deploy:', json.dumps({k:d.get(k) for k in ('vm','vm_ip','backup_image','mo_install_dir','remote_shell')},ensure_ascii=False))
