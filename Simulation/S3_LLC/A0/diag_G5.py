"""A0 / G5 diagnosis (2026-12-07): no-load S3b run t08_000_cz33 (frozen design, 1 kOhm bleed).
Question: is the 69 mVp-p 'ripple' a steady-state burst ripple, or a non-settled window?
Streams the existing raw file (no new simulation); prints 2 ms buckets of V_out, BST duty, f_sw, opto current."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from rawstream import header, stream  # noqa: E402
raw = os.path.join(HERE, "..", "S3b", "t08_000_cz33.raw")
h = header(raw); c = h["col"]
io, isg, ib, ifs, il = c["v(out)"], c["v(sgnd)"], c["v(bst)"], c["v(fsw)"], c["i(rled)"]
B = 2e-3
cur = None; acc = None
def flush(k, a):
    T = a["T"] or 1
    print(f"{k*B*1e3:5.0f}-{(k+1)*B*1e3:3.0f} ms  Vout avg {a['v']/T:8.4f}  min {a['vmin']:8.4f}  max {a['vmax']:8.4f}"
          f"  BST duty {a['b']/T:5.3f}  fsw avg {a['f']/T:6.1f} kHz  I_LED {a['i']/T*1e3:5.2f} mA")
tp = None; rp = None
for t, r in stream(raw, hdr=h):
    k = int(t // B)
    if k != cur:
        if acc: flush(cur, acc)
        cur = k; acc = dict(T=0.0, v=0.0, b=0.0, f=0.0, i=0.0, vmin=1e9, vmax=-1e9)
    v = r[io] - r[isg]
    if tp is not None and t > tp:
        dt = t - tp
        acc["T"] += dt; acc["v"] += v * dt; acc["b"] += r[ib] * dt; acc["f"] += r[ifs] * dt; acc["i"] += r[il] * dt
    acc["vmin"] = min(acc["vmin"], v); acc["vmax"] = max(acc["vmax"], v)
    tp = t
flush(cur, acc)
