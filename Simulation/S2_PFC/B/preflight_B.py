"""Check that every .meas reference of the Phase B netlists is a saved vector (run_S2.preflight)."""
import os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
import run_S2  # noqa: E402
for n in sorted(glob.glob(os.path.join(HERE, "B_*.net"))):
    run_S2.preflight(n)
    print("ok", os.path.basename(n))
