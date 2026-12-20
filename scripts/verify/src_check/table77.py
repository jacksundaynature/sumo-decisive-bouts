import json,re,collections
exec(open('compare.py').read().split("rows=[]")[0])
out=[];tot=dict(b=0,bad=0,r=0,n77=0)
print("場所 | 手元7-7数 | SumoDB 7-7数 | 一致 | 7-7力士の千秋楽勝敗(手元/SumoDB) | 相手の取組前星(手元/SumoDB) 一致")
for b in BS:
    S={norm(n):(k,n,s) for k,n,s in sdb(b)}; M=mine(b)
    d=json.load(open(D+f'{b}_Makuuchi.json'))
    byname={x['shikonaEn']:x for x in d['east']+d['west']}
    # bouts d15 mine
    bouts=set(); bad=0
    for key,nm,seq,rec in M:
        r=rec[14]; o=r.get('opponentShikonaEn')
        if r['result'] in('win','loss','fusen win','fusen loss') and o:
            bouts.add(frozenset([nm,o]))
            s1=S[norm(nm)][2][14]; s2=S.get(norm(o),(0,0,'?'*15))[2][14]
            if not ((s1,s2) in (('W','L'),('L','W'))) or s1!=seq[14]: bad+=1
    tot['b']+=len(bouts); tot['bad']+=bad
    def rows(src):
        res=[]
        for key,nm,seq in src:
            if seq[14]!='-' and (seq[:14].count('W'),seq[:14].count('L'))==(7,7):
                res.append((nm,seq[14]))
        return res
    mm=[(k,n,s) for k,n,s,_ in M]; ss=list(S.values())
    A=sorted(rows(mm)); B=sorted(rows(ss))
    # opponent pre-star
    def opp(src,rec_by):
        res=[]
        for nm,w in A:
            o=rec_by[nm]['record'][14]['opponentShikonaEn']
            ent=[x for x in src if norm(x[1])==norm(o)]
            if ent:
                sq=ent[0][2]; res.append((nm,o,sq[:14].count('W'),sq[:14].count('L')))
            else: res.append((nm,o,None,None))
        return res
    oa=opp(mm,byname); ob=opp(ss,byname)
    tot['n77']+=len(A)
    print(f"{b} | {len(A)} | {len(B)} | {'一致' if A==B else '不一致'} | {sum(1 for _,w in A if w=='W')}勝{sum(1 for _,w in A if w=='L')}敗 / {sum(1 for _,w in B if w=='W')}勝{sum(1 for _,w in B if w=='L')}敗 | {len(oa)}件 {'一致' if oa==ob else '不一致'} 例:{[(o,w,l) for _,o,w,l in oa][:3]}")
    print("   day15 bouts(mine)=%d, SumoDB inconsistent=%d"%(len(bouts),bad))
print(tot)
