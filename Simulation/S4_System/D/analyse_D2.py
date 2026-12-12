"""analyse_D2.py - start-up / settling figures of the Phase D rev 3 cold-start run, read from D2_d1_230_full.raw
(reuses the raw reader of Simulation/Tools/export_waveforms.py). Writes D2_d1_startup.json. Needs numpy (FreeCAD python)."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
import export_waveforms as ew  # noqa: E402

names, d = ew.load(os.path.join(HERE, "D2_d1_230_full.raw"))
low = [n.lower() for n in names]
t = np.abs(d["t"].astype(np.float64))
def sig(n):
    return np.asarray(d[f"v{low.index(n.lower())}"][: len(t)], dtype=np.float64)
vo = sig("V(out)") - sig("V(sgnd)"); bus = sig("V(bus)"); line = sig("V(line)"); css = sig("V(css)")
def avg(y, a, b):
    m = (t >= a) & (t <= b); return float(np.trapezoid(y[m], t[m]) / (t[m][-1] - t[m][0]))
def first(cond):
    i = np.argmax(cond); return float(t[i]) if cond[i] else None
r = {
    "t_end": float(t[-1]),
    "t_bus_380": first(bus >= 380), "t_bus_peak": float(t[np.argmax(bus)]), "bus_peak": float(bus.max()),
    "t_vo_23p76": first(vo >= 23.76), "vo_max": float(vo.max()), "t_vo_max": float(t[np.argmax(vo)]),
    "vo_avg_80_100": avg(vo, 0.080, 0.100), "vo_avg_100_120": avg(vo, 0.100, 0.120),
    "bus_avg_80_100": avg(bus, 0.080, 0.100), "bus_avg_100_120": avg(bus, 0.100, 0.120),
}
m = t >= 0.08
r["vo_min_80_120"] = float(vo[m].min()); r["vo_max_80_120"] = float(vo[m].max())
json.dump(r, open(os.path.join(HERE, "D2_d1_startup.json"), "w"), indent=1)
print(json.dumps(r, indent=1))
