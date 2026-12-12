"""diag_F2b.py - approach to the stall of the F2 E2 run, signals relative to SGND (diagnostic)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools"))
from rawstream import header, stream
raw = os.path.join(os.path.dirname(os.path.abspath(__file__)), "e2_ref.raw")
h = header(raw); c = h["col"]; g = c["v(sgnd)"]
N = ["v(cciv)", "v(ccf)", "v(hcc)", "v(k)", "v(cco)", "v(out)", "v(rtns)", "v(fsw)", "i(lr)", "i(dcc)", "v(sd)"]
prev_t, out = None, []
for t, r in stream(raw, 6.900e-3, 1, h):
    if prev_t is not None and t <= prev_t:
        break                                  # stop at the first non-advancing time point (the stall)
    prev_t = t
    out.append((t, [r[c[n]] - (r[g] if n.startswith("v(") and n != "v(fsw)" else 0) for n in N]))
print("t_ms", N)
step = max(1, len(out) // 40)
for t, v in out[::step] + out[-15:]:
    print(f"{t*1e3:.9f}", " ".join(f"{x:.5g}" for x in v))
print("last time", out[-1][0], "n", len(out))
