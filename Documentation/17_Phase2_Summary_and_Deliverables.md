# 17 — Phase 2 summary: what was added, requirement status, limitations, deliverables

Phase 2 (2026-12-07 … 12-09) took the Phase 1 design (behavioural stage models, final reports 01/02) towards
real parts: real-part fixes for the front end and PFC (Phase B, doc 14), a real LLC controller and protection
board (Phase C, doc 15), and the hardware files (doc 16). This is an **academic** design: simulation and
first-pass hardware files, not a verified or safety-assessed product. Evidence tags: [A] datasheet,
[Sim] simulation, [Calc] calculation, [C] design choice, [D] assumption.

## 1. What Phase 2 changed

| Area | Phase 1 state | Phase 2 result | Doc |
|---|---|---|---|
| Inrush (G11) | 54.6 A vs 81.3 A mismatch | Closed: different definitions (bulk-charging peak vs line peak incl. X-cap ring); same in S1 and S2 | 14 §1 |
| Bridge / bypass diode | RR2LAM6S (2 A, I_FSM 50 A) | Too weak for hot restart (147.6 A [Sim]) → GBU8J bridge, 1N5408 bypass | 14 §1.1 |
| PFC start-up wind-up (G10) | open | Closed: Dvac 1N4148 V_AOUT → V_SNS (B1b); residual no-load peak 439 V < 450 V OVP | 14 §3.1 |
| AC brown-out (G9) | not modelled | Closed in simulation: LT1248 EN line sense (B2) + L6599A LINE 380/300 V (B3) | 14 §3.4 |
| LLC controller | behavioural VCO / burst | ST L6599A macromodel, unit-tested against the datasheet | 15 §1 |
| No-load ripple (G5, R5) | 69 mVp-p FAIL (behavioural burst) | **45.2 mVp-p PASS** with the L6599A burst mode (R_fmax 1.69 kΩ), DC bus | 15 §3.2 |
| Loop / light-load step (G6) | open | Accepted: PM ≈ 57° full load, 63° at 300 V, 37° at 0.1 A; step ±12 mV damped | 15 §3.3–3.4 |
| ZVS | ideal dead time | PASS at the real 0.3 µs dead time (margins 200–219 ns) | 15 §3.5 |
| Protection board | behavioural blocks | Real op-amp/comparator board (LT1638, LTC6702, LT1004) + fault opto → L6599A DELAY | 15 §4 |
| G1 opto open, G2 DC-OK chatter | open | Closed | 15 §4 |
| R19 / R20 (1.2 Ω) / R21 / R24 timing | time-scaled | PASS at real time scale (OL 3.12 s, CC 2.04 s, OVP 30.94 V, DC OK 21.56/22.07 V) | 15 §4.2 |
| Dead short 10 mΩ (D-SC) | — | **Limitation**: latches off (safe, needs power cycle) instead of auto-recovery; 4 fixes tried | 15 §4.4–4.6 |
| Hardware | none | Schematic (ERC 0, netlist = parts table), BOM, routed 2-layer PCB, Gerbers, STEP, enclosure | 16 |

## 2. Requirement status after Phase 2

Phase 1 statuses (doc 11, report 02) stand unless changed here.

| Req. | Requirement | Status after Phase 2 | Evidence |
|---|---|---|---|
| R1, R2 | 24 V ±1 % at 10 A | PASS — 23.997 V with the L6599A + protection board, η 96.13 % (LLC stage) | [Sim] C4 p0_full |
| R5 | Ripple ≤ 50 mVp-p | Loaded PASS (Phase 1); **no load now PASS 45.2 mVp-p** (DC bus; not re-run with the real PFC ripple at no load) | [Sim] C2 |
| R13 | η 94 % typ. | LLC 96.1 % with the real controller (core loss excluded, as in Phase 1); system value per report 02 | [Sim] |
| R15, R16 | Inrush, leakage | Inrush definitions reconciled (G11 closed); BOM diodes upgraded | [Sim] doc 14 |
| R19 | Overload shutdown / restart | PASS at real time scale | [Sim] C4t t1 |
| R20 | Short circuit: CC, auto-recovery | **1.2 Ω: PASS** (CC 15.5 A, trip 2.04 s, auto-restart). **10 mΩ dead short: limitation**, latches off | [Sim] C4t t3, C4 e2, e2s_* |
| R21 | OVP | PASS (30.94 V, hiccup; G1 opto-open case closed) | [Sim] C4t t4, C4 e3b |
| R22 | OTP | Designed (thermal switch TS1 → L6599A LINE); **not simulated** on the switching bench | [C] |
| R23 | Input UVP / brown-out | PASS in simulation (B2 + B3) | [Sim] doc 14 §3.4 |
| R24 | DC OK | PASS (21.56 V off / 22.07 V on, no chatter) | [Sim] C4t t5 |
| R26 | Isolation | Hardware barrier laid out (doc 16 §4.1); **creepage to IEC 62368-1 not verified** | [C]/[D] |

Not re-run on the real-IC switching bench (kept from the behavioural results, listed as limitations): T08/T09/T10
system cases (G7), OTP (G8), line UVP on the LLC bench (G9 part).

## 3. Limitations (consolidated)

1. **Dead short (10 mΩ)**: the L6599A latches off (output 0 V, safe) instead of auto-recovering; recovery needs a
   power cycle. Mechanism proven; STBY offset, anti-windup and smaller C_SS did not cure it (doc 15 §4.6).
2. **PCB is a first pass, not released for fabrication**: power loops partly routed with 0.15 mm "necked"
   segments by the autorouter; must be re-routed by hand with copper pours (doc 16 §4.3, §7).
3. Magnetics footprints / 3D models are placeholders; I_sat, winding and insulation not designed (doc 16 §7).
4. Isolation: academic 5 mm barrier; reinforced creepage/clearance per IEC 62368-1 not verified; HV spacing
   assumes conformal coating.
5. Board 307 × 114 mm does not fit the 63 × 125 × 113 mm product enclosure.
6. Aux flyback supply, DC-OK relay, fuse, terminals and thermal switch are hardware additions, not simulated.
7. Simulation-model limits as stated in reports 01/02 and docs 14–15 (macromodels, no core-loss model in the
   transient benches, time-scaled benches where marked).

**Not claimed:** safety, EMC compliance, production readiness, or equivalence with the commercial product.

## 4. Erratum to the final reports (Phase 1 PDFs)

* Report 02, T-S3b no-load ripple "69.1 mVp-p": this value is one measurement window of a ≈ 25 Hz limit cycle of
  the behavioural burst model; over a full cycle the swing is ≈ 130 mVp-p. The FAIL verdict for the behavioural
  model stands. With the real L6599A burst mode (Phase C) the no-load ripple is **45.2 mVp-p, PASS** (§2).
* Report 01, bridge/bypass diodes RR2LAM6S: superseded by GBU8J / 1N5408 (doc 14 §1.1).

## 5. Deliverables index

| Deliverable | Where |
|---|---|
| Phase 2 design docs | `Documentation/14_…` (Phase B), `15_…` (Phase C), `16_…` (hardware), this doc |
| Run-ready simulation kits (5 kits + `run_kit.py` + README with expected values; all validated 2026-12-09) | `RunKits/` |
| Parts table (single source) and generators | `Hardware/*.py` |
| BOM | `Hardware/BOM/SDR240_BOM.csv`, `.md` |
| KiCad 10 project (schematic, PCB, libraries) | `Hardware/KiCad/SDR240/` |
| Schematic PDF / SVG | `Hardware/Outputs/SDR240_schematic.pdf`, `schematic_svg/` |
| Gerbers, drill, placement (academic, not for fabrication) | `Hardware/Outputs/SDR240_gerbers.zip` |
| PCB renders, layer PDF, DRC report, necked-track list | `Hardware/Outputs/pcb/` |
| 3D: board STEP, enclosure STEP/FCStd, fit check | `Hardware/KiCad/SDR240/SDR240.step`, `Hardware/FreeCAD/` |
| Simulation checkpoints | `Simulation/S3_LLC/C/PROGRESS_C.md`, `PROGRESS_FINAL.md` |

## 6. Hardware test plan (future work, for a prototype)

1. Bring-up with a current-limited source: aux supply first (VCC 15 V, VB 12 V), then PFC at reduced bus, then LLC.
2. Verify against the simulated values: V_out, ripple (no load / full load), η, f_sw, ZVS margin at 0.3 µs.
3. Protection: overload 13 A (3.1 s trip), 1.2 Ω CC (2.0 s), OVP by opening the opto loop, DC-OK levels,
   brown-out 66/80 VAC, thermal switch.
4. **Dead short** at the terminals with the real magnetics: confirm or refute the simulated latch (D-SC) and
   evaluate the candidate fixes (doc 15 §4.6).
5. Inrush (cold/hot restart), hold-up ≥ 20 ms, leakage, thermal soak, conducted EMI pre-scan.
