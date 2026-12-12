"""
timing_S3c.py - S3c timing bench (doc 10 s9.6 Q1): the UNCHANGED S3c/S3c_prot.sub driven by sense waveforms
recorded on the switching bench [Sim].
  B1a / B1b: replay of the WHOLE switching run e2_ref / e1b_ovl (PWL files from analyze_S3c.py, 0.5 us grid) at
             the same scaled TSCALE -> shutdown instant must match the switching bench within 0.1 ms.
  B2:        TSCALE = 1 sequences built from recorded settled windows (20 ms = two 100 Hz periods, repeated
             periodically with PWL REPEAT FOREVER; window starts at multiples of 10 ms, so the ripple phase is
             continuous at the seams). Signals are forced to the shutdown state while SD = 1.
Run: py -3.14 -I timing_S3c.py B1a B1b B2ovl B2cc12 B2ccsc B2ovp
"""
import os, sys, json, hashlib, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "Tools")); sys.path.insert(0, HERE)
from ltspice_run import simulate, parse_log, archive  # noqa: E402
import analyze_S3c as A  # noqa: E402

D = os.path.join(HERE, "S3c")
PROT = os.path.join(D, "S3c_prot.sub").replace("\\", "/")
PWLD = os.path.join(D, "pwl")
PROT_SHA = hashlib.sha256(open(os.path.join(D, "S3c_prot.sub"), "rb").read()).hexdigest()
PIN = "SHV CCI OVS DCR SD OLF CCF HOL HCC TOL TCC TRS DOK 0"
SAVE = ".save V(SHV) V(CCI) V(OVS) V(DCR) V(SD) V(OLF) V(CCF) V(HOL) V(HCC) V(TOL) V(TCC) V(TRS) V(DOK)"


def window(case, sig_k, t0, t1, dt=1e-6, scale=1.0):
    """recorded settled window -> 'REPEAT FOREVER (...) ENDREPEAT' body (time re-based to 0)"""
    rows = A.load(case, [A.SIG[sig_k - 1]], t0, t1 + 2e-6)
    pts, j, t = [], 0, t0
    while t < t1 - 1e-12:
        while j + 1 < len(rows) and rows[j + 1][0] < t:
            j += 1
        p, r = rows[j], rows[min(j + 1, len(rows) - 1)]
        f = (t - p[0]) / (r[0] - p[0]) if r[0] > p[0] else 0
        pts.append(f"{t - t0:.7g} {(p[1] + f * (r[1] - p[1])) * scale:.6g}")
        t += dt
    # LTspice requires REPEAT data to end at its first value: close the period at exactly t1 - t0 with the
    # first sample (linear seam over the last 1 us; period exactly t1 - t0)
    pts.append(f"{t1 - t0:.7g} {pts[0].split()[1]}")
    return "PWL REPEAT FOREVER (\n+ " + "\n+ ".join(" ".join(pts[i:i + 8]) for i in range(0, len(pts), 8)) + "\n+ ) ENDREPEAT"


def net_common(name, tscale, tstop, srcs, extra=()):
    L = [f"* S3c timing bench {name}: S3c_prot.sub (sha256 {PROT_SHA[:16]}) driven by recorded waveforms [Sim]",
         f"XP {PIN} S3C_PROT TSCALE={tscale:.10g} TRST=50m", f".include {PROT}"] + list(srcs) + list(extra) + [
         ".ic V(SD)=0 V(OLF)=0 V(CCF)=0 V(HOL)=0 V(HCC)=0 V(TOL)=0 V(TCC)=0 V(TRS)=0 V(DOK)=1",
         SAVE, f".tran 0 {tstop:g} 0 {min(1e-5, tstop / 1e4):g}", ".options plotwinsize=0", ".end"]
    p = os.path.join(D, name + ".net")
    open(p, "w", encoding="latin-1", newline="\n").write("\n".join(L) + "\n")
    return p


def b1(name, case, tscale):
    tst = A.ST[case]["kw"]["tst"]
    f = lambda s: os.path.join(PWLD, f"{case}_{s}_0_{int(tst*1e6)}.pwl").replace("\\", "/")
    srcs = [f"VSHV SHV 0 PWL file={f('shv')}", f"VCCI CCI 0 PWL file={f('cci')}",
            f"VOVS OVS 0 PWL file={f('ovs')}", f"VDCR DCR 0 PWL file={f('dcr')}"]
    return net_common(name, tscale, tst, srcs), tst


# B2 sequences at TSCALE = 1 (times in s). Windows: (case, t0, t1) of a settled two-period recording.
W = {"10A": ("c0_reg", 30e-3, 50e-3), "13A": ("e1b_ovl", 10e-3, 30e-3), "15A": ("e1b_ovl", 35e-3, 55e-3),
     "1p2": ("e2_ref", 10e-3, 30e-3), "short": ("e2_ref", 35e-3, 55e-3)}
SEQ = {
    # 10 A 0.5 s -> 15 A 2.9 s (R4 peak, must NOT trip) -> 10 A 1.0 s -> 13 A held (R19: trip at 3 s, hiccup)
    "B2ovl": ([(0.0, "10A"), (0.5, "15A"), (3.4, "10A"), (4.4, "13A")], 12.0),
    # 10 A 0.5 s -> 1.2 Ohm held (R20: CC 2 s -> shutdown, 1 s off, restart into the same fault)
    "B2cc12": ([(0.0, "10A"), (0.5, "1p2")], 7.0),
    # 10 A 0.5 s -> 10 mOhm short held
    "B2ccsc": ([(0.0, "10A"), (0.5, "short")], 7.0),
}


def b2(name):
    segs, tstop = SEQ[name]
    used = sorted({w for _, w in segs})
    srcs = []
    for w in used:
        case, t0, t1 = W[w]
        srcs.append(f"VS_{w} S_{w} 0 " + window(case, A.K["V(RTNS)"], t0, t1))
        srcs.append(f"VC_{w} C_{w} 0 " + window(case, A.K["V(CCIV)"], t0, t1))
    # segment selector: time-ordered
    def sel(prefix):
        e = f"V({prefix}_{segs[-1][1]})"
        for i in range(len(segs) - 2, -1, -1):
            e = f"if(time<{segs[i+1][0]:g}, V({prefix}_{segs[i][1]}), {e})"
        return e
    srcs.append(f"BSHV SHV 0 V=if(V(SD)>0.5, 0, {sel('S')})")
    srcs.append(f"BCCI CCI 0 V=if(V(SD)>0.5, 0, {sel('C')})")
    # OVP and DC OK inputs: output at its value for the active window (OVP not exercised in these sequences)
    srcs.append("VOVS OVS 0 1.94")
    srcs.append("BDCR DCR 0 V=if(V(SD)>0.5, 0, 1)")
    return net_common(name, 1.0, tstop, srcs), tstop


B2OVP_INFO = {}


def b2_ovp():
    """R21 sequence: OVS rise replayed from E3a (fault -> trip), restarted by Trigger at every restart;
    during shutdown the output decays with the no-load time constant 3470 uF x 1 kOhm [Calc]."""
    case = "e3a_ovp0"
    an = json.load(open(A.AF))[case]
    t_f, t_trip = 5e-3, an["t_sd"]
    rows = A.load(case, ["V(OVS)"], t_f, t_trip + 1e-4)
    d = os.path.join(PWLD, "b2_ovs_rise.pwl")
    # recorded rise [Sim] up to the first 2.5 V crossing t_x; beyond it the switching run had already shut down,
    # so the rise is continued for 5 ms at its mean slope over the last 2 ms before t_x [Calc] (the open-LED
    # fault keeps driving the output up until OVP acts). Without this the replay peaked at 2.5002 V for ~7 us
    # and did not set the latch (run S3c_timing_B2ovp_NOTRIP_*).
    t_x = A.first_cross(rows, 1, 2.5)
    v_x, v_0 = A.tavg(rows, 1, t_x - 0.2e-3, t_x), A.tavg(rows, 1, t_x - 2.2e-3, t_x - 2.0e-3)
    slope = (v_x - v_0) / 2e-3
    pts, t = [], t_f
    j = 0
    while t < t_x - 1e-6:
        while j + 1 < len(rows) and rows[j + 1][0] < t:
            j += 1
        pts.append(f"{t - t_f:.7e} {rows[j][1]:.6e}")
        t += 1e-6
    v_last = float(pts[-1].split()[1])
    pts.append(f"{t_x + 5e-3 - t_f:.7e} {v_last + slope * 5e-3:.6e}")
    open(d, "w").write("\n".join(pts) + "\n")
    B2OVP_INFO.update(t_x_ms=t_x * 1e3, slope_V_per_ms=slope * 1e-3, v_last=v_last)
    srcs = ["BARM ARM 0 V=time>0.5",          # the recorded rise starts at 0.5 s and restarts at every restart
            f"VRISE RISE 0 PWL file={d.replace(chr(92), '/')} Trigger=(V(ARM)>0.5)&(V(SD)<0.5)",
            # 0.5 s at 24 V before the fault, then the replayed rise; while SD: exponential decay from the trip level
            "BOVS OVS 0 V=if(time<0.5, 24/12.4, if(V(SD)>0.5, V(HOLDV)*exp(-(time-V(TSD))/3.47), V(RISE)))",
            "BTSD 0 TSD I=if(V(SD)>0.5, 0, 1e3*(time-V(TSD)))", "CTSD TSD 0 1m",
            "BHLD 0 HOLDV I=if(V(SD)>0.5, 0, 1e3*(V(OVS)-V(HOLDV)))", "CHLD HOLDV 0 1m",
            "RTSD TSD 0 1T", "RHLD HOLDV 0 1T",   # DC paths for the .op (both nodes are fed by current sources only)
            "VSHV SHV 0 0", "VCCI CCI 0 0", "BDCR DCR 0 V=V(OVS)*12.4/24"]
    return net_common("B2ovp", 1.0, 4.0, srcs), 4.0


def events(net):
    rows_k = ["V(SD)", "V(TOL)", "V(TCC)", "V(TRS)", "V(OLF)", "V(CCF)", "V(HOL)", "V(HCC)", "V(DOK)"]
    from rawstream import header, stream
    raw = net[:-4] + ".raw"; h = header(raw); c = h["col"]
    idx = {k: c[k.lower()] for k in rows_k}
    ev = {k: [] for k in rows_k}
    prev = None
    for t, r in stream(raw, 0, 1e9, h):
        if prev is not None:
            for k, i in idx.items():
                a_, b_ = prev[1][i], r[i]          # half-open test: a sample exactly at 0.5 is not missed
                if a_ < 0.5 <= b_ or a_ >= 0.5 > b_:
                    ev[k].append((round(t, 7), "rise" if b_ > a_ else "fall"))
        prev = (t, r)
    return ev


if __name__ == "__main__":
    out = os.path.join(D, "timing_S3c.json")
    res = json.load(open(out)) if os.path.exists(out) else {}
    for name in sys.argv[1:]:
        if name == "B1a":
            net, tst = b1("B1a", "e2_ref", 0.025)
        elif name == "B1b":
            net, tst = b1("B1b", "e1b_ovl", 1 / 60)
        # B1c / B1d: E1 and E4 ran with the pre-F2 subcircuit; their CC flag fed nothing electrical (timers held
        # in E1, no shutdown in E4), so replaying their recorded signals gives the final-subcircuit flag exactly
        elif name == "B1c":
            net, tst = b1("B1c", "e1_ramp", 1e3)
        elif name == "B1d":
            net, tst = b1("B1d", "e4_rst", 0.025)
        elif name == "B2ovp":
            net, tst = b2_ovp()
        else:
            net, tst = b2(name)
        try:
            log, wall = simulate(net, timeout=2400)
        except Exception:                            # keep the failed log (rule: never ignore failed runs)
            lg = net[:-4] + ".log"
            if os.path.exists(lg):
                print("FAILED, archived:", archive(lg, os.path.join(ROOT, "Results", "Logs"), "S3c_timing_" + name + "_FAILED"))
            raise
        r = parse_log(log)
        dst = archive(log, os.path.join(ROOT, "Results", "Logs"), "S3c_timing_" + name)
        res[name] = {"info": dict(B2OVP_INFO) if name == "B2ovp" else {}, "events": events(net), "wall": wall, "warnings": r["warnings"], "log": dst, "prot_sha256": PROT_SHA}
        json.dump(res, open(out, "w"), indent=1)
        print(f"{name}: wall {wall:.0f} s, warnings: {r['warnings'] or 'none'}", flush=True)
        for k, v in res[name]["events"].items():
            if v:
                print(f"   {k}: {v[:8]}", flush=True)
