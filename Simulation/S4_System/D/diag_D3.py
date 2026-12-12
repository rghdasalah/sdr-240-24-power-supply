"""diag_D3.py - sample PFC control nodes of a Phase D diagnostic raw at fixed times (no simulation).
Usage (FreeCAD python): diag_D3.py <raw> [extra_signal ...]"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools"))
import export_waveforms as ew  # noqa: E402
names, d = ew.load(sys.argv[1]); low = [n.lower() for n in names]
t = np.abs(d["t"].astype(np.float64))
base = ["v(bus)", "v(vccp)", "v(ena)", "v(ens)", "v(ssp)", "v(vsns)", "v(vref)", "v(vaout)", "v(caout)", "v(mout)", "v(iac)",
        "v(ovps)", "v(gtdr)", "v(gatex)", "i(lboost)"] + [s.lower() for s in sys.argv[2:]]
print("t_end", t[-1], "points", len(t))
print("internal xup nodes:", [n for n in names if n.lower().startswith("v(xup:")][:60])
for ms in [float(x) for x in os.environ.get("DT", "0.001 0.02 0.5 2 5 10 15 20 24.9").split()]:
    i = min(np.searchsorted(t, ms * 1e-3), len(t) - 1)
    print(f"{ms:6.3f} ms " + " ".join(f"{w[2:-1] if w.startswith('v(') else w}={float(d['v%d' % low.index(w)][i]):.4g}" for w in base if w in low))
