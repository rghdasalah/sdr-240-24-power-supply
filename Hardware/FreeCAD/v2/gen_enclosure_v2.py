"""gen_enclosure_v2.py - OUR OWN enclosure for the SDR240 academic board (v2, 2026-12-09). FreeCAD headless.

Run:  Tools_ext/freecad/FreeCAD_26.3-Windows-x86_64/bin/freecadcmd.exe Hardware/FreeCAD/v2/gen_enclosure_v2.py
The v1 files in Hardware/FreeCAD/ (datasheet-size box + envelope) are kept unchanged for history.

Design intent [C] (not a copy of any commercial housing):
  * Flat DIN-rail module: board parallel to the mounting face, long side along the TS-35 rail.
    Board 307.2 x 114.1 mm, every component >= 4 mm from the board edge (checked from the .kicad_pcb).
  * Two-part housing, PC/ABS UL94 V-0, 2.5 mm walls: BASE (back plate + four walls, two DIN clips)
    and COVER (front plate + locating lip, snap hooks). No screws.
  * PCB held by its edges (the academic board has no mounting holes): support ledges along both long walls
    (2.5 mm overlap, 8 mm under-board space for leads) and 4 + 4 snap tabs above the board edge.
  * Terminal access: windows in the cover over J1 (AC in), J2 (24 V out), J3 (DC OK) with 6 mm wire margin;
    a 7 mm hole over RV1 (output adjust).
  * Ventilation (natural convection, unit mounted with the long side horizontal): 2 x 40 mm slots in the
    bottom (inlet) and top (outlet) walls; front slots over the power stages. Loss to remove ~16 W
    (integrated sim P_in - P_out); air-flow / temperature NOT verified (thermal analysis is future work).
  * Placeholder volumes for parts without 3D models (custom magnetics, heatsink HS1, SMD clip heatsinks).
Outputs (this folder): SDR240_enclosure_v2.FCStd, *_base.step, *_cover.step, SDR240_assembly_v2.step,
enclosure_v2_report.txt, views/*.svg (projections used by make_drawing_v2.py).
"""
import json, os
import FreeCAD as App
import Part
import TechDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.abspath(os.path.join(HERE, "..", "..", "KiCad", "SDR240"))
V = App.Vector

# ---------------- parameters [C] ----------------
T = 2.5                     # wall
BW, BH = 307.2, 114.1       # board (edge cuts)
CLR = 1.0                   # board edge to inner wall
UNDER = 8.0                 # back plate inner face to board bottom (THT leads <= 3 mm)
PCB_T = 1.6
HMAX = 50.0                 # component height allowance above the board
TOPCLR = 5.0                # allowance to cover inner face
L = BW + 2 * CLR + 2 * T                      # along the rail (X)
H = BH + 2 * CLR + 2 * T                      # across the rail (Z)
D = T + UNDER + PCB_T + HMAX + TOPCLR + T     # depth from the rail (Y)
YB = T + UNDER                                # board bottom face (Y)
YT = YB + PCB_T                               # board top face
X0, Z0 = T + CLR, T + CLR                     # board origin in the housing
LEDGE, TAB = 3.5, 3.0                         # protrusion from the inner wall (board overlap 2.5 / 2.0 mm)
SLOT_W, SLOT_L, SLOT_P = 2.0, 40.0, 6.0


def kb(x, y):
    """KiCad board coordinates (mm, y down) -> housing (X, Z). Board KiCad top edge (y = 0) at the BOTTOM:
    AC input J1 then sits at the bottom, outputs at mid height (front view = KiCad view rotated 180 deg)."""
    return X0 + x, Z0 + y


def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, V(x, y, z))


def base():
    s = box(0, 0, 0, L, D - T, H).cut(box(T, T, T, L - 2 * T, D, H - 2 * T))
    feats = []
    for z0, zin in ((T, T), (H - T - LEDGE, H - T - LEDGE)):           # ledges under the board, both long walls
        f = box(T, T, zin, L - 2 * T, UNDER, LEDGE); feats.append(("ledge", f)); s = s.fuse(f)
    for xc in (40, 120, 200, 280):                                     # snap tabs above the board edge
        for zin in (T, H - T - TAB):
            f = box(X0 + xc - 4, YT + 0.1, zin, 8, 2.0, TAB); feats.append(("tab", f)); s = s.fuse(f)
    # vents: bottom (inlet) and top (outlet) walls, slots along the depth, above the board plane
    n = int((L - 40) // SLOT_P)
    for i in range(n):
        x = 20 + i * SLOT_P
        for z in (0, H - T):
            s = s.cut(box(x, YT + 4, z, SLOT_W, SLOT_L, T))
    # snap windows for the cover hooks (long walls, near the front edge)
    for xc in (60, L / 2, L - 60):
        for z in (0, H - T):
            s = s.cut(box(xc - 5, D - T - 6, z, 10, 3, T))
    # TS-35 DIN clips on the back (2x), simplified hook profile: 35 mm rail + 0.5 mm play
    for xc in (L * 0.25, L * 0.75):
        zc = H / 2
        clip = box(xc - 12, -7.5, zc - 26, 24, 7.5, 52)
        clip = clip.cut(box(xc - 13, -7.5, zc - 17.75, 26, 6.0, 35.5))      # rail channel (7.5 x 35 rail, 1 mm flange)
        clip = clip.fuse(box(xc - 12, -9.0, zc - 17.75 - 3, 24, 1.5, 3)).fuse(box(xc - 12, -9.0, zc + 17.75, 24, 1.5, 3))
        s = s.fuse(clip)
    return s.removeSplitter(), feats


def cover(windows):
    s = box(0, D - T, 0, L, T, H)
    lip = box(T + 0.2, D - T - 6, T + 0.2, L - 2 * T - 0.4, 6, H - 2 * T - 0.4)
    lip = lip.cut(box(T + 1.7, D - T - 6, T + 1.7, L - 2 * T - 3.4, 6, H - 2 * T - 3.4))
    s = s.fuse(lip)
    for xc in (60, L / 2, L - 60):                                     # snap hooks
        for z, dz in ((T + 0.2 - 1.0, 1.0), (H - T - 0.2, 1.0)):
            s = s.fuse(box(xc - 4.5, D - T - 5.5, z, 9, 2.5, dz))
    holes = []
    for name, (x0, z0, x1, z1) in windows.items():
        if name == "RV1":
            c = Part.makeCylinder(3.5, T + 2, V((x0 + x1) / 2, D - T - 1, (z0 + z1) / 2), V(0, 1, 0))
        else:
            c = box(x0, D - T - 1, z0, x1 - x0, T + 2, z1 - z0)
        holes.append(c); s = s.cut(c)
    # front vents over the power stages: slots along Z, skipped where they would meet a window (+4 mm)
    for i in range(int((L - 30) // SLOT_P)):
        x = 15 + i * SLOT_P
        for z0 in (15, 65):
            sl = (x, z0, x + SLOT_W, z0 + 40)
            if any(not (sl[2] < w[0] - 4 or sl[0] > w[2] + 4 or sl[3] < w[1] - 4 or sl[1] > w[3] + 4) for w in windows.values()):
                continue
            s = s.cut(box(x, D - T - 1, z0, SLOT_W, T + 2, 40))
    return s.removeSplitter()


def main():
    rep = []
    fp = json.load(open(os.path.join(HERE, "fp_positions.json")))   # written by dump_fp.py (KiCad python)
    win = {}
    for r in ("J1", "J2", "J3", "RV1"):
        x, y, w, h = fp[r]
        m = 6.0 if r != "RV1" else 0.0
        X, Z = kb(x, y)
        win[r] = (max(X - m, T + 1.5), max(Z - m, T + 1.5), min(X + w + m, L - T - 1.5), min(Z + h + m, H - T - 1.5))   # keep a frame
        if r == "RV1":
            win[r] = (X, Z, X + w, Z + h)
    b, feats = base()
    c = cover(win)
    doc = App.newDocument("SDR240_enclosure_v2")
    doc.addObject("Part::Feature", "Base").Shape = b
    doc.addObject("Part::Feature", "Cover").Shape = c
    # ---- board STEP from KiCad: board in XY, y up (= -y KiCad), components +Z -> housing (X, Y=depth, Z)
    brd = Part.Shape(); brd.read(os.path.join(PRJ, "SDR240.step"))
    brd.rotate(V(0, 0, 0), V(1, 0, 0), -90)         # (x, y, z) -> (x, z, -y): KiCad y -> housing Z
    pcb = max(brd.Solids, key=lambda s: s.BoundBox.XLength * s.BoundBox.ZLength)   # the board itself
    pb = pcb.BoundBox
    brd.translate(V(X0 - pb.XMin, YB - pb.YMin, Z0 - pb.ZMin))    # board corner -> housing board origin
    bb = brd.BoundBox
    pb = max(brd.Solids, key=lambda s: s.BoundBox.XLength * s.BoundBox.ZLength).BoundBox
    rep.append(f"board solid: {pb.XLength:.1f} x {pb.ZLength:.1f} x {pb.YLength:.2f} mm at X {pb.XMin:.1f}, Z {pb.ZMin:.1f}, Y {pb.YMin:.1f}")
    rep.append(f"board STEP placed: X {bb.XMin:.1f}..{bb.XMax:.1f}  Y(depth) {bb.YMin:.1f}..{bb.YMax:.1f}  Z {bb.ZMin:.1f}..{bb.ZMax:.1f}")
    doc.addObject("Part::Feature", "PCB_assembly").Shape = brd
    # ---- placeholder volumes [D]: heights from typical catalogue parts of the chosen sizes
    ph = {"T1": 38, "L2": 28, "L1": 18, "T2": 16, "LCM1": 28, "L3": 12}
    phs = []
    for r, hh in ph.items():
        x, y, w, h = fp[r]; X, Z = kb(x, y)
        phs.append((r, box(X, YT, Z, w, hh, h)))
    x, y, _, _ = fp["Q1"]; x2, y2, w2, h2 = fp["D1"]
    X, Z = kb(x - 1, y - 8); phs.append(("HS1 (Q1+D1 heatsink, 40 mm)", box(X, YT, Z, (x2 + w2 + 1) - (x - 1), 40, 8)))
    for r in ("Q2", "Q3", "D3", "D4"):
        x, y, w, h = fp[r]; X, Z = kb(x, y)
        phs.append((f"{r} clip heatsink (15 mm)", box(X, YT, Z, w, 15, h)))
    for r, s in phs:
        o = doc.addObject("Part::Feature", "PH_" + r.split()[0]); o.Shape = s
    # ---- checks
    inner = (T, L - T, T, D - T - 6, T, H - T)       # X, Y (to the cover lip), Z
    tall = max([s.BoundBox.YMax for _, s in phs] + [bb.YMax])
    rep.append(f"housing outer L x H x D = {L:.1f} x {H:.1f} x {D:.1f} mm (+7.5 mm DIN clips); walls {T} mm")
    rep.append(f"board bottom at {YB:.1f} mm from the back; tallest part top {tall:.1f} mm; cover inner face {D - T:.1f} mm "
               f"-> clearance {D - T - tall:.1f} mm (lip zone starts {D - T - 6:.1f} mm, only at the walls)")
    inside = bb.XMin >= T and bb.XMax <= L - T and bb.ZMin >= T and bb.ZMax <= H - T
    low = [s.BoundBox for s in brd.Solids if s.BoundBox.YMin < YB - 2.5]
    rep.append(f"board + modelled parts inside the cavity (X, Z, above the board): {'YES' if inside else 'NO'}")
    rep.append(f"under-board space {UNDER:.1f} mm; KiCad 3D models with UNTRIMMED leads deeper than 2.5 mm: {len(low)} "
               "(" + "; ".join(f"X {b_.XMin - X0:.0f}..{b_.XMax - X0:.0f} / Z {b_.ZMin - Z0:.0f}..{b_.ZMax - Z0:.0f}: {YB - b_.YMin:.1f} mm"
                               for b_ in low) + ") -> assembly note: trim THT leads to <= 2.5 mm (Q1, D1, BR1, RV1)")
    solids = brd.Solids + [s for _, s in phs]
    hits = []
    for name, f in feats + [("cover", c)]:
        fb = f.BoundBox
        for s in solids:
            if s.BoundBox.intersect(fb):
                v = s.common(f).Volume
                if v > 1e-3:
                    hits.append((name, round(v, 3), s.BoundBox))
    # board-on-ledge contact is by design (zero-thickness touch); report real overlaps only
    rep.append(f"interference check (solids vs ledges, tabs, cover): {len(hits)} overlaps" +
               ("" if not hits else ": " + "; ".join(f"{n} {v} mm3 at X {b_.XMin:.0f} Z {b_.ZMin:.0f}" for n, v, b_ in hits[:10])))
    nb = int((L - 40) // SLOT_P)
    rep.append(f"vent area: bottom {nb * SLOT_W * SLOT_L:.0f} mm2, top {nb * SLOT_W * SLOT_L:.0f} mm2 (slots {SLOT_W} x {SLOT_L} mm)")
    rep.append("terminal windows (housing X/Z, mm): " + "; ".join(f"{k} {v[0]:.0f}-{v[2]:.0f} / {v[1]:.0f}-{v[3]:.0f}" for k, v in win.items()))
    doc.recompute()
    doc.saveAs(os.path.join(HERE, "SDR240_enclosure_v2.FCStd"))
    b.exportStep(os.path.join(HERE, "SDR240_enclosure_v2_base.step"))
    c.exportStep(os.path.join(HERE, "SDR240_enclosure_v2_cover.step"))
    Part.makeCompound([b, c, brd] + [s for _, s in phs]).exportStep(os.path.join(HERE, "SDR240_assembly_v2.step"))
    # ---- projections for the drawing (visible sharp + outline edges), polylines in mm
    os.makedirs(os.path.join(HERE, "views"), exist_ok=True)
    asm_open = Part.makeCompound([b, brd] + [s for _, s in phs])
    asm_closed = Part.makeCompound([b, c])
    views = {"front_open": (asm_open, V(0, 1, 0)), "front_closed": (asm_closed, V(0, 1, 0)),
             "top": (asm_closed, V(0, 0, 1)), "side": (asm_closed, V(1, 0, 0)),
             "iso_open": (Part.makeCompound([b, brd] + [s for _, s in phs]), V(1, 1, 1)),
             "iso_closed": (asm_closed, V(1, 1, 1))}
    for k, (shp, d) in views.items():
        r = TechDraw.projectEx(shp, d)
        polys = []
        for grp in (r[0], r[1], r[3]):
            for e in grp.Edges:
                try:
                    pts = e.discretize(Deflection=0.15)
                except Exception:
                    continue
                polys.append([(round(p.x, 2), round(p.y, 2)) for p in pts])
        json.dump(polys, open(os.path.join(HERE, "views", k + ".json"), "w"))
        rep.append(f"view {k}: {len(polys)} polylines")
    json.dump({"L": L, "H": H, "D": D, "T": T, "YB": YB, "win": win, "clips": 7.5}, open(os.path.join(HERE, "views", "dims.json"), "w"))
    open(os.path.join(HERE, "enclosure_v2_report.txt"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep))


main()
