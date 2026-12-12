# 17_Reproducibility_RunKits_Validation — Reproducibility: run kits, their validation logs, GUI verification

**Presentation priority:** SUPPLEMENTARY (useful for Phase 2 of your study: running simulations)

**What:** five self-contained run kits (`RunKits/`) with expected values; all re-run on 2026-12-09 and reproduced their documented values (`_validation` logs). `GUI_verification_20261204.md` records a Phase 1 check that the GUI schematics match the batch netlists. `Waveforms_README.md` explains how the waveform PNGs were exported (min/max envelope from the RAW files, before RAW cleanup) and which RAW files still exist in the project.
**Design version:** kits 1, 2, 3, 5 = Phase 1 benches (S2_T02 kit is the pre-fix PFC); kit 4 = FINAL L6599A + protection board.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `results/01_FINAL_README.md` | FINAL | Run-kit README with expected values and run times | `RunKits/README.md` |
| `logs/01_FINAL_validate_20261209-0029.log` | FINAL | validation run 1 | `RunKits/_validation/validate_20261209-0029.log` |
| `logs/02_FINAL_validate2_20261209-0100.log` | FINAL | validation run 2 | `RunKits/_validation/validate2_20261209-0100.log` |
| `logs/03_FINAL_validate3_T02.log` | FINAL | validation S2 T02 | `RunKits/_validation/validate3_T02.log` |
| `results/02_HIST_GUI_verification_20261204.md` | HIST | Phase 1 GUI vs netlist verification | `Results/Verification/GUI_verification_20261204.md` |
| `results/03_FINAL_README.md` | FINAL | How the waveform PNGs were made; RAW availability | `Results/Waveforms/README.md` |
