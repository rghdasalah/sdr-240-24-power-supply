"""
fra_S3b.py - T11: closed-loop loop gain by series injection in the time domain [Sim].
Vinj (sine, 20 mV) between OUT1 (x, power-stage side) and FBT (y, feedback-network side): the whole loop
passes through this point (the LED bias is separate, so there is no second path). T(f) = -x/y, with x and y
taken from a least-squares fit of a + b*t + c*sin + d*cos over the last window (as char_plant.py).
Bus: pure 400 V DC (the 100 Hz ripple would disturb the low-frequency points).
Run: py -3.14 -I fra_S3b.py [load ...]   (load tags: 100, 050, 010, 300v)
"""
import os, sys, json, math, cmath
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "Tools")); sys.path.insert(0, HERE)
from ltspice_run import simulate, parse_log, archive  # noqa: E402
from rawstream import header, stream  # noqa: E402
import build_S3b  # noqa: E402

AMP = 0.02
LOADS = {"100": (2.4, 400.0, 7.25, 10e-3), "050": (4.8, 400.0, 7.22, 10e-3), "010": (24.0, 400.0, 7.16, 20e-3),
         "300v": (2.4, 300.0, 7.5, 10e-3),
         "100_cz33": (2.4, 400.0, 7.25, 10e-3), "010_cz33": (24.0, 400.0, 7.16, 20e-3), "001_cz33": (240.0, 400.0, 7.1, 40e-3)}  # RL, Vbus, V_K initial (from T08), settle; 0 % runs in burst (T08): no small-signal FRA
FINJ = [float(x) for x in os.environ.get("FINJ", "").split()] or [100, 200, 500, 1e3, 2e3, 4e3, 7e3, 10e3, 20e3]
CZ = {"100_cz33": 3.3e-9, "010_cz33": 3.3e-9, "001_cz33": 3.3e-9}   # re-check, doc 10 s8.4
FINJ_LD = {"100_cz33": [100, 500, 1e3, 2e3, 4e3, 7e3, 10e3], "010_cz33": [100, 300, 500, 1e3, 2e3, 4e3],
           "001_cz33": [30, 60, 100, 200, 500, 1e3]}


def fit(raw, t0, t1, f, cols):
    h = header(raw)
    idx = [h["col"][c] for c in cols]
    g = h["col"]["v(sgnd)"]
    w = 2 * math.pi * f
    out = []
    acc = [([[0.0] * 4 for _ in range(4)], [0.0] * 4) for _ in cols]
    prev = None
    for t, r in stream(raw, t0, t1, h):
        ys = [r[i] - r[g] for i in idx]
        if prev is not None:
            dt = t - prev[0]
            for (tt, yv) in ((prev[0], prev[1]), (t, ys)):
                ph = [1.0, tt - t0, math.sin(w * tt), math.cos(w * tt)]
                for k, (A, b) in enumerate(acc):
                    for i in range(4):
                        b[i] += 0.5 * dt * ph[i] * yv[k]
                        for j in range(4):
                            A[i][j] += 0.5 * dt * ph[i] * ph[j]
        prev = (t, ys)
    for A, b in acc:
        M = [row[:] + [bb] for row, bb in zip(A, b)]
        for i in range(4):
            p = max(range(i, 4), key=lambda k: abs(M[k][i])); M[i], M[p] = M[p], M[i]
            for k in range(4):
                if k != i:
                    fac = M[k][i] / M[i][i]
                    M[k] = [a - fac * c for a, c in zip(M[k], M[i])]
        x = [M[i][4] / M[i][i] for i in range(4)]
        out.append(complex(x[2], x[3]))
    return out


if __name__ == "__main__":
    sf = os.path.join(HERE, "S3b", "fra_S3b.json")
    res = json.load(open(sf)) if os.path.exists(sf) else {}
    for ld in (sys.argv[1:] or [k for k in LOADS if "cz33" not in k]):
        rl, vb, k0, settle = LOADS[ld]
        for f in (FINJ_LD.get(ld) if not os.environ.get("FINJ") else None) or FINJ:
            win = max((2.0 if f < 300 else 4.0) / f, 2e-3)
            tst = settle + win
            name = f"t11_{ld}_{int(f)}"
            net, w = build_S3b.build(name, rl, vb=vb, ripple=0.0, tst=tst, tw=win / 2, k0=k0, inj=(AMP, f), meas=False, cz=CZ.get(ld, 4.7e-9))
            log, wall = simulate(net, timeout=3600)
            r = parse_log(log)
            dst = archive(log, os.path.join(ROOT, "Results", "Logs"), f"S3_T11_fra_{ld}_{int(f)}")
            x, y = fit(net[:-4] + ".raw", tst - win, tst, f, ["v(out1)", "v(fbt)"])
            T = -x / y
            res[name] = {"load": ld, "f": f, "T_dB": 20 * math.log10(abs(T)), "T_deg": math.degrees(cmath.phase(T)),
                         "x": [x.real, x.imag], "y": [y.real, y.imag], "wall": wall, "warnings": r["warnings"], "log": dst}
            json.dump(res, open(sf, "w"), indent=1)
            print(f"{name}: |T| {20*math.log10(abs(T)):+6.1f} dB, phase {math.degrees(cmath.phase(T)):7.1f} deg, "
                  f"{wall:.0f} s, warnings: {r['warnings'] or 'none'}", flush=True)
