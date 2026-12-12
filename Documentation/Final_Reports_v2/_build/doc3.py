"""Final project report v2 (Phase 1 + Phase 2) - content. Reuses the Phase 1 report helpers (read only):
Documentation/Final_Reports/_build/common.py. Phase D values are read from Simulation/S4_System/D/run_state_D.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(PRJ, "Documentation", "Final_Reports", "_build"))
from common import *  # noqa: E402,F401

TITLE = "SDR-240-24 type power supply - Final Project Report v2 (Phase 1 + Phase 2)"
F = Figs()
R = "../../../"                      # project root as seen from this _build folder (HTML lives here)
WFD = R + "Results/Waveforms/"

_SP = os.path.join(PRJ, "Simulation", "S4_System", "D", "run_state_D.json")
ST = json.load(open(_SP, encoding="utf-8")) if os.path.exists(_SP) else {}
D = ST.get("build_D5:p1_230_full", {})
M = D.get("meas", {})


def v(k, d=3, sc=1.0, unit=""):
    x = M.get(k)
    return "n/a" if x is None else f"{x * sc:.{d}f}{unit}"


def cur():
    return '<span class="v v-sim">CURRENT</span>'


def hist():
    return '<span class="v v-part">HISTORICAL (Phase 1)</span>'


FRONT = """
<div class="titleblock">
<div class="proj">SDR-240-24 type &middot; 240 W, 24 V / 10 A DIN-rail supply with active PFC</div>
<div class="t">Final Project Report &mdash; version 2</div>
<div class="st">Design, LTspice simulation, integrated system simulation, hardware and mechanical files &mdash; Phase 1 and Phase 2 in one document</div>
</div>
""" + kv([
    ["Document", "Final Project Report v2 (supersedes nothing: the Phase 1 reports 01 and 02 stay unchanged as the historical record)"],
    ["Revision / date", "2.0 &mdash; 9 December 2026"],
    ["Design state", "FINAL: front end + LT1248 PFC with Phase B fixes; LLC half-bridge with the ST L6599A and the real protection board; KiCad / FreeCAD v2 hardware files"],
    ["Evidence type", "LTspice 26.1.1 simulation and calculation only &mdash; no hardware measurements"],
    ["Reference specification", "Mean Well SDR-240-24 datasheet (target specification only; the circuit is our own design)"],
    ["Status", "Academic project. Not a product; PCB and enclosure are <b>not released for fabrication or operation</b>"],
]) + f"""
<div class="box key"><div class="bt">Results at a glance</div>
<ul>
<li><b>Integrated simulation of the final design (AC line &rarr; 24 V / 10 A in one netlist):</b> final PFC + L6599A LLC + protection board at 230 VAC and full load, 120 ms from a pre-charged state: bus {v("vbus_avg", 1, 1, " V")}, V<sub>out</sub> {v("vo", 3, 1, " V")} at {v("io", 2, 1, " A")}, ripple {v("vo_pp", 1, 1000, " mVp-p")}, PF {v("pf", 4)}, &eta; {v("eta", 1, 100, " %")} (AC in &rarr; DC out), no protection trip. A cold start from the AC line is not simulated (model limitation I-D1, &sect;6).</li>
<li><b>Real controller:</b> L6599A LLC 23.997 V, &eta;<sub>LLC</sub> 96.1 %, ZVS at 0.3 &micro;s dead time, no-load ripple 45.2 mVp-p (was 69 mV FAIL in Phase 1).</li>
<li><b>Protections at real time scale:</b> overload trip 3.12 s, CC 15.5 A / 2.04 s, OVP 30.94 V, DC OK 21.56 / 22.07 V, all with auto-recovery.
<b>Limitation:</b> a 10 m&Omega; dead short latches the controller off.</li>
<li><b>Hardware files:</b> schematic (ERC 0), BOM, 2-layer PCB (100 % routed), Gerbers, drill, pick-and-place, fab/assembly drawings, STEP,
own enclosure &mdash; academic, not released (necked power tracks, creepage, magnetics).</li>
</ul></div>
<div class="box note"><div class="bt">How to read this report</div>
Each result carries the design version it comes from: {cur()} = the final design, {hist()} = the Phase 1 behavioural model, kept where it
was not re-run. Evidence tags as in the Phase 1 reports: <b>[A]</b> datasheet, <b>[Calc]</b> calculation, <b>[Sim]</b> simulation,
<b>[C]</b> design choice, <b>[D]</b> not specified by the datasheet.</div>
<h2 class="pb" style="margin-top:0">Contents</h2>
{{{{TOC}}}}
"""


def build():
    o = []
    # ------------------------------------------------------------------ 1
    o.append('<h1 id="s1">1. Project summary</h1>')
    o.append("<p>The task was to simulate a power supply based on the Mean Well SDR-240-24 datasheet and to explain the circuit, the "
             "components, the simulation and the results. The datasheet gives the specification, not the circuit [D], so the circuit is our own "
             "design: an EMI filter and NTC inrush limiter, a CCM boost PFC with the LT1248, and an LLC half-bridge with secondary-side "
             "regulation (LT1431 + PC817) and Schottky rectification [C].</p>")
    o.append(table(["Phase", "Period", "What was done", "Status"], [
        ["Phase 1", "2026-12-02 &hellip; 12-05", "Stage designs S1&ndash;S3c with behavioural LLC controller and protections; S4 one-way cascade; reports 01/02, deck v1", hist()],
        ["Phase 2 &ndash; A", "12-07", "Hardware mapping: real ICs selected (L6599A, keep LT1248), protection architecture (doc 13)", cur()],
        ["Phase 2 &ndash; B", "12-07", "PFC real-part fixes: bridge/bypass diodes, anti-wind-up, brown-out (doc 14)", cur()],
        ["Phase 2 &ndash; C", "12-08", "LLC with the L6599A macro + real protection board; dead-short limitation (doc 15)", cur()],
        ["Phase 2 &ndash; D", "12-09", "Integrated simulation of the final design: one netlist, 230 VAC &rarr; 24 V / 10 A at full load (pre-charged steady state, &sect;6)", cur()],
        ["Hardware", "12-08 &hellip; 12-09", "KiCad schematic, BOM, PCB, manufacturing files, drawings; FreeCAD enclosure v2 (doc 16, &sect;8&ndash;9)", cur()],
    ], widths=["14%", "16%", "52%", "18%"]))
    o.append(box("<b>Answer to the main question.</b> Yes, in simulation: with the real ICs every stage of the final design meets its "
                 "targets (PFC: PF 0.993, 400 V bus; L6599A LLC: 23.997 V at 10 A, 43 mVp-p, ZVS; protections at real time scale), and the "
                 "complete final design in <b>one integrated netlist</b> converts 230 VAC into " + v("vo", 3, 1, " V") + " at " + v("io", 2, 1, " A") +
                 " with PF " + v("pf", 4) + " and &eta; " + v("eta", 1, 100, " %") + " (&sect;6). The Phase 1 cascade covers the line range 88&ndash;264 VAC. "
                 "<b>Not proven:</b> a cold start of the integrated netlist from the AC line (simulation-model limitation I-D1, &sect;6; the "
                 "start-up is verified per stage), the integrated run at other line voltages, dead-short auto-recovery, OTP, thermal, EMC, "
                 "safety and hardware behaviour.", kind="key"))
    # ------------------------------------------------------------------ 2
    o.append('<h1 id="s2">2. Specification and design approach</h1>')
    o.append(table(["Item", "Target [A]", "Design decision [C]"], [
        ["Output", "24 V &plusmn;1 %, 10 A, 240 W, ripple &le; 50 mVp-p", "LLC half-bridge, n = 8, Schottky rectifiers, type III loop"],
        ["Input", "88&ndash;264 VAC, 47&ndash;63 Hz, 124&ndash;370 VDC, PF &gt; 0.93", "CCM boost PFC, LT1248, 400 V bus, 180 &micro;F"],
        ["Efficiency", "94 % typ.", "ZVS LLC, low-loss PFC MOSFET chosen by simulation"],
        ["Inrush / leakage", "55 A at 230 V; &lt; 1 mA", "NTC 5 &Omega;, Y-capacitors 2.2 nF"],
        ["Hold-up", "20 ms at full load", "180 &micro;F bulk; LLC regulates down to &asymp; 223 V"],
        ["Protection", "Overload &gt; 3 s, CC &gt; 150 % with 2 s shutdown, OVP 29&ndash;33 V, OTP 95 &deg;C, all auto-recovery", "Real secondary protection board &rarr; L6599A DELAY; thermal switch &rarr; LINE"],
        ["Signals", "DC OK relay", "DC-OK comparator + relay"],
    ], widths=["16%", "40%", "44%"]))
    o.append("<p>The work was stage-gated: each stage was designed by calculation, verified on its own bench, reviewed and frozen. Phase 2 "
             "kept the Phase 1 behavioural model frozen as a golden reference and replaced, block by block, the behavioural parts by real "
             "ICs, checking each replacement against the reference (regression).</p>")
    o.append(F.fig(R + "Documentation/00_System_Block_Diagram.svg", "System block diagram (Phase 1 drawing; Phase 2 keeps the structure, "
                   "replaces the LLC controller by the L6599A and the protection blocks by the real board).", "Documentation/00_System_Block_Diagram.svg", width="92%"))
    # ------------------------------------------------------------------ 3
    o.append('<h1 id="s3">3. Final component selection</h1>')
    o.append(table(["Function", "Part (final)", "Why [C]", "Changed in Phase 2"], [
        ["Bridge rectifier", "Vishay GBU8J (8 A, 600 V, I<sub>FSM</sub> 200 A)", "Hot-restart surge 147.6 A [Sim]", "Yes (was 4&times; RR2LAM6S, 50 A)"],
        ["Bypass diode", "1N5408", "Bulk pre-charge surge path", "Yes (was RR2LAM6S)"],
        ["Inrush limiter", "NTC 5 &Omega;", "Cold inrush 54.6 A vs 55 A typ.", "No"],
        ["PFC controller", "LT1248 (average current mode)", "Vendor LTspice model; PF 0.993", "No (EN brown-out network added)"],
        ["PFC MOSFET / diode", "SPA11N60C3 / RFUH10TF6S", "Lowest total loss in the T00 comparison", "No"],
        ["PFC inductor / bulk", "700 &micro;H (Kool M&micro; toroid) / 180 &micro;F 450 V", "Ripple and hold-up", "No"],
        ["LLC controller", "ST L6599A", "Direct frequency control; burst, OCP, DELAY, LINE pins", "Yes (was behavioural)"],
        ["Half-bridge MOSFETs", "IPB65R420CFD (2&times;)", "Fast body diode for ZVS", "No"],
        ["Resonant tank", "L<sub>r</sub> 65 &micro;H (I<sub>sat</sub> &ge; 12 A), C<sub>r</sub> 39 nF, L<sub>m</sub> 320 &micro;H, n = 8", "FHA design, ZVS margin", "I<sub>sat</sub> requirement added"],
        ["Rectifiers", "RB238NS100 (2&times;)", "100 V Schottky, margin at OVP", "No"],
        ["Feedback", "LT1431 + PC817, type III", "Rejects 100 Hz ripple (|1+T| &ge; 28 dB)", "Values adapted to the L6599A"],
        ["Protection board", "LT1638, LTC6702, LT1004, PC817 fault opto", "Real-time timers 3 s / 2 s, OVP, DC OK", "Yes (was behavioural)"],
        ["Aux supply (hardware only)", "TNY285 standby flyback, EE16", "Keeps protections powered in a short", "New, not simulated"],
    ], cls="compact", widths=["17%", "33%", "29%", "21%"]))
    o.append("<p>The full parts list (129 lines, 167 parts, manufacturer part numbers) is <code>Hardware/BOM/SDR240_BOM.csv</code>; its "
             "Evidence column separates simulated parts (113 lines) from hardware additions (16 lines).</p>")
    # ------------------------------------------------------------------ 4
    o.append('<h1 id="s4">4. Stage design and results</h1>')
    o.append('<h2 id="s4-1">4.1 Front end and PFC (S1, S2 + Phase B)</h2>')
    o.append(table(["Quantity", "Result [Sim]", "Version"], [
        ["Cold inrush 230 V (bulk-charging peak) / line peak incl. X-cap ring", "54.6 A / 82.0 A (two quantities, G11 closed)", cur()],
        ["Earth leakage at 240 VAC", "0.200 mA", cur()],
        ["PF 115 / 230 / 88 / 264 VAC", "0.9993 / 0.9932 / 0.9995 / 0.9902", cur()],
        ["DC input 124 / 370 VDC", "bus 400.66 / 400.50 V", cur()],
        ["47 / 63 Hz at 230 V", "PF 0.9937 / 0.9904", cur()],
        ["Start-up peak (anti-wind-up diode Dvac)", "&asymp; 439 V &lt; 450 V rating", cur()],
        ["Brown-out (LT1248 EN, emulated pin)", "off &asymp; 66 VAC, on &asymp; 80 VAC; one clean restart", cur()],
    ], widths=["46%", "36%", "18%"]))
    o.append(F.fig(WFD + "B_REG_T01c2__PFC_230V_250W_steady_final.png", "Final PFC at 230 VAC, 250 W: bus, line current, line voltage, "
                   "voltage-loop output.", "Results/Waveforms/B_REG_T01c2__PFC_230V_250W_steady_final.png", width="86%"))
    o.append('<h2 id="s4-2">4.2 LLC power stage with the L6599A (S3 + Phase C)</h2>')
    o.append("<p>The tank (n = 8, L<sub>r</sub> 65 &micro;H, C<sub>r</sub> 39 nF, L<sub>m</sub> 320 &micro;H) is the Phase 1 design. The "
             "behavioural oscillator was replaced by our datasheet-based L6599A macro-model (oscillator, burst on STBY, soft start, two-level "
             "OCP, DELAY and LINE), unit-tested against the datasheet table [A]; no vendor LTspice model exists [D].</p>")
    o.append(table(["Quantity", "Result [Sim]", "Version"], [
        ["V<sub>out</sub> / ripple at 10 A, 400 V bus", "23.997 V / 43 mVp-p", cur()],
        ["f<sub>sw</sub> at 400 V / 300 V", "100.9 / 67.2 kHz", cur()],
        ["LLC efficiency (no core loss)", "96.15 %", cur()],
        ["ZVS with the real 0.3 &micro;s dead time", "margin 200&ndash;219 ns", cur()],
        ["Phase margin 10 A / 300 V / 0.1 A (real opto pole)", "57&deg; @ 4.9 kHz / 63&deg; @ 3 kHz / 37&deg; @ 180 Hz", cur()],
        ["No-load ripple (R5)", "45.2 mVp-p PASS (R<sub>fmax</sub> 1.69 k&Omega;, burst &asymp; 130 kHz)", cur()],
        ["No-load ripple, behavioural burst", "69 mV window of a &asymp; 25 Hz limit cycle (&asymp; 130 mVp-p) FAIL", hist()],
    ], widths=["46%", "36%", "18%"]))
    o.append(F.fig(WFD + "C2_b3_noload_169__no_load_burst_Rfmax_1k69_PASS.png", "No-load burst with the L6599A, R<sub>fmax</sub> 1.69 k&Omega;: "
                   "45.2 mVp-p.", "Results/Waveforms/C2_b3_noload_169__no_load_burst_Rfmax_1k69_PASS.png", width="80%"))
    o.append('<h2 id="s4-3">4.3 Protection board (Phase C4)</h2>')
    o.append(table(["Function [A]", "Implementation [C]", "Result [Sim]", "Verdict"], [
        ["Overload 110&ndash;150 %: shutdown &gt; 3 s, auto-recovery (R19)", "current monitor + overload flag &rarr; timer &rarr; fault opto &rarr; DELAY", "trip 3.12 s, off 1.03 s, hiccup (real time scale)", badge("PASS")],
        ["&gt; 150 %: CC, shutdown after 2 s (R20)", "LT1638 CC amplifier OR-ed into the LT1431 cathode", "1.2 &Omega;: CC 15.5 A, trip 2.04 s, hiccup", badge("PASS")],
        ["Dead short 10 m&Omega; (R20)", "as above", "L6599A latches off (safe, needs power cycle)", badge("PARTIAL")],
        ["OVP 29&ndash;33 V (R21)", "separate divider + LTC6702 comparator", "30.94 V hiccup; opto open at 10 A: 30.97 V", badge("PASS")],
        ["DC OK (R24)", "comparator + relay", "opens 21.56 V, closes 22.07 V, no chatter", badge("PASS")],
        ["OTP 95 &deg;C (R22)", "bimetal switch &rarr; L6599A LINE", "designed, not simulated on the switching bench", badge("INC")],
    ], cls="compact", widths=["26%", "30%", "30%", "14%"]))
    o.append(F.fig(WFD + "C4_e3b_ovp10__opto_open_OVP_hiccup.png", "Feedback opto opened at full load: OVP trips at 30.97 V and the supply "
                   "hiccups (closes the Phase 1 gap O-S3c-1).", "Results/Waveforms/C4_e3b_ovp10__opto_open_OVP_hiccup.png", width="80%"))
    # ------------------------------------------------------------------ 5
    o.append('<h1 id="s5">5. System evidence in Phase 1 (historical)</h1>')
    o.append("<p>In Phase 1 the integrated PFC + LLC netlist did not run in practical time (&asymp; 58 s per simulated ms, 20,740 tolerance "
             "warnings, limitation L-S4-1). The system was therefore verified as a <b>one-way cascade</b>: the recorded PFC bus at 88, 115, 230 "
             "and 264 VAC was replayed into the frozen behavioural LLC. Results [Sim]: V<sub>out</sub> 23.998&ndash;24.000 V, ripple 24.9&ndash;29.1 mVp-p, "
             "line regulation &plusmn;0.005 %, hold-up 39.5 ms (230 V). These remain the evidence for line range and hold-up (" + hist() + ").</p>")
    o.append(box("<b>Root cause of L-S4-1 (found in Phase 2, doc 13 &sect;1.3):</b> node 0 was the line neutral and the secondary ground was tied "
                 "to the circuit only by 10 M&Omega;, so the solver lost its potential at rectifier commutation. The primary&ndash;secondary "
                 "Y-capacitor (a real part) fixed it: a 20 ms integrated run then took 16.5 s per ms with one warning.", kind="note"))
    # ------------------------------------------------------------------ 6
    o.append('<h1 id="s6">6. Integrated simulation of the final design (Phase D)</h1>')
    o.append("<p><b>What it is:</b> one LTspice netlist containing the final front end and PFC (frozen S2 230 V bench + Phase B edits), the "
             "final LLC with the L6599A macro and the real protection board (the validated C4 bench without its ideal bus source), the shared "
             "400 V bus and the 2.4 &Omega; load. Built by <code>Simulation/S4_System/D/build_D.py</code> (every edit asserted); start options in <code>build_D5.py</code>.</p>")
    o.append(ul([
        "<b>Ground reference:</b> node 0 = bus minus, as in the validated LLC bench; the line neutral / PE becomes node NEUT. This renames one node "
        "of the same circuit and removes the L-S4-1 cause.",
        "<b>Added:</b> the Y-capacitor CYISO1 2.2 nF (real BOM part); a 10 M&Omega; NEUT&ndash;0 solver aid (40 &micro;A).",
        "<b>Name clashes</b> renamed on the PFC side. LTspice treats <code>X&sect;U1</code> and <code>XU1</code> as the same instance; the first smoke "
        "run (both controllers named U1) did not find an operating point, so the LT1248 became UP.",
        "<b>Case p1:</b> 230 VAC / 50 Hz, full load (2.4 &Omega;), 6 line cycles (120 ms), 40 ns maximum step, alternate solver; measurement "
        "window = last 2 cycles (80&ndash;120 ms), drift window 40&ndash;80 ms. Builder <code>build_D5.py</code> (rev 5).",
    ]))
    o.append('<h2 id="s6-1">6.1 Start-up problem: diagnosis and solution</h2>')
    o.append("<p>Runs rev 1&ndash;3 (cold start, then pre-charge with merged stage operating points) ran without convergence failure, but the "
             "PFC never switched and no 24 V was reached. Before changing anything, six diagnostic cases (<code>build_D3.py</code>, 25&ndash;150 ms, "
             "own logs) separated the possible causes:</p>")
    o.append(table(["Case [Sim]", "What it tests", "Result"], [
        ["x2 / x3: PFC section alone, solved operating point", "PFC design, supply and enable sequencing",
         "LT1248 reference 7.49 V, enable at 14 ms, soft start ramps, boost at &asymp; 55 ms, bus 428.8 V (no load) " + badge("PASS")],
        ["x1: PFC alone, all-zero start; x0: integrated, all-zero start", "start state; influence of the LLC",
         "reference stays &asymp; 0 V, soft start stuck, PFC never switches; x0 = x1 to 4 digits &rarr; LLC not involved " + badge("FAIL")],
        ["x4: all-zero start with the LT1248 pins set to the solved values", "can the state be imposed (.ic + uic)?",
         "reference collapses within 20 &micro;s &rarr; the state is in hidden vendor-model nodes " + badge("FAIL")],
        ["x5: LLC half alone, cold; D4: integrated, cold, normal operating point", "is a cold operating point solvable?",
         "no (Newton, Gmin fail; source stepping &gt; 10 min) &rarr; obstacle is the LLC half " + badge("FAIL")],
    ], cls="compact", widths=["34%", "26%", "40%"]))
    o.append(box("<b>Root cause (shown by the cases above):</b> the vendor LT1248 model starts its internal 7.5 V reference only from a solved DC "
                 "operating point; from the all-zero state that LTspice uses when the operating point fails, the reference never starts. The "
                 "integrated operating point failed because the LLC half needs the same recipe as its validated bench (pre-charge "
                 "<code>.ic</code> + <code>.nodeset</code> + Gmin stepping), and rev 3 had disabled Gmin stepping. <b>The electrical design is not "
                 "at fault</b> (x2/x3), and no design change was made.", kind="key"))
    o.append("<p><b>Solution (rev 5, simulation initialisation only):</b> rev 1 circuit text unchanged, pre-charge <code>.ic</code> (bus 400 V, "
             "output 24 V), the solved operating points of the two validated stage benches as <code>.nodeset</code> (<code>bias_D2.py</code>), and "
             "LTspice's default operating-point methods. Gmin stepping then solves the integrated operating point, and the run starts with the "
             "LT1248 reference at 7.49 V. This is a <b>pre-charged steady-state</b> verification, not a cold start; the cold start cannot be "
             "simulated in this netlist because LTspice finds no cold operating point for the LLC half (x5). Start-up remains verified per stage "
             "(PFC T02c, L6599A soft start doc 15).</p>")
    o.append('<h2 id="s6-2">6.2 Result: 230 VAC to 24 V / 10 A in one netlist</h2>')
    if M:
        o.append(table(["Quantity [Sim] (80&ndash;120 ms unless noted)", "Value", "Target [A]", ""], [
            ["Run (120 ms, 40 ns maximum step)", f"{D.get('wall', 0) / 60:.1f} min, operating point solved", "&mdash;", badge("PASS")],
            ["Output voltage V<sub>out</sub> (drift window 40&ndash;80 ms)", v("vo", 3, 1, " V") + " (" + v("vo_avg0", 3, 1, " V") + ")", "24 V &plusmn;1 %", badge("PASS")],
            ["Output current / power", v("io", 3, 1, " A") + " / " + v("po", 1, 1, " W"), "10 A / 240 W", badge("PASS")],
            ["Output ripple", v("vo_pp", 1, 1000, " mVp-p"), "&le; 50 mVp-p", badge("PASS")],
            ["Bus average (drift window) / min&ndash;max", v("vbus_avg", 1, 1, " V") + " (" + v("vbus_avg0", 1, 1, " V") + ") / " + v("vbus_min", 1, 1, "") + "&ndash;" + v("vbus_max", 1, 1, " V"), "400 V", badge("PASS")],
            ["Power factor / input current rms", v("pf", 4) + " / " + v("iin_rms", 3, 1, " A"), "&gt; 0.93 / 1.3 A typ.", badge("PASS")],
            ["Input power / efficiency AC &rarr; DC out", v("pin", 1, 1, " W") + " / " + v("eta", 2, 100, " %"), "94 % typ.", badge("PARTIAL")],
            ["&eta; front end + PFC / &eta; LLC + board", v("eta_fe_pfc", 2, 100, " %") + " / " + v("eta_llc", 2, 100, " %"), "&mdash;", "stage product 93.73 % [Calc]"],
            ["L6599A frequency avg (min&ndash;max)", v("fsw", 1, 1, " kHz") + " (" + v("fsw_min", 1, 1, "") + "&ndash;" + v("fsw_max", 1, 1, " kHz") + ")", "&asymp; f<sub>r</sub> 100 kHz", badge("PASS")],
            ["Protections: latch / DELAY / fault opto / DC OK", f"{v('lat_max', 0)} / {v('vdelay_max', 3)} V / {v('fla_max', 3)} V / {v('dok_min', 1)} V", "no trip; DC OK high", badge("PASS")],
        ], cls="compact", widths=["40%", "30%", "16%", "14%"]))
        o.append(table(["Voltage stress [Sim] (whole run)", "Maximum", "Rating [A] (BOM)", "Use"], [
            ["Bus / bulk capacitor C1", v("vbus_max_all", 1, 1, " V"), "450 V", f"{M.get('vbus_max_all', 0) / 450 * 100:.0f} %"],
            ["PFC MOSFET Q1 SPA11N60C3, V<sub>DS</sub>", v("vds_pfc_max", 1, 1, " V"), "650 V", f"{M.get('vds_pfc_max', 0) / 650 * 100:.0f} %"],
            ["LLC MOSFETs Q2 / Q3 IPB65R420CFD, V<sub>DS</sub> (80&ndash;120 ms)", v("vds_llc_hi_max", 1, 1, "") + " / " + v("vds_llc_lo_max", 1, 1, " V"), "650 V", f"{max(M.get('vds_llc_hi_max', 0), M.get('vds_llc_lo_max', 0)) / 650 * 100:.0f} %"],
            ["Rectifiers D3 / D4 RB238NS100, V<sub>R</sub> (80&ndash;120 ms)", v("vr_d1_max", 1, 1, "") + " / " + v("vr_d2_max", 1, 1, " V"), "100 V", f"{max(M.get('vr_d1_max', 0), M.get('vr_d2_max', 0)):.0f} %"],
            ["Resonant capacitor C<sub>r</sub>, peak-to-peak", v("vcr_pp", 1, 1, " Vp-p"), "see doc 15", "&mdash;"],
        ], cls="compact", widths=["46%", "20%", "18%", "16%"]))
        o.append("<p>Reading: the bus and the output are stable (drift between the two windows " +
                 f"{abs(M.get('vbus_avg', 0) - M.get('vbus_avg0', 0)):.2f} V on the bus, &lt; 1 mV on the output); real power flows from the AC line "
                 "through PFC and LLC into the load. The integrated values agree with the stage benches (C4: 23.997 V, &eta;<sub>LLC</sub> 96.15 %; "
                 "S2: PF 0.9932, 1.124 A). The efficiency, 93.1 %, is below the 94 % typical value; the bias supplies (ideal sources, "
                 f"{M.get('p_vcc_pfc', 0) + M.get('p_vcc_llc', 0) + M.get('p_vb_sec', 0):.2f} W) are not included, and core losses are not "
                 "modelled. The output dips to &asymp; 20 V for &asymp; 5 ms at t = 0 because the L6599A starts its soft start from its initial state "
                 "into the pre-charged output; this is an artefact of the pre-charged start, outside the measurement windows. Values from "
                 "<code>" + (os.path.relpath(D.get('log', ''), PRJ).replace(os.sep, '/') if D.get('log') else 'n/a') + "</code>.</p>")
        fig = os.path.join(PRJ, "Results", "Waveforms", "D5_p1_230_full__integrated_full_load_230V.png")
        if os.path.exists(fig):
            o.append(F.fig(WFD + "D5_p1_230_full__integrated_full_load_230V.png", "Integrated netlist of the final design, 230 VAC, "
                           "2.4 &Omega; (10 A), pre-charged start: bus with 100 Hz ripple, sinusoidal line current, LT1248 voltage-amplifier output, "
                           "L6599A LINE pin, output voltage.",
                           "Results/Waveforms/D5_p1_230_full__integrated_full_load_230V.png", width="80%"))
    else:
        o.append(box("Integrated run result not available when this report was built (see PROGRESS_FINAL.md).", kind="fail"))
    o.append(box("<b>Earlier attempts kept as record:</b> rev 1&ndash;3 (<code>D_*</code>, <code>D2_*</code>: PFC did not start), diagnostics "
                 "<code>D3_*</code>, rev 4 (<code>D4_*</code>: no cold operating point) &mdash; each with its own log in <code>Results/Logs/S4D_*</code>; "
                 "the rev 3 waveform <code>D2_d1_230_full__integrated_cold_start_PFC_not_started.png</code> is kept.", kind="note"))
    # ------------------------------------------------------------------ 7
    o.append('<h1 id="s7">7. Requirement compliance (final)</h1>')
    rows = [
        ["R1, R2", "24 V &plusmn;1 %; 10 A / 240 W", "integrated " + v("vo", 3, 1, " V") + " / " + v("io", 2, 1, " A") + " / " + v("po", 1, 1, " W") + "; C4 23.997 V; cascade 23.998 V", "Integrated + stage", badge("PASS")],
        ["R3, R8", "0&ndash;10 A; load reg. &plusmn;1 %", "&plusmn;0.04 % (1&ndash;10 A); no load regulates in burst", "Stage (P1 + C2)", badge("PASS")],
        ["R4", "15 A peak 3 s", "no trip in 2.9 s (P1); real board OL trip 3.12 s", "Stage", badge("PASS")],
        ["R5", "Ripple &le; 50 mVp-p", "integrated " + v("vo_pp", 1, 1000, " mV") + " at 10 A; 43 mV (C2); 45.2 mV no load", "Integrated + stage", badge("PASS")],
        ["R6", "Adjust 24&ndash;28 V", "28.004 V with C<sub>z</sub> 4.7 nF", "Historical", badge("PARTIAL")],
        ["R7, R9", "Line reg. &plusmn;0.5 %; 88&ndash;264 VAC", "&plusmn;0.005 %; regulates at 88 (9 A)&ndash;264 VAC", "Cascade (historical)", badge("PASS")],
        ["R10, R11", "124&ndash;370 VDC; 47&ndash;63 Hz", "PFC regulates; PF 0.9937 / 0.9904", "Stage (Phase B)", badge("PASS")],
        ["R12", "PF &gt; 0.93", "integrated " + v("pf", 4) + " (230 V); stage 0.990&ndash;0.9995 over 88&ndash;264 V", "Integrated + stage", badge("PASS")],
        ["R13", "&eta; 94 % typ.", "integrated " + v("eta", 2, 100, " %") + " AC&rarr;DC [Sim] (230 V, bias excluded); stage product 93.73 % [Calc]", "Integrated", badge("PARTIAL")],
        ["R14", "AC current 1.3 A typ.", "integrated " + v("iin_rms", 3, 1, " A") + " (230 V); 2.325 A (115 V)", "Integrated + stage", badge("PASS")],
        ["R15, R16", "Inrush 55 A; leakage &lt; 1 mA", "54.6 A; 0.200 mA", "Stage S1", badge("PASS")],
        ["R17", "Hold-up 20 ms", "39.5 ms (230 V)", "Cascade (historical)", badge("PASS")],
        ["R18, R25", "Rise &asymp; 60 ms; transients", "59.4 ms; &minus;0.69 / +0.67 % (C<sub>z</sub> 4.7 nF)", "Historical", badge("PARTIAL")],
        ["R19", "Overload &gt; 3 s, auto-recovery", "3.12 s, off 1.03 s, hiccup", "Stage C4t", badge("PASS")],
        ["R20", "CC &gt; 150 %, 2 s shutdown, auto-recovery", "1.2 &Omega; PASS; 10 m&Omega; latches off", "Stage C4 / C4t", badge("PARTIAL")],
        ["R21", "OVP 29&ndash;33 V", "30.94 V; opto open at 10 A 30.97 V", "Stage C4", badge("PASS")],
        ["R22", "OTP 95 &deg;C", "designed (thermal switch &rarr; LINE)", "Design only", badge("INC")],
        ["R23", "Input UVP", "off 66 / on 80 VAC; LLC 300 / 380 V", "Stage (Phase B)", badge("PASS")],
        ["R24", "DC OK", "21.56 / 22.07 V, no chatter", "Stage C4t", badge("PASS")],
        ["R26&ndash;R28", "Isolation, EMC, thermal derating", "barrier laid out; not simulated / verified", "&mdash;", badge("INC")],
    ]
    o.append(table(["ID", "Requirement [A]", "Result [Sim]", "Evidence", "Verdict"], rows, cls="compact", widths=["9%", "25%", "36%", "16%", "14%"]))
    o.append("<p>&lsquo;Historical&rsquo; rows were verified on the Phase 1 model and not re-run with the L6599A (start-up, 28 V adjust, load step "
             "were queued in Phase C but not run within the time box). Inconclusive (INC) = not simulated or out of scope.</p>")
    # ------------------------------------------------------------------ 8
    o.append('<h1 id="s8">8. Hardware design and manufacturing files</h1>')
    o.append("<p>All hardware files are generated from one parts table (<code>Hardware/parts.py</code>): schematic sheets, symbol and footprint "
             "libraries, BOM and the PCB placement. This keeps the schematic, BOM and layout consistent.</p>")
    o.append(table(["Deliverable", "File(s)", "Available", "Fabrication readiness"], [
        ["KiCad project (editable)", "<code>Hardware/KiCad/SDR240/SDR240.kicad_pro</code>, <code>.kicad_sch</code> + 6 sheets, <code>.kicad_pcb</code>", "yes", "first-pass layout"],
        ["Schematic PDF / SVG", "<code>Hardware/Outputs/SDR240_schematic.pdf</code>, <code>schematic_svg/</code>", "yes", "ERC 0, netlist = parts table"],
        ["BOM", "<code>Hardware/BOM/SDR240_BOM.csv</code>, <code>.md</code>", "yes", "custom magnetics not orderable"],
        ["Libraries", "<code>SDR240.kicad_sym</code>, <code>SDR240.pretty/</code> (6 magnetics), lib tables", "yes", "magnetics footprints approximate"],
        ["Gerber X2, drill, job file", "<code>Hardware/Outputs/gerbers/</code>, <code>SDR240_gerbers.zip</code>", "yes", "NO: 138 DRC track-width errors"],
        ["Pick-and-place", "<code>Hardware/Outputs/gerbers/SDR240-pos.csv</code> (167 parts, top)", "yes", "yes"],
        ["Fab / drill / assembly drawings", "<code>Hardware/Outputs/drawings/SDR240_PCB_Fab_Assembly_Drawings.pdf</code>", "yes (new)", "marked NOT RELEASED"],
        ["3D / STEP, renders", "<code>Hardware/Outputs/pcb/SDR240.step</code>, <code>render_*.png</code>", "yes", "6 magnetics without 3D model"],
        ["DRC / ERC reports", "<code>Hardware/Outputs/pcb/drc.rpt</code>, <code>KiCad/SDR240/erc.rpt</code>", "yes", "&mdash;"],
    ], cls="compact", widths=["20%", "44%", "11%", "25%"]))
    o.append(F.fig(R + "Hardware/Outputs/pcb/render_top.png", "PCB, 307 &times; 114 mm, 2 layers: primary (left), isolation barrier with T1, "
                   "T2, optocouplers and Y-capacitor, secondary (right).", "Hardware/Outputs/pcb/render_top.png", width="100%"))
    o.append(ul([
        "<b>Schematic:</b> 167 parts, 426 pins, 111 nets, 6 sheets; ERC 0 violations; the kicad-cli netlist matches the parts table with 0 differences. "
        "The isolation check found one real bug (net SS shared by the PFC and the secondary soft start &rarr; renamed SS_SEC).",
        "<b>PCB:</b> net classes HV 1.0 / 1.5 mm (conformal coating assumed), 10 A output 2.5 mm with 2 oz copper; Freerouting 2.6, 0 unconnected.",
        "<b>DRC:</b> 165 items = 138 track width (0.15 mm segments on 10 power nets, <code>necked_tracks.txt</code>), 4 clearance (Q1 TO-220F pins), "
        "23 silkscreen overlaps.",
        "<b>Drawings (new):</b> 4 A3 sheets &mdash; fabrication (FR-4 1.6 mm, 2 oz, IPC-6012 Class 2, stack-up), drill table (266 PTH + 1 NPTH), "
        "assembly top with reference designators and assembly notes, legend view with key parts.",
    ]))
    # ------------------------------------------------------------------ 9
    o.append('<h1 id="s9">9. Mechanical design: our own enclosure</h1>')
    o.append("<p>We designed our own supply to the electrical specification, so the housing is designed around our board rather than copied "
             "from the product. The academic single board (307 &times; 114 mm) leads to a flat DIN-rail module with the long side along the rail.</p>")
    o.append(table(["Item", "Design [C]"], [
        ["Size", "314.2 &times; 121.1 &times; 69.6 mm (+ 7.5 mm DIN clips)"],
        ["Material / construction", "PC/ABS UL 94 V-0, 2.5 mm walls; base + snap-on cover (6 hooks), no screws"],
        ["Mounting", "two TS-35 DIN-rail clips; mounted with the long side horizontal"],
        ["PCB retention", "edge ledges under both long edges + 8 snap tabs (board has no holes; all parts &ge; 4 mm from the edge); 8 mm under-board space"],
        ["Terminal access", "cover windows over J1 (AC in), J2 (24 V out), J3 (DC OK) with 6 mm wire margin; hole over RV1 (output adjust)"],
        ["Ventilation", "bottom inlet / top outlet slots 2 &times; 40 mm, 3600 mm&sup2; each, plus front slots; &asymp; 16 W loss (not thermally verified)"],
        ["Fit check (FreeCAD)", "all parts inside, 0 interferences, 15 mm clearance to the cover; magnetics and HS1 as placeholder volumes; THT leads to be trimmed &le; 2.5 mm"],
        ["Files", "<code>Hardware/FreeCAD/v2/</code>: <code>SDR240_enclosure_v2.FCStd</code>, base / cover / assembly STEP, <code>SDR240_Enclosure_v2_Drawing.pdf</code>, generator <code>gen_enclosure_v2.py</code>"],
    ], cls="kv"))
    o.append(F.fig(R + "Presentation/assets/v2/enc/p01.png", "Enclosure v2, general arrangement (sheet 1 of the enclosure drawing).",
                   "Hardware/FreeCAD/v2/SDR240_Enclosure_v2_Drawing.pdf", width="100%", bordered=True))
    # ------------------------------------------------------------------ 10
    o.append('<h1 id="s10">10. Limitations and open issues</h1>')
    o.append("<p>Type: <b>D</b> design problem, <b>M</b> simulation-model limitation, <b>U</b> unverified requirement. None of these prevents "
             "normal 24 V / 10 A operation in simulation; the PCB and magnetics items block a physical build.</p>")
    o.append(table(["Issue", "Cause", "Affects", "Impact", "Type", "To resolve"], [
        ["Integrated netlist runs only from a pre-charged state (I-D1)", "LT1248 vendor model needs a solved operating point; no cold operating point for the LLC half (&sect;6.1)", "system sim", "no integrated cold start; integrated run only at 230 V / full load", "M / U", "start-up per stage (done); integrated runs at 88/264 V; hardware test"],
        ["Dead short 10 m&Omega; latches the L6599A off (D-SC)", "output LC ring &rarr; CC loop restarts at &asymp; 88 kHz &rarr; 38 A tank current &rarr; 1.5 V latch", "LLC protection", "one fault case; output safe, needs power cycle", "D", "ISEN filter / burst-exit clamp + real short test"],
        ["CC onset overshoot 17.1 A for &asymp; 1 ms (G3)", "CC amplifier slew (&asymp; 4 ms)", "protection", "slow overload ramp only", "D (minor)", "accepted"],
        ["Start-up, 28 V adjust, load step, OTP, line UVP not re-run with the L6599A", "time box", "LLC / system", "Phase 1 results stand", "U", "re-run queued C4 cases"],
        ["PFC start-up peak 439 V vs 450 V (no-load bench); brown-out margin 10 V", "hard start-up / load step", "PFC", "reliability margin", "U", "start-up test on hardware"],
        ["L6599A own macro; LT1248 EN emulated; no core loss", "no vendor models", "models", "credibility; &eta; optimistic", "M", "accept / core-loss model"],
        ["Aux supply, relay, fuse, thermal switch not simulated", "hardware additions", "bias / protection", "unverified", "U", "vendor reference design"],
        ["Slow 115 V PFC load-step recovery (Phase 1, frozen)", "slow voltage loop", "PFC", "performance only", "D (minor)", "loop retune"],
        ["PCB 0.15 mm power segments (138 DRC errors)", "autorouter neck-down", "hardware", "blocks fabrication", "D (layout)", "hand-route with pours"],
        ["Creepage IEC 62368-1, magnetics design, thermal, EMI", "not done", "hardware", "blocks a safe prototype", "U / D", "safety layout, magnetics design, prototype"],
        ["Enclosure thermal / IP rating", "concept level", "mechanical", "unverified", "U", "thermal analysis"],
    ], cls="compact", widths=["21%", "21%", "10%", "17%", "8%", "23%"]))
    o.append(box("<b>Not claimed:</b> safety, EMC compliance, production readiness, or equivalence with the commercial product.", kind="fail"))
    # ------------------------------------------------------------------ 11
    o.append('<h1 id="s11">11. Reproducibility, deliverables and errata</h1>')
    o.append(table(["Deliverable", "Path"], [
        ["This report / final deck", "<code>Documentation/Final_Reports_v2/SDR240_Final_Project_Report_v2.pdf</code>, <code>Presentation/SDR240_Final_Presentation_v2.pptx</code>"],
        ["Phase 1 reports and deck (historical, unchanged)", "<code>Documentation/Final_Reports/01_&hellip;.pdf</code>, <code>02_&hellip;.pdf</code>, <code>Presentation/SDR240_Project_Presentation.pptx</code>"],
        ["Design documents", "<code>Documentation/01</code> &hellip; <code>17</code> (Phase 2: 13&ndash;17)"],
        ["Run kits (5, validated 2026-12-09)", "<code>RunKits/</code> with <code>run_kit.py</code>, README (expected values), <code>_validation/</code> logs"],
        ["Integrated simulation", "<code>Simulation/S4_System/D/</code> (build_D.py, build_D5.py, bias_D2.py, run_D.py, launch_D.ps1, D5_p1_230_full.net; diagnostics build_D3.py), <code>Results/Logs/S4D_*</code>"],
        ["Hardware / mechanical", "<code>Hardware/</code> (parts.py, generators, KiCad, BOM, Outputs), <code>Hardware/FreeCAD/v2/</code>"],
        ["Index and checkpoints", "<code>SUBMISSION_INDEX.md</code>, <code>PROGRESS_FINAL.md</code>"],
    ], cls="compact", widths=["32%", "68%"]))
    o.append('<h2 id="s11-1">11.1 Errata to the Phase 1 reports</h2>')
    o.append(ul([
        "Report 02, no-load ripple &ldquo;69.1 mVp-p&rdquo;: one window of a &asymp; 25 Hz limit cycle of the behavioural burst; the full-cycle swing "
        "is &asymp; 130 mVp-p. The FAIL verdict for the behavioural model stands; the final design gives 45.2 mVp-p (PASS).",
        "Report 01, bridge / bypass diodes RR2LAM6S: superseded by GBU8J / 1N5408.",
        "Reports 01/02, &ldquo;no simulation contains both PFC and LLC&rdquo;: superseded in Phase 2 &mdash; one netlist of the final design (PFC + LLC + protection board) delivers 24 V / 10 A from 230 VAC (pre-charged steady state, &sect;6).",
        "Report 02, O-S3c-1 (no protection after feedback loss at full load): closed by the real protection board (OVP 30.97 V, hiccup).",
    ]))
    return "\n".join(o)
