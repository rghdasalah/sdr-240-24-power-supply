import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from rawstream import header, stream
raw = os.path.join(HERE, "smoke_100pct.raw")
h = header(raw); c = h["col"]
print(sorted(c))
for t0, t1 in ((0, 1e-3), (1e-3, 5e-3), (5e-3, 10e-3), (10e-3, 15e-3), (15e-3, 20e-3)):
    mx = -1; mn = 1; vmn = 99; vmx = -99
    for t, r in stream(raw, t0, t1, h):
        i = r[c["i(dss)"]]; mx = max(mx, i); mn = min(mn, i)
        v = r[c["v(out1)"]] - r[c["v(sgnd)"]]; vmn = min(vmn, v); vmx = max(vmx, v)
    print(f"{t0*1e3:4.0f}-{t1*1e3:4.0f} ms: I(Dss) {mn*1e6:+.3f}..{mx*1e6:+.3f} uA, Vout1 {vmn:.3f}..{vmx:.3f}")
