"""graphlib.py - shared helpers for the Phase 2 presentation graphs (read LTspice RAW, envelope, house style).
Runs with the portable FreeCAD python (numpy + matplotlib)."""
import os, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
PRES = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(PRES, ".."))
FIG = os.path.join(PRES, "Figures")
SRCDATA = os.path.join(FIG, "_source_data")

# house colours (same meaning on every graph)
COL = dict(vout="1F5FAA", iout="D9822B", timer="7B4FA0", delay="C0392B", vin="6B7280", iin="2E8B57",
           bus="0F6E6E", run="94A3B8", tank="B5446E", sw="374151", thr="C0392B", ok="1E7B45")
C = {k: "#" + v for k, v in COL.items()}

plt.rcParams.update({
    "font.family": "Arial", "font.size": 14, "axes.titlesize": 15, "axes.labelsize": 14,
    "xtick.labelsize": 13, "ytick.labelsize": 13, "legend.fontsize": 12.5, "axes.grid": True,
    "grid.color": "#D9DEE5", "grid.linewidth": 0.8, "axes.edgecolor": "#6B7280", "axes.spines.top": False,
    "axes.spines.right": False, "figure.dpi": 100, "savefig.dpi": 170, "lines.linewidth": 1.8,
})


class Raw:
    def __init__(self, path):
        self.path = path
        b = open(path, "rb").read(300000)
        key = "Binary:\n".encode("utf-16-le")
        i = b.find(key)
        hdr = b[:i].decode("utf-16-le").split("\n")
        nv = int([l for l in hdr if l.startswith("No. Variables:")][0].split(":")[1])
        npts = int([l for l in hdr if l.startswith("No. Points:")][0].split(":")[1])
        assert "compressed" not in [l for l in hdr if l.startswith("Flags:")][0].replace("nocompression", "")
        vi = hdr.index("Variables:")
        self.names = [hdr[vi + 1 + k].split("\t")[2].strip() for k in range(nv)]
        self.low = [n.lower() for n in self.names]
        dt = np.dtype([("t", "<f8")] + [(f"v{k}", "<f4") for k in range(1, nv)])
        self.d = np.memmap(path, dtype=dt, mode="r", offset=i + len(key), shape=(npts,))
        self.t = np.abs(np.asarray(self.d["t"]))

    def idx(self, t0=None, t1=None):
        a = 0 if t0 is None else int(np.searchsorted(self.t, t0))
        b = len(self.t) if t1 is None else int(np.searchsorted(self.t, t1))
        return a, b

    def sig(self, name, t0=None, t1=None):
        a, b = self.idx(t0, t1)
        k = self.low.index(name.lower())
        y = np.asarray(self.d[f"v{k}"][a:b], dtype=np.float64) if k else self.t[a:b]
        return self.t[a:b], y


def envelope(t, y, nb=2000):
    """min/max per time bucket -> drawable polyline that keeps peaks (no smoothing)."""
    if len(t) <= 2 * nb:
        return t, y
    edges = np.linspace(t[0], t[-1], nb + 1)
    ix = np.searchsorted(t, edges)
    tt, yy = [], []
    for k in range(nb):
        s = y[ix[k]:max(ix[k + 1], ix[k] + 1)]
        tm = 0.5 * (edges[k] + edges[k + 1])
        tt += [tm, tm]; yy += [s.min(), s.max()]
    return np.array(tt), np.array(yy)


def save_csv(name, cols):
    """store the plotted (envelope) data: cols = {header: array}"""
    os.makedirs(SRCDATA, exist_ok=True)
    keys = list(cols)
    n = max(len(cols[k]) for k in keys)
    with open(os.path.join(SRCDATA, name + ".csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys)
        for i in range(n):
            w.writerow([("%.6g" % cols[k][i]) if i < len(cols[k]) else "" for k in keys])


def note(ax, x, y, s, xt, yt, color="#111827", fs=12.5, ha="left"):
    ax.annotate(s, xy=(x, y), xytext=(xt, yt), fontsize=fs, color=color, ha=ha, va="center",
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4),
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=color, lw=0.9))


def label(ax, x, y, s, color="#111827", fs=12.5, ha="left", va="center", transform=None):
    kw = dict(fontsize=fs, color=color, ha=ha, va=va,
              bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=color, lw=0.9))
    if transform is not None:
        kw["transform"] = transform
    ax.text(x, y, s, **kw)


def finish(fig, section, name):
    out = os.path.join(FIG, section, name + ".png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", os.path.relpath(out, PRES), f"{os.path.getsize(out)/1e3:.0f} kB")
    return out


def tavg(t, y):
    """time-weighted average (as LTspice .meas AVG), samples are not uniform"""
    return float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(t)) / (t[-1] - t[0]))
