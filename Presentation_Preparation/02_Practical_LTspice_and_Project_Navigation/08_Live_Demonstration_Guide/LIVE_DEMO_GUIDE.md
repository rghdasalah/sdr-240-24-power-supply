# 08 — Live demonstration guide

## Before the session (10 min)

1. Open LTspice 26.1.1.
2. Open these files and leave them open:
   - `D5_p1_230_full.net`;
   - `D5_p1_230_full.raw` (slow: 1.46 GB);
   - `D5_p1_230_full.log` in a text editor;
   - `B_REG_T01c2.raw`;
   - `C2_a_full.raw`.
3. Open `Hardware/Outputs/SDR240_schematic.pdf` and `Simulation/Schematics/SDR240_full_system.asc`.
4. Open the RunKit folder `RunKits\4_S3_LLC_L6599A` in Explorer. Or use `03_.../RunKits_copy/` from this package (not yet run from there).
5. Close everything else: memory is the limit.

Base path: `C:\Users\pc\Desktop\SDR-240-24-Project\` = `<ROOT>`.

## A. Answers from saved results (no simulation)

| Question | Shortest action sequence | Say |
|---|---|---|
| "Show me the complete circuit" | 1. KiCad PDF (`Hardware/Outputs/SDR240_schematic.pdf`) for the final hardware. 2. `SDR240_full_system.asc` (or `fs_overview.png`) for the stage structure. 3. The D5 netlist window: point at the section headers (lines 5, 75, 172, 175) | "The final simulated model is this netlist; the one-sheet drawing shows the same stages in the Phase 1 model" |
| "Show the final integrated simulation" | D5 netlist window → scroll to the end: `.tran 0 {tstop} 0 40n`, `.param N=6`, `.ic`, `.include …merged.nodeset` → switch to the D5 waveform window | "230 VAC / 50 Hz, 2.4 Ω (10 A), 120 ms, measurements over the last two line cycles; pre-charged because of I-D1" |
| "Show the output voltage" | D5 RAW → add `V(OUT)-V(SGND)` → x axis 80–120 ms → Ctrl+click the label (AVG) | "23.997 V average; the log gives the same: `vo` = 23.9971 V" |
| "How did you measure the output ripple?" | D5 netlist: Ctrl+F `Vo_pp` → `.meas TRAN Vo_pp PP V(OUT)-V(SGND) FROM {tm1} TO {tstop}` → log value 27.98 mV → in the RAW, two cursors at max/min within 80–120 ms | "Peak-to-peak over two full line cycles, so it includes the 100 Hz and the switching ripple; LLC-only bench C2_a_full: 43.4 mV" |
| "PFC performance" | B_REG RAW: panes `V(BUS,PGND)`, `I(Lsrc)`, `V(L)`; x axis 160–240 ms. Log: PF 0.99319, THD 5.225 % | "Same numbers in the integrated run: PF 0.9931, THD 5.215 %, bus 399.7 V" |
| "How did you calculate the power factor?" | D5 netlist: lines 181–184 (`Pin AVG V(L,NEUT)*I(Lsrc)`, `Vin_rms RMS`, `Iin_rms RMS`, `PF PARAM Pin/(Vin_rms*Iin_rms)`) | "True PF: real power over apparent power, over two line cycles: 257.01 / (229.94 × 1.1254) = 0.993" |
| "Switching frequency?" | D5 or C2_a_full RAW → add `V(xu1:fsw)` (kHz) → AVG over the window. Or zoom `V(SW)` to 10 periods and use cursors (1/Δt shown) | "100.5 kHz average in D5 (96.7–104.3 kHz with the bus ripple); 100.9 kHz in C2_a_full" |
| "Load-step response?" | C2_g6_step RAW (2.68 GB, open before) → `V(OUT)-V(RTNS)`, x axis 95–140 ms; log `v_up_min`, `v_dn_max` | "0.1→0.2 A: −12 mV; back: +11 mV; settles in ≈4/6 ms. Settling was read from the waveform, there is no `.meas` for it" |
| "How does the protection work?" | `C4_secprot.sub` (text) + C4t_t1 RAW: `V(xu1:dst)`, `V(xs:tmr)`, `V(DOK)`; log d_trip1 3.119 s, d_off1 1.030 s | "Overload → timer → controller stop → 1 s off → restart (hiccup); OVP trips at 30.94 V (C4t_t4); a dead short latches (limitation D-SC)" |
| "Where are the original results?" | Explorer: `<ROOT>\Simulation\S4_System\D\` (D5 `.net/.log/.raw`); `<ROOT>\Results\Logs\` (timestamped copies); `<ROOT>\Results\Waveforms\` (PNGs) | "Every number comes from a `.meas` line in the netlist and is recorded in the log next to it" |

## B. Demos that need a run

| Question | What to run | Time | Notes |
|---|---|---|---|
| "Can you run this simulation now?" — integrated | `<ROOT>\Simulation\S4_System\D\D5_p0_smoke.net` (File > Open → Run) | ≈1 min | Shows the full integrated netlist loads, solves the operating point and switches. Its numbers are a 2 ms transient — **do not quote them**. Running it in place overwrites its log/RAW (backups exist). The full D5 takes 35 min: offer to open the saved RAW instead |
| — protection (best live demo) | RunKit: `py -3 run_kit.py 4_S3_LLC_L6599A C4t_t1_ovl13.net` (or open the `.net` and Run) | 3 s | Plot `V(xu1:dst)`, `V(xs:tmr)`; compare with the log values |
| — inrush | RunKit 1: `S1_T01_Inrush.asc` | 12–25 s | 4 stepped cases; case 3 = 230 V peak |
| — LLC full load | RunKit 4: `C2_a_full.net` | ≈3.5 min | Start it while you talk; expected 23.997 V, 43 mVp-p, 100.9 kHz |
| — L6599A model sanity | `<ROOT>\Simulation\S3_LLC\C\C1_U1a.net` | 0.7 s | `fsw_int` 59.10 kHz |

If a run fails live: stop it (toolbar Stop), open the saved RAW and the log, and explain using 07 TROUBLESHOOTING.

---
## CHEAT SHEET (print this)

| Topic | Value | Source |
|---|---|---|
| Final model | `Simulation/S4_System/D/D5_p1_230_full.net` (no `.asc`) | |
| Conditions | 230 VAC 50 Hz, RL 2.4 Ω, pre-charged, `.tran 0 120m 0 40n`, window 80–120 ms | D5 net |
| Vout / Io | 23.997 V / 9.986 A | D5 log |
| Ripple | 27.98 mVp-p (D5); 43.4 mV (C2_a_full); 45.2 mV no load | logs |
| Bus | 399.7 V avg (387.0–406.9) | D5 log |
| Pin / Po / η | 257.0 W / 239.3 W / 93.13 % | D5 log |
| PF / THD / Iin rms | 0.9931 / 5.215 % / 1.125 A | D5 log |
| fsw | 100.5 kHz (`V(xu1:fsw)`) | D5 log |
| I(Lr) peak | 2.45 A | D5 log |
| PFC start-up | 62.1 ms from bias on to 390 V; inrush 81.3 A | B_T02c_c1 |
| Load step | −12 / +11 mV (0.1↔0.2 A) | C2_g6 |
| Overload / CC | trip 3.12 s (13 A), 2.04 s (16 A); off 1.03–1.06 s | C4t_t1/t3 |
| OVP | 30.94 V, off 1.34 s | C4t_t4 |
| DC-OK | opens 21.56 V, closes 22.07 V, 10 ms delay | C4t_t5 |
| ZVS | 200–219 ns margin (script, doc 15 §3.5) | C2_a_full |
| Hold-up | 39.5 ms (Phase 1 model only) | s4h_llc230 |
| Limitations | I-D1 cold start; D-SC dead short latches; L-S4-1 Phase 1 sheet | 07 |
| Key nodes | `V(BUS)`, `I(Lsrc)`, `V(L,NEUT)`, `V(OUT)-V(SGND)`, `V(xu1:fsw)`, `I(Lr)`, `V(SW)`, `V(DOK)` | D5 `.save` |
| Shortcuts | Run Alt+R · Stop Alt+S · Log Ctrl+L · Zoom fit Space · Autorange Ctrl+Y · Search Ctrl+F · AVG/RMS = Ctrl+click label | LTspice 26 |
