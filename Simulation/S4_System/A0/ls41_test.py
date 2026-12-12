"""A0 / L-S4-1 hypothesis test (2026-12-07). Copies of the frozen S4-0 smoke netlist, 4 ms only, no design files changed.
H1: the secondary ground SGND is ill-conditioned (only Riso 10 MOhm to node 0); the solver loses it at rectifier
    commutation (diag_LS41.py: V(SGND) jumps -4.5..+2 V at a stalled time point 1.8846888 ms).
    v1 adds the primary-secondary Y-capacitor that every real offline PSU has: Cyiso SGND PGND 2.2n.
Run: py -3.14 -I A0/ls41_test.py VARIANT   (sequential; process check before)."""
import os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from ltspice_run import simulate, parse_log  # noqa: E402
VAR = {"v1_ycap_20ms": ["Cyiso SGND PGND 2.2n"], "v1_ycap": ["Cyiso SGND PGND 2.2n"],
       "v2_ycap_cshunt": ["Cyiso SGND PGND 2.2n", ".options cshunt=1p"]}
name = sys.argv[1]
t = open(os.path.join(HERE, "..", "s4_0_smoke.net"), encoding="latin-1").read()
t = re.sub(r"^\.meas .*\n", "", t, flags=re.M)
t = re.sub(r"^\.param tstop=.*$", ".param tstop=0.004 tm0=0 tm1=0.002", t, flags=re.M)
t = t.replace(".options plotwinsize=0", "\n".join(VAR[name]) + "\n.options plotwinsize=0", 1)
meas = (".meas TRAN vo AVG V(OUT)-V(SGND) FROM 3m TO 4m\n.meas TRAN vbus AVG V(BUS,PGND) FROM 3m TO 4m\n"
        ".meas TRAN pgmin MIN V(PGND) FROM 0 TO 4m\n.meas TRAN sgmin MIN V(SGND) FROM 0 TO 4m\n"
        ".meas TRAN sgmax MAX V(SGND) FROM 0 TO 4m\n")
t, n = re.subn(r"^\.end\s*$", meas.replace("\\", "\\\\") + ".end", t, count=1, flags=re.M)
assert n == 1
out = os.path.join(os.path.dirname(HERE), "A0_" + name + ".net")   # same folder as the original (relative includes)
open(out, "w", encoding="latin-1", newline="\n").write(t)
log, wall = simulate(out, timeout=900)
r = parse_log(log)
txt = r["text"]
print(f"{name}: wall {wall:.0f} s for 4 ms ({wall/4:.1f} s/ms); 'relaxed' warnings: {txt.count('relaxed')}")
for k, v in r["meas"].items():
    print(" ", k, list(v.values()))
