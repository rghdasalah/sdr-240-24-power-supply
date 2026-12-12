# 04 — Waveform viewer and graph extraction

## 0. How the existing figures were made (be precise about this)

- **The PNG figures.** The figures in `Results/Waveforms/` and in the Phase 1 package were **not** exported from the LTspice GUI. They were drawn by `Simulation/Tools/export_waveforms.py` (copy in `09_.../scripts_reference_only/`).
  - The script reads each RAW directly with numpy and plots a **min/max envelope** of 1500 time buckets with matplotlib.
  - It plots the **whole time span stored in the RAW**.
  - The traces it uses are defined at the top of the script:

| Signal group | Traces (exactly as in the script) | Used for |
|---|---|---|
| `PFC` | `V(bus)-V(pgnd)`, `I(Lsrc)`, `V(l)-V(n)`, `V(vaout)-V(pgnd)` | all B benches |
| `LLC` | `V(out)-V(sgnd)`, `I(Lr)`, `V(isen)`, `V(bus)` | C2 benches |
| `LLC_P` | `V(out)-V(sgnd)`, `I(Lr)`, `V(isen)`, `V(delay)` | C4 benches |
| `SYS_D` | `V(bus)`, `I(Lsrc)`, `V(vaout)`, `V(line)`, `V(out)-V(sgnd)` | D2, D5 |

- **Missing nodes.** If one node of a difference is not in the RAW, the script plots only the first node.
  - Example: the D5 RAW has no `V(N)` node; its line node is `NEUT`.
  - That is why D5 uses `SYS_D` without differences, and node 0 there is the bus minus.
- **Plot files.** There are **no `.plt` plot-settings files** in the project. Every LTspice layout below has to be built by hand. If you keep one, save it under `Presentation_Preparation/` (Plot Settings > Save Plot Settings).
- **GUI screenshots.** `LTspice_GUI_screenshots_PHASE1/wf_*.png` are LTspice waveform-window screenshots used in the Phase 1 deck. They show Phase 1 runs: s1 inrush, s2, s3a, s3b load step, s3c protections, s4 cascade/hold-up.
- **Targets.** `target_figures_from_Phase1/` holds the PNGs to compare against when you rebuild a plot in LTspice.

## 1. Recipes for the representative graphs (open the RAW, add these traces, one pane each)

Pane = one plot pane per row (right-click the plot > Add Plot Pane, then drag trace labels into it).
"Span" is the time stored in the RAW. Time axis: the whole span unless a zoom is given.

| Graph (target PNG) | Test / Phase 1 folder | RAW (original path, size) | Panes (top → bottom) | Span | Useful zooms |
|---|---|---|---|---|---|
| `D5_p1_230_full__integrated_full_load_230V.png` | D5 / 01 | `Simulation/S4_System/D/D5_p1_230_full.raw` (1458 MB) | `V(BUS)` · `I(Lsrc)` · `V(VAOUT)` · `V(LINE)` · `V(OUT)-V(SGND)` | 0–120 ms | measurement window 80–120 ms; 2 line cycles = 40 ms |
| `D2_d1_230_full__integrated_cold_start_PFC_not_started.png` | D2 / 02 | `Simulation/S4_System/D/D2_d1_230_full.raw` (396 MB) | same 5 as D5 | 0–120 ms | whole span (bus stays at line peak) |
| `B_REG_T01c2__PFC_230V_250W_steady_final.png` | B_REG / 04 | `Simulation/S2_PFC/B/B_REG_T01c2.raw` (693 MB) | `V(BUS,PGND)` · `I(Lsrc)` · `V(L)` · `V(VAOUT,PGND)` | 80–240 ms (saved from `tm0`) | 160–240 ms = meas window; 20 ms = one cycle |
| `B_T02c_c1__PFC_startup_230V_final_B1b.png` | B_T02c_c1 / 05 | `Simulation/S2_PFC/B/B_T02c_c1.raw` (503 MB) | as B_REG | 0–345 ms | `ton`=45 ms line on (inrush); `tcc`=95 ms PFC bias on, soft start; `tload`=245 ms load on (from `.param ton=(2+0.25)/fline tcc=ton+50m tload=tcc+150m`) |
| `B_T03c_88__PFC_loadstep_88V_final.png` | B_T03c_88 / 06 | `Simulation/S2_PFC/B/B_T03c_88.raw` (1261 MB) | as B_REG | from `tstep-2/fline` = 100 ms to 667 ms | step at 133 ms (`tstep=8/fline`, 60 Hz) |
| `B_T18b__AC_brownout_final.png` | B_T18b / 07 | `Simulation/S2_PFC/B/B_T18b_brownout.raw` (2048 MB) | as B_REG (+ `V(ENS,PGND)`, `V(EL,PGND)` from its `.meas`) | 0–0.95 s | 0.35 s enable off, 0.65–0.79 s back on |
| `C2_a_full__L6599A_LLC_400V_10A.png` | C2_a_full / 09 | `Simulation/S3_LLC/C/C2_a_full.raw` (411 MB) | `V(OUT)-V(SGND)` · `I(Lr)` · `V(ISEN)` · `V(BUS)` | 0–50 ms | 40–50 ms meas window; 10 µs ≈ 1 switching period |
| `C2_b3_noload_169__…PASS.png` | C2_b3 / 10 | `Simulation/S3_LLC/C/C2_b3_noload_169.raw` (2600 MB) | as C2 | 0–150 ms | 50–150 ms meas window (burst) |
| `C2_g6_step__light_load_step_0p1_0p2A.png` | C2_g6 / 11 | `Simulation/S3_LLC/C/C2_g6_step.raw` (2680 MB) | as C2 | 0–160 ms | 95–140 ms around the steps at 100 ms and 130 ms |
| `C4_p0_full__…with_protection_10A.png` | C4_p0 / 13 | `Simulation/S3_LLC/C/C4_p0_full.raw` (605 MB) | `V(OUT)-V(SGND)` · `I(Lr)` · `V(ISEN)` · `V(DELAY)` | 0–50 ms | 40–50 ms |
| `C4_e3b_ovp10__opto_open_OVP_hiccup.png` | C4_e3b / 13 | `Simulation/S3_LLC/C/C4_e3b_ovp10.raw` (816 MB) | as C4_p0 | 0–80 ms | from 20 ms (LED opened) |
| `C4_e2_cc12__…TIMESCALED.png` | C4_e2_cc12 / 13 | `Simulation/S3_LLC/C/C4_e2_cc12.raw` (1773 MB) | as C4_p0 | 0–130 ms | from 20 ms (overload on); timers ×0.025 |
| `C4_e2s_short__dead_short_LATCH_limitation.png` | C4_e2s / 14 | `Simulation/S3_LLC/C/C4_e2s_short.raw` (851 MB) | as C4_p0 | 0–130 ms | 19–25 ms (short at 20 ms) |
| (no PNG in Phase 1 figures) protection timing | C4t_t1 / 12 | `Simulation/S3_LLC/C/C4t_t1_ovl13.raw` (1 MB) | `V(xu1:dst)` · `V(xs:tmr)` · `V(DOK)` · `V(DELAY)` | 0–8.5 s | whole span; these signals are the ones used by its `.meas` lines |

Exact RAW sizes for every RAW in the project: `01_Project_Structure_and_File_Map/RAW_FILES_INDEX.csv`.
Not kept: there are no RAWs for `C4t_t3`, `C4t_t4` or the F2 FRA runs. Show their logs instead.

## 2. Viewer how-tos (LTspice 26)

| Task | How |
|---|---|
| Plot a node voltage | Plot Settings > Visible Traces (or right-click the plot > Add Trace) and pick `V(BUS)`. With the schematic open: click a wire. |
| Differential voltage | Type the expression in Add Trace: `V(OUT)-V(SGND)` or `V(OUT,SGND)`. On a schematic: click one node and drag to the other. |
| Current | Pick `I(Lsrc)`, `I(Lr)`, `Id(Q1)`. On a schematic: click the part body. |
| Power | Expression, e.g. `V(L,NEUT)*I(Lsrc)`. On a schematic: Alt+click the part body. |
| Add a pane | Right-click the plot area > Add Plot Pane. Drag a trace label into it (Ctrl while releasing copies it). |
| Zoom | Drag a box. Zoom back / Zoom to fit (Space) / Autorange (Ctrl+Y) from the toolbar. The box size shows on the status bar. |
| Set the time axis exactly | Move the mouse below the x axis until it turns into a ruler, left-click, and type left/right limits (e.g. 80m to 120m). |
| Cursors | Left-click a trace label to attach cursor 1; right-click the label > Attached Cursor > 1st & 2nd. The readout window gives both values and the difference (Δt is also shown as 1/Δt = frequency). |
| Average / RMS over the view | Zoom to the window, then Ctrl+left-click the trace label. A box shows AVG and RMS of the visible part. |
| Switching frequency | (a) Plot `V(xu1:fsw)`: this L6599A macro node holds the oscillator frequency in kHz as a voltage. (b) Zoom `V(SW)` to about 5 periods (≈50 µs); put cursors on two rising edges N periods apart; f = N/Δt. |
| Ripple | Plot `V(OUT)-V(SGND)`, set the x axis to the measurement window (D5: 80–120 ms; C2: 40–50 ms). Read max − min with two cursors, or use the recorded `vo_pp`. |
| Start-up | Whole span of `V(BUS,PGND)` and `V(SS)`/`V(SSP)` in B_T02c_c1; inrush in S1_T01 (`I(Lsrc)`, case 3). |
| Load step | C2_g6: x axis 95–140 ms on `V(OUT)-V(SGND)`. Phase 1 t10_step: 15–50 ms (step at 20 ms, back at 35 ms). |
| FFT / THD | View > FFT on `I(Lsrc)` over an integer number of line cycles. The recorded THD is from `.four`, see section 05. |
| Export data | With the waveform window active: File > Export (ASCII text of the shown traces). |
| Export an image | Right-click > Copy Image to Clipboard (bitmap), or Tools > Write image to .emf file. Save to `Presentation_Preparation/`, never to `Simulation/`. |
| Large RAW | Ctrl+mouse wheel zoom works on a bitmap preview and is fast. Do **not** convert an original RAW to Fast Access: it rewrites the file. |

## 3. Why some traces are missing

- **D5 saves only a list.** D5 saves only the signals in its `.save` line (see 02, section B). For example, there is no PFC gate voltage and no `V(N)`.
- **Phase B saves from `tm0`.** The B benches save from `tm0` onwards (the third `.tran` argument), so the first 80 ms of B_REG are not in the RAW.
- **Internal nodes.** Names with a colon are inside a subcircuit: `xu1:` is the L6599A macro and `xs:` is the protection board. They exist only if listed in the bench's `.save` line. Every final B, C and D bench has a `.save` line: open the netlist and read it to know what is in the RAW (e.g. C2/C4 save `V(SW) V(GH) V(GL) V(P) V(xu1:fsw) I(Lr)`; B_REG saves `V(GATE) V(SS) V(CAOUT)`).
