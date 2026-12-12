"""graphs_system.py - integrated (D5) and individual-stage graphs from actual project RAW files."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pgraph import *

SIM = os.path.join(ROOT, "Simulation")
D5 = os.path.join(SIM, "S4_System", "D", "D5_p1_230_full.raw")


def d5_output(r):
    t, vo = r.sig("V(out)"); _, sg = r.sig("V(sgnd)"); vo = vo - sg; tm = t * 1e3
    te, ve = envelope(tm, vo, 3000)
    fig, ax = plt.subplots(1, 2, figsize=(13.5, 5.4), gridspec_kw=dict(wspace=0.28, width_ratios=[1, 1.15]))
    ax[0].plot(te, ve, color=C["vout"], lw=1.1); ax[0].set_xlim(0, 120); ax[0].set_ylim(19, 26)
    ax[0].set_xlabel("Time (ms)"); ax[0].set_ylabel("Output voltage (V)"); ax[0].set_title("Whole run (0–120 ms)", loc="left")
    ax[0].axvspan(80, 120, color="#DBEAFE", zorder=0); ax[0].text(100, 25.4, "measurement\nwindow", ha="center", fontsize=12, color="#1E3A8A")
    note(ax[0], 2.3, 20.2, "start transient of the\npre-charged initial state", 18, 20.6)
    m = (tm >= 80) & (tm <= 120)
    te2, ve2 = envelope(tm[m], vo[m], 2500)
    ax[1].plot(te2, ve2, color=C["vout"], lw=1.0); ax[1].set_xlim(80, 120); ax[1].set_ylim(23.96, 24.04)
    ax[1].axhline(vo[m].max(), color="#9CA3AF", ls=":", lw=1); ax[1].axhline(vo[m].min(), color="#9CA3AF", ls=":", lw=1)
    ax[1].set_xlabel("Time (ms)"); ax[1].set_ylabel("Output voltage (V)"); ax[1].set_title("Zoom: steady state (80–120 ms)", loc="left")
    label(ax[1], 81, 24.032, "average %.3f V\nripple %.0f mV p-p" % (tavg(tm[m], vo[m]), (vo[m].max() - vo[m].min()) * 1e3), fs=13, va="center")
    note(ax[1], 105.3, vo[m].max(), "100 Hz component from the\nPFC bus ripple, mostly rejected", 101, 23.975)
    save_csv("D5_output_voltage_envelope", dict(t_ms=te, vout_V=ve))
    return finish(fig, "03_Integrated_System", "D5_output_voltage_regulation")


def d5_input(r):
    t, vl = r.sig("V(l)", 0.08, 0.12); _, vn = r.sig("V(neut)", 0.08, 0.12); _, il = r.sig("I(Lsrc)", 0.08, 0.12)
    v = vl - vn; tm = t * 1e3
    te, ve = envelope(tm, v, 2500); _, ie = envelope(tm, il, 2500)
    fig, ax = plt.subplots(figsize=(13, 5.4)); ax2 = ax.twinx(); ax2.grid(False); ax2.spines["right"].set_visible(True)
    ax.plot(te, ve, color=C["vin"], lw=1.6, label="Line voltage (left axis)")
    ax2.plot(te, ie, color=C["iin"], lw=1.6, label="Line current (right axis)")
    ax.set_ylim(-400, 400); ax2.set_ylim(-2.0, 2.0); ax.set_xlim(80, 120)
    ax.set_xlabel("Time (ms)"); ax.set_ylabel("Line voltage (V)", color=C["vin"]); ax2.set_ylabel("Line current (A)", color=C["iin"])
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="lower left", ncol=2)
    label(ax, 89.0, 372, "230 V rms · 1.13 A rms · PF 0.993 · THD 5.2 %", fs=13)
    note(ax2, 84.5, 1.638, "current peak 1.64 A,\nin phase with the voltage", 91.0, 1.15)
    note(ax2, 90.0, 0.0, "small step at zero crossing\n(bridge + controller dead zone)", 92.5, -0.9)
    save_csv("D5_input_v_i_80_120ms", dict(t_ms=te, vline_V=ve, iline_A=ie))
    return finish(fig, "03_Integrated_System", "D5_input_voltage_current_PF")


def d5_bus(r):
    t, vb = r.sig("V(bus)"); tm = t * 1e3
    te, be = envelope(tm, vb, 3000)
    fig, ax = plt.subplots(figsize=(13, 5.0))
    ax.plot(te, be, color=C["bus"], lw=1.4); ax.set_xlim(0, 120); ax.set_ylim(360, 430)
    ax.axhline(399.7, color="#6B7280", ls=":", lw=1.1)
    ax.axhspan(387.0, 406.9, xmin=80 / 120, xmax=1, color="#CCFBF1", zorder=0)
    ax.set_xlabel("Time (ms)"); ax.set_ylabel("DC bus voltage (V)")
    label(ax, 81, 424, "80–120 ms: average 399.7 V\nmin 387.0 V / max 406.9 V (100 Hz ripple)", fs=13)
    label(ax, 2, 365, "PFC OVP (≈ 429 V) and the 450 V capacitor rating are above the whole waveform", fs=12)
    save_csv("D5_bus_envelope", dict(t_ms=te, vbus_V=be))
    return finish(fig, "03_Integrated_System", "D5_dc_bus_400V")


def llc_p0():
    r = Raw(os.path.join(SIM, "S3_LLC", "C", "C4_p0_full.raw"))
    t, vo = r.sig("V(out)"); _, sg = r.sig("V(sgnd)"); vo = vo - sg; _, fs = r.sig("V(xu1:fsw)"); tm = t * 1e3
    te, ve = envelope(tm, vo, 2500); _, fe = envelope(tm, fs, 2500)
    fig, ax = plt.subplots(2, 1, figsize=(12.5, 6.6), sharex=True, gridspec_kw=dict(hspace=0.15))
    ax[0].plot(te, ve, color=C["vout"], lw=1.2); ax[0].set_ylabel("Output voltage (V)"); ax[0].set_ylim(18, 26)
    ax[1].plot(te, fe, color=C["tank"], lw=1.2); ax[1].set_ylabel("Switching\nfrequency (kHz)"); ax[1].set_ylim(80, 260)
    ax[1].set_xlabel("Time (ms)"); ax[1].set_xlim(0, tm[-1])
    m = tm >= 40
    ax[0].axvspan(40, 50, color="#DBEAFE", zorder=0); ax[1].axvspan(40, 50, color="#DBEAFE", zorder=0)
    label(ax[0], 26, 19.4, "40–50 ms: %.3f V, %.1f mV p-p" % (tavg(tm[m], vo[m]), (vo[m].max() - vo[m].min()) * 1e3), fs=13)
    note(ax[1], 0.3, fe[:40].max(), "soft start: begins at a high\nfrequency (low gain)", 6, 235)
    label(ax[1], 14, 150, "settles at ≈ %.1f kHz (resonance 100 kHz); the slow wave\nfollows the 100 Hz ripple applied on the 400 V bus" % tavg(tm[m], fs[m]), fs=13)
    note(ax[0], 2.4, 20.6, "output starts from 24 V (pre-charged)\nand dips during the soft start", 8, 19.8)
    save_csv("C4_p0_full_envelope", dict(t_ms=te, vout_V=ve, fsw_kHz=fe))
    return finish(fig, "04_Individual_Stages", "LLC_C4_p0_full_400V_10A_regulation")


def llc_zvs():
    r = Raw(os.path.join(SIM, "S3_LLC", "C", "C4_p0_full.raw"))
    t0 = 0.0450
    t, sw = r.sig("V(sw)", t0, t0 + 31e-6); _, il = r.sig("I(Lr)", t0, t0 + 31e-6); _, gh = r.sig("V(gh)", t0, t0 + 31e-6)
    _, gl = r.sig("V(gl)", t0, t0 + 31e-6)
    tu = (t - t0) * 1e6
    fig, ax = plt.subplots(2, 1, figsize=(12.5, 6.6), sharex=True, gridspec_kw=dict(hspace=0.15, height_ratios=[1.4, 1]))
    ax2 = ax[0].twinx(); ax2.grid(False); ax2.spines["right"].set_visible(True)
    ax[0].plot(tu, sw, color=C["sw"], lw=1.6, label="Half-bridge node V(SW)")
    ax2.plot(tu, il, color=C["tank"], lw=1.6, label="Resonant current I(Lr)")
    ax[0].set_ylim(-50, 540); ax2.set_ylim(-4.5, 5.6); ax[0].set_ylabel("V(SW) (V)"); ax2.set_ylabel("I(Lr) (A)", color=C["tank"])
    h1, l1 = ax[0].get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax[0].legend(h1 + h2, l1 + l2, loc="upper right", ncol=2, fontsize=12)
    ax[1].plot(tu, gh - sw, color=C["vout"], lw=1.5, label="high-side gate (V(GH)−V(SW))")
    ax[1].plot(tu, gl, color=C["iout"], lw=1.5, label="low-side gate V(GL)")
    ax[1].set_ylabel("Gate drive (V)"); ax[1].set_ylim(-2, 23); ax[1].legend(loc="upper right", ncol=2, fontsize=12)
    ax[1].set_xlabel("Time (µs) from t = 45 ms"); ax[1].set_xlim(0, 31)
    save_csv("C4_p0_zvs_45ms", dict(t_us=tu, vsw_V=sw, ilr_A=il, vgh_sw_V=gh - sw, vgl_V=gl))
    # locate the first rising edge of SW for the annotation
    k = int(np.argmax((sw[1:] > 200) & (sw[:-1] <= 200)))
    note(ax[0], tu[k], 200, "V(SW) swings to 400 V before the\nhigh-side gate turns on → ZVS", tu[k] + 3, 300)
    return finish(fig, "04_Individual_Stages", "LLC_ZVS_switching_C4_p0_full")


def pfc_inductor():
    r = Raw(os.path.join(SIM, "S2_PFC", "B", "B_REG_T01c2.raw"))
    t, il = r.sig("I(Lboost)"); tend = t[-1]
    a, b = tend - 0.02, tend
    t, il = r.sig("I(Lboost)", a, b); _, vl = r.sig("V(l)", a, b); _, n1 = r.sig("V(n1)", a, b)
    tm = (t - a) * 1e3
    te, ie = envelope(tm, il, 2500)
    fig, ax = plt.subplots(1, 2, figsize=(13.5, 5.4), gridspec_kw=dict(wspace=0.25, width_ratios=[1.5, 1]))
    ax[0].plot(te, ie, color=C["iin"], lw=1.0); ax[0].set_xlim(0, 20); ax[0].set_ylim(-0.3, 2.6)
    ax[0].set_xlabel("Time (ms), one line cycle"); ax[0].set_ylabel("Boost inductor current (A)")
    ax[0].set_title("Inductor current follows |sin| of the line", loc="left")
    pk = int(np.argmax(il)); tp = tm[pk]
    m = (tm > tp - 0.03) & (tm < tp + 0.03)
    ax[1].plot(tm[m] * 1e3 - tp * 1e3, il[m], color=C["iin"], lw=1.6)
    ax[1].set_xlabel("Time (µs) around the line peak"); ax[1].set_ylabel("Boost inductor current (A)")
    ax[1].set_title("Zoom: 100 kHz switching ripple", loc="left")
    ax[0].axvspan(tp - 0.15, tp + 0.15, color="#FDE68A", zorder=0)
    save_csv("B_REG_T01c2_inductor_last_cycle", dict(t_ms=te, il_A=ie))
    return finish(fig, "04_Individual_Stages", "PFC_inductor_current_230V_B_REG_T01c2")


def pfc_startup():
    r = Raw(os.path.join(SIM, "S2_PFC", "B", "B_T02c_c1.raw"))
    t, vb = r.sig("V(bus)"); _, pg = r.sig("V(pgnd)"); vb = vb - pg; tm = t * 1e3
    te, be = envelope(tm, vb, 3000)
    fig, ax = plt.subplots(figsize=(13, 5.0))
    ax.plot(te, be, color=C["bus"], lw=1.3); ax.set_xlim(0, tm[-1]); ax.set_ylim(0, 470)
    ax.axhline(450, color=C["thr"], ls="--", lw=1.2); ax.axhline(429, color="#6B7280", ls=":", lw=1.2); ax.text(2, 412, "PFC OVP stops switching ≈ 429 V", color="#374151", fontsize=12, va="top"); ax.text(2, 452, "bulk capacitor rating 450 V", color=C["thr"], fontsize=12, va="bottom")
    k = int(np.argmax(vb)); note(ax, tm[k], vb[k], "peak %.0f V" % vb[k], tm[k] + 15, 380)
    ax.set_xlabel("Time (ms)"); ax.set_ylabel("DC bus voltage (V)")
    save_csv("B_T02c_c1_bus_envelope", dict(t_ms=te, vbus_V=be))
    print("startup peak %.1f V at %.1f ms, end %.1f V" % (vb[k], tm[k], vb[-2000:].mean()))
    return finish(fig, "04_Individual_Stages", "PFC_startup_230V_B_T02c_c1")


if __name__ == "__main__":
    w = sys.argv[1:]
    if any(x in w for x in ("out", "in", "bus")):
        r = Raw(D5)
        if "out" in w: d5_output(r)
        if "in" in w: d5_input(r)
        if "bus" in w: d5_bus(r)
    if "llc" in w: llc_p0()
    if "zvs" in w: llc_zvs()
    if "pfcl" in w: pfc_inductor()
    if "pfcs" in w: pfc_startup()
