"""export_waveforms.py - lightweight PNG snapshots of key LTspice .raw files (min/max envelope per time bucket).
Needs numpy + matplotlib (the portable FreeCAD python has both):
    Tools_ext/freecad/FreeCAD_26.3-Windows-x86_64/bin/python.exe -I Simulation/Tools/export_waveforms.py
Writes Results/Waveforms/<test>__<what>.png. Assumes the LTspice 26 uncompressed transient format
(time float64, other vectors float32); a stepped run is drawn as one continuous record.
"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Results", "Waveforms")

LLC = ["V(out)-V(sgnd)", "I(Lr)", "V(isen)", "V(bus)"]
LLC_P = ["V(out)-V(sgnd)", "I(Lr)", "V(isen)", "V(delay)"]
PFC = ["V(bus)-V(pgnd)", "I(Lsrc)", "V(l)-V(n)", "V(vaout)-V(pgnd)"]
SYS_D = ["V(bus)", "I(Lsrc)", "V(vaout)", "V(line)", "V(out)-V(sgnd)"]   # Phase D integrated: node 0 = bus minus

# (raw relative to ROOT, output name, title, signals)
JOBS = [
    ("Simulation/S2_PFC/B/B_REG_T01c2.raw", "B_REG_T01c2__PFC_230V_250W_steady_final", "Phase B final PFC, 230 VAC 250 W steady state (doc 14 §3.2)", PFC),
    ("Simulation/S2_PFC/B/B_T02c_c1.raw", "B_T02c_c1__PFC_startup_230V_final_B1b", "Phase B final start-up, 230 VAC, Dvac + C_SS 0.1 µF (doc 14 §3.1)", PFC),
    ("Simulation/S2_PFC/B/B_T02c_c2.raw", "B_T02c_c2__PFC_startup_115V_final_B1b", "Phase B final start-up, 115 VAC (doc 14 §3.1)", PFC),
    ("Simulation/S2_PFC/B/B_T03b_115.raw", "B_T03b_115__PFC_loadstep_115V", "Low-line load step 50→100 %, 115 VAC (doc 14 §3.3)", PFC),
    ("Simulation/S2_PFC/B/B_T03c_88.raw", "B_T03c_88__PFC_loadstep_88V_final", "Low-line load step 50→100 %, 88 VAC, with Dvac (doc 14 §3.3)", PFC),
    ("Simulation/S2_PFC/B/B_T18b_brownout.raw", "B_T18b__AC_brownout_final", "AC brown-out 100→60→100 VAC, final B2+B3 (doc 14 §3.4)", PFC),
    ("Simulation/S2_PFC/B/B_T21_230_47.raw", "B_T21_230_47__PFC_230V_47Hz", "PFC at 230 VAC / 47 Hz (doc 14 §3.2)", PFC),
    ("Simulation/S2_PFC/B/B_T20_dc124.raw", "B_T20_dc124__PFC_124V_DC_input", "PFC with 124 V DC input (doc 14 §3.2)", PFC),
    ("Simulation/S3_LLC/C/C2_a_full.raw", "C2_a_full__L6599A_LLC_400V_10A", "L6599A LLC, 400 V bus, 10 A (doc 15 §3, §3.5 ZVS)", LLC),
    ("Simulation/S3_LLC/C/C2_b3_noload_169.raw", "C2_b3_noload_169__no_load_burst_Rfmax_1k69_PASS", "No load, R_fmax 1.69 kΩ: burst, 45.2 mVp-p PASS (doc 15 §3.2)", LLC),
    ("Simulation/S3_LLC/C/C2_b3_noload_133.raw", "C2_b3_noload_133__no_load_burst_Rfmax_1k33_FAIL", "No load, R_fmax 1.33 kΩ: 61.8 mVp-p FAIL (doc 15 §3.2)", LLC),
    ("Simulation/S3_LLC/C/C2_g6_step.raw", "C2_g6_step__light_load_step_0p1_0p2A", "G6 light-load step 0.1→0.2→0.1 A (doc 15 §3.4)", LLC),
    ("Simulation/S3_LLC/C/C4_p0_full.raw", "C4_p0_full__L6599A_LLC_with_protection_10A", "L6599A LLC + protection board, 400 V, 10 A (doc 15 §4.3)", LLC_P),
    ("Simulation/S3_LLC/C/C4_p1_300v.raw", "C4_p1_300v__300V_bus_10A", "300 V bus, 10 A, no false CC (doc 15 §4.3)", LLC_P),
    ("Simulation/S3_LLC/C/C4_e1_ramp.raw", "C4_e1_ramp__load_ramp_to_20A_CC", "Load ramp to 20 A: CC 15.5 A, G3 overshoot (doc 15 §4.3)", LLC_P),
    ("Simulation/S3_LLC/C/C4_e2_cc12.raw", "C4_e2_cc12__1p2ohm_overload_CC_hiccup_TIMESCALED", "1.2 Ω overload: CC, trip, hiccup (timers ×0.025) (doc 15 §4.3, R20)", LLC_P),
    ("Simulation/S3_LLC/C/C4_e3b_ovp10.raw", "C4_e3b_ovp10__opto_open_OVP_hiccup", "Opto LED open at full load: OVP 30.97 V, hiccup (doc 15 §4.3, G1)", LLC_P),
    ("Simulation/S3_LLC/C/C4_e2s_short.raw", "C4_e2s_short__dead_short_LATCH_limitation", "10 mΩ dead short: L6599A latches (limitation D-SC, doc 15 §4.4)", LLC_P),
    ("Simulation/S3_LLC/C/C4_e2s_css22.raw", "C4_e2s_css22__dead_short_Css_0u22_still_latches", "Dead short with C_SS 0.22 µF: still latches (doc 15 §4.6)", LLC_P),
    ("Simulation/S4_System/D/D2_d1_230_full.raw", "D2_d1_230_full__integrated_cold_start_PFC_not_started", "Integrated final design, 230 VAC, 2.4 ohm, cold start: bus charges to line peak, PFC does not start, LLC held off (Phase D rev 3)", SYS_D),
    ("Simulation/S4_System/D/D5_p1_230_full.raw", "D5_p1_230_full__integrated_full_load_230V", "Integrated final design, 230 VAC, 10 A (2.4 ohm), pre-charged steady state: bus 399.7 V, Vout 23.997 V, PF 0.993 (Phase D rev 5)", SYS_D),
]


def load(path):
    b = open(path, "rb").read(200000)
    key = "Binary:\n".encode("utf-16-le")
    i = b.find(key)
    hdr = b[:i].decode("utf-16-le").split("\n")
    nv = int([l for l in hdr if l.startswith("No. Variables:")][0].split(":")[1])
    npts = int([l for l in hdr if l.startswith("No. Points:")][0].split(":")[1])
    if "compressed" in [l for l in hdr if l.startswith("Flags:")][0]:
        raise ValueError("compressed raw not supported")
    vi = hdr.index("Variables:")
    names = [hdr[vi + 1 + k].split("\t")[2].strip() for k in range(nv)]
    dt = np.dtype([("t", "<f8")] + [(f"v{k}", "<f4") for k in range(1, nv)])
    data = np.memmap(path, dtype=dt, mode="r", offset=i + len(key), shape=(npts,))
    return names, data


def envelope(t, y, nb=1500):
    edges = np.linspace(t[0], t[-1], nb + 1)
    idx = np.clip(np.searchsorted(t, edges), 0, len(t))
    tc, lo, hi = [], [], []
    for a, b, e in zip(idx[:-1], idx[1:], edges[:-1]):
        if b > a:
            seg = y[a:b]
            tc.append(e); lo.append(seg.min()); hi.append(seg.max())
    return np.array(tc), np.array(lo), np.array(hi)


def main():
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    for rel, name, title, sigs in JOBS:
        if only and not any(o in rel for o in only):
            continue
        path = os.path.join(ROOT, rel)
        png = os.path.join(OUT, name + ".png")
        if not os.path.exists(path):
            print("missing", rel); continue
        if os.path.exists(png):
            print("exists ", name); continue
        names, d = load(path)
        low = [n.lower() for n in names]
        t = np.abs(d["t"].astype(np.float64))
        if np.any(np.diff(t[:: max(1, len(t) // 100000)]) < 0):      # stepped run: plot the first step only
            k = np.argmax(np.diff(t) < 0); t = t[: k + 1]
        cols = []
        for s in sigs:
            p = [x for x in s.lower().split("-v(")]
            p = [p[0]] + ["v(" + x for x in p[1:]]
            if p[0] in low:
                cols.append((s if all(x in low for x in p[1:]) else s.split("-V(")[0],
                             [low.index(x) for x in p if x in low]))
        fig, axs = plt.subplots(len(cols), 1, figsize=(10, 1.9 * len(cols) + 0.6), sharex=True)
        axs = np.atleast_1d(axs)
        sc, unit = (1e3, "ms") if t[-1] < 2 else (1, "s")
        for ax, (s, k) in zip(axs, cols):
            y = np.asarray(d[f"v{k[0]}"][: len(t)], dtype=np.float64)
            for j in k[1:]:
                y = y - np.asarray(d[f"v{j}"][: len(t)], dtype=np.float64)
            tc, lo, hi = envelope(t, y)
            ax.fill_between(tc * sc, lo, hi, color="#2f6db5", lw=0.6, alpha=0.9)
            ax.set_ylabel(s, fontsize=8); ax.grid(alpha=0.3); ax.tick_params(labelsize=7)
        axs[-1].set_xlabel(f"time [{unit}]", fontsize=8)
        fig.suptitle(f"{title}\nsource: {rel} (min/max envelope)", fontsize=9)
        fig.tight_layout()
        fig.savefig(png, dpi=110)
        plt.close(fig)
        print("wrote  ", name, f"{os.path.getsize(png)/1e3:.0f} kB")


if __name__ == "__main__":
    main()
