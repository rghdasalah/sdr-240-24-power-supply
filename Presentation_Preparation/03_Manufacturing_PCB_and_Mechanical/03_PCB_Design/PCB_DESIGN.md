# 03 — PCB design: placement, isolation, net classes, routing, DRC

**Images (copies of existing kicad-cli renders):**
- `images/render_top.png`, `render_bottom.png`, `render_iso.png`: the routed board.
- `images/place_top.png`: the placement before routing (HISTORICAL).

**Evidence files:** in `09_Reference_Files/Hardware_copy/`:
- `Outputs/pcb/drc.rpt`, `Outputs/pcb/necked_tracks.txt`, `Outputs/pcb/SDR240_layers.pdf`;
- `KiCad/SDR240/pcb_summary.json`, `freerouting.log`.

Tags: [C] design choice, [D] assumption / not verified, [file] value read directly from a project file.

## 1. Key numbers (say these from memory)

| Item | Value | Source |
|---|---|---|
| Board | **307.1 × 114.0 mm**, 2 layers, FR-4 1.6 mm | doc 16 §4.4. The Gerber job file gives 307.2 × 114.1 mm, measured over the outline line width [file] |
| Parts | 167 footprints, **all on the top side** | `SDR240-pos.csv`: no row is "bottom" [file] |
| Nets | 111 | doc 16 §3 |
| Routing | 1225 track segments, **168 vias**, 0 unconnected, total trace length 7778.89 mm | `.kicad_pcb`, `freerouting.log`, `drc.rpt` [file] |
| Copper pours | **none**. The only zone is the `ISOLATION_BARRIER` keep-out | `.kicad_pcb` [file] |
| DRC | **165 violations** = 138 track_width + 23 silk_overlap + 4 clearance; **0 unconnected pads; 0 footprint errors** | `drc.rpt` [file] |

> Note on vias: doc 16 §4.3 says "169 vias". The board file holds **168** via objects, and the router log ends with
> "vias 168". (The 169th text match for "(via" in the file is the keep-out rule `(vias not_allowed)`.) The board
> file has 154 vias with a 0.4 mm drill and 14 with a 0.6 mm drill. These are exactly drill tools T1 (154) and
> T2 (14) in the drill table.
> If asked, say **168**.

## 2. Placement and the isolation barrier [C]

```
 x = 0 mm                                         x ≈ 196 mm                                   x = 307 mm
 ┌──────────────────────────────────────────────────┬─┬───────────────────────────────────────────┐
 │ PRIMARY                                          │B│ SECONDARY                                 │
 │ AC in J1, F1, EMI filter, NTC, BR1 → PFC (L1, Q1,│A│ D3/D4 rectifier → C20–C22 → L3 → J2 24 V  │
 │ D1, C1, LT1248) → LLC primary (Q2/Q3, L2, L6599A)│R│ LT1431 feedback, protection board, K1/J3  │
 │ → aux flyback primary                            │R│ aux secondary output                      │
 │                                                  │I│                                           │
 │   barrier parts straddle the line: T1, T2, U3, U5, U12 (optos), CYISO1 (Y-cap)                │
 └──────────────────────────────────────────────────┴─┴───────────────────────────────────────────┘
                     5 mm copper keep-out, both layers, full board height (no tracks / vias / pours)
```

- **Classification:** every net is called PRIMARY or SECONDARY by a flood fill that starts at `SGND` and may not
  cross the isolation parts (T1, T2, U3, U5, U12, CYISO1). Result: **51 secondary nets**; all the others are
  primary. The list is in `pcb_summary.json`, and the barrier is at x = 196.1 mm.
- The barrier parts are rotated so that their primary pins face the primary side.
- Parts are grouped per functional block (the schematic frames) and packed per stage. This keeps each power
  loop's parts together, with 4 mm minimum to the board edge (`gen_pcb.py`, MARGIN).
- **Why the flood fill matters:** it found the `SS` net that joined primary and secondary
  (see `02_Schematic_and_BOM`).
- **What the barrier is NOT:** it is an academic 5 mm barrier, not a verified reinforced-insulation design.
  - IEC 62368-1 reinforced insulation at 250 VAC typically needs **≥ 6.4 mm creepage on the PCB**, and more at
    altitude / pollution degree 2.
  - It may need a routed slot under the optocouplers, and optos / Y-cap with reinforced ratings.
  - The T1/T2 pin-row spacing (30 / 15 mm) is a placeholder (doc 16 §7 item 3).

## 3. Net classes (IPC-2221B, academic values) [C]

| Class | Nets | Clearance | Track | Via Ø / drill |
|---|---|---|---|---|
| HV_400V | AC_L, L, N, L1, N1, L2, XD, VRECT, BUS, PFC_SW, A, P | 1.0 mm | 1.5 mm | 1.2 / 0.6 mm |
| OUT_10A | OUT1, OUT, RTNS, S1, S2 | 0.4 mm | 2.5 mm | 1.2 / 0.6 mm |
| GND_PRI / GND_SEC | PGND, RTN / SGND | 0.25 mm | 0.6 mm | 0.8 / 0.4 mm |
| Default | everything else | 0.25 mm | 0.3 mm | 0.8 / 0.4 mm |

**Source:** `gen_pcb.py` (CLASSES), written into `SDR240.kicad_pro`.

**HV spacing story** (doc 16 §4.2). This is a good answer to "why 1.0 mm for 400 V?":
1. The first pass used IPC-2221B **B2** (external, uncoated, 301–500 V) = **2.5 mm**.
2. That cannot be met *between the pins of the chosen packages themselves*: TO-220F, TO-263, 1206 dividers,
   terminal and bridge pins. The board could not be routed.
3. So the layout **assumes conformal coating** and uses IPC-2221B **B4** = 0.8 mm, rounded up to **1.0 mm**.
4. D1 was moved to the 2-pin TO-220F-2 (5.08 mm pitch). The one remaining exception is **Q1 TO-220F-3**:
   2.54 mm pin pitch, 0.635 mm pad gap. This gives the 4 DRC clearance errors; it is inherent to the package.
5. HV nodes on fine-pitch IC pins (SW, HVG, VBOOT on L6599A pins 14–16; TAUX_P on TNY285 pin 5) are left out of
   the HV class on purpose. Their spacing is set by the IC pin-out (NC pins next to the HV pins).

**10 A track:** 2.5 mm assumes **2 oz copper**, for about a 20 °C rise at 10 A (IPC-2221, comment in
`gen_pcb.py`). See `04_Manufacturing_Files` §4: the KiCad stack-up / Gerber job file still says 35 µm (1 oz).

## 4. Routing [tool result, not hardware]

- **Autorouter:** Freerouting 2.6 (Java 25), headless, 2 layers, up to 40 passes plus the optimiser.
  The run took **10 min 28 s** (`freerouting.log`).
- The log says the auto-routing stage "started with 313 unrouted nets" and ended at 0 unrouted, but only after
  a **neck-down fallback**. The log line reads: "Fallback auto-neckdown (neck_width_um=150.0) was used because
  routing remained incomplete". The log also reports 56 connections routed at the neck width.
- **Result:** 100 % connected (DRC: 0 unconnected), but **10 nets contain 0.15 mm "necked" segments**:

| Net (class) | Necked segments / length | Pads at the necked ends | Assessment (doc 16 §4.3) |
|---|---|---|---|
| OUT1 (OUT_10A) | 28 / 189.7 mm | C20–C22, D3, D4, L3 … | **power path: not acceptable** for 10 A |
| RTNS (OUT_10A) | 13 / 117.1 mm | J2.3, J2.4, RSH3 … | **power return: not acceptable** |
| PFC_SW (HV) | 9 / 76.4 mm | D1.2, L1.2, Q1.2 | **PFC power loop: not acceptable** |
| VRECT (HV) | 14 / 210.6 mm | BR1, CIN1, L1, DBYP1, RIAC1 | partly power, partly µA sense branches |
| BUS (HV) | 17 / 194.6 mm | C1, D1, DBYP1, RTOP1, T2 | partly power, partly µA divider branches |
| ISEN, ISNS, DKC, VR, GTDR (Default) | 2–20 segs / 4.8–82.6 mm | signal pads | mA level: electrically OK, but below the 0.3 mm default (manufacturability) |

- **One re-placement attempt with more spacing** (board 352 mm) did not remove the necking; it only moved it to
  other nets. The compact 307 mm placement was kept (doc 16 §4.3).
- **The proper fix** is manual routing of the power loops with copper pours (short, wide, small loop area),
  which is normal practice for an SMPS power stage.
- The user decision recorded on 2026-12-09 is that PCB routing is **not reopened**. The fix is listed as
  "must do before any prototype":
  1. PFC loop L1–Q1–D1–C1–RSENSE1;
  2. half bridge + resonant tank Q2/Q3–L2–T1–Cr;
  3. rectifier loop T1–D3/D4–C20…C22;
  4. the 10 A path to J2.

## 5. DRC breakdown (how to read `drc.rpt`)

| Type | Count | Meaning | Severity |
|---|---|---|---|
| track_width | 138 | 0.15 mm segments (the necked nets above) are below the board minimum of 0.2 mm and below their class width | **blocks fabrication** for the power nets |
| clearance | 4 | Q1 TO-220F pin-to-pin, 0.635 mm actual vs the 1.0 mm HV class | package-inherent, accepted with conformal coating |
| silk_overlap | 23 | reference text overlaps | cosmetic |
| unconnected | 0 | — | — |
| shorts | 0 | none reported | — |

## 6. Size vs the product [A] vs [C]

- The academic single board, 307 × 114 mm, **does not fit** the product's DIN-rail housing
  (63 × 125.2 × 113.5 mm; inner about 110 × 122 mm).
- The real product uses a much denser construction: double-sided assembly, stacked or vertical sub-boards, tight
  spacing.
- We therefore designed **our own** enclosure around our board (`06_Mechanical_Enclosure`). The v1 file
  `enclosure_fit.txt` records "DOES NOT FIT" for the datasheet box.

## 7. Thermal / EMI / magnetics: not done (say so plainly)

- **Heatsinks** HS1 (Q1/D1), HS2 (Q2/Q3) and HS3 (D3/D4) are not modelled thermally. TO-263 parts need copper
  area or a heatsink.
- **Custom magnetics footprints** (`SDR240.pretty`): pin positions are placeholders, and there are no 3D models.
  In the 3D views they appear as outlines (PCB STEP) or as placeholder volumes (enclosure).
- **EMI layout review** has not been done: loop areas, Y-cap return to PE, input filter separation.
