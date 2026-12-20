import json
exec(open('compare.py').read().split("rows=[]")[0])
for b in BS:
    S={norm(n):(k,n,s) for k,n,s in sdb(b)}; M=mine(b)
    for key,nm,seq,rec in M:
        r=rec[14]; o=r.get('opponentShikonaEn')
        if r['result'] in('win','loss','fusen win','fusen loss') and o:
            s1=S[norm(nm)][2][14]; e=S.get(norm(o)); s2=e[2][14] if e else None
            if not((s1,s2) in (('W','L'),('L','W'))) or s1!=seq[14]: print(b,nm,seq[14],s1,'opp',o,s2,r['result'])
