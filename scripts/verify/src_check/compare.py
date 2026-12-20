import re, json, sys, collections
D=__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/../../..' + '/data/'
BS="199001 199507 199911 200305 200709 201011 201207 201503 201809 202107 202311 202507".split()
SYM={'○':'W','□':'W','●':'L','■':'L','–':'-'}
def sdb(b):
    t=open(f'raw/banzuke_{b}.html',encoding='utf-8').read()
    out=[]
    for m in re.finditer(r"([○●■□–]{10,})\s*<a title='[^']*' href='Rikishi\.aspx\?r=\d+'>([A-Za-z]+\d*[ew]?)[A-Z]*\s+([^<]+)</a>",t):
        seq,rk,nm=m.groups()
        if rk.startswith('J') and not rk.startswith('Ms'): break
        if not re.match(r'^[YOSKM]\d*[ew]?$',rk): break
        out.append((rk,nm.strip(),''.join(SYM[c] for c in seq)))
    return out
def rkey(r):
    m=re.match(r'(Yokozuna|Ozeki|Sekiwake|Komusubi|Maegashira)\s*(\d+)?\s*(East|West)',r)
    if not m: return None
    n,num,s=m.groups(); return n[0] if n!='Maegashira' else 'M'
def mine(b):
    d=json.load(open(D+f'{b}_Makuuchi.json')); res=[]
    for side,k in (('east','e'),('west','w')):
        for x in d[side]:
            m=re.match(r'(Yokozuna|Ozeki|Sekiwake|Komusubi|Maegashira)\s*(\d+)?\s*(East|West)',x['rank'])
            c='M' if m.group(1)=='Maegashira' else m.group(1)[0]
            key=f"{c}{m.group(2) or ''}{k}"
            seq=''.join({'win':'W','fusen win':'W','loss':'L','fusen loss':'L'}.get(r['result'],'-') for r in x['record'])
            res.append((key,x['shikonaEn'],seq,x['record']))
    return res
def norm(s): return re.sub(r'[^a-z]','',s.lower())
rows=[];mism=[];stats=collections.OrderedDict()
for b in BS:
    S=sdb(b); M=mine(b)
    sk=collections.defaultdict(list)
    for e in S: sk[e[0]].append(e)
    nmis=0; nname=0; nday=0; nmatch=0; unm=[]
    for key,nm,seq,rec in M:
        c=sk.get(key,[])
        e=c[0] if c else None
        if not e: unm.append((key,nm)); continue
        nmatch+=1
        if norm(e[1])!=norm(nm): nname+=1; mism.append((b,'name',key,nm,e[1]))
        w1,l1=seq.count('W'),seq.count('L'); w2,l2=e[2].count('W'),e[2].count('L')
        if (w1,l1)!=(w2,l2): mism.append((b,'wl',key,nm,f'{w1}-{l1}',f'{w2}-{l2}'))
        for d in range(15):
            nday+=1
            if seq[d]!=e[2][d]: mism.append((b,'day',key,nm,d+1,seq[d],e[2][d]))
    stats[b]=dict(sdb=len(S),mine=len(M),matched=nmatch,unmatched=unm,namediff=nname,
       sdb_unmatched=[e[:2] for e in S if e[0] not in {k for k,_,_,_ in M}])
    # day15 7-7
    def pre(seq): return seq[:14].count('W'),seq[:14].count('L')
    def d15(src):
        # src: list of (key,name,seq)
        r=[]
        for key,nm,seq in src:
            if seq[14]!='-' and pre(seq)==(7,7): r.append((key,nm,seq[14]))
        return r
    stats[b]['k77_mine']=sorted(d15([(k,n,s) for k,n,s,_ in M]))
    stats[b]['k77_sdb']=sorted(d15(S))
json.dump(dict(stats=stats,mism=mism),open('result.json','w'),ensure_ascii=False,indent=1,default=str)
for b,s in stats.items(): print(b,{k:(v if not isinstance(v,list) else len(v)) for k,v in s.items()})
print(len(mism)); [print(m) for m in mism[:80]]
