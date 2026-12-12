import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pgraph import *
r = Raw(sys.argv[1]); t, b = r.sig("V(bus)", 0.79, 0.95); _, g = r.sig("V(pgnd)", 0.79, 0.95); v = b - g
lo = v < 300; ed = np.flatnonzero(np.diff(lo.astype(int)))
print("below-300 intervals:", [(round(t[ed[k]+1],5), round(t[ed[k+1]+1],5)) for k in range(0, len(ed)-1, 2)][:10])
print("time below 300: %.3g ms" % (np.sum(np.diff(t)[lo[:-1]])*1e3))
