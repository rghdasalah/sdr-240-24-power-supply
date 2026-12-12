"""A0 / L-S4-1: classify the V(PGND) excursions of A0_v1_ycap_20ms.raw by line half-cycle.
Physical expectation with node 0 = neutral: positive half PGND ~ 0..-2 V; negative half PGND ~ V(L) - 2 V."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from rawstream import header, stream  # noqa: E402
raw = os.path.join(HERE, "..", "A0_v1_ycap_20ms.raw")
h = header(raw); c = h["col"]
worst_pos = (0, 0); worst_dev = (0, 0); tp = None
for t, r in stream(raw, hdr=h):
    if tp is not None and t <= tp: break
    tp = t
    vl, pg = r[c["v(l)"]], r[c["v(pgnd)"]]
    if vl > 5 and pg < worst_pos[0]: worst_pos = (pg, t)
    if vl < -5:
        d = pg - min(vl, 0)          # PGND relative to the line in the negative half
        if abs(d) > abs(worst_dev[0]): worst_dev = (d, t)
print(f"positive half: most negative V(PGND) {worst_pos[0]:.2f} V at {worst_pos[1]*1e3:.3f} ms")
print(f"negative half: largest |V(PGND)-V(L)| {worst_dev[0]:.2f} V at {worst_dev[1]*1e3:.3f} ms")
