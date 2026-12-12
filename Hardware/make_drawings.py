"""make_drawings.py - fabrication, drill and assembly drawings (PCB) + enclosure drawing (v2). Standard library only.
Inputs : Outputs/drawings/src/*.svg + drill_report.txt (kicad-cli, see make_drawings.sh), Outputs/gerbers/SDR240-pos.csv,
         BOM/SDR240_BOM.csv, FreeCAD/v2/views/*.json + enclosure_v2_report.txt (gen_enclosure_v2.py).
Outputs: Outputs/drawings/SDR240_PCB_Fab_Assembly_Drawings.pdf, FreeCAD/v2/SDR240_Enclosure_v2_Drawing.pdf
Run    : py -3.14 -I make_drawings.py   (needs node + Edge, as the report build: Documentation/Final_Reports/_build/print_pdf.mjs)
Status : ACADEMIC - NOT RELEASED FOR FABRICATION (every sheet carries the banner)."""
import csv, json, os, re, subprocess, collections, html
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DR = os.path.join(HERE, "Outputs", "drawings")
SRC = os.path.join(DR, "src")
V2 = os.path.join(HERE, "FreeCAD", "v2")
PRINT = os.path.join(ROOT, "Documentation", "Final_Reports", "_build", "print_pdf.mjs")
DATE = "2026-12-09"

CSS = """@page { size: A3 landscape; margin: 8mm 8mm 12mm 8mm; }
body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; color: #111; }
.sheet { width: 404mm; height: 274mm; border: 0.6mm solid #111; position: relative; page-break-after: always; box-sizing: border-box; }
.sheet:last-child { page-break-after: auto; }
.banner { position: absolute; top: 3mm; left: 3mm; right: 3mm; background: #b3261e; color: #fff; font-weight: 700;
  font-size: 13pt; text-align: center; padding: 1.5mm; letter-spacing: 0.5px; }
.title { position: absolute; right: 3mm; bottom: 3mm; width: 150mm; border: 0.4mm solid #111; font-size: 8.5pt; border-collapse: collapse; }
.title td { border: 0.25mm solid #111; padding: 1mm 1.5mm; vertical-align: top; }
.title .big { font-size: 12pt; font-weight: 700; }
.area { position: absolute; top: 16mm; left: 5mm; }
.notes { position: absolute; font-size: 8.6pt; line-height: 1.35; }
.notes h3 { font-size: 10pt; margin: 0 0 1.5mm 0; }
.notes ol, .notes ul { margin: 0; padding-left: 5mm; }
table.t { border-collapse: collapse; font-size: 8.4pt; }
table.t td, table.t th { border: 0.25mm solid #555; padding: 0.6mm 1.6mm; }
table.t th { background: #eee; }
.cap { font-size: 9pt; font-weight: 600; margin: 1mm 0; }
"""


def title_block(dwg, title, sheet, nsheets, scale):
    return f"""<table class="title">
<tr><td colspan="3" class="big">{html.escape(title)}</td></tr>
<tr><td>Project: SDR240-type 24 V / 10 A PFC + LLC supply (academic)</td><td>Drawing no. {dwg}</td><td>Rev A</td></tr>
<tr><td>Source: Hardware/KiCad/SDR240 (generated from Hardware/parts.py)</td><td>Date {DATE}</td><td>Sheet {sheet} / {nsheets}</td></tr>
<tr><td colspan="2">Status: ACADEMIC - NOT RELEASED FOR FABRICATION OR OPERATION</td><td>Scale {scale}</td></tr></table>"""


BANNER = '<div class="banner">ACADEMIC DESIGN &mdash; NOT RELEASED FOR FABRICATION, ASSEMBLY OR OPERATION &mdash; open items: see notes</div>'


def svg_img(rel, w_mm):
    return f'<img src="{rel}" style="width:{w_mm}mm; display:block; border:0.2mm solid #ccc;">'


def drill_table():
    t = open(os.path.join(SRC, "drill_report.txt"), encoding="utf-8").read()
    rows = re.findall(r"(T\d+)\s+([\d.]+)mm\s+[\d.]+\"\s+\((\d+) holes?\)", t)
    npth = re.search(r"unplated through holes:.*?(T\d+)\s+([\d.]+)mm\s+[\d.]+\"\s+\((\d+) hole", t, re.S)
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>PTH</td></tr>" for a, b, c in rows
                   if not (npth and a == npth.group(1)))
    if npth:
        body += f"<tr><td>{npth.group(1)}</td><td>{npth.group(2)}</td><td>{npth.group(3)}</td><td>NPTH</td></tr>"
    tot = sum(int(c) for _, _, c in rows)
    return f'<table class="t"><tr><th>Tool</th><th>Finished hole &Oslash; (mm)</th><th>Qty</th><th>Type</th></tr>{body}' \
           f'<tr><th colspan="2">Total</th><th>{tot}</th><th></th></tr></table>'


def outline_with_dims(w_draw):
    """board outline (Edge.Cuts SVG, mm units) with overall dimensions drawn in the same coordinates."""
    svg = open(os.path.join(SRC, "outline.svg"), encoding="utf-8").read()
    W, H = [float(x) for x in re.search(r'viewBox="0\.0000 0\.0000 ([\d.]+) ([\d.]+)"', svg).groups()]
    inner = svg[svg.index(">", svg.index("<svg")) + 1: svg.rindex("</svg>")]
    inner = re.sub(r"<title>.*?</title>|<desc>.*?</desc>", "", inner, flags=re.S)
    m = 22
    dim = f"""<g stroke="#1a4f9c" stroke-width="0.25" fill="none">
<line x1="0" y1="{H + 4}" x2="0" y2="{H + 14}"/><line x1="{W}" y1="{H + 4}" x2="{W}" y2="{H + 14}"/>
<line x1="0" y1="{H + 11}" x2="{W}" y2="{H + 11}" marker-start="url(#a)" marker-end="url(#a)"/>
<line x1="{W + 4}" y1="0" x2="{W + 14}" y2="0"/><line x1="{W + 4}" y1="{H}" x2="{W + 14}" y2="{H}"/>
<line x1="{W + 11}" y1="0" x2="{W + 11}" y2="{H}" marker-start="url(#a)" marker-end="url(#a)"/></g>
<g fill="#1a4f9c" font-size="4.2" font-family="Arial"><text x="{W / 2}" y="{H + 9.5}" text-anchor="middle">{W:.1f} &#177;0.2</text>
<text x="{W + 9.5}" y="{H / 2}" text-anchor="middle" transform="rotate(-90 {W + 9.5} {H / 2})">{H:.1f} &#177;0.2</text>
<text x="-3" y="-3" font-size="3.2">origin (0,0) = KiCad board origin, top-left; all parts on the TOP side</text></g>"""
    defs = '<defs><marker id="a" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L6,3 L0,6 z" fill="#1a4f9c"/></marker></defs>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -8 {W + m + 8} {H + m + 8}" style="width:{w_draw}mm">'
            f'{defs}<g transform="translate(0,0)">{inner}</g>{dim}</svg>')


def pcb_pdf():
    bom = list(csv.DictReader(open(os.path.join(HERE, "BOM", "SDR240_BOM.csv"), encoding="utf-8")))
    nparts = sum(int(r["Qty"]) for r in bom)
    pos = list(csv.DictReader(open(os.path.join(HERE, "Outputs", "gerbers", "SDR240-pos.csv"), encoding="utf-8")))
    tht_pk = ("TO-220", "Radial", "Terminal", "Fuse", "GBU", "DIP", "Toroid", "PQ", "EE16", "CMC", "Drum", "Rect_L", "PinHeader", "Potentiometer", "P5.0", "P7.5", "P10")
    tht = [p for p in pos if any(k in p["Package"] for k in tht_pk)]
    nck = open(os.path.join(HERE, "Outputs", "pcb", "necked_tracks.txt"), encoding="utf-8").read().strip().splitlines()
    sheets = []
    # ---- sheet 1: fabrication drawing
    s = BANNER + f'<div class="area"><div class="cap">Board outline and overall dimensions (Edge.Cuts), mm</div>{outline_with_dims(255)}</div>'
    s += f"""<div class="notes" style="left:272mm; top:16mm; width:128mm;"><h3>Fabrication notes</h3><ol>
<li>Material FR-4, Tg &ge; 150 &deg;C, UL 94 V-0. Finished thickness 1.6 mm &plusmn;10 %.</li>
<li>2 copper layers, <b>2 oz (70 &micro;m) finished copper</b> both sides (10 A output path, doc 16 &sect;4.2).</li>
<li>Solder mask both sides (green), white legend top side only. Finish: lead-free HASL or ENIG.</li>
<li>Min. track / space per design: 0.3 / 0.25 mm (default class); HV nets 1.5 / 1.0 mm (conformal coating assumed).</li>
<li>Smallest finished hole 0.4 mm (vias). 266 plated + 1 non-plated holes (sheet 2).</li>
<li>Quality: IPC-6012 Class 2, IPC-A-600 Class 2, 100 % electrical test against the IPC-D-356 netlist.</li>
<li>Primary/secondary isolation barrier: 5 mm keep-out, no copper (doc 16 &sect;4.1). Do not add copper or vias in it.</li>
<li>Data set (Gerber X2 + Excellon): Hardware/Outputs/SDR240_gerbers.zip &mdash; F/B_Cu, F/B_Mask, F/B_Paste, F_Silkscreen,
Edge_Cuts, SDR240.drl, job file SDR240-job.gbrjob.</li></ol>
<h3 style="margin-top:3mm">Stack-up</h3>
<table class="t"><tr><th>Layer</th><th>Material</th><th>Thickness</th></tr>
<tr><td>Top mask / legend</td><td>LPI mask, white legend</td><td>~0.02 mm</td></tr>
<tr><td>L1 F.Cu</td><td>Copper 2 oz</td><td>0.070 mm</td></tr>
<tr><td>Core</td><td>FR-4</td><td>~1.46 mm</td></tr>
<tr><td>L2 B.Cu</td><td>Copper 2 oz</td><td>0.070 mm</td></tr>
<tr><td>Bottom mask</td><td>LPI mask</td><td>~0.02 mm</td></tr></table>
<h3 style="margin-top:3mm;color:#b3261e">Not released &mdash; open items (doc 16 &sect;7, final report)</h3><ul>
<li>{len(nck)} power nets contain 0.15 mm autorouter (&ldquo;necked&rdquo;) segments &rarr; 138 DRC track-width errors; must be re-routed with copper pours.</li>
<li>Creepage / clearance to IEC 62368-1 (reinforced) not verified; Q1 TO-220F pin pitch below the HV class.</li>
<li>Custom magnetics footprints are placeholders (pin positions approximate).</li></ul></div>"""
    s += title_block("SDR240-FAB-001", "PCB FABRICATION DRAWING", 1, 4, "~1:1.2 on A3, dimensions govern")
    sheets.append(s)
    # ---- sheet 2: drill drawing
    s = BANNER + f'<div class="area"><div class="cap">Drill map (kicad-cli), symbols per tool &mdash; see table</div>{svg_img("src/SDR240-drl_map.svg", 290)}</div>'
    s += f'<div class="notes" style="left:300mm; top:16mm; width:100mm;"><h3>Drill table</h3>{drill_table()}' \
         '<p>Sizes are finished hole diameters. Plating 25 &micro;m min. in holes. NPTH merged into SDR240.drl ' \
         '(tool flagged NPTH). Excellon, metric, decimal format, absolute origin = board origin.</p></div>'
    s += title_block("SDR240-FAB-002", "PCB DRILL DRAWING", 2, 4, "fit to sheet")
    sheets.append(s)
    # ---- sheet 3: assembly drawing (F.Fab with references)
    s = BANNER + f'<div class="area"><div class="cap">Assembly drawing, TOP side (F.Fab: bodies, pads, reference designators)</div>{svg_img("src/assembly_top_fab.svg", 392)}</div>'
    s += f"""<div class="notes" style="left:6mm; top:168mm; width:240mm;"><h3>Assembly notes</h3><ol>
<li>All {len(pos)} parts are on the TOP side (about {len(pos) - len(tht)} SMD and {len(tht)} through-hole, by package type). Placement data: Hardware/Outputs/gerbers/SDR240-pos.csv (mm, top).</li>
<li>Parts list: Hardware/BOM/SDR240_BOM.csv ({len(bom)} lines, {nparts} parts; 16 parts are hardware additions not simulated).</li>
<li>Sequence: solder paste + reflow (SMD) &rarr; THT (selective / hand solder) &rarr; magnetics &rarr; heatsink HS1 (Q1, D1) with insulating pad and clip.</li>
<li>Trim THT leads to &le; 2.5 mm (enclosure under-board space 8 mm; BR1, Q1, D1, RV1 models show untrimmed leads).</li>
<li>Polarised parts: electrolytics, diodes, bridge, optocouplers (pin 1 marks on F.Fab/silk). Check C1 (450 V) polarity before power-up.</li>
<li>Conformal coating (acrylic, IPC-CC-830) both sides after test; mask J1, J2, J3, RV1, TS1, F1.</li>
<li>Custom magnetics T1, T2, L1, L2, L3, LCM1: winding/insulation not designed (doc 16 &sect;7) &mdash; fit only.</li></ol></div>"""
    s += title_block("SDR240-ASM-001", "PCB ASSEMBLY DRAWING - TOP", 3, 4, "fit to sheet")
    sheets.append(s)
    # ---- sheet 4: silkscreen view + key parts
    key = [r for r in bom if r["References"].split()[0].rstrip(",") in ("BR1", "C1", "Q1", "D1", "T1", "L2", "J1", "J2", "J3", "F1")
           or any(k in r["Part"] for k in ("L6599", "LT1248", "PC817"))]
    rows = "".join(f"<tr><td>{html.escape(r['References'])}</td><td>{html.escape(r['Value'])}</td><td>{html.escape(r['Part'][:60])}</td></tr>" for r in key[:16])
    s = BANNER + f'<div class="area"><div class="cap">Legend (silkscreen) view, TOP</div>{svg_img("src/assembly_top_silk.svg", 300)}</div>'
    s += f'<div class="notes" style="left:310mm; top:16mm; width:92mm;"><h3>Key parts (from the BOM)</h3><table class="t"><tr><th>Ref</th><th>Value</th><th>Part</th></tr>{rows}</table>' \
         '<h3 style="margin-top:3mm">Inspection</h3><ol><li>IPC-A-610 Class 2.</li><li>Before power-up: insulation check primary&ndash;secondary ' \
         '(not specified here: safety test plan is future work), visual check of the barrier, polarity of C1.</li>' \
         '<li>Bring-up per final report, hardware test plan (current-limited source).</li></ol></div>'
    s += title_block("SDR240-ASM-002", "PCB ASSEMBLY - LEGEND VIEW AND KEY PARTS", 4, 4, "fit to sheet")
    sheets.append(s)
    return render(sheets, os.path.join(DR, "_drawings_pcb.html"), os.path.join(DR, "SDR240_PCB_Fab_Assembly_Drawings.pdf"),
                  "SDR240 PCB fabrication and assembly drawings - academic, not released for fabrication")


ROT = {"front_closed": "front", "front_open": "front", "side": "side"}


def view_svg(name, w_mm, dims_txt=None):
    polys = json.load(open(os.path.join(V2, "views", name + ".json")))
    r = ROT.get(name)
    if r == "front":     # projection frame (Z, X): seen from the front, right = -X, up = Z
        polys = [[(-q[1], q[0]) for q in pl] for pl in polys]
    elif r == "side":    # projection frame (Z, depth): horizontal = depth, up = Z
        polys = [[(q[1], q[0]) for q in pl] for pl in polys]
    xs = [p[0] for pl in polys for p in pl]; ys = [p[1] for pl in polys for p in pl]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    W, H = x1 - x0, y1 - y0
    pad = 16
    paths = "".join("<polyline points='" + " ".join(f"{p[0] - x0:.2f},{y1 - p[1]:.2f}" for p in pl) + "'/>" for pl in polys)
    dim = ""
    if dims_txt:
        dim = f"""<g stroke="#1a4f9c" stroke-width="0.3" fill="none"><line x1="0" y1="{H + 8}" x2="{W}" y2="{H + 8}"/>
<line x1="0" y1="{H + 3}" x2="0" y2="{H + 11}"/><line x1="{W}" y1="{H + 3}" x2="{W}" y2="{H + 11}"/>
<line x1="{W + 8}" y1="0" x2="{W + 8}" y2="{H}"/><line x1="{W + 3}" y1="0" x2="{W + 11}" y2="0"/><line x1="{W + 3}" y1="{H}" x2="{W + 11}" y2="{H}"/></g>
<g fill="#1a4f9c" font-size="{max(max(W, H) / 45, 4.5):.1f}" font-family="Arial"><text x="{W / 2}" y="{H + 14}" text-anchor="middle">{W:.1f}</text>
<text x="{W + 14}" y="{H / 2}" text-anchor="middle" transform="rotate(-90 {W + 14} {H / 2})">{H:.1f}</text></g>"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {W + pad + 8} {H + pad + 8}" style="width:{w_mm}mm">'
            f'<g stroke="#111" stroke-width="{max(W, H) / 900:.2f}" fill="none">{paths}</g>{dim}</svg>')


def enclosure_pdf():
    d = json.load(open(os.path.join(V2, "views", "dims.json")))
    rep = open(os.path.join(V2, "enclosure_v2_report.txt"), encoding="utf-8").read()
    s = BANNER.replace("open items: see notes", "academic enclosure concept") + \
        '<div class="area" style="display:grid;grid-template-columns:auto auto;gap:4mm 8mm">' \
        f'<div><div class="cap">Front view, cover fitted (terminal windows J1, J2, J3; RV1 adjust hole; vents)</div>{view_svg("front_closed", 205, True)}</div>' \
        f'<div><div class="cap">Side view (DIN clips on the back)</div>{view_svg("side", 70, True)}</div>' \
        f'<div><div class="cap">Top view (outlet vents)</div>{view_svg("top", 205, True)}</div>' \
        f'<div><div class="cap">Isometric, cover fitted</div>{view_svg("iso_closed", 105)}</div></div>'
    s += f"""<div class="notes" style="left:6mm; top:203mm; width:240mm;"><h3>Enclosure notes (our own design, v2)</h3><ol>
<li>Outer size {d['L']:.1f} x {d['H']:.1f} x {d['D']:.1f} mm (L along the rail x H x depth) + {d['clips']} mm DIN clips. Dimensions in mm, general tolerance ISO 2768-m.</li>
<li>Material PC/ABS, UL 94 V-0, 2.5 mm walls; base + snap-on cover (6 hooks), no screws.</li>
<li>Mounting: two TS-35 DIN-rail clips; unit mounted with the long side horizontal (bottom vents = inlet, top vents = outlet).</li>
<li>PCB held by its edges: ledges under both long edges (8 mm under-board space) + 8 snap tabs above the edge (board has no mounting holes).</li>
<li>Vents 2 x 40 mm slots: bottom 3600 mm&sup2;, top 3600 mm&sup2;, front slots over the power stages. ~16 W loss; thermal performance not verified.</li>
<li>Fit check (FreeCAD): all parts inside, 0 interferences, 15 mm clearance to the cover; magnetics/heatsinks as placeholder volumes.</li></ol>
<p style="font-size:7.5pt;color:#444">Files: Hardware/FreeCAD/v2/SDR240_enclosure_v2.FCStd (editable), *_base.step, *_cover.step, SDR240_assembly_v2.step; generator gen_enclosure_v2.py.</p></div>"""
    s += title_block("SDR240-MEC-001", "ENCLOSURE v2 - GENERAL ARRANGEMENT", 1, 2, "fit to sheet").replace("Source: Hardware/KiCad/SDR240 (generated from Hardware/parts.py)", "Source: Hardware/FreeCAD/v2/gen_enclosure_v2.py")
    s2 = BANNER.replace("open items: see notes", "academic enclosure concept") + \
        f'<div class="area"><div class="cap">Front view, cover removed: board on its ledges, placeholder volumes for magnetics and HS1</div>{view_svg("front_open", 285, True)}' \
        f'<div class="cap" style="margin-top:3mm">Isometric, cover removed</div>{view_svg("iso_open", 145)}</div>' \
        f'<div class="notes" style="left:165mm; top:150mm; width:235mm;"><h3>Fit-check report (gen_enclosure_v2.py)</h3><pre style="white-space:pre-wrap;font-size:7.4pt">{html.escape(chr(10).join(l for l in rep.splitlines() if not l.startswith("view ")))}</pre></div>'
    s2 += title_block("SDR240-MEC-002", "ENCLOSURE v2 - INTERNAL ARRANGEMENT", 2, 2, "fit to sheet").replace("Source: Hardware/KiCad/SDR240 (generated from Hardware/parts.py)", "Source: Hardware/FreeCAD/v2/gen_enclosure_v2.py")
    return render([s, s2], os.path.join(V2, "_drawing_enclosure.html"), os.path.join(V2, "SDR240_Enclosure_v2_Drawing.pdf"),
                  "SDR240 enclosure v2 drawing - academic concept")


def render(sheets, html_path, pdf, footer):
    doc = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>" + \
          "".join(f'<div class="sheet">{s}</div>' for s in sheets) + "</body></html>"
    open(html_path, "w", encoding="utf-8").write(doc)
    r = subprocess.run(["node", PRINT, html_path, pdf, footer], capture_output=True, text=True)
    print(pdf, r.returncode, r.stdout[-200:], r.stderr[-300:])
    return pdf


if __name__ == "__main__":
    pcb_pdf()
    enclosure_pdf()
