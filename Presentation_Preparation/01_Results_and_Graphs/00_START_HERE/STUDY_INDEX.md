# SDR-240-24 type power supply: results study package (Phase 1 of presentation preparation)

Prepared 2026-12-09 from the frozen project. Every file here is a copy of an existing project file. The only new things are:
- the SVG plots, converted to PNG;
- the `TEST_CARD.md` per folder;
- this index;
- `FILE_MAP.csv`.

No simulation was run, and no project file was changed. Large `.raw` waveform files are not included.

## 1. What the project is (context)

The project is an academic design of a **240 W, 24 V / 10 A DIN-rail AC-DC supply with active PFC**. The Mean Well SDR-240-24 datasheet is used only as the **target specification**. The circuit is our own design, and the LLC topology is our choice; it is not claimed to be Mean Well's circuit. The evidence is **LTspice 26.1 simulation and calculation only; there are no hardware measurements.**

Signal chain:
1. AC input.
2. EMI filter, NTC inrush limiter and bridge (stage **S1**).
3. CCM boost PFC with the **LT1248**, giving a 400 V bus with 180 µF (stage **S2**).
4. LLC half-bridge with the **ST L6599A**: L_r 65 µH, C_r 39 nF, L_m 320 µH, n = 8, Schottky rectifiers (stage **S3**).
5. Secondary regulation with an LT1431 and a PC817 opto.
6. A real secondary protection board (LT1638, LTC6702, LT1004, and a fault opto into the L6599A DELAY pin).
7. 24 V output.

The figure `00_System_Block_Diagram.png` shows this chain.

Project history:
- **Phase 1** (2026-12-02 to 12-05) used behavioural controller models. It ended with reports 01/02 and the first presentation deck.
- **Phase 2** (2026-12-07 to 12-09) moved to real parts:
  - Phase B: PFC fixes.
  - Phase C: the real L6599A controller and the real protection board.
  - Phase D: one integrated netlist of the final design.
  - The hardware files.

## 2. How to read the tags

| Tag in file names | Meaning |
|---|---|
| **FINAL** | Result of the final design. |
| **FINAL-DIAG** | Final design, but a diagnostic or failed run. It is kept because it explains a problem. |
| **HIST** | Phase 1 model or a superseded variant. Some HIST results are **still the cited evidence** where the final design was not re-run; each TEST_CARD says which. |

Evidence tags inside the texts:
- **[A]** datasheet
- **[Sim]** LTspice simulation
- **[Calc]** calculation
- **[C]** design choice
- **[D]** not specified by the datasheet

Each folder contains:
- `TEST_CARD.md`: test IDs, purpose, conditions, key numbers, version, priority, and a file list with the original paths.
- `figures/`: PNG images.
- `results/`: tables and json/txt values.
- `logs/`: LTspice logs. The `.meas` lines in the logs are the raw numbers.

`FILE_MAP.csv` maps every file in the package to its original path.

## 3. Results at a glance (final design) [Sim]

These are simulation results. The datasheet targets are in brackets.

**Integrated run of the final design** (one netlist, 230 VAC, full load, from a pre-charged state):

| Quantity | Result | Target / remark |
|---|---|---|
| Output voltage | 23.997 V | 24 V ±1 % |
| Output current | 9.986 A | |
| Output ripple | 28.0 mVp-p | ≤ 50 mVp-p |
| Bus voltage | 399.7 V | |
| Power factor | 0.9931 | > 0.93 |
| Efficiency | 93.13 % | 94 % typ.; partial |
| Protection trips | none | |

**Stages:**

| Item | Result |
|---|---|
| PFC power factor, 88–264 VAC | 0.990–0.9995 |
| Cold inrush | 54.6 A (55 A typ.) |
| Earth leakage | 0.200 mA |
| L6599A LLC at 10 A | 23.997 V, 43 mVp-p, η 96.15 %, ZVS at 0.3 µs dead time |
| No-load ripple | 45.2 mVp-p, PASS (it was 69 mV, FAIL, in Phase 1) |
| Phase margin | 57° at full load, 37° at 0.1 A (accepted by a step test) |

**Protections, at real time scale:**

| Protection | Result |
|---|---|
| Overload trip | 3.12 s |
| Constant current | 15.5 A, trip after 2.04 s |
| OVP | 30.94 V |
| DC OK | 21.56 / 22.07 V |
| Brown-out | off 66 VAC / on 80 VAC |

All of these recover automatically.

**Line range and hold-up** (Phase 1 cascade, still the evidence):

| Quantity | Result |
|---|---|
| Line regulation, 88–264 VAC | ±0.005 % |
| Hold-up time at 230 V | 39.5 ms (20 ms required) |

**Documented failures and limitations:**
- **I-D1:** the integrated netlist cannot start cold. This is a simulation-model limitation, explained in folder 02.
- **D-SC:** a 10 mΩ dead short latches the L6599A off instead of letting it recover automatically (folder 14).
- Not re-run with the L6599A (time box): start-up, 28 V adjust and load step. OTP is designed but not simulated.

## 4. Study order

| # | Folder | What you learn | Priority | Version | Figures / logs |
|---|---|---|---|---|---|
| 00 | `00_START_HERE` | This index, block diagram, file map | — | — | 1 / — |
| 01 | `01_Final_Integrated_230VAC` | The headline result: AC → 24 V / 10 A in one netlist | **ESSENTIAL** | FINAL | 1 / 3 |
| 02 | `02_Integrated_Startup_Problem_Diagnosis` | Why it runs only pre-charged (I-D1): the diagnosis chain | **ESSENTIAL** | FINAL-DIAG | 1 / 14 |
| 03 | `03_S1_FrontEnd_Inrush_Leakage` | Inrush 54.6 A, leakage 0.2 mA, hot restart 147.6 A → bridge-diode change | **ESSENTIAL** | HIST (still valid) | 4 / 3 |
| 04 | `04_S2_PFC_SteadyState_Line_Frequency_DC` | PF, THD, efficiency over 88–264 V, 47/63 Hz, DC input | **ESSENTIAL** | FINAL + HIST | 12 / 13 |
| 05 | `05_S2_PFC_Startup_WindUp` | Start-up wind-up problem and the adopted Dvac fix | **ESSENTIAL** | FINAL + HIST | 5 / 8 |
| 06 | `06_S2_PFC_LoadStep` | Load-step recovery ("slow recovery" was only a short window) | supplementary | FINAL + HIST | 3 / 7 |
| 07 | `07_S2_Brownout_Input_UVP` | Brown-out thresholds and the 380 V LLC turn-on decision | **ESSENTIAL** | FINAL | 1 / 2 |
| 08 | `08_S3_LLC_Tank_OpenLoop_GainSweep_ZVS` | Resonant tank gain vs FHA, ZVS | supplementary | HIST (tank final) | 8 / 5 |
| 09 | `09_S3_LLC_L6599A_Model_and_Regulation` | Own L6599A model vs datasheet; regulation, η, ZVS at real dead time | **ESSENTIAL** | FINAL | 1 / 13 |
| 10 | `10_S3_NoLoad_Burst_Ripple` | No-load ripple, from FAIL to PASS; choice of R_fmax | **ESSENTIAL** | FINAL + HIST | 2 / 7 |
| 11 | `11_S3_Loop_Gain_LoadReg_Transients` | Phase margin, load regulation, load step, 28 V, rise time | **ESSENTIAL** | FINAL + HIST | 4 / 14 |
| 12 | `12_Protection_Timing_RealTimeScale_C4t` | R19/R20/R21/R24 at real time scale (numbers only, no plots) | **ESSENTIAL** | FINAL | 0 / 5 |
| 13 | `13_Protection_Switching_Bench_C4` | Protections on the switching bench; OVP with the opto open | **ESSENTIAL** | FINAL | 5 / 5 |
| 14 | `14_DeadShort_Latch_Limitation_DSC` | The main open failure: dead-short latch, and 4 fixes tried | **ESSENTIAL** | FINAL (failed) | 2 / 6 |
| 15 | `15_System_Cascade_LineRange_HoldUp_Phase1` | Line range 88–264 V, hold-up 39.5 ms, Phase 1 integration failure L-S4-1 | **ESSENTIAL** | HIST (still the evidence) | 2 / 11 |
| 16 | `16_Phase1_Behavioural_Protections_S3c` | Phase 1 protections and their gaps (closed in Phase 2) | supplementary | HIST | 4 / 12 |
| 17 | `17_Reproducibility_RunKits_Validation` | Run kits and validation logs (useful for the next study phase) | supplementary | FINAL / HIST | 0 / 3 |
| 99 | `99_Reference_Documents` | Final report v2 (PDF) and the design documents with full tables | reference | — | 12 docs |

**Suggested reading path for a presentation:**
1. Read `99_Reference_Documents/01_FINAL_SDR240_Final_Project_Report_v2.pdf`, sections 1 and 7 (15 min).
2. Go through folders 01 → 02.
3. Follow the power flow: 03 → 04 → 05 → 07 → 09 → 10 → 11.
4. Then the protections: 12 → 13 → 14.
5. Then the system evidence: 15.

## 5. Requirement → evidence map

This map follows report v2 §7. "Folder" refers to this package.

| Req. | Requirement [A] | Final result [Sim] | Verdict | Folder |
|---|---|---|---|---|
| R1, R2 | 24 V ±1 %, 10 A / 240 W | integrated 23.997 V / 9.99 A; C4 23.997 V | PASS | 01, 09, 13 |
| R3, R8 | 0–10 A, load regulation ±1 % | ±0.04 %; burst at no load | PASS | 11, 10 |
| R4 | 15 A peak for 3 s | no trip (Phase 1); real-board OL trip 3.12 s | PASS | 12, 16 |
| R5 | ripple ≤ 50 mVp-p | 28.0 mV integrated; 43 mV stage; 45.2 mV no load | PASS | 01, 09, 10 |
| R6 | adjust 24–28 V | 28.004 V (Phase 1, C_z 4.7 nF) | PARTIAL (historical) | 11 |
| R7, R9 | line regulation ±0.5 %; 88–264 VAC | ±0.005 % | PASS (historical cascade) | 15 |
| R10, R11 | 124–370 VDC; 47–63 Hz | regulates; PF 0.9937 / 0.9904 | PASS | 04 |
| R12 | PF > 0.93 | 0.9931 integrated; 0.990–0.9995 stage | PASS | 01, 04 |
| R13 | η 94 % typ. | 93.13 % integrated (bias excluded) | PARTIAL | 01, 15 |
| R14 | AC current 1.3 A typ. at 230 V | 1.125 A | PASS | 01, 04 |
| R15, R16 | inrush 55 A; leakage < 1 mA | 54.6 A; 0.200 mA | PASS | 03 |
| R17 | hold-up 20 ms | 39.5 ms | PASS (historical cascade) | 15 |
| R18, R25 | rise ≈ 60 ms; transient | 59.4 ms; −0.69 / +0.67 % | PARTIAL (historical) | 11 |
| R19 | overload > 3 s, auto-recovery | 3.12 s, hiccup | PASS | 12 |
| R20 | CC > 150 %, 2 s shutdown, auto-recovery | 1.2 Ω PASS; 10 mΩ latches | PARTIAL | 12, 13, 14 |
| R21 | OVP 29–33 V | 30.94 V; 30.97 V with the opto open | PASS | 12, 13 |
| R22 | OTP 95 °C | designed, not simulated | INCONCLUSIVE | — |
| R23 | input UVP | off 66 / on 80 VAC; LLC 300 / 380 V | PASS | 07 |
| R24 | DC OK | 21.56 / 22.07 V, no chatter | PASS | 12 |
| R26–R28 | isolation, EMC, thermal | not simulated | INCONCLUSIVE | — |

## 6. Image quality notes

| Images | Resolution | Source |
|---|---|---|
| `B_*`, `C2_*`, `C4_*`, `D2_*`, `D5_*` | 1100 px wide | Original min/max-envelope exports made from the RAW files. They are copied unchanged; a higher resolution would need the RAW files or new runs. |
| Phase 1 plots (SVG originals) | 1800 px wide | Converted to PNG at 2× scale. |
| `wf_*.png` | 1916 px wide | LTspice GUI screenshots used in the Phase 1 deck. |
| Final loop-gain (FRA) results | — | No plot exists. The numbers are in `11_.../results/01_FINAL_fra_C2.json` and in the TEST_CARD. |

## 7. What was left out (and why)

- **RAW waveform files:** 1–3 GB each.
- **Superseded or duplicate logs:**
  - earlier timestamps of the same case;
  - Phase 1 FRA point logs (summarised in `fra_S3b.json`);
  - most final FRA point logs (summarised in `fra_C2.json`; examples included).
- **Solver/convergence studies and component characterisation benches:** S2 C1–C4, S2 convergence studies, S3 C5–C8. These matter for a later study phase on component selection.
- **The 15 MB `S2B_T18_FAILED` log:** a solver stall, described in folder 07.
- **Hardware, PCB and enclosure outputs:** planned for study phase 3.
