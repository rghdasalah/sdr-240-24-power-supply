# 01 — Hardware file map: what each file is, who made it, and its status

All paths are relative to the project root `SDR-240-24-Project/`. A copy of every file listed here is in
`09_Reference_Files/Hardware_copy/` with the same structure below `Hardware/`. Two kinds of file were left out of
the copy: FreeCAD auto-backups (`*.FCBak`) and `__pycache__`.

**Status words used below**
- **FINAL**: the current deliverable.
- **HISTORICAL**: kept unchanged as a record; superseded.
- **INTERMEDIATE**: a tool file between two steps.
- **NOT RELEASED**: academic; do not use for fabrication.

## 1. How the files are generated (one source of truth)

Nothing in the hardware set is hand-drawn. One Python parts table drives everything:

```
Simulation netlists (B_T18b_brownout.net, C4_p0_full.net + C4_secprot.sub)
        │  transcribed by hand into
        ▼
Hardware/parts.py  ── 167 parts: ref, value, MPN, footprint, sheet, pin→net map; SIM_ONLY list
        │
        ├─ gen_bom.py ───────────► BOM/SDR240_BOM.csv, .md
        ├─ gen_sch.py ───────────► KiCad/SDR240/*.kicad_sch (root + 6 sheets)
        ├─ gen_libtables.py ─────► SDR240.kicad_sym, sym-lib-table, fp-lib-table
        ├─ gen_fp.py ────────────► SDR240.pretty/ (6 custom magnetics footprints)
        │      kicad-cli ERC + netlist export ─► erc.rpt, SDR240.net ─► check_netlist.py (pin-by-pin compare)
        ├─ gen_pcb.py (KiCad python) ─► SDR240.kicad_pcb (placement, nets, net classes, keep-out) + SDR240.dsn
        │      Freerouting 2.6 (Java 25) ─► SDR240.ses (+ freerouting.log)
        │      import_ses.py ─► routed SDR240.kicad_pcb
        │      make_outputs.sh (kicad-cli) ─► drc.rpt, gerbers/, drill, pos.csv, STEP, layers PDF, renders, gerbers zip
        │      make_drawings.sh + make_drawings.py ─► drawings/src/*.svg, drill report ─► Fab/Assembly PDF + Enclosure PDF
        └─ FreeCAD/v2/dump_fp.py (KiCad python) ─► fp_positions.json
               gen_enclosure_v2.py (freecadcmd) ─► FCStd, base/cover/assembly STEP, report, views/*.json
```

Doc 16 §6 gives the regeneration order. **Do not re-run any generator.** The project is frozen, and the
generators overwrite their outputs.

## 2. File table

| Path (under `Hardware/`) | What it is | Made by | Status |
|---|---|---|---|
| `parts.py` | Parts table, the single source (167 parts, pin→net, notes, `SIM_ONLY`) | written by hand | FINAL |
| `gen_bom.py`, `gen_sch.py`, `gen_libtables.py`, `gen_fp.py`, `check_netlist.py` | Generators and checker | written | FINAL (reference only) |
| `gen_pcb.py` | Placement, isolation flood fill, barrier keep-out, net classes, DSN export | written | FINAL (reference only) |
| `import_ses.py`, `make_outputs.sh` | Import the router result; export all PCB outputs | written | FINAL (reference only) |
| `make_drawings.sh`, `make_drawings.py` | Drawing sources (kicad-cli) and the HTML→PDF drawings (node + Edge) | written | FINAL (reference only) |
| `BOM/SDR240_BOM.csv`, `.md` | BOM: 129 lines, 167 parts, Evidence column | gen_bom.py | FINAL |
| `KiCad/SDR240/SDR240.kicad_pro` | KiCad 10 project (net classes stored here) | gen_pcb.py writes the classes | FINAL |
| `KiCad/SDR240/SDR240.kicad_sch` + `1_Input` … `6_Aux_Supply.kicad_sch` | Root sheet (block diagram) + 6 stage sheets | gen_sch.py | FINAL |
| `KiCad/SDR240/SDR240.kicad_sym`, `sym-lib-table`, `fp-lib-table` | Project symbol library and library tables (`${KIPRJMOD}`, so the project opens self-contained) | gen_libtables.py | FINAL |
| `KiCad/SDR240/SDR240.pretty/*.kicad_mod` (6) | Custom magnetics footprints: L_CMC_20x22, L_Drum_10mm, L_PQ26, L_Toroid_33mm, T_EE16_AUX, T_PQ35_LLC | gen_fp.py | FINAL, **pin positions are placeholders** [D] |
| `KiCad/SDR240/SDR240.kicad_pcb` | Routed 2-layer board, 307 × 114 mm | gen_pcb.py + Freerouting + import_ses.py | FINAL, NOT RELEASED |
| `KiCad/SDR240/SDR240.net` | Netlist exported from the schematic by kicad-cli | kicad-cli | INTERMEDIATE (used by check_netlist.py) |
| `KiCad/SDR240/SDR240.dsn` / `SDR240.ses` | Specctra design file to the router / routed session back | gen_pcb.py / Freerouting | INTERMEDIATE |
| `KiCad/SDR240/SDR240_neckdown.ses.bak` | Earlier router session (neck-down run) | Freerouting | HISTORICAL |
| `KiCad/SDR240/freerouting.log` | Router log (passes, neck-down fallback, optimiser) | Freerouting | evidence |
| `KiCad/SDR240/erc.rpt` | ERC: 0 errors, 0 warnings | kicad-cli | evidence |
| `KiCad/SDR240/drc_unrouted.rpt` | DRC before routing (unrouted board) | kicad-cli | HISTORICAL |
| `KiCad/SDR240/pcb_summary.json` | Board size, barrier x = 196.1 mm, list of the 51 secondary nets | gen_pcb.py | evidence |
| `KiCad/SDR240/SDR240.step` | Board 3D (same file as `Outputs/pcb/SDR240.step`) | make_outputs.sh copies it here | FINAL |
| `KiCad/SDR240/SDR240.kicad_prl` | KiCad local view settings | KiCad | not important |
| `Outputs/SDR240_schematic.pdf` | Schematic PDF (root + 6 sheets) | kicad-cli | FINAL |
| `Outputs/schematic_svg/*.svg`, `index.html` | Same sheets as SVG, with an HTML page that shows them all | kicad-cli | FINAL |
| `Outputs/gerbers/*` | Gerber X2 layers, `SDR240.drl` (Excellon), `SDR240-job.gbrjob`, `SDR240-pos.csv` | make_outputs.sh | FINAL, NOT RELEASED |
| `Outputs/SDR240_gerbers.zip` | Zip of `Outputs/gerbers/*` (the fab-house upload set) | make_outputs.sh | FINAL, NOT RELEASED |
| `Outputs/pcb/drc.rpt` | DRC of the routed board: 165 violations, 0 unconnected | kicad-cli | evidence |
| `Outputs/pcb/necked_tracks.txt` | The 10 nets with 0.15 mm router segments, and their lengths | import_ses.py | evidence |
| `Outputs/pcb/SDR240_layers.pdf` | F.Cu, B.Cu, F.SilkS, Edge.Cuts, User.Comments on one page | kicad-cli | FINAL |
| `Outputs/pcb/render_top/bottom/iso.png` | 3D renders of the routed board | kicad-cli | FINAL |
| `Outputs/pcb/place_top.png` | Placement image from before routing (2026-12-08 22:11; no script in `Hardware/` names it) | earlier step | HISTORICAL |
| `Outputs/drawings/SDR240_PCB_Fab_Assembly_Drawings.pdf` | 4 A3 sheets: FAB-001, FAB-002 (drill), ASM-001, ASM-002 | make_drawings.py | FINAL, banner NOT RELEASED |
| `Outputs/drawings/_drawings_pcb.html` | HTML source of that PDF | make_drawings.py | INTERMEDIATE |
| `Outputs/drawings/src/*` | kicad-cli SVGs (fab layer, silk, outline, drill map), `SDR240.drl`, `drill_report.txt` | make_drawings.sh | INTERMEDIATE / evidence |
| `FreeCAD/v2/SDR240_enclosure_v2.FCStd` | Editable enclosure v2 model | gen_enclosure_v2.py | FINAL |
| `FreeCAD/v2/SDR240_enclosure_v2_base.step`, `_cover.step` | Housing parts as STEP | gen_enclosure_v2.py | FINAL (concept) |
| `FreeCAD/v2/SDR240_assembly_v2.step` | Housing + board assembly (12.7 MB) | gen_enclosure_v2.py | FINAL (concept) |
| `FreeCAD/v2/SDR240_Enclosure_v2_Drawing.pdf` | 2 sheets: MEC-001 general arrangement, MEC-002 internal arrangement | make_drawings.py | FINAL, banner NOT RELEASED |
| `FreeCAD/v2/enclosure_v2_report.txt`, `gen_v2.out` | Fit-check report / full console output | gen_enclosure_v2.py | evidence |
| `FreeCAD/v2/fp_positions.json`, `dump_fp.py` | Footprint bounding boxes read from the PCB | dump_fp.py | INTERMEDIATE |
| `FreeCAD/v2/views/*.json` | Projected outlines for the drawing views; `dims.json` holds the key dimensions | gen_enclosure_v2.py | INTERMEDIATE |
| `FreeCAD/v2/_drawing_enclosure.html` | HTML source of the enclosure PDF | make_drawings.py | INTERMEDIATE |
| `FreeCAD/SDR240_enclosure.FCStd`, `enclosure_datasheet_63x125x113.step`, `enclosure_layout_envelope.step`, `enclosure_fit.txt`, `gen_enclosure.py` | Enclosure v1: a box the size of the datasheet product, an envelope around the board, and a fit check (DOES NOT FIT) | gen_enclosure.py | HISTORICAL (superseded by v2) |

**Small inconsistencies in file comments.** Seen in the files; they do not affect the deliverables.
- The docstring of `gen_enclosure_v2.py` mentions `views/*.svg` and a `make_drawing_v2.py`. The folder actually
  holds `views/*.json`, and the enclosure PDF is made by `Hardware/make_drawings.py`.
- Doc 16 §1 says the BOM has "130 lines". The BOM file itself, report v2 and the deck all say **129 lines**.
  Use 129.

## 3. Where the hardware is described

- `Documentation/16_Hardware_KiCad_FreeCAD.md`: the hardware design document. Copy in `09_Reference_Files/docs/`.
- `Documentation/17_…` §1–§6: Phase 2 summary, hardware limitations and the hardware test plan.
- Final report v2 §8 (hardware and manufacturing files), §9 (enclosure) and §10 (limitations). PDF copy in
  `09_Reference_Files/docs/`.
- Deck v2, slides 63–68: hardware section divider, schematic and BOM, PCB, manufacturing data set, drawings,
  enclosure.
