"""Review item 14: input snapshot manifest. Lists every input file read by the analyses (data/*_Makuuchi.json, data/*_Juryo.json,
data_basho/*.json) with its size and SHA-256, plus a combined digest, and the software versions used. A rebuilt data set can be
compared with this list; files that differ were changed at the source after our retrieval. Deterministic."""
import glob, hashlib, os, platform, sys
import numpy, scipy
from extra2_common import ROOT

files = sorted(glob.glob(os.path.join(ROOT, "data", "*_Makuuchi.json")) + glob.glob(os.path.join(ROOT, "data", "*_Juryo.json"))
               + glob.glob(os.path.join(ROOT, "data_basho", "*.json")))
tot = hashlib.sha256()
print(f"python {sys.version.split()[0]}, numpy {numpy.__version__}, scipy {scipy.__version__}, platform {platform.system()} {platform.machine()}")
print(f"files: {len(files)}  (Makuuchi {sum('_Makuuchi' in f for f in files)}, Juryo {sum('_Juryo' in f for f in files)}, winner lists {sum('data_basho' in f for f in files)})")
for f in files:
    h = hashlib.sha256(open(f, "rb").read()).hexdigest(); rel = os.path.relpath(f, ROOT)
    tot.update((rel + " " + h + "\n").encode()); print(f"{h}  {os.path.getsize(f):9d}  {rel}")
print(f"combined digest (sha256 over 'path hash' lines): {tot.hexdigest()}")
