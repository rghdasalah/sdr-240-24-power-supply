"""Count elements in s4_0_smoke.net: top level vs inside .subckt blocks; list element-letter totals."""
import os, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
net = open(os.path.join(ROOT, "Simulation/S4_System/s4_0_smoke.net"), encoding="utf-8", errors="replace").read().splitlines()
top, sub, depth, dirs = [], [], 0, 0
for l in net:
    s = l.strip()
    if not s or s[0] in "*;+":
        continue
    low = s.lower()
    if low.startswith(".subckt"):
        depth += 1; continue
    if low.startswith(".ends"):
        depth -= 1; continue
    if s[0] == ".":
        if depth == 0:
            dirs += 1
        continue
    (sub if depth else top).append(s.split()[0])
print("top-level elements:", len(top), "inside .subckt:", len(sub), "top-level directives:", dirs)
print("by letter:", dict(collections.Counter(n[0].upper() for n in top)))
print("subckt elements:", sub)
dup = [n for n, c in collections.Counter(top).items() if c > 1]
print("duplicate names:", dup)
