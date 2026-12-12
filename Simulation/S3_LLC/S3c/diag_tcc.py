"""diag_tcc.py - TCC around 1.5 s in B2cc12 (diagnostic)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools"))
from rawstream import header, stream
raw = os.path.join(os.path.dirname(os.path.abspath(__file__)), "B2cc12.raw")
h = header(raw); c = h["col"]
last = -1
for t, r in stream(raw, 0.0, 7.0, h):
    if t - last >= 0.25 or 1.49 < t < 1.51 and t - last > 2e-3:
        print(f"{t:.5f} tcc={r[c['v(tcc)']]:.4f} hcc={r[c['v(hcc)']]:.4f} ccf={r[c['v(ccf)']]:.3f} sd={r[c['v(sd)']]:.3f}"); last = t
