p = "build_S3c.py"; s = open(p).read()
a = '"Dcl1 OPI VCH DIDEAL", "Dcl2 VCL OPI DIDEAL", "Vcch VCH SGND 9", "Vccl VCL SGND 0.2",'
b = ('"Dcl1 OPI VCH DIDEAL", "Dcl2 VCL OPI DIDEAL", "Bcch VCH SGND V=V(K,SGND)+0.3", "Vccl VCL SGND 0.2",\n'
     '        # F1 (2026-12-04): high clamp tracks the LT1431 cathode +0.3 V (v1 used a fixed 9 V: wind-up and a false CC flag)')
assert s.count(a) == 1; s = s.replace(a, b)
a2 = ' V(OPI)=9 V(OCH)=0'
assert s.count(a2) == 1; s = s.replace(a2, ' V(OCH)=0')
s = s.replace("output clamped 0.2..9 V;", "output clamped 0.2 V .. V(K)+0.3 V (F1, tracking anti-wind-up clamp);")
open(p, "w").write(s)
q = "run_S3c.py"; t = open(q).read()
a3 = '"e3a_ovp0": dict(rl=1000.0, k0=4.70, ledopen=5e-3, tscale=0.01, tst=25e-3),'
assert t.count(a3) == 1; t = t.replace(a3, a3.replace("tst=25e-3", "tst=35e-3")); open(q, "w").write(t)
print("patched")
