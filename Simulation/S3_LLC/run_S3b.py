"""
run_S3b.py - S3b closed-loop tests T08-T10 (sequential LTspice runs, alternate solver).
  T08a/b  steady state and load regulation, 400 V + 19.1 Vp-p 100 Hz bus ripple, 0 % (1 kOhm bleed), 10, 50, 100 %
  T09     VR set for 28 V, 8.57 A (3.267 Ohm)
  T08s    start-up from zero at full load with the soft starts (rise time, overshoot)
  T10     load step 50 % -> 100 % -> 50 % (10 us edges)
Results -> S3b/run_state_S3b.json; logs archived to Results/Logs/S3_T08.., S3_T09.., S3_T10..
Run: py -3.14 -I run_S3b.py [case ...]
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "Tools")); sys.path.insert(0, HERE)
from ltspice_run import simulate, parse_log, archive  # noqa: E402
import build_S3b  # noqa: E402

STEP = [".meas TRAN v_pre AVG V(OUT)-V(SGND) FROM 10m TO 20m",
        ".meas TRAN v_dip MIN V(OUT)-V(SGND) FROM 20m TO 35m",
        ".meas TRAN v_hi AVG V(OUT)-V(SGND) FROM 30m TO 35m",
        ".meas TRAN v_ovs MAX V(OUT)-V(SGND) FROM 35m TO 50m",
        ".meas TRAN v_post AVG V(OUT)-V(SGND) FROM 45m TO 50m"]
START = [".meas TRAN t10 WHEN V(OUT)-V(SGND)=2.4 RISE=1",
         ".meas TRAN t90 WHEN V(OUT)-V(SGND)=21.6 RISE=1",
         ".meas TRAN t99 WHEN V(OUT)-V(SGND)=23.76 RISE=1",
         ".meas TRAN vmax MAX V(OUT)-V(SGND)",
         ".meas TRAN fmin_st MIN V(FSW) FROM 1m TO 200m"]
#        name          prefix  kwargs
CASES = [("t08_100", "S3_T08", dict(cz=4.7e-9, rl=2.4, k0=6.8)),
         ("t08_050", "S3_T08", dict(cz=4.7e-9, rl=4.8, k0=6.8)),
         ("t08_010", "S3_T08", dict(cz=4.7e-9, rl=24.0, k0=6.7, tst=80e-3)),
         ("t08_000", "S3_T08", dict(cz=4.7e-9, rl=1000.0, k0=6.6, tst=80e-3)),
         ("t09_28v", "S3_T09", dict(cz=4.7e-9, rl=3.267, vset=28.0, k0=6.8)),
         ("t10_step", "S3_T10", dict(cz=4.7e-9, rl=4.8, k0=6.8, step=(4.8, 20e-3, 35e-3), extra=STEP)),
         ("t08_start", "S3_T08", dict(cz=4.7e-9, rl=2.4, ic=False, ssen=1, tst=200e-3, extra=START)),
         # re-check with C_z = 3.3 nF (doc 10 s8.4, approved 2026-12-03); run explicitly by name
         ("t08_100_cz33", "S3_T08", dict(rl=2.4, k0=7.25, cz=3.3e-9)),
         ("t08_050_cz33", "S3_T08", dict(rl=4.8, k0=7.22, cz=3.3e-9)),
         ("t08_010_cz33", "S3_T08", dict(rl=24.0, k0=7.16, tst=80e-3, cz=3.3e-9)),
         ("t08_000_cz33", "S3_T08", dict(rl=1000.0, k0=4.6, tst=80e-3, cz=3.3e-9))]

if __name__ == "__main__":
    sf = os.path.join(HERE, "S3b", "run_state_S3b.json")
    state = json.load(open(sf)) if os.path.exists(sf) else {}
    sel = sys.argv[1:] or [c[0] for c in CASES if "cz33" not in c[0]]
    for name, prefix, kw in CASES:
        if name not in sel:
            continue
        net, w = build_S3b.build(name, **kw)
        log, wall = simulate(net, timeout=5400)
        r = parse_log(log)
        dst = archive(log, os.path.join(ROOT, "Results", "Logs"), f"{prefix}_{name}")
        meas = {k: list(v.values())[0] for k, v in r["meas"].items() if v}
        state[name] = {"kw": {k: (list(v) if isinstance(v, tuple) else v) for k, v in kw.items() if k != "extra"},
                       "meas": meas, "warnings": r["warnings"], "wall": wall, "log": dst}
        json.dump(state, open(sf, "w"), indent=1)
        print(f"{name}: {wall:.0f} s, warnings: {r['warnings'] or 'none'}", flush=True)
        for k in ("vo", "vo_prev", "vo1", "vo_pp", "io", "fsw", "fsw_min", "fsw_max", "bst_max", "vk", "ik",
                  "v_pre", "v_dip", "v_hi", "v_ovs", "v_post", "t10", "t90", "t99", "vmax"):
            if k in meas:
                print(f"   {k} = {meas[k]:.6g}", flush=True)
