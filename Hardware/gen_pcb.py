"""gen_pcb.py - build the SDR-240 PCB from parts.py with the KiCad pcbnew API (academic layout).

Run with KiCad's Python:  "<KiCad>/bin/python.exe" -I gen_pcb.py <kicad_share_footprints_dir>
Steps: load footprints -> assign nets -> classify every net PRIMARY / SECONDARY (flood fill from SGND,
not crossing the isolation parts T1, T2, U3, U5, U12, CYISO*) -> place by stage in clusters
(primary zone | isolation barrier column | secondary zone) -> board outline -> copper keep-out along the
barrier -> save SDR240.kicad_pcb and export SDR240.dsn for Freerouting.
Net classes are written into SDR240.kicad_pro (netclass patterns), so the DRC uses them.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parts  # noqa: E402
import pcbnew  # noqa: E402

PRJ = os.path.join(HERE, "KiCad", "SDR240")
BOARD = os.path.join(PRJ, "SDR240.kicad_pcb")
CUSTOM = os.path.join(PRJ, "SDR240.pretty")
FPDIR = sys.argv[1]

BARRIER = {"T1", "T2", "U3", "U5", "U12"}
H_BOARD = 110.0          # usable placement height, mm
GAP_SMD, GAP_THT = 1.0, 2.0
KEEPOUT = 5.0            # copper keep-out width along the barrier, mm (pads of the optos sit just outside)
MARGIN = 4.0

PRIMARY_ORDER = ["1_Input", "2_PFC", "3_LLC_Primary", "6_Aux_Supply"]
SECONDARY_ORDER = ["4_LLC_Secondary", "5_Protection", "6_Aux_Supply"]

# ---------------- net classes (IPC-2221B; conformal coating assumed for HV spacing, academic values) ----------------
HV = ["AC_L", "L", "N", "L1", "N1", "L2", "XD", "VRECT", "BUS", "PFC_SW", "A", "P"]  # HV nets on large THT pads only
# SW, TAUX_P, VBOOT, HVG sit on 1.27 mm IC pins (L6599A 14-16, TNY 5): spacing set by the IC pin-out (NC pins), not by class
OUTP = ["OUT1", "OUT", "RTNS", "S1", "S2"]
CLASSES = [
    # name, clearance, track, via_d, via_drill
    ("Default", 0.25, 0.3, 0.8, 0.4),
    ("HV_400V", 1.0, 1.5, 1.2, 0.6),   # IPC-2221B B4 (coated) 301-500 V = 0.8 mm; B2 uncoated 2.5 mm not met by TO-220/TO-263/1206 pins
    ("OUT_10A", 0.4, 2.5, 1.2, 0.6),   # 10 A, 2 oz external copper, ~20 C rise (IPC-2221)
    ("GND_SEC", 0.25, 0.6, 0.8, 0.4),
    ("GND_PRI", 0.25, 0.6, 0.8, 0.4),
]


def mm(v):
    return pcbnew.FromMM(v)


def classify():
    """Return the set of secondary-side nets (flood fill from SGND through non-barrier parts)."""
    sec, todo = {"SGND"}, ["SGND"]
    by_net = {}
    for p in parts.P:
        if p["ref"] in BARRIER or p["ref"].startswith("CYISO"):
            continue
        for n in set(p["pins"].values()):
            by_net.setdefault(n, []).append(p)
    while todo:
        n = todo.pop()
        for p in by_net.get(n, []):
            for m in set(p["pins"].values()):
                if m not in sec:
                    sec.add(m)
                    todo.append(m)
    return sec


def load(fpid):
    lib, name = fpid.split(":", 1)
    path = CUSTOM if lib == "SDR240" else os.path.join(FPDIR, lib + ".pretty")
    f = pcbnew.FootprintLoad(path, name)
    if f is None:
        raise SystemExit(f"footprint not found: {fpid}")
    return f


def bbox(f):
    """Courtyard-ish bounding box size and offset of the footprint origin, mm (rotation applied)."""
    try:
        b = f.GetBoundingBox(False, False)
    except TypeError:
        b = f.GetBoundingBox(False)
    pos = f.GetPosition()
    return (pcbnew.ToMM(b.GetWidth()), pcbnew.ToMM(b.GetHeight()),
            pcbnew.ToMM(pos.x - b.GetX()), pcbnew.ToMM(pos.y - b.GetY()))


def pack(items, width):
    """Shelf packing; items = [(fp, w, h, ox, oy, gap)]. Returns placements [(fp, x, y)] and (W, H)."""
    items = sorted(items, key=lambda t: -t[2])
    x = y = shelf = 0.0
    out, wmax = [], 0.0
    for f, w, h, ox, oy, g in items:
        if x > 0 and x + w > width:
            x, y, shelf = 0.0, y + shelf, 0.0
        out.append((f, x + ox, y + oy))
        x += w + g
        wmax = max(wmax, x)
        shelf = max(shelf, h + g)
    return out, (wmax, y + shelf)


def main():
    write_netclasses()               # before NewBoard, so the board (and the DSN) picks up the classes
    board = pcbnew.NewBoard(BOARD)
    sec = classify()
    nets = {}

    def net(name):
        if name not in nets:
            ni = pcbnew.NETINFO_ITEM(board, name)
            board.Add(ni)
            nets[name] = ni
        return nets[name]

    fps = {}
    for p in parts.P:
        f = load(p["fp"])
        f.SetReference(p["ref"])
        f.SetValue(p["value"])
        board.Add(f)
        for pad in f.Pads():
            n = p["pins"].get(int(pad.GetNumber())) if pad.GetNumber().isdigit() else None
            if n:
                pad.SetNet(net(n))
        if p["ref"] in BARRIER or p["ref"].startswith("CYISO"):
            # primary pads to the left of the barrier, secondary to the right
            xs = [(pcbnew.ToMM(pd.GetPosition().x), pd.GetNetname() in sec) for pd in f.Pads() if pd.GetNetname()]
            xp = [x for x, s in xs if not s]
            xsec = [x for x, s in xs if s]
            if xp and xsec and sum(xp) / len(xp) > sum(xsec) / len(xsec):
                f.SetOrientationDegrees(180)
        fps[p["ref"]] = (p, f)

    def side(p):
        if p["ref"] in BARRIER or p["ref"].startswith("CYISO"):
            return "barrier"
        return "sec" if any(n in sec for n in p["pins"].values()) else "pri"

    # ---- clusters = (sheet, block) per side ----
    def clusters(order, sd):
        cl = []
        for sh in order:
            blocks = []
            for p, f in fps.values():
                if p["sheet"] == sh and side(p) == sd and p["block"] not in blocks:
                    blocks.append(p["block"])
            for b in blocks:
                items = []
                for p, f in fps.values():
                    if p["sheet"] == sh and p["block"] == b and side(p) == sd:
                        w, h, ox, oy = bbox(f)
                        smd = all(pd.GetAttribute() == pcbnew.PAD_ATTRIB_SMD for pd in f.Pads())
                        g = GAP_SMD if smd else GAP_THT
                        items.append((f, w, h, ox, oy, g))
                if items:
                    width = max(40.0, max(i[1] for i in items) + 1)
                    pl, size = pack(items, width)
                    cl.append((f"{sh}/{b}", pl, size))
        return cl

    def place_zone(cl, x0):
        """Clusters stacked in columns of height H_BOARD; returns right edge."""
        # columns; inside a column, small clusters share a row (shelf) when they fit the column width
        x, colw = x0, 0.0
        ry, rx, rowh = MARGIN, 0.0, 0.0        # current row top, x used in row, row height
        for name, pl, (w, h) in cl:
            if colw and rx > 0 and rx + w <= colw:
                cx, cy = x + rx, ry                       # beside the previous cluster in this row
            else:
                ny = ry + rowh + (3.0 if rowh else 0.0)
                if colw and ny + h <= H_BOARD and w <= max(colw, 45.0):
                    ry, rx, rowh = ny, 0.0, 0.0           # new row in the same column
                    colw = max(colw, w)
                else:
                    x = x + colw + 3.0 if colw else x     # new column
                    colw, ry, rx, rowh = max(w, 40.0), MARGIN, 0.0, 0.0
                cx, cy = x, ry
            for f, px, py in pl:
                f.SetPosition(pcbnew.VECTOR2I(mm(cx + px), mm(cy + py)))
            print(f"  {name:38s} at ({cx:6.1f},{cy:6.1f}) {w:5.1f}x{h:5.1f}")
            rx = cx - x + w + 3.0
            rowh = max(rowh, h)
        return x + colw

    print("PRIMARY")
    xr = place_zone(clusters(PRIMARY_ORDER, "pri"), MARGIN)
    # barrier column
    bar = [(p, f) for p, f in fps.values() if side(p) == "barrier"]
    bw = max(bbox(f)[0] for _, f in bar)
    xb = xr + 3.0 + bw / 2          # barrier centre line
    y = MARGIN
    print(f"BARRIER at x = {xb:.1f}")
    for p, f in sorted(bar, key=lambda t: -bbox(t[1])[1]):
        w, h, ox, oy = bbox(f)
        cx = pcbnew.ToMM(f.GetPosition().x) - (ox - w / 2)  # origin offset so the bbox centre lands on xb
        f.SetPosition(pcbnew.VECTOR2I(mm(xb + (ox - w / 2)), mm(y + oy)))
        print(f"  {p['ref']:6s} y={y:6.1f}  {w:4.1f}x{h:4.1f}")
        y += h + 3.0
    hb = y
    print("SECONDARY")
    xs = place_zone(clusters(SECONDARY_ORDER, "sec"), xb + bw / 2 + 3.0)
    W = xs + MARGIN
    H = max(H_BOARD, hb) + MARGIN

    # board outline
    edge = pcbnew.PCB_SHAPE(board)
    edge.SetShape(pcbnew.SHAPE_T_RECT)
    edge.SetStart(pcbnew.VECTOR2I(0, 0))
    edge.SetEnd(pcbnew.VECTOR2I(mm(W), mm(H)))
    edge.SetLayer(pcbnew.Edge_Cuts)
    edge.SetWidth(mm(0.1))
    board.Add(edge)

    # copper keep-out along the barrier, interrupted nowhere: isolation parts bridge it with their bodies only
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(True)
    getattr(z, "SetDoNotAllowZoneFills", getattr(z, "SetDoNotAllowCopperPour", None))(True)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ls.AddLayer(pcbnew.B_Cu)
    z.SetLayerSet(ls)
    z.SetZoneName("ISOLATION_BARRIER")
    o = z.Outline()
    o.NewOutline()
    for px, py in [(xb - KEEPOUT / 2, 0), (xb + KEEPOUT / 2, 0), (xb + KEEPOUT / 2, H), (xb - KEEPOUT / 2, H)]:
        o.Append(mm(px), mm(py))
    board.Add(z)

    # title / notes on User.Comments
    t = pcbnew.PCB_TEXT(board)
    t.SetText("SDR240 academic replication - NOT a production layout. Isolation barrier: dashed keep-out.")
    t.SetPosition(pcbnew.VECTOR2I(mm(2), mm(H + 4)))
    t.SetLayer(pcbnew.Cmts_User)
    board.Add(t)

    pcbnew.SaveBoard(BOARD, board)
    dsn = os.path.join(PRJ, "SDR240.dsn")
    ok = pcbnew.ExportSpecctraDSN(board, dsn)
    print(f"board {W:.1f} x {H:.1f} mm, {len(fps)} footprints, {len(nets)} nets, "
          f"secondary nets {len(sec)}; DSN export {ok}")
    with open(os.path.join(PRJ, "pcb_summary.json"), "w") as f:
        json.dump({"W_mm": round(W, 1), "H_mm": round(H, 1), "barrier_x_mm": round(xb, 1),
                   "secondary_nets": sorted(sec)}, f, indent=1)


def write_netclasses():
    pro = os.path.join(PRJ, "SDR240.kicad_pro")
    d = json.load(open(pro)) if os.path.exists(pro) else {}
    cls = []
    for name, clr, tw, vd, vdr in CLASSES:
        cls.append({"name": name, "clearance": clr, "track_width": tw, "via_diameter": vd, "via_drill": vdr,
                    "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25,
                    "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2, "line_style": 0, "wire_width": 6,
                    "bus_width": 12, "pcb_color": "rgba(0, 0, 0, 0.000)",
                    "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647 if name == "Default" else 1})
    pats = [{"netclass": "HV_400V", "pattern": n} for n in HV]
    pats += [{"netclass": "OUT_10A", "pattern": n} for n in OUTP]
    pats += [{"netclass": "GND_SEC", "pattern": "SGND"}, {"netclass": "GND_PRI", "pattern": "PGND"},
             {"netclass": "GND_PRI", "pattern": "RTN"}]
    d.setdefault("meta", {"filename": "SDR240.kicad_pro", "version": 1})
    d["net_settings"] = {"classes": cls, "meta": {"version": 3}, "net_colors": None,
                         "netclass_assignments": None, "netclass_patterns": pats}
    json.dump(d, open(pro, "w"), indent=2)


if __name__ == "__main__":
    main()
