"""
char_plant.py - S3b pre-design characterisation [Sim-char]: small-signal control-to-output transfer of the
S3a LLC power stage, G_vf(f_inj) = v_o1 / f_sw (V/Hz), measured by frequency modulation in the time domain.

Bench: the approved S3a power stage (build_S3.py) with its PULSE gate sources replaced by a behavioural
VCO: a phase integrator (current f(t) into 1 F -> V(PHI) = cycles) and two gate sources that switch on the
fractional phase with the fixed 250 ns dead time (12 V, 5 Ohm, as in S3a). f(t) = f0 + df*sin(2 pi f_inj t).
This VCO core is the one proposed for the S3b controller (Documentation/10 s7).

Measurement: V(OUT1) - V(SGND) (the proposed feedback sense point, before the post filter) over the last
window W = max(2/f_inj, 1 ms); least-squares fit of a + b*t + c*sin + d*cos (the linear term removes the
residual settling drift); G = (c + j d) / df.  Alternate solver (S3a: normal solver failed once).
Run: py -3.14 -I char_plant.py            (results -> plant_fra.json + printed table)
"""
import os, sys, re, json, math, cmath
HERE = os.path.dirname(os.path.abspath(__file__))
S3 = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(S3, "..", "Tools")); sys.path.insert(0, S3)
from ltspice_run import simulate, parse_log, archive  # noqa: E402
from rawstream import header, stream  # noqa: E402
import build_S3  # noqa: E402

# operating points: tag, label, Vbus, RL, f0 [Hz] (S3a: 24 V points), df [Hz], settle time [s]
OPS = [("op1", "400 V, 10 A (2.4 Ohm)", 400.0, 2.4, 101.0e3, 1000.0, 4e-3),
       ("op2", "400 V, 5 A (4.8 Ohm)", 400.0, 4.8, 102.8e3, 1000.0, 4e-3),
       ("op3", "400 V, 1 A (24 Ohm)", 400.0, 24.0, 106.0e3, 1000.0, 10e-3),
       ("op4", "300 V, 10 A (2.4 Ohm), hold-up end", 300.0, 2.4, 67.5e3, 500.0, 4e-3),
       ("op5", "400 V, 0.1 A (240 Ohm)", 400.0, 240.0, 110.0e3, 1000.0, 20e-3)]
FINJ = [float(x) for x in os.environ.get("FINJ", "").split()] or [100.0, 300.0, 1e3, 2e3, 5e3, 10e3]


def netlist_for(op, finj):
    tag, label, vb, rl, f0, df, ts = op
    case = ("pfra", label, vb, rl, [f0 / 1e3])
    asc, net, w, vo0 = build_S3.build(case)
    t = open(net, encoding="latin-1").read()
    win = max(2.0 / finj, 1e-3)
    tst = ts + win
    t = re.sub(r"^\.step param fsw list .*$", f".param fsw={f0:g}", t, flags=re.M)
    t = re.sub(r"^VGH .*$", "BGH GHB SW V=if((V(PHI)-floor(V(PHI)))>Td*f0 & (V(PHI)-floor(V(PHI)))<0.5, 12, 0) tripdv=1 tripdt=5n\nRGH GHB GH 5", t, flags=re.M)
    t = re.sub(r"^VGL .*$", "BGL GLB 0 V=if((V(PHI)-floor(V(PHI)))>0.5+Td*f0, 12, 0) tripdv=1 tripdt=5n\nRGL GLB GL 5", t, flags=re.M)
    vco = (f"* behavioural VCO core: phase integrator (V(PHI) = number of switching cycles)\n"
           f"Bphi 0 PHI I=f0+df*sin(2*pi*finj*time)\nCphi PHI 0 1\nRphi PHI 0 1e15\n"
           f".param f0={f0:g} df={df:g} finj={finj:g}\n")
    t = t.replace(".options plotwinsize=0", vco + ".options plotwinsize=0\n.options solver=alt")
    t = re.sub(r"^\.param TST=.*$", f".param TST={tst:g}", t, flags=re.M)
    t = t.replace(".ic V(SW)={Vb/2}", ".ic V(PHI)=0 V(SW)={Vb/2}")
    t = re.sub(r"^\.save .*$", ".save V(OUT1) V(SGND) V(PHI)", t, flags=re.M)
    t = re.sub(r"^\.meas .*\n", "", t, flags=re.M)
    name = os.path.join(HERE, f"C8_plant_{tag}_{int(finj)}.net")
    open(name, "w", encoding="latin-1", newline="\n").write(t)
    return name, tst, win


def fit(raw, t0, t1, finj):
    h = header(raw)
    c1, c0 = h["col"]["v(out1)"], h["col"]["v(sgnd)"]
    # least squares on [1, t, sin, cos] with trapezoid weights (non-uniform time steps)
    n = 4
    A = [[0.0] * n for _ in range(n)]
    b = [0.0] * n
    prev = None
    w = 2 * math.pi * finj
    for t, r in stream(raw, t0, t1, h):
        y = r[c1] - r[c0]
        if prev is not None:
            dt = t - prev[0]
            for (tt, yy) in ((prev[0], prev[1]), (t, y)):
                ph = [1.0, tt - t0, math.sin(w * tt), math.cos(w * tt)]
                for i in range(n):
                    b[i] += 0.5 * dt * ph[i] * yy
                    for j in range(n):
                        A[i][j] += 0.5 * dt * ph[i] * ph[j]
        prev = (t, y)
    # solve 4x4 (Gauss)
    M = [row[:] + [bb] for row, bb in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(M[k][i])); M[i], M[p] = M[p], M[i]
        for k in range(n):
            if k != i:
                f = M[k][i] / M[i][i]
                M[k] = [a - f * c for a, c in zip(M[k], M[i])]
    x = [M[i][n] / M[i][i] for i in range(n)]
    return x  # a, slope, c(sin), d(cos)


if __name__ == "__main__":
    res = json.load(open(os.path.join(HERE, "plant_fra.json"))) if os.path.exists(os.path.join(HERE, "plant_fra.json")) else {}
    tags = sys.argv[1:] or [o[0] for o in OPS]
    for op in OPS:
        if op[0] not in tags:
            continue
        for finj in FINJ:
            key = f"{op[0]}_{int(finj)}"
            net, tst, win = netlist_for(op, finj)
            log, wall = simulate(net, timeout=3600)
            r = parse_log(log)
            dst = archive(log, os.path.join(ROOT, "Results", "Logs"), f"S3_C8_plant_{key}")
            a, slope, c, d = fit(net[:-4] + ".raw", tst - win, tst, finj)
            g = complex(c, d) / op[5]
            res[key] = {"op": op[1], "finj": finj, "f0": op[4], "vo": a, "drift_V_per_s": slope,
                        "mag_V_per_kHz": abs(g) * 1e3, "phase_deg": math.degrees(cmath.phase(g)),
                        "wall": wall, "warnings": r["warnings"], "log": dst}
            print(f"{key}: Vo {a:.3f} V, |G| {abs(g)*1e3:.4f} V/kHz, phase {math.degrees(cmath.phase(g)):7.1f} deg, "
                  f"drift {slope:+.3f} mV/ms, {wall:.0f} s, warnings: {r['warnings'] or 'none'}", flush=True)
            json.dump(res, open(os.path.join(HERE, "plant_fra.json"), "w"), indent=1)
