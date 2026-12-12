"""Phase B / G10: trajectory of the PFC voltage loop during start-up (existing raw; no new run).
Buckets of 5 ms: bus avg/min/max, V_AOUT, V_SNS, SS, OVP pin, gate activity."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from rawstream import header, stream  # noqa: E402
raw = os.path.join(HERE, sys.argv[1]); B = float(sys.argv[2]) if len(sys.argv) > 2 else 5e-3
h = header(raw); c = h["col"]
def g(r, n, ref="v(pgnd)"): return r[c[n]] - r[c[ref]]
cur = None; a = None; tp = None
def flush(k, a):
    T = a["T"] or 1
    print(f"{k*B*1e3:6.1f} ms  bus {a['b']/T:6.1f} [{a['bmin']:6.1f},{a['bmax']:6.1f}]  VAOUT {a['va']/T:5.2f}  VSNS {a['vs']/T:5.2f}"
          f"  SS {a['ss']/T:5.2f}  OVP {a['ov']/T:5.2f}  sw% {100*a['sw']/T:5.1f}  Pload {a['pl']/T:6.1f}")
for t, r in stream(raw, hdr=h):
    k = int(t // B)
    if k != cur:
        if a: flush(cur, a)
        cur = k; a = dict(T=0, b=0, va=0, vs=0, ss=0, ov=0, sw=0, pl=0, bmin=1e9, bmax=-1e9)
    bus = g(r, "v(bus)")
    if tp is not None and t > tp:
        dt = t - tp; a["T"] += dt
        a["b"] += bus * dt; a["va"] += g(r, "v(vaout)") * dt; a["vs"] += g(r, "v(vsns)") * dt
        a["ss"] += g(r, "v(ss)") * dt; a["ov"] += g(r, "v(ovps)") * dt
        a["sw"] += (abs(r[c["id(q1)"]]) > 0.05) * dt; a["pl"] += bus * r[c["i(bload)"]] * dt
    a["bmin"] = min(a["bmin"], bus); a["bmax"] = max(a["bmax"], bus); tp = t
flush(cur, a)
