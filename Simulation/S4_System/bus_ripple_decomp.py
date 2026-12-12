"""bus_ripple_decomp.py - S2 T01 bus ripple split (analysis of the recorded raw files only, no simulation).
Raw p-p over the 4-cycle S2 window vs p-p of 10 us averages (line-frequency component) per cycle. Output: bus_ripple_decomp.txt"""
import sys; sys.path.insert(0, r"C:\Users\pc\Desktop\SDR-240-24-Project\Simulation\Tools")
import rawstream
base = r"C:\Users\pc\Desktop\SDR-240-24-Project\Simulation\S2_PFC\S2_T01_Steady_c%d.raw"
for c, fl, name in ((1, 60, "115"), (2, 50, "230"), (3, 60, "88"), (4, 50, "264")):
    raw = base % c; h = rawstream.header(raw); cb, cp = h["col"]["v(bus)"], h["col"]["v(pgnd)"]
    T = 1 / fl; a = 8 * T; b = 12 * T
    n = int(round((b - a) / 10e-6))
    B = rawstream.Bucketer([lambda r: r[cb] - r[cp]], a, 10e-6, n)
    rmn, rmx = 1e9, -1e9
    for t, r in rawstream.stream(raw, a, b, h):
        B.add(t, r); v = r[cb] - r[cp]; rmn = min(rmn, v); rmx = max(rmx, v)
    av = [B.acc[0][j] / B.w[j] if B.w[j] > 0 else None for j in range(n)]
    per = int(round(T / 10e-6)); out = []
    for k in range(4):
        seg = [x for x in av[k*per:(k+1)*per] if x is not None]
        out.append(f"{max(seg)-min(seg):.2f}")
    allv = [x for x in av if x is not None]
    print(f"{name} V: raw pp(4 cyc) {rmx-rmn:.2f} | 10us-avg pp(4 cyc) {max(allv)-min(allv):.2f} | per-cycle 10us-avg pp {out} | avg first/last cycle {sum(allv[:per])/per:.2f}/{sum(allv[-per:])/per:.2f}")
