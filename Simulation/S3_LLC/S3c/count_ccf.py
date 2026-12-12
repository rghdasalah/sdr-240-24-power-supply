"""count_ccf.py - CC-flag edges and I_out maximum in E1 (F1 subcircuit run) [Sim]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools"))
from rawstream import header, stream
raw = os.path.join(os.path.dirname(os.path.abspath(__file__)), "e1_ramp.raw")
h = header(raw); c = h["col"]; g = c["v(sgnd)"]
prev, edges, imax, ti = None, [], 0, 0
for t, r in stream(raw, 0, 1, h):
    f = r[c["v(ccf)"]] - r[g]; i = (r[c["v(rtns)"]] - r[g]) / 3e-3
    if i > imax: imax, ti = i, t
    if prev is not None and (prev < 0.5 <= f or prev >= 0.5 > f): edges.append(t)
    prev = f
print("edges", len(edges), "first", [round(x*1e3, 4) for x in edges[:3]], "last", [round(x*1e3, 4) for x in edges[-3:]])
print("I_out max %.3f A at %.3f ms" % (imax, ti*1e3))
