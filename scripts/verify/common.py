"""独立検算用の共通処理: データ読み込み・取組の照合・データ品質チェック。"""
import json, glob, os, collections
import numpy as np

DATA = __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/../..' + '/data'
WINLIKE = ('win', 'fusen win')
LOSSLIKE = ('loss', 'fusen loss')


def era_of(b):
    if b < 196001:
        return None
    if b <= 197912:
        return '1960-79'
    if b <= 199912:
        return '1980-99'
    if b <= 201101:
        return '2000-2011/01'
    return '2011/05-2026'

ERAS = ['1960-79', '1980-99', '2000-2011/01', '2011/05-2026']


def load(verbose=False, divisions=('Makuuchi', 'Juryo')):
    """戻り値: bouts(np 構造), entries(dict), issues(dict)。
    bouts は 1 取組 1 行 (a<b の順に正規化せず、'a' 側 = 先に見つけた側)。"""
    issues = collections.Counter()
    notes = collections.defaultdict(list)
    # Only the listed divisions are read; the data folder may also hold Makushita files.
    files = [f for f in sorted(glob.glob(os.path.join(DATA, '*.json')))
             if os.path.basename(f)[:-5].split('_')[1] in divisions]
    by_basho = collections.defaultdict(dict)  # basho -> id -> entry
    for f in files:
        d = json.load(open(f))
        nm = os.path.basename(f)[:-5]
        b = int(nm.split('_')[0]); div = nm.split('_')[1]
        if str(d.get('bashoId')) != str(b):
            issues['bashoId 欄がファイル名と不一致/空'] += 1
            notes['bashoid'].append(f"{nm}: bashoId={d.get('bashoId')!r} division={d.get('division')!r}")
        for side in ('east', 'west'):
            lst = d[side]
            if lst is None:
                issues['east/west が null のファイル側'] += 1
                notes['null_side'].append(f'{b} {div} {side}')
                continue
            for r in lst:
                rid = r['rikishiID']
                rec = r.get('record') or []
                if len(rec) != 15:
                    issues[f'record 長さ {len(rec)}'] += 1
                    notes['badlen'].append(f"{b} {div} {r['shikonaEn']} len={len(rec)}")
                e = dict(id=rid, name=r['shikonaEn'], div=div, rv=r['rankValue'],
                         rank=r['rank'], west=('West' in r['rank']), rec=rec,
                         wins=r.get('wins'), losses=r.get('losses'))
                if rid in by_basho[b]:
                    issues['同一場所で同じ rikishiID が重複'] += 1
                    notes['dup'].append(f"{b} {div} {r['shikonaEn']} / {by_basho[b][rid]['div']} {by_basho[b][rid]['name']}")
                    continue
                by_basho[b][rid] = e
    # 番付順位(場所内で rankValue, East<West の順に通し番号)
    for b, ents in by_basho.items():
        keys = sorted(set((e['rv'], e['west']) for e in ents.values()))
        pos = {k: i for i, k in enumerate(keys)}
        for e in ents.values():
            e['pos'] = pos[(e['rv'], e['west'])]
            # 星の累計 (その日より前)
            w = l = 0
            pw, pl = [], []
            for x in e['rec']:
                pw.append(w); pl.append(l)
                if x['result'] in WINLIKE: w += 1
                elif x['result'] in LOSSLIKE: l += 1
            e['prew'], e['prel'] = pw, pl
            e['fw'], e['fl'] = w, l
            if e['wins'] is not None and (e['wins'], e['losses']) != (w, l):
                # wins/losses フィールドと record の集計の不一致
                issues['wins/losses 欄と record 集計の不一致'] += 1
                notes['wl_mismatch'].append(f"{b} {e['div']} {e['name']} field={e['wins']}-{e['losses']} rec={w}-{l}")
    # 取組の照合
    rows = []
    seen = set()
    for b in sorted(by_basho):
        ents = by_basho[b]
        for rid, e in ents.items():
            for day, x in enumerate(e['rec']):
                res = x['result']
                if res not in ('win', 'loss'):
                    continue
                oid = x.get('opponentID')
                o = ents.get(oid)
                if o is None:
                    issues['win/loss だが相手が同場所データに無い'] += 1
                    notes['noopp'].append(f"{b} d{day+1} {e['name']} vs id{oid} {x.get('opponentShikonaEn')}")
                    continue
                if day >= len(o['rec']):
                    issues['相手の record にその日が無い'] += 1
                    continue
                ox = o['rec'][day]
                want = 'loss' if res == 'win' else 'win'
                if ox.get('opponentID') != rid or ox['result'] != want:
                    issues['相手側の記録が対応しない'] += 1
                    notes['mismatch'].append(f"{b} d{day+1} {e['name']}:{res} vs {o['name']}:{ox['result']}/opp{ox.get('opponentID')}")
                    continue
                key = (b, day, min(rid, oid), max(rid, oid))
                if key in seen:
                    continue
                seen.add(key)
                rows.append((b, day, rid, oid, 1 if res == 'win' else 0))
    # fusen の相互チェック
    for b, ents in by_basho.items():
        for rid, e in ents.items():
            for day, x in enumerate(e['rec']):
                if x['result'] in ('fusen win', 'fusen loss'):
                    o = ents.get(x.get('opponentID'))
                    want = 'fusen loss' if x['result'] == 'fusen win' else 'fusen win'
                    if o is None or day >= len(o['rec']) or o['rec'][day]['result'] != want:
                        issues['不戦の相手側が対応しない(片側のみ数え)'] += 1
                if x['result'] == '' :
                    issues['result が空文字'] += 1
    # 欠けている場所の確認
    present = collections.defaultdict(set)
    for f in files:
        nm = os.path.basename(f)[:-5]
        bb, dv = nm.split('_')
        present[int(bb)].add(dv)
    missing = []
    for y in range(1958, 2027):
        for m in (1, 3, 5, 7, 9, 11):
            bb = y * 100 + m
            for dv in ('Makuuchi', 'Juryo'):
                if dv not in present.get(bb, set()):
                    missing.append(f'{bb}_{dv}')
    notes['missing_files'] = missing
    rows.sort()
    return rows, by_basho, issues, notes
