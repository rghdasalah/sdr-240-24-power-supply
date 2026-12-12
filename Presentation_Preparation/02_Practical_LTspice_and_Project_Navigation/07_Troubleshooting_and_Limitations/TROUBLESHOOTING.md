# 07 — Troubleshooting and limitations (from this project's history)

Sources:
- `PROGRESS_FINAL.md`
- `Documentation/14_Phase_B_S1_S2_Real_Part_Fixes.md`
- `Simulation/S3_LLC/C/PROGRESS_C.md`
- the logs in Phase 1 folder 02

| # | Symptom | Cause in this project | What to do / what to say |
|---|---|---|---|
| 1 | "Could not open include file" / "Unknown subcircuit L6599A" | C benches and D5 use **absolute** include paths (`C:/Users/pc/Desktop/SDR-240-24-Project/Simulation/Models/L6599A_macro.sub`, `…/S3_LLC/C/C4_secprot.sub`, `…/D/bias/merged.nodeset`) | Run them only from the original project on this PC. On another PC use the RunKits (local includes). Do not edit the originals |
| 2 | "Unknown subcircuit LT1248 / LT1431 / PC817" | These come from the LTspice library `%LOCALAPPDATA%\LTspice\lib\sub\` | A standard LTspice 26 install has them; Tools > Update components if missing |
| 3 | Relative include fails (S1/S2/B) | `.include ../Models/SDR240_models.lib` or `../../Models/…` depends on the folder depth | Keep the folder structure; open the file from its original folder |
| 4 | RAW missing | Not every run kept its RAW: there is none for `C4t_t3`, `C4t_t4` or the F2 FRA runs, and some Phase 1 runs are in `Results/Archive/`. See `01_.../RAW_FILES_INDEX.csv` | Show the `.log`; say the waveform was not kept, and that the numbers come from the recorded log |
| 5 | No plot layout appears | There are **no `.plt` files** in the project | Add the traces by hand (04 `GRAPH_RECIPES.md`) or show the PNG made by `export_waveforms.py` |
| 6 | LTspice slow or out of memory when opening a RAW | RAWs are 0.4–2.7 GB (D5 1.46 GB, C2_g6 2.68 GB, C2_b3 2.60 GB) on an 8 GB PC | Open them before the presentation, one at a time, and close others. Show fewer traces. Do not "Convert to Fast Access" on originals (it rewrites the file) |
| 7 | Integrated run: no operating point | (a) **name clash**: LTspice treated `X§U1` (LT1248) and `XU1` (L6599A) as one instance; fixed by renaming the LT1248 to `X§UP`. (b) After that, the combined DC operating point was still hard: Newton and Gmin failed, and source stepping hung until the 1800 s timeout | Final recipe (D5): `.ic` pre-charge + `.nodeset` from the solved stage benches (`bias/merged.nodeset`) + Gmin stepping → "Gmin stepping succeeded" |
| 8 | "Time step too small; initial timepoint: trouble with instance xs:xa1:M1" | A `uic` start of the integrated design: the LT1638 macro on the protection board cannot start from zero internal nodes | Do not use `uic` for D5. (`uic` is fine in the C4t benches, where it is used on purpose) |
| 9 | PFC never starts in an integrated cold start | The LT1248 vendor model starts its 7.5 V reference only from a solved operating point; there is no cold operating point for the LLC half → **limitation I-D1** | Say: verified pre-charged (D5); cold start verified per stage (S1_T01, B_T02c_c1, C2/C4 soft start); integrated cold start open |
| 10 | Solver stall at a hard load switch | Doc 14: T18 v1 stalled at 0.3637 s, with 44 575 relaxed steps at a 225 W load switch-off with a 1 µs edge | Fixed in v2/T18b with a 100 µs load-enable taper. The `Bload` term `limit(V(EL,PGND),0,1)` in B_T18b is part of that |
| 11 | Operating point "stuck" for a long time | `PROGRESS_C.md`: `t08_css47` op point stuck > 75 min (stopped) | Do not start untested variants during a presentation |
| 12 | A `.meas` "FAIL'ed" | The event never happened in the window: `t_bus380` in D5 (pre-charged), `t_run2` in C4t_t1 (run ends first), `t_dok` in s4h (DC-OK did not fall within the run), the "second event" measurements in T18b | Not an error. Explain what the measurement was waiting for |
| 13 | Number differs from the log when measured by hand | Wrong window. D5: 80–120 ms. B_REG: 160–240 ms. C2: 40–50 ms. C2_b3: 50–150 ms | Set the x axis exactly to the `.meas` window (click the axis ruler) |
| 14 | D5_p0_smoke gives eta = 1.82 | It is a 2 ms smoke test: capacitor energy is being drawn while the circuit settles | Use it only to show that the netlist runs. Never quote its numbers |
| 15 | Phase 1 vs final confusion | `.asc` sheets, S1–S4 top-level folders and `Verify_GUI` are Phase 1; the final design is B/C/D netlists | Check the path: `S2_PFC/B/`, `S3_LLC/C/`, `S4_System/D/` = final (see 01 FILE_MAP §5) |
| 16 | `SDR240_full_system.asc` does not converge if run | It is the Phase 1 integrated model drawing (limitation L-S4-1) | Use it only as a picture of the structure |
| 17 | Timers look 40× too fast in C4_e2_cc12 / C4_e2s | `TSC=0.025` time-scales the protection timers so that the switching bench stays short | Real timing is in the C4t benches (`TSC` not used; seconds-long runs) |
| 18 | Rerun overwrote a recorded log | LTspice writes `.log`/`.raw` next to the netlist | Backups: `Results/Logs/`, `09_.../netlists_FINAL/`. Prefer RunKit copies for live runs |
| 19 | Long runtime | D5 35 min; B benches 4–20 min; C2_g6/C2_b3 23–27 min; C4_e2_cc12 36 min | Live: only C4t (seconds), C1_U1a, S1 T01/T02, D5_p0_smoke (≈1 min) |

## Known design / model limitations to state honestly

- **I-D1:** the integrated cold start is not demonstrated (rows 7–9).
- **D-SC:** in a 10 mΩ dead short the L6599A latches instead of hiccup (C4_e2s, `lat_max` = 1). A larger C_SS (0.22 µF) still latches (`C4_e2s_css22`).
- **L-S4-1:** the Phase 1 one-sheet integrated model does not converge.
- **Hold-up:** only simulated with the Phase 1 behavioural LLC (s4h, 39.5 ms to −1 %).
- **Bridge diodes:** the simulation uses RR2LAM6S. The BOM part change was not simulated.
- **L6599A model:** a project-made behavioural macro (`L6599A_macro.sub`, from the ST datasheet), not a vendor model.
