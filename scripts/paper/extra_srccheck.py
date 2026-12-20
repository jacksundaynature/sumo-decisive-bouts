"""Counts for the SumoDB cross-check (read-only re-tally of ../verify/src_check):
12 Makuuchi tournaments, sumo-api records vs SumoDB banzuke pages saved in ../verify/src_check/raw.
Reports rikishi matched, rikishi-days compared, rikishi-days with a bout result (W/L, incl. fusen)
in our data, and the number of disagreements."""
import re, json, os
H = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(H, "..", "..", "data"); RAW = os.path.join(H, "..", "verify", "src_check", "raw")
BS = "199001 199507 199911 200305 200709 201011 201207 201503 201809 202107 202311 202507".split()
SYM = {'○': 'W', '□': 'W', '●': 'L', '■': 'L', '–': '-'}
def sdb(b):
    t = open(os.path.join(RAW, f"banzuke_{b}.html"), encoding="utf-8").read(); out = {}
    for m in re.finditer(r"([○●■□–]{10,})\s*<a title='[^']*' href='Rikishi\.aspx\?r=\d+'>([A-Za-z]+\d*[ew]?)[A-Z]*\s+([^<]+)</a>", t):
        seq, rk, nm = m.groups()
        if rk.startswith('J') and not rk.startswith('Ms'): break
        if not re.match(r'^[YOSKM]\d*[ew]?$', rk): break
        out[rk] = ''.join(SYM[c] for c in seq)
    return out
tot = dict(rikishi=0, days=0, days_with_bout=0, disagree=0, missing=0)
for b in BS:
    S = sdb(b); d = json.load(open(os.path.join(D, f"{b}_Makuuchi.json")))
    for side, k in (("east", "e"), ("west", "w")):
        for x in d[side]:
            m = re.match(r'(Yokozuna|Ozeki|Sekiwake|Komusubi|Maegashira)\s*(\d+)?\s*(East|West)', x['rank'])
            key = ('M' if m.group(1) == 'Maegashira' else m.group(1)[0]) + (m.group(2) or '') + k
            seq = ''.join({'win': 'W', 'fusen win': 'W', 'loss': 'L', 'fusen loss': 'L'}.get(r['result'], '-') for r in x['record'])
            if key not in S: tot['missing'] += 1; continue
            tot['rikishi'] += 1; tot['days'] += 15
            tot['days_with_bout'] += sum(c in 'WL' for c in seq)
            tot['disagree'] += sum(a != c for a, c in zip(seq, S[key]))
print("tournaments", len(BS), tot)
