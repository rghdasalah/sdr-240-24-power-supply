import sys
sys.path.insert(0, r"C:\Users\pc\Desktop\SDR-240-24-Project\Simulation\Tools")
from rawstream import header, stream, Bucketer
raw, t0, t1, dt = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
h = header(raw); c = h["col"]; g = c["v(pgnd)"]
b, va, ca, gt, pk = c["v(bus)"], c["v(vaout)"], c["v(caout)"], c["v(gate)"], c["v(pklim)"]
f = [lambda r: (r[b]-r[g])*19.1/1019.1, lambda r: r[va]-r[g], lambda r: r[ca]-r[g], lambda r: 1.0 if r[gt]-r[g] > 5 else 0.0, lambda r: r[c["i(lboost)"]], lambda r: r[pk]-r[g]]
n = int((t1-t0)/dt); B = Bucketer(f, t0, dt, n)
for t, r in stream(raw, t0, t1, h): B.add(t, r)
tc, avg, mn, mx = B.result()
print("t[ms]  VDIV avg/max   VA    CAout avg/min/max   duty   IL avg  PKlim min")
for j in range(len(tc)):
    print(f"{tc[j]*1e3:7.2f} {avg[0][j]:6.3f} {mx[0][j]:6.3f}  {avg[1][j]:5.2f}  {avg[2][j]:5.2f} {mn[2][j]:5.2f} {mx[2][j]:5.2f}  {avg[3][j]:5.3f}  {avg[4][j]:5.2f}  {mn[5][j]:6.3f}")
