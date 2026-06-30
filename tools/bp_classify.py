"""Classify every canonical blueprint into the fresh numbered progression scheme.

Produces tools/out/manifest.json + manifest.txt (old path -> new relative path).
NOTHING is moved here; this is for review.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tools" / "out"
STAGE = Path(r"C:\Users\sheha\AppData\Local\Temp\claude\d--Github-dspbp\5975901b-f1d7-4fff-92fe-be248f02e78e\scratchpad\stage\Blueprint")
MANGLED = Path(r"G:\OneDrive\Documents\Dyson Sphere Program\Blueprint")

dedup = json.loads((OUT / "dedup_report.json").read_text(encoding="utf-8"))
inv = json.loads((OUT / "inventory.json").read_text(encoding="utf-8"))

# Loot-gated (Dark Fog only) blueprints by zip-relative path.
LOOT_GATED = set()
LOOT = {"NegentropySmelter", "RecomposingAssembler", "SelfevolutionLab"}
for r in inv:
    if set(r.get("buildings", {})) & LOOT:
        LOOT_GATED.add(r["rel"])

DF_OUT = "_Dark Fog Only (not buildable - DF off)"

# Exact zip top-category -> target folder. Sub-paths matched by first segment.
CAT_MAP = {
    "Power": "01 - Power",
    "Smelters - Early Game": "02 - Smelters/Early",
    "Smelters - Mid Game": "02 - Smelters/Mid",
    "Smelters - Late Game": "02 - Smelters/Late (Plane Smelter)",
    "Smelters - End Game": DF_OUT + "/Smelters (Negentropy)",
    "Planetary Science": "03 - Science (Matrices)/Planetary",
    "Polar Science Lab": "03 - Science (Matrices)/Polar Lab",
    "Science - Gravity Matrix (GREEN)": "03 - Science (Matrices)/Gravity (Green)",
    "Science - Information Matrix (PURPLE)": "03 - Science (Matrices)/Information (Purple)",
    "Science - Structure Matrix (YELLOW)": "03 - Science (Matrices)/Structure (Yellow)",
    "Intermediate Products - PLS (Early-Mid Game)": "04 - Logistics & Intermediate/PLS (Early-Mid)",
    "Intermediate Products - PLS (Late game)": "04 - Logistics & Intermediate/PLS (Late)",
    "Intermediate Products - ILS": "04 - Logistics & Intermediate/ILS",
    "Intermediate Products - Endgame": DF_OUT + "/Intermediate (Re-composing)",
    "Processor": "04 - Logistics & Intermediate/Processor",
    "Fractionator": "04 - Logistics & Intermediate/Fractionator",
    "New Early HUB": "05 - HUB & Mall/Early HUB",
    "New Make Everything HUB": "05 - HUB & Mall/Make-Everything",
    "Polar HUB": "05 - HUB & Mall/Polar HUB",
    "Dark Fog HUB": DF_OUT + "/Dark Fog HUB",
    "Proliferator": "06 - Proliferator",
    "Dyson Sphere Builder": "07 - Dyson Sphere/Sphere Builder",
    "Solar Sails": "07 - Dyson Sphere/Solar Sails",
    "Rockets 20 per sec": "07 - Dyson Sphere/Rockets",
    "Anti Matter": "08 - Antimatter & Endgame Fuel",
    "Dark Fog Loot Sorter": DF_OUT + "/Loot Sorter",
    "Death World": DF_OUT + "/Death World",
}


def map_old_science(cat: str) -> str:
    # "Old Science Designs (still work)/Science - Energy Matrix/Starter RED Science" etc.
    low = cat.lower()
    if "energy" in low or "red" in low:
        return "03 - Science (Matrices)/_Old Designs/Energy (Red)"
    if "gravity" in low:
        return "03 - Science (Matrices)/_Old Designs/Gravity (Green)"
    if "information" in low or "mattrix" in low:
        return "03 - Science (Matrices)/_Old Designs/Information (Purple)"
    if "structure" in low:
        return "03 - Science (Matrices)/_Old Designs/Structure (Yellow)"
    return "03 - Science (Matrices)/_Old Designs"


def classify_zip(rel: str) -> str:
    p = Path(rel)
    cat = p.parent.as_posix() if p.parent != Path(".") else ""
    name = p.stem

    # Loot-gated always go to Dark Fog Only (unless category already routes there).
    top = cat.split("/")[0] if cat else ""

    if cat.startswith("Old Science Designs"):
        return map_old_science(cat)

    if cat in CAT_MAP:
        dest = CAT_MAP[cat]
        if rel in LOOT_GATED and not dest.startswith(DF_OUT):
            return DF_OUT + "/" + dest.split("/", 1)[-1] if "/" in dest else DF_OUT
        return dest

    if cat == "Planet Scale Blueprints":
        low = name.lower()
        if "power" in low or "solar" in low or "exchang" in low or "accumulat" in low:
            return "01 - Power/Planet Scale"
        if "hub" in low:
            return "05 - HUB & Mall/Planet Scale"
        if "science" in low or "matrix" in low or "lab" in low:
            return "03 - Science (Matrices)/Planet Scale"
        return "09 - Misc & Utility/Planet Scale"

    if not cat:  # zip root files
        if rel in LOOT_GATED:
            return DF_OUT + "/Misc"
        low = name.lower()
        if "charg" in low:
            return "01 - Power"
        if "quantum" in low or "processor" in low:
            return "04 - Logistics & Intermediate/Processor"
        return "09 - Misc & Utility"

    # Fallback: anything Dark-Fog named, else misc.
    if "dark fog" in cat.lower() or "death world" in cat.lower():
        return DF_OUT + "/" + top
    if rel in LOOT_GATED:
        return DF_OUT + "/Misc"
    return "09 - Misc & Utility/" + top


def clean_name(name: str) -> str:
    # Strip a trailing " (N)" duplicate marker and any "_new" suffix.
    n = re.sub(r"\s*\((\d+)\)\s*$", lambda m: f" - v{m.group(1)}", name)
    n = re.sub(r"_new$", "", n)
    return n.strip()


def main():
    manifest = []  # (old_abs, new_rel, group)

    # Zip canonical: one path per unique hash (shortest path).
    zip_groups = {}
    # Rebuild canonical zip set: prefer non-dup paths.
    seen_hash = set()
    for h, paths in {**{k: v for k, v in dedup["zip_internal_dup_groups"].items()}}.items():
        pass
    # Simplest: walk all zip files, dedup by content via dedup report internal dups.
    dup_drop = set()
    for h, paths in dedup["zip_internal_dup_groups"].items():
        keep = sorted(paths, key=len)[0]
        for pth in paths:
            if pth != keep:
                dup_drop.add(pth.replace("\\", "/"))

    for p in sorted(STAGE.rglob("*.txt")):
        rel = p.relative_to(STAGE).as_posix()
        if rel in dup_drop:
            continue
        dest = classify_zip(rel)
        newname = clean_name(p.stem) + ".txt"
        manifest.append((str(p), f"{dest}/{newname}", "zip"))

    # Mangled-only uniques -> 00 Starter (the user's own early/mid progression).
    mo = {}
    for h, paths in dedup["mangled_only_unique_groups"].items():
        keep = sorted(paths, key=len)[0]
        mo[h] = keep
    for h, rel in mo.items():
        p = MANGLED / rel
        # strip leading "NNN - " phase number, keep descriptive part
        stem = Path(rel).stem
        stem2 = re.sub(r"^\d{3}\s*-\s*", "", stem)
        newname = clean_name(stem2) + ".txt"
        manifest.append((str(p), f"00 - Starter (Manual, Pre-Blueprint)/{newname}", "mangled_starter"))

    # Write outputs.
    data = [{"old": o, "new": n, "src": s} for o, n, s in manifest]
    (OUT / "manifest.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    from collections import Counter
    folder_counts = Counter(str(Path(n).parent) for _, n, _ in manifest)
    lines = ["=== NEW STRUCTURE (folder: count) ===\n"]
    for folder, cnt in sorted(folder_counts.items()):
        lines.append(f"  [{cnt:>2}] {folder}")
    lines.append(f"\nTOTAL FILES: {len(manifest)}\n")
    lines.append("=== FULL MAPPING ===")
    for o, n, s in sorted(manifest, key=lambda x: x[1]):
        lines.append(f"  {n}")
        lines.append(f"        <- [{s}] {Path(o).name}")
    (OUT / "manifest.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"Manifest: {len(manifest)} files into {len(folder_counts)} folders.")
    print("Wrote tools/out/manifest.json and manifest.txt")


if __name__ == "__main__":
    main()
