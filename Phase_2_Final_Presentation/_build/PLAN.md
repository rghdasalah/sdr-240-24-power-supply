# Phase 2 final presentation — working plan and evidence map (internal, not a slide)

Started 2026-12-10. Resume from the CHECKPOINT list at the bottom.

## Revision facts (verified from project files)
- Final approved design = Phase 2 final: front end + LT1248 PFC with Phase B fixes (B1b Dvac, B2 EN line sense, B3 LINE 380/300 V),
  L6599A LLC (Phase C2), real secondary protection board C4SEC (Phase C4). Hardware parts table Hardware/parts.py = same values.
- Integrated simulation of the FINAL design = Phase D rev 5 (S4_System/D/D5_p1_230_full.net), 230 VAC 50 Hz, 2.4 ohm, 120 ms,
  PRE-CHARGED start (.ic + nodeset). Wired schematic Simulation/Final_Integrated_Schematic/SDR240_Final_Integrated_System.asc is
  netlist-identical (134/134 elements) and re-run: 48/48 measurements match. Cold start = open model limitation I-D1.
- Older system evidence (Phase 1 one-way cascade S4, behavioural LLC) = NOT used as final-system evidence.
- Line range 88-264 VAC + hold-up only from Phase 1 cascade / stage benches -> mention as stage evidence only.

## Key numbers (source)
- D5 [Sim]: Vo 23.997 V, Io 9.986 A, Po 239.3 W, Pin 257.0 W, eta 93.13 %, PF 0.9931, THD 5.2 %, ripple 28.0 mVp-p,
  bus 399.7 V (387.0-406.9), fsw 100.5 kHz, eta_fe_pfc 96.83 %, eta_llc 96.17 %, Iin 1.125 A rms. (PROGRESS_FINAL.md, D5 log)
- C4t (real time scale, no switching): OL 13 A trip 3.119 s, off 1.030 s; CC trip 2.040 s, off 1.059 s; OVP 30.94 V hiccup,
  DELAY max 4.56 V; DC OK 21.557/22.068 V (doc 15 §4.2)
- C4 switching: p0_full 23.997 V 43.4 mVp-p 100.9 kHz eta 96.13 %; e2_cc12 CC 15.5 A (timers x0.025); e3b OVP 30.97 V;
  dead short 10 mohm latches (limitation D-SC)
- PFC final (doc 14): PF 0.993 @230 V; start-up peak 439 V < 450 V OVP; brown-out off 66 / on 80 VAC; LINE 380/300 V
- No-load ripple 45.2 mVp-p (C2_b3_noload_169, PNG only, RAW deleted)

## Live demos (decided)
1. Overload timer (C4t_t1_ovl13) ~5 s   2. OVP hiccup (C4t_t4_ovp) ~4 s
3. LLC stage at 400 V / 10 A with L6599A + protection board (C4_p0_full) ~10 min, fallback RAW of the same schematic
4. Integrated system (Final_Integrated_Schematic .asc) — fallback RAW only (35-50 min run)
Wired copies built with a copy of the Final_Integrated_Schematic generator framework; equivalence by LTspice -netlist vs source.

## Slide plan (sections)
1 Title | 2 Phase1->Phase2, system at a glance | 3 Protection: architecture, OL, CC/short, OVP, brown-out, status |
4 Integrated: overview, focus views, conditions, results, graphs | 5 Stages: front end, PFC, LLC, control/feedback |
6 Live demos | 7 Decisions per stage | 8 Physical components | 9 PCB + manufacturing | 10 Enclosure | 11 Status

## CHECKPOINT
- [x] graphs from RAW   - [x] demos built+equivalent+run (ovl 2.3 s, ovp 1.7 s, llc 581 s: 23.997 V 43.4 mV 100.88 kHz 96.12 %)   - [x] other figures (prep_figures.py, icons, copper SVG)   - [x] deck build (56 slides)   - [x] QA (PowerPoint render, all slides)   - [x] reports (index, demo verification, validation) — COMPLETE 2026-12-10
