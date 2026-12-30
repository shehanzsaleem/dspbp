# How DSP blueprint files are stored

Worked out from the 290 blueprints in this library in December 2026. `tools/bp_format.py` implements all of it and
decodes every file. Anything marked *unconfirmed* is a reasonable reading, not something tested in the game.

## The text file

One line:

    BLUEPRINT:<header fields, comma separated>"<base64 of gzip data>"<32 hex digit hash>

- **Header:** `x, layout, icon1..icon5, 0, timestamp, game version, title, [3 extra fields], description`.
  12 fields in older files, 15 in newer ones. Title and description are URL-encoded.
- **Icons:** items use their raw ID, recipes ID + 20000, techs ID + 40000.
- **Hash:** a modified MD5 ("MD5F", `src/md5.rs`) of everything before the last quote. A wrong hash is rejected.
- The in-game list shows the **file name**. The title inside the file can be different, so check it when a name looks wrong.

## The data (little-endian)

| Part | Layout |
|---|---|
| Header | 7 × int32: version, cursor x, cursor y, cursor area, width, height, primary area; then uint8 area count |
| Each area | int8 index, int8 parent, then 6 × int16: tropic anchor, segments, offset x, offset y, width, height |
| Buildings | int32 count, then the buildings |
| Tail | version 2 only: foundations and terrain. Kept as raw bytes, not decoded |

### One building, versions 0 and 1

`int32 index, int8 area, float x y z x2 y2 z2 yaw yaw2, int16 item, int16 model, int32 output object, int32 input object,`
`int8 × 6 (output-to slot, input-from slot, output-from slot, input-to slot, output offset, input offset),`
`int16 recipe, int16 filter, int16 parameter count, int32 × parameters`

### One building, version 2 (game 0.10.3x)

`int32 -102, int32 index, int16 item, int16 model, int8 area, float x y z yaw`, then:

- belts (2001–2009): `float tilt`
- sorters (2011–2019): `float tilt pitch x2 y2 z2 yaw2 tilt2 pitch2`
- everything else: nothing

then output object through parameters exactly as above, then `int32 length` and that many bytes of text (length is 0 in
every file here).

The negative first number is how to tell the layouts apart: old files start with the index, which is never negative.

## What the tools can do

| | Read v0 | Read v1 | Read v2 | Write |
|---|---|---|---|---|
| Rust `dspbp` | no | yes | no | v1 only |
| `tools/bp_format.py` | yes | yes | yes | no |

To make a new blueprint, write version 1. The user's original starter kit is version 1 and loads in the current game.

## Building rules

Grid: x runs east, y runs north, one unit is one cell. The equator is 1000 cells round. The widest band, where the
grid does not change, is 161 cells north to south. A blueprint taller than that needs several areas.

**No object** is 4294967295 (-1). **Belts:** each tile's output object is the next tile, output-to slot 1; the last tile
has no output and slot 0. Eastbound yaw is 90; corners keep slot 1 and take the halfway yaw (east to north = 45). Two parameters `(item ID, 0)` put an icon on a tile.

**Joining two blueprints:** players report that pasted belts connect to existing ones only with exactly one tile of
overlap (*unconfirmed*). `Interstellar Station Part 2` has 8 belts extended one tile west for this, so its x = 4 lies on
Part 1's x = 43, and its y = 0 on Part 1's y = 1. The pair then equals `Jumpstart Interstellar Logistics Station`.

**Sorters** run from (x, y) on the input object to (x2, y2) on the output object. The slot is -1 for a belt. The single
parameter is the length, 1 to 3 cells. Mk.I moves 1.5 items/s divided by its length.

**Slot positions**, as offsets from the machine's centre:

| Machine | Order | Top/bottom edge | Side edge |
|---|---|---|---|
| Assembler Mk.I | clockwise from top left: 0–2 top, 3–5 right, 6–8 bottom, 9–11 left | ±0.87 | ±0.88 |
| Arc Smelter, Depot Mk.I | same | ±0.79 | ±0.84 |
| Matrix Lab | **anticlockwise** from top right: 0–2 top, 3–5 left, 6–8 bottom, 9–11 right | ±1.83 | ±2.05 |

The three slots on an edge sit at -0.8, 0 and +0.8.

**Parameters:** depot = number of blocked slots (26 of 30 leaves 4 usable). Matrix Lab = `1, 0` to make cubes, with the
recipe set; `2, 0` to research, with recipe 0. Stacked labs are 3.0 apart in z and each points to the one below as its
input object, with slots 14, 15, 15, 14.

**Closest spacing seen**, centre to centre, larger of dx and dy:

| | Belt | Smelter | Assembler | Depot | Tesla | Lab |
|---|---|---|---|---|---|---|
| Smelter | 2 | 3 | 4 | 3 | 2 | 6 (5 used, *unconfirmed*) |
| Assembler | 2 | 4 | 4 | 3 | 2 | 5 |
| Depot | 2 | 3 | 3 | 4 | 2 | 5 |
| Lab | 3 | 6 | 5 | 5 | 3 | 5 |

Wind turbines: 10. Sorters: at least 0.7 cells apart along their whole length. Two on the same belt tile, one
dropping off and one picking up, are reported as a collision in the game. Tesla Towers here power sorters up to about 7.35 cells away and link at up to 11 cells.

## Scripts

- `python tools/bp_format.py [file]`: check the whole library, or show one file with a map.
- `python tools/bp_starters.py OUTPUT_DIR`: generate the hand-designed starters (belts, blue science, wind, foundations, polar blue feed, red science, Mk.III sorters) and check them.
- `python tools/bp_install_order.py`: rebuild `INSTALL_ORDER.md` and correct the numbers in the guide.
