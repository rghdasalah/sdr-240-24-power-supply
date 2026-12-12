"""dump_fp.py - footprint bounding boxes (KiCad mm, y down) for the enclosure generator. KiCad python:
"C:/Program Files/KiCad/10.0/bin/python.exe" -I dump_fp.py"""
import json, os
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(HERE, "..", "..", "KiCad", "SDR240", "SDR240.kicad_pcb"))
out = {}
for f in b.GetFootprints():
    c = f.GetBoundingBox(False, False)
    out[f.GetReference()] = [round(pcbnew.ToMM(v), 2) for v in (c.GetX(), c.GetY(), c.GetWidth(), c.GetHeight())]
json.dump(out, open(os.path.join(HERE, "fp_positions.json"), "w"), indent=0)
print(len(out), "footprints")
