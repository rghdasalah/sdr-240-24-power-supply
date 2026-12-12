"""opbisect.py - find which C4 block prevents the operating point (variants of C4_s_op.net, 100 s each)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "Tools"))
from ltspice_run import simulate  # noqa: E402
base = open(os.path.join(HERE, "..", "C4_s_op.net"), encoding="utf-8").read()
def drop(t, *pats):
    for p in pats:
        t, k = re.subn(r"^" + p + r".*\n", "", t, flags=re.M); assert k >= 1, p
    return t
V = {
  "v0_base": base,
  "v1_noopto": drop(base, r"X3 FLA ", r"RFC VCC ", r"DZFC 0 FC "),
  "v2_noboard": drop(base, r"XS RTNS ", r"RDOK DOK ", r"X3 FLA ", r"RFC VCC ", r"DZFC 0 FC ") .replace("Dcc K CCO 1N4148", "Dcc K CCO 1N4148\nRCCO CCO SGND 1G"),
  "v3_noboard_nonodeset": drop(base, r"XS RTNS ", r"RDOK DOK ", r"X3 FLA ", r"RFC VCC ", r"DZFC 0 FC ", r"\.nodeset ").replace("Dcc K CCO 1N4148", "Dcc K CCO 1N4148\nRCCO CCO SGND 1G"),
}
sel = sys.argv[1:] or list(V)
for k in sel:
    p = os.path.join(HERE, k + ".net"); open(p, "w", encoding="utf-8").write(V[k])
    try:
        log, wall = simulate(p, timeout=100); txt = open(log, encoding="utf-8", errors="ignore").read()
        print(k, f"done {wall:.0f} s", "OP-FAIL" if "failed to find" in txt else "OP-OK", flush=True)
    except Exception as e:
        print(k, "TIMEOUT/FAIL", repr(e)[:80], flush=True)
    for ext in (".raw", ".op.raw"):
        if os.path.exists(p[:-4] + ext): os.remove(p[:-4] + ext)
