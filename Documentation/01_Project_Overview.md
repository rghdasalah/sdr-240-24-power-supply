# 01 — Project Overview

**Project:** Mean Well SDR-240-24 — LTspice engineering simulation
**Phase:** 2 — Incremental implementation (architecture approved 2026-12-03)
**Date:** 2026-12-02
**Status (2026-12-04):**
- S1 is complete (doc 08).
- **S2 PFC is frozen**, with steady-state criteria met and two transient items open (doc 09 §9–10).
- **S3a, S3b and S3c (LLC) are complete and frozen** (doc 10). The S3c open issues O-S3c-1…5 are kept as documented limitations.
- The NTC/relay limiter study is on hold.
- **S4 done as a sequential, one-way coupled stage cascade** (doc 11 §6; user decision): the recorded PFC bus drives the frozen LLC. The integrated simultaneous netlist failed (convergence and runtime) and is an unresolved limitation (L-S4-1).
- **R1–R28 comparison table filled** from the logs (doc 06 §3; `Results/Tables/S4_results.md`). Remaining: S6 reporting.

See §6 for the change log.

---

## 1. Objective

The task ([the task/task.txt](../the%20task/task.txt)) asks for:

> "a simulation that represents the actual operating function of this power supply, using the attached datasheet as your main reference"

It also asks that the candidate can:

1. demonstrate the simulation,
2. measure the relevant input and output values,
3. explain how the design works, including the circuit, the chosen components, the simulation process and the results.

The task sets **no** pass/fail numbers of its own. The datasheet ([Datasheet/SDR-240-SPEC.pdf](../Datasheet/SDR-240-SPEC.pdf), file revision "SDR-240-SPEC 2025-02-17") is the only quantitative reference. The task allows any simulation tool and names Proteus as an example. This project uses **LTspice**, for the reasons given in [04_LTspice_Feasibility.md](04_LTspice_Feasibility.md).

## 2. Project resources found

| Resource | Path | Status |
|---|---|---|
| Official datasheet | `Datasheet/SDR-240-SPEC.pdf` (146 kB, 3 pages) | Text read in full with `pdftotext`. The page 3 graphs were extracted **exactly from the PDF vector data** (see [02a](02a_Derating_Curve_Extraction.md)). |
| Task document | `the task/task.txt` | Read in full. |
| LTspice | `C:\Users\pc\AppData\Local\Programs\ADI\LTspice\LTspice.exe`, version **26.1.1** | Installed, a GUI instance is running, and batch mode was tested and works (see doc 04). |
| LTspice libraries | `%LOCALAPPDATA%\LTspice\lib` (3241 subcircuit files) | Inventoried (see doc 04). |
| LTspice MCP bridge | `ltspice-mcp-bridge.exe` | Available. It can open, edit, simulate and read waveforms. |
| Second datasheet copy | `Datasheet/SDR-240-SPEC (2).pdf` | **Byte-identical** to the original (same SHA-256). No new information. |
| Python | `py -3.15` (3.15.2) and `py -3.14` (3.14.10) via the Windows `py` launcher; only `pip` installed | Present. The Phase 1 statement "no Python" was **wrong**: the bare `python` command resolves to the Microsoft Store alias. Used with the standard library only, so far. |
| Other files | — | None. There are no schematics, models, teardown photos or previous work. |

The original datasheet and task files are not modified.

## 3. Evidence classification used in every document

| Tag | Meaning |
|---|---|
| **[A] Confirmed** | Stated in the Mean Well datasheet. |
| **[B] External** | Supported by a reliable external source (semiconductor vendor documentation, standards, application notes). |
| **[C] Assumption** | An engineering assumption based on common industrial SMPS practice. It is **not** a claim about Mean Well's actual circuit. |
| **[D] Unknown** | Not determinable from the available evidence. |
| **[Calc]** | A theoretical hand calculation. It is **never** a simulation result. |
| **[Sim]** | A measured LTspice result. None exist yet, because nothing has been simulated in this phase. |

## 4. Documentation map

| File | Content |
|---|---|
| [02_Datasheet_Analysis.md](02_Datasheet_Analysis.md) | All specifications, the requirements traceability table, and consistency checks. |
| [03_Topology_Investigation.md](03_Topology_Investigation.md) | What is known and assumed about the internal architecture, with the alternatives evaluated. |
| [04_LTspice_Feasibility.md](04_LTspice_Feasibility.md) | The installed tool, models, batch capability, and convergence/runtime risks. |
| [05_Implementation_Plan.md](05_Implementation_Plan.md) | The staged build strategy, preliminary design equations, and folder structure. |
| [06_Test_and_Validation_Plan.md](06_Test_and_Validation_Plan.md) | Test cases, measurement methods (.meas) and pass criteria. |
| [02a_Derating_Curve_Extraction.md](02a_Derating_Curve_Extraction.md) | Exact derating and peak-loading values from the page 3 vector data. |
| [07_Loss_Budget_and_Rectification.md](07_Loss_Budget_and_Rectification.md) | Pre-simulation loss budget; Schottky vs synchronous rectification. |
| [08_S1_Front_End_Design_and_Results.md](08_S1_Front_End_Design_and_Results.md) | Stage S1 design, component justification and measured results. |
| [09_S2_PFC_Design_and_Results.md](09_S2_PFC_Design_and_Results.md) | Stage S2 (LT1248 boost PFC): design, model characterisation, execution/solver findings, results, exit criteria, open items. |
| [00_System_Block_Diagram.svg](00_System_Block_Diagram.svg) | The preliminary system block diagram. |

## 5. Known limitations of this phase

1. ~~Derating curves are not machine-readable.~~ **Resolved in Phase 2:** extracted from the vector data (doc 02a).
2. **No public teardown or schematic of the SDR-240 was found** (searches of distributor sites, Mean Well documentation and forums). The internal implementation beyond the datasheet block diagram is therefore classed [C] or [D].
3. ~~Nothing has been simulated yet.~~ S1 and S2 now have [Sim] results (docs 08, 09). All other numbers are still datasheet values [A] or hand calculations [Calc].

## 6. Change log

| Date | Change | Reason |
|---|---|---|
| 2026-12-02 | Phase 1 documents 01–06 and the block diagram created | Initial analysis |
| 2026-12-03 | Architecture approved: **LLC half-bridge** (our engineering choice, **not** a verified manufacturer topology); fallback **active-clamp forward (LT3752-1)** | User decision 2 |
| 2026-12-03 | Derating curves extracted from vector data (doc 02a). Low line: **90 % at 88 VAC → 100 % at 100 VAC**. Temperature: **100 % to 60 °C → 75 % at 70 °C**. R7, R9, R28 and T07 updated. | User decision 1 |
| 2026-12-03 | Loss budget added (doc 07): Schottky forecast ≈ 92.4 %, SR forecast ≈ 94 %. Schottky first; **SR added as stage S3d**. | User decision 3 |
| 2026-12-03 | Timer policy: scaled timers (`TSCALE`, labelled **SCALED TEST**) for development only; full-duration confirmation for the final validation | User decision 4 |
| 2026-12-03 | Correction: Python **is** installed (3.15.2 / 3.14.10). Standard library only so far; package installation proposed first (doc 04 §6). | User decision 5 / my Phase 1 error |
| 2026-12-03 | Stage S1 built and validated: inrush 54.6 A at 230 V (−1 % vs datasheet), 26.8 A at 115 V (−19 %, explained, not tuned); leakage 0.200 mA (PASS). CM-choke core-loss Rpar added after a `.four` diagnosis of an artefact. | Doc 08 |
| 2026-12-03 | S2 execution: concurrent LTspice batch processes found to livelock; runs made strictly sequential. Normal solver rejected (fails in the LT1248 model, non-physical samples); alternate solver used. `.meas` defect (`V(0,N1)`) fixed with a pre-flight check; the one completed case recovered from its `.raw`. | Doc 09 §4 |
| 2026-12-03 | S2 results: bus 398.1–400.2 V, PF 0.990–0.9995, THD 2.9–6.2 % at 88–264 VAC, 0 warnings. Front end + PFC η 97.4 % (230 V) / 94.4 % (115 V). R6020PNJ rejected in favour of SPA11N60C3 (T00). NTC hot-loss [Calc] corrected (doc 07 §6). | Doc 09 §5, §7 |
| 2026-12-03 | T02 start-up FAILED (bus 555 V). Diagnosed: OVP shared a divider tap loaded by the loop compensation; the model's soft start holds V_SENSE at SS (voltage-loop wind-up). **Design change: separate OVP divider** → peak 443 V. Wind-up and slow 115 V load-step recovery left open (45 min fix budget). | Doc 09 §6, §10 |
| 2026-12-03 | NTC/relay limiter study put on hold (benches built, not run). | User decision |
| 2026-12-03 | PFC section frozen until the whole project is complete; work moves to S3. | User decision |
| 2026-12-03 | S3 LLC design calculated and approved (doc 10): n = 8, L_r 65 µH, C_r 39 nF, L_m 320 µH, 2 × IPB65R420CFD, 2 × RB238NS100. | User decision, doc 10 §1–5 |
| 2026-12-03 | S3a open-loop sweep (51 points, 4 cases): gain within ±1.2 % of FHA near resonance; ZVS at every point. c4 failed once with the normal solver and was re-run with the alternate solver. No-load output settles slowly; regulation at the 443 V start-up bus peak would need > 200 kHz or burst mode (S3b). | Doc 10 §6 |
| 2026-12-03 | S3b loop design approved: type III option B (C_z 4.7 nF, R_z 120 kΩ, C_p 22 pF, R_lead 10 kΩ, C_lead 220 pF) on a measured plant. | User decision, doc 10 §7 |
| 2026-12-03 | S3b closed loop (43 runs, 0 warnings): regulation ±0.05 %, load step ±0.7 %, rise 59.4 ms, PM ≥ 56° with the assumed opto pole: PASS. 100 Hz ripple at 230 VAC is 53–69 mVp-p: FAIL (limit 50). Soft-start reset resistor placement corrected. Proposed fix C_z → 3.3 nF not applied. | Doc 10 §8 |
| 2026-12-03 | S3b re-check with C_z 3.3 nF (23 runs, 0 warnings): ripple 39.3 / 40.8 / 43.6 mVp-p at 10 / 5 / 1 A (PASS); PM 84° / 89° (model) at 10 / 1 A; PM 39° at 0.1 A (below 45°). No-load burst ripple 69 mVp-p unchanged. Adoption pending user decision. | Doc 10 §8.5 |
| 2026-12-03 | S3b C_z = 3.3 nF adopted and S3b frozen. Accepted: ripple 39.3 / 40.8 / 43.6 mVp-p at 10 / 5 / 1 A; PM ≥ 55° at 10 A with the assumed opto pole. Deviation D-S3b-1 (PM 39° at 0.1 A, criterion 45°) accepted; open issue O-S3b-1 (no-load burst ripple 69 mVp-p, behavioural burst model). Soft-start reset resistor placement corrected in the design files. | User decision, doc 10 §8.6 |
| 2026-12-03 | S3c plan §9.6 approved with D1–D10, D3a, D5a (split switching/timing verification; TSCALE = 1 on the timing bench). | User decision, doc 10 §9.6 |
| 2026-12-04 | S3c timestep calibration: relaxed step failed (ripple +1.28 mV, f_sw −1.4 %) and was slower; 40 ns kept for all runs. | Doc 10 §10.4, user instruction |
| 2026-12-04 | S3c finding F1 (CC amplifier 9 V clamp: wind-up, false CC flag) fixed by a tracking clamp; 7 cases re-run. Finding F2 (4–10 µs false CC-flag pulses stretched by the 50 ms hold, false SCALED shutdowns) fixed with a 100 µs CC-flag qualifier (option A). First F2 version stalled the solver (2 h timeout), fixed with a smooth cap; runner timeout lowered to 2400 s. All failed and superseded runs archived. | User decision (F2 option A), doc 10 §10.2 |
| 2026-12-04 | S3c results: S3b regression PASS; R4 (15 A, 2.9 s, no trip), R19 (3.0000 s, hiccup), R20 (CC 15.48 A at 1.2 Ω and in a short, 2.0000 s, hiccup) PASS; R21 OVP 31.00 V at no load PASS with 1 s auto-recovery; **full-load opto-open leaves the output at about 21 V with no protection acting (O-S3c-1, decision needed)**; DC OK as specified, chatter in that fault state. | Doc 10 §10 |
| 2026-12-04 | S3c closed and frozen: no further protection features or design changes at this stage. O-S3c-1 (opto open at full load, about 21 V, no protection acts) and O-S3c-2…5 are documented limitations. All results and evidence files preserved. Next step proposed in doc 11. | User decision, doc 10 §10.7 |
| 2026-12-04 | S4-0 integrated smoke run timed out (15.43 ms in 900 s, ≈ 58 s/ms, 20,740 'tolerance relaxed' warnings, V(PGND) excursions). Stop rule applied; no design change. | Doc 11 §5 |
| 2026-12-04 | S4 option 1 approved: sequential one-way cascade (recorded S2 bus → frozen S3c LLC as a PWL source); integrated-run convergence issue kept as unresolved limitation L-S4-1; S2/S3 unchanged. | User decision, doc 11 §6 |
| 2026-12-04 | S4 cascade results [Sim]: V_out 23.998–24.000 V at 88 (9 A)–264 VAC, line regulation ±0.005 %, ripple 24.9–29.1 mVp-p, LLC η 96.2–96.3 %, LLC input within 0.55 % of the S2 sink; hold-up 39.5 ms (230 V) / 39.1 ms (115 V). Overall η 93.7 % at 230 V is a [Calc] product of the stage values. 115 VAC hold-up added because doc 06 T12 lists it. One stray stdin-Python command hung during the documentation step; reported, and stopped with user authorisation (PIDs 13520/29240). | Doc 11 §6, `Results/Tables/S4_results.md` |
| 2026-12-04 | Doc 06 §3 requirement comparison table filled from logs only, with each row tagged cascade or stage level. | Doc 06 §3 |
| 2026-12-04 | Final documentation consistency check (no simulations, no design changes): R6, R18 and R25 marked **PASS at C_z 4.7 nF only, not verified with the frozen 3.3 nF design** (no 3.3 nF runs exist); R3/R8 restated (settled loaded data separated from the unsettled no-load burst point); S2 bus-ripple p-p decomposed from the recorded raw files (line-frequency component 9.5–11.6 Vp-p, the rest is switching ripple and edge spikes; doc 11 §6.2 item 4); doc 11 §1 marked as a superseded snapshot; doc 10 §8.6 low-line ripple item cross-referenced to the S4 result (27.8 mVp-p). | Doc 06 §3, doc 11 §6.2 |
| 2026-12-04 | GUI verification of the circuit files (Results/Verification/GUI_verification_20261204.md): S1, S2, S3b re-runs identical to their archived logs; S3c E3a consistent (D-V4); S3a template not runnable alone (D-V2); S3b/S3c/S4 had no schematics (D-V3). Then schematics drawn from the frozen netlists (Simulation/Schematics/, README.md): S3b, S3c and the S4 one-way cascade; LTspice netlists identical to the frozen ones (element and directive level, apart from the X§ instance prefix); GUI smoke runs within 0.12 % of the archived values. No design change. | User request |
| 2026-12-04 | One complete, wired schematic of the whole simulation model, `Simulation/Schematics/SDR240_full_system.asc`: stages 1–8 on one sheet with drawn wires, drawn from `S4_System/s4_0_smoke.net` (frozen S2 c2 + frozen S3c c0_reg, joined at BUS/PGND). LTspice's netlist of the sheet is identical to that netlist (128/128 elements, 58/58 directives). This is a documentation drawing: the integrated run of this netlist did not converge (L-S4-1), and no simulation was run. No design change. One stray stdin-Python command ran away during the work; reported, and stopped with user authorisation, log deleted. | User request, `Simulation/Schematics/README.md` §Full system |
