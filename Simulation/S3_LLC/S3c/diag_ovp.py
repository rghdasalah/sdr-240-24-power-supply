"""diag_ovp.py - OVS / SD in B2ovp (diagnostic)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools"))
from rawstream import header, stream
raw = os.path.join(os.path.dirname(os.path.abspath(__file__)), "B2ovp.raw")
h = header(raw); c = h["col"]; print(h["names"], h["npoints"])
mx, last = 0, -1
for t, r in stream(raw, 0.0, 9.0, h):
    mx = max(mx, r[c["v(ovs)"]])
    if t - last >= 0.1 or (0.4999 < t < 0.5125 and t - last > 1e-3):
        print(f"{t:.5f} ovs={r[c['v(ovs)']]:.4f} sd={r[c['v(sd)']]:.3f} trs={r[c['v(trs)']]:.3f}"); last = t
print("max ovs", mx)
