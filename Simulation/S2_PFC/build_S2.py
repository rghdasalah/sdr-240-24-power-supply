"""
build_S2.py - generates the Stage S2 (CCM boost PFC with LT1248) LTspice schematics.

Power path (identical to S1 up to the bridge, see Documentation/08):
  mains -> line impedance -> Cx1/Rdis -> CM choke -> Cy1/Cy2 -> NTC1 -> bridge D1-D4
  -> Cin (to RTN) -> Lboost -> PFC_SW -> Q1 (to PGND) / Dboost -> BUS -> Cbulk, Bload
  Dbyp VRECT->BUS (start-up / overload only).  New in S2:
  * Rsense between the bridge return RTN and PGND (controller ground): it carries the full
    inductor current, so V(RTN) = -I_L*Rsense (negative sense, LT1248 convention)
  * Q1 PFC MOSFET, gate resistor, LT1248 controller and its networks
Controller networks use net labels (flags) so the drawing stays readable; every value is
justified in Simulation/Calculations/pfc_design.py (report: Results/Tables/S2_design_calculations.md).

Run:  py -3.14 -I build_S2.py
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
sys.path.insert(0, os.path.join(HERE, "..", "Calculations"))
from asc_builder import Schematic  # noqa: E402
from ntc_steady_state import equilibrium  # noqa: E402

LT1248_SYM = "PowerProducts\\\\LT1248"   # written as PowerProducts\\LT1248 (LTspice library path syntax)


def power_stage(s: Schematic, mosfet="SPA11N60C3", dboost="RFUH10TF6S"):
    # ---- mains source + line impedance
    s.place("bv", "B1", 0, 240, "R0", value="V=Vline(time)")
    s.wire((0, 256), (0, 128)); s.flag(0, 128, "SRC")
    s.place("ind", "Lsrc", 128, 144, "R270", value="{Lline}", attrs=[("SpiceLine", "Rser={Rline}")])
    s.wire((0, 128), (144, 128))
    s.wire((224, 128), (288, 128)); s.flag(288, 128, "L")
    s.wire((288, 128), (352, 128))
    # ---- X-cap, discharge resistor
    s.place("cap", "Cx1", 336, 264, "R0", value="0.47u", attrs=[("SpiceLine", "Rser=10m")])
    s.wire((352, 264), (352, 128)); s.wire((352, 328), (352, 464))
    s.place("res", "Rdis", 432, 248, "R0", value="1Meg")
    s.wire((448, 264), (448, 128)); s.wire((448, 344), (448, 464))
    s.wire((352, 128), (448, 128)); s.wire((448, 128), (560, 128))
    s.wire((0, 336), (0, 464)); s.wire((0, 464), (352, 464))
    s.wire((352, 464), (448, 464)); s.wire((448, 464), (560, 464))
    s.wire((0, 464), (0, 560)); s.flag(0, 560, "0")
    # ---- CM choke, Y-caps
    s.place("ind", "Lcm1", 544, 144, "R270", value="10m", attrs=[("SpiceLine", "Rser=0.15 Rpar=2k")])
    s.place("ind", "Lcm2", 544, 480, "R270", value="10m", attrs=[("SpiceLine", "Rser=0.15 Rpar=2k")])
    s.wire((640, 128), (736, 128)); s.flag(736, 128, "L1")
    s.wire((736, 128), (944, 128))
    s.wire((640, 464), (832, 464)); s.wire((832, 464), (928, 464)); s.flag(928, 464, "N1")
    s.place("cap", "Cy1", 720, 192, "R0", value="2.2n")
    s.wire((736, 192), (736, 128)); s.wire((736, 256), (736, 304))
    s.place("cap", "Cy2", 848, 416, "R180", value="2.2n")
    s.wire((832, 416), (832, 464)); s.wire((832, 352), (832, 304))
    s.wire((736, 304), (832, 304))
    s.wire((736, 304), (672, 304)); s.wire((672, 304), (672, 400)); s.flag(672, 400, "0")
    # ---- NTC
    s.place("NTC_5R", "NTC1", 928, 144, "R270", value="NTC_5R",
            attrs=[("WINDOW", "0 -8 40 Right 2"), ("WINDOW", "3 -8 76 Right 2")])
    s.wire((984, 104), (984, 48)); s.flag(984, 48, "T_NTC")
    s.wire((1024, 128), (1088, 128)); s.wire((1088, 128), (1088, 296)); s.flag(1088, 296, "L2")
    s.wire((1088, 296), (1184, 296))
    # ---- bridge
    for name, sx, sy in (("D1", 1200, 240), ("D2", 1200, 416), ("D3", 1392, 240), ("D4", 1392, 416)):
        s.place("diode", name, sx, sy, "R180", value="RR2LAM6S")
    s.wire((1184, 240), (1184, 296)); s.wire((1184, 352), (1184, 296))
    s.wire((1376, 240), (1376, 296)); s.wire((1376, 352), (1376, 296)); s.flag(1376, 296, "N1")
    s.wire((1184, 176), (1184, 112)); s.wire((1376, 176), (1376, 112))
    s.wire((1184, 112), (1376, 112)); s.wire((1376, 112), (1504, 112))
    s.wire((1504, 112), (1552, 112)); s.wire((1552, 112), (1600, 112))
    s.flag(1504, 112, "VRECT")
    # bridge return = RTN (negative current-sense node)
    s.wire((1184, 416), (1184, 512)); s.wire((1376, 416), (1376, 512))
    s.wire((1184, 512), (1376, 512)); s.wire((1376, 512), (1440, 512)); s.flag(1440, 512, "RTN")
    s.wire((1440, 512), (1504, 512))
    # ---- PFC input film cap: VRECT to RTN, so Rsense sees the full inductor current incl. ripple
    s.place("cap", "Cin", 1488, 280, "R0", value="0.47u", attrs=[("SpiceLine", "Rser=10m")])
    s.wire((1504, 280), (1504, 112)); s.wire((1504, 344), (1504, 512))
    # ---- current-sense resistor RTN -> PGND (horizontal)
    s.wire((1504, 512), (1552, 512))
    s.place("res", "Rsense", 1648, 496, "R90", value="0.1", attrs=[("WINDOW", "0 48 -24 VTop 2"), ("WINDOW", "3 48 40 VTop 2")])
    s.wire((1632, 512), (1696, 512)); s.flag(1696, 512, "PGND")
    # ---- boost inductor, MOSFET, boost diode
    s.place("ind", "Lboost", 1584, 128, "R270", value="700u", attrs=[("SpiceLine", "Rser=0.1 Rpar=60k Cpar=20p")])
    s.wire((1680, 112), (1744, 112)); s.flag(1744, 112, "PFC_SW")
    s.wire((1744, 112), (1792, 112))
    s.wire((1744, 112), (1744, 208))
    s.place("nmos", "Q1", 1696, 208, "R0", value=mosfet)
    s.wire((1744, 304), (1744, 512)); s.wire((1696, 512), (1744, 512))
    s.wire((1696, 288), (1632, 288)); s.flag(1632, 288, "GATE")
    s.place("diode", "Dboost", 1792, 128, "R270", value=dboost)
    # ---- bypass diode (start-up/overload path)
    s.wire((1552, 112), (1552, -80)); s.wire((1552, -80), (1680, -80))
    s.place("diode", "Dbyp", 1680, -64, "R270", value="RR2LAM6S")
    s.wire((1744, -80), (1952, -80)); s.wire((1952, -80), (1952, 112))
    # ---- bus, bulk capacitor, load
    s.wire((1856, 112), (1952, 112)); s.wire((1952, 112), (2048, 112)); s.wire((2048, 112), (2208, 112))
    s.place("cap", "Cbulk", 2032, 280, "R0", value="180u", attrs=[("SpiceLine", "Rser=0.3")])
    s.wire((2048, 280), (2048, 112)); s.wire((2048, 344), (2048, 512))
    s.wire((1744, 512), (2048, 512)); s.wire((2048, 512), (2208, 512))
    s.place("bi", "Bload", 2208, 272, "R0", value="I=Iload(time,V(BUS,PGND))")
    s.wire((2208, 272), (2208, 112)); s.flag(2208, 112, "BUS")
    s.wire((2208, 352), (2208, 512)); s.flag(2208, 512, "PGND")


def two_term(s, sym, name, x, y, value, top, bot, attrs=None):
    """Vertical two-terminal part at origin (x,y) with 48 px stubs to net-label flags."""
    p = s.place(sym, name, x, y, "R0", value=value, attrs=attrs)
    (ta, tb) = sorted(p.values(), key=lambda q: q[1])
    s.wire(ta, (ta[0], ta[1] - 48)); s.flag(ta[0], ta[1] - 48, top)
    s.wire(tb, (tb[0], tb[1] + 48)); s.flag(tb[0], tb[1] + 48, bot)


def controller(s: Schematic, uvlo_emul=False, ovp_sep=False):
    """ovp_sep: OVP pin on its own 1 Meg / 19.1 k divider (design change 2026-12-03, Documentation/09 sec. 6).
    Before it, OVP shared VDIV with the voltage-loop input (Rin 20 k -> 1.65 uF compensation); during a fast
    bus rise the compensation charging current pulled VDIV ~3 V below the true divider value, so OVP did not
    trip until the bus was ~550 V (T02, first run)."""
    ox, oy = 1200, 1040
    p = s.place("LT1248", "U1", ox, oy, "R0", lib_sym=LT1248_SYM)
    stub = {"Mout": (0, -64, "MOUT"), "Iac": (0, -64, "IAC"), "PKlim": (-64, 0, "PKLIM"), "Ref": (-64, 0, "VREF"),
            "Isense": (-64, 0, "ISNS"), "CAout": (-64, 0, "CAOUT"), "Rset": (-64, 0, "RSET"), "Cset": (-64, 0, "CSET"),
            "Vcc": (64, 0, "VCC"), "Enable": (64, 0, "ENA"), "VAout": (64, 0, "VAOUT"), "Vsense": (64, 0, "VSNS"),
            "OVP": (64, 0, "OVPS" if ovp_sep else "VDIV"), "GTDR": (64, 0, "GTDR"), "GND": (0, 64, "PGND"), "SS": (0, 64, "SS")}
    for pin, (dx, dy, net) in stub.items():
        x, y = p[pin]
        s.wire((x, y), (x + dx, y + dy)); s.flag(x + dx, y + dy, net)
    # --- external networks, in rows below/left/right of the IC (values: pfc_design.py)
    y1 = 1504   # row 1 origin y
    parts = [
        # (sym, name, value, top net, bottom net, attrs)
        ("res", "Riac", "1Meg", "VRECT", "IAC", None),
        ("cap", "Ciac", "1n", "IAC", "PGND", None),
        ("res", "Rmo", "3k", "MOUT", "RTN", None),
        ("res", "Risn", "3k", "ISNS", "PGND", None),
        ("res", "Rf", "22k", "CAOUT", "CAZ", None),
        ("cap", "Cz", "1.5n", "CAZ", "ISNS", None),
        ("cap", "Cp", "150p", "CAOUT", "ISNS", None),
        ("res", "Rpa", "10k", "VREF", "PKLIM", None),
        ("res", "Rpb", "866", "PKLIM", "RTN", None),
        ("cap", "Cpk", "1n", "PKLIM", "PGND", None),
        ("res", "Rset", "15k", "RSET", "PGND", None),
        ("cap", "Cset", "1n", "CSET", "PGND", None),
        ("cap", "Css", "0.1u", "SS", "PGND", None),
        ("cap", "Cref", "100n", "VREF", "PGND", None),   # reference decoupling (good practice; also removed solver failures)
    ]
    x = 0
    for sym, name, val, top, bot, at in parts:
        two_term(s, sym, name, x, y1, val, top, bot, at)
        x += 160
    y2 = 1840
    parts2 = [
        ("voltage", "Vcc", "PWL(0 0 {tcc+1u} 0 {tcc+11u} 18)", "VCC", "PGND", None),
        ("cap", "Cvcc", "1u", "VCC", "PGND", None),      # VCC decoupling
        ("res", "Ren", "100k", "VCC", "ENA", None),
        ("res", "Rtop", "1Meg", "BUS", "VDIV", None),
        ("res", "Rbot", "19.1k", "VDIV", "PGND", None),
        ("res", "Rin", "20k", "VDIV", "VSNS", None),
        ("res", "Rz", "37.4k", "VAOUT", "VAZ", None),
        ("cap", "Cf", "1.5u", "VAZ", "VSNS", None),
        ("cap", "Cpv", "150n", "VAOUT", "VSNS", None),
        ("res", "Rg", "10", "GTDR", "GATE", None),
    ] + ([("res", "Rovt", "1Meg", "BUS", "OVPS", None),       # separate OVP divider: trip 8.0 V -> 428 V bus
          ("res", "Rovb", "19.1k", "OVPS", "PGND", None)] if ovp_sep else [])
    x = 0
    for sym, name, val, top, bot, at in parts2:
        two_term(s, sym, name, x if sym != "voltage" else x + 32, y2, val, top, bot, at)
        x += 160 if sym != "voltage" else 224
    if uvlo_emul:
        # The LT1248 model has no UVLO (Documentation/09 s3): its soft-start capacitor charges even with
        # VCC = 0. The real IC keeps SS discharged until UVLO releases. This element emulates that [C]:
        # a smooth 100 ohm discharge of SS while VCC < 11 V, fully released above 12 V (continuous -> no
        # convergence discontinuity). Present only in the start-up bench.
        two_term(s, "bi", "Buvlo", x + 32, y2, "I=V(SS,PGND)/100*(1-limit(V(VCC,PGND)-11,0,1))", "SS", "PGND",
                 [("WINDOW", "3 24 96 Left 2")])


COMMON = [
    ".include ../Models/SDR240_models.lib",
    "K1 Lcm1 Lcm2 0.99",
    ".param Vpk=Vrms*sqrt(2)",
    ".func Vline(t) Vpk*sin(2*pi*fline*t)*limit((t-ton)/1e-6,0,1)",
    "* constant-power load = DC-DC input power; optional step to kstep*Pload at tstep",
    ".func Iload(t,v) Pload*(1+(kstep-1)*(t>tstep))*limit((t-tload)/1e-3,0,1)/max(v,Vmin)",
    ".options plotwinsize=0",
    "* solver=alt: LTspice's higher-precision solver; the normal solver failed at 76 ms in the LT1248 model and logged",
    "* 151-461 'tolerance relaxed' warnings per 40 ms (convergence study: Documentation/09 s4)",
    ".options solver=alt",
]
SAVE = (".save V(L) I(Lsrc) V(BUS) V(PGND) I(Bload) V(VAOUT) V(CAOUT) V(VRECT) V(RTN) I(D1) I(D2) I(D3) I(D4) "
        "V(PFC_SW) Id(Q1) I(Dboost) I(Dbyp) I(Lboost) I(Rsense) I(Cbulk) I(Cin) I(Rtop) V(L1) V(L2) V(N1) "
        "I(Lcm1) I(Lcm2) V(VCC) I(Vcc) V(T_NTC) V(GATE) V(PKLIM) V(SS)")


def ntc_T0(v, p):
    T, _, _ = equilibrium(p / 0.965 / (v * 0.99), 25)
    return round(T)


def _table(vals):
    return "table(case," + ",".join(f"{k+1},{v}" for k, v in enumerate(vals)) + ")"


def steady(cases, tstop_cycles, label, va0=None, kstep=None, tstep_cyc=None):
    """cases: list of (Vrms, f, Pload). Steady state from pre-charged initial conditions."""
    n = len(cases)
    va_tab = {88: 6.6, 115: 5.6, 230: 3.5, 264: 3.2}
    va0 = va0 or [va_tab.get(c[0], 4) for c in cases]
    T0 = [ntc_T0(c[0], c[2]) for c in cases]   # NTC (tau = 80 s) is at the equilibrium of the pre-step load
    L = [f".step param case 1 {n} 1" if n > 1 else ".param case=1",
         f".param Vrms={_table([c[0] for c in cases])} fline={_table([c[1] for c in cases])} Pload={_table([c[2] for c in cases])}",
         f".param VA0={_table(va0)}",
         f".param T0={_table(T0)}",
         ".param Rline=0.05 Lline=20e-6 ton=0 tload=0 Vmin=200 tcc=0"
         + (f" kstep={_table(kstep)} tstep={tstep_cyc}/fline" if kstep else " kstep=1 tstep=1"),
         f".param N={tstop_cycles} tstop=N/fline tm1=(N-4)/fline tm0=(N-8)/fline",
         ".ic V(BUS)=400 V(PGND)=0 V(VRECT)=0 V(RTN)=0 V(VAOUT)={VA0} V(VAZ)={VA0} V(VSNS)=7.5 V(VDIV)=7.5 V(SS)=15 V(T_NTC)={T0}",
         ".tran 0 {tstop} {tm0} 0.2u" if not kstep else ".tran 0 {tstop} {tstep-2/fline} 0.2u",
         SAVE,
         ]
    M = steady_meas() if not kstep else step_meas()
    return L + M, T0


def step_meas():
    a = "FROM {tstep-2/fline} TO {tstep}"
    b = "FROM {tstep} TO {tstop}"
    e = "FROM {tstop-2/fline} TO {tstop}"
    return [f".meas TRAN Vbus_pre AVG V(BUS,PGND) {a}",
            f".meas TRAN Vbus_max MAX V(BUS,PGND) {b}",
            f".meas TRAN Vbus_min MIN V(BUS,PGND) {b}",
            f".meas TRAN Vbus_end AVG V(BUS,PGND) {e}",
            f".meas TRAN VA_pre AVG V(VAOUT,PGND) {a}",
            f".meas TRAN VA_end AVG V(VAOUT,PGND) {e}",
            f".meas TRAN Iin_pk MAX abs(I(Lsrc)) {b}",
            f".meas TRAN IL_max MAX I(Lboost) {b}",
            f".meas TRAN Ibyp_max MAX I(Dbyp) {b}",
            f".meas TRAN Vds_max MAX V(PFC_SW,PGND) {b}"]


def startup(cases):
    """Cold start: AC switched on at the 90 deg peak, PFC VCC applied 50 ms later, load applied 150 ms after that."""
    n = len(cases)
    return [f".step param case 1 {n} 1" if n > 1 else ".param case=1",
            f".param Vrms={_table([c[0] for c in cases])} fline={_table([c[1] for c in cases])} Pload={_table([c[2] for c in cases])}",
            ".param Rline=0.05 Lline=20e-6 ton=(2+0.25)/fline tcc=ton+50m tload=tcc+150m kstep=1 tstep=1 Vmin=200",
            ".param tstop=tload+100m",
            ".ic V(SS)=0 V(T_NTC)=25",
            ".tran 0 {tstop} 0 0.2u",
            SAVE,
            ".meas TRAN Iinrush_pk MAX abs(I(Lsrc)) FROM 0 TO {tcc}",
            ".meas TRAN Vbus_precharge AVG V(BUS,PGND) FROM {tcc-10m} TO {tcc}",
            ".meas TRAN Vbus_max MAX V(BUS,PGND) FROM {tcc} TO {tstop}",
            ".meas TRAN t390 WHEN V(BUS,PGND)=390 RISE=1",
            ".meas TRAN t_rise PARAM t390-tcc",
            ".meas TRAN Iin_pk_start MAX abs(I(Lsrc)) FROM {tcc} TO {tload}",
            ".meas TRAN IL_max_start MAX I(Lboost) FROM {tcc} TO {tload}",
            ".meas TRAN Vds_max MAX V(PFC_SW,PGND) FROM {tcc} TO {tstop}",
            ".meas TRAN Vbus_min_load MIN V(BUS,PGND) FROM {tload} TO {tstop}",
            ".meas TRAN Vbus_end AVG V(BUS,PGND) FROM {tstop-2/fline} TO {tstop}",
            ".meas TRAN Ibyp_after MAX I(Dbyp) FROM {tcc+100m} TO {tstop}",
            ".meas TRAN VSS_end FIND V(SS,PGND) AT {tstop}"]


def steady_meas():
    w = "FROM {tm1} TO {tstop}"
    w0 = "FROM {tm0} TO {tm1}"
    return [
        f".meas TRAN Pin AVG V(L)*I(Lsrc) {w}",
        f".meas TRAN Vin_rms RMS V(L) {w}",
        f".meas TRAN Iin_rms RMS I(Lsrc) {w}",
        ".meas TRAN PF PARAM Pin/(Vin_rms*Iin_rms)",
        f".meas TRAN Iin_pk MAX abs(I(Lsrc)) {w}",
        f".meas TRAN Pload AVG V(BUS,PGND)*I(Bload) {w}",
        f".meas TRAN Vbus_avg AVG V(BUS,PGND) {w}",
        f".meas TRAN Vbus_max MAX V(BUS,PGND) {w}",
        f".meas TRAN Vbus_min MIN V(BUS,PGND) {w}",
        f".meas TRAN Vbus_avg0 AVG V(BUS,PGND) {w0}",
        f".meas TRAN VA_avg AVG V(VAOUT,PGND) {w}",
        f".meas TRAN VA_avg0 AVG V(VAOUT,PGND) {w0}",
        f".meas TRAN VA_pp PP V(VAOUT,PGND) {w}",
        f".meas TRAN Pbr_out AVG V(VRECT,RTN)*(I(D1)+I(D3)) {w}",
        f".meas TRAN P_Q1 AVG V(PFC_SW,PGND)*Id(Q1) {w}",
        f".meas TRAN P_Db AVG V(PFC_SW,BUS)*I(Dboost) {w}",
        f".meas TRAN P_Dbyp AVG V(VRECT,BUS)*I(Dbyp) {w}",
        f".meas TRAN Ibyp_max MAX I(Dbyp) {w}",
        f".meas TRAN P_L AVG V(VRECT,PFC_SW)*I(Lboost) {w}",
        f".meas TRAN P_Rs AVG V(PGND,RTN)*I(Rsense) {w}",   # netlist: Rsense PGND RTN, I(Rsense) flows PGND->RTN
        f".meas TRAN P_Cb AVG V(BUS,PGND)*I(Cbulk) {w}",
        f".meas TRAN P_Cin AVG V(VRECT,RTN)*I(Cin) {w}",
        f".meas TRAN P_div AVG V(BUS,PGND)*I(Rtop) {w}",
        f".meas TRAN P_br AVG V(L2,VRECT)*I(D1)+V(RTN,L2)*I(D2)+V(N1,VRECT)*I(D3)+V(RTN,N1)*I(D4) {w}",
        f".meas TRAN P_ntc AVG V(L1,L2)*I(Lcm1) {w}",
        f".meas TRAN P_cm AVG V(L,L1)*I(Lcm1)-V(N1)*I(Lcm2) {w}",   # ground (node 0) is not a saved vector: V(0,N1) -> -V(N1)
        f".meas TRAN P_Rdis AVG V(L)*V(L)/1Meg {w}",
        f".meas TRAN P_bias AVG -V(VCC,PGND)*I(Vcc) {w}",
        f".meas TRAN Vds_max MAX V(PFC_SW,PGND) {w}",
        f".meas TRAN Id_max MAX Id(Q1) {w}",
        f".meas TRAN Id_rms RMS Id(Q1) {w}",
        f".meas TRAN IL_max MAX I(Lboost) {w}",
        f".meas TRAN IDb_max MAX I(Dboost) {w}",
        f".meas TRAN IDb_min MIN I(Dboost) {w}",
        f".meas TRAN VDb_rev MAX V(BUS,PFC_SW) {w}",
        f".meas TRAN Icb_rms RMS I(Cbulk) {w}",
        f".meas TRAN Tntc AVG V(T_NTC) {w}",
        ".meas TRAN eta_pfc_total PARAM Pload/Pin",
        ".meas TRAN eta_pfc_stage PARAM Pload/Pbr_out",
        ".four {fline} 40 4 I(Lsrc)",
    ]


TESTS = {
    "S2_T01_Steady": dict(
        title="S2 / T01 - PFC steady state: 115/60, 230/50, 88/60 (90 % load), 264/50 - stiff source 0.05 ohm + 20 uH",
        cases=[(115, 60, 250), (230, 50, 250), (88, 60, 225), (264, 50, 250)], ncyc=12,
        notes=["Load = constant-power sink = DC-DC input power: 250 W (240 W out), 225 W at 88 VAC (216 W out = 90 % derating)",
               "Initial state pre-charged (bus 400 V, VA at its calculated value, NTC at its hot equilibrium) -> settles; drift checked over two 4-cycle windows",
               "Measurements over the last 4 line cycles. P_in at the AC terminals V(L)*I(Lsrc)."]),
    "S2_T00_R6020PNJ": dict(
        title="S2 / T00 - device selection: 115 VAC/60 Hz, 250 W, Q1 = R6020PNJ (compare with T01 case 1, SPA11N60C3)",
        cases=[(115, 60, 250)], ncyc=12, mosfet="R6020PNJ",
        notes=["Identical to T01 case 1 except the MOSFET model."]),
    "S2_T00_UPSC600": dict(
        title="S2 / T00 - device selection: 115 VAC/60 Hz, 250 W, Dboost = UPSC600 600 V Schottky (no reverse recovery)",
        cases=[(115, 60, 250)], ncyc=12, dboost="UPSC600",
        notes=["Identical to T01 case 1 except the boost diode. UPSC600 Iave = 1 A rating: sensitivity only."]),
    "S2_T02_Startup": dict(
        title="S2 / T02 - cold start-up: AC on at 90 deg, PFC VCC on +50 ms (SS from 0), 250 W load +150 ms (1 ms ramp)",
        cases=[(230, 50, 250), (115, 60, 250)], kind="startup", ovp_sep=True,
        notes=["Buvlo emulates the UVLO hold-off of the soft-start pin that the LT1248 model lacks [C].",
               "Load ramp 1 ms: harsher than the datasheet output rise time (60 ms) - conservative."]),
    "S2_T03_LoadStep": dict(
        title="S2 / T03 - load step 50 -> 100 % and 100 -> 50 % at 230/50 and 115/60 (step at cycle 4, observe 8 cycles)",
        cases=[(230, 50, 125), (230, 50, 250), (115, 60, 125), (115, 60, 250)], ncyc=12, kstep=[2, 0.5, 2, 0.5], tstep_cyc=4,
        va0=[2.91, 3.51, 4.37, 5.58], ovp_sep=True,
        notes=["case 1: 125 -> 250 W, case 2: 250 -> 125 W at 230 V; cases 3/4 the same at 115 V. Instantaneous step (worst case)."]),
}


def build(name, cfg):
    mosfet = cfg.get("mosfet", "SPA11N60C3"); dboost = cfg.get("dboost", "RFUH10TF6S")
    s = Schematic(w=2600, h=2600)
    power_stage(s, mosfet, dboost)
    controller(s, uvlo_emul=(cfg.get("kind") == "startup"), ovp_sep=cfg.get("ovp_sep", False))
    T0 = None
    if cfg.get("kind") == "startup":
        lines = startup(cfg["cases"])
    else:
        lines, T0 = steady(cfg["cases"], cfg["ncyc"], name, cfg.get("va0"), cfg.get("kstep"), cfg.get("tstep_cyc"))
    y = 2240
    s.text(0, y, cfg["title"], directive=False); y += 48
    extra = ([f"NTC initial temperatures (hot equilibrium, Calculations/ntc_steady_state.py): {T0} degC"] if T0
             else ["NTC starts cold (25 degC): cold start."])
    for n in cfg["notes"] + extra + [f"Q1 = {mosfet}, Dboost = {dboost}. LT1248 model: no UVLO / ENABLE (see Documentation/09)."]:
        s.text(0, y, n, directive=False); y += 32
    y += 16
    if cfg.get("ovp_sep"):
        lines = lines + [".save V(VDIV) V(VSNS) V(OVPS) I(Rovt)"]
    for d in COMMON + lines:
        s.text(0, y, d); y += 32
    s.h = y + 200
    path = os.path.join(HERE, name + ".asc")
    warns = s.write(path)
    return path, warns, s.nets()


if __name__ == "__main__":
    import shutil, glob
    for a in glob.glob(os.path.join(HERE, "..", "Models", "Symbols", "*.asy")):
        shutil.copy(a, HERE)
    for name, cfg in TESTS.items():
        p, w, nets = build(name, cfg)
        print("wrote", p)
        for x in w:
            print("  WARN", x)
    print("\nIntended connectivity (builder view):")
    for k, v in nets.items():
        print(f"  {k:7s} {v}")
