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

### PHASE 0 — Manual bootstrap (MANUAL, no blueprints yet)
**Goal:** Land, secure power, get blue science automated, unlock Mass Construction.
- **Research order:** Electromagnetic Matrix prereqs → Basic Assembler → Automatic Metallurgy → Electromagnetism → **Electromagnetic Matrix** → **Mass Construction Lv1**.
- **Build (hand-placed):** wind turbines → first coal/thermal power; iron + copper smelting; Magnetic Coil + Circuit Board → Electromagnetic Matrix in matrix labs. A starter blue line of ~iron [1×6] / copper [1×3] / coil + circuit feeders / 6–10 labs is enough to bootstrap.
- **Dark Fog:** OFF — no defense needed. Focus 100% on getting blue science automated as fast as possible.
- **Transition trigger:** Mass Construction Lv1 researched → **blueprints from here on.**

### PHASE 1 — Blue science scale-up + early mall (BLUEPRINTS BEGIN)
**Goal:** Stamp a proper blue-matrix factory and a make-everything mall.
- **Research order:** Mass Construction Lv2 (300 cap) → Logistics System (belts/sorters Mk.II, splitters) → Storage/Logistics Distributor (drones for mecha resupply) → Steel smelting → start of **Energy Matrix (red)** prereqs.
- **Build:** starter blue-science block; early-game smelter blueprint (Arc [2×12]); mall / make-everything HUB producing belts, sorters, assemblers, smelters, labs, power poles, turrets+ammo.
- **Throughput target:** Blue ~60–120/min sustained.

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
| 3 | Make-everything HUB / mall | 1 | Buildings, belts, sorters, turrets+ammo |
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

**Mass Construction caps:** Lv1 ≈ 150, Lv2 = 300 structures/blueprint (then Lv3–5 higher).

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
