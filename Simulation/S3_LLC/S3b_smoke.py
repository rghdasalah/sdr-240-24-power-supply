"""S3b smoke test: 400 V + ripple, full load, 20 ms from the regulated initial state. Archived as S3_T08_smoke."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "Tools")); sys.path.insert(0, HERE)
from ltspice_run import simulate, parse_log, archive
import build_S3b
net, w = build_S3b.build("smoke_100pct", 2.4, tst=20e-3, tw=5e-3)
log, wall = simulate(net, timeout=1800)
r = parse_log(log)
print("archived:", archive(log, os.path.join(ROOT, "Results", "Logs"), "S3_T08_smoke"), f"wall {wall:.0f} s")
print("warnings:", r["warnings"] or "none")
for k, v in r["meas"].items():
    print(f"  {k} = {list(v.values())[0]:.6g}")
