"""
build_S3.py - generates the Stage S3a open-loop LLC half-bridge bench (T04 gain sweep and ZVS check).

Power path (values: Simulation/Calculations/llc_design.py -> Results/Tables/S3_design_calculations.md,
reviewed and approved 2026-12-03, Documentation/10):
  VBUS (ideal DC, 10 mOhm) -> Q1 (high side, BUS->SW) / Q2 (low side, SW->0), 2 x IPB65R420CFD
  SW -> Cr 39 nF -> A -> Lr 65 uH -> P -> Lp (L_m = 320 uH, primary) -> 0
  Ls1 (S1->CT), Ls2 (CT->S2), each L_m/n^2 = 5 uH, coupled to Lp with k = 0.999 (n = 8)
  D1 (S1->OUT1), D2 (S2->OUT1), 2 x RB238NS100; CT = secondary return SGND (10 Meg to primary ground:
  DC reference only, the stage is isolated)
  Co1 3000 uF (3 x 1000 uF, ESR bank 7 mOhm) at OUT1 -> Lf 1 uH -> OUT, Cf 470 uF (30 mOhm), load RL
  Output-current shunt 3 mOhm in the load return (RTNS -> SGND).
Gate drive (open loop, ideal): two PULSE sources, 12 V, 5 Ohm source resistance, 50 % duty minus the
250 ns dead time, frequency fsw stepped. The high-side source floats on SW (ideal isolated driver).
Initial conditions: Cr at V_bus/2, output capacitors at the FHA-predicted output voltage (so that each
frequency point starts near its steady state); the measured drift between two windows is reported.

Run:  py -3.14 -I build_S3.py   (writes S3_T04_GainSweep.asc and netlists it)
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
from asc_builder import Schematic  # noqa: E402
from ltspice_run import netlist  # noqa: E402

# ---- design values (llc_design.py, section 10) ----
N = 8.0
LR, CR, LM = 65e-6, 39e-9, 320e-6
K = 0.999                     # [C] transformer coupling; leakage 2(1-k)Lp ~ 0.6 uH adds to Lr (~1 %)
MOSFET, RECT = "IPB65R420CFD", "RB238NS100"
TD, TR = 250e-9, 20e-9        # dead time [C, doc 05/10], gate source edge time [C]

# T04 cases: label, Vbus, RL, frequency list [kHz]
F_LOADED = [60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 120, 135, 150]
F_NOLOAD = [80, 90, 100, 110, 120, 135, 150, 175, 200]
CASES = [
    ("c1", "400 V, 100 % (2.4 Ohm)", 400.0, 2.4, F_LOADED),
    ("c2", "400 V, 50 % (4.8 Ohm)", 400.0, 4.8, F_LOADED),
    ("c3", "400 V, no load (1 kOhm bleed)", 400.0, 1000.0, F_NOLOAD),
    ("c4", "300 V, 100 % (2.4 Ohm), hold-up end", 300.0, 2.4, F_LOADED),
]
# c4 with the normal solver failed at t ~ 0 of the 80 kHz point ("Iteration limit reached", 2026-12-03 17:05,
# log Results/Logs/S3_T04_GainSweep_c4_FAILED_20261203-1705.log); c1-c3 ran clean with the normal solver.
ALT_SOLVER = {"c4"}
TST = 3.0e-3                 # [C] run length per point; checked by the drift measurement
TWIN = 0.4e-3                 # measurement window (last 0.4 ms) and the drift window before it


def vertical(s, sym, name, x, y, value, top, bot, attrs=None):
    p = s.place(sym, name, x, y, "R0", value=value, attrs=attrs)
    (ta, tb) = sorted(p.values(), key=lambda q: q[1])
    s.wire(ta, (ta[0], ta[1] - 48)); s.flag(ta[0], ta[1] - 48, top)
    s.wire(tb, (tb[0], tb[1] + 48)); s.flag(tb[0], tb[1] + 48, bot)


def mosfet(s, name, x, y, d, g, src, model):
    p = s.place("nmos", name, x, y, "R0", value=model)
    s.wire(p["D"], (p["D"][0], p["D"][1] - 48)); s.flag(p["D"][0], p["D"][1] - 48, d)
    s.wire(p["S"], (p["S"][0], p["S"][1] + 48)); s.flag(p["S"][0], p["S"][1] + 48, src)
    s.wire(p["G"], (p["G"][0] - 48, p["G"][1])); s.flag(p["G"][0] - 48, p["G"][1], g)


def fha_vo(f, vb, rl):
    """FHA estimate of Vo for a resistive load (initial condition only), with V_F ~ 0.65 V."""
    vo = 24.0
    for _ in range(30):
        io = vo / rl
        vop = vo + (0.65 if io > 1 else 0.45)
        rac = 8 * N * N * (rl * vop / vo) / math.pi**2
        q = math.sqrt(LR / CR) / rac
        fn = f / (1 / (2 * math.pi * math.sqrt(LR * CR)))
        ln = LM / LR
        m = 1 / math.sqrt((1 + 1 / ln - 1 / (ln * fn * fn))**2 + (q * (fn - 1 / fn))**2)
        vo = 0.5 * vo + 0.5 * (m * vb / (2 * N) - (vop - vo))
    return max(vo, 1.0)


def table(xs, ys):
    return "table(fsw," + ",".join(f"{x:g},{y:.3f}" for x, y in zip(xs, ys)) + ")"


def build(case, zvs_detail=False):
    tag, label, vb, rl, flist = case
    s = Schematic(2400, 1200)
    # ---- row 1: source, half-bridge, gate sources
    vertical(s, "voltage", "VBUS", 0, 0, "{Vb}", "BUS", "0", attrs=[("SpiceLine", "Rser=10m")])
    mosfet(s, "Q1", 160, -16, "BUS", "GH", "SW", MOSFET)
    mosfet(s, "Q2", 160, 240, "SW", "GL", "0", MOSFET)
    vertical(s, "voltage", "VGH", 400, 0,
             "PULSE(0 12 {Td} {tr} {tr} {ton} {T})", "GH", "SW", attrs=[("SpiceLine", "Rser=5")])
    vertical(s, "voltage", "VGL", 400, 240,
             "PULSE(0 12 {T/2+Td} {tr} {tr} {ton} {T})", "GL", "0", attrs=[("SpiceLine", "Rser=5")])
    # ---- row 1: resonant tank and transformer primary
    vertical(s, "cap", "Cr", 560, 16, f"{CR*1e9:g}n", "SW", "A", attrs=[("SpiceLine", "Rser=10m")])
    vertical(s, "ind", "Lr", 720, 0, f"{LR*1e6:g}u", "A", "P", attrs=[("SpiceLine", "Rser=50m Rpar=1Meg")])
    vertical(s, "ind", "Lp", 880, 0, f"{LM*1e6:g}u", "P", "0", attrs=[("SpiceLine", "Rser=0.15")])
    # ---- secondary: two half-windings, rectifiers
    ls = LM / N**2
    vertical(s, "ind", "Ls1", 1040, 0, f"{ls*1e6:g}u", "S1", "SGND", attrs=[("SpiceLine", "Rser=3m")])
    vertical(s, "ind", "Ls2", 1040, 240, f"{ls*1e6:g}u", "SGND", "S2", attrs=[("SpiceLine", "Rser=3m")])
    vertical(s, "schottky", "D1", 1200, 16, RECT, "S1", "OUT1")
    vertical(s, "schottky", "D2", 1200, 256, RECT, "S2", "OUT1")
    vertical(s, "res", "Riso", 1040, 480, "10Meg", "SGND", "0")
    # ---- output filter and load
    vertical(s, "cap", "Co1", 1360, 16, "3000u", "OUT1", "SGND", attrs=[("SpiceLine", "Rser=7m")])
    vertical(s, "ind", "Lf", 1520, 0, "1u", "OUT1", "OUT", attrs=[("SpiceLine", "Rser=2m")])
    vertical(s, "cap", "Cf", 1680, 16, "470u", "OUT", "SGND", attrs=[("SpiceLine", "Rser=30m")])
    vertical(s, "res", "RL", 1840, 0, "{RL}", "OUT", "RTNS")
    vertical(s, "res", "Rsh", 1840, 240, "3m", "RTNS", "SGND")

    vo0 = [fha_vo(f * 1e3, vb, rl) for f in flist]
    flist_hz = [f * 1e3 for f in flist]
    d = []
    d.append(f"* S3a T04 open-loop LLC gain sweep, case {tag}: {label}. Behavioural (ideal) gate drive, open loop.")
    d.append(f"K1 Lp Ls1 Ls2 {K}")
    if zvs_detail:
        d.append(".param fsw=" + str(zvs_detail))
    else:
        d.append(".step param fsw list " + " ".join(f"{f:g}" for f in flist_hz))
    d.append(f".param Vb={vb:g} RL={rl:g} Td={TD:g} tr={TR:g} T=1/fsw ton=T/2-Td-tr")
    d.append(f".param Vo0={table(flist_hz, vo0)}")
    d.append(f".param TST={TST:g} TW={TWIN:g} kq=floor(TST/T)-1")
    d.append(".ic V(SW)={Vb/2} V(A)=0 V(OUT1)={Vo0} V(OUT)={Vo0} V(SGND)=0 V(RTNS)=0")
    d.append(".options plotwinsize=0")
    if tag in ALT_SOLVER:
        d.append(".options solver=alt")
    d.append(".tran 0 {TST} 0 40n")
    d.append(".save V(BUS) V(SW) V(A) V(P) V(GH) V(GL) V(S1) V(S2) V(OUT1) V(OUT) V(SGND) V(RTNS) "
             "I(Lr) I(VBUS) I(D1) I(D2) Id(Q1) Id(Q2) I(Lp)")
    w0, w1, w2 = "{TST-2*TW}", "{TST-TW}", "{TST}"
    m = [f".meas TRAN vo AVG V(OUT)-V(SGND) FROM {w1} TO {w2}",
         f".meas TRAN vo_prev AVG V(OUT)-V(SGND) FROM {w0} TO {w1}",
         f".meas TRAN vo1 AVG V(OUT1)-V(SGND) FROM {w1} TO {w2}",
         f".meas TRAN vo_pp PP V(OUT)-V(SGND) FROM {w1} TO {w2}",
         f".meas TRAN irl AVG (V(OUT)-V(RTNS))/RL FROM {w1} TO {w2}",
         f".meas TRAN ibus AVG I(VBUS) FROM {w1} TO {w2}",
         f".meas TRAN ilr_rms RMS I(Lr) FROM {w1} TO {w2}",
         f".meas TRAN ilr_pk MAX I(Lr) FROM {w1} TO {w2}",
         ".meas TRAN ilr_hoff FIND I(Lr) AT {kq*T+T/2}",
         ".meas TRAN ilr_loff FIND I(Lr) AT {kq*T+T}",
         ".meas TRAN vsw_lon FIND V(SW) WHEN V(GL)=5 RISE=LAST",
         ".meas TRAN vds_hon FIND V(BUS)-V(SW) WHEN V(GH)-V(SW)=5 RISE=LAST",
         f".meas TRAN vcr_max MAX V(SW)-V(A) FROM {w1} TO {w2}",
         f".meas TRAN vcr_min MIN V(SW)-V(A) FROM {w1} TO {w2}",
         f".meas TRAN vrd_max MAX V(OUT1)-V(S1) FROM {w1} TO {w2}",
         f".meas TRAN id_pk MAX I(D1) FROM {w1} TO {w2}",
         f".meas TRAN iq1_rms RMS Id(Q1) FROM {w1} TO {w2}"]
    d += m
    y = 720
    for line in d:
        s.text(-40, y, line[2:] if line.startswith("* ") else line, directive=not line.startswith("* "), size=1)
        y += 24
    name = f"S3_T04_{tag}" + (f"_zvs{int(zvs_detail/1e3)}k" if zvs_detail else "")
    asc = os.path.join(HERE, name + ".asc")
    w = s.write(asc)
    net = netlist(asc)
    return asc, net, w, dict(zip(flist, vo0))


if __name__ == "__main__":
    for c in CASES:
        asc, net, w, vo0 = build(c)
        print(os.path.basename(net), "warnings:", w or "none")
        print("  Vo0 (FHA initial):", {k: round(v, 2) for k, v in vo0.items()})
