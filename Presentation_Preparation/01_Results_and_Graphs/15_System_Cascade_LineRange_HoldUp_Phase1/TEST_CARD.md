# 15_System_Cascade_LineRange_HoldUp_Phase1 — System level in Phase 1: one-way cascade over 88-264 VAC and hold-up; integrated-netlist failure L-S4-1

**Presentation priority:** ESSENTIAL (only evidence for line range R7/R9 and hold-up R17)

**Test IDs:** `S4c-r88`, `r115`, `r230`, `r264` (line cases), `S4h-pfc230/llc230`, `S4h-pfc115/llc115` (hold-up T12), `S4-0 smoke` (failed integrated netlist, L-S4-1), `A0_v1_ycap` (Phase 2 root-cause check).
**Stage:** PFC + LLC. **Method:** the recorded PFC bus of the frozen S2 runs is replayed as an ideal PWL source into the frozen behavioural LLC (one-way, the LLC does not act back on the PFC). Not a simultaneous simulation.
**Design version:** HISTORICAL (Phase 1 behavioural LLC) but still the cited evidence for line range and hold-up (the final integrated run, folder 01, is at 230 V only).

**Line cases [Sim]** (`S4_results.md`):

| | 230 V/50 Hz 10 A | 115 V/60 Hz 10 A | 88 V/60 Hz 9 A | 264 V/50 Hz 10 A |
|---|---|---|---|---|
| V_out | 23.9979 V | 23.9980 V | 24.0001 V | 23.9979 V |
| Ripple | 25.4 mVp-p | 29.1 mVp-p | 27.8 mVp-p | 24.9 mVp-p |
| LLC eta | 96.21 % | 96.17 % | 96.31 % | 96.17 % |
| Overall eta = product [Calc] | 93.73 % | 90.77 % | 88.77 % | 93.98 % |

Line regulation +/-0.005 % (R7 PASS). **Hold-up [Sim]:** AC removed at a zero crossing, 250 W: V_out stays > 23.76 V for **39.5 ms** (230 V) / **39.1 ms** (115 V); bus 322.6 V at +20 ms (R17 20 ms PASS). Below 300 V the LLC runs outside its design envelope (ZVS not checked there).

**L-S4-1 (failed integrated netlist, Phase 1):** ~58 s per simulated ms, 20 740 tolerance warnings (`S4_s4_0_smoke_FAILED` log, 2.5 MB of warnings). Root cause found in Phase 2 (doc 13): floating secondary ground (only 10 MOhm); adding the real 2.2 nF Y-capacitor -> 20 ms run at 16.5 s/ms with 1 warning (`A0_v1_ycap_20ms.log`). This fix is carried into the final integrated run (folder 01).

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_HIST_wf_s4_r230.png` | HIST | LTspice GUI screenshot: cascade 230 V | `Presentation/assets/ltspice/wf_s4_r230.png` |
| `figures/02_HIST_wf_s4_holdup230.png` | HIST | LTspice GUI screenshot: hold-up 230 V | `Presentation/assets/ltspice/wf_s4_holdup230.png` |
| `results/01_HIST_S4_results.md` | HIST | Cascade and hold-up tables | `Results/Tables/S4_results.md` |
| `results/02_HIST_bus_ripple_decomp.txt` | HIST | Bus ripple decomposition | `Simulation/S4_System/bus_ripple_decomp.txt` |
| `results/03_HIST_cascade_r230.out` | HIST | Cascade 230 V script output | `Simulation/S4_System/cascade_r230.out` |
| `results/04_HIST_cascade_r115_r88_r264.out` | HIST | Cascade other lines script output | `Simulation/S4_System/cascade_r115_r88_r264.out` |
| `results/05_HIST_holdup_pfc.out` | HIST | Hold-up PFC script output | `Simulation/S4_System/holdup_pfc.out` |
| `results/06_HIST_holdup_rest.out` | HIST | Hold-up LLC script output | `Simulation/S4_System/holdup_rest.out` |
| `results/07_HIST_integration_check_s4_0_smoke.txt` | HIST | Phase 1 integrated smoke check notes | `Simulation/S4_System/integration_check_s4_0_smoke.txt` |
| `logs/01_HIST_S4c_r230_20261204-0914.log` | HIST | cascade 230 V | `Results/Logs/S4c_r230_20261204-0914.log` |
| `logs/02_HIST_S4c_r115_20261204-0919.log` | HIST | cascade 115 V | `Results/Logs/S4c_r115_20261204-0919.log` |
| `logs/03_HIST_S4c_r88_20261204-0925.log` | HIST | cascade 88 V | `Results/Logs/S4c_r88_20261204-0925.log` |
| `logs/04_HIST_S4c_r264_20261204-0929.log` | HIST | cascade 264 V | `Results/Logs/S4c_r264_20261204-0929.log` |
| `logs/05_HIST_S4h_pfc230_20261204-0934.log` | HIST | hold-up PFC 230 V | `Results/Logs/S4h_pfc230_20261204-0934.log` |
| `logs/06_HIST_S4h_llc230_20261204-0943.log` | HIST | hold-up LLC 230 V | `Results/Logs/S4h_llc230_20261204-0943.log` |
| `logs/07_HIST_S4h_pfc115_20261204-0947.log` | HIST | hold-up PFC 115 V | `Results/Logs/S4h_pfc115_20261204-0947.log` |
| `logs/08_HIST_S4h_llc115_20261204-0954.log` | HIST | hold-up LLC 115 V | `Results/Logs/S4h_llc115_20261204-0954.log` |
| `logs/09_HIST_S4_s4_0_smoke_FAILED_20261204-0856.log` | HIST | Phase 1 integrated netlist failure (L-S4-1) | `Results/Logs/S4_s4_0_smoke_FAILED_20261204-0856.log` |
| `logs/10_HIST_A0_v1_ycap_20ms.log` | HIST | Phase 2 A0: Y-cap fix, 20 ms integrated run, 1 warning | `Simulation/S4_System/A0_v1_ycap_20ms.log` |
| `logs/11_HIST_A0_v1_ycap.log` | HIST | Phase 2 A0: Y-cap fix, short run | `Simulation/S4_System/A0_v1_ycap.log` |
