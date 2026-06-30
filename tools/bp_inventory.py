"""Inventory + content-dedup of all DSP blueprints.

Sources:
  * STAGE  = extracted zip (canonical, well-organized portfolio)
  * MANGLED = the existing OneDrive Blueprint folder (phase-numbered, messy)

Produces:
  * dedup_report.json  - hash groups, zip-internal dups, mangled-only uniques
  * inventory.json     - one record per canonical blueprint with decoded fields
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bp_common as bp

STAGE = Path(r"C:\Users\sheha\AppData\Local\Temp\claude\d--Github-dspbp\5975901b-f1d7-4fff-92fe-be248f02e78e\scratchpad\stage\Blueprint")
MANGLED = Path(r"G:\OneDrive\Documents\Dyson Sphere Program\Blueprint")
OUT = Path(__file__).resolve().parent.parent / "tools" / "out"
OUT.mkdir(parents=True, exist_ok=True)

ORDER_FILE = "blueprint_order_to_install.txt"


def sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def list_txt(root: Path):
    return [p for p in root.rglob("*.txt") if p.name != ORDER_FILE]


def detect_product(d: dict) -> dict:
    """Return {'product_id', 'product_name', 'source', 'supplied', 'recipes'}."""
    buildings = d.get("data", {}).get("buildings", [])
    supplied, demanded = [], []
    recipe_ids = Counter()
    for b in buildings:
        rid = b.get("header", {}).get("recipe_id", 0)
        if rid:
            recipe_ids[rid] += 1
        param = b.get("param", {}) or {}
        st = param.get("Station")
        if st:
            for s in st.get("storage", []):
                iid = s.get("item_id", 0)
                if not iid:
                    continue
                ll, rl = s.get("local_logic", 0), s.get("remote_logic", 0)
                if bp.LOGIC_SUPPLY in (ll, rl):
                    supplied.append(iid)
                if bp.LOGIC_DEMAND in (ll, rl):
                    demanded.append(iid)

    # Common byproducts that shouldn't win product detection if alternatives exist.
    BYPRODUCT = {bp.ITEM_NAME_TO_ID.get("Hydrogen"), bp.ITEM_NAME_TO_ID.get("Water")}
    product_id, source = None, None

    if supplied:
        # Prefer a supplied item that is not also demanded and not a byproduct.
        pure = [i for i in supplied if i not in demanded and i not in BYPRODUCT]
        pick_from = pure or [i for i in supplied if i not in BYPRODUCT] or supplied
        # Most "downstream" heuristic: highest item id among candidates.
        product_id = max(pick_from, key=lambda i: i)
        source = "station_supply"
    elif recipe_ids:
        # Dominant recipe's product.
        top_rid = recipe_ids.most_common(1)[0][0]
        product_id = bp.recipe_product_item_id(top_rid)
        source = "recipe"

    return {
        "product_id": product_id,
        "product_name": bp.ITEM_ID_TO_NAME.get(product_id) if product_id else None,
        "product_source": source,
        "supplied": sorted({str(bp.ITEM_ID_TO_NAME.get(i, i)) for i in supplied}),
        "demanded": sorted({str(bp.ITEM_ID_TO_NAME.get(i, i)) for i in demanded}),
        "recipes": sorted({str(bp.RECIPE_ID_TO_NAME.get(r, r)) for r in recipe_ids}),
    }


def building_summary(d: dict) -> dict:
    c = Counter()
    for b in d.get("data", {}).get("buildings", []):
        iid = b.get("header", {}).get("item_id", 0)
        name = bp.ITEM_ID_TO_NAME.get(iid)
        if name:
            c[name] += 1
    return dict(c.most_common())


def main():
    zip_files = list_txt(STAGE)
    mangled_files = list_txt(MANGLED)

    zip_hashes = {}
    zip_hash_to_paths = {}
    for p in zip_files:
        try:
            content = p.read_bytes()
        except Exception:
            continue
        h = sha(content)
        zip_hashes[p] = h
        zip_hash_to_paths.setdefault(h, []).append(str(p.relative_to(STAGE)))

    mangled_hash = {}
    for p in mangled_files:
        try:
            mangled_hash[p] = sha(p.read_bytes())
        except Exception:
            pass

    zip_hashset = set(zip_hash_to_paths)
    mangled_only = {}
    for p, h in mangled_hash.items():
        if h not in zip_hashset:
            mangled_only.setdefault(h, []).append(str(p.relative_to(MANGLED)))

    zip_internal_dups = {h: ps for h, ps in zip_hash_to_paths.items() if len(ps) > 1}

    dedup_report = {
        "zip_txt_total": len(zip_files),
        "zip_unique_hashes": len(zip_hash_to_paths),
        "zip_internal_dup_groups": zip_internal_dups,
        "mangled_txt_total": len(mangled_files),
        "mangled_only_unique_groups": mangled_only,
        "mangled_only_unique_count": len(mangled_only),
    }
    (OUT / "dedup_report.json").write_text(json.dumps(dedup_report, indent=2), encoding="utf-8")
    print("=== DEDUP ===")
    print(f"  zip txt: {len(zip_files)}  unique content: {len(zip_hash_to_paths)}")
    print(f"  zip internal dup groups: {len(zip_internal_dups)}")
    print(f"  mangled txt: {len(mangled_files)}  unique-not-in-zip: {len(mangled_only)}")

    # Canonical set: one path per zip hash (first), plus one path per mangled-only hash.
    canonical = []
    for h, paths in zip_hash_to_paths.items():
        rel = sorted(paths, key=len)[0]
        canonical.append((STAGE / rel, "zip", rel))
    seen_mangled = set()
    for h, paths in mangled_only.items():
        rel = sorted(paths, key=len)[0]
        canonical.append((MANGLED / rel, "mangled_only", rel))

    print(f"\n=== DECODING {len(canonical)} canonical blueprints ===")
    inventory = []
    fails = []
    for i, (path, src, rel) in enumerate(canonical):
        d = bp.dump(path)
        if d is None:
            fails.append(rel)
            continue
        prod = detect_product(d)
        rec = {
            "source": src,
            "rel": rel.replace("\\", "/"),
            "name": Path(rel).stem,
            "category": Path(rel).parent.as_posix() if Path(rel).parent != Path(".") else "",
            "icons": d.get("icons"),
            "icon_text": d.get("icon_text"),
            "desc": d.get("desc"),
            "game_version": d.get("game_version"),
            "building_count": d.get("data", {}).get("building_count"),
            "buildings": building_summary(d),
            **prod,
        }
        inventory.append(rec)
        if (i + 1) % 50 == 0:
            print(f"  decoded {i+1}/{len(canonical)}")

    (OUT / "inventory.json").write_text(json.dumps(inventory, indent=2), encoding="utf-8")
    print(f"\nDecoded {len(inventory)} ok, {len(fails)} failed.")
    if fails:
        print("FAILED:", fails[:20])

    # Quick coverage summary.
    no_product = [r["name"] for r in inventory if not r["product_id"]]
    empty_icons = [r["name"] for r in inventory if not r["icons"] or set(r["icons"]) == {0}]
    print(f"\nNo product detected: {len(no_product)}")
    print(f"Empty/zero icons:    {len(empty_icons)}")
    print("Wrote tools/out/inventory.json and dedup_report.json")


if __name__ == "__main__":
    main()
