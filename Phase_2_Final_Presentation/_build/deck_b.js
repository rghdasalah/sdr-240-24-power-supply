// deck_b.js - sections 6-11: live demos, decisions, physical components, PCB/manufacturing, enclosure, status
module.exports = function (pres, L, FIG) {
  const C = L.COL;
  const SIM = "Actual LTspice Simulation Result (re-plotted from RAW)";
  const DEMO = "Actual LTspice Schematic (wired demo copy)";
  const mono = (s, t, x, y, w, h, fs = 12.5) => s.addText(t, { x, y, w, h, fontFace: "Consolas", fontSize: fs, color: C.ink, fill: { color: C.tint }, margin: 0.08, valign: "middle", isTextBox: true });
  const conceptPill = (s, x, y, t = "Simplified Conceptual Illustration") => L.tag(s, x, y, t.toUpperCase(), C.amber, { fs: 9, h: 0.26 });
  const verdict = (t) => ({ t, b: true, c: t.startsWith("PASS") || t.startsWith("DONE") || t.startsWith("YES") ? C.green : t.startsWith("NO") || t.startsWith("NOT") ? C.red : C.amber });

  // ======================= 6. LIVE DEMONSTRATIONS =======================
  L.section = "6 · Live LTspice demonstrations"; pres.addSection({ title: L.section });
  {
    const s = L.newSlide("Live demonstrations: four prepared LTspice cases", { kicker: "Live LTspice demonstrations", src: "Phase_2_Final_Presentation/Live_Demo_Files/ and Live_Demo_Verification.md", notes:
      "Four demos, in order of run time. Demos 1 and 2 run in a few seconds, so they are run live. Demo 3 takes about 10 minutes: start it at the beginning of the demo block, or open the saved fallback result. Demo 4, the integrated system, takes 35 to 50 minutes, so only its saved validation result is opened; say this clearly, it is not a live run. " +
      "All demo schematics are wired copies made for the presentation; their netlists were checked against the original benches with the LTspice netlister, and demos 1–3 were executed on 2026-12-10 with the expected results." });
    L.table(s, ["#", "Demo", "File (in Live_Demo_Files/)", "Run time", "Mode"], [
      ["1", "Overload 13 A → 3 s trip → restart", "01_Overload_Protection_13A/SDR240_Demo1_Overload_13A.asc", "≈ 2–10 s", { t: "LIVE", b: true, c: C.green }],
      ["2", "Over-voltage → 30.9 V trip → hiccup", "02_Overvoltage_Protection/SDR240_Demo2_OVP.asc", "≈ 2–5 s", { t: "LIVE", b: true, c: C.green }],
      ["3", "LLC stage 400 V / 10 A, L6599A + protection board", "03_LLC_Stage_400V_10A/SDR240_Demo3_LLC_400V_10A.asc", "≈ 10 min", { t: "LIVE or FALLBACK", b: true, c: C.amber }],
      ["4", "Integrated system, 230 VAC full load", "04_Integrated_System_230VAC/SDR240_Final_Integrated_System.asc", "35–50 min", { t: "SAVED RESULT ONLY", b: true, c: C.red }],
    ], 0.5, 1.3, 12.35, [0.45, 4.0, 5.4, 1.15, 1.35], { fontSize: 12.5, rowH: 0.62 });
    s.addText("Navigation from the project root", { x: 0.5, y: 4.55, w: 6, h: 0.35, fontSize: 15, bold: true, color: C.teal, margin: 0, isTextBox: true });
    mono(s, "SDR-240-24-Project\\Phase_2_Final_Presentation\\Live_Demo_Files\\<demo folder>\\<file>.asc", 0.5, 4.95, 12.35, 0.45, 13);
    L.text(s, ["LTspice → **File › Open** → the .asc above → **Run** (toolbar) · results: **View › SPICE Error Log** (.meas values)",
      "A saved plot setup (.plt, same name) is provided; traces can also be added with the probe — node names on each demo slide",
      "Each folder has **fallback_run_2026-12-10/** with the rehearsal result (_fallback.raw / .log); open it with File › Open if a run is slow"], 0.5, 5.5, 12.35, 1.4, { fontSize: 13 });
  }
  const demo = (o) => {
    const s = L.newSlide(o.title, { kicker: "Live demo " + o.n, src: o.src, notes: o.notes });
    L.fig(s, FIG(o.isec || "05_Live_Demonstrations", o.img), 0.5, 1.2, 6.9, 5.75, o.cls || DEMO, o.cap, { border: true, capH: 0.55 });
    s.addText("Objective", { x: 7.65, y: 1.2, w: 5.2, h: 0.3, fontSize: 13.5, bold: true, color: C.teal, margin: 0, isTextBox: true });
    s.addText(o.obj, { x: 7.65, y: 1.5, w: 5.2, h: 0.62, fontSize: 12.5, color: C.ink, margin: 0, valign: "top", isTextBox: true });
    s.addText("File", { x: 7.65, y: 2.15, w: 5.2, h: 0.3, fontSize: 13.5, bold: true, color: C.teal, margin: 0, isTextBox: true });
    mono(s, o.file, 7.65, 2.45, 5.2, 0.62, 10.5);
    s.addText("Steps", { x: 7.65, y: 3.15, w: 5.2, h: 0.3, fontSize: 13.5, bold: true, color: C.teal, margin: 0, isTextBox: true });
    const runs = [];
    o.steps.forEach((t, i) => { const r = L.runs((i + 1) + ".  " + t, { fontSize: 12, color: C.ink }); r[r.length - 1].options.breakLine = i < o.steps.length - 1; r[0].options.paraSpaceAfter = 3; runs.push(...r); });
    s.addText(runs, { x: 7.65, y: 3.45, w: 5.2, h: 2.15, margin: 0, valign: "top", isTextBox: true });
    s.addText("Plot these nodes", { x: 7.65, y: 5.62, w: 5.2, h: 0.3, fontSize: 13.5, bold: true, color: C.teal, margin: 0, isTextBox: true });
    mono(s, o.nodes, 7.65, 5.92, 5.2, 0.95, 10.5);
    return s;
  };
  const demoRes = (o) => {
    const s = L.newSlide(o.title, { kicker: "Live demo " + o.n + " · expected result", src: o.src, notes: o.notes });
    L.fig(s, FIG(o.sec, o.img), 0.5, 1.2, 7.4, 5.0, o.cls || SIM, o.cap, { capH: 0.55 });
    L.table(s, ["Measurement (.meas)", "Expected", "Rehearsal 2026-12-10"], o.rows, 8.1, 1.2, 4.75, [1.85, 1.35, 1.55], { fontSize: 11.5, rowH: 0.4 });
    L.box(s, 8.1, o.fy || 4.6, 4.75, 1.3, C.amber2, C.amber);
    L.text(s, o.fallback, 8.2, (o.fy || 4.6) + 0.05, 4.55, 1.2, { fontSize: 12 });
    if (o.foot) s.addText(o.foot, { x: 0.5, y: 6.35, w: 12.35, h: 0.55, fontSize: 12, color: C.muted, margin: 0, valign: "top", isTextBox: true });
    return s;
  };
  demo({ n: 1, title: "Demo 1 — overload: 13 A for 3 s, shutdown, automatic restart", img: "SDR240_Demo1_Overload_13A_schematic_full.png",
    cap: "Wired copy of the C4t overload bench: L6599A, fault opto, protection board, 13 A load step (netlist-equivalent, 27/27 elements)",
    obj: "Show that the real protection board waits ≈ 3 s at 13 A, stops the LLC through DELAY and restarts it.",
    file: "Live_Demo_Files\\01_Overload_Protection_13A\\SDR240_Demo1_Overload_13A.asc",
    steps: ["Open the .asc in LTspice and press **Run** (8.5 s simulated, a few seconds real time)", "Plot the nodes below (or the saved .plt loads them)", "Open **View › SPICE Error Log** and read d_trip1, d_off1, d_trip2", "Point at timer ramp → DELAY > 3.5 V → stop → restart"],
    nodes: "V(rtns)/3m      load current (A)\nV(xs:tmr)       overload timer\nV(delay)  V(xu1:run)   DELAY pin, run state",
    src: "Live_Demo_Files/01_Overload_Protection_13A (Equivalence_Report.md)",
    notes: "Steps: File › Open the demo 1 schematic, Run. It finishes in seconds. Plot V(rtns)/3m, which is the shunt voltage divided by 3 mΩ, so the load current. Then the timer and DELAY. Read the .meas values in the error log: trip after 3.12 s, off 1.03 s, second trip 3.12 s. Fallback if LTspice misbehaves: open fallback_run_2026-12-10/SDR240_Demo1_Overload_13A_fallback.raw — this is the rehearsal result from 2026-12-10, say so." });
  demoRes({ n: 1, title: "Demo 1 — expected result: trip at 3.12 s, off 1.03 s, second trip", sec: "02_Protection", img: "overload_13A_timer_C4t_t1.png",
    cap: "Reference: original C4t t1 bench result (same circuit as the demo copy)",
    rows: [["d_trip1", "3.119 s", "3.1193 s"], ["d_off1", "1.030 s", "1.0301 s"], ["d_trip2", "3.121 s", "3.1212 s"], ["vref (LT1004)", "2.500 V", "2.5002 V"], ["run time", "seconds", "2.3 s (batch)"]],
    fallback: "**Fallback:** fallback_run_2026-12-10/ SDR240_Demo1_Overload_13A_fallback.raw (+ .log). This is the saved rehearsal run — present it as such, not as a new live run.",
    src: "Results/Logs/S3C_C4t_t1_*; Live_Demo_Files/01_*/fallback_run_2026-12-10/*.log",
    notes: "Compare the live numbers with the table: they should match to the millisecond because the circuit and the solver settings are identical. If anything differs, say that the reference is the saved result." });
  demo({ n: 2, title: "Demo 2 — over-voltage: trip at 30.9 V and hiccup restart", img: "SDR240_Demo2_OVP_schematic_full.png",
    cap: "Wired copy of the C4t OVP bench: a behavioural source pushes the output up while the L6599A runs (feedback-failure emulation); netlist-equivalent, 26/26 elements",
    obj: "Show the independent OVP comparator tripping inside 29–33 V and the DELAY hiccup restart.",
    file: "Live_Demo_Files\\02_Overvoltage_Protection\\SDR240_Demo2_OVP.asc",
    steps: ["Open the .asc and press **Run** (5 s simulated, a few seconds real time)", "Plot the nodes below", "Error log: v_trip2 (trip voltage), d_off1 (off time), vdel_max", "Point at the comparator output and DELAY crossing 3.5 V"],
    nodes: "V(out1)         output at the sense point\nV(xs:ovo)       OVP comparator output\nV(delay)  V(xu1:run)",
    src: "Live_Demo_Files/02_Overvoltage_Protection (Equivalence_Report.md)",
    notes: "Run it live. Plot V(out1), the comparator output and DELAY. Read v_trip2 = 30.94 V and d_off1 = 1.34 s from the error log. Fallback: fallback_run_2026-12-10/SDR240_Demo2_OVP_fallback.raw." });
  demoRes({ n: 2, title: "Demo 2 — expected result: 30.94 V trip, 1.34 s off, DELAY 4.56 V", sec: "02_Protection", img: "ovp_opto_open_fullload_C4_e3b.png",
    cap: "Reference: switching-bench OVP case (opto opened at full load) — same protection board; demo 2 itself is the real-time-scale bench",
    rows: [["v_trip2", "30.94 V", "30.938 V"], ["d_off1", "1.340 s", "1.3403 s"], ["vdel_max", "4.56 V", "4.565 V"], ["run time", "seconds", "1.7 s (batch)"]],
    fallback: "**Fallback:** fallback_run_2026-12-10/ SDR240_Demo2_OVP_fallback.raw (+ .log), the saved rehearsal run.",
    src: "Results/Logs/S3C_C4t_t4_*, S3C_C4_e3b_ovp10_*; Live_Demo_Files/02_*/fallback_run_2026-12-10/*.log",
    notes: "The reference graph is the switching case from the protection section; the live demo is the real-time-scale bench, so its time axis is in seconds. Both trip at 30.94 V." });
  demo({ n: 3, title: "Demo 3 — LLC stage at 400 V / 10 A with the real controller", img: "SDR240_Demo3_LLC_400V_10A_schematic_full.png",
    cap: "Wired copy of LLC bench C4 p0_full: 400 V source, half-bridge, tank, transformer, rectifier, LT1431 feedback, protection board (75/75 elements)",
    obj: "Show regulation to 24.0 V at 10 A with the L6599A, the switching frequency near 100 kHz and the efficiency.",
    file: "Live_Demo_Files\\03_LLC_Stage_400V_10A\\SDR240_Demo3_LLC_400V_10A.asc",
    steps: ["Start the run at the beginning of the demo block (≈ 10 min, 50 ms simulated)", "Meanwhile open the fallback result (next slide) to explain the waveforms", "After the run: error log vo, vo_pp, fsw, eta, io", "Zoom on V(sw) and I(Lr) around 45 ms for ZVS"],
    nodes: "V(out)-V(sgnd)   output voltage\nI(Lr)            resonant current\nV(xu1:fsw)       switching frequency (kHz)",
    src: "Live_Demo_Files/03_LLC_Stage_400V_10A (Equivalence_Report.md)",
    notes: "This one takes about 10 minutes (581 s in the rehearsal). Start it first, then show demos 1 and 2 while it runs, or open the fallback result. The fallback RAW is 564 MB; opening it takes a few seconds." });
  demoRes({ n: 3, title: "Demo 3 — expected result: 23.997 V, 43 mVp-p, 100.9 kHz, η 96.1 %", sec: "04_Individual_Stages", img: "LLC_C4_p0_full_400V_10A_regulation.png",
    cap: "Reference: original C4 p0_full result (same circuit)",
    rows: [["vo (40–50 ms)", "23.997 V", "23.997 V"], ["vo_pp", "43.4 mV", "43.4 mV"], ["fsw", "100.9 kHz", "100.88 kHz"], ["io", "9.986 A", "9.986 A"], ["eta", "96.13 %", "96.12 %"], ["run time", "≈ 10 min", "581 s (batch)"]],
    fy: 4.25, fallback: "**Fallback:** fallback_run_2026-12-10/ SDR240_Demo3_LLC_400V_10A_fallback.raw (564 MB) + .log — the rehearsal run, opened if the live run is not finished.",
    src: "Results/Logs/S3C_C4_p0_full_20261208-1358.log; Live_Demo_Files/03_*/fallback_run_2026-12-10/*.log",
    notes: "The rehearsal gave 96.12 % against 96.13 % in the original log: the difference is in the fourth digit, from the efficiency measurement window. All other values are identical." });
  demo({ n: 4, title: "Demo 4 — integrated system at 230 VAC: saved validation result", isec: "03_Integrated_System", img: "integrated_schematic_LTspice_window.png", cls: "Actual Project Schematic",
    cap: "The wired integrated schematic open in LTspice (window capture of the same .asc)",
    obj: "Open the complete final design and its saved full run; show Vout, bus, line voltage and current. Not re-run live (35–50 min).",
    file: "Live_Demo_Files\\04_Integrated_System_230VAC\\SDR240_Final_Integrated_System.asc",
    steps: ["Open the .asc to show the wired schematic (do not run)", "File › Open › fallback_validation_run_2026-12-10/ SDR240_Final_Integrated_System_fallback.raw (1.46 GB)", "Plot the nodes below; read values from the _fallback.log", "Say: saved validation run of 2026-12-10, not a live run"],
    nodes: "V(out)-V(sgnd)   V(bus)\nV(l)-V(neut)     I(Lsrc)\n(line voltage and current)",
    src: "Live_Demo_Files/04_Integrated_System_230VAC; Simulation/Final_Integrated_Schematic/validation/full_run",
    notes: "This is explicitly a saved result. The RAW is the validation run of the wired schematic (3029 s run time), produced from a byte-identical .asc. Opening 1.46 GB takes 10–30 s; open it before the session starts if possible. The RAW file in the fallback folder is a hard link to the original validation file: view only, do not save over it." });
  demoRes({ n: 4, title: "Demo 4 — expected result from the saved validation run", sec: "03_Integrated_System", img: "D5_output_voltage_regulation.png",
    cap: "Reference: integrated output voltage (D5 run, same design)",
    rows: [["vo (80–120 ms)", "23.997 V", "23.997 V (saved)"], ["vo_pp", "28.0 mV", "28.0 mV (saved)"], ["pin · po", "257.0 · 239.3 W", "257.0 · 239.3 W"], ["pf", "0.9931", "0.9931 (saved)"], ["eta", "93.1 %", "93.12 % (saved)"], ["vbus_avg", "399.7 V", "399.7 V (saved)"]],
    fy: 4.25, fallback: "**Only mode:** saved validation run (2026-12-10, 3029 s). 48/48 measurements equal the D5 integrated run.",
    src: "Live_Demo_Files/04_*/fallback_validation_run_2026-12-10/SDR240_Final_Integrated_System_fallback.log",
    notes: "All right-hand values are read from the saved log. Do not call this a live run." });

  // ======================= 7. ENGINEERING DECISIONS =======================
  L.section = "7 · Final engineering decisions"; pres.addSection({ title: L.section });
  const dec = (title, sheet, cap, rows, notes, extra) => {
    const s = L.newSlide(title, { kicker: "Final engineering decisions", src: "Hardware/Outputs/SDR240_schematic.pdf (sheet shown); Hardware/BOM/SDR240_BOM.csv; Results/Tables (design calculations)", notes });
    L.fig(s, FIG("06_Engineering_Decisions", "hw_schematic_sheet_" + sheet + ".png"), 0.5, 1.2, 6.5, 5.75, "Actual Project Schematic", cap + " (cropped to the drawn area; real reference designators)", { border: true, capH: 0.55 });
    L.table(s, ["Ref", "Value", "Function", "Why this value"], rows, 7.2, 1.2, 5.65, [0.95, 1.15, 1.35, 2.2], { fontSize: 11, rowH: 0.55 });
    if (extra) s.addText(extra, { x: 7.2, y: 6.5, w: 5.65, h: 0.45, fontSize: 11.5, color: C.muted, margin: 0, valign: "top", isTextBox: true });
  };
  dec("Front end: survive switch-on, filter noise, limit inrush", 2, "KiCad sheet 1 — AC input / EMI / bridge", [
    ["F1", "T5AH 250 V", "input fuse", "slow-blow: passes inrush; 2.3 A rms at 115 V full load"],
    ["LCM1", "2 × 10 mH", "common-mode choke", "attenuates common-mode switching noise (k = 0.99)"],
    ["CY1, CY2", "2.2 nF Y1", "line-to-PE capacitors", "Y1 safety class across the insulation"],
    ["NTC1", "5 Ω, 3.7 A", "inrush limiter", "325 V / 5 Ω ≈ 65 A worst-case bulk-charge peak"],
    ["DBYP1", "1N5408", "bulk pre-charge bypass", "200 A surge rating for the hot-restart case"],
    ["BR1", "GBU8J", "bridge rectifier", "8 A, 600 V, IFSM 200 A > 147.6 A simulated hot restart"],
  ], "Front end. The two decisions to explain: the 5 Ω NTC sets the switch-on peak, about 325 V over 5 Ω; and the bridge was upgraded from 2 A diodes to the GBU8J after the hot-restart simulation reached 147.6 A.",
    "Changed in Phase 2: BR1 and DBYP1 (old RR2LAM6S, IFSM 50 A).");
  dec("PFC: 400 V bus, 100 kHz, sinusoidal current, safe start-up", 3, "KiCad sheet 2 — PFC (LT1248)", [
    ["L1", "700 µH", "boost inductor", "limits ripple current at low line; Isat ≥ 6 A"],
    ["RSENSE1", "0.1 Ω", "current sense", "sets the current-loop signal and peak limit"],
    ["RSET1 / CSET1", "15k / 1 nF", "oscillator", "fsw = 100 kHz"],
    ["RTOP1 / RBOT1", "1M / 19.1k", "bus divider", "Vbus = 7.5 V × (1 + 1M / 19.1k) = 400.1 V"],
    ["C1", "180 µF 450 V", "bulk capacitor", "11.1 Vp-p calc. ripple; hold-up 39 ms ≥ 20 ms"],
    ["Q1 / D1", "SPA11N60C3 / RFUH10TF6S", "boost switch / diode", "650 V / 600 V parts for a 410 V peak"],
    ["DVAC1 · CSS1", "1N4148W · 0.1 µF", "anti-wind-up · soft start", "fix B1b: start-up peak 434.7 V"],
    ["RLS1 / RLS2 · CENA1", "3M / 116k · 270 nF", "EN line sense", "fix B2: off 66 VAC, on 80 VAC"],
  ], "Walk through the PFC values: the divider gives 400.1 V from the 7.5 V reference. The bulk capacitor sets both the bus ripple and the hold-up time, 39 ms. The two Phase 2 additions are the Dvac anti-wind-up diode and the EN line-sense divider.",
    "Relationships from Results/Tables design calculations [Calc]; results [Sim].");
  dec("LLC power stage: resonance at 100 kHz, gain ≈ 1 at 400 V", 4, "KiCad sheet 3 — LLC primary (L6599A)", [
    ["Q2, Q3", "IPB65R420CFD", "half-bridge", "650 V, fast body diode (CFD) for resonant ZVS"],
    ["L2", "65 µH", "resonant inductor Lr", "fr = 1 / (2π√(Lr·Cr)) = 100 kHz"],
    ["CR1", "39 nF 630 V PP", "resonant capacitor Cr", "film: low loss at 205 Vp-p swing"],
    ["T1", "Lm 320 µH, n = 8", "transformer", "n = 8 → M ≈ 0.99 at 400 V; Ln = Lm/Lr ≈ 5"],
    ["RFMN2", "6.04k", "min frequency", "limits the lowest frequency (highest gain)"],
    ["RFMX2", "1.69k", "burst threshold", "burst at 130 kHz → 45.2 mVp-p at no load"],
    ["CSS2 · CDLY2 / RDLY2", "2.2 µF · 2.2 µF / 191k", "soft start · hiccup", "DELAY timing for protection restart"],
    ["RLN1–3 / RLN4", "3 × 2.05M / 25.5k", "LINE sense", "fix B3: run > 380 V, stop < 300 V"],
  ], "The tank values set the resonance at 100 kHz, which the integrated run confirms at 100.5 kHz. The turns ratio 8 gives unity gain at 400 V, so the converter runs near resonance at nominal bus. Ln about 5 is the usual compromise between gain range and circulating current.",
    "Q = 0.306 at full load (design calculation).");
  dec("Secondary and feedback: 24.0 V, low ripple, adjustable to 28 V", 5, "KiCad sheet 4 — LLC secondary / output / feedback", [
    ["D3, D4", "RB238NS100", "centre-tap rectifiers", "100 V Schottky; 50.1 V simulated stress"],
    ["C20–C22", "3 × 1000 µF 35 V", "output capacitors", "low-ESR bank carries the 10 A ripple current"],
    ["L3 · C23", "1 µH · 470 µF", "second LC stage", "removes switching spikes: 28 mVp-p"],
    ["RSH3", "3 mΩ", "current shunt", "46.5 mV at 15.5 A CC limit; 0.3 W at 10 A"],
    ["U4", "LT1431", "2.5 V reference + amplifier", "Vout = 2.5 V × (1 + Rup / RLOW3)"],
    ["RUP3 + RV1 · RLOW3", "82k + 20k trim · 10k", "output divider", "86k → 24.0 V; 102k → 28.0 V (adjust range)"],
    ["CZ3 · RZ3 · CP3", "3.3 nF · 120k · 22 pF", "Type III compensation", "phase margin ≈ 57° at full load"],
    ["U5", "PC817", "feedback opto", "isolated error signal to L6599A"],
  ], "The output divider equation gives both ends of the adjust range: 82k plus about 4k of the trimmer is 86k for 24.0 V, the full 20k trimmer gives 102k and 28.0 V. The compensation values are the frozen ones from the loop-gain study.",
    null);
  dec("Protection board: thresholds set by one 2.5 V reference", 6, "KiCad sheet 5 — secondary protection board", [
    ["U6", "LT1004-2.5", "reference", "one 2.5 V reference for all comparators"],
    ["U7", "LT1638 (dual)", "CC amplifier + monitor", "rail-to-rail input at 0 V shunt level"],
    ["U8–U10", "LTC6702 (dual)", "comparators", "overload flag, OVP, DC OK window, timers"],
    ["RTA5 · CT5", "1.33M · 10 µF", "overload timer", "τ = 13.3 s; threshold reached after ≈ 3.1 s"],
    ["ROV15 / ROV25", "112k / 10k", "OVP divider", "2.5 V × 12.2 = 30.5 V (+ hysteresis) → 30.94 V"],
    ["RFL5", "2.2k", "fault-opto LED", "drives U3 to charge DELAY above 3.5 V"],
    ["Q4, Q5", "2N7002", "timer reset", "discharges the timers to 0 V after a restart"],
    ["K1 · RDOK5", "G5V-1 12 V · 100k", "DC OK relay", "opens at 21.56 V, closes at 22.07 V"],
  ], "Every threshold is a ratio against the same LT1004 reference, so the tolerances track. The overload timer uses a long time constant and a low threshold so the 3 s delay is set accurately.",
    "Relay K1 is a hardware addition (DC OK contact), not simulated.");

  // ======================= 8. PHYSICAL COMPONENTS =======================
  L.section = "8 · Physical components and hardware realisation"; pres.addSection({ title: L.section });
  {
    const s = L.newSlide("From schematic symbol to physical part, footprint and board position", { kicker: "Physical components", src: "Hardware/BOM/SDR240_BOM.csv; Hardware/Outputs/gerbers/SDR240-pos.csv (positions in mm)", notes:
      "Every schematic part has a manufacturer part number, a footprint and a position on the board in the BOM and the pick-and-place file. This table shows the power parts. " +
      "Magnetics are custom parts: L1, L2, T1 and T2 have placeholder footprints and approximate 3D bodies. Nothing has been purchased or assembled; this is the hardware definition." });
    L.table(s, ["Ref", "Schematic value", "Physical part (BOM)", "Footprint", "Position x, y (mm)"], [
      ["BR1", "bridge", "Vishay GBU8J", "Diode_Bridge_Vishay_GBU", "7.7, 100.0 · primary"],
      ["C1", "180 µF 450 V", "Nichicon LGN2W181MELB30 snap-in", "CP_Radial_D30.0mm", "59.8, 56.3 · primary"],
      ["L1", "700 µH", "custom, Kool Mµ 77083 toroid", "L_Toroid_33mm (placeholder)", "66.1, 21.5 · primary"],
      ["Q1 / D1", "PFC switch / diode", "Infineon SPA11N60C3 / ROHM RFUH10TF6S", "TO-220F (on HS1)", "51.4 / 64.2, 77.6 · primary"],
      ["U1 / U2", "LT1248 / L6599A", "ADI LT1248CS / ST L6599ATD", "SOIC-16", "52.3, 90.0 / 95.3, 81.7"],
      ["Q2, Q3", "half-bridge", "Infineon IPB65R420CFD", "TO-263 (D2PAK)", "101.8, 23.5 · primary"],
      ["L2 / CR1", "65 µH / 39 nF", "custom PQ26/25 / KEMET R76 film", "L_PQ26 / MKS4 26.5 mm", "105.6, 46.7 / 93.8, 66.8"],
      ["T1", "LLC 8:1:1", "custom PQ35/35, TIW secondary", "T_PQ35_LLC (placeholder)", "196.1, 22.0 · barrier"],
      ["U3, U5", "PC817", "Sharp PC817", "DIP-4 7.62 mm", "199.9, 67–76 · barrier"],
      ["D3, D4", "RB238NS100", "ROHM RB238NS100", "TO-263 (on HS3)", "227.8, 9.7 · secondary"],
      ["C20–C22 / L3", "3 × 1000 µF / 1 µH", "Panasonic EEU-FR1V102 / Würth 7447709001", "CP_Radial_D12.5mm / L_Drum_10mm", "222.0, 25.9 / 238.8, 40.2"],
      ["RSH3", "3 mΩ", "Vishay WSLP2512R0030FEA", "R_2512", "221.4, 51.4 · secondary"],
      ["J1 / J2 / J3", "AC in / output / DC OK", "Phoenix MKDS 1,5 (5.08 mm)", "TerminalBlock 3 / 4 / 2-pole", "left edge / secondary / 275.6, 47.8"],
    ], 0.5, 1.15, 12.35, [1.25, 1.75, 3.6, 3.05, 2.7], { fontSize: 11, rowH: 0.36 });
    s.addText("Positions from the pick-and-place file (y shown as distance from the top edge). All parts top side. Hardware definition only — not purchased or assembled.", { x: 0.5, y: 6.68, w: 12.35, h: 0.4, fontSize: 12, color: C.muted, margin: 0, isTextBox: true });
  }
  {
    const s = L.newSlide("Placement: parts grouped by stage, primary | barrier | secondary", { kicker: "Physical components", src: "kicad-cli 3D render of Hardware/KiCad/SDR240/SDR240.kicad_pcb (top); SDR240-pos.csv; Documentation/16 §4.1", notes:
      "The 3D render of the placed board, with the three zones drawn from board coordinates. Read left to right: AC input on the left edge, then PFC, then the LLC primary with the half-bridge; the barrier column with the transformer, the optocouplers and the Y capacitor; then the secondary: rectifiers, output filter, output terminals, feedback and protection. " +
      "Each power loop's parts are packed close together. Magnetics L1, L2, T1, T2 appear only as footprint outlines because no 3D models exist for these custom parts." });
    const r = L.fig(s, FIG("07_Physical_Components", "pcb_3d_top.png"), 0.5, 1.2, 12.35, 4.95, "Project 3D Render", "KiCad 3D view, top side, re-rendered from the board file; zone overlays from board coordinates (mm); magnetics = outlines only", { capH: 0.3 });
    const k = r.w / 307.086;
    [[0.5, 190, C.blue, "PRIMARY"], [192, 207, C.red, ""], [208, 306.5, C.green, "SECONDARY"]].forEach((z) => {
      s.addShape(pres.shapes.RECTANGLE, { x: r.x + z[0] * k, y: r.y, w: (z[1] - z[0]) * k, h: r.h, fill: { type: "none" }, line: { color: z[2], width: 2.5, dashType: "dash" } });
      if (z[3]) s.addText(z[3], { x: r.x + z[0] * k + 0.1, y: r.y + r.h - 0.42, w: 1.6, h: 0.34, fontSize: 13, bold: true, color: C.white, fill: { color: z[2] }, align: "center", valign: "middle", margin: 0, isTextBox: true });
    });
    s.addText("BARRIER", { x: r.x + 192 * k - 0.3, y: r.y + r.h - 0.42, w: 15 * k + 0.6, h: 0.34, fontSize: 11, bold: true, color: C.white, fill: { color: C.red }, align: "center", valign: "middle", margin: 0, isTextBox: true });
    L.block(s, 0.5, 5.95, 5.0, 0.95, "Primary (≈ 0–190 mm)", "J1, F1, EMI, NTC1, BR1 · PFC L1, Q1/D1 (HS1), C1 · Q2/Q3 (HS2), L2, CR1 · aux", C.blue2, C.blue, { bs: 11, hs: 12.5, align: "left" });
    L.block(s, 5.65, 5.95, 2.6, 0.95, "Barrier (≈ 192–207 mm)", "T1, T2, U3/U5/U12, CYISO1 · 5 mm keep-out", C.red2, C.red, { bs: 11, hs: 12.5, align: "left" });
    L.block(s, 8.4, 5.95, 4.45, 0.95, "Secondary (≈ 208–307 mm)", "D3/D4 (HS3), C20–C22, L3/C23, RSH3 · J2, J3, RV1 · feedback + protection", C.green2, C.green, { bs: 11, hs: 12.5, align: "left" });
  }

  // ======================= 9. PCB AND MANUFACTURING =======================
  L.section = "9 · PCB and manufacturing preparation"; pres.addSection({ title: L.section });
  {
    const s = L.newSlide("Design workflow: one parts table feeds every tool", { kicker: "PCB and manufacturing", src: "Hardware/*.py generators; Documentation/16 §1; tool versions as installed", notes:
      "The workflow: LTspice for all circuit design and verification. A Python parts table, parts.py, holds every reference, value, part number and footprint; generator scripts write the KiCad schematic, the BOM and the PCB placement from it, so they cannot drift apart. " +
      "KiCad 10 for schematic, ERC, PCB and the manufacturing outputs; Freerouting for the autorouted first pass; FreeCAD for the enclosure, built around the exported board model." });
    const I = (n) => FIG("08_PCB_and_Manufacturing", "icons/" + n + ".png");
    const st = [["ltspice", "LTspice 26", "simulate & verify", "stage benches, integrated run, demos"], ["python", "Python", "parts table + generators", "parts.py → schematic, BOM, placement"], ["kicad", "KiCad 10", "schematic, ERC, PCB", "ERC 0 · netlist = parts table"], [null, "Freerouting 2.6", "autoroute", "111 nets, 0 unconnected, 169 vias"], ["kicad", "KiCad 10 outputs", "DRC, fab files", "Gerber, drill, pos, STEP, PDFs"], ["freecad", "FreeCAD 26", "enclosure", "base + cover, fit check, drawing"]];
    const w = 1.85, g = 0.25;
    st.forEach((q, i) => {
      const x = 0.5 + i * (w + g);
      L.box(s, x, 1.45, w, 3.0, C.tint, C.rule);
      if (q[0]) L.icon(s, I(q[0]), x + w / 2 - 0.35, 1.65, 0.7);
      else { L.box(s, x + w / 2 - 0.35, 1.65, 0.7, 0.7, C.faint, null); s.addText("FR", { x: x + w / 2 - 0.35, y: 1.65, w: 0.7, h: 0.7, fontSize: 18, bold: true, color: C.white, align: "center", valign: "middle", margin: 0, isTextBox: true }); }
      s.addText(q[1], { x: x + 0.08, y: 2.45, w: w - 0.16, h: 0.4, fontSize: 14, bold: true, color: C.ink, align: "center", margin: 0, isTextBox: true });
      s.addText(q[2], { x: x + 0.08, y: 2.85, w: w - 0.16, h: 0.55, fontSize: 12, color: C.teal, align: "center", margin: 0, isTextBox: true });
      s.addText(q[3], { x: x + 0.08, y: 3.45, w: w - 0.16, h: 0.9, fontSize: 11.5, color: C.muted, align: "center", margin: 0, isTextBox: true });
      if (i < st.length - 1) L.arrow(s, x + w + 0.02, 2.95, x + w + g - 0.02, 2.95, C.muted);
    });
    s.addText("Real outputs of this workflow", { x: 0.5, y: 4.75, w: 6, h: 0.35, fontSize: 15, bold: true, color: C.teal, margin: 0, isTextBox: true });
    L.table(s, ["Output", "File"], [
      ["KiCad project (6 sheets), schematic PDF", "Hardware/KiCad/SDR240/ · Hardware/Outputs/SDR240_schematic.pdf"],
      ["BOM (130 lines, manufacturer part numbers)", "Hardware/BOM/SDR240_BOM.csv / .md"],
      ["Gerber X2, Excellon drill, job file, pick-and-place", "Hardware/Outputs/SDR240_gerbers.zip · gerbers/SDR240-pos.csv"],
      ["Fab/assembly drawings · PCB STEP · enclosure", "Hardware/Outputs/drawings/*.pdf · pcb/SDR240.step · Hardware/FreeCAD/v2/"],
    ], 0.5, 5.15, 12.35, [4.6, 7.75], { fontSize: 12, rowH: 0.34 });
    L.tag(s, 9.6, 4.55, "APPLICATION ICONS (INSTALLED SOFTWARE)", C.faint, { fs: 9, h: 0.26, w: 3.25 });
  }
  {
    const s = L.newSlide("Hardware schematic: six functional sheets in KiCad 10", { kicker: "PCB and manufacturing", src: "Hardware/Outputs/SDR240_schematic.pdf (7 pages: root + 6 sheets)", notes:
      "The KiCad schematic is the hardware version of the simulated circuit, plus the parts that were not simulated: the auxiliary flyback, the DC OK relay, the fuse, the terminals and the thermal switch. " +
      "ERC has 0 violations, and the KiCad netlist equals the parts table. The protection board sheet is the same circuit as the simulated subcircuit." });
    const names = ["1 · Input / EMI / bridge", "2 · PFC (LT1248)", "3 · LLC primary (L6599A)", "4 · LLC secondary / feedback", "5 · Protection board", "6 · Aux supply (not simulated)"];
    names.forEach((nm, i) => {
      const x = 0.5 + (i % 3) * 4.17, y = 1.2 + Math.floor(i / 3) * 2.9;
      L.fig(s, FIG("08_PCB_and_Manufacturing", "hw_schematic_sheet_" + (i + 2) + ".png"), x, y, 4.0, 2.8, "Actual Project Schematic", nm, { border: true, capH: 0.3, capSize: 11 });
    });
  }
  {
    const s = L.newSlide("PCB layout: 2 layers, 307 × 114 mm, isolation barrier in the middle", { kicker: "PCB and manufacturing", src: "Hardware/KiCad/SDR240/SDR240.kicad_pcb (kicad-cli SVG export, F.Cu + B.Cu); Documentation/16 §4", notes:
      "This is the actual copper of the routed board, both layers: red is the top copper, blue the bottom. The barrier column sits under the transformer and the optocouplers; no copper crosses it except through the isolating parts. " +
      "Wide tracks are the HV and 10 A power paths. Spacing: functional HV spacing 1.0 mm assumes conformal coating (IPC-2221B B4). Isolation creepage to IEC 62368-1 is not verified." });
    const r = L.fig(s, FIG("08_PCB_and_Manufacturing", "pcb_copper_both_layers.png"), 0.5, 1.2, 12.35, 4.95, "Actual PCB Design", "Copper, both layers (red = top F.Cu, blue = bottom B.Cu), exported from the KiCad board file", { border: true, capH: 0.3 });
    const k = r.w / 307.086;
    const zone = (x0, x1, col, txt) => {
      s.addShape(pres.shapes.RECTANGLE, { x: r.x + x0 * k, y: r.y - 0.02, w: (x1 - x0) * k, h: r.h + 0.04, fill: { color: col, transparency: 88 }, line: { color: col, width: 1.5, dashType: "dash" } });
      s.addText(txt, { x: r.x + x0 * k, y: r.y + r.h - 0.42, w: (x1 - x0) * k, h: 0.38, fontSize: 12.5, bold: true, color: col, align: "center", valign: "middle", margin: 0, isTextBox: true, fill: { color: C.white, transparency: 15 } });
    };
    zone(0.5, 190, C.blue, "PRIMARY — HV 400 V");
    zone(196, 204, C.red, "");
    zone(206, 306.5, C.green, "SECONDARY — 24 V / 10 A");
    s.addText("barrier\n5 mm keep-out", { x: r.x + 160 * k, y: r.y + 0.1, w: 1.3, h: 0.55, fontSize: 11, bold: true, color: C.red, align: "right", margin: 0, isTextBox: true, fill: { color: C.white, transparency: 15 } });
    L.table(s, ["Net class", "Nets", "Clearance", "Track"], [
      ["HV_400V", "line, rectified line, bus, PFC switch node", "1.0 mm", "1.5 mm"],
      ["OUT_10A", "OUT1, OUT, RTNS, S1, S2", "0.4 mm", "2.5 mm"],
    ], 0.5, 6.2, 8.4, [1.4, 4.2, 1.4, 1.4], { fontSize: 11, rowH: 0.24 });
    L.text(s, "Zone overlays drawn from board coordinates (T1/opto column at ≈ 196–204 mm).", 9.1, 6.2, 3.75, 0.7, { fontSize: 11, color: C.muted });
  }
  {
    const s = L.newSlide("Top and bottom copper: power paths and the remaining DRC issue", { kicker: "PCB and manufacturing", src: "kicad-cli SVG export of F.Cu / B.Cu; Hardware/Outputs/pcb/drc.rpt, necked_tracks.txt", notes:
      "Top and bottom copper separately. All 111 nets are connected, 0 unconnected items. But the autorouter necked some connections down to 0.15 mm where the class width did not fit: 138 track-width DRC errors, including parts of the 10 A output path and the PFC switch loop. " +
      "That is why the board is not released for fabrication. The fix is manual routing of the power loops with copper pours. Thermal: the TO-220F and TO-263 parts sit on heatsinks HS1–HS3, which are not thermally modelled." });
    L.fig(s, FIG("08_PCB_and_Manufacturing", "pcb_copper_top_F_Cu.png"), 0.5, 1.2, 6.05, 2.65, "Actual PCB Design", "Top copper (F.Cu)", { border: true, capH: 0.3 });
    L.fig(s, FIG("08_PCB_and_Manufacturing", "pcb_copper_bottom_B_Cu.png"), 6.8, 1.2, 6.05, 2.65, "Actual PCB Design", "Bottom copper (B.Cu)", { border: true, capH: 0.3 });
    L.table(s, ["DRC item", "Count", "Meaning", "Status"], [
      ["Unconnected items", "0", "all 111 nets routed", verdict("PASS")],
      ["track_width", "138", "0.15 mm necked segments on 10 power nets (OUT1, RTNS, PFC_SW, VRECT, BUS …)", verdict("MUST FIX")],
      ["clearance", "4", "Q1 TO-220F pin-to-pin (package-inherent)", { t: "ACCEPTED", b: true, c: C.amber }],
      ["silk_overlap", "23", "reference text overlaps (cosmetic)", { t: "COSMETIC", b: true, c: C.amber }],
    ], 0.5, 4.05, 12.35, [2.2, 0.9, 7.25, 2.0], { fontSize: 12.5, rowH: 0.38 });
    s.addText("Current paths: input → bridge → L1/Q1/D1 → C1 → Q2/Q3 → Lr/Cr/T1 on the primary; D3/D4 → C20–C22 → L3 → J2 → RSH3 return on the secondary. Heatsinks HS1–HS3 carry Q1/D1, Q2/Q3, D3/D4 (≈ 10 W LLC loss + PFC loss; thermal not modelled).", { x: 0.5, y: 6.3, w: 12.35, h: 0.7, fontSize: 12, color: C.ink, margin: 0, valign: "top", isTextBox: true });
  }
  {
    const s = L.newSlide("3D board model: top, bottom and isometric views", { kicker: "PCB and manufacturing", src: "kicad-cli pcb render of Hardware/KiCad/SDR240/SDR240.kicad_pcb (same board as Hardware/Outputs/pcb/render_*.png); pcb/SDR240.step", notes:
      "The KiCad 3D model, exported as STEP, is used for the enclosure fit check. The custom magnetics have no 3D models: they appear only as footprint outlines, and their footprints are approximate. All parts are on the top side; the bottom is copper and through-hole leads only." });
    L.fig(s, FIG("08_PCB_and_Manufacturing", "pcb_3d_iso.png"), 0.5, 3.95, 12.35, 3.0, "Project 3D Render", "isometric view, re-rendered from the board file (magnetics as outlines only)", { capH: 0.4 });
    L.fig(s, FIG("08_PCB_and_Manufacturing", "pcb_3d_top.png"), 0.5, 1.2, 6.05, 2.65, "Project 3D Render", "top", { capH: 0.3 });
    L.fig(s, FIG("08_PCB_and_Manufacturing", "pcb_3d_bottom.png"), 6.8, 1.2, 6.05, 2.65, "Project 3D Render", "bottom", { capH: 0.3 });
  }
  {
    const s = L.newSlide("Manufacturing files: what each one is for", { kicker: "PCB and manufacturing", src: "Hardware/Outputs/ (gerbers, drawings, pcb), Hardware/BOM", notes:
      "Go through the table by user: the PCB fabricator needs the Gerbers, the drill file and the fabrication drawing. The assembler needs the BOM, the pick-and-place file and the assembly drawing. The mechanical designer uses the STEP model. The DRC report is the design check before release. " +
      "All files exist; none is released, because the DRC errors are open." });
    L.table(s, ["File", "What it contains", "Why needed", "Used by · how"], [
      ["Gerber X2 (SDR240-*.gtl/.gbl/.gts/.gto … + job)", "one image per layer: copper, mask, silkscreen, paste, outline", "defines the bare board", "PCB fabricator · CAM import, photoplotting"],
      ["Excellon drill SDR240.drl + drill map", "hole positions and sizes (266 PTH + 1 NPTH)", "drilling and plating", "PCB fabricator · CNC drilling"],
      ["BOM SDR240_BOM.csv / .md", "ref, qty, value, manufacturer part, footprint", "what to buy and fit", "purchasing, assembler · kitting"],
      ["Pick-and-place SDR240-pos.csv", "ref, value, package, x, y, rotation, side (167 parts)", "automatic placement", "assembler · SMT machine program"],
      ["Fabrication drawing (sheet 1–2)", "outline, dimensions, stack-up, fab notes, drill table", "board specification", "fabricator · order review"],
      ["Assembly drawing (sheet 3–4)", "part outlines + refs, assembly notes, key parts", "manual steps, inspection", "assembler · THT, inspection"],
      ["DRC report drc.rpt", "rule violations", "release gate", "designer · fix before release"],
      ["STEP SDR240.step", "3D board with parts", "mechanical fit", "enclosure design · FreeCAD"],
    ], 0.5, 1.2, 12.35, [3.3, 3.75, 2.15, 3.15], { fontSize: 12, rowH: 0.6 });
    s.addText("IPC-D-356 netlist test file: not generated.", { x: 0.5, y: 6.55, w: 12.35, h: 0.35, fontSize: 12, color: C.muted, margin: 0, isTextBox: true });
  }
  {
    const s = L.newSlide("Fabrication and assembly drawings (marked NOT RELEASED)", { kicker: "PCB and manufacturing", src: "Hardware/Outputs/drawings/SDR240_PCB_Fab_Assembly_Drawings.pdf (4 A3 sheets)", notes:
      "Sheet 1, fabrication: outline, dimensions, layer stack-up and the fabrication notes. Sheet 3, assembly: the top side with every reference designator and the assembly order: reflow, through-hole, magnetics, heatsink; trim leads to 2.5 mm. " +
      "Every sheet carries NOT RELEASED FOR FABRICATION. One open inconsistency to mention if asked: the copper weight is stated as 2 oz in the layout notes but not unified in every document." });
    L.fig(s, FIG("08_PCB_and_Manufacturing", "fab_drawing_sheet_1.png"), 0.5, 1.2, 6.05, 4.7, "Actual Manufacturing Drawing", "Sheet 1 — fabrication drawing", { border: true, capH: 0.3 });
    L.fig(s, FIG("08_PCB_and_Manufacturing", "fab_drawing_sheet_3.png"), 6.8, 1.2, 6.05, 4.7, "Actual Manufacturing Drawing", "Sheet 3 — assembly drawing, top", { border: true, capH: 0.3 });
    L.text(s, ["Sheets 2 and 4: drill table / drill map and legend with key parts", "Assembly order: reflow SMD → THT → magnetics → heatsinks; trim THT leads ≤ 2.5 mm; conformal coating"], 0.5, 6.0, 12.35, 0.9, { fontSize: 12.5 });
  }
  {
    const s = L.newSlide("Manufacturing workflow: preparation done, fabrication not started", { kicker: "PCB and manufacturing", src: "Documentation/16 §4–§7, 17 §3", notes:
      "Separate the two halves clearly. Left, done: design, ERC, routing, outputs, drawings. Right, not done: fixing the DRC errors and the isolation check are needed before anything could be ordered; fabrication, assembly and testing have not happened. " +
      "No compliance with safety or EMC standards is claimed." });
    const done = [["Schematic + ERC", "0 violations"], ["Placement + routing", "0 unconnected"], ["Gerber, drill, pos, BOM", "generated"], ["Fab / assembly drawings", "4 sheets, NOT RELEASED"]];
    const todo = [["Manual re-route of power loops", "clear 138 DRC errors"], ["Creepage / clearance review", "IEC 62368-1, magnetics data"], ["Fabrication + assembly", "not done"], ["Bring-up and lab test", "not done"]];
    s.addText("PREPARATION — COMPLETED", { x: 0.5, y: 1.25, w: 5.9, h: 0.35, fontSize: 14, bold: true, color: C.green, margin: 0, isTextBox: true });
    s.addText("FABRICATION — NOT STARTED", { x: 6.95, y: 1.25, w: 5.9, h: 0.35, fontSize: 14, bold: true, color: C.red, margin: 0, isTextBox: true });
    done.forEach((q, i) => { const y = 1.75 + i * 1.12; L.block(s, 0.5, y, 5.9, 0.85, q[0], q[1], C.green2, C.green, { hs: 14, bs: 12.5 }); if (i < 3) L.arrow(s, 3.45, y + 0.86, 3.45, y + 1.11, C.green); });
    todo.forEach((q, i) => { const y = 1.75 + i * 1.12; L.block(s, 6.95, y, 5.9, 0.85, q[0], q[1], i < 2 ? C.amber2 : C.red2, i < 2 ? C.amber : C.red, { hs: 14, bs: 12.5 }); if (i < 3) L.arrow(s, 9.9, y + 0.86, 9.9, y + 1.11, C.muted); });
    conceptPill(s, 0.5, 6.35, "Process diagram (status from project documentation)");
    s.addText("No safety, EMC or manufacturing compliance is claimed.", { x: 6.95, y: 6.3, w: 5.9, h: 0.35, fontSize: 12.5, bold: true, color: C.muted, margin: 0, isTextBox: true });
  }

  // ======================= 10. MECHANICAL DESIGN =======================
  L.section = "10 · Mechanical design and enclosure"; pres.addSection({ title: L.section });
  {
    const s = L.newSlide("Enclosure concept: flat DIN-rail housing built around the board", { kicker: "Mechanical design", src: "Hardware/FreeCAD/v2/gen_enclosure_v2.py, SDR240_enclosure_v2.FCStd, enclosure_v2_report.txt", notes:
      "This is our own enclosure design, not a copy of the product case. The academic board is 307 mm long, so the housing is a wide, flat DIN-rail module: 314.2 by 121.1 by 69.6 mm plus 7.5 mm DIN clips. " +
      "Base and snap-on cover, 2.5 mm walls. The board has no mounting holes, so it is held at its edges by ledges and snap tabs. The fit check found 0 interferences with 15 mm clearance to the cover. " +
      "Views are line drawings generated from the FreeCAD model geometry." });
    L.fig(s, FIG("09_Mechanical_Design", "enclosure_v2_iso_open.png"), 0.5, 1.2, 5.0, 4.4, "Mechanical Design Model", "base with board, cover removed", { capH: 0.3 });
    L.fig(s, FIG("09_Mechanical_Design", "enclosure_v2_iso_closed.png"), 5.65, 1.2, 4.0, 4.4, "Mechanical Design Model", "closed", { capH: 0.3 });
    L.stat(s, 9.9, 1.2, 2.95, "314 × 121", "mm", "footprint (L × W), + DIN clips", C.blue, { vs: 24, h: 1.1 });
    L.stat(s, 9.9, 2.4, 2.95, "69.6", "mm", "height (+ 7.5 mm DIN clips)", C.blue, { vs: 24, h: 1.1 });
    L.stat(s, 9.9, 3.6, 2.95, "0", "", "interferences in the fit check", C.green, { vs: 24, h: 1.1 });
    L.stat(s, 9.9, 4.8, 2.95, "15", "mm", "clearance to the cover", C.green, { vs: 24, h: 1.1 });
    L.text(s, ["**Why this shape:** the 307 mm board does not fit the 63 × 125 × 113 mm product case; a flat module keeps the DIN-rail mounting", "**Material:** PC/ABS, UL 94 V-0 specified, 2.5 mm walls · base + snap-on cover, no screws"], 0.5, 5.75, 9.2, 1.2, { fontSize: 12.5 });
  }
  {
    const s = L.newSlide("Enclosure drawing: dimensions, PCB position, terminals and vents", { kicker: "Mechanical design", src: "Hardware/FreeCAD/v2/SDR240_Enclosure_v2_Drawing.pdf (sheet 1)", notes:
      "Sheet 1 of the enclosure drawing with the main dimensions. Point at the terminal windows: J1 AC input, J2 output, J3 DC OK, and the hole over RV1 for output adjustment. Ventilation: 3600 mm² of slots in the bottom as inlet and the same in the top as outlet, for natural convection. The thermal performance is not verified." });
    L.fig(s, FIG("09_Mechanical_Design", "enclosure_drawing_sheet_1.png"), 0.5, 1.2, 8.1, 5.75, "Actual Mechanical Drawing", "FreeCAD TechDraw sheet 1 (dimensions)", { border: true, capH: 0.3 });
    L.table(s, ["Feature", "Design"], [
      ["PCB mounting", "edge ledges + 8 snap tabs (board has no holes)"],
      ["Under-board space", "8 mm; THT leads trimmed ≤ 2.5 mm"],
      ["Terminals", "cover windows for J1, J2, J3; access hole over RV1"],
      ["Ventilation", "bottom inlet + top outlet, 3600 mm² each (40 mm slots)"],
      ["Clearance", "15 mm board top to cover; 0 interferences"],
      ["Mounting", "DIN-rail clips, 7.5 mm"],
    ], 8.8, 1.2, 4.05, [1.35, 2.7], { fontSize: 11.5, rowH: 0.62 });
    s.addText("Thermal performance and enclosure loss (≈ 16–18 W estimate) not verified.", { x: 8.8, y: 5.75, w: 4.05, h: 0.6, fontSize: 11.5, color: C.muted, margin: 0, isTextBox: true });
  }
  {
    const s = L.newSlide("Assembly and orthographic views of the enclosure", { kicker: "Mechanical design", src: "Hardware/FreeCAD/v2 (views JSON) → line drawings; SDR240_Enclosure_v2_Drawing.pdf sheet 2", notes:
      "Top, side and front views from the model, plus sheet 2 of the drawing with the assembly and section views. Assembly: the board slides onto the ledges in the base, the snap tabs hold it, then the cover snaps on; the terminals are reached through the cover windows." });
    L.fig(s, FIG("09_Mechanical_Design", "enclosure_v2_top.png"), 0.5, 1.2, 7.4, 2.4, "Mechanical Design Model", "top view (cover, vent slots, terminal windows)", { capH: 0.3 });
    L.fig(s, FIG("09_Mechanical_Design", "enclosure_v2_side.png"), 0.5, 3.75, 4.4, 3.2, "Mechanical Design Model", "side view", { capH: 0.3 });
    L.fig(s, FIG("09_Mechanical_Design", "enclosure_v2_front_open.png"), 5.2, 3.75, 2.7, 3.2, "Mechanical Design Model", "front view", { align: "left", capH: 0.3 });
    L.fig(s, FIG("09_Mechanical_Design", "enclosure_drawing_sheet_2.png"), 8.1, 1.2, 4.75, 3.9, "Actual Mechanical Drawing", "sheet 2", { border: true, capH: 0.3 });
    L.text(s, ["Assembly: board onto the base ledges → snap tabs → cover snaps on", "Terminals reached through the cover windows"], 8.1, 5.3, 4.75, 1.6, { fontSize: 12.5 });
  }

  // ======================= 11. FINAL STATUS =======================
  L.section = "11 · Final project status"; pres.addSection({ title: L.section });
  {
    const s = L.newSlide("Final status", { kicker: "Final project status", src: "Documentation/17 §2–§3; this presentation's validation report", notes:
      "Close with the status in six columns. Design and simulation are complete and verified in LTspice, including the integrated system at 230 VAC. Hardware files are prepared but not released. The enclosure is designed. Nothing is fabricated. " +
      "Remaining validation: cold start, dead-short recovery, OTP, the full line range in the integrated model, PCB re-routing and isolation, and then real hardware tests. Thank the audience and open for questions." });
    const cols = [
      ["Completed design", C.teal, C.teal2, ["Front end, PFC, LLC, feedback, protection", "Final values = BOM = parts table"]],
      ["Verified in simulation", C.green, C.green2, ["Integrated 230 VAC: 24.0 V, PF 0.993, η 93.1\u00a0%", "Protection: OL, CC 1.2 Ω, OVP, DC OK, brown-out", "Demos 1–3 re-run 2026-12-10"]],
      ["Manufacturing prepared", C.violet, C.violet2, ["Gerber, drill, BOM, pos, STEP", "Drawings NOT RELEASED", "138 DRC track-width errors open"]],
      ["Mechanical", C.blue, C.blue2, ["Enclosure v2 model + drawing", "0 interferences", "thermal not verified"]],
      ["Not done", C.red, C.red2, ["No PCB fabricated", "No assembly, no lab test", "No safety / EMC verification"]],
      ["Remaining validation", C.amber, C.amber2, ["Cold start (I-D1) · dead short", "OTP, aux, relay not simulated", "line range in integrated model"]],
    ];
    cols.forEach((q, i) => {
      const x = 0.5 + i * 2.08, w = 1.95;
      L.box(s, x, 1.3, w, 0.75, q[1], null);
      s.addText(q[0], { x, y: 1.3, w, h: 0.75, fontSize: 14, bold: true, color: C.white, align: "center", valign: "middle", margin: 0.05, isTextBox: true });
      L.box(s, x, 2.15, w, 4.2, q[2], null);
      L.text(s, q[3], x + 0.05, 2.25, w - 0.1, 4.0, { fontSize: 12, gap: 8 });
    });
    s.addText("Academic design: simulation and first-pass hardware files — not a verified or safety-assessed product.", { x: 0.5, y: 6.5, w: 12.35, h: 0.4, fontSize: 13, bold: true, color: C.muted, margin: 0, isTextBox: true });
  }
};
