# 240 W / 24 V DIN-Rail Power Supply: Design, LTspice Simulation and PCB

A complete engineering study of an off-line switch-mode power supply: **88–264 VAC in, 24 V / 10 A out, with active power-factor correction and a resonant LLC converter**. It goes from a product datasheet to calculations, closed-loop simulation, protection circuits, KiCad schematic and PCB, and a 3D enclosure.

The target specification is the Mean Well **SDR-240-24** datasheet. The circuit is **my own design**, not Mean Well's; their internal circuit is not public.

![3D view of the PCB](Phase_2_Final_Presentation/Figures/08_PCB_and_Manufacturing/pcb_3d_iso.png)

> **Safety and status.** This is an academic project. It has been simulated, not built. Nothing here is released for fabrication, and the circuit contains lethal mains and 400 V DC voltages. See [Known limitations](#known-limitations).

## Results

Integrated simulation of the final design: 230 VAC, full load, pre-charged steady state, every switching cycle simulated ([validation report](Simulation/Final_Integrated_Schematic/validation/VALIDATION_SUMMARY.md)).

| Quantity | Datasheet target | Simulated |
|---|---|---|
| Output voltage at 10 A | 24 V ± 1 % | **23.997 V** |
| Output power | 240 W | **239.3 W** |
| Output ripple | ≤ 50 mVp-p | **28 mVp-p** |
| Efficiency, AC to DC | 94 % typ. | **93.1 %** |
| Power factor at 230 VAC | > 0.93 | **0.993** |
| DC bus | (own design: 400 V) | **399.7 V** |
| LLC switching frequency | (own design) | **100.5 kHz** |

The efficiency does not include magnetic core loss or the 0.3 W controller bias supply.

Results from the separate stage tests:

| Test | Target | Simulated | Where |
|---|---|---|---|
| Line regulation, 88–264 VAC | ± 0.5 % | ± 0.005 % | recorded PFC bus replayed into the LLC |
| Hold-up time, full load, 230 VAC | 20 ms typ. | 39.5 ms | same method |
| Inrush current, 230 VAC | 55 A typ. | 54.6 A | front-end bench |
| Leakage current, 240 VAC | < 1 mA | 0.200 mA | front-end bench |
| Overload shutdown at 13 A | after more than 3 s, auto-recovery | 3.12 s, auto-recovery | protection timing bench |
| Over-voltage trip | 29–33 V | 30.94 V | protection timing bench |
| No-load ripple | ≤ 50 mVp-p | 45.2 mVp-p | LLC bench on a DC bus |

The requirement-by-requirement tables, including what was **not** verified, are in [doc 06](Documentation/06_Test_and_Validation_Plan.md) (Phase 1) and [doc 17](Documentation/17_Phase2_Summary_and_Deliverables.md) (updates from Phase 2).

![Output voltage at full load](Phase_2_Final_Presentation/Figures/03_Integrated_System/D5_output_voltage_regulation.png)

## How it works

```mermaid
flowchart LR
  AC["AC input<br/>88–264 VAC"] --> EMI["EMI filter, NTC<br/>and bridge"]
  EMI --> PFC["Boost PFC<br/>LT1248"]
  PFC -->|"400 V DC bus"| LLC["LLC half-bridge<br/>L6599A, ~100 kHz"]
  LLC --> TR["Transformer<br/>(isolation)"]
  TR --> REC["Schottky rectifier<br/>and output filter"]
  REC --> OUT["24 V / 10 A"]
  OUT --> FB["LT1431 + optocoupler"]
  FB -->|"frequency control"| LLC
  OUT --> PROT["Protection board<br/>overload, OVP, DC OK"]
  PROT -->|"fault optocoupler"| LLC
```

1. **Front end.** Filters noise, limits the inrush current with an NTC, and rectifies the mains. → [doc 08](Documentation/08_S1_Front_End_Design_and_Results.md)
2. **PFC stage.** A boost converter shapes the input current to follow the mains voltage and produces a regulated 400 V bus. → [doc 09](Documentation/09_S2_PFC_Design_and_Results.md), [doc 14](Documentation/14_Phase_B_S1_S2_Real_Part_Fixes.md)
3. **LLC stage.** A resonant half-bridge converts 400 V to an isolated 24 V with zero-voltage switching. The output is regulated by changing the switching frequency. → [doc 10](Documentation/10_S3_LLC_Design.md), [doc 15](Documentation/15_Phase_C_L6599A_LLC.md)
4. **Protection.** Overload with a 3 s timer, constant-current limit, over-voltage and a DC OK signal. → [doc 15 §4](Documentation/15_Phase_C_L6599A_LLC.md)

![Integrated LTspice schematic](Phase_2_Final_Presentation/Figures/03_Integrated_System/integrated_schematic_overview.png)

## Start here

| I want to… | Open |
|---|---|
| Read the whole project in one document | [Final project report (PDF)](Documentation/Final_Reports_v2/SDR240_Final_Project_Report_v2.pdf) |
| See the presentation | [Phase 2 final presentation (PPTX)](Phase_2_Final_Presentation/SDR240_Phase_2_Final_Presentation.pptx) |
| Run a simulation in seconds | [Live demos](Phase_2_Final_Presentation/Live_Demo_Files): demos 1 and 2 take about 2 s each |
| Run each stage with expected values | [RunKits](RunKits/README.md) |
| See the complete circuit in LTspice | [Integrated schematic](Simulation/Final_Integrated_Schematic/README.md) |
| See the complete hardware circuit | [One-sheet KiCad schematic (PDF)](Hardware/Final_Integrated_KiCad_Schematic/SDR240_Integrated_Schematic.pdf) |
| Open the PCB | [KiCad project](Hardware/KiCad/SDR240), [BOM](Hardware/BOM/SDR240_BOM.md), [drawings (PDF)](Hardware/Outputs/drawings/SDR240_PCB_Fab_Assembly_Drawings.pdf) |
| Open the enclosure | [FreeCAD and STEP files](Hardware/FreeCAD/v2), [drawing (PDF)](Hardware/FreeCAD/v2/SDR240_Enclosure_v2_Drawing.pdf) |
| Continue working on the project | [REPRODUCE.md](REPRODUCE.md), then [PROGRESS_FINAL.md](PROGRESS_FINAL.md) |

## Repository map

| Folder | Content |
|---|---|
| [Documentation](Documentation) | Design documents 01–17 in the order the work was done, plus the PDF reports |
| [Simulation](Simulation) | All LTspice work: `S1_FrontEnd`, `S2_PFC`, `S3_LLC`, `S4_System`, own models, design calculations, Python tools |
| [RunKits](RunKits) | Five self-contained, ready-to-run simulation kits |
| [Results](Results) | LTspice logs (the evidence behind every number), result tables and waveform plots |
| [Hardware](Hardware) | Parts table, Python generators, KiCad schematic and PCB, BOM, Gerbers, 3D models, enclosure |
| [Phase_2_Final_Presentation](Phase_2_Final_Presentation) | Final slides, figures and four live demos |
| [Presentation](Presentation) | Earlier slide decks with their build scripts and checks |
| [Presentation_Preparation](Presentation_Preparation) | Study packages: results, using LTspice, manufacturing |
| [tools](tools) | Script that adapts file paths after cloning |

[SUBMISSION_INDEX.md](SUBMISSION_INDEX.md) lists which files are final and which are kept as history. Where documents disagree, the higher-numbered one is newer.

**Reading the documents.** Every number carries an evidence tag. The main ones are `[A]` datasheet, `[Sim]` simulation, `[Calc]` calculation, `[C]` design choice and `[D]` assumption.

## Hardware

| PCB top | Enclosure |
|---|---|
| ![PCB top](Phase_2_Final_Presentation/Figures/08_PCB_and_Manufacturing/pcb_3d_top.png) | ![Enclosure, open](Phase_2_Final_Presentation/Figures/09_Mechanical_Design/enclosure_v2_iso_open.png) |

- 167 parts. The schematic, BOM and PCB are all generated by Python from one table, [parts.py](Hardware/parts.py).
- The KiCad electrical rules check reports 0 violations, and the netlist matches the parts table pin for pin.
- 2-layer board, 307 × 114 mm, with a primary/secondary isolation barrier.
- Custom DIN-rail enclosure modelled in FreeCAD, with 0 interferences found.

## Engineering highlights

- **An L6599A model written from its datasheet.** No LTspice model of this controller was available, so I wrote one and unit-tested it against the datasheet values ([source](Simulation/Models/L6599A_macro.sub)).
- **A schematic error caught before layout.** Two unrelated nets shared the name `SS`, which would have shorted the primary side to the isolated secondary. An automated isolation check found it ([doc 16 §3](Documentation/16_Hardware_KiCad_FreeCAD.md)).
- **An undersized part caught by simulation.** The first bridge diodes could not survive the 147.6 A hot-restart surge and were replaced ([doc 14 §1.1](Documentation/14_Phase_B_S1_S2_Real_Part_Fixes.md)).
- **Root cause of a failed system simulation.** The integrated circuit first gave 0 V out. Step-by-step diagnosis traced this to how the LT1248 model initialises, not to the circuit ([PROGRESS_FINAL.md](PROGRESS_FINAL.md)).

## Known limitations

- The integrated run starts **pre-charged**. A cold start from 0 V was verified per stage only; the combined model has no solvable cold operating point.
- The integrated run covers 230 VAC at full load only. Other line voltages come from stage-by-stage simulation.
- A dead short of 10 mΩ latches the supply off: safe, but it needs a power cycle instead of recovering by itself.
- Over-temperature protection, the auxiliary supply and the DC OK relay are designed but not simulated.
- The 28 V adjustment, start-up rise time and load step were tested with the earlier behavioural controller, not with the L6599A.
- **The PCB is a first pass.** The autorouter left 138 track-width errors, some of them on power paths, which must be re-routed by hand. Creepage, magnetics, thermal behaviour and EMI are not verified.
- The board does not fit the 63 × 125 × 113 mm case of the commercial product.

## Tools

LTspice 26.1.1 · KiCad 10 · FreeCAD 26.3 · Freerouting 2.6 · Python 3.14 (standard library only) · Node.js with PptxGenJS for the slides

## Rights

"Mean Well" and "SDR-240-24" belong to their owner and are named only to identify the target specification. Manufacturer datasheets are not included; [REPRODUCE.md](REPRODUCE.md) says where to get them.
