"""build_D2.py - Phase D rev 3 (final bounded attempt, 2026-12-09). Same integrated circuit as build_D.py (rev 1,
unchanged); only the solver start differs:
  * the LLC bench .nodeset is replaced by bias/merged.nodeset = operating points of the two VALIDATED stage benches
    captured with .savebias (bias_D2.py) and mapped to the integrated node names - initial guesses, not constraints;
  * .options gminsteps=0 srcsteps=0 -> skip the Gmin/source stepping that stalled in rev 1 and go straight to
    LTspice's pseudo-transient operating-point method.
Outputs D2_<case>.net; run with run_D.py build_D2 ..."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_D
HERE = build_D.HERE
TIMEOUT = {"d0_smoke": 600, "d1_230_full": 10800}
NS = os.path.join(HERE, "bias", "merged.nodeset").replace("\\", "/")


def build_all():
    out = {}
    for k, p in build_D.build_all().items():
        t = open(p, encoding="utf-8").read()
        n0 = t.count("\n.nodeset ")
        assert n0 == 1, n0
        t = re.sub(r"\n\.nodeset [^\n]*", "\n.include " + NS + "\n.options gminsteps=0 srcsteps=0", t)
        t = t.replace("* Phase D integrated bench", "* Phase D rev 3 (merged stage operating points, pseudo-transient OP) integrated bench", 1)
        q = os.path.join(HERE, "D2_" + os.path.basename(p)[2:])
        open(q, "w", encoding="utf-8", newline="\n").write(t)
        out[k] = q
    return out


if __name__ == "__main__":
    for k, v in build_all().items():
        print(k, v)
