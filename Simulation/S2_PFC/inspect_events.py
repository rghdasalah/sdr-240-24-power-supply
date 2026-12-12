"""inspect_events.py - physical-consistency check of a T01 .raw: locate the extreme samples of selected
signals inside the measurement window and print the circuit state around them (constant memory).
  py -3.14 -I inspect_events.py <raw> <fline>"""
import sys, os, ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)  # below normal
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Tools"))
from rawstream import header, stream

raw, f = sys.argv[1], float(sys.argv[2])
h = header(raw); c = h["col"]
with open(raw, "rb") as fh:
    import struct
    fh.seek(h["data_off"] + (h["npoints"] - 1) * h["rec"]); te = h["offset"] + abs(struct.unpack("<d", fh.read(8))[0])
t0 = te - 4 / f
V = lambda r, a, b=None: r[c[f"v({a})"]] - (r[c[f"v({b})"]] if b else 0.0)
sig = {"I(Lboost)": lambda r: r[c["i(lboost)"]], "I(Dbyp)": lambda r: r[c["i(dbyp)"]],
       "Id(Q1)": lambda r: r[c["id(q1)"]], "I(Dboost)": lambda r: r[c["i(dboost)"]]}
best = {k: (-1e30, None) for k in sig}
bestmin = {"I(Dboost)": (1e30, None)}
pdb_pos = pdb_neg = 0.0; prev = None
nbyp = 0; tbyp = 0.0
for t, r in stream(raw, t0, None, h):
    for k, fn in sig.items():
        v = fn(r)
        if v > best[k][0]:
            best[k] = (v, t)
    v = r[c["i(dboost)"]]
    if v < bestmin["I(Dboost)"][0]:
        bestmin["I(Dboost)"] = (v, t)
    p = V(r, "pfc_sw", "bus") * r[c["i(dboost)"]]
    ib = r[c["i(dbyp)"]]
    if prev is not None:
        dt = t - prev[0]
        if p >= 0: pdb_pos += p * dt
        else: pdb_neg += p * dt
        if ib > 0.05: tbyp += dt
    prev = (t, p)
T = te - t0
print(f"window {t0*1e3:.2f}-{te*1e3:.2f} ms")
print(f"P_Dboost split: positive part {pdb_pos/T:.3f} W, negative part {pdb_neg/T:.3f} W (net {(pdb_pos+pdb_neg)/T:.3f} W)")
print(f"Dbyp forward (>50 mA) for {1e3*tbyp:.3f} ms of {1e3*T:.1f} ms")
events = [(k, v, t) for k, (v, t) in best.items()] + [("I(Dboost) min", *bestmin["I(Dboost)"])]
for k, v, te_ in events:
    print(f"\n== {k} = {v:.3f} at t = {te_*1e3:.5f} ms; state around it (every ~sample):")
    n = 0
    for t, r in stream(raw, te_ - 60e-9, te_ + 60e-9, h):
        print(f"  t={t*1e3:.6f}ms V(sw,pgnd)={V(r,'pfc_sw','pgnd'):7.1f} V(bus,pgnd)={V(r,'bus','pgnd'):6.1f} "
              f"V(vrect,pgnd)={V(r,'vrect','pgnd'):6.1f} V(gate,pgnd)={V(r,'gate','pgnd'):5.2f} IL={r[c['i(lboost)']]:7.2f} "
              f"Id={r[c['id(q1)']]:7.2f} IDb={r[c['i(dboost)']]:7.2f} IDbyp={r[c['i(dbyp)']]:6.2f} Icin={r[c['i(cin)']]:7.2f}")
        n += 1
        if n > 14: break
