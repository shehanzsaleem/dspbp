# Dyson Sphere Program — Definitive Perfect-Ratio Progression Plan

**Version target:** v0.10.x (Rocket/Mission era) · **Goal:** 32-star cluster domination
**Scope:** **DARK FOG OFF (no combat).** Manual until blueprints unlock, then a fixed numbered blueprint order to victory: all tech, all six matrices, completed Dyson Sphere, sustained antimatter/white science, mass production everywhere.

> ## ⚠️ DARK FOG IS OFF — what this changes
> This run has Dark Fog disabled, so there are **no enemies, no defense, and no loot drops.** Three consequences for the plan and the blueprint portfolio:
> 1. **No combat infrastructure.** Skip all turrets, Signal Towers, Battlefield Analysis Bases, Planetary Shields, ammo, and the "defend each planet" steps. They are not needed and not built.
> 2. **Loot-only buildings are UNAVAILABLE.** These three are crafted only from Dark Fog drops and **cannot be obtained in this run:**
>    - **Negentropy Smelter** → use **Plane Smelter** (the "Late Game" smelter tier is your top buildable smelter).
>    - **Re-composing Assembler (Mk.IV)** → use **Assembling Machine Mk.III**.
>    - **Self-evolution Lab (3×-speed Matrix Lab)** → use the normal **Matrix Lab**.
>    Any blueprint in your library that uses these is filed under `_Dark Fog Only` and is **not buildable** here.
> 3. **Plan top tier = "Late Game" (Plane Smelter) designs**, not "End Game" (Negentropy). Ratios in those Late-Game blueprints are already balanced for Plane Smelters.

> Foundational mechanic the whole plan depends on: science is gated by **six matrices in strict dependency order — Electromagnetic (blue) → Energy (red) → Structure (yellow) → Information (purple) → Gravity (green) → Universe (white)**. Almost every tech costs a combination of these, and you cannot reach a later color's recipe without the earlier-color techs. The entire build order is organized around lighting up these colors in sequence.

---

## THE ROUTE — what to build, in order

Follow this from top to bottom. `INSTALL_ORDER.md` lists the whole library; this picks one path through it.
Sizes are structure counts, and must fit your Mass Construction level (Lv1 = 150, Lv2 = 300, Lv3 = 900).

**Folders:** parts 1 to 3 and the yellow starter are in `Phase 1 and 2 - Blue and Red Science/`, which ends at your first yellow cubes. The yellow lab
upgrade and the station pair are in `Phase 3 - Interstellar Stations/`. Everything later is in the main folder.

### 1. Starter base (Mass Construction Lv1)

| Step | Blueprint | Size | Why |
|---|---|---|---|
| 1 | `001 - Starter Conveyor Belts` | 40 | Belts are the first thing you run out of. Needs iron ore only. |
| 2 | `002 - Starter Blue Science` | 71 | 60 cubes/min straight into research. Needs iron and copper ore only. |
| 3 | `003 - #01 Circuits + Coils` | 148 | First block of the starter hub. |
| 4 | `004 - #02 Smelters` | 130 | |
| 5 | `005 - #03 Storage` | 140 | |
| 6 | `007 - #04 Gears` | 120 | |
| 7 | `009 - Basic Wind Power x150` | 150 | About 45 MW at 100% wind. |
| 8 | `010 - Starter Foundations` | 108 | 60 foundations/min. Needs iron ore and stone only, and about 4.3 MW. |
| 9 | `011 - Spare Foundations Patch` | tiles only | 20 × 18 cells. Repeat it over water or uneven ground before building there. |
| 10 | `012 - #05 Belt+Sorter+Assembler` | 113 | |
| 11 | `013 - #06 Miner + Smelter + Tesla` | 118 | |
| 12 | `014 - #07 Storage + Wind + Splitter` | 114 | |
| 13 | `015 - #08 Power + Engine + Pump` | 121 | |
| 14 | `016 - #09 Monitor + Lab + Tank` | 96 | |

- **Before step 8**, research Steel Smelting and whatever unlocks foundations.
- **Foundation patches:** turn on "Foundations fill depressions only" to use fewer. The larger patch is
  `029 - Foundations Patch (larger)`.
- **Power is tight early.** Step 1 needs about 1.9 MW and step 2 about 5.2 MW, or roughly 7 and 18 turbines at 300 kW each.
  With less power they still run, only slower.
- **Collect turbines before step 7.** A turbine costs 6 iron ingots, 1 gear and 3 magnetic coils, so 150 of them
  take about 900 iron, 150 gears and 450 coils. The hub's circuits, coils and gears feed this. Place the block near the
  equator, on land, and join it to the base with a Tesla Tower.
- **Optional:** `006 - #3.1 Storage (optional)` and `008 - #4.1 Gears (optional)`.
#### Run times

| Date logged | Milestone | Actual | Target |
|---|---|---|---|
| 2026-12-29 | Start through `014 - #07 Storage + Wind + Splitter` (basic starter base, up to splitters) | 1 h 25 min | 30 min |
| 2026-12-30 | First red science | 3 h | Much earlier (exact target not set) |

### 2. Steel, chemicals and polar science (Lv2)

Research Mass Construction Lv2 first (300 blue cubes): everything here except steel is over 150 structures.

| Step | Blueprint | Size | Why |
|---|---|---|---|
| 1 | `017 - #10 Steel Smelting` | 106 | About 90 steel/min on Mk.I. For the full 120, upgrade the six sorters between the iron and steel smelters to Mk.II. |
| 2 | `018 - #11 Chemicals` | 298 | Makes oil extractors and refineries. Carry 30 Mk.I sorters and 248 belts. |
| 3 | `019 - Polar Science (1 of 4)` | 187 | 12 research labs in 4 stacks of 3, around the pole. |
| 4 | `020 - Polar Blue Science Feed 180 per min` | 252 | 9 production labs. With the starter's 3 that makes 12. |

- **Lab ratio:** one lab makes 20 blue cubes/min. One lab researches 60 hashes/s, so what it uses depends on the tech:

  | Hashes per cube | Example | Cubes/min for 12 labs | Production labs needed |
  |---|---|---|---|
  | 90 | Semiconductor Material, Solar Collection | 480 | 24 |
  | 120 | Mass Construction Lv2 | 360 | 18 |
  | **180** | Most others: Steel Smelting, Energy Matrix, Processor | **240** | **12** |
  | 360 | Plasma Extract Refining, Basic Chemical Engineering | 120 | 6 |

  So build **one production lab per research lab**. Each Research Speed level adds another 60 hashes/s per lab.
- **Feeding the pole:** `019` has two belt rings and works with blue alone. Put blue on the ring nearest the labs: its
  sorters are shorter and faster. Leave the other ring for red.
- **Moving the starter's cubes to the pole:** in `002 - Starter Blue Science`, remove the three research labs, lay a belt
  along the row just above the copper ingot belt, and run two Mk.I sorters from the production labs across to it.
- **Power:** `020` needs about 10 MW and the 12 polar labs about 6 MW.
- **Postponed:** `045 - #12 Logistics Drone Upgrade` (247) comes back when logistics bots are wanted.

### 3. Oil and red science (Lv2, then Lv3)

1. `021 - Starter Oil` (107).
2. `022 - Red Science 90 per min (place twice)` (290, needs Lv2). Two stamps make 180/min, the same as `020`.
   - **Each stamp takes one full Mk.I belt of crude oil and one of coal** (6/s each). Two stamps need 12/s of each.
   - **Inside:** 12 refineries, 6 graphite smelters, 9 labs, 9 thermal plants and a tank. No X-ray cracking needed.
   - **Refined oil must keep moving** or the refineries stop, and the hydrogen with them. The thermal plants burn it, but
     only as fast as power is needed, and wind is used first. So give this factory its own grid with about 10 wind
     turbines per stamp to start it, not a link to the 150-turbine block.
   - **Watch the tank.** It holds 10,000, about 28 minutes of oil if nothing is burned and 1 to 2 hours on its own grid.
     Before it fills, put more load on that grid (the polar labs, for example) or add a tank.
   - With the starter's 60/min, blue totals 240/min. A third stamp would bring red to 270/min, enough for all 12 labs.
3. **Unlock the 900 limit (Lv3):** 500 blue + 500 red. Research it as soon as red science runs. One red 90/min stamp is
   enough: it makes 500 red in about 6 minutes.
4. **Research X-ray Cracking** (400 blue + 400 red) while the 90/min factory is still running.
5. `023 - Red Science 270 per min (X-ray + Coal)` (897, needs Lv3). Replaces one red 90/min stamp and makes three times the red
   from the same feed: **6 crude/s on the left, 6 coal/s on the right**, one full Mk.I belt each.
   - **Refineries are 4 cells apart**, so it also fits away from the equator, where cells are narrower.
   - **No by-products**, so no tank to watch and nothing to burn.
   - **Power: about 54 MW**, and unlike the 90/min version it makes none itself. That is about 180 wind turbines at 100% wind.
     `033 - 24 Thermal Power Plants (Coal and Refined Oil)` gives about 52 MW at full load.
   - **Order:** build this and get it running, then remove the old factory. Its thermal plants go with it.
   - **To use it all:** 12 polar labs take at most 240 of each colour/min on most techs. Add labs and blue before a
     second stamp.
   - `104 - Red Science 1 of 8` to `111 - Red Science 8 of 8`, or `112 - Red Science Complete` (867, 120/min), are older
     alternatives that need no coal.
6. `024 - Sorter Mk3 Factory from Ore 30 per min` (211, needs Lv2): stands alone, all Mk.I machines, about 5 MW.
   - **Research first:** the techs for Mk.II sorters, Mk.III sorters and electromagnetic turbines.
   - **Feed it** 4.5 iron ore/s and 0.9 copper ore/s. It makes its own motors, turbines, gears, coils and circuits.
   - **Boxes:** the left one collects Mk.III sorters. The right one is optional: put old Mk.I sorters in it after upgrading
     and they become Mk.III.

Then go straight to part 4. Keep the starter oil: yellow science needs its refined oil.

### 4. Titanium, yellow science and interstellar logistics

1. Carry about 1,200 titanium ingots home by hand; bring plenty of hydrogen for the trip.
2. `025 - Starter Yellow Science (hand-carry Titanium)` (736). **This ends phase 2.**
   - Its 8 labs make yellow cubes but do no research. Carry the cubes to the polar labs.
   - It has no box for titanium: put one, with a sorter, at the start of the belt marked titanium ingot.
   - For 200 cubes it also needs about 1,000 refined oil, 600 graphite and 200 water, plus what fills the belts.
     `021 - Starter Oil` makes 120 refined oil/min. Proliferator is optional, but it includes 9 spray coaters.
3. Spend the first 80 yellow cubes on High-Strength Titanium Alloy (plus 800 blue and 800 red) and the next 120 on
   Interstellar Logistics System (plus 1200 blue and 1200 red). It also needs Planetary Logistics System and
   Reinforced Thruster; check their cube costs in the game.
4. `027 - Interstellar Station Part 1` (593), then `028 - Interstellar Station Part 2` (599). Together they make your first
   stations and vessels, but no science. Part 2 smelts titanium ore; ingots can go straight on its titanium ingot belt.
   `138 - Jumpstart Interstellar Logistics Station` (1185, needs the level
   after Lv3) is a single-stamp alternative.
   - **To join them:** Part 1 first. Then place Part 2 on its right, facing the same way, so the 8 belt ends on Part 2's left
     edge sit exactly on the 8 belt ends on Part 1's right edge: one tile of overlap, no more.
5. `026 - Polar Science (2 of 4)` (163) is first in the phase 3 folder: it adds a third, outer ring for yellow to the polar
   labs. Hand-feed the first 200 yellow cubes to the labs, because this upgrade needs things that come after them:
   - **One Planetary Logistics Station**, which Part 2 makes. It feeds all three rings, so blue, red and yellow each need a
     station at their factory too, with drones. Each station takes 40 titanium ingots.
   - 151 Mk.II belts, 4 Mk.III sorters, 3 spray coaters, a splitter, a box and a logistics distributor.
   - **Placing it:** clear your own feed belts from the gap where the rings start and end; its station goes there. Its ring
     ends overlap the old ones by one tile. Blue is the ring nearest the labs, red the middle, yellow the outside.
6. Titanium budget, in ingots: 600 for 200 yellow cubes, 80 per station and 20 per vessel. Two stations and one vessel
   come to 780. Four planetary stations for the polar labs add 160. The rest of the 1,200 covers belts and machines.
7. Link titanium and silicon imports. **From here everything can be fed by stations.**

### 5. Mid game

Moved here because the first yellow science and stations do not need them: `031 - 24 Refineries Blueprint` (627; replaces
the starter oil), `041 - X Ray Cracking Starter - v2` (336) and `039 - Starter 10 Energetic Graphene` (95).

1. `043 - Mk3 Belts from Raw 90-min` (768), later `038 - Mk3 Belts ILS` (414).
2. `044 - Sorters Mk3 360-min` (990, needs the level after Lv3).
3. `082 - Mid Game Blue Science - v2` (153).
4. `079 - General Smelter (set recipe yourself)` (464), once per ingot.
5. `129 - Organic Crystal Mid Game x 24` (543).
6. `042 - Make Battery and Charge Starter & Gas Extractor Upgrade` (392), then about 40 gas extractors.
7. `103 - Graphene Starter - v2` (427) and `114 - 216MW Hydrogen Power` (353).

### 6. One set per science colour

These come in two versions. **Initial** uses Mk.II assemblers, so build it first. **Final** uses Mk.III.

| Colour | First | Upgrade |
|---|---|---|
| Yellow | `132 - Structure Matrix (YELLOW) (Initial) 5 per sec` | `131 - Structure Matrix (YELLOW) (Final) 5 per sec` |
| Purple | `163 - Information Matrix (PURPLE) (Initial) 5 per sec` | `162 - Information Matrix (PURPLE) (Final) 5 per sec` |
| Green | `183 - Gravity Matrix (GREEN) (Initial) 4 per sec` | `182 - Gravity Matrix (GREEN) (Final) 5 per sec` |

Start proliferator with `173 - Self Proliferator` (68) and `169 - Proliferator MK2` (900) alongside purple.

### 7. Dyson sphere, antimatter and white science

1. Swarm: `190 - Solar Sails 32 per sec`, launched by `187 - Extra Solar Launcher (North Pole)`.
2. Shell: `201 - Small Carrier Rocket 1.875 per sec` into `200 - Rocket Launcher 16`.
3. Photons: `199 - Ray Receiver 4 Rings`, then `208 - Antimatter`.
4. White: `218 - White Science 37.5`.

### Still to sort out

- Steps 6 and 7 are chosen from what each blueprint contains. They have not been checked against a real playthrough.
- `037 - Circuit Board 360 per sec (needs Dark Fog assembler)` cannot be built in this run.
- `219 - 1. Polar HUB (Dark Fog)`, `224 - 5. Polar HUB (Complete)` and `227 - Polar HUB (Dark Fog materials)` include
  combat buildings. `226 - New Polar HUB - Logistics Bots` does not.

---

## SECTION 1 — The Blueprint Boundary (exact unlock point)

**The feature:** Blueprint copy/paste + drone/mecha mass-placement is gated behind the technology **Mass Construction (Lv1)**. Until it is researched you place everything by hand; once researched, every structure you have a blueprint for can be dragged-placed and built by construction drones.

**Cost / prerequisite (fresh perfect-ratio run):**
- **Prerequisite tech:** the **Electromagnetic Matrix** technology (you must first have blue science automated). Mass Construction sits early on the blue-cube branch.
- **Research cost Lv1:** a small blue-cube cost — on the order of a few hundred Electromagnetic (blue) Matrix plus the early-game hash requirement. It is one of the *first* things you can afford once blue science is flowing.
- **Tier ladder (each tier raises the per-blueprint structure cap):**
  - **Lv1** → ~**150** structures per blueprint (the unlock that matters).
  - **Lv2** → **300** structures; costs **36k hashes + 300× Electromagnetic Matrix**, prereq Lv1.
  - **Lv3–Lv5** → progressively higher caps (5 tiers total), pulling in later-color cubes as you climb.

**Metadata caveat (do not confuse the two unlock paths):**
"Metadata" (green-tinted meta-progression points earned by producing matrices in *any* prior game) can **pre-unlock Mass Construction for free** in a new save — only **6 Electromagnetic Matrix Metadata** are needed for the first tier.
- **If you have played before:** you can likely unlock Mass Construction Lv1 from Metadata almost immediately, shrinking the manual phase to basically "first blue-science line only."
- **For a clean run with no Metadata:** treat the boundary as **"the moment blue science is automated and you can afford ~150-cap Mass Construction Lv1"** — roughly **30–90 minutes in**, right after the first blue-matrix line. This is your **manual-until-here line.** Everything before it is hand-placed; everything after is blueprint-placed in the numbered order below.

---

## SECTION 2 — Phase-by-phase ordered progression

> Convention: "[N×M]" = N rows of M machines. Belt tiers: Mk.I (6/s), Mk.II (12/s), Mk.III (30/s). Smelter: Arc early, **Plane Smelter** (3× faster) mid/late, **Negentropy** end. Assembler: Mk.I/II/III, later **Re-composing Assembler Mk.IV** (Dark-Fog loot tech).

### PHASE 0 — Manual bootstrap (before blueprints unlock)
**Goal:** get blue science running and unlock Mass Construction Lv1.
- **Research order:** Basic Assembler → Automatic Metallurgy → Electromagnetism → **Electromagnetic Matrix** → **Mass Construction Lv1**.
- **Build:** wind turbines and miners, then a hand-placed copy of the belt and blue science starters from the route.
- If Metadata already unlocked Mass Construction, stamp them instead.

### PHASE 1 — Starter base
**Goal:** the starter hub, then 150 wind turbines. Follow part 1 of the route.
- **Research order:** Mass Construction Lv2 → Logistics System → Steel smelting → **Energy Matrix (red)** prerequisites.

### PHASE 2 — Oil & Red (Energy) science
**Goal:** First chemical chain; red matrix online.
- **Research order:** Plasma Refining → **Energy Matrix (red)** → X-Ray Cracking → Plastics → Energetic Graphite line.
- **Canonical bus order:** Plasma Refining (crude → refined oil + H) → X-Ray Cracking (refined oil + H → energetic graphite + more H) → Plastics → red matrix. **Drop X-Ray cracking once you have non-oil hydrogen, to preserve crude for plastics.**
- **Throughput target:** Red ~60–120/min.

### PHASE 3 — Go interplanetary: Titanium + Yellow (Structure) science
**Goal:** Leave home planet; Structure matrix; unlock interstellar.
- **Research order:** Drive Engine / Interplanetary Logistics → PLS → **ILS** + Logistics Drones/Vessels → **Structure Matrix (yellow)** (needs titanium crystal + diamond). Push yellow specifically to reach ILS fast.
- **When to go titanium:** as soon as yellow demands titanium crystal — set an ILS route to a titanium-rich planet rather than relying on local veins.
- **When to go interstellar (ILS):** *now* — this phase is the interstellar transition.
- **Throughput target:** Yellow ~60–120/min.
- **Dark Fog:** OFF — land on any planet and start building immediately; no perimeter or vision management required.

### PHASE 4 — Proliferator rollout + Purple (Information) science + first Dyson Swarm
**Goal:** Spray everything; purple matrix; start harvesting starlight.
- **Research order:** Proliferator Mk.I→II→III + Spray Coater → **Information Matrix (purple)** → Solar Sail + EM-Rail Ejector + Ray Receiver (start the **Dyson Swarm**).
- **Proliferator timing:** roll out self-sprayed Mk.III as soon as purple/processor volume is up. Spray *raw inputs* and run **Extra Products (+25%)** so the bonus compounds across stages.
- **Dyson — swarm first, shell later:** begin with a swarm (EM-Rail Ejectors firing Solar Sails) for Ray-Receiver power *now*; build the permanent shell later.
- **Throughput target:** Purple ~60–120/min; swarm ramp ejectors to ~24 sails/s then beyond.

### PHASE 5 — Green (Gravity) science + Dyson Shell + interstellar mall (ILS-mall)
**Goal:** Gravity matrix; permanent shell; galaxy mobility (space warpers).
- **Research order:** **Gravity Matrix (green)** (graviton lens + quantum chip) → Universe Exploration tiers → Space Warper mass production → Dyson Shell frame/node techs.
- **Why green here:** unlocks Universe Exploration Lv4 and cheap Space Warpers — required to spread across the 32-star cluster.
- **Green ratio (canonical):** 60 Gravity/min = 30 Graviton Lens + 30 Quantum Chip /min ← 120 Diamond + 30 Strange Matter + 60 Processor + 60 Plane Filter /min.
- **Shell start:** once swarm power is solid and you have rocket/frame tech, lay Dyson Shell frames; completed frames pull swarm sails into permanent panels.
- **Mall timing:** convert the mall to an **ILS-fed make-everything HUB** now.

### PHASE 6 — Antimatter + White (Universe) science (endgame sustain)
**Goal:** Sustained white matrix; finish tech tree; mass-produce everything.
- **Research order:** Dirac Inversion Mechanism → **Universe Matrix (white)** → all remaining + repeatable techs.
- **Antimatter chain:** Ray Receivers in **photon mode (5× output)** → Critical Photons → Particle Collider: every 2 Critical Photons → 2 Antimatter + 2 Hydrogen.
- **White recipe:** Universe Matrix = 1× each of the other 5 matrices + 1 Antimatter (lab; all five colors must already be flowing).
- **Top buildable tier (Dark Fog off):** Plane Smelters + Assembler Mk.III + standard Matrix Labs. You do **not** get Negentropy Smelters / Re-composing Assemblers / Self-evolution Labs (loot-only). Scale by adding more machines/ILS rather than upgrading to loot tiers.

---

## SECTION 3 — Blueprint portfolio (categories + where each belongs)

| # | Blueprint category | Phase | Notes |
|---|---|---|---|
| 1 | Starter science (blue block) | 1 | First thing stamped post-unlock |
| 2 | Smelter — early (Arc [2×12]) | 1 | Iron/copper/steel |
| 3 | Make-everything HUB / mall | 1 | Buildings, belts, sorters |
| 4 | Red-science block + oil refining | 2 | Plasma-refine → cracking → plastics |
| 5 | Power — thermal/hydrogen, then exchanger | 2→6 | Exchanger/accumulator once swarm power is surplus |
| 6 | Smelter — mid (more Arc modules) | 2–3 | Scale steel/titanium |
| 7 | Yellow-science block | 3 | Titanium crystal + diamond |
| 8 | PLS intermediate products (early-mid) | 3 | Intra-planet logistics modules |
| 9 | Processor blueprint | 4 | Silicon/copper heavy; feeds purple+green |
| 10 | Purple-science block | 4 | |
| 11 | Proliferator self-spray loop | 4 | Mk.III spraying itself |
| 12 | Fractionator (deuterium/H) | 4 | |
| 13 | Solar sails + EM-Rail ejector field | 4 | Dyson **swarm** |
| 14 | Ray-receiver field (power + photon) | 4 / 6 | Power mode early, photon mode Phase 6 |
| 15 | Green-science block | 5 | Graviton lens + quantum chip |
| 16 | ILS intermediate products (late) | 5 | Replaces PLS modules cluster-wide |
| 17 | Smelter — late/end (Plane Smelter [3×18]) | 5 | 3× speed |
| 18 | Rockets blueprint | 5 | Small carrier rockets for shell |
| 19 | Dyson sphere builder (frame/node) | 5 | Shell construction |
| 20 | Polar HUB (16× ILS ring) | 5–6 | Pole-of-planet mega distribution |
| 21 | Antimatter (collider + critical photon) | 6 | |
| 22 | White-science lab block | 6 | |
| 23 | Per-color self-research lab towers | 6 | Tall stacked labs |
| — | ~~Dark Fog loot sorter / combat~~ | N/A | **Not used — Dark Fog is off.** Filed under `_Dark Fog Only`. |

---

## SECTION 4 — Key global ratios & numbers to pin

**Proliferator (the most important multiplier in the game):**
- Points per item: Mk.I = 1, Mk.II = 2, Mk.III = 4.
- Mk.III bonuses: **+25% Extra Products** *or* +100% Production Speedup (toggle, not additive).
- Sprays per canister: Mk.III = 60, rising to **75 when self-sprayed (+25%)** — always build a self-spray loop.
- Rule: spray *raw inputs* and run Extra Products for compounding yield; use Speedup only where footprint matters.

**Dyson / power:**
- Swarm sail: ~36 kW each, lifespan 5400 s base → up to 9000 s with upgrades (temporary).
- Shell sail: ~15 kW each but **permanent** once absorbed into a completed frame panel.
- Critical Photon: costs 1.2 GJ; Ray Receiver in photon mode = 5× output multiplier.

**Antimatter / white:**
- 2 Critical Photons → 2 Antimatter + 2 Hydrogen (Particle Collider).
- Universe Matrix (white) = 1× each of the other 5 matrices + 1 Antimatter per craft.
- Universe Matrix tech: Tier 15, 720k hashes, 2000× each of the 5 lower matrices, prereq Dirac Inversion Mechanism.

**Mass Construction caps:** Lv1 = 150, Lv2 = 300, Lv3 = 900 structures per blueprint, then higher.

**Reference megabase scale (Nilaus-style perfect-ratio):** Ti-Alloy 2× ILS @ [3×18] Plane Smelters; Dyson components 2× ILS @ [4×16] assemblers; frame mats 72/s → 4× ILS @ [4×18]; rockets 12/s → [4×12]; antimatter [2×8] particle colliders per ILS; distribution via 16× ILS polar hubs.

---

## SECTION 5 — Pitfalls & ordering mistakes to avoid

1. **Don't unlock Mass Construction too late.** It is cheap and is the boundary that lets every later phase be blueprint-stamped. Rush it right after blue science.
2. **Don't skip the matrix color order.** You cannot research later-color recipes without earlier-color techs. Clear each color before moving on (blue→red→yellow→purple→green→white).
3. **Push yellow toward ILS specifically** so titanium and remote resources arrive automatically. Don't stall mining titanium locally.
4. **Roll proliferator out early and spray inputs, not just outputs.** Build the self-spray loop (60→75 uses).
5. **Don't abandon the swarm for the shell prematurely.** Swarm = power now; shell = permanent power later.
6. **Drop X-Ray cracking once you have non-oil hydrogen** (otherwise you burn crude that plastics need).
7. **Dark Fog is OFF — don't plan around loot.** No turrets/defense. Critically, **do not design end-game lines around Negentropy Smelters, Re-composing Assemblers, or Self-evolution Labs** — you can't craft them. Use Plane Smelter / Assembler Mk.III / Matrix Lab and scale horizontally.
8. **Build the mall before scaling science, and upgrade it to ILS-fed before going cluster-wide.**
9. **Don't forget Mass Construction Lv2+ (300+ cap)** before stamping big blueprints.
10. **Sequence white last and make it sustained, not bursty** — build the five-color feeder ILS network and antimatter line before expecting steady white output.

---

### Verify in-game against your exact version before locking blueprints
1. The precise hash cost of Mass Construction Lv1 in 0.10.x (small, blue-only).
2. Whether your Metadata bank already pre-unlocks it (which would collapse the manual phase to just the first blue line).

*Sources: DSP Fandom wiki (Mass Construction, Universe/Gravity Matrix, Antimatter, Critical Photon, Solar Sail, Signal Tower), Steam community guides (proliferator ratios, swarm vs shell, Dark Fog), dyson-calculator, beforeiplay, Nilaus megabase systems notes.*
