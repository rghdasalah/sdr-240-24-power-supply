"""Phase B / G11 (2026-12-07): why S2 T02 reports 81.3 A inrush at 230 V and S1 T01 54.6 A.
Prints I(Lsrc) and the bridge current around the switch-on instant from an existing raw file (no new run).
usage: diag_G11.py RAW T0 T1 [every]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools"))
from rawstream import header, stream  # noqa: E402
raw, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); ev = int(sys.argv[4]) if len(sys.argv) > 4 else 1
h = header(raw); c = h["col"]
names = [n for n in ("v(l)", "i(lsrc)", "i(d1)", "i(d3)", "i(cin)", "v(bus)", "v(pgnd)") if n in c]
print("step?", h["stepped"], " t[us]  dt[ns] " + " ".join(f"{n:>9}" for n in names))
tp = None; k = 0; best = (0, 0)
for t, r in stream(raw, t0, t1, h):
    if tp is not None and t < tp: print("--- next step"); tp = None
    if abs(r[c["i(lsrc)"]]) > abs(best[0]): best = (r[c["i(lsrc)"]], t)
    if k % ev == 0:
        print(f"{t*1e6:10.3f} {((t-tp) if tp else 0)*1e9:8.1f} " + " ".join(f"{r[c[n]]:9.3f}" for n in names))
    tp = t; k += 1
print("max |I(Lsrc)|", best)
