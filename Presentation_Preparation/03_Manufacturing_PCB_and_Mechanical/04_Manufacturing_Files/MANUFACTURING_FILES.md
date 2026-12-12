# 04 — Manufacturing data set (Gerber X2, drill, job file, pick-and-place)

All files are in `09_Reference_Files/Hardware_copy/Outputs/gerbers/`. The zip a board house would receive is
`Outputs/SDR240_gerbers.zip`: 27 files, the same set. They were exported by `make_outputs.sh` (kicad-cli, KiCad
10.0.8) on 2026-12-09 00:28.
**Status: academic, NOT RELEASED for fabrication** (§5).

## 1. Layer files: what each one is

| File | Gerber function (from the job file) | Content in this design |
|---|---|---|
| `SDR240-F_Cu.gtl` | Copper, L1, top | tracks and pads, top layer |
| `SDR240-B_Cu.gbl` | Copper, L2, bottom | tracks and THT pads, bottom layer |
| `SDR240-F_Mask.gts` / `B_Mask.gbs` | Solder mask, top / bottom (negative) | mask openings over pads |
| `SDR240-F_Paste.gtp` | Solder paste, top | stencil openings for the SMD pads |
| `SDR240-B_Paste.gbp` | Solder paste, bottom | empty (no bottom-side SMD) |
| `SDR240-F_Silkscreen.gto` | Legend, top | reference designators |
| `SDR240-B_Silkscreen.gbo` | Legend, bottom | empty |
| `SDR240-Edge_Cuts.gm1` | Board outline | 307 × 114 mm rectangle |
| `SDR240-F_Fab.gbr`, `F_Courtyard.gbr` | Documentation layers | part bodies / courtyards (used for the assembly drawing; not needed by the board house) |
| `SDR240-User_Comments.gbr` | User layer | comments, e.g. the text "SDR240 academic replication - NOT a production layout" (also in the layers PDF) |
| `B_Adhesive`, `F_Adhesive`, `B_Courtyard`, `B_Fab`, `Margin`, `User_1…4`, `User_Drawings`, `User_Eco1/2` | — | **empty** (about 440 bytes each: header only) |
| `SDR240.drl` | Excellon drill, metric, absolute, `MixedPlating` | 266 plated + 1 non-plated hole in one file |
| `SDR240-job.gbrjob` | Gerber job file (JSON) | board size, layer list, stack-up, design rules |
| `SDR240-pos.csv` | Pick-and-place (Ref, Val, Package, PosX, PosY, Rot, Side) | 167 rows, all `top`, mm |

**What a board house needs at minimum:** both copper layers, both masks, top silkscreen, the outline, the drill
file, and the job file or a fab drawing. The assembly house additionally needs paste (for the stencil), the
position file, the BOM and the assembly drawing.

## 2. Drill table

Source: `drill_report.txt` and `SDR240.drl`.

| Tool | Finished Ø (mm) | Holes | Type (from `.drl` attributes) |
|---|---|---|---|
| T1 | 0.40 | 154 | via drill |
| T2 | 0.60 | 14 | via drill |
| T3–T11 | 0.8, 0.9, 1.0, 1.2, 1.3, 1.4, 1.6, 1.8, 2.0 | 17, 6, 14, 27, 11, 6, 10, 2, 5 | component drill (THT pins) |
| T12 | 2.70 | 1 | **non-plated**: a hole inside the F1 fuse-holder footprint |
| **Total** | | **267** = 266 PTH + 1 NPTH | |

- T1 + T2 = 168 holes, which is exactly the 168 vias in the board file.
- The board has **no mounting holes**. The enclosure holds it by its edges (`06_Mechanical_Enclosure`).
- `Outputs/drawings/src/SDR240.drl` is a second export, made at 13:18 for the drawings. It differs from
  `gerbers/SDR240.drl` only in the two date lines (checked with `diff` while building this package).

## 3. Pick-and-place file

- `SDR240-pos.csv`: 167 parts, all on the top side, units mm, rotation in degrees.
- Origin: the KiCad board origin, top-left. Y values are negative (KiCad's y axis points down; the export flips it).
- Contains both SMD and THT parts. The assembly drawing counts about 138 SMD and 29 THT parts, by package type.

## 4. Inconsistencies inside the data set (found while reading; nothing changed)

1. **Copper weight.** The fab drawing (FAB-001, note 2 and its stack-up table) specifies **2 oz (70 µm)**, and the
   OUT_10A track width was sized for 2 oz. But the KiCad stack-up exported into `SDR240-job.gbrjob` says copper
   **0.035 mm (1 oz)** for both layers, and a 1.51 mm dielectric. A board house reading only the job file would
   assume 1 oz.
   - In practice the fab drawing / order notes govern.
   - The stack-up in the `.kicad_pcb` was never set to 2 oz. Say this plainly if asked.
2. **Minimum line width.** The job file's `DesignRules` lists `MinLineWidth 0.15`. That is the necked router
   segments, not a design intent. FAB-001 note 4 states 0.3 / 0.25 mm minimum track / space; the necked
   segments violate that (listed as open items on the same sheet).
3. **Surface finish.** The job file says `"Finish": "None"` (the KiCad default). FAB-001 note 3 says lead-free
   HASL or ENIG.
4. **IPC-D-356 netlist.** FAB-001 note 6 asks for a 100 % electrical test against the IPC-D-356 netlist. No
   `.d356`/`.ipc` file exists in the project; it would have to be exported from KiCad before ordering.
5. **Revision.** The job file `Revision` is `rev?` (not set). The drawings carry **Rev A**.

These do not change any simulated result. They are the kind of "data set vs drawing" mismatch a fabrication
review would catch, and they belong to the same NOT RELEASED status.

## 5. Readiness verdict

This is how report v2 §8 and deck slide 66 put it:

| Item | Available | Ready for fabrication |
|---|---|---|
| Editable KiCad schematic + PCB | yes | first-pass layout |
| BOM with part numbers | yes | custom magnetics not orderable |
| Footprints / libraries | yes | magnetics footprints approximate |
| Gerber X2 + job file | yes | **NO**: 138 DRC track-width errors |
| Drill + drill map | yes | **NO** (same board) |
| Pick-and-place | yes | yes |
| Fab / drill / assembly drawings | yes | marked NOT RELEASED |
| PCB STEP + renders | yes | the 6 magnetics have no 3D model |

**Blocking items before any fabrication** (doc 16 §7, report v2 §10):
1. hand-route the power loops with pours;
2. real magnetics footprints and designs;
3. creepage / clearance to IEC 62368-1;
4. thermal design;
5. verify 4 pin-outs;
6. EMI layout review.

Add to these the four data-set fixes in §4.

## 6. How to look at the Gerbers (viewing only)

- **KiCad 10 → GerbView** (installed with KiCad): File → Open Gerber Job File → `SDR240-job.gbrjob`. This loads all
  layers with their functions. Then File → Open Excellon Drill File → `SDR240.drl`.
- Any online Gerber viewer would also work. Uploading the files there publishes project data to a third party,
  so it is the user's decision, and it is not needed for the presentation.
