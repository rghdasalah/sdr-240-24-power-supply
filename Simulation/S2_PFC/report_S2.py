"""
report_S2.py - builds Results/Tables/S2_results.md and the S2 figures from the archived LTspice logs
and .raw files of the last run_S2.py run. Standard library only. Nothing is typed in by hand:
every number comes from a log (.meas / .four) or from the raw waveform (cross-checks, settling).
"""
import os, sys, re, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
from ltspice_run import parse_log  # noqa: E402
from rawplot import svg_plot  # noqa: E402
from rawstream import header, stream, Bucketer, DFT  # noqa: E402
import build_S2  # noqa: E402

STATE = os.path.join(HERE, "run_state.json")
# T01 case 4 (264 V) comes from the first (parallel) run: complete, but its .meas block was lost (P_cm used V(0,N1)).
# Its measurements were recomputed from its .raw by recover_meas.py; THD cross-checked against its LTspice .four.
ARCH = os.path.join(ROOT, "Results", "Archive", "S2_run1_parallel_20261203")
C4 = dict(log=os.path.join(ROOT, "Results", "Logs", "S2_T01_Steady_c4_20261203-0320.log"),
          rec=os.path.join(ARCH, "c4_alt_recovered.json"))
GLITCH = "|I_L| > 50 A, |V_bus| > 600 V or |V_AOUT| > 15 V (non-physical solver samples)"
FIG = os.path.join(ROOT, "Results", "Waveforms")
TAB = os.path.join(ROOT, "Results", "Tables", "S2_results.md")


def four(txt):
    m = re.search(r"Total Harmonic Distortion:\s*([-+\deE.]+)%", txt)
    harm = {}
    blk = txt.split("Fourier components of", 1)
    if len(blk) == 2:
        for line in blk[1].split("\n"):
            mm = re.match(r"^\s+(\d+)\s+([-+\deE.]+)\s+([-+\deE.]+)\s+([-+\deE.]+)", line)
            if mm:
                harm[int(mm.group(1))] = float(mm.group(3))
    return (float(m.group(1)) if m else None), harm


def dft(t, y, f, t0, t1, nh=40):
    idx = [i for i in range(len(t)) if t0 - 1e-12 <= t[i] <= t1 + 1e-12]
    T = t[idx[-1]] - t[idx[0]]
    amps = {}
    for n in range(1, nh + 1):
        w = 2 * math.pi * n * f
        c = s = 0.0
        for a, b in zip(idx, idx[1:]):
            dt = t[b] - t[a]
            c += 0.5 * (y[a] * math.cos(w * t[a]) + y[b] * math.cos(w * t[b])) * dt
            s += 0.5 * (y[a] * math.sin(w * t[a]) + y[b] * math.sin(w * t[b])) * dt
        amps[n] = 2 / T * math.hypot(c, s)
    thd = 100 * math.sqrt(sum(amps[n] ** 2 for n in range(2, nh + 1))) / amps[1]
    return thd, amps


def load(name):
    st = json.load(open(STATE))
    out = {}
    for k, v in sorted(st.get(name, {}).items(), key=lambda kv: int(kv[0])):
        r = parse_log(v["log"])
        r["thd"], r["harm"] = four(r["text"])
        r["log"] = v["log"]; r["wall"] = v["wall"]
        r["m"] = {a: b.get(1) for a, b in r["meas"].items()}
        out[int(k)] = r
    if name == "S2_T01_Steady" and 4 not in out and os.path.exists(C4["rec"]):
        r = parse_log(C4["log"])
        r["thd"], r["harm"] = four(r["text"])
        m = json.load(open(C4["rec"], encoding="utf-8-sig"))
        m["p_rs"] = -m["p_rs"]                       # recovered with V(RTN,PGND); Rsense is netlisted PGND->RTN
        m["eta_pfc_stage"] = m["pload"] / m["pbr_out"]
        r.update(m=m, log=C4["log"], wall=None, recovered=True,
                 warnings=["first run: .meas block lost (P_cm used V(0,N1)); all values recomputed from the complete .raw "
                           "(recover_meas.py, THD cross-checked with the .four of this log)"])
        out[4] = r
    return dict(sorted(out.items()))


def t01_pass(raw, f):
    """One streaming pass: THD (DFT, last 4 cycles), glitch count (measurement window), plot buckets
    (last 2 cycles), switching detail (50 us at the last positive line peak)."""
    h = header(raw); c = h["col"]
    te = h["offset"] + 0  # placeholder, real end found while streaming
    iL, iS, vb, vp, va = c["i(lboost)"], c["i(lsrc)"], c["v(bus)"], c["v(pgnd)"], c["v(vaout)"]
    vl = c["v(l)"]
    # end time = last record
    with open(raw, "rb") as fh:
        fh.seek(h["data_off"] + (h["npoints"] - 1) * h["rec"])
        import struct as _s
        te = h["offset"] + abs(_s.unpack("<d", fh.read(8))[0])
    d = DFT(f, te - 4 / f, te)
    b = Bucketer([lambda r: r[vl], lambda r: r[iS], lambda r: r[iL], lambda r: r[vb] - r[vp]], te - 2 / f, (2 / f) / 1500, 1500)
    # 250 ns averages over the last 2 cycles: removes sub-ns numerical (trapezoidal) ringing from the peak values
    nfine = int(round((2 / f) / 250e-9))
    fine = Bucketer([lambda r: r[iL], lambda r: r[c["id(q1)"]], lambda r: r[c["i(dboost)"]], lambda r: r[c["i(dbyp)"]]],
                    te - 2 / f, (2 / f) / nfine, nfine)
    tp = te - 1 / f + 0.25 / f
    sw = ([], [])
    glitch = 0
    for t, r in stream(raw, te - 8 / f, None, h):
        if t >= te - 4 / f - 1e-12:
            d.add(t, r[iS])
            if abs(r[iL]) > 50 or abs(r[vb] - r[vp]) > 600 or abs(r[va] - r[vp]) > 15:
                glitch += 1
        b.add(t, r)
        if t >= te - 2 / f:
            fine.add(t, r)
        if tp <= t <= tp + 50e-6:
            sw[0].append(t); sw[1].append(r[iL])
    thd, amps = d.thd()
    _, fa, _, _ = fine.result()
    filt = dict(il=max(fa[0]), id=max(fa[1]), idb=max(fa[2]), idb_min=min(fa[2]), ibyp=max(fa[3]))
    return dict(thd=thd, amps=amps, glitch=glitch, buckets=b.result(), sw=sw, te=te, filt=filt)


def g(r, k, fmt="{:.2f}"):
    v = r["m"].get(k)
    return "n/a" if v is None else fmt.format(v)


def main():
    if not os.path.exists(STATE):
        print("no run state"); return
    L = ["# S2 results (auto-generated by Simulation/S2_PFC/report_S2.py from the LTspice logs - do not edit by hand)", ""]
    names = json.load(open(STATE))
    # ------------------------------------------------------------------ T01
    if "S2_T01_Steady" in names:
        cfg = build_S2.TESTS["S2_T01_Steady"]
        R = load("S2_T01_Steady")
        L += ["## T01 Steady state (stiff source 0.05 ohm + 20 uH; NTC at hot equilibrium; measured over the last 4 line cycles)", ""]
        L += ["| Case | Condition | Log | LTspice elapsed [s] | Warnings / unrecognised log lines |", "|---|---|---|---|---|"]
        for k, r in R.items():
            v, f, p = cfg["cases"][k - 1]
            L.append(f"| {k} | {v} VAC / {f} Hz, {p} W | `{os.path.relpath(r['log'], ROOT)}` | {r['elapsed']} | {r['warnings'] or 'none'} |")
        L += ["", "### Input and bus", "",
              "| Quantity | " + " | ".join(f"{c[0]} V / {c[1]} Hz / {c[2]} W" for c in [cfg["cases"][k - 1] for k in R]) + " | Datasheet [A] |",
              "|---|" + "---|" * len(R) + "---|"]
        ds = {"pf": "0.99 @115 V, 0.94 @230 V (typ.)", "iin_rms": "2.6 A @115 V, 1.3 A @230 V (typ.)"}
        rows = [("V_in,rms [V]", "vin_rms", "{:.1f}"), ("P_in at AC terminals [W]", "pin", "{:.2f}"), ("I_in,rms [A]", "iin_rms", "{:.3f}"),
                ("I_in,peak [A]", "iin_pk", "{:.2f}"), ("Power factor", "pf", "{:.4f}"),
                ("P_load (DC-DC input) [W]", "pload", "{:.2f}"), ("V_bus average [V]", "vbus_avg", "{:.2f}"),
                ("V_bus max [V]", "vbus_max", "{:.2f}"), ("V_bus min [V]", "vbus_min", "{:.2f}"),
                ("V_bus drift: avg(last 4) - avg(previous 4) [V]", None, None),
                ("V_AOUT average [V] / drift [mV]", None, None), ("V_AOUT ripple p-p [mV]", "va_pp", "{:.0f}"),
                ("Front end + PFC efficiency P_load/P_in", "eta_pfc_total", "{:.4f}"),
                ("PFC stage efficiency P_load/P(bridge out)", "eta_pfc_stage", "{:.4f}"),
                ("Controller bias power (ideal VCC source) [W]", "p_bias", "{:.3f}")]
        for lab, key, fmt in rows:
            cells = []
            for k, r in R.items():
                m = r["m"]
                if key:
                    v = m.get(key)
                    if key == "va_pp" and v is not None:
                        v *= 1e3
                    cells.append("n/a" if v is None else fmt.format(v))
                elif lab.startswith("V_bus drift"):
                    cells.append(f"{m['vbus_avg'] - m['vbus_avg0']:+.3f}")
                else:
                    cells.append(f"{m['va_avg']:.3f} / {1e3*(m['va_avg']-m['va_avg0']):+.1f}")
            L.append(f"| {lab} | " + " | ".join(cells) + f" | {ds.get(key, '')} |")
        ESR = 0.3
        def dEdt(m):
            return m["p_cb"] - ESR * m["icb_rms"] ** 2
        L.append("| Bulk-cap stored-energy rate dE/dt = P(Cbulk) - ESR*I_rms^2 [W] (not a loss; non-zero = bus not settled) | " +
                 " | ".join(f"{dEdt(r['m']):+.3f}" for r in R.values()) + " | |")
        L.append("| **Front end + PFC efficiency, corrected for dE/dt: P_load/(P_in - dE/dt)** | " +
                 " | ".join(f"**{r['m']['pload']/(r['m']['pin']-dEdt(r['m'])):.4f}**" for r in R.values()) + " | system target 94 % (doc 07) |")
        L.append("| **PFC stage efficiency, corrected: P_load/(P_bridge,out - dE/dt)** | " +
                 " | ".join(f"**{r['m']['pload']/(r['m']['pbr_out']-dEdt(r['m'])):.4f}**" for r in R.values()) + " | |")
        L.append("| V_bus ripple p-p [V] | " + " | ".join(f"{r['m']['vbus_max']-r['m']['vbus_min']:.2f}" for r in R.values()) + " | |")
        # THD: LTspice .four vs independent DFT of the raw waveform
        thd_dft, PASS = {}, {}
        for k, r in R.items():
            raw = os.path.join(HERE, f"S2_T01_Steady_c{k}.raw")
            if os.path.exists(raw):
                PASS[k] = t01_pass(raw, cfg["cases"][k - 1][1])
                thd_dft[k] = PASS[k]["thd"]
        L.append("| THD of I_in, harmonics 2-40: LTspice .four [%] | " + " | ".join(
            "n/a" if r["thd"] is None else f"{r['thd']:.2f}" for r in R.values()) + " | not specified |")
        L.append("| THD cross-check, independent DFT of the raw data [%] | " + " | ".join(
            f"{thd_dft[k]:.2f}" if k in thd_dft else "n/a" for k in R) + " | |")
        L.append(f"| Non-physical samples in the last 4 cycles ({GLITCH}) | " + " | ".join(
            str(PASS[k]["glitch"]) if k in PASS else "n/a" for k in R) + " | must be 0 |")
        for n in (3, 5, 7):
            L.append(f"| Harmonic {n} / fundamental [%] | " + " | ".join(
                (f"{100*r['harm'][n]/r['harm'][1]:.2f}" if r["harm"].get(1) and r["harm"].get(n) is not None else "n/a")
                for r in R.values()) + " | |")
        # losses
        L += ["", "### Loss breakdown [W] (each = AVG(v*i) of the element over the measurement window)", "",
              "| Element | " + " | ".join(f"{c[0]} V" for c in [cfg["cases"][k - 1] for k in R]) + " |", "|---|" + "---|" * len(R)]
        items = [("NTC (P via I(Lcm1))", "p_ntc"), ("CM choke (DCR + core Rpar)", "p_cm"), ("X-cap discharge R", "p_rdis"),
                 ("Bridge D1-D4", "p_br"), ("Cin (ESR)", "p_cin"), ("Boost inductor (Rser + core Rpar)", "p_l"),
                 ("MOSFET Q1 (conduction + switching, 27 degC model)", "p_q1"), ("Boost diode (conduction + recovery)", "p_db"),
                 ("Bypass diode", "p_dbyp"), ("Sense resistor", "p_rs"), ("Bulk capacitor ESR (0.3 ohm * I_rms^2)", "p_cb_esr"),
                 ("Bulk capacitor stored-energy change (NOT a loss)", "dE"), ("Bus divider", "p_div")]
        for r in R.values():
            r["m"]["p_cb_esr"] = ESR * r["m"]["icb_rms"] ** 2
            r["m"]["dE"] = dEdt(r["m"])
            r["m"]["p_sw_total"] = r["m"]["p_q1"] + r["m"]["p_db"] + r["m"]["p_dbyp"]
        tot = {k: 0.0 for k in R}
        for lab, key in items:
            cells = []
            for k, r in R.items():
                v = r["m"].get(key) or 0.0
                tot[k] += v
                cells.append(f"{v:.3f}")
            L.append(f"| {lab} | " + " | ".join(cells) + " |")
        L.append("| *Q1 + Dboost + Dbyp together (robust; the split is not - see note)* | " +
                 " | ".join(f"*{r['m']['p_sw_total']:.3f}*" for r in R.values()) + " |")
        L.append("| **Sum of element losses** | " + " | ".join(f"**{tot[k]:.3f}**" for k in R) + " |")
        L.append("| P_in - P_load (energy balance) | " + " | ".join(f"{r['m']['pin']-r['m']['pload']:.3f}" for r in R.values()) + " |")
        L.append("| Closure error (balance - sum) | " + " | ".join(
            f"{(r['m']['pin']-r['m']['pload'])-tot[k]:+.3f}" for k, r in R.items()) + " |")
        L.append("| Controller bias (outside P_in) | " + " | ".join(f"{r['m']['p_bias']:.3f}" for r in R.values()) + " |")
        L.append("| **Real losses (sum - dE/dt)** | " + " | ".join(f"**{tot[k]-r['m']['dE']:.3f}**" for k, r in R.items()) + " |")
        L += ["", "Note: each element loss is AVG(v*i) of that element. For the boost and bypass diodes this average is the small "
              "difference of large positive and negative terms (junction-capacitance and reverse-recovery currents; at 115 V "
              "+362 W / -365 W in the boost diode), so their individual values are not reliable; the reverse-recovery energy "
              "is in any case dissipated mostly in Q1. The sum of all elements is exact (closure row)."]
        # stresses
        L += ["", "### Component stresses", "",
              "| Quantity | " + " | ".join(f"{c[0]} V" for c in [cfg["cases"][k - 1] for k in R]) + " | Rating (model / part) |", "|---|" + "---|" * len(R) + "---|"]
        st = [("MOSFET V_DS max [V]", "vds_max", "{:.1f}", "650 V (SPA11N60C3)"), ("MOSFET I_D peak [A]", "id_max", "{:.2f}", "11 A cont. @25 degC"),
              ("MOSFET I_D rms [A]", "id_rms", "{:.3f}", ""), ("Inductor peak current [A]", "il_max", "{:.2f}", "PKlim trip 6.5 A; sat. >= 8 A [C]"),
              ("Boost-diode peak forward current [A]", "idb_max", "{:.2f}", "10 A avg (RFUH10TF6S)"),
              ("Boost-diode reverse-recovery peak (min I) [A]", "idb_min", "{:.2f}", ""),
              ("Boost-diode reverse voltage max [V]", "vdb_rev", "{:.1f}", "600 V"),
              ("Bulk-capacitor ripple current rms [A]", "icb_rms", "{:.3f}", ">= 1.3 A required [C]"),
              ("Bypass-diode current max [A] (should be ~0)", "ibyp_max", "{:.4f}", ""),
              ("NTC temperature (held near equilibrium) [degC]", "tntc", "{:.1f}", "")]
        for lab, key, fmt, rat in st:
            L.append(f"| {lab} | " + " | ".join(g(r, key, fmt) for r in R.values()) + f" | {rat} |")
        for lab, key in [("Inductor peak, 250 ns average (filters sub-ns edge/numerical spikes) [A]", "il"),
                         ("MOSFET I_D peak, 250 ns average [A]", "id"), ("Boost-diode forward peak, 250 ns average [A]", "idb"),
                         ("Boost-diode reverse peak, 250 ns average [A]", "idb_min"), ("Bypass-diode peak, 250 ns average [A]", "ibyp")]:
            L.append(f"| {lab} | " + " | ".join(f"{PASS[k]['filt'][key]:.2f}" if k in PASS else "n/a" for k in R) + " | |")
        L += ["", "Raw maxima are single-sample values at the Q1 turn-on edge (diode reverse recovery and the 20 pF inductor "
              "winding capacitance with ideal, inductance-free wiring) or trapezoidal ringing at isolated time points "
              "(alternating-sign samples within 1e-13 s); the 250 ns averages are the design-relevant stress values."]
        # figures (from the streaming pass: 1500 buckets over the last 2 cycles; avg for V/I_in/V_bus, min-max envelope for I_L)
        for k, P in PASS.items():
            v, f, p = cfg["cases"][k - 1]
            tc, avg, mn, mx = P["buckets"]
            sc = round(max(abs(x) for x in avg[1]) / (v * 1.414), 4) or 1
            svg_plot(os.path.join(FIG, f"S2_T01_case{k}_{v}V.svg"), [
                dict(ylabel="input", series=[(f"V(L) x {sc:g} [V]", tc, [x * sc for x in avg[0]], "#777"),
                                             ("I(Lsrc) line current [A]", tc, avg[1], "#1f5fa8")]),
                dict(ylabel="I(Lboost) [A]", series=[("inductor current, max per bucket", tc, mx[2], "#c77700"),
                                                     ("min per bucket", tc, mn[2], "#e0a040"),
                                                     ("average per bucket", tc, avg[2], "#7a4a00")]),
                dict(ylabel="V(BUS,PGND) [V]", series=[("bus voltage", tc, avg[3], "#b00020")]),
            ], f"S2/T01 case {k}: {v} VAC / {f} Hz, {p} W load - last 2 line cycles [Sim]", xlim=(tc[0] * 1e3, tc[-1] * 1e3))
            if P["sw"][0]:
                svg_plot(os.path.join(FIG, f"S2_T01_case{k}_{v}V_switching.svg"), [
                    dict(ylabel="I(Lboost) [A]", series=[("inductor current", P["sw"][0], P["sw"][1], "#c77700")]),
                ], f"S2/T01 case {k}: inductor current at the line-voltage peak, 50 us [Sim]",
                    xlim=(P["sw"][0][0] * 1e3, P["sw"][0][-1] * 1e3))
    # ------------------------------------------------------------------ T00
    devs = [n for n in ("S2_T00_R6020PNJ", "S2_T00_UPSC600") if n in names]
    if devs and "S2_T01_Steady" in names:
        R1 = load("S2_T01_Steady").get(1)
        L += ["", "## T00 Device selection at 115 VAC / 60 Hz / 250 W (baseline = T01 case 1: SPA11N60C3 + RFUH10TF6S)", "",
              "| Variant | P_in [W] | P_Q1 [W] | P_Dboost [W] | PFC-stage efficiency | Front end + PFC efficiency | THD [%] | Log warnings |",
              "|---|---|---|---|---|---|---|---|"]
        rows = [("Baseline SPA11N60C3 + RFUH10TF6S", R1)] + [(n.split("_T00_")[1], load(n).get(1)) for n in devs]
        for lab, r in rows:
            if r is None:
                continue
            thd = "n/a" if r["thd"] is None else f"{r['thd']:.2f}"
            L.append(f"| {lab} | {g(r,'pin')} | {g(r,'p_q1','{:.3f}')} | {g(r,'p_db','{:.3f}')} | {g(r,'eta_pfc_stage','{:.4f}')} | "
                     f"{g(r,'eta_pfc_total','{:.4f}')} | {thd} | {r['warnings'] or 'none'} |")
    # ------------------------------------------------------------------ T02
    if "S2_T02_Startup" in names:
        cfg = build_S2.TESTS["S2_T02_Startup"]
        R = load("S2_T02_Startup")
        L += ["", "## T02 Cold start-up (AC on at 90 deg; VCC on 50 ms later; 250 W load 150 ms after VCC, 1 ms ramp)", "",
              "| Quantity | " + " | ".join(f"{c[0]} V / {c[1]} Hz" for c in [cfg["cases"][k - 1] for k in R]) + " |", "|---|" + "---|" * len(R)]
        for lab, key, fmt in [("Inrush peak (before PFC start) [A]", "iinrush_pk", "{:.1f}"), ("Bus before PFC start [V]", "vbus_precharge", "{:.1f}"),
                              ("Bus max after PFC start (OVP trip ~427-430 V) [V]", "vbus_max", "{:.1f}"),
                              ("Rise time VCC-on -> 390 V [ms]", "t_rise", "{:.1f}"), ("Line-current peak during PFC start [A]", "iin_pk_start", "{:.2f}"),
                              ("Inductor peak during PFC start [A]", "il_max_start", "{:.2f}"), ("MOSFET V_DS max [V]", "vds_max", "{:.1f}"),
                              ("Bus min after load application [V]", "vbus_min_load", "{:.1f}"), ("Bus average at end [V]", "vbus_end", "{:.2f}"),
                              ("Bypass-diode current after start [A]", "ibyp_after", "{:.3f}"), ("SS voltage at end [V]", "vss_end", "{:.2f}")]:
            cells = []
            for r in R.values():
                v = r["m"].get(key)
                if v is not None and key == "t_rise":
                    v *= 1e3
                cells.append("n/a" if v is None else fmt.format(v))
            L.append(f"| {lab} | " + " | ".join(cells) + " |")
        T02R = R
        for k, r in R.items():
            raw = os.path.join(HERE, f"S2_T02_Startup_c{k}.raw")
            if not os.path.exists(raw):
                continue
            v, f, p = cfg["cases"][k - 1]
            h = header(raw); c = h["col"]
            with open(raw, "rb") as fh:
                import struct as _s
                fh.seek(h["data_off"] + (h["npoints"] - 1) * h["rec"]); tend = h["offset"] + abs(_s.unpack("<d", fh.read(8))[0])
            B = Bucketer([lambda r: r[c["v(bus)"]] - r[c["v(pgnd)"]], lambda r: r[c["i(lsrc)"]],
                          lambda r: r[c["v(ss)"]] - r[c["v(pgnd)"]], lambda r: r[c["v(vaout)"]] - r[c["v(pgnd)"]]], 0.0, tend / 3000, 3000)
            gl = 0
            for t, row in stream(raw, None, None, h):          # (do not reuse r: it is the case's result dict)
                B.add(t, row)
                if abs(row[c["i(lboost)"]]) > 50 or abs(row[c["v(bus)"]] - row[c["v(pgnd)"]]) > 600:
                    gl += 1
            r["glitch"] = gl
            tc, avg, mn, mx = B.result()
            svg_plot(os.path.join(FIG, f"S2_T02_startup_case{k}_{v}V.svg"), [
                dict(ylabel="V(BUS,PGND) [V]", series=[("bus (bucket average)", tc, avg[0], "#b00020")]),
                dict(ylabel="I(Lsrc) [A]", series=[("line current max per bucket", tc, mx[1], "#1f5fa8"), ("min", tc, mn[1], "#6f9fd8")]),
                dict(ylabel="controller [V]", series=[("V(SS,PGND)", tc, avg[2], "#2a9d4b"), ("V(VAOUT,PGND)", tc, avg[3], "#c77700")]),
            ], f"S2/T02 cold start-up, {v} VAC / {f} Hz [Sim]")
        L.append("| Log warnings | " + " | ".join(str(r["warnings"] or "none") for r in T02R.values()) + " |")
        L.append(f"| Non-physical samples ({GLITCH}) | " + " | ".join(str(r.get("glitch", "n/a")) for r in T02R.values()) + " |")
    # ------------------------------------------------------------------ T03
    if "S2_T03_LoadStep" in names:
        cfg = build_S2.TESTS["S2_T03_LoadStep"]
        R = load("S2_T03_LoadStep")
        lab_case = {1: "230 V: 125 -> 250 W", 2: "230 V: 250 -> 125 W", 3: "115 V: 125 -> 250 W", 4: "115 V: 250 -> 125 W"}
        L += ["", "## T03 Load step (instantaneous, at line cycle 4)", "",
              "| Case | V_bus before [V] | min after [V] | max after [V] | end (last 2 cycles) [V] | Settling to within +/-2 % of 400 V (2f ripple averaged) [ms] | I_L peak [A] | I_in peak [A] | Dbyp max [A] | Warnings |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        figs = []
        for k, r in R.items():
            v, f, p = cfg["cases"][k - 1]
            settle = "n/a"
            raw = os.path.join(HERE, f"S2_T03_LoadStep_c{k}.raw")
            if os.path.exists(raw):
                h = header(raw); c = h["col"]
                tstep = 4 / f; t0 = tstep - 2 / f; tend = 12 / f
                nb = int(round((tend - t0) / 100e-6))
                B = Bucketer([lambda r: r[c["v(bus)"]] - r[c["v(pgnd)"]]], t0, (tend - t0) / nb, nb)
                for tt, rr in stream(raw, None, None, h):
                    B.add(tt, rr)
                tc, av, mn, mx = B.result()
                # moving average over one half line period (removes the 2f ripple), on 100 us bucket averages
                m = max(1, int(round((1 / (2 * f)) / ((tend - t0) / nb))))
                avg = [(tc[i], sum(av[0][i - m + 1:i + 1]) / m) for i in range(m - 1, len(tc))]
                out = [a for a in avg if a[0] > tstep and abs(a[1] - 400) > 8]
                if not out:
                    settle = "0 (never outside)"
                elif out[-1][0] >= avg[-1][0] - 1e-9:      # still outside at the end of the window
                    settle = f"not settled (> {1e3*(avg[-1][0]-tstep):.0f}, end of window)"
                else:
                    settle = f"{1e3*(out[-1][0]-tstep):.0f}"
                figs.append((f"case {k}: {lab_case[k]}", tc, av[0]))
            L.append(f"| {k}: {lab_case[k]} | {g(r,'vbus_pre')} | {g(r,'vbus_min')} | {g(r,'vbus_max')} | {g(r,'vbus_end')} | {settle} | "
                     f"{g(r,'il_max')} | {g(r,'iin_pk')} | {g(r,'ibyp_max','{:.3f}')} | {r['warnings'] or 'none'} |")
        cols = ["#1f5fa8", "#b00020", "#2a9d4b", "#c77700"]
        if figs:
            svg_plot(os.path.join(FIG, "S2_T03_load_steps.svg"),
                     [dict(ylabel="V(BUS,PGND) [V]", series=[(lab, [x - 4 / cfg["cases"][i][1] for x in t], vb, cols[i]) for i, (lab, t, vb) in enumerate(figs)])],
                     "S2/T03 bus voltage after load steps (t = 0 at the step) [Sim]", xlabel="time after step [ms]")
    os.makedirs(os.path.dirname(TAB), exist_ok=True)
    open(TAB, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
