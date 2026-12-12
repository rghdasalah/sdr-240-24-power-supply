"""chk_fit.py - cross-check of char_plant.fit(): direct DFT (trapezoid) of V(OUT1) at f_inj over the window,
plus the window halves' averages (drift). Usage: py -3.14 -I chk_fit.py <raw> <t0> <t1> <finj>"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools")); sys.path.insert(0, HERE)
from rawstream import header, stream
from char_plant import fit
raw, t0, t1, fi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
h = header(raw); c = h["col"]
w = 2 * math.pi * fi
S = C = 0.0; prev = None; m1 = m2 = 0.0; tm = 0.5 * (t0 + t1)
for t, r in stream(raw, t0, t1, h):
    y = r[c["v(out1)"]] - r[c["v(sgnd)"]]
    if prev:
        dt = t - prev[0]; ya = 0.5 * (y + prev[1]); ta = 0.5 * (t + prev[0])
        S += ya * math.sin(w * ta) * dt; C += ya * math.cos(w * ta) * dt
        if ta < tm: m1 += ya * dt
        else: m2 += ya * dt
    prev = (t, y)
T = t1 - t0
print(f"DFT: sin {2*S/T*1e3:.3f} mV, cos {2*C/T*1e3:.3f} mV; half-window means {m1/(T/2):.4f} / {m2/(T/2):.4f} V")
print("fit():", fit(raw, t0, t1, fi))
