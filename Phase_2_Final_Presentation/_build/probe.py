import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pgraph import *
r = Raw(sys.argv[1]); sigs = sys.argv[2].split(","); thr = float(sys.argv[3])
for s in sigs:
    t, y = r.sig(s); hi = y > thr; ed = np.flatnonzero(np.diff(hi.astype(int)))
    print(s, "min %.4g max %.4g" % (y.min(), y.max()), "crossings of", thr, ":", ["%.5g%s" % (t[i+1], "^" if hi[i+1] else "v") for i in ed[:12]])
