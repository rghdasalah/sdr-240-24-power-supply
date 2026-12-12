# 16 — Hardware deliverables: schematic, BOM, PCB, 3D (academic level)

**Scope and status.** This is an academic hardware realisation of the simulated design: a complete, consistent
schematic, BOM, a first-pass PCB and a 3D/enclosure model, all generated from one parts table. It is **not** a
production layout and **not** a safety-assessed design: creepage/clearance, thermal, EMI and magnetics data are
first-pass values that a real design would have to verify (§7). Evidence tags as elsewhere: [A] datasheet,
[Sim] simulation, [Calc] calculation, [C] design choice, [D] assumption / not verified.

## 1. One source of truth, generated outputs

| File | What it does |
|---|---|
| `Hardware/parts.py` | 167 parts: ref, value, MPN, footprint, sheet/block, pin→net map. Transcribed from the final simulated netlists (S1+S2: `B_T18b_brownout.net`; S3: `C4_p0_full.net` + `C4_secprot.sub`). Simulation-only elements are excluded and listed in `SIM_ONLY` |
| `gen_bom.py` | BOM (`Hardware/BOM/SDR240_BOM.csv/.md`): 167 parts, 130 lines, evidence column (simulated / hardware addition) |
| `gen_sch.py` | KiCad 10 hierarchical schematic: root sheet with the power-flow block diagram + 6 stage sheets |
| `gen_libtables.py` | Project symbol library `SDR240.kicad_sym`, `sym-lib-table`, `fp-lib-table` (project opens self-contained) |
| `check_netlist.py` | Compares the KiCad-exported netlist with `parts.py`, pin by pin |
| `gen_fp.py` | 6 custom magnetics footprints (`SDR240.pretty`) |
| `gen_pcb.py` | PCB: footprints, nets, isolation classification, placement, keep-out, net classes, Specctra DSN |
| `import_ses.py`, `make_outputs.sh` | Import the Freerouting result; DRC, Gerbers, drill, position file, STEP, PDF, renders |
| `FreeCAD/gen_enclosure.py` | DIN-rail enclosure (datasheet size) + layout envelope + board fit check |

Re-running the scripts regenerates everything; nothing is hand-edited.

## 2. Simulation vs hardware

* **Simulated parts** (BOM "simulated"): every part whose model is in the validated netlists.
* **Hardware additions** (BOM "hardware addition", not simulated): fuse F1, terminals J1/J2/J3, the auxiliary
  flyback supply (sheet 6: TNY285, T2, U12 …), DC-OK relay K1/Q5, the thermal switch TS1 as a part, the RV1
  trimmer, the CYISO1 Y-capacitor. The aux supply replaces the ideal VCC/VB sources of the simulation.
* **Simulation-only elements** (not on the board): sources, loads, solver resistors, injection sources,
  measurement fixtures — the full list is `SIM_ONLY` in `parts.py` and the last section of the BOM.

## 3. Schematic [C]

* Root sheet: block diagram of the power flow and one sheet symbol per stage. Stage sheets: 1 Input/EMI/bridge,
  2 PFC (LT1248), 3 LLC primary (L6599A), 4 LLC secondary + feedback, 5 protection board, 6 aux supply.
* Each sheet is organised in framed functional blocks (e.g. "EMI filter", "Half bridge", "Fault timer") with a
  notes field that carries the design notes from `parts.py`. Connections are by net labels (equal text = same
  net); boxed global labels are nets shared between sheets (17 nets, e.g. BUS, VCC, VB, OPC, SGND).
* **Validation:** KiCad ERC **0 violations**; the netlist exported by `kicad-cli` matches `parts.py`
  **pin for pin** (167 parts, 426 pins, 111 nets, 0 differences).
* **Design error found and fixed by this step.** The PFC soft-start node (LT1248 pin 13, primary) and the
  TL431 soft-start node (secondary) were both named `SS` in their (separate) simulations. In one schematic the
  global label joined them: a primary-to-secondary short. Found by the PCB isolation check (§4); the secondary
  net was renamed `SS_SEC`. All other cross-sheet nets were reviewed and are intentional.
* Outputs: `Hardware/Outputs/SDR240_schematic.pdf`, `Hardware/Outputs/schematic_svg/`.
* Limitation: label-connected sheets are complete and checkable but less pictorial than a hand-drawn
  schematic; signal flow is explained by the block frames, the root diagram and docs 08–15.

## 4. PCB

### 4.1 Isolation classification and placement [C]
Every net is classified PRIMARY or SECONDARY by a flood fill from `SGND` that is not allowed to cross the
isolation parts (T1, T2, opto U3/U5/U12, Y-cap CYISO1): 51 secondary nets, the rest primary. Placement:

`[ primary: Input/EMI → PFC → LLC primary → aux ] | barrier column: T1, T2, U3, U5, U12, CYISO1 | [ secondary: rectifier → output filter → output terminals, feedback, protection, aux outputs ]`

* Barrier parts are rotated so their primary pins face the primary side; a 5 mm copper keep-out (no tracks,
  vias or pours on either layer) runs the full board height on the barrier line.
* Parts are grouped per functional block (the schematic frames) and packed per stage, so each power loop's
  parts are close together; AC input on the left edge, 24 V output terminals on the secondary side.

### 4.2 Net classes (IPC-2221B, academic values)

| Class | Nets | Clearance | Track |
|---|---|---|---|
| HV_400V | AC_L, L, N, L1, N1, L2, XD, VRECT, BUS, PFC_SW, A, P | 1.0 mm | 1.5 mm |
| OUT_10A | OUT1, OUT, RTNS, S1, S2 | 0.4 mm | 2.5 mm (2 oz copper assumed, ≈ 20 °C rise at 10 A) |
| GND_PRI / GND_SEC | PGND, RTN / SGND | 0.25 mm | 0.6 mm |
| Default | all others | 0.25 mm | 0.3 mm |

**HV spacing basis.** The first pass used IPC-2221B B2 (external, uncoated, 301–500 V): 2.5 mm. DRC showed that
this cannot be met between the pins of the chosen packages themselves (TO-220F, TO-263, 1206 dividers,
terminal and bridge pins), so the board could not be routed. The layout therefore assumes **conformal coating**
and uses IPC-2221B B4 (0.8 mm, rounded up to 1.0 mm) for functional HV spacing. D1 was moved to the 2-pin
TO-220F-2 package (5.08 mm pitch). The remaining exception is Q1 (TO-220F-3, 2.54 mm pin pitch), inherent to
the package. Primary-to-secondary **isolation** is a separate matter and does not rely on these classes: it is
the barrier of §4.1 (5 mm keep-out, transformer/opto/Y-cap bodies), see §7.

HV nodes that sit on fine-pitch IC pins (SW, HVG, VBOOT on L6599A pins 14–16; TAUX_P on TNY285 pin 5) are not
in the HV class: their spacing is set by the IC pin-out (NC pins next to the HV pins), which is how those ICs
are meant to be laid out.

### 4.3 Routing and DRC [Sim-tool results, not hardware]

* **Autorouter:** Freerouting 2.6 (headless, 40 passes, optimizer), 2 layers. Result: **all 111 nets connected**
  (KiCad DRC: **0 unconnected items**), 169 vias, ≈ 10 min run.
* **"Necked" segments — must be fixed before any real build.** Where a connection did not fit at its class
  width, Freerouting routed it at 0.15 mm. KiCad DRC reports these as 138 `track_width` errors. The list with the
  pads at the necked ends is `Hardware/Outputs/pcb/necked_tracks.txt`:

  | Net (class) | Necked length | Assessment |
  |---|---|---|
  | OUT1 (OUT_10A) | 190 mm | **power path** (D3/D4 → C20–C22 → L3) partly necked: **not acceptable** for 10 A |
  | RTNS (OUT_10A) | 117 mm | **power return** (J2 ↔ shunt RSH3) partly necked: **not acceptable** |
  | PFC_SW (HV) | 76 mm | **power loop** L1–Q1–D1 partly necked: **not acceptable** |
  | VRECT, BUS (HV) | 211 / 195 mm | partly power (BR1/CIN1/L1, C1/D1), partly divider sense branches (µA, acceptable) |
  | ISEN, ISNS, DKC, VR, GTDR (Default) | 5–83 mm | signal nets, mA level: electrically acceptable at 0.15 mm, but below the 0.3 mm default (manufacturability) |

  One placement iteration with more spacing around the power parts (board 352 mm) did **not** remove the necking
  (it moved to other nets), so the compact 307 mm placement was kept. The proper fix is manual routing of the
  power loops with copper pours (short, wide, low-loop-area connections), which is the normal practice for an
  SMPS power stage and is listed as future work (§7).
* **Other DRC items:** 4 `clearance` = Q1 TO-220F pin-to-pin (package-inherent, §4.2); 23 `silk_overlap`
  (reference text overlaps, cosmetic). No shorts.
* **Outputs:** `Hardware/Outputs/SDR240_gerbers.zip` (Gerber X2 + Excellon drill + job file),
  `gerbers/SDR240-pos.csv` (placement), `pcb/SDR240_layers.pdf`, `pcb/render_top|bottom|iso.png`,
  `pcb/drc.rpt`. **These are academic outputs and are not released for fabrication** (necked power tracks,
  unverified magnetics footprints).

### 4.4 Size
The single-board academic layout is **307 × 114 mm** (2 layers, 2 oz copper assumed). It does **not** fit the product's DIN-rail
enclosure (63 × 125.2 × 113.5 mm, inner ≈ 110 × 122 mm [A]): the real product uses a much denser
construction (double-sided assembly, stacked/vertical sub-boards, potting-free tight spacing). Compacting
the layout is future work (§7).

## 5. 3D and enclosure
* Board STEP from KiCad (`Hardware/KiCad/SDR240/SDR240.step`, stock 3D models; custom magnetics have no 3D
  model yet: they appear as outlines only). Tallest part with board: 46 mm.
* `FreeCAD/gen_enclosure.py` builds (1) the datasheet-size DIN-rail enclosure, 63 × 125.2 × 113.5 mm, 1.5 mm
  wall, vent slots, TS-35 rail channel; (2) a layout envelope 63 × 121 × 314 mm that holds the academic board
  upright; and places the board STEP inside. Fit check (`enclosure_fit.txt`): board does **not** fit the
  datasheet enclosure (see §4.4); component height 46 mm fits the 63 mm width.
* Outputs: `SDR240_enclosure.FCStd`, `enclosure_datasheet_63x125x113.step`, `enclosure_layout_envelope.step`.

## 6. How to regenerate
```
cd Hardware
py -3.14 -I gen_bom.py; py -3.14 -I gen_sch.py; py -3.14 -I gen_libtables.py; py -3.14 -I gen_fp.py
kicad-cli sch erc ...; kicad-cli sch export netlist ...; py -3.14 -I check_netlist.py
"<KiCad>/bin/python.exe" -I gen_pcb.py "<KiCad>/share/kicad/footprints"
java -jar freerouting-2.6.jar -de KiCad/SDR240/SDR240.dsn -do KiCad/SDR240/SDR240.ses --router.autorouter.max_passes=40   (Java 25)
"<KiCad>/bin/python.exe" -I import_ses.py; bash make_outputs.sh
freecadcmd FreeCAD/gen_enclosure.py
```

## 7. Limitations and future work (hardware)

**Must be done before any prototype (not done here):**
1. Route the power loops by hand with copper pours: PFC loop (L1–Q1–D1–C1–RSENSE1), half-bridge and resonant
   tank (Q2/Q3–L2–T1–Cr), secondary rectifier loop (T1–D3/D4–C20…C22) and the 10 A output path to J2. Remove all
   necked segments (§4.3).
2. Magnetics: real footprints and 3D models from the chosen bobbins (T1 PQ35, L2 PQ26, L1 toroid, LCM1, T2
   EE16, L3); verify I_sat (L_r ≥ 10–12 A, doc 15) and winding/insulation system for reinforced isolation.
3. Isolation: the 5 mm keep-out is an academic barrier. A real design needs creepage/clearance per
   IEC 62368-1 for reinforced insulation at 250 VAC (typically ≥ 6.4 mm creepage on the PCB, more at altitude /
   pollution degree 2), a routed slot under the optocouplers if needed, and optocouplers / Y-capacitor with
   reinforced ratings. T1/T2 pin-row spacing (30 / 15 mm) is a placeholder.
4. Thermal: heatsinks HS1 (Q1/D1), HS2 (Q2/Q3), HS3 (D3/D4) are not modelled; TO-263 parts need copper area or
   a heatsink; losses from doc 15 (η 96 %) ≈ 10 W total.
5. Verify the four pin-outs marked "to verify" in `parts.py` (LT1431, LT1004, LTC6702, TNY285).
6. EMI layout review (loop areas, Y-cap return to PE, input filter separation).

**Accepted academic limitations:**
* Board size 307 × 114 mm, single board, does not fit the 63 × 125 × 113 mm product enclosure (§4.4).
* HV spacing assumes conformal coating (IPC-2221B B4); Q1 pin pitch is below the class value.
* The aux supply (sheet 6) and other hardware additions (§2) are not simulated.
* The dead-short behaviour of the protection (doc 15 §4.6) is a circuit limitation, not a layout one.
