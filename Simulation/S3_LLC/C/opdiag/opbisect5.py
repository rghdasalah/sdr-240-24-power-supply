"""opbisect5.py - robustness of the no-clamp CC amplifier op (100 s each)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "Tools"))
from ltspice_run import simulate  # noqa: E402
net = open(os.path.join(HERE, "..", "C4_s_op.net"), encoding="utf-8").read()
sub = open(os.path.join(HERE, "..", "C4_secprot.sub"), encoding="utf-8").read()
def rep(t, a, b):
    assert t.count(a) == 1, a
    return t.replace(a, b)
nz = rep(sub, "DZCC CCN CCO BZX84C10L\n", "")
B4 = "VBUS BUS 0 SINE(400 9.55 100) Rser=10m"
B3 = "VBUS BUS 0 SINE(300 9.55 100) Rser=10m"
V = {
  "e0_rerun": (nz, net),
  "e1_cco119": (nz, rep(net, "V(CCO)=9.5", "V(CCO)=11.9")),
  "e2_300v": (nz, rep(net, B4, B3)),
  "e3_300v_cco119": (nz, rep(rep(net, B4, B3), "V(CCO)=9.5", "V(CCO)=11.9")),
}
sel = sys.argv[1:] or list(V)
for k in sel:
    s, n = V[k]
    sp = os.path.join(HERE, k + ".sub"); open(sp, "w", encoding="utf-8").write(s)
    t = re.sub(r"^\.include .*C4_secprot\.sub$", ".include " + sp.replace("\\", "/"), n, flags=re.M)
    p = os.path.join(HERE, k + ".net"); open(p, "w", encoding="utf-8").write(t)
    try:
        log, wall = simulate(p, timeout=100)
        print(k, f"done {wall:.0f} s -> OP found", flush=True)
    except Exception as e:
        print(k, "TIMEOUT (no OP)", flush=True)
    for ext in (".raw", ".op.raw"):
        if os.path.exists(p[:-4] + ext): os.remove(p[:-4] + ext)
