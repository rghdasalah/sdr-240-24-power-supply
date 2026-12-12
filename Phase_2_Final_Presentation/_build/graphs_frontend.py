import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pgraph import *
r = Raw(os.path.join(ROOT, "Simulation", "S1_FrontEnd", "S1_T01_Inrush.raw"))
t = r.t; starts = [0] + list(np.flatnonzero(np.diff(t) < 0) + 1) + [len(t)]
a, b = starts[2], starts[3]                      # step 3 = case 3 (230 VAC, stiff source)
def g(n): return np.asarray(r.d["v%d" % r.low.index(n.lower())][a:b], dtype=float)
tm = t[a:b] * 1e3
ib = g("I(Dbyp)") + g("I(Lboost)"); vb = g("V(bus)") - g("V(pgnd)"); il = g("I(Lsrc)")
m = (tm > 43) & (tm < 63)
te, ie = envelope(tm[m], ib[m], 2500); _, be = envelope(tm[m], vb[m], 2500); _, le = envelope(tm[m], il[m], 2500)
fig, ax = plt.subplots(2, 1, figsize=(12.5, 6.6), sharex=True, gridspec_kw=dict(hspace=0.15))
ax[0].plot(te, le, color="#B7C4D6", lw=0.8, label="line current I(Lsrc) incl. X-capacitor ringing")
ax[0].plot(te, ie, color=C["iout"], lw=1.6, label="bulk-capacitor charging current")
note(ax[0], 45.08, 80, "line peak 82 A = X-capacitor\nringing at switch-on (not bulk charging)", 50.5, 25); ax[0].set_ylabel("Current (A)"); ax[0].legend(loc="upper right"); ax[0].set_ylim(-60, 95)
k = int(np.argmax(ib[m])); note(ax[0], tm[m][k], ib[m][k], "charging peak %.1f A\n(NTC 5 Ω cold)" % ib[m][k], 48, 60)
ax[1].plot(te, be, color=C["bus"], lw=1.6); ax[1].set_ylabel("Bulk voltage (V)"); ax[1].set_ylim(0, 380)
ax[1].set_xlabel("Time (ms)"); ax[1].set_xlim(43, 63)
note(ax[1], 46.5, 300, "first charge in ≈ 2 ms (NTC limits the current),\nthen topped up to the line peak (≈ 323 V)", 49, 140)
save_csv("S1_T01_case3_inrush", dict(t_ms=te, ibulk_A=ie, iline_A=le, vbus_V=be))
print("ibulk max %.2f A, iline max %.2f A" % (ib.max(), np.abs(il).max()))
finish(fig, "04_Individual_Stages", "FrontEnd_inrush_230V_S1_T01_case3")
