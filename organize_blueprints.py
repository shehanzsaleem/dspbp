"""
Organize DSP blueprint .txt files by phase and create an install-order list.

Base path: C:\\Users\\sheha\\OneDrive\\Documents\\Dyson Sphere Program\\Blueprint

- Scans for all .txt files (including in subfolders)
- Deduplicates by content: keeps the best-named file per content, deletes duplicates (especially in subfolders when a well-named copy exists in base)
- Moves any kept file that was in a subfolder into base
- Reads each file: if it's a DSP blueprint (BLUEPRINT:...), uses the embedded description for matching
- Matches filenames/descriptions to the phase list (keyword / fuzzy)
- Renames (or copies) to "NNN - Phase Name.txt"
- Writes blueprint_order_to_install.txt in the Blueprint folder
- Deletes empty folders, then puts files into phase-range folders: 1-20, 21-40, 41-60, ... (by guideline order); unmatched go in "Other"

Run: python organize_blueprints.py [--dry-run] [--copy]
  --dry-run  only print what would be done
  --copy     copy instead of rename (keeps originals)
"""

import argparse
import hashlib
import re
import shutil
import urllib.parse
from pathlib import Path

# Your blueprint phases in install order (000, 001, ...)
PHASES = [
    "Early Foundations",
    "Starter Oil",
    "Starter 10 Energetic Graphene",
    "Starter Red Science",
    "24 Thermal Power Plants (Coal and Refined Oil)",
    "Remove Coal Later",
    "Unlock 900 Facilities",
    "24 Refineries Blueprint",
    "Destroy Starter Oil",
    "X Ray Cracking Starter",
    "Starter 10X Water Pump",
    "Wind Turbine for Planet",
    "Manual Titanium Mine - Take a bunch of Hydrogen with you",
    "80 Yellow - Titanium Alloy Upgrade",
    "120 Yellow - Interstellar Logistics Upgrade",
    "2 - Interstellar Logistics Stations",
    "2 - Interstellar Logistics Ships",
    "1000 Titanium Ingots",
    "1200 for Science",
    "320 for Logistics Station x 2",
    "480 for Logistics Ship x 4",
    "Starter Yellow Science",
    "Polar Yellow Science Upgrade",
    "Interstellar Logistics Part 1 and Part 2",
    "Link Silicone and Titanium Import",
    "Start Modular Building",
    "BluePrints #4",
    "Sorters Mk3 360/min",
    "Plan Mining of all Ores across the Home planet",
    "Queue Logistics Carrier Capacity Upgrades x3 and Logistics Carrier Engine Speed x2",
    "Mid Game Blue Science",
    "Smelters - Mid Game Iron Ingot Smelter",
    "Smelters - Mid Game Copper Ingot Smelter",
    "Smelters - Mid Game Magnets Smelter",
    "Products Midgame Circuits v3 - Downgrade 3x",
    "Products Midgame Mid Game Magnetic Coils",
    "From Scratch - MK3 Belts",
    "More Yellow Science (Initial)",
    "Early Game Titanium Smelter",
    "Early Game Diamond Smelter",
    "Early Game Organic Crystals",
    "Crystal Silicone Smelter Early Game",
    "Oil Refinery - Planetary Science Plasma Refining",
    "Oil Refinery - XRay Cracking Mid Game (Make Myself)",
    "Planetary Science Plastic",
    "Organic Crystal Mid Game x 24",
    "Energetic Graphite Smelter Early Game",
    "Electromagnetic Turbine Early Game",
    "Super Magnetic Rings Early Game",
    "Make Battery and Charge Starter & Gas Extractor Upgrade",
    "216MW Hydrogen Power",
    "Lay 40 Gas Extractors",
    "Graphene Starter",
    "MK3 Belts ILS",
    "PLS Early Midgame Sulfuric Acid",
    "Titanium Alloy Bars Smelter",
    "PLS (Late Game) - Deuteron Fuel 10 Per Sec",
    "Setup All Smelting Factories with ILS",
    "14 Blueprints",
]

BASE_PATH = Path(r"C:\Users\sheha\OneDrive\Documents\Dyson Sphere Program\Blueprint")
ORDER_FILE_NAME = "blueprint_order_to_install.txt"


def normalize(s: str) -> str:
    """Lowercase, collapse spaces/punctuation for matching."""
    s = s.lower().strip()
    s = re.sub(r"[\s\-_/\\]+", " ", s)
    s = re.sub(r"[^\w\s]", "", s)
    return " ".join(s.split())


def get_blueprint_description(content: str) -> str | None:
    """If content is a DSP blueprint string, return the description (decoded)."""
    if "BLUEPRINT:" not in content or '"' not in content:
        return None
    try:
        # Format: BLUEPRINT:...,desc"b64data"hash  -> desc is URL-encoded
        prefix = "BLUEPRINT:"
        start = content.find(prefix)
        if start == -1:
            return None
        csv_part = content[start + len(prefix) : content.rindex('"')]
        parts = csv_part.split(",")
        if len(parts) < 12:
            return None
        # Last field before b64 is desc (may contain comma if quoted in game)
        # Actually desc is the field that has the " before b64: so "desc\"b64"
        last = parts[-1]
        if '"' in last:
            desc = last.split('"')[0]
        else:
            desc = last
        return urllib.parse.unquote(desc).strip() or None
    except Exception:
        return None


def score_match(file_name: str, description: str | None, phase: str) -> float:
    """Higher = better match. Uses normalized substring and keyword overlap."""
    norm_phase = normalize(phase)
    norm_file = normalize(Path(file_name).stem)
    norm_desc = normalize(description) if description else ""

    # Exact phase name in filename or description
    if norm_phase in norm_file or norm_phase in norm_desc:
        return 100.0
    if norm_file in norm_phase or (norm_desc and norm_desc in norm_phase):
        return 90.0

    # Word overlap
    pw = set(norm_phase.split())
    fw = set(norm_file.split())
    dw = set(norm_desc.split()) if norm_desc else set()
    overlap = len(pw & (fw | dw)) / max(len(pw), 1)
    return overlap * 80.0


def collect_txt_files(base: Path) -> list[Path]:
    """All .txt files under base, recursively. Excludes our order file."""
    return [p for p in base.rglob("*.txt") if p.name != ORDER_FILE_NAME]


def delete_duplicate_txt_by_content(base: Path, dry_run: bool) -> None:
    """Group .txt files by identical content; keep one per group (best-named), delete the rest."""
    txt_files = collect_txt_files(base)
    if not txt_files:
        return
    identity_to_paths: dict[str, list[Path]] = {}
    for fp in txt_files:
        try:
            content = fp.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        ident = content_identity(content)
        identity_to_paths.setdefault(ident, []).append(fp)

    to_delete: list[Path] = []
    for ident, paths in identity_to_paths.items():
        if len(paths) <= 1:
            continue
        scored = [(well_named_score(p, base), p) for p in paths]
        scored.sort(key=lambda x: (-x[0], str(x[1])))
        keeper = scored[0][1]
        for _, p in scored[1:]:
            to_delete.append(p)

    if not to_delete:
        return
    print("Deleting duplicate .txt files (identical content)...")
    for fp in to_delete:
        rel = fp.relative_to(base) if base in fp.parents else fp.name
        if dry_run:
            print(f"  [would delete] {rel}")
        else:
            try:
                fp.unlink()
                print(f"  [deleted] {rel}")
            except Exception as e:
                print(f"  [skip] {rel} - {e}")


def _effectively_empty(dirpath: Path) -> bool:
    """True if folder has no contents, or only a _intro_ file/folder."""
    try:
        items = list(dirpath.iterdir())
    except OSError:
        return False
    if not items:
        return True
    if len(items) == 1:
        name = items[0].name
        return name == "_intro_" or name.startswith("_intro_.")
    return False


def remove_empty_dirs(base: Path, dry_run: bool) -> None:
    """Delete all empty directories under base (bottom-up). Treats only-_intro_ as empty."""
    deleted = []
    for dirpath in sorted(base.rglob("*"), key=lambda p: (-len(p.parts),)):
        if not dirpath.is_dir():
            continue
        try:
            if not _effectively_empty(dirpath):
                continue
            deleted.append(dirpath)
            if not dry_run:
                shutil.rmtree(dirpath)  # removes folder and any contents (e.g. _intro_)
        except OSError:
            pass
    if deleted:
        print("Removing empty folders...")
        for d in deleted:
            rel = d.relative_to(base) if base in d.parents else d.name
            print(f"  [rmdir] {rel}" if dry_run else f"  [removed] {rel}")


def phase_range_folder(phase_index: int, num_phases: int) -> str:
    """Folder name for phase index (0-based). E.g. 0->1-20, 20->21-40, 40->41-60."""
    start = (phase_index // 20) * 20 + 1
    end = min(start + 19, num_phases)
    return f"{start}-{end}"


def organize_into_phase_folders(base: Path, dry_run: bool) -> None:
    """Move .txt files into folders 1-20, 21-40, 41-60, ... by phase number in filename; rest to Other."""
    num_phases = len(PHASES)
    phase_re = re.compile(r"^(\d{3})\s*-\s*")
    to_move: list[tuple[Path, Path]] = []  # (src, dest_dir)

    for fp in base.glob("*.txt"):
        if fp.name == ORDER_FILE_NAME:
            continue
        name = fp.name
        m = phase_re.match(name)
        if m:
            phase_idx = int(m.group(1))
            folder_name = phase_range_folder(phase_idx, num_phases)
            dest_dir = base / folder_name
            if fp.parent != dest_dir:
                to_move.append((fp, dest_dir))
        else:
            dest_dir = base / "Other"
            if fp.parent != dest_dir:
                to_move.append((fp, dest_dir))

    if not to_move:
        return
    print("Organizing into phase folders (1-20, 21-40, ...)...")
    for src, dest_dir in to_move:
        dest = dest_dir / src.name
        rel_src = src.relative_to(base) if base in src.parents else src.name
        if dry_run:
            print(f"  [folder] {rel_src} -> {dest_dir.name}/")
        else:
            try:
                dest_dir.mkdir(parents=True, exist_ok=True)
                if dest.exists() and dest != src:
                    dest.unlink()
                shutil.move(str(src), str(dest))
                print(f"  [moved] {rel_src} -> {dest_dir.name}/")
            except Exception as e:
                print(f"  [skip] {rel_src} - {e}")


def content_identity(content: str) -> str:
    """Stable hash of file content for deduplication."""
    return hashlib.sha256(content.encode("utf-8", errors="replace")).hexdigest()


def well_named_score(path: Path, base: Path) -> float:
    """Higher = better name. Prefer files in base; prefer descriptive names over generic."""
    stem = path.stem.lower()
    in_base = path.parent == base
    score = 100.0 if in_base else 0.0
    # Length: longer descriptive names are better (cap benefit)
    score += min(len(stem), 60) * 0.5
    # Generic / bad names
    if re.search(r"new\s*blueprint\s*\d*", stem):
        score -= 80.0
    if stem in ("min", "new", "bp", "x", "1", "2") or len(stem) < 4:
        score -= 60.0
    if re.match(r"^#?\d+\s*[-.]?", stem) and len(stem) < 25:
        score -= 30.0
    # Good signs
    if "per sec" in stem or " per " in stem:
        score += 15.0
    if re.search(r"\d+\s*(per|/|min)", stem):
        score += 10.0
    return score


def dedup_keep_well_named(
    base: Path, txt_files: list[Path], dry_run: bool
) -> list[Path]:
    """Group by content; keep best-named file per group; delete duplicates. Move kept-from-sub to base."""
    # Load content and identity for each file
    identity_to_paths: dict[str, list[Path]] = {}
    path_to_content: dict[Path, str] = {}
    for fp in txt_files:
        try:
            content = fp.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        path_to_content[fp] = content
        ident = content_identity(content)
        identity_to_paths.setdefault(ident, []).append(fp)

    to_delete: list[Path] = []
    to_move: list[tuple[Path, Path]] = []  # (src, dest in base)

    for ident, paths in identity_to_paths.items():
        if len(paths) == 1:
            fp = paths[0]
            if fp.parent != base:
                dest = base / fp.name
                if not dest.exists() or dest == fp:
                    to_move.append((fp, dest))
            continue
        # Pick keeper: best well_named_score
        scored = [(well_named_score(p, base), p) for p in paths]
        scored.sort(key=lambda x: (-x[0], str(x[1])))
        keeper = scored[0][1]
        for _, p in scored[1:]:
            to_delete.append(p)
        if keeper.parent != base:
            dest = base / keeper.name
            if dest in to_delete or (dest.exists() and dest != keeper):
                stem, ext = keeper.stem, keeper.suffix
                k = 1
                while (base / f"{stem} ({k}){ext}").exists():
                    k += 1
                dest = base / f"{stem} ({k}){ext}"
            to_move.append((keeper, dest))

    # Report and execute
    if to_delete or to_move:
        print("Deduplicating: keep well-named, delete duplicates...")
    for fp in to_delete:
        rel = fp.relative_to(base) if base in fp.parents else fp.name
        if dry_run:
            print(f"  [delete] {rel}")
        else:
            try:
                fp.unlink()
                print(f"  [deleted] {rel}")
            except Exception as e:
                print(f"  [skip] {rel} - {e}")
    for src, dest in to_move:
        rel_src = src.relative_to(base) if base in src.parents else src.name
        if dry_run:
            print(f"  [move] {rel_src} -> {dest.name}")
        else:
            try:
                if src.exists():
                    if dest.exists() and dest != src:
                        dest.unlink()
                    shutil.move(str(src), str(dest))
                    print(f"  [moved] {rel_src} -> {dest.name}")
            except Exception as e:
                print(f"  [skip move] {rel_src} - {e}")

    if not dry_run and (to_delete or to_move):
        return collect_txt_files(base)
    # Return list of files we still have (keepers; if moved and not dry_run, their new path)
    kept = set()
    move_dests = {src: dst for src, dst in to_move}
    for ident, paths in identity_to_paths.items():
        scored = [(well_named_score(p, base), p) for p in paths]
        scored.sort(key=lambda x: (-x[0], str(x[1])))
        keeper = scored[0][1]
        kept.add(keeper if dry_run else move_dests.get(keeper, keeper))
    return sorted(kept)


def main() -> None:
    ap = argparse.ArgumentParser(description="Organize DSP blueprints by phase and create install order.")
    ap.add_argument("--dry-run", action="store_true", help="Only print actions, do not rename or write.")
    ap.add_argument("--copy", action="store_true", help="Copy to new names instead of renaming.")
    args = ap.parse_args()

    base = BASE_PATH
    if not base.exists():
        print(f"Base path does not exist: {base}")
        return

    # Delete empty folders first (cleanup from previous runs)
    remove_empty_dirs(base, args.dry_run)

    # Delete duplicate .txt files (identical content); keep one per group (best-named)
    delete_duplicate_txt_by_content(base, args.dry_run)

    txt_files = collect_txt_files(base)
    if not txt_files:
        print(f"No .txt files found under {base}")
        order_path = base / ORDER_FILE_NAME
        lines = [f"{i:03d} - {p}" for i, p in enumerate(PHASES)]
        content = "\n".join(lines)
        if args.dry_run:
            print("Would write blueprint_order_to_install.txt with", len(PHASES), "phases.")
        else:
            order_path.write_text(content, encoding="utf-8")
            print(f"Wrote {order_path} ({len(PHASES)} phases). No blueprints to organize yet.")
        return

    # Deduplicate by content: keep best-named file, delete duplicates (prefer well-named in base)
    txt_files = dedup_keep_well_named(base, txt_files, args.dry_run)
    if not txt_files:
        print("No .txt files left after dedup.")
        if not args.dry_run:
            (base / ORDER_FILE_NAME).write_text(
                "\n".join(f"{i:03d} - {p}" for i, p in enumerate(PHASES)), encoding="utf-8"
            )
        return

    # For each file, get description (if blueprint) and best-matching phase index
    file_matches: list[tuple[Path, int | None, float, str | None]] = []
    for fp in txt_files:
        try:
            content = fp.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            print(f"Skip (read error): {fp.name} - {e}")
            continue
        desc = get_blueprint_description(content)
        best_idx: int | None = None
        best_score = -1.0
        for i, phase in enumerate(PHASES):
            sc = score_match(fp.name, desc, phase)
            if sc > best_score:
                best_score = sc
                best_idx = i
        # Only accept if score is above a threshold
        if best_score < 20.0:
            best_idx = None
        file_matches.append((fp, best_idx, best_score, desc))

    # Build new names: NNN - Phase Name.txt
    # If multiple files match the same phase, append (1), (2), etc.
    # Ensure every target path is unique (different phases can yield same safe_name).
    phase_count: dict[int, int] = {}
    used_paths: set[Path] = set()
    renames: list[tuple[Path, Path]] = []
    unmatched: list[Path] = []

    def unique_path(wanted: Path) -> Path:
        if wanted not in used_paths:
            used_paths.add(wanted)
            return wanted
        stem, ext = wanted.stem, wanted.suffix
        for k in range(1, 1000):
            candidate = base / f"{stem} ({k}){ext}"
            if candidate not in used_paths:
                used_paths.add(candidate)
                return candidate
        return base / f"{stem}_dup{ext}"

    for fp, idx, score, desc in file_matches:
        if idx is None:
            unmatched.append(fp)
            continue
        n = phase_count.get(idx, 0)
        phase_count[idx] = n + 1
        phase_name = PHASES[idx]
        safe_name = re.sub(r'[<>:"/\\|?*]', "-", phase_name)
        if n == 0:
            new_name = f"{idx:03d} - {safe_name}.txt"
        else:
            new_name = f"{idx:03d} - {safe_name} ({n}).txt"
        new_path = unique_path(base / new_name)
        if new_path != fp:
            renames.append((fp, new_path))

    # Report and execute
    for fp, new_path in sorted(renames, key=lambda x: x[1]):
        print(f"  {fp.name}")
        print(f"    -> {new_path.name}")
        if not args.dry_run:
            if args.copy:
                import shutil
                shutil.copy2(fp, new_path)
            else:
                if new_path.exists() and new_path != fp:
                    new_path = base / (new_path.stem + "_new.txt")
                fp.rename(new_path)

    if unmatched:
        print("\nUnmatched (not renamed):")
        for fp in unmatched:
            print(f"  {fp.name}")

    # Write install order file
    order_path = base / ORDER_FILE_NAME
    lines = [f"{i:03d} - {p}" for i, p in enumerate(PHASES)]
    content = "\n".join(lines)
    if args.dry_run:
        print(f"\nWould write {order_path} with {len(PHASES)} phases.")
    else:
        order_path.write_text(content, encoding="utf-8")
        print(f"\nWrote {order_path}")

    # Put files into phase-range folders (1-20, 21-40, 41-60, ...); unmatched -> Other
    organize_into_phase_folders(base, args.dry_run)

    print("Done.")


if __name__ == "__main__":
    main()
