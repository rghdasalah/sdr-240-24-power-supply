"""chk_plant.py - quick look at a C8 plant run: V(OUT1) and the VCO phase every 0.5 ms.
Usage: py -3.14 -I chk_plant.py <raw> <f0>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools"))
from rawstream import header, stream
raw, f0 = sys.argv[1], float(sys.argv[2])
h = header(raw); c = h["col"]
nxt = 0.0
for t, r in stream(raw, hdr=h):
    if t >= nxt:
        print(f"t={t*1e3:6.3f} ms  Vout1={r[c['v(out1)']]-r[c['v(sgnd)']]:.3f}  PHI={r[c['v(phi)']]:.3f} (f0*t={f0*t:.3f})")
        nxt += 0.5e-3
