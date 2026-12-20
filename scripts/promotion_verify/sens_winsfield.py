# Sensitivity: rerun A/B with wins from JSON 'wins' field instead of record-derived wins
import re,sys,io,contextlib
src=open('indep.py').read()
src=src.replace("out[rid] = dict(rank=e['rank'], w=w,","out[rid] = dict(rank=e['rank'], w=(e.get('wins') if e.get('wins') is not None else w),")
src=src.split("# ---------------- C ----------------")[0]
exec(compile(src,'indep_sens','exec'))
