"""run_probe.py - single-point runtime/plausibility probe of an S3a netlist (no archiving; development only).
Usage: py -3.14 -I run_probe.py <netlist>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
from ltspice_run import simulate, parse_log  # noqa: E402
log, wall = simulate(sys.argv[1], timeout=1800)
r = parse_log(log)
print("wall", round(wall, 1), "s; elapsed", r["elapsed"], "s; warnings:", r["warnings"] or "none")
for k, v in r["meas"].items():
    print(f"  {k:10s} {v}")
