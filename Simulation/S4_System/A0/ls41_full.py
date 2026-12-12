"""A0 / L-S4-1: full 20 ms smoke (the original S4-0 window) with the Y-capacitor only; original .meas kept."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from ltspice_run import simulate, parse_log  # noqa: E402
t = open(os.path.join(HERE, "..", "s4_0_smoke.net"), encoding="latin-1").read()
t = t.replace(".options plotwinsize=0", "Cyiso SGND PGND 2.2n\n.options plotwinsize=0", 1)
t, n = re.subn(r"^\.end\s*$", ".meas TRAN pgmin MIN V(PGND) FROM 0 TO {tstop}\n.meas TRAN pgmax MAX V(PGND) FROM 0 TO {tstop}\n.end", t, count=1, flags=re.M)
assert n == 1
out = os.path.join(os.path.dirname(HERE), "A0_v1_ycap_20ms.net")
open(out, "w", encoding="latin-1", newline="\n").write(t)
log, wall = simulate(out, timeout=1800)
r = parse_log(log)
print(f"wall {wall:.0f} s for 20 ms ({wall/20:.1f} s/ms); relaxed warnings: {r['text'].count('relaxed')}; other: {r['warnings']}")
for k, v in r["meas"].items():
    print(" ", k, list(v.values()))
