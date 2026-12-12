"""opbisect2.py - which part of C4_secprot.sub prevents the C4 operating point (100 s each)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "Tools"))
from ltspice_run import simulate  # noqa: E402
net = open(os.path.join(HERE, "..", "C4_s_op.net"), encoding="utf-8").read()
sub = open(os.path.join(HERE, "..", "C4_secprot.sub"), encoding="utf-8").read()
def drop(t, *pats):
    for p in pats:
        t, k = re.subn(r"^" + p + r".*\n", "", t, flags=re.M); assert k >= 1, p
    return t
def add(t, lines):
    return t.replace(".ends C4SEC", lines + "\n.ends C4SEC")
V = {
  "b1_nocc": add(drop(sub, r"XA1 ", r"DZCC ", r"RCCF ", r"CCCF ", r"RCCIN "), "RCCO CCO SGND 1G\nRCCN CCN SGND 1G"),
  "b2_nocmp": add(drop(sub, r"XC1 ", r"XC2 ", r"XC3 ", r"XC4 ", r"XC5 ", r"XC6 "),
                  "ROLB OLB SGND 1G\nRCCD CCD SGND 1G\nRTO TO SGND 1G\nROVO OVO SGND 1G\nRDKC DKC SGND 1G\nRDOKX DOK SGND 1G"),
  "b3_nohyst": drop(sub, r"ROH ", r"ROVH ", r"RDKH ", r"DTL ", r"RTLT "),
  "b4_nomon": add(drop(sub, r"XA2 "), "RIMO IMO SGND 1G"),
}
sel = sys.argv[1:] or list(V)
for k in sel:
    sp = os.path.join(HERE, k + ".sub"); open(sp, "w", encoding="utf-8").write(V[k])
    t = re.sub(r"^\.include .*C4_secprot\.sub$", ".include " + sp.replace("\\", "/"), net, flags=re.M)
    p = os.path.join(HERE, k + ".net"); open(p, "w", encoding="utf-8").write(t)
    try:
        log, wall = simulate(p, timeout=100); txt = open(log, encoding="utf-8", errors="ignore").read()
        print(k, f"done {wall:.0f} s", "OP-FAIL" if "failed to find" in txt else "OP-OK", flush=True)
    except Exception as e:
        print(k, "TIMEOUT/FAIL", flush=True)
    for ext in (".raw", ".op.raw"):
        if os.path.exists(p[:-4] + ext): os.remove(p[:-4] + ext)
