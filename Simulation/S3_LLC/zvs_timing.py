"""zvs_timing.py - dead-time transition timing at the last Q1 turn-off of one step of an S3a raw file.
Usage: py -3.14 -I zvs_timing.py <raw> <step> <fsw> <Vbus>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools"))
from rawplot import read_raw
raw, k, fsw, vb = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
st, n = read_raw(raw, ["V(sw)", "V(gl)", "V(gh)"])
d = st[k - 1]; L = {x.lower(): x for x in d}
t, sw, gl, gh = d["time"], d[L["v(sw)"]], d[L["v(gl)"]], d[L["v(gh)"]]
T = 1 / fsw; kq = int(t[-1] / T + 1e-9) - 1; t_off = kq * T + T / 2
first = lambda c: next(t[i] for i in range(len(t)) if t[i] >= t_off - 50e-9 and c(i))
a = first(lambda i: gh[i] - sw[i] < 4.0); b = first(lambda i: sw[i] < 0.975 * vb); c = first(lambda i: sw[i] < 10)
e = next(t[i] for i in range(len(t)) if t[i] >= t_off and gl[i] > 4.0)
print(f"{os.path.basename(raw)} step {k}: Q1 off(4 V) +{(a-t_off)*1e9:.0f} ns, node {0.975*vb:.0f}->10 V in {(c-b)*1e9:.0f} ns, "
      f"node at 10 V +{(c-t_off)*1e9:.0f} ns, Q2 gate 4 V +{(e-t_off)*1e9:.0f} ns -> margin {(e-c)*1e9:.0f} ns")
