"""zvs_C2.py - ZVS check of every half-bridge transition in a C2 raw (L6599A, 0.3 us dead time).
For each turn-off of one switch: node swing time, time the node reaches the far rail (10 V margin),
time the other gate reaches 4 V, margin = gate-on minus node-arrival, and V_DS of the incoming switch
at its gate-on (<= ~0 V = ZVS, body diode conducting). Same criteria as doc 10 sec. 6.3 (zvs_timing.py).
Usage: py -3.14 -I zvs_C2.py <raw> <t0> <t1>"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools"))
from rawstream import header, stream  # noqa: E402

raw = sys.argv[1]; t0, t1 = float(sys.argv[2]), float(sys.argv[3])
h = header(raw); c = h["col"]
iH, iL, iS, iB = c["v(gh)"], c["v(gl)"], c["v(sw)"], c["v(bus)"]
ev = []            # (edge, t_off, t_node, t_on, vds_at_on)
st = None          # open transition: [edge, t_off, t_node]
pH = pL = None
for t, r in stream(raw, t0, t1, h):
    vgh = r[iH] - r[iS]; vgl = r[iL]; vs = r[iS]; vb = r[iB]
    if pH is not None:
        if pH >= 4.0 > vgh:                       # Q1 (high side) off -> node must fall to 0
            st = ["H", t, None]
        if pL >= 4.0 > vgl:                       # Q2 (low side) off -> node must rise to bus
            st = ["L", t, None]
        if st and st[2] is None:
            if (st[0] == "H" and vs < 10) or (st[0] == "L" and vs > vb - 10):
                st[2] = t
        if st and st[0] == "H" and pL < 4.0 <= vgl:   # Q2 gate on
            ev.append((st[0], st[1], st[2], t, vs)); st = None
        if st and st[0] == "L" and pH < 4.0 <= vgh:   # Q1 gate on
            ev.append((st[0], st[1], st[2], t, vb - vs)); st = None
    pH, pL = vgh, vgl

if not ev:
    print("no transitions"); sys.exit()
hard = [e for e in ev if e[2] is None]
ok = [e for e in ev if e[2] is not None]
print(f"{os.path.basename(raw)} {t0}-{t1} s: {len(ev)} transitions, {len(hard)} without full node swing before gate-on")
for edge in "HL":
    s = [e for e in ok if e[0] == edge]
    if not s:
        continue
    m = [(e[3] - e[2]) * 1e9 for e in s]; sw = [(e[2] - e[1]) * 1e9 for e in s]; dt = [(e[3] - e[1]) * 1e9 for e in s]
    vd = [e[4] for e in s]
    name = "Q1 off -> Q2 on" if edge == "H" else "Q2 off -> Q1 on"
    print(f"  {name}: n={len(s)}  node arrival +{min(sw):.0f}..+{max(sw):.0f} ns, dead time {min(dt):.0f}..{max(dt):.0f} ns, "
          f"margin min {min(m):.0f} ns, V_DS at gate-on max {max(vd):+.2f} V")
for e in hard[:10]:
    print(f"  NO-ZVS {e[0]} t_off {e[1]*1e3:.4f} ms, V_DS at gate-on {e[4]:+.1f} V")
