"""Phase C4t - full-scale (TSC = 1) timing bench of the real protection chain (doc 15 s4). Standard library only.
Secondary board C4_secprot.sub (real parts) -> fault opto PC817 -> L6599A DELAY network (2.2 uF // 191 k) -> L6599A macro.
No power stage: the oscillator is parked (CFV = 1 F, no switching), so seconds of protection timing run directly.
Closed hiccup loop: the shunt voltage and V_out are gated by the L6599A RUN state (output collapses when it stops).
py -3.14 -I build_C4t.py   (cases run by run_C.py build_C4t CASE)"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.abspath(os.path.join(HERE, "..", "..", "Models")).replace("\\", "/")
LIB = "C:/Users/pc/AppData/Local/LTspice/lib"
TIMEOUT = {}

BENCH = """* C4t timing bench {name}: {title}
XU1 CSS DELAY CF RFMIN STBY 0 LINE 0 PFS 0 LVG VCC OUT HVG VBOOT L6599A CFV=1 TD=300n
VVCC VCC 0 15
RPFS VCC PFS 10k
RFMN RFMIN 0 6.04k
RSTB STBY RFMIN 1
RSSX RFMIN CSS 2.32k
CSSX CSS 0 2.2u
CDLY DELAY 0 2.2u
RDLY DELAY 0 191k
VLIN LINE 0 2.5
CBOOT VBOOT OUT 220n
ROUT OUT 0 1k
* fault opto (primary side): collector node clamped at 4.7 V (DELAY abs. max 5 V [A])
X3 FLA SGND FC DELAY PC817 Igain=1.5m
RFC VCC FC 3.3k
DZFC 0 FC 1N750
* secondary
VSG SGND 0 0
VB VB SGND 12
XS RTNS OUT1 K CCO VB SGND FLA DOK C4SEC TSC=1
RDOK DOK SGND 100k
VKS KS SGND 6.8
RKS KS K 10k
Dcc K CCO 1N4148
{drive}
.lib {lib}/cmp/standard.dio
.lib {lib}/cmp/standard.mos
.lib {lib}/sub/PC817.sub
.lib LTC.lib
.lib LTC3.lib
.include {models}/L6599A_macro.sub
.include {here}/C4_secprot.sub
.options plotwinsize=0 solver=alt
.save V(DELAY) V(CSS) V(xu1:run) V(xu1:dst) V(xu1:dfx) V(RTNS) V(OUT1) V(K) V(CCO) V(FLA) V(FC) V(DOK) V(xs:if) V(xs:olb) V(xs:ccd) V(xs:tmr) V(xs:to) V(xs:ovo) V(xs:ovs) V(xs:dkc) V(xs:dkd) V(xs:vr) I(RFC)
.meas TRAN vref AVG V(xs:vr) FROM 0.01 TO 0.1
.meas TRAN t_stop1 WHEN V(xu1:dst)=0.5 RISE=1
.meas TRAN t_run1 WHEN V(xu1:dst)=0.5 FALL=1
.meas TRAN t_stop2 WHEN V(xu1:dst)=0.5 RISE=2
.meas TRAN t_run2 WHEN V(xu1:dst)=0.5 FALL=2
.meas TRAN vdel_max MAX V(DELAY)
.meas TRAN vfc_max MAX V(FC)
{meas}
.tran 0 {tstop} 0 {tmax} uic
.end
"""

LOADGATE = """VIP IP 0 PWL({ipwl})
BRT RTNS SGND V=3m*V(IP)*V(xu1:run)
BO1 O1S SGND V=24*V(xu1:run)
RO1 O1S OUT1 10
CO1 OUT1 SGND 100u"""

OVPDRIVE = """* output rising 8 V/s while running (LED-open fault, no load); off: decays with tau 3.47 s (no-load bleed, doc 10 s10.5)
VRTN RTNS SGND 0
COU OUT1 SGND 1
ROU OUT1 SGND 3.47
BOU SGND OUT1 I=V(xu1:run)*(8+V(OUT1)/3.47)"""


def case(name, title, tstop, drive, meas, tmax="1m"):
    t = BENCH.format(name=name, title=title, tstop=tstop, drive=drive, meas="\n".join(meas), tmax=tmax,
                     lib=LIB, models=MODELS, here=HERE.replace("\\", "/"))
    if "COU OUT1" in drive:
        t = t.replace(".tran ", ".ic V(OUT1)=24\n.tran ")
    p =os.path.join(HERE, f"C4t_{name}.net")
    with open(p, "w", encoding="utf-8") as f:
        f.write(t)
    return p


OLM = [".meas TRAN t_ol1 WHEN V(xs:olb)=6 FALL=1", ".meas TRAN t_ccd1 WHEN V(xs:ccd)=6 RISE=1",
       ".meas TRAN t_ol2 WHEN V(xs:olb)=6 FALL=2", ".meas TRAN tmr_max MAX V(xs:tmr)",
       ".meas TRAN t_to1 WHEN V(xs:to)=6 RISE=1", ".meas TRAN t_tooff1 WHEN V(xs:to)=6 FALL=1",
       ".meas TRAN t_dokoff1 WHEN V(DOK)=6 FALL=1 TD=0.05", ".meas TRAN t_dokon1 WHEN V(DOK)=6 RISE=1 TD=0.05",
       ".meas TRAN if_on FIND V(xs:if) AT 0.6"]


def build_all():
    c = {}
    # T1: R19 - 10 A, then 13 A from 0.5 s -> shutdown after ~3 s, off ~1 s (DELAY), restart, re-trip
    c["t1_ovl13"] = case("t1_ovl13", "10 A -> 13 A at 0.5 s (R19 overload, hiccup)", "8.5",
                         LOADGATE.format(ipwl="0 10 0.5 10 0.5001 13"), OLM + [
                             ".meas TRAN d_trip1 PARAM t_stop1-t_ol1", ".meas TRAN d_off1 PARAM t_run1-t_stop1",
                             ".meas TRAN d_trip2 PARAM t_stop2-t_run1"])
    # T2: R4 - 15 A for 2.9 s must not trip; 10 A for 1 s (timer reset); then 13 A -> 3 s from its start
    c["t2_r4"] = case("t2_r4", "15 A for 2.9 s, 10 A for 1 s, then 13 A (R4 + reset)", "8.0",
                      LOADGATE.format(ipwl="0 10 0.5 10 0.5001 15 3.4 15 3.4001 10 4.4 10 4.4001 13"), OLM + [
                          ".meas TRAN tmr_r4 MAX V(xs:tmr) FROM 0.5 TO 3.45", ".meas TRAN tmr_rst FIND V(xs:tmr) AT 4.39",
                          ".meas TRAN d_trip PARAM t_stop1-4.4"])
    # T3: R20 - 16 A (CC active: CC amp pulls K through the OR diode) -> shutdown after ~2 s, hiccup
    c["t3_cc"] = case("t3_cc", "10 A -> 16 A at 0.5 s (R20 CC timer)", "6.5",
                      LOADGATE.format(ipwl="0 10 0.5 10 0.5001 16"), OLM + [
                          ".meas TRAN d_trip1 PARAM t_stop1-t_ol1", ".meas TRAN d_off1 PARAM t_run1-t_stop1",
                          ".meas TRAN d_trip2 PARAM t_stop2-t_run1", ".meas TRAN vk_cc FIND V(K) AT 1.0",
                          ".meas TRAN vcco_cc FIND V(CCO) AT 1.0"])
    # T4: R21 - OVP auto-recovery (no load, opto LED open): 8 V/s rise from 24 V
    c["t4_ovp"] = case("t4_ovp", "OVP 31 V trip, release, 1 s off, re-trip (R21)", "5.0",
                       OVPDRIVE, [".meas TRAN t_ovp1 WHEN V(xs:ovo)=6 RISE=1", ".meas TRAN v_trip1 FIND V(OUT1) WHEN V(xs:ovo)=6 RISE=1",
                                  ".meas TRAN t_ovr1 WHEN V(xs:ovo)=6 FALL=1", ".meas TRAN v_rel1 FIND V(OUT1) WHEN V(xs:ovo)=6 FALL=1",
                                  ".meas TRAN d_off1 PARAM t_run1-t_stop1", ".meas TRAN d_stop PARAM t_stop1-t_ovp1",
                                  ".meas TRAN v_trip2 FIND V(OUT1) WHEN V(xs:ovo)=6 RISE=2",
                                  ".meas TRAN dok_min MIN V(DOK) FROM 0.1 TO 5"], tmax="1m")
    # T5: R24 / G2 - DC OK thresholds and the close delay: V_out 24 -> 20 -> 24 V (slow ramps), then 100 Hz ripple near 22 V
    c["t5_dok"] = case("t5_dok", "DC OK 0.90/0.92 and 10 ms close delay; ripple near 22 V (G2)", "0.5",
                       "VRTN RTNS SGND 0\nVOB OB SGND PWL(0 24 0.05 24 0.15 20 0.2 20 0.3 24 0.35 24 0.36 22.0)\n"
                       "BO1 OUT1 SGND V=V(OB)+if(time>0.36, 0.5*sin(2*pi*100*time), 0)",
                       [".meas TRAN dok_rip_max MAX V(DOK) FROM 0.38 TO 0.5", ".meas TRAN dkc_rip_max MAX V(xs:dkc) FROM 0.38 TO 0.5",
                        ".meas TRAN dkc_rip_min MIN V(xs:dkc) FROM 0.38 TO 0.5", ".meas TRAN dkd_rip_max MAX V(xs:dkd) FROM 0.38 TO 0.5",".meas TRAN v_open FIND V(OUT1) WHEN V(xs:dkc)=6 FALL=1 TD=0.05",
                                           ".meas TRAN v_close FIND V(OUT1) WHEN V(xs:dkc)=6 RISE=1 TD=0.05",
                                           ".meas TRAN t_close_c WHEN V(xs:dkc)=6 RISE=1 TD=0.05", ".meas TRAN t_close_o WHEN V(DOK)=6 RISE=1 TD=0.05",
                                           ".meas TRAN d_close PARAM t_close_o-t_close_c",
                                           ".meas TRAN t_open_c WHEN V(xs:dkc)=6 FALL=1 TD=0.05", ".meas TRAN t_open_o WHEN V(DOK)=6 FALL=1 TD=0.05",
                                           ".meas TRAN d_open PARAM t_open_o-t_open_c"], tmax="20u")
    return c


TIMEOUT.update({"t1_ovl13": 1800, "t2_r4": 1800, "t3_cc": 1800, "t4_ovp": 1800, "t5_dok": 900})

if __name__ == "__main__":
    for k, v in build_all().items():
        print(k, v)
