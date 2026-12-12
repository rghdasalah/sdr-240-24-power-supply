"""
build_S1.py — generates the Stage S1 (input front end) LTspice schematics.

Circuit (identical in every test bench; only the directive block differs):
  mains source (behavioural, ideal switch-on at a chosen phase) -> line impedance
  -> X-cap + discharge resistor -> common-mode choke -> Y-caps to FG(earth)
  -> NTC inrush limiter -> diode bridge -> PFC input film cap
  -> [PFC boost inductor + boost diode]  || bypass diode  -> bulk capacitor -> load
The PFC MOSFET is intentionally absent in S1: during inrush the PFC controller is
still in UVLO / soft-start, so the switch is off. It is added in stage S2.

Run:  py -3.14 -I build_S1.py      (writes the .asc files next to this script)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
from asc_builder import Schematic  # noqa: E402


def front_end(s: Schematic, t03=False, study=False):
    """t03=True adds the switch-on sensitivity elements (Lsrc parallel damping, MOV);
    study=True parameterises the NTC (R25={R25n} B={Bn}) for the inrush-limiter study
    (build_limiter_study.py). The T01/T02/T03 drawings are left exactly as before."""
    # ---- mains source: behavioural V so switch-on phase is exact (see .func Vline)
    s.place("bv", "B1", 0, 240, "R0", value="V=Vline(time)")
    s.wire((0, 256), (0, 128)); s.flag(0, 128, "SRC")
    # ---- line (source) impedance: IEC 60725 reference impedance (parameterised)
    s.place("ind", "Lsrc", 128, 144, "R270", value="{Lline}",
            attrs=[("SpiceLine", "Rser={Rline}" + (" Rpar={Rpsrc}" if t03 else ""))])
    s.wire((0, 128), (144, 128))
    s.wire((224, 128), (288, 128)); s.flag(288, 128, "L")
    s.wire((288, 128), (352, 128))
    # ---- X capacitor + discharge resistor
    s.place("cap", "Cx1", 336, 264, "R0", value="0.47u", attrs=[("SpiceLine", "Rser=10m")])
    s.wire((352, 264), (352, 128)); s.wire((352, 328), (352, 464))
    s.place("res", "Rdis", 432, 248, "R0", value="1Meg")
    s.wire((448, 264), (448, 128)); s.wire((448, 344), (448, 464))
    s.wire((352, 128), (448, 128)); s.wire((448, 128), (560, 128))
    # ---- neutral / return rail = node 0 (TN system: neutral earthed at the source)
    s.wire((0, 336), (0, 464))
    if t03:
        # MOV (275 VAC class varistor, behavioural power law - see .func Imov) across L-N
        s.place("bi", "Bmov", 288, 280, "R0", value="I=Imov(V(L))",
                attrs=[("WINDOW", "0 -16 24 Right 2"), ("WINDOW", "3 -16 56 Right 2")])
        s.wire((288, 280), (288, 128)); s.wire((288, 360), (288, 464))
        s.wire((0, 464), (288, 464)); s.wire((288, 464), (352, 464))
    else:
        s.wire((0, 464), (352, 464))
    s.wire((352, 464), (448, 464)); s.wire((448, 464), (560, 464))
    s.wire((0, 464), (0, 560)); s.flag(0, 560, "0")
    # ---- common-mode choke (two coupled windings, same orientation -> DM flux cancels)
    s.place("ind", "Lcm1", 544, 144, "R270", value="10m", attrs=[("SpiceLine", "Rser=0.15 Rpar=2k")])
    s.place("ind", "Lcm2", 544, 480, "R270", value="10m", attrs=[("SpiceLine", "Rser=0.15 Rpar=2k")])
    s.wire((640, 128), (736, 128)); s.flag(736, 128, "L1")
    s.wire((736, 128), (944, 128))
    s.wire((640, 464), (832, 464)); s.wire((832, 464), (928, 464)); s.flag(928, 464, "N1")
    # ---- Y capacitors to FG (= earth = node 0)
    s.place("cap", "Cy1", 720, 192, "R0", value="2.2n")
    s.wire((736, 192), (736, 128)); s.wire((736, 256), (736, 304))
    s.place("cap", "Cy2", 848, 416, "R180", value="2.2n")
    s.wire((832, 416), (832, 464)); s.wire((832, 352), (832, 304))
    s.wire((736, 304), (832, 304))
    s.wire((736, 304), (672, 304)); s.wire((672, 304), (672, 400)); s.flag(672, 400, "0")
    # ---- NTC inrush limiter (subcircuit NTC_5R in ../Models/SDR240_models.lib)
    s.place("NTC_5R", "NTC1", 928, 144, "R270", value="NTC_5R",
            attrs=[("WINDOW", "0 -8 40 Right 2"), ("WINDOW", "3 -8 76 Right 2")]
            + ([("SpiceLine", "R25={R25n} B={Bn}")] if study else []))  # text below body, T pin above
    s.wire((984, 104), (984, 48)); s.flag(984, 48, "T_NTC")
    s.wire((1024, 128), (1088, 128)); s.wire((1088, 128), (1088, 296)); s.flag(1088, 296, "L2")
    s.wire((1088, 296), (1184, 296))
    # ---- diode bridge (standard-recovery 600 V rectifier model RR2LAM6S)
    # Columns 192 px apart so the value text of the right column clears the left column.
    for name, sx, sy in (("D1", 1200, 240), ("D2", 1200, 416), ("D3", 1392, 240), ("D4", 1392, 416)):
        s.place("diode", name, sx, sy, "R180", value="RR2LAM6S")
    s.wire((1184, 240), (1184, 296)); s.wire((1184, 352), (1184, 296))
    s.wire((1376, 240), (1376, 296)); s.wire((1376, 352), (1376, 296)); s.flag(1376, 296, "N1")
    # rectified + rail
    X = lambda x: x + 96          # everything right of the bridge is shifted 96 px (layout only)
    s.wire((1184, 176), (1184, 112)); s.wire((1376, 176), (1376, 112))
    s.wire((1184, 112), (1376, 112)); s.wire((1376, 112), (X(1408), 112))
    s.wire((X(1408), 112), (X(1456), 112)); s.wire((X(1456), 112), (X(1504), 112))
    s.flag(X(1408), 112, "VRECT")
    # primary ground rail (PGND, floating w.r.t. earth except through the bridge)
    s.wire((1184, 416), (1184, 512)); s.wire((1376, 416), (1376, 512))
    s.wire((1184, 512), (1376, 512)); s.wire((1376, 512), (X(1408), 512))
    s.wire((X(1408), 512), (X(1952), 512)); s.wire((X(1952), 512), (X(2112), 512))
    # ---- PFC input HF film capacitor
    s.place("cap", "Cin", X(1392), 280, "R0", value="0.47u", attrs=[("SpiceLine", "Rser=10m")])
    s.wire((X(1408), 280), (X(1408), 112)); s.wire((X(1408), 344), (X(1408), 512))
    # ---- PFC boost inductor + boost diode (MOSFET absent in S1)
    s.place("ind", "Lboost", X(1488), 128, "R270", value="700u", attrs=[("SpiceLine", "Rser=0.1")])
    s.wire((X(1584), 112), (X(1648), 112))
    s.wire((X(1648), 112), (X(1648), 176)); s.flag(X(1648), 176, "PFC_SW")  # label on a stub, clear of Dboost text
    s.wire((X(1648), 112), (X(1696), 112))
    s.place("diode", "Dboost", X(1696), 128, "R270", value="RFUH10TF6S")
    # ---- bypass diode (carries inrush around Lboost/Dboost); routed high so the
    #      vertical value text of Dboost does not touch it
    s.wire((X(1456), 112), (X(1456), -80)); s.wire((X(1456), -80), (X(1584), -80))
    s.place("diode", "Dbyp", X(1584), -64, "R270", value="RR2LAM6S")
    s.wire((X(1648), -80), (X(1856), -80)); s.wire((X(1856), -80), (X(1856), 112))
    # ---- HV bus
    s.wire((X(1760), 112), (X(1856), 112)); s.wire((X(1856), 112), (X(1952), 112)); s.wire((X(1952), 112), (X(2112), 112))
    s.place("cap", "Cbulk", X(1936), 280, "R0", value="180u", attrs=[("SpiceLine", "Rser=0.3")])
    s.wire((X(1952), 280), (X(1952), 112)); s.wire((X(1952), 344), (X(1952), 512))
    # ---- load: behavioural constant-power sink (represents the downstream converter)
    s.place("bi", "Bload", X(2112), 272, "R0", value="I=Iload(time,V(BUS,PGND))")
    s.wire((X(2112), 272), (X(2112), 112)); s.flag(X(2112), 112, "BUS")
    s.wire((X(2112), 352), (X(2112), 512)); s.flag(X(2112), 512, "PGND")

COMMON = [
    ".include ../Models/SDR240_models.lib",
    "K1 Lcm1 Lcm2 0.99",
    ".param Vpk=Vrms*sqrt(2)",
    ".func Vline(t) Vpk*sin(2*pi*fline*t)*limit((t-ton)/1e-6,0,1)",
    ".func Iload(t,v) Pload*limit((t-tload)/1e-3,0,1)/max(v,Vmin)",
    ".options plotwinsize=0",
]

TESTS = {
    "S1_T01_Inrush": dict(
        title="S1 / T01 - Cold-start inrush, switch-on at the positive voltage peak (90 deg), no load",
        lines=[
            ".step param case list 1 2 3 4",
            ".param Vrms=table(case,1,230,2,115,3,230,4,115)",
            ".param fline=table(case,1,50,2,60,3,50,4,60)",
            ".param Rline=table(case,1,0.4,2,0.4,3,0.05,4,0.05)",
            ".param Lline=table(case,1,796e-6,2,796e-6,3,20e-6,4,20e-6)",
            ".param ton=(2+0.25)/fline Pload=0 tload=1 Vmin=200",
            ".tran 0 150m 0 2u",
            ".meas TRAN Iin_pk MAX abs(I(Lsrc))",
            ".meas TRAN I2t INTEG I(Lsrc)*I(Lsrc)",
            ".meas TRAN Ibyp_pk MAX I(Dbyp)",
            ".meas TRAN Ibulk_pk MAX I(Dbyp)+I(Lboost)",
            ".meas TRAN Icx_pk MAX abs(I(Cx1))",
            ".meas TRAN Iboost_pk MAX I(Lboost)",
            ".meas TRAN Vbus_pk MAX V(BUS,PGND)",
            ".meas TRAN Vbus_end FIND V(BUS,PGND) AT 145m",
            ".meas TRAN Tntc_end FIND V(T_NTC) AT 145m",
        ],
        notes=[
            "case 1: 230 VAC/50 Hz, IEC 60725 ref. impedance (0.4 ohm + 796 uH)",
            "case 2: 115 VAC/60 Hz, same impedance",
            "case 3/4: low-impedance source (0.05 ohm + 20 uH) - sensitivity bound",
        ]),
    "S1_T02_Leakage": dict(
        title="S1 / T02 - Earth leakage current through the Y-capacitors (no load)",
        lines=[
            ".step param case list 1 2 3",
            ".param Vrms=table(case,1,240,2,240,3,264)",
            ".param fline=table(case,1,60,2,50,3,50)",
            ".param Rline=0.4 Lline=796e-6",
            ".param ton=0 Pload=0 tload=1 Vmin=200",
            ".tran 0 200m 0 5u",
            ".meas TRAN Ileak_rms RMS I(Cy1)+I(Cy2) FROM 100m TO 200m",
            ".four {fline} 9 1 I(Cy1)",
            ".meas TRAN Vin_rms RMS V(L) FROM 100m TO 200m",
        ],
        notes=[
            "case 1: 240 VAC/60 Hz (datasheet condition)   case 2: 240 VAC/50 Hz   case 3: 264 VAC/50 Hz",
            "Leakage = I(Cy1)+I(Cy2) flowing into FG/earth (neutral earthed at source).",
        ]),
    "S1_T03_SwitchOn": dict(
        t03=True,
        title="S1 / T03 - Switch-on overshoot sensitivity and hot-restart inrush (no load)",
        lines=[
            ".step param case list 1 2 3 4 5 6",
            ".param Vrms=if(case==6,115,230) fline=if(case==6,60,50)",
            ".param Rline=0.05 Lline=20e-6",
            ".param phase=if(case==2,45,90)",
            ".param mov=if(case==3,1,0)",
            ".param Rpsrc=if(case==4,65,1e9)",
            ".param T0=if(case==5,103,if(case==6,138,25))",
            ".ic V(T_NTC)={T0}",
            ".func Imov(v) mov*1m*sgn(v)*min(pwr(abs(v)/430,23),1e6)",
            ".param ton=(2+phase/360)/fline Pload=0 tload=1 Vmin=200",
            ".tran 0 110m 0 2u",
            ".meas TRAN VL_pk MAX abs(V(L))",
            ".meas TRAN Icx_pk MAX abs(I(Cx1))",
            ".meas TRAN Iin_pk MAX abs(I(Lsrc))",
            ".meas TRAN Ibulk_pk MAX I(Dbyp)+I(Lboost)",
            ".meas TRAN Imov_pk MAX abs(I(Bmov))",
            ".meas TRAN Emov INTEG V(L)*I(Bmov)",
            ".meas TRAN VrD1 MAX V(VRECT,L2)",
            ".meas TRAN VrD2 MAX V(L2,PGND)",
            ".meas TRAN VrD3 MAX V(VRECT,N1)",
            ".meas TRAN VrD4 MAX V(N1,PGND)",
            ".meas TRAN Vbus_pk MAX V(BUS,PGND)",
            ".meas TRAN I2t INTEG I(Lsrc)*I(Lsrc)",
            ".meas TRAN Tntc_start FIND V(T_NTC) AT 1m",
        ],
        notes=[
            "all cases: stiff source 0.05 ohm + 20 uH; 1-5: 230 VAC/50 Hz, 6: 115 VAC/60 Hz",
            "1 baseline 90 deg | 2 switch-on at 45 deg | 3 + MOV (275 VAC class: 1 mA @ 430 V, 100 A @ 710 V [B] typ.)",
            "4 lossy wiring: Rpar = 65 ohm across Lsrc (Q ~ 10 at the 52 kHz ring) [C] sensitivity, not a datasheet fit",
            "5 hot restart 230 V: NTC at 103 degC | 6 hot restart 115 V: NTC at 138 degC (equilibria from Calculations/ntc_steady_state.py)",
        ]),
}


def build(name, cfg):
    s = Schematic(w=2400, h=1300)
    front_end(s, cfg.get("t03", False))
    y = 680
    s.text(0, y, cfg["title"], directive=False); y += 48
    for n in cfg["notes"]:
        s.text(0, y, n, directive=False); y += 32
    y += 16
    for d in COMMON + cfg["lines"]:
        s.text(0, y, d); y += 32
    s.text(1184, 680, "Evidence: topology blocks [A] datasheet; component values [C] engineering assumptions - see Documentation/08", directive=False)
    s.text(1184, 712, "PFC MOSFET intentionally absent in S1 (controller in UVLO during inrush); added in S2", directive=False)
    path = os.path.join(HERE, name + ".asc")
    warns = s.write(path)
    return path, warns, s.nets()


if __name__ == "__main__":
    import shutil, glob
    for a in glob.glob(os.path.join(HERE, "..", "Models", "Symbols", "*.asy")):
        shutil.copy(a, HERE)   # LTspice finds symbols in the schematic's own folder
    for name, cfg in TESTS.items():
        p, w, nets = build(name, cfg)
        print("wrote", p)
        for x in w:
            print("  WARN", x)
    print("\nIntended connectivity (builder view):")
    for k, v in nets.items():
        print(f"  {k:7s} {v}")
