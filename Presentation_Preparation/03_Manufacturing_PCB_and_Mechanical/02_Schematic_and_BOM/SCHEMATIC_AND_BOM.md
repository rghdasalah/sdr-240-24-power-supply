# 02 — Schematic and BOM

Images: `images/schematic_page_01.png` … `_07.png` are page renders of `Hardware/Outputs/SDR240_schematic.pdf`. They
were made for the v2 deck. The PDF itself and the SVG sheets are in `09_Reference_Files/Hardware_copy/Outputs/`.

## 1. Schematic: what to say

- **Tool and form:** KiCad 10 hierarchical schematic, **generated** by `gen_sch.py` from `parts.py`.
- **Sheets:** a root sheet with a power-flow block diagram, plus 6 stage sheets:

| Sheet | Content | Main ICs / power parts |
|---|---|---|
| 1_Input | Fuse, terminal, EMI filter (X/Y caps, CM choke), NTC, bridge, bypass diode, PFC current sense | F1, J1, LCM1, CX1, CY1/CY2, NTC1, BR1 GBU8J, DBYP1 1N5408, RSENSE1 |
| 2_PFC | CCM boost PFC | U1 LT1248, Q1 SPA11N60C3, D1 RFUH10TF6S, L1, C1 180 µF 450 V |
| 3_LLC_Primary | Half bridge, resonant tank, LLC controller | U2 L6599A, Q2/Q3 IPB65R420CFD, L2 65 µH, resonant capacitor, T1 (PQ35, n = 8), U3 fault opto, TS1 thermal switch |
| 4_LLC_Secondary | Rectifier, output filter, feedback | D3/D4 RB238NS100, C20–C22, L3, U4 LT1431, U5 PC817 feedback opto, CYISO1 Y-cap, RV1 adjust, J2 |
| 5_Protection | Secondary protection board | U6 LT1004, U7 LT1638, U8–U10 LTC6702, Q4/Q5, DC-OK relay K1, J3 |
| 6_Aux_Supply | Standby flyback (**not simulated**) | U11 TNY285, T2 EE16, U12 PC817 |

- **Connectivity:** wires are replaced by **net labels**; the same text means the same net. Boxed **global labels**
  carry the 17 nets shared between sheets (for example BUS, VCC, VB, OPC, SGND). Each sheet is drawn as framed
  functional blocks ("EMI filter", "Half bridge", "Fault timer" …), with design notes taken from `parts.py`.
- **Checks (evidence files are in `Hardware_copy/KiCad/SDR240/`):**
  - KiCad ERC: **0 errors, 0 warnings** (`erc.rpt`). Four check types were set to ignore; the report lists them:
    a global label that appears only once, four connection points joined, SPICE model issue, and footprint
    filter mismatch.
  - The netlist exported by kicad-cli equals `parts.py` **pin for pin**: 167 parts, 426 pins, 111 nets,
    0 differences (`check_netlist.py`; result recorded in doc 16 §3 and PROGRESS_FINAL.md).
- **A real design bug was found by this flow.** The PFC soft-start node (LT1248 pin 13, primary side) and the TL431
  soft-start node (secondary side) were both called `SS` in their separate simulations. In one schematic the global
  label joined them, which made a primary-to-secondary short. The PCB isolation flood fill found it, and the
  secondary net was renamed `SS_SEC` (doc 16 §3).
- **Honest limitation:** label-connected sheets are complete and checkable, but they are less pictorial than a
  hand-drawn schematic. Signal flow is explained by the block frames, the root diagram and docs 08–15.

## 2. BOM

Files: `Hardware/BOM/SDR240_BOM.csv` (machine-readable) and `SDR240_BOM.md` (readable, grouped by stage).
Columns: Sheet, Qty, References, Value, Part (MPN), Footprint, Evidence, Notes.

**Counts.** Recomputed from the CSV while building this package, by reading the file only:

| BOM section | Lines | Parts |
|---|---|---|
| AC input / EMI / bridge | 11 | 13 |
| PFC (LT1248) | 28 | 36 |
| LLC primary (L6599A) | 28 | 35 |
| LLC secondary / output / feedback | 22 | 27 |
| Secondary protection board | 31 | 46 |
| Auxiliary supply (not simulated) | 9 | 10 |
| **Total** | **129** | **167** |

**Evidence column.**
- 113 lines are "simulated": the part or its model is in the validated LTspice netlists.
- 16 lines are "hardware addition (not simulated)". These hold **17 parts**, because one line is DA11 + DA12. The
  16 lines are F1, J1, J2, J3, CVCC2, RV1, K1, and the aux-supply parts C30, C31, CBP11, DA11/DA12, DZA1, RA1, T2,
  U11, U12.
- **Careful with wording:** the deck (slide 64) and assembly note 2 say "16 parts are hardware additions". Per the
  CSV this is 16 *lines* (17 parts). Report v2 says "16 lines", which is the correct form. If asked, say
  "16 BOM lines, 17 parts".
- Doc 16 §2 also names the thermal switch TS1, the Y-capacitor CYISO1 and Q5 as hardware additions. In the BOM's
  Evidence column all three are marked "simulated" (TS1 is a 95 °C bimetal switch; Q4/Q5 are 2N7002 on the
  protection sheet). The BOM file is the generated deliverable, so quote the BOM.

**Two sections at the end of the BOM:**
- *Simulation-only elements (not in the BOM)*: sources, loads, solver resistors, injection sources and measurement
  fixtures, listed per netlist (`SIM_ONLY` in `parts.py`).
- *Not yet specified to part-number level*:
  - custom magnetics L1, L2, T1, T2 (and LCM1 if not a catalog part): electrical spec only, no winding spec;
  - heatsinks HS1 (Q1, D1), HS2 (Q2, Q3), HS3 (D3, D4).

**Notable part changes that the BOM records** (from the Notes column):
- BR1 GBU8J replaces 4 × RR2LAM6S, and DBYP1 is a 1N5408. Reason: hot-restart surge (Phase B, doc 14 §1.1).
- C1 180 µF 450 V sets the hold-up (the note says 39 ms).
- RDIS1/RDIS2: 2 × 510 kΩ = 1.02 MΩ for the X-cap discharge (the simulation used 1 MΩ).
- **Four pin-outs are marked "to verify"**: LT1431, LT1004, LTC6702 (dual), TNY285. These pin-outs were generated
  from the model node order, not checked against the datasheets (doc 16 §7 item 5).

## 3. Likely questions

| Question | Short answer (with source) |
|---|---|
| Is the schematic the same circuit as the simulation? | Yes for every "simulated" part. `parts.py` was transcribed from the final netlists, and the KiCad netlist matches `parts.py` pin for pin (doc 16 §1, §3). The aux supply, fuse, terminals, relay and trimmer are additions. |
| Why net labels instead of wires? | The sheets are generated by a script; labels keep the result checkable against `parts.py`. Trade-off: less pictorial (doc 16 §3). |
| Can I order this BOM? | Not completely. The custom magnetics (L1, L2, T1, T2) and the heatsinks have no orderable part numbers, and 4 pin-outs still need checking (BOM last section, doc 16 §7). |
| What is the evidence that the schematic is correct? | ERC 0, and the netlist compare shows 0 differences. These are tool checks of consistency, not proof that the circuit works. The circuit evidence is the simulations (Phase 1 and 2 packages). |
