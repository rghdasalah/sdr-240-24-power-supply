"""make_deck_v2.py - builds build_deck_v2.js = v1 deck script (sections up to S4, patched) + deck_v2_tail.js.
v1 files (build_deck.js, SDR240_Project_Presentation.pptx) are only read. Every patch is asserted.
Run:  py -3.14 -I make_deck_v2.py   then   node build_deck_v2.js  (NODE_PATH = deck_src/node_modules)"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "build_deck.js"), encoding="utf-8").read()
cut = src.index("// =====================================================================\n// SECTION RESULTS")
head = src[:cut]


def rep(old, new, n=1):
    global head
    assert head.count(old) == n, (old[:60], head.count(old))
    head = head.replace(old, new)


rep('path.join(ROOT, "Presentation", "SDR240_Project_Presentation.pptx")', 'path.join(ROOT, "Presentation", "SDR240_Final_Presentation_v2.pptx")')
rep('pres.title = "Mean Well SDR-240-24 - LTspice simulation project";', 'pres.title = "SDR-240-24 type power supply - final project presentation (v2)";')
rep('  ref: { c: "4A5568", t: "References" },\n', '  ref: { c: "4A5568", t: "References" },\n  p2: { c: "0F6E6E", t: "Phase 2 · real parts" },\n'
    '  sys: { c: "2D7A4A", t: "Integrated sim" },\n  hw: { c: "5B4B8A", t: "Hardware" },\n')
# era label under the stage tag: which design version a slide shows
rep("let SN = 0;\n", 'let SN = 0;\nlet ERA = null;\nconst ERAS = { p1: ["PHASE 1 · HISTORICAL", "8A5A00"], p1u: ["PHASE 1 · UPDATED IN PH. 2", "8A5A00"], '
    'cur: ["CURRENT DESIGN", "1E7B45"], p1m: ["PHASE 1 MODEL", "8A5A00"] };\n')
rep('  if (source) s.addText(rich("Source: " + source', '  if (ERA) s.addText(ERAS[ERA][0], { x: 10.6, y: 0.9, w: 2.7, h: 0.26, fontSize: 9.5, bold: true, color: ERAS[ERA][1], align: "center", valign: "middle", margin: 0, isTextBox: true });\n'
    '  if (source) s.addText(rich("Source: " + source')
# title slide
rep('"A stage-by-stage LTspice simulation of a 240 W, 24 V / 10 A DIN-rail power supply with active PFC"',
    '"Final project: design, LTspice simulation and hardware files of a 240 W, 24 V / 10 A DIN-rail supply with active PFC"')
rep('["S4", "One-way cascade: real PFC bus → LLC", ST.s4.c]];', '["P2", "Real ICs (L6599A), protection board, integrated sim, PCB, enclosure", ST.p2.c]];')
rep('"LTspice 26.1.1 · all results from archived LTspice logs · December 2026"', '"Version 2 (final) · Phase 1 + Phase 2 · LTspice 26.1.1, KiCad 10, FreeCAD 26.3 · all results from archived logs · December 2026"')
rep("The full integrated simulation did not converge in reasonable time; I say that openly and show what replaced it.",
    "Phase 2 replaced the behavioural controller and protections by real ICs, built and ran one integrated netlist of the final design (its PFC start-up is still open) and produced the hardware files.")
# agenda
a0 = head.index("  const items = [\n    [\"1\", \"Assignment and approach\"")
a1 = head.index("  ];\n", a0) + 5
head = head[:a0] + """  const items = [
    ["1", "Assignment and approach", "What was asked; Phase 1 and Phase 2", ST.intro.c],
    ["2", "Datasheet and architecture", "Requirements R1–R28, topology, block diagram", ST.ds.c],
    ["3", "S1 front end · S2 PFC", "EMI, inrush, LT1248 boost PFC, 400 V bus", ST.s2.c],
    ["4", "S3 LLC power stage + feedback", "Tank design, ZVS, LT1431 + PC817 loop", ST.s3a.c],
    ["5", "S3c / S4 (Phase 1, historical)", "Behavioural protections, one-way cascade", ST.s4.c],
    ["6", "Phase 2: real parts", "PFC fixes, L6599A LLC, real protection board", ST.p2.c],
    ["7", "Integrated simulation", "One netlist of the final design: what runs, what is open", ST.sys.c],
    ["8", "Hardware", "Schematic, BOM, PCB, drawings, enclosure", ST.hw.c],
    ["9", "Final results", "Requirement status and evidence chain", ST.res.c],
    ["10", "Limitations", "Design problems vs model limits vs unverified", ST.lim.c],
    ["11", "Interview Q&A", "Short technical answers", ST.qa.c],
    ["12", "Deliverables", "Where every file is", ST.ref.c],
  ];
""" + head[a1:]
rep('const col = i < 7 ? 0 : 1, row = i < 7 ? i : i - 7;', 'const col = i < 6 ? 0 : 1, row = i < 6 ? i : i - 6;')
rep('"Use this slide to set expectations: 13 parts, every stage explained with its circuit, calculations, waveforms and the honest status of each requirement."',
    '"Phase 1 = behavioural stage models (historical, labelled on each slide). Phase 2 = the final design with real ICs, integrated simulation and hardware files."')
# evidence legend: levels of evidence
rep("**Two levels of evidence.** Stage results come from the stage benches (S1–S3c). System results come from the S4 one-way cascade (real PFC bus replayed into the LLC). **No simulation contains both PFC and LLC running together** — the integrated run did not converge (L-S4-1).",
    "**Labels.** Each slide says whether it shows the CURRENT design or PHASE 1 (historical / updated in Phase 2). **System evidence:** stage benches with real ICs + Phase 1 one-way cascade; the integrated netlist of the final design runs but its PFC does not start (open).")
# era per section
for marker, era in (("// SECTION: ARCHITECTURE", "p1m"), ("// SECTION S1", "p1u"), ("// SECTION S2", "p1u"), ("// SECTION S3a", "cur"),
                    ("// SECTION S3b", "p1u"), ("// SECTION S3c", "p1"), ("// SECTION S4", "p1")):
    rep(marker + "\n// =====================================================================\n",
        marker + "\n// =====================================================================\nERA = \"" + era + "\";\n")
# component / statement updates inside Phase 1 slides
rep('[4.45, 1.45, "Bridge", "4 × RR2LAM6S", ST.s1.c]', '[4.45, 1.45, "Bridge", "GBU8J (Phase 2)", ST.s1.c]')
rep('"Standard recovery, V_F ≈ 0.91 V at 2 A; model I_ave 2 A (ratings not enforced in SPICE)"',
    '"**Phase 2: replaced by the GBU8J bridge** (hot restart 147.6 A > 50 A I_FSM). Phase 1 model: V_F ≈ 0.91 V at 2 A"')
rep('— limitation **L-S4-1**.", 9.95, 4.52, 2.85, 2.3, { fontSize: 12.5 });', '— **L-S4-1 root cause found in Phase 2** (floating secondary; Y-cap): see the integrated simulation section.", 9.95, 4.52, 2.85, 2.3, { fontSize: 11.5 });')
rep('"**Open issue O-S3b-1:**', '"**Phase 1 issue O-S3b-1 (closed in Phase 2: 45.2 mV with the L6599A):**')
rep('"The integrated PFC + LLC run did not converge. The validated alternative: a sequential, one-way coupled cascade of the frozen stages"',
    '"Phase 1 (historical): the integrated run did not converge, so the frozen stages were coupled as a one-way cascade. Superseded by the integrated simulation of the final design (Phase 2)"')

tail = open(os.path.join(HERE, "deck_v2_tail.js"), encoding="utf-8").read()
out = os.path.join(HERE, "build_deck_v2.js")
open(out, "w", encoding="utf-8").write("// GENERATED by make_deck_v2.py from build_deck.js (v1, unchanged) + deck_v2_tail.js. Do not edit by hand.\n" + head + tail)
print(out)
