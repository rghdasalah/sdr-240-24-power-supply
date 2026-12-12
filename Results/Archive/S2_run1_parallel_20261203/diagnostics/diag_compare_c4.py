"""Compare T01 case 4 (264 V/50 Hz, full 12 cycles): alternate solver (completed run; measurements recovered
from its .raw by recover_meas.py logic) vs normal solver (DIAG_264_norm_full, LTspice .meas with the P_cm fix).
Flags every metric that differs by more than 0.5 % (review trigger, not automatic rejection)."""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
alt = json.load(open(sys.argv[1], encoding="utf-8-sig"))      # recovered alt-solver values (dict name -> value)
log = open(sys.argv[2], encoding="latin-1").read()
norm = {}
for line in log.split("\n"):
    m = re.match(r"^(\w+): .*?=\s*([-+\deE.]+)", line)
    if m and not line.startswith(("WARNING", "Warning")):
        norm[m.group(1).lower()] = float(m.group(2))
thd = re.search(r"Total Harmonic Distortion: ([-+\deE.]+)%", log)
phd = re.search(r"Partial Harmonic Distortion: ([-+\deE.]+)%", log)
if phd:
    norm["thd_partial"] = float(phd.group(1))
rows = []
for k, a in alt.items():
    n = norm.get(k.lower())
    if n is None:
        continue
    d = n - a
    rel = abs(d) / max(abs(a), 1e-12) * 100
    rows.append((k, a, n, d, rel, "REVIEW" if rel > 0.5 else ""))
print(f"{'metric':16s} {'alt':>12s} {'normal':>12s} {'diff':>10s} {'rel %':>8s}")
for r in rows:
    print(f"{r[0]:16s} {r[1]:12.5g} {r[2]:12.5g} {r[3]:10.4g} {r[4]:8.3f} {r[5]}")
