"""e3b_end.py - E3b output after the LED-open fault: 2 ms means and the end state [Sim]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import analyze_S3c as A
rows, io = A.base("e3b_ovp10")
for t0 in (6e-3, 10e-3, 14e-3, 18e-3, 22e-3, 26e-3, 28e-3):
    print("%2.0f-%2.0f ms: V_out1 %.3f V, I_out %.3f A, f_sw %.1f kHz, OCH frac %.2f, DOK %.2f, OLF %.2f, CCF %.2f" % (
        t0*1e3, t0*1e3+2, A.tavg(rows, A.K["V(OUT1)"], t0, t0+2e-3), A.tavg(rows, io, t0, t0+2e-3),
        A.tavg(rows, A.K["V(FSW)"], t0, t0+2e-3), A.frac_true(rows, A.K["V(OCH)"], t0, t0+2e-3),
        A.tavg(rows, A.K["V(DOK)"], t0, t0+2e-3), A.tavg(rows, A.K["V(OLF)"], t0, t0+2e-3), A.tavg(rows, A.K["V(CCF)"], t0, t0+2e-3)))
