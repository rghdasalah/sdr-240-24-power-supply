"""diag_C2.py - bucket scan of a C2/C3 raw: V_out, f_sw (min/max), burst duty, opto current, K.
Usage: py -3.14 -I diag_C2.py <raw> <t0> <t1> <bucket>"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools"))
from rawstream import header, stream  # noqa: E402
raw = sys.argv[1]; t0, t1, B = map(float, sys.argv[2:5])
h = header(raw); c = h["col"]
cur = None; a = None; tp = None
def flush(k, a):
    T = a["T"] or 1e-30
    print(f"{k*B*1e3:8.2f} ms vo {a['vo']/T:7.4f} [{a['vmin']:7.4f},{a['vmax']:7.4f}] fsw [{a['fmin']:6.1f},{a['fmax']:6.1f}]"
          f" bur {a['bu']/T:4.2f} iopto {a['io']/T*1e3:5.3f} mA vK {a['k']/T:5.2f}", flush=True)
for t, r in stream(raw, t0, t1, h):
    k = int(t // B)
    if k != cur:
        if a: flush(cur, a)
        cur = k; a = dict(T=0, vo=0, bu=0, io=0, k=0, vmin=1e9, vmax=-1e9, fmin=1e9, fmax=-1e9)
    vo = r[c["v(out)"]] - r[c["v(sgnd)"]]
    if tp is not None and t > tp:
        dt = t - tp; a["T"] += dt; a["vo"] += vo * dt; a["bu"] += r[c["v(xu1:bur)"]] * dt
        a["io"] += r[c["i(rfmx)"]] * dt; a["k"] += (r[c["v(k)"]] - r[c["v(sgnd)"]]) * dt
    a["vmin"] = min(a["vmin"], vo); a["vmax"] = max(a["vmax"], vo)
    f = r[c["v(xu1:fsw)"]]; a["fmin"] = min(a["fmin"], f); a["fmax"] = max(a["fmax"], f); tp = t
if a: flush(cur, a)
