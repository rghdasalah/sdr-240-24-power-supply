"""
render_svg.py - draws SDR240_Final_Integrated_System.asc to SVG from the file's own geometry (WIRE/FLAG/SYMBOL/TEXT/LINE
cards) and the LTspice symbol files it references (LINE/RECTANGLE/CIRCLE/ARC/PIN/WINDOW cards), then rasterises the
SVG with headless Microsoft Edge into high-resolution PNGs (overview + sections) in ../images/.
It is a viewer for documentation only: the .asc is not modified, and the authoritative view is LTspice itself
(images/SDR240_overview_LTspice_window.png is a direct LTspice capture for comparison).
Run: py -3.14 -I render_svg.py
"""
import os, re, math, subprocess, html

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.abspath(os.path.join(HERE, ".."))
ASC = os.path.join(OUTDIR, "SDR240_Final_Integrated_System.asc")
IMG = os.path.join(OUTDIR, "images")
SYMDIRS = [OUTDIR, r"C:\Users\pc\AppData\Local\LTspice\lib\sym"]
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FONT = {0: 10, 1: 11, 2: 15, 3: 22, 4: 30, 5: 38, 6: 46, 7: 54}
C_WIRE, C_SYM, C_TXT, C_DIR, C_FLAG, C_NOTE = "#1d3fb8", "#7a1010", "#222", "#00307a", "#0a6a0a", "#444"

ROT = {"R0": (1, 0, 0, 1), "R90": (0, -1, 1, 0), "R180": (-1, 0, 0, -1), "R270": (0, 1, -1, 0),
       "M0": (-1, 0, 0, 1), "M90": (0, 1, 1, 0), "M180": (1, 0, 0, -1), "M270": (0, -1, -1, 0)}
# (a, b, c, d): x' = a*px + b*py ; y' = c*px + d*py  - same table as the generator (R90 -> (-py, px))


def tf(rot, px, py):
    a, b, c, d = ROT[rot]
    return a * px + b * py, c * px + d * py


_symcache = {}


def load_sym(name):
    if name in _symcache:
        return _symcache[name]
    rel = name.replace("\\\\", "\\").replace("\\", os.sep) + ".asy"
    for d in SYMDIRS:
        p = os.path.join(d, rel)
        if os.path.exists(p):
            break
    else:
        raise FileNotFoundError(name)
    raw = open(p, "rb").read()
    t = raw.decode("utf-16-le") if raw[:2] in (b"\xff\xfe",) or b"\x00" in raw[:20] else raw.decode("latin-1")
    s = {"lines": [], "rects": [], "circles": [], "arcs": [], "pins": [], "win": {}, "texts": []}
    cur = None
    for l in t.splitlines():
        tok = l.split()
        if not tok:
            continue
        k = tok[0]
        if k == "LINE":
            s["lines"].append(tuple(map(int, tok[2:6])))
        elif k == "RECTANGLE":
            s["rects"].append(tuple(map(int, tok[2:6])))
        elif k == "CIRCLE":
            s["circles"].append(tuple(map(int, tok[2:6])))
        elif k == "ARC":
            s["arcs"].append(tuple(map(int, tok[2:10])))
        elif k == "WINDOW":
            s["win"][int(tok[1])] = (int(tok[2]), int(tok[3]), tok[4], int(tok[5]) if len(tok) > 5 else 2)
        elif k == "PIN":
            cur = {"x": int(tok[1]), "y": int(tok[2]), "just": tok[3], "off": int(tok[4]) if len(tok) > 4 else 8, "name": ""}
            s["pins"].append(cur)
        elif k == "PINATTR" and tok[1] == "PinName" and cur is not None:
            cur["name"] = " ".join(tok[2:])
        elif k == "TEXT":
            m = re.match(r"TEXT (-?\d+) (-?\d+) (\w+) (\d+) (.*)$", l.strip())
            if m:
                s["texts"].append((int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(4)), m.group(5)))
    _symcache[name] = s
    return s


class SVG:
    def __init__(self):
        self.o = []
        self.ends = {}

    def line(self, x1, y1, x2, y2, col, w=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}"{d}/>')

    def text(self, x, y, s, size, just="Left", col=C_TXT, bold=False):
        fs = FONT.get(size, 15)
        vertical = just.startswith("V")
        j = just[1:] if vertical else just
        anchor = {"Left": "start", "Right": "end", "Center": "middle", "Top": "middle", "Bottom": "middle"}.get(j, "start")
        dy = {"Top": fs * 0.9, "Bottom": -fs * 0.2}.get(j, fs * 0.35)
        wt = ' font-weight="bold"' if bold else ""
        tr = f' transform="rotate(-90 {x} {y})"' if vertical else ""
        self.o.append(f'<text x="{x}" y="{y + dy:.1f}" font-size="{fs}" text-anchor="{anchor}" fill="{col}"{wt}{tr} '
                      f'font-family="Arial, Helvetica, sans-serif" xml:space="preserve">{html.escape(s)}</text>')


def screen_just(R, j):
    """on-screen orientation/justification of a symbol attribute window: a quarter-turn symbol (R90/R270/M90/M270)
    shows V-justified windows horizontally (VBottom: text above the anchor, VTop: text below, centred) and plain
    ones vertically; text is never drawn upside down (left/right swap when its reading direction would reverse)."""
    quarter = R in ("R90", "R270", "M90", "M270")
    v = j.startswith("V"); base = j[1:] if v else j
    if quarter and v:
        return {"Top": "Top", "Bottom": "Bottom", "Left": "Center", "Right": "Center", "Center": "Center"}.get(base, "Center")
    if quarter and not v:
        dx, dy = tf(R, 1, 0)                       # direction a Left-justified string would grow
        if base in ("Left", "Right"):
            grows_up = (dy < 0) == (base == "Left")
            return "VLeft" if grows_up else "VRight"
        return "V" + base
    dx, dy = tf(R, 1, 0)
    if base in ("Left", "Right") and dx < 0:
        base = "Right" if base == "Left" else "Left"
    return ("V" if v else "") + base


def arc_path(x1, y1, x2, y2, x3, y3, x4, y4, mirrored):
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    rx, ry = abs(x2 - x1) / 2, abs(y2 - y1) / 2
    if rx == 0 or ry == 0:
        return None
    def on(x, y):
        th = math.atan2((y - cy) / ry, (x - cx) / rx)
        return cx + rx * math.cos(th), cy + ry * math.sin(th), th
    sx, sy, ts = on(x3, y3)
    ex, ey, te = on(x4, y4)
    if mirrored:                       # mirroring reverses the on-screen sweep direction
        sx, sy, ts, ex, ey, te = ex, ey, te, sx, sy, ts
    delta = (ts - te) % (2 * math.pi)  # counter-clockwise on screen (y down) = decreasing angle
    large = 1 if delta > math.pi else 0
    return f'M {sx:.1f} {sy:.1f} A {rx:.1f} {ry:.1f} 0 {large} 0 {ex:.1f} {ey:.1f}'


def render(asc=ASC):
    raw = open(asc, "rb").read().decode("latin-1")
    svg = SVG()
    wires, flags, syms, texts, glines = [], [], [], [], []
    cur = None
    for l in raw.splitlines():
        tok = l.split()
        if not tok:
            continue
        if tok[0] == "WIRE":
            wires.append(tuple(map(int, tok[1:5])))
        elif tok[0] == "FLAG":
            flags.append((int(tok[1]), int(tok[2]), tok[3]))
        elif tok[0] == "SYMBOL":
            cur = {"sym": tok[1], "x": int(tok[2]), "y": int(tok[3]), "rot": tok[4], "win": {}, "attr": {}}
            syms.append(cur)
        elif tok[0] == "WINDOW" and cur is not None:
            cur["win"][int(tok[1])] = (int(tok[2]), int(tok[3]), tok[4], int(tok[5]) if len(tok) > 5 else 2)
        elif tok[0] == "SYMATTR" and cur is not None:
            cur["attr"][tok[1]] = " ".join(tok[2:])
        elif tok[0] == "TEXT":
            m = re.match(r"TEXT (-?\d+) (-?\d+) (\w+) (\d+) (.*)$", l.strip())
            texts.append((int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(4)), m.group(5)))
        elif tok[0] == "LINE":
            glines.append((tuple(map(int, tok[2:6])), int(tok[6]) if len(tok) > 6 else 0))
    pts = []
    for x1, y1, x2, y2 in wires:
        svg.line(x1, y1, x2, y2, C_WIRE, 2)
        pts += [(x1, y1), (x2, y2)]
    # symbols
    pinpts = []
    for s in syms:
        d = load_sym(s["sym"])
        R, X, Y = s["rot"], s["x"], s["y"]
        mir = R.startswith("M")
        T = lambda px, py: (X + tf(R, px, py)[0], Y + tf(R, px, py)[1])
        for x1, y1, x2, y2 in d["lines"]:
            a, b = T(x1, y1), T(x2, y2); svg.line(*a, *b, C_SYM, 2)
        for x1, y1, x2, y2 in d["rects"]:
            a, b = T(x1, y1), T(x2, y2)
            svg.o.append(f'<rect x="{min(a[0], b[0])}" y="{min(a[1], b[1])}" width="{abs(a[0] - b[0])}" height="{abs(a[1] - b[1])}" '
                         f'fill="#fffbe0" stroke="{C_SYM}" stroke-width="2"/>')
        for x1, y1, x2, y2 in d["circles"]:
            a, b = T(x1, y1), T(x2, y2)
            svg.o.append(f'<ellipse cx="{(a[0] + b[0]) / 2}" cy="{(a[1] + b[1]) / 2}" rx="{abs(a[0] - b[0]) / 2}" ry="{abs(a[1] - b[1]) / 2}" '
                         f'fill="none" stroke="{C_SYM}" stroke-width="2"/>')
        for x1, y1, x2, y2, x3, y3, x4, y4 in d["arcs"]:
            a, b, c, e = T(x1, y1), T(x2, y2), T(x3, y3), T(x4, y4)
            p = arc_path(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]), *c, *e, mir)
            if p:
                svg.o.append(f'<path d="{p}" fill="none" stroke="{C_SYM}" stroke-width="2"/>')
        for x, y, j, sz, t in d["texts"]:
            a = T(x, y); svg.text(*a, t, sz, j if not mir else {"Left": "Right", "Right": "Left"}.get(j, j), C_SYM)
        for p in d["pins"]:
            a = T(p["x"], p["y"]); pinpts.append(a)
            if p["name"] and p["just"] != "NONE" and len(d["rects"]) > 0:
                # pin names of block symbols: placed 'off' px inside the body, along the pin's side
                dx, dy = {"LEFT": (1, 0), "RIGHT": (-1, 0), "TOP": (0, 1), "BOTTOM": (0, -1)}.get(p["just"].upper(), (0, 0))
                ox, oy = tf(R, dx, dy)
                q = (a[0] + ox * p["off"], a[1] + oy * p["off"])
                if ox:
                    svg.text(q[0], q[1], p["name"], 1, "Left" if ox > 0 else "Right", C_SYM)
                else:
                    svg.text(q[0], q[1], p["name"], 1, "VLeft" if oy < 0 else "VRight", C_SYM)
        # attribute windows: 0 = InstName, 3 = Value, 123 = Value2, 39 = SpiceLine
        for wid, key in ((0, "InstName"), (3, "Value"), (39, "SpiceLine"), (123, "Value2")):
            w = s["win"].get(wid, d["win"].get(wid))
            v = s["attr"].get(key)
            if w is None or not v or w[2] == "Invisible":
                continue
            ox, oy = tf(R, w[0], w[1])
            svg.text(X + ox, Y + oy, v, w[3], screen_just(R, w[2]), C_TXT)
    # junction dots: a point shared by 3+ wire ends / pins, or a wire end landing on a wire interior
    cnt = {}
    for p in pts + pinpts:
        cnt[p] = cnt.get(p, 0) + 1
    for (x, y), n in cnt.items():
        inner = any((x1 == x2 == x and min(y1, y2) < y < max(y1, y2)) or (y1 == y2 == y and min(x1, x2) < x < max(x1, x2))
                    for x1, y1, x2, y2 in wires)
        if n >= 3 or (inner and n >= 1 and (x, y) in set(pts)):
            svg.o.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{C_WIRE}"/>')
    for x, y, n in flags:
        if n == "0":
            for k, (hw, dy) in enumerate(((16, 0), (10, 8), (4, 16))):
                svg.line(x - hw, y + dy, x + hw, y + dy, C_SYM, 2)
        else:
            svg.text(x, y - 10, n, 2, "Center", C_FLAG, bold=True)
    for (x1, y1, x2, y2), st in glines:
        svg.line(x1, y1, x2, y2, "#555", 3, {1: "24 12", 2: "6 8", 3: "20 8 4 8", 4: "20 8 4 8 4 8"}.get(st))
    for x, y, j, sz, t in texts:
        if t.startswith("!"):
            svg.text(x, y, t[1:], sz, j, C_DIR)
        else:
            svg.text(x, y, t[1:], sz, j, C_NOTE if sz < 3 else "#000", bold=sz >= 3)
    allx = [p[0] for p in pts] + [t[0] for t in texts]
    ally = [p[1] for p in pts] + [t[1] for t in texts]
    return svg.o, (min(allx) - 80, min(ally) - 80, max(allx) + 2600, max(ally) + 80)


def write_svg(body, vb, path, width):
    x0, y0, x1, y1 = vb
    h = int(width * (y1 - y0) / (x1 - x0))
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}">'
         f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="white"/>' + "".join(body) + "</svg>")
    open(path, "w", encoding="utf-8").write(s)
    return width, h


def rasterise(svg_path, png_path, w, h):
    if os.path.exists(png_path):
        os.remove(png_path)
    url = "file:///" + svg_path.replace("\\", "/")
    subprocess.run([EDGE, "--headless=new", "--user-data-dir=" + os.path.join(os.environ.get("TEMP", HERE), "sdr240_edge_render"), "--disable-gpu", "--hide-scrollbars", f"--screenshot={png_path}",
                    f"--window-size={w},{h}", "--default-background-color=FFFFFFFF", url], timeout=180,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return os.path.exists(png_path)


SECTIONS = {   # name: (x0, y0, x1, y1) in schematic units
    "1_input_emi_inrush_bridge": (-40, -330, 1560, 980),
    "2_pfc_power_stage_and_bus": (1440, -330, 3100, 1180),
    "3_pfc_controller_LT1248": (420, 880, 3000, 2800),
    "4_llc_power_transformer_output": (3060, -330, 5320, 900),
    "5_llc_controller_L6599A": (2560, 760, 4300, 2700),
    "6_secondary_feedback_and_protection": (4180, 880, 6260, 2620),
}

if __name__ == "__main__":
    os.makedirs(IMG, exist_ok=True)
    body, vb = render()
    tmp = os.path.join(HERE, "_svg"); os.makedirs(tmp, exist_ok=True)
    out = []
    # overview of the circuit (without the long directive block) and full sheet
    circ = (vb[0], vb[1], 6320, 2800)
    for name, box, width in [("SDR240_overview_circuit_hires", circ, 9600), ("SDR240_full_sheet_with_directives", vb, 7000)]:
        sp = os.path.join(tmp, name + ".svg"); w, h = write_svg(body, box, sp, width)
        ok = rasterise(sp, os.path.join(IMG, name + ".png"), w, h); out.append((name, w, h, ok))
    for name, box in SECTIONS.items():
        sp = os.path.join(tmp, name + ".svg"); w, h = write_svg(body, box, sp, 3600)
        ok = rasterise(sp, os.path.join(IMG, "section_" + name + ".png"), w, h); out.append((name, w, h, ok))
    for r in out:
        print(*r)
