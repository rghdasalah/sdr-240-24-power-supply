# 06 — Mechanical design: enclosure v1 (history) and v2 (final concept)

- **Drawing:** `09_Reference_Files/Hardware_copy/FreeCAD/v2/SDR240_Enclosure_v2_Drawing.pdf`
  - Sheet 1, SDR240-MEC-001: general arrangement.
  - Sheet 2, SDR240-MEC-002: internal arrangement + fit-check report.
- **Page renders:** `images/enclosure_sheet_1.png`, `_2.png`.
- **Generator:** `Hardware/FreeCAD/v2/gen_enclosure_v2.py`, run headless with portable FreeCAD 26.3 `freecadcmd`.
  Everything is parametric from the board size; nothing is hand-modelled.
- **Status:** our own **academic concept**, "NOT RELEASED", not a copy of the commercial housing.

## 1. Why there are two enclosures

| | v1 (2026-12-08/09, HISTORICAL) | v2 (2026-12-09, FINAL concept) |
|---|---|---|
| Idea | A box the size of the datasheet product, plus a check of whether our board fits | Our own housing designed **around our board** |
| Size | 63 × 125.2 × 113.5 mm, 1.5 mm wall, vents, TS-35 channel; plus a "layout envelope" 63 × 121 × 314 mm | **314.2 × 121.1 × 69.6 mm** + 7.5 mm DIN clips, 2.5 mm walls |
| Result | `enclosure_fit.txt`: board 307.1 × 114.0 mm vs inner 110.5 × 122.2 mm, **DOES NOT FIT** | all parts inside, **0 interferences**, 15 mm to the cover |
| Files | `Hardware/FreeCAD/SDR240_enclosure.FCStd`, `enclosure_datasheet_63x125x113.step`, `enclosure_layout_envelope.step`, `gen_enclosure.py` | `Hardware/FreeCAD/v2/*` |

**Message for the presentation:**
- The product's 63 mm-wide DIN housing needs a dense, multi-board construction that we did not design.
- Our single-board academic layout gives a **flat DIN-rail module** with the long side along the rail.
- v1 shows the honest "does not fit"; v2 is the housing that actually fits our board.

## 2. v2 design, item by item [C]

| Item | Design | Source |
|---|---|---|
| Outer size | 314.2 (L, along rail) × 121.1 (H) × 69.6 (D, depth from rail) mm, + 7.5 mm DIN clips | report, MEC-001 note 1 |
| Tolerance | ISO 2768-m general tolerance | MEC-001 |
| Material | PC/ABS, UL 94 V-0, 2.5 mm walls | MEC-001 note 2 |
| Construction | **Base** (back plate + 4 walls + 2 DIN clips) and snap-on **cover** (front plate + locating lip, 6 snap hooks); **no screws** | MEC-001, script docstring |
| Mounting | Two TS-35 DIN-rail clips; the unit is mounted with the long side horizontal | MEC-001 note 3 |
| PCB retention | Board held by its **edges**: ledges under both long edges (2.5 mm overlap) + 8 snap tabs (4 + 4) above the edge. **The board has no mounting holes.** Every component is ≥ 4 mm from the board edge | MEC-001 note 4, script |
| Under-board space | 8 mm, so THT leads must be trimmed to ≤ 2.5 mm | report |
| Terminal access | Cover windows over J1 (AC in), J2 (24 V out), J3 (DC OK) with 6 mm wire margin; a 7 mm hole over RV1 (output adjust) | report, script |
| Ventilation | Natural convection: 2 × 40 mm slots, **3600 mm² bottom (inlet) and 3600 mm² top (outlet)**, plus front slots over the power stages | report, MEC-001 note 5 |
| Placeholders | Volumes for parts without 3D models: custom magnetics, heatsink HS1, 15 mm "SMD clip heatsinks" | script, MEC-002 |

**How the outer size follows from the board** (constants in `gen_enclosure_v2.py`):

| Dimension | Formula | Result |
|---|---|---|
| L | board 307.2 + 2 × 1.0 edge gap + 2 × 2.5 wall | **314.2 mm** |
| H | board 114.1 + 2 × 1.0 + 2 × 2.5 | **121.1 mm** |
| D | wall 2.5 + under-board 8 + PCB 1.6 + component allowance 50 + top allowance 5 + wall 2.5 | **69.6 mm** |

The cover inner face is at 69.6 − 2.5 = 67.1 mm. The tallest modelled part top is at 52.1 mm, so the clearance is
**15.0 mm**. All three values are printed in the fit report.

## 3. Fit check — what it proves and what it does not

From `enclosure_v2_report.txt` (identical lines in `gen_v2.out` and on MEC-002):
- The board and all modelled parts are inside the cavity: **YES**.
- Interference check (solids vs ledges, tabs, cover): **0 overlaps**.
  The board touching its ledges is a contact by design and is not counted.
- **4 KiCad 3D models have untrimmed leads deeper than 2.5 mm** under the board: 8.2, 14.4, 4.4 and 8.2 mm.
  This gave the assembly note "trim THT leads to ≤ 2.5 mm (Q1, D1, BR1, RV1)".
- Terminal windows (housing X/Z): J1 4–30 / 4–25; J2 215–248 / 55–78; J3 270–293 / 40–63; RV1 230–240 / 77–82 mm.

**What it does NOT prove** [D]:
- thermal performance;
- IP rating;
- creepage from live parts to the housing;
- snap-fit strength;
- mould-ability (draft angles);
- DIN clip function.

The magnetics and heatsink are only placeholder volumes.

## 4. Loss figure used for the vents — check before quoting

| Source | Loss value |
|---|---|
| Enclosure drawing note 5, report v2 §9, deck slide 68, script docstring ("integrated sim P_in − P_out") | **~16 W** |
| D5 log `Results/Logs/S4D_D5_p1_230_full_20261209-1613.log` | pin = 257.012 W, po = 239.344 W, so P_in − P_out = **17.7 W** (arithmetic on the logged values) |
| Doc 16 §7 item 4 (written before Phase D, LLC stage η ≈ 96 %) | ≈ 10 W total |

- The "~16 W" in the enclosure documents does not match the arithmetic on the D5 log (17.7 W).
- The D5 efficiency also excludes bias and core losses (deck slide 62 / report v2 §6), so a real unit would
  dissipate more.
- **Safe wording:** "about 18 W at full load by the integrated simulation, more with core and bias losses; the
  ventilation is sized by area only and is not thermally verified."

## 5. Opening the files (viewing only)

- FreeCAD GUI, portable install: `Tools_ext/freecad/FreeCAD_26.3-Windows-x86_64/bin/freecad.exe`
  → open `SDR240_enclosure_v2.FCStd`.
  - Use the copy in this package, or the original. **Do not save over the original.**
  - Opening an FCStd in the GUI and then closing it without saving changes nothing.
- The STEP files (`*_base.step`, `*_cover.step`, `SDR240_assembly_v2.step` 12.7 MB) open in FreeCAD
  (File → Import) or any STEP viewer.
- KiCad can show the board alone in 3D: PCB Editor → View → 3D Viewer.

## 6. Likely questions

| Question | Answer |
|---|---|
| Why is your housing so much bigger than the product? | The product packs 240 W into 63 mm width with a dense multi-board construction; our academic layout is one board with all parts on top. We showed the mismatch (v1, DOES NOT FIT) and designed our own housing around our board (v2). Compacting the layout is future work. |
| How is the board fixed? | By its edges: ledges under both long edges plus 8 snap tabs. The board has no mounting holes. Base and cover snap together, no screws. |
| Is the cooling adequate? | Not verified. Vent area is 3600 mm² in and out, by natural convection, for about 16–18 W. A thermal analysis or measurement is future work, and so are the heatsinks. |
| Material? | PC/ABS, UL 94 V-0, 2.5 mm walls (design choice; not tested). |
