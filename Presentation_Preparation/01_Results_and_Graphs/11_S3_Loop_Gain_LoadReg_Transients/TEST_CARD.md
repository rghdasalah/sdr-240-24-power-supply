# 11_S3_Loop_Gain_LoadReg_Transients — Feedback loop: loop gain / phase margin, load regulation, load step, 28 V adjust, soft start (S3b T08-T11, C2 FRA, G6 step)

**Presentation priority:** ESSENTIAL (phase margin, load step); T09/T08s supplementary

**Test IDs:** Phase 1: `S3b-T08` (load regulation 0-100 %), `S3b-T09` (28 V adjust), `S3b-T10` (load step 50<->100 %), `S3b-T08s` (start-up from zero), `S3b-T11` (loop gain by series injection). Final: `C2-FRA` (fra_C2), `C2-g6_step` (0.1 <-> 0.2 A step).
**Stage:** LLC + LT1431 type III compensator + PC817 opto.
**Design version:** T08-T11 = Phase 1 behavioural controller (HIST; report v2 still cites T09, T10, T08s as "Historical" evidence for R6, R18, R25 because they were not re-run with the L6599A). FRA C2 and g6_step = FINAL.

**Phase 1 [Sim]** (`S3b_results.md`, bus 400 V + 19.1 Vp-p 100 Hz ripple): load regulation 23.994-24.016 V = +/-0.045 % (R3/R8 PASS). T09 28 V set: 28.004 V at 8.56 A. T10 step 50->100->50 %: -166 mV (-0.69 %) / +160 mV (+0.67 %). T08s start-up: 10-90 % rise 59.4 ms (R18 ~60 ms). T11: crossover ~5.6 kHz, PM 55 deg at 10 A; 0.1 A: 183 Hz / 39 deg (accepted deviation D-S3b-1). Compensator C_z 4.7 -> 3.3 nF chosen (user decision).

**Final loop gain with the L6599A and real opto pole [Sim]** (doc 15 section 3.3, `fra_C2.json`):

| Point | Crossover | PM |
|---|---|---|
| Full load, 400 V, R_fmax 1.69 k | ~4.9 kHz | ~57 deg |
| Full load, 300 V | ~3.0 kHz | ~63 deg |
| 0.1 A, 400 V | ~180 Hz | ~37 deg |

The opto pole (~4.1 kHz calc.) did NOT reduce the phase margin. PM at 0.1 A < 45 deg -> accepted with evidence by `g6_step`: 0.1->0.2 A: -12 mV (-0.05 %), settles within ~4 ms; 0.2->0.1 A: +11 mV, settles within ~6 ms, no sustained ringing (20x inside +/-1 %).

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL_C2_g6_step__light_load_step_0p1_0p2A.png` | FINAL | Final: light-load step 0.1 <-> 0.2 A | `Results/Waveforms/C2_g6_step__light_load_step_0p1_0p2A.png` |
| `figures/02_HIST_S3b_T11_loop_gain.png` | HIST | Phase 1 measured loop gain (series injection) | `Results/Waveforms/S3b_T11_loop_gain.svg` |
| `figures/03_HIST_S3b_loop_design_bode.png` | HIST | Phase 1 loop design Bode (calculated vs measured) | `Results/Waveforms/S3b_loop_design_bode.svg` |
| `figures/04_HIST_wf_s3b_loadstep.png` | HIST | LTspice GUI screenshot Phase 1 load step | `Presentation/assets/ltspice/wf_s3b_loadstep.png` |
| `results/01_FINAL_fra_C2.json` | FINAL | Final loop-gain points (FRA, L6599A bench) | `Simulation/S3_LLC/C/fra_C2.json` |
| `results/02_HIST_fra_S3b.json` | HIST | Phase 1 loop-gain points | `Simulation/S3_LLC/S3b/fra_S3b.json` |
| `results/03_HIST_S3b_results.md` | HIST | Phase 1 T08-T11 result tables | `Results/Tables/S3b_results.md` |
| `results/04_HIST_S3b_loop_design.md` | HIST | Phase 1 loop design and C_z decision | `Results/Tables/S3b_loop_design.md` |
| `logs/01_FINAL_S3C_C2_g6_step_20261208-0623.log` | FINAL | g6 light-load step | `Results/Logs/S3C_C2_g6_step_20261208-0623.log` |
| `logs/02_FINAL_S3C_fra_100_1.69k_1000_20261208-0327.log` | FINAL | FRA full load, 1 kHz (example point; all points in fra_C2.json) | `Results/Logs/S3C_fra_100_1.69k_1000_20261208-0327.log` |
| `logs/03_FINAL_S3C_fra_100_1.69k_4000_20261208-0335.log` | FINAL | FRA full load, 4 kHz | `Results/Logs/S3C_fra_100_1.69k_4000_20261208-0335.log` |
| `logs/04_FINAL_S3C_fra_100_1.69k_5600_20261208-0337.log` | FINAL | FRA full load, 5.6 kHz | `Results/Logs/S3C_fra_100_1.69k_5600_20261208-0337.log` |
| `logs/05_FINAL_S3C_fra_300v_1.69k_2000_20261208-0545.log` | FINAL | FRA 300 V, 2 kHz | `Results/Logs/S3C_fra_300v_1.69k_2000_20261208-0545.log` |
| `logs/06_FINAL_S3C_fra_300v_1.69k_4000_20261208-0549.log` | FINAL | FRA 300 V, 4 kHz | `Results/Logs/S3C_fra_300v_1.69k_4000_20261208-0549.log` |
| `logs/07_FINAL_S3C_fra_001_1.69k_100_20261208-0444.log` | FINAL | FRA 0.1 A, 100 Hz | `Results/Logs/S3C_fra_001_1.69k_100_20261208-0444.log` |
| `logs/08_FINAL_S3C_fra_001_1.69k_200_20261208-0502.log` | FINAL | FRA 0.1 A, 200 Hz | `Results/Logs/S3C_fra_001_1.69k_200_20261208-0502.log` |
| `logs/09_HIST_S3_T08_t08_100_cz33_20261203-2100.log` | HIST | Phase 1 T08 10 A (C_z 3.3 nF) | `Results/Logs/S3_T08_t08_100_cz33_20261203-2100.log` |
| `logs/10_HIST_S3_T08_t08_050_cz33_20261203-2103.log` | HIST | Phase 1 T08 5 A | `Results/Logs/S3_T08_t08_050_cz33_20261203-2103.log` |
| `logs/11_HIST_S3_T08_t08_010_cz33_20261203-2109.log` | HIST | Phase 1 T08 1 A | `Results/Logs/S3_T08_t08_010_cz33_20261203-2109.log` |
| `logs/12_HIST_S3_T09_t09_28v_20261203-1858.log` | HIST | Phase 1 T09 28 V adjust (C_z 4.7 nF) | `Results/Logs/S3_T09_t09_28v_20261203-1858.log` |
| `logs/13_HIST_S3_T10_t10_step_20261203-1901.log` | HIST | Phase 1 T10 load step (C_z 4.7 nF) | `Results/Logs/S3_T10_t10_step_20261203-1901.log` |
| `logs/14_HIST_S3_T08_t08_start_20261203-1924.log` | HIST | Phase 1 T08s start-up rise 59.4 ms | `Results/Logs/S3_T08_t08_start_20261203-1924.log` |
