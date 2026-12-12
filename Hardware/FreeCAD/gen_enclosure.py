"""gen_enclosure.py - parametric DIN-rail enclosure + PCB fit check (FreeCAD, headless).

Run:  "<FreeCAD>/bin/freecadcmd.exe" gen_enclosure.py
Enclosure outer size from the product datasheet [A]: W 63 x H 125.2 x D 113.5 mm (DIN rail TS-35).
Generic, unbranded academic model: 1.5 mm shell, top/bottom vent slots, TS-35 rail clip channel on the back.
The board STEP exported by KiCad (../KiCad/SDR240/SDR240.step) is placed upright inside (board parallel to
the side wall) if it fits; the fit result is written to enclosure_fit.txt. A second envelope sized to the
academic single-board layout is also produced, so the board can be shown in an enclosure either way.
"""
import json
import os

import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.join(HERE, "..", "KiCad", "SDR240")
T = 1.5           # wall
SLOT_W, SLOT_L, SLOT_PITCH = 2.0, 30.0, 5.0


def shell(W, H, D, name):
    """Box W (x, width) x D (y, depth) x H (z, height); open interior; vents in top and bottom; rail channel."""
    outer = Part.makeBox(W, D, H)
    inner = Part.makeBox(W - 2 * T, D - 2 * T, H - 2 * T, App.Vector(T, T, T))
    s = outer.cut(inner)
    # vent slots, top and bottom, running along y
    n = int((W - 2 * T - 6) // SLOT_PITCH)
    x0 = (W - (n - 1) * SLOT_PITCH) / 2 - SLOT_W / 2
    for i in range(n):
        for z in (0, H - T):
            s = s.cut(Part.makeBox(SLOT_W, SLOT_L, T, App.Vector(x0 + i * SLOT_PITCH, (D - SLOT_L) / 2, z)))
    # TS-35 DIN rail channel on the back face (y = D): 35 mm tall, 7.5 mm rail + 1 mm clearance
    rail = Part.makeBox(W, 4.0, 36.0, App.Vector(0, D - 4.0, H / 2 - 18.0))
    s = s.cut(rail)
    lip = Part.makeBox(W, 4.0, 3.0, App.Vector(0, D, H / 2 - 21.0))
    s = s.fuse(lip)
    s = s.removeSplitter()
    s.exportStep(os.path.join(HERE, name + ".step"))
    return s


def main():
    doc = App.newDocument("SDR240_enclosure")
    lines = []
    W, H, D = 63.0, 125.2, 113.5
    enc = shell(W, H, D, "enclosure_datasheet_63x125x113")
    doc.addObject("Part::Feature", "Enclosure_datasheet").Shape = enc
    summ = os.path.join(PRJ, "pcb_summary.json")
    board_step = os.path.join(PRJ, "SDR240.step")
    if os.path.exists(summ):
        s = json.load(open(summ))
        bw, bh = s["W_mm"], s["H_mm"]
        fits = bw <= D - 2 * T - 2 and bh <= H - 2 * T - 2
        lines.append(f"datasheet enclosure inner {D - 2 * T:.1f} (depth) x {H - 2 * T:.1f} (height) mm; "
                     f"board {bw} x {bh} mm -> {'FITS' if fits else 'DOES NOT FIT'}")
        # envelope sized to the academic layout: board upright, 40 mm component height + 10 mm clearance
        EW, ED, EH = 63.0, bw + 2 * T + 4, bh + 2 * T + 4
        env = shell(EW, EH, ED, "enclosure_layout_envelope")
        o = doc.addObject("Part::Feature", "Enclosure_layout_envelope")
        o.Shape = env
        o.Placement.Base = App.Vector(W + 30, 0, 0)
        lines.append(f"layout envelope {EW:.0f} x {EH:.1f} x {ED:.1f} mm (W x H x D)")
        if os.path.exists(board_step):
            b = Part.Shape()
            b.read(board_step)
            # KiCad STEP: board in XY, components +Z. Stand it up: rotate about X by 90 deg, put the
            # bottom copper 8 mm from the left wall, board origin at the envelope's inner corner.
            b.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 90)   # board upright, components along -Y
            b.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 90)   # length along depth Y, components along X
            bb = b.BoundBox
            b.translate(App.Vector(W + 30 + T + 8 - bb.XMin, T + 2 - bb.YMin, T + 2 - bb.ZMin))
            doc.addObject("Part::Feature", "PCB").Shape = b
            bb = b.BoundBox
            lines.append(f"board STEP bbox {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm "
                         f"(component height incl. board)")
            if bb.XLength > EW - 2 * T - 8:
                lines.append("WARNING: tallest component exceeds the 63 mm width minus the 8 mm board offset")
    doc.saveAs(os.path.join(HERE, "SDR240_enclosure.FCStd"))
    with open(os.path.join(HERE, "enclosure_fit.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


main()
