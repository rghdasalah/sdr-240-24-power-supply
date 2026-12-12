"""demo_asc.py - builds the presentation-ready, fully wired LTspice schematics of the live demonstrations.

It reuses the drawing framework of Simulation/Final_Integrated_Schematic/_build/make_final_schematic.py (read only:
symbol geometry, put/W/F placement API, union-find geometric check, .asc writer). The original file is not modified;
its text is patched in memory and executed in a private namespace.

  llc  : RunKits/4_S3_LLC_L6599A/C4_p0_full.net  -> Live_Demo_Files/03_LLC_Stage_400V_10A/
         (layout of the LLC half = the verified D5 layout; the PFC/front end is replaced by the bench source VBUS)
  ovl  : RunKits/4_S3_LLC_L6599A/C4t_t1_ovl13.net -> Live_Demo_Files/01_Overload_Protection_13A/
  ovp  : RunKits/4_S3_LLC_L6599A/C4t_t4_ovp.net   -> Live_Demo_Files/02_Overvoltage_Protection/
Run with:  py -3.14 -I demo_asc.py llc|ovl|ovp
Every element, value and directive is copied from the source netlist; verify_demo.py then netlists the .asc with
LTspice and compares it with the source.
"""
import os, sys, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
PRES = os.path.abspath(os.path.join(HERE, ".."))
PROJ = os.path.abspath(os.path.join(PRES, ".."))
FW = os.path.join(PROJ, "Simulation", "Final_Integrated_Schematic", "_build", "make_final_schematic.py")
KIT = os.path.join(PROJ, "RunKits", "4_S3_LLC_L6599A")
DEMOS = {
    "llc": ("C4_p0_full.net", "03_LLC_Stage_400V_10A", "SDR240_Demo3_LLC_400V_10A"),
    "ovl": ("C4t_t1_ovl13.net", "01_Overload_Protection_13A", "SDR240_Demo1_Overload_13A"),
    "ovp": ("C4t_t4_ovp.net", "02_Overvoltage_Protection", "SDR240_Demo2_OVP"),
}
KIT_FILES = {"llc": ["L6599A_macro.sub", "C4_secprot.sub"], "ovl": ["L6599A_macro.sub", "C4_secprot.sub"],
             "ovp": ["L6599A_macro.sub", "C4_secprot.sub"]}


def section(txt, start, end=None):
    a = txt.index(start)
    b = txt.index(end, a) if end else len(txt)
    return txt[a:b]


def framework_text(src_net, outdir, tag):
    t = open(FW, encoding="utf-8").read()
    t = t.replace('HERE = os.path.dirname(os.path.abspath(__file__))', f'HERE = r"{HERE}"')
    t = t.replace('OUTDIR = os.path.abspath(os.path.join(HERE, ".."))', f'OUTDIR = r"{outdir}"')
    t = t.replace('PROJ = os.path.abspath(os.path.join(OUTDIR, "..", ".."))', f'PROJ = r"{PROJ}"')
    old = 'SRC = os.path.join(SIM, "S4_System", "D", "D5_p1_230_full.net")'
    assert old in t
    t = t.replace(old, f'SRC = r"{src_net}"')
    t = t.replace('TAG = "SDR240_Final_Integrated_System"', f'TAG = "{tag}"')
    m0 = t.index("MODEL_COPIES = {"); m1 = t.index("}\n", m0) + 2
    t = t[:m0] + "MODEL_COPIES = {}\n" + t[m1:]
    head = t[:t.index("# =============================================================================================== LAYOUT")]
    checks = section(t, "# =============================================================================================== checks",
                     "RECTS2, LINES2 = [], []")
    tail = section(t, "def copy_models():", 'if __name__ == "__main__":')
    layout = section(t, "# =============================================================================================== LAYOUT",
                     "# =============================================================================================== checks")
    return head, layout, checks, tail


# ------------------------------------------------------------------------------------------------ annotations
ANN_COMMON = r'''
RECTS2, LINES2 = [], []
def _dirs_block(y0, x0=0, colw=1250, ncol=2, title_txt="SPICE DIRECTIVES - verbatim from the source netlist"):
    T(x0, y0 - 64, title_txt, size=3)
    dirs = [portable(d).replace("µ", "u") for d in DIRECTIVES]
    long_ = [i for i, d in enumerate(dirs) if len(d) > 120]
    short = [i for i in range(len(dirs)) if i not in long_]
    per = -(-len(short) // ncol); pos = {}
    for k, i in enumerate(short):
        pos[i] = (x0 + (k // per) * colw, y0 + 32 * (k % per))
    yl = y0 + 32 * per + 48
    for k, i in enumerate(long_):
        pos[i] = (x0, yl + 32 * k)
    for i, d in enumerate(dirs):
        T(pos[i][0], pos[i][1], d, size=2, directive=True)
    return yl + 32 * len(long_) + 120
'''

ANN_LLC = ANN_COMMON + r'''
YT = 160 - 112 - 64
POWER = [(2560, 3100, "1 400 V DC BUS (bench source)", "VBUS = 400 V + 9.55 V 100 Hz ripple, replaces the PFC stage"),
         (3200, 3640, "2 LLC HALF-BRIDGE + TANK", "Q1/Q2, Lr 65 uH, Lp 320 uH, Cr 39 nF"),
         (3744, 3990, "3 TRANSFORMER + RECTIFIER", "Ls1/Ls2 centre tap, D1/D2"),
         (4080, 4600, "4 OUTPUT FILTER", "Co1, Lf, Cf, Cm1, Cm2"),
         (4640, 5240, "5 DC OUTPUT 24 V / 10 A + LOAD", "RL 2.4 ohm, Rsh 3 mohm; Ssc/Bload fault fixtures (idle)")]
for i, (x0, x1, t_, sub) in enumerate(POWER):
    yt = YT - (64 if i % 2 else 0)
    T(x0, yt, t_, size=3); T(x0, yt + 28, sub, size=1); LINES2.append((x0, yt + 48, x1, yt + 48, 2))
T(2560, YT - 300, "SDR-240-24  LIVE DEMO 3  -  LLC STAGE WITH THE L6599A AND THE PROTECTION BOARD  (400 V bus, 24 V / 10 A)", size=4)
T(2560, YT - 240, "Wired copy of RunKits/4_S3_LLC_L6599A/C4_p0_full.net (doc 15 s4.3). Same parts, values and directives; "
  "LLC layout identical to the final integrated schematic.", size=2)
T(2560, YT - 200, "Run, then plot V(out)-V(sgnd), I(Lr), V(sw), V(xu1:fsw). Expected: 23.997 V, 43 mV p-p, 100.9 kHz, eta 96.1 % "
  "(.meas results: View > SPICE Error Log). CPU time about 10 min.", size=2)
T(2592, 830, "LLC CONTROLLER - L6599A macro-model (primary)", size=3)
T(4432, 980, "SECONDARY FEEDBACK - LT1431 + PC817 opto", size=3)
T(4864, 1730, "SECONDARY PROTECTION - C4SEC", size=3)
bot = max(max(s["box"][3] for s in PL.values()), max(max(w[1], w[3]) for w in WIRES)) + 96
ISO = [(3728, YT + 80), (3728, 800), (4256, 800), (4256, bot)]
for a, b in zip(ISO, ISO[1:]):
    LINES2.append((a[0], a[1], b[0], b[1], 1))
T(3712, YT + 112, "PRIMARY", size=2, just="Right"); T(3744, YT + 112, "SECONDARY (SGND)", size=2)
T(4272, bot, "ISOLATION BOUNDARY - only Riso 10 Meg and the optocouplers X1/X3 cross it", size=2)
SHEET_H = _dirs_block(bot + 160, x0=2560)
SHEET_W = 6400
'''

ANN_PROT = r'''
T(160, 40, TITLE, size=4)
T(160, 100, SUB1, size=2)
T(160, 136, SUB2, size=2)
T(560, 330, "PRIMARY: L6599A (not switching - run state only)", size=3)
T(1820, 760, "SECONDARY: protection board C4SEC", size=3)
T(1820, 1900, LOADTXT, size=2)
LINES2.append((1700, 300, 1700, 2000, 1))
T(1684, 1960, "PRIMARY", size=2, just="Right"); T(1716, 1960, "SECONDARY (SGND)", size=2)
T(1716, 1996, "VSG ties SGND to 0 in this bench only (no switching stage here)", size=1)
SHEET_H = _dirs_block(2200, x0=160, colw=1400)
SHEET_W = 3400
'''


def layout_llc(layout):
    a = layout.index("# ------------------------------------------------------------ STAGE 1")
    b = layout.index("# ------------------------------------------------------------ STAGE 4")
    new = '''
# ------------------------------------------------------------ DEMO: bench DC bus source replaces stages 1-3
put("VBUS", 1, (2720, 304), "D", win=["0 40 40 Left 2", "3 -400 136 Left 2"])
W("BUS", P("VBUS", 1), (2720, 160), (2944, 160), (3280, 160)); F("BUS", 2832, 160)
gdown("VBUS", 2)
'''
    out = layout[:a] + new + layout[b:]
    for l in ('put("Cyiso", 1, (4048, 768), "D", win=["0 -8 8 Right 2", "3 -8 40 Right 2"])\n',
              'W("SGND", (4048, 720), P("Cyiso", 1)); gdown("Cyiso", 2)\n'):
        assert l in out, l
        out = out.replace(l, "")
    out = out.replace('W("SGND", (4048, 720), (4112, 720),', 'W("SGND", (4112, 720),')
    return out


def layout_prot(kind):
    L = r'''
# ---------------- primary: L6599A with its timing parts (centre (1000,1000))
put("XU1", 10, (952, 1432), "R0")
u = {n: P("XU1", i + 1) for i, n in enumerate(["CSS", "DELAY", "CF", "RFMIN", "STBY", "ISEN", "LINE", "DIS", "PFCSTOP",
                                               "GND", "LVG", "VCC", "OUT", "HVG", "VBOOT"])}
gdown("XU1", 8); gdown("XU1", 10)
W("CF", u["CF"], (1048, 1496)); F("CF", 1048, 1496)
W("HVG", u["HVG"], (856, 504)); F("HVG", 856, 504)
W("LVG", u["LVG"], (952, 504)); F("LVG", 952, 504)
W("OUT", u["OUT"], (1048, 400), (1144, 400), (1240, 400)); F("OUT", 1096, 400)
W("OUT", (1240, 400), (1240, 448)); put("ROUT", 1, (1240, 448), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"]); gdown("ROUT", 2)
put("CBOOT", 1, (1144, 528), "U", win=["0 24 -56 Left 2", "3 24 -24 Left 1"])
W("VBOOT", u["VBOOT"], P("CBOOT", 1)); W("OUT", P("CBOOT", 2), (1144, 400)); F("VBOOT", 1144, 552)
W("0", u["ISEN"], (1288, 648), (1288, 704)); GND(1288, 704)
W("LINE", u["LINE"], (640, 824), (640, 880)); F("LINE", 704, 824)
put("VLIN", 1, (640, 880), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 2"]); gdown("VLIN", 2)
W("PFS", u["PFCSTOP"], (560, 1080), (560, 1112)); F("PFS", 680, 1080)
put("RPFS", 1, (560, 1192), "U", win=["0 -8 -72 Right 2", "3 -8 -40 Right 2"])
W("VCC", u["VCC"], (560, 1256), (400, 1256), (320, 1256)); W("VCC", P("RPFS", 1), (560, 1256)); F("VCC", 680, 1256)
put("VVCC", 1, (400, 1304), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 2"]); W("VCC", (400, 1256), P("VVCC", 1)); gdown("VVCC", 2)
W("STBY", u["STBY"], (1400, 904), (1400, 952)); F("STBY", 1312, 904)
put("RSTB", 1, (1400, 952), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("RFMIN", P("RSTB", 2), (1400, 1080), (1400, 1120)); W("RFMIN", u["RFMIN"], (1400, 1080), (1520, 1080), (1520, 1120)); F("RFMIN", 1312, 1080)
put("RFMN", 1, (1520, 1120), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"]); gdown("RFMN", 2)
put("RSSX", 1, (1400, 1120), "D", win=["0 -8 40 Right 2", "3 -8 72 Right 2"])
W("CSS", P("RSSX", 2), (1400, 1256), (1400, 1304)); W("CSS", u["CSS"], (1400, 1256)); F("CSS", 1312, 1256)
put("CSSX", 1, (1400, 1304), "D", win=["0 24 8 Left 2", "3 24 40 Left 2"]); gdown("CSSX", 2)
W("DELAY", u["DELAY"], (1144, 1520), (1288, 1520), (1440, 1520), (1600, 1520)); F("DELAY", 1200, 1520)
put("CDLY", 1, (1288, 1560), "D", win=["0 24 8 Left 2", "3 24 40 Left 2"]); W("DELAY", (1288, 1520), P("CDLY", 1)); gdown("CDLY", 2)
put("RDLY", 1, (1440, 1560), "D", win=["0 -8 40 Right 2", "3 -8 72 Right 2"]); W("DELAY", (1440, 1520), P("RDLY", 1)); gdown("RDLY", 2)
# fault opto X3: transistor C/E on the primary (left), LED on the secondary (right)
put("X3", 4, (1600, 1520), "M180")
W("FC", P("X3", 3), (1536, 1584), (1536, 1640), (1536, 1680)); F("FC", 1536, 1612)
put("RFC", 2, (1536, 1680), "U", win=["0 36 -72 Left 2", "3 36 -40 Left 2"])
W("VCC", P("RFC", 1), (1536, 1840), (320, 1840), (320, 1256))
W("FC", (1536, 1640), (1488, 1640), (1488, 1680))
put("DZFC", 2, (1488, 1680), "U", win=["0 -8 -64 Right 2", "3 -8 -32 Right 2"]); gdown("DZFC", 1)
# ---------------- secondary: protection board C4SEC (centre (2200,1500))
put("XS", 7, (1976, 1564), "R0")
W("FLA", P("X3", 1), (1880, 1520), (1880, 1564), P("XS", 7)); F("FLA", 1880, 1540)
W("SGND", P("X3", 2), (1840, 1584), (1840, 1640)); F("SGND", 1840, 1640)
W("VB", P("XS", 5), (1928, 1372), (1928, 1140), (1880, 1140), (1880, 1180)); F("VB", 1928, 1260)
put("VB", 1, (1880, 1180), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 2"]); sgdown("VB", 2)
put("VSG", 1, (1960, 1700), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 2"])
W("SGND", P("VSG", 1), (1960, 1660)); F("SGND", 1960, 1660); gdown("VSG", 2)
sgdown("XS", 6)
W("DOK", P("XS", 8), (2520, 1628), (2520, 1660)); F("DOK", 2472, 1628)
put("RDOK", 1, (2520, 1660), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"]); sgdown("RDOK", 2)
W("K", P("XS", 3), (2072, 1120), (2072, 984)); F("K", 2072, 1180)
put("Dcc", 1, (2120, 1120), "R", win=["0 32 -16 VTop 2", "3 64 -16 VTop 2"])
W("K", (2072, 1120), P("Dcc", 1))
W("CCO", P("Dcc", 2), (2264, 1120), P("XS", 4)); F("CCO", 2264, 1180)
put("RKS", 1, (2072, 904), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"])
W("KS", P("RKS", 1), (2072, 860), (1960, 860), (1960, 880)); F("KS", 2016, 860)
put("VKS", 1, (1960, 880), "D", win=["0 -40 40 Right 2", "3 -40 72 Right 2"]); sgdown("VKS", 2)
W("RTNS", P("XS", 1), (2560, 1372), (2560, 1400)); F("RTNS", 2490, 1372)
W("OUT1", P("XS", 2), (2456, 1436), (2456, 1560), (2720, 1560)); F("OUT1", 2588, 1560)
'''
    if kind == "ovl":
        L += r'''
put("BRT", 1, (2560, 1400), "D", win=["0 40 24 Left 2", "3 40 56 Left 1"]); sgdown("BRT", 2)
put("CO1", 1, (2720, 1600), "D", win=["0 24 8 Left 2", "3 24 40 Left 2"]); W("OUT1", (2720, 1560), P("CO1", 1)); sgdown("CO1", 2)
put("RO1", 2, (2800, 1560), "L", win=["0 0 -24 VBottom 2", "3 32 -24 VTop 2"]); W("OUT1", (2720, 1560), P("RO1", 2))
W("O1S", P("RO1", 1), (2960, 1560), (2960, 1600)); F("O1S", 2920, 1560)
put("BO1", 1, (2960, 1600), "D", win=["0 40 24 Left 2", "3 40 56 Left 1"]); sgdown("BO1", 2)
put("VIP", 1, (2800, 1300), "D", win=["0 40 24 Left 2", "3 40 56 Left 1"]); gdown("VIP", 2)
W("IP", P("VIP", 1), (2800, 1260)); F("IP", 2800, 1260)
'''
    else:
        L += r'''
put("VRTN", 1, (2560, 1400), "D", win=["0 40 24 Left 2", "3 40 56 Left 2"]); sgdown("VRTN", 2)
W("OUT1", (2720, 1560), (2840, 1560), (2960, 1560), (2960, 1600))
put("COU", 1, (2720, 1600), "D", win=["0 24 8 Left 2", "3 24 40 Left 2"]); W("OUT1", (2720, 1560), P("COU", 1)); sgdown("COU", 2)
put("ROU", 1, (2840, 1600), "D", win=["0 36 40 Left 2", "3 36 72 Left 2"]); W("OUT1", (2840, 1560), P("ROU", 1)); sgdown("ROU", 2)
put("BOU", 1, (2960, 1680), "U", win=["0 40 -40 Left 2", "3 40 -8 Left 1"]); sgdown("BOU", 1)
'''
    return L


TEXTS_PROT = {
    "ovl": dict(TITLE="SDR-240-24  LIVE DEMO 1  -  OVERLOAD PROTECTION (13 A): FAULT TIMER, SHUTDOWN, AUTO-RESTART",
                SUB1="Wired copy of RunKits/4_S3_LLC_L6599A/C4t_t1_ovl13.net (doc 15 s4.2). Real time scale. No switching: the converter "
                     "is represented by its output current, gated by the L6599A run state.",
                SUB2="Plot V(rtns)/3m (output current), V(xs:tmr), V(DELAY), V(xu1:run). Expected: trip 3.12 s after the overload, "
                     "1.03 s off, restart, trip again 3.12 s. CPU time a few seconds.",
                LOADTXT="LOAD: VIP = demanded current (10 A, 13 A from 0.5 s); BRT = 3 mohm shunt voltage; BO1/RO1/CO1 = 24 V output"),
    "ovp": dict(TITLE="SDR-240-24  LIVE DEMO 2  -  OUTPUT OVER-VOLTAGE PROTECTION: TRIP, HICCUP, AUTO-RESTART",
                SUB1="Wired copy of RunKits/4_S3_LLC_L6599A/C4t_t4_ovp.net (doc 15 s4.2). Real time scale. No switching: while the IC runs, "
                     "the output rises by 8 V/s (feedback lost); when it stops, the output decays.",
                SUB2="Plot V(out1), V(xs:ovo), V(DELAY), V(xu1:run). Expected: trip at 30.94 V, stop, 1.34 s off, restart, trip again. "
                     "CPU time a few seconds.",
                LOADTXT="OUTPUT MODEL: BOU charges COU while the IC runs; ROU = no-load bleed (tau 3.47 s); VRTN = shunt (0 A)"),
}


def build(kind):
    src_name, folder, tag = DEMOS[kind]
    outdir = os.path.join(PRES, "Live_Demo_Files", folder)
    os.makedirs(outdir, exist_ok=True)
    head, layout, checks, tail = framework_text(os.path.join(KIT, src_name), outdir, tag)
    if kind != "llc":
        # no MOSFET symbol on these sheets, so the netlister will not add standard.mos by itself, but the C4SEC
        # sub-circuit needs it (2N7002): keep the source's ".lib standard.mos" line as a drawn directive.
        old = r"\.lib .*standard\.(dio|mos)"
        assert old in head
        head = head.replace(old, r"\.lib .*standard\.dio")
    if kind == "llc":
        lay, ann = layout_llc(layout), ANN_LLC
    else:
        lay = layout_prot(kind)
        ann = "\n".join(f"{k} = {v!r}" for k, v in TEXTS_PROT[kind].items()) + "\n" + ANN_COMMON + ANN_PROT
    code = head + lay + checks + ann + "\n" + tail
    ns = {"__name__": "demo"}
    exec(compile(code, f"<demo {kind}>", "exec"), ns)
    errs, warns, cross, segs = ns["check"]()
    rep = [f"source: {ns['SRC']}", f"elements in source: {len(ns['ELEMS'])}; drawn: {len(ns['PL'])}; directives: {len(ns['DIRECTIVES'])}",
           f"wire segments: {len(segs)}; labels/ground flags: {len(ns['FLAGS'])}",
           f"geometric check: {len(errs)} errors, {len(warns)} warnings, {len(cross)} wire crossings (no dot = not connected)"]
    rep += ["ERROR " + e for e in errs] + ["warn  " + w for w in warns] + [f"cross {a} x {b} at {p}" for a, b, p in cross]
    open(os.path.join(outdir, "_layout_check.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("\n".join(rep[:4]))
    for e in errs[:60]:
        print("ERROR", e)
    if errs:
        sys.exit(1)
    ns["write_custom_symbols"](); ns["write"](segs)
    for f in KIT_FILES[kind]:
        shutil.copyfile(os.path.join(KIT, f), os.path.join(outdir, f))
    if os.path.exists(os.path.join(outdir, "NTC_5R.asy")):
        os.remove(os.path.join(outdir, "NTC_5R.asy"))
    print("written", ns["OUT"])


if __name__ == "__main__":
    for k in sys.argv[1:]:
        build(k)
