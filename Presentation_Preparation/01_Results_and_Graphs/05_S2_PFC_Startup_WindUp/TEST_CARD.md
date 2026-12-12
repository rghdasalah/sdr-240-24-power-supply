# 05_S2_PFC_Startup_WindUp — PFC cold start-up and the voltage-loop wind-up fix (S2 T02, Phase B T02b/c/d)

**Presentation priority:** ESSENTIAL (problem + adopted fix)

**Test IDs:** `S2-T02` c1 230 V / c2 115 V (Phase 1), `B-T02b` (fix B1, withdrawn), `B-T02c` (fix B1b, ADOPTED = final), `B-T02d` (both, supplementary).
**Stage:** S2 PFC. Conditions: AC on at 90 deg, VCC on 50 ms later, no load during the rise, 250 W load applied later (1 ms ramp).
**Design version:** T02 = Phase 1 (shows the problem). T02c = FINAL design.

**Problem (Phase 1) [Sim]** (`S2_results.md` T02): bus peak 443.3 V (230 V) / 442.3 V (115 V) and the bus stays high after the load step (417.25 / 421.10 V): the LT1248 voltage amplifier winds up (V_AOUT saturates ~11.6 V) during the soft start; OVP limits the bus.

**Fixes tested [Sim]** (doc 14 section 3.1):

| Case | Fix | Line | Bus peak | Bus at end (loaded) | t_rise |
|---|---|---|---|---|---|
| T02b_c1 / c2 | B1: C_SS 10 nF | 230 / 115 V | 442.2 / 441.9 V | 417.2 / 421.1 V | 7.5 / 26.1 ms |
| **T02c_c1 / c2** | **B1b: diode Dvac V_AOUT->V_SNS, C_SS 0.1 uF** | 230 / 115 V | **434.7 / 438.7 V** | **401.3 / 408.8 V** (115 V still converging) | 62 / 74 ms |
| T02d_c1 / c2 | Dvac + C_SS 10 nF | 230 / 115 V | 433.8 / 437.9 V | 419.8 / 400.5 V | 10 / 34 ms |

**Decision:** B1 withdrawn (does not stop wind-up), B1b adopted. Residual peak ~435-439 V is a no-load artefact of this bench (no LLC load during the rise), below the 450 V bulk-cap rating (tight margin, listed as an open check).

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL_B_T02c_c1__PFC_startup_230V_final_B1b.png` | FINAL | Final PFC start-up 230 V with Dvac (B1b) | `Results/Waveforms/B_T02c_c1__PFC_startup_230V_final_B1b.png` |
| `figures/02_FINAL_B_T02c_c2__PFC_startup_115V_final_B1b.png` | FINAL | Final PFC start-up 115 V with Dvac (B1b) | `Results/Waveforms/B_T02c_c2__PFC_startup_115V_final_B1b.png` |
| `figures/03_HIST_S2_T02_startup_case1_230V.png` | HIST | Phase 1 start-up 230 V: wind-up, bus stays high | `Results/Waveforms/S2_T02_startup_case1_230V.svg` |
| `figures/04_HIST_S2_T02_startup_case2_115V.png` | HIST | Phase 1 start-up 115 V | `Results/Waveforms/S2_T02_startup_case2_115V.svg` |
| `figures/05_HIST_wf_s2_startup.png` | HIST | LTspice GUI screenshot Phase 1 start-up | `Presentation/assets/ltspice/wf_s2_startup.png` |
| `logs/01_HIST_S2_T02_Startup_c1_20261203-1320.log` | HIST | Phase 1 T02 230 V | `Results/Logs/S2_T02_Startup_c1_20261203-1320.log` |
| `logs/02_HIST_S2_T02_Startup_c2_20261203-1327.log` | HIST | Phase 1 T02 115 V | `Results/Logs/S2_T02_Startup_c2_20261203-1327.log` |
| `logs/03_HIST_S2B_T02b_c1_20261207-1939.log` | HIST | B1 (withdrawn) 230 V | `Results/Logs/S2B_T02b_c1_20261207-1939.log` |
| `logs/04_HIST_S2B_T02b_c2_20261207-1948.log` | HIST | B1 (withdrawn) 115 V | `Results/Logs/S2B_T02b_c2_20261207-1948.log` |
| `logs/05_FINAL_S2B_T02c_c1_20261207-2146.log` | FINAL | B1b final 230 V | `Results/Logs/S2B_T02c_c1_20261207-2146.log` |
| `logs/06_FINAL_S2B_T02c_c2_20261207-2153.log` | FINAL | B1b final 115 V | `Results/Logs/S2B_T02c_c2_20261207-2153.log` |
| `logs/07_HIST_S2B_T02d_c1_20261207-2200.log` | HIST | Dvac + 10 nF variant 230 V | `Results/Logs/S2B_T02d_c1_20261207-2200.log` |
| `logs/08_HIST_S2B_T02d_c2_20261207-2207.log` | HIST | Dvac + 10 nF variant 115 V | `Results/Logs/S2B_T02d_c2_20261207-2207.log` |
