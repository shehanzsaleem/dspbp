"""Produce a FLAT, globally-numbered play-order playlist of blueprints.

Reads tools/out/manifest.json (old path + provisional category) and assigns each
buildable blueprint a global sequence number following game progression
(starter kit -> sciences in color order -> Dyson -> antimatter/white), with
reusable factories slotted in at first use. Dark-Fog-only ones go to a subfolder.

Writes a new staging tree and tools/out/order_preview.txt for review.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tools" / "out"
STAGING = Path(r"C:\Users\sheha\AppData\Local\Temp\claude\d--Github-dspbp\5975901b-f1d7-4fff-92fe-be248f02e78e\scratchpad\Blueprint_ordered")

manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
# Source from the intact category-staging (Blueprint_new) via each file's `new` path,
# since the original mangled OneDrive sources were cleared during the first deploy.
SRC_BASE = Path(r"C:\Users\sheha\AppData\Local\Temp\claude\d--Github-dspbp\5975901b-f1d7-4fff-92fe-be248f02e78e\scratchpad\Blueprint_new")
DF_PREFIX = "_Dark Fog Only"


def starter_kit_rank(name: str):
    """Order the Nilaus #NN hub pieces by their number; None if not a hub piece."""
    m = re.match(r"#\s*(\d+)(?:\.(\d+))?", name)
    if m:
        return int(m.group(1)) * 10 + int(m.group(2) or 0)
    return None


# Ordered keyword rules: first match wins. (base_rank, regex on lowercased name).
# Lower rank = earlier in the playlist. Sub-order inside a rank is by name.
RULES = [
    # --- 0xx: Nilaus starter kit (handled specially before these rules) ---
    # --- 1xx: very early game foundations / power / logistics bootstrap ---
    (110, r"early foundation"),
    (112, r"\bstarter oil\b|^starter oil"),
    (114, r"water pump|10x water"),
    (116, r"wind turbine"),
    (118, r"thermal power|24 thermal"),
    (120, r"24 refiner|refiner"),
    (122, r"energetic graphene|10 energetic"),
    (124, r"x.?ray cracking starter|x ray cracking starter"),
    (126, r"make battery|gas extractor"),
    (128, r"manual titanium mine"),
    # early belts/sorters/logistics
    (140, r"mk3 belt|belt.*ils|from scratch.*belt"),
    (142, r"sorters? mk3|360"),
    (144, r"logistics? drone upgrade|logistics.*carrier|carrier capacity|carrier engine"),
    # early make-everything mall
    (150, r"make everything|logistics hub|request everything|new early hub"),
    # --- 2xx: early smelters (first ingots) ---
    (210, r"smelter - iron|^iron \d|iron 48|iron 120"),
    (212, r"smelter - copper|^copper|copper 48|copper 120"),
    (214, r"smelter - stone|stone brick"),
    (216, r"smelter - magnet|^magnet"),
    (218, r"smelter - graphite|^graphite"),
    (220, r"smelter - glass|^glass"),
    (222, r"smelter - silicon|^silicon \d|high.?purity|crystal silicon|silicon 24|silicon 60"),
    (224, r"smelter - steel|^steel"),
    (226, r"smelter - titanium|titanium 24|titanium 60"),
    (228, r"diamond"),
    # --- 3xx: Blue (Electromagnetic) science + feeders ---
    (305, r"magnetic coil"),
    (306, r"circuit"),
    (310, r"blue science|electromagnetic matrix"),
    (312, r"electromagnetic turbine|electric motor"),
    (314, r"super.?magnetic ring|super magnetic ring"),
    # --- 4xx: Red (Energy) science + oil chain ---
    (405, r"plasma refin"),
    (406, r"\bplastic\b"),
    (407, r"energetic graphite|graphite 24|graphite 60|graphite 120"),
    (408, r"sulfuric acid"),
    (409, r"\bgraphene\b"),
    (410, r"red science|energy matrix"),
    (412, r"hydrogen fuel|216mw|hydrogen power"),
    (414, r"\bfractionat|refractionat|deuterium"),
    # --- 5xx: Yellow (Structure) science + titanium + ILS ---
    (505, r"titanium crystal|titanium glass|titanium alloy"),
    (506, r"frame material"),
    (507, r"organic crystal"),
    (510, r"yellow science|structure matrix"),
    (512, r"interstellar logistics|\bils\b"),
    # --- 6xx: Purple (Information) science + processors ---
    (605, r"processor"),
    (606, r"particle broadband"),
    (607, r"particle container"),
    (608, r"carbon nanotube"),
    (609, r"casimir|crystal silicon \(|microcrystalline"),
    (610, r"purple science|information matrix"),
    # --- 7xx: Proliferator ---
    (710, r"proliferator"),
    # --- 8xx: Green (Gravity) science ---
    (805, r"graviton|green lens"),
    (806, r"quantum chip"),
    (807, r"strange matter"),
    (810, r"green science|gravity matrix"),
    (812, r"plane filter"),
    # --- 9xx: Dyson sphere ---
    (905, r"solar sail"),
    (906, r"ray receiver|photon combiner"),
    (907, r"em.?rail|ejector"),
    (908, r"\brocket|carrier rocket|small carrier"),
    (909, r"ds components|dyson sphere|frame material 26|critical photon"),
    (910, r"foundation \d"),
    # --- 10xx: White (Universe) science + antimatter ---
    (1005, r"annihilation|antimatter"),
    (1006, r"deuteron fuel|antimatter fuel|fuel rod"),
    (1010, r"white science|universe matrix|all science|science unit \d"),
    # --- 11xx: big distribution hubs (late) ---
    (1110, r"polar hub|polar science|polar lab"),
    (1112, r"central hub|cross dock|mid hub|planet|galactic"),
    (1114, r"\bhub\b"),
    # --- 12xx: misc ---
    (1205, r"charger|exchanger|self.?balanced"),
    (1210, r"proliferator mk2|mk3 proliferator"),
]


def rank(name: str, newpath: str):
    low = name.lower()
    # Nilaus starter kit pieces (the #NN Early HUB modular set) come first.
    sk = starter_kit_rank(name)
    if sk is not None:
        return (0, sk, low)
    if "starter hub" in low or "starter oil" == low:
        return (0, 500 + (sk or 0), low)
    for base, pat in RULES:
        if re.search(pat, low):
            return (1, base, low)
    # Fallbacks by provisional category.
    cat = newpath.lower()
    if "smelter" in cat:
        return (1, 230, low)
    if "science" in cat:
        return (1, 600, low)
    if "intermediate" in cat or "logistics" in cat:
        return (1, 520, low)
    if "hub" in cat or "mall" in cat:
        return (1, 1114, low)
    if "power" in cat:
        return (1, 118, low)
    if "dyson" in cat:
        return (1, 905, low)
    if "antimatter" in cat:
        return (1, 1005, low)
    if "proliferator" in cat:
        return (1, 710, low)
    return (2, 9999, low)


def clean(name: str) -> str:
    return name.strip()


def main():
    # Combat / Dark-Fog-only pieces by name even if not in the DF category.
    combat = re.compile(r"missile|defogger|laser farm|\bbab\b|ammo|explosive unit|battlefield", re.I)
    buildable, darkfog = [], []
    for rec in manifest:
        newpath = rec["new"]
        old = str(SRC_BASE / newpath)  # robust source location
        name = clean(Path(newpath).stem)
        if newpath.startswith(DF_PREFIX):
            darkfog.append((newpath, old))
        elif combat.search(name):
            darkfog.append((f"{DF_PREFIX}/Combat/{name}.txt", old))
        else:
            r = rank(name, newpath)
            buildable.append((r, name, old, newpath))

    buildable.sort(key=lambda x: x[0])

    if STAGING.exists():
        import shutil
        shutil.rmtree(STAGING)
    STAGING.mkdir(parents=True)

    import shutil
    preview = ["=== FLAT PLAY-ORDER PLAYLIST ===\n"]
    seq = 0
    used = set()
    for (r, name, old, newpath) in buildable:
        seq += 1
        num = f"{seq:03d}"
        fn = f"{num} - {name}.txt"
        dest = STAGING / fn
        k = 2
        while dest in used or dest.exists():
            dest = STAGING / f"{num} - {name} ({k}).txt"
            k += 1
        used.add(dest)
        shutil.copy2(old, dest)
        preview.append(f"{num}  [{r[0]}/{r[1]:>4}]  {name}")

    # Dark Fog kept in subfolder, preserving their grouping, not globally numbered.
    df_dir = STAGING / "_Dark Fog Only"
    preview.append(f"\n=== _Dark Fog Only ({len(darkfog)}) ===")
    for (newpath, old) in sorted(darkfog):
        sub = Path(newpath)
        # newpath like "_Dark Fog Only.../<group>/<file>"; keep group + file
        rel = Path(*sub.parts[1:]) if len(sub.parts) > 1 else Path(sub.name)
        dest = df_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(old, dest)
        preview.append(f"  {rel.as_posix()}")

    (OUT / "order_preview.txt").write_text("\n".join(preview), encoding="utf-8")

    # --- phase-grouped INSTALL_ORDER.md ---
    PHASES = [
        (-1, 0, "00 — Nilaus Starter Kit (build FIRST, before everything — the `#` pieces in order)"),
        (100, 199, "01 — Early Foundations, Oil & Power"),
        (200, 299, "02 — Smelting (ingots & basic materials)"),
        (300, 399, "03 — Blue (Electromagnetic) Science + coils/turbines"),
        (400, 499, "04 — Red (Energy) Science + Oil Chain + Power/Fractionator"),
        (500, 599, "05 — Yellow (Structure) Science + Titanium + Interstellar (ILS)"),
        (600, 699, "06 — Purple (Information) Science + Processors"),
        (700, 799, "07 — Proliferator (build the self-spray loop, spray everything)"),
        (800, 899, "08 — Green (Gravity) Science"),
        (900, 999, "09 — Dyson Sphere (solar sails, ray receivers, rockets, builder)"),
        (1000, 1099, "10 — White (Universe) Science + Antimatter"),
        (1100, 1199, "11 — Big Distribution Hubs (Polar / Planet-scale)"),
        (1200, 9999, "12 — Misc & Utility"),
    ]

    def phase_for(r):
        tier, base, _ = r
        if tier == 0:
            return PHASES[0][2]
        for lo, hi, title in PHASES[1:]:
            if lo <= base <= hi:
                return title
        return PHASES[-1][2]

    # rebuild numbered list with phase labels
    lines = [
        "# DSP Blueprint Install Order — Flat Playlist (Dark Fog OFF)",
        "",
        "Build **top to bottom in number order**. Files are named `NNN - Name.txt`.",
        "Full mechanics & ratios: **`DSP_PERFECT_RUN_GUIDE.md`**.",
        "",
        "> ✋ Everything up to the first blue-science line is hand-built; after **Mass Construction Lv1** unlocks, blueprint-stamp the rest in this order.",
        "> ⛔ `_Dark Fog Only/` = not buildable in this no-combat run (Negentropy/Re-composing/Self-evolution/turrets). Buildable equivalents are already in the main list.",
        "",
    ]
    seq = 0
    cur = None
    for (r, name, old, newpath) in buildable:
        seq += 1
        ph = phase_for(r)
        if ph != cur:
            cur = ph
            lines.append(f"\n## {ph}\n")
        lines.append(f"- **{seq:03d}** — {name}")
    (STAGING / "INSTALL_ORDER.md").write_text("\n".join(lines), encoding="utf-8")

    readme = [
        "# Blueprint Library — Flat Play-Order Playlist (Dark Fog OFF)",
        "",
        f"Reorganized 2026-06-30 into a single numbered sequence ({len(buildable)} buildable blueprints).",
        "",
        "## How to use",
        "- Build **in number order**, `001` upward. `000`-style `#NN` pieces (the Nilaus starter kit) come first.",
        "- **`INSTALL_ORDER.md`** — the full ordered list grouped by phase.",
        "- **`DSP_PERFECT_RUN_GUIDE.md`** — mechanics, ratios, milestone timing.",
        "",
        "## Order of phases",
        "Starter Kit → Foundations/Oil/Power → Smelting → Blue → Red → Yellow+Titanium+ILS → Purple → Proliferator → Green → Dyson Sphere → White+Antimatter → Hubs.",
        "",
        "## `_Dark Fog Only/`",
        "Not buildable in this no-combat run (need Dark Fog drops / combat). Kept for reference; buildable equivalents are in the numbered list.",
        "",
        "Some blueprints made in the newest game version (0.10.34) can't be read by the offline `dspbp` tool but **work fine in-game**.",
    ]
    (STAGING / "README.md").write_text("\n".join(readme), encoding="utf-8")

    print(f"Numbered {len(buildable)} buildable + {len(darkfog)} Dark-Fog into staging.")
    print("Wrote staging INSTALL_ORDER.md + README.md and tools/out/order_preview.txt")


if __name__ == "__main__":
    main()
