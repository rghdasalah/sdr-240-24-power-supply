# Setting up, re-running and continuing the project

## 1. Get the files

Some paths are long, so enable long paths in Git and clone into a short folder without spaces:

```powershell
git clone -c core.longpaths=true <repository URL> C:\SDR240
```

## 2. Install what you need

| Tool | Version used | Needed for |
|---|---|---|
| LTspice | 26.1.1 | all simulations |
| Python | 3.14, standard library only | build, run and check scripts |
| KiCad | 10.0.8 | schematic and PCB; its own `python.exe` runs `gen_pcb.py` and `import_ses.py` |
| FreeCAD | 26.3 (portable version works) | enclosure |
| Freerouting | 2.6, with Java 25 | re-routing the PCB |
| Node.js + PptxGenJS | PptxGenJS 3.12.0 | rebuilding slides: run `npm install` in `Presentation/deck_src` |
| Microsoft Edge | any | printing the PDF reports and drawings |

Only LTspice is needed to open and run the circuits.

On the original PC, FreeCAD and Freerouting were in a `Tools_ext/` folder, which is not in the repository. Scripts that call them may need their path adjusted. Avoid Freerouting 2.1: it ignored the pass limit and never finished.

## 3. Run something

These work directly after cloning, with no path changes:

1. **Quickest check (about 2 s):** open `Phase_2_Final_Presentation/Live_Demo_Files/01_Overload_Protection_13A/SDR240_Demo1_Overload_13A.asc` in LTspice and press Run. Expected trip time `d_trip1`: 3.119 s.
2. **Stage by stage:** `py -3 RunKits/run_kit.py --clean 4_S3_LLC_L6599A C4t_t1_ovl13.net`. Expected values for every kit are in [RunKits/README.md](RunKits/README.md).
3. **Whole power supply (35–50 min, 1.5 GB of waveforms):** `Simulation/Final_Integrated_Schematic/SDR240_Final_Integrated_System.asc`.

## 4. Adapt the paths before using the stage folders

The netlists in `Simulation/S2_PFC`, `S3_LLC` and `S4_System`, and some scripts, contain absolute paths of the original PC. To change them to yours:

```powershell
py -3 tools/relocate_paths.py
```

```powershell
py -3 tools/relocate_paths.py --apply
```

The first command only reports what would change. Logs and reports are never changed, because they are records.

## 5. What is not in the repository

| Left out | Why | How to get it back |
|---|---|---|
| LTspice waveforms, `*.raw` (about 108 GB) | far too large, and they are simulation output | Run the matching `.net` or `.asc`. The measured values are in the `.log` files and `Results/Logs`; the plots are in `Results/Waveforms` |
| `Tools_ext/` (4.2 GB), `node_modules/` | third-party software | Section 2 |
| Zips in `Presentation_Preparation/` | identical to the folders beside them | Zip the folder |
| SDR-240 datasheet, `SDR-240-SPEC.pdf` | Mean Well copyright | Mean Well website, SDR-240 series. Place it in `Datasheet/` |
| L6599A datasheet, DocID15308 Rev 8 | STMicroelectronics copyright | st.com, L6599A. Place it in `Datasheet/Components/` |
| Original task text | belongs to its author | Summary: simulate a supply based on the SDR-240-24 datasheet, measure its inputs and outputs, and be able to explain the design |

A few archived runs in `Results/Archive` are from aborted attempts and have no matching netlist. They cannot be re-created exactly and no result depends on them.

Re-running long simulations:

- Run only **one** LTspice batch at a time. Parallel runs hung on the original PC.
- Keep several GB free: one PFC or LLC run writes 1–3 GB.
- Use the solver settings already in the netlists. The PFC benches need the alternate solver.

## 6. Where to change things

| To change | Edit | Then |
|---|---|---|
| A hardware part | `Hardware/parts.py` | Re-run the generators, [doc 16 §6](Documentation/16_Hardware_KiCad_FreeCAD.md) |
| PFC bench | `Simulation/S2_PFC/B/build_B.py` | `run_B.py` in the same folder |
| LLC or protection bench | `Simulation/S3_LLC/C/build_C2.py`, `build_C4.py` | `run_C.py` in the same folder |
| Integrated system | `Simulation/S4_System/D/build_D.py`, `build_D5.py` | `run_D.py` in the same folder |
| L6599A model | `Simulation/Models/L6599A_macro.sub` | Unit tests: `Simulation/S3_LLC/C/build_C1.py` |
| Enclosure | `Hardware/FreeCAD/v2/gen_enclosure_v2.py` | Run it with `freecadcmd` |

Most useful next steps:

1. Re-route the PCB power paths by hand with copper pours ([doc 16 §7](Documentation/16_Hardware_KiCad_FreeCAD.md)).
2. Re-run start-up, 28 V adjustment and load step with the L6599A.
3. Make the dead-short case recover by itself ([doc 15 §4.6](Documentation/15_Phase_C_L6599A_LLC.md)).
