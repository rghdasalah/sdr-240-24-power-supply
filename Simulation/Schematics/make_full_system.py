"""
make_full_system.py - ONE complete, wired LTspice schematic of the whole SDR-240-24 simulation model (2026-12-04).

Source of truth (read only): Simulation/S4_System/s4_0_smoke.net
    = the frozen S2 front end + PFC (S2_T03_LoadStep_c2.net) and the frozen S3c LLC (S3c/c0_reg.net, F1 + F2,
      S3c_prot.sub sha256 0f38cd9c...) joined at the 400 V bus by build_S4.py: the PFC bus BUS/PGND feeds the LLC
      half-bridge directly (the stage-bench load sink Bload and the LLC bench source VBUS are not present).
      This integrated netlist is the one whose transient run did NOT converge (limitation L-S4-1). The drawing is a
      documentation schematic of that circuit; it is not a validated whole-system simulation.

Method: every element line becomes one symbol; every connection is a drawn wire, except the references made by
name inside behavioural-source expressions (V(PHI), V(FSW), V(BST), V(SD), I(Lr), I(VRT), V(K), V(OUT1), V(CCR),
V(CCN), V(OPI), I(Dcc), V(OCH), V(PSS)), which are not wires in SPICE either and are listed on the sheet.
Values and directives are copied unchanged (micro written as 'u'). Before writing, a geometric connectivity check
derives the nets from the drawn wires/pins/labels and compares them with the netlist nodes (no open, no short);
afterwards LTspice's own netlister output is compared element by element with the source (verify step below).

Run:  py -3.14 -I make_full_system.py          (writes the .asc + .asy, runs the checks, netlists with LTspice)
"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.abspath(os.path.join(HERE, ".."))
SRC = os.path.join(SIM, "S4_System", "s4_0_smoke.net")
TAG = "SDR240_full_system"
OUT = os.path.join(HERE, TAG + ".asc")
SUBCKTS = ("LT1431", "PC817", "S3C_PROT", "NTC_5R", "LT1248")
AUTO = re.compile(r"^(\.model (D D|NMOS NMOS|PMOS PMOS)|\.lib .*standard\.(dio|mos)|\.lib LT1248\.sub|\.backanno|\.end)\s*$", re.I)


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

# custom symbols written by this script (pin SpiceOrder = node order of the netlist line)
CUSTOM = {
    "LT1431_sys": dict(sub="LT1431", body=(-96, -96, 96, 96), pins=[
        ("COLL", -32, -128, (0, -1)), ("COMP", -128, -48, (-1, 0)), ("K", 32, -128, (0, -1)), ("RT", -128, 0, (-1, 0)),
        ("GND1", -32, 128, (0, 1)), ("GND2", 32, 128, (0, 1)), ("RM", -128, 48, (-1, 0)), ("REF", 128, 0, (1, 0))],
        desc="LT1431 programmable shunt regulator (LTspice LT1431.sub); pins in netlist order"),
    "PC817_sys": dict(sub="PC817", body=(-64, -64, 64, 64), pins=[
        ("A", 96, 32, (1, 0)), ("K", 96, -32, (1, 0)), ("C", -96, -32, (-1, 0)), ("E", -96, 32, (-1, 0))],
        desc="PC817 optocoupler (LTspice PC817.sub): LED A/K on the right (secondary), transistor C/E on the left (primary)"),
    "S3CPROT_sys": dict(sub="S3C_PROT", body=(-160, -352, 160, 384), pins=[
        ("SHV", 192, -288, (1, 0)), ("CCI", 192, -224, (1, 0)), ("OVS", -96, -384, (0, -1)), ("DCR", -96, 416, (0, 1)),
        ("SD", -192, -288, (-1, 0)), ("OLF", 192, -96, (1, 0)), ("CCF", 192, -32, (1, 0)), ("HOL", 192, 32, (1, 0)),
        ("HCC", 192, 96, (1, 0)), ("TOL", 192, 160, (1, 0)), ("TCC", 192, 224, (1, 0)), ("TRS", 192, 288, (1, 0)),
        ("DOK", 160, 416, (0, 1)), ("G", 32, 416, (0, 1))],
        desc="S3c protection logic S3C_PROT (S3c_prot.sub, sha256 0f38cd9c..., F2 qualifier inside); pins in netlist order"),
}
for k, c in CUSTOM.items():
    xs = [p[1] for p in c["pins"]] + [c["body"][0], c["body"][2]]
    ys = [p[2] for p in c["pins"]] + [c["body"][1], c["body"][3]]
    GEOM[k] = (c["pins"], (min(xs), min(ys), max(xs), max(ys)))


def write_custom_symbols():
    art = {
        "LT1431_sys": ["TEXT 0 -40 Center 2 LT1431", "TEXT 0 -8 Center 1 shunt regulator", "TEXT 0 16 Center 1 (2.5 V ref)",
                       # small shunt-regulator glyph
                       "LINE Normal -16 40 16 40", "LINE Normal -16 40 0 64", "LINE Normal 16 40 0 64", "LINE Normal -16 64 16 64",
                       "LINE Normal 16 64 24 56", "LINE Normal 0 64 0 72", "LINE Normal 0 32 0 40"],
        "PC817_sys": [  # LED (right half, anode A bottom -> cathode K top: LED points up)
            "LINE Normal 96 32 32 32", "LINE Normal 32 32 32 12", "LINE Normal 16 12 48 12", "LINE Normal 16 12 32 -12",
            "LINE Normal 48 12 32 -12", "LINE Normal 16 -12 48 -12", "LINE Normal 32 -12 32 -32", "LINE Normal 32 -32 96 -32",
            # light arrows
            "LINE Normal 8 -8 -8 -8", "LINE Normal -8 -8 -2 -12", "LINE Normal -8 -8 -2 -4",
            "LINE Normal 8 8 -8 8", "LINE Normal -8 8 -2 4", "LINE Normal -8 8 -2 12",
            # phototransistor (left half)
            "LINE Normal -24 -24 -24 24", "LINE Normal -24 -8 -48 -32", "LINE Normal -48 -32 -96 -32",
            "LINE Normal -24 8 -48 32", "LINE Normal -48 32 -96 32", "LINE Normal -48 32 -38 30", "LINE Normal -48 32 -44 22",
            "TEXT 0 -52 Center 1 PC817"],
        "S3CPROT_sys": ["TEXT 0 -300 Center 2 S3C_PROT", "TEXT 0 -268 Center 1 protection logic (behavioural)",
                        "TEXT 0 -244 Center 1 S3c_prot.sub, F2 qualifier inside",
                        "TEXT 0 -200 Center 1 OVP latch / restart timer", "TEXT 0 -176 Center 1 overload + CC timers",
                        "TEXT 0 -152 Center 1 shutdown SD, DC-OK"],
    }
    for name, c in CUSTOM.items():
        x0, y0, x1, y1 = c["body"]
        L = ["Version 4", "SymbolType CELL", f"RECTANGLE Normal {x0} {y0} {x1} {y1}"]
        L += art.get(name, [])
        if name == "S3CPROT_sys":
            L += [f"WINDOW 0 {x0 + 8} {y1 + 72} Left 2", f"WINDOW 3 {x0 + 8} {y1 + 104} Left 2", f"WINDOW 39 {x0 + 8} {y1 + 136} Left 2"]
        elif name == "LT1431_sys":
            L += [f"WINDOW 0 {x0 - 40} {y0 - 8} Right 2", f"WINDOW 3 {x0 - 40} {y0 + 24} Right 2"]
        else:
            L += [f"WINDOW 0 0 {y0 - 40} Center 2", f"WINDOW 3 0 {y1 + 24} Center 2", f"WINDOW 39 0 {y1 + 48} Center 1"]
        L += [f"SYMATTR Value {c['sub']}", "SYMATTR Prefix X", f"SYMATTR Description {c['desc']}"]
        for k, (pn, px, py, d) in enumerate(c["pins"]):
            # lead from the pin to the body edge
            if d[0]:
                ex = x0 if d[0] < 0 else x1
                L.append(f"LINE Normal {px} {py} {ex} {py}")
                just = "LEFT" if d[0] < 0 else "RIGHT"
            else:
                ey = y0 if d[1] < 0 else y1
                L.append(f"LINE Normal {px} {py} {px} {ey}")
                just = "TOP" if d[1] < 0 else "BOTTOM"
            off = 0 if name == "PC817_sys" else (40 if d[0] else 40)
            L += [f"PIN {px} {py} {just} {off}", f"PINATTR PinName {pn}", f"PINATTR SpiceOrder {k + 1}"]
        open(os.path.join(HERE, name + ".asy"), "w", encoding="latin-1", newline="\n").write("\n".join(L) + "\n")


# ----------------------------------------------------------------------------------------------- symbol choice
def symbol_of(name):
    nodes, val = ELEMS[name]
    p = name[0]
    if name.startswith("X"):
        sub = val.split()[0]
        return {"LT1431": "LT1431_sys", "PC817": "PC817_sys", "S3C_PROT": "S3CPROT_sys", "NTC_5R": "NTC_5R",
                "LT1248": "LT1248"}[sub]
    if p == "M":
        return "nmos"
    if p == "D":
        return "schottky" if "RB238" in val else "diode"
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
    if sym in ("res", "ind", "cap", "diode", "schottky"):
        h = 56 if big else 32
        if rot == "R90":
            return [f"0 0 {h} VBottom 2", f"3 32 {h} VTop 2"]
        if rot == "R270":
            return [f"0 32 {h} VTop 2", f"3 0 {h} VBottom 2"]
        if rot == "M180":
            return {"res": ["0 36 76 Left 2", "3 36 40 Left 2"], "ind": ["0 36 76 Left 2", "3 36 40 Left 2"],
                    "cap": ["0 24 56 Left 2", "3 24 8 Left 2"]}.get(sym, ["0 24 64 Left 2", "3 24 0 Left 2"])
    if sym in ("voltage", "bv") and rot == "M180":
        return ["0 24 88 Left 2", "3 24 24 Left 2"]
    if sym == "bi" and rot == "M180":
        return ["0 24 72 Left 2", "3 24 8 Left 2"]
    return []


# ----------------------------------------------------------------------------------------------- drawing state
PL, WIRES, FLAGS, TEXTS, RECTS, LINES = {}, [], [], [], [], []


def put(name, pin, xy, rot="D", win=None, textsize=None):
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


def GND(x, y):
    FLAGS.append((x, y, "0"))


def T(x, y, s, size=2, just="Left", directive=False):
    TEXTS.append((x, y, just, size, ("!" if directive else ";") + s))


def BOX(x0, y0, x1, y1, title, sub=None):
    RECTS.append((x0, y0, x1, y1))
    T(x0 + 24, y0 + 16, title, size=4)
    if sub:
        T(x0 + 24, y0 + 72, sub, size=2)


# =============================================================================================== LAYOUT
# ---------------------------------------------------------------- STAGE 1  AC input / EMI filter / rectifier
put("B1", 1, (96, 320), "D")
W("SRC", P("B1", 1), (96, 208)); put("Lsrc", 1, (208, 208), "R"); W("SRC", (96, 208), P("Lsrc", 1)); F("SRC", 96, 208)
W("0", P("B1", 2), (96, 624), (400, 624), (624, 624), (656, 624)); W("0", (96, 624), (96, 704)); GND(96, 704)
put("Cx1", 1, (400, 304), "D"); put("Rdis", 1, (624, 304), "D")
W("L", P("Lsrc", 2), (400, 208), (624, 208), (656, 208)); W("L", (400, 208), P("Cx1", 1)); W("L", (624, 208), P("Rdis", 1))
W("0", P("Cx1", 2), (400, 624)); W("0", P("Rdis", 2), (624, 624)); F("L", 464, 208)
put("Lcm1", 1, (656, 208), "R"); put("Lcm2", 1, (656, 624), "R")
put("Cy1", 1, (848, 288), "D"); put("NTC1" if False else "X§NTC1", 1, (1024, 208), "R")
W("L1", P("Lcm1", 2), (848, 208), P("X§NTC1", 1)); W("L1", (848, 208), P("Cy1", 1)); F("L1", 928, 208)
W("0", P("Cy1", 2), (848, 416)); GND(848, 416)
W("T_NTC", P("X§NTC1", 3), (P("X§NTC1", 3)[0], 128)); F("T_NTC", P("X§NTC1", 3)[0], 128)
put("Cy2", 1, (960, 688), "D")
W("N1", P("Lcm2", 2), (960, 624), (1344, 624), (1344, 432), (1440, 432)); W("N1", (960, 624), P("Cy2", 1)); F("N1", 1056, 624)
W("0", P("Cy2", 2), (960, 832)); GND(960, 832)
for d, xy in (("D1", (1248, 368)), ("D2", (1248, 560)), ("D3", (1440, 368)), ("D4", (1440, 560))):
    put(d, 1, xy, "U")
W("L2", P("X§NTC1", 2), (1168, 208), (1168, 432), (1248, 432)); W("L2", P("D1", 1), (1248, 432), P("D2", 2)); F("L2", 1168, 320)
W("N1", P("D3", 1), (1440, 432), P("D4", 2))
W("VRECT", P("D1", 2), (1248, 160), (1440, 160), (1520, 160), (1600, 160), (1680, 160)); W("VRECT", P("D3", 2), (1440, 160))
F("VRECT", 1344, 160)
W("RTN", P("D2", 1), (1248, 816), (1440, 816), (1600, 816)); W("RTN", P("D4", 1), (1440, 816)); F("RTN", 1344, 816)

# ---------------------------------------------------------------- STAGE 2  PFC power stage
put("Cin", 1, (1600, 384), "D"); W("VRECT", (1600, 160), P("Cin", 1)); W("RTN", P("Cin", 2), (1600, 816))
put("Rsense", 1, (1776, 816), "L"); W("RTN", (1600, 816), P("Rsense", 2))
put("Lboost", 1, (1760, 160), "R"); W("VRECT", (1680, 160), P("Lboost", 1))
put("Dbyp", 1, (1808, 48), "R"); W("VRECT", (1680, 160), (1680, 48), P("Dbyp", 1))
put("M§Q1", 1, (1952, 256), "M0")
put("Dboost", 1, (2032, 160), "R", win=["0 32 32 VTop 2", "3 64 32 VTop 2"])
W("PFC_SW", P("Lboost", 2), (1952, 160), P("Dboost", 1)); W("PFC_SW", (1952, 160), P("M§Q1", 1)); F("PFC_SW", 1904, 160)
W("BUS", P("Dbyp", 2), (2320, 48), (2320, 160))
W("BUS", P("Dboost", 2), (2320, 160), (2400, 160), (2608, 160), (3904, 160)); F("BUS", 2496, 160)
W("PGND", P("M§Q1", 3), (1952, 816))
W("PGND", P("Rsense", 1), (1872, 816), (1952, 816), (2400, 816), (2672, 816), (3616, 816), (3904, 816), (4400, 816))
F("PGND", 2112, 816)
W("GATE", P("M§Q1", 2), (2192, 336), (2192, 1840), (1456, 1840)); F("GATE", 2096, 336)

# ---------------------------------------------------------------- STAGE 3  DC link
put("Cbulk", 1, (2400, 384), "D"); W("BUS", (2400, 160), P("Cbulk", 1)); W("PGND", P("Cbulk", 2), (2400, 816))
W("PGND", (2672, 816), (2672, 2064))          # PGND trunk to the PFC controller ground rail

# ---------------------------------------------------------------- STAGE 2  PFC controller (LT1248)
U = put("X§U1", 1, (1296, 1744), "R0")        # origin (1200,1504)
pin = {n: P("X§U1", i + 1) for i, n in enumerate(["GND", "PKlim", "CAout", "Isense", "Mout", "Iac", "VAout", "OVP", "Ref",
                                                   "Enable", "Vsense", "Rset", "SS", "Cset", "Vcc", "GTDR"])}
# left side
put("Rmo", 1, (1104, 1120), "U"); W("MOUT", pin["Mout"], P("Rmo", 1)); F("MOUT", 1104, 1152)
put("Rpb", 1, (880, 1056), "U")
W("RTN", P("Rpb", 2), (880, 896), (1104, 896), (1200, 896), (1200, 816), (1248, 816)); W("RTN", P("Rmo", 2), (1104, 896))
put("Rpa", 1, (640, 1120), "R"); put("Cpk", 1, (800, 1072), "U")
W("PKLIM", pin["PKlim"], (880, 1264), (880, 1120), P("Rpb", 1)); W("PKLIM", P("Rpa", 2), (800, 1120), (880, 1120))
W("PKLIM", (800, 1120), P("Cpk", 1)); F("PKLIM", 944, 1264)
put("Cref", 1, (448, 1072), "U")
W("VREF", pin["Ref"], (544, 1344), (544, 1120)); W("VREF", (448, 1120), (544, 1120), P("Rpa", 1)); W("VREF", (448, 1120), P("Cref", 1))
F("VREF", 720, 1344)
W("PGND", (160, 944), (448, 944), (800, 944)); W("PGND", P("Cref", 2), (448, 944)); W("PGND", P("Cpk", 2), (800, 944))
W("PGND", (160, 944), (160, 2064))
put("Risn", 1, (288, 1840), "D"); put("Cp", 1, (592, 1600), "L"); put("Rf", 1, (592, 1744), "L"); put("Cz", 1, (416, 1744), "L")
W("ISNS", pin["Isense"], (288, 1424), (288, 1600), (288, 1744), P("Risn", 1))
W("ISNS", P("Cp", 2), (288, 1600)); W("ISNS", P("Cz", 2), (288, 1744)); F("ISNS", 720, 1424)
W("CAOUT", pin["CAout"], (672, 1504), (672, 1600), (672, 1744), P("Rf", 1)); W("CAOUT", (672, 1600), P("Cp", 1)); F("CAOUT", 848, 1504)
W("CAZ", P("Rf", 2), P("Cz", 1)); F("CAZ", 464, 1744)
put("Rset", 1, (784, 1680), "D"); W("RSET", pin["Rset"], (784, 1584), P("Rset", 1)); F("RSET", 880, 1584)
put("Cset", 1, (912, 1744), "D"); W("CSET", pin["Cset"], (912, 1664), P("Cset", 1)); F("CSET", 960, 1664)
put("Css", 1, (1104, 1840), "D"); W("SS", pin["SS"], P("Css", 1)); F("SS", 1104, 1792)
W("PGND", pin["GND"], (1296, 2064))
W("PGND", (160, 2064), (288, 2064), (784, 2064), (912, 2064), (1104, 2064), (1296, 2064), (2400, 2064), (2528, 2064), (2672, 2064))
W("PGND", P("Risn", 2), (288, 2064)); W("PGND", P("Rset", 2), (784, 2064)); W("PGND", P("Cset", 2), (912, 2064))
W("PGND", P("Css", 2), (1104, 2064)); F("PGND", 1792, 2064)
# top: multiplier input
put("Riac", 1, (1296, 960), "D")
W("VRECT", (1520, 160), (1520, 928), (1296, 928), P("Riac", 1))
put("Ciac", 1, (1424, 1072), "U")
W("IAC", P("Riac", 2), (1296, 1120), pin["Iac"]); W("IAC", (1296, 1120), (1424, 1120), P("Ciac", 1)); F("IAC", 1360, 1120)
# right side: bias / enable
put("Ren", 1, (1472, 1264), "D")
put("Vcc", 1, (1568, 1200), "U", win=["0 24 88 Left 2", "3 -24 56 Right 1"]); put("Cvcc", 1, (1680, 1200), "U")
W("VCC", pin["Vcc"], P("Ren", 1), (1568, 1264), (1680, 1264)); W("VCC", (1568, 1264), P("Vcc", 1)); W("VCC", (1680, 1264), P("Cvcc", 1))
F("VCC", 1624, 1264)
W("ENA", pin["Enable"], P("Ren", 2)); F("ENA", 1432, 1344)
W("PGND", P("Ciac", 2), (1424, 960), (1568, 960), (1680, 960), (1872, 960), (1872, 816))
W("PGND", P("Vcc", 2), (1568, 960)); W("PGND", P("Cvcc", 2), (1680, 960))
# right side: voltage-loop compensation
put("Rz", 1, (1840, 1200), "R"); put("Cf", 1, (1968, 1200), "R"); put("Cpv", 1, (1872, 1344), "R")
W("VAOUT", pin["VAout"], (1776, 1424), (1776, 1344), (1776, 1200), P("Rz", 1)); W("VAOUT", (1776, 1344), P("Cpv", 1))
F("VAOUT", 1584, 1424)
W("VAZ", P("Rz", 2), P("Cf", 1)); W("VAZ", (1952, 1200), (1952, 1264)); F("VAZ", 1952, 1264)
W("VSNS", P("Cf", 2), (2080, 1200), (2080, 1344), (2080, 1440), (2080, 1504), pin["Vsense"]); W("VSNS", P("Cpv", 2), (2080, 1344))
F("VSNS", 1584, 1504)
put("Rin", 1, (2336, 1440), "L"); W("VSNS", (2080, 1440), P("Rin", 2))
# bus sense dividers (output-voltage sense and separate OVP sense)
W("BUS", (2608, 160), (2608, 1248), (2528, 1248), (2400, 1248))
put("Rovt", 1, (2400, 1296), "D"); put("Rovb", 1, (2400, 1632), "D")
put("Rtop", 1, (2528, 1296), "D"); put("Rbot", 1, (2528, 1488), "D")
W("BUS", (2400, 1248), P("Rovt", 1)); W("BUS", (2528, 1248), P("Rtop", 1))
W("OVPS", P("Rovt", 2), (2400, 1584), P("Rovb", 1)); W("OVPS", pin["OVP"], (2400, 1584)); F("OVPS", 1584, 1584)
W("VDIV", P("Rtop", 2), (2528, 1440), P("Rbot", 1)); W("VDIV", P("Rin", 1), (2528, 1440)); F("VDIV", 2464, 1440)
W("PGND", P("Rovb", 2), (2400, 2064)); W("PGND", P("Rbot", 2), (2528, 2064))
# gate drive
put("Rg", 1, (1456, 1712), "D"); W("GTDR", pin["GTDR"], (1456, 1664), P("Rg", 1)); F("GTDR", 1424, 1664)
W("GATE", P("Rg", 2), (1456, 1840))

# ---------------------------------------------------------------- STAGE 4  LLC half-bridge + resonant tank
put("M§QH", 1, (3904, 256), "R0"); put("M§Q2", 1, (3904, 560), "R0")
W("BUS", (3904, 160), P("M§QH", 1))
W("SW", P("M§QH", 3), (3904, 400), (3904, 448), P("M§Q2", 1)); F("SW", 3952, 448)
W("PGND", P("M§Q2", 3), (3904, 816))
LONGW = lambda x, y, just="Left": [f"0 {x} {y - 40} {just} 2", f"3 {x} {y} {just} 1"]
put("RGH", 1, (3696, 336), "R"); W("GH", P("RGH", 2), P("M§QH", 2)); F("GH", 3816, 336)
# the long V= expressions of the two ideal drivers are printed in the free strip at the top of stage 4
put("BGH", 1, (3616, 400), "D", win=["0 -40 40 Right 2", "3 -784 -424 Left 1"])
W("GHB", P("RGH", 1), (3616, 336), P("BGH", 1)); F("GHB", 3648, 336)
W("SW", P("BGH", 2), (3616, 528), (3808, 528), (3808, 400), (3904, 400))
put("RGL", 1, (3696, 640), "R"); W("GL", P("RGL", 2), P("M§Q2", 2)); F("GL", 3816, 640)
put("BGL", 1, (3616, 688), "D", win=["0 -40 40 Right 2", "3 -784 -672 Left 1"])
W("GLB", P("RGL", 1), (3616, 640), P("BGL", 1)); F("GLB", 3648, 640)
W("PGND", P("BGL", 2), (3616, 816))
put("Cr", 1, (4016, 448), "R"); put("Lr", 1, (4176, 448), "R")
W("SW", (3904, 448), P("Cr", 1)); W("A", P("Cr", 2), P("Lr", 1)); F("A", 4128, 448)

# ---------------------------------------------------------------- STAGE 5  transformer + secondary rectification
put("Lp", 1, (4400, 512), "D", win=["0 -4 40 Right 2", "3 -4 76 Right 2"]); W("P", P("Lr", 2), (4400, 448), P("Lp", 1)); F("P", 4320, 448)
W("PGND", P("Lp", 2), (4400, 816))
put("Ls1", 1, (4560, 384), "D"); put("Ls2", 1, (4560, 560), "D")
W("SGND", P("Ls1", 2), (4560, 512), P("Ls2", 1)); W("SGND", (4560, 512), (4640, 512), (4640, 816))
put("DR1", 1, (4656, 336), "R", win=["0 0 32 VBottom 2", "3 -32 32 VBottom 2"])
put("DR2", 1, (4656, 256), "R", win=["0 32 32 VTop 2", "3 64 32 VTop 2"])
W("S1", P("Ls1", 1), (4560, 336), P("DR1", 1)); F("S1", 4592, 336)
W("S2", P("Ls2", 2), (4560, 688), (4512, 688), (4512, 256), P("DR2", 1)); F("S2", 4592, 256)
W("OUT1", P("DR2", 2), (4800, 256), (4800, 336)); W("OUT1", P("DR1", 2), (4800, 336), (4960, 336), (5056, 336), (5136, 336))
F("OUT1", 4880, 336)
put("Riso", 1, (4704, 880), "D"); W("SGND", (4704, 816), P("Riso", 1)); W("0", P("Riso", 2), (4704, 1024)); GND(4704, 1024)

# ---------------------------------------------------------------- STAGE 6  output filter / 24 V output / load
put("Co1", 1, (4960, 432), "D"); W("OUT1", (4960, 336), P("Co1", 1))
put("Lf", 1, (5136, 336), "R")
put("Cfo", 1, (5312, 432), "D"); put("Cm1", 1, (5440, 432), "D"); put("Cm2", 1, (5568, 432), "D")
put("RL", 1, (5696, 432), "D"); put("Rsh", 1, (5696, 608), "D")
put("Ssc", 1, (5936, 432), "M0")
W("OUT", P("Lf", 2), (5312, 336), (5440, 336), (5568, 336), (5696, 336), (5936, 336), (6336, 336))
for c in ("Cfo", "Cm1", "Cm2", "RL"):
    W("OUT", (P(c, 1)[0], 336), P(c, 1))
W("OUT", (5936, 336), P("Ssc", 1)); F("OUT", 6336, 336)
W("RTNS", P("RL", 2), (5696, 560), P("Rsh", 1)); W("RTNS", P("Ssc", 2), (5936, 560), (5808, 560), (5696, 560)); F("RTNS", 5760, 560)
put("Vscc", 1, (6080, 560), "D")
W("SCC", P("Ssc", 3), (6080, 496), P("Vscc", 1)); F("SCC", 6032, 496)
W("SGND", P("Ssc", 4), (6160, 448), (6160, 816))
SG_A = [4640, 4704, 4960, 5312, 5440, 5568, 5696, 6080, 6160, 8128]
W("SGND", *[(x, 816) for x in SG_A]); F("SGND", 4768, 816)
for c in ("Co1", "Cfo", "Cm1", "Cm2", "Rsh", "Vscc"):
    W("SGND", P(c, 2), (P(c, 2)[0], 816))
W("SGND", (8128, 816), (8128, 2720))         # SGND trunk to the control-side ground rail

# ---------------------------------------------------------------- feeds from the power stage into the control rows
W("OUT1", (5056, 336), (5056, 1104), (5600, 1104), (6416, 1104))
W("RTNS", (5808, 560), (5808, 1040), (6784, 1040), (7808, 1040))

# ---------------------------------------------------------------- STAGE 8 (primary)  fast OCP + restart boost
put("Boch", 1, (2880, 1344), "U", win=["0 24 48 Left 2", "3 -112 -112 Left 1"])
W("0", P("Boch", 1), (2880, 1408)); GND(2880, 1408)
put("Coch", 1, (2992, 1264), "D"); put("Roch", 1, (3104, 1264), "D")
W("OCH", P("Boch", 2), (2880, 1216), (2992, 1216), (3104, 1216)); W("OCH", (2992, 1216), P("Coch", 1)); W("OCH", (3104, 1216), P("Roch", 1))
F("OCH", 3168, 1216); W("OCH", (3104, 1216), (3168, 1216))
W("0", P("Coch", 2), (2992, 1392)); GND(2992, 1392); W("0", P("Roch", 2), (3104, 1408)); GND(3104, 1408)
put("Bpss", 1, (2880, 1664), "U", win=["0 24 48 Left 2", "3 -24 176 Left 1"])
W("0", P("Bpss", 1), (2880, 1728)); GND(2880, 1728)
put("Cpss", 1, (2992, 1584), "D"); put("Rpss", 1, (3104, 1584), "D")
W("PSS", P("Bpss", 2), (2880, 1536), (2992, 1536), (3104, 1536), (3168, 1536)); W("PSS", (2992, 1536), P("Cpss", 1))
W("PSS", (3104, 1536), P("Rpss", 1)); F("PSS", 3168, 1536)
W("0", P("Cpss", 2), (2992, 1712)); GND(2992, 1712); W("0", P("Rpss", 2), (3104, 1728)); GND(3104, 1728)

# ---------------------------------------------------------------- STAGE 7 (primary)  behavioural LLC controller
put("BF", 1, (3376, 1216), "D", win=["0 -40 56 Right 2", "3 32 56 Left 1"])
W("FSW", P("BF", 1), (3376, 1168)); F("FSW", 3376, 1168)
W("0", P("BF", 2), (3376, 1360)); GND(3376, 1360)
put("BBN", 1, (3376, 1440), "D", win=["0 -40 56 Right 2", "3 -88 216 Left 1"])
W("0", P("BBN", 2), (3376, 1584)); GND(3376, 1584)
put("RBS", 1, (3488, 1392), "R"); put("CBS", 1, (3824, 1440), "D")
W("BN", P("BBN", 1), (3376, 1392), P("RBS", 1)); F("BN", 3424, 1392)
W("BST", P("RBS", 2), (3824, 1392), P("CBS", 1)); F("BST", 3696, 1392)
W("0", P("CBS", 2), (3824, 1568)); GND(3824, 1568)
put("Bphi", 1, (3376, 2048), "U", win=["0 -40 48 Right 2", "3 -40 16 Right 1"])
W("0", P("Bphi", 1), (3376, 2112)); GND(3376, 2112)
put("Cphi", 1, (3488, 1968), "D"); put("Rphi", 1, (3600, 1968), "D")
W("PHI", P("Bphi", 2), (3376, 1920), (3488, 1920), (3600, 1920)); W("PHI", (3488, 1920), P("Cphi", 1)); W("PHI", (3600, 1920), P("Rphi", 1))
F("PHI", 3424, 1920)
W("0", P("Cphi", 2), (3488, 2096)); GND(3488, 2096); W("0", P("Rphi", 2), (3600, 2112)); GND(3600, 2112)
put("X1", 3, (4160, 1712), "R0")             # opto: C at (4160,1712)
put("VRT", 1, (3712, 1760), "D"); put("Rfmin", 1, (3840, 1760), "D")
W("RT", P("X1", 3), (3840, 1712), (3712, 1712), P("VRT", 1)); W("RT", (3840, 1712), P("Rfmin", 1)); F("RT", 4000, 1712)
W("0", P("VRT", 2), (3712, 1904)); GND(3712, 1904); W("0", P("Rfmin", 2), (3840, 1904)); GND(3840, 1904)
W("0", P("X1", 4), (4096, 1776), (4096, 1856)); GND(4096, 1856)

# ---------------------------------------------------------------- STAGE 7 (secondary)  feedback and regulation
K_RAIL = [4416, 4672, 5088, 5152, 5344, 5456, 7248]
W("K", P("X1", 2), (4416, 1712), (4416, 1216)); W("K", *[(x, 1216) for x in K_RAIL]); F("K", 4512, 1216)
put("SLED", 2, (4528, 2048), "M270")
W("LAX", P("X1", 1), (4448, 1776), (4448, 2048), P("SLED", 2)); F("LAX", 4448, 1904)
put("Rb", 1, (4672, 2000), "U"); put("Rled", 2, (4736, 2048), "L")
W("LA", P("SLED", 1), (4672, 2048), P("Rled", 2)); W("LA", (4672, 2048), P("Rb", 1)); F("LA", 4704, 2048)
W("K", P("Rb", 2), (4672, 1216))
put("Vbias", 1, (4912, 2096), "D")
W("VB", P("Rled", 1), (4912, 2048), P("Vbias", 1)); F("VB", 4864, 2048)
put("Vledc", 1, (4544, 2160), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 2"])
W("LEDC", P("SLED", 3), P("Vledc", 1)); F("LEDC", 4544, 2128)
W("SGND", P("SLED", 4), (4592, 2720)); W("SGND", P("Vledc", 2), (4544, 2720)); W("SGND", P("Vbias", 2), (4912, 2720))
put("X2", 8, (5248, 1680), "R0")               # LT1431: REF at (5248,1680)
W("K", P("X2", 1), (5088, 1216)); W("K", P("X2", 3), (5152, 1216))
W("SGND", P("X2", 5), (5088, 1920), (5088, 2720)); W("SGND", P("X2", 6), (5152, 1872), (5088, 1872))
DUMMY_WIN = ["0 36 40 Left 1", "3 36 72 Left 1"]
put("Rnc", 1, (4784, 1776), "D", win=DUMMY_WIN); put("Rnt", 1, (4864, 1776), "D", win=DUMMY_WIN)
put("Rnm", 1, (4944, 1776), "D", win=DUMMY_WIN)
W("NCOMP", P("X2", 2), (4784, 1632), P("Rnc", 1)); F("NCOMP", 4848, 1632)
W("NRT", P("X2", 4), (4864, 1680), P("Rnt", 1)); F("NRT", 4912, 1680)
W("NRM", P("X2", 7), (4944, 1728), P("Rnm", 1)); F("NRM", 4960, 1728)
W("SGND", P("Rnc", 2), (4784, 1920), (4864, 1920), (4944, 1920), (5088, 1920))
W("SGND", P("Rnt", 2), (4864, 1920)); W("SGND", P("Rnm", 2), (4944, 1920))
put("Cpl", 1, (5344, 1264), "D"); put("Rzl", 1, (5456, 1264), "D"); put("Czl", 1, (5456, 1424), "D")
W("K", (5344, 1216), P("Cpl", 1)); W("K", (5456, 1216), P("Rzl", 1))
W("ZZ", P("Rzl", 2), P("Czl", 1)); F("ZZ", 5456, 1376)
REF_ROW = [5248, 5344, 5456, 5600, 5728, 5856]
W("REF", *[(x, 1680) for x in REF_ROW]); F("REF", 5296, 1680)
W("REF", P("Cpl", 2), (5344, 1680)); W("REF", P("Czl", 2), (5456, 1680))
put("Vinj", 1, (5600, 1344), "U"); W("OUT1", (5600, 1104), P("Vinj", 2))
put("Rup", 1, (5600, 1440), "D"); put("Rlow", 1, (5600, 1728), "D")
W("FBT", P("Vinj", 1), (5600, 1392), P("Rup", 1)); F("FBT", 5664, 1392)
W("REF", P("Rup", 2), (5600, 1680), P("Rlow", 1)); W("SGND", P("Rlow", 2), (5600, 2720))
put("Rlead", 1, (5728, 1440), "D"); put("Clead", 1, (5728, 1568), "D")
W("FBT", (5600, 1392), (5728, 1392), (5856, 1392)); W("FBT", (5728, 1392), P("Rlead", 1))
W("LD", P("Rlead", 2), P("Clead", 1)); F("LD", 5728, 1544); W("REF", P("Clead", 2), (5728, 1680))
put("Cssl", 1, (5856, 1440), "D"); put("Dss", 1, (5856, 1584), "D")
W("FBT", (5856, 1392), P("Cssl", 1))
W("SSL", P("Cssl", 2), (5856, 1552), P("Dss", 1)); W("SSL", (5856, 1552), (5984, 1552), (6112, 1552)); F("SSL", 5920, 1552)
W("REF", P("Dss", 2), (5856, 1680))
put("Rss", 1, (5984, 1600), "D"); W("SSL", (5984, 1552), P("Rss", 1)); W("SGND", P("Rss", 2), (5984, 2720))

# ---------------------------------------------------------------- STAGE 8 (secondary)  protections
put("Scsr", 1, (6112, 1600), "M0", win=["0 -24 144 Left 2", "3 -24 176 Left 2"]); W("SSL", (6112, 1552), P("Scsr", 1)); W("SGND", P("Scsr", 2), (6112, 2720))
put("XP", 5, (6320, 1664), "R0", win=["0 -144 176 Left 2", "3 -144 216 Left 2", "39 -144 256 Left 1"])            # S3C_PROT: SD pin at (6320,1664)
W("SD", P("XP", 5), P("Scsr", 3)); F("SD", 6288, 1664)
W("SGND", P("Scsr", 4), (6224, 1616)); W("SGND", (6224, 1520), (6224, 1616), (6224, 2720))
put("Rov1", 1, (6416, 1248), "D"); W("OUT1", (6416, 1104), P("Rov1", 1))
put("Rov2", 1, (6352, 1408), "D", win=["0 -4 40 Right 2", "3 -4 76 Right 2"])
W("OVS", P("Rov1", 2), (6416, 1376), P("XP", 3)); W("OVS", (6416, 1376), (6352, 1376), P("Rov2", 1)); F("OVS", 6416, 1472)
W("SGND", P("Rov2", 2), (6352, 1520), (6224, 1520))
W("RTNS", P("XP", 1), (6784, 1664), (6784, 1040))
put("Bccin", 1, (6880, 1776), "D", win=["0 24 32 Left 2", "3 24 64 Left 1"])
W("CCIV", P("XP", 2), (6880, 1728), P("Bccin", 1)); F("CCIV", 6832, 1728)
W("SGND", P("Bccin", 2), (6880, 2720))
for i, n in ((6, "OLF"), (7, "CCF"), (8, "HOL"), (9, "HCC"), (10, "TOL"), (11, "TCC"), (12, "TRS")):
    x, y = P("XP", i); W(n, (x, y), (x + 64, y)); F(n, x + 64, y)
put("Bdcr", 1, (6416, 2416), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 1"])
W("DCR", P("XP", 4), P("Bdcr", 1)); F("DCR", 6416, 2392)
W("SGND", P("Bdcr", 2), (6416, 2720)); W("SGND", P("XP", 14), (6544, 2720))
put("Sdok", 3, (7008, 2432), "M180")
W("DOK", P("XP", 13), (6672, 2432), P("Sdok", 3)); F("DOK", 6736, 2432)
W("SGND", P("Sdok", 4), (6960, 2480), (6960, 2720))
put("Vdka", 1, (7056, 2560), "D"); W("DOKA", P("Sdok", 1), P("Vdka", 1)); F("DOKA", 7056, 2528)
W("SGND", P("Vdka", 2), (7056, 2720))
put("Rdkb", 1, (7168, 2416), "D"); W("DOKB", P("Sdok", 2), (7056, 2368), (7168, 2368), P("Rdkb", 1)); F("DOKB", 7120, 2368)
W("SGND", P("Rdkb", 2), (7168, 2720))
# constant-current loop
put("Dcc", 1, (7248, 1280), "D"); W("K", (7248, 1216), P("Dcc", 1))
put("Bccout", 1, (7248, 1456), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 1"])
W("CCO", P("Dcc", 2), (7248, 1408), P("Bccout", 1)); F("CCO", 7296, 1408)
W("SGND", P("Bccout", 2), (7248, 2720))
put("Rccf", 1, (7344, 1408), "R"); put("Cccf", 1, (7504, 1408), "R"); put("Rccin", 2, (7664, 1408), "L")
W("CCO", (7248, 1408), P("Rccf", 1)); W("CCF1", P("Rccf", 2), P("Cccf", 1)); F("CCF1", 7456, 1408)
W("CCN", P("Cccf", 2), P("Rccin", 2)); F("CCN", 7616, 1408)
W("RTNS", P("Rccin", 1), (7808, 1408), (7808, 1040))
OPI_X = [7376, 7504, 7632, 7760, 7888]
W("OPI", *[(x, 1600) for x in OPI_X]); F("OPI", 7568, 1600)
put("Dcl1", 1, (7376, 1648), "D"); put("Bcch", 1, (7376, 1776), "D", win=["0 24 32 Left 2", "3 24 64 Left 1"])
W("OPI", (7376, 1600), P("Dcl1", 1)); W("VCH", P("Dcl1", 2), P("Bcch", 1)); F("VCH", 7376, 1744)
W("SGND", P("Bcch", 2), (7376, 2720))
put("Bccop", 1, (7504, 1728), "U", win=["0 24 72 Left 2", "3 24 -8 Left 1"])
W("OPI", (7504, 1600), P("Bccop", 2)); W("SGND", P("Bccop", 1), (7504, 2720))
put("Rccop", 1, (7632, 1648), "D"); W("OPI", (7632, 1600), P("Rccop", 1)); W("SGND", P("Rccop", 2), (7632, 2720))
put("Cccop", 1, (7760, 1648), "D"); W("OPI", (7760, 1600), P("Cccop", 1)); W("SGND", P("Cccop", 2), (7760, 2720))
put("Dcl2", 1, (7888, 1712), "U"); W("OPI", (7888, 1600), P("Dcl2", 2))
put("Vccl", 1, (7888, 1760), "D"); W("VCL", P("Dcl2", 1), P("Vccl", 1)); F("VCL", 7888, 1736)
W("SGND", P("Vccl", 2), (7888, 2720))
put("Vccr", 1, (8016, 1696), "D"); W("CCR", P("Vccr", 1), (8016, 1648)); F("CCR", 8016, 1648)
W("SGND", P("Vccr", 2), (8016, 2720))
SG_B = [4544, 4592, 4912, 5088, 5600, 5984, 6112, 6224, 6416, 6544, 6880, 6960, 7056, 7168, 7248, 7376, 7504, 7632,
        7760, 7888, 8016, 8128]
W("SGND", *[(x, 2720) for x in SG_B]); F("SGND", 5344, 2720)

# =============================================================================================== annotation
SHEET_W, SHEET_H = 8400, 4600
T(-48, -560, "SDR-240-24 SIMULATION MODEL - COMPLETE SYSTEM SCHEMATIC (all stages, one sheet)", size=6)
T(-48, -456, "Drawn from Simulation/S4_System/s4_0_smoke.net = frozen S2 (front end + PFC, S2_T03_LoadStep_c2) + frozen S3c LLC "
             "(c0_reg: C_z 3.3 nF, F1 clamp, S3c_prot.sub with F2), joined at the 400 V bus BUS/PGND. Component values, "
             "models and connections are copied unchanged.", size=2)
T(-48, -416, "This is the project's own simulation model, NOT Mean Well's circuit. It is a documentation drawing: the integrated "
             "transient run of this exact netlist did NOT converge (limitation L-S4-1). Validated results come from the stage "
             "benches (S1-S3c) and the one-way cascade (S4).", size=2)
T(-48, -376, "Connections: every node is a drawn wire; labels only name nodes. Wire crossings without a dot are NOT connected. "
             "Behavioural sources read other nodes BY NAME inside their expressions (no wire in SPICE either): "
             "V(PHI) V(FSW) V(BST) V(SD) I(Lr) I(VRT) V(OCH) V(PSS) V(K) V(OUT1) V(CCR) V(CCN) V(OPI) I(Dcc).", size=2)
T(-48, -336, "Grounds: node 0 = line neutral / simulation reference (also the reference of the behavioural primary controller); "
             "PGND = PFC/LLC power ground (via Rsense to the bridge return RTN); SGND = isolated secondary ground (tied to 0 by Riso = 10 Meg).", size=2)
T(-48, -296, "[B] = behavioural / idealised model kept as implemented (not physical circuitry): B-sources, the VCO, gate drivers, "
             "CC amplifier, S3C_PROT logic, LT1248 model without UVLO/ENABLE, fault-injection switches (idle).", size=2)
BOX(-48, -232, 1488, 856, "STAGE 1 - AC INPUT / EMI FILTER / RECTIFIER",
    "230 VAC source B1, line impedance, X-cap, CM choke (K1 = 0.99), Y-caps, NTC inrush limiter, bridge D1-D4")
BOX(1504, -232, 2352, 856, "STAGE 2 - PFC (power)", "boost Lboost, Q1, Dboost, bypass Dbyp, Rsense")
BOX(2368, -232, 2720, 856, "STAGE 3 - DC LINK", "400 V bus, Cbulk 180u")
BOX(2752, -232, 4448, 856, "STAGE 4 - LLC HALF-BRIDGE + RESONANT TANK",
    "QH/Q2 IPB65R420CFD, tank Cr 39n + Lr 65u + Lm = transformer primary Lp 320u; gate drivers BGH/BGL [B]")
T(2768, -40, "BGH:", size=1); T(2768, 0, "BGL:", size=1)
BOX(4464, -232, 4864, 1072, "STAGE 5 - TRANSFORMER", "KT: Lp, Ls1, Ls2, k = 0.999 (n = 8)")
T(4464 + 24, -232 + 112, "+ RECTIFIER (RB238NS100)", size=2)
BOX(4880, -232, 6400, 856, "STAGE 6 - OUTPUT FILTER / 24 V OUTPUT",
    "Co1 3000u, Lf 1u, Cfo 470u, Cm1/Cm2; load RL = 2.4 Ohm (10 A), shunt Rsh 3m; Ssc/Vscc = output-short injection [B], idle")
BOX(128, 880, 2720, 2144, "STAGE 2 - PFC CONTROLLER (LT1248, average current mode, 100 kHz)",
    "current loop Rf/Cz/Cp, voltage loop Rz/Cf/Cpv, bus sense Rtop/Rbot, separate OVP sense Rovt/Rovb (1 Meg / 19.1k)")
BOX(2752, 1104, 3264, 2160, "STAGE 8 - PROTECTION", "primary side [B]")
BOX(3280, 1104, 4224, 2160, "STAGE 7 - LLC CONTROL (primary) [B]", "RT pin, VCO 55-200 kHz, burst, phase")
BOX(4288, 1104, 6040, 2784, "STAGE 7 - FEEDBACK AND REGULATION (secondary)",
    "divider Rup/Rlow, LT1431 type III (Rz 120k, Cz 3.3n, Cp 22p), lead Rlead/Clead, PC817 opto, soft start")
BOX(6056, 1104, 8192, 2784, "STAGE 8 - PROTECTION CIRCUITS (secondary)",
    "CC loop with F1 clamp, Css reset, OVP divider, DC OK, protection logic S3C_PROT [B]")
# isolation barrier (graphic only)
LINES.append((4472, -232, 4472, 1088)); LINES.append((4472, 1088, 4256, 1088)); LINES.append((4256, 1088, 4256, 2784))
T(4280, 2808, "ISOLATION BARRIER (PC817, transformer); secondary SGND tied to 0 only by Riso", size=2)
# functional notes next to the behavioural parts
T(2864, 584, "BGH / BGL [B]: ideal gate drivers (V= expressions printed at the top of this stage);", size=1)
T(2864, 616, "they read V(PHI), V(FSW), V(BST), V(SD) by name; dead time Td = 250 ns", size=1)
T(3328, 1104 + 120, "", size=1)
T(3296, 2192 - 40, "VCO [B]: f_sw[kHz] = 1e5*I(VRT) via the opto current; boosted by V(OCH), V(PSS)", size=1)
T(2768, 2192 - 40, "Boch reads I(Lr) by name", size=1)
T(7280, 1856 + 24, "", size=1)
T(7232, 1264 - 104, "CC loop: gm amp Bccop reads V(CCR), V(CCN); Bccout reads V(OPI); Bcch = V(K)+0.3 (F1); Bccin = I(Dcc)", size=1)
T(6136, 2560, "Bdcr reads V(OUT1)", size=1)
T(6400, 336 - 48, "+24 V OUTPUT (OUT / RTNS)", size=2)
T(4720, 1064, "Riso: SGND-0", size=1)
# directives
DY = 2960
T(-48, DY - 80, "SPICE DIRECTIVES - copied verbatim from s4_0_smoke.net, original order (this integrated run did not converge: L-S4-1)", size=3)
for i, d in enumerate(DIRECTIVES):
    T(-48, DY + 32 * i, d.replace("µ", "u"), size=2, directive=True)
SHEET_H = DY + 32 * len(DIRECTIVES) + 120


# ---------------------------------------------------------------- horizontal spacing: widen stages 4-6
# Piecewise x shift applied to everything drawn (pure translation; no symbol straddles a breakpoint, which is
# asserted below, so every symbol moves rigidly and the wires between groups just get longer).
GAPS = [(4120, 96), (4620, 96), (4820, 64), (5376, 96), (5504, 96), (5650, 64)]


def X(x):
    return x + sum(g for b, g in GAPS if x > b)


def apply_gaps():
    global SHEET_W
    for s in PL.values():
        sh = {X(x) - x for x, y, d in s["pins"]} | {X(s["box"][0]) - s["box"][0], X(s["box"][2]) - s["box"][2]}
        assert len(sh) == 1, ("symbol straddles a gap breakpoint", s)
        k = sh.pop()
        s["x"] += k
        s["pins"] = [(x + k, y, d) for x, y, d in s["pins"]]
        b = s["box"]; s["box"] = (b[0] + k, b[1], b[2] + k, b[3])
    for w in WIRES:
        w[0], w[2] = X(w[0]), X(w[2])
    FLAGS[:] = [(X(x), y, n) for x, y, n in FLAGS]
    TEXTS[:] = [(X(x), y, j, sz, t) for x, y, j, sz, t in TEXTS]
    RECTS[:] = [(X(a), b, X(c), d) for a, b, c, d in RECTS]
    LINES[:] = [(X(a), b, X(c), d) for a, b, c, d in LINES]
    SHEET_W += sum(g for b, g in GAPS)


apply_gaps()


# =============================================================================================== checks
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
    out, err = [], []
    for w in WIRES:
        cut = sorted({p for p in pts if on_interior(p[0], p[1], w)}, key=lambda p: (abs(p[0] - w[0]) + abs(p[1] - w[1])))
        a = (w[0], w[1])
        for p in cut:
            out.append([a[0], a[1], p[0], p[1], w[4]]); a = p
        out.append([a[0], a[1], w[2], w[3], w[4]])
    return out, err


def check():
    errs, warns = [], []
    segs, _ = split_wires()
    # union-find over points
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
    byname = {}
    ends = {(s[0], s[1]) for s in segs} | {(s[2], s[3]) for s in segs}
    for x, y, n in FLAGS:
        if (x, y) not in ends:
            errs.append(f"flag {n} at {(x, y)} not on a wire end")
        f((x, y)); byname.setdefault(n, []).append((x, y))
    for n, pts in byname.items():
        for p in pts[1:]:
            u(pts[0], p)
    # intended nets
    comp_nets, net_comps = {}, {}
    for name, s in PL.items():
        nodes = ELEMS[name][0]
        for i, (x, y, d) in enumerate(s["pins"]):
            c = f((x, y))
            comp_nets.setdefault(c, set()).add(nodes[i])
            net_comps.setdefault(nodes[i], set()).add(c)
            if (x, y) not in ends and len(pinpts[(x, y)]) < 2:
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
    # wire tags agree with derived net
    for s in segs:
        c = f((s[0], s[1]))
        if c in comp_nets and s[4] not in comp_nets[c]:
            errs.append(f"wire tagged {s[4]} lies on net {sorted(comp_nets[c])}: {s[:4]}")
    # every placed element; every element placed
    missing = sorted(set(ELEMS) - set(PL))
    if missing:
        errs.append(f"elements not drawn: {missing}")
    # body crossings
    for name, s in PL.items():
        bx0, by0, bx1, by1 = s["box"]
        own = {(x, y): d for x, y, d in s["pins"]}
        for w in segs:
            x1, y1, x2, y2 = w[:4]
            for p, q in (((x1, y1), (x2, y2)), ((x2, y2), (x1, y1))):
                if p in own:
                    d = own[p]; v = (q[0] - p[0], q[1] - p[1])
                    break
            else:
                p = None
            if x1 == x2:
                ya, yb = sorted((y1, y2)); hit = bx0 < x1 < bx1 and ya < by1 and yb > by0
            else:
                xa, xb = sorted((x1, x2)); hit = by0 < y1 < by1 and xa < bx1 and xb > bx0
            if hit:
                if p is not None and v[0] * d[0] + v[1] * d[1] > 0 and v[0] * d[1] - v[1] * d[0] == 0:
                    continue
                errs.append(f"wire {w[:4]} ({w[4]}) crosses body of {name} {s['box']}")
    # collinear overlap of different nets, crossings
    cross = []
    for i, a in enumerate(segs):
        for b in segs[i + 1:]:
            if a[4] == b[4]:
                continue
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
                    cross.append((h[4], v[4], (v[0], h[1])))
    # pin exit stubs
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
        if t in (";", "!"):
            continue
        L.append(f"TEXT {x} {y} {j} {sz} {t}")
    for x0, y0, x1, y1 in RECTS:
        L.append(f"RECTANGLE Normal {x0} {y0} {x1} {y1} 2")
    for x0, y0, x1, y1 in LINES:
        L.append(f"LINE Normal {x0} {y0} {x1} {y1} 1")
    data = "\n".join(L) + "\n"
    data.encode("ascii")
    open(OUT, "w", encoding="latin-1", newline="\n").write(data)


if __name__ == "__main__":
    write_custom_symbols()
    errs, warns, cross, segs = check()
    rep = [f"source: {SRC}", f"elements in source: {len(ELEMS)}; drawn: {len(PL)}; directives: {len(DIRECTIVES)}",
           f"wire segments: {len(segs)}; labels: {len(FLAGS)}",
           f"geometric check: {len(errs)} errors, {len(warns)} warnings, {len(cross)} wire crossings (no dot, not connected)"]
    rep += ["ERROR " + e for e in errs] + ["warn  " + w for w in warns]
    rep += [f"cross {a} x {b} at {p}" for a, b, p in cross]
    open(os.path.join(HERE, TAG + "_layout_check.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("\n".join(rep[:4]))
    for e in errs[:60]:
        print("ERROR", e)
    if errs:
        sys.exit(1)
    write(segs)
    print("written", OUT)
