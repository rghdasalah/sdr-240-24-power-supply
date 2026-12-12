# 07 — Opening the hardware files and a short live demo

These are viewing steps only: no generator is run and nothing is saved.

**Tools on this PC:**
- KiCad 10.0.8 in `C:\Program Files\KiCad\10.0\bin\`: `kicad.exe`, `eeschema.exe`, `pcbnew.exe`, `gerbview.exe`.
- FreeCAD 26.3, portable: `Tools_ext\freecad\FreeCAD_26.3-Windows-x86_64\bin\freecad.exe`.

## 1. Which copy to open

- **Original:** `Hardware/KiCad/SDR240/SDR240.kicad_pro`.
- **Package copy:** `09_Reference_Files/Hardware_copy/KiCad/SDR240/SDR240.kicad_pro`.
  - The project libraries are referenced with `${KIPRJMOD}`, so the copy opens self-contained.
  - Standard KiCad footprints and 3D models come from the KiCad 10 install (`${KICAD10_FOOTPRINT_DIR}`,
    `${KICAD10_3DMODEL_DIR}`).
- **For a live demo, prefer the package copy.** An accidental save then cannot touch the deliverable.
- Close without saving. KiCad may still write its local view-state file (`.kicad_prl`) or a backup on its own;
  that is harmless in a copy.

## 2. Five-minute demo sequence

| # | Action | What to say |
|---|---|---|
| 1 | Open `SDR240.kicad_pro` → Schematic Editor; show the root sheet, then double-click sheet 3 (LLC primary) | "Generated from one parts table; 6 functional sheets; label-connected; ERC 0; netlist = parts table pin for pin." |
| 2 | In the schematic: Inspect → Electrical Rules Checker → Run (viewing only, saves nothing) | Expect 0 errors / 0 warnings, as `erc.rpt` records. **Not tried while building this package**; if it shows something unexpected, show `erc.rpt` instead. |
| 3 | Open the PCB Editor; View → 3D Viewer | Primary left, barrier with T1/T2/optos/Y-cap, secondary right; all parts on top; magnetics without 3D bodies. |
| 4 | In the PCB Editor, hide one copper layer or highlight net `OUT1` (Highlight Net tool or click a pad) | Shows the 10 A path and its thin necked segments: "this is why the board is not released." |
| 5 | Inspect → Design Rules Checker (do not change anything; close without saving) | The recorded run gives 165 violations: 138 track width, 23 silk, 4 clearance, 0 unconnected (`drc.rpt`). **A live re-run was not done for this package**, so prefer opening `Outputs/pcb/drc.rpt`. |
| 6 | Open `Outputs/drawings/SDR240_PCB_Fab_Assembly_Drawings.pdf` | Fab notes, drill table, assembly sequence, NOT RELEASED banner. |
| 7 | Open `FreeCAD/v2/SDR240_Enclosure_v2_Drawing.pdf` (or the FCStd in FreeCAD) | Flat DIN housing around our board, edge retention, 0 interferences. |

**If there is no time for live tools:** show the PNG renders in this package instead.
- `03_PCB_Design/images/render_*.png`;
- `05_Assembly_and_Drawings/images/fab_assembly_sheet_*.png`;
- `06_Mechanical_Enclosure/images/enclosure_sheet_*.png`;
- `02_Schematic_and_BOM/images/schematic_page_*.png`.

## 3. Viewing the Gerbers

GerbView:
1. File → Open Gerber Job File → `Outputs/gerbers/SDR240-job.gbrjob`.
2. File → Open Excellon Drill File → `SDR240.drl`.

## 4. Things NOT to do (frozen project)

- Do not run `gen_*.py`, `make_outputs.sh`, `make_drawings.sh`/`.py`, `import_ses.py`, Freerouting or
  `gen_enclosure_v2.py`. They overwrite the deliverables.
- Do not "Update PCB from Schematic", re-route, or re-fill zones in the original project.
- Do not save the original KiCad or FreeCAD files.
