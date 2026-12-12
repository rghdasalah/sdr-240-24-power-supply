# 09_S3_LLC_L6599A_Model_and_Regulation — L6599A macro-model unit tests (C1) and LLC regulation with the real controller (C2)

**Presentation priority:** ESSENTIAL (C2 a_full); C1 supplementary

**Test IDs:** `C1-U1a ... U7` (unit benches of our L6599A macro vs the ST datasheet), `C2-a_full` (400 V, 10 A), `C2-c_300v` (300 V bus, 10 A), `C2-d3_01a` / `d2_01a` (0.1 A).
**Stage:** S3 LLC with the ST L6599A (own datasheet-based macro-model; ST provides no LTspice model), TL431-type LT1431 + PC817 feedback, real opto pole.
**Design version:** FINAL.

**C1 unit tests [Sim vs datasheet]** (doc 15 section 1.2), all 0 warnings: oscillator 12 k/470 p 59.10 kHz (60 kHz typ.) PASS; 2.7 k/470 p 262.7 kHz (1 % above max; outside our range) noted; DELAY 150.0 uA PASS; DELAY stop 3.50 V / restart 0.33 V PASS; LINE 1.24 V + 13 uA hysteresis PASS; STBY 1.24 V / +50 mV PASS; UVLO 10.70 / 8.149 V PASS; ISEN 1.5 V latch PASS; soft start 286 -> 59.13 kHz PASS.

**C2 regression vs the frozen behavioural bench [Sim]** (doc 15 section 3.1):

| Case | L6599A bench (final) | Frozen Phase 1 c0_reg |
|---|---|---|
| Full load, 400 V | V_o 23.997 V, ripple 43.4 mVp-p, f_sw 100.88 kHz, eta 96.15 % | 23.998 V, 39.4 mV, 101.16 kHz, 96.21 % |
| Full load, 300 V | f_sw 67.18 kHz, V_o 23.996 V | 67.5 kHz |

ZVS with the real 0.3 us dead time (C2 a_full, doc 15 section 3.5): margins 214 / 219 / 208 / 200 ns; V_DS at turn-on ~ -0.65 V; measured dead time 219-237 ns -> PASS. ISEN at full load only 0.22 V peak (OCP threshold therefore set in C4).
0.1 A: with a load-scaled bus ripple (0.09 V) the ripple is ~0.67 mVp-p (`d3_01a`); `d2_01a` (82 mVp-p) used the full-load bus ripple at light load = test artefact (doc 15 section 3.2).

`fra_C2.json` (loop gain) and `run_state_C.json` (all Phase C cases with values) are in this folder's results.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL_C2_a_full__L6599A_LLC_400V_10A.png` | FINAL | L6599A LLC at 400 V / 10 A | `Results/Waveforms/C2_a_full__L6599A_LLC_400V_10A.png` |
| `results/01_FINAL_run_state_C.json` | FINAL | Phase C runner state: every C1/C2/C4 case with measured values | `Simulation/S3_LLC/C/run_state_C.json` |
| `results/02_FINAL_PROGRESS_C.md` | FINAL | Phase C checkpoint / decisions | `Simulation/S3_LLC/C/PROGRESS_C.md` |
| `logs/01_FINAL_S3C_C2_a_full_20261208-0013.log` | FINAL | C2 full load 400 V | `Results/Logs/S3C_C2_a_full_20261208-0013.log` |
| `logs/02_FINAL_S3C_C2_c_300v_20261208-0040.log` | FINAL | C2 full load 300 V | `Results/Logs/S3C_C2_c_300v_20261208-0040.log` |
| `logs/03_FINAL_S3C_C2_d3_01a_20261208-0300.log` | FINAL | C2 0.1 A, load-scaled bus ripple | `Results/Logs/S3C_C2_d3_01a_20261208-0300.log` |
| `logs/04_HIST_S3C_C2_d2_01a_20261208-0127.log` | HIST | C2 0.1 A with full-load bus ripple (test artefact) | `Results/Logs/S3C_C2_d2_01a_20261208-0127.log` |
| `logs/05_HIST_S3c_c0_reg_20261204-0031.log` | HIST | Frozen Phase 1 regression reference c0_reg | `Results/Logs/S3c_c0_reg_20261204-0031.log` |
| `logs/06_FINAL_S3C_C1_U1a_20261208-0001.log` | FINAL | U1a oscillator 12 k / 470 p | `Results/Logs/S3C_C1_U1a_20261208-0001.log` |
| `logs/07_FINAL_S3C_C1_U1b_20261208-0002.log` | FINAL | U1b oscillator 2.7 k / 470 p | `Results/Logs/S3C_C1_U1b_20261208-0002.log` |
| `logs/08_FINAL_S3C_C1_U2_20261208-0001.log` | FINAL | U2 DELAY | `Results/Logs/S3C_C1_U2_20261208-0001.log` |
| `logs/09_FINAL_S3C_C1_U3_20261208-0001.log` | FINAL | U3 LINE | `Results/Logs/S3C_C1_U3_20261208-0001.log` |
| `logs/10_FINAL_S3C_C1_U4_20261208-0002.log` | FINAL | U4 STBY | `Results/Logs/S3C_C1_U4_20261208-0002.log` |
| `logs/11_FINAL_S3C_C1_U5_20261208-0002.log` | FINAL | U5 UVLO | `Results/Logs/S3C_C1_U5_20261208-0002.log` |
| `logs/12_FINAL_S3C_C1_U6_20261208-0002.log` | FINAL | U6 ISEN latch | `Results/Logs/S3C_C1_U6_20261208-0002.log` |
| `logs/13_FINAL_S3C_C1_U7_20261207-2358.log` | FINAL | U7 soft start | `Results/Logs/S3C_C1_U7_20261207-2358.log` |
