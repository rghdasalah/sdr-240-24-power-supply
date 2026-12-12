"""Simplified schematic drawings (SVG) of the final power stages. Functional representation only."""

INK = "#1d2730"
LAB = "#1F3A5F"
VAL = "#555"


class Sch:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                  f'font-family="Segoe UI, Arial" font-size="9.5" fill="none" stroke-linecap="round">']

    def wire(self, *pts):
        d = " ".join(f"{'M' if i == 0 else 'L'}{x},{y}" for i, (x, y) in enumerate(pts))
        self.o.append(f'<path d="{d}" stroke="{INK}" stroke-width="1.3"/>')

    def dot(self, x, y):
        self.o.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{INK}"/>')

    def text(self, x, y, t, anchor="start", col=LAB, bold=False, size=None):
        fw = ' font-weight="700"' if bold else ""
        fs = f' font-size="{size}"' if size else ""
        self.o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{col}" stroke="none"{fw}{fs}>{t}</text>')

    def lbl(self, x, y, name, value, anchor="start"):
        self.text(x, y, name, anchor, LAB, True)
        if value:
            self.text(x, y + 11, value, anchor, VAL)

    # two-terminal parts; horizontal: (x,y)->(x+40,y); vertical: (x,y)->(x,y+40)
    def res(self, x, y, vert=False):
        if vert:
            self.o.append(f'<rect x="{x-5}" y="{y+6}" width="10" height="28" stroke="{INK}" stroke-width="1.3" fill="#fff"/>')
            self.wire((x, y), (x, y + 6)); self.wire((x, y + 34), (x, y + 40))
        else:
            self.o.append(f'<rect x="{x+6}" y="{y-5}" width="28" height="10" stroke="{INK}" stroke-width="1.3" fill="#fff"/>')
            self.wire((x, y), (x + 6, y)); self.wire((x + 34, y), (x + 40, y))

    def ind(self, x, y, vert=False, n=4):
        seg = 32 / n
        if vert:
            d = f"M{x},{y} L{x},{y+4} " + " ".join(f"a{seg/2},{seg/2} 0 0 1 0,{seg}" for _ in range(n)) + f" L{x},{y+40}"
        else:
            d = f"M{x},{y} L{x+4},{y} " + " ".join(f"a{seg/2},{seg/2} 0 0 1 {seg},0" for _ in range(n)) + f" L{x+40},{y}"
        self.o.append(f'<path d="{d}" stroke="{INK}" stroke-width="1.3"/>')

    def cap(self, x, y, vert=True, pol=False):
        if vert:
            self.wire((x, y), (x, y + 17)); self.wire((x, y + 23), (x, y + 40))
            self.wire((x - 9, y + 17), (x + 9, y + 17))
            if pol:
                self.o.append(f'<path d="M{x-9},{y+25} Q{x},{y+20} {x+9},{y+25}" stroke="{INK}" stroke-width="1.6"/>')
            else:
                self.wire((x - 9, y + 23), (x + 9, y + 23))
        else:
            self.wire((x, y), (x + 17, y)); self.wire((x + 23, y), (x + 40, y))
            self.wire((x + 17, y - 9), (x + 17, y + 9)); self.wire((x + 23, y - 9), (x + 23, y + 9))

    def diode(self, x, y, direction="r"):
        """Anode->cathode in the given direction; occupies 40 px."""
        if direction in "rl":
            self.wire((x, y), (x + 13, y)); self.wire((x + 27, y), (x + 40, y))
            if direction == "r":
                tri, bar = f"{x+13},{y-7} {x+13},{y+7} {x+27},{y}", (x + 27)
            else:
                tri, bar = f"{x+27},{y-7} {x+27},{y+7} {x+13},{y}", (x + 13)
            self.o.append(f'<polygon points="{tri}" fill="{INK}" stroke="{INK}"/>')
            self.wire((bar, y - 7), (bar, y + 7))
        else:
            self.wire((x, y), (x, y + 13)); self.wire((x, y + 27), (x, y + 40))
            if direction == "u":
                tri, bar = f"{x-7},{y+27} {x+7},{y+27} {x},{y+13}", (y + 13)
            else:
                tri, bar = f"{x-7},{y+13} {x+7},{y+13} {x},{y+27}", (y + 27)
            self.o.append(f'<polygon points="{tri}" fill="{INK}" stroke="{INK}"/>')
            self.wire((x - 7, bar), (x + 7, bar))

    def mos(self, x, y):
        """N-MOSFET, drain at (x,y), source at (x,y+50), gate lead to the left at y+25."""
        self.wire((x, y), (x, y + 15), (x - 8, y + 15))
        self.wire((x - 8, y + 35), (x, y + 35), (x, y + 50))
        self.wire((x - 8, y + 12), (x - 8, y + 38))
        self.wire((x - 13, y + 14), (x - 13, y + 36))
        self.wire((x - 13, y + 25), (x - 26, y + 25))
        self.o.append(f'<polygon points="{x-8},{y+35} {x-2},{y+31} {x-2},{y+39}" fill="{INK}" stroke="{INK}"/>')

    def src(self, x, y):
        """AC source between (x,y) and (x,y+60)."""
        self.wire((x, y), (x, y + 16)); self.wire((x, y + 44), (x, y + 60))
        self.o.append(f'<circle cx="{x}" cy="{y+30}" r="14" stroke="{INK}" stroke-width="1.3" fill="#fff"/>')
        self.o.append(f'<path d="M{x-8},{y+30} q4,-8 8,0 t8,0" stroke="{INK}" stroke-width="1.3"/>')

    def earth(self, x, y):
        self.wire((x, y), (x, y + 6))
        for i, hw in enumerate((8, 5, 2)):
            self.wire((x - hw, y + 6 + i * 3), (x + hw, y + 6 + i * 3))

    def box(self, x, y, w, h, t1, t2="", fill="#eef2f6", st=LAB, dash=False):
        d = ' stroke-dasharray="5 3"' if dash else ""
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{st}" stroke-width="1.2"{d}/>')
        self.text(x + w / 2, y + h / 2 - (2 if t2 else -3), t1, "middle", LAB, True)
        if t2:
            self.text(x + w / 2, y + h / 2 + 10, t2, "middle", VAL)

    def svg(self):
        return "".join(self.o) + "</svg>"


def pfc_power():
    s = Sch(700, 250)
    T, B = 60, 190  # rails
    s.text(6, 14, "Simplified schematic – S1 front end and S2 PFC power stage (control and bench elements omitted)", col="#2A7F8E", bold=True)
    # AC source
    s.src(28, 95); s.wire((28, 95), (28, T), (60, T)); s.wire((28, 155), (28, B), (60, B))
    s.lbl(4, 230, "B1, Lsrc", "line + source impedance (bench)")
    # Cx1 + Rdis
    s.wire((70, T), (70, 105)); s.cap(70, 105); s.wire((70, 145), (70, B))
    s.lbl(82, 120, "Cx1", "0.47 µF")
    s.wire((60, T), (110, T)); s.wire((60, B), (110, B))
    # CM choke
    s.ind(110, T); s.ind(110, B)
    s.o.append(f'<line x1="112" y1="{T+9}" x2="148" y2="{T+9}" stroke="{INK}" stroke-width="1"/><line x1="112" y1="{B-9}" x2="148" y2="{B-9}" stroke="{INK}" stroke-width="1"/>')
    s.lbl(96, T - 22, "Lcm1/Lcm2", "2 × 10 mH, k 0.99")
    # Y caps
    s.wire((150, T), (180, T)); s.wire((150, B), (180, B))
    s.dot(172, T); s.wire((172, T), (172, 82)); s.cap(172, 82); s.wire((172, 122), (172, 128))
    s.dot(172, B); s.wire((172, B), (172, 168)); s.cap(172, 128)
    s.dot(172, 125); s.wire((172, 125), (186, 125)); s.earth(186, 125)
    s.lbl(196, 112, "Cy1, Cy2", "2.2 nF to FG")
    # NTC
    s.wire((180, T), (200, T)); s.res(200, T)
    s.o.append(f'<line x1="204" y1="{T+10}" x2="236" y2="{T-10}" stroke="{INK}" stroke-width="1"/>')
    s.lbl(200, T - 14, "NTC1", "")
    s.text(226, T - 14, "5 Ω", col=VAL)
    # Bridge
    s.wire((240, T), (256, T), (256, 95)); s.wire((180, B), (256, B), (256, 155))
    s.box(256, 88, 54, 74, "D1–D4", "RR2LAM6S")
    s.wire((310, 95), (326, 95), (326, T)); s.wire((310, 155), (326, 155), (326, B))
    s.text(332, T - 6, "VRECT", "start", "#2A7F8E")
    # Cin
    s.wire((326, T), (352, T)); s.dot(352, T); s.wire((352, T), (352, 105)); s.cap(352, 105); s.wire((352, 145), (352, B))
    s.lbl(364, 120, "Cin", "0.47 µF")
    # Rsense in return
    s.wire((326, B), (380, B)); s.dot(352, B); s.res(380, B); s.wire((420, B), (440, B))
    s.lbl(380, B + 20, "Rsense 0.1 Ω", "RTN → PGND")
    # Lboost
    s.wire((352, T), (390, T)); s.ind(390, T); s.wire((430, T), (460, T))
    s.lbl(386, T + 22, "Lboost", "700 µH")
    # Q1
    s.dot(460, T); s.mos(460, T + 60); s.wire((460, T), (460, T + 60)); s.wire((460, T + 110), (460, B))
    s.wire((440, B), (600, B)); s.dot(460, B)
    s.lbl(466, T + 72, "Q1", "SPA11N60C3")
    s.text(432, T + 81, "gate", "end", VAL); s.text(432, T + 92, "(LT1248, Rg 10 Ω)", "end", VAL)
    # Dboost
    s.wire((460, T), (490, T)); s.diode(490, T, "r"); s.wire((530, T), (560, T))
    s.lbl(486, T + 22, "Dboost", "RFUH10TF6S")
    # Dbyp
    s.wire((326, T), (326, 30), (470, 30)); s.diode(470, 30, "r"); s.wire((510, 30), (560, 30), (560, T))
    s.lbl(392, 25, "Dbyp (RR2LAM6S)", "")
    # Cbulk
    s.dot(560, T); s.wire((560, T), (560, 105)); s.cap(560, 105, pol=True); s.wire((560, 145), (560, B)); s.dot(560, B)
    s.lbl(574, 120, "Cbulk", "180 µF / 450 V")
    s.wire((560, T), (640, T)); s.text(646, T + 4, "BUS 400 V", col="#9E2A2B", bold=True); s.text(646, T + 16, "→ LLC", col="#9E2A2B")
    s.wire((600, B), (640, B)); s.text(646, B + 4, "PGND", col="#9E2A2B", bold=True)
    s.text(6, 248, "", col=VAL)
    return s.svg()


def llc_power():
    s = Sch(700, 270)
    T, M, B = 50, 140, 230
    s.text(6, 14, "Simplified schematic – S3a LLC power stage, transformer, rectifier and output filter", col="#2A7F8E", bold=True)
    s.text(20, T - 6, "BUS", col="#9E2A2B", bold=True)
    s.wire((20, T), (110, T)); s.wire((20, B), (110, B)); s.text(20, B + 14, "PGND", col="#9E2A2B", bold=True)
    s.mos(110, T); s.mos(110, M + 15)
    s.wire((110, T + 50), (110, M + 15)); s.wire((110, M + 65), (110, B))
    s.lbl(118, T + 24, "QH", "IPB65R420CFD"); s.lbl(118, M + 39, "Q2", "IPB65R420CFD")
    s.text(80, T + 21, "BGH", "end", VAL); s.text(80, M + 36, "BGL", "end", VAL)
    s.box(4, 96, 66, 40, "VCO + drive", "12 V, 250 ns", fill="#f3eefb", st="#6D597A", dash=True)
    s.dot(110, M); s.text(104, M - 4, "HB", "end", "#2A7F8E")
    s.wire((110, M), (160, M)); s.cap(160, M, vert=False); s.wire((200, M), (215, M)); s.ind(215, M); s.wire((255, M), (285, M))
    s.lbl(156, M - 16, "Cr 39 nF", ""); s.lbl(212, M - 16, "Lr 65 µH", "")
    s.wire((285, M), (285, 120)); s.ind(285, 120, vert=True, n=4); s.ind(285, 160, vert=True, n=4); s.wire((285, 200), (285, B), (110, B))
    s.lbl(278, 176, "Lp", "Lm 320 µH", anchor="end")
    s.o.append(f'<line x1="304" y1="110" x2="304" y2="210" stroke="{INK}" stroke-width="1.4"/><line x1="309" y1="110" x2="309" y2="210" stroke="{INK}" stroke-width="1.4"/>')
    s.text(298, 112, "n = 8, k 0.999", "end", VAL)
    # secondaries
    s.ind(330, 90, vert=True); s.ind(330, 170, vert=True)
    s.wire((330, 130), (330, 170)); s.dot(330, 150)
    s.lbl(338, 128, "Ls1/Ls2", "2 × 5 µH")
    s.wire((330, 90), (330, T), (390, T)); s.diode(390, T, "r"); s.wire((430, T), (470, T))
    s.wire((330, 210), (330, 222), (390, 222)); s.diode(390, 222, "r"); s.wire((430, 222), (450, 222), (450, T))
    s.lbl(392, T - 10, "DR1", ""); s.text(392, T + 18, "RB238NS100", col=VAL, size=8.5); s.lbl(392, 212, "DR2", "")
    s.dot(450, T); s.text(452, T - 6, "OUT1", col="#2A7F8E")
    # return rail with shunt
    s.wire((330, 150), (360, 150), (360, 250), (500, 250)); s.res(500, 250); s.wire((540, 250), (650, 250))
    s.lbl(500, 266, "Rsh 3 mΩ", ""); s.text(362, 246, "RTN (SGND)", col="#2A7F8E")
    # Co1
    s.wire((470, T), (490, T)); s.dot(480, T); s.wire((480, T), (480, 120)); s.cap(480, 120, pol=True); s.wire((480, 160), (480, 250)); s.dot(480, 250)
    s.lbl(494, 136, "Co1", "3000 µF")
    s.ind(490, T); s.wire((530, T), (650, T))
    s.lbl(492, T - 10, "Lf 1 µH", "")
    s.dot(570, T); s.wire((570, T), (570, 120)); s.cap(570, 120, pol=True); s.wire((570, 160), (570, 250)); s.dot(570, 250)
    s.lbl(584, 136, "Cfo", "470 µF")
    s.dot(640, T); s.wire((640, T), (640, 125)); s.res(640, 125, vert=True); s.wire((640, 165), (640, 250)); s.dot(640, 250)
    s.lbl(612, 190, "RL", "2.4 Ω")
    s.text(650, T - 6, "OUT 24 V", "end", "#9E2A2B", True)
    s.o.append(f'<line x1="318" y1="28" x2="318" y2="262" stroke="#9E2A2B" stroke-width="1.2" stroke-dasharray="3 3"/>')
    s.text(314, 262, "isolation", "end", "#9E2A2B")
    s.text(488, T + 22, "sense point:", col=VAL, size=8.5); s.text(488, T + 32, "OUT1, before Lf", col=VAL, size=8.5)
    return s.svg()
