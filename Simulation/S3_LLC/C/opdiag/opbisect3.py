"""opbisect3.py - CC amplifier variants for the C4 operating point (100 s each)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "Tools"))
from ltspice_run import simulate  # noqa: E402
net = open(os.path.join(HERE, "..", "C4_s_op.net"), encoding="utf-8").read()
sub = open(os.path.join(HERE, "..", "C4_secprot.sub"), encoding="utf-8").read()
def rep(t, a, b):
    assert t.count(a) == 1, a
    return t.replace(a, b)
V = {
  "c5_bzx8v2l": rep(sub, "DZCC CCN CCO BZX84C7V5LY", "DZCC CCN CCO BZX84C8V2L"),
  "c1_nozener": rep(sub, "DZCC CCN CCO BZX84C7V5LY\n", ""),
  "c2_lt6011": rep(sub, "XA1 CCR CCN VB SGND CCO LT1638", "XA1 CCR CCN VB SGND CCO LT6011"),
  "c3_lt1490a": rep(sub, "XA1 CCR CCN VB SGND CCO LT1638", "XA1 CCR CCN VB SGND CCO LT1490A"),
  "c4_zener_rs": rep(sub, "DZCC CCN CCO BZX84C7V5LY", "DZCC CCN DZ1 BZX84C7V5LY\nRDZ DZ1 CCO 1k"),
}
sel = sys.argv[1:] or list(V)
for k in sel:
    sp = os.path.join(HERE, k + ".sub"); open(sp, "w", encoding="utf-8").write(V[k])
    t = re.sub(r"^\.include .*C4_secprot\.sub$", ".include " + sp.replace("\\", "/"), net, flags=re.M)
    if k == "c2_lt6011":
        t = t.replace(".lib LTC3.lib", ".lib LTC3.lib\n.lib LTC2.lib")
    p = os.path.join(HERE, k + ".net"); open(p, "w", encoding="utf-8").write(t)
    try:
        log, wall = simulate(p, timeout=100)
        print(k, f"done {wall:.0f} s -> OP found", flush=True)
    except Exception as e:
        print(k, "TIMEOUT (no OP)", flush=True)
    for ext in (".raw", ".op.raw"):
        if os.path.exists(p[:-4] + ext): os.remove(p[:-4] + ext)
