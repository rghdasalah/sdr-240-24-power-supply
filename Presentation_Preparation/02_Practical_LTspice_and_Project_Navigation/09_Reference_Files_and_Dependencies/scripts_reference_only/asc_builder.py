"""
asc_builder.py — small, dependency-free generator for LTspice .asc schematics.

Why this exists
---------------
Hand-typing .asc coordinates is error-prone (wrong pin math -> silent opens/shorts).
This module places symbols using the pin geometry/transform tables from the official
LTspice SCHEMATIC-REFERENCE (ltspice-mcp reference docs), then runs mechanical checks
before the file is written:

  * no diagonal wires
  * every pin is touched by a wire endpoint or another pin (else reported)
  * no wire passes through / along / ends inside a symbol keep-out box
    (except a wire leaving that symbol's own pin outward)
  * no wire endpoint lands in the interior of another wire (implicit T-junction)
  * no two wires cross in their interiors
  * every FLAG sits on a wire endpoint or a pin
  * pin exit stubs >= 48 px (reported as warnings)

Files are written in Windows-1252/latin-1 with ASCII values only ('u' not 'µ').
The authoritative connectivity check is still LTspice's own netlister
(LTspice.exe -netlist), which the stage build scripts run afterwards.
"""

# Local pin geometry (R0), keep-out box, from SCHEMATIC-REFERENCE.md
SYM = {
    "res":     {"pins": [("A", 16, 16, (0, -1)), ("B", 16, 96, (0, 1))], "box": (0, 16, 32, 96)},
    "cap":     {"pins": [("A", 16, 0, (0, -1)), ("B", 16, 64, (0, 1))], "box": (0, 0, 32, 64)},
    "polcap":  {"pins": [("A", 16, 0, (0, -1)), ("B", 16, 64, (0, 1))], "box": (0, 0, 32, 64)},
    "ind":     {"pins": [("A", 16, 16, (0, -1)), ("B", 16, 96, (0, 1))], "box": (5, 16, 32, 96)},
    "diode":   {"pins": [("+", 16, 0, (0, -1)), ("-", 16, 64, (0, 1))], "box": (0, 0, 32, 64)},
    "schottky":{"pins": [("+", 16, 0, (0, -1)), ("-", 16, 64, (0, 1))], "box": (0, 0, 32, 64)},
    "voltage": {"pins": [("+", 0, 16, (0, -1)), ("-", 0, 96, (0, 1))], "box": (-32, 16, 32, 96)},
    "bv":      {"pins": [("+", 0, 16, (0, -1)), ("-", 0, 96, (0, 1))], "box": (-32, 16, 32, 96)},
    "bi":      {"pins": [("+", 0, 0, (0, -1)), ("-", 0, 80, (0, 1))], "box": (-32, 0, 32, 80)},
    "NTC_5R":  {"pins": [("a", 16, 16, (0, -1)), ("b", 16, 96, (0, 1)), ("T", 40, 56, (1, 0))], "box": (0, 16, 40, 96)},
    "nmos":    {"pins": [("D", 48, 0, (0, -1)), ("G", 0, 80, (-1, 0)), ("S", 48, 96, (0, 1))], "box": (0, 0, 48, 96)},
    # LT1248 (lib/sym/PowerProducts/LT1248.asy): pin positions copied from the symbol file
    "LT1248":  {"pins": [("GND", 96, 240, (0, 1)), ("PKlim", -192, -240, (-1, 0)), ("CAout", -192, 0, (-1, 0)),
                         ("Isense", -192, -80, (-1, 0)), ("Mout", -96, -320, (0, -1)), ("Iac", 96, -320, (0, -1)),
                         ("VAout", 192, -80, (1, 0)), ("OVP", 192, 80, (1, 0)), ("Ref", -192, -160, (-1, 0)),
                         ("Enable", 192, -160, (1, 0)), ("Vsense", 192, 0, (1, 0)), ("Rset", -192, 80, (-1, 0)),
                         ("SS", -96, 240, (0, 1)), ("Cset", -192, 160, (-1, 0)), ("Vcc", 192, -240, (1, 0)),
                         ("GTDR", 192, 160, (1, 0))], "box": (-192, -320, 192, 240)},
}


def tf(rot, px, py):
    """Relative transform of a local offset/vector per orientation (reference table)."""
    return {
        "R0": (px, py), "R90": (-py, px), "R180": (-px, -py), "R270": (py, -px),
        "M0": (-px, py), "M90": (py, px), "M180": (px, -py), "M270": (-py, -px),
    }[rot]


class Schematic:
    def __init__(self, w=2400, h=1200):
        self.w, self.h = w, h
        self.symbols, self.wires, self.flags, self.texts = [], [], [], []
        self.warnings, self.errors = [], []

    # ---------------- construction ----------------
    def place(self, sym, name, x, y, rot="R0", value=None, attrs=None, lib_sym=None):
        """Place symbol `sym` (geometry key) at origin (x,y). Returns dict pin->(x,y)."""
        g = SYM[sym]
        pins = {}
        for pn, px, py, d in g["pins"]:
            dx, dy = tf(rot, px, py)
            ox, oy = tf(rot, *d)
            pins[pn] = (x + dx, y + dy, (ox, oy))
        bx0, by0, bx1, by1 = g["box"]
        c = [tf(rot, bx0, by0), tf(rot, bx1, by1)]
        box = (x + min(c[0][0], c[1][0]), y + min(c[0][1], c[1][1]),
               x + max(c[0][0], c[1][0]), y + max(c[0][1], c[1][1]))
        s = {"sym": lib_sym or sym, "name": name, "x": x, "y": y, "rot": rot,
             "value": value, "attrs": attrs or [], "pins": pins, "box": box}
        self.symbols.append(s)
        return {k: v[:2] for k, v in pins.items()}

    def wire(self, *pts):
        """Polyline through points; each segment must be orthogonal."""
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if x1 != x2 and y1 != y2:
                self.errors.append(f"diagonal wire {x1},{y1}-{x2},{y2}")
            self.wires.append((x1, y1, x2, y2))

    def flag(self, x, y, net):
        self.flags.append((x, y, net))

    def text(self, x, y, s, directive=True, size=2):
        self.texts.append((x, y, ("!" if directive else ";") + s, size))

    # ---------------- checks ----------------
    @staticmethod
    def _on_interior(px, py, w):
        x1, y1, x2, y2 = w
        if x1 == x2 == px:
            return min(y1, y2) < py < max(y1, y2)
        if y1 == y2 == py:
            return min(x1, x2) < px < max(x1, x2)
        return False

    def check(self):
        ends = set()
        for w in self.wires:
            ends.add(w[:2]); ends.add(w[2:])
        pinpts = {}
        for s in self.symbols:
            for pn, (px, py, d) in s["pins"].items():
                pinpts.setdefault((px, py), []).append((s["name"], pn))
        # every pin touched
        for s in self.symbols:
            for pn, (px, py, d) in s["pins"].items():
                if (px, py) not in ends and len(pinpts[(px, py)]) < 2:
                    self.errors.append(f"unconnected pin {s['name']}.{pn} at {px},{py}")
        # endpoints on other wire interiors (implicit T) and interior crossings
        for i, w in enumerate(self.wires):
            for j, v in enumerate(self.wires):
                if i == j:
                    continue
                for p in (w[:2], w[2:]):
                    if self._on_interior(*p, v):
                        self.errors.append(f"wire endpoint {p} lies inside wire {v}")
                # interior crossing (one horizontal, one vertical)
                if w[1] == w[3] and v[0] == v[2]:
                    hx0, hx1 = sorted((w[0], w[2])); vy0, vy1 = sorted((v[1], v[3]))
                    if hx0 < v[0] < hx1 and vy0 < w[1] < vy1:
                        self.errors.append(f"wires cross: {w} x {v}")
        # body keep-out
        for s in self.symbols:
            bx0, by0, bx1, by1 = s["box"]
            own = {(p[0], p[1]) for p in s["pins"].values()}
            for w in self.wires:
                x1, y1, x2, y2 = w
                # own pin outward stub is exempt
                if (x1, y1) in own or (x2, y2) in own:
                    p = (x1, y1) if (x1, y1) in own else (x2, y2)
                    q = (x2, y2) if p == (x1, y1) else (x1, y1)
                    d = [v for v in s["pins"].values() if (v[0], v[1]) == p][0][2]
                    vec = (q[0] - p[0], q[1] - p[1])
                    if (vec[0] * d[0] + vec[1] * d[1]) > 0 and (vec[0] * d[1] - vec[1] * d[0]) == 0:
                        L = abs(vec[0]) + abs(vec[1])
                        if L < 48:
                            self.warnings.append(f"short exit stub {L}px at {s['name']} pin {p}")
                        continue
                    self.errors.append(f"wire {w} leaves {s['name']} pin {p} not outward")
                    continue
                if x1 == x2:
                    ya, yb = sorted((y1, y2))
                    if bx0 <= x1 <= bx1 and ya < by1 and yb > by0:
                        self.errors.append(f"wire {w} crosses body of {s['name']} {s['box']}")
                else:
                    xa, xb = sorted((x1, x2))
                    if by0 <= y1 <= by1 and xa < bx1 and xb > bx0:
                        self.errors.append(f"wire {w} crosses body of {s['name']} {s['box']}")
        # flags
        for x, y, n in self.flags:
            if (x, y) not in ends and (x, y) not in pinpts:
                self.errors.append(f"flag {n} at {x},{y} not on wire end/pin")
            if (x, y) in pinpts:
                self.warnings.append(f"flag {n} directly on a pin at {x},{y}")
        return not self.errors

    # ---------------- nets (for report) ----------------
    def nets(self):
        parent = {}
        def f(a):
            parent.setdefault(a, a)
            while parent[a] != a:
                parent[a] = parent[parent[a]]; a = parent[a]
            return a
        def u(a, b): parent[f(a)] = f(b)
        for x1, y1, x2, y2 in self.wires:
            u((x1, y1), (x2, y2))
        names = {}
        for x, y, n in self.flags:
            f((x, y)); names.setdefault(n, []).append((x, y))
        for n, pts in names.items():
            for p in pts[1:]:
                u(pts[0], p)
        label = {}
        for n, pts in names.items():
            label[f(pts[0])] = n
        out = {}
        for s in self.symbols:
            out[s["name"]] = {pn: label.get(f((px, py)), f"N{f((px, py))}")
                              for pn, (px, py, d) in s["pins"].items()}
        return out

    # ---------------- output ----------------
    def write(self, path):
        if not self.check():
            raise RuntimeError("Layout/connectivity errors:\n  " + "\n  ".join(self.errors))
        L = ["Version 4.1", f"SHEET 1 {self.w} {self.h}"]
        for w in self.wires:
            L.append("WIRE %d %d %d %d" % w)
        for x, y, n in self.flags:
            L.append(f"FLAG {x} {y} {n}")
        for s in self.symbols:
            L.append(f"SYMBOL {s['sym']} {s['x']} {s['y']} {s['rot']}")
            for a in s["attrs"]:
                if a[0] == "WINDOW":
                    L.append("WINDOW " + a[1])
            L.append(f"SYMATTR InstName {s['name']}")
            if s["value"] is not None:
                L.append(f"SYMATTR Value {s['value']}")
            for a in s["attrs"]:
                if a[0] != "WINDOW":
                    L.append(f"SYMATTR {a[0]} {a[1]}")
        for x, y, t, sz in self.texts:
            L.append(f"TEXT {x} {y} Left {sz} {t}")
        data = "\n".join(L) + "\n"
        data.encode("ascii")  # enforce ASCII-only content
        with open(path, "w", encoding="latin-1", newline="\n") as fh:
            fh.write(data)
        return self.warnings
