"""Pure-Python reader for every DSP blueprint format in this library.

The Rust `dspbp` tool cannot read data version 0 or 2 (game 0.10.3x). This can.
Read-only: to write blueprints use dspbp's `undump` with data version 1, which
the current game still loads. Layout is documented in docs/BLUEPRINT_FORMAT.md.

    python tools/bp_format.py                  check that every library file decodes
    python tools/bp_format.py "path/file.txt"  show contents and an ASCII map
"""
import base64
import collections
import gzip
import struct
import sys
from pathlib import Path
from urllib.parse import unquote

import bp_common as c

LIBRARY = c.REPO / "blueprints"
BELTS = (2001, 2002, 2003)
SORTERS = (2011, 2012, 2013, 2014)


class _Reader:
    def __init__(self, data):
        self.data, self.pos = data, 0

    def get(self, fmt):
        v = struct.unpack_from("<" + fmt, self.data, self.pos)
        self.pos += struct.calcsize("<" + fmt)
        return v[0] if len(v) == 1 else v


def _building(r):
    tag = r.get("i")
    tilt = pitch = 0.0
    if tag <= -100:  # new layout: negative tag first, then the index
        index = r.get("i")
        item, model, area = r.get("hhb")
        x, y, z, yaw = r.get("4f")
        x2, y2, z2, yaw2 = x, y, z, yaw
        if 2000 < item < 2010:
            tilt = r.get("f")
        elif 2010 < item < 2020:
            tilt, pitch = r.get("2f")
            x2, y2, z2, yaw2 = r.get("4f")
            r.get("2f")  # tilt2, pitch2
    else:  # old layout: the first int is the index
        index = tag
        area = r.get("b")
        x, y, z, x2, y2, z2, yaw, yaw2 = r.get("8f")
        item, model = r.get("hh")
    out, inp = r.get("ii")
    slots = r.get("6b")
    recipe, filt, nparams = r.get("hhh")
    if not 0 <= nparams <= 4096:
        raise ValueError(f"bad parameter count {nparams} at building {index}")
    params = [r.get("i") for _ in range(nparams)]
    if tag <= -102:  # length-prefixed text; empty in every file seen so far
        n = r.get("i")
        if not 0 <= n <= 100000:
            raise ValueError(f"bad text length {n} at building {index}")
        r.pos += n
    return dict(index=index, area=area, item=item, model=model, x=x, y=y, z=z, yaw=yaw,
                x2=x2, y2=y2, z2=z2, yaw2=yaw2, tilt=tilt, pitch=pitch, out=out, inp=inp,
                output_to_slot=slots[0], input_from_slot=slots[1], output_from_slot=slots[2],
                input_to_slot=slots[3], output_offset=slots[4], input_offset=slots[5],
                recipe=recipe, filter=filt, params=params)


def load(path):
    head, b64, _md5 = Path(path).read_text("utf-8").strip().split('"')
    fields = head.removeprefix("BLUEPRINT:").split(",")
    r = _Reader(gzip.decompress(base64.b64decode(b64)))
    version, _cx, _cy, _area, width, height, _primary = r.get("7i")
    areas = [r.get("bbhhhhhh") for _ in range(r.get("b"))]
    buildings = [_building(r) for _ in range(r.get("i"))]
    return dict(version=version, width=width, height=height, areas=areas, buildings=buildings,
                icons=[int(i) for i in fields[2:7]], game_version=fields[9],
                title=unquote(fields[10]), desc=unquote(fields[-1]),
                tail=r.data[r.pos:])  # v2 only: foundation/terrain section, not decoded


def name(item):
    return c.ITEM_ID_TO_NAME.get(item, f"item{item}")


def ascii_map(bp):
    by_index = {b["index"]: b for b in bp["buildings"]}
    grid = {}
    for b in bp["buildings"]:
        x, y = round(b["x"]), round(b["y"])
        if b["item"] in BELTS:
            o = by_index.get(b["out"])
            step = (round(o["x"]) - x, round(o["y"]) - y) if o else None
            grid[x, y] = {(1, 0): ">", (-1, 0): "<", (0, 1): "^", (0, -1): "v", None: "*"}.get(step, "?")
        elif b["item"] not in SORTERS:
            grid[x, y] = name(b["item"])[0]
    return "\n".join("%3d %s" % (y, "".join(grid.get((x, y), ".") for x in range(bp["width"] + 1)))
                     for y in range(bp["height"], -1, -1))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        bp = load(sys.argv[1])
        print(bp["title"], "| data version", bp["version"], "| game", bp["game_version"],
              "|", len(bp["buildings"]), "structures")
        for (i, rec), n in collections.Counter((b["item"], b["recipe"]) for b in bp["buildings"]).most_common():
            print(f"  {n:5} {name(i)} {c.RECIPE_ID_TO_NAME.get(rec, '')}")
        if bp["width"] <= 200:
            print(ascii_map(bp))
    else:
        ok = collections.Counter()
        for f in sorted(LIBRARY.rglob("*.txt")):
            bp = load(f)
            if bp["version"] < 2 and bp["tail"]:
                raise SystemExit(f"unread bytes in {f}")
            ok[bp["version"]] += 1
        print("decoded files by data version:", dict(ok))
