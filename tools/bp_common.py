"""Shared helpers for DSP blueprint tooling.

Parses the name<->id maps straight out of src/data/enums.rs so they never drift
from the Rust source, and wraps the prebuilt dspbp.exe for dump/undump/info.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ENUMS = REPO / "src" / "data" / "enums.rs"
DSPBP = REPO / "target" / "release" / "dspbp.exe"


def _parse_enum(block_name: str) -> dict[str, int]:
    text = ENUMS.read_text(encoding="utf-8")
    start = text.index(f"//{block_name} enum start")
    end = text.index(f"//{block_name} enum end")
    body = text[start:end]
    out: dict[str, int] = {}
    for m in re.finditer(r"(\w+)\s*=\s*(\d+)\s*,", body):
        out[m.group(1)] = int(m.group(2))
    return out


ITEM_NAME_TO_ID = _parse_enum("DSPItem")
RECIPE_NAME_TO_ID = _parse_enum("DSPRecipe")
ITEM_ID_TO_NAME = {v: k for k, v in ITEM_NAME_TO_ID.items()}
RECIPE_ID_TO_NAME = {v: k for k, v in RECIPE_NAME_TO_ID.items()}

# Logistic storage logic values (DSP ELogisticStorage): 0 none, 1 supply, 2 demand.
LOGIC_NONE, LOGIC_SUPPLY, LOGIC_DEMAND = 0, 1, 2


def icon_to_item_id(name: str) -> int:
    """Header-icon numeric id for an item by name (items use their raw id)."""
    return ITEM_NAME_TO_ID[name]


# Recipes whose primary output item name differs from the recipe name.
RECIPE_PRODUCT_OVERRIDE = {
    "PlasmaRefining": "RefinedOil",
    "ReformedRefinement": "RefinedOil",
    "XrayCracking": "EnergeticGraphite",
    "MassenergyStorage": "Antimatter",
    "DeuteriumFractionation": "Deuterium",
    "Deuterium": "Deuterium",
    "SiliconOre": "HighpuritySilicon",
    "OrganicCrystalOriginal": "OrganicCrystal",
}


def recipe_product_item_id(recipe_id: int) -> int | None:
    """Best-effort: primary output item id for a recipe id."""
    name = RECIPE_ID_TO_NAME.get(recipe_id)
    if not name:
        return None
    if name in RECIPE_PRODUCT_OVERRIDE:
        name = RECIPE_PRODUCT_OVERRIDE[name]
    # Strip Advanced/Original suffix and match an item of the same name.
    for cand in (name, re.sub(r"(Advanced|Original)$", "", name)):
        if cand in ITEM_NAME_TO_ID:
            return ITEM_NAME_TO_ID[cand]
    return None


def dump(path: Path) -> dict | None:
    """Run `dspbp dump` and return parsed JSON, or None on failure."""
    try:
        r = subprocess.run(
            [str(DSPBP), "-i", str(path), "dump"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=60,
        )
    except Exception:
        return None
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return None


def undump(bp_json: dict, out_path: Path) -> bool:
    """Run `dspbp undump` to write a blueprint .txt from JSON."""
    try:
        r = subprocess.run(
            [str(DSPBP), "-o", str(out_path), "undump"],
            input=json.dumps(bp_json), capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=60,
        )
    except Exception:
        return False
    return r.returncode == 0


def is_blueprint(content: str) -> bool:
    return content.lstrip().startswith("BLUEPRINT:")


if __name__ == "__main__":
    print(f"DSPBP exe exists: {DSPBP.exists()}")
    print(f"Items parsed: {len(ITEM_NAME_TO_ID)}  Recipes parsed: {len(RECIPE_NAME_TO_ID)}")
    print("Sample:", ITEM_NAME_TO_ID.get("Antimatter"), ITEM_NAME_TO_ID.get("TitaniumIngot"))
