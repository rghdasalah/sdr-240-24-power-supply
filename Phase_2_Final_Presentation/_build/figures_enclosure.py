"""figures_enclosure.py - line drawings of the enclosure v2 from the FreeCAD projections in Hardware/FreeCAD/v2/views/*.json"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pgraph import *
V = os.path.join(ROOT, "Hardware", "FreeCAD", "v2", "views")
for name, lw in (("iso_open", 0.5), ("iso_closed", 0.7), ("front_open", 0.25), ("top", 0.6), ("side", 0.9), ("front_closed", 0.7)):
    polys = json.load(open(os.path.join(V, name + ".json")))
    fig, ax = plt.subplots(figsize=(13, 7.5))
    for p in polys:
        xs = [q[0] for q in p]; ys = [q[1] for q in p]
        ax.plot(xs, ys, color="#1F2937", lw=lw, solid_capstyle="round")
    ax.set_aspect("equal"); ax.axis("off")
    finish(fig, "09_Mechanical_Design", "enclosure_v2_" + name)
