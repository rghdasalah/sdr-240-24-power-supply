# Phase 2 study package — Practical LTspice and project navigation (SDR-240-24)

## What this package is

- **Project:** SDR-240-24, a 240 W / 24 V / 10 A DIN-rail PSU with active PFC, simulated in LTspice 26.1.1. It is an academic simulation project; the Mean Well datasheet is only the target specification.
- **Status:** the project is **frozen**.
- **How this package was made:** only by reading the project files and copying them. No simulation was run, and no original file was changed.
- **Who it is for:** someone who must open, navigate, explain and (if asked) run the project's LTspice work during a presentation.

The Phase 1 package (`01_Results_and_Graphs`) covers *what* the results are. This package covers *where they are and how they were obtained*.

## Study order

| # | Section | File | Read time |
|---|---|---|---|
| 1 | Project structure and file map | `01_Project_Structure_and_File_Map/FILE_MAP.md` (+ `RAW_FILES_INDEX.csv`) | 15 min |
| 2 | Opening and navigating LTspice | `02_Opening_and_Navigating_LTspice/OPENING_AND_NAVIGATING.md` (+ `images/`) | 20 min |
| 3 | Running the existing simulations | `03_Running_Existing_Simulations/RUNNING_SIMULATIONS.md` (+ `RunKits_copy/`) | 20 min |
| 4 | Waveform viewer and graphs | `04_Waveform_Viewer_and_Graph_Extraction/GRAPH_RECIPES.md` (+ target PNGs, GUI screenshots) | 20 min |
| 5 | Numerical measurements | `05_Numerical_Measurements/MEASUREMENTS.md` | 25 min |
| 6 | Practical exercises (10) | `06_Practical_Exercises/EXERCISES.md` | 1–2 h at the PC |
| 7 | Troubleshooting and limitations | `07_Troubleshooting_and_Limitations/TROUBLESHOOTING.md` | 10 min |
| 8 | Live demonstration guide + cheat sheet | `08_Live_Demonstration_Guide/LIVE_DEMO_GUIDE.md` | 15 min + rehearsal |
| 9 | Reference copies (netlists, logs, models, schematics, scripts, digests) | `09_Reference_Files_and_Dependencies/README.md` | as needed |

## Five facts to know before anything else

1. **No final `.asc` exists.** The final design is simulated as netlists:
   - `S2_PFC/B/` — PFC with the LT1248;
   - `S3_LLC/C/` — LLC with the L6599A and the protection board;
   - `S4_System/D/D5_p1_230_full.net` — the integrated system.
   The `.asc` sheets are Phase 1 models or drawings.
2. **D5 runs pre-charged.** D5 (230 VAC, 10 A) starts from `.ic` bus 400 V / output 24 V plus a `.nodeset`, because an integrated cold start does not start the PFC model (limitation I-D1).
3. **Every number is a `.meas` line.** Each final number comes from a `.meas` line in the netlist and is recorded in the `.log` next to it. The measurement window is the last part of the run: D5 80–120 ms.
4. **There are no `.plt` plot files.** Plots are built from trace lists. The figures in the reports were drawn by `export_waveforms.py` from the RAWs.
5. **Live runs.** Only the C4t protection benches (seconds), C1_U1a, S1_T01/T02 and the D5 smoke test (≈1 min) are fast enough to run live. Everything else: open the saved RAW and log.

## Phase 1 → Phase 2 mapping

| P1 folder | Topic | Main test IDs | Phase 2 sections |
|---|---|---|---|
| 01 | Final integrated 230 VAC | D5_p1_230_full, D5_p0_smoke | 01 §3 #1–5; 02 §B; 03 table; 04 recipe D5; 05 §2; Ex 1–3, 6; 08 A |
| 02 | Integrated start-up diagnosis | D2_d1_230_full, D3_x*, D4 | 03 §2; 07 rows 7–9; digests `02_*` |
| 03 | S1 front end | S1_T01_Inrush, S1_T02_Leakage | 03 table; 05 §3 (inrush); 08 B |
| 04 | PFC steady state | B_REG_T01c2, S2_T01_Steady_c2 | 04 recipe; 05 §3; Ex 4–6 |
| 05 | PFC start-up | B_T02c_c1 | 04 recipe; 05 §3; Ex 5 |
| 06 | PFC load step | B_T03c_88 | 04 recipe; 05 §3 |
| 07 | Brown-out | B_T18b_brownout | 04 recipe; 05 §3; 07 row 10 |
| 08 | LLC tank open loop / ZVS | S3_T04_c1 (HIST) | 05 §3 (ZVS); Ex 7 |
| 09 | L6599A model + regulation | C1_U1a, C2_a_full | 03 table; 04; 05 §3; Ex 7–8; 08 |
| 10 | No-load burst | C2_b3_noload_169 | 04; 05 §3; Ex 8 |
| 11 | Loop gain, load steps | C2_g6_step, F2 FRA, t10_step (HIST) | 04; 05 §3; Ex 9; 08 A |
| 12 | Protection timing (real time) | C4t_t1/t3/t4/t5 | 03; 04; 05 §3; Ex 10; 08 B |
| 13 | Protection switching bench | C4_p0_full, C4_e3b_ovp10, C4_e2_cc12 | 03; 04; 05 §3; 07 row 17 |
| 14 | Dead short | C4_e2s_short | 04; 05 §3; 07 limitations |
| 15 | Phase 1 cascade, hold-up | s4c_r230, s4h_llc230 | 03; 05 §3 (hold-up) |
| 16 | Phase 1 S3c protections | c0_reg | digests `16_*` |
| 17 | RunKits | all kits | 03 §5; `RunKits_copy/` |
| 99 | Reference documents | — | 09 `docs/` |

## Package directory tree

```
02_Practical_LTspice_and_Project_Navigation/
├─ 00_Study_Index/                 STUDY_INDEX.md, FILE_MAP_package.csv (every copied file → original path)
├─ 01_Project_Structure_and_File_Map/  FILE_MAP.md, RAW_FILES_INDEX.csv
├─ 02_Opening_and_Navigating_LTspice/  OPENING_AND_NAVIGATING.md, images/{LTspice_full_system_sheet_PHASE1, KiCad_schematic_FINAL}/
├─ 03_Running_Existing_Simulations/    RUNNING_SIMULATIONS.md, RunKits_copy/ (5 kits + run_kit.py + _validation/)
├─ 04_Waveform_Viewer_and_Graph_Extraction/  GRAPH_RECIPES.md, target_figures_from_Phase1/, LTspice_GUI_screenshots_PHASE1/
├─ 05_Numerical_Measurements/      MEASUREMENTS.md
├─ 06_Practical_Exercises/         EXERCISES.md
├─ 07_Troubleshooting_and_Limitations/  TROUBLESHOOTING.md
├─ 08_Live_Demonstration_Guide/    LIVE_DEMO_GUIDE.md (with cheat sheet)
└─ 09_Reference_Files_and_Dependencies/  README.md, bench_digests/, netlists_FINAL/, netlists_FINAL_DIAG/,
                                   netlists_PHASE1_historical/, schematics_asc/, models/, scripts_reference_only/, docs/, result_tables/
```

## Self-contained or not

| Item | Needs the original project? |
|---|---|
| All `.md` guides, digests, images, PDFs, logs | No (reading only) |
| `03_.../RunKits_copy/` | No: self-contained by design and validated from the original location; this copy itself not run |
| Copied netlists / `.asc` in `09_` | Yes: absolute or relative includes point into the original project |
| RAW files | Yes: not copied; paths in `RAW_FILES_INDEX.csv` |
