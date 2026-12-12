# 09 — Reference files and dependencies (copies)

All files here are **byte-identical copies** of project files (checked with sha256 when the package was built). The originals were not changed.
The complete list (package path → original path → size): `00_Study_Index/FILE_MAP_package.csv`.
**No RAW files are copied** (0.1–2.7 GB each). Their original paths and sizes are in `01_Project_Structure_and_File_Map/RAW_FILES_INDEX.csv`.

| Folder | Content | Can it run from here? |
|---|---|---|
| `bench_digests/` | One page per bench: header, includes, subcircuits, sources/loads, all directives and `.meas` lines (verbatim), recorded `.meas` results (from the log), RAW path and size. Made by reading the files; nothing was run | — (reading material) |
| `netlists_FINAL/` | Final B / C / C4t / D5 netlists + their recorded logs; `bias/merged.nodeset` (D5 dependency) | **No.** C benches and D5 include models by absolute path `C:/Users/pc/Desktop/SDR-240-24-Project/...`; they need the original project at that path. B benches use `../../Models/...` relative paths, which do not exist here |
| `netlists_FINAL_DIAG/` | D2_d1 (cold-start behaviour), D3_x3 (PFC alone, solved OP), D3_x1 (PFC alone, uic) + logs | No (same reason) |
| `netlists_PHASE1_historical/` | S1_T01/T02, S2_T01_c2, S3_T04_c1, S3b t08/t10, S3c c0_reg, S4 s4c/s4h netlists + logs | No |
| `schematics_asc/stage_benches/` | S1_T01/T02/T03, S2_T01/T02/T03, S3_T04_c1 `.asc` (Phase 1) | No (relative includes); use RunKits 1–2 to run S1/S2 |
| `schematics_asc/Schematics_folder/` | `SDR240_full_system.asc` + its symbols (`LT1431_sys.asy`, `PC817_sys.asy`, `S3CPROT_sys.asy`, `NTC_5R.asy`, …), S3b/S3c/S4 frozen sheets, the folder README and verify reports | Opens as a drawing if the `.asy` files stay in the same folder. It is not meant to be run (L-S4-1) |
| `models/` | `L6599A_macro.sub`, `SDR240_models.lib`, `NTC_5R.asy`, `C4_secprot.sub`, `S3c_prot.sub` | Reading material (text) |
| `scripts_reference_only/` | `ltspice_run.py`, `export_waveforms.py`, `rawstream.py`, `rawplot.py`, `asc_builder.py`, the D builders (`build_D.py`, `build_D5.py`, `bias_D2.py`, `run_D.py`, `launch_D.ps1`), C tools (`zvs_C2.py`, `fra_C2.py` + `.json`, `run_C.py`, `launch_C.ps1`) | Not meant to run from here (they use project-relative paths). Read them to explain the automation |
| `docs/` | Final KiCad schematic PDF, RunKits README, Waveforms README, GUI verification report, `SUBMISSION_INDEX.md`, `PROGRESS_FINAL.md`, `PROGRESS_C.md` | — |
| `result_tables/` | Copy of `Results/Tables/` (S1–S4 results and design calculation tables, Phase 1 stages) | — |

**The only self-contained, runnable copy is `03_Running_Existing_Simulations/RunKits_copy/`.**
- The kits were validated on 2026-12-09 from the original `RunKits/` folder; the logs are in `RunKits_copy/_validation/`.
- This copy itself has not been run.

## How to open a RAW from the original project
1. LTspice > File > Open. Choose the waveform file type (*.raw).
2. Browse to the path given in `RAW_FILES_INDEX.csv`, e.g. `C:\Users\pc\Desktop\SDR-240-24-Project\Simulation\S4_System\D\D5_p1_230_full.raw`.
3. Add traces as described in `04_.../GRAPH_RECIPES.md`.
4. Optional: open the netlist next to it, to read the `.save` list (what is in the RAW).
