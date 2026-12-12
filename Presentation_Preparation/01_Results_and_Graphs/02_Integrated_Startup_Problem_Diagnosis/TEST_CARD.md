# 02_Integrated_Startup_Problem_Diagnosis — Why the integrated cold start failed: Phase D rev 1-4 and diagnostics (limitation I-D1)

**Presentation priority:** ESSENTIAL

**Test IDs:** `D_d0_smoke` (rev 1, two failed logs), `D2_d0_smoke`, `D2_d1_230_full` (rev 3), `D3_x0 ... x6` (diagnostic cases), `D4_c0_smoke` (rev 4).
**Stage:** integrated system netlist (same circuit as folder 01).
**Design version:** FINAL design, failed / diagnostic runs. They explain an important engineering problem and the decision to verify the integrated system from a pre-charged state.

| Run | What was tried | Result [Sim] |
|---|---|---|
| D rev 1 `d0_smoke` (log 1343) | integrated netlist, normal operating point | no operating point. First cause found: LTspice treats `X§U1` (LT1248) and `XU1` (L6599A) as the same instance -> renamed LT1248 to `X§UP` |
| D rev 1/2 `d0_smoke` (log 1413) | rename fixed; then `uic` start | still no operating point (Newton + Gmin fail, source stepping hung 30 min); `uic` run failed in 2.4 s ("time step too small", LT1638 macro) |
| D2 rev 3 `d0_smoke`, `d1_230_full` | merged stage operating points (.savebias) + pseudo-transient | ran 120 ms without convergence failure but from all-zero state: bus 321.5 V (= line peak, PFC off), I_in 0.043 A rms, LT1248 V_AOUT 0.01-0.08 V, L6599A LINE 0.994 V (LLC correctly held off), V_out 0, no trip |
| D3 x2 / x3 | PFC section alone, solved operating point | VREF 7.49 V, enable at ~14 ms, soft start ramps, boost at ~55-60 ms, bus 428.8 V (no load, OVP-limited) -> PFC design and sequencing OK |
| D3 x1 / x0 | PFC alone / integrated, all-zero start (`uic`) | VREF stays ~0 V, PFC never switches; x0 = x1 to 4 digits -> LLC not involved |
| D3 x4 | `uic` + `.ic` of LT1248 pins set to solved values | VREF collapses within 20 us -> state is in hidden vendor-model nodes |
| D3 x5 | LLC half alone, cold | operating point does not solve (Newton, Gmin fail; source stepping > 15 min) |
| D3 x6 | `.tran startup` option | no effect |
| D4 `c0_smoke` | integrated cold, normal operating point | failed the same way (600 s cap) |

**Root cause (report v2 section 6.1):** the vendor LT1248 model starts its internal 7.5 V reference only from a SOLVED DC operating point; and no cold operating point is solvable for the LLC half (it needs the pre-charge `.ic` + `.nodeset` + Gmin-stepping recipe of its validated bench; rev 3 had disabled Gmin stepping). Simulation-initialisation issue, not an electrical design fault. Fix = rev 5 (folder 01). Cold start remains verified per stage only (PFC: folder 05; L6599A soft start: folder 09 unit test U7).

**Figure:** the rev 3 waveform shows the "PFC never started" state (bus stays at the line peak, output 0 V).
Samples file `D2_d1_230_full_samples.txt` = numeric samples extracted from that run.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL-DIAG_D2_d1_230_full__integrated_cold_start_PFC_not_started.png` | FINAL-DIAG | Rev 3 integrated run: PFC never starts, V_out 0 V | `Results/Waveforms/D2_d1_230_full__integrated_cold_start_PFC_not_started.png` |
| `results/01_FINAL-DIAG_D2_d1_230_full_samples.txt` | FINAL-DIAG | Numeric samples of the rev 3 run | `Simulation/S4_System/D/D2_d1_230_full_samples.txt` |
| `logs/01_FINAL-DIAG_S4D_D_d0_smoke_FAILED_20261209-1343.log` | FINAL-DIAG | Rev 1 smoke: no operating point (U1 name clash) | `Results/Logs/S4D_D_d0_smoke_FAILED_20261209-1343.log` |
| `logs/02_FINAL-DIAG_S4D_D_d0_smoke_FAILED_20261209-1413.log` | FINAL-DIAG | Rev 1/2 smoke: no operating point / uic attempt | `Results/Logs/S4D_D_d0_smoke_FAILED_20261209-1413.log` |
| `logs/03_FINAL-DIAG_S4D_D2_d0_smoke_20261209-1428.log` | FINAL-DIAG | Rev 3 smoke | `Results/Logs/S4D_D2_d0_smoke_20261209-1428.log` |
| `logs/04_FINAL-DIAG_S4D_D2_d1_230_full_20261209-1436.log` | FINAL-DIAG | Rev 3 120 ms run (PFC not started) | `Results/Logs/S4D_D2_d1_230_full_20261209-1436.log` |
| `logs/05_FINAL-DIAG_S4D_D3_x0_int_20261209-1458.log` | FINAL-DIAG | Diag x0: integrated, all-zero start | `Results/Logs/S4D_D3_x0_int_20261209-1458.log` |
| `logs/06_FINAL-DIAG_S4D_D3_x1_pfc_uic_20261209-1459.log` | FINAL-DIAG | Diag x1: PFC alone, all-zero start | `Results/Logs/S4D_D3_x1_pfc_uic_20261209-1459.log` |
| `logs/07_FINAL-DIAG_S4D_D3_x2_pfc_op_FAILED_20261209-1455.log` | FINAL-DIAG | Diag x2 first attempt (failed) | `Results/Logs/S4D_D3_x2_pfc_op_FAILED_20261209-1455.log` |
| `logs/08_FINAL-DIAG_S4D_D3_x2_pfc_op_20261209-1456.log` | FINAL-DIAG | Diag x2: PFC alone, solved OP | `Results/Logs/S4D_D3_x2_pfc_op_20261209-1456.log` |
| `logs/09_FINAL-DIAG_S4D_D3_x3_pfc_op_150_20261209-1502.log` | FINAL-DIAG | Diag x3: PFC alone, solved OP, 150 ms (boost to 428.8 V) | `Results/Logs/S4D_D3_x3_pfc_op_150_20261209-1502.log` |
| `logs/10_FINAL-DIAG_S4D_D3_x4_pfc_uic_ic_20261209-1503.log` | FINAL-DIAG | Diag x4: uic + .ic on LT1248 pins | `Results/Logs/S4D_D3_x4_pfc_uic_ic_20261209-1503.log` |
| `logs/11_FINAL-DIAG_S4D_D3_x5_llc_cold_op_FAILED_20261209-1533.log` | FINAL-DIAG | Diag x5: LLC half cold OP fails | `Results/Logs/S4D_D3_x5_llc_cold_op_FAILED_20261209-1533.log` |
| `logs/12_FINAL-DIAG_S4D_D3_x6_pfc_startup_FAILED_20261209-1517.log` | FINAL-DIAG | Diag x6 first attempt (failed) | `Results/Logs/S4D_D3_x6_pfc_startup_FAILED_20261209-1517.log` |
| `logs/13_FINAL-DIAG_S4D_D3_x6_pfc_startup_20261209-1518.log` | FINAL-DIAG | Diag x6: .tran startup option | `Results/Logs/S4D_D3_x6_pfc_startup_20261209-1518.log` |
| `logs/14_FINAL-DIAG_S4D_D4_c0_smoke_FAILED_20261209-1514.log` | FINAL-DIAG | Rev 4: integrated cold, normal OP, fails | `Results/Logs/S4D_D4_c0_smoke_FAILED_20261209-1514.log` |
