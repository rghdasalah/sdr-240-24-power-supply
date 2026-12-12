# Presentation validation report

Deck: `SDR240_Phase_2_Final_Presentation.pptx`. 56 slides, 16:9 wide, 17.3 MB, all images embedded, all text and shapes editable.
Built by `_build/build_deck.js` (pptxgenjs, with `deck_lib.js`, `deck_a.js` and `deck_b.js`). Date: 2026-12-10.

## 1. Structure check

| Section (mandatory order) | Slides | Check |
|---|---|---|
| 1 Title and design target | 1–2 | title, specifications, block diagram |
| 2 Phase 1 → Phase 2 comparison | 3 | visual comparison |
| 3 Protection system | 4–13 | architecture; overload, CC/short, OVP and brown-out each with problem + mechanism + graph + numbers; summary with limits |
| 4 Full-system integration | 14–23 | schematic, 3 focused views, conditions + revision, key results, 3 graphs, stresses |
| 5 Individual stages | 24–28 | front end, PFC start-up, LLC, ZVS, no-load + loop |
| 6 Live demonstrations | 29–37 | overview + 2 slides per demo, 4 demos |
| 7 Engineering decisions | 38–42 | front end, PFC, LLC, secondary/feedback, protection |
| 8 Physical components | 43–44 | part → physical part → footprint → position; placement |
| 9 PCB and manufacturing | 45–52 | workflow, schematic, layout, copper/DRC, 3D, files, drawings, manufacturing flow |
| 10 Mechanical design | 53–55 | concept, drawing, views/assembly |
| 11 Final status | 56 | six-category status |

* No agenda or outline slide. PowerPoint sections are defined (11).
* All 56 slides have speaker notes. The demo slides' notes give the exact steps and the fallback.
* Every slide has a source line naming the project files it is based on (except the title slide).

## 2. Technical check

* All numbers were taken from project logs and documents: `Results/Logs/*`, Documentation 14–17, the BOM, the pick-and-place file and the fallback logs. They were checked against those files while building. The key values were re-checked against the demo rehearsal logs and the validation log.
* **Revision consistency.** The integrated results are from D5 (Phase D rev 5 = final design) and its netlist-identical wired schematic. Phase 1 cascade results are not used as system evidence. The front-end inrush graph comes from the Phase 1 bench, and the slide says so.
* **Evidence separation.** Requirement values (target), calculations (decision slides, "[Calc]" note), simulation and datasheet ratings (stress slide) are labelled. No result is presented as a lab measurement. There are no fabrication, test or compliance claims; the slides state "not fabricated", "NOT RELEASED" and "no safety/EMC verification".
* **Errors found and corrected during QA:**
  1. The LLC graph frequency label used a sample mean (101.1 kHz). It now uses a time-weighted mean (100.9 kHz, which matches the log's 100.88 kHz).
  2. The LLC bench bus was first described as an "ideal 400 V bus". The netlist shows SINE(400, 9.55 V, 100 Hz); the text was corrected.
  3. The demo 2 stimulus was first described as "output forced"; it is now described precisely (behavioural source while the L6599A runs).
  4. The demo 4 image classification was corrected.
* **Limitations stated in the deck:**
  * dead short latches (D-SC);
  * OTP not simulated;
  * cold start not achievable (I-D1), pre-charged start artefact;
  * EN behavioural emulation in the brown-out bench;
  * time-scaled switching benches;
  * core loss not modelled;
  * efficiency 93.1 % against the 94 % typical target;
  * PCB DRC (138 track-width errors);
  * magnetics footprints approximate;
  * creepage not verified;
  * thermal behaviour not verified;
  * board does not fit the product case.
* **Known documentation inconsistencies.** These were not resolved, because the project is frozen:
  * copper weight 1 oz vs 2 oz in different documents (the deck avoids stating it, except as an "assumed 2 oz" note in the speaker notes);
  * via count 168 vs 169 (the deck uses 169 from doc 16);
  * enclosure loss 16 vs 17.7 W (the deck says "≈ 16–18 W estimate");
  * no IPC-D-356 file (stated on slide 50).

## 3. Live-simulation check

See `Live_Demo_Verification.md`.
* Demos 1–3 were executed with LTspice batch on 2026-12-10 and match their references.
* Demo 4 uses the saved validation run only.
* All four demo schematics are wired, and their netlist equivalence was checked with LTspice's netlister.
* The `.plt` plot files were not tested in the GUI.

## 4. Visual check

Every slide was rendered with PowerPoint (COM export at 1600 × 900, `Presentation/QA/render.ps1`) and inspected in 2 × 2 contact sheets. The changed slides were re-rendered and inspected again.

**Fixed:**
* classification labels overlapping their captions (label width);
* captions running into the next figure (they now wrap below the label);
* 8 two-line titles shortened to one line;
* the title-slide word break;
* text overlapping diagram parts (slides 5, 7, 18, 19, 45, 48);
* a table overflowing its footnote (43);
* a stray arrow (52);
* the "η 93.1 %" line break (56).

**Images:**
* The original PCB renders had large white margins and low resolution. They were re-rendered at high quality from the board file with `kicad-cli pcb render` and cropped to the board.
* The KiCad sheet pages on the decision slides were cropped to the drawn area.

**Remaining minor points (accepted):**
* The KiCad schematic sheets and the full integrated schematic are dense. Small symbol text is readable only when zoomed; the parts that matter are named in the tables beside them.
* The smallest text is 9–10.5 pt: classification labels, source lines and monospace file paths. Body and table text is 11–15 pt.

## 5. Figure-package check

* `Figure_Source_Index.md` lists all 56 figure files used. For each it gives the slide(s), classification, source, revision and processing, with 0 entries missing a source.
* `Figures/` contains only the figures used, plus `_source_data/` (12 CSV files behind the re-plotted graphs). The 8 unused preparation images were moved to `_build/_unused_figures/`.
* Original project files were only read. Two derived copies point at originals:
  * the demo 4 fallback RAW is a hard link to the original validation RAW (view only);
  * the demo kit files are copies.

## 6. Build and reproduction

```
NODE_PATH=<project>/Presentation/deck_src/node_modules  node _build/build_deck.js
```

**Figure scripts** (FreeCAD Python, with numpy, matplotlib and PIL):
* graphs: `_build/graphs_protection.py`, `graphs_system.py`, `graphs_frontend.py`
* enclosure line drawings: `figures_enclosure.py`
* figure preparation: `prep_figures.py`, `crop_sheets.py`, `crop_r3d.py`
* demo schematic renders: `render_demos.py`

**Demo scripts:** `_build/demo_asc.py`, `verify_demo.py`, `make_plt.py`.
