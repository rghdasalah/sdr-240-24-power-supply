"""
plot_S3a.py - switching-detail plots for the S3a ZVS check: the last two switching periods and a zoom on
the low-side turn-on transition (dead time), from an S3a .raw file (one step of a stepped run).
Usage: py -3.14 -I plot_S3a.py <raw> <step index 1..> <fsw Hz> <out.svg> "<title>"
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
from rawplot import read_raw, svg_plot  # noqa: E402

raw, k, fsw, dst, title = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
want = ["V(sw)", "V(gh)", "V(gl)", "I(Lr)", "I(D1)", "I(D2)", "V(out1)", "V(sgnd)"]
steps, names = read_raw(raw, want)
d = steps[k - 1]
low = {n.lower(): n for n in d}
g = lambda n: d[low[n.lower()]]
t = d["time"]
T = 1 / fsw
tend = t[-1]
t0 = tend - 2 * T
i0 = next(i for i, x in enumerate(t) if x >= t0)
ts = t[i0:]
cut = lambda y: y[i0:]
vgh = [a - b for a, b in zip(cut(g("V(gh)")), cut(g("V(sw)")))]
panels = [
    dict(ylabel="V [V]", series=[("V(SW) half-bridge node", ts, cut(g("V(sw)")), "#1f4e79")]),
    dict(ylabel="Gate [V]", series=[("V_GS Q1 (high side)", ts, vgh, "#c0504d"),
                                    ("V_GS Q2 (low side)", ts, cut(g("V(gl)")), "#4f81bd")]),
    dict(ylabel="I [A]", series=[("I(Lr) tank current", ts, cut(g("I(Lr)")), "#2e7d32")]),
    dict(ylabel="I [A]", series=[("I(D1)", ts, cut(g("I(D1)")), "#8064a2"), ("I(D2)", ts, cut(g("I(D2)")), "#f79646")]),
]
svg_plot(dst, panels, title, xlabel="time [µs]", xscale=1e6)
# zoom on the last low-side turn-on: gate edge at kq*T + T/2 + Td
kq = int(tend / T + 1e-9) - 1
te = kq * T + T / 2 + 250e-9
zl = ((te - 400e-9) * 1e6, (te + 300e-9) * 1e6)
zp = [dict(ylabel="V [V]", series=[("V(SW)", ts, cut(g("V(sw)")), "#1f4e79")]),
      dict(ylabel="Gate [V]", series=[("V_GS Q1", ts, vgh, "#c0504d"), ("V_GS Q2", ts, cut(g("V(gl)")), "#4f81bd")]),
      dict(ylabel="I [A]", series=[("I(Lr)", ts, cut(g("I(Lr)")), "#2e7d32")])]
svg_plot(dst.replace(".svg", "_deadtime.svg"), zp, title + " - dead-time zoom (Q1 off, Q2 on)",
         xlabel="time [µs]", xscale=1e6, xlim=zl)
print("written:", dst)
