"""
rawplot.py — read LTspice binary .raw (transient, uncompressed or compressed) and draw
simple SVG plots. Standard library only (struct + math), so no package install is needed.

LTspice transient binary layout: UTF-16LE header ending with "Binary:\n", then for each
point: time as float64 followed by (nvars-1) float32 values. Stepped runs are concatenated;
a new step starts where time returns to 0. Time may be stored negative as a marker -> abs().
"""
import struct, math


def read_raw(path, want=None):
    """want: optional list of variable names (case-insensitive) to extract - much faster on large files."""
    if want is not None:
        return _read_raw_sel(path, want)
    b = open(path, "rb").read()
    key = "Binary:\n".encode("utf-16-le")
    i = b.find(key)
    if i < 0:
        raise ValueError("not a binary raw file")
    hdr = b[:i].decode("utf-16-le")
    data = b[i + len(key):]
    lines = hdr.split("\n")
    nvar = int([l for l in lines if l.startswith("No. Variables:")][0].split(":")[1])
    npts = int([l for l in lines if l.startswith("No. Points:")][0].split(":")[1])
    flags = [l for l in lines if l.startswith("Flags:")][0]
    vi = lines.index("Variables:")
    names = [lines[vi + 1 + k].split("\t")[2] for k in range(nvar)]
    dbl = "double" in flags
    fmt = "<d" + ("d" if dbl else "f") * (nvar - 1)
    sz = struct.calcsize(fmt)
    cols = [[] for _ in range(nvar)]
    for p in range(npts):
        row = struct.unpack_from(fmt, data, p * sz)
        cols[0].append(abs(row[0]))
        for k in range(1, nvar):
            cols[k].append(row[k])
    # split steps
    starts = [0] + [k for k in range(1, npts) if cols[0][k] < cols[0][k - 1]]
    ends = starts[1:] + [npts]
    steps = []
    for s, e in zip(starts, ends):
        steps.append({names[k]: cols[k][s:e] for k in range(nvar)})
    return steps, names


def _read_raw_sel(path, want):
    """Selective reader: unpacks only the requested columns with struct pad bytes (iter_unpack)."""
    with open(path, "rb") as fh:
        b = fh.read()
    key = "Binary:\n".encode("utf-16-le")
    i = b.find(key)
    hdr = b[:i].decode("utf-16-le")
    data = memoryview(b)[i + len(key):]
    lines = hdr.split("\n")
    nvar = int([l for l in lines if l.startswith("No. Variables:")][0].split(":")[1])
    npts = int([l for l in lines if l.startswith("No. Points:")][0].split(":")[1])
    dbl = "double" in [l for l in lines if l.startswith("Flags:")][0]
    vi = lines.index("Variables:")
    names = [lines[vi + 1 + k].split("\t")[2] for k in range(nvar)]
    low = {n.lower(): k for k, n in enumerate(names)}
    idx = sorted({0} | {low[w.lower()] for w in want})
    vs = 8 if dbl else 4
    fmt, pos = "<", 0
    offs = [0] + [8 + (k - 1) * vs for k in range(1, nvar)]
    for k in idx:
        if offs[k] > pos:
            fmt += f"{offs[k] - pos}x"
        fmt += "d" if k == 0 or dbl else "f"
        pos = offs[k] + (8 if k == 0 else vs)
    row = 8 + (nvar - 1) * vs
    if row > pos:
        fmt += f"{row - pos}x"
    st = struct.Struct(fmt)
    cols = list(zip(*st.iter_unpack(data[:npts * row])))
    t = [abs(x) for x in cols[0]]
    starts = [0] + [k for k in range(1, npts) if t[k] < t[k - 1]]
    ends = starts[1:] + [npts]
    steps = []
    for s, e in zip(starts, ends):
        d = {"time": t[s:e]}
        for j, k in enumerate(idx[1:], start=1):
            d[names[k]] = list(cols[j][s:e])
        steps.append(d)
    return steps, names


def svg_plot(path, panels, title, width=900, panel_h=230, xlabel="time [ms]", xscale=1e3, xlim=None):
    """panels: list of dict(ylabel=str, series=[(label, xs, ys, color)])"""
    ml, mr, mt, mb = 80, 30, 50, 45
    H = mt + len(panels) * (panel_h + 30) + mb
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{H}" viewBox="0 0 {width} {H}" '
           f'font-family="Segoe UI, Arial, sans-serif" font-size="12">',
           f'<rect width="{width}" height="{H}" fill="white"/>',
           f'<text x="{ml}" y="28" font-size="15" font-weight="600">{title}</text>']
    pw = width - ml - mr
    for pi, pan in enumerate(panels):
        y0 = mt + pi * (panel_h + 30)
        xs_all = [x * xscale for s in pan["series"] for x in s[1]]
        ys_all = [y for s in pan["series"] for y in s[2]]
        x0v, x1v = xlim if xlim else (min(xs_all), max(xs_all))
        y0v, y1v = min(ys_all), max(ys_all)
        pad = 0.06 * (y1v - y0v or 1); y0v -= pad; y1v += pad
        X = lambda v: ml + (v - x0v) / (x1v - x0v) * pw
        Y = lambda v: y0 + panel_h - (v - y0v) / (y1v - y0v) * panel_h
        out.append(f'<rect x="{ml}" y="{y0}" width="{pw}" height="{panel_h}" fill="none" stroke="#999"/>')
        for k in range(6):  # grid + ticks
            xv = x0v + k * (x1v - x0v) / 5; yv = y0v + k * (y1v - y0v) / 5
            out.append(f'<line x1="{X(xv):.1f}" y1="{y0}" x2="{X(xv):.1f}" y2="{y0+panel_h}" stroke="#eee"/>')
            out.append(f'<line x1="{ml}" y1="{Y(yv):.1f}" x2="{ml+pw}" y2="{Y(yv):.1f}" stroke="#eee"/>')
            out.append(f'<text x="{X(xv):.1f}" y="{y0+panel_h+15}" text-anchor="middle" fill="#444">{xv:.4g}</text>')
            out.append(f'<text x="{ml-6}" y="{Y(yv)+4:.1f}" text-anchor="end" fill="#444">{yv:.4g}</text>')
        out.append(f'<text x="18" y="{y0+panel_h/2}" transform="rotate(-90 18 {y0+panel_h/2})" text-anchor="middle">{pan["ylabel"]}</text>')
        for si, (lab, xs, ys, col) in enumerate(pan["series"]):
            # min/max decimation per half-pixel column: keeps every peak visible, small file
            buckets = {}
            for x, y in zip(xs, ys):
                xv = x * xscale
                if xv < x0v or xv > x1v:
                    continue
                k = int(X(xv) * 2)
                b = buckets.get(k)
                if b is None:
                    buckets[k] = [xv, y, y, xv, xv]   # x_first, ymin, ymax, x_at_min, x_at_max
                else:
                    if y < b[1]: b[1], b[3] = y, xv
                    if y > b[2]: b[2], b[4] = y, xv
            pts = []
            for k in sorted(buckets):
                b = buckets[k]
                for xv, yv in sorted(((b[3], b[1]), (b[4], b[2]))):
                    pts.append(f"{X(xv):.2f},{Y(yv):.2f}")
            out.append(f'<polyline fill="none" stroke="{col}" stroke-width="1.3" points="{" ".join(pts)}"/>')
            out.append(f'<text x="{ml+pw-8}" y="{y0+16+16*si}" text-anchor="end" fill="{col}">{lab}</text>')
    out.append(f'<text x="{ml+pw/2}" y="{H-10}" text-anchor="middle">{xlabel}</text></svg>')
    open(path, "w", encoding="utf-8").write("\n".join(out))
