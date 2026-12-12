# 06 — Practical exercises

Every exercise uses saved results: **no exercise needs a new simulation**, except the optional parts marked *(run)*.
"P1" = folder number in the Phase 1 package `01_Results_and_Graphs`. Recorded values come from the logs; see section 05.

---
### Ex 1 — Inspect the integrated system (P1 01)
- **Objective:** find every stage in the final netlist and name its controller.
- **File:** `Simulation/S4_System/D/D5_p1_230_full.net`, plus `Hardware/Outputs/SDR240_schematic.pdf`.
- **Steps:**
  1. Open the netlist in LTspice. Find the 4 comment headers (lines 5, 75, 172, 175).
  2. Ctrl+F `X§UP`, `XU1`, `X2`, `X1`, `XS`: write down the model of each (LT1248, L6599A, LT1431, PC817, C4SEC).
  3. Find `Lr`, `Lp`, `Cr`, `K1`, `Ls1`, `Ls2` and note their values.
  4. Find the load `RL` and `.param RL=2.4`.
- **Expected:** Lr 65 µH, Lp 320 µH, Cr 39 nF, Cbulk 180 µF, Lboost 700 µH, RL 2.4 Ω.
- **Common mistakes:**
  - Calling `SDR240_full_system.asc` the final model. It is the Phase 1 drawing.
  - Missing that node 0 is the bus minus in D5.

### Ex 2 — Read the D5 results (P1 01)
- **Objective:** quote the final numbers from the log and explain their windows.
- **File:** `Simulation/S4_System/D/D5_p1_230_full.log`.
- **Steps:**
  1. Open the log.
  2. Find `vo`, `vo_pp`, `io`, `pin`, `po`, `pf`, `eta`, `fsw`, `vbus_avg`, and the THD line.
  3. Find the `FROM 0.08 TO 0.12` part of each line.
- **Expected:**
  - Vo 23.997 V, ripple 27.98 mV, Io 9.986 A;
  - Pin 257.0 W, Po 239.3 W, PF 0.9931, η 93.13 %;
  - fsw 100.5 kHz, bus 399.7 V, THD 5.215 %.
- **Common mistakes:**
  - Treating `t_bus380 FAIL'ed` as an error. It fails only because the run is pre-charged.
  - Quoting `t_reg` (53.8 µs) as a start-up time.

### Ex 3 — Integrated waveforms (P1 01)
- **Objective:** rebuild `D5_p1_230_full__integrated_full_load_230V.png` in LTspice.
- **File:** `Simulation/S4_System/D/D5_p1_230_full.raw` (1.46 GB: open it before you need it).
- **Steps:** add 5 panes: `V(BUS)`, `I(Lsrc)`, `V(VAOUT)`, `V(LINE)`, `V(OUT)-V(SGND)`. Then set the x axis to 80–120 ms.
- **Expected:** the bus has a 100 Hz ripple between ≈387 and 407 V; `I(Lsrc)` is sinusoidal and in phase with the line; Vout is ≈24.0 V.
- **Common mistakes:**
  - Looking for `V(N)`: it does not exist (the neutral is `NEUT`).
  - Looking for the PFC gate: it is not saved.

### Ex 4 — The PFC stage (P1 04)
- **Objective:** show the final PFC operating at 230 V / 250 W.
- **Files:** `Simulation/S2_PFC/B/B_REG_T01c2.raw` + `.log` + `.net`.
- **Steps:**
  1. Panes `V(BUS,PGND)`, `I(Lsrc)`, `V(L)`, `V(VAOUT,PGND)`.
  2. x axis 160–240 ms.
  3. Ctrl+click `I(Lsrc)` → RMS.
  4. Compare with `iin_rms` in the log.
- **Expected:** Iin rms 1.1247 A (log); Vbus avg 400.15 V; Pload 250.0 W.
- **Common mistakes:**
  - Expecting data before 80 ms: the RAW starts at `tm0`.
  - Using `V(BUS)` without `-V(PGND)` in the B benches.

### Ex 5 — Bus voltage and input current (P1 04, 05)
- **Objective:** read bus ripple and input current peak by cursor.
- **Files:** B_REG RAW (as Ex 4); `B_T02c_c1.raw` for start-up.
- **Steps:**
  1. Put cursors on the max and min of `V(BUS,PGND)` in 160–240 ms.
  2. Put a cursor on the peak of `I(Lsrc)`.
  3. In B_T02c_c1, find when the bus first crosses 390 V.
- **Expected:**
  - Bus max 407.6 V, min 388.5 V; Iin peak 1.640 A;
  - start-up: t390 = 157.1 ms, which is 62.1 ms after `tcc` = 95 ms.
- **Common mistakes:** measuring outside the meas window, which gives different numbers from the log.

### Ex 6 — Power factor by hand (P1 01, 04)
- **Objective:** reproduce PF = P/(Vrms·Irms).
- **File:** D5 RAW or B_REG RAW.
- **Steps:**
  1. x axis on the meas window.
  2. Add the trace `V(L,NEUT)*I(Lsrc)` (D5) or `V(L)*I(Lsrc)` (B_REG), then Ctrl+click → AVG = P.
  3. Ctrl+click `V(L,NEUT)` and `I(Lsrc)` → RMS.
  4. PF = P / (Vrms × Irms).
- **Expected (D5):** 257.01 / (229.94 × 1.12545) = 0.9931.
- **Common mistakes:**
  - Using a window that is not a whole number of line cycles.
  - Using the cos φ of the fundamental only. That ignores distortion; the true PF includes it.

### Ex 7 — The LLC stage (P1 08, 09)
- **Objective:** show the L6599A LLC at full load: tank current, ZVS.
- **File:** `Simulation/S3_LLC/C/C2_a_full.raw` (411 MB).
- **Steps:**
  1. Panes `I(Lr)`, `V(SW)`, `V(GH)-V(SW)` and `V(GL)`.
  2. Zoom to about 20 µs near 45 ms.
  3. Zoom into one dead time: `V(SW)` must swing to the other rail before the next gate rises.
- **Expected:**
  - `ilr_pk` 3.63 A (whole run, including the start);
  - ZVS margins 200–219 ns (doc 15 §3.5, script result).
- **Common mistakes:**
  - Expecting a `.meas` value for ZVS: there is none.
  - Calling the Phase 1 S3a ZVS plots (ideal gate drive) final.

### Ex 8 — Output voltage, ripple and switching frequency (P1 09, 10)
- **Objective:** measure Vout, ripple and fsw yourself.
- **File:** C2_a_full RAW; optionally C2_b3_noload_169 (2.6 GB).
- **Steps:**
  1. x axis 40–50 ms.
  2. Ctrl+click `V(OUT)-V(SGND)` → AVG.
  3. Use cursors for p-p.
  4. Read the AVG of `V(xu1:fsw)`.
  5. Check fsw with cursors on 10 rising edges of `V(SW)`: f = 10/Δt.
- **Expected:**
  - C2_a_full: 23.997 V, 43.4 mVp-p, 100.88 kHz;
  - no load: 45.2 mVp-p, 123.3 kHz.
- **Common mistakes:**
  - Forgetting that `V(xu1:fsw)` is in kHz (the value is a voltage).
  - Including the soft-start part (fsw_start 238 kHz).

### Ex 9 — Load step (P1 11)
- **Objective:** read the overshoot and undershoot of the final light-load step.
- **File:** `Simulation/S3_LLC/C/C2_g6_step.raw` (2.68 GB).
- **Steps:**
  1. x axis 95–140 ms on `V(OUT)-V(RTNS)`.
  2. Cursor the minimum after 100 ms and the maximum after 130 ms.
  3. Compare with the log.
- **Expected:**
  - v_pre 24.0167 V;
  - v_up_min 24.0047 V (−12 mV); v_dn_max 24.0278 V (+11 mV);
  - settling ≈4 ms / ≈6 ms (read from the waveform; there is no `.meas` for it).
- **Common mistakes:**
  - Using the Phase 1 t10_step (behavioural) numbers as final.
  - Forgetting that the step is 0.1↔0.2 A, not 50↔100 %.

### Ex 10 — A protection test (P1 12, 13)
- **Objective:** explain overload trip, hiccup and the timing, live if wanted.
- **File:** `Simulation/S3_LLC/C/C4t_t1_ovl13.raw` (1 MB) + `.log`. *(Run: 2.5 s.)*
- **Steps:**
  1. Panes `V(xu1:dst)`, `V(xs:tmr)`, `V(DOK)`, `V(DELAY)`; x axis 0–8.5 s.
  2. Overload at 0.5 s: `VIP` 10→13 A.
  3. Timer ramps, then the controller stops at 3.62 s. It restarts at 4.65 s and trips again at 7.77 s.
  4. Compare `d_trip1`, `d_off1`, `d_trip2` in the log.
  5. *(Run)* Open the RunKit copy and run `py -3 run_kit.py 4_S3_LLC_L6599A C4t_t1_ovl13.net --clean`.
- **Expected:** d_trip1 3.119 s, d_off1 1.030 s, d_trip2 3.121 s; `t_run2` FAIL'ed (the run ends before the second restart).
- **Common mistakes:**
  - Mixing up this real-time-scale bench with C4_e2_cc12, whose timers are ×0.025.
  - Saying the dead short is protected by hiccup: it latches (C4_e2s, limitation D-SC).
