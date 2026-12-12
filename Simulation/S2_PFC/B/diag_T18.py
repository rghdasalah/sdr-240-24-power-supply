"""Phase B / G9: brown-out run B_T18 (stopped at the solver stall ~0.3637 s). Buckets over the partial raw file."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from rawstream import header, stream  # noqa: E402
raw = os.path.join(HERE, sys.argv[4] if len(sys.argv) > 4 else "B_T18_brownout.raw")
t0, t1, B = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
h = header(raw); c = h["col"]
def g(r, n): return r[c[n]] - r[c["v(pgnd)"]]
cur = None; a = None; tp = None; n = 0
def flush(k, a):
    T = a["T"] or 1e-30
    print(f"{k*B*1e3:8.2f} ms pts {a['n']:6d} bus {a['b']/T:6.1f} ENA {a['e']/T:5.3f} [{a['emin']:.3f},{a['emax']:.3f}] ENS {a['s']/T:4.2f}"
          f" [{a['smin']:.2f},{a['smax']:.2f}] EL {a['l']/T:4.2f} SS {a['ss']/T:5.2f} VA {a['va']/T:5.2f} gate {a['gmax']:5.2f} IL {a['ilmax']:5.2f}")
for t, r in stream(raw, t0, t1, h):
    if tp is not None and t < tp: break
    k = int(t // B)
    if k != cur:
        if a: flush(cur, a)
        cur = k; a = dict(T=0, n=0, b=0, e=0, s=0, l=0, ss=0, va=0, emin=9, emax=-9, smin=9, smax=-9, gmax=-99, ilmax=-99)
    e, s = g(r, "v(ena)"), g(r, "v(ens)")
    if tp is not None and t > tp:
        dt = t - tp; a["T"] += dt
        a["b"] += g(r, "v(bus)") * dt; a["e"] += e * dt; a["s"] += s * dt; a["l"] += g(r, "v(el)") * dt
        a["ss"] += g(r, "v(ss)") * dt; a["va"] += g(r, "v(vaout)") * dt
    a["n"] += 1
    a["emin"] = min(a["emin"], e); a["emax"] = max(a["emax"], e); a["smin"] = min(a["smin"], s); a["smax"] = max(a["smax"], s)
    a["gmax"] = max(a["gmax"], g(r, "v(gate)")); a["ilmax"] = max(a["ilmax"], r[c["i(lboost)"]]); tp = t
if a: flush(cur, a)
