// SDR-240-24 project presentation generator (pptxgenjs).
// Run:  set NODE_PATH=<folder containing node_modules with pptxgenjs>  &&  node build_deck.js
// All numbers come from the project documentation and auto-generated result tables
// (Documentation/*.md, Results/Tables/*.md). Screenshots are real LTspice captures in ../assets/ltspice.
const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..", "..");
const A = (f) => path.join(ROOT, "Presentation", "assets", "ltspice", f);
const OUT = process.env.DECK_OUT || path.join(ROOT, "Presentation", "SDR240_Project_Presentation.pptx");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.author = "SDR-240-24 simulation project";
pres.title = "Mean Well SDR-240-24 - LTspice simulation project";
pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };

// ---------- palette ----------
const INK = "1F2A36", MUTED = "5B6676", FAINT = "8A94A3", RULE = "D5DAE1", TINT = "F3F5F8", WHITE = "FFFFFF";
const ST = {
  intro: { c: "1F2A36", t: "Overview" },
  ds: { c: "4A5568", t: "Datasheet" },
  arch: { c: "1F2A36", t: "Architecture" },
  s1: { c: "1F7A80", t: "S1 · Input / EMI" },
  s2: { c: "C0561B", t: "S2 · PFC" },
  s3a: { c: "3550A0", t: "S3a · LLC power" },
  s3b: { c: "70449C", t: "S3b · Feedback" },
  s3c: { c: "A8323F", t: "S3c · Protection" },
  s4: { c: "2D7A4A", t: "S4 · Integration" },
  res: { c: "1F2A36", t: "Results" },
  lim: { c: "8A5A00", t: "Limitations" },
  qa: { c: "1F2A36", t: "Interview Q&A" },
  ref: { c: "4A5568", t: "References" },
};
const TAGC = { "[Sim]": "1E7B45", "[Calc]": "2457A6", "[C]": "A86200", "[A]": "4A5568", "[B]": "4A5568", "[D]": "8B2E8B", "[Sim-char]": "1E7B45" };
const VERD = { PASS: "1E7B45", FAIL: "B42332", PARTIAL: "A86200", GAP: "B42332", NOTSIM: "6B7280" };

pres.defineSlideMaster({
  title: "MAIN",
  background: { color: WHITE },
  slideNumber: { x: 12.45, y: 7.06, w: 0.6, h: 0.3, fontSize: 10, color: FAINT, align: "right" },
});
pres.defineSlideMaster({ title: "DARK", background: { color: INK } });

// ---------- helpers ----------
let SN = 0;
function rich(str, base = {}) {
  // Turns "text [Sim] more" into runs with coloured evidence tags. Supports **bold** spans.
  const runs = [];
  const re = /(\[Sim-char\]|\[Sim\]|\[Calc\]|\[C\]|\[A\]|\[B\]|\[D\]|\*\*[^*]+\*\*)/g;
  let last = 0, m;
  while ((m = re.exec(str))) {
    if (m.index > last) runs.push({ text: str.slice(last, m.index), options: { ...base } });
    const tok = m[0];
    if (tok.startsWith("**")) runs.push({ text: tok.slice(2, -2), options: { ...base, bold: true } });
    else runs.push({ text: tok, options: { ...base, bold: true, color: TAGC[tok] } });
    last = m.index + tok.length;
  }
  if (last < str.length) runs.push({ text: str.slice(last), options: { ...base } });
  return runs;
}
function bullets(lines, size = 14, color = INK) {
  // lines: string or [string, level]
  const out = [];
  lines.forEach((ln, i) => {
    const [txt, lvl] = Array.isArray(ln) ? ln : [ln, 0];
    const r = rich(txt, { fontSize: lvl ? size - 1 : size, color: lvl ? MUTED : color });
    r[0].options = { ...r[0].options, bullet: lvl ? { indent: 14 } : { indent: 14 }, indentLevel: lvl, paraSpaceAfter: 5 };
    r[r.length - 1].options = { ...r[r.length - 1].options, breakLine: i < lines.length - 1 };
    out.push(...r);
  });
  return out;
}
function newSlide(stage, title, source, notes) {
  SN++;
  const s = pres.addSlide({ masterName: "MAIN" });
  s.addText(title, { x: 0.5, y: 0.28, w: 10.4, h: 0.72, fontFace: "Cambria", fontSize: title.length > 62 ? 21 : title.length > 56 ? 23 : title.length > 50 ? 25 : 28, bold: true, color: INK, margin: 0, valign: "middle", isTextBox: true });
  const st = ST[stage];
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 11.05, y: 0.42, w: 1.8, h: 0.42, fill: { color: st.c }, line: { color: st.c }, rectRadius: 0.21 });
  s.addText(st.t, { x: 11.05, y: 0.42, w: 1.8, h: 0.42, fontSize: 12, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
  if (source) s.addText(rich("Source: " + source, { fontSize: 10, color: FAINT }), { x: 0.5, y: 7.04, w: 11.7, h: 0.32, margin: 0, valign: "middle", isTextBox: true });
  if (notes) s.addNotes(notes);
  return s;
}
function text(s, content, x, y, w, h, o = {}) {
  const runs = typeof content === "string" ? rich(content, { fontSize: o.fontSize || 14, color: o.color || INK, bold: o.bold }) : content;
  s.addText(runs, { x, y, w, h, margin: o.margin ?? 0.05, valign: o.valign || "top", align: o.align || "left", fill: o.fill ? { color: o.fill } : undefined, isTextBox: true, fontFace: o.fontFace, lineSpacingMultiple: o.lsm || 1.0 });
}
function box(s, x, y, w, h, fill, line, r = 0.06) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: line || fill, width: 1 }, rectRadius: r });
}
function heading(s, t, x, y, w, color = INK, size = 16) {
  s.addText(t, { x, y, w, h: 0.36, fontSize: size, bold: true, color, margin: 0, valign: "middle", isTextBox: true });
}
const IMG = { w: 1916, h: 860 };
function shot(s, file, x, y, w, pw = IMG.w, ph = IMG.h) {
  const h = (w * ph) / pw;
  s.addShape(pres.shapes.RECTANGLE, { x: x - 0.02, y: y - 0.02, w: w + 0.04, h: h + 0.04, fill: { color: "FFFFFF" }, line: { color: "AAB2BD", width: 0.75 } });
  s.addImage({ path: A(file), x, y, w, h });
  return { x, y, w, h, s: w / pw, P: (px, py) => [x + px * (w / pw), y + py * (w / pw)] };
}
function arrow(s, x1, y1, x2, y2, color, width = 1.75) {
  const o = { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.max(Math.abs(x2 - x1), 0.001), h: Math.max(Math.abs(y2 - y1), 0.001), line: { color, width, endArrowType: "triangle" } };
  if (x2 < x1) o.flipH = true;
  if (y2 < y1) o.flipV = true;
  s.addShape(pres.shapes.LINE, o);
}
// Callout label with an arrow from the label edge to an image point.
function callout(s, label, lx, ly, lw, lh, target, color, size = 12, from) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: lx, y: ly, w: lw, h: lh, fill: { color: WHITE }, line: { color, width: 1.5 }, rectRadius: 0.05 });
  s.addText(rich(label, { fontSize: size, color: INK }), { x: lx + 0.04, y: ly, w: lw - 0.08, h: lh, margin: 0.03, valign: "middle", isTextBox: true });
  if (target) {
    const [tx, ty] = target;
    let fx, fy;
    if (from === "r") { fx = lx + lw; fy = ly + lh / 2; }
    else if (from === "l") { fx = lx; fy = ly + lh / 2; }
    else if (from === "t") { fx = lx + lw / 2; fy = ly; }
    else if (from === "b") { fx = lx + lw / 2; fy = ly + lh; }
    else {
      const cx = lx + lw / 2, cy = ly + lh / 2;
      if (Math.abs(tx - cx) > Math.abs(ty - cy) * 1.5) { fx = tx > cx ? lx + lw : lx; fy = cy; }
      else { fx = cx; fy = ty > cy ? ly + lh : ly; }
    }
    arrow(s, fx, fy, tx, ty, color);
  }
}
function marker(s, P, color, d = 0.16) {
  s.addShape(pres.shapes.OVAL, { x: P[0] - d / 2, y: P[1] - d / 2, w: d, h: d, fill: { color: WHITE, transparency: 100 }, line: { color, width: 2 } });
}
function table(s, head, rows, x, y, w, colW, o = {}) {
  const fs = o.fontSize || 11;
  const hc = o.head || INK;
  const data = [head.map((h) => ({ text: h, options: { bold: true, color: WHITE, fill: { color: hc }, fontSize: fs, valign: "middle" } }))];
  rows.forEach((r, i) => {
    data.push(r.map((c, j) => {
      let cell = typeof c === "object" && !Array.isArray(c) ? c : { t: String(c) };
      const opt = { fontSize: fs, color: INK, valign: "middle", fill: { color: i % 2 ? TINT : WHITE } };
      if (cell.v) { opt.color = VERD[cell.v]; opt.bold = true; }
      if (cell.b) opt.bold = true;
      if (cell.fill) opt.fill = { color: cell.fill };
      return { text: rich(cell.t, { fontSize: fs, color: opt.color, bold: opt.bold }), options: opt };
    }));
  });
  s.addTable(data, { x, y, w, colW, border: { type: "solid", pt: 0.5, color: RULE }, margin: [3, 5, 3, 5], autoPage: false, rowH: o.rowH });
}
function divider(title, sub, stage, items) {
  SN++;
  const s = pres.addSlide({ masterName: "DARK" });
  const c = ST[stage].c;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y: 2.35, w: 2.2, h: 0.5, fill: { color: c }, line: { color: "FFFFFF", width: 1 }, rectRadius: 0.25 });
  s.addText(ST[stage].t, { x: 0.8, y: 2.35, w: 2.2, h: 0.5, fontSize: 14, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addText(title, { x: 0.8, y: 3.0, w: 11.5, h: 1.0, fontFace: "Cambria", fontSize: title.length > 40 ? 34 : 40, bold: true, color: WHITE, margin: 0, isTextBox: true });
  s.addText(sub, { x: 0.8, y: 4.05, w: 11.5, h: 0.9, fontSize: 18, color: "C9D1DC", margin: 0, isTextBox: true, valign: "top" });
  if (items) s.addText(items, { x: 0.8, y: 5.2, w: 11.5, h: 1.3, fontSize: 14, color: "9AA6B5", margin: 0, isTextBox: true, valign: "top" });
  return s;
}

// =====================================================================
// 1. TITLE
// =====================================================================
{
  SN++;
  const s = pres.addSlide({ masterName: "DARK" });
  s.addText("Mean Well SDR-240-24", { x: 0.8, y: 1.3, w: 11.8, h: 0.8, fontFace: "Cambria", fontSize: 44, bold: true, color: WHITE, margin: 0, isTextBox: true });
  s.addText("A stage-by-stage LTspice simulation of a 240 W, 24 V / 10 A DIN-rail power supply with active PFC", { x: 0.8, y: 2.15, w: 11.5, h: 0.9, fontSize: 22, color: "C9D1DC", margin: 0, isTextBox: true });
  const chain = [["S1", "Input, EMI filter, NTC, bridge", ST.s1.c], ["S2", "Boost PFC (LT1248), 400 V bus", ST.s2.c], ["S3a", "LLC half-bridge, resonant tank", ST.s3a.c], ["S3b", "Isolated feedback (LT1431 + PC817)", ST.s3b.c], ["S3c", "Protections (OLP, CC, OVP, DC OK)", ST.s3c.c], ["S4", "One-way cascade: real PFC bus → LLC", ST.s4.c]];
  chain.forEach((c, i) => {
    const x = 0.8 + i * 2.02;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 3.75, w: 1.86, h: 1.35, fill: { color: c[2] }, line: { color: c[2] }, rectRadius: 0.08 });
    s.addText([{ text: c[0], options: { fontSize: 20, bold: true, color: WHITE, breakLine: true } }, { text: c[1], options: { fontSize: 12, color: WHITE } }], { x: x + 0.08, y: 3.8, w: 1.7, h: 1.25, margin: 0, valign: "top", isTextBox: true });
    if (i < chain.length - 1) arrow(s, x + 1.87, 4.42, x + 2.01, 4.42, "FFFFFF", 1.5);
  });
  s.addText("Interview technical assessment · simulation model is the project's own design (LLC is an engineering choice, not Mean Well's confirmed circuit)", { x: 0.8, y: 5.55, w: 11.6, h: 0.5, fontSize: 14, color: "9AA6B5", margin: 0, isTextBox: true });
  s.addText("LTspice 26.1.1 · all results from archived LTspice logs · December 2026", { x: 0.8, y: 6.1, w: 11.6, h: 0.4, fontSize: 14, color: "9AA6B5", margin: 0, isTextBox: true });
  s.addNotes("Opening: the task was to simulate the SDR-240-24 from its datasheet. I built it as separate, validated stages (S1-S3c), then coupled the real PFC bus into the LLC in S4. The full integrated simulation did not converge in reasonable time; I say that openly and show what replaced it.");
}

// =====================================================================
// 2. AGENDA
// =====================================================================
{
  const s = newSlide("intro", "What this presentation covers", null, "Use this slide to set expectations: 13 parts, every stage explained with its circuit, calculations, waveforms and the honest status of each requirement.");
  const items = [
    ["1", "Assignment and approach", "What was asked, how the work was organised", ST.intro.c],
    ["2", "Datasheet analysis", "Requirements R1–R28 and derived design targets", ST.ds.c],
    ["3", "System architecture", "Block diagram, topology choices, full schematic", ST.arch.c],
    ["4", "S1 front end", "EMI filter, rectifier, NTC inrush limiting", ST.s1.c],
    ["5", "S2 PFC", "LT1248 average-current boost, 400 V bus", ST.s2.c],
    ["6", "S3a LLC power stage", "Resonant tank design, gain, ZVS", ST.s3a.c],
    ["7", "S3b feedback", "LT1431 type III + PC817, loop gain", ST.s3b.c],
    ["8", "S3c protections", "Overload, CC/short, OVP, DC OK, hiccup", ST.s3c.c],
    ["9", "S4 integration", "Failed integrated run vs validated one-way cascade", ST.s4.c],
    ["10", "Final results", "Requirement status table R1–R28", ST.res.c],
    ["11", "Limitations", "Assumptions, open issues, what is not proven", ST.lim.c],
    ["12", "Interview Q&A", "Likely questions with short technical answers", ST.qa.c],
    ["13", "References", "Every file, model, script and log used", ST.ref.c],
  ];
  items.forEach((it, i) => {
    const col = i < 7 ? 0 : 1, row = i < 7 ? i : i - 7;
    const x = 0.5 + col * 6.25, y = 1.3 + row * 0.79;
    s.addShape(pres.shapes.OVAL, { x, y: y + 0.06, w: 0.5, h: 0.5, fill: { color: it[3] }, line: { color: it[3] } });
    s.addText(it[0], { x, y: y + 0.06, w: 0.5, h: 0.5, fontSize: 14, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText([{ text: it[1], options: { fontSize: 16, bold: true, color: INK, breakLine: true } }, { text: it[2], options: { fontSize: 13, color: MUTED } }], { x: x + 0.65, y, w: 5.4, h: 0.66, margin: 0, valign: "middle", isTextBox: true });
  });
}

// =====================================================================
// 3. ASSIGNMENT
// =====================================================================
{
  const s = newSlide("intro", "The assignment and how the work was organised", "the task/task.txt; Documentation/01_Project_Overview.md; Documentation/05_Implementation_Plan.md",
    "Key message: I could not get Mean Well's schematic, so I designed a credible circuit that meets the datasheet, then verified each stage before moving on. Frozen = no further changes without approval, so results stay traceable.");
  heading(s, "What was asked", 0.5, 1.2, 6, INK);
  text(s, bullets([
    "Simulate the Mean Well SDR-240-24 from its datasheet (any simulator)",
    "Represent the real operating function of the supply",
    "Measure relevant input and output values",
    "Be able to explain the circuit, the component choices, the simulation process and the results",
  ]), 0.5, 1.6, 6.0, 2.2);
  heading(s, "How I approached it", 0.5, 3.85, 6, INK);
  text(s, bullets([
    "The datasheet gives specifications, **not the schematic** [D] → I designed my own circuit that meets them",
    "Built and verified one stage at a time (S1 → S2 → S3a → S3b → S3c → S4); each stage **frozen** after review",
    "Vendor models where they exist (LT1248, LT1431, PC817, MOSFETs, diodes); behavioural blocks only where no model exists (LLC oscillator, protection logic)",
    "Every result table is generated by script from the LTspice logs — nothing typed by hand",
  ]), 0.5, 4.25, 6.0, 2.7);
  // right: stage timeline
  heading(s, "Stage-gated flow (each gate = review + freeze)", 6.9, 1.2, 6, INK);
  const st = [["S1", "Front end", "Inrush, leakage", ST.s1.c], ["S2", "PFC", "PF, THD, bus, start-up", ST.s2.c], ["S3a", "LLC open loop", "Gain, ZVS sweep (51 pts)", ST.s3a.c], ["S3b", "Closed loop", "Regulation, ripple, loop gain", ST.s3b.c], ["S3c", "Protections", "OLP, CC, OVP, DC OK", ST.s3c.c], ["S4", "Cascade", "Line cases, hold-up", ST.s4.c]];
  st.forEach((r, i) => {
    const y = 1.65 + i * 0.86;
    box(s, 6.9, y, 0.85, 0.68, r[3]);
    s.addText(r[0], { x: 6.9, y, w: 0.85, h: 0.68, fontSize: 16, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText([{ text: r[1], options: { fontSize: 14, bold: true, color: INK, breakLine: true } }, { text: r[2], options: { fontSize: 12, color: MUTED } }], { x: 7.9, y, w: 3.3, h: 0.68, margin: 0, valign: "middle", isTextBox: true });
    const status = i < 5 ? "FROZEN" : "DONE (cascade)";
    s.addText(status, { x: 11.2, y: y + 0.17, w: 1.65, h: 0.34, fontSize: 11, bold: true, color: i < 5 ? "1E7B45" : "A86200", align: "center", valign: "middle", margin: 0, isTextBox: true, fill: { color: TINT } });
    if (i < st.length - 1) arrow(s, 7.32, y + 0.69, 7.32, y + 0.85, MUTED, 1.25);
  });
}

// =====================================================================
// 4. EVIDENCE LEGEND
// =====================================================================
{
  const s = newSlide("intro", "How to read the evidence on every slide", "Project rule set (evidence tagging) used throughout Documentation/02–11",
    "This is the honesty framework. When an engineer asks 'did you measure that?', the tag answers it. The most important distinction: overall efficiency is [Calc] (product of two measured stages), not measured.");
  const tags = [
    ["[A]", "Datasheet value (Mean Well SDR-240-SPEC.pdf)", "e.g. 24 V ±1 %, 50 mVp-p ripple, 20 ms hold-up"],
    ["[B]", "Reference / standard practice (vendor app notes, IEC)", "e.g. IEC 60725 source impedance, LT1248 example circuit"],
    ["[C]", "My engineering choice or assumption", "e.g. LLC topology, 400 V bus, NTC B-value, 10 kHz opto pole"],
    ["[D]", "The datasheet does not specify it", "e.g. topology, inrush method, DC-OK threshold"],
    ["[Calc]", "Hand / script calculation, not simulated", "e.g. FHA tank design, overall efficiency product"],
    ["[Sim]", "Measured in an LTspice run (with log file)", "e.g. PF 0.9932, V_out 23.9979 V, hold-up 39.5 ms"],
    ["[Sim-char]", "Measured on a vendor model in a characterisation bench", "e.g. LT1248 OVP threshold, MOSFET Q_oss"],
  ];
  tags.forEach((t, i) => {
    const y = 1.25 + i * 0.6;
    s.addText(t[0], { x: 0.5, y, w: 1.35, h: 0.48, fontSize: 15, bold: true, color: WHITE, fill: { color: TAGC[t[0]] }, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText([{ text: t[1], options: { fontSize: 14, bold: true, color: INK, breakLine: true } }, { text: t[2], options: { fontSize: 12, color: MUTED } }], { x: 2.0, y: y - 0.04, w: 5.4, h: 0.56, margin: 0, valign: "middle", isTextBox: true });
  });
  heading(s, "Verdict words used in the result tables", 7.9, 1.25, 5, INK);
  const v = [["PASS", "Requirement met by a simulation with an archived log", VERD.PASS], ["PARTIAL", "Met only at some conditions, or only with a previous design variant", VERD.PARTIAL], ["GAP / FAIL", "Simulated and not met — kept visible as an open issue", VERD.FAIL], ["NOT SIMULATED", "Out of scope or not modelled (stated, not implied)", VERD.NOTSIM]];
  v.forEach((t, i) => {
    const y = 1.7 + i * 0.75;
    s.addText(t[0], { x: 7.9, y, w: 1.75, h: 0.5, fontSize: 13, bold: true, color: t[2], fill: { color: TINT }, align: "center", valign: "middle", margin: 0, isTextBox: true });
    text(s, t[1], 9.8, y, 3.1, 0.6, { fontSize: 13 });
  });
  box(s, 7.9, 4.85, 5.0, 1.85, "FFF6E5", "E3B341");
  text(s, "**Two levels of evidence.** Stage results come from the stage benches (S1–S3c). System results come from the S4 one-way cascade (real PFC bus replayed into the LLC). **No simulation contains both PFC and LLC running together** — the integrated run did not converge (L-S4-1).", 8.05, 4.92, 4.75, 1.72, { fontSize: 13 });
}

// =====================================================================
// SECTION: DATASHEET
// =====================================================================
divider("Datasheet analysis", "What the SDR-240-24 must do — and what the datasheet does not tell us", "ds", "Source document: Datasheet/SDR-240-SPEC.pdf (\"SDR-240-SPEC 2025-02-17\"). Note 1: all parameters at 230 VAC, rated load, 25 °C.");

{
  const s = newSlide("ds", "Output and input requirements (SDR-240-24 column)", "Datasheet/SDR-240-SPEC.pdf; Documentation/02_Datasheet_Analysis.md §1–§2",
    "These are the targets. Note the defaults: 230 VAC, 10 A, 25 °C. Ripple is measured with 0.1 µF // 47 µF at 20 MHz bandwidth — I reproduce the termination but not the bandwidth limit.");
  table(s, ["Output", "Value [A]", "Req."], [
    ["DC voltage / rated current / power", "24 V / 10 A / 240 W", "R1, R2"],
    ["Current range", "0 – 10 A (no minimum load)", "R3"],
    ["Peak current / power", "15 A / 360 W for 3 s max", "R4"],
    ["Ripple & noise", "≤ 50 mVp-p (20 MHz, 0.1 µF ∥ 47 µF)", "R5"],
    ["Voltage adjust range", "24 – 28 V (front-panel pot)", "R6"],
    ["Line / load regulation", "±0.5 % / ±1.0 %", "R7, R8"],
    ["Voltage tolerance", "±1.0 %", "R1"],
    ["Setup / rise time", "650 ms / 60 ms (230 VAC)", "R18"],
    ["Hold-up time (typ.)", "20 ms at 115 and 230 VAC, full load", "R17"],
  ], 0.5, 1.25, 6.1, [2.65, 2.75, 0.7], { fontSize: 12, head: ST.ds.c });
  table(s, ["Input", "Value [A]", "Req."], [
    ["Voltage range", "88 – 264 VAC; 124 – 370 VDC", "R9, R10"],
    ["Frequency", "47 – 63 Hz", "R11"],
    ["Power factor (typ.)", "0.94 @ 230 VAC, 0.99 @ 115 VAC (PF > 0.93)", "R12"],
    ["Efficiency (typ.)", "94 %", "R13"],
    ["AC current (typ.)", "1.3 A @ 230 VAC, 2.6 A @ 115 VAC", "R14"],
    ["Inrush (typ., cold)", "55 A @ 230 VAC, 33 A @ 115 VAC", "R15"],
    ["Leakage current", "< 1 mA at 240 VAC", "R16"],
    ["Input derating", "90 % load at 88 VAC (curve)", "R28"],
  ], 6.85, 1.25, 6.0, [2.0, 3.3, 0.7], { fontSize: 12, head: ST.ds.c });
  text(s, "Requirement IDs R1–R28 are defined in Documentation/06_Test_and_Validation_Plan.md and are used on the final status slides.", 0.5, 6.35, 12.3, 0.5, { fontSize: 12, color: MUTED });
}

{
  const s = newSlide("ds", "Protections, gaps in the datasheet, and derived design targets", "Documentation/02_Datasheet_Analysis.md §3–§5; Documentation/03_Topology_Investigation.md §1.3",
    "The right column is where I turned specifications into circuit numbers. Hold-up energy sets the bulk capacitor, the inrush figure sets the NTC, the leakage limit sets the Y-caps.");
  table(s, ["Protection", "Datasheet behaviour [A]", "Req."], [
    ["Overload 110–150 %", "Works > 3 s, then shuts down, auto-recovery", "R19"],
    ["Overload > 150 % / short", "Constant-current limit, auto-recovery; may shut down after 2 s", "R20"],
    ["Over-voltage", "29 – 33 V, shut down, auto-recovery", "R21"],
    ["Over-temperature", "95 ± 5 °C on heatsink, auto-recovery", "R22"],
    ["DC OK relay", "Closed = OK; threshold NOT specified [D]", "R24"],
  ], 0.5, 1.25, 6.4, [1.9, 3.8, 0.7], { fontSize: 12, head: ST.ds.c });
  heading(s, "Not in the datasheet [D] → my choices [C]", 0.5, 4.05, 6.4, ST.ds.c, 15);
  text(s, bullets([
    "Topology of PFC and DC-DC stage → CCM boost PFC + LLC half-bridge",
    "Inrush-limiting method → NTC thermistor (5 Ω cold)",
    "DC-OK thresholds → opens < 90 %, closes > 92 % of V_set",
    "Bulk-bus voltage → 400 V regulated",
  ], 13), 0.5, 4.45, 6.4, 2.4);
  heading(s, "Turning specifications into numbers", 7.2, 1.2, 5.7, INK, 16);
  const calcs = [
    ["Bus voltage", "> 264 V·√2 = 373 V + ripple margin → **400 V**; OVP 427 V < 450 V cap rating [Calc]"],
    ["Hold-up → C_bulk", "t = C·(V₁² − V₂²)/(2P). 20 ms at ≈ 249 W from 390 V to 300 V needs ≈ 160 µF → **180 µF / 450 V** [Calc]"],
    ["Inrush → NTC", "325 V / 55 A ≈ 5.9 Ω total cold path → NTC **R25 = 5 Ω** [Calc]"],
    ["Leakage → Y-caps", "I = V·2πf·C = 240·2π·60·2.2 nF = **0.199 mA** < 1 mA [Calc]"],
    ["Efficiency budget", "94 % total → each stage ≈ 97 %; LLC chosen for ZVS [C]"],
  ];
  calcs.forEach((c, i) => {
    const y = 1.65 + i * 1.04;
    box(s, 7.2, y, 5.65, 0.92, TINT);
    text(s, [{ text: c[0], options: { fontSize: 13, bold: true, color: ST.ds.c, breakLine: true } }, ...rich(c[1], { fontSize: 13, color: INK })], 7.32, y + 0.04, 5.45, 0.86);
  });
}

// =====================================================================
// SECTION: ARCHITECTURE
// =====================================================================
divider("System architecture", "Two power stages with a regulated 400 V bus between them, isolated feedback, secondary-side protections", "arch");

{
  const s = newSlide("arch", "Block diagram of the simulation model", "Documentation/00_System_Block_Diagram.svg; Simulation/Schematics/SDR240_full_system.asc",
    "Walk the power path left to right. Then the control: the PFC controller is on the primary side; the LLC output is regulated from the secondary through LT1431 and the PC817 opto, which crosses the isolation barrier.");
  const Y = 1.7, H = 1.45;
  const blocks = [
    [0.45, 1.75, "AC input\n88–264 VAC", "Lsrc, B1", ST.ds.c],
    [2.35, 1.95, "EMI filter + NTC", "Cx 0.47 µF, CM choke 10 mH, Cy 2.2 nF, NTC 5 Ω", ST.s1.c],
    [4.45, 1.45, "Bridge", "4 × RR2LAM6S", ST.s1.c],
    [6.05, 1.95, "Boost PFC", "700 µH, SPA11N60C3, RFUH10TF6S, LT1248", ST.s2.c],
    [8.15, 1.25, "DC link", "180 µF, 400 V", ST.s2.c],
    [9.55, 1.55, "LLC half-bridge", "2× IPB65R420CFD, Cr 39 nF, Lr 65 µH", ST.s3a.c],
    [11.25, 1.65, "Transformer + rectifier + filter", "n = 8, 2× RB238NS100, 3 mF + 1 µH + 470 µF", ST.s3a.c],
  ];
  blocks.forEach((b) => {
    box(s, b[0], Y, b[1], H, b[4]);
    s.addText([{ text: b[2], options: { fontSize: 13, bold: true, color: WHITE, breakLine: true } }, { text: b[3], options: { fontSize: 10.5, color: WHITE } }], { x: b[0] + 0.06, y: Y + 0.05, w: b[1] - 0.12, h: H - 0.1, margin: 0, valign: "middle", align: "center", isTextBox: true });
  });
  for (let i = 0; i < blocks.length - 1; i++) arrow(s, blocks[i][0] + blocks[i][1], Y + H / 2, blocks[i + 1][0], Y + H / 2, INK, 2);
  // output
  s.addText("24 V / 10 A", { x: 11.25, y: 1.25, w: 1.65, h: 0.4, fontSize: 14, bold: true, color: ST.s3a.c, align: "center", margin: 0, isTextBox: true });
  // isolation barrier
  s.addShape(pres.shapes.LINE, { x: 11.18, y: 1.2, w: 0, h: 5.4, line: { color: "B42332", width: 1.5, dashType: "dash" } });
  s.addText("isolation barrier", { x: 10.0, y: 6.3, w: 1.15, h: 0.3, fontSize: 10, color: "B42332", align: "right", margin: 0, isTextBox: true });
  // control row
  const cy = 4.05;
  box(s, 6.05, cy, 1.95, 1.1, WHITE, ST.s2.c);
  text(s, "**LT1248 PFC controller**\nI-loop 14 kHz, V-loop 4–10 Hz", 6.1, cy + 0.05, 1.85, 1.0, { fontSize: 11, align: "center", valign: "middle" });
  arrow(s, 7.0, cy, 7.0, Y + H, ST.s2.c, 1.5);
  box(s, 9.0, cy, 2.05, 1.1, WHITE, ST.s3b.c);
  text(s, "**Primary LLC control** [C]\nVCO 55–200 kHz, 250 ns dead time, burst", 9.05, cy + 0.05, 1.95, 1.0, { fontSize: 11, align: "center", valign: "middle" });
  arrow(s, 10.3, cy, 10.3, Y + H, ST.s3b.c, 1.5);
  box(s, 11.3, cy, 1.6, 1.1, WHITE, ST.s3b.c);
  text(s, "**LT1431 type III** + divider (24–28 V)", 11.33, cy + 0.05, 1.54, 1.0, { fontSize: 11, align: "center", valign: "middle" });
  arrow(s, 12.1, Y + H, 12.1, cy, ST.s3b.c, 1.5);
  arrow(s, 11.3, cy + 0.55, 11.05, cy + 0.55, ST.s3b.c, 1.5);
  s.addText("PC817 opto", { x: 10.6, y: cy + 1.12, w: 1.3, h: 0.3, fontSize: 10, color: ST.s3b.c, align: "center", margin: 0, isTextBox: true });
  box(s, 11.3, 5.55, 1.6, 0.95, WHITE, ST.s3c.c);
  text(s, "**Protections** CC 15.5 A, OLP, OVP 31 V, DC OK", 11.33, 5.58, 1.54, 0.9, { fontSize: 10.5, align: "center", valign: "middle" });
  box(s, 9.0, 5.55, 2.05, 0.95, WHITE, ST.s3c.c);
  text(s, "**Primary protection** fast OCP (5.5 A I_Lr), restart soft-start", 9.05, 5.58, 1.95, 0.9, { fontSize: 10.5, align: "center", valign: "middle" });
  // legend text left
  text(s, bullets([
    "**Power path** (top row): line → EMI filter/NTC → bridge → boost PFC → 400 V bus → LLC → transformer → 24 V",
    "**PFC control** shapes the input current like the line voltage and regulates the bus",
    "**LLC control** varies frequency: lower f → more gain → more output voltage",
    "Feedback is taken on the **secondary** and crosses the barrier through the opto",
  ], 13), 0.45, 3.95, 5.4, 2.9);
}

{
  const s = newSlide("arch", "Why these topologies (my engineering choice [C])", "Documentation/03_Topology_Investigation.md §3–§4; Documentation/04_LTspice_Feasibility.md",
    "If asked 'is this Mean Well's circuit?' — no. The datasheet only shows blocks. LLC is the dominant topology for 150–500 W high-efficiency supplies with a PFC front end, which is consistent with 94 % and free-air cooling. Active-clamp forward with LT3752-1 was the approved fallback.");
  heading(s, "PFC stage", 0.5, 1.2, 6, ST.s2.c);
  table(s, ["Option", "Assessment"], [
    [{ t: "CCM boost, average current mode (LT1248)", b: true }, { t: "**Chosen.** Industry default 150 W – 1 kW, PF > 0.99 at low line, low peak current; vendor model available" }],
    ["CrM / transition-mode boost (LT8312)", "Peak current 2× average: borderline at 240 W and 88 VAC"],
    ["Interleaved / bridgeless / totem-pole", "For > 1 kW or > 95 % total; no controller model. Rejected"],
  ], 0.5, 1.6, 6.1, [2.4, 3.7], { fontSize: 12, head: ST.s2.c });
  heading(s, "Isolated DC-DC stage", 6.85, 1.2, 6, ST.s3a.c);
  table(s, ["Option", "Typ. η", "Assessment"], [
    [{ t: "LLC half-bridge resonant", b: true }, "95–97 %", { t: "**Chosen [C].** ZVS primary, soft secondary commutation, best from a regulated bus. No vendor controller model → behavioural VCO" }],
    ["Active-clamp forward (LT3752-1)", "92–95 %", "Approved fallback; vendor model; output inductor loss"],
    ["Two-switch forward", "90–93 %", "Classic but hard to reach 94 % total"],
    ["Phase-shift full bridge", "93–95 %", "4 switches at 240 W: overkill"],
    ["QR flyback", "88–91 %", "Unsuitable for 10 A / 240 W"],
  ], 6.85, 1.6, 6.0, [1.95, 0.8, 3.25], { fontSize: 12, head: ST.s3a.c });
  box(s, 0.5, 4.3, 6.1, 2.5, TINT);
  text(s, [{ text: "Why the two-stage structure is necessary", options: { fontSize: 15, bold: true, color: INK, breakLine: true } }, ...bullets([
    "PF > 0.93 at 240 W requires active PFC (IEC 61000-3-2 class)",
    "The PFC produces a **regulated 400 V bus** independent of 88–264 VAC",
    "The LLC is then designed for a narrow input range (300–443 V), which keeps its frequency range small and its efficiency high",
    "The bus capacitor stores the hold-up energy (½CV²)",
  ], 13)], 0.62, 4.38, 5.9, 2.4);
  box(s, 6.85, 5.1, 6.0, 1.7, "FFF6E5", "E3B341");
  text(s, "**Important caveat.** The datasheet block diagram shows only \"PFC\", \"power switching\", \"rectifiers & filter\" and \"detection circuits\" [A]. The DC-DC topology is not stated [D]. The LLC is therefore **my design choice**, not a claim about Mean Well's actual circuit.", 6.98, 5.17, 5.75, 1.6, { fontSize: 13 });
}

{
  const s = newSlide("arch", "The complete system on one LTspice sheet", "Simulation/Schematics/SDR240_full_system.asc (drawn from Simulation/S4_System/s4_0_smoke.net by make_full_system.py)",
    "This sheet is a documentation drawing of the whole model, wired, verified against the frozen netlists. Be clear: this exact integrated netlist did NOT converge in a practical time. The validated results come from the stage benches and the S4 cascade.");
  const im = shot(s, "fs_overview.png", 0.5, 1.15, 9.1);
  const lab = [["1 Input / EMI", 180, 150, ST.s1.c], ["2 PFC", 440, 150, ST.s2.c], ["3 DC link", 575, 150, ST.s2.c], ["4 LLC half-bridge", 800, 150, ST.s3a.c], ["5 Transformer", 1065, 150, ST.s3a.c], ["6 Output filter", 1300, 150, ST.s3a.c], ["2 PFC controller", 250, 395, ST.s2.c], ["7 LLC control", 820, 440, ST.s3b.c], ["7 Feedback", 1150, 440, ST.s3b.c], ["8 Protection", 1650, 440, ST.s3c.c]];
  lab.forEach((l) => {
    const [px, py] = im.P(l[1], l[2]);
    s.addText(l[0], { x: px - 0.55, y: py - 0.13, w: 1.25, h: 0.26, fontSize: 9.5, bold: true, color: WHITE, fill: { color: l[3] }, align: "center", valign: "middle", margin: 0, isTextBox: true });
  });
  text(s, [{ text: "What the sheet is", options: { fontSize: 15, bold: true, color: INK, breakLine: true } }, ...bullets([
    "One fully wired schematic of every stage, 8 dashed boxes",
    "Assembled from the **frozen** S2 and S3c netlists, joined at BUS / PGND",
    "Element-by-element check against the netlists: identical",
    "Dotted line = isolation barrier (opto + transformer)",
  ], 12.5)], 9.85, 1.15, 3.05, 3.2);
  box(s, 9.85, 4.45, 3.05, 2.4, "FDECEC", "B42332");
  text(s, "**What it is not.** No simulation result comes from this sheet. The integrated transient of this exact netlist **did not converge** in practical time (≈ 58 s per simulated ms, 20,740 \"tolerance relaxed\" warnings) — limitation **L-S4-1**.", 9.95, 4.52, 2.85, 2.3, { fontSize: 12.5 });
  text(s, "Zoomed views of each box follow in the stage sections.", 0.5, 5.35, 9.1, 0.35, { fontSize: 12, color: MUTED });
  text(s, bullets([
    "Ideal blocks are labelled [B] on the sheet: VCO, gate drivers, CC amplifier, protection logic S3C_PROT, fault-injection switches (idle)",
    "Grounds: node 0 = line neutral reference; PGND = PFC/LLC power ground; SGND = isolated secondary ground (tied to 0 by Riso = 10 MΩ)",
  ], 12), 0.5, 5.7, 9.1, 1.2);
}

{
  const s = newSlide("arch", "Simulation methodology and the rules that kept it credible", "Documentation/04_LTspice_Feasibility.md; Documentation/09 §4; Simulation/Tools/ltspice_run.py, rawstream.py",
    "These are lessons learned and good practice. The alternate solver was necessary for the LT1248 model. Sequential runs only because concurrent LTspice batch jobs livelocked the machine. 40 ns max step was proven by a calibration run on the most violent fault.");
  const cols = [
    ["Solver and time step", ST.s2.c, ["**Alternate solver** for S2 and S3: the normal solver produced non-physical samples in the LT1248 model (\"u1\") and failed once in S3a", "**40 ns maximum step** for every LLC run; a relaxed step failed the calibration on the hard-short event", "Non-physical samples counted and required to be 0 (S2 tables)"]],
    ["Execution discipline", ST.s3a.c, ["Runs strictly **one at a time** (concurrent LTspice batch jobs livelocked)", "Every result table **generated from the logs** by report_*.py — never typed", "Big .raw files read by a streaming reader (rawstream.py, 8 GB RAM machine)", "Failed runs kept with _FAILED in the log name, never deleted"]],
    ["Model honesty", ST.s3c.c, ["Vendor models where they exist; behavioural blocks labelled [B]", "Fault timers of 2–3 s simulated in two benches: switching bench with **SCALED TEST** timers + timing bench at full scale", "Stages **frozen** after review: no silent re-tuning to hit datasheet numbers"]],
  ];
  cols.forEach((c, i) => {
    const x = 0.5 + i * 4.18;
    box(s, x, 1.25, 3.98, 0.5, c[1]);
    s.addText(c[0], { x, y: 1.25, w: 3.98, h: 0.5, fontSize: 15, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
    box(s, x, 1.8, 3.98, 3.55, TINT);
    text(s, bullets(c[2], 13), x + 0.1, 1.9, 3.8, 3.4);
  });
  heading(s, "Measured simulation cost (why the integrated run was impractical)", 0.5, 5.5, 12, INK, 15);
  table(s, ["Bench", "Cost per simulated ms", "Example"], [
    ["S2 PFC alone (alt solver)", "≈ 1.1 – 1.4 s/ms (3.7 s/ms at 264 V)", "T01 200–240 ms in 4–15 min"],
    ["S3 LLC alone (40 ns)", "≈ 3–4 s/ms loaded, up to 12 s/ms in faults", "C0 50 ms in 203 s"],
    [{ t: "S4 integrated PFC + LLC", b: true }, { t: "≈ 50–58 s/ms → 100 ms ≈ 85 min, test set ≈ 8–9 h", v: "FAIL" }, "Stopped at 15.43 ms (900 s timeout)"],
  ], 0.5, 5.88, 12.35, [3.6, 4.85, 3.9], { fontSize: 12 });
}

// =====================================================================
// SECTION S1
// =====================================================================
divider("S1 — Input front end", "EMI filter, inrush limiting with an NTC, full-wave rectification, earth leakage", "s1", "Documentation/08_S1_Front_End_Design_and_Results.md · Simulation/S1_FrontEnd/ · Results/Tables/S1_results.md");

{
  const s = newSlide("s1", "S1 circuit: EMI filter, NTC and bridge", "Simulation/Schematics/SDR240_full_system.asc (stage 1 and stage 2 boxes); Documentation/08 §2",
    "Explain each part's job. Line impedance Lsrc is part of the test, not of the product. The CM choke has an Rpar to model ferrite core loss: without it the choke and Y-caps rang with Q of about 10,000 and corrupted the first leakage result.");
  const im = shot(s, "fs_stage1_crop.png", 0.5, 1.2, 4.6, 855, 862);
  callout(s, "Line impedance (test source)", 0.55, 5.95, 2.0, 0.45, im.P(228, 362), ST.s1.c, 11);
  callout(s, "X-cap + 1 MΩ discharge", 2.0, 0.95, 1.9, 0.4, im.P(342, 455), ST.s1.c, 11);
  callout(s, "CM choke 2 × 10 mH, k 0.99", 2.65, 5.95, 2.4, 0.45, im.P(560, 372), ST.s1.c, 11);
  callout(s, "Y-caps 2.2 nF to FG", 3.95, 0.95, 1.6, 0.4, im.P(675, 445), ST.s1.c, 11);
  const im2 = shot(s, "fs_pfc_power.png", 5.35, 1.2, 7.55);
  callout(s, "NTC 5 Ω (thermal model)", 5.4, 4.95, 1.9, 0.42, im2.P(187, 375), ST.s1.c, 11);
  callout(s, "Bridge D1–D4 (RR2LAM6S)", 7.45, 4.95, 2.1, 0.42, im2.P(390, 540), ST.s1.c, 11);
  callout(s, "Bypass diode Dbyp: carries the inrush around the boost inductor", 9.7, 4.95, 3.2, 0.62, im2.P(755, 262), ST.s2.c, 11);
  text(s, bullets([
    "**Differential-mode** noise is filtered by Cx1 and the choke leakage (≈ 200 µH)",
    "**Common-mode** noise: choke windings add for CM current, Y-caps return it to FG",
    "**Inrush:** at switch-on the empty 180 µF bus charges through NTC → bridge → Dbyp",
  ], 13), 5.35, 5.75, 7.55, 1.25);
}

{
  const s = newSlide("s1", "S1 component choices and why", "Documentation/08_S1_Front_End_Design_and_Results.md §2, §8.3",
    "Point out the classification column. The NTC R25 comes from the datasheet inrush; B and Rth are typical values. The NTC stays in circuit (no relay bypass) — it dissipates 1.24 W at 230 V and is hot at low line.");
  table(s, ["Ref", "Value / model", "Function", "Why this value", "Class"], [
    ["B1 + Lsrc", "Switch-on at 90°; 796 µH + 0.4 Ω (IEC 60725) or 20 µH + 0.05 Ω (stiff)", "Mains source and line impedance", "90° peak = worst-case capacitor inrush; datasheet does not state test impedance, so both bounds simulated", "[B]/[C]"],
    ["Cx1, Rdis", "0.47 µF X2; 1 MΩ", "DM filter; X-cap discharge", "Typical 240 W Class B; τ = 0.47 s for safety discharge; 53 mW standby", "[C]/[B]"],
    ["Lcm1/Lcm2", "10 mH, 0.15 Ω, Rpar 2 kΩ, k = 0.99", "Common-mode choke", "Rpar models ferrite core loss; without it the CM resonance had Q ≈ 10⁴", "[C]"],
    ["Cy1, Cy2", "2.2 nF Y-class to FG", "CM return path", "Leakage 0.199 mA at 240 V/60 Hz < 1 mA limit", "[A]/[C]"],
    ["NTC1", "R25 = 5 Ω, B = 3000 K, Rth 50 K/W, Cth 1.6 J/K", "Inrush limiter, self-heating", "325 V / 55 A ≈ 5.9 Ω total cold path", "[A]-derived"],
    ["D1–D4", "RR2LAM6S (600 V)", "Full-wave bridge", "Standard recovery, V_F ≈ 0.91 V at 2 A; model I_ave 2 A (ratings not enforced in SPICE)", "[C]"],
    ["Cin", "0.47 µF film", "PFC HF input capacitor", "Supplies boost-inductor ripple current", "[C]"],
    ["Cbulk", "180 µF / 450 V, ESR 0.3 Ω", "HV DC link", "20 ms hold-up from ≈ 390 V to 300 V needs ≥ 160 µF", "[Calc]"],
  ], 0.5, 1.2, 12.35, [1.15, 2.85, 1.95, 5.45, 0.95], { fontSize: 11.5, head: ST.s1.c });
  box(s, 0.5, 5.95, 12.35, 0.9, TINT);
  text(s, "**NTC at full load [Calc]:** 230 VAC → 87 °C, R_hot 0.89 Ω, **1.24 W**; 115 VAC → 125 °C, 2.0 W; 88 VAC → 138 °C, 2.27 W. The NTC is left in circuit (no relay bypass) — a documented decision, costing ≈ 0.4–0.8 % efficiency.", 0.62, 6.0, 12.1, 0.8, { fontSize: 13 });
}

{
  const s = newSlide("s1", "S1 result: cold-start inrush at the worst-case phase (90°)", "Results/Tables/S1_results.md; log Results/Logs/S1_T01_Inrush_20261203-0111.log; raw Simulation/Verify_GUI/S1_T01_Inrush_v.raw",
    "Four cases in one plot. The stiff-source 230 V case is the datasheet-like condition: 54.6 A vs 55 A typical. At 115 V the model is lower than the datasheet (26.8 vs 33 A); it was not tuned because one linear resistance cannot satisfy both points.");
  const im = shot(s, "wf_s1_inrush.png", 0.5, 1.15, 8.3);
  callout(s, "230 V, stiff source: **54.6 A** (datasheet 55 A) [Sim]", 3.35, 3.1, 2.95, 0.55, im.P(556, 440), "B42332", 11, "l");
  callout(s, "230 V, IEC impedance: 42.8 A", 3.75, 4.0, 2.2, 0.42, im.P(568, 515), "1E7B45", 11, "l");
  callout(s, "115 V stiff: 26.8 A (33 A typ.)", 0.62, 3.35, 1.75, 0.55, im.P(266, 622), "1F7A80", 11, "b");
  callout(s, "Bus: 322.8 V / 160.4 V (rectified peak, PFC off)", 4.9, 1.35, 3.1, 0.45, im.P(1500, 32), ST.s1.c, 11, "b");
  table(s, ["Case", "Peak [A]", "Datasheet", "Δ"], [
    ["230 V stiff", "54.6", "55", { t: "−1 %", v: "PASS" }],
    ["230 V IEC", "42.8", "55", "−22 %"],
    ["115 V stiff", "26.8", "33", { t: "−19 %", v: "PARTIAL" }],
    ["115 V IEC", "20.9", "33", "−37 %"],
  ], 9.05, 1.15, 3.8, [1.3, 0.85, 0.9, 0.75], { fontSize: 12, head: ST.s1.c });
  text(s, [{ text: "Why 115 V cannot be matched by tuning", options: { fontSize: 14, bold: true, color: INK, breakLine: true } }, ...bullets([
    "Linear limiter: I_pk ∝ V_pk → model ratio 0.49, datasheet ratio 0.60",
    "Lowering R to reach 33 A at 115 V gives ≈ 67 A at 230 V",
    "So the datasheet limiter is probably not a pure cold NTC, or was tested differently [D]",
  ], 12.5)], 9.05, 3.05, 3.8, 2.6);
  text(s, "Traces: top = V(bus)−V(pgnd); bottom = bulk-charging current I(Dbyp)+I(Lboost). NTC at 25 °C, no load. I²t = 1.80 A²s (230 V stiff) [Sim].", 0.5, 4.95, 8.3, 0.6, { fontSize: 12, color: MUTED });
  box(s, 0.5, 5.65, 12.35, 1.2, TINT);
  text(s, "**What the waveform shows:** the inrush is one half-cycle pulse that charges the bulk capacitor to the line peak. 98–99 % of it flows through the bypass diode Dbyp; the 700 µH boost inductor path is too slow (0.37–0.89 A). After the first pulse the following peaks only top up the capacitor.", 0.62, 5.7, 12.1, 1.1, { fontSize: 13 });
}

{
  const s = newSlide("s1", "S1 results: earth leakage and switch-on sensitivity", "Results/Tables/S1_results.md (T02, T03); logs S1_T02_Leakage_20261203-0111.log, S1_T03_SwitchOn_20261203-0113.log",
    "The leakage matches the hand calculation almost exactly, a good sanity check. The hot-restart row is the honest weakness of NTC-only limiting: 147.6 A if the supply is restarted while the NTC is still hot. The datasheet only specifies cold start.");
  heading(s, "T02 earth leakage (Y-capacitor current into FG)", 0.5, 1.2, 6, ST.s1.c, 15);
  table(s, ["Condition", "I_leak [Sim]", "Hand calc", "Limit [A]"], [
    ["240 VAC / 60 Hz", { t: "0.200 mA", v: "PASS" }, "0.199 mA", "< 1 mA"],
    ["240 VAC / 50 Hz", "0.166 mA", "0.166 mA", "< 1 mA"],
    ["264 VAC / 50 Hz", "0.183 mA", "0.182 mA", "—"],
  ], 0.5, 1.6, 6.0, [1.8, 1.4, 1.3, 1.5], { fontSize: 12, head: ST.s1.c });
  text(s, "Calculation: I = V·2πf·C_Y = 240 V · 2π · 60 Hz · 2.2 nF = 0.199 mA [Calc]. Simulated value agrees within 0.5 %.", 0.5, 3.0, 6.0, 0.7, { fontSize: 13 });
  heading(s, "T03 switch-on sensitivity (stiff source, no load)", 6.85, 1.2, 6, ST.s1.c, 15);
  table(s, ["Case", "Line pk [V]", "Bulk pk [A]", "I²t [A²s]"], [
    ["230 V, 90°, baseline", "588", "54.6", "1.80"],
    ["230 V, switch-on at 45°", "416", "39.5", "1.39"],
    ["+ MOV 275 VAC", "585", "54.4", "1.79"],
    ["Lossy wiring (Q≈10)", "548", "52.1", "1.68"],
    [{ t: "HOT restart, NTC 103 °C", b: true }, "585", { t: "147.6", v: "FAIL" }, "7.19"],
    ["115 V HOT restart, 138 °C", "293", "82.6", "2.18"],
  ], 6.85, 1.6, 6.0, [2.4, 1.2, 1.2, 1.2], { fontSize: 12, head: ST.s1.c });
  box(s, 0.5, 4.0, 6.0, 2.8, TINT);
  text(s, [{ text: "About the ≈ 588 V switch-on spike", options: { fontSize: 14, bold: true, breakLine: true } }, ...bullets([
    "Closing the ideal switch at the peak rings the X-cap with the line inductance",
    "It falls with a later phase (416 V at 45°) and with realistic wiring loss",
    "A MOV clamps it in hardware; in the model it is a test artefact of the ideal source",
  ], 12.5)], 0.62, 4.08, 5.8, 2.7);
  box(s, 6.85, 4.75, 6.0, 2.05, "FDECEC", "B42332");
  text(s, "**Open item (limiter study on hold by decision):** a hot restart gives 147.6 A at 230 V because the NTC is still low-resistance. The datasheet specifies cold start only [A]. A relay/SCR bypass would fix the hot-restart and the 1.2 W NTC loss; the study bench exists (build_limiter_study.py) but was **not run**.", 6.97, 4.82, 5.78, 1.95, { fontSize: 12.5 });
}

// =====================================================================
// SECTION S2
// =====================================================================
divider("S2 — Power-factor correction", "CCM boost with the LT1248 average-current-mode controller: sine-shaped input current and a regulated 400 V bus", "s2", "Documentation/09_S2_PFC_Design_and_Results.md · Results/Tables/S2_design_calculations.md · Results/Tables/S2_results.md · Simulation/S2_PFC/");

{
  const s = newSlide("s2", "How the boost PFC works: two nested loops", "Documentation/09_S2_PFC_Design_and_Results.md §1",
    "Inner loop: fast current loop makes the average inductor current follow a rectified-sine reference. Outer loop: slow voltage loop sets the amplitude of that reference so the bus stays at 400 V. The voltage loop must be slow (4–10 Hz) or the 100 Hz bus ripple would distort the current reference (3rd harmonic).");
  // diagram
  const bx = (x, y, w, h, t, c) => { box(s, x, y, w, h, WHITE, c); text(s, t, x + 0.05, y + 0.03, w - 0.1, h - 0.06, { fontSize: 12, align: "center", valign: "middle" }); };
  bx(0.5, 1.4, 1.7, 0.85, "**|v_in|** via R_IAC 1 MΩ → I_AC (shape)", ST.s2.c);
  bx(0.5, 3.15, 1.7, 0.85, "**V_bus** divider 1 MΩ / 19.1 kΩ", ST.s2.c);
  bx(2.75, 3.15, 1.9, 0.85, "**Voltage amp** (7.5 V ref) f_c 4–10 Hz", ST.s2.c);
  bx(2.75, 1.4, 1.9, 0.85, "**Multiplier** I_M = I_AC · f(V_AOUT)", ST.s2.c);
  bx(5.2, 1.4, 1.9, 0.85, "**Current amp** f_ci ≈ 14 kHz", ST.s2.c);
  bx(7.65, 1.4, 1.6, 0.85, "**PWM** 100 kHz ramp → gate", ST.s2.c);
  bx(7.65, 3.15, 1.6, 0.85, "Boost power stage, R_sense 0.1 Ω", ST.s2.c);
  arrow(s, 2.2, 1.82, 2.75, 1.82, INK); arrow(s, 2.2, 3.57, 2.75, 3.57, INK);
  arrow(s, 3.7, 3.15, 3.7, 2.25, INK); arrow(s, 4.65, 1.82, 5.2, 1.82, INK); arrow(s, 7.1, 1.82, 7.65, 1.82, INK);
  arrow(s, 8.45, 2.25, 8.45, 3.15, INK); arrow(s, 7.65, 3.75, 6.15, 3.75, ST.s2.c); arrow(s, 6.15, 3.75, 6.15, 2.25, ST.s2.c);
  text(s, "−I_L·R_s", 6.2, 2.7, 1.3, 0.35, { fontSize: 11, color: ST.s2.c });
  text(s, "inner loop: avg(I_L)·R_s = I_M·R_MOUT", 4.75, 4.1, 4.6, 0.35, { fontSize: 12, color: ST.s2.c, bold: true });
  text(s, "outer loop", 2.75, 4.1, 1.9, 0.35, { fontSize: 12, color: ST.s2.c, bold: true });
  text(s, bullets([
    "**Current loop (fast):** the reference I_M has the shape of the rectified line voltage, so the input current is a sine in phase with the voltage → PF ≈ 1",
    "**Voltage loop (slow):** sets only the amplitude of the current reference. Bandwidth ≪ 100 Hz, so the bus ripple does not distort the current",
    "**No line feed-forward** in the LT1248: V_AOUT must move from ≈ 3.2 V (264 VAC) to 6.6 V (88 VAC), and the loop gain changes with line",
    "**Built-in protections:** I_M clamp (power limit), cycle-by-cycle PKlim (6.49 A), OVP pin (≈ 8.0 V ≙ 427 V bus), soft-start",
  ], 13), 9.6, 1.25, 3.3, 5.6);
  box(s, 0.5, 4.75, 8.75, 2.05, TINT);
  text(s, [{ text: "Boost power stage in one sentence", options: { fontSize: 14, bold: true, breakLine: true } }, ...rich("When Q1 is on, the inductor stores energy from the rectified line; when Q1 turns off, the inductor current flows through Dboost into the 400 V bus. Duty cycle D = 1 − v_in/V_bus, so D goes from ≈ 0.07 (264 V peak) to 0.69 (88 V peak) [Calc]. CCM keeps peak currents low at 240 W.", { fontSize: 13, color: INK })], 0.62, 4.82, 8.5, 1.95);
}

{
  const s = newSlide("s2", "PFC power stage (LTspice)", "Simulation/Schematics/SDR240_full_system.asc (stage 2/3 boxes); Results/Tables/S2_design_calculations.md §2, §6",
    "MOSFET choice was made by simulation (T00): SPA11N60C3 vs R6020PNJ at 115 V. R6020PNJ has lower Rds(on) but higher switching loss — it lost. UPSC600 Schottky was a sensitivity case only (1 A rating too low).");
  const im = shot(s, "fs_pfc_power.png", 0.5, 1.15, 8.6);
  callout(s, "Lboost 700 µH: ≈ 33 % ripple at 88 VAC peak", 2.3, 0.95, 2.6, 0.5, im.P(725, 332), ST.s2.c, 11, "r");
  callout(s, "Q1 SPA11N60C3 650 V / 0.34 Ω", 4.35, 4.95, 2.3, 0.5, im.P(850, 440), ST.s2.c, 11, "t");
  callout(s, "Dboost RFUH10TF6S 600 V ultrafast", 6.2, 0.95, 2.4, 0.5, im.P(918, 340), ST.s2.c, 11, "b");
  callout(s, "Cbulk 180 µF / 450 V", 6.9, 4.95, 1.9, 0.5, im.P(1165, 525), ST.s2.c, 11, "t");
  callout(s, "Rsense 0.1 Ω (negative sense)", 1.95, 4.95, 2.2, 0.5, im.P(680, 818), ST.s2.c, 11, "t");
  table(s, ["Device test T00 at 115 V / 250 W [Sim]", "P_Q1", "PFC η", "THD"], [
    [{ t: "SPA11N60C3 + RFUH10TF6S (chosen)", b: true }, "4.19 W", "96.42 %", "2.88 %"],
    ["R6020PNJ (0.19 Ω, larger Q_oss)", "6.25 W", "95.55 %", "3.06 %"],
    ["UPSC600 Schottky (1 A part, sensitivity)", "2.48 W", "96.98 %", "2.88 %"],
  ], 0.5, 5.65, 8.6, [4.5, 1.2, 1.5, 1.4], { fontSize: 11.5, head: ST.s2.c });
  text(s, [{ text: "Key stresses (250 ns-averaged) [Sim]", options: { fontSize: 14, bold: true, breakLine: true } }, ...bullets([
    "V_DS max 408–410 V on a 650 V part (≤ 63 %)",
    "Inductor peak 4.66 A at 88 VAC; PKlim trip 6.49 A; assumed saturation ≥ 8 A [C]",
    "Bulk ripple current 1.91 A rms at 115 V (part must be rated ≥ 1.3–2 A)",
    "Raw single-sample spikes (up to 45 A) are reverse-recovery edges with ideal wiring, not design stress",
  ], 12.5)], 9.35, 1.15, 3.55, 4.4);
  text(s, "Dbyp conducts only at start-up and when the bus sags below the line peak.", 9.35, 5.7, 3.55, 0.9, { fontSize: 12, color: MUTED });
}

{
  const s = newSlide("s2", "PFC controller LT1248 and its compensation (LTspice)", "Simulation/Schematics/SDR240_full_system.asc (stage 2 controller box); Results/Tables/S2_design_calculations.md §3, §7, §8",
    "Point to the two compensation networks. The separate OVP divider (Rovt/Rovb) was added after the start-up test failed: the OVP pin originally shared the loop divider, and the compensation current pulled it 3 V low, so OVP never tripped while the bus went to 555 V.");
  const im = shot(s, "fs_pfc_ctrl.png", 0.5, 1.15, 8.6);
  callout(s, "Current-loop comp: Rf 22 kΩ, Cz 1.5 nF, Cp 150 pF → f_ci 14.2 kHz", 0.55, 5.1, 3.3, 0.62, im.P(330, 560), ST.s2.c, 11, "t");
  callout(s, "Rset 15 kΩ / Cset 1 nF → 99.4 kHz", 2.55, 0.92, 2.5, 0.42, im.P(590, 560), ST.s2.c, 11, "b");
  callout(s, "Voltage-loop comp: Rz 37.4 kΩ, Cf 1.5 µF, Cpv 150 nF", 5.3, 0.92, 3.6, 0.42, im.P(1260, 290), ST.s2.c, 11, "b");
  callout(s, "Separate OVP divider (fix after T02)", 6.25, 5.1, 2.8, 0.45, im.P(1580, 520), "B42332", 11, "t");
  callout(s, "Bus divider 1 MΩ / 19.1 kΩ → 400.1 V", 4.05, 5.1, 2.1, 0.62, im.P(1655, 400), ST.s2.c, 11, "t");
  heading(s, "Design equations [Calc]", 9.35, 1.15, 3.6, ST.s2.c, 15);
  text(s, bullets([
    "f_sw = 1.5/(R_SET·C_SET) = 100 kHz (99.4 kHz measured on the model)",
    "Current-loop stability: G_CA(f_sw) ≤ ramp slope / inductor down-slope = 8.2 → R_f 22 kΩ gives 7.3",
    "f_ci = V_o·R_s·G_CA/(V_ramp·2π·L) = 14.2 kHz",
    "PKlim: I_trip = V_REF·R_B/(R_A·R_s) = 6.49 A",
    "Voltage loop: zero 2.84 Hz, pole 28.4 Hz; f_c 4–10 Hz, PM 47–56° (line dependent)",
    "Multiplier limit: I_M(max)·R_MOUT/R_s = 7.4 A",
  ], 12.5), 9.35, 1.55, 3.55, 5.3);
}

{
  const s = newSlide("s2", "PFC sizing calculations", "Results/Tables/S2_design_calculations.md §1, §2, §5 (Simulation/Calculations/pfc_design.py)",
    "Show the inductor ripple formula and that the worst ripple is at v_in = V_o/2 = 200 V. The bulk capacitor ripple 11.1 Vpp is the 100 Hz component; the simulated raw p-p (19 V) also contains switching ripple and spikes.");
  table(s, ["Point", "P_in [W]", "I_in,rms [A]", "I_in,pk [A]", "D at peak", "I_L,pk [A]", "ΔI/I_pk"], [
    ["88 VAC / 90 % load", "233", "2.65", "3.75", "0.69", "4.36", "33 %"],
    ["115 VAC / 100 %", "259", "2.25", "3.19", "0.59", "3.88", "43 %"],
    ["230 VAC / 100 %", "259", "1.13", "1.59", "0.19", "2.03", "54 %"],
    ["264 VAC / 100 %", "259", "0.98", "1.39", "0.07", "1.57", "26 %"],
  ], 0.5, 1.2, 7.7, [2.1, 0.9, 1.05, 1.05, 0.95, 0.9, 0.75], { fontSize: 12, head: ST.s2.c });
  text(s, "All values [Calc] for V_o = 400 V, f_sw = 100 kHz, 250 W into the DC-DC stage (225 W at 88 VAC, input derating).", 0.5, 3.0, 7.7, 0.5, { fontSize: 12, color: MUTED });
  const eq = [
    ["Inductor ripple", "ΔI = v_in·(1 − v_in/V_o)/(L·f_sw); maximum at v_in = 200 V → 1.43 A p-p with L = 700 µH"],
    ["Current sense", "R_s = 0.1 Ω → 0.37 V at the 88 VAC peak, 0.70 W loss at 88 VAC"],
    ["Bulk ripple (2f)", "ΔV = 2·I_o/(2π·2f·C) = 11.1 V p-p at 50 Hz, 9.2 V p-p at 60 Hz"],
    ["Hold-up check", "V_end = √(V² − 2Pt/C) = 316 V after 20 ms from 395 V → LLC must regulate down to ≈ 300 V"],
    ["Voltage stress", "430 V OVP level + ringing → 600–650 V devices (66–72 % of rating)"],
  ];
  eq.forEach((e, i) => {
    const y = 3.55 + i * 0.66;
    s.addText(e[0], { x: 0.5, y, w: 1.9, h: 0.56, fontSize: 13, bold: true, color: WHITE, fill: { color: ST.s2.c }, align: "center", valign: "middle", margin: 0, isTextBox: true });
    text(s, e[1] + " [Calc]", 2.5, y, 5.7, 0.58, { fontSize: 12.5, valign: "middle" });
  });
  heading(s, "V_AOUT needed at full load (no feed-forward)", 8.5, 1.2, 4.4, ST.s2.c, 14);
  s.addChart(pres.charts.BAR, [{ name: "V_AOUT [V]", labels: ["88 VAC", "115 VAC", "230 VAC", "264 VAC"], values: [6.58, 5.58, 3.51, 3.24] }], {
    x: 8.5, y: 1.6, w: 4.4, h: 2.7, barDir: "col", chartColors: [ST.s2.c], showValue: true, dataLabelFormatCode: "0.00", dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: INK,
    catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10, valGridLine: { color: "E5E7EB", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false, valAxisMaxVal: 8, valAxisMinVal: 0,
    showTitle: false, catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri", dataLabelFontFace: "Calibri",
  });
  text(s, "The voltage-loop gain ∝ dP/dV_A, which is 3× lower at 88 V than at 264 V. That is why the low-line load-step recovery is slow (open item 2).", 8.5, 4.4, 4.4, 1.0, { fontSize: 12.5 });
  text(s, "[Calc] from the LT1248 model law I_M = I_AC·((V_A − 1.45)/25k)²/(200µ)²", 8.5, 5.45, 4.4, 0.6, { fontSize: 11, color: MUTED });
}

{
  const s = newSlide("s2", "S2 result: 230 VAC full-load steady state", "Results/Tables/S2_results.md (T01); log Results/Logs/S2_T01_Steady_c2_20261203-1031.log; raw Simulation/S2_PFC/S2_T01_Steady_c2.raw",
    "The line current follows the line voltage — that is the PFC working. Note the small flat spot near each zero crossing: the LT1248 IAC pin has a ~2 V offset, a dead zone near zero volts, which is part of the 5 % THD at 230 V.");
  const im = shot(s, "wf_s2_230v.png", 0.5, 1.15, 8.3);
  callout(s, "Bus avg **400.16 V**: 100 Hz ripple + 100 kHz switching ripple", 4.85, 1.32, 3.3, 0.55, im.P(870, 100), ST.s2.c, 11, "l");
  callout(s, "Line voltage 230 V rms (325 V pk)", 4.55, 2.65, 2.4, 0.42, im.P(1210, 310), "2457A6", 11, "l");
  callout(s, "Line current in phase: **PF 0.9932**", 2.05, 3.65, 2.4, 0.45, im.P(265, 585), "1E7B45", 11, "r");
  callout(s, "Small step at the zero crossing (IAC dead zone)", 5.0, 4.15, 2.5, 0.55, im.P(512, 700), "A86200", 11, "l");
  table(s, ["Quantity [Sim]", "115 V", "230 V", "88 V", "264 V"], [
    ["Power factor", "0.9993", "0.9932", "0.9995", "0.9902"],
    ["I_in,rms [A]", "2.325", "1.124", "2.843", "0.979"],
    ["THD of I_in", "2.88 %", "5.23 %", "3.00 %", "6.20 %"],
    ["V_bus avg [V]", "399.83", "400.16", "398.10", "400.14"],
    ["Front end + PFC η*", "94.39 %", "97.42 %", "92.17 %", "97.72 %"],
    ["P_load [W]", "250", "250", "225", "250"],
  ], 9.05, 1.15, 3.85, [1.45, 0.6, 0.6, 0.6, 0.6], { fontSize: 11, head: ST.s2.c });
  text(s, "*corrected for the bus stored-energy change dE/dt (bus not fully settled at low line).", 9.05, 3.65, 3.85, 0.6, { fontSize: 11, color: MUTED });
  box(s, 9.05, 4.3, 3.85, 2.55, TINT);
  text(s, [{ text: "Versus the datasheet [A]", options: { fontSize: 14, bold: true, breakLine: true } }, ...bullets([
    "PF typ. 0.94 / 0.99 at 230 / 115 V → model 0.993 / 0.999: same trend, higher values",
    "AC current typ. 1.3 / 2.6 A → model 1.12 / 2.33 A (lower, as the model is more efficient)",
    "Lower PF at high line: X-cap reactive current and relatively larger dead-zone distortion",
  ], 12)], 9.15, 4.37, 3.7, 2.45);
  text(s, "Stiff source 0.05 Ω + 20 µH; 250 W constant-power sink stands in for the LLC (later matched to the real LLC within 0.55 % in S4); measured over the last 4 line cycles. Traces: V(BUS)−V(PGND), V(l), I(Lsrc).", 0.5, 4.95, 8.3, 0.8, { fontSize: 12, color: MUTED });
  text(s, "Bus ripple: the line-frequency component is 11.5 V p-p; the raw 19 V p-p also contains switching ripple and single-sample edge spikes (bus_ripple_decomp.txt).", 0.5, 5.75, 8.3, 0.7, { fontSize: 12 });
}

{
  const s = newSlide("s2", "Where the losses go (S2 loss breakdown)", "Results/Tables/S2_results.md (T01 loss breakdown); each value = AVG(v·i) of the element",
    "At 115 V the bridge, MOSFET and NTC dominate because the current is twice as high. The closure row shows the element sum matches the energy balance within 0.07 W — so the loss accounting is trustworthy.");
  const labels = ["Bridge D1–D4", "Q1 + Dboost + Dbyp", "NTC", "CM choke", "Boost inductor", "Bulk ESR", "R_sense", "Bus divider", "X-cap R"];
  s.addChart(pres.charts.BAR, [
    { name: "115 VAC", labels, values: [3.879, 4.399, 2.118, 1.621, 1.011, 1.099, 0.555, 0.157, 0.013] },
    { name: "230 VAC", labels, values: [1.740, 2.091, 1.164, 0.377, 0.638, 0.221, 0.137, 0.157, 0.053] },
  ], {
    x: 0.5, y: 1.2, w: 7.8, h: 5.4, barDir: "bar", barGrouping: "clustered", chartColors: [ST.s2.c, "E8A87C"], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: INK, dataLabelFormatCode: "0.00",
    catAxisLabelColor: INK, valAxisLabelColor: MUTED, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10, valGridLine: { color: "E5E7EB", size: 0.5 }, catGridLine: { style: "none" }, showLegend: true, legendPos: "b", legendFontSize: 11,
    catAxisOrientation: "maxMin", valAxisTitle: "Loss [W] [Sim]", showValAxisTitle: true, valAxisTitleFontSize: 11, valAxisTitleColor: MUTED,
    catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri", dataLabelFontFace: "Calibri", legendFontFace: "Calibri",
  });
  table(s, ["Balance [Sim]", "115 V", "230 V"], [
    ["Sum of element losses", "16.912 W", "6.620 W"],
    ["P_in − P_load", "16.923 W", "6.669 W"],
    ["Closure error", "+0.011 W", "+0.049 W"],
    ["Stored-energy change (not loss)", "2.060 W", "0.041 W"],
    [{ t: "Real losses", b: true }, { t: "14.85 W", b: true }, { t: "6.58 W", b: true }],
  ], 8.6, 1.2, 4.3, [2.3, 1.0, 1.0], { fontSize: 12, head: ST.s2.c });
  text(s, bullets([
    "Q1, Dboost and Dbyp are shown together: individually their AVG(v·i) is a small difference of large ±recovery terms and is not reliable",
    "Models at 27 °C: no hot R_ds(on) → MOSFET loss is optimistic",
    "Inductor core loss is a fixed R_par estimate [C]",
  ], 12.5), 8.6, 3.55, 4.3, 3.3);
}

{
  const s = newSlide("s2", "Start-up: a failed test, its diagnosis and one design change", "Documentation/09_S2_PFC_Design_and_Results.md §6; logs S2_T02_Startup_c1_20261203-1320.log (after fix); raw Simulation/S2_PFC/S2_T02_Startup_c1.raw",
    "This is a good story for an interview: first run the bus went to 555 V. The OVP comparator worked, but the OVP pin didn't see the bus because the compensation network loaded the shared divider. A separate OVP divider fixed the overshoot (443 V). A second effect — voltage-loop wind-up caused by the model holding VSENSE at SS — remains an open, frozen item.");
  const im = shot(s, "wf_s2_startup.png", 0.5, 1.15, 8.3);
  callout(s, "AC on: bus pre-charged to 322 V via NTC + Dbyp", 0.62, 2.15, 2.35, 0.6, im.P(300, 140), ST.s1.c, 11, "r");
  callout(s, "PFC starts (V_CC on): bus peak **443 V**, then held by OVP", 3.05, 1.25, 2.45, 0.6, im.P(712, 55), ST.s2.c, 11, "r");
  callout(s, "250 W load applied: OVP-limited bursts at 390–440 V", 5.9, 1.95, 2.75, 0.6, im.P(1400, 70), "B42332", 11, "t");
  callout(s, "V_AOUT winds up to ≈ 10.4 V (needs ≈ 3.5 V)", 5.55, 3.5, 2.6, 0.55, im.P(960, 485), "B42332", 11, "l");
  table(s, ["Quantity [Sim] (230 V)", "Before fix", "After fix"], [
    ["Bus peak after V_CC on", { t: "555.0 V", v: "FAIL" }, "443.3 V"],
    ["Bus at end (250 W)", "432.3 V", "417.2 V"],
    ["Rise V_CC → 390 V", "20.7 ms", "20.7 ms"],
  ], 9.05, 1.15, 3.85, [1.85, 1.0, 1.0], { fontSize: 11.5, head: ST.s2.c });
  text(s, [{ text: "Diagnosis", options: { fontSize: 14, bold: true, breakLine: true } }, ...bullets([
    "OVP comparator itself worked (black-box characterisation, C4)",
    "OVP shared the loop divider; the compensation current pulled the tap ≈ 3 V low → no trip",
    "**Fix:** own OVP divider 1 MΩ / 19.1 kΩ (+0.16 W) → peak 443 V",
    "**Remaining:** the model holds V_SENSE at the soft-start voltage → voltage amplifier winds up; unwinding at ≈ 9 V/s takes ≈ 0.75 s [Sim-char]",
  ], 12)], 9.05, 2.5, 3.85, 4.4);
  text(s, "Bench: AC on at 90° (t ≈ 45 ms), PFC V_CC 50 ms later, 250 W load 150 ms after V_CC. Traces: V(BUS)−V(PGND), V(VAOUT)−V(PGND).", 0.5, 4.95, 8.3, 0.6, { fontSize: 12, color: MUTED });
  box(s, 0.5, 5.6, 8.3, 1.25, "FDECEC", "B42332");
  text(s, "**Open item 1 (S2 frozen):** start-up wind-up. Proposed but not applied: C_SS ≈ 10 nF or a V_AOUT anti-wind-up clamp at ≈ 7.5 V. Consequence: system-level start-up was not simulated; the 443 V peak is close to the 450 V capacitor rating (open item 3).", 0.62, 5.65, 8.1, 1.15, { fontSize: 12.5 });
}

{
  const s = newSlide("s2", "Load steps and the S2 open items", "Results/Tables/S2_results.md (T03); Documentation/09_S2_PFC_Design_and_Results.md §6.4, §9, §10; plot Results/Waveforms/S2_T03_load_steps.svg",
    "230 V steps recover in about 100–130 ms. At 115 V the voltage loop is slow (no feed-forward), so the bus has not recovered 8 cycles after the step. Steady-state exit criteria pass; transient criteria are carried as open items. S2 was frozen by decision to move forward.");
  table(s, ["Load step [Sim]", "Before", "Min after", "Max after", "End", "Settling ±2 %"], [
    ["230 V: 125 → 250 W", "399.5 V", "357.6 V", "406.6 V", "398.1 V", { t: "99 ms", v: "PASS" }],
    ["230 V: 250 → 125 W", "399.6 V", "393.7 V", "429.7 V", "405.3 V", { t: "130 ms", v: "PASS" }],
    ["115 V: 125 → 250 W", "396.5 V", "329.3 V", "398.4 V", "378.7 V", { t: "> 133 ms", v: "FAIL" }],
    ["115 V: 250 → 125 W", "394.7 V", "383.5 V", "433.1 V", "415.7 V", { t: "> 133 ms", v: "FAIL" }],
  ], 0.5, 1.2, 12.35, [2.85, 1.6, 1.6, 1.6, 1.6, 3.1], { fontSize: 12.5, head: ST.s2.c });
  heading(s, "S2 open items (frozen by decision, documented)", 0.5, 3.45, 12, "B42332", 15);
  const items = [
    ["1", "Start-up voltage-loop wind-up (model holds V_SENSE at SS). Bus OVP-limited ≈ 0.75 s."],
    ["2", "Slow 115 V load-step recovery: no line feed-forward → loop crossover ≈ 4 Hz at low line."],
    ["3", "OVP-limited peak 443 V on a 450 V capacitor: a 500 V part or a lower OVP ratio should be considered."],
    ["4", "T01/T00 were run before the OVP-divider change: their loss tables omit 0.16 W."],
    ["5", "Inrush in T02 (81.3 A) vs S1 (54.6 A) not investigated (limiter study on hold)."],
    ["6", "T01 at 115/88 V not fully settled: handled by the dE/dt correction, not re-run."],
  ];
  items.forEach((it, i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.5 + col * 6.25, y = 3.9 + row * 0.95;
    s.addShape(pres.shapes.OVAL, { x, y: y + 0.08, w: 0.42, h: 0.42, fill: { color: "B42332" }, line: { color: "B42332" } });
    s.addText(it[0], { x, y: y + 0.08, w: 0.42, h: 0.42, fontSize: 13, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
    text(s, it[1], x + 0.55, y, 5.55, 0.85, { fontSize: 13, valign: "middle" });
  });
}

// =====================================================================
// SECTION S3a
// =====================================================================
divider("S3a — LLC power stage", "Half-bridge LLC resonant converter: tank design by first-harmonic approximation, open-loop gain sweep, zero-voltage switching", "s3a", "Documentation/10_S3_LLC_Design.md §1–§6 · Results/Tables/S3_design_calculations.md · Results/Tables/S3a_results.md");

{
  const s = newSlide("s3a", "How the LLC converter regulates", "Documentation/10_S3_LLC_Design.md §2–§3; Results/Tables/S3_design_calculations.md §1–§3",
    "Explain gain vs frequency: at resonance (100 kHz) the series tank Lr-Cr has zero impedance and gain is 1 (with n chosen for that). Below resonance, Lm joins the resonance and the gain rises: that is how the LLC holds 24 V when the bus falls to 300 V during hold-up. The controller just moves frequency.");
  // half-bridge diagram (simple)
  const c = ST.s3a.c;
  box(s, 0.5, 1.3, 1.25, 0.6, WHITE, c); text(s, "**QH**", 0.5, 1.3, 1.25, 0.6, { fontSize: 13, align: "center", valign: "middle" });
  box(s, 0.5, 2.6, 1.25, 0.6, WHITE, c); text(s, "**Q2**", 0.5, 2.6, 1.25, 0.6, { fontSize: 13, align: "center", valign: "middle" });
  text(s, "400 V bus", 0.5, 0.95, 1.5, 0.32, { fontSize: 12, color: MUTED });
  arrow(s, 1.75, 2.25, 2.3, 2.25, c);
  text(s, "SW: square wave 0 ↔ 400 V, 50 % duty", 0.45, 3.3, 2.2, 0.55, { fontSize: 11, color: MUTED });
  box(s, 2.3, 1.95, 1.0, 0.6, c); text(s, "Cr 39 nF", 2.3, 1.95, 1.0, 0.6, { fontSize: 12, color: WHITE, bold: true, align: "center", valign: "middle" });
  arrow(s, 3.3, 2.25, 3.55, 2.25, c);
  box(s, 3.55, 1.95, 1.0, 0.6, c); text(s, "Lr 65 µH", 3.55, 1.95, 1.0, 0.6, { fontSize: 12, color: WHITE, bold: true, align: "center", valign: "middle" });
  arrow(s, 4.55, 2.25, 4.8, 2.25, c);
  box(s, 4.8, 1.55, 1.15, 1.4, c); text(s, "Lm 320 µH (= transformer primary)", 4.83, 1.55, 1.1, 1.4, { fontSize: 11, color: WHITE, bold: true, align: "center", valign: "middle" });
  arrow(s, 5.95, 2.25, 6.3, 2.25, c);
  box(s, 6.3, 1.55, 1.3, 1.4, WHITE, c); text(s, "n = 8 centre-tap + 2 Schottky → 24 V", 6.33, 1.55, 1.25, 1.4, { fontSize: 11, align: "center", valign: "middle" });
  // gain chart from measured c1 & c4
  const f = ["60", "65", "70", "75", "80", "85", "90", "95", "100", "105", "110", "120", "135", "150"];
  s.addChart(pres.charts.LINE, [
    { name: "Measured M, 400 V, 10 A [Sim]", labels: f, values: [1.511, 1.372, 1.270, 1.194, 1.135, 1.090, 1.051, 1.021, 0.995, 0.973, 0.953, 0.915, 0.868, 0.831] },
    { name: "FHA prediction [Calc]", labels: f, values: [1.380, 1.288, 1.216, 1.159, 1.114, 1.078, 1.047, 1.022, 1.000, 0.981, 0.964, 0.936, 0.902, 0.874] },
    { name: "Required at 300 V hold-up end", labels: f, values: f.map(() => 1.321) },
  ], {
    x: 0.4, y: 4.0, w: 7.3, h: 2.95, chartColors: [c, "9AA6B5", "B42332"], lineSize: 2, lineDataSymbolSize: 5,
    catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 10, valAxisLabelFontSize: 10, valGridLine: { color: "E5E7EB", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "r", legendFontSize: 10, valAxisMinVal: 0.8, valAxisMaxVal: 1.6, valAxisLabelFormatCode: "0.0",
    showCatAxisTitle: true, catAxisTitle: "Switching frequency [kHz]", catAxisTitleFontSize: 10, catAxisTitleColor: MUTED, showValAxisTitle: true, valAxisTitle: "Gain M", valAxisTitleFontSize: 10, valAxisTitleColor: MUTED,
    catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri", legendFontFace: "Calibri",
  });
  text(s, [{ text: "Operating principle", options: { fontSize: 15, bold: true, breakLine: true } }, ...bullets([
    "The half-bridge drives the tank with a square wave; the tank passes mainly the fundamental (FHA)",
    "**At f_r = 1/(2π√(Lr·Cr)) = 100 kHz** the gain is 1: V_o' = (V_bus/2)/n",
    "**Below f_r**, Lm takes part in the resonance → gain > 1 (boost) → regulation down to a 300 V bus",
    "**Above f_r** gain < 1 → light load, high bus",
    "Inductive region (right of the gain peak) → tank current lags → **ZVS** of both MOSFETs",
    "Gain M = n·V_o'/(V_bus/2), with V_o' = V_o + diode drop",
  ], 12.5)], 7.95, 1.2, 4.95, 4.2);
  box(s, 7.95, 5.5, 4.95, 1.4, TINT);
  text(s, "Measured gain at 400 V, full load is within **±1.2 % of FHA near resonance** (90–110 kHz) and higher than FHA below resonance (+9.5 % at 60 kHz) — so the boost margin is better than predicted [Sim].", 8.05, 5.55, 4.75, 1.3, { fontSize: 12.5 });
}

{
  const s = newSlide("s3a", "Designing the resonant tank", "Results/Tables/S3_design_calculations.md §1–§5, §10 (Simulation/Calculations/llc_design.py)",
    "n: 200 V / 24.76 V = 8.08, rounded down to 8 so nominal is just above resonance. The binding operating point is not hold-up but the 16 A current limit at 380 V (P5). Lm ends up 270–370 µH for any Ln: gain at P2 and P5 fixes it. Ln = 5 was the compromise.");
  table(s, ["Point", "V_bus", "I_o", "M_req", "f_sw (FHA)", "Why it matters"], [
    ["P1 Nominal", "400 V", "10 A", "0.990", "102.4 kHz", "Efficiency point; sets n"],
    ["P2 Hold-up end", "300 V", "10 A", "1.321", "63.2 kHz", "Highest gain at rated load"],
    ["P3 28 V adjust", "380 V", "8.57 A", "1.210", "72.0 kHz", "Highest output voltage"],
    ["P4 Peak 15 A", "380 V", "15 A", "1.047", "89.4 kHz", "Peak load, no shutdown"],
    [{ t: "P5 CC limit 16 A", b: true }, "380 V", "16 A", "1.048", "89.0 kHz", { t: "**Binding point for L_n, Q**" }],
    ["P6 No load", "412 V", "0 A", "0.947", "117.5 kHz", "Lowest gain: must regulate"],
    ["P7 No load, start-up peak", "443 V", "0 A", "0.881", "173.2 kHz", "Least reliable FHA prediction"],
  ], 0.5, 1.2, 7.6, [2.0, 0.8, 0.8, 0.8, 1.2, 2.0], { fontSize: 11.5, head: ST.s3a.c });
  const steps = [
    ["1 · Turns ratio", "n = (V_bus/2)/V_o' = 200/24.76 = 8.08 → **n = 8** (32 : 4 + 4). Nominal just above resonance (M = 0.990)"],
    ["2 · L_n and Q", "Largest Q with FHA peak gain ≥ 1.1·M_req at all loaded points → **L_n = 5, Q = 0.306** (90 % of limit)"],
    ["3 · Tank", "R_ac = 8n²R/π² = 128.4 Ω; Z₀ = Q·R_ac → **Cr 39 nF**, **Lr 65 µH** (f_r 100.0 kHz), **Lm 320 µH**"],
    ["4 · Switch", "IPB65R420CFD: lowest Q_oss (25.9 nC @ 400 V) [Sim-char] → ZVS needs only 0.24 A"],
  ];
  steps.forEach((st, i) => {
    const y = 1.2 + i * 1.32;
    box(s, 8.4, y, 4.5, 1.2, TINT);
    text(s, [{ text: st[0], options: { fontSize: 13, bold: true, color: ST.s3a.c, breakLine: true } }, ...rich(st[1] + " [Calc]", { fontSize: 12.5, color: INK })], 8.5, y + 0.04, 4.3, 1.12);
  });
  box(s, 0.5, 4.55, 7.6, 2.3, "FFF6E5", "E3B341");
  text(s, [{ text: "The trade-off an engineer will ask about", options: { fontSize: 14, bold: true, breakLine: true } }, ...rich("Every L_n gives L_m ≈ 270–370 µH, because the gain needed at P2 (300 V) and P5 (16 A) fixes it. So the magnetising current at nominal is ≈ 1.5 A peak — about **6× what ZVS needs**. That circulating current is the price of the 20 ms hold-up gain and the 16 A current limit; it costs ≈ 1.0 W of primary conduction loss (vs 0.8 W budgeted with L_m 600 µH) [Calc]. L_n = 5 balances magnetising current (low L_n) against frequency range and no-load gain margin (high L_n).", { fontSize: 12.5, color: INK })], 0.62, 4.62, 7.35, 2.2);
}

{
  const s = newSlide("s3a", "LLC half-bridge and resonant tank (LTspice)", "Simulation/Schematics/SDR240_full_system.asc (stage 3–5 boxes); Results/Tables/S3_design_calculations.md §7, §8",
    "The gate drivers are ideal behavioural sources reading the oscillator phase — no controller IC model exists for an LLC in LTspice. Dead time 250 ns is fixed. Lr and Lm are separate elements here; in hardware Lr could be the transformer leakage.");
  const im = shot(s, "fs_llc_tank.png", 0.5, 1.15, 9.0);
  callout(s, "QH / Q2: IPB65R420CFD 650 V", 4.55, 0.95, 2.2, 0.45, im.P(940, 380), ST.s3a.c, 11, "b");
  callout(s, "Cr 39 nF", 4.05, 4.95, 1.2, 0.4, im.P(1035, 490), ST.s3a.c, 11, "t");
  callout(s, "Lr 65 µH", 5.4, 4.95, 1.2, 0.4, im.P(1205, 472), ST.s3a.c, 11, "t");
  callout(s, "Lm = Lp 320 µH", 6.75, 4.95, 1.5, 0.4, im.P(1322, 545), ST.s3a.c, 11, "t");
  callout(s, "Ideal gate drivers, 250 ns dead time [B]", 0.55, 4.95, 3.3, 0.4, im.P(755, 478), ST.s3b.c, 11, "t");
  callout(s, "Centre-tapped secondary: DR1/DR2 RB238NS100 (100 V Schottky)", 7.0, 0.85, 2.45, 0.6, im.P(1570, 395), ST.s3a.c, 11, "b");
  heading(s, "Stresses at the nominal point [Calc]", 9.75, 1.15, 3.2, ST.s3a.c, 14);
  text(s, bullets([
    "I_pri,rms 1.64 A; I_Q,rms 1.16 A per switch",
    "V_Cr,pk 292 V (339 V at 15 A)",
    "Diode avg/peak 5.0 / 15.7 A; 8 / 25 A at 16 A",
    "Diode V_R 49 V at 24 V, 67 V at 33 V OVP → 100 V part",
    "V_DS 443 V start-up peak on 650 V = 68 %",
    "Body-diode recovery not modelled (no TT in the VDMOS model)",
  ], 12), 9.75, 1.55, 3.15, 4.0);
  text(s, "Transformer: coupled inductors Lp 320 µH, Ls1 = Ls2 = 5 µH, k = 0.999 (n = √(320/5) = 8). Riso 10 MΩ ties SGND to the primary reference for the solver.", 0.5, 5.55, 9.0, 0.7, { fontSize: 12, color: MUTED });
  text(s, "Measured at 400 V, 100 kHz, 2.4 Ω [Sim]: I_Lr,rms 1.72 A, V_Cr,pk 300 V, η 96.3 % (excludes core loss ≈ 1.3 W [C]).", 0.5, 6.25, 9.0, 0.6, { fontSize: 12.5 });
}

{
  const s = newSlide("s3a", "Transformer, rectifier and output filter (LTspice)", "Simulation/Schematics/SDR240_full_system.asc (stage 5–6 boxes); Results/Tables/S3_design_calculations.md §8",
    "Two-stage output filter. The 3 mF bank alone would give about 110 mVpp ESR ripple at 2·fsw, so a 1 µH + 470 µF post filter is added. Cm1/Cm2 = 47 µF // 0.1 µF is the datasheet's ripple measurement termination. Rsh 3 mΩ is the current shunt for the CC loop.");
  const im = shot(s, "fs_tx_output.png", 0.5, 1.15, 9.0);
  callout(s, "Co1 3 × 1000 µF, ESR 7 mΩ (bank)", 0.6, 5.0, 2.2, 0.55, im.P(595, 495), ST.s3a.c, 11, "t");
  callout(s, "Lf 1 µH + Cfo 470 µF post filter", 3.0, 0.92, 2.5, 0.45, im.P(735, 410), ST.s3a.c, 11, "b");
  callout(s, "47 µF ∥ 0.1 µF: datasheet ripple termination", 3.0, 5.0, 2.75, 0.55, im.P(1030, 495), ST.s3a.c, 11, "t");
  callout(s, "RL 2.4 Ω = 10 A; Rsh 3 mΩ current shunt", 5.95, 5.0, 2.0, 0.55, im.P(1235, 600), ST.s3c.c, 11, "t");
  callout(s, "Short-circuit injection switch (idle)", 6.7, 0.92, 2.3, 0.45, im.P(1385, 495), ST.s3c.c, 11, "b");
  callout(s, "OUT1: feedback sense point", 1.2, 0.92, 1.7, 0.45, im.P(540, 405), ST.s3b.c, 11, "b");
  heading(s, "Filter sizing [Calc]", 9.75, 1.15, 3.2, ST.s3a.c, 14);
  text(s, bullets([
    "Cap ripple current at 10 A: I_o·√(π²/8 − 1) = 4.83 A rms → 3 parts (≈ 1.6 A each)",
    "Ripple on Co1: (π/2)·I_o·ESR ≈ 110 mV p-p at 2·f_sw → too high alone",
    "Post filter attenuation ≈ ESR/(ωL_f) = 0.024 → ≈ 2.6 mV p-p switching ripple",
    "Post-filter resonance 7.3 kHz: kept outside the loop by sensing at OUT1",
    "100 Hz ripple is a loop task (S3b)",
  ], 12), 9.75, 1.55, 3.15, 5.3);
  text(s, "Sensing at OUT1 (before Lf) costs a 20 mV drop at 10 A (0.08 %), well inside the ±1 % load-regulation limit.", 0.5, 5.75, 9.0, 0.6, { fontSize: 12.5 });
}

{
  const s = newSlide("s3a", "S3a result: zero-voltage switching at the nominal point", "Results/Tables/S3a_results.md (c1); log Results/Logs/S3_T04_GainSweep_c1_20261203-1626.log; raw Simulation/S3_LLC/S3_T04_c1.raw",
    "Left: three periods at 100 kHz. Right: zoom on one transition. QH's gate falls; the tank current (still about 1.5 A) swings the switch node from 400 V to 0 in ~60 ns, then the body diode conducts; Q2's gate rises 250 ns after QH turned off, when V_DS is already ~0. That is ZVS. Observed at all 51 sweep points.");
  const im = shot(s, "wf_s3a_zvs.png", 0.5, 1.15, 6.15);
  const im2 = shot(s, "wf_s3a_deadtime.png", 6.75, 1.15, 6.15);
  callout(s, "SW node 0 ↔ 400 V, 100 kHz", 1.6, 3.95, 2.0, 0.42, im.P(540, 150), ST.s3a.c, 11, "t");
  callout(s, "Tank current I(Lr), 2.4 A peak", 3.75, 3.95, 2.1, 0.42, im.P(1300, 600), ST.s3a.c, 11, "t");
  callout(s, "QH gate off", 7.25, 3.95, 1.2, 0.42, im2.P(745, 330), "B42332", 11, "t");
  callout(s, "Node swings 400 → 0 V in ≈ 60 ns", 8.6, 3.95, 2.1, 0.42, im2.P(860, 140), ST.s3a.c, 11, "t");
  callout(s, "Q2 gate on at V_DS ≈ 0 → ZVS", 10.85, 3.95, 2.0, 0.42, im2.P(1340, 470), "1E7B45", 11, "t");
  text(s, "Left: three switching periods. Right: one transition (0.77 µs window). Traces: V(sw), V(gh)−V(sw), V(gl), I(Lr), I(Lp). 400 V, 100 kHz, 2.4 Ω, open loop.", 0.5, 4.55, 12.4, 0.4, { fontSize: 11.5, color: MUTED });
  table(s, ["ZVS check [Sim]", "Result"], [
    ["V_DS of incoming switch when its gate reaches 5 V", "−0.7 … −0.5 V (body diode conducting) at **all 51 points** of 4 sweeps"],
    ["Charge to move: 2·Q_oss + C_tx·V_bus", "60 nC → 0.24 A needed for a 250 ns dead time [Calc]"],
    ["Tank current at Q1 turn-off (nominal)", "+1.54 A [Sim]: ≈ 6× the requirement; node swings in ≈ 40 ns [Calc]"],
  ], 0.5, 5.0, 12.35, [4.6, 7.75], { fontSize: 12, head: ST.s3a.c });
}

{
  const s = newSlide("s3a", "S3a result: open-loop gain sweep (51 operating points)", "Results/Tables/S3a_results.md (c1–c4); logs S3_T04_GainSweep_c1..c4_*.log",
    "At the hold-up end (300 V) the converter still gives 27.6 V at 60 kHz, at least 15 % margin. Efficiency is flat near 96 %. No-load is the weak point: at 400 V it regulates near 110–120 kHz, but at the 443 V start-up peak it cannot reach 24 V within 200 kHz — solved by burst mode in S3b.");
  const f = ["60", "65", "70", "75", "80", "85", "90", "95", "100", "105", "110", "120", "135", "150"];
  s.addChart(pres.charts.LINE, [
    { name: "400 V, 10 A", labels: f, values: [36.904, 33.449, 30.925, 29.048, 27.583, 26.455, 25.513, 24.746, 24.104, 23.581, 23.073, 22.142, 20.978, 20.062] },
    { name: "400 V, 5 A", labels: f, values: [39.119, 34.920, 31.822, 29.607, 27.994, 26.729, 25.717, 24.933, 24.297, 23.769, 23.335, 22.599, 21.757, 21.130] },
    { name: "300 V, 10 A load (hold-up end)", labels: f, values: [27.626, 24.990, 23.028, 21.655, 20.571, 19.690, 18.997, 18.429, 17.947, 17.561, 17.184, 16.494, 15.632, 14.952] },
  ], {
    x: 0.5, y: 1.2, w: 7.4, h: 4.3, chartColors: [ST.s3a.c, "8FA3D6", "B42332"], lineSize: 2, lineDataSymbolSize: 5,
    catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 10, valAxisLabelFontSize: 10, valGridLine: { color: "E5E7EB", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 11, valAxisMinVal: 14, valAxisMaxVal: 40,
    showCatAxisTitle: true, catAxisTitle: "Switching frequency [kHz] (fixed, open loop)", catAxisTitleFontSize: 10, catAxisTitleColor: MUTED, showValAxisTitle: true, valAxisTitle: "V_out [V] [Sim]", valAxisTitleFontSize: 10, valAxisTitleColor: MUTED,
    catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri", legendFontFace: "Calibri",
  });
  text(s, "24 V is reached at ≈ 100 kHz (400 V, full load) and at ≈ 65 kHz on a 300 V bus. 60 and 150 kHz points at full load drift slightly (marked † in the source table).", 0.5, 5.55, 7.4, 0.7, { fontSize: 12, color: MUTED });
  table(s, ["Sweep [Sim]", "Range", "Key finding"], [
    ["c1 400 V, 10 A", "60–150 kHz", "Gain ±1.2 % of FHA near f_r; η 96.1–96.3 %"],
    ["c2 400 V, 5 A", "60–150 kHz", "η ≈ 96.7–96.8 %"],
    ["c3 400 V, no load", "80–200 kHz", "24 V near 110 kHz; slow settling (> 15 ms)"],
    ["c4 300 V, 10 A load", "60–150 kHz", "27.6 V at 60 kHz: ≥ 15 % margin at hold-up end"],
  ], 8.15, 1.2, 4.75, [1.5, 1.05, 2.2], { fontSize: 11.5, head: ST.s3a.c });
  box(s, 8.15, 4.0, 4.75, 2.85, TINT);
  text(s, [{ text: "S3a exit criteria", options: { fontSize: 14, bold: true, breakLine: true } }, ...bullets([
    "Gain vs FHA near resonance: ±1.2 % → PASS",
    "ZVS at all 51 points → PASS",
    "η ≥ 95 % at nominal: 96.3 % (excl. core loss) → PASS",
    "**Open → S3b:** no-load regulation at the 443 V start-up bus peak needs burst mode or a higher f_max",
  ], 12.5)], 8.25, 4.07, 4.6, 2.75);
}

// =====================================================================
// SECTION S3b
// =====================================================================
divider("S3b — Feedback and regulation", "Secondary-side LT1431 type III compensator, PC817 opto, behavioural VCO; loop designed for 100 Hz ripple rejection", "s3b", "Documentation/10_S3_LLC_Design.md §7–§8 · Results/Tables/S3b_loop_design.md · Results/Tables/S3b_results.md");

{
  const s = newSlide("s3b", "Feedback path from the 24 V output to the switching frequency", "Simulation/Schematics/SDR240_full_system.asc (stage 7 feedback box); Documentation/10 §7.1, §7.4",
    "Trace the signal: output divider → LT1431 reference input (2.5 V) → LT1431 sinks more current when Vout is high → more LED current in the PC817 → more transistor current pulled out of the RT pin → higher frequency → lower gain → Vout falls. The LED is powered from a separate 12 V bias so the compensator alone shapes the loop.");
  const im = shot(s, "fs_feedback.png", 0.5, 1.15, 8.9);
  callout(s, "PC817 opto crosses the isolation barrier", 0.55, 4.95, 2.3, 0.55, im.P(420, 345), ST.s3b.c, 11, "t");
  callout(s, "LT1431 shunt regulator, 2.5 V ref (TL431 mode)", 2.05, 0.9, 2.5, 0.55, im.P(918, 320), ST.s3b.c, 11, "b");
  callout(s, "Divider Rup 84.5 k + VR / Rlow 10 k → 24–28 V", 4.85, 0.9, 2.5, 0.55, im.P(1248, 225), ST.s3b.c, 11, "b");
  callout(s, "Soft start Css 0.33 µF + Dss", 6.6, 4.95, 2.1, 0.55, im.P(1400, 260), ST.s3b.c, 11, "t");
  callout(s, "LED bias 12 V via Rled 2.7 kΩ", 3.0, 4.95, 2.1, 0.55, im.P(722, 495), ST.s3b.c, 11, "t");
  callout(s, "Integrator Rz 120 k + Cz 3.3 nF", 5.2, 4.95, 1.3, 0.55, im.P(1130, 200), ST.s3b.c, 10.5, "t");
  heading(s, "Signal chain", 9.65, 1.15, 3.3, ST.s3b.c, 14);
  const chain = ["V_out rises", "REF > 2.5 V → LT1431 sinks more", "More PC817 LED current", "More current pulled from RT pin", "f_sw = 1e8 Hz/A · I_RT rises", "LLC gain falls → V_out back to 24 V"];
  chain.forEach((c, i) => {
    const y = 1.55 + i * 0.72;
    box(s, 9.65, y, 3.25, 0.56, i === 0 || i === 5 ? ST.s3b.c : TINT, ST.s3b.c);
    text(s, c, 9.7, y, 3.15, 0.56, { fontSize: 12, align: "center", valign: "middle", color: i === 0 || i === 5 ? WHITE : INK, bold: i === 0 || i === 5 });
    if (i < chain.length - 1) arrow(s, 11.27, y + 0.56, 11.27, y + 0.72, ST.s3b.c, 1.25);
  });
  text(s, "The loop senses OUT1 (before the 1 µH / 470 µF post filter), keeping the 7.3 kHz filter resonance out of the loop.", 0.5, 5.6, 8.9, 0.6, { fontSize: 12.5 });
}

{
  const s = newSlide("s3b", "Why a type III compensator: the 100 Hz ripple requirement", "Documentation/10_S3_LLC_Design.md §7.2–§7.4; Results/Tables/S3b_loop_design.md, S3b_loop_options.md",
    "The key insight: at fixed frequency the bus ripple passes to the output scaled by 24.76/400. 19.1 Vpp bus ripple gives 1.18 V at the output open loop. To get under 50 mV I need |1+T| ≥ 25 (28 dB) at 100 Hz. Type II could only reach 11.8 dB with 45° margin at all points; type III reaches 28.8 dB.");
  const im = shot(s, "fs_comp_zoom.png", 0.5, 1.15, 6.6);
  callout(s, "Cp 22 pF: HF pole 60 kHz", 0.6, 3.35, 1.9, 0.42, im.P(772, 180), ST.s3b.c, 11, "r");
  callout(s, "Rz 120 kΩ + Cz 3.3 nF: integrator + zero 402 Hz", 3.05, 3.35, 2.15, 0.6, im.P(1006, 300), ST.s3b.c, 11, "t");
  callout(s, "Rlead 10 k + Clead 220 pF: 2nd zero 7.5 kHz (type III)", 5.0, 0.82, 2.1, 0.62, im.P(1490, 430), ST.s3b.c, 11, "b");
  heading(s, "The requirement [Calc]", 7.4, 1.15, 5.5, ST.s3b.c, 14);
  text(s, bullets([
    "At fixed f_sw, V_o' ∝ V_bus → bus ripple reaches the output × 24.76/400 = 0.062",
    "S2 bus ripple at 230 VAC 19.1 V p-p → **1.18 V p-p** open loop",
    "≤ 50 mV p-p needs |1 + T(100 Hz)| ≥ 25 → **28 dB**",
  ], 12.5), 7.4, 1.5, 5.5, 1.75);
  heading(s, "Measured plant moves a lot [Sim-char]", 7.4, 3.3, 5.5, ST.s3b.c, 14);
  table(s, ["Point", "G at 100 Hz", "Dominant pole"], [
    ["400 V, 10 A", "0.106 V/kHz", "1.8 kHz (+2.2 kHz)"],
    ["400 V, 1 A", "0.081 V/kHz", "153 Hz"],
    ["300 V, 10 A", "0.384 V/kHz", "401 Hz"],
    ["400 V, 0.1 A", "0.018 V/kHz", "22 Hz"],
  ], 7.4, 3.68, 5.5, [1.6, 1.8, 2.1], { fontSize: 11.5, head: ST.s3b.c });
  table(s, ["Structure [Calc]", "Best |1+T(100 Hz)| with PM ≥ 45° everywhere", "230 V ripple"], [
    ["Type II", "11.8 dB", { t: "303 mV ✗", v: "FAIL" }],
    [{ t: "Type III (chosen)", b: true }, "28.8 dB", { t: "43 mV ✓", v: "PASS" }],
  ], 0.5, 4.25, 6.6, [1.7, 3.4, 1.5], { fontSize: 12, head: ST.s3b.c });
  text(s, "Dominant pole moves almost two decades with load, DC gain ×3.6 with bus voltage: the compensator has to be stable over this whole range. Type II's single zero cannot cover both the 1.8 kHz double pole and the 22–153 Hz light-load poles.", 0.5, 5.25, 6.6, 1.0, { fontSize: 12.5 });
  text(s, "C_z was changed 4.7 → 3.3 nF (user decision) for more ripple margin: ripple 53.0 → 39.3 mV p-p at 10 A [Sim].", 7.4, 5.85, 5.5, 0.8, { fontSize: 12.5 });
}

{
  const s = newSlide("s3b", "Primary-side LLC control and primary protection (behavioural)", "Simulation/Schematics/SDR240_full_system.asc (stage 7 primary and stage 8 primary boxes); Documentation/10 §7.1, §7.5, §9.3",
    "No LLC controller model exists among ADI LTspice parts, so the oscillator is behavioural, as common LLC controllers work: frequency proportional to RT-pin current. f_min 55 kHz set by Rfmin. Burst mode stops switching when demand exceeds f_max. Fast OCP boosts the frequency if tank current exceeds 5.5 A.");
  const im = shot(s, "fs_llc_ctrl.png", 0.5, 1.15, 8.9);
  callout(s, "VCO: f = 1e5·I(VRT) kHz, clamped 55–200 kHz [B]", 3.05, 4.95, 2.85, 0.55, im.P(823, 165), ST.s3b.c, 11, "t");
  callout(s, "RT pin held at 2.0 V; Rfmin 3.64 kΩ → f_min 55 kHz", 6.0, 4.95, 2.75, 0.55, im.P(1168, 575), ST.s3b.c, 11, "t");
  callout(s, "Fast OCP: |I_Lr| > 5.5 A raises f (τ 0.5 ms)", 0.55, 4.95, 2.4, 0.55, im.P(456, 205), ST.s3c.c, 11, "t");
  callout(s, "Burst: stop above f_max +5 %, restart −5 %", 4.45, 0.88, 2.95, 0.5, im.P(823, 335), ST.s3b.c, 11, "b");
  heading(s, "Behavioural blocks [B] and why", 9.65, 1.15, 3.3, ST.s3b.c, 14);
  text(s, bullets([
    "**VCO** (BF): frequency from the opto current, plus soft-start floor 200 kHz decaying with τ ≈ 5 ms",
    "**Phase integrator** (Bphi/Cphi): ramps 1 per period, gates read its fraction → 50 % duty, 250 ns dead time",
    "**Burst** (BBN): hysteresis ±5 % of the f_max current",
    "**Fast OCP** (Boch): frequency floor raised when tank current exceeds 5.5 A",
    "**Restart soft start** (Bpss) after a protection shutdown",
  ], 12), 9.65, 1.55, 3.25, 5.3);
  text(s, "Limitation: the burst model is a simplification with no burst-frequency control; it causes the no-load ripple issue O-S3b-1.", 0.5, 5.65, 8.9, 0.6, { fontSize: 12.5, color: "B42332" });
}

{
  const s = newSlide("s3b", "S3b result: measured loop gain (series injection at OUT1)", "Results/Tables/S3b_results.md (T11 and C_z 3.3 nF re-check); logs S3_T11_fra_*_cz33_*.log; plot Results/Waveforms/S3b_T11_loop_gain.svg",
    "Loop gain measured in the time domain by injecting 20 mV at each frequency (FRA). The model's PC817 has no pole below 100 kHz, so I also quote PM with an assumed 10 kHz opto pole — that is the conservative number. The 0.1 A point has only 39° (deviation D-S3b-1, accepted).");
  const fq = ["100", "500", "1000", "2000", "4000", "7000", "10000"];
  s.addChart(pres.charts.LINE, [
    { name: "400 V, 10 A (C_z 3.3 nF)", labels: fq, values: [29.8, 19.6, 17.8, 13.6, 4.1, -2.6, -3.3] },
    { name: "400 V, 10 A (C_z 4.7 nF, earlier)", labels: fq, values: [27.0, 18.7, 17.5, 13.5, 4.1, -2.6, -3.3] },
  ], {
    x: 0.5, y: 1.2, w: 6.4, h: 3.9, chartColors: [ST.s3b.c, "B79BD3"], lineSize: 2, lineDataSymbolSize: 6,
    catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 10, valAxisLabelFontSize: 10, valGridLine: { color: "E5E7EB", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 11, valAxisMinVal: -15, valAxisMaxVal: 35,
    showCatAxisTitle: true, catAxisTitle: "Frequency [Hz] (measured points)", catAxisTitleFontSize: 10, catAxisTitleColor: MUTED, showValAxisTitle: true, valAxisTitle: "|T| [dB] [Sim]", valAxisTitleFontSize: 10, valAxisTitleColor: MUTED,
    catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri", legendFontFace: "Calibri",
  });
  table(s, ["Point [Sim]", "Crossover", "PM model", "PM with 10 kHz opto pole", "|1+T| @ 100 Hz"], [
    ["400 V, 10 A (3.3 nF)", "5.62 kHz", "84°", "55°", "29.8 dB"],
    ["400 V, 1 A (3.3 nF)", "1.13 kHz", "89°", "83°", "27.9 dB"],
    [{ t: "400 V, 0.1 A (3.3 nF)", b: true }, "183 Hz", { t: "39°", v: "PARTIAL" }, "38°", "10.8 dB"],
    ["400 V, 5 A (4.7 nF)", "5.43 kHz", "92°", "64°", "27.1 dB"],
    ["300 V, 10 A (4.7 nF)", "3.09 kHz", "80°", "62°", "36.1 dB"],
  ], 7.15, 1.2, 5.75, [1.75, 0.95, 0.85, 1.25, 0.95], { fontSize: 11, head: ST.s3b.c });
  text(s, "Gain margin: phase stays above −180° up to 20 kHz at every point (not reached); GM above 20 kHz not measured.", 7.15, 3.85, 5.75, 0.6, { fontSize: 12 });
  box(s, 7.15, 4.55, 5.75, 2.3, "FFF6E5", "E3B341");
  text(s, "**Deviation D-S3b-1 (accepted):** at 0.1 A the plant pole is at 22 Hz; with the integrator the phase is ≈ −150° near crossover, so PM = 39° (criterion 45°). Stable, but a light-load transient would ring at ≈ 180 Hz with ≈ +3.5 dB peaking [Calc]. Light-load step not simulated. In hardware: load-dependent compensation or a burst threshold above 0.1 A.", 7.27, 4.62, 5.5, 2.2, { fontSize: 12 });
  text(s, "Crossover 5.6 kHz at full load is far below f_sw (100 kHz) and the 7.3 kHz filter resonance is excluded by the OUT1 sense point.", 0.5, 5.25, 6.4, 0.8, { fontSize: 12.5 });
}

{
  const s = newSlide("s3b", "S3b results: regulation, ripple and load step", "Results/Tables/S3b_results.md (T08–T10); log Results/Logs/S3_T10_t10_step_20261203-1901.log; raw Simulation/S3_LLC/S3b/t10_step.raw",
    "Load regulation ±0.05 %. Ripple 39–44 mV with a conservative modelled bus ripple. The load step plot is from the 4.7 nF compensator (the final 3.3 nF was not re-run for the step; crossover is unchanged, so the response is expected to be the same — that is an inference, labelled as such).");
  const im = shot(s, "wf_s3b_loadstep.png", 0.5, 1.15, 7.7);
  callout(s, "Step 5 → 10 A at 20 ms: dip to **23.842 V (−0.69 %)**", 0.6, 2.55, 2.45, 0.6, im.P(797, 335), ST.s3b.c, 11, "r");
  callout(s, "Step 10 → 5 A at 35 ms: peak **24.164 V (+0.67 %)**", 4.05, 1.25, 2.6, 0.6, im.P(1345, 55), ST.s3b.c, 11, "l");
  callout(s, "f_sw [kHz] follows the 100 Hz bus ripple (V(fsw) in V = kHz)", 4.3, 3.75, 3.5, 0.45, im.P(1250, 620), MUTED, 11, "t");
  text(s, "C_z 4.7 nF (pre-final compensator), 400 V bus + 19.1 V p-p 100 Hz ripple, 10 µs load edges. First ms = start from .ic. Traces: V(OUT)−V(SGND), V(fsw).", 0.5, 4.65, 7.7, 0.6, { fontSize: 11.5, color: MUTED });
  table(s, ["Load (C_z 3.3 nF) [Sim]", "V_OUT", "Ripple", "f_sw avg"], [
    ["10 A", "23.998 V", { t: "39.3 mV", v: "PASS" }, "≈ 101 kHz"],
    ["5 A", "24.008 V", { t: "40.8 mV", v: "PASS" }, "≈ 103 kHz"],
    ["1 A", "24.016 V", { t: "43.6 mV", v: "PASS" }, "≈ 106 kHz"],
    ["0 A (1 kΩ bleed)", "24.040 V", { t: "69.1 mV", v: "FAIL" }, "burst"],
  ], 8.45, 1.15, 4.45, [1.75, 0.95, 0.9, 0.85], { fontSize: 11.5, head: ST.s3b.c });
  text(s, bullets([
    "Load regulation 0–100 %: **±0.045 %** (criterion ±1 %)",
    "28 V adjust: 28.004 V at 8.56 A (4.7 nF run)",
    "Start-up 10–90 %: **59.4 ms** (datasheet 60 ms; 4.7 nF run; C_ss sets it)",
    "Step response recovers to 24.00 V within ≈ 1 ms",
  ], 12.5), 8.45, 3.3, 4.45, 2.4);
  box(s, 0.5, 5.35, 12.4, 1.5, "FDECEC", "B42332");
  text(s, "**Open issue O-S3b-1:** at no load the loop asks for more than f_max, so the behavioural burst controller starts and stops switching: 69 mV p-p (> 50 mV) and still unsettled. Changing C_z does not affect it. The burst model is a simplification not derived from a real controller; real controllers regulate burst with defined hysteresis and minimum packets. Fix deferred (better burst model, higher f_max or dummy load).", 0.62, 5.4, 12.15, 1.4, { fontSize: 12.5 });
}

// =====================================================================
// SECTION S3c
// =====================================================================
divider("S3c — Protections", "Overload timer, constant-current limit, short circuit, OVP, DC OK and hiccup auto-restart", "s3c", "Documentation/10_S3_LLC_Design.md §9–§10 · Results/Tables/S3c_results.md · Simulation/S3_LLC/S3c/ (S3c_prot.sub sha256 0f38cd9c…)");

{
  const s = newSlide("s3c", "Protection circuits and how they map to the datasheet", "Simulation/Schematics/SDR240_full_system.asc (stage 8 secondary box); Documentation/10 §9.3 (D1–D10), §10.2",
    "CC: the 3 mΩ shunt gives 46.5 mV at 15.5 A; a PI current amplifier diode-ORs onto the LT1431 cathode, so above 15.5 A it takes over the opto current — the same opto path then raises frequency. OVP has its own divider, so it still works if the main feedback fails. The protection logic (timers, latches) is a behavioural subcircuit S3C_PROT.");
  const im = shot(s, "fs_protection.png", 0.5, 1.15, 7.9);
  callout(s, "S3C_PROT logic: OVP latch, overload & CC timers, restart timer [B]", 0.55, 4.85, 3.0, 0.6, im.P(683, 450), ST.s3c.c, 11, "t");
  callout(s, "CC amplifier (PI: 390 kΩ + 390 pF), ref 46.5 mV = 15.5 A", 4.6, 0.82, 3.2, 0.6, im.P(1165, 320), ST.s3c.c, 11, "b");
  callout(s, "Diode-OR onto LT1431 cathode", 3.05, 0.82, 1.45, 0.6, im.P(1040, 140), ST.s3c.c, 10.5, "b");
  callout(s, "OVP divider 114k/10k: 31 V → 2.5 V", 0.55, 0.82, 2.4, 0.6, im.P(637, 135), ST.s3c.c, 11, "b");
  callout(s, "DC OK switch (relay model)", 3.7, 4.85, 1.9, 0.6, im.P(947, 690), ST.s3c.c, 11, "t");
  callout(s, "Soft-start reset switch", 5.75, 4.85, 1.6, 0.6, im.P(490, 300), ST.s3c.c, 11, "t");
  table(s, ["Datasheet [A]", "Implementation [C]"], [
    ["Overload 110–150 %: shut down after > 3 s, auto-recovery", "Flag at 11.0 A (release 10.5 A) → 3 s timer → shutdown → 1 s off → restart (hiccup)"],
    ["> 150 %: CC limit, may shut down after 2 s", "Secondary CC loop 15.5 A + 2 s CC timer → shutdown → 1 s off → restart"],
    ["Short circuit", "Primary fast OCP (I_Lr > 5.5 A raises f) + CC loop"],
    ["OVP 29–33 V, auto-recovery", "Separate divider, 31.0 V trip → latch off 1 s → restart"],
    ["DC OK relay (threshold [D])", "Opens < 90 %, closes > 92 % of V_set"],
  ], 8.65, 1.15, 4.25, [1.85, 2.4], { fontSize: 10.5, head: ST.s3c.c });
  text(s, "Not modelled (decision, no new features): OTP (R22), input UVP (R23).", 8.65, 5.6, 4.25, 0.6, { fontSize: 12, color: MUTED });
  text(s, "Protection signals crossing the barrier are treated as ideal (D8); comparators and logic have no offsets.", 0.5, 5.55, 7.9, 0.6, { fontSize: 12, color: MUTED });
}

{
  const s = newSlide("s3c", "How 2–3 second fault timers were verified with a 40 ns time step", "Documentation/10_S3_LLC_Design.md §9.5–§9.6, §10.5; Simulation/S3_LLC/timing_S3c.py, run_S3c.py",
    "A 3-second fault at 40 ns max step and 3–12 s per simulated ms would take hours. So: (1) the switching bench runs the real circuit with timers scaled by TSCALE (0.01–0.025) and is labelled SCALED TEST; (2) the same protection subcircuit is replayed at TSCALE = 1 with the measured flags; (3) the two are cross-validated (shutdown instant within 21 µs).");
  const c = ST.s3c.c;
  box(s, 0.5, 1.3, 3.9, 2.3, TINT, c);
  text(s, [{ text: "① Switching bench (E1–E4)", options: { fontSize: 15, bold: true, color: c, breakLine: true } }, ...bullets(["Full LLC + protection circuit, 40 ns step", "Timers × TSCALE 0.01 – 0.025 → labelled **SCALED TEST**", "Measures electrical behaviour: CC level, OCP peaks, OVP trip, DC OK"], 12.5)], 0.6, 1.35, 3.7, 2.2);
  box(s, 4.75, 1.3, 3.9, 2.3, TINT, c);
  text(s, [{ text: "② Timing bench (B1, B2)", options: { fontSize: 15, bold: true, color: c, breakLine: true } }, ...bullets(["Only S3c_prot.sub (identical file, sha256 checked)", "Driven by the flags recorded in ①", "Runs at **TSCALE = 1**: real 3 s / 2 s / 1 s timings"], 12.5)], 4.85, 1.35, 3.7, 2.2);
  box(s, 9.0, 1.3, 3.9, 2.3, TINT, c);
  text(s, [{ text: "③ Cross-validation", options: { fontSize: 15, bold: true, color: c, breakLine: true } }, ...bullets(["B1a replays E2 at the same scale: shutdown Δ −21 µs", "B1b replays E1b: Δ < 1 µs", "Criterion 0.1 ms → **PASS**"], 12.5)], 9.1, 1.35, 3.7, 2.2);
  arrow(s, 4.4, 2.45, 4.75, 2.45, c, 2); arrow(s, 8.65, 2.45, 9.0, 2.45, c, 2);
  table(s, ["Run", "Content", "Requirement"], [
    ["C0", "Regression: protections idle, same ripple as S3b (39.36 vs 39.32 mV)", "—"],
    ["E1 / E1b", "Slow load ramp 2.4 → 1.2 Ω: 11 A flag, 15 A, CC onset; overload shutdown", "R4, R19, R20, R24"],
    ["E2", "Step to 1.2 Ω (CC) then hard short 10 mΩ, CC timer", "R20"],
    ["E3a / E3b", "Opto LED open at 0 A / at 10 A → OVP", "R21"],
    ["E4", "Restart into a short", "R20"],
    ["B2ovl / B2cc12 / B2ccsc / B2ovp", "Full-scale timing of overload, CC (1.2 Ω and short), OVP hiccup", "R19, R20, R21"],
  ], 0.5, 3.85, 12.4, [2.6, 7.6, 2.2], { fontSize: 11.5, head: c });
}

{
  const s = newSlide("s3c", "S3c result: constant-current limit and hard short (E2)", "Results/Logs/S3c_e2_ref_20261204-0334.log; raw Simulation/S3_LLC/S3c/e2_ref.raw (SCALED TEST, TSCALE 0.025); Documentation/10 §10.4",
    "Three phases: 10 A normal; at 5 ms the load becomes 1.2 Ω — the current would be 20 A, the CC loop holds 15.48 A and the voltage folds back to 18.62 V; at 30 ms a 10 mΩ short — the fast OCP and burst chop the current, CC average still about 15.5 A at 0.2 V; the scaled 2 s CC timer then shuts down. The 1 kA spike at the short is the output capacitor discharging through the shunt, not converter current.");
  const im = shot(s, "wf_s3c_cc_short.png", 0.5, 1.15, 8.4);
  callout(s, "10 A normal load", 0.62, 1.25, 1.35, 0.4, im.P(140, 175), ST.s3c.c, 11, "b");
  callout(s, "Step to 1.2 Ω: CC holds **15.48 A**", 2.2, 1.85, 2.3, 0.5, im.P(600, 73), ST.s3c.c, 11, "t");
  callout(s, "Hard short 10 mΩ: fast OCP + burst, CC ≈ 15.5 A", 5.0, 1.85, 2.6, 0.5, im.P(1300, 70), ST.s3c.c, 11, "t");
  callout(s, "V_out folds back to **18.62 V**", 2.35, 3.05, 2.0, 0.42, im.P(620, 361), "2457A6", 11, "b");
  callout(s, "0.20 V in short", 5.3, 3.05, 1.4, 0.42, im.P(1200, 522), "2457A6", 11, "b");
  callout(s, "CC timer (scaled 2 s) → SD shutdown", 6.0, 4.15, 2.3, 0.5, im.P(1748, 640), "1E7B45", 11, "l");
  text(s, "Traces: top I_out = (V(RTNS)−V(SGND))/3 mΩ [A, axis in V = A], 0–20 A window (the ≈ 1 kA spike at 30 ms is C_out discharge through the shunt); middle V(OUT)−V(SGND); bottom V(SD), V(CCF) CC flag, V(DOK).", 0.5, 4.95, 8.4, 0.8, { fontSize: 11.5, color: MUTED });
  table(s, ["R20 result [Sim]", "Value"], [
    ["CC level at 1.2 Ω / in short", "15.48 A at 18.62 V / 0.20 V"],
    ["CC band on slow ramp (E1)", "15.41 – 15.61 A"],
    ["Onset overshoot (E1 ramp)", "16.18 A instantaneous, ≈ 1 ms (O-S3c-4)"],
    ["Fast-OCP peaks", "7.3 – 9.5 A vs 5.5 A threshold (O-S3c-5)"],
    ["CC timer, TSCALE = 1 (B2cc12, B2ccsc)", "2.0000 s → off 1.0000 s → restart"],
    ["Hiccup in a sustained short", "2 s on / 1 s off"],
  ], 9.15, 1.15, 3.75, [1.95, 1.8], { fontSize: 11, head: ST.s3c.c });
  box(s, 9.15, 4.4, 3.75, 1.55, TINT);
  text(s, "**Verdict R20: PASS** — true CC with foldback, shutdown after 2 s, auto-recovery. Hard switching after burst gaps (V_DS up to 258 V at turn-on) noted as O-S3c-3.", 9.25, 4.45, 3.55, 1.45, { fontSize: 12 });
  text(s, "Overload 110–150 % (R19): flag 11.000 A / release 10.500 A; shutdown at 3.0000 s, 1.0000 s off, hiccup (B2ovl, TSCALE = 1) → PASS. Peak 15 A (R4): 23.97–23.99 V, no CC, no OCP, no trip in 2.9 s → PASS.", 0.5, 5.85, 8.4, 1.0, { fontSize: 12.5 });
}

{
  const s = newSlide("s3c", "S3c result: over-voltage protection at no load (E3a)", "Simulation/Verify_GUI/e3a_ovp0.raw (GUI re-run of S3c/e3a_ovp0.net; archived log Results/Logs/S3c_e3a_ovp0_20261204-0057.log); SCALED TEST TSCALE 0.01",
    "Fault: the opto LED path is opened at no load, so the main loop loses control and the output rises. The independent OVP divider trips at 31.0 V (window 29–33 V). Switching stops for 1 s × TSCALE = 10 ms, then the converter restarts. At no load the output barely decays during the off-time, so DC OK stays closed.");
  const im = shot(s, "wf_s3c_ovp_noload.png", 0.5, 1.15, 8.4);
  callout(s, "Feedback lost (LED open): V_out rises in steps", 0.62, 1.95, 2.45, 0.6, im.P(450, 300), ST.s3c.c, 11, "r");
  callout(s, "OVP trip at **31.00 V** (17.03 ms)", 3.6, 1.95, 2.3, 0.5, im.P(946, 51), "B42332", 11, "t");
  callout(s, "SD latched: switching off for 1 s × TSCALE = 10 ms", 2.3, 3.35, 2.7, 0.55, im.P(1050, 467), "B42332", 11, "r");
  callout(s, "Restart after exactly 10.00 ms", 5.85, 3.35, 2.1, 0.55, im.P(1470, 467), "1E7B45", 11, "l");
  text(s, "Traces: V(OUT,SGND), V(OUT1,SGND) (top); V(SD,SGND) shutdown, V(DOK,SGND) DC OK (bottom, stays at 1 = closed). GUI re-run matched the archived run: trip 17.033 vs 17.030 ms.", 0.5, 4.95, 8.4, 0.8, { fontSize: 11.5, color: MUTED });
  table(s, ["R21 at no load [Sim]", "Value"], [
    ["Trip level (V_OUT1)", { t: "31.00 V (max 31.0018 V)", v: "PASS" }],
    ["Datasheet window", "29 – 33 V [A]"],
    ["Overshoot above trip", "+1.8 mV"],
    ["Off-time (TSCALE = 1, B2ovp)", "1.0000 s"],
    ["Hiccup period", "1.012 s"],
    ["DC OK", "Stays closed (V_out never falls)"],
  ], 9.15, 1.15, 3.75, [1.85, 1.9], { fontSize: 11.5, head: ST.s3c.c });
  text(s, bullets([
    "No load is the worst case for OVP overshoot: fastest open-loop rise",
    "OVP sense has its own divider (114 k / 10 k), independent of the regulation divider",
  ], 12.5), 9.15, 3.85, 3.75, 2.0);
  box(s, 0.5, 5.8, 12.4, 1.05, TINT);
  text(s, "Why OVP reaches 31 V here but not at full load: at no load the LLC has plenty of gain at its minimum frequency, so losing feedback drives the output up until OVP acts. At full load the fast OCP limits the converter first (next slides).", 0.62, 5.85, 12.15, 0.95, { fontSize: 12.5 });
}

{
  const s = newSlide("s3c", "S3c result: OVP hiccup auto-restart at full timescale (B2ovp)", "Results/Logs/S3c_timing_B2ovp_20261204-0409.log; raw Simulation/S3_LLC/S3c/B2ovp.raw (timing bench, TSCALE = 1)",
    "This is the timing bench: only the protection subcircuit, driven by the recorded OVP-sense rise from E3a, extended at its last slope. Trip, 1.0000 s off (TRS ramps 0→1), restart, re-trip 12.26 ms later. Hiccup period 1.012 s. During the off-time the no-load output decays with τ = 3.47 s to about 23.2 V, above 90 %, so DC OK stays closed.");
  const im = shot(s, "wf_s3c_ovp_hiccup.png", 0.5, 1.15, 8.4);
  callout(s, "OVP sense reaches 2.5 V (≙ 31 V) → trip", 1.95, 1.3, 2.4, 0.55, im.P(290, 34), "B42332", 11, "l");
  callout(s, "Off: OVP sense decays with the output (τ 3.47 s)", 2.85, 2.15, 2.55, 0.55, im.P(700, 150), ST.s3c.c, 11, "t");
  callout(s, "Restart → re-trip 12.26 ms later", 5.65, 2.15, 2.2, 0.55, im.P(1240, 40), ST.s3c.c, 11, "t");
  callout(s, "Restart timer TRS ramps 0 → 1 in exactly 1.0000 s", 3.4, 4.05, 2.7, 0.55, im.P(900, 650), "1E7B45", 11, "t");
  text(s, "Traces: V(ovs) OVP sense (2.5 V threshold), V(sd), V(dok), V(trs) restart timer, V(shv). 0–4 s, four hiccup cycles. Time axis in seconds.", 0.5, 4.95, 8.4, 0.6, { fontSize: 11.5, color: MUTED });
  table(s, ["Timing [Sim], TSCALE = 1", "Value"], [
    ["Trip after the fault", "12.26 ms (switching bench 12.03 ms)"],
    ["Off time", "1.0000 s"],
    ["Hiccup period", "1.012 s"],
    ["DC OK during hiccup (no load)", "Closed"],
  ], 9.15, 1.15, 3.75, [1.85, 1.9], { fontSize: 11.5, head: ST.s3c.c });
  text(s, bullets([
    "The OVS rise beyond the switching run was extended at its last-2 ms slope (0.0317 V/ms) [Calc]; without it the replay touched 2.5002 V for 7 µs and did not latch",
    "The rise restarts from 24 V in the replay, not from the decayed level (simplification)",
  ], 12), 9.15, 3.1, 3.75, 3.0);
  box(s, 0.5, 5.6, 8.4, 1.25, TINT);
  text(s, "**Why two benches?** A 4 s run of the full switching circuit at 40 ns would take many hours. The timing bench proves the real timings; the switching bench proves the electrical behaviour; B1a/B1b prove they agree.", 0.62, 5.65, 8.15, 1.15, { fontSize: 12.5 });
}

{
  const s = newSlide("s3c", "S3c gap: feedback failure at full load — OVP never trips (O-S3c-1)", "Results/Logs/S3c_e3b_ovp10_20261204-0339.log; raw Simulation/S3_LLC/S3c/e3b_ovp10.raw (SCALED TEST); Documentation/10 §10.6",
    "Honest open issue. With the opto LED open at full load the output does not rise to 31 V: it falls to about 21 V because the fast OCP limits the tank current first. The output current (~8.8 A) is below the 11 A overload flag, CC is not active, and nothing shuts down. The supply would sit at a degraded 21 V. DC OK chatters because the 100 Hz ripple crosses its 0.48 V hysteresis.");
  const im = shot(s, "wf_s3c_ovp_fullload.png", 0.5, 1.15, 8.4);
  callout(s, "LED current drops to ≈ 0 at 5 ms (opto open)", 0.62, 3.0, 2.35, 0.55, im.P(352, 420), ST.s3c.c, 11, "r");
  callout(s, "V_out falls to **≈ 21 V** instead of rising", 3.8, 1.6, 2.4, 0.5, im.P(700, 238), "B42332", 11, "t");
  callout(s, "I_out ≈ 8.8–9 A: below 11 A flag, no CC", 5.5, 2.55, 2.6, 0.5, im.P(1250, 300), ST.s3c.c, 11, "b");
  callout(s, "DC OK opens, then chatters (O-S3c-2)", 5.65, 3.65, 2.35, 0.5, im.P(1470, 610), "A86200", 11, "l");
  callout(s, "SD never asserts", 1.7, 4.15, 1.45, 0.42, im.P(700, 790), "B42332", 11, "r");
  text(s, "Traces: V(OUT,SGND); I_out = (V(RTNS)−V(SGND))/3 mΩ (left axis, A) and I(Rled)·1k (right axis: mA shown as \"A\"); V(SD,SGND), V(DOK,SGND).", 0.5, 4.95, 8.4, 0.6, { fontSize: 11.5, color: MUTED });
  box(s, 9.15, 1.15, 3.75, 3.2, "FDECEC", "B42332");
  text(s, [{ text: "Why no protection acts", options: { fontSize: 14, bold: true, color: "B42332", breakLine: true } }, ...bullets([
    "Without feedback the VCO drops to f_min → high gain → tank current rises",
    "Fast OCP (> 5.5 A) raises f and limits the converter **before** V_out reaches 31 V",
    "I_out ≈ 8.8 A < 11 A overload flag; CC inactive",
  ], 12)], 9.25, 1.2, 3.55, 3.1);
  box(s, 9.15, 4.5, 3.75, 2.35, TINT);
  text(s, [{ text: "Options (none applied; S3c frozen)", options: { fontSize: 13, bold: true, breakLine: true } }, ...bullets([
    "(a) accept and document — chosen",
    "(b) timer on sustained OCP → same shutdown/restart path",
    "(c) undervoltage-with-fault timer from DC OK",
  ], 12)], 9.25, 4.55, 3.55, 2.25);
  box(s, 0.5, 5.6, 8.4, 1.25, TINT);
  text(s, "**Verdict R21:** PASS at no load, **gap at full load**. The datasheet does not say what happens on a feedback fault at full load [D]; real LLC controllers usually time out a sustained OCP condition [C].", 0.62, 5.65, 8.15, 1.15, { fontSize: 12.5 });
}

{
  const s = newSlide("s3c", "S3c summary and open issues", "Results/Tables/S3c_results.md; Documentation/10_S3_LLC_Design.md §10.1, §10.6, §10.7",
    "Summarise: R4, R19, R20 pass on both benches; R21 passes at no load with the full-load gap; R24 passes with chatter in one fault state. The user decision closed S3c — no further protection features.");
  table(s, ["Requirement", "Key result [Sim]", "Verdict"], [
    ["S3b regression (C0)", "Ripple 39.36 vs 39.32 mV p-p; f_sw, V_OUT, I_Lr identical within 0.03 %", { t: "PASS", v: "PASS" }],
    ["R4 peak 15 A / 3 s", "23.97–23.99 V, no CC, no fast OCP; 2.9 s at TSCALE = 1 → no trip", { t: "PASS", v: "PASS" }],
    ["R19 overload 110–150 %", "Flag 11.0 / 10.5 A; shutdown 3.0000 s, off 1.0000 s, hiccup", { t: "PASS", v: "PASS" }],
    ["R20 CC / short", "15.48 A at 18.62 V and 0.20 V; shutdown 2.0000 s; hiccup", { t: "PASS (O-S3c-4)", v: "PASS" }],
    ["R21 OVP, no load", "31.00 V trip, off 1.0000 s, hiccup 1.012 s", { t: "PASS", v: "PASS" }],
    ["R21 OVP, full load", "Output held at ≈ 21 V by fast OCP, no protection acts", { t: "GAP (O-S3c-1)", v: "GAP" }],
    ["R24 DC OK", "Opens 0.9004, closes 0.9199 of V_set; chatters in O-S3c-1 state", { t: "PASS (O-S3c-2)", v: "PASS" }],
    ["Cross-validation B1a / B1b", "Δ −21 µs / < 1 µs (criterion 0.1 ms)", { t: "PASS", v: "PASS" }],
  ], 0.5, 1.2, 12.4, [2.6, 7.6, 2.2], { fontSize: 12, head: ST.s3c.c });
  table(s, ["ID", "Open issue (documented limitation)"], [
    ["O-S3c-1", "Opto LED open at full load: ≈ 21 V, no protection acts"],
    ["O-S3c-2", "DC OK chatter near 22 V with 100 Hz ripple (0.48 V hysteresis vs ≈ 1 V ripple)"],
    ["O-S3c-3", "Hard switching after burst gaps in a short (V_DS up to 258 V at turn-on)"],
    ["O-S3c-4", "CC onset overshoot 16.18 A instantaneous (≈ 15.8 A 1 ms-averaged) for ≈ 1 ms"],
    ["O-S3c-5", "Fast-OCP peaks 7.3–9.5 A exceed its 5.5 A threshold (it is a frequency floor, τ 0.5 ms)"],
  ], 0.5, 4.75, 12.4, [1.4, 11.0], { fontSize: 11.5, head: "B42332" });
}

// =====================================================================
// SECTION S4
// =====================================================================
divider("S4 — System integration", "The integrated PFC + LLC run did not converge. The validated alternative: a sequential, one-way coupled cascade of the frozen stages", "s4", "Documentation/11_Project_Status_and_Next_Step.md §5–§6 · Results/Tables/S4_results.md · Simulation/S4_System/");

{
  const s = newSlide("s4", "What happened with the fully integrated simulation", "Documentation/11_Project_Status_and_Next_Step.md §5; Results/Logs/S4_s4_0_smoke_FAILED_20261204-0856.log; Simulation/S4_System/build_S4.py, integration_check_s4_0_smoke.txt",
    "Say it directly: I assembled the frozen netlists into one integrated netlist. The 20 ms smoke run hit the 900 s timeout at 15.4 ms — 58 s per simulated ms — with 20,740 tolerance-relaxed warnings and PGND excursions to −185 V, which I assess as numerical, not physical. A 100 ms test would take 85 min, the test set 8–9 h. Per the stop rule, I did not continue; it stays as limitation L-S4-1.");
  heading(s, "Integrated smoke run S4-0 (230 VAC, 10 A, 20 ms target)", 0.5, 1.2, 7.5, ST.s4.c, 15);
  table(s, ["Item", "Result"], [
    ["Netlist", "Frozen S2 + frozen S3c joined at BUS/PGND; every edit asserted; 130 element names, no duplicates"],
    ["Outcome", { t: "Timed out at 900 s after 15.43 ms simulated", v: "FAIL" }],
    ["Cost", "≈ 58 s per simulated ms (≈ 50 s/ms outside warning bursts; stop rule 15 s/ms) → 100 ms ≈ 85 min; full test set ≈ 8–9 h"],
    ["Time points", "≈ 74 k per ms vs ≈ 25 k for the LLC alone"],
    ["Warnings", "20,740 \"tolerance relaxed\" in bursts at ≈ 1.9, 3, 4.5, 6.5, 14.5 ms"],
    ["Symptom", "V(PGND) excursions to −185 V, bus minimum dips to 363–379 V — not seen in S2 or S3c alone"],
    ["Assessment", "Numerical/convergence issue of the combined netlist, not assessed as physical"],
  ], 0.5, 1.6, 7.6, [1.6, 6.0], { fontSize: 12, head: ST.s4.c });
  box(s, 0.5, 5.25, 7.6, 1.6, TINT);
  text(s, "**Electrical sanity over 0–15.4 ms** (not a steady-state measurement): V_OUT 23.99–24.01 V, bus 388–406 V, sine-shaped input current, no OCP, burst or shutdown. It looked right — it was simply too slow and numerically unhealthy to trust.", 0.62, 5.3, 7.35, 1.5, { fontSize: 12.5 });
  box(s, 8.4, 1.2, 4.5, 2.85, "FDECEC", "B42332");
  text(s, [{ text: "Limitation L-S4-1", options: { fontSize: 16, bold: true, color: "B42332", breakLine: true } }, ...rich("The convergence issue of the integrated netlist is **unresolved** and was not investigated further (user decision). **No result in this presentation comes from a simultaneous PFC + LLC simulation.**", { fontSize: 13, color: INK })], 8.52, 1.27, 4.28, 2.75);
  box(s, 8.4, 4.25, 4.5, 2.6, "EAF5EE", ST.s4.c);
  text(s, [{ text: "What replaced it (option 1)", options: { fontSize: 15, bold: true, color: ST.s4.c, breakLine: true } }, ...bullets([
    "Run the frozen PFC alone (S2)",
    "Record the real bus V(BUS) − V(PGND)",
    "Replay it into the frozen LLC (S3c) as a PWL source",
    "Measure output, ripple, efficiency, hold-up",
  ], 13)], 8.52, 4.3, 4.28, 2.5);
}

{
  const s = newSlide("s4", "The one-way coupled cascade: method and limits", "Documentation/11_Project_Status_and_Next_Step.md §6.1–§6.2; Simulation/S4_System/cascade_S4.py, holdup_S4.py, bus_*.pwl",
    "The only change to the frozen S3c netlist is the bus source line, asserted in cascade_S4.py. The S2 sink power matches the LLC input power within 0.55 %, so the PFC operating point is that of the real LLC load. What is not captured: the LLC's 100 kHz input current acting back on the bus, and any dynamic interaction between the two loops.");
  const c = ST.s4.c;
  const st = [["Step 1 · PFC run (S2 frozen)", "Line source → front end → PFC → 250 W constant-power sink (225 W at 88 VAC)", ST.s2.c], ["Record the bus", "V(BUS) − V(PGND) resampled on a 0.5 µs grid → bus_r230.pwl …", c], ["Step 2 · LLC run (S3c frozen)", "VBUS BUS 0 PWL file=… Rser=10m (the only netlist change), 40 ns step, alt solver", ST.s3a.c], ["Measure", "Last full line cycle of a 50 ms run; V_out drift ≤ 0.03 mV between windows", c]];
  st.forEach((r, i) => {
    const x = 0.5 + i * 3.15;
    box(s, x, 1.25, 2.85, 1.85, WHITE, r[2]);
    s.addText(r[0], { x: x + 0.08, y: 1.3, w: 2.7, h: 0.5, fontSize: 13.5, bold: true, color: r[2], margin: 0, isTextBox: true, valign: "middle" });
    text(s, r[1], x + 0.08, 1.8, 2.7, 1.25, { fontSize: 12 });
    if (i < 3) arrow(s, x + 2.85, 2.17, x + 3.15, 2.17, INK, 2);
  });
  heading(s, "Captured", 0.5, 3.35, 6, "1E7B45", 15);
  text(s, bullets([
    "The real PFC bus at each line voltage: 100/120 Hz ripple amplitude and shape, 100 kHz switching ripple, level and slow drift",
    "Output voltage, ripple, frequency excursion and LLC efficiency on that bus",
    "Bus decay after AC removal with the LLC regulating through it (hold-up, frequency floor)",
    "Load consistency: LLC input power within **0.44–0.55 %** of the S2 sink in every case",
  ], 12.5), 0.5, 3.75, 6.0, 3.1);
  heading(s, "Not captured", 6.85, 3.35, 6, "B42332", 15);
  text(s, bullets([
    "LLC 100 kHz input-current ripple acting back on the bus (extra ESR ripple ≈ few hundred mV vs 13–20 V p-p) [Calc]",
    "Dynamic PFC–LLC interaction (negative incremental resistance) and cross-stage transients",
    "System start-up, load steps, overload and short (stage results are cited instead)",
    "Sub-0.5 µs bus spikes (LLC loop cannot respond; assessed negligible [C], not verified)",
    "Hold-up: sink stays 250 W during decay; after V_out crosses 23.76 V the real load would fall",
  ], 12.5), 6.85, 3.75, 6.05, 3.1);
}

{
  const s = newSlide("s4", "S4 result: real 230 VAC PFC bus driving the LLC", "Results/Tables/S4_results.md §1; log Results/Logs/S4c_r230_20261204-0914.log; raw Simulation/S4_System/s4c_r230.raw (schematic: Simulation/Schematics/S4_one_way_cascade_r230.asc)",
    "Top: the replayed real PFC bus, 13.4 Vpp in this cycle, 100 Hz plus switching ripple. Bottom: the output — 23.998 V with 25.4 mVpp ripple, half the 50 mV limit. Line regulation over 88–264 VAC is ±0.005 %.");
  const im = shot(s, "wf_s4_r230.png", 0.5, 1.15, 8.4);
  callout(s, "Replayed S2 bus: 400.2 V avg, 13.4 V p-p", 3.2, 1.3, 2.7, 0.5, null, ST.s2.c, 11);
  callout(s, "V_out **23.9979 V**, ripple **25.4 mV p-p** (≤ 50 mV)", 3.0, 3.1, 3.2, 0.55, im.P(980, 640), ST.s4.c, 11, "t");
  callout(s, "Start from .ic (first ms not measured)", 0.62, 2.98, 2.3, 0.66, im.P(65, 520), MUTED, 11, "b");
  text(s, "Traces: V(bus) replayed PWL; V(out)−V(sgnd). 50 ms run, measured over the last line cycle. 47 µF ∥ 0.1 µF termination, no 20 MHz bandwidth limit, no PCB parasitics.", 0.5, 4.95, 8.4, 0.6, { fontSize: 11.5, color: MUTED });
  table(s, ["Line case [Sim]", "V_out", "Ripple", "LLC η"], [
    ["230 VAC / 50 Hz, 10 A", "23.9979 V", "25.4 mV", "96.21 %"],
    ["115 VAC / 60 Hz, 10 A", "23.9980 V", "29.1 mV", "96.17 %"],
    ["88 VAC / 60 Hz, 9 A", "24.0001 V", "27.8 mV", "96.31 %"],
    ["264 VAC / 50 Hz, 10 A", "23.9979 V", "24.9 mV", "96.17 %"],
  ], 9.15, 1.15, 3.75, [1.6, 0.8, 0.7, 0.65], { fontSize: 11, head: ST.s4.c });
  text(s, bullets([
    "**Line regulation ±0.005 %** (criterion ±0.5 %) [Sim]",
    "f_sw 92–110 kHz; I_Lr peak 4.79 A (< 5.5 A fast OCP)",
    "88 VAC at 9 A = datasheet input derating",
    "S3b's 39–44 mV used a conservative modelled ripple (raw p-p taken as all 100 Hz); real 100 Hz component is ≈ 11.5 V p-p",
  ], 12), 9.15, 3.1, 3.75, 3.7);
  box(s, 0.5, 5.6, 8.4, 1.25, TINT);
  text(s, "**What this proves:** with the real PFC bus at all four line voltages, the frozen LLC regulates within ±0.005 % and its output ripple is 25–29 mV p-p. These are system-level [Sim] values from the cascade — not from a simultaneous simulation.", 0.62, 5.65, 8.15, 1.15, { fontSize: 12.5 });
}

{
  const s = newSlide("s4", "Efficiency: measured stages vs calculated overall", "Results/Tables/S4_results.md §1; Results/Tables/S2_results.md (dE/dt-corrected); Documentation/06 §3 R13",
    "Be precise with words here. The LLC efficiency and the front-end+PFC efficiency are each measured. The overall number is their product — a calculation — because no simulation contained both stages. Including 2.3 W that was not simulated (core loss, housekeeping), 230 V gives 92.9 %, about 1.1 points below the 94 % typical.");
  const labels = ["230 VAC", "115 VAC", "88 VAC (9 A)", "264 VAC"];
  s.addChart(pres.charts.BAR, [
    { name: "Front end + PFC [Sim]", labels, values: [97.42, 94.39, 92.17, 97.72] },
    { name: "LLC stage [Sim]", labels, values: [96.21, 96.17, 96.31, 96.17] },
    { name: "Overall = product [Calc]", labels, values: [93.73, 90.77, 88.77, 93.98] },
    { name: "Overall incl. 2.3 W not simulated [Calc]", labels, values: [92.87, 89.94, 87.87, 93.12] },
  ], {
    x: 0.5, y: 1.2, w: 8.0, h: 4.7, barDir: "col", barGrouping: "clustered", chartColors: [ST.s2.c, ST.s3a.c, "6B7280", "C9CED6"], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 9, dataLabelColor: INK, dataLabelFormatCode: "0.0",
    catAxisLabelColor: INK, valAxisLabelColor: MUTED, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10, valGridLine: { color: "E5E7EB", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 10.5, valAxisMinVal: 84, valAxisMaxVal: 100, valAxisTitle: "Efficiency [%]", showValAxisTitle: true, valAxisTitleFontSize: 10, valAxisTitleColor: MUTED,
    catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri", dataLabelFontFace: "Calibri", legendFontFace: "Calibri",
  });
  text(s, "Datasheet typical: 94 % at 230 VAC [A].", 0.5, 5.95, 8.0, 0.4, { fontSize: 12.5, bold: true });
  box(s, 8.8, 1.2, 4.1, 2.45, "FFF6E5", "E3B341");
  text(s, "**Overall efficiency is [Calc], not measured.** No simulation contained both stages, so η_total = η_FE+PFC × η_LLC = 0.9742 × 0.9621 = **93.73 %** at 230 V. Adding 1.3 W core loss + 1.0 W housekeeping [C] gives **92.87 %**.", 8.92, 1.27, 3.88, 2.35, { fontSize: 12.5 });
  text(s, [{ text: "Where the gap to 94 % comes from", options: { fontSize: 14, bold: true, breakLine: true } }, ...bullets([
    "Schottky rectifiers: ≈ 6.7 W at 10 A — the largest single loss; synchronous rectification (S3d) was not built",
    "NTC left in circuit: 1.2 W at 230 V",
    "Magnetising current ≈ 6× ZVS need (hold-up gain)",
    "Low line: bridge and MOSFET losses double",
  ], 12)], 8.8, 3.8, 4.1, 3.1);
}

{
  const s = newSlide("s4", "S4 result: hold-up time after AC removal (230 VAC, full load)", "Results/Tables/S4_results.md §2; logs S4h_pfc230_20261204-0934.log, S4h_llc230_20261204-0943.log; raw Simulation/S4_System/s4h_llc230.raw",
    "AC is removed at a zero crossing. The bus decays from 400 V as the bulk capacitor supplies 250 W. The LLC lowers its frequency (gain rises) and holds 24 V until the bus is about 223 V — 39.5 ms. The robust statement is at 20 ms: bus 322.6 V, above the 300 V design limit, output still regulated. Below 300 V the LLC is outside its design envelope and ZVS was not checked.");
  const im = shot(s, "wf_s4_holdup230.png", 0.5, 1.15, 8.4);
  callout(s, "AC removed (zero crossing)", 2.15, 1.3, 1.8, 0.45, im.P(880, 55), ST.s2.c, 11, "r");
  callout(s, "Bus at +20 ms: **322.6 V** (> 300 V design limit)", 4.6, 1.25, 2.7, 0.55, im.P(1340, 170), ST.s2.c, 11, "b");
  callout(s, "V_out regulated at 24.0 V through the decay", 2.0, 2.6, 2.6, 0.5, im.P(800, 395), ST.s4.c, 11, "b");
  callout(s, "V_out < 23.76 V after **39.5 ms**, bus 223 V", 5.3, 2.6, 2.85, 0.55, im.P(1880, 560), "B42332", 11, "l");
  callout(s, "f_sw falls to the 55 kHz floor (gain ↑)", 4.0, 4.25, 2.5, 0.45, im.P(1700, 800), ST.s3b.c, 11, "r");
  text(s, "Traces: V(bus) replayed from the PFC hold-up run; V(OUT,SGND); V(FSW) [kHz] and V(DOK,SGND)·100 (stays at 100 = DC OK closed).", 0.5, 4.95, 8.4, 0.6, { fontSize: 11.5, color: MUTED });
  table(s, ["Hold-up [Sim]", "230 VAC", "115 VAC"], [
    ["Bus at AC off / +10 / +20 ms", "399.6 / 363.1 / 322.6 V", "398.3 / 361.6 / 320.9 V"],
    ["**AC off → V_out < 23.76 V**", { t: "39.5 ms", v: "PASS" }, { t: "39.1 ms", v: "PASS" }],
    ["Bus at that moment", "223.0 V", "223.1 V"],
    ["f_sw minimum", "55.0 kHz", "55.0 kHz"],
    ["DC OK opening", "not reached (V_out > 21.6 V)", "not reached"],
  ], 9.15, 1.15, 3.75, [1.45, 1.15, 1.15], { fontSize: 10.5, head: ST.s4.c });
  text(s, "Energy check [Calc]: ½·180 µF·(V_off² − V_20²)/20 ms = 250.4 W — matches the 250 W sink.", 9.15, 3.85, 3.75, 0.8, { fontSize: 12 });
  box(s, 0.5, 5.6, 12.4, 1.25, "FFF6E5", "E3B341");
  text(s, "**Interpretation:** datasheet 20 ms typ. [A]; simulated 39.5 / 39.1 ms. This is set by the 180 µF chosen in S2 [C], not tuned to the datasheet. Below a 300 V bus the LLC runs outside its design envelope (P2) and ZVS was not checked there (L-S4-3), so the solid claim is \"regulated at +20 ms with 322.6 V on the bus\".", 0.62, 5.65, 12.15, 1.15, { fontSize: 12.5 });
}

// =====================================================================
// SECTION RESULTS
// =====================================================================
divider("Final results", "Requirement-by-requirement status, with the evidence level of each result", "res", "Documentation/06_Test_and_Validation_Plan.md §3 (R1–R28 comparison table, filled only from logs)");

const RQ = [
  ["R1", "V_out 24 V ±1 % (230 V, 10 A)", "23.9979 V (−0.01 %)", "Cascade", { t: "PASS", v: "PASS" }],
  ["R2", "10 A / 240 W", "9.987 A / 239.36 W", "Cascade", { t: "PASS", v: "PASS" }],
  ["R3, R8", "0–10 A; load reg. ±1 %", "±0.04 % (1–10 A); 0 A in burst, unsettled", "Stage S3b", { t: "PASS (0 A indicative)", v: "PASS" }],
  ["R4", "15 A peak for 3 s", "23.97–23.99 V, no trip in 2.9 s", "Stage S3c", { t: "PASS", v: "PASS" }],
  ["R5", "Ripple ≤ 50 mV p-p", "24.9–29.1 mV loaded; **69.1 mV at no load**", "Cascade / S3b", { t: "PASS loaded / FAIL 0 A", v: "PARTIAL" }],
  ["R6", "Adjust 24–28 V", "28.004 V (C_z 4.7 nF only)", "Stage S3b", { t: "PARTIAL", v: "PARTIAL" }],
  ["R7", "Line regulation ±0.5 %", "±0.005 % over 88–264 VAC", "Cascade", { t: "PASS", v: "PASS" }],
  ["R9, R28", "88–264 VAC; 90 % at 88 V", "Regulates at 88 (9 A), 115, 230, 264 VAC", "Cascade", { t: "PASS", v: "PASS" }],
  ["R10", "DC input 124–370 VDC", "Not simulated", "—", { t: "NOT SIM.", v: "NOTSIM" }],
  ["R11", "47–63 Hz", "50 and 60 Hz only", "Cascade", { t: "PARTIAL", v: "PARTIAL" }],
  ["R12", "PF > 0.93 (0.94 / 0.99 typ.)", "0.9932 / 0.9993 / 0.9995 / 0.9902", "Stage S2 (matched sink)", { t: "PASS", v: "PASS" }],
  ["R13", "Efficiency 94 % typ.", "93.73 % [Calc] (92.87 % incl. 2.3 W) from 96.21 % × 97.42 % [Sim]", "Calculated", { t: "−0.3 … −1.1 pt", v: "PARTIAL" }],
  ["R14", "AC current 1.3 / 2.6 A typ.", "1.124 / 2.325 A", "Stage S2", { t: "PASS", v: "PASS" }],
];
const RQ2 = [
  ["R15", "Inrush 55 / 33 A typ.", "54.6 A / 26.8 A (stiff, 90°)", "Stage S1", { t: "PASS 230 V / −19 % 115 V", v: "PARTIAL" }],
  ["R16", "Leakage < 1 mA", "0.200 mA", "Stage S1", { t: "PASS", v: "PASS" }],
  ["R17", "Hold-up 20 ms typ.", "39.5 ms (230 V), 39.1 ms (115 V)", "Cascade", { t: "PASS", v: "PASS" }],
  ["R18", "Rise time ≈ 60 ms", "59.4 ms (C_z 4.7 nF); 650 ms setup not modelled", "Stage S3b", { t: "PARTIAL", v: "PARTIAL" }],
  ["R19", "Overload 110–150 %", "Shutdown 3.0000 s, off 1 s, hiccup", "Stage S3c", { t: "PASS", v: "PASS" }],
  ["R20", "> 150 % / short: CC", "15.48 A, shutdown 2.0000 s, hiccup", "Stage S3c", { t: "PASS", v: "PASS" }],
  ["R21", "OVP 29–33 V", "31.00 V at no load; **full load: no trip (≈ 21 V)**", "Stage S3c", { t: "PASS 0 A / GAP 10 A", v: "PARTIAL" }],
  ["R22", "OTP 95 ± 5 °C", "Not modelled", "—", { t: "NOT SIM.", v: "NOTSIM" }],
  ["R23", "Input UVP", "Not modelled (threshold [D])", "—", { t: "NOT SIM.", v: "NOTSIM" }],
  ["R24", "DC OK", "Opens 0.9004, closes 0.9199 V_set", "Stage S3c", { t: "PASS (chatter O-S3c-2)", v: "PASS" }],
  ["R25", "Transient response", "−0.69 % / +0.67 % (C_z 4.7 nF)", "Stage S3b", { t: "PARTIAL", v: "PARTIAL" }],
  ["R26", "Isolation 3 kVAC", "Not simulated", "—", { t: "OUT OF SCOPE", v: "NOTSIM" }],
  ["R27, R28T", "Temp. coeff., EMC, thermal derating", "Not simulated (THD reported)", "—", { t: "OUT OF SCOPE", v: "NOTSIM" }],
];
{
  const s = newSlide("res", "Requirement status (1/2): output and input", "Documentation/06_Test_and_Validation_Plan.md §3 (R1–R14), each row with its log file",
    "Go through the PARTIAL rows carefully: R5 fails only at no load; R6 was only run with the earlier compensator; R13 is a calculated product.");
  table(s, ["ID", "Requirement [A]", "Result", "Evidence level", "Verdict"], RQ, 0.5, 1.15, 12.4, [1.0, 3.0, 4.55, 1.85, 2.0], { fontSize: 11.5, head: ST.res.c });
}
{
  const s = newSlide("res", "Requirement status (2/2): dynamics, protections, environment", "Documentation/06_Test_and_Validation_Plan.md §3 (R15–R28), each row with its log file",
    "Key gaps to state unprompted: OVP at full load, OTP and UVP not modelled, 115 V inrush −19 %.");
  table(s, ["ID", "Requirement [A]", "Result", "Evidence level", "Verdict"], RQ2, 0.5, 1.15, 12.4, [1.0, 3.0, 4.55, 1.85, 2.0], { fontSize: 11.5, head: ST.res.c });
}
{
  const s = newSlide("res", "Scorecard: what is proven, partial, open or out of scope", "Summary of Documentation/06 §3 (R1–R28, 26 rows) — counts by verdict",
    "Use this as the one-slide summary in the interview. 14 PASS, 8 partial with a clear reason, 0 outright fails on loaded operation, 5 not simulated.");
  const all = RQ.concat(RQ2);
  const cnt = { PASS: 0, PARTIAL: 0, NOTSIM: 0 };
  all.forEach((r) => cnt[r[4].v === "GAP" ? "PARTIAL" : r[4].v]++);
  const stat = [[String(cnt.PASS), "PASS", "met, with archived log", VERD.PASS], [String(cnt.PARTIAL), "PARTIAL", "met only in part, or by an earlier variant / calculation", VERD.PARTIAL], [String(cnt.NOTSIM), "NOT SIMULATED", "out of scope or not modelled", VERD.NOTSIM]];
  stat.forEach((t, i) => {
    const x = 0.5 + i * 4.18;
    box(s, x, 1.25, 3.95, 1.9, TINT);
    s.addText(t[0], { x, y: 1.3, w: 3.95, h: 1.0, fontSize: 54, bold: true, color: t[3], align: "center", valign: "middle", margin: 0, isTextBox: true, fontFace: "Cambria" });
    s.addText([{ text: t[1], options: { fontSize: 15, bold: true, color: t[3], breakLine: true } }, { text: t[2], options: { fontSize: 12, color: MUTED } }], { x: x + 0.1, y: 2.3, w: 3.75, h: 0.8, align: "center", margin: 0, isTextBox: true });
  });
  text(s, `Counted over the ${all.length} rows of the two status slides (some rows group two requirement IDs).`, 0.5, 3.25, 12.4, 0.35, { fontSize: 11.5, color: MUTED });
  heading(s, "The partial results, and why", 0.5, 3.65, 12, INK, 15);
  text(s, bullets([
    "**R5 ripple:** PASS loaded (25–29 mV), FAIL at no load (69 mV, behavioural burst O-S3b-1)",
    "**R6, R18, R25:** verified with C_z 4.7 nF; the frozen 3.3 nF design was not re-run (crossover unchanged → expected same; inference)",
    "**R11:** 50/60 Hz only; **R15:** 115 V inrush −19 % (not tuned)",
    "**R13:** 93.73 % is a product of two measured stages [Calc]; −0.3 to −1.1 points vs 94 % typ.",
    "**R21:** OVP works at no load; at full load a feedback fault leaves ≈ 21 V without shutdown (O-S3c-1)",
  ], 13), 0.5, 4.05, 7.6, 2.85);
  box(s, 8.4, 3.75, 4.5, 3.1, "FFF6E5", "E3B341");
  text(s, "**The overall claim I can defend:** each stage was designed by calculation, verified by simulation and frozen; with the real PFC bus replayed into the LLC, the supply meets the main output, input, ripple, regulation and hold-up requirements at full load. **It is not a single integrated simulation** — that run did not converge (L-S4-1).", 8.52, 3.82, 4.28, 3.0, { fontSize: 12.5 });
}

// =====================================================================
// SECTION LIMITATIONS
// =====================================================================
divider("Limitations, assumptions and unresolved issues", "What the model does not show — stated before anyone has to ask", "lim");

{
  const s = newSlide("lim", "Model-level limitations and assumptions", "Documentation/08 §7, 09 §10, 10 §8.6 and §10.6, 11 §6.2",
    "These are structural limitations of the simulation, not bugs. The ripple result in particular under-represents HF noise because there is no 20 MHz measurement bandwidth and no PCB parasitics.");
  const cols = [
    ["Models", ["Semiconductors at 27 °C; no thermal model (no hot R_ds(on), no OTP, no derating)", "LT1248 model encrypted; no UVLO/ENABLE; its soft-start behaviour unconfirmed vs silicon [Sim-char]", "MOSFET body-diode recovery not modelled (no TT)", "PC817 has no low-frequency pole; CTR fixed (no spread)", "Inductors linear (no saturation); core loss as fixed R_par [C]"]],
    ["Behavioural parts [B]", ["LLC oscillator, gate drivers, burst logic", "Protection logic S3C_PROT, ideal comparators, ideal isolated signals", "Ideal 18 V / 12 V bias supplies (no auxiliary winding)", "Constant-power sink stands in for the LLC in S2"]],
    ["Measurement", ["Ideal wiring: no parasitic L, so sub-50 ns spikes are not hardware-like", "Ripple: 0.1 µF ∥ 47 µF termination, but no 20 MHz bandwidth limit and no PCB layout → HF noise under-represented", "EMC, isolation, temperature coefficient not simulated", "Fault timing verified on a separate timing bench (scaled switching runs)"]],
  ];
  cols.forEach((c, i) => {
    const x = 0.5 + i * 4.18;
    box(s, x, 1.25, 3.98, 0.5, ST.lim.c);
    s.addText(c[0], { x, y: 1.25, w: 3.98, h: 0.5, fontSize: 15, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
    box(s, x, 1.8, 3.98, 5.05, TINT);
    text(s, bullets(c[1], 12.5), x + 0.1, 1.9, 3.8, 4.9);
  });
}

{
  const s = newSlide("lim", "Register of open issues and deviations", "Documentation/08 §7–§8, 09 §10, 10 §8.6, §10.6, 11 §5–§6",
    "Every item here is documented in the project files with its evidence. Frozen means no further changes were made by decision, to protect traceability under the deadline.");
  table(s, ["ID", "Stage", "Issue", "Status"], [
    ["L-S4-1", "S4", "Integrated PFC + LLC netlist: ≈ 58 s/ms, 20,740 tolerance warnings, PGND excursions — did not converge practically", { t: "Unresolved", v: "FAIL" }],
    ["L-S4-3", "S4", "Hold-up below 300 V bus: LLC outside design envelope, ZVS not checked", "Stated"],
    ["S2-1", "S2", "Start-up voltage-loop wind-up (model holds V_SENSE at SS); system start-up not simulated", { t: "Frozen, open", v: "PARTIAL" }],
    ["S2-2", "S2", "Slow 115 V load-step recovery (no line feed-forward)", { t: "Frozen, open", v: "PARTIAL" }],
    ["S2-3", "S2", "443 V start-up peak on a 450 V bulk capacitor", "Recommendation"],
    ["S1", "S1", "115 V inrush −19 % vs datasheet; hot restart 147.6 A; limiter (relay) study on hold", "On hold"],
    ["O-S3b-1", "S3b", "No-load ripple 69 mV p-p (behavioural burst)", { t: "Unresolved", v: "FAIL" }],
    ["D-S3b-1", "S3b", "PM 39° at 0.1 A (criterion 45°)", "Accepted deviation"],
    ["S3b", "S3b", "C_z 3.3 nF not re-run for 28 V, load step, start-up", "Inference"],
    ["O-S3c-1", "S3c", "Feedback open at full load: ≈ 21 V, no protection acts", { t: "Open (documented)", v: "FAIL" }],
    ["O-S3c-2…5", "S3c", "DC OK chatter; hard switching after burst gaps; CC onset 16.18 A; OCP peaks 7.3–9.5 A", "Documented"],
    ["R22/R23", "—", "OTP and input UVP not modelled (no new features by decision)", "Not modelled"],
  ], 0.5, 1.15, 12.4, [1.3, 0.8, 8.0, 2.3], { fontSize: 11, head: ST.lim.c });
}

// =====================================================================
// SECTION Q&A
// =====================================================================
divider("Technical interview Q&A", "Questions a power electronics engineer is likely to ask, with short answers grounded in the results", "qa");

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
  ["Is this Mean Well's circuit?", "No. The datasheet shows only function blocks [A]; the DC-DC topology is not stated [D]. I chose a CCM boost PFC + LLC half-bridge because that combination is standard for 240 W / 94 % supplies with free-air cooling [C]."],
  ["Why a 400 V bus?", "It must exceed the highest line peak, 264·√2 = 373 V, plus ripple. 400 V leaves margin and the OVP at ≈ 427 V stays below the 450 V capacitor rating."],
  ["How does the PFC get PF ≈ 1?", "The LT1248 multiplier makes a current reference shaped like |v_in|; the fast current loop (14 kHz) forces the average inductor current to follow it. The slow voltage loop (4–10 Hz) only sets the amplitude. Result: PF 0.9932 at 230 V, 0.9993 at 115 V [Sim]."],
  ["Why is PF lower at 230 V than at 115 V?", "Same trend as the datasheet (0.94 / 0.99). At high line the current is smaller, so the X-cap reactive current and the IAC-pin dead zone near zero crossing matter relatively more; THD 5.2 % vs 2.9 % [Sim]."],
  ["How did you choose the MOSFET?", "By simulation, not by R_ds(on) alone: at 115 V the SPA11N60C3 lost 4.19 W vs 6.25 W for the lower-R_ds(on) R6020PNJ, whose larger output charge costs more switching loss [Sim, T00]."],
  ["Why NTC limiting, and what is its weakness?", "Simplest method matching 55 A cold inrush (R25 = 5 Ω). Weakness: it stays in circuit (1.24 W at 230 V) and a hot restart gives 147.6 A [Sim]. A relay bypass would fix both — study on hold."],
], "Practise these answers in your own words. Each answer cites a number from the slides.");
qa("Q&A 2/4: LLC design and ZVS", [
  ["How is the turns ratio chosen?", "For gain 1 at the nominal point: n = (V_bus/2)/(V_o + V_F) = 200/24.76 = 8.08 → n = 8, so nominal is just above resonance (M = 0.990), in the inductive region [Calc]."],
  ["What sets L_m?", "The gain needed at 300 V hold-up and at the 16 A current limit fixes L_m ≈ 270–370 µH for any L_n; ZVS alone would allow up to 2 mH. Price: 1.5 A magnetising current, ≈ 6× the ZVS need [Calc]."],
  ["How do you know you have ZVS?", "At each transition the incoming switch's V_DS was ≈ −0.7 V (body diode conducting) when its gate reached 5 V, at all 51 sweep points [Sim]. Charge needed 60 nC → 0.24 A; available ≈ 1.5 A."],
  ["How does the LLC survive 20 ms hold-up?", "Below resonance L_m joins the resonance and gain rises above 1. At 300 V and 60 kHz the open-loop output still reached 27.6 V (≥ 15 % margin) [Sim]. In S4 it held 24 V until the bus fell to 223 V."],
  ["How accurate was FHA?", "Within ±1.2 % near resonance at full load; below resonance the real gain is higher (+9.5 % at 60 kHz). No load is the least reliable prediction (rectifier capacitance) [Sim vs Calc]."],
  ["Why Schottky and not synchronous rectification?", "Simpler and approved as the first step; RB238NS100 100 V gives margin for 67 V at OVP. It costs ≈ 6.7 W at 10 A — the main reason the calculated overall η is below 94 %. SR (S3d) was not built."],
], "Be ready to sketch the LLC gain curve and point to the inductive region.");
qa("Q&A 3/4: control loop and protections", [
  ["Why type III compensation?", "The 100 Hz bus ripple (1.18 V p-p at the output open loop) must be reduced to < 50 mV: |1+T(100 Hz)| ≥ 28 dB. Type II reached only 11.8 dB with ≥ 45° PM at all points; type III reaches 28.8 dB [Calc]."],
  ["What are the phase margins?", "At 10 A: f_c 5.62 kHz, PM 84° (55° with an assumed 10 kHz opto pole). At 0.1 A only 39° — an accepted deviation (D-S3b-1): stable but under-damped at very light load [Sim]."],
  ["How is the CC limit made?", "The 3 mΩ shunt gives 46.5 mV at 15.5 A; a PI current amplifier diode-ORs onto the LT1431 cathode, so above the limit it takes over the opto current. Measured 15.48 A at 18.6 V and in a short [Sim]."],
  ["How did you simulate 3 s timers at 40 ns steps?", "Switching bench with scaled timers (labelled SCALED TEST) for the electrical behaviour, plus the identical protection subcircuit at full timescale for the timings, cross-validated to within 21 µs [Sim]."],
  ["What happens on a feedback failure?", "No load: output rises, separate OVP divider trips at 31.0 V, 1 s off, restart (hiccup). Full load: fast OCP limits first, output sits at ≈ 21 V and nothing shuts down — open issue O-S3c-1, documented."],
  ["Why does no-load ripple fail?", "The loop demands more than f_max, so the simplified behavioural burst mode starts/stops switching: 69 mV p-p. Real controllers regulate burst more finely; the burst model is not derived from a real part."],
], "If asked about the full-load OVP gap, don't defend it — explain the mechanism and the fix options.");
qa("Q&A 4/4: integration, results and method", [
  ["Did the complete system simulation pass?", "No. The integrated netlist ran at ≈ 58 s per simulated ms with 20,740 tolerance warnings (L-S4-1). I replaced it by a one-way cascade: the recorded real PFC bus drives the frozen LLC. That is validated, but it is not a simultaneous simulation."],
  ["What does the cascade miss?", "The LLC's input-current ripple acting back on the bus, dynamic PFC–LLC loop interaction, and system-level start-up, load steps and faults. Steady-state operating points match within 0.55 %."],
  ["What is the efficiency?", "Measured per stage at 230 V: front end + PFC 97.42 %, LLC 96.21 % [Sim]. Overall 93.73 % is their product [Calc]; 92.87 % including 2.3 W not simulated. Datasheet 94 % typ."],
  ["Why is hold-up 39.5 ms, not 20 ms?", "It is set by the 180 µF bulk capacitor I chose and by the LLC regulating down to a 223 V bus. Not tuned. The safe claim: at +20 ms the bus is 322.6 V and the output is still regulated."],
  ["How did you make sure the numbers are real?", "Every table is generated from LTspice logs by scripts; failed runs are kept; non-physical samples counted; netlist edits asserted and diffed; the GUI re-run of key benches matched the archived logs."],
  ["What would you do next?", "Fix PFC start-up wind-up (C_SS ≈ 10 nF or V_AOUT clamp), add an OCP-timeout protection for O-S3c-1, a realistic burst model, synchronous rectification, and investigate the integrated-run convergence."],
], "End on the next-steps answer: it shows judgement about priorities.");

// =====================================================================
// SECTION REFERENCES
// =====================================================================
divider("Project files and references", "Every path below was verified in the project folder SDR-240-24-Project/", "ref");

{
  const s = newSlide("ref", "Source documents, schematics, models and symbols", "Paths relative to the project root SDR-240-24-Project/",
    "All paths verified on disk when this deck was built.");
  table(s, ["Category", "Path"], [
    ["Task", "the task/task.txt"],
    ["Datasheet", "Datasheet/SDR-240-SPEC.pdf  (also SDR-240-SPEC (2).pdf, duplicate)"],
    ["Documentation", "Documentation/01_Project_Overview.md … 11_Project_Status_and_Next_Step.md; 00_System_Block_Diagram.svg; 02a_Derating_Curve_Extraction.md"],
    ["Key docs per stage", "08_S1_Front_End_Design_and_Results.md · 09_S2_PFC_Design_and_Results.md · 10_S3_LLC_Design.md · 11 (S4) · 06_Test_and_Validation_Plan.md §3 (R1–R28)"],
    ["Full-system schematic", "Simulation/Schematics/SDR240_full_system.asc (+ make_full_system.py, verify_full_system.py, SDR240_full_system_verify.txt)"],
    ["Stage schematics", "Simulation/Schematics/S3b_LLC_feedback_frozen.asc, S3c_LLC_protection_frozen.asc, S4_one_way_cascade_r230.asc, README.md"],
    ["S1 / S2 benches", "Simulation/S1_FrontEnd/S1_T01_Inrush.asc, S1_T02_Leakage.asc, S1_T03_SwitchOn.asc · Simulation/S2_PFC/S2_T00…T03_*.asc"],
    ["S3 benches", "Simulation/S3_LLC/S3_T04_c1…c4.asc · S3b/S3b_adopted_reference.net · S3c/c0_reg.net, e1…e4, B1/B2 nets"],
    ["Models", "Simulation/Models/SDR240_models.lib (NTC_5R subcircuit) · Simulation/S3_LLC/S3c/S3c_prot.sub (protection logic)"],
    ["Symbols", "Simulation/Models/Symbols/NTC_5R.asy · Simulation/Schematics/LT1431_8pin.asy, LT1431_sys.asy, PC817_4pin.asy, PC817_sys.asy, S3C_PROT_blk.asy, S3CPROT_sys.asy, NTC_5R.asy"],
    ["Vendor models used", "LTspice library: LT1248, LT1431, PC817, SPA11N60C3, R6020PNJ, IPB65R420CFD, RFUH10TF6S, UPSC600, RR2LAM6S, RB238NS100, 1N4148"],
  ], 0.5, 1.15, 12.4, [2.3, 10.1], { fontSize: 11, head: ST.ref.c });
}

{
  const s = newSlide("ref", "Scripts, result tables, logs and presentation assets", "Paths relative to the project root SDR-240-24-Project/",
    "Every waveform in this deck is a real LTspice GUI plot of one of the raw files listed in the slide footers.");
  table(s, ["Category", "Path"], [
    ["Calculations", "Simulation/Calculations/pfc_design.py, llc_design.py, llc_loop_design.py, llc_loop_options.py, ntc_steady_state.py"],
    ["Build / run / report", "Simulation/S1_FrontEnd/build_S1.py, run_S1.py · S2_PFC/build_S2.py, run_S2.py, report_S2.py · S3_LLC/build_S3*.py, run_S3a/b/c.py, report_S3b.py, timing_S3c.py, analyze_S3c.py · S4_System/build_S4.py, cascade_S4.py, holdup_S4.py, report_S4.py"],
    ["Tools", "Simulation/Tools/asc_builder.py, ltspice_run.py, rawstream.py, rawplot.py, proc_suspend.py"],
    ["Result tables", "Results/Tables/S1_results.md, S2_design_calculations.md, S2_results.md, S3_design_calculations.md, S3a_results.md, S3b_loop_design.md, S3b_loop_options.md, S3b_results.md, S3c_results.md, S4_results.md"],
    ["Logs", "Results/Logs/ (S1_*, S2_*, S3_*, S3c_*, S4c_*, S4h_*, incl. *_FAILED_* runs kept as evidence)"],
    ["Script plots", "Results/Waveforms/*.svg (S1 inrush, S2 steady/start-up/load steps, S3a ZVS, S3b loop gain)"],
    ["Verification", "Results/Verification/GUI_verification_20261204.md · Simulation/Verify_GUI/ (GUI re-runs, copies_sha256.txt)"],
    ["S4 data", "Simulation/S4_System/bus_r230.pwl, bus_r115.pwl, bus_r88.pwl, bus_r264.pwl, bus_h230.pwl, bus_h115.pwl, bus_ripple_decomp.txt"],
    ["Deck assets", "Presentation/assets/ltspice/fs_*.png (schematic views), wf_*.png (waveforms) · Presentation/capwin.ps1 (capture) · Presentation/deck_src/build_deck.js"],
  ], 0.5, 1.15, 12.4, [2.3, 10.1], { fontSize: 11, head: ST.ref.c });
}

{
  const s = newSlide("ref", "Waveform and screenshot provenance", "All images are PrintWindow captures of the LTspice 26.1.1 GUI (Presentation/capwin.ps1); no waveform was redrawn",
    "If asked whether a plot is real: yes — each is a GUI capture of the listed raw file.");
  table(s, ["Image", "Raw / schematic shown", "Run type"], [
    ["fs_overview, fs_stage1_crop, fs_pfc_power, fs_pfc_ctrl, fs_llc_tank, fs_tx_output, fs_llc_ctrl, fs_feedback, fs_comp_zoom, fs_protection", "Simulation/Schematics/SDR240_full_system.asc (zoomed views)", "Schematic (documentation drawing)"],
    ["wf_s1_inrush", "Simulation/Verify_GUI/S1_T01_Inrush_v.raw", "S1 T01, 4 cases"],
    ["wf_s2_230v", "Simulation/S2_PFC/S2_T01_Steady_c2.raw", "S2 T01 230 VAC"],
    ["wf_s2_startup", "Simulation/S2_PFC/S2_T02_Startup_c1.raw", "S2 T02 230 VAC (after OVP fix)"],
    ["wf_s3a_zvs, wf_s3a_deadtime", "Simulation/S3_LLC/S3_T04_c1.raw", "S3a open loop 400 V, 2.4 Ω"],
    ["wf_s3b_loadstep", "Simulation/S3_LLC/S3b/t10_step.raw", "S3b T10, C_z 4.7 nF"],
    ["wf_s3c_cc_short", "Simulation/S3_LLC/S3c/e2_ref.raw", "S3c E2, SCALED TEST 0.025"],
    ["wf_s3c_ovp_noload", "Simulation/Verify_GUI/e3a_ovp0.raw (GUI re-run of S3c/e3a_ovp0.net)", "S3c E3a, SCALED TEST 0.01"],
    ["wf_s3c_ovp_fullload", "Simulation/S3_LLC/S3c/e3b_ovp10.raw", "S3c E3b, SCALED TEST"],
    ["wf_s3c_ovp_hiccup", "Simulation/S3_LLC/S3c/B2ovp.raw", "Timing bench, TSCALE = 1"],
    ["wf_s4_r230", "Simulation/S4_System/s4c_r230.raw", "S4 cascade 230 VAC"],
    ["wf_s4_holdup230", "Simulation/S4_System/s4h_llc230.raw", "S4 hold-up 230 VAC"],
  ], 0.5, 1.15, 12.4, [4.6, 5.2, 2.6], { fontSize: 10.5, head: ST.ref.c });
}

// closing
{
  SN++;
  const s = pres.addSlide({ masterName: "DARK" });
  s.addText("Summary", { x: 0.8, y: 0.9, w: 11.5, h: 0.8, fontFace: "Cambria", fontSize: 40, bold: true, color: WHITE, margin: 0, isTextBox: true });
  const pts = [
    ["Designed", "Every stage sized by documented calculations: EMI/NTC, 700 µH / 180 µF PFC, n = 8 LLC tank, type III loop, protections"],
    ["Verified", "Stage benches S1–S3c with archived logs; frozen after review; GUI re-runs matched"],
    ["Integrated", "Real PFC bus replayed into the LLC (one-way cascade): 23.998 V, 25–29 mV ripple, ±0.005 % line regulation, 39.5 ms hold-up"],
    ["Honest", "Integrated run did not converge (L-S4-1); overall η 93.7 % is [Calc]; OVP gap at full load, no-load ripple, PFC start-up wind-up remain open"],
  ];
  pts.forEach((p, i) => {
    const y = 2.0 + i * 1.1;
    s.addText(p[0], { x: 0.8, y, w: 2.2, h: 0.85, fontSize: 18, bold: true, color: WHITE, fill: { color: [ST.s2.c, ST.s3a.c, ST.s4.c, ST.s3c.c][i] }, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(p[1], { x: 3.2, y, w: 9.3, h: 0.85, fontSize: 16, color: "DCE2EA", valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText("Thank you — questions welcome", { x: 0.8, y: 6.55, w: 11.5, h: 0.5, fontSize: 18, color: "9AA6B5", margin: 0, isTextBox: true });
}

pres.writeFile({ fileName: OUT }).then((f) => console.log("written", f, "slides:", SN));
