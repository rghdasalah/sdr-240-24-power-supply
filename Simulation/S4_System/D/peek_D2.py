import sys, numpy as np
sys.path.insert(0, sys.argv[1]); import export_waveforms as ew
names, d = ew.load(sys.argv[2]); low = [n.lower() for n in names]
t = np.abs(d["t"].astype(np.float64))
want = ["v(bus)", "v(out)", "v(line)", "v(css)", "v(delay)", "v(vccp)", "v(vaout)", "v(xu1:lat)", "v(xu1:dst)", "v(fla)", "v(k)", "i(lsrc)", "v(isen)"]
for ms in (1, 5, 10, 20, 30, 40, 50, 60, 80, 100, 119):
    i = min(np.searchsorted(t, ms * 1e-3), len(t) - 1)
    print(f"{ms:4d} ms", " ".join(f"{w}={float(d['v%d' % low.index(w)][i]):.3g}" for w in want if w in low))
print("bus max", float(np.max(d["v%d" % low.index("v(bus)")])))
