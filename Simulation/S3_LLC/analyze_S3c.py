"""
analyze_S3c.py - post-processing of the S3c switching runs (reads the .raw files with Tools/rawstream.py) [Sim].
Run: py -3.14 -I analyze_S3c.py CASE [CASE ...]   -> S3c/analysis_S3c.json (+ PWL replay files for the timing bench)
I_out is the shunt current V(RTNS,SGND)/3 mOhm (includes output-capacitor discharge into a short).
"I_filt" re-computes the 1 ms RC filter of S3c_prot.sub from that signal (the sub's internal node is not saved).
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
from rawstream import header, stream  # noqa: E402

ST = json.load(open(os.path.join(HERE, "S3c", "run_state_S3c.json")))
AF = os.path.join(HERE, "S3c", "analysis_S3c.json")


def load(case, sigs, t0=0.0, t1=1e9, dec=None):
    raw = ST[case]["raw"]
    h = header(raw)
    c = h["col"]
    idx = [c[s.lower()] for s in sigs]
    g = c["v(sgnd)"]
    out = []
    last = -1.0
    for t, r in stream(raw, t0, t1, h):
        if dec and t - last < dec:
            continue
        last = t
        row = [t]
        for s, i in zip(sigs, idx):
            v = r[i]
            if s.lower().startswith("v(") and s.lower() not in ("v(bus)", "v(sw)", "v(gl)", "v(och)", "v(pss)", "v(fsw)", "v(bst)"):
                v -= r[g]                      # secondary signals relative to SGND
            row.append(v)
        out.append(row)
    return out


def col(rows, k):
    return [r[k] for r in rows]


def first_cross(rows, k, thr, t_from=0.0, rising=True):
    prev = None
    for r in rows:
        if r[0] < t_from:
            prev = r; continue
        if prev is not None:
            a, b = prev[k], r[k]
            if (rising and a < thr <= b) or ((not rising) and a > thr >= b):
                f = (thr - a) / (b - a) if b != a else 0
                return prev[0] + f * (r[0] - prev[0])
        prev = r
    return None


def at(rows, k, t):
    for p, r in zip(rows, rows[1:]):
        if p[0] <= t <= r[0]:
            f = (t - p[0]) / (r[0] - p[0]) if r[0] > p[0] else 0
            return p[k] + f * (r[k] - p[k])
    return None


def tavg(rows, k, t0, t1):
    s = w = 0.0
    for p, r in zip(rows, rows[1:]):
        if r[0] <= t0 or p[0] >= t1:
            continue
        a, b = max(p[0], t0), min(r[0], t1)
        s += 0.5 * (p[k] + r[k]) * (b - a); w += b - a
    return s / w if w else None


def frac_true(rows, k, t0, t1, thr=0.5):
    on = tot = 0.0
    for p, r in zip(rows, rows[1:]):
        if r[0] <= t0 or p[0] >= t1:
            continue
        dt = min(r[0], t1) - max(p[0], t0)
        tot += dt; on += dt if p[k] > thr else 0
    return on / tot if tot else None


def wmax(rows, k, t0, t1, f=max):
    v = [r[k] for r in rows if t0 <= r[0] <= t1]
    return f(v) if v else None


def rc_filter(rows, k, tau):
    y, out, prev = None, [], None
    for r in rows:
        if y is None:
            y = r[k]
        else:
            dt = r[0] - prev
            a = 1 - math.exp(-dt / tau)
            y += a * (r[k] - y)
        prev = r[0]; out.append(y)
    return out


def steady(rows, keys, w1, w2):
    """two-window steady-state check: means and relative change (s9.6 Q1 check 3)"""
    res = {}
    for name, k in keys.items():
        m1, m2 = tavg(rows, k, *w1), tavg(rows, k, *w2)
        res[name] = {"w1": m1, "w2": m2, "rel_change_pct": (100 * (m2 - m1) / m1) if m1 else None}
    return res


def write_pwl(rows, k, path, t0, t1, dt=0.5e-6, scale=1.0):
    """uniform resample of column k between t0 and t1, time re-based to 0, for the timing bench"""
    pts, j, t = [], 0, t0
    while t <= t1:
        while j + 1 < len(rows) and rows[j + 1][0] < t:
            j += 1
        if j + 1 < len(rows):
            p, r = rows[j], rows[j + 1]
            f = (t - p[0]) / (r[0] - p[0]) if r[0] > p[0] else 0
            v = p[k] + f * (r[k] - p[k])
        else:
            v = rows[-1][k]
        pts.append(f"{t - t0:.7e} {v * scale:.7e}")
        t += dt
    open(path, "w").write("\n".join(pts) + "\n")
    return len(pts)


SIG = ["V(OUT)", "V(OUT1)", "V(RTNS)", "V(K)", "V(REF)", "V(SS)", "V(FSW)", "V(BST)", "V(OCH)", "V(PSS)",
       "V(SD)", "V(OLF)", "V(CCF)", "V(HOL)", "V(HCC)", "V(TOL)", "V(TCC)", "V(TRS)", "V(DOK)", "V(OVS)",
       "V(DCR)", "V(CCO)", "V(CCIV)", "I(Lr)", "I(Dss)", "I(Dcc)"]
K = {s: i + 1 for i, s in enumerate(SIG)}


def pk(case, sig, t0, t1, mode="absmax"):
    """full-resolution streaming peak (no decimation)"""
    raw = ST[case]["raw"]; h = header(raw); c = h["col"]; g = c["v(sgnd)"]
    best = None
    for t, r in stream(raw, t0, t1, h):
        if sig == "IOUT":
            v = (r[c["v(rtns)"]] - r[g]) / 3e-3
        else:
            v = r[c[sig.lower()]] - (r[g] if sig.startswith("V(") else 0.0)
        if mode == "absmax":
            v = abs(v)
        if best is None or (v < best if mode == "min" else v > best):
            best = v
    return best


def base(case, t0=0.0, t1=1e9, extra=()):
    rows = load(case, SIG + list(extra), t0, t1, dec=1e-6)
    for r in rows:
        r.append(r[K["V(RTNS)"]] / 3e-3)      # I_out
    return rows, len(SIG) + len(extra) + 1


def evt(rows, k, thr=0.5, t_from=0.0, rising=True):
    return first_cross(rows, k, thr, t_from, rising)


def pwl_set(rows, case, t0, t1, iout_k):
    d = os.path.join(HERE, "S3c", "pwl"); os.makedirs(d, exist_ok=True)
    n = {}
    for nm, k in (("shv", K["V(RTNS)"]), ("cci", K["V(CCIV)"]), ("ovs", K["V(OVS)"]), ("dcr", K["V(DCR)"])):
        n[nm] = write_pwl(rows, k, os.path.join(d, f"{case}_{nm}_{int(t0*1e6)}_{int(t1*1e6)}.pwl"), t0, t1)
    return n


def an_reg(case):
    rows, io = base(case, 40e-3, 50e-3)
    m = ST[case]["meas"]
    return {"vo": m.get("vo"), "vo1": m.get("vo1"), "vo_pp": m.get("vo_pp"), "fsw": m.get("fsw"), "vk": m.get("vk"),
            "ilr_pk_last10ms": pk(case, "I(Lr)", 40e-3, 50e-3),
            "sd_max": wmax(rows, K["V(SD)"], 40e-3, 50e-3), "och_max": wmax(rows, K["V(OCH)"], 40e-3, 50e-3),
            "dcc_max": wmax(rows, K["I(Dcc)"], 40e-3, 50e-3), "wall": ST[case]["wall"], "iterations": ST[case]["iterations"]}


def switching_metrics(case, t_ev, span=2e-3):
    """ZVS / dead time / edge counts around an event (fast-save runs only)."""
    rows = load(case, ["V(SW)", "V(GH)", "V(GL)", "V(BUS)", "I(D1)", "I(D2)", "I(Lr)", "V(OCH)"], t_ev - span, t_ev + span)
    sw, gh, gl, bus, d1, d2, ilr, och = range(1, 9)
    vgs_h = [(r[0], r[gh] - r[sw]) for r in rows]
    on_l = [];
    on_h = []
    for p, r in zip(rows, rows[1:]):
        if p[gl] < 5 <= r[gl]:
            on_l.append((r[0], r[sw]))                 # V_DS(low) at low-side turn-on
        if (p[gh] - p[sw]) < 5 <= (r[gh] - r[sw]):
            on_h.append((r[0], r[bus] - r[sw]))        # V_DS(high) at high-side turn-on
    # dead time: high-side off (Vgs falls through 5 V) -> next low-side on
    offs_h = [r[0] for p, r in zip(rows, rows[1:]) if (p[gh] - p[sw]) >= 5 > (r[gh] - r[sw])]
    dts = []
    for t_off in offs_h:
        nxt = [t for t, _ in on_l if t > t_off]
        if nxt:
            dts.append(nxt[0] - t_off)
    return {"n_low_on": len(on_l), "n_high_on": len(on_h),
            "vds_low_on_max": max((abs(v) for _, v in on_l), default=None),
            "vds_high_on_max": max((abs(v) for _, v in on_h), default=None),
            "deadtime_mean_ns": (sum(dts) / len(dts) * 1e9) if dts else None,
            "deadtime_min_ns": (min(dts) * 1e9) if dts else None,
            "id_pk": max(max(abs(r[d1]), abs(r[d2])) for r in rows),
            "ilr_pk": max(abs(r[ilr]) for r in rows),
            "high_on_times": [t for t, _ in on_h]}


def an_e2(case):
    rows, io = base(case)
    t_step, t_sc = 5e-3, 30e-3
    r = {"t_cc_flag": evt(rows, K["V(CCF)"], t_from=t_step), "t_ocp_first_after_short": evt(rows, K["V(OCH)"], t_from=t_sc),
         "t_ocp_first_after_step": evt(rows, K["V(OCH)"], t_from=t_step),
         "t_burst_first": evt(rows, K["V(BST)"], t_from=t_step), "t_sd": evt(rows, K["V(SD)"], t_from=t_step),
         "t_dok_open": evt(rows, K["V(DOK)"], t_from=t_step, rising=False)}
    r["cc_timer_ms"] = (r["t_sd"] - r["t_cc_flag"]) * 1e3 if r["t_sd"] and r["t_cc_flag"] else None
    r["step"] = {"ilr_pk": pk(case, "I(Lr)", t_step, t_step + 2e-3),
                 "iout_pk": pk(case, "IOUT", t_step, t_step + 2e-3, "max"), "vout_min": pk(case, "V(OUT)", t_step, t_step + 2e-3, "min")}
    r["short"] = {"ilr_pk": pk(case, "I(Lr)", t_sc, t_sc + 2e-3),
                  "iout_pk": pk(case, "IOUT", t_sc, t_sc + 2e-3, "max"), "vout_min": pk(case, "V(OUT)", t_sc, t_sc + 2e-3, "min")}
    keys = {"iout": io, "vout": K["V(OUT)"], "fsw": K["V(FSW)"], "vk": K["V(K)"], "cco": K["V(CCO)"]}
    r["steady_cc_1p2ohm"] = steady(rows, keys, (10e-3, 20e-3), (20e-3, 30e-3))
    r["steady_short"] = steady(rows, keys, (35e-3, 45e-3), (45e-3, 55e-3))
    for nm, (a, b) in (("cc_1p2ohm", (10e-3, 30e-3)), ("short", (35e-3, 55e-3))):
        r["flags_" + nm] = {"ccf_frac": frac_true(rows, K["V(CCF)"], a, b), "hcc_min": wmax(rows, K["V(HCC)"], a, b, min),
                            "olf_frac": frac_true(rows, K["V(OLF)"], a, b), "burst_frac": frac_true(rows, K["V(BST)"], a, b),
                            "cci_min_A": wmax(rows, K["V(CCIV)"], a, b, min), "och_frac": frac_true(rows, K["V(OCH)"], a, b),
                            "idss_max": wmax(rows, K["I(Dss)"], a, b), "vss_minus_vref_max": max(x[K["V(SS)"]] - x[K["V(REF)"]] for x in rows if a <= x[0] <= b),
                            "iout_mean": tavg(rows, io, a, b), "vout_mean": tavg(rows, K["V(OUT)"], a, b)}
    # switching detail around both events (timestep calibration)
    r["sw_step"] = switching_metrics(case, t_step)
    r["sw_short"] = switching_metrics(case, t_sc)
    if r["t_ocp_first_after_short"]:
        r["cycles_short_to_ocp"] = sum(1 for t in r["sw_short"]["high_on_times"] if t_sc < t < r["t_ocp_first_after_short"])
    for k in ("sw_step", "sw_short"):
        r[k].pop("high_on_times")
    r["pwl"] = pwl_set(rows, case, 0.0, ST[case]["kw"]["tst"], io)
    return r


def an_e1(case):
    rows, io = base(case)
    filt = rc_filter(rows, io, 1e-3)
    for rr, f in zip(rows, filt):
        rr.append(f)
    fk = io + 1
    r = {}
    for nm, k in (("olf", K["V(OLF)"]), ("ccf", K["V(CCF)"]), ("dok", K["V(DOK)"])):
        for edge, rising in (("on", True), ("off", False)):
            if nm == "dok":
                rising = not rising            # DOK: "on" = contact opens (falling), "off" = closes again
            t = evt(rows, k, t_from=10e-3, rising=rising)
            r[f"{nm}_{edge}"] = None if t is None else {"t_ms": t * 1e3, "iout": at(rows, io, t), "ifilt": at(rows, fk, t),
                                                        "vout": at(rows, K["V(OUT)"], t), "dcr": at(rows, K["V(DCR)"], t)}
    t15 = first_cross(rows, io, 15.0, 10e-3)
    r["at_15A"] = {"t_ms": t15 * 1e3, "vout": at(rows, K["V(OUT)"], t15), "vout1": at(rows, K["V(OUT1)"], t15),
                   "ccf": at(rows, K["V(CCF)"], t15), "och_max_before": wmax(rows, K["V(OCH)"], 10e-3, t15),
                   "ilr_pk_near": pk(case, "I(Lr)", t15 - 0.2e-3, t15 + 0.2e-3),
                   "fsw": at(rows, K["V(FSW)"], t15)}
    r["och_max"] = wmax(rows, K["V(OCH)"], 1e-3, 85e-3); r["bst_max"] = wmax(rows, K["V(BST)"], 1e-3, 85e-3)
    r["sd_max"] = wmax(rows, K["V(SD)"], 0, 85e-3)
    r["foldback"] = [(round(t * 1e3, 1), at(rows, io, t), at(rows, K["V(OUT)"], t)) for t in [x * 1e-3 for x in range(30, 52, 2)]]
    r["iout_hold"] = {"mean": tavg(rows, io, 40e-3, 50e-3), "min": wmax(rows, io, 40e-3, 50e-3, min), "max": wmax(rows, io, 40e-3, 50e-3)}
    r["vout_hold"] = tavg(rows, K["V(OUT)"], 40e-3, 50e-3)
    return r


def an_e1b(case):
    rows, io = base(case)
    r = {"t_olf": evt(rows, K["V(OLF)"], t_from=5e-3), "t_sd": evt(rows, K["V(SD)"], t_from=5e-3),
         "t_dok_open": evt(rows, K["V(DOK)"], t_from=5e-3, rising=False), "t_ccf": evt(rows, K["V(CCF)"], t_from=5e-3),
         "och_max": wmax(rows, K["V(OCH)"], 1e-3, 62e-3), "bst_max": wmax(rows, K["V(BST)"], 1e-3, 62e-3)}
    r["ovl_timer_ms"] = (r["t_sd"] - r["t_olf"]) * 1e3 if r["t_sd"] and r["t_olf"] else None
    keys = {"iout": io, "vout": K["V(OUT)"], "fsw": K["V(FSW)"], "vk": K["V(K)"]}
    r["steady_13A"] = steady(rows, keys, (10e-3, 20e-3), (20e-3, 30e-3))
    r["steady_15A"] = steady(rows, keys, (35e-3, 45e-3), (45e-3, 55e-3))
    for nm, (a, b) in (("13A", (10e-3, 30e-3)), ("15A", (35e-3, 55e-3))):
        r["flags_" + nm] = {"olf_frac": frac_true(rows, K["V(OLF)"], a, b), "hol_min": wmax(rows, K["V(HOL)"], a, b, min),
                            "ccf_max": wmax(rows, K["V(CCF)"], a, b), "cci_max_A": wmax(rows, K["V(CCIV)"], a, b),
                            "iout_min": wmax(rows, io, a, b, min), "iout_max": wmax(rows, io, a, b),
                            "vout_min": wmax(rows, K["V(OUT)"], a, b, min), "vout_max": wmax(rows, K["V(OUT)"], a, b),
                            "ilr_pk": pk(case, "I(Lr)", a, b),
                            "idss_max": wmax(rows, K["I(Dss)"], a, b)}
    r["step13"] = {"vout_min": wmax(rows, K["V(OUT)"], 5e-3, 10e-3, min)}
    r["step15"] = {"vout_min": wmax(rows, K["V(OUT)"], 30e-3, 35e-3, min)}
    r["pwl"] = pwl_set(rows, case, 0.0, ST[case]["kw"]["tst"], io)
    return r


def an_e3(case):
    rows, io = base(case)
    t_f = 5e-3
    r = {"t_sd": evt(rows, K["V(SD)"], t_from=t_f), "och_first": evt(rows, K["V(OCH)"], t_from=t_f),
         "t_dok_open": evt(rows, K["V(DOK)"], t_from=t_f, rising=False)}
    if r["t_sd"]:
        ts = r["t_sd"]
        r["vout1_at_trip"] = at(rows, K["V(OUT1)"], ts); r["ovs_at_trip"] = at(rows, K["V(OVS)"], ts)
        r["fault_to_trip_ms"] = (ts - t_f) * 1e3
        r["vout1_max"] = wmax(rows, K["V(OUT1)"], t_f, ts + 3e-3); r["vout_max"] = wmax(rows, K["V(OUT)"], t_f, ts + 3e-3)
        r["t_restart"] = evt(rows, K["V(SD)"], t_from=ts + 1e-4, rising=False)
        if r["t_restart"]:
            r["t_retrip"] = evt(rows, K["V(SD)"], t_from=r["t_restart"] + 1e-5)
            r["vout1_at_restart"] = at(rows, K["V(OUT1)"], r["t_restart"])
    r["och_frac_before_trip"] = frac_true(rows, K["V(OCH)"], t_f, r["t_sd"] or ST[case]["kw"]["tst"])
    r["ilr_pk"] = pk(case, "I(Lr)", t_f, ST[case]["kw"]["tst"])
    r["vout1_max_run"] = wmax(rows, K["V(OUT1)"], 0, ST[case]["kw"]["tst"])
    r["fsw_min_after_fault"] = wmax(rows, K["V(FSW)"], t_f, (r["t_sd"] or ST[case]["kw"]["tst"]), min)
    r["pwl"] = pwl_set(rows, case, 0.0, ST[case]["kw"]["tst"], io)
    return r


def an_e4(case):
    rows, io = base(case)
    tst = ST[case]["kw"]["tst"]
    return {"ilr_pk": pk(case, "I(Lr)", 0, tst), "iout_pk": pk(case, "IOUT", 0, tst, "max"),
            "t_ccf": evt(rows, K["V(CCF)"]), "t_och_first": evt(rows, K["V(OCH)"]), "och_frac": frac_true(rows, K["V(OCH)"], 0, tst),
            "burst_frac": frac_true(rows, K["V(BST)"], 0, tst), "sd_max": wmax(rows, K["V(SD)"], 0, tst),
            "vout_max": wmax(rows, K["V(OUT)"], 0, tst), "iout_mean_10_30": tavg(rows, io, 10e-3, tst),
            "ccf_frac_10_30": frac_true(rows, K["V(CCF)"], 10e-3, tst), "hcc_min_10_30": wmax(rows, K["V(HCC)"], 10e-3, tst, min)}


FN = {"c0_reg": an_reg, "c1_cal": an_reg, "e2_ref": an_e2, "e2_cal": an_e2, "e1_ramp": an_e1, "e1b_ovl": an_e1b,
      "e3a_ovp0": an_e3, "e3b_ovp10": an_e3, "e4_rst": an_e4}

if __name__ == "__main__":
    res = json.load(open(AF)) if os.path.exists(AF) else {}
    for case in sys.argv[1:]:
        res[case] = FN[case](case)
        json.dump(res, open(AF, "w"), indent=1, default=str)
        print(case, "analysed", flush=True)
