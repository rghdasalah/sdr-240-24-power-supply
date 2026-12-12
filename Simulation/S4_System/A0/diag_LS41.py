"""A0 / L-S4-1 diagnosis (2026-12-07): read the existing s4_0_smoke.raw around the first warning burst
(1.8847 ms) and print node voltages relative to ground 0 and the step size. No new simulation."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from rawstream import header, stream  # noqa: E402
raw = os.path.join(HERE, "..", "s4_0_smoke.raw")
t0, t1 = float(sys.argv[1]), float(sys.argv[2]); every = int(sys.argv[3]) if len(sys.argv) > 3 else 1
h = header(raw); c = h["col"]
sig = ["v(l)", "v(rtn)", "v(pgnd)", "v(bus)", "v(sw)", "v(sgnd)", "i(lsrc)", "i(lr)", "id(qh)", "v(vcc)", "v(fsw)"]
print("t[us]      dt[ns] " + " ".join(f"{s:>9}" for s in sig))
tp = None; n = 0
for t, r in stream(raw, t0, t1, h):
    if tp is not None and t <= tp: break
    if n % every == 0:
        print(f"{t*1e6:10.4f} {((t-tp) if tp else 0)*1e9:7.3f} " + " ".join(f"{r[c[s]]:9.3f}" for s in sig))
    tp = t; n += 1
print("points:", n)
