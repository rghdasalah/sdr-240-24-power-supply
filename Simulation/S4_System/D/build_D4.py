"""build_D4.py - Phase D rev 4 (2026-12-09): integrated COLD START with a normally solved DC operating point.
Root cause of rev 1-3 (diagnostics build_D3.py): the DC operating point of the PRE-CHARGED integrated netlist (.ic bus 400 V,
output 24 V, LLC .nodeset) cannot be solved; LTspice then starts every node at 0 V, and from that state the LT1248 vendor
model's internal 7.5 V reference never starts (x0/x1: VREF ~0 V, soft start stuck) -> PFC never switches. From a solved
operating point the identical PFC section starts and regulates (x2/x3: VREF 7.49 V, boost at ~55 ms). Setting the LT1248 pins
by .ic + uic does not help (x4: VREF collapses in 20 us - its state is in hidden model nodes).
Change = SIMULATION INITIALISATION ONLY (no electrical change): no pre-charge .ic and no LLC .nodeset, i.e. the physical cold
state (line voltage 0 at t = 0, all capacitors discharged, bias rails on), solved by LTspice's normal operating-point methods.
Circuit text = build_D.build (rev 1, unchanged). Cases: c0_smoke 2 ms; c1_230_full 10 line cycles (200 ms), measured over the
last 2 cycles (160-200 ms), drift window 120-160 ms."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_D
HERE = build_D.HERE
TIMEOUT = {"c0_smoke": 600, "c1_230_full": 10800}
EXTRA_MEAS = """.meas TRAN t_bus380 WHEN V(BUS)=380 RISE=1
.meas TRAN t_reg WHEN V(OUT,SGND)=23.76 RISE=1
.meas TRAN vo_peak_all MAX V(OUT,SGND)
.meas TRAN vds_pfc_max MAX V(PFC_SW)
.meas TRAN vds_llc_hi_max MAX V(BUS,SW) FROM {tm1} TO {tstop}
.meas TRAN vds_llc_lo_max MAX V(SW) FROM {tm1} TO {tstop}
.meas TRAN vr_d1_max MAX V(OUT1,S1) FROM {tm1} TO {tstop}
.meas TRAN vr_d2_max MAX V(OUT1,S2) FROM {tm1} TO {tstop}
.meas TRAN vcr_pp PP V(P) FROM {tm1} TO {tstop}
.meas TRAN vds_pfc_max_w MAX V(PFC_SW) FROM {tm1} TO {tstop}
.meas TRAN vref_min MIN V(VREF) FROM {tm1} TO {tstop}"""


def case(name, ncyc, smoke=False):
    p = build_D.build(name, ncyc, smoke=smoke)          # writes D_<name>.net (rev 1 text, unchanged circuit)
    t = open(p, encoding="utf-8").read()
    os.remove(p)
    t, k = re.subn(r"\n\.ic V\(BUS\)=400[^\n]*", "", t)
    assert k == 1, k                                    # pre-charge .ic removed -> physical cold state
    t, k = re.subn(r"\n\.nodeset [^\n]*", "", t)
    assert k == 1, k                                    # running-state guesses removed
    a = "\n.tran 0 {tstop} 0 40n\n"
    assert t.count(a) == 1
    t = t.replace(a, "\n" + EXTRA_MEAS + a)
    t = t.replace("* Phase D integrated bench", "* Phase D rev 4 (cold start, normally solved DC operating point) integrated bench", 1)
    t = t.replace("pre-charged start (bus 400 V, output 24 V, L6599A soft start)", "COLD START from the AC line (bus 0 V, output 0 V)")
    q = os.path.join(HERE, f"D4_{name}.net")
    open(q, "w", encoding="utf-8", newline="\n").write(t)
    return q


def build_all():
    return {"c0_smoke": case("c0_smoke", 0, smoke=True), "c1_230_full": case("c1_230_full", 10)}


if __name__ == "__main__":
    print(build_all())
