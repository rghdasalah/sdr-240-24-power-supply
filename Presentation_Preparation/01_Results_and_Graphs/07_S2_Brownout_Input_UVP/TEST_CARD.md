# 07_S2_Brownout_Input_UVP — AC brown-out / input under-voltage (Phase B T18, T18b)

**Presentation priority:** ESSENTIAL (R23 evidence)

**Test IDs:** `B-T18` v1 (solver stall), `B-T18` v2, `B-T18b` (FINAL).
**Stage:** PFC bench at 115 V, 225 W, with the LT1248 EN line-sense network (B2: 2 diodes, 3 MOhm / 116 kOhm, 270 nF) and the LLC bus UVLO represented as a switched load (B3).
**Conditions:** line amplitude 100 VAC -> ramp to 60 VAC (0.10-0.40 s) -> hold -> ramp back to 100 VAC (0.50-0.80 s) -> hold to 0.95 s.
**Design version:** T18b = FINAL (Dvac, C_SS 0.1 uF, LLC on 380 V / off 300 V).

**Key results [Sim]** (doc 14 section 3.4; T18b log):

| Run | EN off | EN on | LLC load off | LLC load on | Bus min | Note |
|---|---|---|---|---|---|---|
| T18 v1 | 0.35 s | - | stalled 0.3637 s | - | - | solver stall at a hard 1 us load switch (log 15 MB, NOT included) |
| T18 v2 (360 V on) | 0.3508 s (~66 VAC) | 0.6476 s (~80 VAC) | 0.3638 s | 0.7198 s, off again 0.7510 s | 292.6 V | one on-off-on bounce |
| **T18b (380 V on)** | **0.3511 s** | **0.6476 s** | **0.3583 s** | **0.7866 s, once** | 291.1 V (unloaded) | no bounce; dip 310.2 V after the step, 10 V above off |

Thresholds match the calculation (off 65.7 / on 77.6 VAC typ.). Model limitation: the LT1248 vendor model has no EN pin; EN is emulated with datasheet thresholds (divider, filter and diodes are real parts). Lesson: a 100 us load taper instead of a 1 us edge fixed the solver stall.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL_B_T18b__AC_brownout_final.png` | FINAL | Final brown-out run: line, bus, EN, LLC enable | `Results/Waveforms/B_T18b__AC_brownout_final.png` |
| `logs/01_FINAL_S2B_T18b_20261207-2319.log` | FINAL | T18b final | `Results/Logs/S2B_T18b_20261207-2319.log` |
| `logs/02_HIST_S2B_T18_20261207-2236.log` | HIST | T18 v2 (360 V turn-on, bounce) | `Results/Logs/S2B_T18_20261207-2236.log` |
