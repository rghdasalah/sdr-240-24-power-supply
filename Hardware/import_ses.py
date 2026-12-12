"""import_ses.py - import the Freerouting session into the board and save (KiCad Python).
Run: "<KiCad>/bin/python.exe" -I import_ses.py
"""
import os

import pcbnew

PRJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KiCad", "SDR240")
fn = os.path.join(PRJ, "SDR240.kicad_pcb")
b = pcbnew.LoadBoard(fn)
ok = pcbnew.ImportSpecctraSES(b, os.path.join(PRJ, "SDR240.ses"))
import sys  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts  # noqa: E402
val = {p["ref"]: p["value"] for p in parts.P}
for f in b.GetFootprints():            # keep part values in step with parts.py (placement is unchanged)
    if f.GetReference() in val and f.GetValue() != val[f.GetReference()]:
        print("value", f.GetReference(), f.GetValue(), "->", val[f.GetReference()])
        f.SetValue(val[f.GetReference()])
import json  # noqa: E402
import json  # noqa: E402
# Freerouting 2.6 "necked retry": connections that did not fit at the class width are routed at 0.15 mm.
# They are NOT widened here (blind widening shorts neighbours); they are listed for review instead.
pro = json.load(open(os.path.join(PRJ, "SDR240.kicad_pro")))["net_settings"]
cw = {c["name"]: c["track_width"] for c in pro["classes"]}
nc = {p["pattern"]: p["netclass"] for p in pro["netclass_patterns"]}
necked = {}
for t in b.GetTracks():
    if t.GetClass() in ("PCB_TRACK", "PCB_ARC"):
        w = cw.get(nc.get(t.GetNetname(), "Default"), 0.3)
        if pcbnew.ToMM(t.GetWidth()) < w - 1e-6:
            necked.setdefault(t.GetNetname(), []).append(t)
lines = []
for net, ts in sorted(necked.items()):
    L = sum(pcbnew.ToMM(t.GetLength()) for t in ts)
    pads = set()
    for t in ts:
        for e in (t.GetStart(), t.GetEnd()):
            for f in b.GetFootprints():
                for pd in f.Pads():
                    if pd.GetNetname() == net and pd.HitTest(e, pcbnew.FromMM(0.5)):
                        pads.add(f"{f.GetReference()}.{pd.GetNumber()}")
    lines.append(f"{net:8s} class {nc.get(net, 'Default'):8s} segments {len(ts):3d} length {L:6.1f} mm  "
                 f"pads at necked ends: {' '.join(sorted(pads)) or '-'}")
open(os.path.join(os.path.dirname(PRJ), "..", "Outputs", "pcb", "necked_tracks.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
pcbnew.SaveBoard(fn, b)
print("SES import", ok, "tracks", len(b.GetTracks()))
