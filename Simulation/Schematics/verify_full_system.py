"""
verify_full_system.py - netlists SDR240_full_system.asc with LTspice (-netlist, no simulation) and compares it with
(1) the source s4_0_smoke.net and (2) the frozen stage netlists it was assembled from (S2_T03_LoadStep_c2.net,
S3c/c0_reg.net). Normalisation only: UTF-8/latin-1, micro sign as 'u', whitespace, comments, the netlister's
';§pnba' pin comment, and the 'X§' instance prefix. Writes SDR240_full_system_verify.txt.
Run: py -3.14 -I verify_full_system.py
"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(SIM, "Tools"))
from ltspice_run import netlist  # noqa: E402

AUTO = re.compile(r"^(\.model (D D|NMOS NMOS|PMOS PMOS)|\.lib .*standard\.(dio|mos)|\.lib LT1248\.sub|\.backanno|\.end)$", re.I)


def read(path):
    raw = open(path, "rb").read()
    try:
        t = raw.decode("utf-8")
    except UnicodeDecodeError:
        t = raw.decode("latin-1")
    out = []
    for l in t.splitlines()[1:]:
        l = re.sub(r"\s;§pnba .*$", "", l)
        s = " ".join(l.replace("µ", "u").split())
        if s and not s.startswith("*"):
            out.append(s)
    return out


def split(lines):
    el, di, au = {}, [], []
    for s in lines:
        if AUTO.match(s):
            au.append(s)
        elif s.startswith(".") or re.match(r"^K\w*\s", s):
            di.append(s)
        else:
            k = s.split()[0]
            if k.startswith("X§"):
                s = s[2:]; k = k[2:]
            el[k] = s
    return el, di, sorted(set(au))


src = os.path.join(SIM, "S4_System", "s4_0_smoke.net")
asc = os.path.join(HERE, "SDR240_full_system.asc")
net = netlist(asc)
e1, d1, a1 = split(read(src))
e2, d2, a2 = split(read(net))
miss = sorted(set(e1) - set(e2)); extra = sorted(set(e2) - set(e1))
diff = sorted(k for k in set(e1) & set(e2) if e1[k] != e2[k])
rep = ["== SDR240_full_system.asc vs S4_System/s4_0_smoke.net (LTspice -netlist; no simulation run)",
       f"   elements: source {len(e1)}, schematic {len(e2)}; missing {miss}; extra {extra}; differing {len(diff)}",
       f"   directives: source {len(d1)}, schematic {len(d2)}; identical and in the same order: {d1 == d2}",
       f"   auto-generated model/lib lines identical: {a1 == a2}"]
for k in diff:
    rep += [f"   DIFF {k}:", f"      src: {e1[k]}", f"      asc: {e2[k]}"]
if d1 != d2:
    for i, (a, b) in enumerate(zip(d1, d2)):
        if a != b:
            rep += [f"   directive {i}: src {a!r}", f"                asc {b!r}"]; break
ok = not miss and not extra and not diff and d1 == d2 and a1 == a2
rep.append(f"   RESULT: {'IDENTICAL (electrically unchanged)' if ok else 'DIFFERENT'}")

# provenance: every element of the integrated netlist against the frozen stage netlists
s2, _, _ = split(read(os.path.join(SIM, "S2_PFC", "S2_T03_LoadStep_c2.net")))
s3, _, _ = split(read(os.path.join(SIM, "S3_LLC", "S3c", "c0_reg.net")))
from_s2 = [k for k in e1 if k in s2 and s2[k] == e1[k]]
from_s3 = [k for k in e1 if k in s3 and s3[k] == e1[k] and k not in from_s2]
other = [k for k in e1 if k not in from_s2 and k not in from_s3]
rep += ["", "== provenance of the 128 elements (identical line in the frozen stage netlist)",
        f"   from S2_T03_LoadStep_c2.net: {len(from_s2)}", f"   from S3c/c0_reg.net: {len(from_s3)}",
        f"   in neither unchanged: {other}"]
# the renames/remaps that build_S4.py applies to S3c lines (name clashes with S2; LLC primary ground 0 -> PGND)
REMAP = [("M§Q1 BUS GH SW SW ", "M§QH BUS GH SW SW "), ("M§Q2 SW GL 0 0 ", "M§Q2 SW GL PGND PGND "),
         ("BGL GLB 0 V=", "BGL GLB PGND V="), ("Lp P 0 ", "Lp P PGND "), ("D1 S1 OUT1 ", "DR1 S1 OUT1 "),
         ("D2 S2 OUT1 ", "DR2 S2 OUT1 "), ("Cf OUT SGND ", "Cfo OUT SGND "), ("Rz K ZZ ", "Rzl K ZZ "),
         ("Cz ZZ REF ", "Czl ZZ REF "), ("Cp K REF ", "Cpl K REF "), ("Css FBT SS ", "Cssl FBT SSL "),
         ("Dss SS REF ", "Dss SSL REF "), ("Rss SS SGND ", "Rss SSL SGND "), ("Scsr SS SGND ", "Scsr SSL SGND ")]
s3m = {}
for k, line in s3.items():
    for a, b in REMAP:
        if line.startswith(a):
            line = b + line[len(a):]
    s3m[line.split()[0]] = line
for k in other:
    ok_r = s3m.get(k) == e1[k]
    rep += [f"      {k}: {'= S3c line after the build_S4.py rename/remap' if ok_r else 'NOT EXPLAINED'}: '{e1[k][:70]}'"]
rep.append(f"   all remaining elements explained by the build_S4.py renames: {all(s3m.get(k) == e1[k] for k in other)}")
rep += [f"   S2 elements not in the integrated netlist: {sorted(set(s2) - set(e1))}",
        f"   S3c elements not in the integrated netlist: {sorted(set(s3) - set(e1))}"]
open(os.path.join(HERE, "SDR240_full_system_verify.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
print("\n".join(rep))
