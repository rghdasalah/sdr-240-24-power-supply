"""Shared layout helpers for the two SDR-240-24 engineering reports.

Pure standard library. Produces HTML that Microsoft Edge (headless) prints to PDF.
Images and plots are referenced from the project folders (never copied or modified).
"""
import html
import math
import re

# ---------------------------------------------------------------- paths
# HTML files are written to Documentation/Final_Reports/_build/, so the project root is ../../../
ROOT = "../../../"
WF = ROOT + "Results/Waveforms/"
SHOT = ROOT + "Presentation/assets/ltspice/"

# ---------------------------------------------------------------- palette
NAVY = "#1F3A5F"
TEAL = "#2A7F8E"
GREY = "#5F6B76"
LIGHT = "#EEF2F6"
C_PASS, C_PART, C_FAIL, C_INC = "#2E7D32", "#A15C00", "#C62828", "#546E7A"
SERIES = ["#1F3A5F", "#2A9D8F", "#E09F3E", "#9E2A2B", "#6D597A", "#7A8B99"]

CSS = r"""
@page { size: A4; margin: 15mm 16mm 17mm 16mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: 'Segoe UI', 'Calibri', Arial, sans-serif; font-size: 9.6pt; line-height: 1.42;
       color: #1d2730; margin: 0; }
p { margin: 0 0 5pt 0; }
ul, ol { margin: 2pt 0 6pt 0; padding-left: 15pt; }
li { margin: 0 0 2.2pt 0; }
b, strong { color: #0f2236; }
code, .mono { font-family: 'Cascadia Mono', 'Consolas', monospace; font-size: 8.1pt; color: #24425f;
       word-break: break-all; }
sub, sup { font-size: 70%; line-height: 0; }
a { color: inherit; text-decoration: none; }

/* ---------- headings */
h1 { font-size: 15.5pt; color: #fff; background: #1F3A5F; margin: 0 0 9pt 0; padding: 6pt 9pt;
     border-radius: 2pt; break-after: avoid; page-break-after: avoid; break-before: page; font-weight: 600; }
h1.nobreak { break-before: auto; }
h2 { font-size: 12.2pt; color: #1F3A5F; margin: 13pt 0 5pt 0; padding-bottom: 2pt;
     border-bottom: 1.4pt solid #2A7F8E; break-after: avoid; page-break-after: avoid; font-weight: 600; }
h3 { font-size: 10.4pt; color: #2A7F8E; margin: 9pt 0 3pt 0; break-after: avoid; page-break-after: avoid; font-weight: 600; }
h4 { font-size: 9.6pt; color: #1F3A5F; margin: 6pt 0 2pt 0; break-after: avoid; page-break-after: avoid; font-weight: 600; }
.keep { break-inside: avoid; page-break-inside: avoid; }
.pb { break-before: page; }
.keep.card { break-after: avoid; page-break-after: avoid; }

/* ---------- title block */
.titleblock { border-top: 5pt solid #1F3A5F; padding-top: 10pt; margin-bottom: 10pt; }
.titleblock .proj { font-size: 10pt; color: #2A7F8E; font-weight: 600; letter-spacing: .4pt; text-transform: uppercase; }
.titleblock .t { font-size: 22pt; color: #1F3A5F; font-weight: 600; line-height: 1.15; margin: 4pt 0 4pt 0; }
.titleblock .st { font-size: 11pt; color: #44515c; }

/* ---------- tables */
table { border-collapse: collapse; width: 100%; margin: 3pt 0 8pt 0; font-size: 8.5pt; line-height: 1.3; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th { background: #1F3A5F; color: #fff; font-weight: 600; text-align: left; padding: 3pt 4.5pt; vertical-align: bottom;
     border: 0.6pt solid #1F3A5F; }
td { padding: 2.6pt 4.5pt; border: 0.6pt solid #c9d2db; vertical-align: top; }
tbody tr:nth-child(even) td { background: #f5f8fa; }
td.num, th.num { text-align: right; white-space: nowrap; }
td.c, th.c { text-align: center; }
table.kv td:first-child { width: 27%; background: #eef2f6 !important; font-weight: 600; color: #1F3A5F; }
table.compact { font-size: 8.1pt; }
table.compact td { padding: 2pt 4pt; }
tr.hl td { background: #e3f1ee !important; font-weight: 600; }
tr.sub td { background: #e9eef3 !important; font-weight: 600; color: #1F3A5F; }
.tcap { font-size: 8.2pt; color: #4a5763; margin: -5pt 0 8pt 0; font-style: italic; }

/* ---------- chips, badges */
.tag { display: inline-block; font-size: 6.9pt; font-weight: 700; letter-spacing: .3pt; padding: 0.4pt 3.2pt;
       border-radius: 2pt; border: 0.6pt solid; vertical-align: 1pt; white-space: nowrap; line-height: 1.25; }
.t-DS { color: #1F3A5F; border-color: #1F3A5F; background: #e7eef6; }
.t-EXT { color: #4b5d6b; border-color: #8a9aa8; background: #f0f3f5; }
.t-ASM { color: #8a5a00; border-color: #c9932e; background: #fff6e3; }
.t-NS { color: #6b6b6b; border-color: #a5a5a5; background: #f4f4f4; }
.t-CALC { color: #5b3f8c; border-color: #8f76bd; background: #f3eefb; }
.t-CHAR { color: #1d6f7c; border-color: #4ea3b0; background: #e6f4f6; }
.t-SIM { color: #1e6b33; border-color: #4f9a62; background: #e8f5ec; }
.t-INF { color: #9a3b1a; border-color: #cf7a59; background: #fdeee7; }
.t-BENCH { color: #444; border-color: #777; background: #ececec; }
.badge { display: inline-block; font-weight: 700; font-size: 8pt; padding: 1.5pt 6pt; border-radius: 9pt;
         border: 0.9pt solid; white-space: nowrap; letter-spacing: .2pt; }
.b-PASS { color: #1f6a24; border-color: #2E7D32; background: #e8f5e9; }
.b-PARTIAL { color: #8a4e00; border-color: #c27a14; background: #fff3df; }
.b-FAIL { color: #b01f1f; border-color: #C62828; background: #fdecea; }
.b-INC { color: #455a64; border-color: #78909c; background: #eceff1; }
.v { display: inline-block; font-size: 7.2pt; font-weight: 600; padding: 0.5pt 4pt; border-radius: 2pt; white-space: nowrap; }
.v-sim { background: #e8f5ec; color: #1e6b33; border: 0.6pt solid #4f9a62; }
.v-part { background: #fff6e3; color: #8a5a00; border: 0.6pt solid #c9932e; }
.v-calc { background: #f3eefb; color: #5b3f8c; border: 0.6pt solid #8f76bd; }
.v-ds { background: #e7eef6; color: #1F3A5F; border: 0.6pt solid #1F3A5F; }
.v-none { background: #f4f4f4; color: #666; border: 0.6pt solid #aaa; }
.v-bench { background: #ececec; color: #444; border: 0.6pt solid #777; }

/* ---------- callouts */
.box { border-left: 3.2pt solid #2A7F8E; background: #eef6f7; padding: 5pt 8pt; margin: 4pt 0 8pt 0;
       break-inside: avoid; page-break-inside: avoid; border-radius: 0 2pt 2pt 0; }
.box .bt { font-weight: 700; color: #1F3A5F; margin-bottom: 2pt; font-size: 9pt; }
.box p:last-child, .box ul:last-child { margin-bottom: 0; }
.box.warn { border-color: #c27a14; background: #fff7e8; }
.box.fail { border-color: #C62828; background: #fdf0ee; }
.box.note { border-color: #78909c; background: #f2f4f6; }
.box.key { border-color: #1F3A5F; background: #edf1f7; }
.box.inf { border-color: #cf7a59; background: #fdf3ee; }

/* ---------- equations */
.eq { font-family: 'Cambria Math', 'Cambria', 'Times New Roman', serif; font-size: 10.6pt; background: #fafbfc;
      border: 0.6pt solid #dde3e8; border-radius: 2pt; padding: 4pt 9pt; margin: 3pt 0 7pt 0; break-inside: avoid; }
.eq .r { text-align: right; font-family: 'Segoe UI', Arial, sans-serif; font-size: 7.6pt; color: #6a7782; margin-top: 1pt; }
.eq div { margin: 1.5pt 0; }

/* ---------- figures */
figure { margin: 5pt 0 9pt 0; break-inside: avoid; page-break-inside: avoid; text-align: center; }
figure img, figure svg { max-width: 100%; display: block; margin: 0 auto; }
figure.bordered img { border: 0.6pt solid #c9d2db; }
figcaption { font-size: 8.2pt; color: #3c4954; text-align: left; margin-top: 3.5pt; line-height: 1.35; }
figcaption b { color: #1F3A5F; }
figcaption .src { display: block; color: #6a7782; font-size: 7.6pt; margin-top: 1.5pt; }

/* ---------- layout */
.cols2 { display: flex; gap: 10pt; }
.cols2 > div { flex: 1 1 0; min-width: 0; }
.strip { display: flex; flex-wrap: wrap; border: 0.6pt solid #c9d2db; border-radius: 2pt; margin: 3pt 0 7pt 0;
         break-inside: avoid; }
.strip > div { flex: 1 1 0; padding: 3pt 6pt; border-right: 0.6pt solid #c9d2db; min-width: 0; }
.strip > div:last-child { border-right: none; }
.strip .k { font-size: 6.9pt; color: #6a7782; text-transform: uppercase; letter-spacing: .4pt; font-weight: 600; }
.strip .val { font-size: 8.7pt; font-weight: 600; color: #1F3A5F; }

/* ---------- test card header */
.testhead { display: flex; align-items: center; justify-content: space-between; background: #eef2f6;
            border: 0.6pt solid #c9d2db; border-left: 4pt solid #1F3A5F; padding: 4pt 8pt; margin: 4pt 0 5pt 0;
            break-after: avoid; page-break-after: avoid; break-inside: avoid; }
.testhead .id { font-family: 'Cascadia Mono', Consolas, monospace; font-weight: 700; color: #2A7F8E; font-size: 9pt; }
.testhead .nm { font-size: 11.5pt; font-weight: 600; color: #1F3A5F; }
h2.testhead { font-size: 9.6pt; border-bottom: 0.6pt solid #c9d2db; margin: 12pt 0 5pt 0; padding: 4pt 8pt; color: #1F3A5F; }
.testhead .id + span, .testhead .nm { font-weight: 600; }
.sec { font-size: 8.2pt; font-weight: 700; color: #2A7F8E; text-transform: uppercase; letter-spacing: .5pt;
       margin: 7pt 0 2pt 0; break-after: avoid; page-break-after: avoid; border-bottom: 0.5pt dotted #9fb3c2; }

/* ---------- toc */
.toc { font-size: 9.2pt; line-height: 1.36; }
.toc .l1 { display: flex; font-weight: 600; color: #1F3A5F; margin-top: 3pt; }
.toc .l2 { display: flex; padding-left: 16pt; color: #2b3a46; margin-top: 0; font-size: 8.7pt; }
.toc .tt { flex: 0 1 auto; }
.toc .dots { flex: 1 1 auto; border-bottom: 0.8pt dotted #9aa6b0; margin: 0 4pt 3.2pt 4pt; }
.toc .pg { flex: 0 0 auto; min-width: 16pt; text-align: right; }

.small { font-size: 8.3pt; color: #44515c; }
.muted { color: #6a7782; }
.nowrap { white-space: nowrap; }
.legend-grid { display: grid; grid-template-columns: auto 1fr auto 1fr; gap: 2.5pt 7pt; font-size: 8.3pt; align-items: center; }
"""

# ---------------------------------------------------------------- inline helpers
TAGS = {
    "DS": "DATASHEET", "EXT": "EXTERNAL", "ASM": "ASSUMPTION", "NS": "NOT SPECIFIED", "CALC": "CALC",
    "CHAR": "MODEL CHAR.", "SIM": "SIM", "INF": "INTERPRETATION", "BENCH": "TEST BENCH",
}


def tag(code):
    return f'<span class="tag t-{code}">{TAGS[code]}</span>'


STATUS = {"PASS": ("PASS", "&#10004; PASS"), "PARTIAL": ("PARTIAL", "&#9680; PARTIAL PASS"),
          "FAIL": ("FAIL", "&#10008; FAIL"), "INC": ("INC", "? INCONCLUSIVE")}


def badge(s):
    c, txt = STATUS[s]
    return f'<span class="badge b-{c}">{txt}</span>'


VAL = {"sim": ("v-sim", "Simulation-validated"), "part": ("v-part", "Partially validated"),
       "calc": ("v-calc", "Calculated only"), "ds": ("v-ds", "Datasheet-based"),
       "none": ("v-none", "Not validated"), "bench": ("v-bench", "Test-bench element")}


def val(k, txt=None):
    c, t = VAL[k]
    return f'<span class="v {c}">{txt or t}</span>'


def table(headers, rows, cls="", widths=None, numcols=(), ccols=(), hl_rows=(), sub_rows=()):
    out = [f'<table class="{cls}">']
    if widths:
        out.append("<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>")
    out.append("<thead><tr>" + "".join(
        f'<th class="{"num" if i in numcols else ("c" if i in ccols else "")}">{h}</th>' for i, h in enumerate(headers))
        + "</tr></thead><tbody>")
    for ri, r in enumerate(rows):
        trc = ' class="hl"' if ri in hl_rows else (' class="sub"' if ri in sub_rows else "")
        if ri in sub_rows:
            out.append(f'<tr{trc}><td colspan="{len(headers)}">{r[0]}</td></tr>')
            continue
        out.append(f"<tr{trc}>" + "".join(
            f'<td class="{"num" if i in numcols else ("c" if i in ccols else "")}">{c}</td>' for i, c in enumerate(r))
            + "</tr>")
    out.append("</tbody></table>")
    return "\n".join(out)


def kv(rows, cls="kv"):
    return table(["Item", "Detail"], rows, cls=cls).replace(
        "<thead><tr><th class=\"\">Item</th><th class=\"\">Detail</th></tr></thead>", "")


def box(body, title=None, kind=""):
    t = f'<div class="bt">{title}</div>' if title else ""
    return f'<div class="box {kind}">{t}{body}</div>'


def ul(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def eq(lines, ref=None):
    r = f'<div class="r">{ref}</div>' if ref else ""
    return '<div class="eq">' + "".join(f"<div>{l}</div>" for l in lines) + r + "</div>"


def strip(pairs):
    return '<div class="strip">' + "".join(
        f'<div><div class="k">{k}</div><div class="val">{v}</div></div>' for k, v in pairs) + "</div>"


class Figs:
    """Figure counter shared by a document."""

    def __init__(self):
        self.n = 0

    def fig(self, content, caption, src=None, width=None, bordered=False):
        self.n += 1
        if content.lstrip().startswith("<"):
            inner = content
        else:
            st = f' style="width:{width}"' if width else ""
            inner = f'<img src="{content}"{st}>'
        s = f'<span class="src">Source: {src}</span>' if src else ""
        cls = ' class="bordered"' if bordered else ""
        return f'<figure{cls}>{inner}<figcaption><b>Figure {self.n}.</b> {caption}{s}</figcaption></figure>'


# ---------------------------------------------------------------- SVG charts
def _nice_ticks(lo, hi, n=5):
    span = hi - lo
    if span <= 0:
        return [lo]
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        step = m * mag
        if span / step <= n + 0.5:
            break
    start = math.ceil(lo / step - 1e-9) * step
    ticks = []
    v = start
    while v <= hi + 1e-9:
        ticks.append(round(v, 10))
        v += step
    return ticks


def _fmt(v):
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return s


def bar_chart(cats, series, ylabel, title=None, ymin=0, ymax=None, w=640, h=250, refline=None,
              labels=True, fmt=_fmt, legend=True, unit=""):
    """series: list of (name, [values], color). refline: (value, label)."""
    ml, mr, mt, mb = 58, 14, 26 if title else 12, 46
    top_leg = (legend and len(series) > 1) or bool(refline)
    leg_y = mt + 2
    if top_leg:
        mt += 20
    pw, ph = w - ml - mr, h - mt - mb
    allv = [v for _, vs, _ in series for v in vs if v is not None]
    if ymax is None:
        ymax = max(allv + ([refline[0]] if refline else [])) * 1.15
    ticks = _nice_ticks(ymin, ymax)
    ymax = max(ymax, ticks[-1])
    Y = lambda v: mt + ph - (v - ymin) / (ymax - ymin) * ph
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
         f'font-family="Segoe UI, Arial" font-size="11">']
    if title:
        o.append(f'<text x="{ml}" y="15" font-size="12" font-weight="600" fill="{NAVY}">{title}</text>')
    for t in ticks:
        o.append(f'<line x1="{ml}" x2="{ml+pw}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="#e3e8ec"/>')
        o.append(f'<text x="{ml-6}" y="{Y(t)+4:.1f}" text-anchor="end" fill="#555">{fmt(t)}</text>')
    o.append(f'<line x1="{ml}" x2="{ml}" y1="{mt}" y2="{mt+ph}" stroke="#888"/>')
    o.append(f'<line x1="{ml}" x2="{ml+pw}" y1="{mt+ph}" y2="{mt+ph}" stroke="#888"/>')
    o.append(f'<text transform="translate(14,{mt+ph/2}) rotate(-90)" text-anchor="middle" fill="#333">{ylabel}</text>')
    ng = len(cats)
    ns = len(series)
    gw = pw / ng
    bw = min(34, gw * 0.72 / ns)
    for gi, c in enumerate(cats):
        cx = ml + gw * (gi + 0.5)
        lines = c.split("|")
        for li, ln in enumerate(lines):
            o.append(f'<text x="{cx:.1f}" y="{mt+ph+15+li*12}" text-anchor="middle" fill="#333">{ln}</text>')
        for si, (nm, vs, col) in enumerate(series):
            v = vs[gi]
            if v is None:
                continue
            x = cx - ns * bw / 2 + si * bw
            y0, y1 = Y(max(ymin, 0) if ymin <= 0 else ymin), Y(v)
            o.append(f'<rect x="{x+1:.1f}" y="{min(y0,y1):.1f}" width="{bw-2:.1f}" height="{abs(y0-y1):.1f}" fill="{col}"/>')
            if labels:
                o.append(f'<text x="{x+bw/2:.1f}" y="{y1-3:.1f}" text-anchor="middle" font-size="9.5" fill="#222">{fmt(v)}{unit}</text>')
    if refline:
        rv, rl = refline
        o.append(f'<line x1="{ml}" x2="{ml+pw}" y1="{Y(rv):.1f}" y2="{Y(rv):.1f}" stroke="{C_FAIL}" stroke-width="1.4" stroke-dasharray="6 4"/>')
    lx = ml + 4
    if legend and ns > 1:
        for nm, _, col in series:
            o.append(f'<rect x="{lx}" y="{leg_y+1}" width="10" height="10" fill="{col}"/>'
                     f'<text x="{lx+14}" y="{leg_y+10}" fill="#333" font-size="10.5">{nm}</text>')
            lx += 24 + len(nm) * 5.6
    if refline:
        o.append(f'<line x1="{lx}" x2="{lx+22}" y1="{leg_y+6}" y2="{leg_y+6}" stroke="{C_FAIL}" stroke-width="1.4" stroke-dasharray="6 4"/>'
                 f'<text x="{lx+26}" y="{leg_y+10}" fill="{C_FAIL}" font-size="10.5">{refline[1]}</text>')
    o.append("</svg>")
    return "".join(o)


def line_chart(series, xlabel, ylabel, title=None, xr=None, yr=None, w=640, h=270, markers=True,
               vlines=(), hlines=(), legend_pos="tr", xticks=None, yticks=None, notes=()):
    """series: list of (name, [(x,y)], color, dash). vlines/hlines: (value, label, color)."""
    ml, mr, mt, mb = 58, 16, 26 if title else 12, 42
    pw, ph = w - ml - mr, h - mt - mb
    xs = [p[0] for _, pts, _, _ in series for p in pts]
    ys = [p[1] for _, pts, _, _ in series for p in pts]
    x0, x1 = xr or (min(xs), max(xs))
    y0, y1 = yr or (min(ys), max(ys))
    X = lambda v: ml + (v - x0) / (x1 - x0) * pw
    Y = lambda v: mt + ph - (v - y0) / (y1 - y0) * ph
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
         f'font-family="Segoe UI, Arial" font-size="11">']
    if title:
        o.append(f'<text x="{ml}" y="15" font-size="12" font-weight="600" fill="{NAVY}">{title}</text>')
    for t in (yticks or _nice_ticks(y0, y1)):
        o.append(f'<line x1="{ml}" x2="{ml+pw}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="#e3e8ec"/>')
        o.append(f'<text x="{ml-6}" y="{Y(t)+4:.1f}" text-anchor="end" fill="#555">{_fmt(t)}</text>')
    for t in (xticks or _nice_ticks(x0, x1, 8)):
        o.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{mt}" y2="{mt+ph}" stroke="#eef1f4"/>')
        o.append(f'<text x="{X(t):.1f}" y="{mt+ph+15}" text-anchor="middle" fill="#555">{_fmt(t)}</text>')
    o.append(f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="#888"/>')
    o.append(f'<text x="{ml+pw/2}" y="{h-6}" text-anchor="middle" fill="#333">{xlabel}</text>')
    o.append(f'<text transform="translate(14,{mt+ph/2}) rotate(-90)" text-anchor="middle" fill="#333">{ylabel}</text>')
    for v, lab, col in hlines:
        o.append(f'<line x1="{ml}" x2="{ml+pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{col}" stroke-width="1.3" stroke-dasharray="6 4"/>'
                 f'<text x="{ml+pw-4}" y="{Y(v)-4:.1f}" text-anchor="end" fill="{col}" font-size="10">{lab}</text>')
    for v, lab, col in vlines:
        o.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{mt}" y2="{mt+ph}" stroke="{col}" stroke-width="1.2" stroke-dasharray="5 4"/>'
                 f'<text x="{X(v)+4:.1f}" y="{mt+12}" fill="{col}" font-size="10">{lab}</text>')
    for nm, pts, col, dash in series:
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(x):.1f},{Y(y):.1f}" for i, (x, y) in enumerate(pts))
        da = ' stroke-dasharray="6 4"' if dash else ""
        o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2"{da}/>')
        if markers:
            for x, y in pts:
                o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="2.6" fill="{col}"/>')
    for x, y, txt, col in notes:
        o.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" fill="{col}" font-size="10">{txt}</text>')
    # legend
    lx, ly = (ml + pw - 8, mt + 8) if legend_pos == "tr" else (ml + 10, mt + 8)
    if legend_pos == "bl":
        ly = mt + ph - 10 - 15 * (len(series) - 1)
    anchor = "end" if legend_pos == "tr" else "start"
    for i, (nm, _, col, dash) in enumerate(series):
        yy = ly + i * 15
        if anchor == "end":
            o.append(f'<text x="{lx-26}" y="{yy+4}" text-anchor="end" fill="#333">{nm}</text>'
                     f'<line x1="{lx-22}" x2="{lx}" y1="{yy}" y2="{yy}" stroke="{col}" stroke-width="2"{" stroke-dasharray=\"6 4\"" if dash else ""}/>')
        else:
            o.append(f'<line x1="{lx}" x2="{lx+22}" y1="{yy}" y2="{yy}" stroke="{col}" stroke-width="2"{" stroke-dasharray=\"6 4\"" if dash else ""}/>'
                     f'<text x="{lx+26}" y="{yy+4}" fill="#333">{nm}</text>')
    o.append("</svg>")
    return "".join(o)


# ---------------------------------------------------------------- document assembly
def heading_ids(body):
    """Return list of (level, id, text) for h1/h2 with ids."""
    out = []
    for m in re.finditer(r'<h([12])([^>]*)id="([^"]+)"[^>]*>(.*?)</h\1>', body, flags=re.S):
        txt = re.sub(r"<[^>]+>", "", m.group(4))
        out.append((int(m.group(1)), m.group(3), html.unescape(txt).strip()))
    return out


def toc_html(heads, pages=None):
    pages = pages or {}
    o = ['<div class="toc">']
    for lvl, hid, txt in heads:
        pg = pages.get(hid, "")
        o.append(f'<a href="#{hid}" class="l{lvl}"><span class="tt">{html.escape(txt)}</span>'
                 f'<span class="dots"></span><span class="pg">{pg}</span></a>')
    o.append("</div>")
    return "".join(o)


def page(title, body_front, body_main):
    """body_front contains the token {{TOC}}; returns full html + headings."""
    heads = heading_ids(body_main)
    return heads


def assemble(doc_title, front, main, pages=None):
    heads = heading_ids(main)
    fr = front.replace("{{TOC}}", toc_html(heads, pages))
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(doc_title)}</title>'
            f'<style>{CSS}</style></head><body>{fr}{main}</body></html>'), heads


LEGEND_EVIDENCE = f"""
<div class="legend-grid">
<span>{tag('DS')}</span><span>Value stated in the Mean Well SDR-240 datasheet</span>
<span>{tag('CALC')}</span><span>Hand or scripted design calculation (not a simulation result)</span>
<span>{tag('EXT')}</span><span>Vendor documentation or standard practice from external sources</span>
<span>{tag('CHAR')}</span><span>Measured on the LTspice device or controller model (characterisation run)</span>
<span>{tag('ASM')}</span><span>Engineering assumption or design choice made in this project</span>
<span>{tag('SIM')}</span><span>Result of an LTspice simulation of the project circuit</span>
<span>{tag('NS')}</span><span>Not specified by the datasheet; not determinable from available evidence</span>
<span>{tag('INF')}</span><span>Retrospective engineering interpretation; not a documented original rationale</span>
</div>"""
