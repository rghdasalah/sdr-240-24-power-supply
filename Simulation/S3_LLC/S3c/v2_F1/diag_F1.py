"""diag_F1.py - timeline of protection nodes after the F1 re-run (diagnostic, [Sim])"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import analyze_S3c as A
S = ["V(SD)", "V(TCC)", "V(TOL)", "V(HCC)", "V(HOL)", "V(CCF)", "V(OLF)", "V(CCIV)", "V(K)", "V(CCO)", "V(OVS)", "V(RTNS)"]
for case, t0, t1, dt in [(c, 0, 1, float(d)) for c, d in [a.split(":") for a in sys.argv[1:]]]:
    rows = A.load(case, S, t0, t1, dec=dt)
    print("=====", case, "t_ms " + " ".join(s[2:-1] for s in S))
    for r in rows:
        print(f"{r[0]*1e3:8.3f} " + " ".join(f"{v:9.4g}" for v in r[1:]))
