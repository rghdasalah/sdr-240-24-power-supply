"""fra_C2.py - loop gain of the L6599A LLC bench (C2) by series injection, same method as fra_S3b.py (T11):
Vinj (sine, 20 mV) between OUT1 and FBT, T(f) = -x/y from a least-squares sine fit over the last window.
Bus: pure DC (no 100 Hz ripple). Start: real soft start (C_SS = 0), then SETTLE before the window.
Run: py -3.14 -I fra_C2.py LOAD [RFMAX] [tag]     LOAD in LOADS; RFMAX default 1.69k
     env FINJ="f1 f2 ..." overrides the frequency list.  Results: C/fra_C2.json"""
import os, sys, json, math, cmath, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from ltspice_run import simulate, parse_log, archive  # noqa: E402
from fra_S3b import fit  # noqa: E402  (validated S3b fit routine)
import build_C2  # noqa: E402

AMP = 0.02
LOADS = {"100": (2.4, 400.0, 0.035, [500, 1e3, 2e3, 3e3, 4e3, 5.6e3, 8e3, 12e3]),
         "010": (24.0, 400.0, 0.045, [200, 500, 1e3, 2e3, 4e3]),
         "001": (240.0, 400.0, 0.08, [30, 60, 100, 200, 500, 1e3]),
         "300v": (2.4, 300.0, 0.035, [500, 1e3, 2e3, 4e3, 8e3])}


def build(name, rl, vb, settle, f, rfmax, extra=None):
    t = build_C2.c2_base()
    win = max((2.0 if f < 300 else 4.0) / f, 2e-3)
    tst = settle + win
    t = build_C2.sub(t, r"^VBUS BUS 0 SINE\(400 9\.55 100\) Rser=10m$", f"VBUS BUS 0 {vb} Rser=10m")
    t = build_C2.sub(t, r"^\.param Vb=\S+ RL=\S+", f".param Vb={vb} RL={rl}")
    t = build_C2.sub(t, r"^\.param TST=\S+ TW=\S+", f".param TST={tst} TW={win/2}")
    t = build_C2.sub(t, r"^Vinj FBT OUT1 0$", f"Vinj FBT OUT1 SINE(0 {AMP} {f})")
    t = build_C2.sub(t, r"^RFMX RFMIN OPC 1\.33k$", "RFMX RFMIN OPC " + rfmax)
    if vb < 380:   # test-only: keep LINE above its threshold (bus UVLO is not the subject here)
        t = build_C2.sub(t, r"^RLN1 BUS LN1 ", "VLFX LFX 0 400\nRLN1 LFX LN1 ")
    for pat, rep in (extra or []):
        t = build_C2.sub(t, pat, rep)
    p = os.path.join(HERE, f"F2_{name}.net")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(t)
    return p, tst, win


if __name__ == "__main__":
    ld = sys.argv[1]; rfmax = sys.argv[2] if len(sys.argv) > 2 else "1.69k"; tag = sys.argv[3] if len(sys.argv) > 3 else ""
    rl, vb, settle, fl = LOADS[ld]
    fl = [float(x) for x in os.environ.get("FINJ", "").split()] or fl
    sf = os.path.join(HERE, "fra_C2.json")
    res = json.load(open(sf, encoding="utf-8")) if os.path.exists(sf) else {}
    for f in fl:
        name = f"{ld}_{rfmax}{tag}_{int(f)}"
        net, tst, win = build(name, rl, vb, settle, f, rfmax)
        try:
            log, wall = simulate(net, timeout=5400)
        except Exception as e:
            print(f"{name}: FAILED {e!r:.150}", flush=True)
            continue
        r = parse_log(log)
        dst = archive(log, os.path.join(ROOT, "Results", "Logs"), f"S3C_fra_{name}")
        x, y = fit(net[:-4] + ".raw", tst - win, tst, f, ["v(out1)", "v(fbt)"])
        T = -x / y
        bur = r["meas"].get("bur_max")
        res[name] = {"load": ld, "rfmax": rfmax, "f": f, "T_dB": 20 * math.log10(abs(T)), "T_deg": math.degrees(cmath.phase(T)),
                     "wall": wall, "warnings": r["warnings"], "bur_max": list(bur.values())[0] if bur else None, "log": dst}
        json.dump(res, open(sf, "w", encoding="utf-8"), indent=1)
        print(f"{name}: |T| {20*math.log10(abs(T)):+6.1f} dB, phase {math.degrees(cmath.phase(T)):7.1f} deg, burst {res[name]['bur_max']}, "
              f"{wall:.0f} s, warnings: {r['warnings'] or 'none'}", flush=True)
        try:
            os.remove(net[:-4] + ".raw")   # keep disk use bounded (fit already taken)
        except OSError:
            pass
