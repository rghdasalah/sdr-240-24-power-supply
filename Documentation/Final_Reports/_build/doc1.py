"""PDF 1 - Final Component Selection & Design Decisions (content)."""
from common import *
import schem

TITLE = "SDR-240-24 Simulation Model - Final Component Selection & Design Decisions"
F = Figs()


def svg_block_diagram():
    """System block diagram of the final simulation model (simplified, functional)."""
    W, H = 700, 330
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Arial" font-size="10.5">',
         '<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#1F3A5F"/></marker>'
         '<marker id="ag" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2A7F8E"/></marker></defs>']

    def blk(x, y, w, h, t1, t2, t3="", fill="#eef2f6", st="#1F3A5F"):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{st}" stroke-width="1.3"/>')
        o.append(f'<text x="{x+w/2}" y="{y+16}" text-anchor="middle" font-weight="700" fill="#1F3A5F">{t1}</text>')
        o.append(f'<text x="{x+w/2}" y="{y+31}" text-anchor="middle" fill="#333">{t2}</text>')
        if t3:
            o.append(f'<text x="{x+w/2}" y="{y+45}" text-anchor="middle" fill="#555" font-size="9.5">{t3}</text>')

    def arrow(x1, y1, x2, y2, col="#1F3A5F", m="ar", dash=False):
        d = ' stroke-dasharray="5 3"' if dash else ""
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.6" marker-end="url(#{m})"{d}/>')

    # stage labels
    o.append('<rect x="8" y="8" width="164" height="16" fill="#1F3A5F"/><text x="90" y="20" text-anchor="middle" fill="#fff" font-weight="600">S1  Front end</text>')
    o.append('<rect x="182" y="8" width="150" height="16" fill="#2A7F8E"/><text x="257" y="20" text-anchor="middle" fill="#fff" font-weight="600">S2  Boost PFC</text>')
    o.append('<rect x="342" y="8" width="350" height="16" fill="#6D597A"/><text x="517" y="20" text-anchor="middle" fill="#fff" font-weight="600">S3  LLC DC-DC (S3a power, S3b control, S3c protection)</text>')
    # power path
    o.append('<text x="10" y="74" fill="#333" font-weight="600">AC in</text><text x="10" y="87" fill="#555" font-size="9.5">88-264 VAC</text>')
    blk(52, 40, 120, 58, "EMI filter + NTC", "Cx1, Lcm1/2, Cy1/2", "NTC1 5 Ω, D1-D4")
    blk(190, 40, 135, 58, "Boost PFC stage", "Lboost 700 µH, Q1", "Dboost, Dbyp, Rsense")
    blk(345, 40, 92, 58, "DC link", "Cbulk 180 µF", "400 V bus")
    blk(455, 40, 110, 58, "Half-bridge + tank", "QH/Q2, Cr 39 nF", "Lr 65 µH, Lm 320 µH")
    blk(585, 40, 107, 58, "Transformer +", "rectifier + filter", "n = 8, DR1/DR2")
    arrow(42, 69, 52, 69); arrow(172, 69, 190, 69); arrow(325, 69, 345, 69); arrow(437, 69, 455, 69); arrow(565, 69, 585, 69)
    o.append('<text x="692" y="120" text-anchor="end" fill="#1F3A5F" font-weight="700">24 V / 10 A</text>')
    arrow(640, 98, 640, 108)
    # isolation barrier
    o.append('<line x1="575" y1="30" x2="575" y2="325" stroke="#9E2A2B" stroke-width="1.4" stroke-dasharray="3 3"/>')
    o.append('<text x="571" y="322" text-anchor="end" fill="#9E2A2B" font-size="9.5">isolation barrier</text>')
    # control row
    blk(190, 150, 135, 62, "LT1248 controller", "Vendor model (CCM,", "avg. current mode)", fill="#e6f4f6", st="#2A7F8E")
    blk(345, 150, 120, 62, "Behavioural VCO", "55-200 kHz, 250 ns", "dead time, burst", fill="#f3eefb", st="#6D597A")
    blk(585, 150, 107, 62, "LT1431 + type III", "comp., VR adjust", "PC817 opto", fill="#e6f4f6", st="#2A7F8E")
    blk(345, 245, 347, 58, "S3c protection (behavioural logic + real sensing)", "CC loop 15.5 A, fast OCP 5.5 A, overload 3 s, CC 2 s, OVP 31 V,", "restart 1 s, DC OK 0.90/0.92", fill="#fdf3ee", st="#9E2A2B")
    arrow(257, 150, 257, 100, "#2A7F8E", "ag"); arrow(405, 150, 510, 100, "#2A7F8E", "ag")
    arrow(638, 108, 638, 150, "#2A7F8E", "ag")
    arrow(585, 181, 467, 181, "#2A7F8E", "ag", dash=True)
    o.append('<text x="526" y="175" text-anchor="middle" fill="#2A7F8E" font-size="9.5">opto current → f_sw</text>')
    o.append('<text x="200" y="232" fill="#2A7F8E" font-size="9.5">senses V_bus, |v_in|, I_L</text>')
    arrow(470, 245, 430, 214, "#9E2A2B", "ag", dash=True)
    o.append('<text x="180" y="285" fill="#555" font-size="9.5">Solid boxes: switching-level parts</text>')
    o.append('<text x="180" y="299" fill="#555" font-size="9.5">(library MOSFET/diode models).</text>')
    o.append('<text x="180" y="313" fill="#555" font-size="9.5">Shaded: controllers and logic.</text>')
    o.append("</svg>")
    return "".join(o)


def svg_feedback_chain():
    W, H = 700, 150
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Arial" font-size="10">',
         '<defs><marker id="a2" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#1F3A5F"/></marker></defs>']
    boxes = [(8, "OUT1 sense", "before Lf"), (110, "Divider", "86 k / 10 k"), (212, "LT1431 + Z_f", "type III"),
             (314, "LED current", "12 V, 2.7 k, R_B 1 k"), (416, "PC817", "CTR 1.55-1.96"),
             (518, "RT pin current", "VCO 1e8 Hz/A"), (608, "LLC plant", "v_out / f_sw")]
    for x, a, b in boxes:
        w = 84 if x < 600 else 84
        o.append(f'<rect x="{x}" y="30" width="{w}" height="46" rx="4" fill="#eef2f6" stroke="#1F3A5F"/>'
                 f'<text x="{x+w/2}" y="49" text-anchor="middle" font-weight="700" fill="#1F3A5F">{a}</text>'
                 f'<text x="{x+w/2}" y="64" text-anchor="middle" fill="#444" font-size="9">{b}</text>')
    for i in range(len(boxes) - 1):
        x1 = boxes[i][0] + 84
        x2 = boxes[i + 1][0]
        o.append(f'<line x1="{x1}" y1="53" x2="{x2}" y2="53" stroke="#1F3A5F" stroke-width="1.5" marker-end="url(#a2)"/>')
    o.append('<path d="M650,76 L650,110 L50,110 L50,78" fill="none" stroke="#1F3A5F" stroke-width="1.5" marker-end="url(#a2)"/>')
    o.append('<text x="350" y="125" text-anchor="middle" fill="#333">Higher V_out → more LED current → more RT current → higher f_sw → lower LLC gain → V_out falls (negative feedback)</text>')
    o.append('<line x1="462" y1="20" x2="462" y2="95" stroke="#9E2A2B" stroke-dasharray="3 3"/><text x="466" y="18" fill="#9E2A2B" font-size="9">isolation</text>')
    o.append('<text x="8" y="16" fill="#2A7F8E" font-size="9.5">Secondary side (SGND)</text><text x="692" y="16" text-anchor="end" fill="#2A7F8E" font-size="9.5">Primary side</text>')
    o.append("</svg>")
    return "".join(o)


def svg_protection_logic():
    W, H = 700, 250
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Arial" font-size="9.8">',
         '<defs><marker id="a3" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#444"/></marker></defs>']

    def b(x, y, w, h, t1, t2="", fill="#eef2f6", st="#1F3A5F"):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{st}"/>'
                 f'<text x="{x+w/2}" y="{y+15}" text-anchor="middle" font-weight="700" fill="#1F3A5F">{t1}</text>')
        if t2:
            o.append(f'<text x="{x+w/2}" y="{y+29}" text-anchor="middle" fill="#444" font-size="9">{t2}</text>')

    def ar(x1, y1, x2, y2):
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#444" stroke-width="1.3" marker-end="url(#a3)"/>')
    o.append('<text x="8" y="14" fill="#2A7F8E" font-weight="600">Sensing (circuit)</text><text x="200" y="14" fill="#2A7F8E" font-weight="600">Flags (S3C_PROT)</text>'
             '<text x="392" y="14" fill="#2A7F8E" font-weight="600">Timers</text><text x="560" y="14" fill="#2A7F8E" font-weight="600">Action</text>')
    b(8, 24, 150, 36, "I_out shunt Rsh 3 mΩ", "1 ms RC filter")
    b(8, 72, 150, 36, "CC loop OR-diode Dcc", "current through Dcc")
    b(8, 120, 150, 36, "OVP divider 114 k/10 k", "2.5 V ≙ 31.0 V")
    b(8, 168, 150, 36, "V_OUT1 / 24 V", "Bdcr ratio")
    b(8, 212, 150, 34, "|I_Lr| > 5.5 A", "primary fast OCP", fill="#fdf3ee", st="#9E2A2B")
    b(200, 24, 150, 36, "Overload flag", "on 11 A / off 10.5 A")
    b(200, 72, 150, 36, "CC flag", ">20 µA for 100 µs; off <10 µA")
    b(200, 168, 150, 36, "DC OK contact", "open <0.90, close >0.92")
    b(392, 24, 140, 36, "Overload timer", "3 s (+50 ms hold)")
    b(392, 72, 140, 36, "CC timer", "2 s (+50 ms hold)")
    b(560, 60, 132, 60, "Shutdown latch SD", "gates off, C_ss reset", fill="#fdecea", st="#C62828")
    b(560, 140, 132, 36, "Restart timer", "1 s off, then soft start")
    b(200, 212, 332, 34, "Frequency floor 55+145·V(OCH) kHz, decay τ 0.5 ms", "(acts on the VCO, no shutdown)", fill="#fdf3ee", st="#9E2A2B")
    ar(158, 42, 200, 42); ar(158, 90, 200, 90); ar(158, 186, 200, 186); ar(158, 229, 200, 229)
    ar(350, 42, 392, 42); ar(350, 90, 392, 90)
    ar(532, 42, 560, 78); ar(532, 90, 560, 92)
    o.append('<path d="M158,138 L545,138 L545,108 L560,108" fill="none" stroke="#444" stroke-width="1.3" marker-end="url(#a3)"/>')
    o.append('<text x="360" y="133" fill="#444" font-size="9">OVP: immediate (no timer)</text>')
    ar(626, 120, 626, 140)
    o.append('<path d="M692,158 L698,158 L698,52 L640,52 L640,60" fill="none" stroke="#444" stroke-width="1.1" stroke-dasharray="4 3" marker-end="url(#a3)"/>')
    o.append('<text x="662" y="48" text-anchor="middle" fill="#444" font-size="8.8">clears SD</text>')
    o.append("</svg>")
    return "".join(o)


def gain_chart():
    f = [60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 120, 135, 150]
    meas = [1.511, 1.372, 1.270, 1.194, 1.135, 1.090, 1.051, 1.021, 0.995, 0.973, 0.953, 0.915, 0.868, 0.831]
    fha = [1.380, 1.288, 1.216, 1.159, 1.114, 1.078, 1.047, 1.022, 1.000, 0.981, 0.964, 0.936, 0.902, 0.874]
    return line_chart([("Measured, 400 V / 2.4 Ω [Sim]", list(zip(f, meas)), NAVY, False),
                       ("FHA prediction [Calc]", list(zip(f, fha)), "#E09F3E", True)],
                      "Switching frequency f_sw [kHz]", "Voltage gain M", xr=(55, 155), yr=(0.8, 1.55),
                      hlines=[(0.990, "M_req nominal (P1) = 0.990", TEAL), (1.321, "M_req hold-up end (P2) = 1.321", "#9E2A2B")],
                      vlines=[(100, "f_r = 100 kHz", GREY)], w=640, h=265, legend_pos="bl")


def build():
    S = []
    a = S.append

    # ================================================================= 1 Introduction
    a('<h1 id="s1">1 Introduction and Scope</h1>')
    a(table(["Item", "Description"], [
        ["Subject", "LTspice switching-level simulation model of a 240 W, 24 V / 10 A DIN-rail power supply with active PFC, built to reproduce the published behaviour of the Mean Well SDR-240-24 (datasheet file &ldquo;SDR-240-SPEC 2025-02-17&rdquo;)."],
        ["Purpose of this document", "Reference for every component of the <b>final implemented design</b>: its value, function, location, the engineering basis of the selection, its effect on performance, the alternatives considered, and how it was validated."],
        ["Design under description", "The frozen stage designs: <b>S1</b> front end, <b>S2</b> boost PFC (LT1248), <b>S3a</b> LLC power stage, <b>S3b</b> LLC feedback with C<sub>z</sub> = 3.3 nF, <b>S3c</b> LLC protections (fixes F1 and F2 included). The complete set is the 130-element netlist (128 components + 2 K coupling statements) <code>Simulation/S4_System/s4_0_smoke.net</code>, drawn as <code>Simulation/Schematics/SDR240_full_system.asc</code>."],
        ["Important boundary", "The internal topology of the real SDR-240-24 is not published. The CCM boost PFC and the LLC half-bridge are <b>design choices of this project</b>, selected to meet the datasheet. They are not claimed to be Mean Well&rsquo;s circuit."],
        ["Companion document", "<i>02_System_Testing_and_Performance_Evaluation.pdf</i> documents the tests and results in full. This document cites results only where they support or validate a selection."],
    ], cls="kv", widths=["24%", "76%"]))
    a("<h2 id=\"s1-2\">1.1 How to read the component entries</h2>")
    a("<p>Each stage chapter opens with a <b>summary table</b> (reference designator, value, function, basis, validation status). Focused explanations follow for decisions that need calculations, comparisons or discussion. Every claim carries an evidence tag:</p>")
    a(LEGEND_EVIDENCE)
    a("<p style='margin-top:6pt'>Validation status of a selection:</p>")
    a(table(["Status", "Meaning"], [
        [val("sim"), "The selection was exercised in a simulation of the final design and the relevant result met its criterion."],
        [val("part"), "Simulated, but some aspect is unverified, failed, or was verified only on an earlier design version."],
        [val("calc"), "Supported by calculation only; no simulation isolates its effect."],
        [val("ds"), "Value derived directly from a datasheet number."],
        [val("none"), "No calculation or simulation supports the specific value (typically a parasitic or a model detail)."],
        [val("bench"), "Element of the simulation set-up (source, load, fault injection, measurement), not part of the power supply design."],
    ], cls="compact", widths=["24%", "76%"]))
    a(box("Where the original reason for a value is not recorded in the project files, the entry says so explicitly. Any explanation then offered is marked " + tag("INF") + " and is a technically justified interpretation, not a confirmed historical decision.", "Rationale not documented", "inf"))

    # ================================================================= 2 System overview
    a('<h1 id="s2">2 System Overview</h1>')
    a(F.fig(svg_block_diagram(), "Functional block diagram of the final simulation model (simplified representation). Power flows left to right; the shaded row shows the control and protection functions that act on the power stages.", "Simulation/Schematics/SDR240_full_system.asc (stages 1–8); Documentation/00_System_Block_Diagram.svg"))
    a('<h2 id="s2-1">2.1 Stage structure and design status</h2>')
    a(table(["Stage", "Function", "Key parts", "Controller / model type", "Status"], [
        ["S1 Front end", "EMI filtering, inrush limiting, rectification", "Cx1, Lcm1/Lcm2, Cy1/Cy2, NTC1, D1–D4, Cin", "Passive; behavioural NTC with thermal model", "Complete"],
        ["S2 Boost PFC", "Sinusoidal input current (PF), regulated 400 V bus, bus OVP", "Lboost, Q1, Dboost, Dbyp, Rsense, Cbulk, U1", "LT1248 vendor model (encrypted)", "Frozen 2026-12-03"],
        ["S3a LLC power", "Isolated 400 V → 24 V conversion with ZVS", "QH, Q2, Cr, Lr, Lp/Ls1/Ls2, DR1/DR2, Co1, Lf, Cfo", "Library MOSFET / diode models", "Frozen"],
        ["S3b LLC control", "24 V regulation, 24–28 V adjust, soft start, burst", "X2 LT1431, X1 PC817, Rzl/Czl/Cpl, Rlead/Clead, VCO", "LT1431, PC817 vendor models; behavioural VCO", "Frozen (C<sub>z</sub> 3.3 nF)"],
        ["S3c Protection", "CC limit, fast OCP, overload/CC timers, OVP, restart, DC OK", "CC amplifier, Boch, Rov1/Rov2, XP (S3C_PROT)", "Behavioural logic, real sensing", "Frozen 2026-12-04"],
        ["S4 System", "Stage interaction (bus → LLC), hold-up", "—", "One-way cascade of S2 and S3c", "Evidence method only"],
    ], cls="compact", widths=["13%", "24%", "26%", "22%", "15%"]))
    a('<h2 id="s2-2">2.2 System-level design targets</h2>')
    a("<p>The datasheet defines the external requirements. The internal set-points below were derived from them and fix the interfaces between the stages.</p>")
    a(table(["Quantity", "Final value", "Derived from", "Basis"], [
        ["Bus voltage", "<b>400 V</b> (400.1 V set-point)", "Highest input peak 264 V·√2 = 373 V; DC input up to 370 V", tag("CALC") + " " + tag("ASM")],
        ["PFC switching frequency", "<b>99.4 kHz</b> (100 kHz nominal)", "Fundamental below the 150 kHz conducted-EMI band; moderate switching loss", tag("ASM") + " " + tag("CHAR")],
        ["LLC resonant frequency", "<b>100.0 kHz</b>", "Moderate magnetics size and acceptable simulation runtime", tag("ASM")],
        ["Minimum regulated bus", "<b>300 V</b>", "End of the 20 ms hold-up with a 180 µF bulk capacitor", tag("ASM")],
        ["LLC VCO range", "<b>55–200 kHz</b>", "Measured gain curve (S3a) and FHA operating points", tag("CALC") + " " + tag("SIM")],
        ["Output CC limit", "<b>15.5 A</b>", "Centre of the 15–16 A band implied by the 150 % overload behaviour", tag("DS") + " " + tag("ASM")],
        ["Output OVP", "<b>31.0 V</b>", "Centre of the 29–33 V datasheet band", tag("DS") + " " + tag("ASM")],
        ["DC OK thresholds", "<b>open &lt; 90 %, close &gt; 92 %</b>", "Datasheet gives no threshold", tag("NS") + " " + tag("ASM")],
    ], cls="compact", widths=["22%", "22%", "40%", "16%"]))
    a('<h2 id="s2-3">2.3 Final design versus superseded versions</h2>')
    a("<p>Only the final versions are described in the component chapters. The table lists every value or configuration that changed during development, so that earlier results can be attributed to the correct version.</p>")
    a(table(["Item", "Final (frozen)", "Superseded", "Reason for change", "Ref."], [
        ["PFC OVP sensing", "Separate divider Rovt 1 MΩ / Rovb 19.1 kΩ", "OVP pin on the shared voltage-loop divider tap", "Start-up bus reached 555 V: loop compensation current pulled the shared tap ≈ 3 V low, so OVP never tripped", "Doc 09 §6"],
        ["LLC compensator type", "Type III (option B)", "Type II baseline (C<sub>z</sub> 68 nF, R<sub>z</sub> 27 kΩ, C<sub>p</sub> 150 pF)", "Type II reached only 11.8 dB loop gain at 100 Hz (≈ 300 mVp-p ripple)", "S3b_loop_options.md"],
        ["LLC compensator C<sub>z</sub>", "<b>3.3 nF</b>", "4.7 nF", "100 Hz ripple 53–69 mVp-p failed the 50 mVp-p limit", "Doc 10 §8.5–8.6"],
        ["Soft-start reset Rss", "C<sub>ss</sub>/D<sub>ss</sub> junction → SGND", "Across C<sub>ss</sub> (design text)", "Would forward-bias D<sub>ss</sub> (≈ 1.9 V output error)", "Doc 10 §8.1"],
        ["CC amplifier upper clamp", "Tracks V(K) + 0.3 V (fix F1)", "Fixed 9 V", "Integrator wind-up and false CC flags", "Doc 10 §10.2"],
        ["CC flag qualifier", "&gt; 20 µA for 100 µs, smooth cap (fix F2)", "No qualifier; then a hard-capped qualifier", "False shutdowns from 4–10 µs pulses; the hard cap stalled the solver", "Doc 10 §10.2"],
        ["System evidence", "One-way cascade (S2 bus → S3c)", "Simultaneous integrated netlist", "≈ 58 s per simulated ms and 20,740 convergence warnings (L-S4-1)", "Doc 11 §5–6"],
    ], cls="compact", widths=["15%", "20%", "19%", "35%", "11%"]))

    # ================================================================= 3 S1
    a('<h1 id="s3">3 Stage S1 – AC Input, EMI Filter, Inrush Limiter and Bridge</h1>')
    a(F.fig(SHOT + "fs_stage1.png", "Stage 1 as drawn in the full-system schematic (LTspice view): line source and impedance, X-capacitor with discharge resistor, common-mode choke, Y-capacitors, NTC and bridge.", "Simulation/Schematics/SDR240_full_system.asc, box 1 (documentation drawing of s4_0_smoke.net)", bordered=True))
    a('<h2 id="s3-1">3.1 Component summary</h2>')
    a(table(["Ref.", "Component", "Final value / model", "Function", "Selection basis", "Validation"], [
        ["Cx1", "X2 film capacitor", "0.47 µF, ESR 10 mΩ", "Differential-mode EMI filter", tag("ASM") + " typical for 240 W Class B", val("part")],
        ["Rdis", "Resistor", "1 MΩ", "X-capacitor discharge after unplugging", tag("EXT") + " safety practice", val("calc")],
        ["Lcm1, Lcm2, K1", "Common-mode choke (coupled inductors)", "2 × 10 mH, k = 0.99, DCR 0.15 Ω, R<sub>par</sub> 2 kΩ", "Common-mode filter; leakage acts as DM inductance", tag("ASM") + "; R<sub>par</sub> from a " + tag("SIM") + " diagnosis", val("sim")],
        ["Cy1, Cy2", "Y-capacitors to FG", "2.2 nF each", "Common-mode filter", tag("CALC") + " against " + tag("DS") + " leakage &lt; 1 mA", val("sim")],
        ["NTC1", "NTC_5R (behavioural, self-heating)", "R<sub>25</sub> 5 Ω, B 3000 K, R<sub>th</sub> 50 K/W, C<sub>th</sub> 1.6 J/K", "Inrush-current limiting (stays in circuit)", tag("DS") + "-derived R<sub>25</sub>; " + tag("ASM") + " thermal data", val("sim")],
        ["D1–D4", "RR2LAM6S (Rohm)", "600 V standard recovery", "Full-wave bridge", tag("ASM") + " closest library match to a GBU bridge", val("part")],
        ["Cin", "Film capacitor", "0.47 µF, ESR 10 mΩ", "Supplies the boost-inductor ripple current", tag("ASM"), val("none")],
        ["B1, Lsrc", "Line source + impedance", "Ideal sine; 20 µH + 0.05 Ω (stiff) or 796 µH + 0.4 Ω (IEC 60725)", "Test condition, not part of the PSU", tag("BENCH"), val("bench")],
    ], cls="compact", widths=["10%", "16%", "20%", "20%", "19%", "15%"]))
    a('<h2 id="s3-2">3.2 Inrush limiter NTC1</h2>')
    a('<div class="cols2"><div>')
    a("<h4>Selection rationale</h4>")
    a("<p>The datasheet states the cold-start inrush (55 A at 230 VAC, 33 A at 115 VAC) but not the limiting method " + tag("NS") + ". The cold-path impedance implied by the 230 V value sets R<sub>25</sub>:</p>")
    a(eq(["R<sub>total</sub> ≈ V<sub>pk</sub> / I<sub>inrush</sub> = 325 V / 55 A ≈ <b>5.9 Ω</b>",
          "R<sub>25</sub> = <b>5 Ω</b> (remainder: bridge, choke DCR, ESR, source)"], "Doc 02 §5.3"))
    a("<p>The thermal parameters (B, R<sub>th</sub>, C<sub>th</sub>) are typical disc-NTC values " + tag("ASM") + ". With τ = R<sub>th</sub>·C<sub>th</sub> = 80 s they do not influence the first-cycle peak; they set only the hot resistance in steady state.</p>")
    a("</div><div>")
    a("<h4>Validation</h4>")
    a(table(["Case (90° switch-on)", "Sim [A]", "DS [A]", "Δ"], [
        ["230 VAC, stiff source", "<b>54.6</b>", "55", "−1 %"],
        ["115 VAC, stiff source", "26.8", "33", "−19 %"],
        ["230 VAC, IEC ref. impedance", "42.8", "55", "−22 %"],
        ["115 VAC, IEC ref. impedance", "20.9", "33", "−37 %"],
    ], cls="compact", numcols=(1, 2, 3)))
    a("<p class='small'>" + tag("SIM") + " Results/Tables/S1_results.md, T01. The bypass diode Dbyp carries 98–99 % of this current.</p>")
    a("</div></div>")
    a(box("One linear series resistance gives I<sub>pk</sub> ∝ V, so the model ratio I(115)/I(230) is 0.49, while the datasheet ratio is 33/55 = 0.60. Lowering R to reach 33 A at 115 V would raise the 230 V value to ≈ 67 A (+22 %). The value was <b>not tuned</b>; the 115 V deviation (−19 %) is documented as an open discrepancy. Possible causes (different limiter characteristic, test-source impedance or switch-on phase) cannot be determined " + tag("NS") + ".", "Unresolved discrepancy: 115 VAC inrush", "warn"))
    a("<h4>Design impact: NTC left in circuit at full load</h4>")
    a(table(["Operating point", "I<sub>rms</sub>", "T<sub>NTC</sub> (25 / 60 °C amb.)", "R<sub>hot</sub>", "P<sub>NTC</sub>"], [
        ["230 VAC, 240 W", "1.18 A", "87 / 103 °C", "0.89 / 0.62 Ω", "<b>1.24 / 0.86 W</b>"],
        ["115 VAC, 240 W", "2.24 A", "125 / 138 °C", "0.40 / 0.31 Ω", "<b>2.00 / 1.57 W</b>"],
        ["88 VAC, 216 W", "2.69 A", "138 / 151 °C", "0.31 / 0.25 Ω", "<b>2.27 / 1.82 W</b>"],
    ], cls="compact", numcols=(1, 3, 4)))
    a("<p class='tcap'>" + tag("CALC") + " Simulation/Calculations/ntc_steady_state.py (doc 08 §8.3). The S2 simulation measured 1.16 W (230 V) and 2.12 W (115 V) " + tag("SIM") + ".</p>")
    a(table(["Option", "NTC loss", "Hot-restart inrush (230 V)", "Status"], [
        ["(a) NTC permanently in circuit", "≈ 1.2 W at 230 V, ≈ 2 W at 115 V", "147.6 A " + tag("SIM") + " (NTC at 103 °C) vs 54.6 A cold", "<b>Implemented</b> (used for all S2 runs)"],
        ["(b) Relay / SCR bypass after start-up", "≈ 0, plus 0.2–0.4 W drive " + tag("ASM"), "Solved if the relay opens on power loss", "Not implemented; limiter study on hold"],
    ], cls="compact", widths=["26%", "24%", "30%", "20%"]))
    a("<p>Option (a) costs about 0.4–0.8 points of efficiency and raises the surge stress on the bridge and Dbyp after a hot restart. The datasheet specifies inrush for a cold start only " + tag("DS") + ". Whether the real unit uses a bypass is unknown " + tag("NS") + ".</p>")

    a('<h2 id="s3-3">3.3 EMI filter: Cx1, Rdis, Lcm1/Lcm2, Cy1/Cy2</h2>')
    a(eq(["I<sub>leak</sub> = V·2πf·C<sub>Y</sub> = 240 V · 2π · 60 Hz · 2.2 nF = <b>0.199 mA</b>  (limit &lt; 1 mA)",
          "τ<sub>dis</sub> = R<sub>dis</sub>·C<sub>x1</sub> = 1 MΩ · 0.47 µF = <b>0.47 s</b>;  P<sub>Rdis</sub> = 230² / 1 MΩ = 53 mW",
          "L<sub>DM</sub> ≈ (1 − k)·2·L<sub>cm</sub> ≈ <b>200 µH</b> differential leakage"], "Doc 08 §2"))
    a(ul([
        "<b>Cy1, Cy2 = 2.2 nF:</b> sized from the leakage limit " + tag("DS") + "; simulated leakage 0.200 mA at 240 V / 60 Hz " + tag("SIM") + ". Larger Y-capacitance would improve common-mode attenuation but raise leakage linearly.",
        "<b>Choke R<sub>par</sub> = 2 kΩ (core loss):</b> the first leakage run without it gave 0.219 mA. A <code>.four</code> analysis showed the excess was high-frequency ringing of a lossless choke with the Y-capacitors (Q ≈ 10⁴). Real ferrite chokes are strongly resistive above ≈ 10 kHz, so R<sub>par</sub> was added " + tag("SIM") + ". Inrush results changed by &lt; 2 %.",
        "<b>Cx1 = 0.47 µF:</b> typical value " + tag("ASM") + ". Its 50 Hz reactive current lowers PF at high line, which reproduces the datasheet trend (PF higher at 115 V than at 230 V).",
        "<b>Not modelled:</b> fuse, MOV, PCB parasitics. A 275 VAC MOV was tested as a sensitivity case and does not clamp the 588 V switch-on ring (doc 08 §8.5).",
    ]))
    a(box("The simulated PF at 230 VAC is 0.9932, against 0.94 typical " + tag("DS") + ". About 5–6 µF of additional X-capacitance would be needed to reach 0.94 " + tag("CALC") + " (order of magnitude only). The real EMI filter is unknown, so the filter was not tuned to match.", "Effect on power factor", "note"))
    a('<h2 id="s3-4">3.4 Bridge D1–D4 and input capacitor Cin</h2>')
    a(ul([
        "<b>RR2LAM6S</b>, 600 V standard recovery: V<sub>F</sub> ≈ 0.91 V at 2 A and 0.98 V at 4 A, similar to a GBU-class bridge " + tag("ASM") + ". Measured bridge loss 1.74 W at 230 V and 3.88 W at 115 V " + tag("SIM") + ".",
        "<b>Rating caveat:</b> the model&rsquo;s rated average current is 2 A, against 4–8 A for a real bridge. SPICE does not enforce ratings; the conduction behaviour at the operating current is representative.",
        "<b>Cin = 0.47 µF:</b> high-frequency capacitor that carries the 100 kHz boost-inductor ripple. No sizing calculation is recorded " + tag("ASM") + ".",
    ]))

    # ================================================================= 4 S2 power
    a('<h1 id="s4">4 Stage S2 – Boost PFC Power Stage</h1>')
    a(F.fig(schem.pfc_power(), "Simplified schematic of the front end and PFC power stage (functional representation; controller, bias and measurement elements omitted). Reference designators and values are those of the final netlist.", "Simulation/S4_System/s4_0_smoke.net; Simulation/Schematics/SDR240_full_system.asc, boxes 1–3"))
    a('<h2 id="s4-1">4.1 Component summary</h2>')
    a(table(["Ref.", "Component", "Final value / model", "Function", "Selection basis", "Validation"], [
        ["Lboost", "Boost inductor", "700 µH, R<sub>ser</sub> 0.1 Ω, R<sub>par</sub> 60 kΩ, C<sub>par</sub> 20 pF", "Energy storage; sets current ripple", tag("CALC") + " 30–33 % ripple at 88 VAC", val("sim")],
        ["Q1", "SPA11N60C3 (Infineon)", "650 V, 0.34 Ω", "PFC switch", tag("SIM") + " lowest total loss (T00)", val("sim")],
        ["Dboost", "RFUH10TF6S (Rohm)", "600 V / 10 A ultrafast, T<sub>t</sub> 28 ns", "Boost rectifier", tag("ASM") + " best 600 V library part", val("sim")],
        ["Dbyp", "RR2LAM6S", "600 V", "Inrush bypass to the bulk capacitor", tag("ASM") + " common practice", val("sim")],
        ["Rsense", "Shunt", "0.1 Ω", "Inductor current sensing (negative sense)", tag("CALC"), val("sim")],
        ["Cbulk", "Electrolytic", "180 µF / 450 V, ESR 0.3 Ω", "DC link; hold-up energy", tag("CALC") + " hold-up ≥ 160 µF", val("sim")],
    ], cls="compact", widths=["9%", "16%", "22%", "20%", "18%", "15%"]))
    a('<h2 id="s4-2">4.2 Boost inductor Lboost</h2>')
    a(eq(["Worst-case loading point: 88 VAC at 90 % load (datasheet input derating): V<sub>in,pk</sub> = 124 V, D = 1 − 124/400 = 0.69",
          "L = V<sub>in,pk</sub>·D / (ΔI·f<sub>sw</sub>) = 124 · 0.69 / (1.22 A · 100 kHz) ≈ <b>0.70 mH</b>  (ΔI = 33 % of I<sub>pk</sub>)",
          "Maximum ripple (V<sub>in</sub> = V<sub>o</sub>/2): ΔI<sub>max</sub> = 200 · 0.5 / (700 µH · 100 kHz) = 1.43 A p-p",
          "Core-loss model: P = V<sub>rms</sub>² / R<sub>par</sub> = 29 927 V² / 60 kΩ ≈ 0.50 W at 230 VAC"], "S2_design_calculations §2"))
    a(table(["Quantity", "Calculated", "Simulated (250 ns average)", "Limit"], [
        ["Inductor peak, 88 VAC", "4.36 A", "<b>4.66 A</b> " + tag("SIM"), "PKlim trip 6.49 A; saturation ≥ 8 A " + tag("ASM")],
        ["Inductor peak, 115 VAC", "3.88 A", "4.00 A", "—"],
        ["Inductor loss, 230 / 115 VAC", "≈ 1.0 W (budget)", "0.64 / 1.01 W", "—"],
    ], cls="compact", widths=["30%", "20%", "26%", "24%"]))
    a(ul(["<b>Trade-off:</b> a larger L lowers ripple and peak current but increases size and copper loss; a smaller L moves the design toward discontinuous conduction near the zero crossings and raises THD and RMS currents.",
          "<b>Limitation:</b> the inductor is linear (no saturation model). The PKlim trip (6.49 A) is therefore placed below the assumed ≥ 8 A saturation current " + tag("ASM") + ". The winding capacitance C<sub>par</sub> 20 pF " + tag("ASM") + " contributes to the sub-50 ns turn-on current spikes seen in raw data."]))
    a('<h2 id="s4-3">4.3 PFC MOSFET Q1 and boost diode Dboost</h2>')
    a("<p>Q1 and Dboost were selected by simulation at the low-line operating point, where losses are highest (115 VAC, 250 W, same bench and initial state for all variants):</p>")
    a(table(["Configuration", "P<sub>in</sub> [W]", "Q1 + D<sub>boost</sub> [W]", "Front end + PFC η", "THD [%]", "Decision"], [
        ["<b>SPA11N60C3 + RFUH10TF6S</b>", "266.92", "4.20", "<b>93.66 %</b>", "2.88", "<b>Selected</b>"],
        ["R6020PNJ + RFUH10TF6S", "269.37", "6.71", "92.81 %", "3.06", "Rejected: +2.5 W despite lower R<sub>ds(on)</sub>"],
        ["SPA11N60C3 + UPSC600 (Schottky)", "265.35", "3.75", "94.22 %", "2.88", "Sensitivity only (1 A part)"],
    ], cls="compact", numcols=(1, 2, 3, 4), hl_rows=(0,), widths=["30%", "10%", "14%", "15%", "9%", "22%"]))
    a("<p class='tcap'>" + tag("SIM") + " T00, Results/Tables/S2_results.md; efficiencies uncorrected (all three runs share the same bus drift, so they are directly comparable). Run before the separate OVP divider was added; this does not affect the comparison.</p>")
    a(ul([
        "<b>Why the lower-R<sub>ds(on)</sub> part lost:</b> R6020PNJ (0.19 Ω) has larger output and gate charge. At 100 kHz hard switching, the extra switching loss exceeds the conduction saving. Switching loss, not conduction loss, dominates Q1 at this operating point.",
        "<b>Voltage rating:</b> V<sub>DS,max</sub> 410 V steady state and 432 V at start-up on a 650 V device (63–66 % of rating) " + tag("SIM") + ".",
        "<b>Boost diode:</b> RFUH10TF6S includes realistic silicon reverse recovery. The library offers no 4–6 A SiC Schottky; the 1 A UPSC600 shows the potential saving (P<sub>in</sub> −1.6 W, about +0.6 efficiency points at 115 V) but is under-rated for 0.56–0.63 A average and 4.4 A peak.",
        "<b>Only the sum Q1 + D<sub>boost</sub> + D<sub>byp</sub> is a robust loss figure</b>: the split depends on where the model books the junction-capacitance charge at Q1 turn-on.",
        "<b>Model limitation:</b> 27 °C device models (no hot R<sub>ds(on)</sub>), so MOSFET losses are optimistic. A third candidate (AOD280A60) was screened by calculation only.",
    ]))
    a('<h2 id="s4-4">4.4 Bypass diode Dbyp and sense resistor Rsense</h2>')
    a('<div class="cols2"><div>')
    a("<h4>Dbyp – RR2LAM6S</h4>")
    a(ul(["Charges Cbulk directly from VRECT at switch-on, so inrush does not pass through Lboost (saturation) or the fast Dboost (surge rating).",
          "Reverse-biased in operation: V<sub>bus</sub> − V<sub>in,pk</sub> = 400 − 373 = 27 V at 264 VAC " + tag("CALC") + ".",
          "Carries 98–99 % of the cold inrush; 0.05–0.11 A (250 ns average) in steady state " + tag("SIM") + ".",
          "A real part must withstand I<sub>FSM</sub> ≳ 150 A (hot restart) " + tag("ASM") + "; not enforced by SPICE."]))
    a("</div><div>")
    a("<h4>Rsense – 0.1 Ω</h4>")
    a(ul(["Signal 0.37 V at the 88 VAC current peak, well above amplifier offsets.",
          "Loss 0.70 W at 88 VAC " + tag("CALC") + "; measured 0.82 W (88 V) and 0.14 W (230 V) " + tag("SIM") + ".",
          "The 0.2 Ω value of the vendor example circuit would double the loss.",
          "Sets the current-loop gain, the multiplier current limit (7.4 A) and the PKlim trip (6.49 A) together with the control network (§5)."]))
    a("</div></div>")
    a('<h2 id="s4-5">4.5 Bulk capacitor Cbulk</h2>')
    a(eq(["Hold-up: C ≥ 2·P·t / (V<sub>1</sub>² − V<sub>2</sub>²) = 2 · 249 W · 20 ms / (390² − 300²) V² ≈ <b>160 µF</b> → <b>180 µF</b> selected",
          "Line-frequency ripple: ΔV<sub>pp</sub> = P / (2π·f<sub>line</sub>·C·V<sub>o</sub>) = 250 / (2π · 50 · 180 µF · 400) = <b>11.1 Vp-p</b> (9.2 Vp-p at 60 Hz)"], "Doc 02 §5.4; S2_design_calculations §5"))
    a(table(["Effect", "Expected", "Simulated", "Assessment"], [
        ["Hold-up, AC removal → V<sub>out</sub> &lt; 23.76 V", "≥ 20 ms", "<b>39.5 ms</b> (230 V), 39.1 ms (115 V)", "Exceeds 20 ms; bus 322.6 V at +20 ms (&gt; 300 V)"],
        ["100 Hz bus ripple (line component)", "11.1 Vp-p", "11.5–11.6 Vp-p (230/264 V)", "Agrees with the calculation"],
        ["120 Hz bus ripple (line component)", "9.2 Vp-p", "9.5–10.2 Vp-p (115/88 V)", "Agrees"],
        ["Start-up peak vs 450 V rating", "OVP ≈ 427 V", "443 V", "Only 7 V margin (open item)"],
        ["Ripple current RMS", "1.24 A at 88 VAC " + tag("CALC"), "0.86 A (230 V); 1.91 A (115 V); 1.79 A (88 V)", "Low-line values exceed the calculated requirement (see note)"],
    ], cls="compact", widths=["27%", "17%", "28%", "28%"]))
    a(box("The simulated RMS ripple current at 115 VAC (1.91 A, raw samples including switching-edge content) exceeds both the calculated 1.24 A at 88 VAC and the ≥ 1.3 A rating assumed in S2_design_calculations §5. The project files do not reconcile these figures. A real capacitor selection would need to be rated against the simulated value.", "Unresolved discrepancy: bulk-capacitor ripple-current rating", "warn"))
    a(ul(["<b>Trade-off:</b> a larger C extends hold-up and reduces the 100 Hz ripple that the LLC loop must reject, at the cost of size and inrush energy (½·C·V² ≈ 9.4 J at 323 V). The measured 39.5 ms hold-up shows that 180 µF leaves considerable margin; the value was not tuned to the 20 ms typical figure.",
          "<b>Voltage rating:</b> a 500 V-class capacitor, or a lower OVP ratio, was recommended to restore margin above the OVP-limited start-up peak; not applied (PFC frozen)."]))

    # ================================================================= 5 S2 control
    a('<h1 id="s5">5 Stage S2 – PFC Control (LT1248)</h1>')
    a('<h2 id="s5-1">5.1 Controller selection</h2>')
    a(table(["Option", "Suitability at 240 W", "LTspice model", "Decision"], [
        ["<b>CCM boost, average current mode</b>", "Industry default ≈ 150 W–1 kW; low peak current; PF &gt; 0.99 at low line", "LT1248 / LT1249 vendor models", "<b>Selected (LT1248)</b>"],
        ["CrM / transition-mode boost", "Borderline at 240 W and 88 VAC (peak current 2× average)", "LT8312", "Alternative, not used"],
        ["Interleaved / bridgeless / totem-pole", "Used for higher power or &gt; 95 % total efficiency", "No controller model", "Rejected"],
    ], cls="compact", widths=["27%", "36%", "18%", "19%"]))
    a("<p>The LT1248 model is encrypted. Its behaviour was characterised as a black box " + tag("CHAR") + " and the design uses the <b>measured</b> laws where they differ from the published equations:</p>")
    a(table(["Parameter", "Model measurement", "Published", "Design consequence"], [
        ["Oscillator", "99.4 kHz (15 kΩ, 1 nF); ramp 1.40–6.10 V", "f = 1.5/(R<sub>SET</sub>·C<sub>SET</sub>)", "Confirmed"],
        ["Multiplier", "I<sub>M</sub> = I<sub>AC</sub>·((V<sub>A</sub> − 1.45 V)/25 kΩ)² / (200 µA)²; clamp 248 µA", "Same law, 2 V offset", "Measured law used"],
        ["OVP threshold", "8.00–8.05 V", "≈ 1.05–1.07·V<sub>REF</sub>", "Bus OVP ≈ 427–430 V"],
        ["UVLO / ENABLE", "Not modelled / no effect", "16 V on / 10 V off class", "Start-up sequencing imposed by the bench"],
        ["Soft start vs V<sub>SENSE</sub>", "V<sub>SENSE</sub> held at V(SS) while SS &lt; V<sub>REF</sub>", "Not available", "Voltage-loop wind-up at start-up (§5.5)"],
    ], cls="compact", widths=["17%", "36%", "20%", "27%"]))
    a('<h2 id="s5-2">5.2 Control component summary</h2>')
    a(table(["Ref.", "Value", "Function", "Selection basis", "Validation"], [
        ["U1", "LT1248", "Average-current-mode PFC controller", "§5.1", val("sim")],
        ["Rset, Cset", "15 kΩ, 1 nF", "Oscillator 99.4 kHz; also sets I<sub>M(max)</sub> = 3.72 V/R<sub>SET</sub> = 248 µA", tag("CALC") + " " + tag("CHAR"), val("sim")],
        ["Riac", "1 MΩ", "Line-shape current into IAC; I<sub>AC,pk</sub> = 360 µA at 264 VAC", tag("CALC"), val("sim")],
        ["Ciac", "1 nF", "Capacitor on the IAC pin", "Not recorded " + tag("INF") + " noise filter", val("none")],
        ["Rmo, Risn", "3.0 kΩ each", "Multiplier output / current-sense resistors; equal values cancel bias offset", tag("CALC") + " (vendor example practice)", val("sim")],
        ["Rf, Cz, Cp", "22 kΩ, 1.5 nF, 150 pF", "Current-amplifier compensation", tag("CALC"), val("sim")],
        ["Rpa, Rpb, Cpk", "10 kΩ, 866 Ω, 1 nF", "Cycle-by-cycle peak-current limit (PKlim) and its filter", tag("CALC"), val("calc")],
        ["Rtop, Rbot", "1 MΩ, 19.1 kΩ", "Bus divider for the voltage loop → 400.1 V", tag("CALC"), val("sim")],
        ["Rin, Rz, Cf, Cpv", "20 kΩ, 37.4 kΩ, 1.5 µF, 150 nF", "Voltage-amplifier type 2 compensation", tag("CALC"), val("part")],
        ["Rovt, Rovb", "1 MΩ, 19.1 kΩ", "<b>Separate</b> OVP divider → trip ≈ 427 V", tag("SIM") + " design change", val("sim")],
        ["Css", "0.1 µF", "Soft start (≈ 65 ms)", "Reason for value not recorded", val("part")],
        ["Cref", "100 nF", "V<sub>REF</sub> decoupling", tag("ASM") + "; removed solver failures", val("sim")],
        ["Vcc, Cvcc", "18 V ideal, 1 µF", "Controller bias and decoupling (bias winding out of scope)", tag("ASM"), val("bench", "Ideal bias")],
        ["Ren", "100 kΩ", "ENABLE pull-up to V<sub>CC</sub> (pin has no effect in the model)", "Value not recorded", val("none")],
        ["Rg", "10 Ω", "Gate resistor: limits dv/dt and ringing (gate clamp 16 V)", tag("ASM"), val("none")],
    ], cls="compact", widths=["12%", "17%", "37%", "19%", "15%"]))
    a('<h2 id="s5-3">5.3 Current loop: multiplier, sensing, compensation and peak limit</h2>')
    a(eq(["Multiplier-limited average current: I<sub>M(max)</sub>·R<sub>MOUT</sub> / R<sub>s</sub> = 248 µA · 3 kΩ / 0.1 Ω = <b>7.4 A</b>",
          "Slope criterion: G<sub>CA</sub>(f<sub>sw</sub>) ≤ ramp slope / sensed down-slope = 4.70·10⁵ / 5.71·10⁴ = <b>8.2</b>;  R<sub>f</sub> = 22 kΩ gives G<sub>CA</sub> = 7.3",
          "f<sub>ci</sub> = V<sub>o</sub>·R<sub>s</sub>·G<sub>CA</sub> / (V<sub>ramp</sub>·2π·L) = <b>14.2 kHz</b>;  zero 1/(2πR<sub>f</sub>C<sub>z</sub>) = 4.8 kHz;  pole 1/(2πR<sub>f</sub>C<sub>p</sub>) = 48 kHz",
          "PKlim trip: I<sub>trip</sub> = V<sub>REF</sub>·R<sub>B</sub> / (R<sub>A</sub>·R<sub>s</sub>) = 7.5 · 866 / (10 k · 0.1) = <b>6.49 A</b> = 1.49 × the 88 VAC inductor peak"], "S2_design_calculations §3, §7"))
    a(ul(["<b>Validation:</b> the input current follows the line voltage with THD 2.9–6.2 % and PF 0.990–0.9995 over 88–264 VAC, with no non-physical samples " + tag("SIM") + ". No small-signal (FRA) measurement of the current loop was made; stability is shown in the time domain only.",
          "<b>Riac = 1 MΩ:</b> keeps I<sub>AC</sub> within the linear multiplier range (25–400 µA). The model&rsquo;s IAC pin sits at 2.0 V + 32 kΩ·I<sub>AC</sub>, so a small dead zone appears near each zero crossing; it contributes to the higher THD at 230/264 VAC.",
          "<b>Effect of the zero/pole placement:</b> a higher G<sub>CA</sub> would improve current tracking near the zero crossings but would violate the slope criterion (sub-harmonic oscillation)."]))
    a('<h2 id="s5-4">5.4 Bus divider and voltage loop</h2>')
    a(eq(["V<sub>bus</sub> = V<sub>REF</sub>·(1 + R<sub>top</sub>/R<sub>bot</sub>) = 7.5 · (1 + 1 MΩ / 19.1 kΩ) = <b>400.1 V</b>;  divider loss 0.16 W",
          "Type 2 network: zero 1/(2πR<sub>z</sub>C<sub>f</sub>) = 2.84 Hz;  pole ≈ 1/(2πR<sub>z</sub>C<sub>pv</sub>) = 28.4 Hz"], "S2_design_calculations §4, §8"))
    a(table(["Line", "Crossover [Hz]", "Phase margin", "V<sub>A</sub> ripple [mVp-p]", "dP<sub>in</sub>/dV<sub>A</sub> [W/V]"], [
        ["88 VAC / 90 %", "4.0", "47°", "34", "91"], ["115 VAC", "5.1", "52°", "38", "125"],
        ["230 VAC", "9.2", "56°", "54", "252"], ["264 VAC", "10.3", "56°", "54", "289"],
    ], cls="compact", numcols=(1, 2, 3, 4)))
    a("<p class='tcap'>" + tag("CALC") + " The loop gain scales with dP/dV<sub>A</sub>, which changes with line voltage because the LT1248 has <b>no line feed-forward</b>.</p>")
    a(ul(["<b>Why a 4–10 Hz crossover:</b> the voltage loop must stay well below 2·f<sub>line</sub> so the 100/120 Hz bus ripple does not modulate the current reference (3rd-harmonic distortion). A faster loop would improve transient recovery but raise THD.",
          "<b>Validation:</b> steady-state bus 398.1–400.2 V at all four lines " + tag("SIM") + " (±2 % criterion met). The large-signal behaviour is weaker: after a 125 → 250 W step at 115 VAC the bus dips to 329 V and is still 5 % low after 8 cycles " + tag("SIM") + ". This follows from the 4 Hz low-line crossover; it is an open item of the frozen PFC.",
          "<b>Hardware note:</b> R<sub>top</sub> would be 3 × 330 kΩ in series for voltage rating."]))
    a('<h2 id="s5-5">5.5 OVP divider and soft start</h2>')
    a(table(["Configuration", "Start-up bus peak (230 V)", "Start-up bus peak (115 V)", "Outcome"], [
        ["OVP on the shared voltage-loop divider tap (superseded)", "555.0 V", "504.5 V", "FAIL: 105 V above the 450 V capacitor rating"],
        ["<b>Separate OVP divider Rovt/Rovb (final)</b>", "<b>443.3 V</b>", "<b>442.3 V</b>", "Below 450 V (7 V margin); V<sub>DS,max</sub> 432 V"],
    ], cls="compact", hl_rows=(1,), widths=["38%", "18%", "18%", "26%"]))
    a(ul(["<b>Root cause of the superseded failure</b> " + tag("SIM") + ": the compensation current (≈ 0.17 mA into 1.65 µF) loaded the shared 18.7 kΩ divider and held the tap ≈ 3 V low, so the OVP comparator never saw the bus. A protection input should not depend on the dynamics of the loop it backs up.",
          "<b>Cost:</b> +0.16 W divider loss. The T01/T00 steady-state runs predate the change; their loss tables omit this 0.16 W.",
          "<b>Css = 0.1 µF – remaining issue:</b> the model holds V<sub>SENSE</sub> at V(SS) during the ≈ 65 ms soft start, so the voltage amplifier winds up to ≈ 10.4 V. After start-up the bus is held near 417–421 V by OVP cycling for an estimated 0.75 s instead of 400 V " + tag("SIM") + ". Whether the real LT1248 behaves the same cannot be checked (encrypted model) " + tag("CHAR") + "."]))
    a(table(["Proposed fix (not applied — PFC frozen)", "Expected effect", "Cost"], [
        ["C<sub>SS</sub> 0.1 µF → ≈ 10 nF", "V<sub>SENSE</sub> clamp acts for ≈ 6 ms instead of 65 ms", "One T02 re-run per line (≈ 6 min each)"],
        ["Anti-wind-up clamp on V<sub>AOUT</sub> at ≈ 7.5 V", "Limits wind-up just above the 6.9 V needed at 88 VAC", "As above"],
    ], cls="compact", widths=["40%", "38%", "22%"]))

    # ================================================================= 6 S3 power
    a('<h1 id="s6">6 Stage S3a – LLC Resonant Power Stage</h1>')
    a('<h2 id="s6-1">6.1 Topology decision</h2>')
    a(table(["Option", "Typical η, 240 W / 24 V", "LTspice controller model", "Assessment"], [
        ["<b>LLC half-bridge</b>", "95–97 % (diodes)", "None (behavioural controller)", "<b>Selected:</b> ZVS primary, soft secondary commutation, no output inductor, works best from a regulated bus"],
        ["Active-clamp forward", "92–95 %", "LT3752-1", "Documented fallback; output inductor makes 96–97 % stage efficiency harder"],
        ["Two-switch forward", "90–93 %", "None directly", "Hard to reconcile with 94 % total"],
        ["Phase-shift full bridge", "93–95 %", "LTC3722", "Rejected: four switches at 240 W"],
        ["Quasi-resonant flyback", "88–91 %", "LT3798 / LT8316", "Rejected: unsuitable for 10 A at this efficiency"],
    ], cls="compact", widths=["20%", "16%", "20%", "44%"]))
    a(box("The datasheet requires ≈ 94 % total efficiency " + tag("DS") + ". With the PFC stage at ≈ 97.4 %, the DC-DC stage needs ≈ 96.5 % " + tag("CALC") + ", which favours a soft-switching topology. The LLC is an <b>engineering choice of this project</b>, not a verified Mean Well topology.", "Decisive argument", "key"))
    a(F.fig(schem.llc_power(), "Simplified schematic of the LLC power stage (functional representation; parasitic resistances, measurement termination Cm1/Cm2, feedback and protection circuits omitted).", "Simulation/S4_System/s4_0_smoke.net; Simulation/Schematics/SDR240_full_system.asc, boxes 4–6"))
    a('<h2 id="s6-2">6.2 Component summary</h2>')
    a(table(["Ref.", "Component", "Final value / model", "Function", "Selection basis", "Validation"], [
        ["QH, Q2", "IPB65R420CFD (Infineon)", "650 V, 0.42 Ω (model 0.378 Ω)", "Half-bridge switches", tag("CHAR") + " lowest Q<sub>oss</sub>", val("sim")],
        ["BGH, BGL, RGH, RGL", "Behavioural gate drivers", "12 V, 50 % duty, 250 ns dead time; 5 Ω", "Gate drive from the VCO phase", tag("ASM") + "; 5 Ω not recorded", val("sim")],
        ["Cr", "Polypropylene film", "39 nF, ESR 10 mΩ, ≥ 630 V DC", "Resonant capacitor", tag("CALC") + " nearest E12", val("sim")],
        ["Lr", "Resonant inductor", "65 µH, R<sub>ser</sub> 50 mΩ, R<sub>par</sub> 1 MΩ", "Series resonance, f<sub>r</sub> = 100 kHz", tag("CALC"), val("sim")],
        ["Lp, Ls1, Ls2, KT", "Transformer (coupled inductors)", "L<sub>m</sub> 320 µH (R 0.15 Ω); 2 × 5 µH (R 3 mΩ); k = 0.999", "Isolation, n = 8 (32 : 4 + 4), magnetising inductance", tag("CALC") + " " + tag("ASM"), val("sim")],
        ["DR1, DR2", "RB238NS100 (Rohm)", "100 V Schottky, I<sub>F(AV)</sub> 40 A (model)", "Centre-tapped rectifier", tag("CALC") + " voltage stress", val("sim")],
        ["Co1", "Low-ESR electrolytic bank", "3000 µF (3 × 1000 µF / 35 V), ESR 7 mΩ", "First output filter capacitor", tag("CALC") + " ripple current", val("sim")],
        ["Lf, Cfo", "Post filter", "1 µH (DCR 2 mΩ); 470 µF (ESR 30 mΩ)", "Attenuates switching ripple", tag("CALC"), val("sim")],
        ["Rsh", "Current shunt", "3 mΩ (≈ 0.3 W at 10 A)", "Output current sensing (CC, overload)", tag("CALC") + " 46.5 mV at 15.5 A", val("sim")],
        ["Riso", "Resistor", "10 MΩ", "DC reference of the isolated SGND to node 0", "Not recorded " + tag("INF"), val("none")],
    ], cls="compact", widths=["12%", "17%", "22%", "19%", "16%", "14%"]))
    a('<h2 id="s6-3">6.3 Turns ratio n = 8</h2>')
    a(eq(["Rectifier drop at 10 A: each diode carries a half-sine of peak (π/2)·I<sub>o</sub> = 15.7 A → V<sub>F,eff</sub> = 0.673 V (integrated over the model I–V curve " + tag("CHAR") + ")",
          "V<sub>o</sub>' = V<sub>o</sub> + V<sub>F,eff</sub> + I·R drops = <b>24.76 V</b>",
          "Resonance at 400 V would need n = (V<sub>bus</sub>/2) / V<sub>o</sub>' = 200 / 24.76 = 8.08  →  <b>n = 8</b> chosen",
          "Nominal gain M = n·V<sub>o</sub>' / (V<sub>bus</sub>/2) = 8 · 24.76 / 200 = <b>0.990</b>"], "S3_design_calculations §1"))
    a("<p><b>Why round down:</b> M = 0.990 puts the nominal point just <b>above</b> resonance, in the inductive (ZVS) region. Rounding up (n = 8.25) would place it below resonance and consume gain margin that the 300 V hold-up point needs.</p>")
    a('<h2 id="s6-4">6.4 Gain requirements and choice of L<sub>n</sub> and Q</h2>')
    a(table(["Point", "Condition", "M<sub>req</sub>", "Load Q/Q<sub>full</sub>", "Why it matters"], [
        ["P1", "400 V, 24 V / 10 A", "0.990", "1.00", "Efficiency point; sets n"],
        ["P2", "300 V, 24 V / 10 A", "<b>1.321</b>", "1.00", "Highest gain at rated load (end of hold-up)"],
        ["P3", "380 V, 28 V / 8.57 A", "1.210", "0.74", "Maximum adjusted output at rated power"],
        ["P4", "380 V, 24 V / 15 A", "1.047", "1.49", "Datasheet peak load (no shutdown)"],
        ["P5", "380 V, 24 V / 16 A", "1.048", "<b>1.59</b>", "Current limit: gain must still exist — <b>binding point</b>"],
        ["P6 / P7", "412 / 443 V, no load", "0.947 / 0.881", "0", "Lowest gain; regulation at no load"],
    ], cls="compact", widths=["8%", "22%", "13%", "15%", "42%"]))
    a("<p>For L<sub>n</sub> = 3…8 the largest full-load Q was found at which the FHA peak gain reaches ≥ 1.10 × M<sub>req</sub> at every loaded point " + tag("CALC") + ":</p>")
    a(table(["L<sub>n</sub>", "Q used", "L<sub>r</sub> [µH]", "C<sub>r</sub> [nF]", "L<sub>m</sub> [µH]", "f at P2 [kHz]", "I<sub>m,pk</sub> at P1 [A]", "M<sub>∞</sub>", "Comment"], [
        ["3", "0.441", "90", "28.1", "270", "72.6", "1.80", "0.750", "Largest magnetising current"],
        ["4", "0.356", "73", "34.9", "291", "67.5", "1.67", "0.800", ""],
        ["<b>5</b>", "<b>0.306</b>", "<b>63</b>", "<b>40.5</b>", "<b>313</b>", "<b>63.2</b>", "<b>1.54</b>", "<b>0.833</b>", "<b>Selected</b>"],
        ["6", "0.270", "55", "45.9", "331", "59.7", "1.45", "0.857", ""],
        ["7", "0.243", "50", "51.0", "348", "56.8", "1.38", "0.875", "Widest frequency range"],
        ["8", "0.225", "46", "55.1", "368", "54.1", "1.29", "0.889", "Too little no-load margin (P7)"],
    ], cls="compact", numcols=(1, 2, 3, 4, 5, 6, 7), hl_rows=(2,)))
    a(ul(["<b>Key finding:</b> the 16 A current-limit point P5 (not the hold-up point) limits Q for every L<sub>n</sub>, and L<sub>m</sub> comes out at 270–370 µH regardless of L<sub>n</sub>. The gain requirement fixes L<sub>m</sub>; L<sub>n</sub> only redistributes L<sub>r</sub> and C<sub>r</sub>.",
          "<b>Consequence:</b> the magnetising current at the nominal point is 1.3–1.8 A, about 6× what ZVS requires. This circulating current is the price of the hold-up and current-limit gain; it raises primary conduction loss (≈ 1.0 W at 27 °C vs 0.8 W budgeted).",
          "<b>L<sub>n</sub> = 5:</b> L<sub>n</sub> ≤ 4 has the largest circulating current; L<sub>n</sub> ≥ 7 has the widest frequency range; L<sub>n</sub> = 8 fails the no-load gain at the 443 V start-up peak. Q is taken at 90 % of its limit for margin."]))
    a('<h2 id="s6-5">6.5 Resonant tank values</h2>')
    a(eq(["R<sub>ac</sub> = 8·n²·R / π² = 8 · 64 · 2.476 Ω / π² = <b>128.4 Ω</b>;  Z<sub>0</sub> = Q·R<sub>ac</sub> = 39.3 Ω",
          "C<sub>r</sub> = 1 / (2π·f<sub>r</sub>·Z<sub>0</sub>) = 40.5 nF → <b>39 nF</b> (E12)",
          "L<sub>r</sub> = 1 / ((2π·f<sub>r</sub>)²·C<sub>r</sub>) = 64.9 µH → <b>65 µH</b>;  f<sub>r</sub> = 1 / (2π√(L<sub>r</sub>C<sub>r</sub>)) = <b>100.0 kHz</b>",
          "L<sub>m</sub> = L<sub>n</sub>·L<sub>r</sub> = 325 µH → <b>320 µH</b>;  as built L<sub>n</sub> = 4.92, Q<sub>full</sub> = 0.318;  second resonance f<sub>p</sub> = 41.1 kHz"], "S3_design_calculations §4"))
    a(F.fig(gain_chart(), "Open-loop gain of the as-built tank: measured (S3a sweep, 400 V bus, 2.4 Ω) against the FHA prediction. Agreement is within ±1.2 % from 85 to 110 kHz. Below resonance the real gain is higher than FHA (conservative direction for the hold-up margin); above resonance it is lower.", "Results/Tables/S3a_results.md (case c1); log Results/Logs/S3_T04_GainSweep_c1_20261203-1626.log"))
    a(table(["Quantity", "Calculated (FHA)", "Simulated", "Comment"], [
        ["f<sub>sw</sub> for 24 V at P1 (400 V, 10 A)", "102.4 kHz", "<b>101.0 kHz</b>", "Inductive region, ZVS"],
        ["f<sub>sw</sub> for 24 V at P2 (300 V, 10 A)", "63.2 kHz", "<b>67.5 kHz</b>", "Real boost gain higher than FHA; ≥ 15 % measured margin"],
        ["V<sub>Cr</sub> peak at P1", "292 V", "300 V", "48 % of a 630 V capacitor"],
        ["I<sub>Lr,rms</sub> at P1", "1.64 A", "1.72 A", "+5 %"],
        ["Diode reverse voltage at 24 V", "49 V", "49.3 V", "100 V diode"],
        ["Stage efficiency at P1 (corrected)", "95.5 % budget", "<b>96.3 %</b>", "Excludes core loss (≈ 1.3 W) and gate drive"],
    ], cls="compact", widths=["34%", "18%", "16%", "32%"]))
    a(ul(["<b>Increasing C<sub>r</sub></b> (lower Z<sub>0</sub>) raises the peak gain available at heavy load but widens the frequency range and raises circulating current; <b>decreasing</b> it raises V<sub>Cr</sub> stress and reduces the current-limit gain margin.",
          "<b>Unverified points:</b> P3 (28 V at 240 W), P4 (15 A) and P5 (16 A) were not run open loop; P4 and the CC region were later exercised in closed loop (S3c: 15 A at 23.97–23.99 V; CC 15.48 A)."]))
    a('<h2 id="s6-6">6.6 Primary switches QH/Q2, dead time and gate drive</h2>')
    a(table(["Candidate", "Q<sub>oss</sub>(400 V) " + tag("CHAR"), "E<sub>oss</sub>(400 V)", "R<sub>ds(on)</sub>", "Current to swing node in 250 ns", "Decision"], [
        ["<b>IPB65R420CFD</b>", "<b>25.9 nC</b>", "2.62 µJ", "0.378 Ω", "<b>0.24 A</b>", "<b>Selected</b> (fast-body-diode CFD series for resonant converters " + tag("EXT") + ")"],
        ["SPA11N60C3", "34.3 nC", "4.72 µJ", "0.34 Ω", "0.31 A", "Acceptable alternative (+32 % Q<sub>oss</sub>)"],
        ["R6020PNJ", "114.5 nC", "10.40 µJ", "0.19 Ω", "0.95 A", "Rejected: 4.4× the Q<sub>oss</sub>"],
    ], cls="compact", hl_rows=(0,), widths=["17%", "13%", "11%", "10%", "17%", "32%"]))
    a(eq(["Q<sub>sw</sub> = 2·Q<sub>oss</sub>(V<sub>bus</sub>) + C<sub>tx</sub>·V<sub>bus</sub> = 60 nC;  t<sub>swing</sub> = Q<sub>sw</sub> / I<sub>m,pk</sub> = 24–46 ns at P1–P6  (≪ 250 ns dead time)"], "S3_design_calculations §7"))
    a(ul(["<b>Validation:</b> ZVS observed at all 51 points of the open-loop sweep: the incoming switch&rsquo;s V<sub>DS</sub> is −0.5 to −0.7 V when its gate reaches 5 V. Measured node swing 21–61 ns; dead-time margin 158–212 ns " + tag("SIM") + ".",
          "<b>Dead time 250 ns:</b> kept at the approved value; a shorter dead time is possible, and the extra body-diode conduction costs &lt; 0.1 W " + tag("CALC") + ".",
          "<b>Voltage stress:</b> 443 V start-up bus peak on a 650 V device = 68 % of rating.",
          "<b>Gate drive:</b> ideal behavioural 12 V sources with 5 Ω series resistors and 5 ns edge-time control. The 12 V amplitude and 5 Ω value are not separately justified in the project files " + tag("ASM") + ".",
          "<b>Model limitation:</b> neither 600 V VDMOS model includes body-diode reverse recovery, so hard-commutation events (start-up, short circuit) look more benign than in hardware."]))
    a('<h2 id="s6-7">6.7 Transformer model</h2>')
    a(ul(["<b>L<sub>p</sub> = 320 µH</b> is the magnetising inductance L<sub>m</sub>; <b>L<sub>s1</sub> = L<sub>s2</sub> = L<sub>m</sub>/n² = 5 µH</b> gives n = √(320/5) = 8.",
          "<b>k = 0.999</b> " + tag("ASM") + ": leakage ≈ 2(1 − k)·L<sub>p</sub> ≈ 0.6 µH adds ≈ 1 % to L<sub>r</sub>. A discrete L<sub>r</sub> is used, so the design does not rely on leakage.",
          "<b>Winding resistances</b> (0.15 Ω primary, 3 mΩ per secondary half) are estimates; the doc 07 loss budget used 3 mΩ per secondary " + tag("ASM") + ". The primary value is not separately justified.",
          "<b>Not modelled:</b> core loss (≈ 1.3 W " + tag("ASM") + ", added afterwards as an estimate), saturation, winding capacitance and AC resistance."]))
    a('<h2 id="s6-8">6.8 Output rectifiers DR1/DR2</h2>')
    a(table(["Quantity", "Value", "Basis"], [
        ["Reverse voltage, centre tap 2·(V<sub>o</sub> + V<sub>F</sub>)", "49 V (24 V); 57 V (28 V); 67 V (33 V OVP maximum)", tag("CALC")],
        ["Rating selected", "<b>100 V</b>: 60 V parts excluded (no margin for ringing at 28–33 V)", "Doc 07 §4"],
        ["Average / peak current at 10 A", "5.0 A / 15.7 A per diode", tag("CALC")],
        ["Average / peak current at 16 A", "8.0 A / 25.1 A per diode (model I<sub>F(AV)</sub> 40 A)", tag("CALC")],
        ["Diode loss at 10 A (both)", "<b>6.73 W</b> — the largest single loss of the converter", tag("CHAR") + " I–V integration, 27 °C"],
    ], cls="compact", widths=["38%", "42%", "20%"]))
    a(table(["Rectifier option", "Loss at 10 A", "Efficiency forecast", "Status"], [
        ["<b>Schottky (RB238NS100)</b>", "6.0–6.7 W", "≈ 92.4 % system " + tag("CALC"), "<b>Implemented</b> — simpler, robust, easy to explain"],
        ["Synchronous rectification (2 × BSC082N10LS)", "1.4–1.9 W", "≈ 94.0 % system " + tag("CALC"), "Planned as stage S3d; <b>not built</b> (no new features after the S3c freeze)"],
    ], cls="compact", widths=["30%", "15%", "22%", "33%"]))
    a("<p>At 24 V output a ≈ 0.6 V diode drop is ≈ 2.4 % of the output voltage. This loss cannot be removed by choosing another Schottky diode; it is the main reason the calculated system efficiency (93.7 %) falls short of the 94 % typical figure.</p>")
    a('<h2 id="s6-9">6.9 Output filter Co1, Lf, Cfo and shunt Rsh</h2>')
    a(eq(["Capacitor ripple current at 10 A: I<sub>o</sub>·√(π²/8 − 1) = <b>4.83 A RMS</b> → 3 parts of ≈ 1.6 A RMS each",
          "Ripple on Co1 alone (ESR-dominated, 2·f<sub>sw</sub>): (π/2)·I<sub>o</sub>·ESR ≈ 110 mVp-p → above the 50 mV limit, a second stage is needed",
          "Post-filter attenuation at 2·f<sub>r</sub>: ESR<sub>Cfo</sub> / (ω·L<sub>f</sub>) = 0.024 → switching ripple ≈ <b>2.6 mVp-p</b>;  resonance 1/(2π√(L<sub>f</sub>C<sub>fo</sub>)) = <b>7.3 kHz</b>"], "S3_design_calculations §8"))
    a(ul(["<b>Validation:</b> switching ripple 2.5 mVp-p at P1 (open loop) " + tag("SIM") + "; 0.6–3.3 mV residue in closed loop. The dominant output ripple is the 100 Hz component, which the feedback loop must reject (§7).",
          "<b>7.3 kHz post-filter resonance:</b> kept out of the control loop by sensing at OUT1, ahead of L<sub>f</sub>. The price is a 20 mV DC drop at 10 A (0.08 %), well inside the ±1 % load-regulation limit."]))

    # ================================================================= 7 S3b control
    a('<h1 id="s7">7 Stage S3b – LLC Control and Feedback</h1>')
    a(F.fig(svg_feedback_chain(), "Simplified signal flow of the output-voltage loop (functional representation of the frozen S3b circuit).", "Simulation/Schematics/S3b_LLC_feedback_frozen.asc; Simulation/S3_LLC/S3b/S3b_adopted_reference.net"))
    a('<h2 id="s7-1">7.1 Component summary</h2>')
    a(table(["Ref.", "Value / model", "Function", "Selection basis", "Validation"], [
        ["Rup", "86 kΩ (84.5 kΩ + VR 1.5 kΩ)", "Upper feedback divider; VR adjusts 24–28 V", tag("CALC") + " V<sub>o</sub> = 2.5·(1 + R<sub>up</sub>/R<sub>low</sub>)", val("sim")],
        ["Rlow", "10 kΩ", "Lower divider", tag("CALC"), val("sim")],
        ["X2", "LT1431 (shunt mode)", "2.500 V reference and error amplifier (TL431 class)", tag("CHAR") + " regulates from ≥ 1 mA", val("sim")],
        ["Rzl, Czl, Cpl", "120 kΩ, <b>3.3 nF</b>, 22 pF", "Integrator, zero 402 Hz, HF pole 60 kHz (cathode–REF)", tag("CALC") + " + " + tag("SIM") + " re-check", val("part")],
        ["Rlead, Clead", "10 kΩ, 220 pF", "Lead network across R<sub>up</sub>: zero 7.5 kHz, pole 72 kHz", tag("CALC"), val("sim")],
        ["Vbias, Rled, Rb", "12 V, 2.7 kΩ, 1 kΩ", "LED supply from a separate bias; R<sub>B</sub> keeps LT1431 ≥ 1.1 mA", tag("CALC") + " " + tag("ASM"), val("sim")],
        ["X1", "PC817 (Igain 1.5 m, B rank)", "Optocoupler across the isolation barrier", tag("CHAR") + " CTR 122–167 %", val("part")],
        ["VRT, Rfmin", "2 V, 3.64 kΩ", "RT pin bias; sets f<sub>min</sub> = 55 kHz", tag("CALC"), val("sim")],
        ["BF, Bphi, Cphi, Rphi", "1·10⁸ Hz/A; clamp 55–200 kHz", "Behavioural VCO and phase integrator", tag("ASM") + " " + tag("SIM"), val("sim")],
        ["BBN, RBS, CBS", "210 / 190 kHz; 1 kΩ, 1 nF", "Burst mode (±5 % around f<sub>max</sub>); state filter", tag("ASM"), val("part")],
        ["Cssl, Dss, Rss", "0.33 µF, 1N4148, 1 MΩ", "Output soft start; reset to SGND", tag("CALC"), val("part")],
        ["Rnc, Rnt, Rnm", "1 GΩ each", "Tie-offs of unused LT1431 pins", "Not recorded " + tag("INF"), val("none")],
        ["Vinj", "0 V", "Loop-injection point for FRA (inactive)", tag("BENCH"), val("bench")],
    ], cls="compact", widths=["14%", "21%", "32%", "19%", "14%"]))
    a('<h2 id="s7-2">7.2 Feedback divider and sense point</h2>')
    a(eq(["V<sub>o</sub> = V<sub>ref</sub>·(1 + R<sub>up</sub>/R<sub>low</sub>) = 2.500 · (1 + 86 k / 10 k) = <b>24.0 V</b>",
          "Adjust range with VR 0–20 kΩ: <b>23.6–28.6 V</b> (covers the 24–28 V datasheet range)"], "S3b_loop_design §2"))
    a("<p>Validation: 23.998 V at 10 A (frozen design) and 28.004 V at 8.56 A (pre-final C<sub>z</sub> 4.7 nF; C<sub>z</sub> does not change the DC set-point, but the 28 V point was not re-run with 3.3 nF) " + tag("SIM") + ".</p>")
    a('<h2 id="s7-3">7.3 Primary behavioural controller</h2>')
    a(ul(["<b>No vendor LLC controller model is available</b> in the LTspice library. The VCO, dead time, burst and soft start are behavioural, following the functions of commercial LLC controllers " + tag("ASM") + ".",
          "<b>VCO law:</b> f = 1·10⁸ Hz/A × I<sub>RT</sub>, with the RT pin held at 2.0 V. R<sub>fmin</sub> = 3.64 kΩ draws 0.55 mA → <b>f<sub>min</sub> = 55 kHz</b>; the opto collector adds current to raise f. Clamp <b>f<sub>max</sub> = 200 kHz</b>.",
          "<b>Range basis:</b> FHA needs ≈ 63 kHz (P2) to 173 kHz (P7); measured: 67.5 kHz at P2. 55–200 kHz covers both with margin.",
          "<b>Burst mode:</b> switching stops when the loop demands &gt; 210 kHz and restarts below 190 kHz. It handles no load at the 443 V start-up bus peak, where the open-loop gain floor at 200 kHz (≈ 0.91) exceeds the 0.881 required " + tag("SIM") + ".",
          "<b>Primary soft start:</b> the frequency floor starts at f<sub>max</sub> and decays with τ ≈ 5 ms; the same mechanism (PSS node) is reused for restart after a protection shutdown."]))
    a(box("The burst logic has no burst-frequency or packet control. At no load it produces 69.1 mVp-p output ripple, above the 50 mV limit (open issue O-S3b-1). Its parameters are not derived from any datasheet, so this result is not representative of a real controller. After bursts in a short circuit it also allows hard switching (V<sub>DS</sub> at turn-on up to 258 V, O-S3c-3).", "Limitation: behavioural burst mode", "warn"))
    a('<h2 id="s7-4">7.4 Compensator: type and values</h2>')
    a("<p>The compensator was designed against a <b>measured</b> control-to-output plant (30 characterisation runs, 0 warnings). The plant&rsquo;s dominant pole moves by almost two decades with load, and its DC gain changes 3.6× with bus voltage " + tag("CHAR") + ":</p>")
    a(table(["Operating point", "Plant gain at 100 Hz", "Dominant pole"], [
        ["400 V, 10 A", "0.106 V/kHz", "1.8 kHz (+2.2 kHz)"], ["400 V, 1 A", "0.081 V/kHz", "153 Hz"],
        ["300 V, 10 A", "0.384 V/kHz", "401 Hz"], ["400 V, 0.1 A", "0.018 V/kHz", "<b>22 Hz</b>"],
    ], cls="compact", widths=["40%", "30%", "30%"]))
    a(eq(["Open-loop 100 Hz output ripple: (V<sub>o</sub>'/V<sub>bus</sub>)·ΔV<sub>bus</sub> = 0.062 · 19.1 Vp-p = <b>1.18 Vp-p</b>",
          "Required: |1 + L(100 Hz)| ≥ 1182 / (50 − 3) ≈ 25  →  <b>≈ 28 dB</b> of loop gain at 100 Hz"], "Doc 10 §7.3"))
    a(table(["Structure / option", "Zeros", "|1+L(100 Hz)|", "PM at 0.1 A", "230 V ripple [Calc]", "Decision"], [
        ["Type II, best (PM ≥ 45° everywhere)", "106 Hz", "11.8 dB", "51°", "303 mVp-p", "Rejected"],
        ["Type III, option A (PM ≥ 50°)", "207 Hz, 6.8 kHz", "26.4 dB", "55°", "57 mVp-p", "Rejected (ripple)"],
        ["<b>Type III, option B (PM ≥ 45°)</b>", "282 Hz, 6.8 kHz", "28.8 dB", "47°", "43 mVp-p", "<b>Selected</b>"],
        ["Type III, option C (PM ≥ 30° at 0.1 A)", "789 Hz, 6.8 kHz", "37.0 dB", "32°", "17 mVp-p", "Rejected (light-load PM)"],
    ], cls="compact", hl_rows=(2,), widths=["30%", "15%", "13%", "11%", "15%", "16%"]))
    a("<p class='tcap'>" + tag("CALC") + " Results/Tables/S3b_loop_options.md. A single type II zero cannot provide phase lead near the 1.8–2.2 kHz full-load double pole and stay low enough for the 22–153 Hz light-load poles; the type III lead zero (7.5 kHz) allows a 7 kHz crossover.</p>")
    a(eq(["Integrator zero: 1/(2π·R<sub>z</sub>·C<sub>z</sub>) = 1/(2π · 120 kΩ · 3.3 nF) = <b>402 Hz</b>;  HF pole 1/(2π·120 kΩ·22 pF) = 60 kHz",
          "Lead network: zero 1/(2π·(R<sub>up</sub> + R<sub>lead</sub>)·C<sub>lead</sub>) = 7.5 kHz;  pole 1/(2π·R<sub>lead</sub>·C<sub>lead</sub>) = 72 kHz"]))
    a('<h2 id="s7-5">7.5 C<sub>z</sub> = 3.3 nF versus 4.7 nF</h2>')
    a(table(["Criterion", "C<sub>z</sub> = 4.7 nF", "C<sub>z</sub> = 3.3 nF (final)", "Requirement"], [
        ["Ripple at 10 / 5 / 1 A [mVp-p]", "53.0 / 55.8 / 59.2 ✗", "<b>39.3 / 40.8 / 43.6</b> ✓", "≤ 50 mVp-p"],
        ["Ripple at no load (burst)", "68.9 ✗", "69.1 ✗", "≤ 50 mVp-p"],
        ["Gain at 100 Hz (10 A)", "27.1 dB", "29.8 dB", "≈ 28 dB"],
        ["Crossover / PM, 10 A (model)", "5.63 kHz / 86°", "5.62 kHz / 84°", "PM ≥ 45°"],
        ["PM with assumed 10 kHz opto pole, 10 A", "56°", "55°", "PM ≥ 45°"],
        ["Crossover / PM, 1 A (model)", "1.11 kHz / 95°", "1.13 kHz / 89°", "PM ≥ 45°"],
        ["Crossover / PM, 0.1 A", "not measured (design 48°)", "<b>183 Hz / 39°</b> ✗", "PM ≥ 45°"],
    ], cls="compact", widths=["32%", "22%", "26%", "20%"]))
    a("<p class='tcap'>" + tag("SIM") + " Results/Tables/S3b_results.md (T08 and T11, both values). Bus: 400 V + 19.1 Vp-p 100 Hz (T08); pure DC (T11).</p>")
    a(ul(["<b>Mechanism:</b> below the zero the gain rises as 1/C<sub>z</sub>; above it the gain is set by R<sub>z</sub>, so the crossover and the high-frequency plateau stay put. Reducing C<sub>z</sub> by 30 % adds ≈ 2.8 dB at 100 Hz.",
          "<b>Accepted deviation D-S3b-1:</b> PM 39° at 0.1 A (criterion 45°). The loop is stable but less damped at light load; closed-loop peaking ≈ +3.5 dB near 180 Hz " + tag("CALC") + ". A light-load load step was not simulated.",
          "<b>Not re-verified with 3.3 nF:</b> 28 V adjust, load step (±0.7 %) and start-up rise (59.4 ms) were simulated with 4.7 nF only. They depend on the crossover region and C<sub>ss</sub>, which C<sub>z</sub> does not move; their validity for 3.3 nF is an engineering inference " + tag("INF") + "."]))
    a('<h2 id="s7-6">7.6 Optocoupler path, bias and soft start</h2>')
    a(table(["Condition", "f<sub>sw</sub>", "Opto I<sub>C</sub>", "LED I<sub>F</sub>", "V<sub>cathode</sub>", "LT1431 current"], [
        ["f<sub>min</sub> (no opto current)", "55.0 kHz", "0 mA", "0 mA", "7.93 V", "1.10 mA"],
        ["P1 nominal", "101.0 kHz", "0.46 mA", "0.41 mA", "6.83 V", "1.51 mA"],
        ["f<sub>max</sub> (burst threshold)", "200.0 kHz", "1.45 mA", "1.00 mA", "5.23 V", "2.10 mA"],
    ], cls="compact", numcols=(1, 2, 3, 4, 5)))
    a("<p class='tcap'>" + tag("CALC") + " DC operating points of the feedback chain (S3b_loop_design §5): the cathode stays between 4.3 and 7.9 V and the LT1431 current ≥ 1.1 mA in every state.</p>")
    a(ul(["<b>Separate 12 V LED bias</b> " + tag("ASM") + ": removes the &ldquo;fast lane&rdquo; gain path through the LED, so the compensator alone shapes the loop. In hardware this would be an auxiliary winding plus regulator.",
          "<b>PC817 model limitation:</b> the model has no pole below 100 kHz and a fixed CTR. A 10 kHz opto pole was assumed in the design as deliberate margin; CTR spread (1.55–1.96 incremental) was not simulated. Gain margin above 20 kHz was not measured.",
          "<b>Soft start:</b> C<sub>ss</sub> charges through D<sub>ss</sub> into REF and holds it at 2.5 V while V<sub>o</sub> rises: τ = R<sub>up</sub>·C<sub>ss</sub> = 28.4 ms → 10–90 % rise ≈ 62 ms " + tag("CALC") + " (datasheet 60 ms typ.). Simulated: <b>59.4 ms</b>, no overshoot (C<sub>z</sub> 4.7 nF) " + tag("SIM") + ". Charging current ≈ 3 A on top of the load.",
          "<b>Rss placement:</b> 1 MΩ from the C<sub>ss</sub>/D<sub>ss</sub> junction to SGND resets C<sub>ss</sub> after shutdown. Placed across C<sub>ss</sub> (original design text) it would forward-bias D<sub>ss</sub> and cause ≈ 1.9 V output error."]))

    # ================================================================= 8 S3c
    a('<h1 id="s8">8 Stage S3c – Output Protection Circuits</h1>')
    a(F.fig(svg_protection_logic(), "Protection architecture (simplified functional representation). Sensing uses real circuit nodes; flags, timers and the shutdown latch are behavioural logic in <code>S3c_prot.sub</code>.", "Simulation/S3_LLC/S3c/S3c_prot.sub (sha256 0f38cd9c…); Simulation/Schematics/S3c_LLC_protection_frozen.asc"))
    a('<h2 id="s8-1">8.1 Protection thresholds and timing</h2>')
    a(table(["Function", "Final setting", "Datasheet requirement", "Basis", "Validation"], [
        ["CC limit (secondary loop)", "<b>15.5 A</b> (46.5 mV on 3 mΩ)", "&gt; 150 %: constant current", tag("ASM") + " centre of 15–16 A", val("sim", "Simulated: 15.48 A")],
        ["Fast primary OCP", "|I<sub>Lr</sub>| &gt; <b>5.5 A</b> → f floor, τ 0.5 ms", "Not specified", tag("ASM"), val("sim")],
        ["Overload flag", "<b>11.0 A</b> on / 10.5 A off, 1 ms filter", "110–150 % → shutdown after &gt; 3 s", tag("DS") + " " + tag("ASM"), val("sim")],
        ["Overload timer", "<b>3.0 s</b>", "&gt; 3 s", tag("DS"), val("sim", "Simulated: 3.0000 s")],
        ["CC timer", "<b>2.0 s</b>", "May shut down after 2 s", tag("DS"), val("sim", "Simulated: 2.0000 s")],
        ["Timer reset hold (D3a)", "50 ms of continuous flag absence", "—", tag("ASM"), val("sim")],
        ["CC flag qualifier (F2)", "&gt; 20 µA for 100 µs; release &lt; 10 µA", "—", tag("ASM"), val("sim")],
        ["Auto-restart off-time", "<b>1.0 s</b>, then normal soft starts", "Auto-recovery (time not specified)", tag("NS") + " " + tag("ASM"), val("sim")],
        ["OVP", "<b>31.0 V</b> (114 kΩ / 10 kΩ → 2.5 V)", "29–33 V, shut down, auto-recovery", tag("DS") + " centre", val("part", "No-load only")],
        ["DC OK", "Open &lt; 0.90, close &gt; 0.92 of 24 V", "Threshold not specified", tag("NS") + " " + tag("ASM"), val("part")],
    ], cls="compact", widths=["19%", "24%", "21%", "17%", "19%"]))
    a('<h2 id="s8-2">8.2 Constant-current loop</h2>')
    a(table(["Ref.", "Value", "Function"], [
        ["Vccr", "46.5 mV", "CC reference = 15.5 A × 3 mΩ"],
        ["Rccin", "10 kΩ", "Input resistor from the shunt node RTNS"],
        ["Rccf, Cccf", "390 kΩ, 390 pF", "PI compensation of the CC amplifier"],
        ["Bccop, Rccop, Cccop", "g<sub>m</sub> 1 mS, 100 MΩ, 160 pF", "Behavioural op-amp: A<sub>0</sub> = g<sub>m</sub>·R = 10⁵; GBW = g<sub>m</sub>/(2πC) ≈ 1 MHz"],
        ["Dcl1, Dcl2, Vccl, Bcch", "Ideal diodes; 0.2 V; V(K) + 0.3 V", "Output clamps: lower 0.2 V; upper tracks the LT1431 cathode (fix F1)"],
        ["Bccout, Dcc", "Buffer; 1N4148", "Diode-OR onto the LT1431 cathode: above the limit the CC loop takes over the LED current"],
        ["Bccin", "V = I(Dcc)", "Converts the OR-diode current into the CC-flag input"],
    ], cls="compact", widths=["24%", "26%", "50%"]))
    a(ul(["<b>Why a secondary current loop</b> (decision D1): it gives a true constant-current characteristic with output-voltage foldback, independent of bus voltage. The alternative, primary-only frequency push-up, is simpler but its CC level is imprecise and bus-dependent.",
          "<b>Validation:</b> 15.48 A at 18.62 V (1.2 Ω) and 15.48 A at 0.20 V (10 mΩ short); band 15.41–15.61 A on the load ramp " + tag("SIM") + ". Onset overshoot 16.18 A instantaneous for ≈ 1 ms (≈ 15.8 A 1 ms-averaged), O-S3c-4; tuning R<sub>ccf</sub>/C<sub>ccf</sub> was not done.",
          "<b>F1 (fixed 9 V clamp → tracking clamp):</b> the fixed clamp sat below the cathode level during start-up and faults; the integrator wound up (CC took over late at 16.73 A) and produced false CC flags.",
          "<b>Peak load 15 A (R4):</b> the CC loop stays inactive (OR-diode current ≤ 1.9 µA against the 20 µA flag level) and V<sub>out</sub> stays at 23.97–23.99 V."]))
    a('<h2 id="s8-3">8.3 Fast primary over-current protection</h2>')
    a(ul(["<b>Implementation:</b> Boch charges OCH (Coch 1 µF) when |I<sub>Lr</sub>| &gt; 5.5 A; OCH decays through Roch 500 Ω (τ = 0.5 ms). The VCO floor becomes 55 + 145·V(OCH) kHz, pushing the frequency up and the tank gain down.",
          "<b>Why needed:</b> a short applied near resonance (≈ 101 kHz) is limited only by resistance until the 5.6 kHz voltage loop reacts (≈ 0.1 ms) " + tag("CALC") + ". A dead short cannot be held by frequency alone: at 200 kHz the tank still delivers ≈ 21 A average " + tag("CALC") + ", so burst and the 2 s CC timer are also required.",
          "<b>Threshold 5.5 A:</b> clears the steady-state tank peak at nominal load (2.50 A, last 10 ms of the regression run) and 3.33–3.39 A at 15 A, and stays within the assumed MOSFET pulse rating " + tag("SIM") + ". The 4.8 A reported in some result tables is the maximum over the whole run, including the start from initial conditions.",
          "<b>Limitation O-S3c-5:</b> it is a frequency floor, not a cycle-by-cycle cut-off, so tank peaks reach 7.3–9.5 A in fault runs.",
          "<b>Side effect (O-S3c-1):</b> with the opto LED open at full load, the fast OCP limits the converter before the output reaches the 31 V OVP threshold; the output settles at ≈ 21 V and no protection acts."]))
    a('<h2 id="s8-4">8.4 Timers, shutdown and restart</h2>')
    a(table(["Ref.", "Value", "Function"], [
        ["XP (S3C_PROT)", "TSCALE = 1, TRST = 50 ms", "Flags, holds, timers, shutdown latch, restart timer, DC OK logic (shared byte-for-byte by switching and timing benches)"],
        ["Bpss, Cpss, Rpss", "1 µF, 5 kΩ (τ = 5 ms)", "Restart soft start: frequency floor set to f<sub>max</sub> during shutdown, decays after restart"],
        ["Scsr", "R<sub>on</sub> 100 Ω", "Discharges the output soft-start capacitor C<sub>ss</sub> during shutdown"],
        ["Rov1, Rov2", "114 kΩ, 10 kΩ", "Independent OVP divider on OUT1 → 2.5 V at 31.0 V"],
        ["Bdcr", "V(OUT1)/24", "DC OK input ratio"],
        ["Vdka, Sdok, Rdkb", "5 V; R<sub>on</sub> 1 Ω; 1 kΩ", "Ideal DC OK contact model (no bounce, no delay)"],
    ], cls="compact", widths=["20%", "26%", "54%"]))
    a(ul(["<b>Timer values</b> follow the datasheet directly (3 s, 2 s) " + tag("DS") + ". The 1 s restart off-time is an assumption, since no recovery time is published " + tag("NS") + ". At 1 s the output fully discharges (τ ≈ 83 ms even at 1 A), so each restart starts from a discharged output.",
          "<b>50 ms reset hold:</b> keeps the timers from resetting on 100 Hz ripple gaps. It is fixed (not scaled with TSCALE) because the ripple period does not scale.",
          "<b>F2 qualifier (100 µs):</b> rejects 4–10 µs OR-diode pulses at fast cathode transients, which caused false shutdowns. The first implementation used a hard on/off cap and stalled the solver for 2 h; the final version uses a smooth approach.",
          "<b>OVP divider independent</b> of the regulation divider for single-fault independence (decision D6).",
          "<b>Protection signals cross the isolation barrier as ideal logic</b> (decision D8); no second optocoupler is modelled."]))
    a(box("The design decision D7 states that DC OK is evaluated relative to the set-point so that it works over the 24–28 V adjustment range. The netlist implements <code>Bdcr = V(OUT1)/24</code>, i.e. relative to a fixed 24 V. At 24 V the thresholds are as intended (21.60 V open, 22.08 V close). At a 28 V setting they would remain at 21.6/22.08 V (77 %/79 % of 28 V). The 28 V case was not simulated with protections, and the project files do not record this difference.", "Discrepancy between design intent and implementation: DC OK reference", "warn"))
    a('<h2 id="s8-5">8.5 Protection functions not implemented</h2>')
    a(table(["Function", "Datasheet", "Status", "Reason"], [
        ["Over-temperature (OTP)", "95 ± 5 °C on the switch heatsink", "Not modelled", "No thermal model; new features excluded after the S3c freeze"],
        ["Input under-voltage (UVP)", "In the block diagram; threshold not specified", "Not modelled", "Would add a feature; needs the AC front end"],
        ["Sustained-OCP / undervoltage timeout", "Not specified", "Not implemented", "Proposed as a fix for O-S3c-1; not applied by decision"],
        ["DC OK delay / wider hysteresis", "Not specified", "Not implemented", "Would remove chatter in the O-S3c-1 state (O-S3c-2)"],
    ], cls="compact", widths=["24%", "26%", "16%", "34%"]))

    # ================================================================= 9 bench elements
    a('<h1 id="s9">9 Simulation Set-up Elements and Model Settings</h1>')
    a("<p>These elements belong to the simulation environment. They define test conditions or measurement, and are not part of the power-supply design.</p>")
    a(table(["Ref.", "Value", "Purpose"], [
        ["B1", "V<sub>pk</sub>·sin(2πf·t), 1 µs switch-on ramp, optional switch-off at t<sub>off</sub>", "Mains source; switch-on at 90° (worst case); AC removal for hold-up"],
        ["Lsrc", "20 µH + 0.05 Ω (stiff) / 796 µH + 0.4 Ω (IEC 60725)", "Line impedance; the stiff source reproduces the datasheet 230 V inrush"],
        ["Vcc (PWL)", "0 → 18 V at t<sub>cc</sub>", "PFC controller bias and start-up sequencing (the model has no UVLO)"],
        ["Bload (stage benches only)", "I = P / max(V, V<sub>min</sub>)", "Constant-power sink standing in for the LLC in S1/S2 benches (250 W; 225 W at 88 VAC)"],
        ["VBUS (stage benches only)", "400 V DC + 100 Hz, 19.1 Vp-p; or recorded PWL", "Ideal bus for S3 benches; recorded S2 bus in the S4 cascade"],
        ["RL", "2.4 Ω (10 A); 24/9 Ω (9 A at 88 VAC)", "Resistive output load"],
        ["Cm1, Cm2", "47 µF (20 mΩ) ∥ 0.1 µF", "Ripple-measurement termination per datasheet Note 2"],
        ["SLED, Vledc", "R<sub>on</sub> 1 mΩ switch, closed", "Fault injection: opens the opto LED path for the OVP tests"],
        ["Ssc, Vscc", "R<sub>on</sub> 10 mΩ switch, open", "Fault injection: output short circuit"],
        ["Vinj", "0 V source", "Series injection point for loop-gain measurement"],
    ], cls="compact", widths=["20%", "38%", "42%"]))
    a(table(["Setting", "Value", "Reason"], [
        ["Solver", "<code>.options solver=alt</code>", "The normal solver failed inside the LT1248 model and produced non-physical samples; it also failed one S3a point"],
        ["Maximum time step (LLC benches)", "40 ns", "A relaxed step failed calibration (ripple +1.28 mV, f<sub>sw</sub> −1.4 %) and was slower"],
        ["Maximum time step (PFC benches)", "0.2 µs", "Trapezoidal integration, compression off"],
        ["Waveform compression", "<code>plotwinsize=0</code>", "Exact peak and RMS measurements"],
        ["Device temperature", "27 °C models", "No thermal model: hot R<sub>ds(on)</sub> and V<sub>F</sub> shifts not represented"],
        ["Run policy", "Strictly sequential", "Concurrent LTspice batch processes livelock on this machine"],
    ], cls="compact", widths=["26%", "22%", "52%"]))

    # ================================================================= 10 dependencies
    a('<h1 id="s10">10 Cross-Stage Design Dependencies</h1>')
    a("<p>Several values were not chosen in isolation. The table shows the chains of dependency that determine the final design, and the consequence of changing the first value in each chain.</p>")
    a(table(["Driving decision", "Dependent values", "Consequence if the driver changes"], [
        ["Bus 400 V (S2)", "Turns ratio n = 8; V<sub>DS</sub> stress; OVP 427 V; Cbulk 450 V rating", "A lower bus would raise n·M<sub>req</sub>; a higher bus erodes the 450 V capacitor margin (already only 7 V at start-up)"],
        ["Cbulk 180 µF + 300 V minimum bus", "LLC gain requirement M<sub>req</sub> = 1.321 (P2) → L<sub>m</sub>, Q", "A larger Cbulk would allow a higher minimum bus, less boost gain, a higher L<sub>m</sub> and less circulating current"],
        ["16 A CC point with 10 % gain margin (P5)", "Binding Q limit → L<sub>m</sub> 320 µH → I<sub>m</sub> ≈ 6× ZVS need", "Requiring gain only to 15 A would allow a slightly higher L<sub>m</sub> and lower primary conduction loss"],
        ["Bus ripple 19.1 Vp-p at 100 Hz (S2)", "LLC loop needs ≈ 28 dB at 100 Hz → type III, C<sub>z</sub> 3.3 nF → PM 39° at 0.1 A", "A larger Cbulk or a faster PFC loop would relax the ripple requirement and restore light-load phase margin"],
        ["Schottky rectification", "6.7 W loss → LLC η 96.2 %, system η 93.7 % [Calc]", "Synchronous rectification would raise system η to ≈ 94 % [Calc]"],
        ["Fast OCP as a frequency floor", "Limits a short; but also prevents OVP at full-load feedback loss (O-S3c-1)", "A cycle-by-cycle limit or an OCP timeout would close the gap"],
        ["LT1248 without line feed-forward", "Voltage-loop gain ∝ V<sub>in</sub>² → 4 Hz crossover at 88 VAC", "Slow low-line load-step recovery (open PFC item)"],
    ], cls="compact", widths=["24%", "36%", "40%"]))

    # ================================================================= 11 summary
    a('<h1 id="s11">11 Validation Status and Documented Limitations</h1>')
    a('<h2 id="s11-1">11.1 Validation status by design decision</h2>')
    a(table(["Decision", "Basis", "Validation evidence", "Status"], [
        ["NTC R<sub>25</sub> 5 Ω", "Datasheet-derived", "Inrush 54.6 A vs 55 A (230 V); −19 % at 115 V", val("part")],
        ["Y-caps 2.2 nF", "Calculation", "Leakage 0.200 mA (&lt; 1 mA)", val("sim")],
        ["PFC L, Q1, Dboost, Rsense", "Calculation + simulation selection", "PF 0.990–0.9995, THD 2.9–6.2 %, bus ±2 %", val("sim")],
        ["PFC voltage-loop compensation", "Calculation", "Steady state passes; start-up and 115 V load step fail", val("part")],
        ["Separate OVP divider", "Simulation (failure → fix)", "Start-up peak 443 V &lt; 450 V", val("sim")],
        ["Cbulk 180 µF", "Calculation", "Hold-up 39.5 / 39.1 ms (cascade)", val("sim")],
        ["LLC n, L<sub>n</sub>, C<sub>r</sub>, L<sub>r</sub>, L<sub>m</sub>", "FHA calculation", "Gain within ±1.2 % of FHA; ZVS at all 51 points", val("sim")],
        ["IPB65R420CFD, 250 ns dead time", "Model characterisation", "ZVS margin 158–212 ns", val("sim")],
        ["RB238NS100 (100 V)", "Calculation", "Reverse voltage 49.3 V at 24 V", val("sim")],
        ["Output filter", "Calculation", "Switching ripple 2.5 mVp-p; total 24.9–29.1 mVp-p with the real bus", val("sim")],
        ["Type III compensator, C<sub>z</sub> 3.3 nF", "Calculation on a measured plant", "Ripple passes loaded; PM 39° at 0.1 A; no-load ripple 69 mVp-p", val("part")],
        ["Soft start C<sub>ss</sub> 0.33 µF", "Calculation", "59.4 ms with C<sub>z</sub> 4.7 nF only", val("part")],
        ["CC loop, timers, restart", "Datasheet + assumption", "15.48 A; 3.0000 s; 2.0000 s; 1.0000 s", val("sim")],
        ["OVP 31 V", "Datasheet centre", "31.00 V at no load; not reached at full load (O-S3c-1)", val("part")],
        ["DC OK 0.90 / 0.92", "Assumption", "Thresholds met; chatter in one fault state", val("part")],
    ], cls="compact", widths=["27%", "22%", "35%", "16%"]))
    a('<h2 id="s11-2">11.2 Values whose original rationale is not recorded</h2>')
    a("<p>The values below are present in the frozen netlist, but no calculation or written justification for the specific value was found in the project files. The interpretations are retrospective " + tag("INF") + ".</p>")
    a(table(["Ref.", "Value", "Interpretation (not a documented decision)"], [
        ["Ciac", "1 nF", "Filters switching noise on the IAC multiplier input"],
        ["Ren", "100 kΩ", "Pull-up of ENABLE to V<sub>CC</sub>; the pin has no effect in the model, so the value does not influence results"],
        ["Css (PFC)", "0.1 µF", "Typical soft-start value; its consequence (wind-up) is documented, its selection is not"],
        ["Cin", "0.47 µF", "Typical PFC input film capacitor; supports the boost ripple current"],
        ["Cr ESR, Lr R<sub>ser</sub>/R<sub>par</sub>, Lp R<sub>ser</sub>", "10 mΩ; 50 mΩ / 1 MΩ; 0.15 Ω", "Estimated winding/ESR losses; R<sub>par</sub> 1 MΩ gives negligible damping"],
        ["RGH, RGL; gate amplitude", "5 Ω; 12 V", "Typical gate-drive values; drivers are ideal behavioural sources"],
        ["Riso", "10 MΩ", "Gives the isolated secondary ground a DC path to node 0 for the solver"],
        ["Rnc, Rnt, Rnm", "1 GΩ", "Ties unused LT1431 pins to a defined potential"],
        ["RBS, CBS", "1 kΩ, 1 nF", "1 µs filter on the burst state, preventing chatter"],
    ], cls="compact", widths=["26%", "20%", "54%"]))
    a('<h2 id="s11-3">11.3 Open issues affecting component selections</h2>')
    a(table(["ID", "Issue", "Affected parts"], [
        ["—", "115 VAC inrush 19 % below the datasheet; not resolvable with one linear limiter", "NTC1"],
        ["PFC item 1", "Voltage-loop wind-up at start-up (bus OVP-limited at 417–421 V for ≈ 0.75 s)", "Css, Rin/Rz/Cf/Cpv, U1 model"],
        ["PFC item 2", "Slow 115 VAC load-step recovery (−17 % dip, −5.3 % after 8 cycles)", "Voltage-loop compensation"],
        ["PFC item 3", "Start-up peak 443 V on a 450 V capacitor", "Cbulk, Rovt/Rovb"],
        ["—", "Bulk-capacitor ripple-current rating not reconciled with simulation", "Cbulk"],
        ["D-S3b-1", "PM 39° at 0.1 A", "Rzl/Czl/Cpl"],
        ["O-S3b-1", "No-load burst ripple 69 mVp-p", "BBN burst logic"],
        ["O-S3c-1", "Opto open at full load: output ≈ 21 V, no protection acts", "Fast OCP, OVP, timers"],
        ["O-S3c-2", "DC OK chatter near 22 V with 100 Hz ripple", "DC OK logic"],
        ["O-S3c-3", "Hard switching after burst gaps in a short", "Burst logic, QH/Q2"],
        ["O-S3c-4", "CC onset overshoot 16.18 A for ≈ 1 ms", "Rccf, Cccf"],
        ["O-S3c-5", "Tank peaks 7.3–9.5 A above the 5.5 A OCP threshold", "Boch, Coch, Roch"],
        ["—", "DC OK referenced to a fixed 24 V instead of the set-point", "Bdcr"],
    ], cls="compact", widths=["13%", "62%", "25%"]))

    # ================================================================= Appendix A register
    a('<h1 id="sA">Appendix A – Complete Component Register</h1>')
    a("<p>All 130 elements of the final full-system netlist <code>Simulation/S4_System/s4_0_smoke.net</code> (frozen S2 front end + PFC and frozen S3c LLC, joined at BUS/PGND). The 130 entries are 128 components plus the 2 K coupling statements; the schematic check <code>Simulation/Schematics/SDR240_full_system_verify.txt</code> counts the K statements as directives and therefore reports 128/128 elements. Prefix <code>X§/M§</code> from the LTspice netlister is omitted. Names changed by the assembly script are shown with their stage-bench name in brackets.</p>")
    reg = [
        ("S1 Front end", [("B1", "Line source (bench)", "§9"), ("Lsrc", "20 µH, 0.05 Ω (bench)", "§9"), ("Cx1", "0.47 µF, 10 mΩ", "§3.3"), ("Rdis", "1 MΩ", "§3.3"),
                          ("Lcm1, Lcm2", "10 mH, 0.15 Ω, R<sub>par</sub> 2 kΩ", "§3.3"), ("K1", "k = 0.99", "§3.3"), ("Cy1, Cy2", "2.2 nF", "§3.3"),
                          ("NTC1", "NTC_5R", "§3.2"), ("D1–D4", "RR2LAM6S", "§3.4"), ("Cin", "0.47 µF, 10 mΩ", "§3.4")]),
        ("S2 PFC power", [("Lboost", "700 µH, 0.1 Ω, 60 kΩ, 20 pF", "§4.2"), ("Q1", "SPA11N60C3", "§4.3"), ("Dboost", "RFUH10TF6S", "§4.3"),
                          ("Dbyp", "RR2LAM6S", "§4.4"), ("Rsense", "0.1 Ω", "§4.4"), ("Cbulk", "180 µF, 0.3 Ω", "§4.5")]),
        ("S2 PFC control", [("U1", "LT1248", "§5.1"), ("Riac, Ciac", "1 MΩ, 1 nF", "§5.3"), ("Rmo, Risn", "3 kΩ, 3 kΩ", "§5.3"), ("Rf, Cz, Cp", "22 kΩ, 1.5 nF, 150 pF", "§5.3"),
                            ("Rpa, Rpb, Cpk", "10 kΩ, 866 Ω, 1 nF", "§5.3"), ("Rset, Cset", "15 kΩ, 1 nF", "§5.2"), ("Css", "0.1 µF", "§5.5"), ("Cref", "100 nF", "§5.2"),
                            ("Vcc, Cvcc", "18 V (PWL), 1 µF", "§5.2"), ("Ren", "100 kΩ", "§5.2"), ("Rtop, Rbot", "1 MΩ, 19.1 kΩ", "§5.4"),
                            ("Rin, Rz, Cf, Cpv", "20 kΩ, 37.4 kΩ, 1.5 µF, 150 nF", "§5.4"), ("Rg", "10 Ω", "§5.2"), ("Rovt, Rovb", "1 MΩ, 19.1 kΩ", "§5.5")]),
        ("S3a LLC power", [("QH (Q1), Q2", "IPB65R420CFD", "§6.6"), ("BGH, BGL", "Behavioural 12 V drivers", "§6.6"), ("RGH, RGL", "5 Ω", "§6.6"),
                           ("Cr", "39 nF, 10 mΩ", "§6.5"), ("Lr", "65 µH, 50 mΩ, 1 MΩ", "§6.5"), ("Lp", "320 µH, 0.15 Ω", "§6.7"), ("Ls1, Ls2", "5 µH, 3 mΩ", "§6.7"),
                           ("KT", "k = 0.999", "§6.7"), ("DR1, DR2 (D1, D2)", "RB238NS100", "§6.8"), ("Riso", "10 MΩ", "§6.2"), ("Co1", "3000 µF, 7 mΩ", "§6.9"),
                           ("Lf", "1 µH, 2 mΩ", "§6.9"), ("Cfo (Cf)", "470 µF, 30 mΩ", "§6.9"), ("RL", "2.4 Ω (bench)", "§9"), ("Rsh", "3 mΩ", "§6.9"),
                           ("Cm1, Cm2", "47 µF (20 mΩ), 0.1 µF (bench)", "§9")]),
        ("S3b LLC control", [("Vinj", "0 V (bench)", "§9"), ("Rup", "86 kΩ", "§7.2"), ("Rlow", "10 kΩ", "§7.2"), ("Rlead, Clead", "10 kΩ, 220 pF", "§7.4"),
                             ("X2", "LT1431", "§7.1"), ("Rnc, Rnt, Rnm", "1 GΩ", "§7.1"), ("Rzl, Czl, Cpl (Rz, Cz, Cp)", "120 kΩ, 3.3 nF, 22 pF", "§7.4"),
                             ("Vbias", "12 V", "§7.6"), ("Rled, Rb", "2.7 kΩ, 1 kΩ", "§7.6"), ("X1", "PC817, Igain 1.5 m", "§7.6"),
                             ("Cssl (Css), Dss, Rss", "0.33 µF, 1N4148, 1 MΩ", "§7.6"), ("VRT, Rfmin", "2 V, 3.64 kΩ", "§7.3"),
                             ("BF", "VCO 55–200 kHz", "§7.3"), ("BBN, RBS, CBS", "Burst 210/190 kHz; 1 kΩ, 1 nF", "§7.3"), ("Bphi, Cphi, Rphi", "Phase integrator; 1 F, 10¹⁵ Ω", "§7.3")]),
        ("S3c Protection", [("Vccr", "46.5 mV", "§8.2"), ("Rccin", "10 kΩ", "§8.2"), ("Rccf, Cccf", "390 kΩ, 390 pF", "§8.2"), ("Bccop, Rccop, Cccop", "1 mS, 100 MΩ, 160 pF", "§8.2"),
                            ("Dcl1, Dcl2", "DIDEAL", "§8.2"), ("Bcch, Vccl", "V(K)+0.3 V, 0.2 V", "§8.2"), ("Bccout, Dcc, Bccin", "Buffer, 1N4148, I→V", "§8.2"),
                            ("Coch, Boch, Roch", "1 µF, 5.5 A, 500 Ω", "§8.3"), ("Cpss, Bpss, Rpss", "1 µF, restart, 5 kΩ", "§8.4"), ("Scsr", "100 Ω switch", "§8.4"),
                            ("Rov1, Rov2", "114 kΩ, 10 kΩ", "§8.4"), ("Bdcr", "V(OUT1)/24", "§8.4"), ("Vdka, Sdok, Rdkb", "5 V, 1 Ω switch, 1 kΩ", "§8.4"),
                            ("XP", "S3C_PROT (TSCALE 1, TRST 50 ms)", "§8.4"), ("SLED, Vledc", "Fault switch (bench)", "§9"), ("Ssc, Vscc", "Short switch (bench)", "§9")]),
    ]
    rows, subs = [], []
    for st, items in reg:
        subs.append(len(rows))
        rows.append([st])
        for r, v, s in items:
            rows.append([r, v, s])
    a(table(["Reference designator(s)", "Value / model", "Section"], rows, cls="compact", sub_rows=tuple(subs), widths=["36%", "48%", "16%"]))

    # ================================================================= Appendix B refs
    a('<h1 id="sB">Appendix B – Supporting Project Files</h1>')
    a(table(["Topic", "File (relative to the project root)"], [
        ["Final full-system netlist and drawing", "<code>Simulation/S4_System/s4_0_smoke.net</code>; <code>Simulation/Schematics/SDR240_full_system.asc</code>; <code>Simulation/Schematics/README.md</code>"],
        ["Stage schematics (frozen)", "<code>Simulation/S1_FrontEnd/S1_T01_Inrush.asc</code>; <code>Simulation/S2_PFC/S2_T03_LoadStep.asc</code>; <code>Simulation/Schematics/S3b_LLC_feedback_frozen.asc</code>; <code>Simulation/Schematics/S3c_LLC_protection_frozen.asc</code>"],
        ["Model library", "<code>Simulation/Models/SDR240_models.lib</code> (NTC_5R); <code>Simulation/S3_LLC/S3c/S3c_prot.sub</code>"],
        ["Datasheet analysis", "<code>Documentation/02_Datasheet_Analysis.md</code>; <code>Documentation/02a_Derating_Curve_Extraction.md</code>"],
        ["Topology and loss budget", "<code>Documentation/03_Topology_Investigation.md</code>; <code>Documentation/07_Loss_Budget_and_Rectification.md</code>"],
        ["S1 design and results", "<code>Documentation/08_S1_Front_End_Design_and_Results.md</code>; <code>Results/Tables/S1_results.md</code>; <code>Simulation/Calculations/ntc_steady_state.py</code>"],
        ["S2 design and results", "<code>Documentation/09_S2_PFC_Design_and_Results.md</code>; <code>Results/Tables/S2_design_calculations.md</code> (<code>Simulation/Calculations/pfc_design.py</code>); <code>Results/Tables/S2_results.md</code>"],
        ["S3 design", "<code>Documentation/10_S3_LLC_Design.md</code>; <code>Results/Tables/S3_design_calculations.md</code> (<code>Simulation/Calculations/llc_design.py</code>)"],
        ["S3b loop design", "<code>Results/Tables/S3b_loop_design.md</code>; <code>Results/Tables/S3b_loop_options.md</code> (<code>llc_loop_design.py</code>, <code>llc_loop_options.py</code>)"],
        ["S3 results", "<code>Results/Tables/S3a_results.md</code>; <code>S3b_results.md</code>; <code>S3c_results.md</code>; <code>Simulation/S3_LLC/S3c/analysis_S3c.json</code>"],
        ["Model characterisation", "<code>Simulation/S2_PFC/Characterization/</code>; <code>Simulation/S3_LLC/Characterization/</code>; logs <code>Results/Logs/S2_C*</code>, <code>S3_C5…C8*</code>"],
        ["System results", "<code>Documentation/11_Project_Status_and_Next_Step.md</code> §5–6; <code>Results/Tables/S4_results.md</code>"],
        ["Verification of circuit files", "<code>Results/Verification/GUI_verification_20261204.md</code>"],
    ], cls="compact", widths=["26%", "74%"]))
    return "\n".join(S)


FRONT = """
<div class="titleblock">
<div class="proj">SDR-240-24 &middot; LTspice Simulation Project</div>
<div class="t">Final Component Selection &amp; Design Decisions</div>
<div class="st">Engineering reference for the frozen design of a 240 W, 24 V / 10 A PSU model with active PFC and LLC DC-DC conversion</div>
</div>
""" + table(["Document", ""], [
    ["Document", "01 &mdash; Final Component Selection &amp; Design Decisions"],
    ["Revision / date", "1.0 &mdash; 4 December 2026"],
    ["Design state described", "S1 complete; S2, S3a, S3b (C<sub>z</sub> 3.3 nF) and S3c (F1, F2) frozen; S4 evidence by one-way stage cascade"],
    ["Reference specification", "Mean Well SDR-240-24 datasheet, file &ldquo;SDR-240-SPEC 2025-02-17&rdquo; (<code>Datasheet/SDR-240-SPEC.pdf</code>)"],
    ["Simulator", "LTspice 26.1.1, alternate solver"],
    ["Companion document", "02 &mdash; System Testing, Validation &amp; Performance Evaluation"],
], cls="kv").replace('<thead><tr><th class="">Document</th><th class=""></th></tr></thead>', "") + """
<div class="box key"><div class="bt">Design at a glance</div>
<ul>
<li><b>Front end:</b> X/Y EMI filter, 5 &Omega; NTC inrush limiter (kept in circuit), RR2LAM6S bridge with an inrush bypass diode.</li>
<li><b>PFC:</b> CCM boost, LT1248 average-current-mode control, 700 &micro;H / SPA11N60C3 / RFUH10TF6S, 99.4 kHz, 400 V bus on 180 &micro;F.</li>
<li><b>DC-DC:</b> LLC half-bridge, 2 &times; IPB65R420CFD, C<sub>r</sub> 39 nF, L<sub>r</sub> 65 &micro;H, L<sub>m</sub> 320 &micro;H, f<sub>r</sub> 100 kHz, n = 8, 100 V Schottky centre tap, 3000 &micro;F + 1 &micro;H + 470 &micro;F filter.</li>
<li><b>Control:</b> LT1431 + type III compensation (C<sub>z</sub> 3.3 nF) + PC817 into a behavioural 55&ndash;200 kHz VCO with burst mode.</li>
<li><b>Protection:</b> 15.5 A CC loop, 5.5 A fast primary OCP, 3 s / 2 s timers, 31 V OVP, 1 s auto-restart, DC OK.</li>
</ul></div>
<h2 class="pb" style="margin-top:0">Contents</h2>
{{TOC}}
"""
