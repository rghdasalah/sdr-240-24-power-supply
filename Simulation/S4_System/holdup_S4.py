"""
holdup_S4.py - S4 option 1, T12a/b hold-up at 230 VAC/50 Hz and 115 VAC/60 Hz, 10 A, as a SEQUENTIAL ONE-WAY cascade.

Step 'pfc': the frozen S2 netlist S2_T03_LoadStep_c2.net (final S2 design, separate OVP divider, 230 V,
  250 W constant-power sink) with TEST-STIMULUS edits only (all asserted; the PFC design is unchanged):
    - kstep = 1 (no load step);
    - Vline(t) multiplied by (t < toff), toff = 8/fline = 160 ms (positive-going zero crossing of the line);
      after toff the line source is 0 V behind Rline/Lline (an AC short at the source, see doc 11 s6 limits);
    - tstop = toff + 45 ms, data saved from toff - 40 ms; measurements of the bus decay added.
  The DC-DC stage is represented by the S2 constant-power sink (250 W, I = P/max(V, 200 V)) in this step.
Step 'llc': the recorded bus V(BUS)-V(PGND) from toff - 35 ms drives the frozen S3c LLC bench (RL 2.4 Ohm);
  AC is removed at t = 35 ms in the LLC time base. Measures the time to V_out < 23.76 V and to DC OK opening.

Run: py -3.14 -I holdup_S4.py pfc230 llc230 pfc115 llc115  (115 VAC: S2_T03_LoadStep_c4.net, 60 Hz)
"""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SIM = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(SIM, "Tools")); sys.path.insert(0, os.path.join(SIM, "S3_LLC")); sys.path.insert(0, HERE)
from ltspice_run import simulate, parse_log, archive  # noqa: E402
import build_S3c  # noqa: E402
import cascade_S4  # noqa: E402

# line: (frozen S2 T03 netlist, f_line); both use the 250 W sink. AC off at toff = 8/f_line (zero crossing).
# 115 VAC added 2026-12-04 because doc 06 T12 lists 230 and 115 VAC.
LINES = {"230": ("S2_T03_LoadStep_c2.net", 50.0), "115": ("S2_T03_LoadStep_c4.net", 60.0)}
LEAD = 35e-3            # LLC replay starts 35 ms before AC removal (settling from .ic, as in the line replays)
TST_LLC = LEAD + 40e-3  # 75 ms
pfc_net = lambda v: os.path.join(HERE, f"s4h_pfc{v}.net")


def build_pfc(v="230"):
    t = open(os.path.join(SIM, "S2_PFC", LINES[v][0]), encoding="latin-1").read()
    subs = [
        (r"\.func Vline\(t\) Vpk\*sin\(2\*pi\*fline\*t\)\*limit\(\(t-ton\)/1e-6,0,1\)",
         ".func Vline(t) Vpk*sin(2*pi*fline*t)*limit((t-ton)/1e-6,0,1)*(t<toff)"),
        (r"kstep=table\(case,1,2,2,0\.5,3,2,4,0\.5\) tstep=4/fline", "kstep=1 tstep=1 toff=8/fline"),
        (r"\.param N=12 tstop=N/fline tm1=\(N-4\)/fline tm0=\(N-8\)/fline", ".param tstop=toff+45m"),
        (r"^\.tran 0 \{tstop\} \{tstep-2/fline\} 0\.2u$", ".tran 0 {tstop} {toff-40m} 0.2u"),
    ]
    for a, b in subs:
        t, n = re.subn(a, b, t, flags=re.M)
        assert n == 1, (a, n)
    t, n = re.subn(r"^\.meas .*\n", "", t, flags=re.M)
    assert n == 10, n
    m = [".meas TRAN vbus_pre AVG V(BUS,PGND) FROM {toff-2/fline} TO {toff}",
         ".meas TRAN pload_pre AVG V(BUS,PGND)*I(Bload) FROM {toff-2/fline} TO {toff}",
         ".meas TRAN vbus_off FIND V(BUS,PGND) AT {toff}",
         ".meas TRAN vbus_10 FIND V(BUS,PGND) AT {toff+10m}",
         ".meas TRAN vbus_20 FIND V(BUS,PGND) AT {toff+20m}",
         ".meas TRAN vbus_30 FIND V(BUS,PGND) AT {toff+30m}",
         ".meas TRAN vbus_40 FIND V(BUS,PGND) AT {toff+40m}",
         ".meas TRAN pload_post AVG V(BUS,PGND)*I(Bload) FROM {toff} TO {toff+20m}"]
    t = t.replace(".options plotwinsize=0", "\n".join(m) + "\n.options plotwinsize=0", 1)
    open(pfc_net(v), "w", encoding="latin-1", newline="\n").write(t)
    return pfc_net(v)


def build_llc(v="230"):
    fl = LINES[v][1]
    pwl = os.path.join(HERE, f"bus_h{v}.pwl")
    info = cascade_S4.make_pwl(pfc_net(v)[:-4] + ".raw", fl, pwl, t_len=TST_LLC + 1e-3, t_start=8 / fl - LEAD)
    net, _ = build_S3c.build("_s4h_llc" + v, rl=2.4, tst=TST_LLC, tw=10e-3, k0=7.25, s3b_meas=False)
    t = open(net, encoding="latin-1").read()
    os.remove(net)
    assert t.count(cascade_S4.OLD_VBUS) == 1
    t = t.replace(cascade_S4.OLD_VBUS, f'VBUS BUS 0 PWL file="{pwl.replace(os.sep, "/")}" Rser=10m')
    a = f"{LEAD:g}"
    m = ["* ==== S4 hold-up measurements (AC removed at t = LEAD) ====",
         f".meas TRAN vo_pre AVG V(OUT)-V(SGND) FROM {LEAD-10e-3:g} TO {a}",
         f".meas TRAN pbus_pre AVG -V(BUS)*I(VBUS) FROM {LEAD-10e-3:g} TO {a}",
         f".meas TRAN t_vo1 WHEN V(OUT)-V(SGND)=23.76 TD={a} FALL=1",
         f".meas TRAN bus_vo1 FIND V(BUS) WHEN V(OUT)-V(SGND)=23.76 TD={a} FALL=1",
         f".meas TRAN t_dok WHEN V(DOK)-V(SGND)=0.5 TD={a} FALL=1",
         f".meas TRAN bus_dok FIND V(BUS) WHEN V(DOK)-V(SGND)=0.5 TD={a} FALL=1",
         f".meas TRAN hold_1pct PARAM t_vo1-{a}",
         f".meas TRAN hold_dok PARAM t_dok-{a}",
         f".meas TRAN fsw_min MIN V(FSW) FROM {a} TO {TST_LLC:g}",
         f".meas TRAN vo_end FIND V(OUT)-V(SGND) AT {TST_LLC:g}"]
    t = t.replace(".options plotwinsize=0", "\n".join(m) + "\n.options plotwinsize=0")
    t = t.replace("S3c protection bench", f"S4 one-way cascade LLC hold-up bench (bus = s4h_pfc{v}.raw)")
    out = os.path.join(HERE, f"s4h_llc{v}.net")
    open(out, "w", encoding="latin-1", newline="\n").write(t)
    return out, info


if __name__ == "__main__":
    sf = os.path.join(HERE, "run_state_S4c.json")
    for step in sys.argv[1:]:                     # pfc230 llc230 pfc115 llc115
        kind, v = step[:3], step[3:] or "230"
        info = None
        if kind == "pfc":
            net = build_pfc(v)
        else:
            net, info = build_llc(v)
            print("PWL", info, flush=True)
        tag = "S4h_" + kind + v
        try:
            log, wall = simulate(net, timeout=1800)
        except Exception:
            lg = net[:-4] + ".log"
            if os.path.exists(lg):
                print("FAILED, archived:", archive(lg, os.path.join(ROOT, "Results", "Logs"), tag + "_FAILED"))
            raise
        r = parse_log(log)
        dst = archive(log, os.path.join(ROOT, "Results", "Logs"), tag)
        st = json.load(open(sf)) if os.path.exists(sf) else {}
        st["h_" + kind + v] = {"pwl": info, "meas": {k: list(x.values())[0] for k, x in r["meas"].items() if x},
                               "warnings": r["warnings"], "wall": wall, "log": dst}
        json.dump(st, open(sf, "w"), indent=1)
        print(f"{step}: wall {wall:.0f} s, warnings: {r['warnings'] or 'none'}", flush=True)
        for k, x in st["h_" + kind + v]["meas"].items():
            print(f"   {k} = {x}", flush=True)
