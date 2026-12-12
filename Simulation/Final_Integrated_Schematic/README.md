# SDR-240-24 - Final Integrated System schematic (LTspice)

`SDR240_Final_Integrated_System.asc` is a complete, wired LTspice schematic of the final integrated model. It is drawn from the authoritative netlist `Simulation/S4_System/D/D5_p1_230_full.net`: the 230 VAC, 240 W, 24 V / 10 A run, with the pre-charged bus. The schematic is a drawing of D5, not a redesign:
* every element, value, model, parameter and directive is copied from D5;
* LTspice's own netlister reproduces D5 exactly (see `validation/equivalence_report.md`).

## Open and run
1. Open `SDR240_Final_Integrated_System.asc` in LTspice 24 or later (validated with 26.1.1). Keep the folder together: the `.asy` symbols sit next to the `.asc`, and the project models are in `models/`.
2. Run it as it is. The configuration is the full D5 setup:
   * `case=2` (230 VAC, 50 Hz), `N=6` line cycles, i.e. 120 ms;
   * `.tran 0 {tstop} 0 40n` and `.options solver=alt plotwinsize=0`;
   * the pre-charge `.ic` and the D5 nodeset (`models/D5_merged.nodeset`);
   * the D5 `.save` list, about 50 `.meas` and `.four {fline} 40 2 I(Lsrc)`.
3. Expect about 35 min of CPU time and a RAW file of about 1.5 GB. The `.meas` results appear in the SPICE error log (Ctrl+L).

Paths are portable:
* Project models are referenced as `models/...`, relative to the `.asc`.
* LTspice library models (`LT1248.sub`, `LT1431.sub`, `PC817.sub`, `LTC.lib`, `LTC3.lib`, `standard.dio`/`.mos`) are referenced by bare name and resolve to LTspice's own `lib` folder.
* `models/` holds byte-identical copies (sha256-checked) of the D5 project files:

| copy in `models/` | original |
|---|---|
| `SDR240_models.lib` | `Models/SDR240_models.lib` |
| `L6599A_macro.sub` | `Models/L6599A_macro.sub` |
| `C4_secprot.sub` | `S3_LLC/C/C4_secprot.sub` |
| `D5_merged.nodeset` | `S4_System/D/bias/merged.nodeset` |

## Layout
* **Power path, left to right, along the top:**
  1. AC input and EMI filter
  2. inrush NTC
  3. bridge rectifier
  4. boost PFC power stage
  5. 400 V DC bus
  6. LLC half-bridge and resonant tank
  7. transformer and centre-tap rectifier
  8. output filter
  9. DC output with the D5 test fixtures (Vscc/Ssc short, Bload step, RL, Rsh)
* **Control, below the power path:**
  * PFC controller LT1248 (LTspice library symbol and model `PowerProducts/LT1248`), below the PFC;
  * LLC controller L6599A (the D5 macro-model, as encapsulated symbol `SDR_L6599A`), below the half-bridge;
  * secondary feedback LT1431 + PC817 (`SDR_LT1431`, `SDR_PC817`);
  * secondary protection C4SEC (`SDR_C4SEC`).
* **Grounds:**
  * Primary ground is node 0, drawn as the ground symbol.
  * The secondary ground is the net `SGND`.
  * A dotted isolation boundary runs through the transformer, along the Riso (10 Meg) / Cyiso (2.2 nF) pair that ties SGND to 0 in D5, and through the two optocouplers X1/X3. Only those four parts straddle it; no wire crosses it.
* **Wiring:** every connection is a drawn wire. Net labels carry the D5 node names; the `.ic`, nodeset, `.save` and `.meas` refer to these names, so every net keeps its D5 name. There are 7 wire crossings without a junction dot; crossing wires without a dot are not connected.
* **Instance names:** LTspice writes `X§XU1`, `M§Q1` and similar, exactly as D5 contains `X§UP`, `M§QP`. LTspice drops the `prefix§`, so internal nodes are still `xu1:*`, `xs:*`, `x1:*`. This is shown by `validation/probe_instance_names.*`.

## Files
| file | content |
|---|---|
| `SDR240_Final_Integrated_System.asc` | the schematic (deliverable) |
| `SDR240_Final_Integrated_System.net` | netlist generated from it by LTspice (`LTspice.exe -netlist`) |
| `SDR_L6599A.asy`, `SDR_C4SEC.asy`, `SDR_LT1431.asy`, `SDR_PC817.asy`, `NTC_5R.asy` | encapsulated symbols. Pin order equals the D5 subcircuit pin order. |
| `models/` | project model files used by D5 (byte-identical copies) |
| `images/SDR240_overview_LTspice_window.png` | screenshot of the schematic in LTspice (native rendering) |
| `images/SDR240_overview_circuit_hires.png` | 9600 px overview rendered from the `.asc` and LTspice symbol geometry |
| `images/SDR240_full_sheet_with_directives.png` | whole sheet, including the directive block |
| `images/section_*.png` | six section close-ups (3600 px) |
| `validation/equivalence_report.md` | element/net/directive/model comparison with D5 |
| `validation/smoke_test_summary.md`, `validation/smoke/` | 2 ms smoke run of an isolated copy |
| `validation/full_validation_report.md`, `validation/full_run/` | full D5-condition run of a verified copy, compared with the D5 log |
| `_build/` | generator and verification tools (standard-library Python and PowerShell) |

## Rebuild and recheck (`_build/`)
* `py -3.14 -I make_final_schematic.py` regenerates the `.asc` and symbols from D5. Its geometric check covers shorts, opens, wires through symbol bodies and label names; the report goes to `layout_check.txt`.
* `py -3.14 -I verify_equivalence.py` netlists the `.asc` with LTspice and compares it with D5.
* `powershell -File launch_full_validation.ps1` starts the full run detached. `run_full_validation.py --compare-only` re-creates the report.
* `py -3.14 -I render_svg.py` regenerates the images. `render_asc.ps1` captures the native LTspice view.

## Limitations (unchanged from D5, not addressed here)
* The integrated model reaches 24 V / 10 A only from the pre-charged state (`.ic` + nodeset). An integrated cold start from 0 V is the documented open item I-D1. Like D5, this schematic does not solve it.
* `t_bus380` FAILs in D5 and here too, because the bus is pre-charged above 380 V.
* The LTspice library LT1248 is used, as in D5. The L6599A and C4SEC blocks are the project's behavioural macro-models, not vendor transistor-level models.
