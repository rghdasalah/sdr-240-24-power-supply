"""build_D5.py - Phase D rev 5 (2026-12-09): integrated PRE-CHARGED steady-state run with a SOLVED DC operating point.
Evidence (build_D3.py diagnostics):
  x0/x1/x2/x3: the LT1248 vendor model needs a solved operating point (from an all-zero start its 7.5 V reference never starts);
  x4: setting its pins by .ic + uic does not help (hidden internal state);
  x5: the LLC half alone cannot solve a COLD operating point either -> the operating-point obstacle is the LLC half;
      the validated LLC bench (C4) solves only with its pre-charge .ic + .nodeset AND Gmin stepping.
Rev 5 = the C4 recipe for the whole netlist: rev 1 circuit text and pre-charge .ic (build_D.build, unchanged), the LLC
.nodeset replaced by bias/merged.nodeset (solved operating points of the two validated benches incl. internal nodes,
bias_D2.py), and LTspice's DEFAULT operating-point methods (Gmin stepping enabled - rev 3 had disabled it).
Simulation initialisation only; no electrical change. This is a PRE-CHARGED start (bus 400 V, output 24 V, L6599A soft start
from its initial state), not a cold start from the AC line.
Cases: p0_smoke 2 ms; p1_230_full 6 line cycles (120 ms), measured over the last 2 cycles (80-120 ms)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_D
from build_D4 import EXTRA_MEAS
HERE = build_D.HERE
TIMEOUT = {"p0_smoke": 600, "p1_230_full": 10800}
NS = os.path.join(HERE, "bias", "merged.nodeset").replace("\\", "/")


def case(name, ncyc, smoke=False):
    p = build_D.build(name, ncyc, smoke=smoke)
    t = open(p, encoding="utf-8").read()
    os.remove(p)
    t, k = re.subn(r"\n\.nodeset [^\n]*", "\n.include " + NS, t)
    assert k == 1, k
    a = "\n.tran 0 {tstop} 0 40n\n"
    assert t.count(a) == 1
    t = t.replace(a, "\n" + EXTRA_MEAS + a)
    assert "gminsteps" not in t and "srcsteps" not in t
    t, k = re.subn(r"(\n\.save [^\n]*)", r"\1 V(PFC_SW) V(SW) V(S1) V(S2) V(P) V(VREF) V(SSP) V(OVPS)", t)
    assert k == 1, k                                    # nodes needed by EXTRA_MEAS (stresses) + PFC reference check
    t = t.replace("* Phase D integrated bench", "* Phase D rev 5 (pre-charged, merged solved operating points + Gmin stepping) integrated bench", 1)
    q = os.path.join(HERE, f"D5_{name}.net")
    open(q, "w", encoding="utf-8", newline="\n").write(t)
    return q


def build_all():
    return {"p0_smoke": case("p0_smoke", 0, smoke=True), "p1_230_full": case("p1_230_full", 6)}


if __name__ == "__main__":
    print(build_all())
