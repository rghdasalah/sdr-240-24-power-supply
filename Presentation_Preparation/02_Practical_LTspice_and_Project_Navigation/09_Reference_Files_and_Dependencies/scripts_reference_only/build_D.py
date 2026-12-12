"""build_D.py - Phase D: integrated simulation of the FINAL design, AC input -> 24 V output, one netlist.
Standard library only.   py -3.14 -I build_D.py

Sources (read only, every edit asserted):
  PFC = final Phase B design (doc 14): frozen S2_T01_Steady_c2 (230 VAC / 50 Hz) + separate OVP divider (ovp_sep)
        + B1b anti-wind-up diode Dvac (vaclamp) + B2 EN brown-out network (ena_network). B1 (C_SS 10 nF) withdrawn.
  LLC = final Phase C design (doc 15): build_C4.c4_base() = L6599A macro + LLC power stage + real protection
        board (C4_secprot.sub), fault opto -> DELAY, OTP switch -> LINE, LINE divider (B3, 380/300 V).

Integration (the reason for each edit):
  * Ground reference: the C4 bench uses node 0 = bus minus (PGND), and the L6599A macro and its parts are
    referenced to node 0. To keep the validated C4 text unchanged, the PFC is re-referenced instead:
    PFC node PGND -> 0, PFC node 0 (line neutral / PE) -> NEUT. Physically identical (one circuit, one node
    renamed); it also removes the L-S4-1 root cause (doc 13 s1.3: floating secondary in a neutral-referenced net).
  * Rcm NEUT 0 10 Meg: DC path for the AC side while the bridge is off (solver aid, 40 uA, labelled).
  * Cyiso SGND 0 2.2n: the primary-secondary Y-capacitor CYISO1 of the hardware (parts.py), now simulated.
  * Removed: the PFC constant-power sink Bload (stand-in for the LLC) and the C4 ideal bus source VBUS.
  * Name clashes (PFC side renamed; LTspice ignores the § marker, so X§U1 == XU1): M Q1->QP, X U1 (LT1248)->UP, D1..D4->DB1..DB4, Rz/Cz/Cp/Cf/Css->...p, K1->Kcm;
    PFC nodes SS->SSP, VCC->VCCP. LLC param ton (unused) -> ton_llc.
  * Duplicate .model/.lib/.options lines are kept once; all .meas/.tran/.ic/.save are Phase D's own.
"""
import os, re, sys, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(SIM, "S3_LLC", "C")); sys.path.insert(0, os.path.join(SIM, "S2_PFC", "B"))
sys.path.insert(0, os.path.join(SIM, "S2_PFC"))
import build_C4  # noqa: E402
import build_B   # noqa: E402

MODELS = os.path.join(SIM, "Models").replace("\\", "/")
TIMEOUT = {"d0_smoke": 1800, "d1_230_full": 10800}


def sub(t, pat, rep, n=1):
    t2, k = re.subn(pat, rep, t, flags=re.M)
    assert k == n, (pat, k)
    return t2


def pfc_text():
    t = build_B.ovp_sep(build_B.rd("S2_T01_Steady_c2.net"))
    t = build_B.ena_network(build_B.vaclamp(t))
    # line-side elements on node 0 (neutral / PE) -> NEUT; asserted one by one
    for a, b in (("B1 SRC 0 ", "B1 SRC NEUT "), ("Cx1 L 0 ", "Cx1 L NEUT "), ("Rdis L 0 ", "Rdis L NEUT "),
                 ("Lcm2 0 N1 ", "Lcm2 NEUT N1 "), ("Cy1 L1 0 ", "Cy1 L1 NEUT "), ("Cy2 N1 0 ", "Cy2 N1 NEUT ")):
        t = sub(t, "^" + re.escape(a), b)
    for a, b in (("M§Q1 PFC_SW", "M§QP PFC_SW"), ("D1 L2 ", "DB1 L2 "), ("D2 RTN ", "DB2 RTN "), ("D3 N1 ", "DB3 N1 "),
                 ("D4 RTN ", "DB4 RTN "), ("Rz VAOUT", "Rzp VAOUT"), ("Cz CAZ", "Czp CAZ"), ("Cp CAOUT", "Cpp CAOUT"),
                 ("Cf VAZ", "Cfp VAZ"), ("Css SS ", "Cssp SS "), ("K1 Lcm1", "Kcm Lcm1"), ("X§U1 PGND", "X§UP PGND")):
        t = sub(t, "^" + re.escape(a), b)
    t = re.sub(r"\bSS\b", "SSP", t); t = re.sub(r"\bVCC\b", "VCCP", t)
    t = re.sub(r"\bPGND\b", "0", t)
    out = []
    for ln in t.replace("\r", "").split("\n"):
        s = ln.strip()
        if not s or s.startswith("*") or s in (".backanno", ".end"):
            continue
        if s.startswith(("Bload ", ".func Iload", ".meas", ".four", ".ic", ".tran", ".save", ".options",
                         ".model D D", ".model NMOS", ".model PMOS", ".lib C:\\Users\\pc\\AppData\\Local\\LTspice\\lib\\cmp")):
            continue
        if s.startswith(".param N="):
            continue
        if s.startswith(".include ../Models/"):
            s = ".include " + MODELS + "/" + s[len(".include ../Models/"):]
        out.append(s)
    return out


def llc_text():
    t = build_C4.c4_base()
    t = sub(t, r"^VBUS BUS 0 .*\n", "")
    t = sub(t, r" ton=T/2-Td-tr", " ton_llc=T/2-Td-tr")
    assert not re.search(r"\{[^}]*\bton\b", t)
    out = []
    for ln in t.replace("\r", "").split("\n"):
        s = ln.strip()
        if not s or s.startswith("*") or s in (".backanno", ".end"):
            continue
        if s.startswith((".meas", ".tran", ".ic", ".save", ".options")):
            continue
        out.append(s)
    return out


def nodes(s):
    tok = s.split(";")[0].split()
    if not tok or not tok[0][0].isalpha() or tok[0][0] in ".K":
        return []
    c = tok[0][0].upper()
    if c in "RCLDVIB":
        return tok[1:3]
    if c in "MS":
        return tok[1:5]
    if c == "X":
        p = [x for x in tok[1:] if "=" not in x]
        return p[:-1]
    return []


MEAS = """.meas TRAN Pin AVG V(L,NEUT)*I(Lsrc) {W}
.meas TRAN Vin_rms RMS V(L,NEUT) {W}
.meas TRAN Iin_rms RMS I(Lsrc) {W}
.meas TRAN PF PARAM Pin/(Vin_rms*Iin_rms)
.meas TRAN Iin_pk MAX abs(I(Lsrc)) {W}
.meas TRAN Vbus_avg AVG V(BUS) {W}
.meas TRAN Vbus_avg0 AVG V(BUS) {W0}
.meas TRAN Vbus_max MAX V(BUS) {W}
.meas TRAN Vbus_min MIN V(BUS) {W}
.meas TRAN Vbus_max_all MAX V(BUS) FROM 0 TO {tstop}
.meas TRAN VA_avg AVG V(VAOUT) {W}
.meas TRAN Vo AVG V(OUT)-V(SGND) {W}
.meas TRAN Vo_avg0 AVG V(OUT)-V(SGND) {W0}
.meas TRAN Vo_pp PP V(OUT)-V(SGND) {W}
.meas TRAN Vo_max MAX V(OUT)-V(SGND) {W}
.meas TRAN Vo_min MIN V(OUT)-V(SGND) {W}
.meas TRAN Io AVG (V(OUT)-V(RTNS))/RL {W}
.meas TRAN Po AVG (V(OUT)-V(RTNS))*(V(OUT)-V(RTNS))/RL {W}
.meas TRAN Pllc AVG V(BUS)*Id(Q1) {W}
.meas TRAN eta PARAM Po/Pin
.meas TRAN eta_llc PARAM Po/Pllc
.meas TRAN eta_fe_pfc PARAM Pllc/Pin
.meas TRAN fsw AVG V(xu1:fsw) {W}
.meas TRAN fsw_min MIN V(xu1:fsw) {W}
.meas TRAN fsw_max MAX V(xu1:fsw) {W}
.meas TRAN bur_max MAX V(xu1:bur) {W}
.meas TRAN ilr_pk MAX abs(I(Lr)) {W}
.meas TRAN visen_max MAX V(ISEN) {W}
.meas TRAN vline_min MIN V(LINE) {W}
.meas TRAN lat_max MAX V(xu1:lat) FROM 0 TO {tstop}
.meas TRAN dst_max MAX V(xu1:dst) FROM 0 TO {tstop}
.meas TRAN vdelay_max MAX V(DELAY) FROM 0 TO {tstop}
.meas TRAN fla_max MAX V(FLA)-V(SGND) {W}
.meas TRAN dok_min MIN V(DOK)-V(SGND) {W}
.meas TRAN P_vcc_pfc AVG -V(VCCP)*I(Vcc) {W}
.meas TRAN P_vcc_llc AVG -V(VCC)*I(VVCC) {W}
.meas TRAN P_vb_sec AVG -12*I(Vbias) {W}
.meas TRAN vsgnd_pp PP V(SGND) {W}
.four {fline} 40 2 I(Lsrc)"""


def build(name, ncyc, smoke=False):
    pfc, llc = pfc_text(), llc_text()
    npfc = {n for s in pfc for n in nodes(s)}; nllc = {n for s in llc for n in nodes(s)}
    clash = (npfc & nllc) - {"BUS", "0"}
    assert not clash, clash
    names = [s.split()[0].lower().replace('§', '') for s in pfc + llc if s[0].isalpha()]   # LTspice: X§U1 == XU1
    dup = sorted({n for n in names if names.count(n) > 1}); assert not dup, dup
    if smoke:
        par = ".param N=0 tstop=2m tm1=1m tm0=0"
    else:
        par = f".param N={ncyc} tstop=N/fline tm1=(N-2)/fline tm0=(N-4)/fline"
    ic = (".ic V(BUS)=400 V(VRECT)=0 V(RTN)=0 V(VAOUT)={VA0} V(VAZ)={VA0} V(VSNS)=7.5 V(VDIV)=7.5 V(SSP)=15 "
          f"V(T_NTC)={{T0}} V(ENS)=1 V(ENA)={230 * 0.9 * 116 / 3116:.3f} "
          "V(SW)={Vb/2} V(A)={Vb/2} V(P)={Vb/2} V(OUT1)=24 V(OUT)=24 V(FBT)=24 V(SGND)=0 V(RTNS)=0 V(SS)=0 "
          "V(K)=7.25 V(CSS)=0")
    save = (".save V(L) V(NEUT) I(Lsrc) V(BUS) V(VAOUT) V(OUT) V(OUT1) V(SGND) V(RTNS) V(K) V(CSS) V(ISEN) "
            "V(LINE) V(DELAY) V(FLA) V(DOK) V(xu1:fsw) V(xu1:bur) V(xu1:lat) V(xu1:dst) I(Lr) Id(Q1) I(Lboost) "
            "I(Vcc) I(VVCC) I(Vbias) V(VCCP) V(VCC)")
    W, W0 = "FROM {tm1} TO {tstop}", "FROM {tm0} TO {tm1}"
    hdr = [f"* Phase D integrated bench {name}: FINAL PFC (doc 14) + FINAL L6599A LLC + protection board (doc 15)",
           "* 230 VAC / 50 Hz, full load RL 2.4 Ohm (10 A), pre-charged start (bus 400 V, output 24 V, L6599A soft start)",
           "* assembled by Simulation/S4_System/D/build_D.py; node 0 = bus minus (PGND), NEUT = line neutral / PE",
           "* C4_secprot.sub sha256 " + hashlib.sha256(open(os.path.join(SIM, "S3_LLC", "C", "C4_secprot.sub"), "rb").read()).hexdigest()[:16]]
    L = (hdr + ["* ---- PFC + front end (final Phase B design) ----"] + pfc +
         ["* ---- LLC + L6599A + protection board (final Phase C design) ----"] + llc +
         ["* ---- Phase D integration parts ----",
          "Rcm NEUT 0 10Meg", "Cyiso SGND 0 2.2n",
          "* ---- Phase D directives ----", par, ".options plotwinsize=0", ".options solver=alt", ic, save] +
         MEAS.replace("{W}", W).replace("{W0}", W0).split("\n") +
         [".tran 0 {tstop} 0 40n", ".backanno", ".end"])
    out = os.path.join(HERE, f"D_{name}.net")
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    return out


def build_all():
    return {"d0_smoke": build("d0_smoke", 0, smoke=True), "d1_230_full": build("d1_230_full", 6)}


if __name__ == "__main__":
    for k, v in build_all().items():
        print(k, v)
