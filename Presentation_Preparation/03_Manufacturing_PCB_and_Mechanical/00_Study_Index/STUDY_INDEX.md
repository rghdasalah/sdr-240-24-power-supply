# Phase 3 study package — Manufacturing files, PCB design, assembly files, mechanical design

**Project:** SDR-240-24-type supply, 240 W, 24 V / 10 A, active PFC. It is an academic LTspice project. The
Mean Well datasheet is the target specification only, and the circuit is our own design.

**Status:** development is frozen. This package contains only new study notes and copies of existing files:
- no file in the project was modified;
- no generator, router or simulation was run;
- no screenshots were made. The images are copies of existing renders.

## Study order (about 2–3 hours)

| # | Folder | Read | Time |
|---|---|---|---|
| 1 | `01_Hardware_File_Map/FILE_MAP.md` | The generation chain (one parts table → everything) and the status of every hardware file | 20 min |
| 2 | `02_Schematic_and_BOM/SCHEMATIC_AND_BOM.md` + `images/` | 6 sheets, ERC / netlist checks, the SS bug, BOM counts and evidence column | 25 min |
| 3 | `03_PCB_Design/PCB_DESIGN.md` + `images/` | Placement, isolation barrier, net classes, routing, necked tracks, DRC | 35 min |
| 4 | `04_Manufacturing_Files/MANUFACTURING_FILES.md` | Gerber / drill / job / pick-and-place, readiness, **data-set inconsistencies** | 20 min |
| 5 | `05_Assembly_and_Drawings/ASSEMBLY_AND_DRAWINGS.md` + `images/` | The 4 drawing sheets, fab notes, assembly sequence, inspection | 20 min |
| 6 | `06_Mechanical_Enclosure/ENCLOSURE.md` + `images/` | v1 "does not fit" → v2 own housing; dimensions from the board; fit check; loss figure | 20 min |
| 7 | `07_Opening_Files_and_Live_Demo/OPENING_AND_DEMO.md` | How to open KiCad / GerbView / FreeCAD safely; 5-minute demo | 10 min |
| 8 | `08_Limitations_and_QA/LIMITATIONS_AND_QA.md` | Must-fix list, 9 inconsistencies, 15-question drill | 30 min |
| — | `09_Reference_Files/` | Copies: the full `Hardware/` folder, docs 13/16/17, report v2, submission index | as needed |

## Ten facts to know cold

1. **One source of truth:** `Hardware/parts.py` (167 parts), transcribed from the final simulated netlists.
   Schematic, BOM, libraries and PCB placement are all *generated* from it.
2. **Schematic:** KiCad 10, root + 6 sheets, label-connected. ERC 0. The netlist equals the parts table pin for
   pin: 167 parts, 426 pins, 111 nets, 0 differences.
3. **BOM:** 129 lines / 167 parts. 113 lines are simulated, 16 lines (17 parts) are hardware additions (aux
   flyback, fuse, terminals, relay, trimmer). Custom magnetics and heatsinks are not orderable.
4. **PCB:** 307 × 114 mm, 2 layers, all parts on top. The isolation barrier at x ≈ 196 mm is a 5 mm keep-out,
   bridged by T1, T2, 3 optos and the Y-cap. 51 secondary nets.
5. **Net classes:**
   - HV 1.0 mm clearance / 1.5 mm track (conformal coating assumed, IPC-2221B B4);
   - 10 A output 2.5 mm track (2 oz);
   - default 0.25 / 0.3 mm.
6. **Routing:** Freerouting 2.6, 0 unconnected, 168 vias. But **138 DRC track-width errors** = 0.15 mm necked
   segments on 10 nets, including OUT1, RTNS and PFC_SW. The other DRC items are 4 Q1 clearance and 23 silk.
   **Not released.**
7. **Data set:** Gerber X2 + Excellon (266 PTH + 1 NPTH) + job file + pick-and-place + 4 A3 drawings
   (FAB-001/002, ASM-001/002), each marked NOT RELEASED.
8. **Assembly:** reflow SMD → THT → magnetics → HS1; trim leads ≤ 2.5 mm; conformal coating after test.
9. **Enclosure v2:** 314.2 × 121.1 × 69.6 mm + DIN clips, PC/ABS V-0. Snap cover, no screws. The board is held
   by its edges. 0 interferences, 15 mm to the cover. The v1 product-size box does **not** fit our board.
10. **Not claimed:** safety, EMC, thermal, creepage (IEC 62368-1), magnetics design, production readiness.

## Where Phase 3 connects to the other phases

- Phase 1 (`01_Results_and_Graphs`): the requirement table. R26 isolation is "[C]/[D], creepage not verified".
- Phase 2 (`02_Practical_LTspice_and_Project_Navigation`): the simulation netlists that `parts.py` was
  transcribed from:
  - `B_T18b_brownout.net`;
  - `C4_p0_full.net` + `C4_secprot.sub`.
- Phase 5 (component selection): the BOM part numbers and doc 13 (copy in `09_Reference_Files/docs/`).

## Package contents

`FILE_MAP_package.csv` lists every copied file: package path, original path, size, note.
