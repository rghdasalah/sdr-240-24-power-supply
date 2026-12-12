"""
run_S3c.py - S3c switching-bench runs (doc 10 s9.6), strictly sequential.
Run: py -3.14 -I run_S3c.py CASE [CASE ...]   -> S3c/run_state_S3c.json, logs Results/Logs/S3c_<case>_<stamp>.log
Every case prints its wall time and log warnings; the .raw files stay in S3c/ for analyze_S3c.py.
"""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "Tools")); sys.path.insert(0, HERE)
from ltspice_run import simulate, parse_log, archive  # noqa: E402
import build_S3c  # noqa: E402

G10 = 1 / 2.4                       # 10 A at 24 V
def g_extra(i):                     # extra conductance for I_out = i at 24 V on top of RL = 2.4 Ohm
    return i / 24.0 - G10

E2_PROF = [(0, 0), (5e-3, 0), (5.01e-3, 1 / 1.2 - G10), (60e-3, 1 / 1.2 - G10)]
CASES = {
    # S3b regression (= A3 calibration case 1) and relaxed-step steady-state calibration
    "c0_reg":   dict(rl=2.4, k0=7.25, s3b_meas=True, maxstep="40n"),
    "c1_cal":   dict(rl=2.4, k0=7.25, s3b_meas=True, maxstep=None),
    # E2: 10 A -> 1.2 Ohm step (5 ms) -> 10 mOhm short (30 ms); CC timer 2 s x 0.025 = 50 ms
    "e2_ref":   dict(rl=2.4, gprof=E2_PROF, short=30e-3, tscale=0.025, tst=60e-3, fast_save=True, maxstep="40n"),
    "e2_cal":   dict(rl=2.4, gprof=E2_PROF, short=30e-3, tscale=0.025, tst=60e-3, fast_save=True, maxstep=None),
    # E1: load-line ramp 2.4 -> 1.2 -> 2.4 Ohm (timers held: TSCALE 1e3)
    "e1_ramp":  dict(rl=2.4, gprof=[(0, 0), (10e-3, 0), (40e-3, 1 / 1.2 - G10), (50e-3, 1 / 1.2 - G10),
                                    (80e-3, 0), (85e-3, 0)], tscale=1e3, tst=85e-3),
    # E1b: 10 A -> 13 A (5 ms) -> 15 A (30 ms); overload timer 3 s x (1/60) = 50 ms
    "e1b_ovl":  dict(rl=2.4, gprof=[(0, 0), (5e-3, 0), (5.01e-3, g_extra(13)), (30e-3, g_extra(13)),
                                    (30.01e-3, g_extra(15)), (62e-3, g_extra(15))], tscale=1 / 60, tst=62e-3),
    # E3: OVP, opto LED disconnected at 5 ms; restart after 1 s x 0.01 = 10 ms
    "e3a_ovp0": dict(rl=1000.0, k0=4.70, ledopen=5e-3, tscale=0.01, tst=35e-3),
    "e3b_ovp10": dict(rl=2.4, k0=7.25, ledopen=5e-3, tscale=0.01, tst=30e-3),
    # E4: restart into a persistent short from the discharged state (D5a); CC timer 50 ms (not reached)
    "e4_rst":   dict(rl=2.4, short=0.0, ic=False, pss0=1, tscale=0.025, tst=30e-3),
}

if __name__ == "__main__":
    sf = os.path.join(HERE, "S3c", "run_state_S3c.json")
    st = json.load(open(sf)) if os.path.exists(sf) else {}
    for name in sys.argv[1:]:
        kw = dict(CASES[name])
        pss0 = kw.pop("pss0", 0)
        if "maxstep" in kw and kw["maxstep"] is None:
            ms = None
        else:
            ms = kw.pop("maxstep", "40n")
        kw.pop("maxstep", None)
        net, w = build_S3c.build(name, maxstep=ms, **kw)
        if pss0:
            txt = open(net, encoding="latin-1").read()
            txt = txt.replace("V(PSS)=0", "V(PSS)=1")
            open(net, "w", encoding="latin-1", newline="\n").write(txt)
        try:
            log, wall = simulate(net, timeout=2400)   # ~4.5x the longest normal case (539 s); a stall fails fast
        except Exception as e:                       # keep the failed log (rule: never ignore failed runs)
            lg = net[:-4] + ".log"
            if os.path.exists(lg):
                print("FAILED, archived:", archive(lg, os.path.join(ROOT, "Results", "Logs"), "S3c_" + name + "_FAILED"))
            raise
        r = parse_log(log)
        dst = archive(log, os.path.join(ROOT, "Results", "Logs"), "S3c_" + name)
        it = re.search(r"Total iterations: (\d+)", r["text"])
        st[name] = {"kw": {k: v for k, v in CASES[name].items() if k != "gprof"}, "gprof": CASES[name].get("gprof"),
                    "maxstep": ms, "meas": {k: list(v.values())[0] for k, v in r["meas"].items() if v},
                    "warnings": r["warnings"], "wall": wall, "iterations": int(it.group(1)) if it else None,
                    "log": dst, "raw": net[:-4] + ".raw"}
        json.dump(st, open(sf, "w"), indent=1)
        print(f"{name}: wall {wall:.0f} s, iterations {st[name]['iterations']}, maxstep {ms}, "
              f"warnings: {r['warnings'] or 'none'}", flush=True)
