"""graphs_protection.py - protection-section graphs from the actual project RAW files."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pgraph import *

SIM = os.path.join(ROOT, "Simulation")
SEC = "02_Protection"


def off_spans(t, run):
    on = run > 0.5
    spans, i = [], 0
    while i < len(t):
        if not on[i]:
            j = i
            while j < len(t) and not on[j]:
                j += 1
            spans.append((t[i], t[min(j, len(t) - 1)]))
            i = j
        else:
            i += 1
    return spans


def shade(axes, spans, first_label=True):
    for k, (a, b) in enumerate(spans):
        for ax in axes:
            ax.axvspan(a, b, color="#E5E7EB", zorder=0)
    axes[0].text(0.0, 1.02, "grey band = converter OFF (L6599A stopped)", transform=axes[0].transAxes, fontsize=12,
                 color="#4B5563", ha="left", va="bottom")


def timer_case(rawname, out, imax, title_i, events, tmax):
    r = Raw(os.path.join(SIM, "S3_LLC", "C", rawname))
    t, rt = r.sig("V(rtns)"); _, tmr = r.sig("V(xs:tmr)"); _, dl = r.sig("V(delay)"); _, run = r.sig("V(xu1:run)")
    io = rt / 3e-3
    fig, ax = plt.subplots(3, 1, figsize=(12.5, 7.6), sharex=True, gridspec_kw=dict(hspace=0.18))
    shade(ax, off_spans(t, run))
    ax[0].plot(t, io, color=C["iout"]); ax[0].set_ylabel("Output\ncurrent (A)"); ax[0].set_ylim(-1, imax)
    ax[0].axhline(11, color=C["thr"], ls="--", lw=1.2); ax[0].text(tmax * 0.005, 11.3, "overload flag 11 A", color=C["thr"], fontsize=12, ha="left", va="bottom")
    ax[1].plot(t, tmr, color=C["timer"]); ax[1].set_ylabel("Fault timer\nV(xs:tmr) (V)"); ax[1].set_ylim(-0.2, 3.2)
    ax[1].axhline(2.5, color=C["thr"], ls="--", lw=1.2); ax[1].text(tmax * 0.005, 2.55, "trip level 2.5 V", color=C["thr"], fontsize=12, ha="left", va="bottom")
    ax[2].plot(t, dl, color=C["delay"]); ax[2].set_ylabel("L6599A\nDELAY pin (V)"); ax[2].set_ylim(-0.3, 5.2)
    ax[2].axhline(3.5, color="#6B7280", ls=":", lw=1.2); ax[2].text(0.05, 3.6, "stop > 3.5 V", fontsize=12, color="#374151", va="bottom")
    ax[2].axhline(0.33, color="#6B7280", ls=":", lw=1.2); ax[2].text(0.05, 0.45, "restart < 0.33 V", fontsize=12, color="#374151", va="bottom")
    ax[2].set_xlabel("Time (s)"); ax[2].set_xlim(0, tmax)
    for (axi, x, y, s, xt, yt) in events:
        note(ax[axi], x, y, s, xt, yt)
    save_csv(out, dict(t_s=t, iout_A=io, tmr_V=tmr, delay_V=dl, run=run))
    return finish(fig, SEC, out)


def ovp_switching():
    r = Raw(os.path.join(SIM, "S3_LLC", "C", "C4_e3b_ovp10.raw"))
    t, vo = r.sig("V(out)"); _, sg = r.sig("V(sgnd)"); vo = vo - sg
    _, dl = r.sig("V(delay)"); _, run = r.sig("V(xu1:run)"); _, ovo = r.sig("V(xs:ovo)")
    tm = t * 1e3
    te, ve = envelope(tm, vo, 2500); _, de = envelope(tm, dl, 2500)
    fig, ax = plt.subplots(2, 1, figsize=(12.5, 6.6), sharex=True, gridspec_kw=dict(hspace=0.15, height_ratios=[1.5, 1]))
    shade(ax, off_spans(tm, run))
    ax[0].plot(te, ve, color=C["vout"], lw=1.2); ax[0].set_ylabel("Output voltage (V)"); ax[0].set_ylim(0, 36)
    ax[0].axhline(30.94, color=C["thr"], ls="--", lw=1.2); ax[0].text(8.5, 31.4, "OVP trip level ≈ 31 V", color=C["thr"], fontsize=12, va="bottom")
    ax[0].axhline(24, color="#6B7280", ls=":", lw=1.1)
    ax[1].plot(te, de, color=C["delay"], lw=1.4); ax[1].set_ylabel("DELAY pin (V)"); ax[1].set_ylim(-0.3, 5.2)
    ax[1].axhline(3.5, color="#6B7280", ls=":", lw=1.1); ax[1].set_xlabel("Time (ms)"); ax[1].set_xlim(0, tm[-1])
    save_csv("ovp_e3b_envelope", dict(t_ms=te, vout_V=ve, delay_V=de))
    _, o1 = r.sig("V(out1)"); o1 = o1 - sg
    i1 = int(np.argmax(ovo > 6)); vt = o1[i1]
    ax[0].text(9, 31.4, "", fontsize=1)
    ax[0].axvline(20, color="#111827", lw=1.2, ls="-.")
    note(ax[0], 20, 24, "fault injected at 20 ms:\nfeedback opto LED opens", 2.0, 9.0)
    note(ax[0], tm[i1], 30.9, "OVP trips at %.2f V (sense point)\n%.1f ms after the fault" % (vt, tm[i1] - 20), 31.5, 34.0)
    note(ax[0], 39.09, 7.7, "automatic restart\n(soft start)", 41.5, 3.5)
    note(ax[1], 27.25, 3.6, "fault opto pulls DELAY up\n→ L6599A stops", 30.5, 4.3)
    return finish(fig, SEC, "ovp_opto_open_fullload_C4_e3b")


def brownout():
    r = Raw(os.path.join(SIM, "S2_PFC", "B", "B_T18b_brownout.raw"))
    t, vl = r.sig("V(l)")
    _, vb = r.sig("V(bus)"); _, pg = r.sig("V(pgnd)"); vb = vb - pg
    _, ens = r.sig("V(ens)"); _, el = r.sig("V(el)"); _, pgn = r.sig("V(pgnd)")
    te, le = envelope(t, vl, 3000); _, be = envelope(t, vb, 3000)
    _, ense = envelope(t, ens - pgn, 1500); te2, _ = envelope(t, ens, 1500); _, ele = envelope(t, el - pgn, 1500)
    fig, ax = plt.subplots(3, 1, figsize=(12.5, 7.8), sharex=True, gridspec_kw=dict(hspace=0.18, height_ratios=[1.2, 1.2, 0.8]))
    ax[0].plot(te, le, color=C["vin"], lw=0.8); ax[0].set_ylabel("Line voltage (V)"); ax[0].set_ylim(-170, 170)
    ax[1].plot(te, be, color=C["bus"], lw=1.4); ax[1].set_ylabel("DC bus (V)"); ax[1].set_ylim(250, 440)
    ax[1].axhline(380, color=C["thr"], ls="--", lw=1.1); ax[1].axhline(300, color=C["thr"], ls="--", lw=1.1)
    ax[1].text(0.40, 384, "LLC ON level 380 V", color=C["thr"], fontsize=12, va="bottom")
    ax[1].text(0.40, 296, "LLC OFF level 300 V", color=C["thr"], fontsize=12, va="top")
    ax[2].plot(te2, ense, color=C["iin"], lw=2, label="PFC enabled (LT1248 EN)")
    ax[2].plot(te2, ele, color=C["vout"], lw=2, ls="--", label="LLC running (L6599A LINE)")
    ax[2].set_ylim(-0.2, 1.35); ax[2].set_yticks([0, 1]); ax[2].set_yticklabels(["OFF", "ON"])
    ax[2].legend(loc=(0.37, 0.28), ncol=1, frameon=True); ax[2].set_xlabel("Time (s)"); ax[2].set_xlim(0, t[-1])
    label(ax[0], 0.25, 152, "line falls 100 → 60 VAC", fs=12)
    label(ax[0], 0.65, 152, "line returns 60 → 100 VAC", fs=12)
    note(ax[2], 0.351, 0.5, "PFC off at ≈ 66 VAC", 0.10, 0.45)
    note(ax[2], 0.648, 0.5, "PFC on at ≈ 80 VAC", 0.47, 1.17)
    note(ax[1], 0.358, 300, "LLC stops at 300 V", 0.12, 280)
    note(ax[1], 0.787, 380, "LLC restarts at 380 V", 0.52, 420)
    note(ax[1], 0.845, 307, "load returns: bus dips to ≈ 310 V\n(short switching spikes are filtered)\nLLC stays on", 0.86, 270, ha="left")
    save_csv("brownout_T18b_envelope", dict(t_s=te, vline_V=le, vbus_V=be))
    return fig, ax, finish


if __name__ == "__main__":
    which = sys.argv[1:] or ["ol", "cc", "ovp4", "ovp", "bo"]
    if "ol" in which:
        timer_case("C4t_t1_ovl13.raw", "overload_13A_timer_C4t_t1", 15, "13 A", [
            (0, 0.5, 13, "load steps 10 A → 13 A at 0.5 s", 1.0, 6.0),
            (1, 3.62, 2.5, "trip after 3.12 s", 4.9, 1.2),
            (2, 4.65, 0.33, "auto-restart after 1.03 s OFF", 5.3, 2.2),
            (1, 7.77, 2.5, "overload still present:\ntrips again after 3.12 s", 5.75, 2.75),
        ], 8.5)
    if "cc" in which:
        timer_case("C4t_t3_cc.raw", "cc_16A_timer_C4t_t3", 18, "16 A", [
            (0, 0.5, 16, "load demand 10 A → 16 A at 0.5 s", 1.0, 7.0),
            (1, 2.54, 2.5, "trip after 2.04 s\n(CC active → faster timer)", 3.2, 1.0),
            (2, 3.60, 0.33, "auto-restart after 1.06 s OFF", 4.0, 2.2),
        ], 6.5)
    if "ovp" in which:
        ovp_switching()
    if "bo" in which:
        fig, ax, fin = brownout()
        fin(fig, SEC, "brownout_100_60_100VAC_T18b")


def cc_switching():
    r = Raw(os.path.join(SIM, "S3_LLC", "C", "C4_e2_cc12.raw"))
    t, vo = r.sig("V(out)"); _, sg = r.sig("V(sgnd)"); vo = vo - sg
    _, ish = r.sig("I(Rsh)"); _, dl = r.sig("V(delay)"); _, run = r.sig("V(xu1:run)")
    io = np.abs(ish); tm = t * 1e3
    te, ve = envelope(tm, vo, 2500); _, ie = envelope(tm, io, 2500); _, de = envelope(tm, dl, 2500)
    m = (tm > 40) & (tm < 70); icc = io[m].mean(); vcc = vo[m].mean()
    fig, ax = plt.subplots(3, 1, figsize=(12.5, 7.6), sharex=True, gridspec_kw=dict(hspace=0.18))
    shade(ax, off_spans(tm, run))
    ax[0].plot(te, ve, color=C["vout"], lw=1.2); ax[0].set_ylabel("Output\nvoltage (V)"); ax[0].set_ylim(0, 30)
    ax[1].plot(te, ie, color=C["iout"], lw=1.2); ax[1].set_ylabel("Output\ncurrent (A)"); ax[1].set_ylim(0, 22)
    ax[1].axhline(15.5, color=C["thr"], ls="--", lw=1.2); ax[1].text(56, 16.2, "CC limit 15.5 A", color=C["thr"], fontsize=12, va="bottom")
    ax[2].plot(te, de, color=C["delay"], lw=1.4); ax[2].set_ylabel("DELAY\npin (V)"); ax[2].set_ylim(-0.3, 5.2)
    ax[2].axhline(3.5, color="#6B7280", ls=":", lw=1.1); ax[2].set_xlabel("Time (ms)"); ax[2].set_xlim(0, tm[-1])
    ax[0].axvline(20, color="#111827", lw=1.2, ls="-."); ax[1].axvline(20, color="#111827", lw=1.2, ls="-.")
    note(ax[0], 20, 22, "1.2 Ω overload applied at 20 ms", 24, 27.0)
    note(ax[0], 55, vcc, "output falls to %.1f V\n(current is held, not the voltage)" % vcc, 76, 9.0)
    note(ax[1], 50, icc, "current held at %.1f A" % icc, 30, 5.0)
    note(ax[1], 21.5, 20, "short overshoot while the\nCC loop takes over (≈ 4 ms)", 30, 20.5)
    note(ax[2], 71.6, 3.6, "timer trips → L6599A stops", 76, 4.4)
    note(ax[0], 102, 5, "automatic restart", 108, 15)
    save_csv("cc_1p2ohm_e2_envelope", dict(t_ms=te, vout_V=ve, iout_A=ie, delay_V=de))
    print("CC avg 40-70 ms: %.2f A, %.2f V" % (icc, vcc))
    return finish(fig, SEC, "cc_1p2ohm_overload_C4_e2_timescaled")


if __name__ == "__main__" and "ccsw" in sys.argv:
    cc_switching()
