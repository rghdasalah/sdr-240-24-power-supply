"""at_e1.py - I_out (raw and 1 ms-filtered) and V_out in E1 at the B1c CC-flag edges [Sim]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import analyze_S3c as A
rows, io = A.base("e1_ramp")
f = A.rc_filter(rows, io, 1e-3)
for t in (28.5662e-3, 64.5569e-3):
    j = min(range(len(rows)), key=lambda i: abs(rows[i][0] - t))
    print("t %.4f ms: I_out %.3f A, I_filt %.3f A, V_out %.3f V" % (t*1e3, rows[j][io], f[j], rows[j][A.K["V(OUT)"]]))
