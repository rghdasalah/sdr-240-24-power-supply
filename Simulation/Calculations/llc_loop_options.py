"""
llc_loop_options.py - S3b: which compensator structure can meet BOTH the stability criteria and the 50 mVp-p
ripple target? Uses the plant fits of llc_loop_design.py (plant_fit.json, from the measured plant [Sim-char]).
Compares type II (LT1431 Rz-Cz-Cp) and type III (plus a lead network Rlead-Clead across R_up) under three
constraint sets, maximising the loop gain at 100 Hz at op1 (230 VAC, datasheet test condition).
Run: py -3.14 -I llc_loop_options.py   (prints a markdown table; appended to S3b_loop_design.md by hand)
"""
import os, json, math, cmath
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FITS = json.load(open(os.path.join(ROOT, "Simulation", "S3_LLC", "Characterization", "plant_fit.json")))
TAGS = ["op1", "op2", "op3", "op4", "op5"]
F_OPTO = 10e3
SENS = 24.76 / 400
RIPPLE = {"230 V": (19.1, 100.0), "88 V": (34.4, 120.0)}


def logspace(a, b, n):
    return [a * (b / a) ** (i / (n - 1)) for i in range(n)]


FG = logspace(5, 6e4, 110)


def plant(tag, f):
    k, fp1, fp2, fz = FITS[tag]
    s = 1j * f
    return -k * (1 + s / fz) / ((1 + s / fp1) * (1 + s / fp2))


def comp(f, z1, z2, p):
    s = 1j * f
    c = (1 + s / z1) / s / (1 + s / p) / (1 + s / F_OPTO)
    if z2:
        c *= (1 + s / z2) / (1 + s / p)
    return c


def margins(tag, g, z1, z2, p):
    fc = pm = gm = None
    prev_m, prev_ph = None, None
    for f in FG:
        L = -plant(tag, f) * comp(f, z1, z2, p) * g
        m = abs(L)
        ph = math.degrees(cmath.phase(L))
        if prev_ph is not None:
            while ph - prev_ph > 180: ph -= 360
            while ph - prev_ph < -180: ph += 360
        if prev_m is not None and prev_m >= 1 > m and fc is None:
            fc, pm = f, 180 + ph
        if prev_ph is not None and prev_ph > -180 >= ph and gm is None:
            gm = -20 * math.log10(m)
        prev_m, prev_ph = m, ph
    return fc, pm, gm


def search(typ, pm_min):
    best = None
    z2s = [None] if typ == "II" else logspace(300, 1e4, 10)
    for z1 in logspace(20, 3000, 16):
        for z2 in z2s:
            for p in logspace(5e3, 6e4, 6):
                for fc1 in logspace(300, 8000, 16):
                    g = 1 / abs(-plant("op1", fc1) * comp(fc1, z1, z2, p))
                    res = {}
                    for tag in TAGS:
                        fc, pm, gm = margins(tag, g, z1, z2, p)
                        if fc is None or pm < pm_min[tag] or (gm is not None and gm < 10) or fc > 8000:
                            res = None
                            break
                        res[tag] = (fc, pm, gm)
                    if res is None:
                        continue
                    l100 = abs(1 - plant("op1", 100) * comp(100, z1, z2, p) * g)
                    if best is None or l100 > best[0]:
                        best = (l100, g, z1, z2, p, res)
    return best


SETS = {"A: PM >= 50 deg at all 5 points": {t: 50 for t in TAGS},
        "B: PM >= 45 deg at all 5 points": {t: 45 for t in TAGS},
        "C: PM >= 45 deg at op1-op4, >= 30 deg at op5 (0.1 A)": {**{t: 45 for t in TAGS[:4]}, "op5": 30}}
print("| Type | Constraint set | Zeros | HF pole(s) | op1 fc | PM op1/op2/op3/op4/op5 | |1+L| 100 Hz (op1) | 230 V ripple | 88 V ripple (120 Hz) |")
print("|---|---|---|---|---|---|---|---|---|")
for typ in ("II", "III"):
    for name, pmset in SETS.items():
        b = search(typ, pmset)
        if b is None:
            print(f"| {typ} | {name} | — | — | — | no solution | — | — | — |")
            continue
        l100, g, z1, z2, p, res = b
        l120 = abs(1 - plant("op1", 120) * comp(120, z1, z2, p) * g)
        r230 = RIPPLE["230 V"][0] * SENS * 1e3 / l100
        r88 = RIPPLE["88 V"][0] * SENS * 1e3 / l120
        zs = f"{z1:.0f} Hz" + ("" if z2 is None else f", {z2:.0f} Hz")
        pms = "/".join(f"{res[t][1]:.0f}" for t in TAGS)
        print(f"| {typ} | {name} | {zs} | {p/1e3:.1f} kHz | {res['op1'][0]/1e3:.2f} kHz | {pms} | {20*math.log10(l100):.1f} dB | "
              f"{r230:.0f} mVp-p | {r88:.0f} mVp-p |", flush=True)


# ---------------- component values for the type III options (E12) and re-check ----------------
K_FB = 0.6675          # K_VCO*CTR_inc/(R_LED*R_up), llc_loop_design.py s2
R_UP = 86.0e3


def e12(x):
    seq = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2, 10.0]
    d = 10 ** math.floor(math.log10(x))
    return min((v * d for v in seq), key=lambda v: abs(math.log(v / x)))


print("\nType III component values (E12) and re-checked margins:\n")
print("| Option | C_z | R_z | C_p | R_lead | C_lead | z1 / z2 / p1 / p2 | op1 fc | PM op1..op5 | GM min | 230 V ripple | 88 V ripple |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for name in ("B: PM >= 45 deg at all 5 points", "C: PM >= 45 deg at op1-op4, >= 30 deg at op5 (0.1 A)"):
    l100, g, z1, z2, p, res = search("III", SETS[name])
    cz = K_FB / (2 * math.pi * g)          # integrator: K_FB/(2 pi f Cz) = g/f
    rz = 1 / (2 * math.pi * z1 * cz)
    cp = 1 / (2 * math.pi * p * rz)
    r3 = R_UP / (p / z2 - 1)
    c3 = 1 / (2 * math.pi * p * r3)
    cz, rz, cp, r3, c3 = e12(cz), e12(rz), e12(cp), e12(r3), e12(c3)
    g_e = K_FB / (2 * math.pi * cz)
    z1e, p1e = 1 / (2 * math.pi * rz * cz), 1 / (2 * math.pi * rz * cp)
    z2e, p2e = 1 / (2 * math.pi * (R_UP + r3) * c3), 1 / (2 * math.pi * r3 * c3)

    def L(tag, f):
        s = 1j * f
        return -plant(tag, f) * g_e * (1 + s / z1e) * (1 + s / z2e) / s / ((1 + s / p1e) * (1 + s / p2e) * (1 + s / F_OPTO))
    pms, gms, fc1 = [], [], None
    for tag in TAGS:
        fc = pm = gm = None; pm_ = None; prev_m = prev_ph = None
        for f in FG:
            v = L(tag, f); m = abs(v); ph = math.degrees(cmath.phase(v))
            if prev_ph is not None:
                while ph - prev_ph > 180: ph -= 360
                while ph - prev_ph < -180: ph += 360
            if prev_m is not None and prev_m >= 1 > m and fc is None: fc, pm = f, 180 + ph
            if prev_ph is not None and prev_ph > -180 >= ph and gm is None: gm = -20 * math.log10(m)
            prev_m, prev_ph = m, ph
        pms.append(pm); gms.append(gm if gm is not None else 99)
        if tag == "op1": fc1 = fc
    r230 = 19.1 * SENS * 1e3 / abs(1 + L("op1", 100))
    r88 = 34.4 * SENS * 1e3 / abs(1 + L("op1", 120))
    print(f"| {name[:1]} | {cz*1e9:g} nF | {rz/1e3:g} kOhm | {cp*1e12:g} pF | {r3/1e3:g} kOhm | {c3*1e12:g} pF | "
          f"{z1e:.0f} Hz / {z2e/1e3:.2f} kHz / {p1e/1e3:.1f} kHz / {p2e/1e3:.1f} kHz | {fc1/1e3:.2f} kHz | "
          + "/".join(f"{x:.0f}" for x in pms) + f" | {min(gms):.1f} dB | {r230:.0f} mVp-p | {r88:.0f} mVp-p |", flush=True)
