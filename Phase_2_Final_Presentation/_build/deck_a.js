// deck_a.js - sections 1-5: title/target, Phase 1 -> 2, protection, integrated system, individual stages
module.exports = function (pres, L, FIG) {
  const C = L.COL;
  const SIM = "Actual LTspice Simulation Result (re-plotted from RAW)";
  // small labelled explanation panel for graphs
  const explain = (s, x, y, w, h, items, o = {}) => {
    L.box(s, x, y, w, h, C.tint, null);
    const runs = [];
    items.forEach(([k, v], i) => {
      runs.push({ text: k + "  ", options: { bold: true, color: C.teal, fontSize: o.fs || 12.5 } });
      runs.push(...L.runs(v, { color: C.ink, fontSize: o.fs || 12.5 }));
      runs[runs.length - 1].options.breakLine = i < items.length - 1;
      if (i < items.length - 1) runs[runs.length - 1].options.paraSpaceAfter = 5;
    });
    s.addText(runs, { x: x + 0.12, y: y + 0.08, w: w - 0.24, h: h - 0.16, valign: "top", margin: 0, isTextBox: true });
  };
  const conceptPill = (s, x, y, t = "Simplified Conceptual Illustration") => L.tag(s, x, y, t.toUpperCase(), C.amber, { fs: 9, h: 0.26 });
  const verdict = (t) => ({ t, b: true, c: t.startsWith("PASS") ? C.green : t.startsWith("LIMIT") || t.startsWith("NOT") ? C.red : C.amber });

  // ======================= 1. TITLE + DESIGN TARGET =======================
  L.section = "1 · Title and design target"; pres.addSection({ title: L.section });
  {
    const s = L.newSlide(null, { dark: true, notes:
      "Open with the goal: a 240 W, 24 V / 10 A DIN-rail supply of the SDR-240-24 type, designed by us from the datasheet target. " +
      "Phase 1 proved the concept with behavioural models. Phase 2 moved it to real controller ICs, a real protection board, an integrated system simulation and complete hardware design files. " +
      "Be clear from the first minute: everything shown is simulation and design data. No board has been built or measured. Transition: the target values we designed against." });
    s.addText("SDR-240-24-Type\n240 W DIN-Rail Power Supply", { x: 0.6, y: 0.85, w: 7.4, h: 1.5, fontFace: "Cambria", fontSize: 36, bold: true, color: C.white, margin: 0, valign: "top", isTextBox: true });
    s.addText("Phase 2 Final Design — protection, integrated simulation, hardware and enclosure", { x: 0.6, y: 2.45, w: 7.2, h: 0.8, fontSize: 18, color: "BFD7DC", margin: 0, valign: "top", isTextBox: true });
    const specs = [["24", "V", "output voltage"], ["10", "A", "output current"], ["240", "W", "output power"], ["88–264", "VAC", "input range, PF > 0.93"]];
    specs.forEach((q, i) => {
      const x = 0.6 + (i % 2) * 3.6, y = 3.55 + Math.floor(i / 2) * 1.45;
      L.box(s, x, y, 3.4, 1.25, "263445", null);
      s.addText([{ text: q[0], options: { fontSize: 32, bold: true, color: "F2B45A" } }, { text: " " + q[1], options: { fontSize: 18, bold: true, color: "F2B45A" } }],
        { x: x + 0.15, y: y + 0.08, w: 3.1, h: 0.65, margin: 0, isTextBox: true });
      s.addText(q[2], { x: x + 0.15, y: y + 0.74, w: 3.1, h: 0.4, fontSize: 13, color: "C9D3DD", margin: 0, isTextBox: true });
    });
    const f = FIG("01_Project_Overview", "pcb_3d_iso_title.png");
    const [pw_, ph_] = require("./deck_lib").pngSize(f); var ih_ = 5.0 * ph_ / pw_; s.addImage({ path: f, x: 7.95, y: 1.6, w: 5.0, h: ih_, altText: "Project 3D render of the SDR240 PCB (KiCad)" });
    L.tag(s, 7.95, 1.6 + ih_ + 0.08, "PROJECT 3D RENDER", C.violet, { fs: 9, h: 0.26 });
    s.addText("KiCad 3D view of the designed 2-layer board, 307 × 114 mm (design data, not a built prototype)", { x: 9.75, y: 1.6 + ih_ + 0.05, w: 3.2, h: 0.6, fontSize: 11, color: "C9D3DD", margin: 0, isTextBox: true });
    require("./deck_lib").USED.push([s._no, "Figures/01_Project_Overview/pcb_3d_iso_title.png", "Project 3D Render"]);
  }
  {
    const s = L.newSlide("Design target: what the supply must deliver", { kicker: "Design target", src: "Documentation/02_Datasheet_Analysis.md, 06_Test_and_Validation_Plan.md (requirements R1–R24)", notes:
      "The requirement list comes from the SDR-240-24 datasheet, which we used only as a target specification; the circuit is our own design. " +
      "Point at the chain: AC input and EMI filter, inrush limiting, bridge, boost PFC to a 400 V bus, then an isolated LLC half-bridge down to 24 V. " +
      "The right-hand table is the requirement, not a result. Results come later, each with its evidence. Transition: what changed between Phase 1 and Phase 2." });
    // power chain
    const blocks = [["AC input", "88–264 VAC\n47–63 Hz", C.grey2], ["EMI + inrush", "fuse, CM choke,\nNTC 5 Ω", C.grey2], ["Bridge", "GBU8J", C.grey2], ["Boost PFC", "LT1248\n→ 400 V bus", C.amber2], ["LLC half-bridge", "L6599A\nisolated", C.teal2], ["24 V output", "10 A, 240 W", C.green2]];
    const bw = 1.78, gap = 0.27;
    blocks.forEach((b, i) => {
      const x = 0.5 + i * (bw + gap);
      L.block(s, x, 1.45, bw, 1.15, b[0], b[1], b[2], C.rule, { hs: 14, bs: 12 });
      if (i < blocks.length - 1) L.arrow(s, x + bw + 0.02, 2.02, x + bw + gap - 0.02, 2.02, C.muted);
    });
    L.box(s, 8.66, 1.3, 0.04, 1.45, C.red, null, { round: false });
    s.addText("isolation barrier", { x: 8.0, y: 2.72, w: 1.4, h: 0.3, fontSize: 11, color: C.red, align: "center", margin: 0, isTextBox: true });
    conceptPill(s, 0.5, 3.0);
    s.addText("Power path of the design (block level)", { x: 3.1, y: 2.99, w: 4, h: 0.3, fontSize: 11, color: C.muted, margin: 0, isTextBox: true });
    L.table(s, ["Requirement (target)", "Value"], [
      ["Output voltage / current / power", "24 V ±1 %, 0–10 A, 240 W"],
      ["Output adjust · ripple", "24–28 V · ≤ 50 mVp-p"],
      ["Peak load", "15 A for 3 s, no shutdown"],
      ["Input · frequency · PF", "88–264 VAC (124–370 VDC) · 47–63 Hz · > 0.93"],
      ["Efficiency · hold-up", "94 % typ. · ≥ 20 ms at full load"],
    ], 0.5, 3.55, 7.2, [3.6, 3.6], { fontSize: 13, rowH: 0.42 });
    L.table(s, ["Protection (target)", "Behaviour"], [
      ["Overload 110–150 %", "shut down after 3 s, auto-restart"],
      ["Short / > 150 %", "constant current, then shutdown"],
      ["Over-voltage", "29–33 V, hiccup restart"],
      ["Input brown-out", "clean stop and single restart"],
      ["DC OK", "relay contact, opens on output fail"],
    ], 7.95, 3.55, 4.9, [2.3, 2.6], { fontSize: 13, rowH: 0.42, head: C.red });
  }
  {
    const s = L.newSlide("Phase 1 → Phase 2: from behavioural models to real parts and hardware", { kicker: "Phase comparison", src: "Documentation/17_Phase2_Summary_and_Deliverables.md §1; docs 14, 15, 16", notes:
      "Phase 1 used behavioural blocks: an ideal VCO for the LLC, behavioural protection logic and weak bridge diodes. " +
      "Phase 2 replaced each block with a real IC model or a real part and closed the open gaps. " +
      "Key point: the no-load ripple changed from FAIL to PASS (45.2 mVp-p) only because the real L6599A burst mode replaced the behavioural one. " +
      "Also stress the bottom row: hardware files now exist, but nothing was fabricated. Transition: protection, the main Phase 2 work." });
    const rows = [
      ["LLC controller", "behavioural VCO and burst", "ST L6599A macromodel (unit-tested)"],
      ["Protection", "behavioural logic blocks", "real board: LT1638, 3× LTC6702, LT1004 + fault opto → DELAY"],
      ["No-load ripple", "69 mVp-p — FAIL", "45.2 mVp-p — PASS (L6599A burst mode)"],
      ["PFC start-up / brown-out", "wind-up open · brown-out not modelled", "Dvac anti-wind-up · EN line sense · LINE 380/300 V"],
      ["Bridge + bypass diode", "RR2LAM6S (2 A, 50 A surge)", "GBU8J bridge · 1N5408 bypass (200 A surge)"],
      ["System simulation", "one-way stage cascade", "full integrated schematic, PFC + LLC + protection"],
      ["Hardware", "none", "KiCad schematic, BOM, PCB, Gerbers, STEP, enclosure"],
    ];
    s.addText("PHASE 1", { x: 2.85, y: 1.2, w: 4.0, h: 0.35, fontSize: 14, bold: true, color: C.muted, align: "center", margin: 0, isTextBox: true });
    s.addText("PHASE 2 (FINAL)", { x: 7.65, y: 1.2, w: 5.2, h: 0.35, fontSize: 14, bold: true, color: C.teal, align: "center", margin: 0, isTextBox: true });
    rows.forEach((r, i) => {
      const y = 1.62 + i * 0.73;
      s.addText(r[0], { x: 0.5, y, w: 2.25, h: 0.6, fontSize: 14, bold: true, color: C.ink, valign: "middle", margin: 0, isTextBox: true });
      L.block(s, 2.85, y, 4.0, 0.6, r[1], null, C.grey2, null, { hs: 13, hc: C.muted });
      L.arrow(s, 6.92, y + 0.3, 7.58, y + 0.3, C.teal, { w: 2 });
      L.block(s, 7.65, y, 5.2, 0.6, r[2], null, i === 2 ? C.green2 : C.teal2, null, { hs: 13, hc: C.ink });
    });
    conceptPill(s, 0.5, 6.75, "Summary diagram of project changes");
  }

  // ======================= 3. PROTECTION =======================
  L.section = "3 · Protection system"; pres.addSection({ title: L.section });
  {
    const s = L.newSlide("Protection architecture: one fault path from the secondary to the L6599A", { kicker: "Protection system", src: "Hardware/BOM (refs), Documentation/15_Phase_C_L6599A_LLC.md §4, 14 §3.4", notes:
      "All output protections are sensed on the secondary side, on the real protection board. They share one path back across the barrier: the fault optocoupler U3 charges the L6599A DELAY pin. " +
      "Above 3.5 V the controller stops; it restarts only after DELAY has discharged below 0.33 V. That gives the hiccup behaviour without extra primary logic. " +
      "Current limiting is different: it acts through the normal feedback loop, through an OR-diode into the LT1431 cathode. " +
      "Brown-out is on the primary side: LT1248 EN for the PFC, L6599A LINE for the LLC. Transition: overload first." });
    // secondary sense
    L.block(s, 0.5, 1.45, 2.6, 0.95, "Output current", "RSH3 3 mΩ shunt", C.white, C.rule);
    L.block(s, 0.5, 2.6, 2.6, 0.95, "Output voltage", "ROV15 112k / ROV25 10k", C.white, C.rule);
    L.block(s, 3.6, 1.45, 3.0, 2.1, "Secondary protection board", "U7 LT1638 current amplifier\nU8–U10 LTC6702 comparators\nU6 LT1004 2.5 V reference\nRTA5 / CT5 timer", C.red2, C.red, { bs: 12 });
    L.arrow(s, 3.12, 1.92, 3.58, 1.92, C.red); L.arrow(s, 3.12, 3.07, 3.58, 3.07, C.red);
    L.block(s, 7.15, 1.75, 1.6, 1.0, "U3 PC817", "fault opto", C.white, C.red);
    L.arrow(s, 6.62, 2.25, 7.13, 2.25, C.red, { label: "fault", ly: -0.05 });
    L.box(s, 8.95, 1.3, 0.04, 2.45, C.red, null, { round: false });
    s.addText("isolation", { x: 8.45, y: 3.78, w: 1.05, h: 0.3, fontSize: 11, color: C.red, align: "center", margin: 0, isTextBox: true });
    L.block(s, 9.35, 1.45, 3.5, 1.6, "U2 L6599A — DELAY pin", "> 3.5 V: stop switching\n< 0.33 V: soft restart\n(CDLY2 2.2 µF, RDLY2 191k)", C.teal2, C.teal);
    L.arrow(s, 8.77, 2.25, 9.33, 2.25, C.red);
    // CC path
    L.block(s, 3.6, 4.0, 3.0, 0.85, "Constant-current limit", "via DCC3 into U4 LT1431 cathode", C.amber2, C.amber);
    L.arrow(s, 5.1, 3.57, 5.1, 3.98, C.amber);
    L.block(s, 7.15, 4.0, 1.6, 0.85, "U5 PC817", "feedback opto", C.white, C.amber);
    L.arrow(s, 6.62, 4.42, 7.13, 4.42, C.amber); L.arrow(s, 8.77, 4.42, 9.33, 4.42, C.amber);
    L.block(s, 9.35, 4.0, 3.5, 0.85, "L6599A frequency rises", "output current held at 15.5 A", C.teal2, C.teal);
    // primary brown-out
    L.block(s, 0.5, 5.3, 5.6, 0.95, "Primary: PFC brown-out", "U1 LT1248 EN: RLS1 3M / RLS2 116k / CENA1 270n → off 66, on 80 VAC", C.blue2, C.blue, { bs: 12 });
    L.block(s, 6.35, 5.3, 6.5, 0.95, "Primary: LLC bus under-voltage", "U2 L6599A LINE, RLN1–3 3 × 2.05M / RLN4 25.5k → start at 380 V, stop below 300 V", C.blue2, C.blue, { bs: 12 });
    conceptPill(s, 0.5, 6.5, "Signal-flow diagram (simplified, real reference designators)");
  }
  // ---- overload ----
  {
    const s = L.newSlide("Overload 110–150 %: the problem and the timer mechanism", { kicker: "Protection · overload", src: "Hardware/BOM (secondary protection board); Documentation/15 §4; requirement R4/R19", notes:
      "Problem: a sustained overload of 11 to 15 A overheats the rectifiers, the transformer and the output capacitors, but the specification allows 15 A peaks for up to 3 s. So we need a delay, not an instant trip. " +
      "Mechanism: the shunt voltage is amplified, a comparator flags overload above 11 A, releasing below 10.5 A. While flagged, the RC timer charges; at the threshold the fault opto drives DELAY and the converter stops. " +
      "DELAY then discharges, and the converter restarts; if the overload is still there the cycle repeats (hiccup). The left drawing is a concept sketch, not measured data." });
    // conceptual waveform (shapes)
    L.box(s, 0.5, 1.35, 5.9, 4.55, C.tint, null);
    s.addText("Load current", { x: 0.65, y: 1.45, w: 2, h: 0.3, fontSize: 12, bold: true, color: C.ink, margin: 0, isTextBox: true });
    const base = 3.35;
    L.box(s, 0.9, base - 0.55, 1.1, 0.55, C.blue2, null, { round: false });
    L.box(s, 2.0, base - 1.2, 2.4, 1.2, "F4C9A3", null, { round: false });
    L.box(s, 4.4, base - 0.05, 1.0, 0.05, C.muted, null, { round: false });
    L.box(s, 5.4, base - 1.2, 0.8, 1.2, "F4C9A3", null, { round: false });
    s.addText("10 A", { x: 0.9, y: base - 0.5, w: 1.1, h: 0.3, fontSize: 11, align: "center", color: C.ink, margin: 0, isTextBox: true });
    s.addText("13 A overload", { x: 2.0, y: base - 1.15, w: 2.4, h: 0.3, fontSize: 11, align: "center", color: C.ink, margin: 0, isTextBox: true });
    s.addText("off", { x: 4.4, y: base - 0.35, w: 1.0, h: 0.28, fontSize: 11, align: "center", color: C.muted, margin: 0, isTextBox: true });
    s.addText("retry", { x: 5.4, y: base - 1.15, w: 0.8, h: 0.3, fontSize: 11, align: "center", color: C.ink, margin: 0, isTextBox: true });
    L.arrow(s, 2.0, base + 0.3, 4.4, base + 0.3, C.red, { label: "≈ 3 s allowed", ly: 0.55, lc: C.red });
    L.arrow(s, 4.4, base + 0.3, 2.0, base + 0.3, C.red);
    s.addText("Timer voltage", { x: 0.65, y: 4.25, w: 2, h: 0.3, fontSize: 12, bold: true, color: C.ink, margin: 0, isTextBox: true });
    s.addShape(pres.shapes.LINE, { x: 2.0, y: 4.65, w: 2.4, h: 0.55, flipV: true, line: { color: C.violet, width: 2.25 } });
    s.addShape(pres.shapes.LINE, { x: 0.9, y: 4.75, w: 5.3, h: 0, line: { color: C.red, width: 1, dashType: "dash" } });
    s.addText("trip threshold", { x: 4.55, y: 4.42, w: 1.6, h: 0.28, fontSize: 11, color: C.red, margin: 0, isTextBox: true });
    s.addText("Risk without it: rectifier, transformer and capacitor overheating during a long overload.", { x: 0.65, y: 5.38, w: 5.6, h: 0.5, fontSize: 12, color: C.ink, margin: 0, isTextBox: true });
    L.tag(s, 0.5, 6.0, "ILLUSTRATIVE WAVEFORM — NOT MEASURED DATA", C.amber, { fs: 9, h: 0.26 });
    // mechanism flow
    const fl = [["RSH3 3 mΩ", "senses Io"], ["U7A LT1638", "amplifies shunt voltage"], ["LTC6702 flag", "> 11 A set · < 10.5 A clear"], ["Timer RTA5 1.33M · CT5 10 µF", "≈ 3 s to threshold"], ["U3 fault opto → DELAY", "> 3.5 V: L6599A stops"], ["DELAY discharge", "< 0.33 V: soft restart"]];
    s.addText("Final mechanism", { x: 6.85, y: 1.3, w: 5.9, h: 0.35, fontSize: 15, bold: true, color: C.teal, margin: 0, isTextBox: true });
    fl.forEach((q, i) => {
      const y = 1.72 + i * 0.73;
      L.block(s, 6.85, y, 6.0, 0.58, q[0] + "  —  " + q[1], null, i >= 4 ? C.teal2 : C.red2, null, { hs: 13 });
      if (i < fl.length - 1) L.arrow(s, 9.85, y + 0.59, 9.85, y + 0.72, C.muted);
    });
    conceptPill(s, 6.85, 6.15, "Signal-flow diagram (simplified)");
  }
  {
    const s = L.newSlide("Overload result: trips after 3.12 s, restarts, trips again", { kicker: "Protection · overload", src: "Results/Logs/S3C_C4t_t1_* (C4t bench, real time scale); Documentation/15 §4.2", notes:
      "Condition: the real protection board at real time scale, load stepped to 13 A. This bench has no switching; the power stage is represented by its averaged output, so seconds-long timers can be simulated. " +
      "Read the graph: orange is load current, purple the timer, red the DELAY pin. The timer ramps for 3.12 s, DELAY rises past 3.5 V, the output stops for 1.03 s, then restarts; the overload is still present, so it trips again after 3.12 s. " +
      "Conclusion: the 3 s requirement is met with margin and the restart is automatic." });
    L.fig(s, FIG("02_Protection", "overload_13A_timer_C4t_t1.png"), 0.5, 1.25, 7.6, 5.7, SIM, "13 A overload, C4t bench (protection board, no switching), real time scale");
    L.table(s, ["Quantity", "Required", "Simulated", "Result"], [
      ["Trip delay", "≥ 3 s (15 A peak allowed 3 s)", "3.119 s", verdict("PASS")],
      ["Off time", "auto-restart", "1.030 s", verdict("PASS")],
      ["2nd trip", "repeat (hiccup)", "3.121 s", verdict("PASS")],
    ], 8.35, 1.25, 4.5, [1.05, 1.5, 1.05, 0.9], { fontSize: 12, rowH: 0.45 });
    explain(s, 8.35, 3.3, 4.5, 3.35, [
      ["Condition", "Io stepped 10 → 13 A; real time scale; protection board active."],
      ["Signals", "load current, timer node, DELAY pin (L6599A)."],
      ["Behaviour", "timer ramps, DELAY passes 3.5 V → stop; DELAY falls below 0.33 V → restart."],
      ["Limitation", "averaged power stage on this bench; switching shown on the next protection slides."],
    ]);
  }
  // ---- constant current / short ----
  {
    const s = L.newSlide("Short circuit and > 150 % load: limit the current first, then shut down", { kicker: "Protection · constant current", src: "Hardware/BOM; Documentation/15 §4.2, §4.4–4.6; requirement R20", notes:
      "Problem: with a short or a very low load resistance the LLC would deliver a current far above its rating within milliseconds; the timer alone is too slow. " +
      "Mechanism: the LT1638 current amplifier compares the shunt voltage with 46.5 mV, which is 15.5 A on 3 mΩ. Above it, the amplifier pulls the LT1431 cathode down through an OR-diode, the feedback opto conducts more, and the L6599A frequency rises, so the current is held. " +
      "If CC persists for 2 s, the shutdown path through DELAY acts and the supply hiccups. Honest limitation: a 10 mΩ dead short latches the L6599A off instead of restarting." });
    L.box(s, 0.5, 1.35, 5.4, 4.55, C.tint, null);
    s.addText("Output V–I characteristic", { x: 0.65, y: 1.45, w: 4.5, h: 0.3, fontSize: 12, bold: true, color: C.ink, margin: 0, isTextBox: true });
    s.addShape(pres.shapes.LINE, { x: 1.0, y: 2.1, w: 0, h: 3.2, line: { color: C.ink, width: 1.25, beginArrowType: "triangle" } });
    s.addShape(pres.shapes.LINE, { x: 1.0, y: 5.3, w: 4.5, h: 0, line: { color: C.ink, width: 1.25, endArrowType: "triangle" } });
    s.addShape(pres.shapes.LINE, { x: 1.0, y: 2.6, w: 3.3, h: 0, line: { color: C.blue, width: 3 } });
    s.addShape(pres.shapes.LINE, { x: 4.3, y: 2.6, w: 0.1, h: 2.7, line: { color: C.amber, width: 3 } });
    s.addText("24 V regulated", { x: 1.2, y: 2.22, w: 2.0, h: 0.3, fontSize: 11, color: C.blue, margin: 0, isTextBox: true });
    s.addText("CC ≈ 15.5 A", { x: 4.45, y: 3.6, w: 1.3, h: 0.3, fontSize: 11, color: C.amber, margin: 0, isTextBox: true });
    s.addText("Vout", { x: 0.6, y: 1.8, w: 0.7, h: 0.28, fontSize: 11, color: C.ink, margin: 0, isTextBox: true });
    s.addText("Iout", { x: 5.0, y: 4.95, w: 0.7, h: 0.28, fontSize: 11, color: C.ink, margin: 0, isTextBox: true });
    s.addText("Without limiting: current set only by the tank impedance, far above the 10 A rating.", { x: 0.65, y: 5.4, w: 5.1, h: 0.5, fontSize: 12, color: C.ink, margin: 0, isTextBox: true });
    conceptPill(s, 0.5, 6.0);
    const fl = [["RSH3 3 mΩ → U7A LT1638", "error vs 46.5 mV (= 15.5 A)"], ["DCC3 OR-diode", "pulls U4 LT1431 cathode down"], ["U5 feedback opto", "more current → L6599A frequency up"], ["Current held at 15.5 A", "output voltage falls with load"], ["CC lasts 2 s", "fault opto → DELAY → stop + hiccup"]];
    s.addText("Final mechanism", { x: 6.35, y: 1.3, w: 6.4, h: 0.35, fontSize: 15, bold: true, color: C.teal, margin: 0, isTextBox: true });
    fl.forEach((q, i) => {
      const y = 1.72 + i * 0.78;
      L.block(s, 6.35, y, 6.5, 0.6, q[0] + "  —  " + q[1], null, i === 4 ? C.teal2 : C.amber2, null, { hs: 13 });
      if (i < fl.length - 1) L.arrow(s, 9.6, y + 0.61, 9.6, y + 0.77, C.muted);
    });
    L.box(s, 6.35, 5.68, 6.5, 0.6, C.red2, C.red);
    L.text(s, "**Limitation:** a 10 mΩ dead short latches the L6599A off (output 0 V, safe) — recovery needs an AC power cycle.", 6.45, 5.7, 6.3, 0.56, { fontSize: 12.5, valign: "middle" });
    conceptPill(s, 6.35, 6.42, "Signal-flow diagram (simplified)");
  }
  {
    const s = L.newSlide("Constant-current result: 15.5 A limit, shutdown after 2 s, auto-restart", { kicker: "Protection · constant current", src: "Results/Logs/S3C_C4_e2_cc12_* (switching, timers ×0.025), S3C_C4t_t3_* (real time scale)", notes:
      "Left: the full switching LLC with the L6599A and the protection board; the load drops to 1.2 Ω. The current is limited at 15.48 A and the output falls to 18.62 V. On this bench the timers are scaled by 0.025 so the run stays short; the 71.6 ms trip corresponds to about 2.9 s, so use the right graph for timing. " +
      "Right: the real-time-scale bench at 16 A: shutdown after 2.04 s and restart after 1.06 s. " +
      "Conclusion: R20 passes for the 1.2 Ω case. The dead short remains a stated limitation." });
    L.fig(s, FIG("02_Protection", "cc_1p2ohm_overload_C4_e2_timescaled.png"), 0.5, 1.25, 6.1, 4.45, SIM, "1.2 Ω load, switching LLC + protection board; timers ×0.025 (time-scaled)", { capH: 0.55 });
    L.fig(s, FIG("02_Protection", "cc_16A_timer_C4t_t3.png"), 6.75, 1.25, 6.1, 4.45, SIM, "16 A CC case, C4t bench, real time scale", { capH: 0.55 });
    L.table(s, ["Quantity", "Required", "Simulated", "Result"], [
      ["CC level (1.2 Ω)", "current limited", "15.48 A at 18.62 V", verdict("PASS")],
      ["CC → shutdown", "possible after 2 s", "2.040 s, off 1.059 s, restart", verdict("PASS")],
      ["Dead short 10 mΩ", "auto-recovery", "latches off (safe)", verdict("LIMITATION")],
    ], 0.5, 5.78, 12.35, [2.6, 3.0, 4.6, 2.15], { fontSize: 12, rowH: 0.3 });
  }
  // ---- OVP ----
  {
    const s = L.newSlide("Over-voltage: when the feedback loop fails, the output must not run away", { kicker: "Protection · over-voltage", src: "Hardware/BOM; Documentation/15 §4; requirement R21 (29–33 V)", notes:
      "Problem: if the feedback optocoupler fails open, the controller sees no error signal and drops to its minimum frequency, the highest gain. The output rises towards the transformer limit; the 35 V output capacitors and the load are at risk. " +
      "Mechanism: an independent divider, 112k over 10k, compares the output with the LT1004 2.5 V reference in an LTC6702 comparator. Trip is about 31 V, inside the 29–33 V target and above the 28 V adjust maximum. " +
      "The trip uses the same fault opto into DELAY, so the supply stops and retries. This is the case the Phase 1 model could not protect at full load." });
    L.box(s, 0.5, 1.35, 5.6, 4.55, C.tint, null);
    L.block(s, 0.8, 1.6, 2.2, 0.8, "U5 feedback opto", "FAILS OPEN", C.white, C.red, { bc: C.red });
    L.arrow(s, 3.05, 2.0, 3.55, 2.0, C.muted);
    L.block(s, 3.6, 1.6, 2.2, 0.8, "L6599A", "no error signal → f_min", C.white, C.rule);
    L.arrow(s, 4.7, 2.42, 4.7, 2.95, C.muted);
    L.block(s, 3.6, 3.0, 2.2, 0.8, "Highest gain", "output rises", C.white, C.rule);
    L.arrow(s, 3.55, 3.4, 3.05, 3.4, C.muted);
    L.block(s, 0.8, 3.0, 2.2, 0.8, "Vout → 30+ V", "capacitors 35 V, load", C.red2, C.red);
    s.addText("A single component failure must not damage the load: the OVP path is independent of the regulation loop (its own divider and reference).", { x: 0.75, y: 4.1, w: 5.2, h: 1.0, fontSize: 13, color: C.ink, margin: 0, isTextBox: true });
    conceptPill(s, 0.5, 6.0);
    const fl = [["ROV15 112k / ROV25 10k", "independent output divider"], ["LTC6702 vs U6 LT1004 2.5 V", "2.5 V × 12.2 + hysteresis ≈ 31 V"], ["RFL5 2.2k → U3 fault opto", "drives DELAY"], ["DELAY > 3.5 V", "L6599A stops switching"], ["DELAY < 0.33 V", "soft restart; repeats while fault stays (hiccup)"]];
    s.addText("Final mechanism", { x: 6.55, y: 1.3, w: 6.2, h: 0.35, fontSize: 15, bold: true, color: C.teal, margin: 0, isTextBox: true });
    fl.forEach((q, i) => {
      const y = 1.72 + i * 0.82;
      L.block(s, 6.55, y, 6.3, 0.62, q[0] + "  —  " + q[1], null, i >= 3 ? C.teal2 : C.red2, null, { hs: 13 });
      if (i < fl.length - 1) L.arrow(s, 9.7, y + 0.63, 9.7, y + 0.81, C.muted);
    });
    conceptPill(s, 6.55, 6.0, "Signal-flow diagram (simplified)");
  }
  {
    const s = L.newSlide("Over-voltage result: trip at 30.9 V after the feedback opto opens", { kicker: "Protection · over-voltage", src: "Results/Logs/S3C_C4_e3b_ovp10_* (switching, TSC = 0.01), S3C_C4t_t4_* (real time scale)", notes:
      "Condition: full switching stage at 10 A; at 20 ms the feedback opto LED is opened to simulate the failure. " +
      "The output rises and the comparator trips at 30.94 V, 7.2 ms after the fault. DELAY rises, switching stops, and the output decays. On this bench the restart timing is scaled (TSC = 0.01), so the restart at 39 ms is not the real off time; the real-time bench gives 1.34 s off and a DELAY peak of 4.56 V. " +
      "Conclusion: inside the 29–33 V band, automatic hiccup restart. This closed the Phase 1 gap, where no protection acted at full load." });
    L.fig(s, FIG("02_Protection", "ovp_opto_open_fullload_C4_e3b.png"), 0.5, 1.25, 7.9, 5.25, SIM, "Opto LED opened at 20 ms, 10 A load, switching LLC + protection board (restart timing scaled, TSC = 0.01)", { capH: 0.55 });
    L.table(s, ["Quantity", "Required", "Simulated", "Result"], [
      ["Trip voltage", "29–33 V", "30.94 V", verdict("PASS")],
      ["Reaction", "fast", "7.2 ms after fault", verdict("PASS")],
      ["Restart", "auto-recovery", "hiccup; off 1.34 s (real scale)", verdict("PASS")],
      ["DELAY peak", "> 3.5 V", "4.56 V", verdict("PASS")],
    ], 8.6, 1.25, 4.25, [1.0, 1.0, 1.4, 0.85], { fontSize: 11.5, rowH: 0.45 });
    explain(s, 8.6, 3.75, 4.25, 2.75, [
      ["Signals", "output at the sense point, OVP comparator output, DELAY pin."],
      ["Behaviour", "output climbs, trips, switching stops, output decays, restart attempt."],
      ["Note", "trip value read at the output sense node (the report quotes 30.97 V at the terminal)."],
    ], { fs: 12 });
  }
  // ---- brown-out ----
  {
    const s = L.newSlide("Input brown-out: stop cleanly at low line and restart once", { kicker: "Protection · brown-out", src: "Hardware/BOM (RLS1/RLS2/CENA1, RLN1–RLN4); Documentation/14 §3.4", notes:
      "Problem: when the AC line sags, the PFC draws more current to hold 400 V and the bus eventually collapses; the LLC would then run outside its design range with poor ZVS. " +
      "Two thresholds, both with hysteresis: the LT1248 EN pin senses the rectified line through 3M / 116k with a 270 nF filter; it stops the PFC near 66 VAC and restarts near 80 VAC. " +
      "The L6599A LINE pin watches the 400 V bus: run above 380 V, stop below 300 V. The 80 V hysteresis comes from the LINE pin's internal current through the 6.15 MΩ upper resistor." });
    L.box(s, 0.5, 1.35, 5.5, 4.55, C.tint, null);
    s.addText("AC line (RMS)", { x: 0.65, y: 1.45, w: 2.5, h: 0.3, fontSize: 12, bold: true, color: C.ink, margin: 0, isTextBox: true });
    // trapezoid line profile with shapes
    s.addShape(pres.shapes.LINE, { x: 0.9, y: 2.2, w: 1.2, h: 0, line: { color: C.blue, width: 3 } });
    s.addShape(pres.shapes.LINE, { x: 2.1, y: 2.2, w: 1.0, h: 1.3, line: { color: C.blue, width: 3 } });
    s.addShape(pres.shapes.LINE, { x: 3.1, y: 3.5, w: 0.8, h: 0, line: { color: C.blue, width: 3 } });
    s.addShape(pres.shapes.LINE, { x: 3.9, y: 2.2, w: 1.0, h: 1.3, flipV: true, line: { color: C.blue, width: 3 } });
    s.addShape(pres.shapes.LINE, { x: 4.9, y: 2.2, w: 0.9, h: 0, line: { color: C.blue, width: 3 } });
    s.addText("100 VAC", { x: 0.9, y: 1.85, w: 1.2, h: 0.3, fontSize: 11, color: C.blue, margin: 0, isTextBox: true });
    s.addText("60 VAC", { x: 3.0, y: 3.55, w: 1.0, h: 0.3, fontSize: 11, color: C.blue, align: "center", margin: 0, isTextBox: true });
    s.addText("Without it: PFC over-current, bus collapse, LLC outside its ZVS range, repeated uncontrolled restarts.", { x: 0.65, y: 4.15, w: 5.2, h: 0.75, fontSize: 13, color: C.ink, margin: 0, isTextBox: true });
    L.tag(s, 0.5, 6.0, "ILLUSTRATIVE WAVEFORM — NOT MEASURED DATA", C.amber, { fs: 9, h: 0.26 });
    s.addText("Final mechanism", { x: 6.4, y: 1.3, w: 6.3, h: 0.35, fontSize: 15, bold: true, color: C.teal, margin: 0, isTextBox: true });
    L.block(s, 6.4, 1.75, 6.45, 1.75, "PFC stage — U1 LT1248 EN", "rectified line via RLS1 3M / RLS2 116k, CENA1 270n filter\noff ≈ 66 VAC · on ≈ 80 VAC", C.blue2, C.blue, { bs: 12.5 });
    L.arrow(s, 9.6, 3.52, 9.6, 3.85, C.muted, { label: "bus falls / recovers", lx: 1.2, ly: 0.18 });
    L.block(s, 6.4, 3.9, 6.45, 1.75, "LLC stage — U2 L6599A LINE", "bus via RLN1–3 (3 × 2.05M) / RLN4 25.5k\nrun > 380 V · stop < 300 V (hysteresis from LINE pin current)", C.teal2, C.teal, { bs: 12.5 });
    conceptPill(s, 6.4, 6.0, "Signal-flow diagram (simplified)");
  }
  {
    const s = L.newSlide("Brown-out result: one clean stop and one clean restart", { kicker: "Protection · brown-out", src: "Results/Logs/S2B_T18b_* (115 V PFC bench, 225 W, line 100 → 60 → 100 VAC); Documentation/14 §3.4", notes:
      "Condition: PFC bench with the real LT1248, line ramped 100 → 60 → 100 VAC with 225 W of load. The LLC is represented by a load gated by the L6599A LINE thresholds, and EN is a behavioural emulation because the vendor model has no EN pin. " +
      "Read the graph: the PFC stops at 0.351 s, about 66 VAC; the LLC load drops 7 ms later. The PFC restarts at 0.648 s, about 80 VAC, and the LLC load reconnects once at 0.787 s when the bus passes 380 V. " +
      "The bus average dips to about 310 V; the lowest sampled point, 291 V, is a switching spike shorter than 2 µs." });
    L.fig(s, FIG("02_Protection", "brownout_100_60_100VAC_T18b.png"), 0.5, 1.25, 8.3, 4.9, SIM, "PFC bench, 115 V nominal, 225 W, line 100 → 60 → 100 VAC; LLC as a LINE-gated load", { capH: 0.5 });
    L.table(s, ["Event", "Simulated", "Result"], [
      ["PFC off (EN)", "0.351 s, ≈ 66 VAC", verdict("PASS")],
      ["LLC load off", "0.358 s (bus < 300 V)", verdict("PASS")],
      ["PFC on (EN)", "0.648 s, ≈ 80 VAC", verdict("PASS")],
      ["LLC load on", "0.787 s, once", verdict("PASS")],
    ], 9.0, 1.25, 3.85, [1.3, 1.65, 0.9], { fontSize: 11.5, rowH: 0.45 });
    explain(s, 9.0, 3.65, 3.85, 2.5, [
      ["Bus", "average dips to ≈ 310 V; no restart chatter."],
      ["Limits", "EN is emulated (vendor model lacks it); LLC represented by a gated load."],
    ], { fs: 12 });
    s.addText("Requirement R23: threshold not specified by the datasheet — the target is a clean stop and a single restart.", { x: 0.5, y: 6.45, w: 12.3, h: 0.35, fontSize: 12.5, color: C.muted, margin: 0, isTextBox: true });
  }
  {
    const s = L.newSlide("Protection status: what is proven, and what is not", { kicker: "Protection · summary", src: "Documentation/17 §2–§3, 15 §4, 14 §3.4", notes:
      "Summarise honestly. Overload, constant current at 1.2 Ω, OVP, DC OK and brown-out pass in simulation with the real protection circuit. " +
      "Two items are not proven: the dead short latches instead of recovering, and over-temperature is designed (thermal switch TS1 pulling LINE low) but not simulated. " +
      "All of this is simulation; nothing has been tested on hardware. Transition: the full integrated system." });
    L.table(s, ["Function", "Requirement", "Final mechanism", "Simulated result", "Status"], [
      ["Overload", "shutdown after 3 s, auto-restart", "flag + RC timer → fault opto → DELAY", "trip 3.119 s, off 1.030 s", verdict("PASS")],
      ["Short / > 150 %", "CC, shutdown after 2 s", "LT1638 CC loop into LT1431", "15.48 A; trip 2.040 s, restart", verdict("PASS")],
      ["Dead short 10 mΩ", "auto-recovery", "same", "latches off, needs power cycle", verdict("LIMITATION")],
      ["Over-voltage", "29–33 V, hiccup", "own divider + LT1004 + LTC6702", "30.94 V, off 1.34 s", verdict("PASS")],
      ["DC OK", "opens on output fail", "LTC6702 window, relay K1", "off 21.557 V / on 22.068 V", verdict("PASS")],
      ["Brown-out", "clean stop / single restart", "LT1248 EN + L6599A LINE", "66 / 80 VAC; 300 / 380 V", verdict("PASS")],
      ["Over-temperature", "95 ± 5 °C", "TS1 95 °C switch → LINE low", "designed, not simulated", verdict("NOT SIMULATED")],
    ], 0.5, 1.3, 12.35, [1.9, 2.7, 3.05, 2.9, 1.8], { fontSize: 13, rowH: 0.62 });
    s.addText("All results are LTspice simulation of the real-part circuit. No hardware test has been performed.", { x: 0.5, y: 6.45, w: 12.3, h: 0.35, fontSize: 13, bold: true, color: C.muted, margin: 0, isTextBox: true });
  }

  // ======================= 4. INTEGRATED SYSTEM =======================
  L.section = "4 · Full-system integration"; pres.addSection({ title: L.section });
  {
    const s = L.newSlide("Integrated schematic: the complete final design in one LTspice sheet", { kicker: "Full-system integration", src: "Simulation/Final_Integrated_Schematic/SDR240_Final_Integrated_System.asc (images/SDR240_overview_circuit_hires.png)", notes:
      "This is the real, wired LTspice schematic of the final design: AC source and EMI filter on the left, PFC in the middle, LLC and transformer, then the secondary with feedback and the protection board on the right. " +
      "It is drawn with real wires, not net labels only, and its netlist was checked against the integrated simulation netlist: 134 of 134 elements identical. It was re-run and all 48 measurements matched. " +
      "Transition: zoom into the regions." });
    L.fig(s, FIG("03_Integrated_System", "integrated_schematic_overview.png"), 0.5, 1.2, 12.35, 5.75, "Actual Project Schematic", "Wired LTspice schematic of the final design; netlist-identical to integrated run D5 (134/134 elements), re-run with 48/48 measurements matching", { border: true, capH: 0.4 });
  }
  const focus = (title, a, b, ca, cb, notes) => {
    const s = L.newSlide(title, { kicker: "Full-system integration · focused view", src: "Simulation/Final_Integrated_Schematic/images/ (rendered from the wired .asc)", notes });
    L.fig(s, FIG("03_Integrated_System", a), 0.5, 1.2, 6.05, 5.75, "Actual Project Schematic", ca, { border: true, capH: 0.55 });
    L.fig(s, FIG("03_Integrated_System", b), 6.8, 1.2, 6.05, 5.75, "Actual Project Schematic", cb, { border: true, capH: 0.55 });
  };
  focus("Focused view: AC input, inrush limiting and PFC power stage", "section_1_input_emi_inrush_bridge.png", "section_2_pfc_power_stage_and_bus.png",
    "AC source, fuse, X/Y capacitors, CM choke, NTC 5 Ω + 1N5408 bypass, GBU8J bridge", "PFC boost: L 700 µH, SPA11N60C3, RFUH10TF6S, 0.1 Ω sense, 180 µF / 450 V bus",
    "Left: the input region. Right: the boost PFC power stage and the 400 V bus capacitor. Name the parts on the screen and their values; the engineering reasons come in the decisions section.");
  focus("Focused view: the two controllers — LT1248 PFC and L6599A LLC", "section_3_pfc_controller_LT1248.png", "section_5_llc_controller_L6599A.png",
    "LT1248: 100 kHz oscillator, 400 V divider, Dvac anti-wind-up, EN line sense", "L6599A: frequency setting (RFMN/RFMX), soft start, DELAY/hiccup, LINE bus sense",
    "These are vendor macromodels of the real ICs: LT1248 from Analog Devices and our L6599A macromodel, unit-tested against the ST datasheet. Point out the pins that matter for protection: EN on the LT1248, DELAY and LINE on the L6599A.");
  focus("Focused view: LLC power stage, transformer, output and secondary control", "section_4_llc_power_transformer_output.png", "section_6_secondary_feedback_and_protection.png",
    "Half-bridge IPB65R420CFD, Lr 65 µH, Cr 39 nF, Lm 320 µH, n = 8, RB238NS100 rectifiers, 3000 µF + LC filter", "LT1431 + PC817 feedback, protection board (subcircuit), fault opto, DC OK",
    "Left: the resonant tank and the transformer with the centre-tapped secondary and Schottky rectifiers. Right: the feedback loop and the protection board subcircuit, which is the same circuit as the hardware sheet 5.");
  {
    const s = L.newSlide("Simulation conditions and revision consistency", { kicker: "Full-system integration", src: "Simulation/S4_System/D (D5_p1_230_full), PROGRESS_FINAL.md, Final_Integrated_Schematic/validation", notes:
      "Be explicit about the revision: the integrated run D5 uses exactly the final Phase 2 design. Every value matches the hardware parts table. Older Phase 1 cascade results are not used as system evidence here. " +
      "The run starts pre-charged: the bus and the output capacitors are initialised at their operating point, because a cold start from 0 V does not converge with these macromodels. This is open item I-D1. " +
      "So this simulation proves steady-state full-load operation at 230 VAC, not the start-up sequence." });
    L.table(s, ["Condition", "Value"], [
      ["Input", "230 VAC, 50 Hz sine source"],
      ["Load", "2.4 Ω resistor (10 A at 24 V)"],
      ["Simulated time · evaluation window", "120 ms · 80–120 ms (two full line periods)"],
      ["Start", "pre-charged (.ic + .nodeset at the operating point)"],
      ["Models", "LT1248 (ADI), L6599A macromodel, real MOSFET / diode / IC models"],
      ["Run time", "≈ 35–50 min (LTspice batch, alternate solver)"],
    ], 0.5, 1.3, 7.3, [3.1, 4.2], { fontSize: 13.5, rowH: 0.55 });
    L.box(s, 8.1, 1.3, 4.75, 2.35, C.green2, C.green);
    L.text(s, ["**Final design revision:** Phase D rev 5 = Phase 2 final values (B1b, B2, B3 fixes; L6599A; protection board)", "Same values as Hardware/parts.py and the BOM", "Wired .asc = D5 netlist: 134/134 elements, 75 directives"], 8.2, 1.38, 4.55, 2.2, { fontSize: 13 });
    L.box(s, 8.1, 3.85, 4.75, 2.35, C.red2, C.red);
    L.text(s, ["**Not shown by this run:** cold start from 0 V (does not converge, open item I-D1)", "Line range, hold-up and load steps come from stage benches, not from this run", "First ≈ 5 ms dip to 20.15 V is an artefact of the pre-charged start"], 8.2, 3.93, 4.55, 2.2, { fontSize: 13 });
    s.addText("Older Phase 1 cascade results are not presented as final-system evidence.", { x: 0.5, y: 5.75, w: 7.3, h: 0.4, fontSize: 13, bold: true, color: C.teal, margin: 0, isTextBox: true });
  }
  {
    const s = L.newSlide("Integrated result, 230 VAC full load: 24.0 V, PF 0.993, η 93.1 %", { kicker: "Full-system integration · key results", src: "Results/Logs/S4D_D5_p1_230_full_20261209-1613.log (window 80–120 ms)", notes:
      "These are the key numbers of the integrated run, averaged over 80 to 120 ms. Output 23.997 V at 9.986 A, 239.3 W. Input 257.0 W, PF 0.993, THD 5.2 %. " +
      "Efficiency AC to DC is 93.13 %. It excludes the 0.30 W drawn from ideal bias sources, and the transformer core loss is not modelled, so the real value would be somewhat lower. The target is 94 % typical, so this is close but below, and we say so. " +
      "The bottom diagram splits the loss: 96.83 % for front end plus PFC, 96.17 % for the LLC." });
    const st = [["23.997", "V", "Vout (target 24 V ±1 %)"], ["9.986", "A", "Iout"], ["239.3", "W", "Pout"], ["257.0", "W", "Pin (AC)"],
      ["0.9931", "", "power factor (> 0.93)"], ["93.13", "%", "efficiency AC→DC (94 % typ.)"], ["28.0", "mVp-p", "output ripple (≤ 50)"], ["399.7", "V", "bus average (387–407 V)"]];
    st.forEach((q, i) => L.stat(s, 0.5 + (i % 4) * 3.1, 1.3 + Math.floor(i / 4) * 1.45, 2.95, q[0], q[1], q[2], i === 5 ? C.amber : C.teal, { vs: 28 }));
    // power flow
    const y = 4.45;
    L.block(s, 0.5, y, 2.3, 1.0, "AC input", "257.0 W", C.grey2, null, { hs: 14, bs: 14 });
    L.arrow(s, 2.85, y + 0.5, 3.45, y + 0.5, C.muted);
    L.block(s, 3.5, y, 2.6, 1.0, "Front end + PFC", "η 96.83 %", C.amber2, null, { hs: 14, bs: 14 });
    L.arrow(s, 6.15, y + 0.5, 6.75, y + 0.5, C.muted);
    L.block(s, 6.8, y, 2.6, 1.0, "LLC + output", "η 96.17 %", C.teal2, null, { hs: 14, bs: 14 });
    L.arrow(s, 9.45, y + 0.5, 10.05, y + 0.5, C.muted);
    L.block(s, 10.1, y, 2.75, 1.0, "Output", "239.3 W", C.green2, null, { hs: 14, bs: 14 });
    s.addText("400 V bus power ≈ 248.9 W. Loss ≈ 8.2 W (front end + PFC) and ≈ 9.5 W (LLC). Core loss not modelled; 0.30 W ideal bias excluded. THD 5.2 %, Iin 1.125 A rms.", { x: 0.5, y: 5.6, w: 12.35, h: 0.4, fontSize: 12.5, color: C.muted, margin: 0, isTextBox: true });
    conceptPill(s, 0.5, 6.1, "Power-flow diagram from simulated values");
  }
  const graph = (title, file, cap, items, notes, src, o = {}) => {
    const s = L.newSlide(title, { kicker: o.kicker || "Full-system integration · graphs", src, notes });
    L.fig(s, FIG(o.sec || "03_Integrated_System", file), 0.5, 1.2, 12.35, o.gh || 3.95, SIM, cap);
    explain(s, 0.5, (o.gh || 4.4) + 1.3, 12.35, 6.85 - (o.gh || 4.4) - 1.3, items, { fs: 12.5 });
    return s;
  };
  graph("Output voltage: regulated at 24.0 V with 28 mV ripple at full load", "D5_output_voltage_regulation.png", "Integrated run D5, 230 VAC 50 Hz, 2.4 Ω load, 0–120 ms (envelope of the switching waveform)", [
    ["Condition / signal", "230 VAC, 10 A; output voltage V(out) − V(sgnd) at the output terminal, time 0–120 ms, volts."],
    ["Behaviour", "short dip to 20.15 V in the first ≈ 5 ms (pre-charged start artefact), then flat at 23.997 V; 100 Hz bus ripple is rejected by the loop."],
    ["Conclusion", "regulation within 0.02 % of 24 V and 28.0 mVp-p ripple (limit 50 mVp-p) — R1, R2, R5 met in the integrated system."],
  ], "Point at the evaluation window 80–120 ms. Say clearly that the initial dip is caused by the pre-charged start, not by a load event.", "Results/Logs/S4D_D5_p1_230_full_*.log; RAW of the validation re-run");
  graph("Input current follows the line voltage: PF 0.993, THD 5.2 %", "D5_input_voltage_current_PF.png", "Integrated run D5, line voltage and input current, 80–120 ms", [
    ["Condition / signal", "230 VAC 50 Hz, full load; line voltage V(l) − V(neut) and input current I(Lsrc), two line periods."],
    ["Behaviour", "the current is sinusoidal and in phase with the voltage; small distortion near the zero crossings."],
    ["Values / conclusion", "229.94 V rms, 1.125 A rms, 1.638 A peak; PF 0.9931 (target > 0.93), THD 5.215 % — the PFC works in the full system, R12 and R14 met."],
  ], "The boost PFC shapes the input current. Point at the zero-crossing distortion: it is typical of an average-current-mode PFC and stays small.", "Results/Logs/S4D_D5_p1_230_full_*.log");
  graph("DC bus: 400 V average with 100 Hz ripple inside the LLC design range", "D5_dc_bus_400V.png", "Integrated run D5, PFC output bus voltage, 0–120 ms", [
    ["Condition / signal", "230 VAC full load; bus voltage V(bus) across the 180 µF capacitor, volts."],
    ["Behaviour", "100 Hz ripple from the single-phase power flow, 387.0–406.9 V, average 399.7 V; maximum 408.6 V."],
    ["Conclusion", "the bus stays well inside the 450 V capacitor rating and above the 380 V LINE threshold — the LLC sees its intended input."],
  ], "Link to the LLC: the LLC was designed for 400 V nominal; its LINE pin stops it below 300 V. The ripple is set by the 180 µF bulk capacitor.", "Results/Logs/S4D_D5_p1_230_full_*.log");
  {
    const s = L.newSlide("Component stresses in the integrated run stay inside the ratings", { kicker: "Full-system integration", src: "Results/Logs/S4D_D5_p1_230_full_*.log; component datasheet ratings [A]", notes:
      "These stresses come from the same integrated run. The MOSFETs are rated 650 V and see about 410 V. The output rectifiers see 50 V on a 100 V rating. " +
      "No protection tripped during the full-load run. The ratings column is datasheet data, the other columns are simulation." });
    L.table(s, ["Quantity", "Simulated (D5)", "Rating / limit", "Margin"], [
      ["PFC MOSFET Q1 drain voltage", "409.6 V", "650 V", "37 %"],
      ["LLC MOSFET Q2/Q3 drain voltage", "407.3 V", "650 V", "37 %"],
      ["Output rectifier D3/D4 reverse voltage", "50.1 V", "100 V", "50 %"],
      ["Bus maximum", "408.6 V", "450 V capacitor", "9 %"],
      ["Resonant capacitor CR1 swing", "205 Vp-p", "630 V film capacitor", "—"],
      ["Resonant current peak", "2.45 A", "Lr Isat ≥ 12 A (specified)", "—"],
      ["Switching frequency", "100.5 kHz (96.7–104.3)", "fr = 100 kHz design", "at resonance"],
      ["Protection trips during full load", "none", "—", "—"],
    ], 0.5, 1.3, 12.35, [4.3, 3.1, 3.2, 1.75], { fontSize: 14, rowH: 0.56 });
  }

  // ======================= 5. INDIVIDUAL STAGES =======================
  L.section = "5 · Individual stages"; pres.addSection({ title: L.section });
  const stage = (title, file, cap, items, notes, src, thumb, thumbCap, o = {}) => {
    const s = L.newSlide(title, { kicker: "Individual stages · " + o.k, src, notes });
    L.fig(s, FIG(o.sec || "04_Individual_Stages", file), 0.5, 1.2, 8.0, o.gh || 4.6, SIM, cap, { capH: 0.55 });
    L.fig(s, FIG("03_Integrated_System", thumb), 8.75, 1.2, 4.1, 3.0, "Actual Project Schematic", thumbCap, { border: true, capH: 0.4 });
    explain(s, 8.75, 4.35, 4.1, 2.55, items, { fs: 12 });
    if (o.foot) L.text(s, o.foot, 0.5, 6.15, 8.0, 0.78, { fontSize: 12.5, margin: 0 });
    return s;
  };
  stage("Front end: inrush is limited by the NTC and the bypass diode", "FrontEnd_inrush_230V_S1_T01_case3.png", "Front-end bench S1 T01, 230 VAC switch-on at the line peak (worst case), case 3", [
    ["Signal", "line current and bulk charging current, bus voltage."],
    ["Values", "bulk charge peak 54.6 A; line peak 82.0 A includes X-capacitor ringing."],
    ["Result", "first charge plus top-up to ≈ 323 V; GBU8J (200 A surge) and 1N5408 rated for it."],
  ], "Two numbers that looked inconsistent in Phase 1 are two definitions: the bulk charging peak and the line peak including the X-capacitor ring. This bench is the Phase 1 front-end bench; the bridge part was upgraded in Phase 2 because a hot restart reached 147.6 A on the old 50 A-surge diodes.",
    "Results (S1 T01 case 3 RAW); Documentation/08, 14 §1", "section_1_input_emi_inrush_bridge.png", "Input region of the final schematic",
    { k: "front end", foot: "Switch-on at the line peak is the worst case. The **bridge was upgraded** to GBU8J and the bypass to 1N5408 after a hot-restart surge of 147.6 A [Sim] exceeded the old diodes." });
  stage("PFC start-up: anti-wind-up keeps the bus peak below the capacitor rating", "PFC_startup_230V_B_T02c_c1.png", "PFC bench B T02c_c1, 230 VAC start-up, load applied after the rise, final B1b fix", [
    ["Signal", "PFC bus voltage during start-up."],
    ["Values", "peak 434.7 V; PFC OVP ≈ 429 V; settles to 401.3 V."],
    ["Result", "peak below the 450 V capacitor rating; at 115 V the peak is 438.7 V."],
  ], "In Phase 1 the voltage amplifier wound up during start-up and held the bus at the OVP level. The Dvac diode from VAOUT to VSNS, plus a 0.1 µF soft start, removed the wind-up. The remaining peak is short and below the capacitor rating.",
    "Results/Logs/S2B_T02c_c1_*; Documentation/14 §3.1", "section_3_pfc_controller_LT1248.png", "LT1248 controller region (Dvac, soft start)",
    { k: "PFC", gh: 4.0, foot: "**Fix B1b:** DVAC1 1N4148W from VAOUT to VSNS clamps the voltage-amplifier output during start-up; CSS1 0.1 µF soft start. Before the fix the bus was held at the OVP level for ≈ 140 ms." });
  stage("LLC stage at 400 V / 10 A: the real L6599A regulates 24.0 V", "LLC_C4_p0_full_400V_10A_regulation.png", "LLC bench C4 p0_full: 400 V source with 100 Hz ripple (±9.55 V), 2.4 Ω, L6599A + LT1431 feedback + protection board", [
    ["Signal", "output voltage and switching frequency, 0–50 ms; soft start from a pre-charged output."],
    ["Values", "23.997 V, 43.4 mVp-p, 100.9 kHz, Io 9.986 A, η 96.13 %."],
    ["Note", "this is the bench run live in demo 3; core loss excluded."],
  ], "This is the LLC with the real controller and the real secondary circuit, fed from a 400 V source that carries the 100 Hz bus ripple (±9.55 V). The frequency settles at about 100.9 kHz, very close to the 100 kHz resonance, which is where the LLC is most efficient.",
    "Results/Logs/S3C_C4_p0_full_20261208-1358.log", "section_4_llc_power_transformer_output.png", "LLC power stage region",
    { k: "LLC", foot: "Efficiency 96.13 % = Pout 239.34 W / Pbus 248.97 W (transformer core loss not modelled). Ripple 43.4 mVp-p with a ±9.55 V, 100 Hz ripple source; 28.0 mVp-p in the integrated run (real PFC bus, different window)." });
  stage("LLC switching: zero-voltage switching with the real 0.3 µs dead time", "LLC_ZVS_switching_C4_p0_full.png", "LLC bench C4 p0_full, switch-node voltage and resonant current, a few switching periods", [
    ["Signal", "switch node V(SW), resonant current I(Lr), both gate drives."],
    ["Behaviour", "the node swings fully during the dead time before each MOSFET turns on."],
    ["Result", "ZVS at 0.3 µs dead time; margins 200–219 ns (doc 15 §3.5)."],
  ], "ZVS means the MOSFET turns on with almost no voltage across it, so switching loss is low. The magnetising current must charge the node within the dead time; the graph shows it does, with margin.",
    "Results/Logs/S3C_C4_p0_full_*; Documentation/15 §3.5", "section_5_llc_controller_L6599A.png", "L6599A controller region (dead time set internally)",
    { k: "LLC", foot: "Magnetising inductance Lm 320 µH was chosen so the magnetising current at turn-off can charge the switch node within the dead time, while keeping circulating current low." });
  {
    const s = L.newSlide("No-load ripple and loop stability: burst mode passes, the loop is stable", { kicker: "Individual stages · LLC control", src: "Results/Waveforms/C2_b3_noload_169__no_load_burst_Rfmax_1k69_PASS.png (RAW not kept); Documentation/15 §3.2–3.4", notes:
      "At no load the L6599A enters burst mode: it switches in packets when the feedback asks for a frequency above 130 kHz, set by RFMX 1.69k. The ripple is 45.2 mVp-p, inside 50 mV. This plot is the saved project image; the RAW file of this run was not kept, so it is not re-plotted. " +
      "Loop phase margin from the loop-gain runs: about 57° at full load, 63° at a 300 V bus, 37° at 0.1 A. 37° is lower but acceptable; a light-load step of ±12 mV was well damped." });
    L.fig(s, FIG("04_Individual_Stages", "LLC_noload_burst_C2_b3_169.png"), 0.5, 1.2, 6.2, 5.7, "Actual LTspice Simulation Result", "Saved project plot, no-load burst mode, RFMX 1.69k (C2 b3); RAW not kept, not re-plotted", { capH: 0.55 });
    L.table(s, ["Item", "Simulated", "Target", "Result"], [
      ["No-load ripple", "45.2 mVp-p", "≤ 50 mVp-p", verdict("PASS")],
      ["Burst threshold", "130 kHz (RFMX 1.69k)", "—", "design"],
      ["Phase margin, full load", "≈ 57°", "≥ 45° (rule)", verdict("PASS")],
      ["Phase margin, 300 V bus", "≈ 63°", "≥ 45° (rule)", verdict("PASS")],
      ["Phase margin, 0.1 A", "≈ 37°", "≥ 45° (rule)", { t: "ACCEPTED", b: true, c: C.amber }],
      ["Light-load step", "±12 mV, damped", "stable", verdict("PASS")],
    ], 6.95, 1.2, 5.9, [2.0, 1.6, 1.15, 1.15], { fontSize: 12.5, rowH: 0.5 });
    L.text(s, ["Type III compensation around U4 LT1431: **CZ3 3.3 nF, RZ3 120k**, CP3 22 pF", "Burst mode is the real L6599A function; Phase 1 behavioural burst gave 69 mVp-p (FAIL)"], 6.95, 4.95, 5.9, 1.5, { fontSize: 13 });
  }
};
