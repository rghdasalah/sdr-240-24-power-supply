# annotations.py - graphic-only items (comments, lines). Executed by make_final_schematic.py after the electrical
# layout; it adds nothing electrical. Titles are placed by searching for a spot that collides with no wire, symbol
# body, net label or earlier text (text-size budget from SCHEMATIC-REFERENCE: ~8 px/char and ~16 px high at size 2).

CH = {1: (6, 12), 2: (8, 16), 3: (12, 24), 4: (16, 32)}     # (px per char, height) budget per font size
OCC = []                                                     # occupied rectangles


def _occupy_drawing():
    for s in PL.values():
        OCC.append(tuple(s["box"]))
    for w in WIRES:
        x1, y1, x2, y2 = w[:4]
        OCC.append((min(x1, x2) - 4, min(y1, y2) - 4, max(x1, x2) + 4, max(y1, y2) + 4))
    for x, y, n in FLAGS:
        OCC.append((x - 8 - 8 * len(n), y - 24, x + 8 + 8 * len(n), y + 24))


def _tbox(x, y, s, size, just="Left"):
    cw, h = CH[size]
    w = cw * len(s)
    x0 = x if just == "Left" else x - w
    return (x0 - 8, y - h // 2 - 6, x0 + w + 8, y + h // 2 + 6)


def _free(b):
    return all(b[2] <= o[0] or o[2] <= b[0] or b[3] <= o[1] or o[3] <= b[1] for o in OCC)


def title(x, y, s, size=3, search=((0, 0),), just="Left"):
    for dx, dy in search:
        b = _tbox(x + dx, y + dy, s, size, just)
        if _free(b):
            T(x + dx, y + dy, s, size=size, just=just); OCC.append(b); return (x + dx, y + dy)
    raise SystemExit(f"annotation: no free place for title {s!r} near {(x, y)}")


def LINE_(x0, y0, x1, y1, style=2):
    LINES2.append((x0, y0, x1, y1, style))


_occupy_drawing()
top = min(min(s["box"][1] for s in PL.values()), min(min(w[1], w[3]) for w in WIRES))
YT = top - 112          # power-path title row
UP = [(0, -32 * k) for k in range(0, 40)]
AROUND = sorted([(dx, dy) for dy in range(-320, 1601, 16) for dx in range(-384, 641, 32)], key=lambda p: abs(p[0]) + 2 * abs(p[1]))

# ---- power path, left to right (titles over each stage, a dotted bracket under each title)
POWER = [(64, 976, "1 AC INPUT + EMI FILTER", "230 VAC 50 Hz source, line impedance, X/Y caps, CM choke"),
         (1008, 1110, "2 INRUSH", "NTC 5R"),
         (1136, 1470, "3 BRIDGE RECTIFIER", "DB1-DB4, line-sense diodes"),
         (1504, 2430, "4 BOOST PFC POWER STAGE", "Cin, Rsense, Lboost, QP, Dboost, Dbyp"),
         (2440, 3000, "5 400 V DC BUS", "Cbulk, bus dividers, line-sense string"),
         (3200, 3640, "6 LLC HALF-BRIDGE + TANK", "Q1/Q2, Lr, Lp, Cr"),
         (3744, 3990, "7 TRANSFORMER + RECTIFIER", "Ls1/Ls2 centre tap, D1/D2"),
         (4080, 4600, "8 OUTPUT FILTER", "Co1, Lf, Cf, Cm1, Cm2"),
         (4640, 5240, "9 DC OUTPUT 24 V / 10 A + LOAD", "test fixtures: Vscc/Ssc short, Bload step, RL, Rsh")]
for i, (x0, x1, t, sub) in enumerate(POWER):
    yt = YT - (64 if i % 2 else 0)          # stagger alternate titles so long ones never touch
    T(x0, yt, t, size=3); OCC.append(_tbox(x0, yt, t, 3))
    T(x0, yt + 28, sub, size=1); OCC.append(_tbox(x0, yt + 28, sub, 1))
    LINE_(x0, yt + 48, x1, yt + 48, 2)
title(0, YT - 256, "SDR-240-24  FINAL INTEGRATED SYSTEM  -  drawn from D5_p1_230_full.net (230 VAC, 50 Hz, 240 W, 24 V / 10 A)", size=4)
title(0, YT - 200, "Electrically identical to the D5 netlist (see validation/equivalence_report.md). Power flows left to right; "
      "controllers, feedback and protection sit below their stages. Primary ground = ground symbol (node 0); "
      "secondary ground = SGND.", size=2)

# ---- control areas (titles above each block)
title(480, 960, "PFC CONTROLLER - LT1248 (LTspice library model)", size=3, search=AROUND)
title(2592, 800, "LLC CONTROLLER - L6599A macro-model (primary)", size=3, search=AROUND)
title(4432, 944, "SECONDARY FEEDBACK - LT1431 + PC817 opto", size=3, search=AROUND)
title(4864, 1712, "SECONDARY PROTECTION - C4SEC (OVP/OCP/latch)", size=3, search=AROUND)

# ---- isolation boundary (dotted): x=3728 through the transformer, along y=800 (Riso/Cyiso straddle it),
#      down x=4256 through the two optocouplers
bot = max(max(s["box"][3] for s in PL.values()), max(max(w[1], w[3]) for w in WIRES)) + 96
ISO = [(3728, YT + 80), (3728, 800), (4256, 800), (4256, bot)]
for a, b in zip(ISO, ISO[1:]):
    LINE_(a[0], a[1], b[0], b[1], 1)
T(3712, YT + 112, "PRIMARY", size=2, just="Right"); T(3744, YT + 112, "SECONDARY (SGND)", size=2)
T(4240, bot - 32, "PRIMARY  (ground symbol = node 0)", size=2, just="Right"); T(4272, bot - 32, "SECONDARY (SGND)", size=2)
T(4272, bot, "ISOLATION BOUNDARY - only Riso 10 Meg, Cyiso 2.2 nF, and the optocouplers X1/X3 cross it", size=2)

# ---- SPICE directives, D5 order kept in the file (netlist order); drawn in columns, long lines across the bottom
DY = bot + 160
T(0, DY - 64, "SPICE DIRECTIVES - verbatim from D5_p1_230_full.net, in D5 order (only include paths made portable: ./models, LTspice lib)", size=3)
dirs = [portable(d).replace("µ", "u") for d in DIRECTIVES]
long_ = [i for i, d in enumerate(dirs) if len(d) > 110]
short = [i for i in range(len(dirs)) if i not in long_]
NCOL = 3; per = -(-len(short) // NCOL); COLW = 1100
pos = {}
for k, i in enumerate(short):
    pos[i] = ((k // per) * COLW, DY + 32 * (k % per))
yl = DY + 32 * per + 48
for k, i in enumerate(long_):
    pos[i] = (0, yl + 32 * k)
for i, d in enumerate(dirs):
    T(pos[i][0], pos[i][1], d, size=2, directive=True)
SHEET_H = yl + 32 * len(long_) + 120
SHEET_W = max(SHEET_W, 6400)

# ---- the boundary must not cut any wire (only component bodies Riso, Cyiso, X1, X3 may straddle it)
ISO_CUTS = []
for a, b in zip(ISO, ISO[1:]):
    for w in WIRES:
        x1, y1, x2, y2 = w[:4]
        if a[0] == b[0]:                     # vertical boundary piece
            if min(x1, x2) <= a[0] <= max(x1, x2) and y1 == y2 and min(a[1], b[1]) <= y1 <= max(a[1], b[1]) and x1 != x2:
                ISO_CUTS.append((w[4], w[:4]))
        else:
            if min(y1, y2) <= a[1] <= max(y1, y2) and x1 == x2 and min(a[0], b[0]) <= x1 <= max(a[0], b[0]) and y1 != y2:
                ISO_CUTS.append((w[4], w[:4]))
    for n, s in PL.items():
        bx = s["box"]
        if a[0] == b[0] and bx[0] < a[0] < bx[2] and bx[1] < max(a[1], b[1]) and bx[3] > min(a[1], b[1]):
            ISO_CUTS.append(("body", n))
        if a[1] == b[1] and bx[1] < a[1] < bx[3] and bx[0] < max(a[0], b[0]) and bx[2] > min(a[0], b[0]):
            ISO_CUTS.append(("body", n))
print("isolation boundary crosses:", ISO_CUTS)
