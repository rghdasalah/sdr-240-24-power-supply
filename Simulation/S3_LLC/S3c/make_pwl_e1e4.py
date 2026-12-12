"""make_pwl_e1e4.py - replay PWL files of E1 and E4 for the timing bench (B1c / B1d) [Sim]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import analyze_S3c as A
for case in ("e1_ramp", "e4_rst"):
    tst = A.ST[case]["kw"]["tst"]
    rows, io = A.base(case)
    print(case, A.pwl_set(rows, case, 0.0, tst, io), flush=True)
