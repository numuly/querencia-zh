#!/usr/bin/env python3
"""Rebuild desktop_map.json from po/**/zh.po (+ manual entries for German-default desktop names)."""
import glob, json, os, sys
ROOT=os.environ.get('QUERENCIA_ZH_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT,'scripts'))
from tools_parse import parse
MANUAL={
 'Tastenkürzel':'键盘快捷键',
 'Lautstärkeregler':'音量控制',
 'Querencia Sitzung':'Querencia 会话',
 'Querencia Terminal':'Querencia 终端',
 'Querencia Editor':'Querencia 编辑器',
 'Querencia Dateien':'Querencia 文件',
}
def main():
    m={}
    for po in sorted(glob.glob(ROOT+'/po/**/zh.po',recursive=True)):
        for e in parse(po):
            if e['id'] and e['id'] not in m and e['strs']:
                m[e['id']]=e['strs'][0]
    m.update(MANUAL)
    out=os.path.join(ROOT,'desktop_map.json')
    json.dump(m,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(f'desktop_map.json: {len(m)} entries -> {out}')
if __name__=='__main__': main()
