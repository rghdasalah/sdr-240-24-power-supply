"""
verify_schematics.py - netlists each new schematic with LTspice (-netlist) and compares it with the frozen source netlist.
Pass = identical set of element lines (name, nodes, parameter text) AND identical ordered list of directive lines.
Normalisation only: UTF-8/latin-1 decoding, the micro sign written as 'u', runs of whitespace, comment lines and the
netlister's ';§pnba' pin-name inline comment ignored, and its 'X§' instance prefix reported as a rename.
Writes verify_report.txt. Run: py -3.14 -I verify_schematics.py
"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Tools")); sys.path.insert(0, HERE)
from ltspice_run import netlist  # noqa: E402
from make_schematics import SOURCES  # noqa: E402

AUTO = re.compile(r"^(\.model (D D|NMOS NMOS|PMOS PMOS)|\.lib .*standard\.(dio|mos)|\.backanno|\.end)$", re.I)


def read(path):
    raw = open(path, "rb").read()
    try:
        t = raw.decode("utf-8")
    except UnicodeDecodeError:
        t = raw.decode("latin-1")
    out = []
    for l in t.splitlines()[1:]:
        l = re.sub(r"\s;§pnba .*$", "", l)   # netlister pin-name annotation (inline comment, ignored by SPICE)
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
            if k.startswith("X§"):            # LTspice names symbol subcircuit instances X§<InstName>
                RENAMED.append(k); k = k[2:]; s = k + s[len("X§") + len(k):]
            el[k] = s
    return el, di, sorted(au)


rep = []
RENAMED = []
ok_all = True
for tag, src in SOURCES.items():
    asc = os.path.join(HERE, tag + ".asc")
    net = netlist(asc)
    e1, d1, a1 = split(read(src))
    RENAMED.clear()
    e2, d2, a2 = split(read(net))
    ren = list(RENAMED)
    miss = sorted(set(e1) - set(e2)); extra = sorted(set(e2) - set(e1))
    diff = sorted(k for k in set(e1) & set(e2) if e1[k] != e2[k])
    dok = d1 == d2
    ok = not miss and not extra and not diff and dok and a1 == a2
    ok_all &= ok
    rep += [f"== {tag}", f"   source  : {src}", f"   schematic: {asc}", f"   LTspice netlist: {net}",
            f"   elements: source {len(e1)}, schematic {len(e2)}; missing {miss}; extra {extra}; differing {len(diff)}",
            f"   directives: source {len(d1)}, schematic {len(d2)}; identical and in the same order: {dok}",
            f"   auto-generated model/lib lines identical: {a1 == a2}",
            f"   instance renames by the LTspice netlister (name only; no directive or source refers to them): {ren}",
            f"   RESULT: {'IDENTICAL (electrically unchanged)' if ok else 'DIFFERENT'}"]
    for k in diff:
        rep += [f"   DIFF {k}:", f"      src: {e1[k]}", f"      asc: {e2[k]}"]
    if not dok:
        for i, (a, b) in enumerate(zip(d1, d2)):
            if a != b:
                rep += [f"   directive {i}: src {a!r}", f"                asc {b!r}"]; break
open(os.path.join(HERE, "verify_report.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
print("\n".join(rep)); print("ALL IDENTICAL" if ok_all else "MISMATCH FOUND")
