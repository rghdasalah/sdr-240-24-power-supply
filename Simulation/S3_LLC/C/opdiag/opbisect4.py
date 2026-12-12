"""opbisect4.py - op diagnosis with the v3 board (10 V clamp, 2N7002 timer reset), 100 s each."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "Tools"))
from ltspice_run import simulate  # noqa: E402
net = open(os.path.join(HERE, "..", "C4_s_op.net"), encoding="utf-8").read()
sub = open(os.path.join(HERE, "..", "C4_secprot.sub"), encoding="utf-8").read()
def rep(t, a, b):
    assert t.count(a) == 1, a
    return t.replace(a, b)
Z = "DZCC CCN CCO BZX84C10L"
V = {
  "d0_10l": sub,
  "d1_8v2l": rep(sub, Z, "DZCC CCN CCO BZX84C8V2L"),
  "d2_noz": rep(sub, Z + "\n", ""),
  "d3_nomrs": rep(sub, "MRS TMR OLB SGND 2N7002", "RMRS TMR SGND 1G"),
  "d4_noz_nomrs": rep(rep(sub, Z + "\n", ""), "MRS TMR OLB SGND 2N7002", "RMRS TMR SGND 1G"),
}
sel = sys.argv[1:] or list(V)
for k in sel:
    sp = os.path.join(HERE, k + ".sub"); open(sp, "w", encoding="utf-8").write(V[k])
    t = re.sub(r"^\.include .*C4_secprot\.sub$", ".include " + sp.replace("\\", "/"), net, flags=re.M)
    p = os.path.join(HERE, k + ".net"); open(p, "w", encoding="utf-8").write(t)
    try:
        log, wall = simulate(p, timeout=100)
        print(k, f"done {wall:.0f} s -> OP found", flush=True)
    except Exception as e:
        print(k, "TIMEOUT (no OP)", flush=True)
    for ext in (".raw", ".op.raw"):
        if os.path.exists(p[:-4] + ext): os.remove(p[:-4] + ext)
