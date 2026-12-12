# 06_S2_PFC_LoadStep — PFC load step 50 % <-> 100 % (S2 T03, Phase B T03b/T03c)

**Presentation priority:** SUPPLEMENTARY (closes the 'slow 115 V recovery' question)

**Test IDs:** `S2-T03` c1-c4 (Phase 1, 12-cycle window), `B-T03b_115`, `B-T03b_88`, `B-T03c_88` (40 cycles; T03c = final design with Dvac).
**Stage:** S2 PFC, instantaneous load step at line cycle 4.
**Design version:** T03 = Phase 1; T03c_88 = FINAL (identical to T03b_88 to >= 4 digits: Dvac never conducts at 88 V full load).

**Key results [Sim]:**
- Phase 1 T03 (`S2_results.md`): 230 V 125->250 W: min 357.6 V, settled in 99 ms. 115 V cases "not settled (> 133 ms, end of window)" -> was listed as "slow 115 V recovery".
- Phase B 40-cycle runs (doc 14 section 3.3): 115 V min 332.0 V (-17 %), 402 V after 12 cycles, 400.2 V after 32. 88 V min 321.2 V (-20 %; 21 V above the 300 V LLC turn-off), 409.7 V overshoot after 16 cycles, 399.2 V after 32. Conclusion: the "slow recovery" was only a too-short window -> closed.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL_B_T03c_88__PFC_loadstep_88V_final.png` | FINAL | Final PFC load step at 88 V (40 cycles) | `Results/Waveforms/B_T03c_88__PFC_loadstep_88V_final.png` |
| `figures/02_FINAL_B_T03b_115__PFC_loadstep_115V.png` | FINAL | PFC load step at 115 V (40 cycles) | `Results/Waveforms/B_T03b_115__PFC_loadstep_115V.png` |
| `figures/03_HIST_S2_T03_load_steps.png` | HIST | Phase 1 T03 four load-step cases | `Results/Waveforms/S2_T03_load_steps.svg` |
| `logs/01_FINAL_S2B_T03b_115_20261207-2027.log` | FINAL | 115 V step | `Results/Logs/S2B_T03b_115_20261207-2027.log` |
| `logs/02_FINAL_S2B_T03b_88_20261207-2041.log` | FINAL | 88 V step | `Results/Logs/S2B_T03b_88_20261207-2041.log` |
| `logs/03_FINAL_S2B_T03c_88_20261207-2258.log` | FINAL | 88 V step with Dvac (final) | `Results/Logs/S2B_T03c_88_20261207-2258.log` |
| `logs/04_HIST_S2_T03_LoadStep_c1_20261203-1354.log` | HIST | Phase 1 T03 c1 | `Results/Logs/S2_T03_LoadStep_c1_20261203-1354.log` |
| `logs/05_HIST_S2_T03_LoadStep_c2_20261203-1347.log` | HIST | Phase 1 T03 c2 | `Results/Logs/S2_T03_LoadStep_c2_20261203-1347.log` |
| `logs/06_HIST_S2_T03_LoadStep_c3_20261203-1339.log` | HIST | Phase 1 T03 c3 | `Results/Logs/S2_T03_LoadStep_c3_20261203-1339.log` |
| `logs/07_HIST_S2_T03_LoadStep_c4_20261203-1333.log` | HIST | Phase 1 T03 c4 | `Results/Logs/S2_T03_LoadStep_c4_20261203-1333.log` |
