"""diag_F2.py - last points of the stalled F2 E2 run (diagnostic)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools"))
from rawstream import header, stream
raw = os.path.join(os.path.dirname(os.path.abspath(__file__)), "e2_ref.raw")
h = header(raw); c = h["col"]
print({k: v for k, v in h.items() if k != "col"})
names = ["v(cciv)", "v(ccf)", "v(hcc)", "v(k)", "v(cco)", "v(sgnd)"]
qc = [k for k in c if k.endswith("cq")]
print("CQ columns:", qc)
rows = []
for t, r in stream(raw, 6.95e-3, 1, h):
    rows.append((t, [r[c[n]] for n in names + qc]))
print("points after 6.95 ms:", len(rows))
for t, v in rows[:5] + rows[-12:]:
    print(f"{t*1e3:.10f}", " ".join(f"{x:.6g}" for x in v))
