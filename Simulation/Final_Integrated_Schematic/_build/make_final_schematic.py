"""
make_final_schematic.py - builds SDR240_Final_Integrated_System.asc, a complete, wired LTspice schematic of the FINAL
integrated simulation model (2026-12-10).

Source of truth (read only): Simulation/S4_System/D/D5_p1_230_full.net  (Phase D rev 5, 230 VAC, full load, pre-charged)

Method
  * every element line of D5 becomes one symbol with the same instance name, value and pin order;
  * every connection is a drawn wire; every net also carries a label with its ORIGINAL D5 name (needed because the
    .ic / .nodeset / .save / .meas directives reference nodes by name). Primary ground (node 0) uses ground symbols,
    the isolated secondary ground uses SGND labels plus a drawn SGND return rail; the two are joined only by the
    D5 parts Riso (10 Meg) and Cyiso (2.2 nF), drawn across the isolation barrier;
  * directives are copied verbatim in D5 order; only file paths are made portable (copies in ./models, LTspice
    library files by bare name) - verify_equivalence.py proves the copies are byte-identical;
  * a geometric check (no open, no short, no wire across a symbol body, every net labelled with its own name) must
    pass before the file is written; LTspice's own netlister is the final authority (verify_equivalence.py).
Run:  py -3.14 -I make_final_schematic.py
"""
import os, sys, re, shutil, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.abspath(os.path.join(HERE, ".."))
PROJ = os.path.abspath(os.path.join(OUTDIR, "..", ".."))
SIM = os.path.join(PROJ, "Simulation")
SRC = os.path.join(SIM, "S4_System", "D", "D5_p1_230_full.net")
TAG = "SDR240_Final_Integrated_System"
OUT = os.path.join(OUTDIR, TAG + ".asc")
LTLIB = r"C:/Users/pc/AppData/Local/LTspice/lib"

SUBCKTS = ("LT1431", "PC817", "L6599A", "C4SEC", "NTC_5R", "LT1248")
AUTO = re.compile(r"^(\.model (D D|NMOS NMOS|PMOS PMOS)|\.lib .*standard\.(dio|mos)|\.lib LT1248\.sub|\.backanno|\.end)\s*$", re.I)

# portable paths: original absolute path -> path written in the schematic (copies are checked byte-identical)
MODEL_COPIES = {
    os.path.join(SIM, "Models", "SDR240_models.lib"): "models/SDR240_models.lib",
    os.path.join(SIM, "Models", "L6599A_macro.sub"): "models/L6599A_macro.sub",
    os.path.join(SIM, "S3_LLC", "C", "C4_secprot.sub"): "models/C4_secprot.sub",
    os.path.join(SIM, "S4_System", "D", "bias", "merged.nodeset"): "models/D5_merged.nodeset",
}


def norm_path(p):
    return os.path.normcase(os.path.abspath(p.replace("/", os.sep)))


def portable(d):
    m = re.match(r"^\.(include|inc|lib)\s+(\S+)\s*$", d, re.I)
    if not m:
        return d
    p = m.group(2)
    for src, rel in MODEL_COPIES.items():
        if norm_path(p) == norm_path(src):
            return f".{m.group(1)} {rel}"
    if re.match(r"^[A-Za-z]:", p) and norm_path(os.path.dirname(p)) == norm_path(LTLIB + "/sub"):
        return f".{m.group(1)} {os.path.basename(p)}"           # LTspice library file, resolved by LTspice's own search path
    if re.match(r"^[A-Za-z]:", p):
        raise RuntimeError("absolute path not made portable: " + d)
    return d


# ----------------------------------------------------------------------------------------------- source netlist
def read_text(path):
    raw = open(path, "rb").read()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


def parse(path):
    elems, direc = {}, []
    for l in read_text(path).splitlines()[1:]:
        s = re.sub(r"\s;§pnba .*$", "", l).strip()
        if not s:
            continue
        if s.startswith(".") or s.startswith("*") or re.match(r"^K\w*\s", s):
            if not s.startswith("*") and not AUTO.match(s):
                direc.append(s)
            continue
        tok = s.split()
        n = tok[0]
        if n.startswith("X"):
            k = next(i for i, t in enumerate(tok) if t in SUBCKTS)
            nodes, val = tok[1:k], " ".join(tok[k:])
        elif n.startswith("M"):
            assert tok[3] == tok[4], s
            nodes, val = tok[1:4], " ".join(tok[5:])
        elif n[0] == "S":
            nodes, val = tok[1:5], " ".join(tok[5:])
        else:
            nodes, val = tok[1:3], " ".join(tok[3:])
        elems[n] = (nodes, val.replace("µ", "u"))
    return elems, direc


ELEMS, DIRECTIVES = parse(SRC)

# ----------------------------------------------------------------------------------------------- symbol geometry
# pins in SPICE order: (name, x, y, outward direction); keep-out box (x0, y0, x1, y1), local R0 coordinates
G2 = lambda a, b: [("A", 16, a, (0, -1)), ("B", 16, b, (0, 1))]
GEOM = {
    "res": (G2(16, 96), (0, 16, 32, 96)),
    "ind": (G2(16, 96), (5, 16, 32, 96)),
    "cap": (G2(0, 64), (0, 0, 32, 64)),
    "diode": ([("+", 16, 0, (0, -1)), ("-", 16, 64, (0, 1))], (0, 0, 32, 64)),
    "zener": ([("+", 16, 0, (0, -1)), ("-", 16, 64, (0, 1))], (-4, 0, 36, 64)),
    "voltage": ([("+", 0, 16, (0, -1)), ("-", 0, 96, (0, 1))], (-32, 16, 32, 96)),
    "bi": ([("+", 0, 0, (0, -1)), ("-", 0, 80, (0, 1))], (-32, 0, 32, 80)),
    "sw": ([("A", 0, 16, (0, -1)), ("B", 0, 96, (0, 1)), ("NC+", -48, 80, (-1, 0)), ("NC-", -48, 32, (-1, 0))],
           (-48, 16, 32, 96)),
    "nmos": ([("D", 48, 0, (0, -1)), ("G", 0, 80, (-1, 0)), ("S", 48, 96, (0, 1))], (0, 0, 48, 96)),
    "NTC_5R": ([("a", 16, 16, (0, -1)), ("b", 16, 96, (0, 1)), ("T", 40, 56, (1, 0))], (0, 16, 40, 96)),
    "LT1248": ([("GND", 96, 240, (0, 1)), ("PKlim", -192, -240, (-1, 0)), ("CAout", -192, 0, (-1, 0)),
                ("Isense", -192, -80, (-1, 0)), ("Mout", -96, -320, (0, -1)), ("Iac", 96, -320, (0, -1)),
                ("VAout", 192, -80, (1, 0)), ("OVP", 192, 80, (1, 0)), ("Ref", -192, -160, (-1, 0)),
                ("Enable", 192, -160, (1, 0)), ("Vsense", 192, 0, (1, 0)), ("Rset", -192, 80, (-1, 0)),
                ("SS", -96, 240, (0, 1)), ("Cset", -192, 160, (-1, 0)), ("Vcc", 192, -240, (1, 0)),
                ("GTDR", 192, 160, (1, 0))], (-192, -320, 192, 240)),
}
GEOM["schottky"] = GEOM["diode"]
GEOM["bv"] = GEOM["voltage"]
LIBNAME = {"LT1248": "PowerProducts\\\\LT1248"}

U, D_, L_, R_ = (0, -1), (0, 1), (-1, 0), (1, 0)
# custom symbols written by this script (pin SpiceOrder = node order of the D5 netlist line / .subckt line)
CUSTOM = {
    "SDR_LT1431": dict(sub="LT1431", body=(-96, -128, 96, 128), pins=[
        ("COLL", -32, -160, U), ("COMP", -128, -64, L_), ("K", 32, -160, U), ("RT", -128, 0, L_),
        ("GND1", -32, 160, D_), ("GND2", 32, 160, D_), ("RM", -128, 64, L_), ("REF", 128, 0, R_)],
        desc="LT1431 programmable shunt regulator (LTspice LT1431.sub); pins in .subckt order"),
    "SDR_PC817": dict(sub="PC817", body=(-64, -64, 64, 64), pins=[
        ("A", 96, 32, R_), ("K", 96, -32, R_), ("C", -96, -32, L_), ("E", -96, 32, L_)],
        desc="PC817 optocoupler (LTspice PC817.sub): LED A/K on the right (secondary), transistor C/E on the left (primary)"),
    "SDR_L6599A": dict(sub="L6599A", body=(-192, -400, 192, 400), pins=[
        ("CSS", 224, 256, R_), ("DELAY", 144, 432, D_), ("CF", 48, 432, D_), ("RFMIN", 224, 80, R_),
        ("STBY", 224, -96, R_), ("ISEN", 224, -352, R_), ("LINE", -224, -176, L_), ("DIS", -144, 432, D_),
        ("PFCSTOP", -224, 80, L_), ("GND", -48, 432, D_), ("LVG", -48, -432, U), ("VCC", -224, 256, L_),
        ("OUT", 48, -432, U), ("HVG", -144, -432, U), ("VBOOT", 144, -432, U)],
        desc="ST L6599A resonant half-bridge controller - project macro-model Models/L6599A_macro.sub (Phase C, doc 15); pins in .subckt order"),
    "SDR_C4SEC": dict(sub="C4SEC", body=(-192, -224, 192, 224), pins=[
        ("RTNS", 224, -128, R_), ("OUT1", 224, -64, R_), ("K", -128, -256, U), ("CCO", 64, -256, U),
        ("VB", -224, -128, L_), ("SGND", 0, 256, D_), ("FLA", -224, 64, L_), ("DOK", 224, 128, R_)],
        desc="Secondary protection board C4SEC (S3_LLC/C/C4_secprot.sub, doc 15 s4): LT1004 ref, LT1638 CC amp + monitor, LTC6702 comparators; pins in .subckt order"),
}
for k, c in CUSTOM.items():
    xs = [p[1] for p in c["pins"]] + [c["body"][0], c["body"][2]]
    ys = [p[2] for p in c["pins"]] + [c["body"][1], c["body"][3]]
    GEOM[k] = (c["pins"], c["body"])        # keep-out = drawn body; pin leads are exited outward


ART = {
    "SDR_LT1431": ["TEXT 0 -40 Center 2 LT1431", "TEXT 0 -8 Center 1 shunt regulator", "TEXT 0 16 Center 1 (2.5 V ref)",
                   "LINE Normal -16 40 16 40", "LINE Normal -16 40 0 64", "LINE Normal 16 40 0 64", "LINE Normal -16 64 16 64",
                   "LINE Normal 16 64 24 56", "LINE Normal 0 64 0 72", "LINE Normal 0 32 0 40"],
    "SDR_PC817": ["LINE Normal 96 32 32 32", "LINE Normal 32 32 32 12", "LINE Normal 16 12 48 12", "LINE Normal 16 12 32 -12",
                  "LINE Normal 48 12 32 -12", "LINE Normal 16 -12 48 -12", "LINE Normal 32 -12 32 -32", "LINE Normal 32 -32 96 -32",
                  "LINE Normal 8 -8 -8 -8", "LINE Normal -8 -8 -2 -12", "LINE Normal -8 -8 -2 -4",
                  "LINE Normal 8 8 -8 8", "LINE Normal -8 8 -2 4", "LINE Normal -8 8 -2 12",
                  "LINE Normal -24 -24 -24 24", "LINE Normal -24 -8 -48 -32", "LINE Normal -48 -32 -96 -32",
                  "LINE Normal -24 8 -48 32", "LINE Normal -48 32 -96 32", "LINE Normal -48 32 -38 30", "LINE Normal -48 32 -44 22",
                  "TEXT 0 -52 Center 1 PC817"],
    "SDR_L6599A": ["TEXT 0 -40 Center 3 L6599A", "TEXT 0 8 Center 1 resonant half-bridge controller",
                   "TEXT 0 32 Center 1 (project macro-model)"],
    "SDR_C4SEC": ["TEXT 0 -72 Center 2 C4SEC", "TEXT 0 -32 Center 1 secondary protection board",
                  "TEXT 0 -8 Center 1 CC loop, overload/CC timer,", "TEXT 0 16 Center 1 OVP latch, DC-OK (real ICs)"],
}


def write_custom_symbols():
    for name, c in CUSTOM.items():
        x0, y0, x1, y1 = c["body"]
        L = ["Version 4", "SymbolType CELL", f"RECTANGLE Normal {x0} {y0} {x1} {y1}"]
        L += ART.get(name, [])
        if name == "SDR_PC817":
            L += [f"WINDOW 0 0 {y0 - 24} Center 2", f"WINDOW 3 0 {y1 + 24} Center 1", f"WINDOW 39 0 {y1 + 48} Center 1"]
        elif name == "SDR_LT1431":
            L += [f"WINDOW 0 {x1 + 16} {y1 - 24} Left 2", f"WINDOW 3 {x1 + 16} {y1 + 8} Left 2"]
        else:
            L += [f"WINDOW 0 {x0} {y0 - 24} Left 2", f"WINDOW 3 {x0 + 96} {y0 - 24} Left 2", f"WINDOW 39 {x0} {y1 + 40} Left 1"]
        L += [f"SYMATTR Value {c['sub']}", "SYMATTR Prefix X", f"SYMATTR Description {c['desc']}"]
        for k, (pn, px, py, d) in enumerate(c["pins"]):
            if d[0]:
                ex = x0 if d[0] < 0 else x1
                L.append(f"LINE Normal {px} {py} {ex} {py}")
                just = "LEFT" if d[0] < 0 else "RIGHT"
            else:
                ey = y0 if d[1] < 0 else y1
                L.append(f"LINE Normal {px} {py} {px} {ey}")
                just = "TOP" if d[1] < 0 else "BOTTOM"
            off = 0 if name == "SDR_PC817" else 40
            L += [f"PIN {px} {py} {just} {off}", f"PINATTR PinName {pn}", f"PINATTR SpiceOrder {k + 1}"]
        open(os.path.join(OUTDIR, name + ".asy"), "w", encoding="latin-1", newline="\n").write("\n".join(L) + "\n")
    shutil.copyfile(os.path.join(SIM, "Models", "Symbols", "NTC_5R.asy"), os.path.join(OUTDIR, "NTC_5R.asy"))


# ----------------------------------------------------------------------------------------------- symbol choice
def symbol_of(name):
    nodes, val = ELEMS[name]
    p = name[0]
    if name.startswith("X"):
        sub = val.split()[0]
        return {"LT1431": "SDR_LT1431", "PC817": "SDR_PC817", "L6599A": "SDR_L6599A", "C4SEC": "SDR_C4SEC",
                "NTC_5R": "NTC_5R", "LT1248": "LT1248"}[sub]
    if p == "M":
        return "nmos"
    if p == "D":
        if "RB238" in val:
            return "schottky"
        if "1N750" in val:
            return "zener"
        return "diode"
    if p == "B":
        return "bv" if val.upper().startswith("V=") else "bi"
    return {"R": "res", "C": "cap", "L": "ind", "V": "voltage", "S": "sw"}[p]


def inst_name(name):
    return name.replace("M§", "").replace("X§", "")


ROT = {"D": "R0", "U": "M180", "R": "R270", "L": "R90"}


def tf(rot, px, py):
    return {"R0": (px, py), "R90": (-py, px), "R180": (-px, -py), "R270": (py, -px),
            "M0": (-px, py), "M90": (py, px), "M180": (px, -py), "M270": (-py, -px)}[rot]


def default_windows(sym, rot):
    big = sym in ("res", "ind")
    if sym in ("res", "ind", "cap", "diode", "schottky", "zener"):
        h = 56 if big else 32
        if rot == "R90":
            return [f"0 0 {h} VBottom 2", f"3 32 {h} VTop 2"]
        if rot == "R270":
            return [f"0 32 {h} VTop 2", f"3 0 {h} VBottom 2"]
        if rot == "M180":
            return {"res": ["0 36 -76 Left 2", "3 36 -40 Left 2"], "ind": ["0 36 -76 Left 2", "3 36 -40 Left 2"],
                    "cap": ["0 24 -56 Left 2", "3 24 -8 Left 2"]}.get(sym, ["0 24 -64 Left 2", "3 24 0 Left 2"])
    if sym in ("voltage", "bv") and rot == "M180":
        return ["0 24 -88 Left 2", "3 24 -24 Left 2"]
    return []


# ----------------------------------------------------------------------------------------------- drawing state
PL, WIRES, FLAGS, TEXTS, RECTS, LINES = {}, [], [], [], [], []


def put(name, pin, xy, rot="D", win=None):
    """Place element `name` so that its pin number `pin` (1-based, netlist order) lands on xy."""
    assert name in ELEMS, name
    assert name not in PL, ("placed twice", name)
    sym = symbol_of(name)
    r = ROT.get(rot, rot)
    pins, box = GEOM[sym]
    pn, px, py, d = pins[pin - 1]
    dx, dy = tf(r, px, py)
    ox, oy = xy[0] - dx, xy[1] - dy
    wp = []
    for (n, qx, qy, dd) in pins:
        a, b = tf(r, qx, qy)
        wp.append((ox + a, oy + b, tf(r, *dd)))
    c1, c2 = tf(r, box[0], box[1]), tf(r, box[2], box[3])
    wbox = (ox + min(c1[0], c2[0]), oy + min(c1[1], c2[1]), ox + max(c1[0], c2[0]), oy + max(c1[1], c2[1]))
    w = win if win is not None else default_windows(sym, r)
    PL[name] = dict(sym=sym, x=ox, y=oy, rot=r, pins=wp, box=wbox, win=w)
    return wp


def P(name, i):
    x, y, _ = PL[name]["pins"][i - 1]
    return (x, y)


def W(net, *pts):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        assert x1 == x2 or y1 == y2, ("diagonal", net, (x1, y1), (x2, y2))
        if (x1, y1) != (x2, y2):
            WIRES.append([x1, y1, x2, y2, net])


def F(net, x, y):
    FLAGS.append((x, y, net))


def GND(x, y, stub=None):
    """ground symbol at (x,y); if stub=(x0,y0) a vertical wire is drawn from the pin first"""
    if stub:
        W("0", stub, (x, y))
    FLAGS.append((x, y, "0"))


def T(x, y, s, size=2, just="Left", directive=False):
    TEXTS.append((x, y, just, size, ("!" if directive else ";") + s))


def BOX(x0, y0, x1, y1, title, sub=None, size=3):
    RECTS.append((x0, y0, x1, y1))
    T(x0 + 16, y0 + 24, title, size=size)
    if sub:
        T(x0 + 16, y0 + 72, sub, size=1)


def gdown(name, pin, L=48):
    """vertical stub straight down from a pin to a ground symbol"""
    x, y = P(name, pin)
    GND(x, y + L, stub=(x, y))


def sgdown(name, pin, L=48):
    x, y = P(name, pin)
    W("SGND", (x, y), (x, y + L)); F("SGND", x, y + L)


# =============================================================================================== LAYOUT
# ------------------------------------------------------------ STAGE 1  AC input, EMI filter, inrush limiter
put("B1", 1, (96, 320), "D", win=["0 40 40 Left 2", "3 40 72 Left 2"])
W("SRC", P("B1", 1), (96, 160), (208, 160)); F("SRC", 144, 160)
put("Lsrc", 1, (208, 160), "R", win=["0 32 56 VTop 2", "3 0 56 VBottom 1"])
W("L", P("Lsrc", 2), (400, 160), (560, 160), (656, 160)); F("L", 464, 160)
put("Cx1", 1, (400, 368), "D", win=["0 -8 8 Right 2", "3 -8 40 Right 1"])
put("Rdis", 1, (560, 352), "D", win=["0 -8 40 Right 2", "3 -8 72 Right 2"])
W("L", (400, 160), P("Cx1", 1)); W("L", (560, 160), P("Rdis", 1))
W("NEUT", P("B1", 2), (96, 640), (224, 640), (400, 640), (560, 640), (592, 640), (656, 640))
W("NEUT", P("Cx1", 2), (400, 640)); W("NEUT", P("Rdis", 2), (560, 640)); F("NEUT", 320, 640)
put("Lcm1", 1, (656, 160), "R", win=["0 32 -24 VTop 2", "3 64 -24 VTop 1"])
put("Lcm2", 1, (656, 640), "R", win=["0 32 56 VTop 2", "3 64 56 VTop 1"])
put("Rcm", 1, (224, 720), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("NEUT", (224, 640), P("Rcm", 1)); gdown("Rcm", 2)
W("L1", P("Lcm1", 2), (848, 160), (1024, 160)); F("L1", 928, 160)
put("Cy1", 1, (848, 272), "D")
W("L1", (848, 160), P("Cy1", 1))
W("NEUT", P("Cy1", 2), (848, 400), (608, 400), (608, 640))
W("N1", P("Lcm2", 2), (960, 640), (1072, 640), (1344, 640)); F("N1", 800, 640)
put("Cy2", 1, (960, 704), "D")
W("N1", (960, 640), P("Cy2", 1))
W("NEUT", P("Cy2", 2), (960, 816), (592, 816), (592, 640))
put("X§NTC1", 1, (1024, 160), "R", win=["0 40 -40 Left 2", "3 40 -72 Left 2"])
W("T_NTC", P("X§NTC1", 3), (P("X§NTC1", 3)[0], 80)); F("T_NTC", P("X§NTC1", 3)[0], 80)

# ------------------------------------------------------------ STAGE 2  bridge rectifier + line-sense diodes
W("L2", P("X§NTC1", 2), (1168, 160), (1168, 400), (1264, 400)); F("L2", 1168, 288)
for d, pin, xy in (("DB1", 1, (1264, 352)), ("DB2", 2, (1264, 448)), ("DB3", 1, (1424, 352)), ("DB4", 2, (1424, 448))):
    put(d, pin, xy, "U", win=["0 24 -48 Left 2", "3 24 -16 Left 1"])
W("L2", P("DB1", 1), (1264, 400), P("DB2", 2))
W("N1", (1344, 640), (1344, 400), (1424, 400)); W("N1", P("DB3", 1), (1424, 400), P("DB4", 2))
W("VRECT", P("DB1", 2), (1264, 160), (1424, 160), (1536, 160), (1808, 160), (1856, 160), (1904, 160))
W("VRECT", P("DB3", 2), (1424, 160)); F("VRECT", 1344, 160)
W("RTN", P("DB2", 1), (1264, 720), (1264, 960)); W("RTN", P("DB4", 1), (1424, 720))
W("RTN", (1264, 720), (1424, 720), (1536, 720), (1616, 720)); F("RTN", 1488, 720)
put("Dls1", 1, (1168, 688), "D", win=["0 24 0 Left 1", "3 24 64 Left 1"])
put("Dls2", 1, (1072, 688), "D", win=["0 -8 0 Right 1", "3 -8 64 Right 1"])
W("L2", (1168, 400), P("Dls1", 1))                           # crosses N1 (no dot)
W("N1", (1072, 640), P("Dls2", 1))
W("LS", P("Dls2", 2), (1072, 800), (1120, 800), (1168, 800)); W("LS", P("Dls1", 2), (1168, 800))
W("LS", (1120, 800), (1120, 848), (1904, 848), (1904, 1008)); F("LS", 1712, 848)

# ------------------------------------------------------------ STAGE 3  boost PFC power stage + DC bus
put("Cin", 1, (1536, 352), "D", win=["0 24 8 Left 2", "3 24 40 Left 1"])
W("VRECT", (1536, 160), P("Cin", 1)); W("RTN", P("Cin", 2), (1536, 720))
put("Rsense", 2, (1616, 720), "L", win=["0 0 -24 VBottom 2", "3 32 -24 VTop 2"])
W("0", P("Rsense", 1), (1744, 720)); GND(1744, 784, stub=(1744, 720))
put("Lboost", 1, (1904, 160), "R", win=["0 32 -24 VTop 2", "3 64 -24 VTop 1"])
W("VRECT", (1856, 160), (1856, 64), (1968, 64))
put("Dbyp", 1, (1968, 64), "R", win=["0 32 -16 VTop 2", "3 64 -16 VTop 1"])
W("BUS", P("Dbyp", 2), (2272, 64), (2272, 160))
W("PFC_SW", P("Lboost", 2), (2112, 160), (2176, 160)); F("PFC_SW", 2048, 160)
put("M§QP", 1, (2112, 272), "D")
W("PFC_SW", (2112, 160), P("M§QP", 1)); gdown("M§QP", 3)
put("Dboost", 1, (2176, 160), "R", win=["0 32 -16 VTop 2", "3 64 -16 VTop 1"])
W("BUS", P("Dboost", 2), (2272, 160), (2336, 160), (2400, 160), (2464, 160), (2944, 160), (3280, 160)); F("BUS", 2624, 160)
put("Cbulk", 1, (2400, 352), "D", win=["0 24 8 Left 2", "3 24 40 Left 1"])
W("BUS", (2400, 160), P("Cbulk", 1)); gdown("Cbulk", 2)
W("GATE", P("M§QP", 2), (2016, 352), (2016, 2576)); F("GATE", 2016, 640)

# ------------------------------------------------------------ STAGE 3  LT1248 PFC controller
put("X§UP", 1, (1392, 1936), "R0")       # origin (1296,1696)
pin = {n: P("X§UP", i + 1) for i, n in enumerate(["GND", "PKlim", "CAout", "Isense", "Mout", "Iac", "VAout", "OVP", "Ref",
                                                  "Enable", "Vsense", "Rset", "SS", "Cset", "Vcc", "GTDR"])}
# multiplier output / RTN
put("Rmo", 1, (1200, 1296), "U", win=["0 -8 -72 Right 2", "3 -8 -40 Right 2"])
W("MOUT", pin["Mout"], P("Rmo", 1)); F("MOUT", 1200, 1328)
W("RTN", (1264, 960), (1200, 960), (960, 960)); W("RTN", P("Rmo", 2), (1200, 960))
# peak limit / reference
W("PKLIM", pin["PKlim"], (960, 1456), (960, 1296), (960, 1232), (960, 1200)); F("PKLIM", 1040, 1456)
put("Rpb", 1, (960, 1200), "U", win=["0 -8 -72 Right 2", "3 -8 -40 Right 2"])
W("RTN", P("Rpb", 2), (960, 960))
put("Rpa", 2, (880, 1296), "R", win=["0 32 -24 VTop 2", "3 0 -24 VBottom 2"])
W("PKLIM", P("Rpa", 2), (960, 1296))
put("Cpk", 1, (1040, 1280), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"])
W("PKLIM", (960, 1232), (1040, 1232), P("Cpk", 1)); gdown("Cpk", 2)
W("VREF", pin["Ref"], (720, 1536), (720, 1392), (720, 1296), P("Rpa", 1)); F("VREF", 896, 1536)
put("Cref", 1, (624, 1424), "D", win=["0 -8 8 Right 2", "3 -8 40 Right 1"])
W("VREF", (720, 1392), (624, 1392), P("Cref", 1)); gdown("Cref", 2)
# current amplifier compensation
W("ISNS", pin["Isense"], (496, 1616), (496, 1792), (496, 1888), (496, 1984)); F("ISNS", 896, 1616)
W("CAOUT", pin["CAout"], (784, 1696), (784, 1792), (784, 1888)); F("CAOUT", 896, 1696)
put("Cpp", 1, (736, 1792), "L", win=["0 32 -32 VBottom 1", "3 32 32 VTop 1"])
W("CAOUT", (784, 1792), P("Cpp", 1)); W("ISNS", P("Cpp", 2), (496, 1792))
put("Rf", 1, (736, 1888), "L", win=["0 0 -24 VBottom 1", "3 32 -24 VTop 1"])
W("CAOUT", (784, 1888), P("Rf", 1))
put("Czp", 1, (608, 1888), "L", win=["0 32 -32 VBottom 1", "3 32 32 VTop 1"])
W("CAZ", P("Rf", 2), P("Czp", 1)); F("CAZ", 640, 1888)
W("ISNS", P("Czp", 2), (496, 1888))
put("Risn", 1, (496, 1984), "D", win=["0 -8 40 Right 2", "3 -8 72 Right 2"]); gdown("Risn", 2)
W("RSET", pin["Rset"], (944, 1776), (944, 1984)); F("RSET", 1008, 1776)
put("Rset", 1, (944, 1984), "D", win=["0 -8 40 Right 2", "3 -8 72 Right 2"]); gdown("Rset", 2)
W("CSET", pin["Cset"], (1040, 1856), (1040, 1984)); F("CSET", 1040, 1920)
put("Cset", 1, (1040, 1984), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"]); gdown("Cset", 2)
# soft start + ground
W("SSP", pin["SS"], (1200, 2000), (1296, 2000), (1296, 2032)); W("SSP", (1200, 2000), (1200, 2048)); F("SSP", 1248, 2000)
put("Cssp", 1, (1200, 2048), "D", win=["0 -8 8 Right 1", "3 -8 40 Right 1"]); gdown("Cssp", 2)
put("Bssd", 1, (1296, 2032), "D", win=["0 24 16 Left 2", "3 -136 168 Left 1"]); gdown("Bssd", 2)
GND(pin["GND"][0], 2000, stub=pin["GND"])
# multiplier input
W("VRECT", (1808, 160), (1808, 1120), (1760, 1120))
put("Riac", 1, (1760, 1120), "L", win=["0 0 -24 VBottom 2", "3 32 -24 VTop 2"])
W("IAC", P("Riac", 2), (1392, 1120), (1296, 1120)); W("IAC", (1392, 1120), pin["Iac"]); F("IAC", 1488, 1120)
put("Ciac", 1, (1296, 1168), "D", win=["0 -8 8 Right 1", "3 -8 40 Right 1"])
W("IAC", (1296, 1120), P("Ciac", 1)); gdown("Ciac", 2)
# bias supply
W("VCCP", pin["Vcc"], (1584, 1456), (1584, 1248), (1680, 1248), (1792, 1248)); F("VCCP", 1632, 1248)
put("Vcc", 1, (1680, 1296), "D", win=["0 -40 40 Right 2", "3 -136 -96 Left 1"])
put("Cvcc", 1, (1792, 1296), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"])
W("VCCP", (1680, 1248), P("Vcc", 1)); W("VCCP", (1792, 1248), P("Cvcc", 1)); gdown("Vcc", 2); gdown("Cvcc", 2)
# enable (line sense, brown-in)
put("Rls1", 1, (1904, 1008), "D", win=["0 -8 40 Right 2", "3 -8 72 Right 2"])
W("ENA", P("Rls1", 2), (1904, 1184), (1904, 1408), (1904, 1536), pin["Enable"]); F("ENA", 1840, 1536)
put("Rls2", 1, (1968, 1232), "D", win=["0 -64 40 Right 1", "3 -64 72 Right 1"])
W("ENA", (1904, 1184), (1968, 1184), P("Rls2", 1)); gdown("Rls2", 2)
put("Cena", 1, (1968, 1440), "D", win=["0 -64 8 Right 1", "3 -64 40 Right 1"])
W("ENA", (1904, 1408), (1968, 1408), P("Cena", 1)); gdown("Cena", 2)
# voltage loop
W("VAOUT", pin["VAout"], (1968, 1616), (1968, 1760), (1968, 1856), (1968, 1952)); F("VAOUT", 1792, 1616)
W("VSNS", pin["Vsense"], (1680, 1696), (1680, 1760), (1680, 1856), (1680, 1952), (1680, 2048)); F("VSNS", 1616, 1696)
put("Cpv", 1, (1920, 1760), "L", win=["0 32 -32 VBottom 1", "3 32 32 VTop 1"])
W("VAOUT", (1968, 1760), P("Cpv", 1)); W("VSNS", P("Cpv", 2), (1680, 1760))
put("Rzp", 1, (1920, 1856), "L", win=["0 0 -24 VBottom 1", "3 32 -24 VTop 1"])
W("VAOUT", (1968, 1856), P("Rzp", 1))
put("Cfp", 1, (1808, 1856), "L", win=["0 32 -32 VBottom 1", "3 32 32 VTop 1"])
W("VAZ", P("Rzp", 2), P("Cfp", 1)); F("VAZ", 1824, 1856)
W("VSNS", P("Cfp", 2), (1680, 1856))
put("Dvac", 1, (1920, 1952), "L", win=["0 32 -32 VBottom 1", "3 32 32 VTop 1"])
W("VAOUT", (1968, 1952), P("Dvac", 1)); W("VSNS", P("Dvac", 2), (1680, 1952))
# bus sense dividers (regulation and separate OVP)
put("Rtop", 1, (2336, 1904), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("BUS", (2336, 160), P("Rtop", 1))
W("VDIV", P("Rtop", 2), (2336, 2048), (2336, 2096)); F("VDIV", 2336, 2064 - 16)
put("Rbot", 1, (2336, 2096), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"]); gdown("Rbot", 2)
put("Rin", 1, (2288, 2048), "L", win=["0 0 -24 VBottom 2", "3 32 -24 VTop 2"])
W("VDIV", (2336, 2048), P("Rin", 1))
W("VSNS", P("Rin", 2), (1680, 2048))                                       # crosses GATE (no dot)
put("Rovt", 1, (2464, 2192), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("BUS", (2464, 160), P("Rovt", 1))
W("OVPS", P("Rovt", 2), (2464, 2304), (2464, 2336)); F("OVPS", 2400, 2304)
put("Rovb", 1, (2464, 2336), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"]); gdown("Rovb", 2)
W("OVPS", pin["OVP"], (1600, 1776), (1600, 2304), (2464, 2304))           # crosses GATE (no dot)
# gate drive with enable switch
W("GTDR", pin["GTDR"], (1552, 1856), (1552, 2384), (1600, 2384)); F("GTDR", 1552, 2240)
put("Rg", 1, (1600, 2384), "R", win=["0 32 -24 VTop 2", "3 0 -24 VBottom 2"])
W("GATEX", P("Rg", 2), (1776, 2384)); F("GATEX", 1728, 2384)
put("Sen", 1, (1776, 2432), "R0", win=["0 40 48 Left 2", "3 40 80 Left 2"])
W("GATEX", (1776, 2384), P("Sen", 1))
W("GATE", P("Sen", 2), (1776, 2576), (1904, 2576), (2016, 2576))
put("Rgpd", 1, (1904, 2624), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("GATE", (1904, 2576), P("Rgpd", 1)); gdown("Rgpd", 2)
W("0", P("Sen", 4), (1616, 2448)); GND(1616, 2528, stub=(1616, 2448))
W("ENS", P("Sen", 3), (1664, 2496), (1664, 2592), (1664, 2640)); F("ENS", 1664, 2544)
put("Cens", 1, (1664, 2640), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"]); gdown("Cens", 2)
put("Rens", 2, (1616, 2592), "R", win=["0 32 -24 VTop 1", "3 0 -24 VBottom 1"])
W("ENS", (1664, 2592), P("Rens", 2))
W("ENSN", P("Rens", 1), (1472, 2592), (1472, 2640)); F("ENSN", 1504, 2592)
put("Bens", 1, (1472, 2640), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 1"]); gdown("Bens", 2)

# ------------------------------------------------------------ STAGE 4  LLC half-bridge + resonant tank
put("M§Q1", 1, (3280, 224), "D"); put("M§Q2", 1, (3280, 448), "D")
W("BUS", (3280, 160), P("M§Q1", 1))
W("SW", P("M§Q1", 3), (3280, 384), P("M§Q2", 1)); W("SW", (3280, 384), (3344, 384), (3392, 384))
gdown("M§Q2", 3)
put("Lr", 1, (3392, 384), "R", win=["0 32 -24 VTop 2", "3 64 -24 VTop 1"])
W("A", P("Lr", 2), (3600, 384), (3600, 432)); F("A", 3536, 384)
put("Lp", 1, (3600, 432), "D", win=["0 -4 40 Right 2", "3 -4 72 Right 1"])
W("P", P("Lp", 2), (3600, 560), (3600, 592)); W("P", (3600, 560), (3664, 560), (3664, 832)); F("P", 3664, 704)
put("Cr", 1, (3600, 592), "D", win=["0 -8 8 Right 2", "3 -8 40 Right 1"]); gdown("Cr", 2)
W("GH", P("M§Q1", 2), (3152, 304), (3152, 944)); F("GH", 3152, 640)
W("GL", P("M§Q2", 2), (3184, 528), (3184, 880), (3248, 880), (3248, 944)); F("GL", 3184, 704)

# ------------------------------------------------------------ STAGE 5  transformer + secondary rectifier
put("Ls1", 1, (3776, 336), "D", win=["0 36 40 Left 2", "3 36 72 Left 1"])
put("Ls2", 1, (3776, 480), "D", win=["0 36 40 Left 2", "3 36 72 Left 1"])
W("SGND", P("Ls1", 2), (3776, 448), P("Ls2", 1)); W("SGND", (3776, 448), (3840, 448)); F("SGND", 3840, 448)
W("S1", P("Ls1", 1), (3776, 272), (3888, 272)); F("S1", 3824, 272)
W("S2", P("Ls2", 2), (3776, 624), (3888, 624)); F("S2", 3824, 624)
put("D1", 1, (3888, 272), "R", win=["0 32 -16 VTop 2", "3 64 -16 VTop 1"])
put("D2", 1, (3888, 624), "R", win=["0 32 32 VBottom 2", "3 64 32 VBottom 1"])
W("OUT1", P("D1", 2), (4032, 272), (4112, 272), (4160, 272), (4208, 272)); F("OUT1", 4072, 272)
W("OUT1", P("D2", 2), (4032, 624), (4032, 272))

# ------------------------------------------------------------ STAGE 6  output filter, load, output terminals
put("Co1", 1, (4112, 368), "D", win=["0 24 8 Left 2", "3 24 40 Left 1"])
W("OUT1", (4112, 272), P("Co1", 1))
put("Lf", 1, (4208, 272), "R", win=["0 32 -24 VTop 2", "3 64 -24 VTop 1"])
W("OUT", P("Lf", 2), (4368, 272), (4464, 272), (4560, 272), (4816, 272), (4944, 272), (5072, 272), (5296, 272)); F("OUT", 5296, 272)
for c, x in (("Cf", 4368), ("Cm1", 4464), ("Cm2", 4560)):
    put(c, 1, (x, 368), "D", win=["0 24 8 Left 2", "3 24 40 Left 1"])
    W("OUT", (x, 272), P(c, 1))
put("Ssc", 1, (4816, 368), "R0", win=["0 40 40 Left 2", "3 40 72 Left 1"])
W("OUT", (4816, 272), P("Ssc", 1))
W("SCC", P("Ssc", 3), (4688, 432), (4688, 528)); F("SCC", 4720, 432)
W("SGND", P("Ssc", 4), (4720, 384)); F("SGND", 4720, 384)
put("Vscc", 1, (4688, 528), "D", win=["0 -40 40 Right 1", "3 -40 72 Right 1"])
put("Bload", 1, (4944, 368), "D", win=["0 24 16 Left 2", "3 -96 -40 Left 1"])
W("OUT", (4944, 272), P("Bload", 1))
put("RL", 1, (5072, 368), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("OUT", (5072, 272), P("RL", 1))
W("RTNS", P("Ssc", 2), (4816, 528), (4944, 528), (5072, 528), (5200, 528), (6096, 528)); F("RTNS", 5296, 528)
W("RTNS", P("Bload", 2), (4944, 528)); W("RTNS", P("RL", 2), (5072, 528))
put("Rsh", 1, (5200, 592), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("RTNS", (5200, 528), P("Rsh", 1))
W("SGND", (4048, 720), (4112, 720), (4176, 720), (4368, 720), (4464, 720), (4560, 720), (4688, 720), (5200, 720)); F("SGND", 4280, 720)
for c in ("Co1", "Cf", "Cm1", "Cm2", "Vscc", "Rsh"):
    W("SGND", P(c, 2), (P(c, 2)[0], 720))
# isolation-crossing integration parts (D5): Riso SGND-0, Cyiso SGND-0
put("Riso", 1, (4176, 752), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("SGND", (4176, 720), P("Riso", 1)); gdown("Riso", 2)
put("Cyiso", 1, (4048, 768), "D", win=["0 -8 8 Right 2", "3 -8 40 Right 2"])
W("SGND", (4048, 720), P("Cyiso", 1)); gdown("Cyiso", 2)
# output sense line OUT1 (feedback divider and protection board)
W("OUT1", (4160, 272), (4160, 208), (5632, 208), (6160, 208), (6160, 2016), (5280, 2016))

# ------------------------------------------------------------ STAGE 7  L6599A LLC controller (primary)
put("XU1", 14, (3152, 1072), "R0")        # centre (3296,1504)
up = {n: P("XU1", i + 1) for i, n in enumerate(["CSS", "DELAY", "CF", "RFMIN", "STBY", "ISEN", "LINE", "DIS", "PFCSTOP",
                                                 "GND", "LVG", "VCC", "OUT", "HVG", "VBOOT"])}
put("RGHX", 1, (3152, 1024), "U", win=["0 -8 -72 Right 2", "3 -8 -40 Right 2"])
W("HVG", up["HVG"], P("RGHX", 1)); W("GH", P("RGHX", 2), (3152, 944))
put("RGLX", 1, (3248, 1024), "U", win=["0 36 -72 Left 2", "3 36 -40 Left 2"])
W("LVG", up["LVG"], P("RGLX", 1)); W("GL", P("RGLX", 2), (3248, 944))
W("SW", up["OUT"], (3344, 912), (3344, 384))
put("CBOOT", 1, (3440, 1024), "U", win=["0 24 -56 Left 2", "3 24 -24 Left 1"])
W("VBOOT", up["VBOOT"], P("CBOOT", 1)); W("SW", P("CBOOT", 2), (3440, 912), (3344, 912))
F("HVG", 3152, 1056); F("LVG", 3248, 1056); F("VBOOT", 3440, 1056); F("SW", 3344, 816)
# bottom pins: DIS, GND, CF (open, model-terminated), DELAY
gdown("XU1", 8); gdown("XU1", 10)
W("CF", up["CF"], (3344, 1984)); F("CF", 3344, 1984)
W("DELAY", up["DELAY"], (3440, 2048), (3616, 2048), (3712, 2048), (4160, 2048)); F("DELAY", 3904, 2048)
put("CDLY", 1, (3616, 2096), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"]); gdown("CDLY", 2)
put("RDLY", 1, (3712, 2096), "D", win=["0 36 40 Left 1", "3 36 72 Left 1"]); gdown("RDLY", 2)
W("DELAY", (3616, 2048), P("CDLY", 1)); W("DELAY", (3712, 2048), P("RDLY", 1))
# fault opto X3 (transistor side) with collector pull-up to VCC and 1N750 clamp
put("X3", 4, (4160, 2048), "M180")
W("FC", P("X3", 3), (4112, 2112), (4016, 2112)); F("FC", 4064, 2112)
put("RFC", 2, (4112, 2160), "U", win=["0 36 -72 Left 1", "3 36 -40 Left 1"])
W("FC", (4112, 2112), P("RFC", 2))
put("DZFC", 2, (4016, 2160), "U", win=["0 -8 -64 Right 1", "3 -8 -32 Right 1"])
W("FC", (4016, 2112), P("DZFC", 2)); gdown("DZFC", 1)
# VCC supply, PFCSTOP pull-up
W("PFS", up["PFCSTOP"], (2976, 1584), (2976, 1632)); F("PFS", 3024, 1584)
put("RPFS", 1, (2976, 1712), "U", win=["0 -8 -72 Right 1", "3 -8 -40 Right 1"])
W("VCC", up["VCC"], (2976, 1760), (2880, 1760), (2784, 1760)); W("VCC", P("RPFS", 1), (2976, 1760)); F("VCC", 3024, 1760)
put("VVCC", 1, (2880, 1808), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 2"])
W("VCC", (2880, 1760), P("VVCC", 1)); gdown("VVCC", 2)
W("VCC", (2784, 1760), (2784, 2368), (4112, 2368), P("RFC", 1))
# LINE (bus brown-out) sense, thermal-protection switch
W("BUS", (2944, 160), (2944, 800))
put("RLN1", 1, (2944, 800), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("LN1", P("RLN1", 2), (2944, 928)); F("LN1", 2944, 912)
put("RLN2", 1, (2944, 928), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("LN2", P("RLN2", 2), (2944, 1056)); F("LN2", 2944, 1040)
put("RLN3", 1, (2944, 1056), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("LINE", P("RLN3", 2), (2944, 1328), (2944, 1376)); W("LINE", up["LINE"], (2944, 1328), (2848, 1328), (2752, 1328), (2752, 1376))
F("LINE", 3008, 1328)
put("RLN4", 1, (2944, 1376), "D", win=["0 36 40 Left 1", "3 36 72 Left 1"]); gdown("RLN4", 2)
put("CLN", 1, (2848, 1376), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"]); gdown("CLN", 2)
W("LINE", (2848, 1328), P("CLN", 1))
put("STH", 1, (2752, 1376), "R0", win=["0 -56 -8 Right 1", "3 -56 128 Left 1"])
W("LTH", P("STH", 2), (2752, 1504))
put("RTH", 1, (2752, 1504), "D", win=["0 36 40 Left 1", "3 36 72 Left 1"]); gdown("RTH", 2)

W("TMP", P("STH", 3), (2624, 1440), (2624, 1488)); F("TMP", 2656, 1440)
W("0", P("STH", 4), (2560, 1392)); GND(2560, 1488, stub=(2560, 1392))
put("VTMP", 1, (2624, 1488), "D", win=["0 -40 40 Right 1", "3 -40 72 Right 1"]); gdown("VTMP", 2)
# current sense (resonant capacitor charge sensing) -> ISEN
put("CSN", 1, (3664, 832), "D", win=["0 -8 8 Right 2", "3 -8 40 Right 1"])
W("SNS", P("CSN", 2), (3664, 928), (3664, 960)); W("SNS", (3664, 928), (3760, 928), (3856, 928)); F("SNS", 3712, 928)
put("RSN", 1, (3664, 960), "D", win=["0 -8 40 Right 1", "3 -8 72 Right 1"]); gdown("RSN", 2)
put("DSN2", 2, (3760, 976), "U", win=["0 24 -64 Left 1", "3 24 -32 Left 1"])
W("SNS", (3760, 928), P("DSN2", 2)); gdown("DSN2", 1)
put("DSN1", 1, (3856, 928), "R", win=["0 32 -16 VTop 1", "3 64 -16 VTop 1"])
W("IS1", P("DSN1", 2), (3968, 928), (3968, 976)); F("IS1", 3968, 928)
put("RISF", 1, (3968, 976), "D", win=["0 36 40 Left 1", "3 36 72 Left 1"])
W("ISEN", P("RISF", 2), (3968, 1152)); W("ISEN", up["ISEN"], (3968, 1152), (4064, 1152), (4160, 1152)); F("ISEN", 3584, 1152)
put("CISF", 1, (4064, 1200), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"]); gdown("CISF", 2)
put("RISD", 1, (4160, 1200), "D", win=["0 36 40 Left 1", "3 36 72 Left 1"]); gdown("RISD", 2)
W("ISEN", (4064, 1152), P("CISF", 1)); W("ISEN", (4160, 1152), P("RISD", 1))
# oscillator: RFMIN network, soft start, STBY (burst) from the feedback opto
W("OPC", up["STBY"], (3616, 1408), (4160, 1408)); F("OPC", 3776, 1408)
put("RFMX", 1, (3616, 1536), "U", win=["0 36 -72 Left 1", "3 36 -40 Left 1"])
W("OPC", P("RFMX", 2), (3616, 1408))
W("RFMIN", up["RFMIN"], (3616, 1584), (3712, 1584), (3712, 1632)); W("RFMIN", P("RFMX", 1), (3616, 1584)); F("RFMIN", 3568, 1584)
put("RSSX", 1, (3616, 1632), "D", win=["0 -8 40 Right 1", "3 -8 72 Right 1"])
W("RFMIN", (3616, 1584), P("RSSX", 1))
put("RFMN", 1, (3712, 1632), "D", win=["0 36 40 Left 1", "3 36 72 Left 1"]); gdown("RFMN", 2)
W("CSS", up["CSS"], (3616, 1760), (3616, 1808)); W("CSS", P("RSSX", 2), (3616, 1760)); F("CSS", 3568, 1760)
put("CSSX", 1, (3616, 1808), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"]); gdown("CSSX", 2)
# feedback opto X1 (transistor side)
put("X1", 3, (4160, 1408), "R0")           # centre (4256,1440)
W("0", P("X1", 4), (4112, 1472)); GND(4112, 1520, stub=(4112, 1472))

# ------------------------------------------------------------ STAGE 8  output regulation (secondary): LT1431 + opto LED
W("K", P("X1", 2), (4400, 1408), (4400, 1136), (4576, 1136), (4688, 1136), (4992, 1136), (5056, 1136), (5248, 1136), (5344, 1136))
F("K", 4480, 1136)
W("LAX", P("X1", 1), (4448, 1472))
put("SLED", 2, (4448, 1472), "M270", win=["0 -80 -24 Left 1", "3 -48 88 Left 1"])
F("LAX", 4416, 1472)
W("LA", P("SLED", 1), (4576, 1472))
put("Rb", 1, (4576, 1424), "U", win=["0 36 -72 Left 2", "3 36 -40 Left 2"])
W("LA", (4576, 1472), P("Rb", 1)); W("K", P("Rb", 2), (4576, 1136))
put("Rled", 2, (4576, 1520), "U", win=["0 36 -72 Left 2", "3 36 -40 Left 2"])
W("LA", (4576, 1472), P("Rled", 2))
W("LEDC", P("SLED", 3), (4464, 1568))
put("Vledc", 1, (4464, 1568), "D", win=["0 -40 40 Right 1", "3 -40 72 Right 1"])
W("SGND", P("SLED", 4), (4512, 1712), (4512, 1760)); W("SGND", P("Vledc", 2), (4464, 1712), (4512, 1712)); F("SGND", 4512, 1760)
W("VB", P("Rled", 1), (4576, 1840), (4576, 1952)); F("VB", 4576, 1648)
W("VB", (4576, 1840), (4496, 1840), (4496, 1888))
put("Vbias", 1, (4496, 1888), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 2"]); sgdown("Vbias", 2)
put("X2", 1, (4992, 1264), "R0")           # centre (5024,1424)
W("K", P("X2", 1), (4992, 1136)); W("K", P("X2", 3), (5056, 1136))
for r, pn, y in (("Rnc", 2, 1360), ("Rnt", 4, 1424), ("Rnm", 7, 1488)):
    put(r, 1, (4848, y), "L", win=["0 0 -24 VBottom 1", "3 32 -24 VTop 1"])
    W({"Rnc": "NCOMP", "Rnt": "NRT", "Rnm": "NRM"}[r], P("X2", pn), P(r, 1))
W("SGND", P("Rnc", 2), (4720, 1360), (4720, 1424), (4720, 1488), (4720, 1552)); W("SGND", P("Rnt", 2), (4720, 1424))
W("SGND", P("Rnm", 2), (4720, 1488)); F("SGND", 4720, 1552)

W("SGND", P("X2", 5), (4992, 1632), (5024, 1632), (5056, 1632)); W("SGND", P("X2", 6), (5056, 1632))
W("SGND", (5024, 1632), (5024, 1680)); F("SGND", 5024, 1680)
put("Cp", 1, (5248, 1184), "D", win=["0 -8 8 Right 1", "3 -8 40 Right 1"])
W("K", (5248, 1136), P("Cp", 1)); W("REF", P("Cp", 2), (5248, 1424))
put("Rz", 1, (5344, 1184), "D", win=["0 36 40 Left 1", "3 36 72 Left 1"])
W("K", (5344, 1136), P("Rz", 1))
W("ZZ", P("Rz", 2), (5344, 1312)); F("ZZ", 5344, 1288)
put("Cz", 1, (5344, 1312), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"])
W("REF", P("Cz", 2), (5344, 1424))
W("REF", P("X2", 8), (5248, 1424), (5344, 1424), (5440, 1424), (5536, 1424), (5632, 1424), (5728, 1424))
# output divider, lead network, soft start, injection point
put("Vinj", 2, (5632, 976), "U", win=["0 -40 -88 Right 2", "3 -40 -56 Right 2"])
W("OUT1", (5632, 208), P("Vinj", 2))
W("FBT", P("Vinj", 1), (5632, 1120)); W("FBT", (5440, 1120), (5536, 1120), (5632, 1120), (5728, 1120))
put("Rup", 1, (5440, 1168), "D", win=["0 -8 40 Right 2", "3 -8 72 Right 2"])
W("FBT", (5440, 1120), P("Rup", 1)); W("REF", P("Rup", 2), (5440, 1424))
put("Rlead", 1, (5536, 1168), "D", win=["0 36 40 Left 1", "3 36 72 Left 1"])
W("FBT", (5536, 1120), P("Rlead", 1))
W("LD", P("Rlead", 2), (5536, 1296))
put("Clead", 1, (5536, 1296), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"])
W("REF", P("Clead", 2), (5536, 1424))
put("Css", 1, (5728, 1168), "D", win=["0 24 8 Left 1", "3 24 40 Left 1"])
W("FBT", (5728, 1120), P("Css", 1))
W("SS", P("Css", 2), (5728, 1264), (5728, 1296)); W("SS", (5728, 1264), (5824, 1264), (5824, 1312)); F("SS", 5776, 1264)
put("Dss", 1, (5728, 1296), "D", win=["0 -8 0 Right 1", "3 -8 64 Right 1"])
W("REF", P("Dss", 2), (5728, 1424))
put("Rss", 1, (5824, 1312), "D", win=["0 36 40 Left 1", "3 36 72 Left 1"]); sgdown("Rss", 2)
put("Rlow", 1, (5632, 1472), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("REF", (5632, 1424), P("Rlow", 1)); sgdown("Rlow", 2)
F("FBT", 5680, 1120); F("REF", 5584, 1424)

# ------------------------------------------------------------ STAGE 9  secondary protection board + fault opto LED
put("XS", 3, (4928, 1824), "R0")           # centre (5056,2080)
W("K", (4688, 1136), (4688, 1760), (4928, 1760), P("XS", 3))
W("K", (4928, 1760), (4976, 1760))
put("Dcc", 1, (4976, 1760), "R", win=["0 32 -16 VTop 1", "3 64 -16 VTop 1"])
W("CCO", P("Dcc", 2), (5120, 1760), P("XS", 4))
W("VB", (4576, 1952), P("XS", 5))
W("RTNS", (6096, 528), (6096, 1952), P("XS", 1))
W("FLA", P("X3", 1), (4448, 2048), (4448, 2144), P("XS", 7)); F("FLA", 4704, 2144)   # crosses VB (no dot)
W("SGND", P("X3", 2), (4400, 2112), (4400, 2160)); F("SGND", 4400, 2160)
W("DOK", P("XS", 8), (5376, 2208), (5376, 2256))
put("RDOK", 1, (5376, 2256), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"]); sgdown("RDOK", 2)
sgdown("XS", 6)
F("DOK", 5328, 2208)
F("LTH", 2752, 1472); F("LA", 4576, 1504); F("LEDC", 4464, 1536)
F("NCOMP", 4880, 1360); F("NRT", 4880, 1424); F("NRM", 4880, 1488); F("LD", 5536, 1264); F("CCO", 5120, 1792)

# =============================================================================================== checks
SHEET_W, SHEET_H = 6400, 3000


def on_interior(px, py, w):
    x1, y1, x2, y2 = w[:4]
    if x1 == x2 == px:
        return min(y1, y2) < py < max(y1, y2)
    if y1 == y2 == py:
        return min(x1, x2) < px < max(x1, x2)
    return False


def split_wires():
    pts = set()
    for w in WIRES:
        pts.add((w[0], w[1])); pts.add((w[2], w[3]))
    for x, y, n in FLAGS:
        pts.add((x, y))
    for s in PL.values():
        for x, y, d in s["pins"]:
            pts.add((x, y))
    out = []
    for w in WIRES:
        cut = sorted({p for p in pts if on_interior(p[0], p[1], w)}, key=lambda p: (abs(p[0] - w[0]) + abs(p[1] - w[1])))
        a = (w[0], w[1])
        for p in cut:
            out.append([a[0], a[1], p[0], p[1], w[4]]); a = p
        out.append([a[0], a[1], w[2], w[3], w[4]])
    return out


def check():
    errs, warns = [], []
    segs = split_wires()
    par = {}
    def f(a):
        par.setdefault(a, a)
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    def u(a, b): par[f(a)] = f(b)
    for s in segs:
        u((s[0], s[1]), (s[2], s[3]))
    pinpts = {}
    for name, s in PL.items():
        for i, (x, y, d) in enumerate(s["pins"]):
            f((x, y)); pinpts.setdefault((x, y), []).append((name, i + 1))
    for p, l in pinpts.items():
        if len(l) > 1:
            errs.append(f"pins on the same point {l}")
    ends = {(s[0], s[1]) for s in segs} | {(s[2], s[3]) for s in segs}
    byname = {}
    for x, y, n in FLAGS:
        if (x, y) not in ends:
            errs.append(f"flag {n} at {(x, y)} not on a wire")
        f((x, y)); byname.setdefault(n, []).append((x, y))
    for n, pts in byname.items():
        for p in pts[1:]:
            u(pts[0], p)
    comp_nets, net_comps = {}, {}
    for name, s in PL.items():
        nodes = ELEMS[name][0]
        for i, (x, y, d) in enumerate(s["pins"]):
            c = f((x, y))
            comp_nets.setdefault(c, set()).add(nodes[i])
            net_comps.setdefault(nodes[i], set()).add(c)
            if (x, y) not in ends:
                errs.append(f"unconnected pin {name}.{i + 1} ({nodes[i]}) at {(x, y)}")
    for c, ns in comp_nets.items():
        if len(ns) > 1:
            errs.append(f"SHORT: nets {sorted(ns)} joined")
    for n, cs in net_comps.items():
        if len(cs) > 1:
            errs.append(f"OPEN: net {n} split into {len(cs)} pieces")
    for n, cs in net_comps.items():
        c = next(iter(cs))
        names = {fn for fx, fy, fn in FLAGS if f((fx, fy)) == c}
        if n not in names:
            errs.append(f"net {n} has no label of its own name (labels found: {sorted(names)})")
        if names - {n}:
            errs.append(f"net {n} carries foreign labels {sorted(names - {n})}")
    for s in segs:
        c = f((s[0], s[1]))
        if c in comp_nets and s[4] not in comp_nets[c]:
            errs.append(f"wire tagged {s[4]} lies on net {sorted(comp_nets[c])}: {s[:4]}")
        if c not in comp_nets:
            errs.append(f"wire tagged {s[4]} touches no pin: {s[:4]}")
    missing = sorted(set(ELEMS) - set(PL))
    if missing:
        errs.append(f"elements not drawn: {missing}")
    for name, s in PL.items():
        bx0, by0, bx1, by1 = s["box"]
        own = {(x, y): d for x, y, d in s["pins"]}
        for w in segs:
            x1, y1, x2, y2 = w[:4]
            p = None
            for a, b in (((x1, y1), (x2, y2)), ((x2, y2), (x1, y1))):
                if a in own:
                    p, d, v = a, own[a], (b[0] - a[0], b[1] - a[1]); break
            if x1 == x2:
                ya, yb = sorted((y1, y2)); hit = bx0 <= x1 <= bx1 and ya < by1 and yb > by0
            else:
                xa, xb = sorted((x1, x2)); hit = by0 <= y1 <= by1 and xa < bx1 and xb > bx0
            if hit:
                if p is not None and v[0] * d[0] + v[1] * d[1] > 0 and v[0] * d[1] - v[1] * d[0] == 0:
                    continue
                errs.append(f"wire {w[:4]} ({w[4]}) crosses body of {name} {s['box']}")
    # symbol bodies overlapping each other
    names = list(PL)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            A, B = PL[a]["box"], PL[b]["box"]
            if A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]:
                errs.append(f"bodies overlap: {a} {A} / {b} {B}")
    cross = []
    for i, a in enumerate(segs):
        for b in segs[i + 1:]:
            ah, bh = a[1] == a[3], b[1] == b[3]
            if ah and bh and a[1] == b[1]:
                if min(max(a[0], a[2]), max(b[0], b[2])) > max(min(a[0], a[2]), min(b[0], b[2])):
                    errs.append(f"collinear overlap {a} / {b}")
            elif not ah and not bh and a[0] == b[0]:
                if min(max(a[1], a[3]), max(b[1], b[3])) > max(min(a[1], a[3]), min(b[1], b[3])):
                    errs.append(f"collinear overlap {a} / {b}")
            elif ah != bh:
                h, v = (a, b) if ah else (b, a)
                if min(h[0], h[2]) < v[0] < max(h[0], h[2]) and min(v[1], v[3]) < h[1] < max(v[1], v[3]):
                    if a[4] == b[4]:
                        errs.append(f"same-net crossing without junction {a} / {b}")
                    else:
                        cross.append((h[4], v[4], (v[0], h[1])))
    for name, s in PL.items():
        for i, (x, y, d) in enumerate(s["pins"]):
            for w in segs:
                if (w[0], w[1]) == (x, y) or (w[2], w[3]) == (x, y):
                    q = (w[2], w[3]) if (w[0], w[1]) == (x, y) else (w[0], w[1])
                    v = (q[0] - x, q[1] - y)
                    if v[0] * d[0] + v[1] * d[1] <= 0:
                        warns.append(f"{name}.{i + 1}: wire leaves the pin against its exit direction")
                    elif abs(v[0]) + abs(v[1]) < 48:
                        warns.append(f"{name}.{i + 1}: exit stub {abs(v[0]) + abs(v[1])} px")
    return errs, warns, cross, segs


# =============================================================================================== output
def write(segs):
    L = ["Version 4.1", f"SHEET 1 {SHEET_W} {SHEET_H}"]
    for s in segs:
        L.append("WIRE %d %d %d %d" % tuple(s[:4]))
    for x, y, n in FLAGS:
        L.append(f"FLAG {x} {y} {n}")
    for name, s in PL.items():
        L.append(f"SYMBOL {LIBNAME.get(s['sym'], s['sym'])} {s['x']} {s['y']} {s['rot']}")
        for w in s["win"]:
            L.append("WINDOW " + w)
        L.append(f"SYMATTR InstName {inst_name(name)}")
        nodes, val = ELEMS[name]
        if s["sym"] in CUSTOM:
            sub = CUSTOM[s["sym"]]["sub"]
            rest = val[len(sub):].strip()
            L.append(f"SYMATTR Value {sub}")
            if rest:
                L.append(f"SYMATTR SpiceLine {rest}")
        else:
            L.append(f"SYMATTR Value {val}")
    for x, y, j, sz, t in TEXTS:
        L.append(f"TEXT {x} {y} {j} {sz} {t}")
    for x0, y0, x1, y1, st in RECTS2 + [(r[0], r[1], r[2], r[3], 2) for r in RECTS]:
        L.append(f"RECTANGLE Normal {x0} {y0} {x1} {y1} {st}")
    for x0, y0, x1, y1, st in LINES2:
        L.append(f"LINE Normal {x0} {y0} {x1} {y1} {st}")
    data = "\n".join(L) + "\n"
    data.encode("ascii")
    open(OUT, "w", encoding="latin-1", newline="\n").write(data)


RECTS2, LINES2 = [], []
exec(open(os.path.join(HERE, "annotations.py"), encoding="utf-8").read())


def copy_models():
    for src, rel in MODEL_COPIES.items():
        dst = os.path.join(OUTDIR, rel.replace("/", os.sep))
        shutil.copyfile(src, dst)
        assert hashlib.sha256(open(src, "rb").read()).digest() == hashlib.sha256(open(dst, "rb").read()).digest()


if __name__ == "__main__":
    errs, warns, cross, segs = check()
    rep = [f"source: {SRC}", f"elements in source: {len(ELEMS)}; drawn: {len(PL)}; directives: {len(DIRECTIVES)}",
           f"wire segments: {len(segs)}; labels/ground flags: {len(FLAGS)}",
           f"geometric check: {len(errs)} errors, {len(warns)} warnings, {len(cross)} wire crossings (no dot = not connected)"]
    rep += ["ERROR " + e for e in errs] + ["warn  " + w for w in warns]
    rep += [f"cross {a} x {b} at {p}" for a, b, p in cross]
    open(os.path.join(HERE, "layout_check.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("\n".join(rep[:4]))
    for e in errs[:80]:
        print("ERROR", e)
    if errs:
        sys.exit(1)
    write_custom_symbols(); copy_models(); write(segs)
    print("written", OUT)
