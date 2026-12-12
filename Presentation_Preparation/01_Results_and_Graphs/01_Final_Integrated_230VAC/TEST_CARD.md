# 01_Final_Integrated_230VAC — Integrated simulation of the FINAL design, 230 VAC -> 24 V / 10 A (Phase D rev 5)

**Presentation priority:** ESSENTIAL

**Test ID:** `D5_p1_230_full` (main result) and `D5_p0_smoke` (2 ms smoke run). Phase D, revision 5.
**Stage:** complete system in ONE LTspice netlist: EMI filter + NTC + bridge + LT1248 boost PFC (Phase B fixes) + 400 V bus + L6599A LLC half-bridge + real secondary protection board + 2.4 ohm load.
**Design version:** FINAL design. No electrical change versus the stage benches; only the simulation start-up (initialisation) differs.

**Purpose:** show that the final design converts the AC line into 24 V / 10 A in one simultaneous simulation (PFC and LLC interact, not a one-way replay).

**Conditions:** 230 VAC / 50 Hz, 2.4 ohm load (10 A), 120 ms (6 line cycles), max time step 40 ns, alternate solver.
Start from a PRE-CHARGED state: `.ic` bus 400 V and output 24 V, solved operating points of the two validated stage benches as `.nodeset`, operating point solved by Gmin stepping. Measurement window 80-120 ms (last 2 cycles); drift window 40-80 ms. Wall time 35.8 min.

**Key results [Sim]** (source: `PROGRESS_FINAL.md` checkpoint 16:35, report v2 section 6.2, log `S4D_D5_p1_230_full_20261209-1613.log`):

| Quantity | Value | Target (datasheet) | Verdict |
|---|---|---|---|
| V_out (drift window) | 23.997 V (23.997 V) | 24 V +/-1 % | PASS |
| I_out / P_out | 9.986 A / 239.3 W | 10 A / 240 W | PASS |
| Output ripple | 28.0 mVp-p | <= 50 mVp-p | PASS |
| Bus avg / min-max | 399.7 V / 387.0-406.9 V | 400 V | PASS |
| PF / I_in rms | 0.9931 / 1.125 A | > 0.93 / 1.3 A typ. | PASS |
| P_in / efficiency AC->DC | 257.0 W / 93.13 % | 94 % typ. | PARTIAL (bias 0.30 W ideal sources excluded; no core loss model) |
| eta front end + PFC / eta LLC | 96.83 % / 96.17 % | - | stage product 93.73 % [Calc] |
| L6599A f_sw avg (min-max) | 100.5 kHz (96.7-104.3) | ~f_r 100 kHz | PASS |
| Protections | no latch, DELAY 0 V, fault opto 0 V, DC OK high | no trip | PASS |

Voltage stress [Sim]: bus 408.6 V / 450 V cap rating; PFC MOSFET V_DS 409.6 V / 650 V; LLC MOSFETs 407.3 V / 650 V; rectifiers V_R 50.1 V / 100 V; C_r 205 Vp-p. LT1248 VREF minimum 7.493 V.

**Known artefacts / limits:** the output dips to ~20 V for ~5 ms at t = 0 (L6599A soft start begins from its initial state into the pre-charged output; outside the measurement windows). The `t_bus380` measurement "fails" by design (bus already pre-charged). This run is at 230 VAC only; the line range 88-264 VAC is covered by the Phase 1 cascade (folder 15). A cold start of this netlist is NOT simulated (limitation I-D1, folder 02).

**Smoke run `D5_p0_smoke` (2 ms):** PFC regulating (V_AOUT ~3.5 V), L6599A switching, soft start 236 -> 152 kHz. Two smoke logs exist (15:36 and 15:38).

**Netlist** `D5_p1_230_full.net` is included as a text file (input of the run) so the conditions can be read; it needs the project models to run.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL_D5_p1_230_full__integrated_full_load_230V.png` | FINAL | Integrated run: bus, line current, LT1248 V_AOUT, L6599A LINE, V_out | `Results/Waveforms/D5_p1_230_full__integrated_full_load_230V.png` |
| `logs/01_FINAL_S4D_D5_p1_230_full_20261209-1613.log` | FINAL | LTspice log with all .meas results of the 120 ms run | `Results/Logs/S4D_D5_p1_230_full_20261209-1613.log` |
| `logs/02_FINAL_S4D_D5_p0_smoke_20261209-1536.log` | FINAL | 2 ms smoke run (first) | `Results/Logs/S4D_D5_p0_smoke_20261209-1536.log` |
| `logs/03_FINAL_S4D_D5_p0_smoke_20261209-1538.log` | FINAL | 2 ms smoke run (second) | `Results/Logs/S4D_D5_p0_smoke_20261209-1538.log` |
| `results/01_FINAL_D5_p1_230_full.net` | FINAL | Netlist of the run (input, for reading the conditions) | `Simulation/S4_System/D/D5_p1_230_full.net` |
| `results/02_FINAL_run_state_D.json` | FINAL | Runner state: all Phase D cases, status, timings | `Simulation/S4_System/D/run_state_D.json` |
| `results/03_FINAL_PROGRESS_FINAL.md` | FINAL | Project checkpoint file incl. the D5 result summary (16:35) | `PROGRESS_FINAL.md` |
