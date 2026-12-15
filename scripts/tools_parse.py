import os,re,glob,json,sys
def unq(s):
    s=s.strip()
    if s.startswith('"') and s.endswith('"'): s=s[1:-1]
    return s.replace('\\n','\n').replace('\\t','\t').replace('\\"','"').replace('\\\\','\\')
def parse(path):
    text=open(path,encoding='utf-8').read().replace('\r\n','\n')
    blocks=re.split(r'\n\s*\n',text.strip('\n'))
    out=[]
    for b in blocks:
        e={'comments':[],'refs':[],'flags':[],'ctxt':None,'id':None,'plural':None,'strs':[],'fuzzy':False}
        key=None
        for line in b.split('\n'):
            if line.startswith('#,'):
                e['flags'].extend(x.strip() for x in line[2:].split(','))
                if any(x.strip()=='fuzzy' for x in line[2:].split(',')): e['fuzzy']=True
            elif line.startswith('#:'): e['refs'].append(line[2:].strip())
            elif line.startswith('#.'): e['comments'].append(line[2:].strip())
            elif line.startswith('#'): pass
            elif line.startswith('msgctxt '): key='ctxt'; e['ctxt']=unq(line[8:])
            elif line.startswith('msgid_plural '): key='plural'; e['plural']=unq(line[13:])
            elif line.startswith('msgid '): key='id'; e['id']=unq(line[6:])
            elif re.match(r'msgstr(\[\d+\])? ',line):
                key='str'; e['strs'].append(unq(line.split(' ',1)[1]))
            elif line.startswith('"') and key:
                v=unq(line)
                if key=='ctxt': e['ctxt']+=v
                elif key=='plural': e['plural']+=v
                elif key=='id': e['id']+=v
                elif key=='str': e['strs'][-1]+=v
        if e['id'] is not None and e['id']!='': out.append(e)
    return out
if __name__=='__main__':
    tot=0; mnem=0; plur=0; ctx=0; urls=0; kw=0; maxlen=0; empty_str=0
    for p in sorted(glob.glob('/root/querencia-zh/po/**/*.pot',recursive=True)):
        es=parse(p); tot+=len(es)
        m=sum(1 for e in es if re.search(r'(?<!_)_(?=[^_\s])',e['id'] or '')); mnem+=m
        pl=sum(1 for e in es if e['plural'] is not None); plur+=pl
        cx=sum(1 for e in es if e['ctxt']); ctx+=cx
        urls+=sum(1 for e in es if 'http' in (e['id'] or '')); kw+=sum(1 for e in es if re.match(r'^[A-Za-z0-9+.-]+(;[A-Za-z0-9+.-]+)+;$',e['id'] or ''))
        maxlen=max([maxlen]+[len(e['id'] or '') for e in es])
        print(f'{os.path.basename(p):40} {len(es):4} mnem={m:3} plur={pl:3} ctx={cx:3}')
    print('TOTAL',tot,'mnemonic',mnem,'plural',plur,'ctxt',ctx,'url',urls,'kw',kw,'maxlen',maxlen)
