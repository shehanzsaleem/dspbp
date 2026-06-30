"""Build the new blueprint tree in a STAGING folder from manifest.json.
Pure filesystem copy (works for files dspbp can't parse too). Verifies counts.
"""
import json
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tools" / "out"
STAGING = Path(r"C:\Users\sheha\AppData\Local\Temp\claude\d--Github-dspbp\5975901b-f1d7-4fff-92fe-be248f02e78e\scratchpad\Blueprint_new")

manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))

if STAGING.exists():
    shutil.rmtree(STAGING)
STAGING.mkdir(parents=True)

used = set()
copied = 0
missing = []
collisions = 0
for rec in manifest:
    old = Path(rec["old"])
    new = STAGING / rec["new"]
    if not old.exists():
        missing.append(str(old))
        continue
    new.parent.mkdir(parents=True, exist_ok=True)
    # Resolve name collisions within the same target folder.
    final = new
    k = 2
    while final in used or final.exists():
        final = new.with_name(f"{new.stem} ({k}){new.suffix}")
        k += 1
        collisions += 1
    used.add(final)
    shutil.copy2(old, final)
    copied += 1

total_txt = sum(1 for _ in STAGING.rglob("*.txt"))
print(f"Copied: {copied}  Collisions resolved: {collisions}  Missing sources: {len(missing)}")
print(f"Total .txt in staging: {total_txt}")
if missing:
    print("MISSING:")
    for m in missing[:30]:
        print("  ", m)

# Folder summary
fc = Counter(str(p.parent.relative_to(STAGING)) for p in STAGING.rglob("*.txt"))
print(f"\nFolders: {len(fc)}")
