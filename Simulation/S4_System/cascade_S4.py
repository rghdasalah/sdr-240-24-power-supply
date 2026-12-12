"""
cascade_S4.py - S4 option 1 (user decision 2026-12-04): SEQUENTIAL, ONE-WAY COUPLED stage cascade.

  PFC (S2, frozen) --recorded V(BUS)-V(PGND)--> LLC (S3c, frozen) as an ideal PWL bus source.

The LLC netlist is the frozen S3c bench from build_S3c.build(); exactly one line is changed (asserted):
    VBUS BUS 0 SINE(400 9.55 100) Rser=10m   ->   VBUS BUS 0 PWL file=<bus_*.pwl> Rser=10m
plus measurement lines appended (po, eta). Nothing feeds back into the PFC run.

Load consistency (doc 11 s6): the S2 T01 runs used a constant-power sink of 250 W (cases 1, 2, 4) and
225 W at 88 VAC (case 3, derated 90 %). The LLC replays therefore use RL = 2.4 Ohm (10 A) and
RL = 24/9 Ohm (9 A) at 88 VAC. The LLC input power is measured (pbus) and compared with the sink.

Run: py -3.14 -I cascade_S4.py CASE [CASE ...]   (cases: r230 r115 r88 r264, or 'pwl' to only write PWL files)
"""
import os, sys, json, re, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SIM = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(SIM, "Tools")); sys.path.insert(0, os.path.join(SIM, "S3_LLC"))
import rawstream  # noqa: E402
from ltspice_run import simulate, parse_log, archive  # noqa: E402
import build_S3c  # noqa: E402

TST, DT = 50e-3, 0.5e-6
# case: (S2 T01 raw, f_line, RL, S2 sink power [W])
CASES = {
    "r115": ("S2_T01_Steady_c1.raw", 60.0, 2.4, 250.0),
    "r230": ("S2_T01_Steady_c2.raw", 50.0, 2.4, 250.0),
    "r88":  ("S2_T01_Steady_c3.raw", 60.0, 24.0 / 9.0, 225.0),
    "r264": ("S2_T01_Steady_c4.raw", 50.0, 2.4, 250.0),
}
OLD_VBUS = "VBUS BUS 0 SINE(400 9.55 100) Rser=10m"


def make_pwl(raw, fline, out, t_len=TST + 1e-3, dt=DT, t_start=None):
    """Linear interpolation of V(BUS)-V(PGND) on a dt grid from t_start (default: S2 window tm1 = 8/fline)."""
    hdr = rawstream.header(raw)
    cb, cp = hdr["col"]["v(bus)"], hdr["col"]["v(pgnd)"]
    ts = 8.0 / fline if t_start is None else t_start
    n = int(round(t_len / dt))
    k, prev = 0, None
    vmin, vmax, acc = 1e9, -1e9, 0.0
    with open(out, "w", newline="\n") as f:
        for t, r in rawstream.stream(raw, ts - 1e-5, ts + t_len + 1e-5, hdr):
            v = r[cb] - r[cp]
            if prev is not None:
                tp, vp = prev
                while k <= n and ts + k * dt <= t:
                    tg = ts + k * dt
                    vg = vp + (v - vp) * (tg - tp) / (t - tp) if t > tp else v
                    f.write(f"{k*dt:.7g} {vg:.6f}\n")
                    vmin, vmax, acc = min(vmin, vg), max(vmax, vg), acc + vg
                    k += 1
            prev = (t, v)
    assert k == n + 1, ("PWL short", k, n)
    return dict(t_start=ts, points=k, vmin=vmin, vmax=vmax, vavg=acc / k)


def build(case):
    raw, fline, rl, psink = CASES[case]
    pwl = os.path.join(HERE, f"bus_{case}.pwl")
    info = make_pwl(os.path.join(SIM, "S2_PFC", raw), fline, pwl)
    tw = round(1.0 / fline, 6)                                          # one full line cycle per window
    net, _ = build_S3c.build("_s4c_" + case, rl=rl, tst=TST, tw=tw, k0=7.25, s3b_meas=True)
    t = open(net, encoding="latin-1").read()
    os.remove(net)
    assert t.count(OLD_VBUS) == 1, "VBUS line not found exactly once"
    t = t.replace(OLD_VBUS, f'VBUS BUS 0 PWL file="{pwl.replace(os.sep, "/")}" Rser=10m')
    m = ["* ==== S4 cascade measurements ====",
         ".meas TRAN po AVG (V(OUT)-V(RTNS))*(V(OUT)-V(RTNS))/RL FROM {TST-TW} TO {TST}",
         ".meas TRAN eta_llc PARAM po/pbus",
         ".meas TRAN vbus_avg AVG V(BUS) FROM {TST-TW} TO {TST}",
         ".meas TRAN vbus_pp PP V(BUS) FROM {TST-TW} TO {TST}"]
    t = t.replace(".options plotwinsize=0", "\n".join(m) + "\n.options plotwinsize=0")
    t = t.replace("S3c protection bench", f"S4 one-way cascade LLC bench ({case}, bus = S2 {raw})")
    out = os.path.join(HERE, f"s4c_{case}.net")
    open(out, "w", encoding="latin-1", newline="\n").write(t)
    return out, info


if __name__ == "__main__":
    sf = os.path.join(HERE, "run_state_S4c.json")
    st = json.load(open(sf)) if os.path.exists(sf) else {}
    for case in sys.argv[1:]:
        t0 = time.time()
        net, info = build(case)
        print(f"{case}: PWL {info} built in {time.time()-t0:.0f} s", flush=True)
        try:
            log, wall = simulate(net, timeout=1200)
        except Exception:
            lg = net[:-4] + ".log"
            if os.path.exists(lg):
                print("FAILED, archived:", archive(lg, os.path.join(ROOT, "Results", "Logs"), "S4c_" + case + "_FAILED"))
            raise
        r = parse_log(log)
        dst = archive(log, os.path.join(ROOT, "Results", "Logs"), "S4c_" + case)
        st[case] = {"case": CASES[case], "pwl": info, "meas": {k: list(v.values())[0] for k, v in r["meas"].items() if v},
                    "warnings": r["warnings"], "wall": wall, "log": dst}
        json.dump(st, open(sf, "w"), indent=1)
        print(f"{case}: wall {wall:.0f} s, warnings: {r['warnings'] or 'none'}", flush=True)
        for k, v in st[case]["meas"].items():
            print(f"   {k} = {v}", flush=True)
