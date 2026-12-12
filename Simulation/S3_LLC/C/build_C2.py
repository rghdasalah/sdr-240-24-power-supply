"""Phase C2 - S3 LLC regulation bench with the L6599A macro-model (doc 15). Standard library only.
Derived from the frozen S3c regulation bench S3c/c0_reg.net by asserted edits (sub() fails if a pattern is missing):
  - behavioural controller (VCO, phase, gate B-sources, burst comparator, OCH fast OCP, PSS restart) -> L6599A
  - S3c protection logic removed here (real protection network is Phase C4); CC loop (D1) kept unchanged
  - tank re-ordered SW-Lr-Lp-Cr-GND (electrically the same series tank) so that the lossless ISEN sense
    (220 pF + 43 Ohm in parallel with Cr, datasheet fig. 28b) has a ground-referenced capacitor
  - opto: collector -> RFmax 1.33k -> RFMIN; STBY on the collector node (datasheet block diagram)
  - CF = 1 nF: R_led 2.7k -> 4.53k and R_b 1k -> 1.65k keep the loop gain (Hz per LT1431 cathode volt) of S3b
Component values: doc 15 s2 [Calc]/[C].   py -3.14 -I build_C2.py"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
S3 = os.path.abspath(os.path.join(HERE, ".."))
MODELS = os.path.abspath(os.path.join(HERE, "..", "..", "Models")).replace("\\", "/")
TIMEOUT = {}


def rd(rel):
    with open(os.path.join(S3, rel), encoding="utf-8") as f:
        return f.read()


def sub(t, pat, rep, n=1, flags=re.M):
    new, k = re.subn(pat, lambda m: m.expand(rep), t, flags=flags)
    assert k == n, f"pattern {pat!r}: {k} matches, expected {n}"
    return new


def dele(t, *pats):
    for p in pats:
        t = sub(t, r"^" + p + r".*\n", "")
    return t


L6599A_BLOCK = """* ==== Phase C2: L6599A macro-model (primary, PGND = node 0) and its external parts [doc 15 s2] ====
XU1 CSS DELAY CF RFMIN OPC ISEN LINE 0 PFS 0 LVG VCC SW HVG VBOOT L6599A CFV=1n TD=300n
RGHX HVG GH 2.2
RGLX LVG GL 2.2
CBOOT VBOOT SW 220n
VVCC VCC 0 15
RPFS VCC PFS 10k
RFMN RFMIN 0 6.04k
RFMX RFMIN OPC 1.33k
RSSX RFMIN CSS 2.32k
CSSX CSS 0 2.2u
CDLY DELAY 0 2.2u
RDLY DELAY 0 191k
RLN1 BUS LN1 2.05Meg
RLN2 LN1 LN2 2.05Meg
RLN3 LN2 LINE 2.05Meg
RLN4 LINE 0 25.5k
CLN LINE 0 10n
* lossless current sense (datasheet fig. 28b): Cs // Cr, Rs to GND, peak rectifier + filter into ISEN
CSN P SNS 220p
RSN SNS 0 43
DSN1 SNS IS1 1N4148
DSN2 0 SNS 1N4148
RISF IS1 ISEN 1k
CISF ISEN 0 4.7n
RISD ISEN 0 47k
.include {models}/L6599A_macro.sub
"""


def c2_base():
    t = rd("S3c/c0_reg.net")
    # behavioural gate drive -> L6599A outputs
    t = dele(t, r"BGH GHB SW ", r"RGH GHB GH ", r"BGL GLB 0 ", r"RGL GLB GL ")
    # tank re-order: SW-Lr-Lp-Cr-GND
    t = sub(t, r"^Cr SW A 39n Rser=10m$", "Lr SW A 65µ Rser=50m Rpar=1Meg")
    t = sub(t, r"^Lr A P 65µ Rser=50m Rpar=1Meg$", "Lp A P 320µ Rser=0.15")
    t = sub(t, r"^Lp P 0 320µ Rser=0\.15$", "Cr P 0 39n Rser=10m")
    # behavioural controller removed
    t = dele(t, r"VRT RT 0 2", r"Rfmin RT 0 3\.64k", r"\.param SSEN=0", r"BF FSW 0 ", r"BBN BN 0 ", r"RBS BN BST ",
             r"CBS BST 0 ", r"Bphi 0 PHI ", r"Cphi PHI 0 ", r"Rphi PHI 0 ", r"\* ---- behavioural controller")
    # opto: collector to the RFmax / STBY node; gain-preserving LED network for CF = 1 nF
    t = sub(t, r"^X1 LAX K RT 0 PC817 Igain=1\.5m$", "X1 LAX K OPC 0 PC817 Igain=1.5m")
    t = sub(t, r"^Rled VB LA 2\.7k$", "Rled VB LA 4.53k")
    t = sub(t, r"^Rb LA K 1k$", "Rb LA K 1.65k")
    # S3c protection logic and its primary actions removed (Phase C4 replaces them with real parts)
    t = dele(t, r"\* D2 fast OCP", r"Coch OCH 0 ", r"Boch 0 OCH ", r"Roch OCH 0 ", r"\* D5 restart soft start",
             r"Cpss PSS 0 ", r"Bpss 0 PSS ", r"Rpss PSS 0 ", r"Scsr SS SGND ", r"\.model SWCS SW",
             r"\* D6 OVP divider, D7", r"Bdcr DCR SGND ", r"Vdka DOKA SGND ", r"Sdok DOKA DOKB ", r"Rdkb DOKB SGND ",
             r"\.model SWDK SW", r"XP RTNS CCIV ", r"\.include .*S3c_prot\.sub")
    t = sub(t, r"^\.ic .*$", ".ic V(SW)={Vb/2} V(A)={Vb/2} V(P)={Vb/2} V(OUT1)=24 V(OUT)=24 V(FBT)=24 V(SGND)=0 "
            "V(RTNS)=0 V(SS)=0 V(K)=7.25 V(CSS)=0")
    t = sub(t, r"^\* S3c protection bench: .*$", "* Phase C2 bench (doc 15): L6599A macro-model, closed loop, derived from S3c/c0_reg.net")
    t = sub(t, r"^\.save .*$", ".save V(OUT) V(OUT1) V(SGND) V(RTNS) V(K) V(REF) V(SS) V(BUS) V(SW) V(GH) V(GL) V(A) V(P) "
            "V(OPC) V(RFMIN) V(CSS) V(DELAY) V(ISEN) V(LINE) V(PFS) V(VBOOT) V(xu1:fsw) V(xu1:bur) V(xu1:oc1) V(xu1:run) V(xu1:lat) V(xu1:dfx) "
            "I(Lr) I(Dss) I(Dcc) I(Rled) I(RFMX) I(VVCC) V(FBT) I(VBUS) V(CCO) V(CCIV)")
    t = sub(t, r"^\.meas TRAN fsw AVG V\(FSW\) .*$", ".meas TRAN fsw AVG V(xu1:fsw) FROM {TST-TW} TO {TST}")
    t = sub(t, r"^\.meas TRAN fsw_min MIN V\(FSW\) .*$", ".meas TRAN fsw_min MIN V(xu1:fsw) FROM {TST-TW} TO {TST}")
    t = sub(t, r"^\.meas TRAN fsw_max MAX V\(FSW\) .*$", ".meas TRAN fsw_max MAX V(xu1:fsw) FROM {TST-TW} TO {TST}")
    t = sub(t, r"^\.meas TRAN bst_max .*$", ".meas TRAN bur_max MAX V(xu1:bur) FROM {TST-TW} TO {TST}")
    t = sub(t, r"^\.meas TRAN bst_avg .*$", ".meas TRAN bur_avg AVG V(xu1:bur) FROM {TST-TW} TO {TST}")
    t = sub(t, r"^(\.meas TRAN idss_max .*)$", r"\1\n"
            ".meas TRAN iopto AVG I(RFMX) FROM {TST-TW} TO {TST}\n"
            ".meas TRAN vopc_min MIN V(OPC) FROM {TST-TW} TO {TST}\n"
            ".meas TRAN visen_max MAX V(ISEN) FROM {TST-TW} TO {TST}\n"
            ".meas TRAN visen_avg AVG V(ISEN) FROM {TST-TW} TO {TST}\n"
            ".meas TRAN ivcc AVG I(VVCC) FROM {TST-TW} TO {TST}\n"
            ".meas TRAN vboot_min MIN V(VBOOT)-V(SW) FROM {TST-TW} TO {TST}\n"
            ".meas TRAN vline AVG V(LINE) FROM {TST-TW} TO {TST}\n"
            ".meas TRAN vdelay_max MAX V(DELAY) FROM 0 TO {TST}\n"
            ".meas TRAN lat_max MAX V(xu1:lat) FROM 0 TO {TST}\n"
            ".meas TRAN visen_pk MAX V(ISEN) FROM 0 TO {TST}\n"
            ".meas TRAN fsw_start MAX V(xu1:fsw) FROM 0 TO {TST}\n"
            ".meas TRAN pout AVG (V(OUT)-V(RTNS))*(V(OUT)-V(RTNS))/RL FROM {TST-TW} TO {TST}\n"
            ".meas TRAN eta PARAM pout/pbus")
    t = sub(t, r"^\.backanno$", L6599A_BLOCK.format(models=MODELS) + ".backanno")
    return t


def stby_offset(t, rpu):
    """D-SC fix: STBY (pin 5) sits one diode above the opto node OPC (1N4148 STBY->OPC, pull-up RPU from VCC),
    so burst starts at a lower OPC = higher frequency (~156-170 kHz instead of ~116-130 kHz). The RFmin law
    (RFMN/RFMX) is unchanged; only the burst boundary moves."""
    t = sub(t, r"^XU1 CSS DELAY CF RFMIN OPC ISEN ", "XU1 CSS DELAY CF RFMIN STBY ISEN ")
    t = sub(t, r"^RFMX RFMIN OPC (\S+)$", r"RFMX RFMIN OPC \1" + "\nDSBY STBY OPC 1N4148\nRSBY VCC STBY " + rpu)
    t = sub(t, r" V\(OPC\) V\(RFMIN\) ", " V(OPC) V(STBY) V(RFMIN) ")
    return t


def case(t, name, **p):
    for k, v in p.items():
        if k == "RL":
            t = sub(t, r"^(\.param Vb=\S+) RL=\S+", r"\g<1> RL=" + v)
        elif k == "Vb":
            t = sub(t, r"^\.param Vb=\S+", ".param Vb=" + v)
            t = sub(t, r"^VBUS BUS 0 SINE\(400 ", "VBUS BUS 0 SINE(" + v + " ")
        elif k == "TST":
            t = sub(t, r"^\.param TST=\S+ TW=\S+", f".param TST={v} TW={p.get('TW', '0.01')}")
        elif k == "TW":
            continue
        elif k == "LINEFIX":   # test-only: LINE divider fed from a fixed source, so the bus-UVLO edge does not act
            t = sub(t, r"^RLN1 BUS LN1 ", "VLFX LFX 0 " + v + "\nRLN1 LFX LN1 ")
        elif k == "RFMAX":     # burst entry point: f_b = (2/6.04k + 0.76/RFMAX)/(6*1n)
            t = sub(t, r"^RFMX RFMIN OPC 1\.33k$", "RFMX RFMIN OPC " + v)
        elif k == "STBY":      # D-SC burst-boundary offset (pull-up value)
            continue
        elif k == "VRIP":      # 100 Hz bus ripple amplitude scaled to the load [Calc: PFC ripple ~ P]; frozen bench: 9.55 V at 250 W
            t = sub(t, r"^VBUS BUS 0 SINE\((\S+) 9\.55 100\)", r"VBUS BUS 0 SINE(\1 " + v + " 100)")
        elif k == "STEP":      # G6: load step RL -> RL||STEP at 0.10 s, back at 0.13 s (240||240: 0.1 -> 0.2 -> 0.1 A)
            t = sub(t, r"^RL OUT RTNS \{RL\}$", "RL OUT RTNS {RL}\nSLS OUT LS1 LST 0 SWLS\nRLS LS1 RTNS " + v +
                    "\nVLST LST 0 PULSE(0 1 0.1 1u 1u 0.03 1)\n.model SWLS SW(Ron=10m Roff=1G Vt=0.5 Vh=0)")
            t = sub(t, r"^(\.meas TRAN pout .*)$", r"\1\n"
                    ".meas TRAN v_pre AVG V(OUT)-V(RTNS) FROM 0.09 TO 0.1\n"
                    ".meas TRAN v_up_min MIN V(OUT)-V(RTNS) FROM 0.1 TO 0.13\n"
                    ".meas TRAN v_up_max MAX V(OUT)-V(RTNS) FROM 0.1 TO 0.13\n"
                    ".meas TRAN v_up_end AVG V(OUT)-V(RTNS) FROM 0.125 TO 0.13\n"
                    ".meas TRAN v_dn_max MAX V(OUT)-V(RTNS) FROM 0.13 TO 0.16\n"
                    ".meas TRAN v_dn_min MIN V(OUT)-V(RTNS) FROM 0.13 TO 0.16\n"
                    ".meas TRAN v_dn_end AVG V(OUT)-V(RTNS) FROM 0.155 TO 0.16")
        else:
            raise KeyError(k)
    if "STBY" in p:            # after RFMAX so the RFMX line already holds its final value
        t = stby_offset(t, p["STBY"])
    p_ =os.path.join(HERE, f"C2_{name}.net")
    with open(p_, "w", encoding="utf-8") as f:
        f.write(t)
    return p_


TIMEOUT.update({"s_smoke": 900, "a_full": 3600, "b_noload": 5400, "c_300v": 3600, "b2_noload": 5400, "d2_01a": 5400, "b3_noload_133": 5400, "b3_noload_169": 5400, "d3_01a": 5400, "g6_step": 6000, "b4_noload_sby": 5400})


def build_all():
    b = c2_base()
    return {
        "s_smoke": case(b, "s_smoke", TST="0.003", TW="0.001"),      # 3 ms smoke run (speed / sanity)
        "a_full": case(b, "a_full"),                                   # 400 V, 2.4 Ohm (10 A), 50 ms, 10 ms window
        "b_noload": case(b, "b_noload", RL="1k", TST="0.15", TW="0.1"),  # no load (1 kOhm bleed), >= 2 limit cycles (G5 rule)
        "c_300v": case(b, "c_300v", Vb="300", LINEFIX="400"),          # hold-up end, full load (power stage at 300 V;
                                                                       # the 300 V bus UVLO edge itself is tested in C4)
        # G5: burst entry lowered from 150 to 130 kHz (RFMAX 1.33k -> 1.69k), no load and 0.1 A (G6 point)
        "b2_noload": case(b, "b2_noload", RL="1k", TST="0.15", TW="0.1", RFMAX="1.69k"),
        "d2_01a": case(b, "d2_01a", RL="240", TST="0.15", TW="0.1", RFMAX="1.69k"),
        # b2/d2 were locked to the fixed full-load bus ripple (9.55 V); realistic light-load ripple:
        # 0.1 A (2.4 W): 9.55*2.4/250 = 0.09 V; no load: ~0 (DC)
        "b3_noload_133": case(b, "b3_noload_133", RL="1k", TST="0.15", TW="0.1", VRIP="0"),
        "b3_noload_169": case(b, "b3_noload_169", RL="1k", TST="0.15", TW="0.1", VRIP="0", RFMAX="1.69k"),
        "d3_01a": case(b, "d3_01a", RL="240", TST="0.15", TW="0.1", VRIP="0.09"),
        # G6 (doc 12): PM ~37 deg at 0.1 A -> quantify with a light-load step, final RFMAX 1.69k
        "g6_step": case(b, "g6_step", RL="240", TST="0.16", TW="0.01", VRIP="0.09", RFMAX="1.69k", STEP="240"),
        # D-SC: burst boundary raised by the STBY diode offset (no load, DC bus, final RFMAX)
        "b4_noload_sby": case(b, "b4_noload_sby", RL="1k", TST="0.15", TW="0.1", VRIP="0", RFMAX="1.69k", STBY="1Meg"),
    }


if __name__ == "__main__":
    for k, v in build_all().items():
        print(k, v)
