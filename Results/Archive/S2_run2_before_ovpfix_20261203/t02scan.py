import sys, os, ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
sys.path.insert(0, r"C:\Users\pc\Desktop\SDR-240-24-Project\Simulation\Tools")
from rawstream import header, stream, Bucketer
raw = sys.argv[1]; h = header(raw); c = h["col"]
g = c["v(pgnd)"]
ix = [c[k] for k in ("v(bus)", "v(vaout)", "v(ss)", "v(vcc)", "v(gate)", "v(caout)")]
il, isrc, ild = c["i(lboost)"], c["i(lsrc)"], c["i(bload)"]
f = [lambda r, i=i: r[i] - r[g] for i in ix] + [lambda r: r[il], lambda r: abs(r[isrc]), lambda r: r[ild]]
B = Bucketer(f, 0.0, 5e-3, 70)
for t, r in stream(raw, None, None, h): B.add(t, r)
tc, avg, mn, mx = B.result()
print(" t[ms]   bus avg  min    max    VA avg/min/max      SS    VCC  gate_max CAout  IL avg  max   |Iin|max  Iload")
for j in range(len(tc)):
    print(f"{tc[j]*1e3:6.1f} {avg[0][j]:6.1f} {mn[0][j]:6.1f} {mx[0][j]:6.1f}  {avg[1][j]:5.2f} {mn[1][j]:5.2f} {mx[1][j]:5.2f}  {avg[2][j]:6.2f} {avg[3][j]:5.2f} {mx[4][j]:5.2f}  {avg[5][j]:5.2f}  {avg[6][j]:5.2f} {mx[6][j]:6.2f}  {mx[7][j]:6.2f} {avg[8][j]:6.3f}")
