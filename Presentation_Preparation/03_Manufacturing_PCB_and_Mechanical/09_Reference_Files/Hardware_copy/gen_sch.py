"""gen_sch.py - generate the KiCad schematic (root block diagram + one sheet per stage) from parts.py.

Style (stated on every sheet): functionally grouped blocks; every pin has a short wire stub ending in a net label
(local label = net used on one sheet, global label = net shared between sheets). Symbols are defined here
(library 'SDR240', embedded in the schematic), so the files do not depend on any installed library.
    py -3.14 -I gen_sch.py      -> KiCad/SDR240/*.kicad_sch, SDR240.kicad_pro, sym-lib-table
"""
import os, sys, uuid, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.join(HERE, "KiCad", "SDR240")
NAME = "SDR240"
G = 2.54
U = lambda: str(uuid.uuid5(uuid.NAMESPACE_URL, "sdr240/" + U.seq.__next__()))
U.seq = (str(i) for i in range(10 ** 9))

SHEET_TITLES = collections.OrderedDict([
    ("1_Input", ("AC input, EMI filter, inrush limiter, bridge", "S1 - doc 08, doc 14 §1")),
    ("2_PFC", ("Boost PFC with LT1248 (400 V bus)", "S2 - doc 09, doc 14 (B1b, B2)")),
    ("3_LLC_Primary", ("LLC half bridge, resonant tank, L6599A controller", "S3 - doc 10, doc 15")),
    ("4_LLC_Secondary", ("LLC secondary: rectifier, output filter, voltage feedback", "S3 - doc 10, doc 15")),
    ("5_Protection", ("Secondary protection board: CC, OL timer, OVP, DC OK", "S3 - doc 15 §4")),
    ("6_Aux_Supply", ("Auxiliary standby supply (reference-design block, NOT simulated)", "doc 13 §4")),
])

# ---------------------------------------------------------------- symbols
TWO = {"R", "C", "CP", "L", "D", "DZ_SOT23", "D_TO220", "Fuse", "Thermistor", "Switch", "Trim"}


def q(s):
    return '"' + str(s).replace('"', "'") + '"'


def font(sz=1.27, extra=""):
    return f"(effects (font (size {sz} {sz})){extra})"


def pin(num, name, x, y, ang, length=2.54, typ="passive"):
    return (f'(pin {typ} line (at {x:.2f} {y:.2f} {ang}) (length {length}) (name {q(name)} {font()}) '
            f'(number {q(num)} {font()}))')


def box_symbol(name, left, right, width=15.24, title=""):
    """IC-like box: left/right = list of (num, name); returns (sexpr, pin offsets {num: (x, y, outward_dir)})."""
    n = max(len(left), len(right), 1)
    h = (n + 1) * G
    top = h / 2
    pins, offs = [], {}
    for i, (num, nm) in enumerate(left):
        y = top - (i + 1) * G
        pins.append(pin(num, nm, -width / 2 - G, y, 0)); offs[num] = (-width / 2 - G, y, "L")
    for i, (num, nm) in enumerate(right):
        y = top - (i + 1) * G
        pins.append(pin(num, nm, width / 2 + G, y, 180)); offs[num] = (width / 2 + G, y, "R")
    body = (f'(rectangle (start {-width/2:.2f} {top:.2f}) (end {width/2:.2f} {-top:.2f}) '
            f'(stroke (width 0.254) (type default)) (fill (type background)))')
    if title:
        body += f' (text {q(title)} (at 0 {top + 1.27:.2f} 0) {font(1.27)})'
    return body, pins, offs


def two_symbol(kind):
    """vertical 2-terminal symbol, pin 1 top (y=+5.08), pin 2 bottom."""
    s = "(stroke (width 0.254) (type default)) (fill (type none))"
    g = {
        "R": f"(rectangle (start -1.016 2.54) (end 1.016 -2.54) {s})",
        "Trim": f"(rectangle (start -1.016 2.54) (end 1.016 -2.54) {s}) (polyline (pts (xy 2.54 -2.54) (xy -2.54 2.54)) {s})",
        "Fuse": f"(rectangle (start -0.762 2.54) (end 0.762 -2.54) {s}) (polyline (pts (xy 0 2.54) (xy 0 -2.54)) {s})",
        "Thermistor": f"(rectangle (start -1.016 2.54) (end 1.016 -2.54) {s}) (polyline (pts (xy -2.032 -2.54) (xy -2.032 -1.524) (xy 2.032 2.032)) {s})",
        "C": f"(polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) {s}) (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) {s})",
        "CP": f"(polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) {s}) (arc (start -2.032 -1.27) (mid 0 -0.762) (end 2.032 -1.27) {s}) "
              f"(polyline (pts (xy -1.524 2.286) (xy -0.508 2.286)) {s}) (polyline (pts (xy -1.016 2.794) (xy -1.016 1.778)) {s})",
        "L": " ".join(f"(arc (start 0 {2.54 - i * 1.27:.3f}) (mid 0.635 {2.54 - i * 1.27 - 0.635:.3f}) (end 0 {2.54 - (i + 1) * 1.27:.3f}) {s})"
                      for i in range(4)),
        "D": f"(polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27) (xy 0 1.27) (xy -1.27 -1.27)) {s}) (polyline (pts (xy -1.27 1.27) (xy 1.27 1.27)) {s})",
        "Switch": f"(polyline (pts (xy 0 -2.54) (xy 1.778 2.032)) {s}) (circle (center 0 -2.54) (radius 0.381) {s}) (circle (center 0 2.54) (radius 0.381) {s})",
    }
    g["DZ_SOT23"] = g["D"] + f" (polyline (pts (xy 1.27 1.27) (xy 1.778 1.778)) {s})"
    g["D_TO220"] = g["D"]
    if kind in ("D", "DZ_SOT23", "D_TO220"):
        # diode drawn vertical, cathode (pin 1) on top
        return g[kind], [pin("1", "K", 0, 5.08, 270), pin("2", "A", 0, -5.08, 90)], {"1": (0, 5.08, "U"), "2": (0, -5.08, "D")}
    if kind == "Trim":
        return g[kind], [pin("1", "1", 0, 5.08, 270), pin("3", "3", 0, -5.08, 90), pin("2", "W", 5.08, 0, 180)], \
            {"1": (0, 5.08, "U"), "3": (0, -5.08, "D"), "2": (5.08, 0, "R")}
    return g[kind], [pin("1", "1", 0, 5.08, 270), pin("2", "2", 0, -5.08, 90)], {"1": (0, 5.08, "U"), "2": (0, -5.08, "D")}


BOX = {
    "NMOS": ([("1", "G")], [("2", "D"), ("3", "S")], 7.62, "NMOS"),
    "NMOS_SOT23": ([("1", "G")], [("2", "D"), ("3", "S")], 7.62, "NMOS"),
    "Conn2": ([("1", "1"), ("2", "2")], [], 7.62, ""), "Conn3": ([("1", "1"), ("2", "2"), ("3", "3")], [], 7.62, ""),
    "Conn4": ([("1", "1"), ("2", "2"), ("3", "3"), ("4", "4")], [], 7.62, ""),
    "Bridge": ([("2", "~"), ("3", "~")], [("1", "+"), ("4", "-")], 10.16, "bridge"),
    "CMC": ([("1", "1"), ("3", "3")], [("2", "2"), ("4", "4")], 10.16, "CM choke"),
    "Transformer_CT": ([("1", "P1"), ("2", "P2")], [("3", "S1"), ("4", "CT"), ("5", "S2")], 12.7, "8:1:1 CT"),
    "Transformer_Aux": ([("1", "P+"), ("2", "P-"), ("3", "A+"), ("4", "A-")], [("5", "S+"), ("6", "S-")], 12.7, "aux"),
    "Opto": ([("1", "A"), ("2", "K")], [("4", "C"), ("3", "E")], 10.16, "opto"),
    "Relay": ([("1", "coil+"), ("2", "coil-")], [("3", "COM"), ("4", "NO"), ("5", "NC")], 12.7, "relay"),
    "D_TO263": ([("2", "A")], [("1", "K")], 7.62, "Schottky"),
    "Vref": ([("8", "K")], [("4", "A")], 7.62, "2.5 V ref"),
    "L6599A": ([("1", "CSS"), ("2", "DELAY"), ("3", "CF"), ("4", "RFMIN"), ("5", "STBY"), ("6", "ISEN"), ("7", "LINE"),
                ("8", "DIS")], [("16", "VBOOT"), ("15", "HVG"), ("14", "OUT"), ("13", "NC"), ("12", "VCC"), ("11", "LVG"),
                                ("10", "GND"), ("9", "PFC_STOP")], 20.32, "L6599A"),
    "LT1248": ([("1", "GND"), ("2", "PKLIM"), ("3", "CAOUT"), ("4", "ISENSE"), ("5", "MOUT"), ("6", "IAC"), ("7", "VAOUT"),
                ("8", "OVP")], [("16", "GTDR"), ("15", "VCC"), ("14", "CSET"), ("13", "SS"), ("12", "RSET"), ("11", "VSENSE"),
                                ("10", "ENA"), ("9", "VREF")], 20.32, "LT1248"),
    "LT1431": ([("1", "COLL"), ("2", "COMP"), ("3", "REF"), ("4", "GND-F")], [("8", "V+"), ("7", "RTOP"), ("6", "RMID"),
                                                                               ("5", "GND-S")], 15.24, "LT1431"),
    "OpAmpDual": ([("3", "+INA"), ("2", "-INA"), ("1", "OUTA"), ("4", "V-")], [("5", "+INB"), ("6", "-INB"), ("7", "OUTB"),
                                                                                 ("8", "V+")], 15.24, "dual op-amp"),
    "CompDual": ([("3", "+INA"), ("2", "-INA"), ("1", "OUTA"), ("4", "GND")], [("5", "+INB"), ("6", "-INB"), ("7", "OUTB"),
                                                                                 ("8", "V+")], 15.24, "dual comparator"),
    "TNY": ([("1", "BP"), ("4", "EN")], [("5", "D"), ("2", "S"), ("3", "S"), ("7", "S"), ("8", "S")], 12.7, "TNY285"),
}


def symbol_def(key):
    if key in TWO:
        gfx, pins, offs = two_symbol(key)
    else:
        left, right, w, title = BOX[key]
        gfx, pins, offs = box_symbol(key, left, right, w, title)
    ref = "U" if key not in TWO else key[0]
    sx = (f'(symbol {q("SDR240:" + key)} (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
          f'  (property "Reference" {q(ref)} (at 0 0 0) {font()})\n  (property "Value" {q(key)} (at 0 0 0) {font()})\n'
          f'  (property "Footprint" "" (at 0 0 0) {font(extra=" (hide yes)")})\n'
          f'  (property "Datasheet" "" (at 0 0 0) {font(extra=" (hide yes)")})\n'
          f'  (symbol {q(key + "_0_1")} {gfx})\n  (symbol {q(key + "_1_1")} {" ".join(pins)})\n)')
    return sx, offs


SYMS = {}


def sym(key):
    if key not in SYMS:
        SYMS[key] = symbol_def(key)
    return SYMS[key][1]


# ---------------------------------------------------------------- layout helpers
def bbox(key):
    offs = sym(key)
    xs = [o[0] for o in offs.values()]; ys = [o[1] for o in offs.values()]
    return min(xs) - 12, max(xs) + 12, min(ys) - 6, max(ys) + 6   # room for stubs + labels


def snap(v):
    return round(v / 1.27) * 1.27


class Sheet:
    def __init__(self, key, title, src, root_uuid, sheet_uuid, page):
        self.key, self.title, self.src = key, title, src
        self.root_uuid, self.sheet_uuid, self.page = root_uuid, sheet_uuid, page
        self.items, self.used = [], set()

    def text(self, s, x, y, size=1.8, bold=False):
        b = " (bold yes)" if bold else ""
        self.items.append(f'(text {q(s)} (exclude_from_sim no) (at {x:.2f} {y:.2f} 0) '
                          f'(effects (font (size {size} {size}){b}) (justify left)) (uuid {U()}))')

    def rect(self, x0, y0, x1, y1):
        self.items.append(f'(rectangle (start {x0:.2f} {y0:.2f}) (end {x1:.2f} {y1:.2f}) '
                          f'(stroke (width 0.254) (type dash)) (fill (type none)) (uuid {U()}))')

    def place(self, p, x, y, glob):
        key = p["sym"]
        offs = sym(key)
        self.used.add(key)
        pins_s = " ".join(f'(pin {q(n)} (uuid {U()}))' for n in offs)
        rx = x + (max(o[0] for o in offs.values()) if key not in TWO else 3.0)
        self.items.append(
            f'(symbol (lib_id {q("SDR240:" + key)}) (at {x:.2f} {y:.2f} 0) (unit 1) (exclude_from_sim no) '
            f'(in_bom yes) (on_board yes) (dnp no) (uuid {U()})\n'
            f'  (property "Reference" {q(p["ref"])} (at {rx + 1.5:.2f} {y - 1.27:.2f} 0) {font(1.27, " (justify left)")})\n'
            f'  (property "Value" {q(p["value"])} (at {rx + 1.5:.2f} {y + 1.27:.2f} 0) {font(1.27, " (justify left)")})\n'
            f'  (property "Footprint" {q(p["fp"])} (at {x:.2f} {y:.2f} 0) {font(extra=" (hide yes)")})\n'
            f'  (property "Datasheet" "" (at {x:.2f} {y:.2f} 0) {font(extra=" (hide yes)")})\n'
            f'  (property "MPN" {q(p["mpn"])} (at {x:.2f} {y:.2f} 0) {font(extra=" (hide yes)")})\n'
            f'  {pins_s}\n  (instances (project {q(NAME)} (path {q("/" + self.root_uuid + "/" + self.sheet_uuid)} '
            f'(reference {q(p["ref"])}) (unit 1))))\n)')
        for num, (px, py, d) in offs.items():
            net = p["pins"].get(int(num)) if num.isdigit() else None
            ax, ay = x + px, y - py
            if net is None or net.startswith("NC") or net in ("NCOMP", "NRM", "NRT", "DCOK_NC"):
                self.items.append(f'(no_connect (at {ax:.2f} {ay:.2f}) (uuid {U()}))')
                continue
            dx, dy = {"L": (-G, 0), "R": (G, 0), "U": (0, -G), "D": (0, G)}[d]
            bx, by = ax + dx, ay + dy
            self.items.append(f'(wire (pts (xy {ax:.2f} {ay:.2f}) (xy {bx:.2f} {by:.2f})) '
                              f'(stroke (width 0) (type default)) (uuid {U()}))')
            ang = {"L": 180, "R": 0, "U": 90, "D": 270}[d]
            just = "right" if d in ("L", "D") else "left"
            if net in glob:
                self.items.append(f'(global_label {q(net)} (shape bidirectional) (at {bx:.2f} {by:.2f} {ang}) '
                                  f'(fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {U()}))')
            else:
                self.items.append(f'(label {q(net)} (at {bx:.2f} {by:.2f} {ang}) '
                                  f'(effects (font (size 1.27 1.27)) (justify {just})) (uuid {U()}))')

    def layout(self, plist, glob, width=560.0):
        blocks = collections.OrderedDict()
        for p in plist:
            blocks.setdefault(p["block"], []).append(p)
        self.text(f"{self.title}", 15, 15, 3.0, True)
        self.text(f"Source: {self.src}. Generated from Hardware/parts.py (label-connected: equal label text = same "
                  "net; boxed labels connect to other sheets).", 15, 21, 1.6)
        x0, y0, rowh = 15.0, 32.0, 0.0
        for bname, ps in blocks.items():
            # block size: parts in columns of up to 3 rows
            cells = []
            for p in ps:
                a, b, c, d = bbox(p["sym"])
                cells.append((p, b - a + 14, d - c + 6, a, d))
            cols = max(1, min(len(cells), 6))
            colw = [0.0] * cols; rowsh = collections.defaultdict(float)
            for i, (p, w, h, a, d) in enumerate(cells):
                colw[i % cols] = max(colw[i % cols], w); rowsh[i // cols] = max(rowsh[i // cols], h)
            bw, bh = sum(colw) + 8, sum(rowsh.values()) + 14
            if x0 + bw > width:
                x0, y0, rowh = 15.0, y0 + rowh + 10, 0.0
            self.rect(x0, y0, x0 + bw, y0 + bh)
            self.text(bname, x0 + 2, y0 + 4, 2.0, True)
            cy = y0 + 10
            for r in range(max(rowsh) + 1):
                cx = x0 + 4
                for cidx in range(cols):
                    i = r * cols + cidx
                    if i >= len(cells):
                        break
                    p, w, h, a, d = cells[i]
                    self.place(p, snap(cx - a), snap(cy + d), glob)
                    cx += colw[cidx]
                cy += rowsh[r]
            x0 += bw + 8
            rowh = max(rowh, bh)
        notes = sorted({f"{p['ref']}: {p['note']}" for p in plist if p["note"]})
        ny = y0 + rowh + 12
        self.text("Notes", 15, ny, 2.0, True)
        for i, n in enumerate(notes):
            self.text(n, 15, ny + 6 + i * 3.2, 1.5)
        return ny + 10 + len(notes) * 3.2

    def write(self, paper="A2"):
        libs = "\n".join(SYMS[k][0] for k in sorted(self.used))
        body = "\n".join(self.items)
        s = (f'(kicad_sch (version 20250114) (generator "sdr240_gen") (generator_version "1.0") (uuid {self.sheet_uuid})\n'
             f'(paper {q(paper)})\n(title_block (title {q(self.title)}) (company "SDR-240-24 academic project") '
             f'(comment 1 {q(self.src)}) (comment 2 "Generated by Hardware/gen_sch.py from parts.py"))\n'
             f'(lib_symbols\n{libs}\n)\n{body}\n)\n')
        open(os.path.join(PRJ, self.key + ".kicad_sch"), "w", encoding="utf-8").write(s)


def main():
    os.makedirs(PRJ, exist_ok=True)
    nets_by_sheet = collections.defaultdict(set)
    for p in parts.P:
        for n in p["pins"].values():
            nets_by_sheet[n].add(p["sheet"])
    glob = {n for n, s in nets_by_sheet.items() if len(s) > 1}
    root_uuid = str(uuid.uuid5(uuid.NAMESPACE_URL, "sdr240/root"))
    sheet_syms, page = [], 2
    for key, (title, src) in SHEET_TITLES.items():
        su = str(uuid.uuid5(uuid.NAMESPACE_URL, "sdr240/sheet/" + key))
        # smallest paper the sheet fits on, so symbols print large (A4 -> A3 -> A2)
        for paper, wid, hmax in (("A4", 280.0, 190.0), ("A3", 400.0, 275.0), ("A2", 570.0, 400.0)):
            sh = Sheet(key, title, src, root_uuid, su, page)
            if sh.layout([p for p in parts.P if p["sheet"] == key], glob, wid) <= hmax:
                break
        print(f"  {key}: {paper}")
        sh.write(paper)
        i = page - 2
        x, y = 30 + (i % 3) * 120, 60 + (i // 3) * 80
        # sheet pins are not needed: global labels connect the sheets
        sheet_syms.append(
            f'(sheet (at {x} {y}) (size 95 45) (fields_autoplaced yes) (stroke (width 0.2) (type solid)) '
            f'(fill (color 0 0 0 0.0000)) (uuid {su})\n'
            f'  (property "Sheetname" {q(key)} (at {x} {y - 1} 0) {font(2.0, " (justify left bottom)")})\n'
            f'  (property "Sheetfile" {q(key + ".kicad_sch")} (at {x} {y + 46} 0) {font(1.27, " (justify left top)")})\n'
            f'  (instances (project {q(NAME)} (path {q("/" + root_uuid)} (page {q(str(page))}))))\n)')
        sheet_syms.append(f'(text {q(title)} (exclude_from_sim no) (at {x + 3} {y + 15} 0) '
                          f'(effects (font (size 2.2 2.2)) (justify left)) (uuid {U()}))')
        page += 1
    flow = ("Power flow: AC IN -> [1] EMI filter / NTC / bridge -> [2] boost PFC (400 V bus) -> [3] LLC half bridge + "
            "L6599A -> isolation transformer T1 -> [4] rectifier + output filter -> 24 V OUT.  [5] protection board "
            "monitors the output and stops the L6599A through the fault opto (DELAY pin).  [6] aux supply powers "
            "VCC (primary, 15 V) and VB (secondary, 12 V).")
    root = (f'(kicad_sch (version 20250114) (generator "sdr240_gen") (generator_version "1.0") (uuid {root_uuid})\n'
            f'(paper "A3")\n(title_block (title "SDR-240-24: 240 W 24 V DIN-rail power supply (academic design)") '
            f'(company "SDR-240-24 academic project") (comment 1 "Top level: block diagram, one sheet per stage") '
            f'(comment 2 "Generated by Hardware/gen_sch.py from Hardware/parts.py"))\n(lib_symbols)\n'
            f'(text "SDR-240-24 power supply - top level" (exclude_from_sim no) (at 30 25 0) '
            f'(effects (font (size 4 4) (bold yes)) (justify left)) (uuid {U()}))\n'
            f'(text {q(flow)} (exclude_from_sim no) (at 30 35 0) (effects (font (size 1.8 1.8)) (justify left)) '
            f'(uuid {U()}))\n' + "\n".join(sheet_syms) +
            f'\n(sheet_instances (path "/" (page "1")))\n)\n')
    open(os.path.join(PRJ, NAME + ".kicad_sch"), "w", encoding="utf-8").write(root)
    if not os.path.exists(os.path.join(PRJ, NAME + ".kicad_pro")):
        open(os.path.join(PRJ, NAME + ".kicad_pro"), "w", encoding="utf-8").write(
            '{"meta": {"filename": "SDR240.kicad_pro", "version": 1}, "sheets": []}\n')
    print("schematic:", PRJ, "| global nets:", len(glob))


if __name__ == "__main__":
    main()
