// ===================================================================== v2 TAIL (appended by make_deck_v2.py)
// Phase 2 sections, final results, limitations, Q&A, references and closing for the FINAL v2 deck.
// Numbers: Documentation/13-17 (Phase 2), Simulation/S4_System/D/run_state_D.json (Phase D, read at build time),
// Hardware/FreeCAD/v2/enclosure_v2_report.txt. Images: Results/Waveforms, Hardware/Outputs, Presentation/assets/v2.
const fs = require("fs");
function pngSize(p) { const b = fs.readFileSync(p); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) }; }
function img(s, file, x, y, w, hmax) {
  const p = path.isAbsolute(file) ? file : path.join(ROOT, file);
  const d = pngSize(p);
  let ww = w, h = (w * d.h) / d.w;
  if (hmax && h > hmax) { h = hmax; ww = (h * d.w) / d.h; }
  s.addShape(pres.shapes.RECTANGLE, { x: x - 0.02, y: y - 0.02, w: ww + 0.04, h: h + 0.04, fill: { color: "FFFFFF" }, line: { color: "AAB2BD", width: 0.75 } });
  s.addImage({ path: p, x, y, w: ww, h });
  return { x, y, w: ww, h };
}
const WF = (f) => path.join(ROOT, "Results", "Waveforms", f);
const STD = (() => { try { return JSON.parse(fs.readFileSync(path.join(ROOT, "Simulation", "S4_System", "D", "run_state_D.json"), "utf8")); } catch (e) { return {}; } })();
const DM = (STD["build_D5:p1_230_full"] || {}).meas || null;
const DW = (STD["build_D5:p1_230_full"] || {}).wall || null;
const f = (k, d = 3, sc = 1) => (DM && DM[k] != null ? (DM[k] * sc).toFixed(d) : "n/a");
const ENCREP = fs.readFileSync(path.join(ROOT, "Hardware", "FreeCAD", "v2", "enclosure_v2_report.txt"), "utf8");
const DFIG = WF("D5_p1_230_full__integrated_full_load_230V.png");

// =====================================================================
// SECTION PHASE 2
// =====================================================================
ERA = "cur";
divider("Phase 2 — real parts and hardware", "The Phase 1 behavioural model became a design with real ICs, a real protection board, an integrated simulation, a PCB and an enclosure", "p2", "Documentation/13_Hardware_Mapping.md … 17_Phase2_Summary_and_Deliverables.md");
{
  const s = newSlide("p2", "What Phase 2 changed (Phase 1 → final design)", "Documentation/17_Phase2_Summary_and_Deliverables.md §1",
    "One-slide overview of Phase 2. Every row links to the doc where it is proven. The behavioural model stays frozen as the golden reference; the final design uses real ICs.");
  table(s, ["Area", "Phase 1 (historical)", "Final design (current)", "Doc"], [
    ["Inrush (G11)", "54.6 A vs 81.3 A mismatch", "Closed: bulk-charging peak vs line peak incl. X-cap ring", "14 §1"],
    ["Bridge / bypass diode", "RR2LAM6S (2 A, I_FSM 50 A)", "GBU8J bridge, 1N5408 bypass (hot restart 147.6 A [Sim])", "14 §1.1"],
    ["PFC start-up wind-up", "Open", "Closed: anti-wind-up diode Dvac V_AOUT→V_SNS; peak 439 V < 450 V", "14 §3.1"],
    ["AC brown-out", "Not modelled", "LT1248 EN line sense (off 66 / on 80 VAC) + L6599A LINE 380/300 V", "14 §3.4"],
    ["LLC controller", "Behavioural VCO / burst", "ST L6599A macromodel, unit-tested against its datasheet", "15 §1"],
    ["No-load ripple (R5)", { t: "69 mV p-p FAIL", v: "FAIL" }, { t: "45.2 mV p-p PASS (L6599A burst, R_fmax 1.69 kΩ)", v: "PASS" }, "15 §3.2"],
    ["Protection", "Behavioural blocks", "Real op-amp/comparator board + fault opto → L6599A DELAY", "15 §4"],
    ["Opto-open OVP at full load", { t: "≈ 21 V, no trip (O-S3c-1)", v: "FAIL" }, { t: "OVP 30.97 V → hiccup (G1 closed)", v: "PASS" }, "15 §4.3"],
    ["System simulation", "One-way cascade (integrated run failed)", { t: "Phase D: one netlist of the final design, 230 VAC → 24 V / 10 A (pre-charged steady state)", v: "PASS" }, "this deck"],
    ["Hardware", "None", "KiCad schematic, BOM, PCB, Gerbers, drawings, STEP, own enclosure", "16, drawings"],
  ], 0.5, 1.15, 12.4, [2.3, 3.2, 5.9, 1.0], { fontSize: 11, head: ST.p2.c });
}
{
  const s = newSlide("p2", "PFC real-part fixes (Phase B): start-up and brown-out", "Documentation/14_Phase_B_S1_S2_Real_Part_Fixes.md §3; Results/Waveforms/B_T02c_c1, B_T18b",
    "The PFC design (700 µH, 180 µF, LT1248) is unchanged; Phase B fixed what the real parts needed: diode ratings, start-up wind-up, brown-out behaviour.");
  img(s, WF("B_T02c_c1__PFC_startup_230V_final_B1b.png"), 0.5, 1.2, 6.1, 3.6);
  img(s, WF("B_T18b__AC_brownout_final.png"), 6.75, 1.2, 6.1, 3.6);
  text(s, bullets([
    "**Wind-up fix B1b** [C]: 1N4148 from V_AOUT to V_SENSE clamps the voltage-loop integrator while the bus is low; reverse-biased in regulation. Start-up peak 439 V < 450 V capacitor rating [Sim] (tight; not re-checked in the integrated run, which starts pre-charged)",
    "**Brown-out B2/B3** [C]: two-diode line sense → LT1248 EN (off ≈ 66 VAC, on ≈ 80 VAC) + L6599A LINE (LLC on > 380 V, off < 300 V): clean shutdown and one restart [Sim]. EN is **emulated** (the vendor model has no ENABLE)",
    "**Ratings:** hot restart 147.6 A [Sim] > 50 A I_FSM of RR2LAM6S → **GBU8J** bridge (8 A, 200 A) and **1N5408** bypass",
  ], 12.5), 0.5, 5.0, 12.4, 1.95);
}
{
  const s = newSlide("p2", "LLC with the real L6599A controller", "Documentation/15_Phase_C_L6599A_LLC.md §1–§3.5; Results/Waveforms/C2_a_full, C2_b3_noload_*",
    "The L6599A macro is our own datasheet-based model (no vendor LTspice model exists). Its oscillator law matches the behavioural VCO, so the S3a/S3b design carried over.");
  img(s, WF("C2_a_full__L6599A_LLC_400V_10A.png"), 0.5, 1.2, 6.2, 3.5);
  table(s, ["Quantity", "Result [Sim]"], [
    ["V_out at 10 A, 400 V bus", "23.997 V"], ["Ripple at 10 A", "43 mV p-p"], ["f_sw at 400 V / 300 V", "100.9 / 67.2 kHz"],
    ["LLC efficiency (no core loss)", "96.15 %"], ["ZVS at 0.3 µs dead time", "margin 200–219 ns"],
    ["Phase margin 10 A / 300 V / 0.1 A", "57° / 63° / 37°"], ["Light-load step 0.1→0.2 A", "±12 mV, damped"],
    [{ t: "No-load ripple, R_fmax 1.33 k → 1.69 k", b: true }, { t: "FAIL → 45.2 mV PASS", v: "PASS" }],
  ], 6.95, 1.2, 5.9, [3.4, 2.5], { fontSize: 11.5, head: ST.p2.c });
  text(s, bullets([
    "**Macro-model** [C]: oscillator (CF, RFmin), burst on STBY, soft start, two-level OCP on ISEN (0.8 V / 1.5 V latch), DELAY and LINE pins — each unit-tested against the datasheet table [A]",
    "**Why the no-load ripple now passes:** the real burst mode starts and stops at a defined frequency set by R_fmax (1.69 kΩ → burst at ≈ 130 kHz); the Phase 1 behavioural burst limit-cycled at ≈ 25 Hz",
  ], 12.5), 0.5, 4.95, 12.4, 1.95);
}
{
  const s = newSlide("p2", "The real protection board (secondary) and its timing", "Documentation/15_Phase_C_L6599A_LLC.md §4.1–§4.3; Results/Waveforms/C4_e3b_ovp10",
    "Timers are shown at the REAL time scale on the C4t timing bench (no switching); the switching bench uses scaled timers, labelled.");
  img(s, WF("C4_e3b_ovp10__opto_open_OVP_hiccup.png"), 7.0, 1.2, 5.85, 3.4);
  text(s, bullets([
    "**Parts:** LT1638 current amplifier (CC), LTC6702 comparators, LT1004 reference, one 3 s / 2 s timer, DC-OK comparator + relay",
    "**Fault path:** fault opto (PC817) → L6599A **DELAY** pin (> 3.5 V = stop, ≈ 1 s restart) → hiccup with auto-recovery",
    "**OTP:** bimetal switch 95 °C / 85 °C pulls L6599A **LINE** low (designed, not simulated on the switching bench)",
  ], 12.5), 0.5, 1.2, 6.3, 3.3);
  table(s, ["Protection (datasheet)", "Result [Sim]", "Verdict"], [
    ["Overload 13 A: shutdown > 3 s, auto-recovery (R19)", "trip 3.12 s, off 1.03 s, repeats", { t: "PASS", v: "PASS" }],
    ["1.2 Ω: CC, shutdown after 2 s (R20)", "CC 15.5 A, trip 2.04 s, off 1.06 s", { t: "PASS", v: "PASS" }],
    ["OVP 29–33 V (R21)", "30.94 V, hiccup; opto open at 10 A: 30.97 V", { t: "PASS", v: "PASS" }],
    ["DC OK (R24)", "opens 21.56 V, closes 22.07 V, no chatter", { t: "PASS", v: "PASS" }],
    ["Dead short 10 mΩ (R20)", "L6599A latches off (safe, needs power cycle)", { t: "LIMITATION", v: "PARTIAL" }],
  ], 0.5, 4.75, 12.4, [4.6, 5.6, 2.2], { fontSize: 11, head: ST.p2.c });
}
{
  const s = newSlide("p2", "Known limitation D-SC: dead short latches the controller off", "Documentation/15_Phase_C_L6599A_LLC.md §4.4–§4.6; Results/Waveforms/C4_e2s_short",
    "Say it directly: the output goes safely to 0 V, but it needs a power cycle instead of auto-recovering. Mechanism proven; three fixes tried; final decision: documented limitation, hardware test needed.");
  img(s, WF("C4_e2s_short__dead_short_LATCH_limitation.png"), 0.5, 1.2, 6.4, 3.7);
  text(s, bullets([
    "**What happens:** 10 mΩ short at the terminals → output capacitors dump → the output LC rings and the sensed current goes negative → the CC amplifier drives the frequency down to ≈ 88 kHz at the burst restart → tank current ≈ 38 A → ISEN > 1.5 V → **latch** [Sim + Calc]",
    "**Impact:** protection behaviour in one fault case only. Output safe (0 V); normal operation, overload and the 1.2 Ω short (CC + hiccup) are unaffected",
    "**Tried, not effective:** STBY offset (breaks the no-load ripple), anti-wind-up diode, smaller soft-start capacitor 0.47 / 0.22 µF",
    "**Next step (hardware):** ISEN filter or a burst-exit frequency clamp, verified by a real short test",
  ], 12.5), 7.1, 1.2, 5.8, 5.6);
}

// =====================================================================
// SECTION PHASE D: INTEGRATED SIMULATION
// =====================================================================
divider("Integrated simulation of the final design", "One LTspice netlist: final PFC (LT1248 + Phase B fixes) + L6599A LLC + real protection board — 230 VAC → 24 V / 10 A at full load in one run", "sys", "Simulation/S4_System/D/build_D.py · run_D.py · Results/Logs/S4D_*");
{
  const s = newSlide("sys", "How the integrated netlist is built", "Simulation/S4_System/D/build_D.py (every edit asserted), build_D5.py (start), bias_D2.py, build_D3.py (diagnostics); doc 13 §1.3 (L-S4-1 root cause)",
    "Explain the method and the start-up diagnosis; the result is on the next slide. Node 0 is the bus minus, exactly as in the validated stage benches, and the Y-capacitor is real hardware.");
  const blocks = [["AC 230 V / 50 Hz", "line + 20 µH, 0.05 Ω", "4A5568"], ["Front end + PFC", "final Phase B: LT1248, Dvac, EN brown-out", ST.s2.c], ["400 V bus", "180 µF, shared node", "4A5568"], ["LLC + L6599A", "final Phase C power stage", ST.s3a.c], ["Protection board", "LT1638, LTC6702, opto → DELAY", ST.s3c.c], ["24 V / 10 A", "2.4 Ω load", "4A5568"]];
  blocks.forEach((b, i) => {
    const x = 0.5 + i * 2.1;
    box(s, x, 1.3, 1.9, 1.2, b[2]);
    s.addText([{ text: b[0], options: { fontSize: 13, bold: true, color: WHITE, breakLine: true } }, { text: b[1], options: { fontSize: 10.5, color: WHITE } }], { x: x + 0.06, y: 1.33, w: 1.78, h: 1.14, margin: 0, valign: "middle", align: "center", isTextBox: true });
    if (i < blocks.length - 1) arrow(s, x + 1.92, 1.9, x + 2.08, 1.9, MUTED, 1.5);
  });
  text(s, bullets([
    "**Sources, unchanged:** PFC = frozen S2 230 V bench + Phase B edits (build_B.py); LLC = build_C4.c4_base() (the validated C4 bench) without its ideal 400 V source",
    "**Ground reference:** node 0 = bus minus (as in the LLC bench); the line neutral / PE becomes node NEUT. One node renamed — the same circuit. This also removes the Phase 1 failure cause (L-S4-1: floating secondary in a neutral-referenced netlist)",
    "**Added real part:** Y-capacitor CYISO1 2.2 nF primary–secondary (in the BOM). **Solver aid:** 10 MΩ NEUT–0 (40 µA, labelled)",
    "**Name clashes** renamed on the PFC side; LTspice treats X§U1 and XU1 as the same instance, so the LT1248 became UP (found in the first smoke run)",
    "**Case p1:** 230 VAC / 50 Hz, full load 10 A, 120 ms, 40 ns max step; measured over the last 2 cycles (80–120 ms), drift window 40–80 ms",
    "**Start-up diagnosis (6 cases):** the vendor LT1248 model starts its 7.5 V reference only from a solved DC operating point; earlier runs failed to solve it and started from all-zero, so the PFC never switched. Fix = **simulation initialisation only** (pre-charge .ic + solved stage operating points + Gmin stepping): a **pre-charged steady state**, no design change. Cold start not solvable in this netlist (LLC half) → start-up stays verified per stage",
  ], 12.5), 0.5, 2.8, 12.4, 4.1);
}
{
  const s = newSlide("sys", "Integrated result: 230 VAC → 24 V / 10 A in one netlist", "Simulation/S4_System/D/D5_p1_230_full.net; Results/Logs/S4D_D5_p1_230_full_*.log",
    "Say it directly: the complete final design converts 230 VAC into 24 V / 10 A in one netlist, with PF 0.993 and the bus regulated at 400 V. Be precise: pre-charged steady state, not a cold start; the 20 V dip at t = 0 is the L6599A soft start into the pre-charged output.");
  if (fs.existsSync(DFIG)) img(s, DFIG, 0.5, 1.2, 6.3, 5.6);
  table(s, ["Quantity [Sim] (80–120 ms)", "Value", "Reading"], [
    ["Output V / I", f("vo", 3) + " V / " + f("io", 2) + " A", { t: "24 V ±1 %", v: "PASS" }],
    ["Output ripple", f("vo_pp", 1, 1000) + " mVp-p", { t: "≤ 50 mV", v: "PASS" }],
    ["Bus avg (min–max)", f("vbus_avg", 1) + " V (" + f("vbus_min", 0) + "–" + f("vbus_max", 0) + ")", { t: "400 V", v: "PASS" }],
    ["PF / input current", f("pf", 4) + " / " + f("iin_rms", 3) + " A", { t: "> 0.93", v: "PASS" }],
    ["Pin → Pout / η", f("pin", 1) + " → " + f("po", 1) + " W / " + f("eta", 1, 100) + " %", { t: "94 % typ.", v: "PARTIAL" }],
    ["Max V_DS PFC / LLC", f("vds_pfc_max", 0) + " / " + f("vds_llc_lo_max", 0) + " V", { t: "650 V parts", v: "PASS" }],
    ["Rectifier V_R / protections", f("vr_d1_max", 1) + " V / latch " + f("lat_max", 0), { t: "100 V; no trip", v: "PASS" }],
  ], 7.0, 1.2, 5.85, [2.1, 2.15, 1.6], { fontSize: 10.5, head: ST.sys.c });
  text(s, bullets([
    "**Real power transfer:** AC line → PFC → 400 V bus → L6599A LLC (" + f("fsw", 1) + " kHz) → 24 V load; stable over 120 ms (bus drift " + (DM ? Math.abs(DM.vbus_avg - DM.vbus_avg0).toFixed(2) : "n/a") + " V)",
    "**Agrees with the stage benches:** C4 23.997 V, η_LLC 96.15 %; S2 PF 0.9932. η " + f("eta", 1, 100) + " % excludes bias and core losses",
    "**Limit (I-D1):** pre-charged start, 230 V only; no integrated cold start",
  ], 11.5), 7.0, 4.35, 5.85, 2.55);
}

// =====================================================================
// SECTION HARDWARE
// =====================================================================
ERA = "cur";
divider("Hardware design files (academic)", "Schematic, BOM, PCB, manufacturing data, drawings and our own enclosure — generated from one parts table", "hw", "Documentation/16_Hardware_KiCad_FreeCAD.md; Hardware/");
{
  const s = newSlide("hw", "Schematic and BOM: one source of truth", "Hardware/parts.py → gen_sch.py, gen_bom.py; Hardware/Outputs/SDR240_schematic.pdf (sheet 3 shown); doc 16 §1–§3",
    "Everything is generated from parts.py, so the schematic, BOM and PCB cannot drift apart. The netlist check compares kicad-cli's netlist with parts.py.");
  img(s, path.join(ROOT, "Presentation", "assets", "v2", "sch", "p04.png"), 0.5, 1.2, 7.6, 5.6);
  text(s, bullets([
    "**KiCad 10 project**, 6 functional sheets: input, PFC, LLC primary, LLC secondary, protection, aux supply",
    "**167 parts, 426 pins, 111 nets**; ERC **0 violations**; kicad-cli netlist = parts table (0 differences)",
    "Bug found by the isolation check: net SS used on both sides (primary–secondary short) → renamed SS_SEC",
    "**BOM:** 129 lines with manufacturer part numbers (e.g. Vishay GBU8J, ST L6599A, IPB65R420CFD); 16 parts are hardware additions not simulated (aux flyback, relay, fuse, terminals)",
    "Simulated parts and hardware parts kept separate in the BOM (Evidence column)",
  ], 12.5), 8.35, 1.2, 4.55, 5.6);
}
{
  const s = newSlide("hw", "PCB: 2-layer, 307 × 114 mm, isolation barrier, 100 % routed", "Hardware/Outputs/pcb/render_top.png, drc.rpt, necked_tracks.txt; doc 16 §4",
    "Be precise: files exist and are complete, the layout is a first pass. Necked power tracks are a documented must-fix before any prototype.");
  img(s, path.join(ROOT, "Hardware", "Outputs", "pcb", "render_top.png"), 0.5, 1.2, 12.35, 3.6);
  text(s, bullets([
    "**Placement:** primary | barrier (T1, T2, optocouplers, Y-cap, 5 mm keep-out) | secondary; net classes HV 1.0 / 1.5 mm, 10 A output 2.5 mm (2 oz)",
    "**Routing:** Freerouting 2.6, **0 unconnected**; HV spacing assumes conformal coating (IPC-2221B B4)",
  ], 12.5), 0.5, 5.0, 7.0, 1.9);
  box(s, 7.7, 5.0, 5.15, 1.9, "FDECEA", "B42332");
  text(s, "**Not for fabrication:** 138 DRC track-width errors = 0.15 mm autorouter segments on 10 power nets (must be re-routed with pours); creepage to IEC 62368-1 not verified; magnetics footprints approximate.", 7.8, 5.05, 4.95, 1.8, { fontSize: 12.5 });
}
{
  const s = newSlide("hw", "Manufacturing data set: available vs ready", "Hardware/Outputs/ (gerbers, drawings, pcb), Hardware/BOM, Hardware/KiCad/SDR240",
    "File availability is complete. Manufacturing readiness is not claimed: every drawing carries a NOT RELEASED banner.");
  table(s, ["Deliverable", "File(s)", "Available", "Ready for fab"], [
    ["Editable schematic + PCB", "Hardware/KiCad/SDR240/SDR240.kicad_pro, .kicad_sch (6 sheets), .kicad_pcb", { t: "YES", v: "PASS" }, { t: "first pass", v: "PARTIAL" }],
    ["BOM with part numbers", "Hardware/BOM/SDR240_BOM.csv / .md", { t: "YES", v: "PASS" }, { t: "magnetics custom", v: "PARTIAL" }],
    ["Footprints / libraries", "SDR240.pretty (6 custom magnetics), SDR240.kicad_sym, lib tables", { t: "YES", v: "PASS" }, { t: "approx. magnetics", v: "PARTIAL" }],
    ["Gerber X2 + job file", "Hardware/Outputs/gerbers/, SDR240_gerbers.zip", { t: "YES", v: "PASS" }, { t: "NO (DRC)", v: "FAIL" }],
    ["Drill (Excellon) + drill map", "gerbers/SDR240.drl, drawings/src/SDR240-drl_map.svg", { t: "YES", v: "PASS" }, { t: "NO (DRC)", v: "FAIL" }],
    ["Pick-and-place", "gerbers/SDR240-pos.csv (167 parts, top)", { t: "YES", v: "PASS" }, { t: "yes", v: "PASS" }],
    ["Fab / drill / assembly drawings", "Hardware/Outputs/drawings/SDR240_PCB_Fab_Assembly_Drawings.pdf (4 A3 sheets)", { t: "YES (new)", v: "PASS" }, { t: "NOT RELEASED", v: "FAIL" }],
    ["PCB 3D / STEP + renders", "Hardware/Outputs/pcb/SDR240.step, render_*.png", { t: "YES", v: "PASS" }, { t: "6 magnetics w/o 3D", v: "PARTIAL" }],
    ["Enclosure (editable) + drawing", "Hardware/FreeCAD/v2/*.FCStd, *.step, SDR240_Enclosure_v2_Drawing.pdf", { t: "YES (new)", v: "PASS" }, { t: "concept", v: "PARTIAL" }],
  ], 0.5, 1.15, 12.4, [2.6, 6.2, 1.5, 2.1], { fontSize: 10.5, head: ST.hw.c });
}
{
  const s = newSlide("hw", "Fabrication and assembly drawings", "Hardware/Outputs/drawings/SDR240_PCB_Fab_Assembly_Drawings.pdf (generated by Hardware/make_drawings.py)",
    "Sheet 1: outline, dimensions, stack-up, fab notes. Sheet 3: assembly view with reference designators and assembly notes.");
  img(s, path.join(ROOT, "Presentation", "assets", "v2", "fab", "p01.png"), 0.5, 1.2, 6.1, 4.4);
  img(s, path.join(ROOT, "Presentation", "assets", "v2", "fab", "p03.png"), 6.75, 1.2, 6.1, 4.4);
  text(s, bullets([
    "**4 A3 sheets:** fabrication (FR-4 1.6 mm, 2 oz, IPC-6012 Class 2), drill table (266 PTH + 1 NPTH), assembly top (all 167 parts top side), legend + key parts",
    "Assembly notes: reflow → THT → magnetics → HS1; trim leads ≤ 2.5 mm; conformal coating; every sheet: **NOT RELEASED FOR FABRICATION**",
  ], 12.5), 0.5, 5.8, 12.4, 1.15);
}
{
  const s = newSlide("hw", "Our own enclosure: flat DIN-rail housing designed around the board", "Hardware/FreeCAD/v2/gen_enclosure_v2.py, SDR240_Enclosure_v2_Drawing.pdf, enclosure_v2_report.txt",
    "This is our design, not a copy of the product case: the academic board is 307 mm long, so the housing is a wide, flat DIN-rail module. Thermal performance is not verified.");
  img(s, path.join(ROOT, "Presentation", "assets", "v2", "enc", "p01.png"), 0.5, 1.2, 7.3, 5.2);
  text(s, bullets([
    "**314 × 121 × 70 mm** + DIN clips; PC/ABS UL 94 V-0, 2.5 mm walls; base + snap-on cover, no screws",
    "**Board held by its edges** (ledges + 8 snap tabs) — the board has no mounting holes; 8 mm under-board space",
    "**Terminals** J1 (AC), J2 (24 V), J3 (DC OK) reachable through cover windows; hole over RV1 (output adjust)",
    "**Ventilation:** bottom inlet / top outlet slots 3600 mm² each + front slots; ≈ 16 W loss",
    "**Fit check:** all parts inside, 0 interferences, 15 mm to the cover (magnetics and heatsink as placeholder volumes)",
  ], 12.5), 8.0, 1.2, 4.9, 5.6);
}

// =====================================================================
// SECTION RESULTS (v2)
// =====================================================================
ERA = null;
divider("Final results", "Requirement status of the final design, with the evidence level and the design version behind each result", "res", "Documentation/06 §3, 17 §2, Phase D run (run_state_D.json)");
const RQv2 = [
  ["R1, R2", "24 V ±1 %, 10 A / 240 W", "integrated " + f("vo", 3) + " V / " + f("io", 2) + " A / " + f("po", 1) + " W; C4 23.997 V; cascade 23.998 V", "Integrated + stage", { t: "PASS", v: "PASS" }],
  ["R3, R8", "0–10 A; load reg. ±1 %", "±0.04 % (1–10 A); no load regulates in burst", "Stage (P1 + C2)", { t: "PASS", v: "PASS" }],
  ["R4", "15 A peak for 3 s", "no trip in 2.9 s; real board: OL trip 3.12 s", "Stage (P1, C4t)", { t: "PASS", v: "PASS" }],
  ["R5", "Ripple ≤ 50 mV p-p", "integrated " + f("vo_pp", 1, 1000) + " mV at 10 A; 43 mV (C2); no load 45.2 mV (L6599A)", "Integrated + stage", { t: "PASS", v: "PASS" }],
  ["R6", "Adjust 24–28 V", "28.004 V (Phase 1, C_z 4.7 nF)", "Historical", { t: "PARTIAL", v: "PARTIAL" }],
  ["R7, R9", "Line ±0.5 %; 88–264 VAC", "±0.005 % over 88–264 VAC", "Cascade (P1)", { t: "PASS", v: "PASS" }],
  ["R10, R11", "124–370 VDC; 47–63 Hz", "PFC regulates: 124 / 370 VDC; PF 0.9937 / 0.9904 at 47 / 63 Hz", "Stage (Phase B)", { t: "PASS (PFC)", v: "PASS" }],
  ["R12", "PF > 0.93", "integrated " + f("pf", 4) + " (230 V); stage 0.990–0.9995 over 88–264 V", "Integrated + stage", { t: "PASS", v: "PASS" }],
  ["R13", "Efficiency 94 % typ.", "integrated " + f("eta", 2, 100) + " % AC→DC [Sim] (bias excl.); stage product 93.73 % [Calc]", "Integrated", { t: "≈ typ.", v: "PARTIAL" }],
  ["R14", "AC current 1.3 A typ.", "integrated " + f("iin_rms", 3) + " A (230 V); 2.325 A (115 V)", "Integrated + stage", { t: "PASS", v: "PASS" }],
];
const RQv2b = [
  ["R15, R16", "Inrush 55 A; leakage < 1 mA", "54.6 A (230 V); 0.200 mA; definitions reconciled (G11)", "Stage S1", { t: "PASS", v: "PASS" }],
  ["R17", "Hold-up 20 ms", "39.5 ms (230 V)", "Cascade (P1)", { t: "PASS", v: "PASS" }],
  ["R18, R25", "Rise ≈ 60 ms; transients", "59.4 ms; −0.69 / +0.67 % (Phase 1 compensator)", "Historical", { t: "PARTIAL", v: "PARTIAL" }],
  ["R19", "Overload: > 3 s shutdown, auto-recovery", "3.12 s trip, 1.03 s off, hiccup (real board, real time)", "Stage C4t", { t: "PASS", v: "PASS" }],
  ["R20", "> 150 % / short: CC, auto-recovery", "1.2 Ω: CC 15.5 A, 2.04 s, hiccup; **10 mΩ: latches off**", "Stage C4 / C4t", { t: "PASS / LIMIT.", v: "PARTIAL" }],
  ["R21", "OVP 29–33 V", "30.94 V hiccup; opto open at 10 A 30.97 V", "Stage C4", { t: "PASS", v: "PASS" }],
  ["R22", "OTP 95 °C", "Thermal switch → LINE (designed)", "Design only", { t: "NOT SIM.", v: "NOTSIM" }],
  ["R23", "Input UVP / brown-out", "off 66 / on 80 VAC; LLC 300 / 380 V bus", "Stage (Phase B)", { t: "PASS", v: "PASS" }],
  ["R24", "DC OK", "21.56 V open / 22.07 V close, no chatter", "Stage C4t", { t: "PASS", v: "PASS" }],
  ["R26–R28", "Isolation, EMC, thermal", "Barrier laid out; not simulated / verified", "—", { t: "OUT OF SCOPE", v: "NOTSIM" }],
];
{
  const s = newSlide("res", "Final requirement status (1/2): output and input", "Documentation/06 §3, 17 §2; integrated values from Results/Logs/S4D_D5_p1_230_full_*.log",
    "Evidence column: 'Stage' = real-IC bench of the final design; 'Cascade' = Phase 1 one-way coupling; 'Historical' = Phase 1 behavioural model, not re-run. 'Integrated' = the one-netlist run of the final design (230 VAC, full load, pre-charged).");
  table(s, ["ID", "Requirement [A]", "Result", "Evidence", "Verdict"], RQv2, 0.5, 1.15, 12.4, [1.1, 2.9, 5.0, 1.8, 1.6], { fontSize: 11, head: ST.res.c });
}
{
  const s = newSlide("res", "Final requirement status (2/2): dynamics, protections, environment", "Documentation/06 §3, 15 §4, 17 §2",
    "State the two real gaps unprompted: dead-short latch (R20) and OTP not simulated (R22).");
  table(s, ["ID", "Requirement [A]", "Result", "Evidence", "Verdict"], RQv2b, 0.5, 1.15, 12.4, [1.1, 2.9, 5.0, 1.8, 1.6], { fontSize: 11, head: ST.res.c });
}
{
  const s = newSlide("res", "Does it work as a 24 V / 10 A supply? The evidence chain", "Stage benches (docs 08–15), Phase 1 cascade (doc 11), integrated run (Phase D), run kits (RunKits/_validation)",
    "Key interview answer: yes in simulation: every stage with the real ICs, and the complete final design in one netlist from 230 VAC to 24 V / 10 A (pre-charged steady state). Not claimed: integrated cold start, hardware, safety, EMC.");
  const lv = [
    ["Stage benches", "Each stage meets its targets with real ICs: PFC PF 0.993 at 400 V; L6599A LLC 23.997 V, η 96 %, ZVS; protections at real time scale", ST.s2.c],
    ["Integrated run (final design)", "One netlist, 230 VAC → " + f("vo", 3) + " V / " + f("io", 2) + " A, PF " + f("pf", 3) + ", η " + f("eta", 1, 100) + " %, ripple " + f("vo_pp", 0, 1000) + " mV — pre-charged steady state", ST.s3a.c],
    ["Phase 1 cascade (historical)", "Real PFC bus replayed into the LLC: 23.998–24.000 V over 88–264 VAC, ripple ≤ 29.1 mV, hold-up 39.5 ms", "6B7280"],
    ["Reproducible", "5 run kits re-run on 2026-12-09 reproduce the documented values (RunKits/_validation)", ST.ref.c],
  ];
  lv.forEach((l, i) => {
    const y = 1.3 + i * 1.12;
    s.addText(l[0], { x: 0.5, y, w: 3.2, h: 0.95, fontSize: 15, bold: true, color: WHITE, fill: { color: l[2] }, align: "center", valign: "middle", margin: 0.05, isTextBox: true });
    text(s, l[1], 3.9, y, 9.0, 0.95, { fontSize: 14, valign: "middle" });
  });
  box(s, 0.5, 5.85, 12.4, 1.0, "FFF6E5", "E3B341");
  text(s, "**Verdict:** every stage of the final design meets its targets with real ICs, and the complete design delivers 24 V / 10 A from 230 VAC in one netlist. **Not proven:** integrated cold start and other line voltages (I-D1), dead-short auto-recovery, OTP, thermal, EMC, safety, hardware.", 0.62, 5.9, 12.2, 0.92, { fontSize: 13 });
}

// =====================================================================
// SECTION LIMITATIONS (v2)
// =====================================================================
divider("Limitations and open issues", "What is a real design problem, what is a model limitation, and what is simply not verified", "lim");
{
  const s = newSlide("lim", "Open issues register: type and impact", "Documentation/15 §5, 16 §7, 17 §3; final report v2 §9",
    "Type: D = design problem, M = model limitation, U = unverified. None of them stops normal 24 V / 10 A operation in simulation; PCB and magnetics items block a physical build.");
  table(s, ["Issue", "Type", "Affects", "Impact"], [
    ["Integrated netlist runs only from a pre-charged state; LT1248 model needs a solved operating point (I-D1)", "M / U", "System sim", "No integrated cold start; integrated run at 230 V / full load only"],
    ["Dead short 10 mΩ latches the L6599A off (D-SC)", "D", "LLC protection", "One fault case; output safe, needs power cycle"],
    ["CC onset overshoot 17.1 A for ≈ 1 ms (G3)", "D (minor)", "Protection", "Slow overload ramp only; accepted"],
    ["Start-up, 28 V adjust, load step, OTP not re-run with the L6599A", "U", "LLC / system", "Phase 1 results stand"],
    ["PFC start-up peak 439 V vs 450 V rating (no-load bench); brown-out margin 10 V", "U", "PFC", "Reliability margin"],
    ["L6599A = own macro; LT1248 EN emulated; no core loss", "M", "Models", "Credibility / η optimistic"],
    ["Aux supply, relay, fuse, thermal switch not simulated", "U", "Bias / protection", "Hardware additions"],
    ["PCB: 0.15 mm power segments (138 DRC errors)", "D (layout)", "Hardware", "Blocks fabrication, not the simulation"],
    ["Creepage (IEC 62368-1), magnetics design, thermal, EMI", "U / D", "Hardware", "Blocks a safe prototype"],
    ["Enclosure: thermal and IP rating not verified", "U", "Mechanical", "Concept level"],
  ], 0.5, 1.15, 12.4, [5.6, 1.3, 1.9, 3.6], { fontSize: 11, head: ST.lim.c });
}
{
  const s = newSlide("lim", "Model-level limitations and assumptions", "Documentation/08 §7, 09 §10, 10 §8.6, 15 §1, 16 §2",
    "Structural limits of the simulation, not bugs.");
  const cols = [
    ["Models", ["Semiconductors at 27 °C; no thermal model", "L6599A: own datasheet-based macro (no vendor model); LT1248 vendor model without ENABLE (emulated)", "Inductors / transformer linear, no core loss in transients", "PC817 CTR fixed (no spread)"]],
    ["Simplifications", ["Ideal 15 V / 12 V bias sources (aux flyback is hardware-only)", "Time-scaled timers on the switching benches (labelled); real time on the timing bench", "Integrated netlist: pre-charged start only (no cold operating point for the LLC half)"]],
    ["Measurement", ["No PCB parasitics, no 20 MHz ripple bandwidth limit", "EMC, isolation, temperature coefficient not simulated", "Efficiency excludes the bias supplies and core losses"]],
  ];
  cols.forEach((c, i) => {
    const x = 0.5 + i * 4.18;
    box(s, x, 1.25, 3.98, 0.5, ST.lim.c);
    s.addText(c[0], { x, y: 1.25, w: 3.98, h: 0.5, fontSize: 15, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
    box(s, x, 1.8, 3.98, 5.05, TINT);
    text(s, bullets(c[1], 12.5), x + 0.1, 1.9, 3.8, 4.9);
  });
}

// =====================================================================
// SECTION Q&A (v2)
// =====================================================================
divider("Technical interview Q&A", "Likely questions with short answers grounded in the results (Phase 1 answers kept where still valid)", "qa");
function qa(title, pairs, notes) {
  const s = newSlide("qa", title, null, notes);
  pairs.forEach((p, i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.5 + col * 6.25, y = 1.2 + row * 1.9;
    box(s, x, y, 6.05, 1.78, TINT);
    text(s, [{ text: "Q · " + p[0], options: { fontSize: 13, bold: true, color: ST.s3a.c, breakLine: true } }, ...rich(p[1], { fontSize: 12, color: INK })], x + 0.1, y + 0.05, 5.85, 1.7);
  });
}
qa("Q&A 1/4: topology and power stage", [
  ["Is this Mean Well's circuit?", "No. The datasheet shows only function blocks [A]; the DC-DC topology is not stated [D]. I chose a CCM boost PFC + LLC half-bridge, standard for 240 W / 94 % supplies [C]."],
  ["Why a 400 V bus?", "It must exceed the highest line peak, 264·√2 = 373 V, plus ripple. 400 V leaves margin; OVP stays below the 450 V capacitor rating."],
  ["How does the PFC get PF ≈ 1?", "The LT1248 multiplier shapes the current reference like |v_in|; the fast current loop forces the average inductor current to follow it; the slow voltage loop sets the amplitude. PF 0.993 at 230 V [Sim]."],
  ["Why change the bridge diodes?", "A hot restart (NTC still hot) gives 147.6 A [Sim], above the 50 A I_FSM of RR2LAM6S. GBU8J (200 A) and a 1N5408 bypass fix it."],
  ["How is the turns ratio chosen?", "Gain 1 at nominal: n = (V_bus/2)/(V_o + V_F) = 200/24.76 = 8.08 → n = 8, just above resonance, in the inductive (ZVS) region [Calc]."],
  ["How do you know you have ZVS?", "V_DS of the incoming switch is at the body-diode level before its gate rises — at all 51 sweep points (Phase 1) and with the real 0.3 µs dead time: 200–219 ns margin [Sim]."],
], "Each answer cites a number from the slides.");
qa("Q&A 2/4: controller, loop and protection", [
  ["Why the L6599A?", "Direct frequency control with the same oscillator law as my behavioural VCO, so the tank and loop design carried over; it adds burst mode, two-level OCP, DELAY and LINE pins [A]."],
  ["Why does no-load ripple pass now?", "The real burst mode regulates at a defined burst frequency (R_fmax 1.69 kΩ → ≈ 130 kHz): 45.2 mV p-p. The Phase 1 behavioural burst limit-cycled at ≈ 25 Hz (≈ 130 mV p-p full cycle)."],
  ["What are the phase margins?", "With the real opto: 57° at 10 A (4.9 kHz), 63° at 300 V, 37° at 0.1 A — accepted with a damped ±12 mV light-load step [Sim]."],
  ["How do the 3 s / 2 s timers work?", "One secondary timer capacitor: overload flag charges it to trip after 3 s, CC detection after 2 s; the fault opto pulls L6599A DELAY > 3.5 V, which stops switching and restarts after ≈ 1 s → hiccup."],
  ["What happens if the feedback opto opens?", "The output rises; the separate OVP comparator trips at 30.97 V even at full load and the supply hiccups (the Phase 1 gap O-S3c-1 is closed)."],
  ["What about a dead short?", "The controller latches off (safe, 0 V) instead of auto-recovering: the output LC ring makes the CC loop restart at ≈ 88 kHz → 38 A tank current → 1.5 V latch. Documented; fix needs a hardware test."],
], "If asked about the dead short, explain the mechanism and the next step; don't defend it.");
qa("Q&A 3/4: integrated simulation and results", [
  ["Did you simulate the whole supply?", "Yes: each stage with the real ICs, and the complete final design in one netlist — 230 VAC in, 24.00 V / 10 A out, PF 0.993. It starts from a pre-charged state; a cold start is verified per stage only."],
  ["Why is the integrated run so hard?", "Two switching converters, ~170 parts. Diagnosis: the LT1248 vendor model needs a solved operating point, which only the pre-charged state gives (with Gmin stepping). Fix was initialisation only — no circuit change."],
  ["What is the efficiency?", "93.1 % AC→DC in the integrated run [Sim] (LLC 96.2 %, front end + PFC 96.8 %); bias and core losses excluded. Datasheet 94 % typ."],
  ["Why is hold-up 39.5 ms, not 20 ms?", "Set by the 180 µF bulk capacitor and the LLC regulating down to a 223 V bus (Phase 1 cascade). At +20 ms the bus is still 322 V."],
  ["How did you make sure the numbers are real?", "All tables come from LTspice logs by script; failed runs kept; netlist edits asserted; 5 run kits re-run and reproduced."],
  ["What would you do next?", "Simulation: integrated runs at 88 / 264 VAC. Hardware: hand-route the power loops, magnetics, safety spacing; then a prototype."],
], "End on the next-steps answer.");
qa("Q&A 4/4: hardware and mechanics", [
  ["Can the PCB be manufactured?", "All files exist (Gerbers, drill, pick-and-place, drawings, STEP), but it is NOT released: 0.15 mm autorouter segments on power nets, creepage not verified, magnetics footprints approximate."],
  ["Why is the board so big?", "Single-board academic layout with a 5 mm isolation barrier and generous HV spacing; 307 × 114 mm. A product would use a denser, multi-board layout."],
  ["Why not the original enclosure?", "We designed our own power supply to the electrical specification; the housing is designed around our board: flat DIN-rail module 314 × 121 × 70 mm."],
  ["How is the board held without mounting holes?", "By its edges: ledges under both long edges and snap tabs above (all parts ≥ 4 mm from the edge), 8 mm under-board space, leads trimmed ≤ 2.5 mm."],
  ["How is it cooled?", "Natural convection, bottom inlet and top outlet slots (3600 mm² each) for ≈ 16 W loss. Not thermally verified."],
  ["What is in the BOM that is not simulated?", "16 parts: aux flyback (TNY285), DC-OK relay, fuse, terminals, thermal switch, etc. Marked in the BOM Evidence column."],
], "Keep file availability and fabrication readiness separate.");

// =====================================================================
// SECTION REFERENCES (v2)
// =====================================================================
divider("Project files and references", "Current deliverables first; Phase 1 files kept unchanged as history", "ref");
{
  const s = newSlide("ref", "Deliverables index (final state)", "SUBMISSION_INDEX.md in the project root lists the same files",
    "v2 files are the current ones; v1 deck and the two Phase 1 PDFs stay unchanged as the historical record.");
  table(s, ["Deliverable", "Path"], [
    ["Final presentation (this deck)", "Presentation/SDR240_Final_Presentation_v2.pptx"],
    ["Final report (Phase 1 + 2)", "Documentation/Final_Reports_v2/SDR240_Final_Project_Report_v2.pdf"],
    ["Phase 1 reports / deck (historical)", "Documentation/Final_Reports/01_…, 02_… .pdf; Presentation/SDR240_Project_Presentation.pptx"],
    ["Design documents", "Documentation/01 … 17 (Phase 2: 13 mapping, 14 PFC fixes, 15 L6599A LLC, 16 hardware, 17 summary)"],
    ["Integrated simulation", "Simulation/S4_System/D/ (build_D.py, build_D5.py, bias_D2.py, build_D3.py, run_D.py, D5_p1_230_full.net); Results/Logs/S4D_*"],
    ["Run kits", "RunKits/ (5 kits, run_kit.py, README, _validation logs)"],
    ["Hardware", "Hardware/parts.py + generators; KiCad/SDR240/; BOM/; Outputs/ (gerbers, drawings, pcb, schematic)"],
    ["Mechanical", "Hardware/FreeCAD/v2/ (enclosure v2: FCStd, STEP, drawing PDF); v1 files in Hardware/FreeCAD/ (history)"],
    ["Checkpoints", "PROGRESS_FINAL.md, Simulation/S3_LLC/C/PROGRESS_C.md"],
  ], 0.5, 1.15, 12.4, [3.4, 9.0], { fontSize: 11.5, head: ST.ref.c });
}

// closing
{
  SN++;
  const s = pres.addSlide({ masterName: "DARK" });
  s.addText("Summary", { x: 0.8, y: 0.9, w: 11.5, h: 0.8, fontFace: "Cambria", fontSize: 40, bold: true, color: WHITE, margin: 0, isTextBox: true });
  const pts = [
    ["Designed", "Boost PFC (LT1248) + LLC half-bridge (L6599A) + real protection board, sized by documented calculations"],
    ["Verified", "Stage benches with archived logs; real-IC benches at real time scale; 5 reproducible run kits"],
    ["Integrated", "The complete final design in one netlist: 230 VAC → 24 V / 10 A, PF 0.993, η 93.1 % (pre-charged steady state)"],
    ["Built (files)", "KiCad schematic, BOM, PCB, Gerbers, drawings, STEP and our own enclosure — academic, not released"],
    ["Honest", "Dead short latches off; OTP not simulated; PCB power tracks, magnetics, safety and thermal are future work"],
  ];
  pts.forEach((p, i) => {
    const y = 1.9 + i * 0.95;
    s.addText(p[0], { x: 0.8, y, w: 2.2, h: 0.75, fontSize: 17, bold: true, color: WHITE, fill: { color: [ST.s2.c, ST.s3a.c, ST.sys.c, ST.hw.c, ST.s3c.c][i] }, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(p[1], { x: 3.2, y, w: 9.3, h: 0.75, fontSize: 15, color: "DCE2EA", valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText("Thank you — questions welcome", { x: 0.8, y: 6.7, w: 11.5, h: 0.5, fontSize: 18, color: "9AA6B5", margin: 0, isTextBox: true });
}

pres.writeFile({ fileName: OUT }).then((f) => console.log("written", f, "slides:", SN));
