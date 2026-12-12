// deck_lib.js - shared helpers for the Phase 2 final presentation (pptxgenjs, LAYOUT_WIDE 13.333 x 7.5 in)
const fs = require("fs");
const path = require("path");
const ROOT = path.resolve(__dirname, "..");            // Phase_2_Final_Presentation
const FIG = (sec, f) => path.join(ROOT, "Figures", sec, f);
const USED = [];                                          // [slideNo, file, classification]

const COL = {
  ink: "1D2733", muted: "556170", faint: "8792A1", rule: "D6DBE2", tint: "F2F4F7", white: "FFFFFF",
  teal: "0E5C6B", teal2: "DCEDEF", amber: "D98A1F", amber2: "FBEFDC", red: "B03A2E", red2: "F8E3E0",
  green: "2E7D4F", green2: "E1F1E7", blue: "1F5FAA", blue2: "E2ECF8", violet: "6B4A9B", violet2: "ECE6F5", grey2: "E9ECF0",
};
// classification -> pill colour
const CLS = {
  "Actual Project Schematic": COL.teal,
  "Actual LTspice Schematic (wired demo copy)": COL.teal,
  "Actual LTspice Simulation Result": COL.green,
  "Actual LTspice Simulation Result (re-plotted from RAW)": COL.green,
  "Simplified Conceptual Illustration": COL.amber,
  "Illustrative Waveform — Not Measured Data": COL.amber,
  "Actual PCB Design": COL.violet,
  "Project 3D Render": COL.violet,
  "Actual Manufacturing Drawing": COL.violet,
  "Mechanical Design Model": COL.blue,
  "Actual Mechanical Drawing": COL.blue,
  "Application Icon (installed software)": COL.faint,
};

function pngSize(file) {
  const b = fs.readFileSync(file);
  if (b.readUInt32BE(0) !== 0x89504e47) throw new Error("not png " + file);
  return [b.readUInt32BE(16), b.readUInt32BE(20)];
}

function mk(pres) {
  let n = 0;
  const api = {};
  api.COL = COL;
  api.newSlide = (title, opts = {}) => {
    const s = pres.addSlide({ masterName: opts.dark ? "DARK" : "MAIN", sectionTitle: api.section });
    n += 1; s._no = n;
    if (title) s.addText(title, { x: 0.5, y: 0.28, w: 12.33, h: 0.72, fontFace: "Cambria", fontSize: 26, bold: true,
      color: opts.dark ? COL.white : COL.ink, valign: "middle", margin: 0, isTextBox: true, objectName: "Title" });
    if (opts.kicker) s.addText(opts.kicker.toUpperCase(), { x: 0.5, y: 0.06, w: 9, h: 0.26, fontSize: 10.5, bold: true,
      color: opts.dark ? "9FC9D0" : COL.teal, charSpacing: 1.5, margin: 0, isTextBox: true });
    if (opts.src) s.addText("Source: " + opts.src, { x: 0.5, y: 7.04, w: 11.6, h: 0.3, fontSize: 9.5, color: COL.faint,
      margin: 0, isTextBox: true, objectName: "Source" });
    if (opts.notes) s.addNotes(opts.notes);
    return s;
  };
  api.count = () => n;
  // text with **bold** spans; arrays become bullet paragraphs
  api.runs = (str, base = {}) => {
    const out = []; const re = /\*\*([^*]+)\*\*/g; let last = 0, m;
    while ((m = re.exec(str))) {
      if (m.index > last) out.push({ text: str.slice(last, m.index), options: { ...base } });
      out.push({ text: m[1], options: { ...base, bold: true } }); last = m.index + m[0].length;
    }
    if (last < str.length) out.push({ text: str.slice(last), options: { ...base } });
    return out;
  };
  api.text = (s, content, x, y, w, h, o = {}) => {
    const fs_ = o.fontSize || 15; const color = o.color || COL.ink;
    let body;
    if (Array.isArray(content)) {
      body = [];
      content.forEach((line, i) => {
        const r = api.runs(line, { fontSize: fs_, color });
        r.forEach((q, j) => { if (j === 0) q.options = { ...q.options, bullet: o.bullet === false ? false : { indent: 14 }, paraSpaceAfter: o.gap ?? 5 }; });
        if (i < content.length - 1) r[r.length - 1].options.breakLine = true;
        body.push(...r);
      });
    } else body = api.runs(content, { fontSize: fs_, color });
    s.addText(body, { x, y, w, h, valign: o.valign || "top", margin: o.margin ?? 0.04, align: o.align || "left",
      fontFace: o.fontFace || "Calibri", isTextBox: true, fill: o.fill ? { color: o.fill } : undefined, objectName: o.name });
  };
  api.box = (s, x, y, w, h, fill, line, o = {}) => s.addShape(o.round === false ? pres.shapes.RECTANGLE : pres.shapes.ROUNDED_RECTANGLE,
    { x, y, w, h, fill: { color: fill }, line: line ? { color: line, width: o.lw || 1 } : { type: "none" }, rectRadius: o.r ?? 0.06 });
  // block with a heading and body text (used for flow diagrams)
  api.block = (s, x, y, w, h, head, body, fill, line, o = {}) => {
    api.box(s, x, y, w, h, fill, line, o);
    const hs = o.hs || 13.5, bs = o.bs || 12;
    const r = [{ text: head, options: { bold: true, fontSize: hs, color: o.hc || COL.ink, breakLine: !!body } }];
    if (body) r.push(...api.runs(body, { fontSize: bs, color: o.bc || COL.ink }));
    s.addText(r, { x: x + 0.05, y: y + 0.03, w: w - 0.1, h: h - 0.06, align: o.align || "center", valign: "middle", margin: 0.03, isTextBox: true });
  };
  api.arrow = (s, x1, y1, x2, y2, color = COL.muted, o = {}) => {
    const flipH = x2 < x1, flipV = y2 < y1;
    s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.max(Math.abs(x2 - x1), 0.001), h: Math.max(Math.abs(y2 - y1), 0.001),
      flipH, flipV, line: { color, width: o.w || 1.75, endArrowType: o.noHead ? undefined : "triangle", dashType: o.dash } });
    if (o.label) s.addText(o.label, { x: (x1 + x2) / 2 - 0.9 + (o.lx || 0), y: (y1 + y2) / 2 - 0.32 + (o.ly || 0), w: 1.8, h: 0.28, fontSize: o.ls || 11,
      color: o.lc || COL.muted, align: "center", margin: 0, isTextBox: true });
  };
  // image fitted into a box (keeps aspect), with classification pill + caption underneath
  api.fig = (s, file, x, y, w, h, cls, caption, o = {}) => {
    const [pw, ph] = pngSize(file); const capH = caption ? (o.capH || 0.36) : 0; const pillH = 0.26;
    const bh = h - pillH - capH - 0.06; let iw = w, ih = w * ph / pw;
    if (ih > bh) { ih = bh; iw = bh * pw / ph; }
    const ix = o.align === "left" ? x : x + (w - iw) / 2;
    s.addImage({ path: file, x: ix, y, w: iw, h: ih, altText: (cls + ": " + (caption || path.basename(file))).slice(0, 250) });
    if (o.border) s.addShape(pres.shapes.RECTANGLE, { x: ix, y, w: iw, h: ih, fill: { type: "none" }, line: { color: COL.rule, width: 0.75 } });
    const py = y + ih + 0.06;
    const pc = CLS[cls] || COL.faint; const pw2 = Math.min(0.066 * cls.length + 0.24, w);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: ix, y: py, w: pw2, h: pillH, fill: { color: pc }, line: { type: "none" }, rectRadius: 0.06 });
    s.addText(cls.toUpperCase(), { x: ix, y: py, w: pw2, h: pillH, fontSize: 9, bold: true, color: COL.white, align: "center", valign: "middle", margin: 0, isTextBox: true });
    const avail = iw - pw2 - 0.12;
    if (caption && avail >= 2.8) s.addText(caption, { x: ix + pw2 + 0.12, y: py - 0.02, w: avail, h: Math.max(capH, pillH + 0.04),
      fontSize: o.capSize || 11, color: COL.muted, valign: "top", margin: 0, isTextBox: true });
    else if (caption) s.addText(caption, { x: ix, y: py + pillH + 0.03, w: Math.max(iw, 2.0), h: Math.max(capH - 0.03, 0.25),
      fontSize: o.capSize || 11, color: COL.muted, valign: "top", margin: 0, isTextBox: true });
    USED.push([s._no, path.relative(ROOT, file).replace(/\\/g, "/"), cls]);
    return { x: ix, y, w: iw, h: ih };
  };
  // table: header row + body rows; cells may be strings or {t, c (text colour), f (fill), b (bold)}
  api.table = (s, head, rows, x, y, w, colW, o = {}) => {
    const fsz = o.fontSize || 12.5;
    const H = head.map((t) => ({ text: t, options: { bold: true, color: COL.white, fill: { color: o.head || COL.teal }, fontSize: fsz, valign: "middle" } }));
    const B = rows.map((r, i) => r.map((c) => {
      const cc = typeof c === "object" ? c : { t: c };
      return { text: api.runs(String(cc.t), { fontSize: fsz, color: cc.c || COL.ink, bold: !!cc.b }),
        options: { fill: { color: cc.f || (i % 2 ? COL.tint : COL.white) }, valign: "middle" } };
    }));
    s.addTable([H, ...B], { x, y, w, colW, border: { type: "solid", color: COL.rule, pt: 0.75 }, fontFace: "Calibri",
      margin: [0.04, 0.07, 0.04, 0.07], rowH: o.rowH || 0.3, autoPage: false });
  };
  api.stat = (s, x, y, w, val, unit, label, color = COL.teal, o = {}) => {
    api.box(s, x, y, w, o.h || 1.25, o.fill || COL.tint, null);
    s.addText([{ text: val, options: { fontSize: o.vs || 30, bold: true, color } }, { text: unit ? " " + unit : "", options: { fontSize: (o.vs || 30) * 0.55, bold: true, color } }],
      { x: x + 0.1, y: y + 0.08, w: w - 0.2, h: 0.62, margin: 0, valign: "middle", fontFace: "Calibri", isTextBox: true });
    s.addText(label, { x: x + 0.1, y: y + 0.7, w: w - 0.2, h: (o.h || 1.25) - 0.76, fontSize: o.ls || 12, color: COL.muted, margin: 0, valign: "top", isTextBox: true });
  };
  api.tag = (s, x, y, txt, color, o = {}) => {
    const w = o.w || 0.066 * txt.length + 0.24;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: o.h || 0.28, fill: { color }, line: { type: "none" }, rectRadius: 0.06 });
    s.addText(txt, { x, y, w, h: o.h || 0.28, fontSize: o.fs || 10, bold: true, color: COL.white, align: "center", valign: "middle", margin: 0, isTextBox: true });
    return w;
  };
  api.icon = (s, file, x, y, sz) => { s.addImage({ path: file, x, y, w: sz, h: sz, altText: "Application icon: " + path.basename(file, ".png") }); USED.push([s._no, path.relative(ROOT, file).replace(/\\/g, "/"), "Application Icon (installed software)"]); };
  return api;
}
module.exports = { mk, FIG, ROOT, USED, COL, pngSize };
