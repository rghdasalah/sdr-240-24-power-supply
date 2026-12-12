import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pgraph import *
r = Raw(sys.argv[1]); a, b = float(sys.argv[3]), float(sys.argv[4])
t, y = r.sig(sys.argv[2], a, b)
if len(sys.argv) > 5:
    _, z = r.sig(sys.argv[5], a, b); y = y - z
i = y.argmin(); j = y.argmax()
print("min %.4g at %.5g, max %.4g at %.5g, avg %.5g" % (y[i], t[i], y[j], t[j], y.mean()))
