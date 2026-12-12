"""
make_schematics.py - LTspice .asc schematics for the stages that existed only as generated netlists (2026-12-04).

Source of truth: the FROZEN netlists (read only, never modified):
    S3b : Simulation/S3_LLC/S3b/S3b_adopted_reference.net   (C_z 3.3 nF, identical to the simulated t08_100_cz33)
    S3c : Simulation/S3_LLC/S3c/c0_reg.net                   (S3c protection bench, final F1/F2 protections, 10 A)
    S4  : Simulation/S4_System/s4c_r230.net                  (one-way cascade: recorded S2 bus as PWL -> LLC)

Method (no redesign): every element line of the netlist becomes one schematic symbol whose pins carry short stubs
ending in net-label FLAGs with the netlist node names. Connectivity is therefore the netlist's by construction.
The symbol's Value holds the element's full parameter text unchanged. Every directive line (.param .ic .tran .meas
.save .options .model .lib .include .func, the K coupling line) is copied verbatim as a SPICE-directive TEXT, in
the original order. Lines that the LTspice netlister generates itself from the symbols (.model D D, standard.dio/.mos
.lib lines, .backanno, .end) are not copied, to avoid duplicates. The three subcircuit instances (LT1431, PC817,
S3C_PROT) use symbols written here (Prefix X) whose pin SpiceOrder equals the node order of the netlist line.

Verification: verify_schematics.py netlists each .asc with LTspice and compares it line by line with the source.
Run: py -3.14 -I make_schematics.py
"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(SIM, "Tools"))
import asc_builder as AB  # noqa: E402

SOURCES = {
    "S3b_LLC_feedback_frozen": os.path.join(SIM, "S3_LLC", "S3b", "S3b_adopted_reference.net"),
    "S3c_LLC_protection_frozen": os.path.join(SIM, "S3_LLC", "S3c", "c0_reg.net"),
    "S4_one_way_cascade_r230": os.path.join(SIM, "S4_System", "s4c_r230.net"),
}
AUTO = re.compile(r"^(\.model (D D|NMOS NMOS|PMOS PMOS)|\.lib .*standard\.(dio|mos)|\.backanno|\.end)\s*$", re.I)

# custom subcircuit symbols: name -> (subckt, [pin names in SpiceOrder])
XSYM = {
    "LT1431_8pin": ("LT1431", ["COLL", "COMP", "K", "RT", "GND1", "GND2", "RM", "REF"]),
    "PC817_4pin": ("PC817", ["A", "K", "C", "E"]),
    "S3C_PROT_blk": ("S3C_PROT", ["SHV", "CCI", "OVS", "DCR", "SD", "OLF", "CCF", "HOL", "HCC", "TOL", "TCC", "TRS", "DOK", "G"]),
}
PITCH = 64


def xsym_geom(pins):
    n = len(pins); nl = (n + 1) // 2; nr = n - nl
    h = max(nl, nr) * PITCH + PITCH
    g = []
    for i, p in enumerate(pins):
        if i < nl:
            g.append((p, -64, PITCH * (i + 1), (-1, 0)))
        else:
            g.append((p, 64, PITCH * (i - nl + 1), (1, 0)))
    return {"pins": g, "box": (-64, 0, 64, h)}, nl, h


def write_asy(name, subckt, pins):
    geom, nl, h = xsym_geom(pins)
    L = ["Version 4", "SymbolType CELL", f"RECTANGLE Normal -48 16 48 {h - 16}",
         "WINDOW 0 0 0 Bottom 2", f"WINDOW 3 0 {h} Top 2", "WINDOW 39 0 %d Top 2" % (h + 24),
         f"SYMATTR Value {subckt}", "SYMATTR Prefix X",
         f"SYMATTR Description {subckt} subcircuit; pin order = node order of the frozen netlist line (make_schematics.py)"]
    for k, (p, x, y, d) in enumerate(geom["pins"]):
        L += [f"LINE Normal {x} {y} {48 if x > 0 else -48} {y}",
              f"PIN {x} {y} {'LEFT' if x < 0 else 'RIGHT'} 8", f"PINATTR PinName {p}", f"PINATTR SpiceOrder {k + 1}"]
    open(os.path.join(HERE, name + ".asy"), "w", encoding="latin-1", newline="\n").write("\n".join(L) + "\n")
    AB.SYM[name] = geom


# symbol choice per element; pins listed in the netlist node order
def symbol_for(name, nodes):
    p = name[0].upper()
    if name.startswith("M§"):
        return "nmos", ["D", "G", "S"], name[2:]          # VDMOS 3-pin symbol; netlister writes D G S S
    if p == "X":
        for s, (sub, pins) in XSYM.items():
            if len(pins) == len(nodes) and NETSUB[name] == sub:
                return s, pins, name
        raise KeyError(name)
    table = {"R": ("res", ["A", "B"]), "C": ("cap", ["A", "B"]), "L": ("ind", ["A", "B"]),
             "V": ("voltage", ["+", "-"]), "S": ("sw", ["A", "B", "NC+", "NC-"])}
    if p == "D":
        return ("schottky" if "RB238" in LINEVAL[name] else "diode"), ["+", "-"], name
    if p == "B":
        return ("bv" if LINEVAL[name].lstrip().upper().startswith("V=") else "bi"), ["+", "-"], name
    s, pins = table[p]
    return s, pins, name


AB.SYM["sw"] = {"pins": [("A", 0, 16, (0, -1)), ("B", 0, 96, (0, 1)), ("NC+", -48, 80, (-1, 0)),
                         ("NC-", -48, 32, (-1, 0))], "box": (-48, 16, 32, 96)}
AB.SYM["schottky"] = AB.SYM["diode"]

GROUPS = [
    ("POWER STAGE (S3a, approved): half-bridge, resonant tank, transformer, rectifier, output filter, load",
     "VBUS Q1 M§Q1 M§Q2 BGH RGH BGL RGL Cr Lr Lp Ls1 Ls2 D1 D2 Riso Co1 Lf Cf RL Rsh Cm1 Cm2".split()),
    ("S3b FEEDBACK (secondary, SGND): divider, LT1431 type III (Rz 120k, Cz 3.3n, Cp 22p), opto PC817, soft start",
     "Vinj Rup Rlow Rlead Clead X2 Rnc Rnt Rnm Rz Cz Cp Vbias Rled Rb X1 SLED Css Dss Rss".split()),
    ("S3b CONTROLLER (primary, behavioural [C]): RT pin, VCO with 55 kHz floor / 200 kHz clamp, burst",
     "VRT Rfmin BF BBN RBS CBS Bphi Cphi Rphi".split()),
    ("S3c D1 CC LOOP (secondary) with F1 tracking clamp Bcch = V(K)+0.3",
     "Vccr Rccin Rccf Cccf Bccop Rccop Cccop Dcl1 Dcl2 Bcch Vccl Bccout Dcc Bccin".split()),
    ("S3c D2 FAST OCP (|I_Lr| > 5.5 A) and D5 RESTART SOFT START / C_ss RESET",
     "Coch Boch Roch Cpss Bpss Rpss Scsr".split()),
    ("S3c D6 OVP DIVIDER, D7 DC OK, PROTECTION LOGIC S3C_PROT (S3c_prot.sub, F2 qualifier inside, sha256 0f38cd9c...)",
     "Rov1 Rov2 Bdcr Vdka Sdok Rdkb XP".split()),
    ("FAULT INJECTION (idle in this bench): LED switch, output short", "Vledc Vscc Ssc".split()),
]


def parse(path):
    raw = open(path, "rb").read()
    try:
        txt = raw.decode("utf-8")          # LTspice 26 writes the netlist as UTF-8 (§, µ)
    except UnicodeDecodeError:
        txt = raw.decode("latin-1")
    lines = txt.splitlines()
    elems, direc = [], []
    for l in lines[1:]:
        s = l.strip()
        if not s:
            continue
        if s.startswith(".") or s.startswith("*") or re.match(r"^K\w*\s", s):
            if s.startswith("*") or AUTO.match(s):
                continue
            direc.append(s)
            continue
        tok = s.split()
        name = tok[0]
        if name.startswith("X"):
            # X name n1 .. nk SUBCKT [params]: subckt = first token that is a known subckt name
            k = next(i for i, t in enumerate(tok) if t in ("LT1431", "PC817", "S3C_PROT"))
            nodes, val = tok[1:k], " ".join(tok[k:])
            NETSUB[name] = tok[k]
        elif name.startswith("M§"):
            nodes, val = tok[1:4], " ".join(tok[5:])
            assert tok[3] == tok[4], s                     # 3-pin VDMOS: source = bulk
        elif name[0] in "S":
            nodes, val = tok[1:5], " ".join(tok[5:])
        else:
            nodes, val = tok[1:3], " ".join(tok[3:])
        LINEVAL[name] = val
        elems.append((name, nodes, val))
    return elems, direc


NETSUB, LINEVAL = {}, {}


def build(tag, src):
    NETSUB.clear(); LINEVAL.clear()
    elems, direc = parse(src)
    s = AB.Schematic(w=4000, h=3000)
    by = {e[0]: e for e in elems}
    placed = set()
    title = {"S3b_LLC_feedback_frozen": "S3b LLC closed loop - FROZEN design (C_z = 3.3 nF), drawn from S3b_adopted_reference.net",
             "S3c_LLC_protection_frozen": "S3c LLC with protections - FROZEN design (F1 + F2), drawn from S3c/c0_reg.net (10 A, protections idle)",
             "S4_one_way_cascade_r230": ("S4 ONE-WAY COUPLED CASCADE (NOT an integrated PFC-LLC simulation): VBUS = PWL of the RECORDED S2 PFC bus "
                                         "V(BUS)-V(PGND) from S2_T01_Steady_c2.raw (230 VAC, 250 W sink) driving the frozen S3c LLC")}[tag]
    s.text(0, -320, title, directive=False, size=3)
    s.text(0, -256, "Generated by Simulation/Schematics/make_schematics.py from the frozen netlist (connectivity by net labels; "
                    "values and directives copied unchanged). Verified by verify_schematics.py.", directive=False, size=2)
    if tag.startswith("S4"):
        s.text(0, -208, "The LLC cannot act back on the PFC: bus ripple from the LLC input current, PFC-LLC loop interaction and "
                        "system start-up are NOT represented (doc 11 s6.2). The integrated netlist failed (L-S4-1).", directive=False, size=2)
    y0 = 0
    for gtitle, names in GROUPS:
        row = [n for n in names if n in by and n not in placed]
        if not row:
            continue
        s.text(0, y0, gtitle, directive=False, size=2)
        x, y = 160, y0 + 96
        rowh = 0
        for n in row:
            name, nodes, val = by[n]
            sym, pins, inst = symbol_for(name, nodes)
            g = AB.SYM[sym]
            ext_w = max(px for _, px, _, _ in g["pins"]) - min(px for _, px, _, _ in g["pins"])
            if x + ext_w + 320 > 3800:
                x, y = 160, y + rowh + 256; rowh = 0
            xo = x - min(0, min(px for _, px, _, _ in g["pins"])) + 96
            val = val.replace("µ", "u")
            if sym in XSYM:
                sub = XSYM[sym][0]
                rest = val[len(sub):].strip()
                ppos = s.place(sym, inst, xo, y, value=sub, attrs=([("SpiceLine", rest)] if rest else []))
            else:
                ppos = s.place(sym, inst, xo, y, value=val, attrs=[("WINDOW", "0 40 8 Left 2"), ("WINDOW", "3 40 104 Left 1")]
                               if sym in ("res", "cap", "ind", "diode", "schottky") else [])
            for pn, node in zip(pins, nodes):
                px, py = ppos[pn]
                d = next(dd for (nm, _, _, dd) in g["pins"] if nm == pn)
                ex, ey = px + 48 * d[0], py + 48 * d[1]
                s.wire((px, py), (ex, ey))
                s.flag(ex, ey, node)
            gh = max(py for _, _, py, _ in g["pins"]) + 96
            rowh = max(rowh, gh)
            x = xo + max(px for _, px, _, _ in g["pins"]) + 320
            placed.add(n)
        y0 = y + rowh + 224
    missing = [e[0] for e in elems if e[0] not in placed]
    assert not missing, ("elements not assigned to a group", missing)
    s.text(0, y0, "SPICE DIRECTIVES (copied verbatim from the frozen netlist, original order)", directive=False, size=2)
    for i, d in enumerate(direc):
        s.text(0, y0 + 48 + 32 * i, d.replace("µ", "u"), directive=True, size=1)
    s.h = y0 + 48 + 32 * len(direc) + 64
    out = os.path.join(HERE, tag + ".asc")
    w = s.write(out)
    return out, len(elems), len(direc), w


if __name__ == "__main__":
    for name, (sub, pins) in XSYM.items():
        write_asy(name, sub, pins)
    for tag, src in SOURCES.items():
        out, ne, nd, w = build(tag, src)
        print(f"{tag}: {ne} elements, {nd} directives -> {out}; layout warnings: {len(w)}")
