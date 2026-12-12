"""PDF 2 - System Testing, Validation & Performance Evaluation (content)."""
from common import *

TITLE = "SDR-240-24 Simulation Model - System Testing, Validation & Performance Evaluation"
F = Figs()
LOG = "Results/Logs/"


def card(tid, name, status, meta):
    """Test header + key-facts strip. meta: list of (key, value)."""
    return (f'<h2 id="{tid}" class="testhead"><span><span class="id">{tid}</span>&nbsp;&nbsp;<span class="nm">{name}</span></span>'
            f' <span>{badge(status)}</span></h2>' + strip(meta) + "<!--/card-->")


def sec(t):
    return f'<div class="sec">{t}</div>'


def files(rows):
    return table(["Role", "File (relative to the project root)"], rows, cls="compact", widths=["22%", "78%"])


# ---------------------------------------------------------------- diagrams
def svg_validation_arch():
    W, H = 700, 250
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Arial" font-size="10">',
         '<defs><marker id="v1" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#1F3A5F"/></marker></defs>']

    def b(x, y, w, h, t1, t2, t3="", fill="#eef2f6", st="#1F3A5F"):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{st}" stroke-width="1.2"/>'
                 f'<text x="{x+w/2}" y="{y+15}" text-anchor="middle" font-weight="700" fill="#1F3A5F">{t1}</text>'
                 f'<text x="{x+w/2}" y="{y+29}" text-anchor="middle" fill="#333" font-size="9.3">{t2}</text>')
        if t3:
            o.append(f'<text x="{x+w/2}" y="{y+42}" text-anchor="middle" fill="#555" font-size="9">{t3}</text>')

    def ar(x1, y1, x2, y2, dash=False):
        d = ' stroke-dasharray="5 3"' if dash else ""
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#1F3A5F" stroke-width="1.4" marker-end="url(#v1)"{d}/>')
    o.append('<text x="8" y="14" fill="#2A7F8E" font-weight="600">Level 1: stage benches (ideal stimuli at the stage boundary)</text>')
    b(8, 22, 160, 50, "S1 front end", "Line source; no load / CP sink", "inrush, leakage, switch-on")
    b(180, 22, 160, 50, "S2 PFC", "Constant-power sink 250 W", "steady state, start-up, steps")
    b(352, 22, 160, 50, "S3a / S3b LLC", "Ideal bus 400 V (+19.1 Vpp)", "gain, ZVS, ripple, loop")
    b(524, 22, 168, 50, "S3c protections", "Switching + timing benches", "CC, OCP, timers, OVP, DC OK")
    o.append('<text x="8" y="100" fill="#2A7F8E" font-weight="600">Level 2: system evidence</text>')
    b(180, 108, 332, 52, "S4 sequential one-way cascade", "Recorded S2 bus (0.5 µs PWL) drives frozen S3c LLC", "line cases 88–264 VAC, hold-up", fill="#e6f4f6", st="#2A7F8E")
    b(524, 108, 168, 52, "S4-0 integrated netlist", "S2 + S3c simultaneous", "stopped: 58 s / ms (L-S4-1)", fill="#fdecea", st="#C62828")
    ar(260, 72, 300, 108); ar(432, 72, 400, 108)
    ar(260, 72, 560, 108, True); ar(608, 72, 608, 108, True)
    o.append('<text x="8" y="190" fill="#2A7F8E" font-weight="600">Level 3: derived results</text>')
    b(180, 198, 332, 44, "Calculated system quantities [Calc]", "η_total = η_(front end + PFC) × η_LLC", fill="#f3eefb", st="#6D597A")
    ar(346, 160, 346, 198)
    o.append('<text x="8" y="215" fill="#555" font-size="9">No hardware was built:</text><text x="8" y="228" fill="#555" font-size="9">all evidence is simulation</text><text x="8" y="241" fill="#555" font-size="9">or calculation.</text>')
    o.append("</svg>")
    return "".join(o)


def svg_timing_b2ovl():
    """Timing sequence of B2ovl / B2cc12 (simplified, from recorded event times)."""
    W, H = 700, 236
    x0, x1, t0, t1 = 70, 690, 0.0, 12.0
    X = lambda t: x0 + (t - t0) / (t1 - t0) * (x1 - x0)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Arial" font-size="9.5">']
    rows = [("Load current", 22), ("Overload flag", 62), ("Shutdown (SD)", 102), ("Overload timer", 142)]
    for nm, y in rows:
        o.append(f'<text x="4" y="{y+14}" fill="#1F3A5F" font-weight="600">{nm}</text>')
        o.append(f'<line x1="{x0}" x2="{x1}" y1="{y+30}" y2="{y+30}" stroke="#ddd"/>')
    # load: 10A 0-0.5, 15A 0.5-3.4, 10A 3.4-4.4, 13A 4.4-12
    def step(pts, y, hi, lo, col):
        d = []
        for i, (t, v) in enumerate(pts):
            yy = y + 30 - (v - lo) / (hi - lo) * 26
            d.append(f"{'M' if i == 0 else 'L'}{X(t):.1f},{yy:.1f}")
        o.append(f'<path d="{" ".join(d)}" fill="none" stroke="{col}" stroke-width="1.8"/>')
    step([(0, 10), (0.5, 10), (0.5, 15), (3.4, 15), (3.4, 10), (4.4, 10), (4.4, 13), (12, 13)], 22, 15, 9, NAVY)
    o.append(f'<text x="{X(1.6)}" y="20" fill="#333">15 A (2.9 s)</text><text x="{X(5.6)}" y="20" fill="#333">13 A</text><text x="{X(3.55)}" y="43" fill="#333">10 A</text>')
    step([(0, 0), (0.5, 0), (0.5, 1), (3.40, 1), (3.40, 0), (4.40, 0), (4.40, 1), (7.40, 1), (7.40, 0), (8.40, 0), (8.40, 1), (11.40, 1), (11.40, 0), (12, 0)], 62, 1, 0, "#E09F3E")
    step([(0, 0), (7.40, 0), (7.40, 1), (8.40, 1), (8.40, 0), (11.40, 0), (11.40, 1), (12, 1)], 102, 1, 0, C_FAIL)
    # timer ramps
    tp = [(0, 0), (0.5, 0), (3.40, 0.967), (3.45, 0.967), (3.45, 0), (4.40, 0), (7.40, 1.0), (7.40, 0), (8.40, 0), (11.40, 1.0), (11.40, 0), (12, 0)]
    step(tp, 142, 1, 0, TEAL)
    o.append(f'<line x1="{x0}" x2="{x1}" y1="{142+4}" y2="{142+4}" stroke="{C_FAIL}" stroke-dasharray="4 3"/><text x="{X(8.5)}" y="{142+1}" fill="{C_FAIL}" font-size="8.5">full scale = 3 s</text>')
    o.append(f'<text x="{X(0.7)}" y="{142+1}" fill="#333" font-size="8.5">peak 0.967 of full scale: no trip</text>')
    for t, lab in [(7.40, "trip 3.0000 s"), (8.40, "restart +1.0000 s"), (11.40, "re-trip 3.0000 s")]:
        o.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="20" y2="184" stroke="#9E2A2B" stroke-dasharray="2 3"/>'
                 f'<text x="{X(t):.1f}" y="{196 if t != 8.40 else 207}" text-anchor="middle" fill="#9E2A2B" font-size="8.6">{lab}</text>')
    for t in range(0, 13, 1):
        o.append(f'<text x="{X(t):.1f}" y="221" text-anchor="middle" fill="#555">{t}</text>')
    o.append(f'<text x="{(x0+x1)/2}" y="234" text-anchor="middle" fill="#333">Time [s] (timing bench, TSCALE = 1)</text>')
    o.append("</svg>")
    return "".join(o)


def chart_inrush():
    return bar_chart(["230 V|stiff", "115 V|stiff", "230 V|IEC Z", "115 V|IEC Z"],
                     [("Simulated [Sim]", [54.6, 26.8, 42.8, 20.9], NAVY), ("Datasheet typ. [DS]", [55, 33, 55, 33], "#9AA6B0")],
                     "Bulk-charging peak [A]", w=340, h=240, ymax=70)


def chart_s2_pf():
    a = bar_chart(["88 V", "115 V", "230 V", "264 V"], [("PF [Sim]", [0.9995, 0.9993, 0.9932, 0.9902], NAVY)],
                  "Power factor", ymin=0.90, ymax=1.0, w=330, h=220, refline=(0.93, "minimum 0.93 [DS]"),
                  fmt=lambda v: f"{v:.4f}" if v > 0.95 else f"{v:.2f}", legend=False)
    b = bar_chart(["88 V", "115 V", "230 V", "264 V"], [("THD [Sim]", [3.00, 2.88, 5.23, 6.20], TEAL)],
                  "Input-current THD [%]", ymax=8, w=330, h=220, legend=False, fmt=lambda v: f"{v:.2f}" if v % 1 else str(int(v)))
    return f'<div style="display:flex;gap:6pt;justify-content:center">{a}{b}</div>'


def chart_ripple_s3b():
    return bar_chart(["10 A", "5 A", "1 A", "0 A|(burst)"],
                     [("Cz = 4.7 nF (superseded)", [53.0, 55.8, 59.2, 68.9], "#9AA6B0"), ("Cz = 3.3 nF (final)", [39.3, 40.8, 43.6, 69.1], NAVY)],
                     "Output ripple [mVp-p]", ymax=80, w=600, h=230, refline=(50, "limit 50 mVp-p [DS]"))


def chart_ripple_s4():
    return bar_chart(["88 VAC|9 A", "115 VAC|10 A", "230 VAC|10 A", "264 VAC|10 A"],
                     [("Output ripple, real PFC bus [Sim]", [27.8, 29.1, 25.4, 24.9], NAVY)],
                     "Output ripple [mVp-p]", ymax=60, w=600, h=220, refline=(50, "limit 50 mVp-p [DS]"), legend=False)


def chart_eff():
    return bar_chart(["88 VAC|9 A", "115 VAC", "230 VAC", "264 VAC"],
                     [("Front end + PFC [Sim]", [92.17, 94.39, 97.42, 97.72], "#9AA6B0"),
                      ("LLC stage [Sim]", [96.31, 96.17, 96.21, 96.17], TEAL),
                      ("Overall [Calc]", [88.77, 90.77, 93.73, 93.98], NAVY),
                      ("Overall incl. 2.3 W [Calc]", [87.87, 89.94, 92.87, 93.12], "#E09F3E")],
                     "Efficiency [%]", ymin=85, ymax=100, w=700, h=265, refline=(94, "94 % typ. [DS]"),
                     fmt=lambda v: f"{v:.1f}")


def chart_holdup():
    t = [0, 10, 20, 30, 40]
    return line_chart([("Bus voltage, 230 VAC [Sim]", list(zip(t, [399.6, 363.1, 322.6, 276.1, 220.0])), NAVY, False),
                       ("Bus voltage, 115 VAC [Sim]", list(zip(t, [398.3, 361.6, 320.9, 274.1, 217.5])), "#E09F3E", True)],
                      "Time after AC removal [ms]", "Bus voltage [V]", xr=(0, 55), yr=(200, 420), w=600, h=250,
                      hlines=[(300, "300 V minimum design bus (P2)", C_FAIL)],
                      vlines=[(20, "20 ms [DS]", GREY), (39.5, "V_out < 23.76 V: 39.5 ms", TEAL)], legend_pos="bl")


def chart_gain():
    f = [70, 75, 80, 85, 90, 95, 100, 105, 110, 120, 135]
    c1 = [1.270, 1.194, 1.135, 1.090, 1.051, 1.021, 0.995, 0.973, 0.953, 0.915, 0.868]
    c2 = [1.300, 1.211, 1.146, 1.095, 1.055, 1.023, 0.998, 0.976, 0.959, 0.929, 0.895]
    fh = [1.216, 1.159, 1.114, 1.078, 1.047, 1.022, 1.000, 0.981, 0.964, 0.936, 0.902]
    return line_chart([("400 V, 100 % load [Sim]", list(zip(f, c1)), NAVY, False),
                       ("400 V, 50 % load [Sim]", list(zip(f, c2)), TEAL, False),
                       ("FHA, 100 % load [Calc]", list(zip(f, fh)), "#E09F3E", True)],
                      "Switching frequency [kHz]", "Voltage gain M", xr=(65, 140), yr=(0.85, 1.32), w=600, h=250,
                      vlines=[(100, "f_r", GREY)])


def build():
    S = []
    a = S.append

    # ============================================================ 1 Overview
    a('<h1 id="s1">1 Validation Overview</h1>')
    a(table(["Item", "Description"], [
        ["Object of validation", "LTspice switching-level model of a 240 W, 24 V / 10 A PSU with CCM boost PFC and LLC DC-DC conversion, designed to reproduce the published behaviour of the Mean Well SDR-240-24."],
        ["Nature of the evidence", "<b>Simulation only.</b> No prototype was built and no laboratory measurement exists. Every result is either an LTspice result " + tag("SIM") + ", a characterisation of a device or controller model " + tag("CHAR") + ", or arithmetic on simulated values " + tag("CALC") + "."],
        ["Reference requirements", "Datasheet values R1–R28 (<code>Documentation/02_Datasheet_Analysis.md</code>). Where the datasheet is silent, criteria are project assumptions and are labelled as such."],
        ["Test plan", "<code>Documentation/06_Test_and_Validation_Plan.md</code> (test matrix T01–T22, measurement definitions, timer-scaling policy)."],
        ["Companion document", "<i>01_Final_Component_Selection_and_Design_Decisions.pdf</i> (component values and design rationale)."],
    ], cls="kv", widths=["24%", "76%"]))
    a('<h2 id="s1-1">1.1 Validation approach</h2>')
    a(F.fig(svg_validation_arch(), "Validation architecture. Stage benches isolate one stage with ideal stimuli at its boundary; system behaviour is assessed by a sequential one-way cascade because the simultaneous integrated simulation did not complete.", "Documentation/06_Test_and_Validation_Plan.md; Documentation/11_Project_Status_and_Next_Step.md §5–6"))
    a(ul(["<b>Stage benches</b> isolate one stage. The circuit under test is the frozen stage netlist; the bench supplies the line source, an ideal bus or a constant-power sink, the load, fault switches and measurement elements.",
          "<b>S4 cascade:</b> the recorded PFC bus voltage of the frozen S2 runs is replayed (0.5 µs PWL) into the frozen S3c LLC. The coupling is one-way: LLC current ripple does not act back on the PFC, and dynamic interaction between the two control loops is not represented.",
          "<b>Integrated netlist:</b> the simultaneous PFC + LLC simulation (S4-0) was stopped by the runtime rule and showed convergence problems (L-S4-1). <b>No result in this report comes from a simultaneous simulation of both stages.</b>",
          "<b>Timer scaling:</b> switching benches may shorten protection timers by a factor TSCALE (marked <b>SCALED</b>). Final timing values are verified at TSCALE = 1 on a timing bench that replays recorded switching-bench sense signals through the identical protection subcircuit (sha256 0f38cd9c…)."]))
    a('<h2 id="s1-2">1.2 Status definitions and evidence labels</h2>')
    a(table(["Status", "Meaning"], [
        [badge("PASS"), "All stated criteria met by simulation evidence of the stated design version."],
        [badge("PARTIAL"), "Some criteria met; at least one criterion failed, was not evaluated, or was met only on an earlier design version."],
        [badge("FAIL"), "The primary criterion was not met."],
        [badge("INC"), "No acceptance criterion exists or the evidence does not allow a verdict; results are reported as characterisation."],
    ], cls="compact", widths=["22%", "78%"]))
    a("<p>Status symbols (✔ ◐ ✘ ?) carry the meaning independently of colour. Expected values are classified as:</p>")
    a(table(["Class", "Meaning"], [
        ["<b>Requirement</b>", "Value stated in the datasheet " + tag("DS") + "."],
        ["<b>Project criterion</b>", "Acceptance limit set by the project test plan where the datasheet gives none " + tag("ASM") + "."],
        ["<b>Theoretical expectation</b>", "Value predicted by a design calculation " + tag("CALC") + "; used to judge agreement, not compliance."],
    ], cls="compact", widths=["22%", "78%"]))
    a(LEGEND_EVIDENCE)
    a('<h2 id="s1-3">1.3 Design versions referred to in this report</h2>')
    a(table(["Version", "Description", "Tests affected"], [
        ["<b>Final (frozen)</b>", "S2 with separate OVP divider; S3b type III with C<sub>z</sub> = 3.3 nF; S3c with fixes F1 (tracking CC clamp) and F2 (100 µs CC-flag qualifier)", "All tests unless stated"],
        ["S2 pre-OVP-divider", "OVP pin on the shared voltage-loop divider tap; identical otherwise (+0.16 W divider loss missing)", "T-S2-00, T-S2-01 (steady state); start-up history in T-S2-02"],
        ["S3b, C<sub>z</sub> = 4.7 nF", "Pre-final compensator; DC set-point, crossover and soft start identical", "T-S3b-02, T-S3b-03, T-S3b-04; comparison in T-S3b-01 and T-S3b-05"],
        ["S3c v1 / F1", "Fixed 9 V CC clamp (v1); tracking clamp without qualifier (F1)", "Superseded runs, listed in Appendix A; C0, E1, E1b, E3a, E4 evidence is from F1, identical for these cases"],
    ], cls="compact", widths=["20%", "52%", "28%"]))
    a('<h2 id="s1-4">1.4 Simulation settings common to all tests</h2>')
    a(ul(["LTspice 26.1.1, alternate solver (<code>.options solver=alt</code>), waveform compression off (<code>plotwinsize=0</code>).",
          "Maximum time step 40 ns for LLC benches (a relaxed step failed the ripple calibration by +1.28 mV, C1 vs C0); 0.2 µs for PFC benches.",
          "Device models at 27 °C; no thermal model except the NTC self-heating model.",
          "Steady-state values are taken from the last full line cycles (S2: last 4 cycles; S4: last cycle of a 50 ms run) and checked by window-to-window drift.",
          "Runs executed strictly sequentially; every log is archived in <code>Results/Logs/</code>."]))

    # ============================================================ 2 S1
    a('<h1 id="s2">2 Stage S1 – Front End</h1>')
    a(card("T-S1-01", "Cold-start inrush current", "PASS", [("Stage", "S1 front end"), ("Level", "Stage bench"), ("Analysis", ".tran, 4 steps"), ("Version", "Final S1")]))
    a(sec("Test set-up"))
    a(files([["Circuit / bench", "<code>Simulation/S1_FrontEnd/S1_T01_Inrush.asc</code> (circuit under test: S1 filter, NTC, bridge, Dbyp, Lboost, Cbulk)"],
             ["Log / results", "<code>" + LOG + "S1_T01_Inrush_20261203-0111.log</code>; <code>Results/Tables/S1_results.md</code>"]]))
    a(ul(["<b>Stimulus:</b> sine source switched on at 90° (line peak, worst case), 1 µs ramp; NTC at 25 °C; no load; PFC inactive.",
          "<b>Measured:</b> bulk-charging peak I(Dbyp) + I(Lboost) (excludes the X-capacitor spike), line-current peak, I²t, bus peak, NTC temperature.",
          "<b>Objective:</b> verify that the 5 Ω NTC reproduces the datasheet cold-start inrush."]))
    a(sec("Conditions, expected and actual results"))
    a(table(["Case", "Line / source", "Expected [DS]", "Criterion [ASM]", "Bulk-charging peak", "Δ", "Line peak incl. Cx", "Status"], [
        ["1", "230 V / 50 Hz, IEC 60725 (0.4 Ω + 796 µH)", "55 A", "±20 %", "42.8 A", "−22 %", "43.0 A", "Information"],
        ["2", "115 V / 60 Hz, IEC 60725", "33 A", "±20 %", "20.9 A", "−37 %", "21.0 A", "Information"],
        ["3", "230 V / 50 Hz, stiff (0.05 Ω + 20 µH)", "55 A", "±20 %", "<b>54.6 A</b>", "−1 %", "82.0 A", "✔ Met"],
        ["4", "115 V / 60 Hz, stiff", "33 A", "±20 %", "<b>26.8 A</b>", "−19 %", "40.8 A", "✔ Met (marginal)"],
    ], cls="compact", widths=["6%", "26%", "10%", "10%", "13%", "8%", "13%", "14%"]))
    a("<p class='tcap'>The pass criterion &ldquo;same order as 55 A / 33 A (±20 %)&rdquo; is a project criterion (test plan T01). The datasheet test-source impedance is not published " + tag("NS") + "; the stiff-source cases are the comparison basis, the IEC cases are reported for information.</p>")
    a(F.fig(chart_inrush(), "Simulated cold-start inrush against datasheet typical values.", "Results/Tables/S1_results.md (T01)"))
    a(F.fig(WF + "S1_T01_inrush_case3.svg", "Inrush waveform, case 3 (230 VAC, stiff source, 90° switch-on).", "Results/Waveforms/S1_T01_inrush_case3.svg", width="86%", bordered=True))
    a(sec("Engineering interpretation"))
    a(ul(["<b>Confirmed:</b> 98–99 % of the inrush flows through the bypass diode (54.4 A of 54.6 A); the boost inductor carries &lt; 0.9 A. NTC temperature rises only to 29.8 °C during the event (τ<sub>th</sub> = 80 s).",
          "<b>Confirmed:</b> the 115 V / 230 V current ratio of the model is 0.49 because a linear limiter gives I ∝ V; the datasheet ratio is 0.60.",
          "<b>Possible causes of the 115 V deviation (not determined):</b> different limiter characteristic in the real unit, different test-source impedance, different switch-on phase " + tag("INF") + ".",
          "The line-current peak including the X-capacitor charging spike (82.0 A) is a different quantity from the datasheet inrush and is not used for the comparison."]))

    a(card("T-S1-02", "Earth leakage current", "PASS", [("Stage", "S1 front end"), ("Level", "Stage bench"), ("Analysis", ".tran, 3 steps"), ("Version", "Final S1")]))
    a(files([["Circuit / bench", "<code>Simulation/S1_FrontEnd/S1_T02_Leakage.asc</code>"],
             ["Log / results", "<code>" + LOG + "S1_T02_Leakage_20261203-0111.log</code>; <code>Results/Tables/S1_results.md</code>"]]))
    a(ul(["<b>Objective:</b> verify the Y-capacitor leakage into FG against the datasheet limit. <b>Measured:</b> RMS current in the FG connection of Cy1/Cy2."]))
    a(table(["Case", "Condition", "Requirement [DS]", "Expected [Calc]", "Simulated", "Status"], [
        ["1", "240 VAC / 60 Hz (datasheet condition)", "&lt; 1 mA", "0.199 mA", "<b>0.200 mA</b>", badge("PASS")],
        ["2", "240 VAC / 50 Hz", "&lt; 1 mA", "0.166 mA", "0.166 mA", badge("PASS")],
        ["3", "264 VAC / 50 Hz", "(not specified)", "0.182 mA", "0.183 mA", "Information"],
    ], cls="compact", widths=["7%", "31%", "15%", "15%", "14%", "18%"]))
    a("<p>Agreement with the hand calculation within 0.5 %. An earlier run without choke core loss gave 0.219 mA because of a lossless resonance; the final model includes R<sub>par</sub> = 2 kΩ (see document 01 §3.3).</p>")

    a(card("T-S1-03", "Switch-on overshoot sensitivity and hot-restart inrush", "INC", [("Stage", "S1 front end"), ("Level", "Stage bench"), ("Analysis", ".tran, 6 steps"), ("Version", "Final S1")]))
    a(files([["Circuit / bench", "<code>Simulation/S1_FrontEnd/S1_T03_SwitchOn.asc</code>"],
             ["Log / results", "<code>" + LOG + "S1_T03_SwitchOn_20261203-0113.log</code>; <code>Results/Tables/S1_results.md</code>; <code>Results/Waveforms/S1_T03_switch_on_sensitivity.svg</code>"]]))
    a(ul(["<b>Objective:</b> characterise the line-node overshoot at switch-on and the inrush after a hot restart (NTC still hot). <b>No acceptance criterion exists:</b> the datasheet specifies inrush for a cold start only " + tag("DS") + "."]))
    a(table(["Case", "Condition", "Peak |V(L)|", "Bulk-charging peak", "I²t", "Bridge reverse V"], [
        ["1", "230 V, 90°, baseline", "588 V", "54.6 A", "1.80 A²s", "324 V"],
        ["2", "230 V, 45° switch-on", "416 V", "39.5 A", "1.39 A²s", "324 V"],
        ["3", "230 V, 90°, + 275 VAC MOV", "585 V", "54.4 A", "1.79 A²s", "324 V"],
        ["4", "230 V, 90°, lossy wiring (Q ≈ 10)", "548 V", "52.1 A", "1.68 A²s", "324 V"],
        ["5", "230 V, 90°, <b>hot restart</b>, NTC 103 °C", "585 V", "<b>147.6 A</b>", "7.19 A²s", "354 V"],
        ["6", "115 V, 90°, <b>hot restart</b>, NTC 138 °C", "293 V", "<b>82.6 A</b>", "2.18 A²s", "192 V"],
    ], cls="compact", numcols=(2, 3, 4, 5), widths=["7%", "37%", "13%", "17%", "12%", "14%"]))
    a(ul(["<b>Findings:</b> the 588 V line-node ring with an ideal stiff source is not clamped by a 275 VAC MOV (1.2 A, 4 mJ) and is reduced only by wiring losses or a later switch-on phase. A hot restart raises the inrush 2.7× (230 V) because the NTC stays in circuit.",
          "<b>Interpretation:</b> the overshoot is a consequence of the lossless, inductance-only source model; its magnitude in hardware depends on wiring and mains impedance " + tag("INF") + ". The hot-restart result motivates the relay-bypass option, which was not implemented (limiter study on hold)."]))

    # ============================================================ 3 S2
    a('<h1 id="s3">3 Stage S2 – Boost PFC</h1>')
    a(box("All S2 benches drive the frozen PFC with the stiff line source (0.05 Ω + 20 µH) and replace the LLC by a constant-power sink of 250 W (225 W at 88 VAC, 90 % input derating). The S4 cascade later confirmed that the real LLC draws 248.8–248.9 W (223.8 W at 88 VAC), i.e. within 0.55 % of the sink.", "Common bench configuration", "note"))
    a(card("T-S2-00", "PFC device selection (Q1 / boost diode)", "PASS", [("Stage", "S2 PFC"), ("Level", "Stage bench"), ("Analysis", ".tran, 3 variants"), ("Version", "Pre-OVP-divider")]))
    a(files([["Circuit / bench", "<code>Simulation/S2_PFC/S2_T00_*.asc</code> (variants of the T01 115 V bench)"],
             ["Results", "<code>Results/Tables/S2_results.md</code> (T00)"]]))
    a(ul(["<b>Objective:</b> select the MOSFET and boost diode with the lowest total loss at the highest-loss operating point (115 VAC / 60 Hz / 250 W). <b>Criterion:</b> lowest P<sub>in</sub> at identical output and initial state " + tag("ASM") + "."]))
    a(table(["Variant", "P<sub>in</sub> [W]", "P<sub>Q1</sub> [W]", "P<sub>Dboost</sub> [W]", "PFC-stage η", "THD [%]", "Outcome"], [
        ["<b>SPA11N60C3 + RFUH10TF6S</b>", "266.92", "4.187", "0.017", "96.42 %", "2.88", "<b>Selected</b>"],
        ["R6020PNJ + RFUH10TF6S", "269.37", "6.252", "0.458", "95.55 %", "3.06", "+2.45 W"],
        ["SPA11N60C3 + UPSC600", "265.35", "2.480", "1.272", "96.98 %", "2.88", "−1.57 W, under-rated part"],
    ], cls="compact", numcols=(1, 2, 3, 4, 5), hl_rows=(0,), widths=["30%", "10%", "10%", "12%", "12%", "9%", "17%"]))
    a("<p><b>Interpretation:</b> the individual Q1 and diode values are not reliable (the diode average is the small difference of ±360 W terms); the decision rests on P<sub>in</sub>, which is exact. The Schottky variant only shows the potential of a SiC diode; the 1 A part is not rated for the application.</p>")

    a(card("T-S2-01", "PFC steady state at four line voltages", "PASS", [("Stage", "S2 PFC"), ("Level", "Stage bench"), ("Analysis", ".tran + .four, last 4 cycles"), ("Version", "Pre-OVP-divider")]))
    a(files([["Circuit / bench", "<code>Simulation/S2_PFC/S2_T01_Steady.asc</code> (cases c1–c4; NTC held near thermal equilibrium)"],
             ["Logs", "<code>" + LOG + "S2_T01_Steady_c1_20261203-1019.log</code>, <code>…c2_20261203-1031.log</code>, <code>…c3_20261203-1025.log</code>, <code>…c4_20261203-0320.log</code>"],
             ["Results", "<code>Results/Tables/S2_results.md</code> (T01); waveforms <code>Results/Waveforms/S2_T01_case*.svg</code>"]]))
    a(ul(["<b>Objective:</b> verify bus regulation, power factor, input current and harmonic content over the input range; record the front-end + PFC loss budget.",
          "<b>Measured:</b> V<sub>bus</sub> average/ripple, PF, I<sub>in,rms</sub>, THD (LTspice .four, cross-checked by an independent DFT), element losses (AVG(v·i)), component stresses (250 ns averaged)."]))
    a(table(["Quantity", "88 V / 60 Hz / 225 W", "115 V / 60 Hz", "230 V / 50 Hz", "264 V / 50 Hz", "Expected", "Class"], [
        ["V<sub>bus</sub> average", "398.10 V", "399.83 V", "400.16 V", "400.14 V", "400 V ±2 %", "Project criterion"],
        ["Power factor", "0.9995", "0.9993", "<b>0.9932</b>", "0.9902", "&gt; 0.93; typ. 0.99 / 0.94 (115/230 V)", "Requirement"],
        ["I<sub>in,rms</sub>", "2.843 A", "2.325 A", "1.124 A", "0.979 A", "typ. 2.6 A / 1.3 A (115/230 V)", "Requirement (typ.)"],
        ["THD of I<sub>in</sub> (2–40)", "3.00 %", "2.88 %", "5.23 %", "6.20 %", "not specified", "—"],
        ["Front end + PFC η (dE/dt corr.)", "92.17 %", "94.39 %", "97.42 %", "97.72 %", "—", "Reported"],
        ["V<sub>DS,max</sub> of Q1", "409.0 V", "409.7 V", "408.1 V", "407.9 V", "650 V device", "Rating"],
        ["Inductor peak (250 ns avg.)", "4.66 A", "4.00 A", "2.07 A", "1.71 A", "4.36 A at 88 V [Calc]; trip 6.49 A", "Theoretical"],
        ["Non-physical samples", "0", "0", "0", "0", "0", "Project criterion"],
    ], cls="compact", widths=["20%", "12%", "11%", "11%", "11%", "22%", "13%"]))
    a(F.fig(chart_s2_pf(), "Power factor and input-current THD over the input range (constant-power sink matched to the LLC load).", "Results/Tables/S2_results.md (T01)"))
    a(F.fig(WF + "S2_T01_case2_230V.svg", "230 VAC / 250 W steady state: input voltage and current, bus voltage.", "Results/Waveforms/S2_T01_case2_230V.svg; log S2_T01_Steady_c2_20261203-1031.log", width="88%", bordered=True))
    a(sec("Interpretation"))
    a(ul(["<b>All criteria met.</b> The datasheet PF trend (higher at 115 V than at 230 V) is reproduced; absolute PF at 230 V exceeds the typical value (0.9932 vs 0.94). The X-capacitor reactive current is the main PF-reducing mechanism in the model; the real filter is unknown " + tag("INF") + ".",
          "Input currents are 11–14 % below the typical datasheet values, consistent with a higher model efficiency and PF.",
          "<b>Bus drift at low line:</b> +2.96 V (115 V) and +5.49 V (88 V) between the two 4-cycle windows; efficiencies are corrected for the stored-energy change (dE/dt). The 88 V point is therefore less settled than the others.",
          "<b>Version note:</b> these runs predate the separate OVP divider; the final design dissipates 0.16 W more (≈ 0.06 efficiency points)."]))
    a(box("Raw single-sample current maxima (inductor 15–17.5 A, MOSFET 45–53 A) occur at the Q1 turn-on edge (diode recovery and 20 pF winding capacitance with inductance-free wiring) and are not design stress values. The 250 ns averages are used. The simulated bulk-capacitor ripple current (1.91 A rms at 115 V, raw) exceeds the calculated 1.24 A requirement; this is an open item in document 01 §4.5.", "Measurement note", "note"))

    a(card("T-S2-02", "PFC cold start-up", "PARTIAL", [("Stage", "S2 PFC"), ("Level", "Stage bench"), ("Analysis", ".tran"), ("Version", "Final S2 (and superseded)")]))
    a(files([["Circuit / bench", "<code>Simulation/S2_PFC/S2_T02_Startup.asc</code>"],
             ["Logs", "<code>" + LOG + "S2_T02_Startup_c1_20261203-1320.log</code> (230 V, final) and the 115 V counterpart"],
             ["Results", "<code>Results/Tables/S2_results.md</code> (T02); <code>Documentation/09_S2_PFC_Design_and_Results.md</code> §6"]]))
    a(ul(["<b>Stimulus:</b> AC on at 90°; V<sub>CC</sub> applied 50 ms later (the model has no UVLO); 250 W load 150 ms after V<sub>CC</sub>, 1 ms ramp.",
          "<b>Objective:</b> verify a controlled bus start-up without exceeding device ratings, and settling to 400 V."]))
    a(table(["Criterion", "Expected", "Class", "230 V", "115 V", "Status"], [
        ["Bus peak", "≤ 450 V (Cbulk rating)", "Rating / project criterion", "443.3 V", "442.3 V", "✔ Met (7 V margin)"],
        ["V<sub>DS,max</sub> of Q1", "&lt; 650 V", "Rating", "432.5 V", "431.6 V", "✔ Met"],
        ["Rise V<sub>CC</sub>-on → 390 V", "—", "Reported", "20.7 ms", "31.2 ms", "—"],
        ["Bus at end of run", "400 V ±2 % (392–408 V)", "Project criterion", "417.25 V", "421.10 V", "✘ Not met"],
        ["Non-physical samples", "0", "Project criterion", "0", "0", "✔ Met"],
    ], cls="compact", widths=["20%", "20%", "18%", "11%", "11%", "20%"]))
    a(table(["Version", "Bus peak 230 V", "Bus peak 115 V", "Result"], [
        ["Superseded: OVP pin on the shared voltage-loop divider", "555.0 V", "504.5 V", "✘ FAIL (105 V above the capacitor rating)"],
        ["<b>Final: separate OVP divider</b>", "<b>443.3 V</b>", "<b>442.3 V</b>", "✔ Within rating"],
    ], cls="compact", hl_rows=(1,), widths=["44%", "16%", "16%", "24%"]))
    a(F.fig(WF + "S2_T02_startup_case1_230V.svg", "Cold start-up at 230 VAC with the final OVP divider: bus voltage, inductor current and soft-start voltage.", "Results/Waveforms/S2_T02_startup_case1_230V.svg", width="88%", bordered=True))
    a(sec("Interpretation"))
    a(ul(["<b>Confirmed cause of the superseded failure:</b> the voltage-amplifier compensation current loaded the shared divider and held the tap ≈ 3 V low, so the OVP comparator did not see the bus rise.",
          "<b>Confirmed cause of the remaining deviation:</b> the encrypted model holds V<sub>SENSE</sub> at V(SS) during the ≈ 65 ms soft start; the voltage amplifier winds up to ≈ 10.4 V and the bus is held at 417–421 V by OVP cycling. Duration ≈ 0.75 s (estimate).",
          "<b>Open question:</b> whether the real LT1248 behaves identically cannot be checked " + tag("CHAR") + ". Proposed fixes (C<sub>SS</sub> ≈ 10 nF or a V<sub>AOUT</sub> clamp) were not applied because the PFC is frozen.",
          "<b>Inrush during this test:</b> the reported 81.3 A (230 V) / 40.3 A (115 V) agree with the S1 <i>line-current</i> peaks including the X-capacitor spike (82.0 A / 40.8 A), not with the bulk-charging peaks used in T-S1-01 " + tag("INF") + ". The project files list this item as open and do not record this reconciliation."]))

    a(card("T-S2-03", "PFC load steps", "PARTIAL", [("Stage", "S2 PFC"), ("Level", "Stage bench"), ("Analysis", ".tran"), ("Version", "Final S2")]))
    a(files([["Circuit / bench", "<code>Simulation/S2_PFC/S2_T03_LoadStep.asc</code>"],
             ["Results", "<code>Results/Tables/S2_results.md</code> (T03); <code>Results/Waveforms/S2_T03_load_steps.svg</code>"]]))
    a(ul(["<b>Stimulus:</b> instantaneous constant-power load step 125 ↔ 250 W at line cycle 4. <b>Criterion:</b> bus returns within ±2 % of 400 V (100/120 Hz ripple averaged) inside the 133 ms window " + tag("ASM") + "."]))
    a(table(["Case", "Bus before", "Min / max after", "Bus at end", "Settling (±2 %)", "Status"], [
        ["230 V, 125 → 250 W", "399.47 V", "357.60 / 406.58 V", "398.13 V", "99 ms", badge("PASS")],
        ["230 V, 250 → 125 W", "399.59 V", "393.68 / 429.69 V", "405.31 V", "130 ms", badge("PASS")],
        ["115 V, 125 → 250 W", "396.52 V", "<b>329.34</b> / 398.35 V", "378.67 V", "&gt; 133 ms", badge("FAIL")],
        ["115 V, 250 → 125 W", "394.70 V", "383.46 / <b>433.13</b> V", "415.67 V", "&gt; 133 ms", badge("FAIL")],
    ], cls="compact", widths=["22%", "13%", "20%", "13%", "14%", "18%"]))
    a(F.fig(WF + "S2_T03_load_steps.svg", "Bus voltage response to the four load steps.", "Results/Waveforms/S2_T03_load_steps.svg", width="88%", bordered=True))
    a(sec("Interpretation"))
    a(ul(["<b>Confirmed mechanism:</b> the LT1248 has no line feed-forward, so the voltage-loop gain scales with V<sub>in</sub>²; the calculated crossover is 4–5 Hz at low line against 9–10 Hz at high line. The low-line response is therefore slow and large.",
          "The 115 V step-down overshoot (433 V) approaches the OVP level (≈ 427–430 V) " + tag("SIM") + ".",
          "Impact on the output: none was measured, because system load steps were not simulated (validation gap). The LLC loop rejects slow bus changes, but this was not verified for these excursions."]))

    # ============================================================ 4 S3a
    a('<h1 id="s4">4 Stage S3a – LLC Power Stage (Open Loop)</h1>')
    a(card("T-S3a-01", "Open-loop gain curve versus FHA", "PASS", [("Stage", "S3a LLC"), ("Level", "Stage bench, open loop"), ("Analysis", ".tran, 51 frequency points"), ("Version", "Final S3a")]))
    a(files([["Circuit / bench", "<code>Simulation/S3_LLC/</code> T04 gain-sweep bench (fixed-frequency drive, ideal bus)"],
             ["Logs", "<code>" + LOG + "S3_T04_GainSweep_c1…c4_20261203-*.log</code>"],
             ["Results", "<code>Results/Tables/S3a_results.md</code>"]]))
    a(ul(["<b>Objective:</b> verify the tank design: measured gain M(f) against FHA, the operating frequencies at the design points, stresses and stage efficiency.",
          "<b>Cases:</b> c1 400 V / 2.4 Ω; c2 400 V / 4.8 Ω; c3 400 V / no load (1 kΩ bleed); c4 300 V / 2.4 Ω (end of hold-up). Points marked † in the result file had not fully settled (drift &gt; 10 mV) and are used for trend only.",
          "<b>Criterion:</b> agreement with FHA within an explained deviation; ZVS present (test plan T04, design verification)."]))
    a(F.fig(chart_gain(), "Measured open-loop gain at 400 V (full and half load) against the FHA prediction (settled points only).", "Results/Tables/S3a_results.md (c1, c2)"))
    a(table(["Quantity", "Theoretical expectation [Calc]", "Simulated", "Deviation", "Assessment"], [
        ["Gain at 85–110 kHz, full load", "FHA", "within ±1.2 %", "—", "✔ Agreement"],
        ["Gain at 70 kHz, full load", "1.216", "1.270", "+4.4 %", "Real boost gain higher (conservative)"],
        ["Gain at 135 kHz, full load", "0.902", "0.868", "−3.7 %", "FHA neglects harmonics above f<sub>r</sub>"],
        ["f<sub>sw</sub> for 24 V, 400 V / 10 A (P1)", "102.4 kHz", "101.0 kHz", "−1.4 %", "✔"],
        ["f<sub>sw</sub> for 24 V, 300 V / 10 A (P2)", "63.2 kHz", "67.5 kHz", "+6.8 %", "✔ ≥ 15 % margin to 55 kHz"],
        ["V<sub>Cr</sub> peak at P1", "292 V", "300 V", "+2.7 %", "✔ 48 % of 630 V"],
        ["I<sub>Lr,rms</sub> at P1", "1.64 A", "1.72 A", "+5 %", "✔"],
        ["Rectifier reverse voltage at 24 V", "49 V", "49.3 V", "+0.6 %", "✔ 100 V part"],
        ["Switching ripple at P1 (open loop)", "2.6 mVp-p", "2–3 mVp-p", "—", "✔"],
        ["Stage efficiency at P1 (corrected)", "95.5 % budget", "<b>96.3 %</b>", "+0.8 pt", "Excl. core loss ≈ 1.3 W " + tag("ASM")],
    ], cls="compact", widths=["30%", "18%", "13%", "11%", "28%"]))
    a(sec("Interpretation"))
    a(ul(["The tank meets its design intent: the full-load nominal point lies just above resonance (inductive, ZVS) and the hold-up point is reached with frequency margin.",
          "The no-load gain at 200 kHz is 0.879 (c3), slightly below the 0.881 needed at the 443 V start-up bus peak; regulation at that point relies on burst mode (T-S3b-01).",
          "<b>Not exercised open loop:</b> P3 (28 V at 240 W), P4 (15 A) and P5 (16 A). P4 and the CC region are covered in closed loop by T-S3c-02 and T-S3c-04."]))

    a(card("T-S3a-02", "Zero-voltage switching and dead-time margin", "PASS", [("Stage", "S3a LLC"), ("Level", "Stage bench, open loop"), ("Analysis", ".tran (same runs)"), ("Version", "Final S3a")]))
    a(ul(["<b>Objective:</b> confirm ZVS of both switches at all operating points. <b>Criterion:</b> V<sub>DS</sub> of the incoming switch ≈ 0 V (body-diode conduction) when its gate reaches 5 V; node transition shorter than the 250 ns dead time.",
          "<b>Result:</b> V<sub>DS</sub> at turn-on −0.5 to −0.7 V at <b>all 51 points</b> (400 V and 300 V, full, half and no load); tank current at turn-off has the commutating sign everywhere. Node swing 21–61 ns; dead-time margin 158–212 ns " + tag("SIM") + "."]))
    a(F.fig(WF + "S3a_T04_zvs_400V_100pct_100k_deadtime.svg", "Dead-time detail at 400 V, full load, 100 kHz: half-bridge node, gate signals and tank current.", "Results/Waveforms/S3a_T04_zvs_400V_100pct_100k_deadtime.svg; log S3_T04_GainSweep_c1_20261203-1626.log", width="84%", bordered=True))
    a("<p><b>Limitation:</b> the MOSFET models do not include body-diode reverse recovery; ZVS was not checked below a 300 V bus (relevant late in hold-up, T-S4-04).</p>")

    # ============================================================ 5 S3b
    a('<h1 id="s5">5 Stage S3b – LLC Closed-Loop Regulation</h1>')
    a(box("Ideal bus source: 400 V DC plus a 100 Hz sine of 19.1 Vp-p (the raw 230 V bus ripple of T-S2-01, which also contains switching content: about 1.7× the actual 100 Hz component, so this test is conservative). Output termination 47 µF ∥ 0.1 µF per datasheet Note 2. Behavioural primary controller (VCO 55–200 kHz, burst mode).", "Common bench configuration", "note"))
    a(card("T-S3b-01", "Output voltage, load regulation and ripple", "PARTIAL", [("Stage", "S3b LLC"), ("Level", "Stage bench, closed loop"), ("Analysis", ".tran, last 10 ms"), ("Version", "Final (C_z 3.3 nF)")]))
    a(files([["Circuit / bench", "<code>Simulation/Schematics/S3b_LLC_feedback_frozen.asc</code>; <code>Simulation/S3_LLC/S3b/S3b_adopted_reference.net</code>"],
             ["Logs (final)", "<code>" + LOG + "S3_T08_t08_{100,050,010,000}_cz33_20261203-21*.log</code>"],
             ["Results", "<code>Results/Tables/S3b_results.md</code>"]]))
    a(table(["Load", "V<sub>OUT</sub>", "Ripple (3.3 nF)", "Ripple (4.7 nF, superseded)", "f<sub>sw</sub> avg", "Criterion", "Status"], [
        ["10 A", "23.998 V", "<b>39.3 mVp-p</b>", "53.0 mVp-p", "101.2 kHz", "≤ 50 mVp-p [DS]", badge("PASS")],
        ["5 A", "24.008 V", "<b>40.8 mVp-p</b>", "55.8 mVp-p", "102.8 kHz", "≤ 50 mVp-p", badge("PASS")],
        ["1 A", "24.016 V", "<b>43.6 mVp-p</b>", "59.2 mVp-p", "105.7 kHz", "≤ 50 mVp-p", badge("PASS")],
        ["0 A (1 kΩ bleed)", "24.040 V (unsettled)", "<b>69.1 mVp-p</b>", "68.9 mVp-p", "burst at 200 kHz", "≤ 50 mVp-p", badge("FAIL")],
    ], cls="compact", widths=["13%", "16%", "13%", "16%", "13%", "13%", "16%"]))
    a(table(["Criterion", "Requirement", "Result", "Status"], [
        ["V<sub>out</sub> at 10 A", "24 V ±1 % [DS]", "23.998 V (−0.01 %)", badge("PASS")],
        ["Load regulation 1–10 A", "±1 % [DS]", "±0.04 %", badge("PASS")],
        ["Ripple, loaded", "≤ 50 mVp-p [DS]", "39.3–43.6 mVp-p", badge("PASS")],
        ["Ripple, no load", "≤ 50 mVp-p [DS]", "69.1 mVp-p (O-S3b-1)", badge("FAIL")],
    ], cls="compact", widths=["30%", "22%", "28%", "20%"]))
    a(F.fig(chart_ripple_s3b(), "Output ripple with the superseded and the final compensator, ideal bus with 19.1 Vp-p 100 Hz ripple.", "Results/Tables/S3b_results.md (T08 and C_z 3.3 nF re-check)"))
    a(ul(["<b>Confirmed:</b> loaded ripple is dominated by the 100 Hz bus component that the loop must reject; reducing C<sub>z</sub> raised |1+T| at 100 Hz by 2.7–2.8 dB (27.1 → 29.8 dB at 10 A, 25.1 → 27.9 dB at 1 A; T-S3b-05) and brought all loaded points inside the limit.",
          "<b>No-load failure:</b> the behavioural burst mode has no packet or burst-frequency control; the window-to-window drift (69 mV) shows that no steady state is reached. The result reflects the behavioural controller, not a real LLC controller IC " + tag("INF") + ".",
          "With the real PFC bus (T-S4-02) the loaded ripple is 24.9–29.1 mVp-p."]))

    a(card("T-S3b-02", "Output-voltage adjustment (28 V)", "PASS", [("Stage", "S3b LLC"), ("Level", "Stage bench"), ("Analysis", ".tran"), ("Version", "Pre-final C_z 4.7 nF")]))
    a(ul(["<b>Condition:</b> VR set for 28 V, 8.56 A (240 W). <b>Requirement:</b> regulates at 24 and 28 V [DS]. <b>Result:</b> 28.004 V, ripple 39.6 mVp-p, f<sub>sw</sub> 79.2 kHz " + tag("SIM") + ". Log <code>S3_T09_t09_28v_20261203-1858.log</code>.",
          "<b>Version note:</b> no run with the final 3.3 nF compensator exists. C<sub>z</sub> does not change the DC set-point, so validity for the final design is an engineering inference " + tag("INF") + "."]))

    a(card("T-S3b-03", "Load transient 50 % → 100 % → 50 %", "PASS", [("Stage", "S3b LLC"), ("Level", "Stage bench"), ("Analysis", ".tran"), ("Version", "Pre-final C_z 4.7 nF")]))
    a(table(["Event", "Expected [ASM]", "Result", "Status"], [
        ["Step 5 → 10 A (10 µs edge) at 20 ms", "within ±1 %, no oscillation", "min 23.842 V (−0.69 %); 24.004 V average 30–35 ms", badge("PASS")],
        ["Step 10 → 5 A at 35 ms", "within ±1 %, no oscillation", "max 24.164 V (+0.67 %); 24.001 V average 45–50 ms", badge("PASS")],
    ], cls="compact", widths=["28%", "22%", "34%", "16%"]))
    a(F.fig(SHOT + "wf_s3b_loadstep.png", "LTspice waveform of the load transient (C<sub>z</sub> = 4.7 nF version).", "Presentation/assets/ltspice/wf_s3b_loadstep.png from Simulation/S3_LLC/S3b/t10_step.raw; log S3_T10_t10_step_20261203-1901.log", width="86%", bordered=True))
    a(ul(["The datasheet gives no transient criterion " + tag("NS") + "; ±1 % is a project criterion.",
          "<b>Version note:</b> not repeated with C<sub>z</sub> = 3.3 nF. The crossover at 10 A is unchanged (5.63 → 5.62 kHz, T-S3b-05), which supports — but does not prove — the same response " + tag("INF") + ". A light-load step was not simulated; with PM 39° at 0.1 A ringing near 180 Hz is expected."]))

    a(card("T-S3b-04", "Output start-up (soft start)", "PASS", [("Stage", "S3b LLC"), ("Level", "Stage bench"), ("Analysis", ".tran from zero"), ("Version", "Pre-final C_z 4.7 nF")]))
    a(ul(["<b>Condition:</b> start from zero at full load with both soft starts, ideal bus present. <b>Expectation:</b> ≈ 60 ms rise [DS typ.]; ≈ 62 ms [Calc].",
          "<b>Result:</b> 10–90 % rise <b>59.4 ms</b>, 99 % at 110 ms, maximum 24.024 V (no overshoot) " + tag("SIM") + ". Log <code>S3_T08_t08_start_20261203-1924.log</code>.",
          "<b>Not represented:</b> the 650 ms datasheet set-up delay and the PFC start-up. The rise is set by C<sub>ss</sub> (τ = 28.4 ms), so it is expected to be unchanged with 3.3 nF " + tag("INF") + "."]))

    a(card("T-S3b-05", "Loop gain measurement", "PARTIAL", [("Stage", "S3b LLC"), ("Level", "Stage bench, FRA"), ("Analysis", "Series injection 20 mV at OUT1"), ("Version", "Final + 4.7 nF")]))
    a(files([["Logs", "<code>" + LOG + "S3_T11_fra_*_20261203-*.log</code> (36 runs, 4.7 nF); <code>S3_T11_fra_*_cz33_*.log</code> (19 runs, 3.3 nF); 0 warnings"],
             ["Results", "<code>Results/Tables/S3b_results.md</code> (T11); <code>Results/Waveforms/S3b_T11_loop_gain.svg</code>"]]))
    a(ul(["<b>Method:</b> transient series injection at OUT1 (the loop is non-linear and switched, so .ac is not applicable). Pure DC bus.",
          "<b>Criteria:</b> PM ≥ 45°, GM ≥ 10 dB " + tag("ASM") + " (standard practice; the datasheet gives none)."]))
    a(table(["Point", "Crossover", "PM (model)", "PM with assumed 10 kHz opto pole", "|1+T| at 100 Hz", "GM", "Status"], [
        ["400 V, 10 A (3.3 nF)", "5.62 kHz", "84°", "55°", "29.8 dB", "not reached ≤ 20 kHz", badge("PASS")],
        ["400 V, 1 A (3.3 nF)", "1.13 kHz", "89°", "83°", "27.9 dB", "not reached ≤ 20 kHz", badge("PASS")],
        ["400 V, 0.1 A (3.3 nF)", "183 Hz", "<b>39°</b>", "38°", "10.8 dB", "not measured", badge("FAIL")],
        ["300 V, 10 A (4.7 nF only)", "3.09 kHz", "80°", "62°", "36.1 dB", "not reached ≤ 20 kHz", "✔ (4.7 nF)"],
        ["400 V, 5 A (4.7 nF only)", "5.43 kHz", "92°", "64°", "27.1 dB", "not reached ≤ 20 kHz", "✔ (4.7 nF)"],
    ], cls="compact", widths=["20%", "11%", "10%", "17%", "12%", "16%", "14%"]))
    a(F.fig(WF + "S3b_T11_loop_gain.svg", "Measured loop gain (magnitude and phase) by series injection.", "Results/Waveforms/S3b_T11_loop_gain.svg", width="86%", bordered=True))
    a(sec("Interpretation"))
    a(ul(["<b>PM criterion met</b> at 1–10 A; <b>not met at 0.1 A</b> (accepted deviation D-S3b-1): the light-load plant pole (22 Hz) leaves little phase at the low crossover.",
          "<b>Gain margin not established:</b> the phase does not reach −180° up to 20 kHz; measurements above 20 kHz were not made. The PC817 model has no low-frequency pole, so the &ldquo;assumed 10 kHz opto pole&rdquo; column is a calculated correction, not a measurement.",
          "Overall status PARTIAL: stable at every measured point, but one PM criterion fails and GM is unverified."]))

    # ============================================================ 6 S3c
    a('<h1 id="s6">6 Stage S3c – Protection Functions</h1>')
    a(box("<b>Switching bench:</b> frozen S3b LLC plus protections, ideal 400 V bus (+19.1 Vp-p, 100 Hz), 40 ns step; protection timers may be scaled (SCALED, TSCALE &lt; 1). <b>Timing bench:</b> the identical subcircuit <code>S3c_prot.sub</code> (sha256 0f38cd9c…) driven by recorded sense signals of the switching runs (0.5 µs PWL, settled windows repeated), TSCALE = 1. Results: <code>Simulation/S3_LLC/S3c/analysis_S3c.json</code>, <code>timing_S3c.json</code>; <code>Documentation/10_S3_LLC_Design.md</code> §10.", "Common bench configuration", "note"))
    a(card("T-S3c-01", "Regression: protections idle do not alter S3b", "PASS", [("Stage", "S3c"), ("Level", "Switching bench"), ("Run", "C0 (F1)"), ("Version", "Final")]))
    a(table(["Quantity", "S3b reference (t08_100_cz33)", "C0 with protections", "Δ", "Criterion [ASM]"], [
        ["V<sub>OUT</sub>", "23.998 V", "23.998 V", "+0.16 µV", "unchanged"],
        ["Output ripple", "39.32 mVp-p", "39.36 mVp-p", "+0.04 mV", "±1 mV"],
        ["f<sub>sw</sub>", "101.160 kHz", "101.160 kHz", "0", "unchanged"],
        ["I<sub>Lr</sub> peak (whole run from t = 0)", "4.808 A", "4.809 A", "+0.03 %", "unchanged"],
    ], cls="compact", widths=["30%", "22%", "18%", "12%", "18%"]))
    a("<p>The netlist difference contains only the four planned edits (<code>netlist_diff_S3b_ref_vs_C0.txt</code>). The 4.8 A I<sub>Lr</sub> value is the maximum from t = 0 including the start from initial conditions; the steady-state peak over the last 10 ms is 2.50 A (<code>analysis_S3c.json</code>, c0_reg).</p>")

    a(card("T-S3c-02", "Peak load 15 A (no shutdown, no limiting)", "PASS", [("Stage", "S3c"), ("Level", "Switching + timing"), ("Runs", "E1, E1b, B2ovl"), ("Version", "Final")]))
    a(table(["Criterion", "Requirement", "Result", "Status"], [
        ["V<sub>out</sub> at 15 A", "regulation maintained [DS: 150 % peak]", "23.97–23.99 V; f<sub>sw</sub> 95.0 kHz", badge("PASS")],
        ["No CC limiting", "CC inactive", "OR-diode current ≤ 1.9 µA (flag level 20 µA)", badge("PASS")],
        ["No fast OCP", "|I<sub>Lr</sub>| &lt; 5.5 A", "I<sub>Lr</sub> peak 3.33–3.39 A", badge("PASS")],
        ["No shutdown during the peak", "≤ 3 s allowed [DS]", "2.9 s at 15 A (TSCALE = 1): timer 0.967 of full scale, reset 50 ms after flag clears", badge("PASS")],
    ], cls="compact", widths=["22%", "26%", "36%", "16%"]))

    a(card("T-S3c-03", "Overload 110–150 % (shutdown after 3 s, auto-recovery)", "PASS", [("Stage", "S3c"), ("Level", "Switching + timing"), ("Runs", "E1, E1b (SCALED 1/60), B2ovl"), ("Version", "Final")]))
    a(table(["Criterion", "Requirement", "Result", "Status"], [
        ["Overload flag thresholds", "110 % class [DS]; 11.0 / 10.5 A set [ASM]", "11.0004 A on, 10.4996 A off (1 ms filtered)", badge("PASS")],
        ["Regulation at 13 A", "maintained until shutdown", "23.992 V", badge("PASS")],
        ["Timer (switching bench, SCALED)", "50 ms", "50.0008 ms", badge("PASS")],
        ["Shutdown delay (TSCALE = 1)", "&gt; 3 s [DS]", "<b>3.0000 s</b>", badge("PASS")],
        ["Off-time, restart, re-trip", "auto-recovery [DS]", "off 1.0000 s; re-trip after 3.0000 s; hiccup period 4.002 s", badge("PASS")],
    ], cls="compact", widths=["26%", "26%", "32%", "16%"]))
    a(F.fig(svg_timing_b2ovl(), "Timing-bench sequence B2ovl at TSCALE = 1 (simplified representation of the recorded event times): 15 A peak load without trip, then 13 A overload with hiccup.", "Simulation/S3_LLC/S3c/timing_S3c.json; log S3c_timing_B2ovl_20261204-0348.log"))

    a(card("T-S3c-04", "Overload &gt; 150 % and short circuit (constant current, 2 s shutdown)", "PASS", [("Stage", "S3c"), ("Level", "Switching + timing"), ("Runs", "E1, E2, E4 (SCALED 0.025), B2cc12, B2ccsc"), ("Version", "Final")]))
    a(table(["Criterion", "Requirement", "Result", "Status"], [
        ["CC level at 1.2 Ω", "15–16 A [DS-derived band]", "<b>15.48 A</b> at 18.62 V", badge("PASS")],
        ["CC level in a 10 mΩ short", "15–16 A", "<b>15.48 A</b> at 0.20 V; f<sub>sw</sub> 198.3 kHz, burst 31 %", badge("PASS")],
        ["CC band on load ramp", "15–16 A", "15.41–15.61 A; onset peak <b>16.18 A</b> instantaneous for ≈ 1 ms (≈ 15.8 A averaged)", "◐ noted (O-S3c-4)"],
        ["Shutdown delay (TSCALE = 1)", "may shut down after 2 s [DS]", "<b>2.0000 s</b> (1.2 Ω and short)", badge("PASS")],
        ["Auto-recovery", "[DS]", "off 1.0000 s, restart into the fault, hiccup 2 s on / 1 s off", badge("PASS")],
        ["Restart into a persistent short", "controlled", "CC 15.48 A from 10 ms; V<sub>out</sub> ≤ 0.30 V; I<sub>Lr</sub> peak 9.52 A", badge("PASS")],
    ], cls="compact", widths=["24%", "22%", "38%", "16%"]))
    a(F.fig(SHOT + "wf_s3c_cc_short.png", "Step into CC at 1.2 Ω and then into a 10 mΩ short (SCALED TEST, TSCALE = 0.025): output voltage and current, CC flag, shutdown.", "Presentation/assets/ltspice/wf_s3c_cc_short.png from Simulation/S3_LLC/S3c/e2_ref.raw; log S3c_e2_ref_20261204-0334.log", width="86%", bordered=True))
    a(sec("Interpretation and findings"))
    a(ul(["<b>Requirement met</b> in every case; CC regulation is accurate to 0.1 % of the set-point.",
          "<b>O-S3c-3 (hard switching):</b> after burst gaps in the short, V<sub>DS</sub> at turn-on reaches 258 V (low side) / 209 V (high side); stress over a 2 s short is not quantified.",
          "<b>O-S3c-5:</b> tank peaks 9.33–9.52 A exceed the 5.5 A OCP threshold because the fast OCP acts as a frequency floor, not cycle by cycle.",
          "The 823–1056 A output-capacitor discharge peak through the ideal 10 mΩ switch lasts nanoseconds and depends on time-step placement; it is a model artefact, not a design value."]))

    a(card("T-S3c-05", "Output over-voltage protection at no load", "PASS", [("Stage", "S3c"), ("Level", "Switching + timing"), ("Runs", "E3a (SCALED 0.01), B2ovp"), ("Version", "Final")]))
    a(table(["Criterion", "Requirement", "Result", "Status"], [
        ["Trip level", "29–33 V [DS]", "<b>31.00 V</b> (maximum V<sub>OUT1</sub> 31.0018 V)", badge("PASS")],
        ["Trip time after feedback loss", "—", "12.03 ms (switching), 12.26 ms (timing replay)", "Reported"],
        ["Auto-recovery", "[DS]", "off 1.0000 s, restart, re-trip; hiccup period 1.012 s", badge("PASS")],
        ["DC OK", "stays closed if V<sub>out</sub> ≥ 90 %", "stays closed (output decays only to ≈ 23.2 V at no load)", badge("PASS")],
    ], cls="compact", widths=["26%", "20%", "38%", "16%"]))
    a('<div class="cols2"><div>')
    a(F.fig(SHOT + "wf_s3c_ovp_noload.png", "OVP trip at no load after opening the opto LED at 5 ms (SCALED 0.01).", "wf_s3c_ovp_noload.png from Simulation/Verify_GUI/e3a_ovp0.raw (GUI re-run of S3c/e3a_ovp0.net)", bordered=True))
    a("</div><div>")
    a(F.fig(SHOT + "wf_s3c_ovp_hiccup.png", "OVP hiccup on the timing bench at TSCALE = 1.", "wf_s3c_ovp_hiccup.png from Simulation/S3_LLC/S3c/B2ovp.raw; log S3c_timing_B2ovp_20261204-0409.log", bordered=True))
    a("</div></div>")
    a("<p class='small'>The B2ovp replay extends the recorded rise beyond the trip at its last 2 ms slope (0.0317 V/ms) because the switching run stops at the trip; this adds 0.23 ms to the trip time but does not affect the latch and timer durations being verified.</p>")

    a(card("T-S3c-06", "Output over-voltage protection at full load (feedback loss)", "FAIL", [("Stage", "S3c"), ("Level", "Switching bench"), ("Run", "E3b"), ("Version", "Final")]))
    a(ul(["<b>Condition:</b> 10 A load, opto LED opened at 5 ms. <b>Requirement:</b> OVP at 29–33 V, shut down, auto-recover [DS].",
          "<b>Result:</b> the output never rises. From 6 to 30 ms V<sub>OUT1</sub> stays at <b>20.8–21.6 V</b> with I<sub>out</sub> 8.7–9.0 A and f<sub>sw</sub> 142–148 kHz; fast OCP active ≈ 70 % of the time (I<sub>Lr</sub> peak 7.28 A). No overload flag (I<sub>out</sub> &lt; 11 A), no CC, no OVP: <b>no protection shuts the unit down</b> " + tag("SIM") + ". Log <code>S3c_e3b_ovp10_20261204-0339.log</code>."]))
    a(F.fig(SHOT + "wf_s3c_ovp_fullload.png", "Feedback loss at full load: the fast OCP limits the converter and the output settles near 21 V.", "wf_s3c_ovp_fullload.png from Simulation/S3_LLC/S3c/e3b_ovp10.raw", width="80%", bordered=True))
    a(box("<b>Confirmed cause:</b> the fast primary OCP (|I<sub>Lr</sub>| &gt; 5.5 A → frequency floor) limits power before the output reaches 31 V; the resulting output current is below every secondary threshold. <b>Consequence:</b> a single feedback fault produces a permanent −12 % output in this model (open issue O-S3c-1). Real controllers commonly time out a sustained OCP condition " + tag("ASM") + "; the datasheet does not address the case " + tag("NS") + ". Proposed remedies (OCP-active timer or under-voltage-with-fault timer) were not implemented (S3c frozen).", "Failure analysis", "fail"))

    a(card("T-S3c-07", "DC OK signal", "PARTIAL", [("Stage", "S3c"), ("Level", "Switching bench"), ("Runs", "E1, E1b, E2, E3a, E3b"), ("Version", "Final")]))
    a(table(["Criterion", "Expected [ASM]", "Result", "Status"], [
        ["Opening threshold", "&lt; 90 % of 24 V", "0.9004 (E1 ramp)", badge("PASS")],
        ["Closing threshold", "&gt; 92 % of 24 V", "0.9199 (E1 ramp)", badge("PASS")],
        ["Opens on every shutdown", "yes", "yes (E1b 0.58 ms after shutdown; E2)", badge("PASS")],
        ["Clean state in a fault condition", "no chatter", "chatters at ≈ 22 V with ≈ 1 V ripple (E3b, O-S3c-2)", badge("FAIL")],
        ["Opens after AC removal", "when V<sub>out</sub> &lt; 21.6 V", "not reached within the 40 ms hold-up run", badge("INC")],
    ], cls="compact", widths=["28%", "22%", "34%", "16%"]))
    a("<p>The thresholds are project assumptions; the datasheet gives none " + tag("NS") + ". The implementation references a fixed 24 V (V<sub>OUT1</sub>/24); behaviour at a 28 V setting was not tested.</p>")

    a(card("T-S3c-08", "Timing-bench cross-validation", "PASS", [("Stage", "S3c"), ("Level", "Timing vs switching"), ("Runs", "B1a, B1b"), ("Version", "Final")]))
    a(table(["Check", "Switching bench", "Timing bench", "Δ", "Criterion [ASM]", "Status"], [
        ["CC timer (E2 replay, TSCALE 0.025)", "55.185 ms", "55.163 ms", "−21 µs", "|Δ| ≤ 0.1 ms", badge("PASS")],
        ["Overload timer (E1b replay, TSCALE 1/60)", "55.4474 ms", "55.4474 ms", "&lt; 1 µs", "|Δ| ≤ 0.1 ms", badge("PASS")],
    ], cls="compact", widths=["30%", "14%", "14%", "10%", "14%", "18%"]))
    a("<p>Supplementary checks (Q1 checks 3–4): steady-state windows agree within ≤ 0.09 %; flags 100 % asserted in both windows; the soft-start diode remains reverse-biased (≤ 3.7 µA). These checks justify replacing 2–3 s of switching simulation by the timing bench.</p>")

    # ============================================================ 7 S4
    a('<h1 id="s7">7 System-Level Evaluation (S4)</h1>')
    a(box("System evidence is a <b>sequential one-way cascade</b>: the recorded bus of the frozen PFC drives the frozen LLC. It captures the real bus ripple, switching content and drift as seen by the LLC. It does not capture LLC current ripple acting back on the bus, dynamic interaction of the two loops, system start-up, system load steps, or system overload/short. The only change to the frozen S3c netlist is the bus source line (asserted in <code>cascade_S4.py</code>).", "Scope of the system evidence", "key"))
    a(card("T-S4-01", "Integrated PFC + LLC smoke run (S4-0)", "FAIL", [("Stage", "System"), ("Level", "Integrated netlist"), ("Analysis", ".tran, 900 s limit"), ("Version", "Final S2 + S3c")]))
    a(files([["Circuit", "<code>Simulation/S4_System/s4_0_smoke.net</code> (built by <code>build_S4.py</code>; edits listed in <code>integration_check_s4_0_smoke.txt</code>)"],
             ["Log", "<code>" + LOG + "S4_s4_0_smoke_FAILED_20261204-0856.log</code> (partial raw file kept)"]]))
    a(table(["Criterion", "Expected [ASM]", "Result", "Status"], [
        ["Runtime", "≤ 15 s per simulated ms (stop rule)", "≈ 58 s/ms; timed out at 15.43 ms", badge("FAIL")],
        ["Numerical health", "no convergence warnings", "20,740 &ldquo;tolerance relaxed&rdquo; warnings in bursts; V(PGND) excursions to −185 V", badge("FAIL")],
        ["Electrical sanity 0–15.4 ms", "regulated", "V<sub>OUT</sub> 23.99–24.01 V; bus 388–406 V; sinusoidal input current", "Indicative only"],
    ], cls="compact", widths=["22%", "26%", "36%", "16%"]))
    a("<p><b>Interpretation:</b> the PGND excursions coincide with the warning bursts and are not assessed as physical; neither stage showed them alone. The cause was not investigated (unresolved limitation L-S4-1). No test was run on this netlist.</p>")

    a(card("T-S4-02", "System operating points over the input range (cascade)", "PASS", [("Stage", "System"), ("Level", "One-way cascade"), ("Analysis", ".tran 50 ms, last line cycle"), ("Version", "Final S3c; S2 pre-OVP-divider bus")]))
    a(files([["Scripts / circuits", "<code>Simulation/S4_System/cascade_S4.py</code>; replay netlists and PWL files in <code>Simulation/S4_System/</code>"],
             ["Logs", "<code>" + LOG + "S4c_r230_20261204-0914.log</code>, <code>S4c_r115_…0919</code>, <code>S4c_r88_…0925</code>, <code>S4c_r264_…0929</code>"],
             ["Results", "<code>Results/Tables/S4_results.md</code> §1; <code>Documentation/06_Test_and_Validation_Plan.md</code> §3"]]))
    a(table(["Quantity", "88 VAC / 9 A", "115 VAC / 10 A", "230 VAC / 10 A", "264 VAC / 10 A", "Requirement", "Status"], [
        ["V<sub>out</sub>", "24.0001 V", "23.9980 V", "23.9979 V", "23.9979 V", "24 V ±1 % [DS]", badge("PASS")],
        ["Line regulation", "", "23.9979–24.0001 V = ±0.005 %", "", "", "±0.5 % [DS]", badge("PASS")],
        ["Output ripple", "27.8 mVp-p", "29.1 mVp-p", "25.4 mVp-p", "24.9 mVp-p", "≤ 50 mVp-p [DS]", badge("PASS")],
        ["I<sub>out</sub> / P<sub>out</sub>", "8.990 A / 215.5 W", "9.987 A / 239.4 W", "9.987 A / 239.4 W", "9.987 A / 239.4 W", "10 A / 240 W", badge("PASS")],
        ["Replayed bus avg / p-p", "398.9 / 15.7 V", "400.1 / 19.8 V", "400.2 / 13.4 V", "400.1 / 16.1 V", "—", "—"],
        ["f<sub>sw</sub> range", "92.8–108.9 kHz", "92.2–109.8 kHz", "92.1–110.0 kHz", "92.0–110.0 kHz", "within 55–200 kHz", "—"],
        ["LLC stage η", "96.31 %", "96.17 %", "96.21 %", "96.17 %", "—", "—"],
        ["PF (S2, matched sink)", "0.9995", "0.9993", "0.9932", "0.9902", "&gt; 0.93 [DS]", badge("PASS")],
        ["I<sub>in,rms</sub> (S2)", "2.843 A", "2.325 A", "1.124 A", "0.979 A", "typ. 2.6 / 1.3 A [DS]", badge("PASS")],
    ], cls="compact", widths=["17%", "12%", "13%", "13%", "13%", "15%", "17%"]))
    a(F.fig(chart_ripple_s4(), "Output ripple with the real PFC bus at four line voltages.", "Results/Tables/S4_results.md §1"))
    a(F.fig(SHOT + "wf_s4_r230.png", "Cascade at 230 VAC / 10 A: replayed bus voltage (top) and output voltage (bottom).", "Presentation/assets/ltspice/wf_s4_r230.png from Simulation/S4_System/s4c_r230.raw; log S4c_r230_20261204-0914.log", width="84%", bordered=True))
    a(sec("Interpretation"))
    a(ul(["<b>All system-level criteria met</b> at all four line voltages. The ripple (24.9–29.1 mVp-p) is lower than in T-S3b-01 because the real line-frequency bus ripple (9.5–11.6 Vp-p; the 13.4–19.8 Vp-p in the table also contains the 100 kHz PFC switching ripple, document 11 §6.2) is smaller than the 19.1 Vp-p used there.",
          "The LLC input power is within 0.44–0.55 % of the S2 sink, so the S2 PF, input current and front-end efficiency apply to the real LLC load within this margin. PF and input current are nevertheless <b>stage results under the one-way assumption</b>, not measurements of a coupled system.",
          "The 88 VAC case is run at 9 A (90 % input derating); its line-regulation figure includes the 9 A/10 A load difference.",
          "Each replay log contains 5 floating-node operating-point warnings inherited from the frozen S3c netlist (timer integrator nodes defined by .ic); no convergence warnings."]))

    a(card("T-S4-03", "System efficiency", "PARTIAL", [("Stage", "System"), ("Level", "Calculated from two stages"), ("Analysis", "Product of measured stage η"), ("Version", "As T-S4-02")]))
    a(F.fig(chart_eff(), "Stage efficiencies (simulated) and their product (calculated), with and without 2.3 W of losses not simulated (core 1.3 W + housekeeping 1.0 W, estimates).", "Results/Tables/S4_results.md §1"))
    a(table(["Criterion", "Expected", "Class", "Result at 230 VAC", "Status"], [
        ["Overall efficiency", "94 % typical", "Requirement (typ.) [DS]", "93.73 % [Calc]; 92.87 % incl. 2.3 W estimate", badge("PARTIAL")],
        ["Overall efficiency", "≥ 92 %", "Project target (doc 02)", "92.87 % [Calc]", "✔ Met"],
    ], cls="compact", widths=["18%", "14%", "22%", "30%", "16%"]))
    a(ul(["<b>No simulation contained both stages</b> (T-S4-01), so the overall value is arithmetic on two measured stage values " + tag("CALC") + ". At 115 VAC: 90.77 % (89.94 %).",
          "<b>Main contributors to the shortfall:</b> Schottky rectifier ≈ 6.7 W (largest single loss, document 01 §6.8); NTC kept in circuit 1.2–2.1 W; magnetising current ≈ 6× the ZVS need.",
          "Device models at 27 °C make conduction losses optimistic; core losses are estimates."]))

    a(card("T-S4-04", "Hold-up time (cascade)", "PASS", [("Stage", "System"), ("Level", "One-way cascade"), ("Analysis", "PFC run, AC removed; LLC replay"), ("Version", "Final S2 + S3c")]))
    a(files([["Scripts / circuits", "<code>Simulation/S4_System/holdup_S4.py</code>; netlist diffs <code>netlist_diff_T03c*_vs_s4h_pfc*.txt</code>"],
             ["Logs", "<code>" + LOG + "S4h_pfc230_20261204-0934.log</code>, <code>S4h_llc230_20261204-0943.log</code>, <code>S4h_pfc115_20261204-0947.log</code>, <code>S4h_llc115_20261204-0954.log</code>"]]))
    a(ul(["<b>Stimulus:</b> AC removed at a positive-going zero crossing (t = 8/f<sub>line</sub>) at full load; the PFC sink remains 250 W during the decay; the recorded bus is replayed into the LLC at 10 A.",
          "<b>Criterion:</b> time from AC removal to V<sub>out</sub> &lt; 23.76 V (−1 %) ≥ 20 ms [DS typ.]."]))
    a(table(["Quantity", "230 VAC / 50 Hz", "115 VAC / 60 Hz", "Expected", "Status"], [
        ["<b>Hold-up time</b>", "<b>39.5 ms</b>", "<b>39.1 ms</b>", "≥ 20 ms [DS]", badge("PASS")],
        ["Bus at +20 ms", "322.6 V", "320.9 V", "≥ 300 V (design minimum) [ASM]", badge("PASS")],
        ["Bus when V<sub>out</sub> crosses 23.76 V", "223.0 V", "223.1 V", "—", "—"],
        ["Minimum f<sub>sw</sub>", "55.0 kHz (floor)", "55.0 kHz (floor)", "—", "—"],
        ["Energy check ½C(V₁² − V₂²)/20 ms", "250.4 W [Calc]", "250.4 W [Calc]", "250 W sink", "✔ consistent"],
    ], cls="compact", widths=["30%", "17%", "17%", "20%", "16%"]))
    a(F.fig(chart_holdup(), "Bus decay after AC removal (recorded values at 10 ms intervals).", "Results/Tables/S4_results.md §2"))
    a(F.fig(SHOT + "wf_s4_holdup230.png", "Hold-up at 230 VAC: bus voltage, output voltage and switching frequency after AC removal.", "Presentation/assets/ltspice/wf_s4_holdup230.png from Simulation/S4_System/s4h_llc230.raw; logs S4h_pfc230_20261204-0934.log, S4h_llc230_20261204-0943.log", width="84%", bordered=True))
    a(ul(["<b>Requirement met with large margin</b>; the margin results from the 180 µF bulk capacitor chosen in S2, not from tuning.",
          "Below a 300 V bus the LLC operates outside its design envelope; ZVS was not checked there (L-S4-3). The statement at +20 ms (bus &gt; 300 V, V<sub>out</sub> regulated) is the robust result.",
          "After the 23.76 V crossing the real load power would fall; the later V<sub>out</sub> trace is pessimistic."]))

    # ============================================================ 8 Summary
    a('<h1 id="s8">8 Consolidated Test Summary</h1>')
    rows = [
        ["T-S1-01", "S1", "Cold-start inrush vs datasheet", "54.6 A (230 V, −1 %); 26.8 A (115 V, −19 %)", badge("PASS")],
        ["T-S1-02", "S1", "Earth leakage &lt; 1 mA", "0.200 mA at 240 V / 60 Hz", badge("PASS")],
        ["T-S1-03", "S1", "Switch-on overshoot, hot restart", "588 V ring; hot-restart inrush 147.6 A (no criterion)", badge("INC")],
        ["T-S2-00", "S2", "Q1 / diode selection", "SPA11N60C3 + RFUH10TF6S: lowest P<sub>in</sub> of rated parts", badge("PASS")],
        ["T-S2-01", "S2", "Steady state 88–264 VAC", "Bus 398.1–400.2 V; PF 0.990–0.9995; THD 2.9–6.2 %", badge("PASS")],
        ["T-S2-02", "S2", "Cold start-up", "Peak 443 V &lt; 450 V; bus 417–421 V at end (wind-up)", badge("PARTIAL")],
        ["T-S2-03", "S2", "Load steps 125 ↔ 250 W", "230 V settles 99/130 ms; 115 V not settled, dip 329 V", badge("PARTIAL")],
        ["T-S3a-01", "S3a", "Gain curve vs FHA", "±1.2 % at 85–110 kHz; f(P1) 101 kHz; η 96.3 %", badge("PASS")],
        ["T-S3a-02", "S3a", "ZVS and dead time", "ZVS at 51/51 points; margin 158–212 ns", badge("PASS")],
        ["T-S3b-01", "S3b", "Regulation and ripple (3.3 nF)", "±0.04 %; 39.3–43.6 mVp-p loaded; 69.1 mVp-p no load", badge("PARTIAL")],
        ["T-S3b-02", "S3b", "28 V adjustment (4.7 nF)", "28.004 V at 8.56 A", badge("PASS")],
        ["T-S3b-03", "S3b", "Load transient (4.7 nF)", "−0.69 % / +0.67 %, recovers", badge("PASS")],
        ["T-S3b-04", "S3b", "Start-up rise (4.7 nF)", "59.4 ms (10–90 %), no overshoot", badge("PASS")],
        ["T-S3b-05", "S3b", "Loop gain", "PM 84–89° at 1–10 A; 39° at 0.1 A; GM not measured", badge("PARTIAL")],
        ["T-S3c-01", "S3c", "Regression, protections idle", "Ripple +0.04 mV; f<sub>sw</sub> identical", badge("PASS")],
        ["T-S3c-02", "S3c", "Peak load 15 A", "23.97–23.99 V; no CC/OCP; no trip in 2.9 s", badge("PASS")],
        ["T-S3c-03", "S3c", "Overload 13 A", "Shutdown 3.0000 s; off 1.0000 s; hiccup", badge("PASS")],
        ["T-S3c-04", "S3c", "CC and short circuit", "15.48 A (1.2 Ω and short); shutdown 2.0000 s", badge("PASS")],
        ["T-S3c-05", "S3c", "OVP at no load", "Trip 31.00 V; off 1.0000 s; hiccup", badge("PASS")],
        ["T-S3c-06", "S3c", "OVP at full load", "Output ≈ 21 V, no protection acts (O-S3c-1)", badge("FAIL")],
        ["T-S3c-07", "S3c", "DC OK", "0.9004 / 0.9199; chatter in fault state", badge("PARTIAL")],
        ["T-S3c-08", "S3c", "Timing-bench cross-validation", "Δ −21 µs and &lt; 1 µs", badge("PASS")],
        ["T-S4-01", "System", "Integrated smoke run", "58 s/ms; 20,740 warnings (L-S4-1)", badge("FAIL")],
        ["T-S4-02", "System", "Operating points 88–264 VAC", "23.998–24.000 V; ripple 24.9–29.1 mVp-p", badge("PASS")],
        ["T-S4-03", "System", "Efficiency", "93.73 % [Calc] (92.87 % incl. est.) vs 94 % typ.", badge("PARTIAL")],
        ["T-S4-04", "System", "Hold-up", "39.5 ms (230 V), 39.1 ms (115 V)", badge("PASS")],
    ]
    a(table(["Test ID", "Stage", "Objective", "Key result", "Status"], rows, cls="compact", widths=["10%", "8%", "27%", "40%", "15%"]))
    a("<p class='small'>Totals: 17 PASS (3 of them on the pre-final C<sub>z</sub> 4.7 nF compensator), 6 PARTIAL PASS, 2 FAIL, 1 INCONCLUSIVE (26 tests; T-S1-03 is a characterisation without a criterion).</p>")

    a('<h2 id="s8-1">8.1 Requirement coverage</h2>')
    a(table(["Req.", "Parameter", "Evidence", "Level", "Status"], [
        ["R1, R2", "24 V ±1 %, 10 A / 240 W", "T-S4-02", "Cascade", badge("PASS")],
        ["R3, R8", "0–10 A, load regulation ±1 %", "T-S3b-01 (0 A unsettled)", "Stage", badge("PASS")],
        ["R4", "Peak 15 A for 3 s", "T-S3c-02", "Stage", badge("PASS")],
        ["R5", "Ripple ≤ 50 mVp-p", "T-S4-02 loaded; T-S3b-01 no load 69.1 mVp-p", "Cascade / stage", badge("PARTIAL")],
        ["R6", "Adjust 24–28 V", "T-S3b-02 (4.7 nF only)", "Stage", badge("PARTIAL")],
        ["R7, R9", "Line regulation ±0.5 %; 88–264 VAC", "T-S4-02", "Cascade", badge("PASS")],
        ["R10", "DC input 124–370 VDC", "—", "Not simulated", "Gap"],
        ["R11", "47–63 Hz", "50 / 60 Hz only", "Cascade", "Gap (partial)"],
        ["R12, R14", "PF; AC input current", "T-S2-01 with matched sink", "Stage", badge("PASS")],
        ["R13", "Efficiency 94 % typ.", "T-S4-03", "Calculated", badge("PARTIAL")],
        ["R15, R16", "Inrush; leakage", "T-S1-01, T-S1-02", "Stage", badge("PASS")],
        ["R17", "Hold-up ≥ 20 ms", "T-S4-04", "Cascade", badge("PASS")],
        ["R18", "Rise ≈ 60 ms", "T-S3b-04 (4.7 nF only)", "Stage", badge("PARTIAL")],
        ["R19", "Overload 110–150 %", "T-S3c-03", "Stage", badge("PASS")],
        ["R20", "&gt; 150 % / short", "T-S3c-04", "Stage", badge("PASS")],
        ["R21", "OVP 29–33 V", "T-S3c-05 pass; T-S3c-06 fail", "Stage", badge("PARTIAL")],
        ["R22, R23", "OTP; input UVP", "—", "Not modelled", "Gap"],
        ["R24", "DC OK", "T-S3c-07", "Stage", badge("PARTIAL")],
        ["R25", "Transient response", "T-S3b-03 (4.7 nF only)", "Stage", badge("PARTIAL")],
        ["R26–R28", "Isolation, environment, temperature derating", "—", "Out of scope", "Gap"],
    ], cls="compact", widths=["10%", "28%", "32%", "14%", "16%"]))
    a("<p class='tcap'>R6, R18 and R25 are marked PARTIAL here because their only evidence is on the pre-final compensator; the individual tests passed. Mapping: <code>Documentation/06_Test_and_Validation_Plan.md</code> §3.</p>")

    # ============================================================ 9 Assessment
    a('<h1 id="s9">9 Overall Assessment</h1>')
    a('<h2 id="s9-1">9.1 Validated functions</h2>')
    a(ul(["<b>Output regulation and quality</b> with the real PFC bus at 88–264 VAC: 24 V within ±0.005 % line regulation, ripple 24.9–29.1 mVp-p at rated load.",
          "<b>Power-factor correction:</b> PF 0.990–0.9995, THD 2.9–6.2 %, bus 398–400 V across the input range (stage level, matched load).",
          "<b>LLC power stage:</b> gain within ±1.2 % of FHA near resonance; ZVS at every tested point; 96.2–96.3 % stage efficiency.",
          "<b>Protections at the stage level:</b> CC 15.48 A in overload and short, 3 s / 2 s / 1 s timers exact at full time scale, OVP at 31.00 V at no load, 15 A peak load without trip.",
          "<b>Hold-up:</b> 39.1–39.5 ms against 20 ms; <b>inrush</b> 54.6 A at 230 V; <b>leakage</b> 0.200 mA."]))
    a('<h2 id="s9-2">9.2 Partially achieved</h2>')
    a(ul(["Efficiency 93.73 % [Calc] (92.87 % with estimated unmodelled losses) against 94 % typical — the ≥ 92 % project target is met.",
          "Light-load loop phase margin 39° at 0.1 A (criterion 45°); gain margin not measured.",
          "PFC start-up (bus held at 417–421 V for ≈ 0.75 s) and low-line load-step recovery.",
          "115 VAC inrush −19 % against the datasheet; DC OK chatter in a fault state.",
          "28 V adjustment, load transient and start-up rise verified only with the pre-final compensator."]))
    a('<h2 id="s9-3">9.3 Failed or unresolved</h2>')
    a(table(["ID", "Issue", "Status"], [
        ["O-S3c-1", "Feedback loss at full load: output ≈ 21 V, no protection acts", "Open, documented limitation"],
        ["O-S3b-1", "No-load ripple 69.1 mVp-p from behavioural burst mode", "Open"],
        ["L-S4-1", "Integrated PFC + LLC netlist: runtime and convergence failure", "Unresolved, not investigated"],
        ["O-S3c-3/4/5", "Hard switching after burst gaps; CC onset overshoot 16.18 A; OCP peaks 7.3–9.5 A", "Open, documented"],
        ["—", "Bulk-capacitor ripple-current rating not reconciled (1.91 A sim vs 1.24 A calc)", "Open"],
        ["—", "DC OK referenced to a fixed 24 V instead of the set-point", "Not tested at 28 V"],
    ], cls="compact", widths=["14%", "64%", "22%"]))
    a('<h2 id="s9-4">9.4 Validation gaps (not tested)</h2>')
    a(table(["Area", "Missing evidence"], [
        ["System dynamics", "System start-up from AC, system load steps, system overload and short circuit with PFC bus droop; PFC–LLC loop interaction (one-way cascade only)"],
        ["Input conditions", "DC input (R10); 47 / 63 Hz (R11); input UVP / brown-out (R23)"],
        ["Thermal", "Over-temperature protection (R22); temperature derating; hot device parameters"],
        ["Control robustness", "Optocoupler CTR spread; gain margin above 20 kHz; light-load load step; re-verification of 28 V, load step and start-up with C<sub>z</sub> = 3.3 nF"],
        ["Power stage", "ZVS below a 300 V bus; open-loop points P3–P5; transformer core loss and saturation (estimated only)"],
        ["Physical", "EMI, isolation, PCB parasitics, 20 MHz ripple-measurement bandwidth; any hardware measurement"],
    ], cls="compact", widths=["22%", "78%"]))
    a('<h2 id="s9-5">9.5 Limitations of the evidence</h2>')
    a("<p>All evidence is simulation-based (27 °C device models, linear magnetics, behavioural LLC controller and burst logic, ideal protection logic). System PF, input current and efficiency combine stage results under a one-way coupling assumption. Where the datasheet specifies no criterion (DC OK thresholds, transient limits, loop margins, inrush test source), labelled project criteria were used.</p>")

    # ============================================================ Appendices
    a('<h1 id="sA">Appendix A – Runs Excluded from the Evaluation</h1>')
    a("<p>Runs that failed for set-up or syntax reasons, were superseded by a corrected configuration, or duplicate another run are listed for traceability and are not used as evidence. Failed tests of a valid configuration are <b>not</b> excluded; they are reported in the chapters above.</p>")
    a(table(["Run", "Reason for exclusion", "Evidence used instead"], [
        ["S3c C0 (first attempt)", "LTspice parse error (<code>max()</code> with three arguments); log not archived", "C0 (F1)"],
        ["S3c E2 / E4 (first attempts)", "Element name clash Bgl/BGL; non-monotonic PWL for a short at t = 0 (logs <code>…_FAILED_…</code>)", "E2 (F2 final), E4 (F1)"],
        ["S3c v1 runs C0…E4", "Fixed 9 V CC clamp, superseded by fix F1 (kept as evidence of the F1 change)", "F1 / F2 runs"],
        ["S3c F1 E2, E3b", "Shutdowns triggered by false CC-flag pulses, superseded by fix F2", "E2, E3b (F2 final)"],
        ["S3c E2 (F2 hard cap)", "Solver stall, 7200 s timeout", "E2 (F2 final)"],
        ["S3c C1 (no maximum step)", "Time-step calibration check: ripple +1.28 mV vs ±1 mV tolerance; used to fix the 40 ns step, not as test evidence", "C0 (40 ns)"],
        ["Timing B2ovl (first attempt)", "<code>REPEAT FOREVER</code> data rejected (window not closed on its first sample)", "B2ovl (final)"],
        ["Timing B2ovp (three attempts)", "Floating helper nodes; replay touched 2.5002 V for 7 µs without latching; one unintended duplicate", "B2ovp (final, slope extension)"],
        ["S2 T01 case 4 (first pass of the measurement block)", "Measurement block lost; values recomputed from the complete raw file (not excluded, method note)", "Recovered values (THD cross-checked)"],
        ["S2 start-up with shared OVP tap", "<b>Not excluded:</b> valid failed test of a superseded design version", "Reported in T-S2-02"],
    ], cls="compact", widths=["26%", "50%", "24%"]))

    a('<h1 id="sB">Appendix B – Model Characterisation Runs</h1>')
    a("<p>These runs measured the behaviour of vendor or library models and of the open-loop plant. They support design decisions (document 01) and are not tests of the power-supply design.</p>")
    a(table(["Subject", "Purpose", "Key outcome", "Location"], [
        ["LT1248 (encrypted)", "Oscillator, multiplier law, OVP threshold, UVLO, soft-start behaviour", "99.4 kHz; I<sub>M</sub> law with 1.45 V offset; OVP 8.00–8.05 V; no UVLO; V<sub>SENSE</sub> held at V(SS)", "<code>Simulation/S2_PFC/Characterization/</code>; logs <code>S2_C*</code>"],
        ["600 V MOSFET models", "Q<sub>oss</sub>, E<sub>oss</sub>, R<sub>ds(on)</sub> for the LLC switch choice", "IPB65R420CFD 25.9 nC at 400 V (lowest)", "<code>Simulation/S3_LLC/Characterization/</code>"],
        ["RB238NS100", "Forward characteristic for the rectifier loss and turns ratio", "V<sub>F,eff</sub> 0.673 V at 10 A; 6.73 W loss", "As above"],
        ["LT1431, PC817", "Regulation current, CTR", "≥ 1 mA; CTR 122–167 % (incremental 1.55–1.96)", "As above"],
        ["LLC control-to-output plant", "30 runs (S3_C5–C8) for compensator design", "Dominant pole 22 Hz (0.1 A) to 1.8 kHz (10 A); 0 warnings", "<code>Results/Tables/S3b_loop_design.md</code>"],
    ], cls="compact", widths=["18%", "28%", "32%", "22%"]))

    a('<h1 id="sC">Appendix C – Evidence Files</h1>')
    a(table(["Topic", "File (relative to the project root)"], [
        ["Test plan and requirement comparison", "<code>Documentation/06_Test_and_Validation_Plan.md</code>"],
        ["Result tables (generated from logs)", "<code>Results/Tables/S1_results.md</code>, <code>S2_results.md</code>, <code>S3a_results.md</code>, <code>S3b_results.md</code>, <code>S3c_results.md</code>, <code>S4_results.md</code>"],
        ["Stage reports", "<code>Documentation/08_S1_Front_End_Design_and_Results.md</code>; <code>09_S2_PFC_Design_and_Results.md</code>; <code>10_S3_LLC_Design.md</code> (§8 S3b, §10 S3c); <code>11_Project_Status_and_Next_Step.md</code> (§5–6 S4)"],
        ["Simulation logs", "<code>Results/Logs/</code> (every run, including failed runs)"],
        ["Waveform plots", "<code>Results/Waveforms/*.svg</code>; LTspice screenshots <code>Presentation/assets/ltspice/wf_*.png</code> (sources listed in each caption)"],
        ["S3c data", "<code>Simulation/S3_LLC/S3c/analysis_S3c.json</code>, <code>timing_S3c.json</code>, <code>run_state_S3c.json</code>, <code>S3c_prot.sub</code>"],
        ["S4 data", "<code>Simulation/S4_System/</code> (cascade and hold-up scripts, netlists, PWL, raw files); <code>bus_ripple_decomp.txt</code>"],
        ["Circuit-file verification", "<code>Results/Verification/GUI_verification_20261204.md</code>"],
    ], cls="compact", widths=["26%", "74%"]))
    return "\n".join(S)


FRONT = """
<div class="titleblock">
<div class="proj">SDR-240-24 &middot; LTspice Simulation Project</div>
<div class="t">System Testing, Validation &amp; Performance Evaluation</div>
<div class="st">Simulation-based verification of a 240 W, 24 V / 10 A PSU model with active PFC and LLC DC-DC conversion</div>
</div>
""" + kv([
    ["Document", "02 &mdash; System Testing, Validation &amp; Performance Evaluation"],
    ["Revision / date", "1.0 &mdash; 4 December 2026"],
    ["Design state evaluated", "Frozen S2, S3a, S3b (C<sub>z</sub> 3.3 nF), S3c (F1, F2); S4 by one-way stage cascade"],
    ["Evidence type", "LTspice 26.1.1 simulation and calculation only &mdash; no hardware measurements"],
    ["Reference specification", "Mean Well SDR-240-24 datasheet, file &ldquo;SDR-240-SPEC 2025-02-17&rdquo;"],
    ["Companion document", "01 &mdash; Final Component Selection &amp; Design Decisions"],
]) + """
<div class="box key"><div class="bt">Results at a glance</div>
<ul>
<li><b>26 tests:</b> 17 PASS, 6 PARTIAL PASS, 2 FAIL, 1 INCONCLUSIVE (characterisation).</li>
<li><b>System (cascade, 88&ndash;264 VAC):</b> V<sub>out</sub> 23.998&ndash;24.000 V, ripple 24.9&ndash;29.1 mVp-p, hold-up 39.5 ms; PF 0.990&ndash;0.9995 (stage).</li>
<li><b>Efficiency:</b> 93.73 % at 230 VAC, calculated from two simulated stages (92.87 % with estimated unmodelled losses) vs 94 % typical.</li>
<li><b>Main failures:</b> no protection acts after feedback loss at full load (O-S3c-1); integrated PFC + LLC netlist did not run (L-S4-1).</li>
</ul></div>
<h2 class="pb" style="margin-top:0">Contents</h2>
{{TOC}}
"""


_build_raw = build


def build():
    import re
    out = _build_raw()
    return re.sub(r'(<h2 id="T-.*?<!--/card-->)(\s*(?:<table class="compact">.*?</table>|<ul>.*?</ul>))?',
                  lambda m: '<div class="keep card">' + m.group(1) + (m.group(2) or "") + "</div>", out, flags=re.S)
