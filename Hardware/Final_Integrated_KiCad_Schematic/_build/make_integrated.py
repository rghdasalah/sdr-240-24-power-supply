"""make_integrated.py - build the single-sheet, physically wired KiCad schematic of the final SDR-240-24 hardware.

Inputs (read only): the original final design Hardware/KiCad/SDR240 (netlist exported by kicad-cli from a private
copy, embedded library symbols and instance properties of the six original sheets).
Placement is hand-made in placement.py; every net except the two ground nets (PGND, SGND - drawn with ground symbols)
is drawn as real KiCad wires by router.py. Output: ../SDR240_Integrated.kicad_sch (+ project / library files).
Run with:  py -3.14 -I make_integrated.py
"""
import os, re, sys, json, uuid, shutil, collections, time, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import orig_design as od
import router as rt
import placement as pl

OUT = os.path.abspath(os.path.join(HERE, ".."))
NAME = "SDR240_Integrated"
G = 2.54
GND_NETS = {"PGND": "SDR240_Power:PGND", "SGND": "SDR240_Power:SGND"}
_useq = iter(range(10 ** 9))


def U():
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "sdr240-integrated/" + str(next(_useq))))


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def mm(v):
    return f"{v * G:.2f}"


# ====================================================================== symbol geometry
def sym_geom(sx):
    pins = {}
    for m in re.finditer(r'\(pin (\w+) \w+ \(at ([-\d.]+) ([-\d.]+) (\d+)\) \(length ([-\d.]+)\).*?\(number "([^"]+)"', sx):
        typ, x, y, a, ln, num = m.groups()
        pins[num] = (float(x), float(y), int(a), float(ln))
    pts = []
    for m in re.finditer(r'\(rectangle \(start ([-\d.]+) ([-\d.]+)\) \(end ([-\d.]+) ([-\d.]+)\)', sx):
        x0, y0, x1, y1 = map(float, m.groups()); pts += [(x0, y0), (x1, y1)]
    for m in re.finditer(r'\(xy ([-\d.]+) ([-\d.]+)\)', sx):
        pts.append(tuple(map(float, m.groups())))
    for m in re.finditer(r'\((?:start|mid|end) ([-\d.]+) ([-\d.]+)\)', sx):
        pts.append(tuple(map(float, m.groups())))
    for m in re.finditer(r'\(circle \(center ([-\d.]+) ([-\d.]+)\) \(radius ([-\d.]+)\)', sx):
        cx, cy, r = map(float, m.groups()); pts += [(cx - r, cy - r), (cx + r, cy + r)]
    titles = []
    for m in re.finditer(r'\(text "([^"]*)" \(at ([-\d.]+) ([-\d.]+) \d+\)', sx):
        t, x, y = m.groups(); w = len(t) * 1.15 / 2
        pts += [(float(x) - w, float(y) - 0.8), (float(x) + w, float(y) + 0.8)]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return pins, (min(xs), min(ys), max(xs), max(ys))


def tf(x, y, rot, mir):
    """symbol coords (y up) -> screen offset (y down) for KiCad (at .. rot) (mirror y)."""
    x, y = x, -y
    if rot == 90:
        x, y = y, -x
    elif rot == 180:
        x, y = -x, -y
    elif rot == 270:
        x, y = -y, x
    if mir:
        x = -x
    return x, y


def vec(a):   # pin angle (symbol coords) -> unit vector from pin end toward body, symbol coords
    return {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[a]


DIRS = {(1, 0): 0, (-1, 0): 1, (0, 1): 2, (0, -1): 3}


def tw(n):
    return len(n) * 1.18   # text width mm at 1.27 mm font (KiCad stroke font, generous)


# ====================================================================== main build
def build(log=print):
    t0 = time.time()
    xml = od.export_netlist(os.path.join(od.ORIG, "SDR240.kicad_sch"), os.path.join(HERE, "ref_original_netlist.xml"))
    comps, nets = od.read_netlist(xml)
    libs = od.lib_symbols()
    props = od.instance_props()
    geom = {k: sym_geom(v) for k, v in libs.items()}
    missing = set(comps) - set(pl.PLACE)
    extra = set(pl.PLACE) - set(comps)
    if missing or extra:
        raise SystemExit(f"placement mismatch: missing {sorted(missing)} extra {sorted(extra)}")

    W, H = pl.SHEET_W, pl.SHEET_H
    grid = rt.Grid(W, H)
    grid.barx = pl.BARRIER_X

    # pin -> net
    pinnet = {}
    netid, netname = {}, []
    for name, nodes in nets.items():
        base = name.split("/")[-1]
        if base.startswith("unconnected-"):
            base = None
        for r_, p_ in nodes:
            pinnet[(r_, p_)] = base
        if base is not None and base not in netid:
            netid[base] = len(netname); netname.append(base)

    # ---------------------------------------------------------------- place symbols
    inst, texts_block = [], []
    pinpos = {}              # (ref, pin) -> (gx, gy, outward dir)
    for ref in sorted(comps):
        P = pl.PLACE[ref]
        cx, cy, rot, mir = P[0], P[1], P[2] if len(P) > 2 else 0, P[3] if len(P) > 3 else False
        tmode = P[4] if len(P) > 4 else None
        lib_id = props[ref]["_lib_id"]
        pins, bb = geom[lib_id]
        # snap centre so that every pin lands on the 2.54 grid
        px0, py0 = tf(*pins[sorted(pins)[0]][:2], rot, mir)
        cxm = round((cx * G + px0) / G) * G - px0
        cym = round((cy * G + py0) / G) * G - py0
        for num, (x, y, a, ln) in pins.items():
            ox, oy = tf(x, y, rot, mir)
            gx, gy = (cxm + ox) / G, (cym + oy) / G
            if abs(gx - round(gx)) > 1e-6 or abs(gy - round(gy)) > 1e-6:
                raise SystemExit(f"{ref} pin {num} off grid")
            bx, by = tf(*vec(a), rot, mir)
            outd = DIRS[(-int(round(bx)), -int(round(by)))]
            pinpos[(ref, num)] = (int(round(gx)), int(round(gy)), outd)
            # pin line nodes (between end point and body) are blocked
            for k in range(1, int(round(ln / G)) + 1):
                grid.blk[grid.c(int(round(gx + bx * k)), int(round(gy + by * k)))] = 1
        # body bbox
        corners = [tf(bb[0], bb[1], rot, mir), tf(bb[2], bb[3], rot, mir)]
        x0 = (cxm + min(c[0] for c in corners)) / G; x1 = (cxm + max(c[0] for c in corners)) / G
        y0 = (cym + min(c[1] for c in corners)) / G; y1 = (cym + max(c[1] for c in corners)) / G
        import math
        grid.block_rect(math.ceil(x0 - 0.3), math.ceil(y0 - 0.3), math.floor(x1 + 0.3), math.floor(y1 + 0.3))
        # fields
        refs_t, val_t = ref, comps[ref]["value"]
        two = len(pins) <= 3 and lib_id.split(":")[1] in ("R", "C", "CP", "L", "D", "DZ_SOT23", "D_TO220", "Fuse",
                                                          "Thermistor", "Switch", "Trim")
        horiz = rot in (90, 270)
        if tmode is None:
            tmode = ("A" if horiz else "R") if two else "B"
        X0, X1, Y0, Y1 = x0 * G, x1 * G, y0 * G, y1 * G
        if tmode == "R":
            xl = X1 + 1.3
            fr = (xl + tw(refs_t) / 2, cym - 1.0); fv = (xl + tw(val_t) / 2, cym + 1.0)
        elif tmode == "L":
            xr = X0 - 1.3
            fr = (xr - tw(refs_t) / 2, cym - 1.0); fv = (xr - tw(val_t) / 2, cym + 1.0)
        elif tmode == "A":
            fr = (cxm, Y0 - 1.3); fv = (cxm, Y1 + 1.3)
        elif tmode == "B":
            fr = (cxm, Y1 + 1.6); fv = (cxm, Y1 + 3.3)
        elif tmode == "T":
            fr = (cxm, Y0 - 3.6); fv = (cxm, Y0 - 1.9)
        elif tmode in ("BW", "AW"):          # below / above-below, kept west of the isolation barrier line
            xr = (pl.BARRIER_X + 0.5) * G - 1.4
            yr, yv = ((Y1 + 1.6, Y1 + 3.3) if tmode == "BW" else (Y0 - 1.3, Y1 + 1.3))
            fr = (xr - tw(refs_t) / 2, yr); fv = (xr - tw(val_t) / 2, yv)
        else:
            raise SystemExit("bad text mode " + tmode)
        for (tx, ty), t in ((fr, refs_t), (fv, val_t)):
            w = tw(t) / 2
            grid.block_rect(math.ceil((tx - w - 1.0) / G), math.ceil((ty - 1.4) / G),
                            math.floor((tx + w + 1.0) / G), math.floor((ty + 1.4) / G))
        inst.append(dict(ref=ref, lib_id=lib_id, x=cxm, y=cym, rot=rot, mir=mir, fr=fr, fv=fv,
                         fang=90 if horiz else 0, pins=sorted(pins)))
    # pins into grid (after blocking, pins override)
    for (ref, num), (gx, gy, d) in pinpos.items():
        c = grid.c(gx, gy)
        if c in grid.pin:
            raise SystemExit(f"pin collision at {gx},{gy}: {ref}.{num} and {grid.pin[c]}")
        n = pinnet.get((ref, num))
        nid = netid[n] if n is not None else -2
        grid.pin[c] = (nid, d, f"{ref}.{num}")
        grid.blk[c] = 0
        grid.full[c] = nid
    for (ref, num), (gx, gy, d) in pinpos.items():   # reserve stubs
        n = pinnet.get((ref, num))
        if n is None:
            continue
        s = grid.c(gx + rt.DX[d], gy + rt.DY[d])
        if s in grid.pin or grid.blk[s] or (grid.full[s] not in (-1, netid[n])):
            raise SystemExit(f"stub of {ref}.{num} blocked at {gx + rt.DX[d]},{gy + rt.DY[d]}")
        grid.full[s] = netid[n]
        grid.stub[s] = grid.c(gx, gy)

    # ---------------------------------------------------------------- static graphics (frames, notes, legend)
    for (title, x0, y0, x1, y1) in pl.SECTIONS:
        grid.block_rect(x0 + 1, y0 + 1, x0 + 2 + int(len(title) * 1.9 / G) + 1, y0 + 3)
    for (x0, y0, x1, y1) in pl.KEEPOUT:
        grid.block_rect(x0, y0, x1, y1)
    grid.make_near()

    # ---------------------------------------------------------------- ground symbols
    gsyms = []           # (net, gx, gy, rot)
    gnd_pins = [(k, v) for k, v in pinpos.items() if pinnet.get(k) in GND_NETS]
    gnd_pins.sort(key=lambda kv: (kv[1][0], kv[1][1]))
    failed_g = []
    gends = set()
    for (ref, num), (gx, gy, d) in gnd_pins:
        nname = pinnet[(ref, num)]
        nid = netid[nname]
        pc = grid.c(gx, gy)

        mystub = grid.c(gx + rt.DX[d], gy + rt.DY[d])

        def near_foreign_stub(cc):
            for e in range(4):
                n = cc + grid.step[e]
                if (n in grid.stub and n != mystub) or (n in grid.pin and n != pc):
                    return True
            return (cc in grid.stub and cc != mystub)

        def fp_ok(c, dy):
            x, y = grid.xy(c)
            if c != mystub and near_foreign_stub(c):
                return False
            for xx in (x - 1, x, x + 1):
                cc = grid.c(xx, y + dy)
                if grid.blk[cc] or cc in grid.pin or grid.full[cc] != -1 or grid.oh[cc] != -1 or grid.ov[cc] != -1:
                    return False
                if near_foreign_stub(cc):
                    return False
            return True

        def free_node(c):
            return c not in grid.pin and not grid.blk[c] and grid.full[c] in (-1, nid) and grid.oh[c] == -1 \
                and grid.ov[c] == -1 and c not in grid.deg.get(nid, {})

        joinpt = {}

        def goal_join(c, dd):
            if not free_node(c):
                return False
            for e in range(4):
                n = c + grid.step[e]
                if n in grid.deg.get(nid, {}) and n not in gends and grid.branchable(n, nid) \
                        and (e == dd or grid.can_bend(c, dd, nid)):
                    joinpt[c] = n
                    return True
            return False

        res = None
        for kind, want_rot, dy, dirw, mc in (("sym", 0, 1, 2, 12), ("join", None, 0, 0, 12), ("sym", 180, -1, 3, 16),
                                              ("sym", 0, 1, 2, 30)):
            if kind == "sym":
                def goal(c, dd, dy=dy, dirw=dirw):
                    return dd == dirw and free_node(c) and fp_ok(c, dy)
            else:
                goal = goal_join
            old = rt.CROSS; rt.CROSS = 1e6
            path = grid.search(nid, [(pc, [d], 0.0)], {}, goal_fn=goal, maxcost=mc)
            rt.CROSS = old
            if path:
                res = (kind, path, want_rot, dy); break
        if res is None:
            failed_g.append(f"{ref}.{num}")
            continue
        kind, path, rot, dy = res
        if kind == "join":
            path = path + [joinpt[path[-1]]]
            grid.commit(nid, path)
            continue
        grid.commit(nid, path)
        end = path[-1]; ex, ey = grid.xy(end)
        grid.full[end] = nid
        gends.add(end)
        for xx in (ex - 1, ex, ex + 1):
            grid.blk[grid.c(xx, ey + dy)] = 1
        gsyms.append((nname, ex, ey, rot))
    if failed_g:
        raise SystemExit("ground placement failed: " + ", ".join(failed_g))
    grid.make_near()
    log(f"ground symbols: {len(gsyms)}  ({time.time() - t0:.1f} s)")

    # ---------------------------------------------------------------- signal nets
    sig = collections.defaultdict(list)
    for (ref, num), (gx, gy, d) in pinpos.items():
        n = pinnet.get((ref, num))
        if n is not None and n not in GND_NETS:
            sig[n].append((gx, gy, d, f"{ref}.{num}"))

    def hpwl(n):
        xs = [p[0] for p in sig[n]]; ys = [p[1] for p in sig[n]]
        return (max(xs) - min(xs)) + (max(ys) - min(ys))

    order = sorted(sig, key=lambda n: (pl.PRIORITY.get(n, 0), hpwl(n)))
    base = grid.snapshot()
    best = None
    for attempt in range(6):
        grid.restore(base)
        fails = []
        for n in order:
            nid = netid[n]
            pins_ = sorted(sig[n], key=lambda p: (p[0], p[1]))
            if len(pins_) < 2:
                continue
            p0 = pins_[0]
            tree_pin = grid.c(p0[0], p0[1])
            targets = {grid.c(p[0], p[1]): p[2] for p in pins_[1:]}
            ok = True
            first = True
            while targets:
                starts = []
                if first:
                    starts.append((tree_pin, [p0[2]], 0.0))
                else:
                    for c in list(grid.deg.get(nid, {})):
                        if grid.branchable(c, nid):
                            dirs = [e for e in range(4)
                                    if (min(c, c + grid.step[e]), max(c, c + grid.step[e])) not in grid.edges[nid]]
                            starts.append((c, dirs, rt.JUNC if grid.deg[nid][c] >= 2 else 0.0))
                path = grid.search(nid, starts, targets)
                if path is None:
                    ok = False
                    fails.append((n, [p[3] for p in pins_ if grid.c(p[0], p[1]) in targets]))
                    break
                grid.commit(nid, path)
                del targets[path[-1]]
                first = False
        log(f"attempt {attempt}: {len(fails)} failed nets {[f[0] for f in fails]}  ({time.time() - t0:.1f} s)")
        if best is None or len(fails) < best[0]:
            best = (len(fails), grid.snapshot(), list(fails))
        if not fails:
            break
        fl = [f[0] for f in fails]
        order = fl + [n for n in order if n not in fl]
    grid.restore(best[1])
    fails = best[2]

    # ---------------------------------------------------------------- write
    write_sch(grid, inst, comps, props, libs, gsyms, pinpos, pinnet, netid, netname, fails)
    log(f"done in {time.time() - t0:.1f} s; unrouted: {fails}")
    return fails


# ====================================================================== writer
PWR_LIB = {
    "SDR240_Power:PGND": ("PGND", "(polyline (pts (xy 0 0) (xy 0 -1.27)) (stroke (width 0.254) (type default)) (fill (type none))) "
                                  "(polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none))) "
                                  "(polyline (pts (xy -0.762 -1.778) (xy 0.762 -1.778)) (stroke (width 0.254) (type default)) (fill (type none))) "
                                  "(polyline (pts (xy -0.254 -2.286) (xy 0.254 -2.286)) (stroke (width 0.254) (type default)) (fill (type none)))"),
    "SDR240_Power:SGND": ("SGND", "(polyline (pts (xy 0 0) (xy 0 -1.27)) (stroke (width 0.254) (type default)) (fill (type none))) "
                                  "(polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27)) "
                                  "(stroke (width 0.254) (type default)) (fill (type none)))"),
}


def pwr_symbol(lib_id):
    val, gfx = PWR_LIB[lib_id]
    nm = lib_id.split(":")[1]
    return (f'(symbol {q(lib_id)} (power) (pin_names (offset 0)) (exclude_from_sim no) (in_bom no) (on_board yes)\n'
            f'  (property "Reference" "#PWR" (at 0 -3.81 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'  (property "Value" {q(val)} (at 0 -3.81 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'  (property "Description" {q("ground symbol, net " + val)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'  (symbol {q(nm + "_0_1")} {gfx})\n'
            f'  (symbol {q(nm + "_1_1")} (pin power_in line (at 0 0 270) (length 0) (hide yes) (name "~" (effects (font (size 1.27 1.27)))) '
            f'(number "1" (effects (font (size 1.27 1.27))))))\n)')


FLAG_SYM = ('(symbol "SDR240_Power:PWR_FLAG" (power) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) '
            '(exclude_from_sim no) (in_bom no) (on_board yes)\n'
            '  (property "Reference" "#FLG" (at 0 1.905 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            '  (property "Value" "PWR_FLAG" (at 0 3.81 0) (effects (font (size 1.27 1.27))))\n'
            '  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            '  (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            '  (property "Description" "Special symbol for telling ERC where power comes from" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            '  (symbol "PWR_FLAG_0_0" (pin power_out line (at 0 0 90) (length 0) (name "~" (effects (font (size 1.27 1.27)))) '
            '(number "1" (effects (font (size 1.27 1.27))))))\n'
            '  (symbol "PWR_FLAG_0_1" (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) '
            '(stroke (width 0) (type default)) (fill (type none))))\n)')


def segments(edges, W, stopnodes):
    adj = collections.defaultdict(set)
    for a, b in edges:
        adj[a].add(b); adj[b].add(a)
    seen, segs = set(), []
    for a, b in edges:
        if (a, b) in seen:
            continue
        horiz = (b - a == 1)
        st = 1 if horiz else W
        # extend to both sides
        lo, hi = a, b
        while True:
            n = lo - st
            if lo in stopnodes or len(adj[lo]) != 2 or n not in adj[lo]:
                break
            lo = n
        while True:
            n = hi + st
            if hi in stopnodes or len(adj[hi]) != 2 or n not in adj[hi]:
                break
            hi = n
        c = lo
        while c != hi:
            seen.add((c, c + st)); c += st
        segs.append((lo, hi))
    return segs


def write_sch(grid, inst, comps, props, libs, gsyms, pinpos, pinnet, netid, netname, fails):
    W = grid.W
    root = str(uuid.uuid5(uuid.NAMESPACE_URL, "sdr240-integrated/root"))
    items = []
    used = sorted({i["lib_id"] for i in inst})
    # symbols
    for i in inst:
        pr = props[i["ref"]]
        mir = " (mirror y)" if i["mir"] else ""
        hid = " (hide yes)"
        fa = i["fang"]
        fields = [f'  (property "Reference" {q(i["ref"])} (at {i["fr"][0]:.2f} {i["fr"][1]:.2f} {fa}) (effects (font (size 1.27 1.27))))',
                  f'  (property "Value" {q(comps[i["ref"]]["value"])} (at {i["fv"][0]:.2f} {i["fv"][1]:.2f} {fa}) (effects (font (size 1.27 1.27))))']
        for k, v in pr.items():
            if k in ("Reference", "Value") or k.startswith("_"):
                continue
            fields.append(f'  (property {q(k)} {q(v)} (at {i["x"]:.2f} {i["y"]:.2f} 0) (effects (font (size 1.27 1.27)){hid}))')
        pins = " ".join(f'(pin {q(n)} (uuid {U()}))' for n in i["pins"])
        items.append(f'(symbol (lib_id {q(i["lib_id"])}) (at {i["x"]:.2f} {i["y"]:.2f} {i["rot"]}){mir} (unit 1) '
                     f'(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {U()})\n' + "\n".join(fields) +
                     f'\n  {pins}\n  (instances (project {q(NAME)} (path {q("/" + root)} (reference {q(i["ref"])}) (unit 1))))\n)')
    # ground symbols
    for k, (nname, gx, gy, rot) in enumerate(gsyms):
        lid = GND_NETS[nname]
        r = f"#PWR{k + 1:03d}"
        items.append(f'(symbol (lib_id {q(lid)}) (at {mm(gx)} {mm(gy)} {rot}) (unit 1) (exclude_from_sim no) (in_bom no) '
                     f'(on_board yes) (dnp no) (uuid {U()})\n'
                     f'  (property "Reference" {q(r)} (at {mm(gx)} {mm(gy + 3)} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
                     f'  (property "Value" {q(nname)} (at {mm(gx)} {mm(gy + 3)} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
                     f'  (pin "1" (uuid {U()}))\n  (instances (project {q(NAME)} (path {q("/" + root)} (reference {q(r)}) (unit 1))))\n)')
    # PWR_FLAGs + legend ground symbols
    k = len(gsyms)
    for j, (nname, (fx, fy)) in enumerate(pl.FLAGS.items()):
        lid = GND_NETS[nname]
        k += 1
        r = f"#PWR{k:03d}"
        items.append(f'(symbol (lib_id {q(lid)}) (at {mm(fx)} {mm(fy + 2)} 0) (unit 1) (exclude_from_sim no) (in_bom no) '
                     f'(on_board yes) (dnp no) (uuid {U()})\n'
                     f'  (property "Reference" {q(r)} (at {mm(fx)} {mm(fy + 5)} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
                     f'  (property "Value" {q(nname)} (at {mm(fx + 2)} {mm(fy + 3)} 0) (effects (font (size 1.27 1.27)) (justify left)))\n'
                     f'  (pin "1" (uuid {U()}))\n  (instances (project {q(NAME)} (path {q("/" + root)} (reference {q(r)}) (unit 1))))\n)')
        r = f"#FLG{j + 1:02d}"
        items.append(f'(symbol (lib_id "SDR240_Power:PWR_FLAG") (at {mm(fx)} {mm(fy)} 0) (unit 1) (exclude_from_sim no) (in_bom no) '
                     f'(on_board yes) (dnp no) (uuid {U()})\n'
                     f'  (property "Reference" {q(r)} (at {mm(fx)} {mm(fy - 2)} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
                     f'  (property "Value" "PWR_FLAG" (at {mm(fx)} {mm(fy) } 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
                     f'  (pin "1" (uuid {U()}))\n  (instances (project {q(NAME)} (path {q("/" + root)} (reference {q(r)}) (unit 1))))\n)')
        items.append(f'(wire (pts (xy {mm(fx)} {mm(fy)}) (xy {mm(fx)} {mm(fy + 2)})) (stroke (width 0) (type default)) (uuid {U()}))')
    # wires + junctions
    pinnodes = set(grid.pin)
    nwire = njunc = 0
    for nid, E in grid.edges.items():
        D = grid.deg[nid]
        stops = {c for c, d in D.items() if d != 2} | pinnodes
        for a, b in segments(E, W, stops):
            ax, ay = grid.xy(a); bx, by = grid.xy(b)
            items.append(f'(wire (pts (xy {mm(ax)} {mm(ay)}) (xy {mm(bx)} {mm(by)})) (stroke (width 0) (type default)) (uuid {U()}))')
            nwire += 1
        for c, d in D.items():
            if d >= 3:
                x, y = grid.xy(c)
                items.append(f'(junction (at {mm(x)} {mm(y)}) (diameter 0) (color 0 0 0 0) (uuid {U()}))')
                njunc += 1
    # no-connect flags
    for (ref, num), (gx, gy, d) in pinpos.items():
        if pinnet.get((ref, num)) is None:
            items.append(f'(no_connect (at {mm(gx)} {mm(gy)}) (uuid {U()}))')
    # net name labels (names only - every net is already wired)
    labels = place_labels(grid, netid, netname)
    for (t, x, y) in labels:
        items.append(f'(label {q(t)} (at {mm(x)} {mm(y)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid {U()}))')
    # graphics
    for (title, x0, y0, x1, y1) in pl.SECTIONS:
        items.append(f'(rectangle (start {mm(x0)} {mm(y0)}) (end {mm(x1)} {mm(y1)}) (stroke (width 0.3) (type dash) (color 0 90 160 1)) '
                     f'(fill (type none)) (uuid {U()}))')
        items.append(f'(text {q(title)} (exclude_from_sim no) (at {mm(x0 + 1.4)} {mm(y0 + 2)} 0) (effects (font (size 2.5 2.5) (thickness 0.4) (bold yes) (color 0 90 160 1)) (justify left)) (uuid {U()}))')
    bx = (pl.BARRIER_X + 0.5) * G
    items.append(f'(polyline (pts (xy {bx:.2f} {mm(pl.BARRIER_Y[0])}) (xy {bx:.2f} {mm(pl.BARRIER_Y[1])})) '
                 f'(stroke (width 0.8) (type dash_dot) (color 200 0 0 1)) (fill (type none)) (uuid {U()}))')
    for (t, x, y, sz, bold, just) in pl.TEXTS:
        b = " (bold yes)" if bold else ""
        th = f" (thickness {sz * 0.15:.2f})" if bold else ""
        items.append(f'(text {q(t)} (exclude_from_sim no) (at {mm(x)} {mm(y)} 0) (effects (font (size {sz} {sz}){th}{b}) (justify {just})) (uuid {U()}))')
    libtxt = "\n".join(libs[u] for u in used) + "\n" + "\n".join(pwr_symbol(k) for k in PWR_LIB) + "\n" + FLAG_SYM
    tb = pl.TITLE
    s = (f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid {root})\n'
         f'(paper "A0")\n(title_block (title {q(tb[0])}) (date "2026-12-11") (rev "1") (company {q(tb[1])}) '
         + " ".join(f"(comment {i + 1} {q(c)})" for i, c in enumerate(tb[2:])) + ')\n'
         f'(lib_symbols\n{libtxt}\n)\n' + "\n".join(items) +
         f'\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n')
    open(os.path.join(OUT, NAME + ".kicad_sch"), "w", encoding="utf-8").write(s)
    stats = dict(symbols=len(inst), ground_symbols=len(gsyms), wires=nwire, junctions=njunc, labels=len(labels),
                 unrouted=fails)
    json.dump(stats, open(os.path.join(HERE, "build_stats.json"), "w"), indent=1)
    print(stats)


def place_labels(grid, netid, netname):
    """one name label per selected net, on a free horizontal wire run (text row above must be free)."""
    out = []
    W = grid.W
    for n in pl.LABEL_NETS:
        if n not in netid:
            continue
        nid = netid[n]
        E = grid.edges.get(nid, set())
        runs = sorted([(a, b) for a, b in E if b - a == 1])
        best = None
        L = int(len(n) * 1.2 / 1.0) // 2 + 2
        for a, b in runs:
            x, y = grid.xy(a)
            ok = True
            for k in range(0, L + 1):
                c = grid.c(x + k, y)
                if (min(c, c + 1), max(c, c + 1)) not in E and k < L:
                    ok = False; break
                cu = grid.c(x + k, y - 1)
                if grid.blk[cu] or grid.full[cu] != -1 or grid.oh[cu] != -1 or grid.ov[cu] != -1 or cu in grid.pin:
                    ok = False; break
            if ok and c not in grid.pin:
                if grid.xy(a)[0] in () :
                    pass
                best = (n, x + 1, y)
                break
        if best:
            out.append(best)
            x, y = best[1], best[2]
            for k in range(0, L + 1):
                grid.blk[grid.c(x + k, y - 1)] = 1
    return out


def write_project():
    pro = json.load(open(os.path.join(od.ORIG, "SDR240.kicad_pro"), encoding="utf-8"))
    pro["meta"]["filename"] = NAME + ".kicad_pro"
    pro["sheets"] = []
    json.dump(pro, open(os.path.join(OUT, NAME + ".kicad_pro"), "w", encoding="utf-8"), indent=2)
    shutil.copy2(os.path.join(od.ORIG, "SDR240.kicad_sym"), os.path.join(OUT, "SDR240.kicad_sym"))
    plib = "(kicad_symbol_lib\n  (version 20241209)\n  (generator \"make_integrated\")\n"
    for k in PWR_LIB:
        plib += pwr_symbol(k).replace(f'(symbol {q(k)}', f'(symbol {q(k.split(":")[1])}', 1) + "\n"
    plib += FLAG_SYM.replace('(symbol "SDR240_Power:PWR_FLAG"', '(symbol "PWR_FLAG"', 1) + "\n)\n"
    open(os.path.join(OUT, "SDR240_Power.kicad_sym"), "w", encoding="utf-8").write(plib)
    open(os.path.join(OUT, "sym-lib-table"), "w").write(
        '(sym_lib_table\n  (version 7)\n'
        '  (lib (name "SDR240")(type "KiCad")(uri "${KIPRJMOD}/SDR240.kicad_sym")(options "")(descr "SDR240 symbols (copy of the original)"))\n'
        '  (lib (name "SDR240_Power")(type "KiCad")(uri "${KIPRJMOD}/SDR240_Power.kicad_sym")(options "")(descr "ground symbols / PWR_FLAG of the integrated sheet"))\n)\n')
    fp = open(os.path.join(od.ORIG, "fp-lib-table"), encoding="utf-8").read()
    open(os.path.join(OUT, "fp-lib-table"), "w", encoding="utf-8").write(fp)
    dst = os.path.join(OUT, "SDR240.pretty")
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(os.path.join(od.ORIG, "SDR240.pretty"), dst)


if __name__ == "__main__":
    write_project()
    f = build()
    sys.exit(1 if f else 0)
