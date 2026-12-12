"""Phase C4 - S3 LLC with the L6599A and the REAL protection network (doc 15 s4). Standard library only.
Derived from the C2 bench (build_C2.c2_base) by asserted edits:
  - behavioural CC op-amp (D1) -> LT1638 with Zener anti-wind-up, inside C4_secprot.sub (OR diode Dcc kept)
  - real secondary board C4_secprot.sub: current monitor, overload flag, CC detect, one 3 s / 2 s timer, OVP, DC OK
  - fault opto (PC817) -> L6599A DELAY (> 3.5 V stop, restart after 2.2 uF // 191 k decay, ~1 s)
  - thermal switch (bimetal, NO, 95 C / 85 C) -> LINE to GND through 1 k (OTP, not latched)
  - final values: R_fmax 1.69 k (doc 15 s3.2); ISEN sense resistor 24.9 Ohm (0.8 V at ~10.5 A peak, above the
    short-circuit CC peaks so that a short is CC-limited for 2 s as the datasheet requires) [C]
TSC scales the secondary timer capacitor and C_DELAY together (SCALED development runs); TSC = 1 timing is C4t.
py -3.14 -I build_C4.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_C2 as b2  # noqa: E402
from build_C2 import sub, dele

HERE = b2.HERE
TIMEOUT = {}
LIB = "C:/Users/pc/AppData/Local/LTspice/lib"

PROT_BLOCK = """* ==== Phase C4: real protection network (doc 15 s4) ====
.param TSC=1
XS RTNS OUT1 K CCO VB SGND FLA DOK C4SEC TSC={TSC}
RDOK DOK SGND 100k
* fault opto -> DELAY (primary); collector node clamped at 4.7 V (DELAY abs. max 5 V [A])
X3 FLA SGND FC DELAY PC817 Igain=1.5m
RFC VCC FC 3.3k
DZFC 0 FC 1N750
* OTP: NO bimetal thermal switch on the heatsink, closes at 95 C, re-opens at 85 C [C]; V(TMP) = temperature in C
VTMP TMP 0 25
STH LINE LTH TMP 0 SWTH
RTH LTH 0 1k
.model SWTH SW(Ron=1 Roff=1G Vt=90 Vh=5)
* fault injection: extra load conductance (S3c Bload form)
Bload OUT RTNS I=V(OUT,RTNS)*{GLOAD}
.lib LTC.lib
.lib LTC3.lib
.include {here}/C4_secprot.sub
"""


def c4_base():
    t = b2.c2_base()
    # behavioural CC op-amp and its clamp removed (now LT1638 in C4_secprot.sub); Dcc K CCO stays
    t = dele(t, r"\* D1 CC loop", r"Vccr CCR ", r"Rccin RTNS ", r"Rccf CCO ", r"Cccf CCF1 ", r"Bccop SGND ",
             r"Rccop OPI ", r"Cccop OPI ", r"Dcl1 OPI ", r"Dcl2 VCL ", r"Bcch VCH ", r"Vccl VCL ",
             r"\.model DIDEAL ", r"Bccout CCO ", r"Bccin CCIV ", r"Rov1 OUT1 ", r"Rov2 OVS ")
    t = sub(t, r"^RFMX RFMIN OPC 1\.33k$", "RFMX RFMIN OPC 1.69k")
    t = sub(t, r"^RSN SNS 0 43$", "RSN SNS 0 24.9")
    t = sub(t, r"^CDLY DELAY 0 2\.2u$", "CDLY DELAY 0 {2.2u*TSC}")
    t = sub(t, r"^\* Phase C2 bench \(doc 15\).*$", "* Phase C4 bench (doc 15 s4): L6599A + real protection network, derived from C2")
    t = sub(t, r" V\(CCO\) V\(CCIV\)$", " V(CCO) V(FLA) V(FC) V(DOK) V(TMP) V(xs:if) V(xs:olb) V(xs:ccd) V(xs:tmr) V(xs:to) "
            "V(xs:ovo) V(xs:ovs) V(xs:dkc) V(xu1:dst) V(xu1:oc1) I(Rsh) I(D1) I(D2)")
    t = sub(t, r"^(\.meas TRAN eta PARAM pout/pbus)$", r"\1\n"
            ".meas TRAN t_stop1 WHEN V(xu1:dst)=0.5 RISE=1\n"
            ".meas TRAN t_run1 WHEN V(xu1:dst)=0.5 FALL=1\n"
            ".meas TRAN t_stop2 WHEN V(xu1:dst)=0.5 RISE=2\n"
            ".meas TRAN t_ol1 WHEN V(xs:olb)=6 FALL=1\n"
            ".meas TRAN t_ccd1 WHEN V(xs:ccd)=6 RISE=1\n"
            ".meas TRAN t_to1 WHEN V(xs:to)=6 RISE=1\n"
            ".meas TRAN t_ovp1 WHEN V(xs:ovo)=6 RISE=1\n"
            ".meas TRAN t_oc1 WHEN V(xu1:oc1)=0.5 RISE=1\n"
            ".meas TRAN t_dokoff1 WHEN V(DOK)=6 FALL=1\n"
            ".meas TRAN t_dokon1 WHEN V(DOK)=6 RISE=1\n"
            ".meas TRAN vo1_max MAX V(OUT1)-V(SGND)\n"
            ".meas TRAN io_max MAX abs(I(Rsh))\n"
            ".meas TRAN tmr_max MAX V(xs:tmr)\n"
            ".meas TRAN oc1_frac AVG V(xu1:oc1)\n"
            ".meas TRAN vfc_max MAX V(FC)")
    t = sub(t, r"^\.backanno$", PROT_BLOCK.replace("{here}", HERE.replace("\\", "/")) + ".backanno")
    t = sub(t, r"^\.param TST=", ".param GLOAD=0\n.param TST=")
    # operating point with the real comparators/op-amps: v1 failed (source stepping > 1 h); uic stalled at 0.4 ps.
    # .nodeset guides Newton to the normal running state (initial guesses only, not constraints) [C]
    t = sub(t, r"^\.tran 0 \{TST\} 0 40n$", ".nodeset " + NODESET + "\n.tran 0 {TST} 0 40n")
    return t


def case(t, name, **p):
    for k, v in p.items():
        if k in ("RL", "Vb", "TST", "TW", "LINEFIX", "VRIP"):
            continue
        if k == "TSC":
            t = sub(t, r"^\.param TSC=1$", ".param TSC=" + v)
        elif k == "GLOAD":           # extra load conductance profile (table of time)
            t = sub(t, r"^\.param GLOAD=0$", ".param GLOAD=0")
            t = sub(t, r"^Bload OUT RTNS I=V\(OUT,RTNS\)\*\{GLOAD\}$", "Bload OUT RTNS I=V(OUT,RTNS)*" + v)
        elif k == "LED":             # LED fault switch control (1 = connected)
            t = sub(t, r"^Vledc LEDC SGND 1$", "Vledc LEDC SGND " + v)
        elif k == "SHORT":
            t = sub(t, r"^Vscc SCC SGND 0$", "Vscc SCC SGND " + v)
        elif k == "TMP":
            t = sub(t, r"^VTMP TMP 0 25$", "VTMP TMP 0 " + v)
        elif k == "BUS":             # bus waveform replaces the ripple source (LINE edge tests)
            t = sub(t, r"^VBUS BUS 0 SINE\(400 9\.55 100\) Rser=10m$", "VBUS BUS 0 " + v + " Rser=10m")
        elif k == "COLD":            # start from a discharged output
            t = sub(t, r"V\(OUT1\)=24 V\(OUT\)=24 V\(FBT\)=24", "V(OUT1)=0 V(OUT)=0 V(FBT)=0")
        elif k == "VSET28":          # output adjust at 28 V (T09: R_up 86k -> 102k)
            t = sub(t, r"^Rup FBT REF 86000\.0$", "Rup FBT REF 102000.0")
            t = sub(t, r"V\(OUT1\)=24 V\(OUT\)=24 V\(FBT\)=24", "V(OUT1)=28 V(OUT)=28 V(FBT)=28")
        elif k == "STEP":            # T10 50 -> 100 -> 50 %: RL 4.8 plus 4.8 switched at 25..40 ms
            t = sub(t, r"^RL OUT RTNS \{RL\}$", "RL OUT RTNS {RL}\nRL2 OUT RL2N 4.8\nSLS RL2N RTNS SWC SGND SWL\n"
                    ".model SWL SW(Ron=1m Roff=10Meg Vt=0.5 Vh=0.1)\nVSWC SWC SGND PWL(0 0 0.025 0 0.02501 1 0.04 1 0.04001 0)")
            t = sub(t, r"^(\.meas TRAN eta PARAM pout/pbus)$", r"\1\n"
                    ".meas TRAN v_pre AVG V(OUT)-V(SGND) FROM 15m TO 25m\n"
                    ".meas TRAN v_dip MIN V(OUT)-V(SGND) FROM 25m TO 40m\n"
                    ".meas TRAN v_hi AVG V(OUT)-V(SGND) FROM 35m TO 40m\n"
                    ".meas TRAN v_ovs MAX V(OUT)-V(SGND) FROM 40m TO 55m\n"
                    ".meas TRAN v_post AVG V(OUT)-V(SGND) FROM 50m TO 55m")
        elif k == "CSS":             # D-SC: smaller soft-start cap = faster OCP discharge (120 Ohm switch, datasheet s7.4)
            t = sub(t, r"^CSSX CSS 0 2\.2u$", "CSSX CSS 0 " + v)
        elif k == "AW":              # D-SC anti-windup variant of the secondary board (C4_secprot_aw.sub)
            t = t.replace("/C4_secprot.sub", "/C4_secprot_aw.sub")
        elif k == "STBY":            # D-SC burst-boundary offset (see build_C2.stby_offset)
            t = b2.stby_offset(t, v)
        elif k == "RISE":            # T08 start-up timing
            t = sub(t, r"^(\.meas TRAN eta PARAM pout/pbus)$", r"\1\n"
                    ".meas TRAN t10 WHEN V(OUT)-V(SGND)=2.4 RISE=1\n"
                    ".meas TRAN t90 WHEN V(OUT)-V(SGND)=21.6 RISE=1\n"
                    ".meas TRAN t99 WHEN V(OUT)-V(SGND)=23.76 RISE=1\n"
                    ".meas TRAN vmax_st MAX V(OUT)-V(SGND)\n"
                    ".meas TRAN tr1090 PARAM t90-t10")
        else:
            raise KeyError(k)
    # options shared with build_C2.case
    q = {k: p[k] for k in ("RL", "Vb", "TST", "TW", "LINEFIX", "VRIP") if k in p}
    t2 = t
    for k, v in q.items():
        if k == "RL":
            t2 = sub(t2, r"^(\.param Vb=\S+) RL=\S+", r"\g<1> RL=" + v)
        elif k == "Vb":
            t2 = sub(t2, r"^\.param Vb=\S+", ".param Vb=" + v)
            t2 = sub(t2, r"^VBUS BUS 0 SINE\(400 ", "VBUS BUS 0 SINE(" + v + " ")
        elif k == "TST":
            t2 = sub(t2, r"^\.param TST=\S+ TW=\S+", f".param TST={v} TW={p.get('TW', '0.01')}")
        elif k == "LINEFIX":
            t2 = sub(t2, r"^RLN1 BUS LN1 ", "VLFX LFX 0 " + v + "\nRLN1 LFX LN1 ")
        elif k == "VRIP":
            t2 = sub(t2, r"^VBUS BUS 0 SINE\((\S+) 9\.55 100\)", r"VBUS BUS 0 SINE(\1 " + v + " 100)")
    p_ = os.path.join(HERE, f"C4_{name}.net")
    with open(p_, "w", encoding="utf-8") as f:
        f.write(t2)
    return p_


NODESET = ("V(xs:vr)=2.5 V(xs:ccr)=0.0469 V(xs:ccn)=0.0469 V(CCO)=11.9 V(xs:imn)=0.03 V(xs:imo)=1.0 V(xs:if)=1.0 "
           "V(xs:orf)=1.1 V(xs:olb)=12 V(xs:kd)=6.9 V(xs:ccd)=0 V(xs:tmr)=0 V(xs:to)=0 V(xs:tl)=0 V(xs:ovs)=1.97 "
           "V(xs:ovo)=0 V(xs:fl)=0 V(FLA)=0 V(FC)=4.7 V(DELAY)=0 V(xs:dk1)=24 V(xs:dks)=2.75 V(xs:dkc)=12 "
           "V(xs:dkd)=12 V(DOK)=12 V(LTH)=0")
TF = 0.02   # fault instant: 20 ms (soft start from 238 kHz settled, doc 15 s3)
G13 = "0.125"       # 2.4 -> 1.846 Ohm (13 A), S3c E1b
G12 = "0.416667"    # 2.4 -> 1.2 Ohm, S3c E2
G15 = "0.208333"    # 2.4 -> 1.6 Ohm (15 A)


def build_all():
    b = c4_base()
    tb = lambda pts: "table(time," + ",".join(pts) + ")"
    c = {
        "s_op": case(b, "s_op", TST="1e-8", TW="1e-9"),             # operating point only
        "s_smoke": case(b, "s_smoke", TST="0.005", TW="0.001"),   # 5 ms: operating point and speed check
        # regression with protections idle (vs C2 a_full)
        "p0_full": case(b, "p0_full"),
        # 300 V full load (hold-up end): K is highest here (8.4 V) -> no false CC action through the OR diode
        "p1_300v": case(b, "p1_300v", Vb="300", LINEFIX="400"),
        # E1: ramp 2.4 -> 1.2 -> 2.4 Ohm (timers at full scale = no trip): OL flag, CC onset (G3), DC OK
        "e1_ramp": case(b, "e1_ramp", TST="0.095", GLOAD=tb(["0", "0", "0.02", "0", "0.05", G12, "0.06", G12, "0.09", "0", "0.095", "0"])),
        # E1b: 10 -> 13 A at 20 ms; overload timer SCALED 1/60 (3 s -> 50 ms), hiccup off 1 s -> 16.7 ms
        "e1b_ovl": case(b, "e1b_ovl", TST="0.14", TSC="0.0166667", GLOAD=tb(["0", "0", "0.02", "0", "0.02001", G13, "0.14", G13])),
        # E2: 1.2 Ohm at 20 ms -> CC; CC timer SCALED 0.025 (2 s -> 50 ms), off 25 ms
        "e2_cc12": case(b, "e2_cc12", TST="0.13", TSC="0.025", GLOAD=tb(["0", "0", "0.02", "0", "0.02001", G12, "0.13", G12])),
        # E2s: 10 mOhm short at 20 ms
        "e2s_short": case(b, "e2s_short", TST="0.13", TSC="0.025", SHORT="PWL(0 0 0.02 0 0.020001 1)"),
        # D-SC fix check: same dead short with the STBY burst-boundary offset
        "s_op_aw": case(b, "s_op_aw", TST="1e-8", TW="1e-8", AW="1"),
        "e2s_css47": case(b, "e2s_css47", TST="0.13", TSC="0.025", SHORT="PWL(0 0 0.02 0 0.020001 1)", CSS="0.47u"),
        "e2s_css22": case(b, "e2s_css22", TST="0.13", TSC="0.025", SHORT="PWL(0 0 0.02 0 0.020001 1)", CSS="0.22u"),
        "e2s_aw": case(b, "e2s_aw", TST="0.13", TSC="0.025", SHORT="PWL(0 0 0.02 0 0.020001 1)", AW="1"),
        "e2s_aw_sby": case(b, "e2s_aw_sby", TST="0.13", TSC="0.025", SHORT="PWL(0 0 0.02 0 0.020001 1)", AW="1", STBY="1Meg"),
        "e2s_sby": case(b, "e2s_sby", TST="0.13", TSC="0.025", SHORT="PWL(0 0 0.02 0 0.020001 1)", STBY="1Meg"),
        # E3a: OVP at no load, opto LED opened at 20 ms (SCALED 0.01)
        "e3a_ovp0": case(b, "e3a_ovp0", RL="1000", VRIP="0", TST="0.08", TSC="0.01", LED="PWL(0 1 0.02 1 0.020001 0)"),
        # E3b (G1): opto LED opened at 20 ms at full load
        "e3b_ovp10": case(b, "e3b_ovp10", TST="0.08", TSC="0.01", LED="PWL(0 1 0.02 1 0.020001 0)"),
        # E4: start into a persistent short from the discharged state
        "e4_rst": case(b, "e4_rst", TST="0.1", TSC="0.025", COLD="1", SHORT="PWL(0 0 1e-7 1)"),
        # OTP (G8): heatsink 25 -> 100 C at 20 ms, 80 C at 35 ms (logic demonstration)
        "p7_otp": case(b, "p7_otp", TST="0.08", TMP="PWL(0 25 0.02 25 0.0201 100 0.035 100 0.0351 80)"),
        # LINE (G9): bus 250 -> 400 V (on at ~380 V), hold, 400 -> 280 V (off at ~300 V); full load
        "p8_line": case(b, "p8_line", TST="0.1", BUS="PWL(0 250 0.03 400 0.06 400 0.1 280)"),
        # G7: T08 start-up from discharged output, full load; T09 28 V; T10 load step
        "t08_start": case(b, "t08_start", TST="0.2", COLD="1", RISE="1"),
        "t08_css47": case(b, "t08_css47", TST="0.2", COLD="1", RISE="1", CSS="0.47u"),
        "t09_28v": case(b, "t09_28v", RL="3.267", VSET28="1"),
        "t10_step": case(b, "t10_step", RL="4.8", TST="0.055", STEP="1"),
    }
    return c


TIMEOUT.update({"p1_300v": 3600, "s_op": 110, "s_op_aw": 110, "s_smoke": 900, "p0_full": 3600, "e1_ramp": 5400, "e1b_ovl": 7200, "e2_cc12": 7200, "e2s_short": 7200, "e2s_sby": 7200, "e2s_aw": 7200, "e2s_css47": 7200, "e2s_css22": 7200, "t08_css47": 7200, "e2s_aw_sby": 7200, "e3a_ovp0": 5400,
                "e3b_ovp10": 5400, "e4_rst": 7200, "p7_otp": 5400, "p8_line": 5400, "t08_start": 7200, "t09_28v": 3600,
                "t10_step": 3600})

if __name__ == "__main__":
    for k, v in build_all().items():
        print(k, v)
