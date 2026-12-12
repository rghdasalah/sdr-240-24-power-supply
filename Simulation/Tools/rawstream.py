"""
rawstream.py - constant-memory streaming access to LTspice binary .raw files (real, uncompressed,
time = double, other vectors = float32; the format LTspice 26 writes with plotwinsize=0).
Standard library only. Used for the S2 files (0.7-1.5 GB), which cannot be loaded whole on an 8 GB machine.

    hdr = header(path)                    -> dict(names, nv, offset, data_off, fmt, rec, npoints)
    for t, row in stream(path, t0, t1):   -> absolute time and the full float tuple (index via hdr['col'])
    Bucketer: trapezoidal per-bucket average / min / max of selected signals (for plots and settling).
"""
import math, os, struct

CHUNK = 65536


def header(path):
    f = open(path, "rb")
    b = f.read(300000)
    h = b.decode("utf-16-le", errors="ignore")
    i = h.find("Binary:")
    lines = h[:i].split("\n")
    get = lambda key: [l for l in lines if l.startswith(key)][0].split(":", 1)[1].strip()
    nv = int(get("No. Variables"))
    off = float(get("Offset")) if any(l.startswith("Offset") for l in lines) else 0.0
    vi = lines.index("Variables:")
    names = [lines[vi + 1 + k].split("\t")[2].strip() for k in range(nv)]
    if "double" in get("Flags"):
        fmt = "<" + "d" * nv
    else:
        fmt = "<d" + "f" * (nv - 1)
    rec = struct.calcsize(fmt)
    data_off = (i + len("Binary:\n")) * 2
    npts = (os.path.getsize(path) - data_off) // rec
    return dict(names=names, col={n.lower(): k for k, n in enumerate(names)}, nv=nv, offset=off,
                data_off=data_off, fmt=fmt, rec=rec, npoints=npts, stepped="stepped" in get("Flags"))


def stream(path, t0=None, t1=None, hdr=None):
    hdr = hdr or header(path)
    f = open(path, "rb")
    f.seek(hdr["data_off"])
    rec, fmt, off = hdr["rec"], hdr["fmt"], hdr["offset"]
    while True:
        buf = f.read(rec * CHUNK)
        if len(buf) < rec:
            return
        for r in struct.iter_unpack(fmt, buf[:len(buf) - len(buf) % rec]):
            t = off + abs(r[0])
            if t0 is not None and t < t0:
                continue
            if t1 is not None and t > t1:
                return
            yield t, r


class Bucketer:
    """Trapezoidal average, min and max of f(row) in buckets of width T starting at t0."""

    def __init__(self, funcs, t0, T, n):
        self.funcs, self.t0, self.T, self.n = funcs, t0, T, n
        k = len(funcs)
        self.acc = [[0.0] * n for _ in range(k)]
        self.w = [0.0] * n
        self.mn = [[math.inf] * n for _ in range(k)]
        self.mx = [[-math.inf] * n for _ in range(k)]
        self.prev = None

    def add(self, t, r):
        v = [fn(r) for fn in self.funcs]
        if self.prev is not None:
            tp, vp = self.prev
            j = int((tp - self.t0) / self.T)
            if 0 <= j < self.n:
                dt = t - tp
                self.w[j] += dt
                for q in range(len(v)):
                    self.acc[q][j] += 0.5 * (v[q] + vp[q]) * dt
        j = int((t - self.t0) / self.T)
        if 0 <= j < self.n:
            for q in range(len(v)):
                if v[q] < self.mn[q][j]:
                    self.mn[q][j] = v[q]
                if v[q] > self.mx[q][j]:
                    self.mx[q][j] = v[q]
        self.prev = (t, v)

    def result(self):
        tc = [self.t0 + (j + 0.5) * self.T for j in range(self.n)]
        keep = [j for j in range(self.n) if self.w[j] > 0]
        avg = [[self.acc[q][j] / self.w[j] for j in keep] for q in range(len(self.funcs))]
        mn = [[self.mn[q][j] for j in keep] for q in range(len(self.funcs))]
        mx = [[self.mx[q][j] for j in keep] for q in range(len(self.funcs))]
        return [tc[j] for j in keep], avg, mn, mx


class DFT:
    """Streaming trapezoidal Fourier coefficients of one signal, harmonics 1..nh of f, over [t0, t1]."""

    def __init__(self, f, t0, t1, nh=40):
        self.w1, self.t0, self.t1, self.nh = 2 * math.pi * f, t0, t1, nh
        self.F = [0j] * (nh + 1)
        self.prev = None

    def add(self, t, y):
        if t < self.t0 - 1e-12 or t > self.t1 + 1e-12:
            return
        z1 = complex(math.cos(self.w1 * t), -math.sin(self.w1 * t))
        if self.prev is not None:
            tp, yp, zp1 = self.prev
            dt = t - tp
            z = 1; zp = 1
            for n in range(1, self.nh + 1):
                z *= z1; zp *= zp1
                self.F[n] += 0.5 * (y * z + yp * zp) * dt
        self.prev = (t, y, z1)

    def thd(self):
        T = self.t1 - self.t0
        amps = {n: 2 / T * abs(self.F[n]) for n in range(1, self.nh + 1)}
        return 100 * math.sqrt(sum(amps[n] ** 2 for n in range(2, self.nh + 1))) / amps[1], amps
