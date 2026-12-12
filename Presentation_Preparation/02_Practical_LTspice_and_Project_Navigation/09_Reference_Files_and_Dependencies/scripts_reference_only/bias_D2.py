"""bias_D2.py - Phase D rev 3 helper: capture the operating point of the two VALIDATED stage benches (unchanged
circuits) with .savebias, map the node names to the integrated netlist (build_D.py conventions) and merge them into
bias/merged.nodeset (initial guesses only, not constraints). One LTspice batch at a time, 300 s cap each."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.abspath(os.path.join(HERE, "..", ".."))
LTS = r"C:\Users\pc\AppData\Local\Programs\ADI\LTspice\LTspice.exe"
B = os.path.join(HERE, "bias")
BENCH = {"pfc": os.path.join(SIM, "S2_PFC", "B", "B_REG_T01c2.net"), "llc": os.path.join(SIM, "S3_LLC", "C", "C4_p0_full.net")}


def op_deck(key):
    src = BENCH[key]
    t = open(src, encoding="utf-8", errors="replace").read().replace("\r", "")
    t = t.replace(".include ../../Models/", ".include " + os.path.join(SIM, "Models").replace("\\", "/") + "/")
    out = []
    for ln in t.split("\n"):
        s = ln.strip()
        if s.startswith((".meas", ".four", ".tran")):
            continue
        out.append(ln)
    i = next(k for k, x in enumerate(out) if x.strip().lower() == ".backanno" or x.strip().lower() == ".end")
    out[i:i] = [".tran 0 2u 0 40n", f".savebias {key}.bias internal time=1u"]
    p = os.path.join(B, f"{key}_op.net")
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    return p


def run(p):
    try:
        r = subprocess.run([LTS, "-b", p], timeout=300, cwd=B)
        return r.returncode
    except subprocess.TimeoutExpired:
        return "timeout"


def parse(p):
    d = {}
    for m in re.finditer(r"V\(([^)]+)\)\s*=\s*([-+0-9.eE]+)", open(p, encoding="utf-8", errors="replace").read()):
        d[m.group(1)] = float(m.group(2))
    return d


def merge():
    pf, ll = parse(os.path.join(B, "pfc.bias")), parse(os.path.join(B, "llc.bias"))
    g = pf.get("PGND", pf.get("pgnd", 0.0))
    m = {}
    for n, v in pf.items():                     # PFC bench: node 0 = neutral -> re-reference to PGND (= new node 0)
        nl = n.lower()
        if nl == "pgnd":
            continue
        if ":" in nl:
            if not nl.startswith("xu1:"):
                continue                       # internal nodes of renamed devices are dropped
            n = "xup:" + n[4:]
        else:
            n = {"ss": "SSP", "vcc": "VCCP"}.get(nl, n)
        m[n.upper() if ":" not in n else n] = v - g
    m["NEUT"] = -g
    for n, v in ll.items():                     # LLC bench: node 0 = bus minus already
        if n.lower() in ("0",):
            continue
        m[n.upper() if ":" not in n else n] = v
    lines, cur = [], ".nodeset"
    for n, v in m.items():
        item = f" V({n})={v:.6g}"
        if len(cur) + len(item) > 900:
            lines.append(cur); cur = ".nodeset"
        cur += item
    lines.append(cur)
    p = os.path.join(B, "merged.nodeset")
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    return p, len(pf), len(ll), len(m), g


if __name__ == "__main__":
    for k in ("pfc", "llc"):
        if "--skip" in sys.argv and os.path.exists(os.path.join(B, f"{k}.bias")):
            continue
        rc = run(op_deck(k))
        print(k, "rc", rc, "bias exists", os.path.exists(os.path.join(B, f"{k}.bias")), flush=True)
    print(merge())
