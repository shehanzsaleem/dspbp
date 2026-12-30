"""Generate the hand-designed starter blueprints and check them.

    python tools/bp_starters.py OUTPUT_DIR

Slot offsets, spacings and field values are copied from working blueprints in the
library (see docs/BLUEPRINT_FORMAT.md). The checks are geometric: they do not
replace pasting the blueprint in the game.
"""
import collections
import math
import sys
from pathlib import Path
from urllib.parse import quote

import bp_common as c
import bp_format

NONE = 4294967295
BELT, SORTER, TESLA, DEPOT, SMELTER, ASM, LAB, WIND = 2001, 2011, 2201, 2101, 2302, 2303, 2901, 2203
REFINERY, PLANT, TANK = 2308, 2204, 2106
MODEL = {BELT: 35, SORTER: 41, TESLA: 44, DEPOT: 51, SMELTER: 62, ASM: 65, LAB: 70, WIND: 53,
         REFINERY: 63, PLANT: 54, TANK: 121}


def _clockwise(ex, ey, s=0.8):
    """Slots 0-11: top L-R, right T-B, bottom R-L, left B-T."""
    return [(-s, ey), (0, ey), (s, ey), (ex, s), (ex, 0), (ex, -s),
            (s, -ey), (0, -ey), (-s, -ey), (-ex, -s), (-ex, 0), (-ex, s)]


SLOTS = {ASM: _clockwise(0.88, 0.87), SMELTER: _clockwise(0.84, 0.79), DEPOT: _clockwise(0.84, 0.79),
         # Matrix Lab runs the other way round: top R-L, left T-B, bottom L-R, right B-T.
         LAB: [(0.86, 1.83), (0, 1.83), (-0.86, 1.83), (-2.05, 0.8), (-2.05, 0), (-2.05, -0.8),
               (-0.8, -1.83), (0, -1.83), (0.8, -1.83), (2.05, -0.8), (2.05, 0), (2.05, 0.8)],
         # Only for the one direction used here: refinery at yaw 180, thermal plant at yaw 270.
         # A refinery has no slots on its fourth side (south here).
         REFINERY: {0: (-0.9, 0.8), 1: (-0.9, 0), 2: (-0.9, -0.8), 3: (0.9, -0.8), 4: (0.9, 0), 5: (0.9, 0.8),
                    6: (0.8, 2.86), 7: (0, 2.86), 8: (-0.8, 2.86)},
         PLANT: {0: (-0.73, -1.69), 1: (0, -1.69), 2: (0.71, -1.69), 3: (0, 0.69), 4: (-0.73, 0.69)}}
# Closest centre-to-centre spacing seen in the library (larger of dx, dy). Smelter-lab is
# taken from assembler-lab, because smelters are the smaller of the two.
MIN_GAP = {frozenset(k): v for k, v in {
    (ASM, BELT): 2, (ASM, ASM): 4, (ASM, SMELTER): 4, (ASM, TESLA): 2, (ASM, DEPOT): 3, (ASM, LAB): 5,
    (SMELTER, BELT): 2, (SMELTER, SMELTER): 3, (SMELTER, TESLA): 2, (SMELTER, DEPOT): 3, (SMELTER, LAB): 5,
    (DEPOT, BELT): 2, (DEPOT, DEPOT): 4, (DEPOT, TESLA): 2, (DEPOT, LAB): 5,
    (LAB, BELT): 3, (LAB, LAB): 5, (LAB, TESLA): 3, (TESLA, BELT): 1, (TESLA, TESLA): 1, (WIND, WIND): 10,
    (REFINERY, REFINERY): 3, (REFINERY, BELT): 3, (REFINERY, TESLA): 2, (REFINERY, LAB): 6, (REFINERY, SMELTER): 5,
    (REFINERY, PLANT): 7, (REFINERY, TANK): 6, (PLANT, PLANT): 4, (PLANT, BELT): 3, (PLANT, TESLA): 4,
    (PLANT, SMELTER): 6, (PLANT, LAB): 7, (PLANT, TANK): 7, (TANK, BELT): 1.1, (TANK, TESLA): 3,
    (TANK, SMELTER): 5, (TANK, LAB): 5}.items()}
TESLA_REACH = 7.35  # cells; the farthest sorter powered by a tower in "#02 Smelters"
SORTER_GAP = 0.7    # cells; closer than this and the game reports a collision
TESLA_LINK = 13     # cells; tower spacing used in "Interstellar Station Part 1"


class Plan:
    def __init__(self):
        self.b = []
        self.nodes = {}

    def _add(self, item, x, y, z=0.0, **kw):
        h = dict(index=len(self.b), area_index=0, local_offset_x=x, local_offset_y=y, local_offset_z=z,
                 local_offset_x2=x, local_offset_y2=y, local_offset_z2=z, yaw=0.0, yaw2=0.0,
                 item_id=item, model_index=MODEL[item], output_object_index=NONE, input_object_index=NONE,
                 output_to_slot=0, input_from_slot=0, output_from_slot=0, input_to_slot=0,
                 output_offset=0, input_offset=0, recipe_id=0, filter_id=0, parameter_count=0)
        params = kw.pop("params", [])
        h.update(kw, parameter_count=len(params))
        raw = [v for p in params for v in int(p).to_bytes(4, "little")]
        self.b.append(dict(header=h, param={"Unknown": raw}))
        return h

    def machine(self, item, x, y, recipe):
        return self._add(item, x, y, recipe_id=c.RECIPE_NAME_TO_ID[recipe], params=[0])

    def tower(self, x, y):
        return self._add(TESLA, x, y)

    def depot(self, x, y, blocked):
        return self._add(DEPOT, x, y, params=[blocked], output_to_slot=14, input_from_slot=15,
                         output_from_slot=15, input_to_slot=14)

    def labs(self, x, y, levels, produce, recipe="ElectromagneticMatrix"):
        base = below = None
        for i in range(levels):
            below = self._add(LAB, x, y, 3.0 * i, params=[1 if produce else 2, 0],
                              recipe_id=c.RECIPE_NAME_TO_ID[recipe] if produce else 0,
                              input_object_index=below["index"] if below else NONE,
                              output_to_slot=14, input_from_slot=15, output_from_slot=15, input_to_slot=14)
            base = base or below
        return base

    def belt(self, x1, x2, y, label=None):
        """Eastbound belt, optionally with an item icon on its first tile."""
        for x in range(x1, x2 + 1):
            last = x == x2
            h = self._add(BELT, x, y, yaw=90.0, yaw2=90.0, input_to_slot=1, output_to_slot=0 if last else 1,
                          output_object_index=NONE if last else len(self.b) + 1)
            param = None
            if label and x == x1:
                param = dict(label=c.ITEM_NAME_TO_ID[label], count=0)
                h["parameter_count"] = 2
            self.b[-1]["param"] = {"Belt": param}
            self.nodes[x, y] = h

    def path(self, *corners, label=None):
        """Belt through the given corners, in flow order. Straight eastbound runs can use belt()."""
        tiles = [corners[0]]
        for x2, y2 in corners[1:]:
            x, y = tiles[-1]
            assert (x == x2) != (y == y2), (x, y, x2, y2)
            sx, sy = (x2 > x) - (x2 < x), (y2 > y) - (y2 < y)
            tiles += [(x + sx * i, y + sy * i) for i in range(1, abs(x2 - x) + abs(y2 - y) + 1)]
        for i, (x, y) in enumerate(tiles):
            # Yaw follows the flow; on a corner it is halfway between the two directions.
            (xa, ya), (xb, yb) = tiles[max(i - 1, 0)], tiles[min(i + 1, len(tiles) - 1)]
            yaw = math.degrees(math.atan2(xb - xa, yb - ya)) % 360
            last = i == len(tiles) - 1
            h = self._add(BELT, x, y, yaw=yaw, yaw2=yaw, input_to_slot=1, output_to_slot=0 if last else 1,
                          output_object_index=NONE if last else len(self.b) + 1)
            param = None
            if label and i == 0:
                param = dict(label=c.ITEM_NAME_TO_ID[label], count=0)
                h["parameter_count"] = 2
            self.b[-1]["param"] = {"Belt": param}
            self.nodes[x, y] = h

    def sorter(self, src, dst, only=None):
        """src/dst: (machine, slot) or the (x, y) of a belt tile."""
        ends = []
        for e in (src, dst):
            if isinstance(e[0], dict):
                m, slot = e
                dx, dy = SLOTS[m["item_id"]][slot]
                ends.append((m["index"], slot, m["local_offset_x"] + dx, m["local_offset_y"] + dy))
            else:
                ends.append((self.nodes[e]["index"], -1, e[0], e[1]))
        (i1, s1, x1, y1), (i2, s2, x2, y2) = ends
        dist = math.hypot(x2 - x1, y2 - y1)
        length = 1 if dist < 1.7 else 2 if dist < 2.6 else 3
        assert dist < 3.5, dist
        dx, dy = x2 - x1, y2 - y1
        yaw = (90.0 if dx > 0 else 270.0) if abs(dx) > abs(dy) else (0.0 if dy > 0 else 180.0)
        return self._add(SORTER, x1, y1, local_offset_x2=x2, local_offset_y2=y2, yaw=yaw, yaw2=yaw,
                         output_object_index=i2, input_object_index=i1, output_to_slot=s2,
                         input_from_slot=s1, input_to_slot=1, params=[length],
                         filter_id=c.ITEM_NAME_TO_ID[only] if only else 0)

    def save(self, path, title, desc, icons, layout=None):
        n = [b["header"] for b in self.b]
        w = round(max(h["local_offset_x"] for h in n)) + 1
        hgt = round(max(h["local_offset_y"] for h in n)) + 1
        data = dict(
            header=dict(version=1, cursor_offset_x=w // 2, cursor_offset_y=hgt // 2, cursor_target_area=0,
                        dragbox_size_x=w, dragbox_size_y=hgt, primary_area_index=0, area_count=1),
            areas=[dict(index=0, parent_index=-1, tropic_anchor=0, area_segments=200, anchor_local_offset_x=0,
                        anchor_local_offset_y=0, width=w, height=hgt)],
            building_count=len(n), buildings=self.b)
        bp = dict(header_fixed0_1=0, layout=layout or [10, 10, 20, 30][len(icons)], header_fixed0_2=0,
                  icons=[c.ITEM_NAME_TO_ID.get(i, i) for i in icons] + [0] * (5 - len(icons)),
                  timestamp=638008146332250366, game_version="0.9.27.14659", extra_header_fields=[],
                  icon_text=quote(title, safe=""), desc=quote(desc, safe=""), data=data)
        if not c.undump(bp, path):
            raise SystemExit(f"undump failed for {path}")


def belts():
    p = Plan()
    p.belt(0, 9, 0, "IronOre")
    p.belt(2, 11, 4, "IronIngot")
    for x in (2, 5, 8):
        s = p.machine(SMELTER, x, 2, "IronIngot")
        p.sorter((x, 0), (s, 7))
        p.sorter((s, 1), (x, 4))
    gear = p.machine(ASM, 6, 6, "Gear")
    make = p.machine(ASM, 10, 6, "ConveyorBeltMKI")
    p.sorter((6, 4), (gear, 7))
    p.sorter((10, 4), (make, 7))
    p.sorter((gear, 4), (make, 10))
    box = p.depot(10, 10, 26)  # 4 of 30 slots open = 1200 belts
    for a, d in ((0, 8), (1, 7), (2, 6)):
        p.sorter((make, a), (box, d))
    p.tower(3, 6)
    p.tower(12, 6)
    return p


def science():
    p = Plan()
    p.belt(0, 16, 0, "IronOre")
    p.belt(0, 3, 14, "CopperOre")
    p.belt(1, 15, 10, "CopperIngot")
    iron = p.machine(SMELTER, 3, 2, "IronIngot")
    mag1 = p.machine(SMELTER, 12, 2, "Magnet")
    mag2 = p.machine(SMELTER, 15, 2, "Magnet")
    copper = p.machine(SMELTER, 1, 12, "CopperIngot")
    circuit = p.machine(ASM, 3, 6, "CircuitBoard")
    coil = p.machine(ASM, 13, 6, "MagneticCoil")
    make = p.labs(8, 7, 3, True)
    research = p.labs(8, 13, 3, False)
    for x, m in ((3, iron), (12, mag1), (15, mag2)):
        p.sorter((x, 0), (m, 7))
    p.sorter((1, 14), (copper, 1))
    p.sorter((copper, 7), (1, 10))
    p.sorter((iron, 0), (circuit, 8))
    p.sorter((iron, 2), (circuit, 6))
    p.sorter((mag1, 1), (coil, 8))
    p.sorter((mag2, 0), (coil, 6))
    for m, x in ((circuit, 3), (coil, 13)):  # two each: 3-long sorters only move 0.5 per sec
        far = -1 if m is circuit else 1  # keep clear of the corner next to the labs
        p.sorter((x, 10), (m, 1))
        p.sorter((x + far, 10), (m, 1 + far))
    p.sorter((circuit, 3), (make, 4))
    p.sorter((circuit, 4), (make, 5))
    p.sorter((coil, 11), (make, 10))
    p.sorter((coil, 10), (make, 9))
    p.sorter((make, 0), (research, 8))
    p.sorter((make, 2), (research, 6))
    for x, y in ((6, 2), (10, 2), (5, 12), (15, 8)):
        p.tower(x, y)
    return p


def wind():
    """150 turbines, the Mass Construction Lv1 limit, 10 cells apart. Turbines link to each other."""
    p = Plan()
    for y in range(10):
        for x in range(15):
            p._add(WIND, 10 * x, 10 * y)
    return p


def foundations():
    """60 per min. 3 iron, 3 steel and 3 brick smelters exactly feed 1 craft per sec."""
    p = Plan()
    p.belt(0, 9, 0, "IronOre")
    p.belt(2, 13, 4, "IronIngot")
    p.belt(6, 19, 8, "Steel")
    p.belt(2, 20, 12, "StoneBrick")
    p.belt(0, 9, 16, "Stone")
    for x in (2, 5, 8):
        iron = p.machine(SMELTER, x, 2, "IronIngot")
        p.sorter((x, 0), (iron, 7))
        p.sorter((iron, 1), (x, 4))
        steel = p.machine(SMELTER, x + 4, 6, "Steel")  # not above the iron smelter: sorters would collide
        p.sorter((x + 4, 4), (steel, 7))
        p.sorter((steel, 1), (x + 4, 8))
        brick = p.machine(SMELTER, x, 14, "StoneBrick")
        p.sorter((x, 16), (brick, 1))
        p.sorter((brick, 7), (x, 12))
    box = p.depot(14, 10, 26)
    for x, side, into in ((10, 4, 10), (18, 10, 4)):
        make = p.machine(ASM, x, 10, "Foundation")
        p.sorter((x, 8), (make, 7))
        p.sorter((x - 1, 12), (make, 0))
        p.sorter((x + 1, 12), (make, 2))
        p.sorter((make, side), (box, into))
    for x, y in ((11, 2), (2, 6), (15, 6), (2, 10), (12, 14)):
        p.tower(x, y)
    return p


def polar_blue():
    """180 blue cubes per min onto a belt: 9 labs. With the 3 in science() that feeds 12 research labs.

    Per second: 6 iron ore (a full Mk.I belt) and 3 copper ore; 3 iron, 3 magnets and 3 copper ingots;
    3 circuits and 3 coils (two assemblers each, all running flat out).
    """
    p = Plan()
    p.belt(4, 31, 0, "IronOre")
    p.belt(0, 7, 12, "CopperOre")
    p.belt(1, 32, 8, "CopperIngot")
    p.belt(7, 16, 4, "IronIngot")
    p.belt(19, 33, 4, "Magnet")
    for x in (7, 10, 13, 19, 22, 25, 28, 31):  # iron first: it takes 3 ore per sec, magnets get the rest
        m = p.machine(SMELTER, x, 2, "IronIngot" if x < 16 else "Magnet")
        p.sorter((x, 0), (m, 7))
        p.sorter((m, 1), (x, 4))
    for x in (1, 4, 7):
        m = p.machine(SMELTER, x, 10, "CopperIngot")
        p.sorter((x, 12), (m, 1))
        p.sorter((m, 7), (x, 8))
    p.path((10, 9), (17, 9), (17, 11), (35, 11), label="CircuitBoard")
    p.path((33, 9), (19, 9), (19, 10), (35, 10), label="MagneticCoil")
    p.belt(22, 36, 17, "ElectromagneticMatrix")
    for x, recipe in ((11, "CircuitBoard"), (15, "CircuitBoard"), (26, "MagneticCoil"), (32, "MagneticCoil")):
        m = p.machine(ASM, x, 6, recipe)
        p.sorter((x, 4), (m, 7))
        p.sorter((x + 1, 4), (m, 6))
        p.sorter((x, 8), (m, 1))
        p.sorter((m, 0), (x - 1, 9))  # two outputs: 2-long sorters only move 0.75 per sec
        p.sorter((m, 2), (x + 1, 9))
    for x in (22, 28, 34):
        m = p.labs(x, 14, 3, True)
        p.sorter((x, 11), (m, 7))
        p.sorter((x - 1, 10), (m, 6))
        p.sorter((x + 1, 10), (m, 8))
        p.sorter((m, 1), (x, 17))
    for x, y in ((5, 6), (13, 6), (20, 6), (29, 6), (25, 14), (31, 14)):
        p.tower(x, y)
    return p


def red():
    """90 red cubes per min from one full Mk.I belt of crude oil and one of coal. Needs no X-ray cracking.

    Per second: 6 crude oil -> 3 hydrogen + 6 refined oil; 6 coal -> 3 graphite; 9 labs -> 1.5 cubes.
    Nine thermal plants burn 5.4 of the refined oil (19.4 MW); the rest goes to a tank. If refined oil has
    nowhere to go, the refineries stop and so does the hydrogen.
    """
    p = Plan()
    p.belt(6, 41, 9, "CrudeOil")
    p.path((42, 10), (2, 10), label="Hydrogen")
    p.belt(6, 46, 11, "RefinedOil")
    p.path((19, 17), (3, 17), label="EnergeticGraphite")
    p.path((15, 18), (0, 18), label="EnergyMatrix")
    p.belt(3, 19, 22, "Coal")
    # (centre, crude column, oil column). Next to labs, two crude columns side by side leave room for lab sorters.
    refineries = [(7, 1, -1), (10, -1, 1), (13, 1, -1), (16, -1, 1)]
    refineries += [(x, -1, 1) for x in (20, 23, 26, 29, 33, 36, 39, 42)]
    for x, crude, oil in refineries:
        m = p.machine(REFINERY, x, 5, "PlasmaRefining")
        m["yaw"] = m["yaw2"] = 180.0
        slot = {-1: 8, 1: 6}
        p.sorter((x + crude, 9), (m, slot[crude]))
        p.sorter((m, 7), (x, 10), "Hydrogen")
        p.sorter((m, slot[oil]), (x + oil, 11), "RefinedOil")
    for x in range(4, 20, 3):
        m = p.machine(SMELTER, x, 20, "EnergeticGraphite")
        p.sorter((x, 22), (m, 1))
        p.sorter((m, 7), (x, 17))
    for x in (3, 9, 15):
        m = p.labs(x, 14, 3, True, "EnergyMatrix")
        p.sorter((x - 1, 10), (m, 6))
        p.sorter((x, 10), (m, 7))
        p.sorter((x, 17), (m, 1))
        p.sorter((m, 2), (x - 1, 18))
    for x in (25, 32, 41):
        below = None
        for y in (14, 18, 22):
            m = p._add(PLANT, x, y, yaw=270.0, yaw2=270.0)
            if below:  # fuel is handed on from plant to plant
                p.sorter((below, 3), (m, 1))
            else:
                p.sorter((x, 11), (m, 1))
                p.sorter((x + 1, 11), (m, 2))
            below = m
    tank = p._add(TANK, 48, 11, params=[1, 1], output_to_slot=14, input_from_slot=15, output_from_slot=15,
                  input_to_slot=14)
    end = p._add(BELT, 46.88, 11, yaw=90.0, yaw2=90.0, input_to_slot=1, output_to_slot=3,
                 output_object_index=tank["index"])
    p.b[-1]["param"] = {"Belt": None}
    p.nodes[46, 11].update(output_object_index=end["index"], output_to_slot=1)
    for x, y in ((5, 5), (18, 5), (31, 6), (44, 5), (25, 0), (38, 0), (6, 14), (12, 14), (20, 15), (36, 15),
                 (8, 24), (16, 24)):
        p.tower(x, y)
    return p


def sorters_mk3():
    """30 Mk.III sorters per min from ore. Two motor assemblers and the gear assembler run flat out.

    Per second: 4.5 iron ore -> 3.25 iron + 1.25 magnets; 0.875 copper ore; 0.75 gears, 0.75 motors, 1.25 coils,
    0.5 circuits, 0.25 turbines, 0.5 of each sorter tier.
    """
    p = Plan()
    p.belt(0, 36, -1, "IronOre")
    p.belt(1, 31, 3, "IronIngot")
    p.belt(33, 37, 3, "Magnet")
    p.belt(3, 22, 7, "ElectricMotor")
    p.belt(27, 37, 7, "CopperIngot")
    p.path((38, 8), (2, 8), label="MagneticCoil")
    p.belt(22, 27, 12, "CopperOre")
    for x in (1, 4, 8, 12, 33, 36):
        m = p.machine(SMELTER, x, 1, "IronIngot" if x < 20 else "Magnet")
        p.sorter((x, -1), (m, 7))
        p.sorter((m, 1), (x, 3))
    copper = p.machine(SMELTER, 27, 10, "CopperIngot")
    p.sorter((27, 12), (copper, 1))
    p.sorter((copper, 7), (27, 7))
    p.sorter((copper, 6), (28, 7))
    motor1, gear, motor2, turbine, mk3, mk2, mk1, circuit, coil = [p.machine(ASM, x, 5, recipe) for x, recipe in (
        (2, "ElectricMotor"), (6, "Gear"), (10, "ElectricMotor"), (14, "ElectromagneticTurbine"),
        (18, "SorterMKIII"), (22, "SorterMKII"), (26, "SorterMKI"), (30, "CircuitBoard"), (37, "MagneticCoil"))]
    for m in (motor1, gear, motor2, mk1, circuit, coil):
        p.sorter((m["local_offset_x"], 3), (m, 7))
    for m in (motor1, motor2, turbine):
        p.sorter((m["local_offset_x"], 8), (m, 1))
    for m in (motor1, motor2):
        p.sorter((m, 2), (m["local_offset_x"] + 1, 7))
    for m in (circuit, coil):
        p.sorter((m["local_offset_x"], 7), (m, 1))
    p.sorter((coil, 0), (36, 8))
    p.sorter((coil, 2), (38, 8))
    p.sorter((13, 7), (turbine, 0))
    p.sorter((22, 7), (mk2, 1))
    for a, b in ((gear, motor1), (circuit, mk1), (mk1, mk2), (mk2, mk3)):  # to the machine on the left
        p.sorter((a, 10), (b, 4))
    for a, b in ((gear, motor2), (turbine, mk3)):  # to the machine on the right
        p.sorter((a, 4), (b, 10))
    done = p.depot(18, 1, 0)
    p.sorter((mk3, 7), (done, 1))
    old = p.depot(22, 1, 0)  # optional: old Mk.I sorters, put in by hand
    p.sorter((old, 1), (mk2, 7))
    for x, y in ((6, 1), (12, 5), (16, 9), (24, 10), (33, 5), (30, 1)):
        p.tower(x, y)
    for b in p.b:  # the lowest row must be y = 0
        b["header"]["local_offset_y"] += 1
        b["header"]["local_offset_y2"] += 1
    return p


def red_xray():
    """270 red cubes per min from one full Mk.I belt of crude oil and one of coal. Three equal rows of 90.

    Per row and second: 2 crude -> 1 hydrogen + 2 refined oil (4 refineries); 2 refined oil -> 2 hydrogen + 2
    graphite net (8 X-ray cracking); 2 coal -> 1 graphite (2 smelters); 9 labs use 3 hydrogen + 3 graphite.
    Nothing is left over. Each plasma refinery hands its oil straight to the cracker on either side.
    Neighbouring crackers hand each other hydrogen. Without that the labs drain the belt, no cracker can
    start, the plasma refineries fill with oil and the row stops for good.
    The third lab stack gets only coal graphite and must be last to hydrogen. Otherwise it takes hydrogen
    from the other two, cracker graphite backs up and crackers stop for good.
    """
    p = Plan()
    rows = (0, 10, 20)
    p.path((-3, 4), (-3, rows[-1] + 4), (41, rows[-1] + 4), label="CrudeOil")  # the last row is the trunk's end
    p.path((71, 0), (71, rows[-1] + 3), label="Coal")
    p.path((52, -1), (67, -1), (67, rows[-1]), label="EnergyMatrix")  # starts as the first row's cube belt
    for r in rows:
        lab_y = r + 2  # below the belts: one short, fast hydrogen sorter per stack, so none slips past
        p.path((1, r + 5), (61, r + 5), (61, r + 1), label="Hydrogen")
        p.belt(2, 59, r + 6, "EnergeticGraphite")
        if r != rows[-1]:
            p.path((-2, r + 6), (-2, r + 4), (41, r + 4), label="CrudeOil")
            for y in (r + 5, r + 6):  # sorters tap the trunk, so no splitters
                p.sorter((-3, y), (-2, y))
        if r:
            p.path((52, r - 1), (66, r - 1), label="EnergyMatrix")  # joins the trunk from the left
            p.nodes[66, r - 1].update(output_object_index=p.nodes[67, r - 1]["index"], output_to_slot=2)
        previous = None
        for x in (6, 18, 30, 42):  # refineries 4 apart: 3 is too tight away from the equator
            left, plasma, right = [p.machine(REFINERY, x + d, r, recipe) for d, recipe in (
                (-4, "XrayCracking"), (0, "PlasmaRefining"), (4, "XrayCracking"))]
            for m in (left, plasma, right):
                m["yaw"] = m["yaw2"] = 180.0
            p.sorter((x - 1, r + 4), (plasma, 8))
            p.sorter((plasma, 7), (x, r + 5), "Hydrogen")
            p.sorter((plasma, 1), (left, 4), "RefinedOil")
            p.sorter((plasma, 4), (right, 1), "RefinedOil")
            if previous:
                p.sorter((previous, 4), (left, 1), "Hydrogen")
                p.sorter((left, 2), (previous, 3), "Hydrogen")
            else:  # nothing upstream: started by its neighbour, then runs on its own hydrogen
                p.sorter((plasma, 0), (left, 5), "Hydrogen")
            for m in (left, right):
                mx, first = m["local_offset_x"], m is left and not previous
                p.sorter((mx + (1 if first else -1), r + 5), (m, 6 if first else 8))
                p.sorter((m, 8 if first else 6), (mx + (-1 if first else 1), r + 5), "Hydrogen")
                p.sorter((m, 7), (mx, r + 6), "EnergeticGraphite")
            previous = right
        for x in (52, 58, 64):
            m = p.labs(x, lab_y, 3, True, "EnergyMatrix")
            stack2 = m if x == 58 else None if x == 52 else stack2
            p.sorter((m, 7), (x, r - 1))
            if x < 64:
                p.sorter((x, r + 5), (m, 1))
                p.sorter((x - 1, r + 6), (m, 2))
                p.sorter((x + 1, r + 6), (m, 0))
        # The belt then turns down between stacks 2 and 3, so stack 2 gets a second go before stack 3.
        p.sorter((61, r + 3), (stack2, 11))
        p.sorter((61, r + 1), (m, 5))
        for dy, out, into in ((1, 9, 10), (-2, 11, 9)):
            coke = p.machine(SMELTER, 69, lab_y + dy, "EnergeticGraphite")
            p.sorter((71, lab_y + dy), (coke, 4))
            p.sorter((coke, out), (m, into))
        for x, y in ((0, r + 2), (12, r + 2), (24, r + 2), (36, r + 2), (48, r + 2), (55, lab_y), (66, r + 5)):
            p.tower(x, y)
    for b in p.b:  # the lowest row and column must be 0
        b["header"]["local_offset_y"] += 1
        b["header"]["local_offset_y2"] += 1
        b["header"]["local_offset_x"] += 3
        b["header"]["local_offset_x2"] += 3
    return p


def sorter_gap(a, b):
    """Shortest distance between two sorters, seen from above."""
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    def to_line(p, q, r):
        dx, dy = r[0] - q[0], r[1] - q[1]
        k = max(0, min(1, ((p[0] - q[0]) * dx + (p[1] - q[1]) * dy) / (dx * dx + dy * dy)))
        return math.dist(p, (q[0] + k * dx, q[1] + k * dy))

    a1, a2, b1, b2 = (a["x"], a["y"]), (a["x2"], a["y2"]), (b["x"], b["y"]), (b["x2"], b["y2"])
    if side(a1, a2, b1) * side(a1, a2, b2) < 0 and side(b1, b2, a1) * side(b1, b2, a2) < 0:
        return 0
    return min(to_line(a1, b1, b2), to_line(a2, b1, b2), to_line(b1, a1, a2), to_line(b2, a1, a2))


def check(path):
    """Re-read the written file with the independent decoder and verify it."""
    bp = bp_format.load(path)
    bs = bp["buildings"]
    by = {b["index"]: b for b in bs}
    solid = [b for b in bs if b["item"] != SORTER and b["z"] < 0.5]
    towers = [b for b in bs if b["item"] == TESLA]
    bad = []
    for i, a in enumerate(solid):
        for b in solid[i + 1:]:
            if a["item"] == b["item"] == BELT:
                continue
            gap = max(abs(a["x"] - b["x"]), abs(a["y"] - b["y"]))
            if gap < MIN_GAP[frozenset((a["item"], b["item"]))]:
                bad.append(("too close", a["index"], b["index"], gap))
    tiles = collections.Counter((round(b["x"], 1), round(b["y"], 1)) for b in bs if b["item"] == BELT)
    bad += [("belts overlap", k) for k, n in tiles.items() if n > 1]
    sorters = [b for b in bs if b["item"] == SORTER]
    bad += [("sorters collide", a["index"], b["index"]) for i, a in enumerate(sorters) for b in sorters[i + 1:]
            if sorter_gap(a, b) < SORTER_GAP]
    used = collections.Counter()
    for s in (b for b in bs if b["item"] == SORTER):
        for idx, slot, x, y in ((s["inp"], s["input_from_slot"], s["x"], s["y"]),
                                (s["out"], s["output_to_slot"], s["x2"], s["y2"])):
            o = by[idx]
            dx, dy = (0, 0) if o["item"] == BELT else SLOTS[o["item"]][slot]
            if abs(o["x"] + dx - x) > 0.01 or abs(o["y"] + dy - y) > 0.01:
                bad.append(("sorter end off its slot", s["index"]))
            if o["item"] != BELT:
                used[idx, slot] += 1
    bad += [("slot used twice", k) for k, n in used.items() if n > 1]
    for b in bs:
        if b["item"] in (SORTER, ASM, SMELTER, LAB, REFINERY):
            x, y = (b["x"] + b["x2"]) / 2, (b["y"] + b["y2"]) / 2
            if min(math.dist((x, y), (t["x"], t["y"])) for t in towers) > TESLA_REACH:
                bad.append(("no power", b["index"]))
    linked = {0} if towers else set()
    for _ in towers:
        linked |= {j for i in linked for j, t in enumerate(towers)
                   if math.dist((t["x"], t["y"]), (towers[i]["x"], towers[i]["y"])) <= TESLA_LINK}
    if len(linked) != len(towers):
        bad.append(("towers not linked",))
    print(f"\n{path.name}: {len(bs)} structures, {bp['width']}x{bp['height']}, problems: {bad or 'none'}")
    for (i, r), n in collections.Counter((b["item"], b["recipe"]) for b in bs).most_common():
        print(f"  {n:3} {bp_format.name(i)} {c.RECIPE_ID_TO_NAME.get(r, '')}")
    if bp["width"] < 80:
        print(bp_format.ascii_map(bp))
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    a, b = out / "001 - Starter Conveyor Belts.txt", out / "002 - Starter Blue Science.txt"
    w = out / "009 - Basic Wind Power x150.txt"
    g = out / "010 - Starter Foundations.txt"
    belts().save(a, "Starter Conveyor Belts",
                 "Iron ore in (2.25 per sec), conveyor belts out: 135 per min into the chest, which stops at 1200. "
                 "Needs about 1.9 MW.", ["ConveyorBeltMKI"])
    science().save(b, "Starter Blue Science",
                   "Iron ore 2 per sec and copper ore 1 per sec in. Makes 60 blue cubes per min and passes them "
                   "straight to the research labs. Needs about 5.2 MW.", ["ElectromagneticMatrix", "MatrixLab"])
    wind().save(w, "Basic Wind Power x150",
                "150 wind turbines, 10 apart, linked to each other. About 45 MW at 100% wind. "
                "Place it near the equator and join it to your base with a Tesla Tower.", ["WindTurbine"])
    foundations().save(g, "Starter Foundations",
                       "Iron ore 3 per sec and stone 3 per sec in. Makes 60 foundations per min into the chest, "
                       "which stops at 4 stacks. Needs about 4.3 MW.",
                       ["Foundation", 405, "AssemblingMachineMkI"], layout=33)
    q = out / "020 - Polar Blue Science Feed 180 per min.txt"
    polar_blue().save(q, "Polar Blue Science Feed 180 per min",
                      "Iron ore 6 per sec (a full Mk.I belt) and copper ore 3 per sec in. Puts 180 blue cubes per min "
                      "on a belt for the polar labs. Together with the 60 per min starter this feeds 12 research labs. "
                      "Needs about 10 MW.", ["ElectromagneticMatrix"])
    e = out / "022 - Red Science 90 per min (place twice).txt"
    red().save(e, "Red Science 90 per min (place twice)",
               "Crude oil 6 per sec and coal 6 per sec in (one full Mk.I belt each). Makes 90 red cubes per min. "
               "Place twice for 180. Refined oil is burned for power, about 19 MW made and used; the tank takes "
               "the rest. Empty or add tanks before it fills, or the refineries stop.", ["EnergyMatrix"])
    k = out / "024 - Sorter Mk3 Factory from Ore 30 per min.txt"
    sorters_mk3().save(k, "Sorter Mk3 Factory from Ore 30 per min",
                       "Iron ore 4.5 per sec and copper ore 0.9 per sec in. Makes 30 Mk.III sorters per min into the left "
                       "box. The right box is optional: put old Mk.I sorters in it and they are upgraded too. "
                       "Needs about 5 MW.", ["SorterMKIII"])
    x = out / "023 - Red Science 270 per min (X-ray + Coal).txt"
    red_xray().save(x, "Red Science 270 per min (X-ray + Coal)",
                    "Crude oil 6 per sec (left) and coal 6 per sec (right) in, one full Mk.I belt each. Makes 270 red "
                    "cubes per min with nothing left over. Research X-ray Cracking first. Needs about 54 MW.",
                    ["EnergyMatrix"])
    for f in (a, b, w, g, q, e, k, x):
        check(f)
