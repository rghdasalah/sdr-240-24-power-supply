"""Writes the adopted S3b reference netlist (C_z 3.3 nF, corrected soft-start reset) without running it:
S3b/S3b_adopted_reference.net = full load, 400 V + 230 VAC bus ripple, 50 ms (identical to case t08_100_cz33)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
import build_S3b
net, w = build_S3b.build("S3b_adopted_reference", 2.4, k0=7.25)
t = open(net, encoding="latin-1").read()
print(net, "| Cz line:", [l for l in t.splitlines() if l.startswith("Cz ")], "| Rss line:", [l for l in t.splitlines() if l.startswith("Rss ")])
