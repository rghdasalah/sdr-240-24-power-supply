# Final-delivery checkpoint (academic submission plan agreed 2026-12-08)

Resume from here after any interruption. Phase C details: `Simulation/S3_LLC/C/PROGRESS_C.md`.

## Plan (must-have unless marked)
| Step | Output | Status |
|---|---|---|
| M1 Close Phase C | doc 15 §3.5, §4, §5 written; C_SS confirmation runs (should-have) in background | §4.6 pending run results |
| Run kits | `RunKits/` (5 kits, `run_kit.py`, README) via `Simulation/Tools/make_runkits.py` | done; full validation run pending |
| Parts table | `Hardware/parts.py` (167 parts, sim-only list) | done |
| BOM | `Hardware/gen_bom.py` → `Hardware/BOM/SDR240_BOM.{csv,md}` | done (regenerate after any parts.py change) |
| KiCad schematic | generated `.kicad_sch` per sheet, label-connected, ERC | waiting for KiCad install |
| PCB | KiCad Python placement + Freerouting + DRC + Gerbers | pending |
| 3D | KiCad STEP + FreeCAD DIN enclosure | pending |
| Report addendum | Phase 2 addendum + requirements/limitations table | pending |

## Tools
- Installers downloaded to `Tools_ext/` (winget hung at 0 bytes; direct download with SHA256 check). JRE 21 portable zip + `freerouting.jar` (no install).

## Decisions
- C_SS = 0.47 µF in the hardware table (doc 15 §4.5) pending `e2s_css47`; fall back to 0.22 µF or document D-SC as a limitation.
- Schematic style: label-connected, functionally grouped sheets (same style as `Simulation/Schematics/`), one sheet per stage.
- Pinouts marked "to verify" in parts.py: LT1431, LT1004, LTC6702, TNY285 (generated from model node order / typical pinout).

## 2026-12-08 21:50 checkpoint
- C_SS: e2s_css47 FAIL (still latches, ILr pk 38.5 A, lat_max 1). t08_css47 and e2s_css22 are running (runs/runner_20261208-211026.out).
- Hardware/gen_fp.py writes 6 custom magnetics footprints to KiCad/SDR240/SDR240.pretty (placeholder pin positions [D]).
- Hardware/gen_pcb.py (pcbnew API): primary/secondary flood-fill classification, cluster placement, barrier column, keep-out, DSN export, net classes in .kicad_pro. NOT RUN YET (waiting for KiCad).
- Hardware/FreeCAD/gen_enclosure.py: datasheet enclosure 63x125.2x113.5 + layout envelope + board STEP fit check. NOT RUN YET.
- Installers: Tools_ext/pdl.sh is downloading kicad.exe -> jre21.zip -> freerouting.jar -> freecad.exe (background).

## 2026-12-08 22:20 checkpoint
- KiCad 10.0.8 installed (C:/Program Files/KiCad/10.0); JRE 21 at Tools_ext/jre; freerouting.jar at Tools_ext. FreeCAD still downloading.
- Schematic: ERC 0 violations; kicad-cli netlist == parts.py (check_netlist.py: 167 parts, 426 pins, 111 nets, 0 differences).
  Library tables: gen_libtables.py (SDR240.kicad_sym, sym-lib-table, fp-lib-table). Pages A3/A2 (smallest that fits).
- BUG FOUND + FIXED: net "SS" was used both by the PFC soft start (U1 pin 13, primary) and the TL431 soft start
  (CSSF3/DSS3/RSS3, secondary) -> global label merged them = primary-secondary short. Secondary net renamed SS_SEC.
  Found by the PCB isolation flood fill. All other cross-sheet nets checked: intentional.
- PCB: gen_pcb.py -> 307 x 114 mm 2-layer, primary | barrier (T1,T2,U3,U5,U12,CYISO1, 5 mm keep-out) | secondary.
  Net classes: HV_400V (2.5 mm clr, 1.5 mm track; THT-pad nets only), OUT_10A (3 mm), GND_PRI/GND_SEC 0.6 mm.
  Freerouting running (KiCad/SDR240/freerouting.log). Next: import_ses.py (KiCad python), bash make_outputs.sh.

## 2026-12-08 22:55 checkpoint
- Phase C CLOSED: D-SC = limitation (doc 15 §4.6). parts.py CSS2 back to 2.2u; BOM/schematic regenerated, ERC 0, netlist match.
- FreeCAD 26.3 portable at Tools_ext/freecad (installer UAC cancelled twice -> portable .7z + 7zr.exe). Enclosure done
  (Hardware/FreeCAD/*.step, .FCStd, enclosure_fit.txt: board 307x114 does NOT fit 63x125x113).
- Freerouting rerun with max_passes 100 (its config %LOCALAPPDATA%/Temp/freerouting/freerouting.json overrides -mp).
- Doc 16 drafted (Documentation/16_Hardware_KiCad_FreeCAD.md); §4.3 routing/DRC and §7 to fill.

## 2026-12-09 00:45 checkpoint — plan status
- Phase C CLOSED (doc 15 §4.6). Hardware DONE: schematic, BOM, PCB routed (Freerouting 2.6, 0 unconnected; necked
  power segments documented as must-fix), Gerbers zip, STEP, renders, enclosure. Doc 16 complete. Doc 17 (Phase 2
  summary, requirement status, erratum for report 02 no-load ripple, deliverables index) written.
- Remaining: run-kit validation running in background -> RunKits/_validation/validate_*.log; then fill run times in
  RunKits/README.md if they differ.

## 2026-12-09 02:15 checkpoint — ALL PLAN STEPS DONE
- Run kits VALIDATED (RunKits/_validation/*.log): every kit reproduces its documented values; README updated with
  run times, S2_T02 note (pre-B1b wind-up) and disk-space note; run_kit.py gained --clean and .net/.asc de-dup.
- Disk C: was full (0 MB) from validation .raw files -> deleted only those (regenerable). 3.9 GB free.
  Simulation/ holds ~90 GB of .raw (S3_LLC/C ~35 GB): deletion needs the user's decision (asked 2026-12-09).

## 2026-12-09 13:15 checkpoint — FINAL-STAGE PLAN (user approved 2026-12-09)
Order: (1) Phase D integrated sim of the FINAL design [background], (2) own enclosure design, (3) fab/assembly
drawings, then NEW final deck + NEW final reports (v2 files; existing deck/PDFs stay unchanged).
Not reopened: dead short (D-SC), PCB routing/necked tracks, magnetics design.
- Phase D: Simulation/S4_System/D/build_D.py (final PFC = T01c2 + ovp_sep + B1b Dvac + B2 EN; final LLC = build_C4.c4_base;
  PFC re-referenced: PGND->0, neutral->NEUT; Cyiso 2.2n added; Rcm 10M solver aid). Runner run_D.py / launch_D.ps1
  (copies of run_C), state run_state_D.json, logs Results/Logs/S4D_*. Cases: d0_smoke (2 ms), d1_230_full (6 cycles, 120 ms,
  measure last 2 cycles). Time box: if d1 fails or > 3 h, report and decide; no debugging cycle.
- Disk: C: 11 GB free at start of this step. RAW deletion still NOT approved.

## 2026-12-09 13:30 checkpoint
- Phase D: first smoke (13:13) stuck in op (source stepping): cause found = LTspice treats X§U1 (LT1248) and XU1 (L6599A)
  as the same instance "U1". Fixed (LT1248 -> X§UP, dup check strips §). Fixed run queued (runner_20261209-131805.out,
  --wait, stop on first failure); old one ends at its 1800 s timeout ~13:43 (not killed: stopping processes needs the user).
- Enclosure v2 DONE: Hardware/FreeCAD/v2/ (gen_enclosure_v2.py, dump_fp.py, FCStd, base/cover/assembly STEP, report,
  SDR240_Enclosure_v2_Drawing.pdf 2 sheets). 314.2 x 121.1 x 69.6 mm + DIN clips, 0 interferences, 15 mm cover clearance.
  v1 files in Hardware/FreeCAD/ unchanged (history).
- Drawings DONE: Hardware/make_drawings.sh + make_drawings.py -> Hardware/Outputs/drawings/SDR240_PCB_Fab_Assembly_Drawings.pdf
  (4 A3 sheets: fab, drill, assembly top, legend + key parts; banner NOT RELEASED). Sources in Outputs/drawings/src/.
- Next: new deck v2 + new final report v2 + SUBMISSION_INDEX.md (existing deck/PDFs untouched).

## Checkpoint 2026-12-09 14:10
- Phase D smoke run #2 (U1 clash fixed, X§UP) ALSO failed the DC operating point (Direct Newton + Gmin failed, source stepping hung until the 1800 s timeout). So the clash was not the only cause; the combined OP is hard for the solver.
- Fix (time-boxed, no design change): build_D.py rev 2 → `.tran 0 {tstop} 0 40n uic`, and the LLC .nodeset is turned into a second .ic line (uic ignores .nodeset). The pre-change copy is in the scratchpad only. Relaunch after the queued runner exits (~14:13).
- If the uic smoke also fails: stop Phase D, report the result as "not converged / time-boxed", and the deck and report show n/a with the stage-bench evidence.
- Done: v2 deck generator (Presentation/deck_src/make_deck_v2.py + deck_v2_tail.js → build_deck_v2.js, 83 slides, test build OK); v2 report (Documentation/Final_Reports_v2/_build/doc3.py + build_v2.py, 15 pages, TOC OK); SUBMISSION_INDEX.md; export_waveforms.py Phase D job; memory updated.
- Remaining: Phase D run → export waveform → final builds of the deck (Presentation/SDR240_Final_Presentation_v2.pptx) and the report → QA.

## Checkpoint 2026-12-09 14:20 — Phase D time box reached, decision needed
- Run 3 (uic, nodeset→ic): failed in 2.4 s, "Time step too small; initial timepoint: trouble with instance xs:xa1:M1" (LT1638 macro on the protection board cannot start from zero internal nodes). build_D.py restored to the pre-uic version (rev 1, X§UP fix kept).
- Runs 1–2 (normal OP): Direct Newton + Gmin failed, source stepping did not finish in 30 min. The .ic lists equal the validated S2-B and C4 benches.
- Logs: Results/Logs/S4D_D_d0_smoke_FAILED_20261209-1343.log, S4D_D_d0_smoke_FAILED_20261209-1413.log (×2, the second is the uic run).
- Time used on Phase D runs ≈ 1 h 10 min. Options for the user: (A) stop, document as attempted/not converged (stage benches + A0 integrated demo remain the evidence); (B) ≤ 1.5 h more: two-step start (LLC-only OP → .savebias → integrated .loadbias) or a long source-stepping run (3 h cap, background).

## Checkpoint 2026-12-09 14:55 — FINAL
- Phase D rev 3 (last bounded attempt, 12 of 45 min used): merged stage operating points (bias_D2.py, .savebias of B_REG_T01c2 + C4_p0_full) + pseudo-transient → still no DC OP; LTspice ran from all-zero. d0 smoke 23 s; d1 120 ms in 7.6 min, no convergence failure. Result: bus 321.5 V (line peak), Iin 0.043 A rms, LT1248 V_AOUT 0.01–0.08 V (PFC off), L6599A LINE 0.994 V (LLC held off, correct), V_out 0, no protection trip. Open issue I-D1; not debugged further (user instruction). Evidence: Results/Logs/S4D_D2_*, Simulation/S4_System/D/D2_d1_230_full_samples.txt, Results/Waveforms/D2_d1_230_full__integrated_cold_start_PFC_not_started.png.
- FINAL deliverables built: Presentation/SDR240_Final_Presentation_v2.pptx (83 slides; QA Presentation/QA/qa_check_v2.txt: 0 fit issues; renders in QA/renders_v2final), Documentation/Final_Reports_v2/SDR240_Final_Project_Report_v2.pdf (16 pages, TOC stable), SUBMISSION_INDEX.md. v1 deck and Phase 1 PDFs unchanged.

## Checkpoint 2026-12-09 15:40 — Phase D reopened (user-approved plan: diagnostic first, then Path A/B by evidence)
Diagnostics (Simulation/S4_System/D/build_D3.py, logs Results/Logs/S4D_D3_*, sampler diag_D3.py):
- x2 PFC section alone, solved OP: VREF 7.49 V, enable at ~14 ms, soft start ramps; x3 (150 ms): PFC boosts at ~55-60 ms to 428.8 V (no load, OVP-limited, = validated T02 bench). => electrical design + supply/enable sequencing OK.
- x1 PFC alone all-zero start (uic) and x0 integrated all-zero start: VREF ~0 V for the whole run, soft start stuck -> PFC never switches; x0 == x1 to 4 digits => LLC not involved.
- x4 uic + .ic of the LT1248 pins from the solved cold OP: VREF collapses in 20 us -> state is in hidden vendor-model nodes; uic-based starts cannot work.
- x5 LLC half alone, cold: its DC OP does not solve either (Newton, Gmin fail; source stepping >15 min) -> the OP obstacle is the LLC half. D4 (integrated cold, normal OP): failed the same way (600 s cap).
- x6 .tran startup: no effect (OP still solved by Gmin).
ROOT CAUSE: the vendor LT1248 model needs a solved DC operating point (from an all-zero start its reference never starts); the integrated OP failed because the LLC half needs the C4 recipe (pre-charge .ic + .nodeset + Gmin stepping), and rev 3 had disabled Gmin stepping. Simulation initialisation issue only; no electrical design change.
Rev 5 (build_D5.py, Path B = PRE-CHARGED): rev 1 circuit + pre-charge .ic + merged solved OPs as .nodeset + default OP methods -> Gmin stepping SOLVED the integrated OP. Smoke 2 ms: PFC regulating (V_AOUT 3.5 V), L6599A switching (soft start 236->152 kHz). Full 120 ms run launched 15:37 (runner_20261209-153700.out). Cold start (Path A) not achievable without a solvable cold LLC state — documented.

## Checkpoint 2026-12-09 16:35 — Phase D INTEGRATED OPERATION ACHIEVED (rev 5, pre-charged steady state)
D5_p1_230_full (230 VAC, 2.4 ohm, 120 ms, wall 35.8 min, OP solved by Gmin stepping), window 80-120 ms [Sim]:
Vout 23.997 V (drift window 23.997), Io 9.986 A, Po 239.3 W, ripple 28.0 mVp-p, bus 399.7 V (387.0-406.9; drift window 399.05), PF 0.9931,
Iin 1.125 A rms, Pin 257.0 W, eta 93.13 % AC->DC (bias 0.30 W ideal sources excluded; eta_fe_pfc 96.83 %, eta_llc 96.17 %), fsw 100.5 kHz,
no latch / DELAY / fault; DC OK high. Stresses (whole run unless noted): bus 408.6 V / 450 V; PFC VDS 409.6 V / 650 V; LLC VDS 407.3 V / 650 V (80-120 ms);
rectifiers VR 50.1 V / 100 V (80-120 ms); Cr 205 Vp-p. VREF min 7.493 V. t_bus380 FAIL'ed = expected (pre-charged). Output dips to ~20 V for ~5 ms at t=0
(L6599A soft start into pre-charged output; artefact of the start, outside windows).
Not achieved: integrated cold start (I-D1, model limitation). No electrical design change -> schematic/BOM unchanged.
Deliverables updated: report v2 (17 pp, §6 rewritten with 6.1 diagnosis + 6.2 result, R-table, limitations, errata), deck v2 (83 slides, slides 61/62/72 +
R-tables, limits, Q&A, closing), SUBMISSION_INDEX.md, export_waveforms.py (D5 job), figure Results/Waveforms/D5_p1_230_full__integrated_full_load_230V.png.
Backups of the pre-D5 doc3.py / deck_v2_tail.js in the session scratchpad only. Disk: C: ~7 GB free (D5 raw ~2 GB; D2/D3/D4 raws kept, no deletion approved).
