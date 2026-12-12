"""Targeted QA fixes to deck_src/build_deck.js (each replacement must match exactly once).
Re-running is safe: already-applied edits are detected and skipped."""
import sys
P = r'C:\Users\pc\Desktop\SDR-240-24-Project\Presentation\deck_src\build_deck.js'
src = open(P, encoding='utf-8').read()
EDITS = [
    ('output path override (working copy)',
     'const OUT = path.join(ROOT, "Presentation", "SDR240_Project_Presentation.pptx");',
     'const OUT = process.env.DECK_OUT || path.join(ROOT, "Presentation", "SDR240_Project_Presentation.pptx");'),
    ('global: long slide titles stay on one line',
     's.addText(title, { x: 0.5, y: 0.28, w: 10.4, h: 0.72, fontFace: "Cambria", fontSize: 28,',
     's.addText(title, { x: 0.5, y: 0.28, w: 10.4, h: 0.72, fontFace: "Cambria", fontSize: title.length > 62 ? 21 : title.length > 56 ? 23 : title.length > 50 ? 25 : 28,'),
    ('S58 divider title fits one line',
     's.addText(title, { x: 0.8, y: 3.0, w: 11.5, h: 1.0, fontFace: "Cambria", fontSize: 40,',
     's.addText(title, { x: 0.8, y: 3.0, w: 11.5, h: 1.0, fontFace: "Cambria", fontSize: title.length > 40 ? 34 : 40,'),
    ('S7 hold-up numbers aligned with doc 02',
     '20 ms at ≈ 251 W from 388 V to 300 V needs ≈ 160 µF',
     '20 ms at ≈ 249 W from 390 V to 300 V needs ≈ 160 µF'),
    ('S12 85 min arithmetic',
     '{ t: "≈ 58 s/ms → 100 ms ≈ 85 min, test set ≈ 8–9 h", v: "FAIL" }',
     '{ t: "≈ 58 s/ms (≈ 50 outside warning bursts) → 100 ms ≈ 85 min, test set ≈ 8–9 h", v: "FAIL" }'),
    ('S49 85 min arithmetic',
     '["Cost", "≈ 58 s per simulated ms (stop rule: 15 s/ms) → 100 ms ≈ 85 min; full test set ≈ 8–9 h"]',
     '["Cost", "≈ 58 s per simulated ms (≈ 50 s/ms outside warning bursts; stop rule 15 s/ms) → 100 ms ≈ 85 min; full test set ≈ 8–9 h"]'),
    ('S19 stray markdown asterisks',
     'sets only the *amplitude* of the current reference',
     'sets only the amplitude of the current reference'),
    ('S22 chart labels with 2 decimals',
     'barDir: "col", chartColors: [ST.s2.c], showValue: true, dataLabelPosition: "outEnd",',
     'barDir: "col", chartColors: [ST.s2.c], showValue: true, dataLabelFormatCode: "0.00", dataLabelPosition: "outEnd",'),
    ('S36 type II/III table tagged as calculation',
     'table(s, ["Structure", "Best |1+T(100 Hz)| with PM ≥ 45° everywhere", "230 V ripple"], [',
     'table(s, ["Structure [Calc]", "Best |1+T(100 Hz)| with PM ≥ 45° everywhere", "230 V ripple (predicted)"], ['),
    ('S37 burst callout width',
     'callout(s, "Burst: stop above f_max +5 %, restart −5 %", 4.45, 0.88, 2.6, 0.5,',
     'callout(s, "Burst: stop above f_max +5 %, restart −5 %", 4.45, 0.88, 2.95, 0.5,'),
    ('S41 OVP divider callout width',
     'callout(s, "OVP divider 114 k / 10 k: 31 V → 2.5 V", 0.55, 0.82, 2.4, 0.6,',
     'callout(s, "OVP divider 114 k / 10 k: 31 V → 2.5 V", 0.55, 0.82, 2.75, 0.6,'),
    ('S51 .ic callout width',
     'callout(s, "Start from .ic (first ms not measured)", 0.62, 3.05, 1.95, 0.55,',
     'callout(s, "Start from .ic (first ms not measured)", 0.62, 3.05, 2.3, 0.55,'),
    ('S53 hold-up callout width',
     'callout(s, "V_out < 23.76 V after **39.5 ms**, bus 223 V", 5.3, 2.6, 2.5, 0.55,',
     'callout(s, "V_out < 23.76 V after **39.5 ms**, bus 223 V", 5.3, 2.6, 2.85, 0.55,'),
    ('S16 stiff-source callout moved off the inrush pulse',
     'callout(s, "230 V, stiff source: **54.6 A** (datasheet 55 A) [Sim]", 3.0, 3.15, 2.6, 0.55,',
     'callout(s, "230 V, stiff source: **54.6 A** (datasheet 55 A) [Sim]", 3.35, 3.1, 2.95, 0.55,'),
]
ok = True
for name, old, new in EDITS:
    n_old, n_new = src.count(old), src.count(new)
    if n_old == 1:
        src = src.replace(old, new); print('APPLIED ', name)
    elif n_old == 0 and n_new == 1:
        print('already  ', name)
    else:
        print('PROBLEM  %s (old x%d, new x%d)' % (name, n_old, n_new)); ok = False
if not ok:
    sys.exit('nothing written')
open(P, 'w', encoding='utf-8', newline='').write(src)
print('written')
