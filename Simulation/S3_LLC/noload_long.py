"""noload_long.py - S3a supplementary check: does the open-loop output settle at NO LOAD (1 kOhm bleed)?
In the T04 sweep (3 ms per point) V_o was still rising at every no-load frequency (+15..+39 mV per 0.4 ms).
This runs 120 kHz and 200 kHz for 15 ms (alternate solver) and reports V_o averaged over 0.4 ms windows
ending at 3, 6, 9, 12 and 15 ms. Run: py -3.14 -I noload_long.py"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "Tools")); sys.path.insert(0, HERE)
from ltspice_run import simulate, parse_log, archive  # noqa: E402
import build_S3  # noqa: E402

c3 = [c for c in build_S3.CASES if c[0] == "c3"][0]
asc, net, w, vo0 = build_S3.build(c3)
t = open(net, encoding="latin-1").read()
t = re.sub(r"^\.step param fsw list .*$", ".step param fsw list 120000 200000", t, flags=re.M)
t = t.replace(".param TST=0.003", ".param TST=0.015")
t = t.replace(".options plotwinsize=0", ".options plotwinsize=0\n.options solver=alt")
t = re.sub(r"^\.save .*$", ".save V(OUT) V(SGND) I(VBUS)", t, flags=re.M)
t = re.sub(r"^\.meas .*\n", "", t, flags=re.M)
ends = [3, 6, 9, 12, 15]
meas = "".join(f".meas TRAN vo_{e} AVG V(OUT)-V(SGND) FROM {e-0.4}m TO {e}m\n" for e in ends)
meas += ".meas TRAN pin_end AVG -I(VBUS)*400 FROM 14.6m TO 15m\n"
t = t.replace(".backanno", meas + ".backanno")
dst = os.path.join(HERE, "S3_T04_c3_noload_long.net")
open(dst, "w", encoding="latin-1", newline="\n").write(t)
log, wall = simulate(dst, timeout=7200)
r = parse_log(log)
print("archived:", archive(log, os.path.join(ROOT, "Results", "Logs"), "S3_T04_c3_noload_long"))
print(f"wall {wall:.0f} s, warnings: {r['warnings'] or 'none'}")
for k, f in ((1, "120 kHz"), (2, "200 kHz")):
    vals = [r["meas"][f"vo_{e}"][k] for e in ends]
    print(f, " ".join(f"{e} ms: {v:.3f} V" for e, v in zip(ends, vals)), f"| P_in(end) {r['meas']['pin_end'][k]:.2f} W")
