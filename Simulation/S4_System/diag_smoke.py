"""diag_smoke.py - S4 smoke run: per-0.5 ms summary of both stages and of the solver step density [Sim]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools"))
from rawstream import header, stream
raw = os.path.join(os.path.dirname(os.path.abspath(__file__)), "s4_0_smoke.raw")
h = header(raw); c = h["col"]
def v(r, a, b=None): return r[c[a]] - (r[c[b]] if b else 0.0)
B, prev_t = {}, None
for t, r in stream(raw, 0, 1, h):
    if prev_t is not None and t <= prev_t: break
    prev_t = t
    k = int(t * 2000)
    d = B.setdefault(k, dict(n=0, bus=[], vo=[], fsw=[], va=[], iin=0, ilr=0, och=0, bst=0, sd=0, pg=[]))
    d["n"] += 1
    d["bus"].append(v(r, "v(bus)", "v(pgnd)")); d["vo"].append(v(r, "v(out)", "v(sgnd)")); d["fsw"].append(r[c["v(fsw)"]])
    d["va"].append(v(r, "v(vaout)", "v(pgnd)")); d["pg"].append(r[c["v(pgnd)"]])
    d["iin"] = max(d["iin"], abs(r[c["i(lsrc)"]])); d["ilr"] = max(d["ilr"], abs(r[c["i(lr)"]]))
    d["och"] = max(d["och"], r[c["v(och)"]]); d["bst"] = max(d["bst"], r[c["v(bst)"]]); d["sd"] = max(d["sd"], v(r, "v(sd)", "v(sgnd)"))
print("last time %.4f ms" % (prev_t * 1e3))
print(" ms    pts   bus_min bus_max  vo_min  vo_max  fsw_avg VAOUT  |Iin|pk |ILr|pk OCH  BST  SD  V(PGND)min")
for k in sorted(B):
    d = B[k]; m = lambda x: sum(x) / len(x)
    print(f"{k/2:5.1f} {d['n']:7d} {min(d['bus']):7.2f} {max(d['bus']):7.2f} {min(d['vo']):7.3f} {max(d['vo']):7.3f} "
          f"{m(d['fsw']):7.2f} {m(d['va']):5.2f} {d['iin']:7.2f} {d['ilr']:6.2f} {d['och']:4.2f} {d['bst']:4.2f} {d['sd']:4.2f} {min(d['pg']):8.1f}")
