# 02 — Opening and navigating the project in LTspice

LTspice version used for every run: **26.1.1** (first line of each `.log`). Executable: `C:\Users\pc\AppData\Local\Programs\ADI\LTspice\LTspice.exe`.
Menu names below follow the LTspice 26 reference documentation. If a menu entry looks slightly different on screen, look for the same words.

> Safety rule for the presentation: the project is frozen. Opening files is safe. Do **not** press Save in a schematic or netlist window, do not use "Convert to Fast Access" on an original RAW (it rewrites the file), and do not save plot settings into the project folders.

## A. Three kinds of files you will open

| File type | Opens as | What you can do |
|---|---|---|
| `.asc` schematic | drawing window | look at the circuit, click wires/parts to probe (only after a run or with a RAW loaded) |
| `.net` netlist | text window inside LTspice | read the circuit and directives; press Run to simulate |
| `.raw` waveform file | waveform window | plot any **saved** signal, measure with cursors; no rerun needed |

## B. Open the final integrated system (D5)

There is no schematic for D5. Two ways to show it:

1. **The netlist (exact final model)**
   1. LTspice > File > Open. In the file-type box choose the netlist type (*.net / *.cir), or "All files".
   2. Open `C:\Users\pc\Desktop\SDR-240-24-Project\Simulation\S4_System\D\D5_p1_230_full.net`.
   3. The netlist is 233 lines. Its own comment lines mark the sections:

| Lines | Section (comment text in the file) | What is there |
|---|---|---|
| 1–4 | header | "Phase D rev 5 (pre-charged …)", 230 VAC/50 Hz, RL 2.4 Ω, "node 0 = bus minus (PGND), NEUT = line neutral / PE" |
| 5–74 | `---- PFC + front end (final Phase B design) ----` | `B1` line source, `Lsrc`, EMI (`Cx1`, `Lcm1`/`Lcm2`, `Kcm`, `Cy1`/`Cy2`), `X§NTC1` (NTC_5R), bridge `DB1..DB4`, `Lboost` 700 µH, `M§QP` PFC MOSFET, `Dboost`, `Cbulk` 180 µF, `X§UP` = **LT1248** controller, line-sense, brown-out parts (`Dvac`, `Bens`, `Sen` …) |
| 75–171 | `---- LLC + L6599A + protection board (final Phase C design) ----` | half-bridge `M§Q1`/`M§Q2`, tank `Lr` 65 µH, `Lp` 320 µH, `Cr` 39 nF, transformer `Ls1`/`Ls2` + `K1`, rectifiers `D1`/`D2`, `Co1`, `Lf`, `Cf`, load `RL`, shunt `Rsh` 3 mΩ, feedback `X2` = **LT1431**, `X1` = **PC817**, `XU1` = **L6599A**, `XS` = protection board (C4SEC), `X3` = fault opto |
| 172–174 | `---- Phase D integration parts ----` | `Rcm NEUT 0 10Meg`, `Cyiso SGND 0 2.2n` |
| 175–233 | `---- Phase D directives ----` | `.param N=6 …`, `.options`, `.ic`, `.save`, all `.meas`, `.four`, `.tran` |

   4. Use Ctrl+F (Search) inside the text window to jump to a name, e.g. `XU1`, `.meas`, `.ic`.

2. **A picture of the structure**: open `Simulation/Schematics/SDR240_full_system.asc` (or show `images/LTspice_full_system_sheet_PHASE1/fs_overview.png`). Say clearly: *"This sheet draws the Phase 1 integrated model. The final model is the D5 netlist with the L6599A and LT1248 controllers; the hardware schematic is the KiCad PDF."* For the final hardware use `Hardware/Outputs/SDR240_schematic.pdf` or `images/KiCad_schematic_FINAL/sheet_p01..p07.png`.

### Where things are in D5 (real names)

| What | Element / node in D5 | Notes |
|---|---|---|
| AC source | `B1 SRC NEUT V=Vline(time)` + `Lsrc SRC L {Lline} Rser={Rline}` | `Vline` = `Vpk*sin(2*pi*fline*t)`; `.param case=2` selects 230 V / 50 Hz from `table(case,1,115,2,230,3,88,4,264)` |
| Line voltage / current | `V(L,NEUT)`, `I(Lsrc)` | used by Pin, PF, THD |
| 400 V bus | `V(BUS)` (node 0 is bus minus) | in the PFC benches it is `V(BUS,PGND)` |
| PFC bias supply | `Vcc VCCP 0 PWL(… 18)` | 18 V |
| PFC control | `V(VAOUT)` voltage-loop output, `V(VREF)`, `V(SSP)` soft start, `V(OVPS)`, `V(PFC_SW)` drain | |
| LLC bias | `VVCC VCC 0 15` | 15 V |
| LLC control | `V(CSS)`, `V(DELAY)`, `V(ISEN)`, `V(LINE)`, `V(SW)` half-bridge node, internal `V(xu1:fsw)` (kHz), `V(xu1:bur)`, `V(xu1:lat)`, `V(xu1:dst)` | `xu1:` = node inside the L6599A macro |
| Resonant tank | `I(Lr)`, `V(P)` (resonant capacitor node) | |
| Output | `V(OUT)-V(SGND)` (after `Lf`), `V(OUT1)` (before `Lf`), `V(RTNS)` | load `RL OUT RTNS {RL}`, RL = 2.4 Ω |
| Feedback | `V(K)` (LT1431 cathode / opto LED) | |
| Protection | `V(FLA)`, `V(DOK)` DC-OK, `V(DELAY)` | board `XS`, `TSC={TSC}` |
| Secondary bias | `Vbias VB SGND 12` | |

**Only the signals in the `.save` line (line 180) are in the D5 RAW.** List: `V(L) V(NEUT) I(Lsrc) V(BUS) V(VAOUT) V(OUT) V(OUT1) V(SGND) V(RTNS) V(K) V(CSS) V(ISEN) V(LINE) V(DELAY) V(FLA) V(DOK) V(xu1:fsw) V(xu1:bur) V(xu1:lat) V(xu1:dst) I(Lr) Id(Q1) I(Lboost) I(Vcc) I(VVCC) I(Vbias) V(VCCP) V(VCC) V(PFC_SW) V(SW) V(S1) V(S2) V(P) V(VREF) V(SSP) V(OVPS)`.
Anything else (for example the PFC gate) cannot be plotted from this RAW.

### Directives and `.meas` lines
- In the netlist window: search `.meas` (first one at line 181, last at line 230), `.tran` (line 231), `.ic` (line 179), `.options` (lines 177–178).
- In a schematic: directives are the text blocks that start with a dot; on `SDR240_full_system.asc` they are at the bottom-left ("SPICE DIRECTIVES – copied verbatim from s4_0_smoke.net").
- Full verbatim list per bench: `09_Reference_Files_and_Dependencies/bench_digests/<folder>_<bench>.md`.

## C. Open a stage schematic or a bench

| Want | Open | Kind |
|---|---|---|
| Front end (inrush) | `Simulation/S1_FrontEnd/S1_T01_Inrush.asc` | schematic, Phase 1 (only S1 evidence) |
| PFC (drawing) | `Simulation/S2_PFC/S2_T01_Steady.asc` | schematic, Phase 1 |
| PFC (final) | `Simulation/S2_PFC/B/B_REG_T01c2.net` | netlist |
| LLC (final) | `Simulation/S3_LLC/C/C2_a_full.net` | netlist |
| LLC + protection (final) | `Simulation/S3_LLC/C/C4_p0_full.net` | netlist |
| Protection timing (final) | `Simulation/S3_LLC/C/C4t_t1_ovl13.net` | netlist (runs in seconds) |
| Behavioural LLC drawings | `Simulation/Schematics/S3b_LLC_feedback_frozen.asc`, `S3c_LLC_protection_frozen.asc`, `S4_one_way_cascade_r230.asc` | schematics (label-connected), Phase 1 |

On a schematic: each block is a dashed box with a title (e.g. "STAGE 2 – PFC (power)"); nets are named with labels (`BUS`, `OUT`, `SGND`, `PGND` …). Grounds on `SDR240_full_system.asc`: node 0 = neutral, `PGND` = PFC/LLC power ground, `SGND` = isolated secondary, tied to 0 by `Riso` 10 MΩ.

## D. Open existing results without rerunning

1. LTspice > File > Open, choose the waveform type (*.raw) and open e.g. `Simulation\S4_System\D\D5_p1_230_full.raw`.
   - It is 1.46 GB; loading takes time and memory. Open it before the session, not during a question.
   - A lighter integrated example: `Simulation\S4_System\D\D5_p0_smoke.raw` (40 MB, but only 2 ms — start-up, not steady state).
2. Plot Settings > Visible Traces (or right-click > Add Trace): pick signals from the list (see the `.save` list above).
3. If the matching netlist or schematic is open, clicking on it probes the RAW.
4. Open the `.log` next to the RAW (any text editor, or View > SPICE Output Log while that file is active) for the numbers.

**Plot configurations:** the project has **no `.plt` files**. Build the plots from the trace lists in `04_Waveform_Viewer_and_Graph_Extraction/GRAPH_RECIPES.md`. If you want to keep a layout, use Plot Settings > Save Plot Settings and save it **inside `Presentation_Preparation`**, not next to the original RAW.

## E. Dependencies and paths

| Bench family | How it finds its models | Can it run from another folder? |
|---|---|---|
| S1, S2 (`.asc`) and B benches | relative: `.include ../Models/SDR240_models.lib` or `../../Models/SDR240_models.lib`; `LT1248.sub` from the LTspice library | only if the folder levels are kept |
| C benches (C1, C2, C4, C4t, F2) | **absolute** `.include C:/Users/pc/Desktop/SDR-240-24-Project/Simulation/Models/L6599A_macro.sub` and `.../S3_LLC/C/C4_secprot.sub`; absolute LTspice library paths | only on this PC at this path |
| D5 | absolute paths to `SDR240_models.lib`, `bias/merged.nodeset`, `L6599A_macro.sub`, `C4_secprot.sub`; library `LT1248.sub`, `LT1431.sub`, `PC817.sub`, `LTC.lib`, `LTC3.lib`, `standard.dio`, `standard.mos` | only on this PC at this path |
| RunKits | every file in the kit folder, includes by file name only | yes — that is what the kits are for (validated 2026-12-09) |
| `s4c_r230` (Phase 1) | `PWL file="C:/…/S4_System/bus_r230.pwl"` | only on this PC (RunKit 5 has a local copy) |

LTspice standard library location on this PC: `C:\Users\pc\AppData\Local\LTspice\lib\` (`sub\` for LT1248/LT1431/PC817, `cmp\` for standard.dio/.mos).
The working directory is the folder of the opened file: LTspice writes the `.raw`/`.log` next to it.

## F. Images in this folder

| Folder | Content | Status |
|---|---|---|
| `images/LTspice_full_system_sheet_PHASE1/fs_*.png` | Screenshots of `SDR240_full_system.asc`: overview, stage 1, PFC power, PFC control, LLC tank, LLC control, transformer/output, feedback, protection, compensation zoom | Phase 1 drawing (structure only) |
| `images/KiCad_schematic_FINAL/sheet_p01..p07.png` | Pages of the final KiCad schematic | FINAL hardware |

No new screenshots were made for this package; no annotated copies were made.
