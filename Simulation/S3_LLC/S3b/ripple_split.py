"""Split the T08/T09 output ripple (last 10 ms = one 100 Hz period) into a low-frequency part (moving average over
20 us, i.e. ~2 switching periods) and the switching-frequency residue. Reads the saved .raw files [Sim]."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from rawstream import header, stream
for name, tst in (("t08_100", 50e-3), ("t08_050", 50e-3), ("t08_010", 80e-3), ("t08_000", 80e-3), ("t09_28v", 50e-3)):
    raw = os.path.join(HERE, name + ".raw"); h = header(raw); c = h["col"]
    pts = [(t, r[c["v(out)"]] - r[c["v(sgnd)"]], r[c["v(out1)"]] - r[c["v(sgnd)"]]) for t, r in stream(raw, tst - 10e-3, tst, h)]
    W = 20e-6; lf = []; j = 0; acc = 0.0; acc1 = 0.0; q = []
    # trapezoid-weighted moving average via cumulative integral
    I = [0.0]; I1 = [0.0]
    for k in range(1, len(pts)):
        dt = pts[k][0] - pts[k-1][0]
        I.append(I[-1] + 0.5 * dt * (pts[k][1] + pts[k-1][1])); I1.append(I1[-1] + 0.5 * dt * (pts[k][2] + pts[k-1][2]))
    lo = 0; avg = []; avg1 = []
    for k in range(len(pts)):
        while pts[k][0] - pts[lo][0] > W: lo += 1
        if pts[k][0] - pts[0][0] < W: continue
        d = pts[k][0] - pts[lo][0]
        avg.append((pts[k][0], (I[k] - I[lo]) / d, pts[k][1], (I1[k] - I1[lo]) / d))
    lfv = [a[1] for a in avg]; hf = [a[2] - a[1] for a in avg]; lf1 = [a[3] for a in avg]
    raw_pp = max(p[1] for p in pts) - min(p[1] for p in pts)
    print(f"{name}: total {raw_pp*1e3:5.1f} mVp-p | low-freq (20 us avg) {(max(lfv)-min(lfv))*1e3:5.1f} mVp-p "
          f"(OUT1 {(max(lf1)-min(lf1))*1e3:5.1f}) | switching residue {(max(hf)-min(hf))*1e3:5.1f} mVp-p")
