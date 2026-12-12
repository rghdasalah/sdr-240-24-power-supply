"""
build_limiter_study.py - S1 / T04: inrush-limiter architecture study (Documentation/10).

Compares, on the unchanged S1 front end (stage S2 is NOT touched):
  A. NTC permanently in series                       (arrangement "ntc")
  B. NTC + relay contact in parallel (bypass)        (arrangement "rly", normal sequencing)
  C. fixed 5 ohm resistor + relay bypass: identical inrush to a cold 5 ohm NTC by construction (not re-simulated)
plus relay fault / timing cases (stuck closed, closes too early, AC returns with relay closed).

Relay model [C]: behavioural conductance across the NTC (nodes L1-L2)
      I = V(L1,L2)/Rc * limit((time-trly)/200u, 0, 1)
  Rc = 30 mohm (contact + PCB; typical new sealed PCB power relay class <= 100 mohm [B typ.]),
  closure ramp 200 us (contact bounce and arcing are NOT modelled - stated as a limitation).
  trly = ton + drly ; drly < 0 -> closed from the start (stuck/welded) ; drly = 1e3 -> never closes.
NTC: the NTC_5R subcircuit with instance parameters R25={R25n} B={Bn}; Bn = 0 makes it a
temperature-independent fixed resistor (option C).

Every case switches the AC on at the 90 deg peak (worst case) from the stiff source
(0.05 ohm + 20 uH, the condition under which S1/T01 reproduced the 230 V datasheet inrush).

Run: py -3.14 -I run_limiter_study.py   (builds, one netlist per case, simulates, archives each log as it completes, resumable)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
sys.path.insert(0, HERE)
from asc_builder import Schematic  # noqa: E402
from build_S1 import front_end, COMMON  # noqa: E402

NAME = "S1_T04_LimiterStudy"
# NTC temperatures for hot cases: equilibria from Calculations/ntc_steady_state.py at 60 degC internal
# ambient and the full-load input current of each line (Pin from S2 design, doc 09 / S2_design_calculations).
#   (label, Vrms, f, arrangement, T0 [degC], Vbus0 [V], drly [s], Pload [W])
CASES = [
    # Reduced set (see Documentation/10 sec. 3): conditions already simulated elsewhere are REUSED, not re-run:
    #   115 V cold          -> S1/T01 case 4      230 V hot (103 degC) -> S1/T03 case 5
    #   115 V hot (138 degC) -> S1/T03 case 6
    # Bounded / identical-by-construction cases removed: 60 degC cold-soak (= relay case before closure),
    # relay closing early (bounded by "stuck closed"), fixed 5 ohm + relay (= cold 5 ohm NTC, R independent of T).
    # (label, Vrms, f, arrangement, T0 [degC], Vbus0 [V], drly [s], Pload [W], duration after ton [s])
    ("NTC only - cold 25 degC (cross-check vs S1/T01 case 3)",       230, 50, "ntc",  25,   0, 1e3,   0, 60e-3),
    ("NTC only - cold 25 degC",                                      264, 50, "ntc",  25,   0, 1e3,   0, 60e-3),
    ("NTC only - HOT restart (eq. 264 V full load, 60 degC amb.)",   264, 50, "ntc",  95,   0, 1e3,   0, 60e-3),
    ("NTC only - HOT restart (eq. 88 V 90 % load, 60 degC amb.)",     88, 60, "ntc", 150,   0, 1e3,   0, 60e-3),
    ("NTC + relay - normal: NTC at 60 degC, relay closes ton+60 ms",  264, 50, "rly",  60,   0, 60e-3, 5, 100e-3),
    ("FAULT relay stuck/welded closed, bus discharged (0 V)",        264, 50, "rly",  60,   0,  -1,   0, 60e-3),
    ("AC returns at hold-up end (bus 316 V), relay still closed",    264, 50, "rly",  60, 316,  -1,   0, 60e-3),
    ("AC returns at hold-up end (bus 316 V), NTC only, hot",         264, 50, "ntc",  95, 316, 1e3,   0, 60e-3),
]
N = len(CASES)


def tab(vals):
    return "table(case," + ",".join(f"{k+1},{v}" for k, v in enumerate(vals)) + ")"


def lines():
    return [
        f".step param case 1 {N} 1",
        f".param Vrms={tab([c[1] for c in CASES])} fline={tab([c[2] for c in CASES])}",
        f".param T0={tab([c[4] for c in CASES])} Vb0={tab([c[5] for c in CASES])}",
        f".param drly={tab([c[6] for c in CASES])} Pload={tab([c[7] for c in CASES])} tdur={tab([c[8] for c in CASES])}",
        f".param Bn={tab([0 if c[3] == 'fix' else 3000 for c in CASES])} R25n=5",
        ".param Rline=0.05 Lline=20e-6 Rc=30m tload=0 Vmin=200",
        ".param ton=(2+0.25)/fline trly=if(drly<0,-1,ton+drly) tstop=ton+tdur",
        ".ic V(T_NTC)={T0} V(BUS)={Vb0} V(VRECT)={Vb0} V(PGND)=0",
        ".tran 0 {tstop} 0 2u",
        ".save V(L) V(L1) V(L2) V(BUS) V(PGND) V(VRECT) V(T_NTC) I(Lsrc) I(Brly) I(Dbyp) I(Lboost) I(Cx1)",
        ".meas TRAN Iin_pk MAX abs(I(Lsrc)) FROM {ton} TO {tstop}",
        ".meas TRAN Ibulk_pk MAX I(Dbyp)+I(Lboost) FROM {ton} TO {tstop}",
        ".meas TRAN I2t INTEG I(Lsrc)*I(Lsrc) FROM {ton} TO {tstop}",
        ".meas TRAN Irly_pk MAX abs(I(Brly))",
        ".meas TRAN Irly_rms RMS I(Brly) FROM {tstop-20m} TO {tstop}",
        ".meas TRAN Vntc_preclose MAX abs(V(L1,L2)) FROM {min(max(trly-20m,ton+1m),tstop-2m)} TO {min(max(trly,ton+2m),tstop)}",
        ".meas TRAN Vbus_pk MAX V(BUS,PGND)",
        ".meas TRAN Vbus_end FIND V(BUS,PGND) AT {tstop}",
        ".meas TRAN Tntc_end FIND V(T_NTC) AT {tstop}",
        ".meas TRAN E_ntc PARAM 1.6*(Tntc_end-T0)",
    ]


def build():
    s = Schematic(w=2400, h=1300)
    front_end(s, t03=False, study=True)
    # relay contact (behavioural), drawn above the NTC, connected by net labels L1 / L2
    s.place("bi", "Brly", 928, -240, "R0", value="I=V(L1,L2)/Rc*limit((time-trly)/200u,0,1)",
            attrs=[("WINDOW", "0 24 8 Left 2"), ("WINDOW", "3 24 40 Left 2")])
    s.wire((928, -240), (928, -288)); s.flag(928, -288, "L1")
    s.wire((928, -160), (928, -112)); s.flag(928, -112, "L2")
    s.text(1040, -224, "RLY1: relay contact across NTC1 (behavioural, Rc = 30 mohm) [C]", directive=False)
    y = 680
    s.text(0, y, "S1 / T04 - Inrush-limiter study: NTC only vs NTC + relay bypass vs fixed R + relay "
                 "(stiff source, switch-on at 90 deg)", directive=False); y += 48
    for k, c in enumerate(CASES, 1):
        s.text(0, y, f"case {k}: {c[1]} V/{c[2]} Hz  {c[0]}", directive=False); y += 32
    y += 16
    for d in COMMON + lines():
        s.text(0, y, d); y += 32
    s.h = y + 200
    path = os.path.join(HERE, NAME + ".asc")
    warns = s.write(path)
    return path, warns


if __name__ == "__main__":
    import shutil, glob
    for a in glob.glob(os.path.join(HERE, "..", "Models", "Symbols", "*.asy")):
        shutil.copy(a, HERE)
    p, w = build()
    print("wrote", p)
    for x in w:
        print("  WARN", x)
