"""check_netlist.py - compare the KiCad-exported netlist (SDR240.net) against parts.py, pin by pin.
Run: py -3.14 -I check_netlist.py < /dev/null
KiCad names local nets "/<sheet>/<label>" and global nets "<label>"; the leaf name is compared.
Nets are compared as connectivity groups: every parts.py net must map to exactly one KiCad net and vice versa.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parts  # noqa: E402

txt = open(os.path.join(HERE, "KiCad", "SDR240", "SDR240.net"), encoding="utf-8").read()
kic = {}  # (ref, pin) -> kicad net name
for body in txt.split("\n\t\t(net\n")[1:]:
    name = re.search(r'\(name "([^"]*)"\)', body).group(1)
    for r, p in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', body):
        kic[(r, p)] = name
comps = set(re.findall(r'\(comp\s+\(ref "([^"]+)"\)', txt))

exp = {(p["ref"], str(k)): v for p in parts.P for k, v in p["pins"].items()}
errs = []
refs = {p["ref"] for p in parts.P}
if comps != refs:
    errs.append(f"component sets differ: missing {sorted(refs - comps)} extra {sorted(comps - refs)}")
m1, m2 = {}, {}
for key, n in exp.items():
    k = kic.get(key)
    if k is None:
        errs.append(f"{key} -> {n}: pin not connected in KiCad")
        continue
    m1.setdefault(n, set()).add(k)
    m2.setdefault(k, set()).add(n)
for n, ks in m1.items():
    if len(ks) > 1:
        errs.append(f"parts net {n} split into KiCad nets {sorted(ks)}")
for k, ns in m2.items():
    if len(ns) > 1:
        errs.append(f"KiCad net {k} merges parts nets {sorted(ns)}")
extra = [k for k in kic if k not in exp and not kic[k].startswith("unconnected")]
for k in extra:
    errs.append(f"KiCad pin {k} on net {kic[k]} not in parts.py")
print(f"components {len(comps)}/{len(refs)}, pins checked {len(exp)}, KiCad nets {len(set(kic.values()))}, "
      f"parts nets {len(m1)}")
print("\n".join(errs) if errs else "NETLIST MATCH: 0 differences")
