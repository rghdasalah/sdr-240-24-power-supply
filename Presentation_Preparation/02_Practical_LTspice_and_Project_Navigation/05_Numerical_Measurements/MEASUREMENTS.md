# 05 — Numerical measurements: how each number was obtained

Every `.meas` line below is copied verbatim from the bench netlist. Every value is copied from that bench's recorded `.log`; full lists are in `09_.../bench_digests/`.
Windows written as `{tm1}`, `{tstop}`, `{TST-TW}` are parameters:

| Bench | Window parameters | Measurement window |
|---|---|---|
| D5 | `.param N=6 tstop=N/fline tm1=(N-2)/fline` (fline = 50 Hz) | 80–120 ms (two line cycles) |
| B_REG | N = 12 | 160–240 ms |
| C2/C4 | `TST`, `TW` | `TST-TW` to `TST`; C2_a_full: 40–50 ms |

## 1. How to read a `.meas` result
- **After a run:** View > SPICE Output Log (Ctrl+L), or open the `.log` file in a text editor.
- **A result line:** `name: EXPRESSION=value FROM t1 TO t2`, for example `vo: AVG(V(OUT)-V(SGND))=23.9971340155 FROM 0.08 TO 0.12`.
- **`PARAM` results** are computed from other results, for example `pf: Pin/(Vin_rms*Iin_rms)=0.993125…`.
- **Stepped runs** (`.step`, e.g. S1_T01) print a table: `Measurement: iin_pk` and then one row per step.
- **Without rerunning:** with the waveform window of an existing RAW active, File > Execute .MEAS Script, and choose a file with `.meas` lines. The netlist itself works, because LTspice reads only the `.meas` lines. Results go to the output log.
  - This has **not** been tried in this project.
  - The recorded logs are the reference.
  - If you try it, do it only after the recorded `.log` is backed up (copies exist in `Results/Logs/` and `09_.../netlists_FINAL/`).

## 2. Final integrated results — D5_p1_230_full (230 VAC / 50 Hz, 2.4 Ω, window 80–120 ms)

| Quantity | Signals | `.meas` line (verbatim, window `FROM {tm1} TO {tstop}` unless shown) | Recorded value | Manual method in the viewer |
|---|---|---|---|---|
| Output voltage | `V(OUT)-V(SGND)` | `.meas TRAN Vo AVG V(OUT)-V(SGND)` | **23.9971 V** | x axis 80–120 ms, Ctrl+click the label → AVG |
| Output current | `V(OUT)`, `V(RTNS)` | `.meas TRAN Io AVG (V(OUT)-V(RTNS))/RL` | **9.9863 A** | plot `(V(OUT)-V(RTNS))/2.4`, AVG |
| Output ripple (p-p) | `V(OUT)-V(SGND)` | `.meas TRAN Vo_pp PP V(OUT)-V(SGND)` | **27.98 mV** | two cursors at max and min in 80–120 ms |
| Bus voltage | `V(BUS)` | `.meas TRAN Vbus_avg AVG V(BUS)` | **399.69 V** (max 406.88, min 387.01) | AVG of `V(BUS)` |
| Input voltage rms | `V(L,NEUT)` | `.meas TRAN Vin_rms RMS V(L,NEUT)` | 229.94 V | Ctrl+click → RMS |
| Input current rms | `I(Lsrc)` | `.meas TRAN Iin_rms RMS I(Lsrc)` | **1.12545 A** | Ctrl+click → RMS |
| Input power | `V(L,NEUT)*I(Lsrc)` | `.meas TRAN Pin AVG V(L,NEUT)*I(Lsrc) FROM {tm1} TO {tstop}` | **257.01 W** | plot the product, AVG |
| Output power | | `.meas TRAN Po AVG (V(OUT)-V(RTNS))*(V(OUT)-V(RTNS))/RL` | **239.34 W** | plot the expression, AVG |
| Power factor | | `.meas TRAN PF PARAM Pin/(Vin_rms*Iin_rms)` | **0.99313** | PF = P / (Vrms·Irms) from the three readings above |
| Efficiency (overall) | | `.meas TRAN eta PARAM Po/Pin` | **93.13 %** | Po / Pin |
| Efficiency LLC / front end+PFC | `V(BUS)*Id(Q1)` | `Pllc AVG V(BUS)*Id(Q1)`; `eta_llc PARAM Po/Pllc`; `eta_fe_pfc PARAM Pllc/Pin` | Pllc 248.88 W; 96.17 % / 96.83 % | |
| Input current THD | `I(Lsrc)` | `.four {fline} 40 2 I(Lsrc)` (50 Hz, 40 harmonics, last 2 periods) | **THD 5.215 %**, fundamental 1.589 A | View > FFT on `I(Lsrc)` (spectrum view; not the same number) |
| Input current peak | `I(Lsrc)` | `iin_pk` (MAX abs) | 1.638 A | cursor |
| Switching frequency | `V(xu1:fsw)` (kHz) | `.meas TRAN fsw AVG V(xu1:fsw)` | **100.50 kHz** (min 96.71, max 104.34: follows the 100 Hz bus ripple) | AVG of `V(xu1:fsw)`, or cursors on `V(SW)` edges |
| Resonant current peak | `I(Lr)` | `.meas TRAN ilr_pk MAX abs(I(Lr))` | 2.452 A | cursor on `I(Lr)` |
| Burst / latch / shut-down | `V(xu1:bur)`, `V(xu1:lat)`, `V(xu1:dst)` | `bur_max`, `.meas TRAN lat_max MAX V(xu1:lat) FROM 0 TO {tstop}`, `dst_max` | 0 / 0 / 0 (no burst, no latch, no shut-down) | |
| DC-OK | `V(DOK)-V(SGND)` | `.meas TRAN dok_min MIN V(DOK)-V(SGND)` | 12.00 V (DC-OK stays high) | |
| Stress | `V(PFC_SW)`, `V(SW)`, `V(OUT1,S1)`, `V(P)` | `vds_pfc_max MAX V(PFC_SW)`, `vds_llc_lo_max MAX V(SW)`, `vr_d1_max MAX V(OUT1,S1)`, `vcr_pp PP V(P)` | 409.6 V, 407.3 V (hi side 406.9 V), 50.15 V (D2 50.01 V), 205.1 V | |
| PFC reference health | `V(VREF)` | `vref_min MIN V(VREF)` | 7.493 V (the LT1248 reference is alive) | |
| Bias power | `I(Vcc)` etc. | `p_vcc_pfc`, `p_vcc_llc`, `p_vb_sec` | 0.176 / 0.100 / 0.024 W | |
| Bus reaches 380 V | `V(BUS)` | `.meas TRAN t_bus380 WHEN V(BUS)=380 RISE=1` | **FAIL'ed** (expected: the bus starts at 400 V by `.ic`, so it never *rises* through 380 V) | — |
| Output in regulation | `V(OUT,SGND)` | `.meas TRAN t_reg WHEN V(OUT,SGND)=23.76 RISE=1` | 53.8 µs (only shows the pre-charged start; **not** a start-up time) | — |

## 3. Quantities that come from other benches

| Quantity | Test (Phase 1 folder) | `.meas` line (verbatim) | Recorded value | Note |
|---|---|---|---|---|
| PFC alone: PF, THD, bus | B_REG_T01c2 (04) | `.meas TRAN PF PARAM Pin/(Vin_rms*Iin_rms)` (window 160–240 ms); `.four {fline} 40 4 I(Lsrc)` | PF 0.99319; THD 5.225 %; Vbus avg 400.15 V; Pload 250.0 W | input `V(L)` (neutral = node 0) |
| PFC start-up time | B_T02c_c1 (05) | `.meas TRAN t390 WHEN V(BUS,PGND)=390 RISE=1`; `.meas TRAN t_rise PARAM t390-tcc` | t_rise 62.1 ms from PFC bias on; inrush `iinrush_pk` 81.3 A (0–95 ms); Vbus_max 434.7 V | |
| PFC overshoot / undershoot on a load step | B_T03c_88 (06) | `vbus_min MIN V(BUS,PGND)`, `vbus_max MAX …` | 321.2 V / 421.5 V | 88 VAC, 60 Hz |
| Brown-out thresholds | B_T18b (07) | `.meas TRAN t_en_off WHEN V(ENS,PGND)=0.5 FALL=1` (and `t_en_on`, `t_ll_off`, `t_ll_on` on `V(EL,PGND)`) | enable off 0.351 s, on 0.648 s; bus min 291.1 V | |
| Inrush | S1_T01 (03) | `.meas TRAN Iin_pk MAX abs(I(Lsrc))` (4 steps) | step 3: 81.96 A (README: ibulk_pk 54.6 A) | stepped table |
| LLC alone: Vout, ripple, fsw, η | C2_a_full (09) | `.meas TRAN vo AVG V(OUT)-V(SGND) FROM {TST-TW} TO {TST}`; `vo_pp PP …`; `fsw AVG V(xu1:fsw)`; `eta PARAM pout/pbus` | 23.9971 V; 43.4 mV; 100.88 kHz; 96.15 % | bus 400 V + 9.55 V 100 Hz ripple |
| No-load ripple | C2_b3_noload_169 (10) | `vo_pp PP V(OUT)-V(SGND)` (50–150 ms) | 45.2 mV; fsw 123.3 kHz | |
| Load step 0.1↔0.2 A (overshoot/undershoot) | C2_g6_step (11) | `.meas TRAN v_pre AVG V(OUT)-V(RTNS) FROM 0.09 TO 0.1`; `v_up_min MIN … FROM 0.1 TO 0.13`; `v_dn_max MAX … FROM 0.13 TO 0.16` | 24.0167 → min 24.0047 (−12 mV) → max 24.0278 (+11 mV) | **Settling time has no `.meas` line.** The Phase 1 card gives ~4 ms / ~6 ms, read from the waveform. Manual: cursors where the trace re-enters a band |
| Load step 50↔100 % | t10_step (11, Phase 1 behavioural) | `.meas TRAN v_dip MIN V(OUT)-V(SGND) FROM 20m TO 35m`; `v_ovs MAX … FROM 35m TO 50m` | 23.842 V / 24.164 V | HIST |
| Hold-up | s4h_llc230 (15, Phase 1) | `.meas TRAN t_vo1 WHEN V(OUT)-V(SGND)=23.76 TD=0.035 FALL=1`; `.meas TRAN hold_1pct PARAM t_vo1-0.035` | 39.5 ms (bus 223.0 V at that moment); `t_dok`/`hold_dok` **FAIL'ed** (DC-OK did not fall inside the 75 ms run) | HIST: not repeated with the final model |
| OCP / overload trip | C4t_t1 (12) | `.meas TRAN t_stop1 WHEN V(xu1:dst)=0.5 RISE=1`; `t_ol1 WHEN V(xs:olb)=6 FALL=1`; `d_trip1 PARAM t_stop1-t_ol1` | 13 A: trip after 3.119 s; off 1.030 s; re-trip 3.121 s; `t_run2` FAIL'ed (run ends at 8.5 s) | real time scale |
| CC timer | C4t_t3 (12) | same names | 16 A: 2.040 s; off 1.059 s | |
| OVP | C4t_t4 (12) | `.meas TRAN v_trip2 FIND V(OUT1) WHEN V(xs:ovo)=6 RISE=2`; `d_off1` | 30.94 V; off 1.340 s | |
| DC-OK thresholds | C4t_t5 (12) | `.meas TRAN v_open FIND V(OUT1) WHEN V(xs:dkc)=6 FALL=1 TD=0.05`; `v_close … RISE=1 TD=0.05`; `.meas TRAN d_close PARAM t_close_o-t_close_c` | 21.56 V / 22.07 V; close delay 10.0 ms | |
| OVP at full load (opto open) | C4_e3b_ovp10 (13) | `vo1_max MAX V(OUT1)-V(SGND)`; `vo_max …` | vo_max 30.80 V in 70–80 ms; hiccup, `lat_max` 0 | |
| CC hiccup at 1.2 Ω | C4_e2_cc12 (13) | `vo AVG …` | 18.55 V in 120–130 ms (timers ×0.025) | |
| Dead short | C4_e2s_short (14) | `lat_max MAX V(xu1:lat)` | 1 (= L6599A latched; limitation D-SC); `ilr_pk` 38.4 A | |
| ZVS | C2_a_full (09) | **no `.meas` line**; from the script `Simulation/S3_LLC/C/zvs_C2.py <raw> <t0> <t1>` (reads `v(gh)`, `v(gl)`, `v(sw)`, `v(bus)`) | margins 214 / 219 / 208 / 200 ns; V_DS at turn-on ≈ −0.65 V (doc 15 §3.5, quoted in Phase 1 folder 09) | Manual: zoom to one dead time on `V(SW)`, `V(GH)-V(SW)`, `V(GL)`; the node must reach the rail before the next gate rises |

## 4. Measurements that are NOT available

- **Settling time:** no `.meas` line exists in any final bench.
- **Hold-up with the final L6599A model:** not simulated; only the Phase 1 run exists.
- **Cold start-up time of the integrated system:** not available (limitation I-D1).
- **ZVS:** no `.meas` line; it comes from a script result recorded in doc 15.
- **C4t_t3 / C4t_t4 / F2 FRA:** no RAW is kept, so the only evidence is the log.

## 5. SPICE Error Log: what the lines mean

| Kind | Example from this project | Meaning |
|---|---|---|
| Measurement result | `pf: Pin/(Vin_rms*Iin_rms)=0.99312522943` | Normal result |
| Failed measurement | `Measurement "t_bus380" FAIL'ed` (D5), `Measurement "t_run2" FAIL'ed` (C4t_t1), `"t_dok" FAIL'ed` (s4h) | The condition never happened inside the window. This is **not** a simulation error; read it with the test's intention (see the notes above) |
| Operating-point messages | `Direct Newton iteration failed to find operating point.` / `Starting Gmin stepping` / `Gmin stepping succeeded in finding the operating point.` (D5) | Information: the first method failed, the second succeeded; the run is valid |
| Run information | `Total elapsed time: 2073.937 seconds.`, `Files loaded: …` | Lists every model file used: useful to prove which models were used |
| Warnings | none of the form "Warning" in the D5 log | Warnings (e.g. tolerance relaxed) would let the run finish with reduced accuracy |
| Errors | Phase 1 folder 02 logs: no operating point found; "time step too small" | The run stopped or produced no useful data |
