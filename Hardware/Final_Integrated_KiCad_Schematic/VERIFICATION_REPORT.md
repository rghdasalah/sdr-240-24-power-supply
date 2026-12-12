# Verification report: integrated single-sheet KiCad schematic

**Date:** 2026-12-11
**New schematic:** `SDR240_Integrated.kicad_sch`, with PDF `SDR240_Integrated_Schematic.pdf` (A0, vector)
**Reference design:** `Hardware/KiCad/SDR240/`. This is the final hardware design: six label-connected sheets plus a root block diagram.
**Tool:** `_build/verify.py`. Raw results are in `_build/verify_result.json`, the netlists in `_build/*.xml`, and the ERC reports in `_build/erc_*.rpt`.

**Overall result: PASS.** The new sheet is electrically identical to the original design. No original file was changed.

## 1. Method

- **Netlist export.** `kicad-cli` (KiCad 10.0.8) exported a KiCad XML netlist from each schematic. Each export ran on a temporary copy, so no file of either project was opened for writing.
- **Components.** The reference designators were compared as sets. For each part, these were compared: value, footprint, MPN, Datasheet and the library symbol.
- **Connectivity.** Every net was compared as its set of `(reference, pin)` nodes, so net names played no part. Power-symbol and flag references (`#PWR…`, `#FLG…`) were excluded. Unconnected (no-connect) pins were compared as well.
- **ERC.** `kicad-cli sch erc --severity-all` was run on both schematics, each with its own project settings. The new project copies the original ERC settings.
- **Original files.** SHA-256 was computed for every file under `Hardware/` (122 files) before any work started. The check was repeated after the build. This folder was excluded from the check.

## 2. Results

| Check | Original | New | Result |
|---|---|---|---|
| Components (BOM parts) | 167 | 167 | identical: 0 differences in ref, value, footprint, MPN, datasheet or symbol |
| Nets (≥ 2 pins) | 106 | 106 | identical node sets |
| Connected pins | 426 | 426 | identical |
| No-connect pins (U2.13, U4.2/6/7, K1.5) | 5 | 5 | identical |
| Nets only in one design | – | – | none |
| ERC errors / warnings | 0 / 0 | 0 / 0 | no new issues |
| Original `Hardware/` files changed / missing / added | – | – | 0 / 0 / 0 (122 checked) |

- **ERC ignored checks.** Both projects ignore the same checks, because the project ERC settings were copied: "global label only once", "four connection points joined", "SPICE model issue" and "footprint filter".
- **No dependence on the ignored checks.** The new sheet has no global labels. The router never makes a junction with more than three connections.
- **Short circuits and open connections.** An accidental short would show up as two original nets merged into one. A missing or wrong connection or junction would show up as a split net. The node-set comparison found neither.
- **Opening in KiCad.** `kicad-cli` loads the file without errors for the ERC, netlist, SVG and PDF exports. The ERC reports no library-symbol mismatches.

## 3. How the sheet is drawn

| Item | Count |
|---|---|
| Wire segments | 797 |
| Junction dots | 137 |
| PGND ground symbols (primary) | 44 |
| SGND ground symbols (secondary) | 32 |
| Net-name labels (names only, each on an already wired net) | 63 |
| Hierarchical sheets / global labels / hierarchical labels | 0 / 0 / 0 |

Each legend corner also has one PGND symbol, one SGND symbol and two PWR_FLAGs.

- **Wiring.** Every signal net and every power net is drawn with real wires. This includes BUS 400 V, VRECT, VCC 15 V, VB 12 V, OUT1, OUT and RTNS, and all feedback and protection signals.
- **Ground symbols.** Only the two ground nets use ground symbols. Each sits at the end of a short wire from its pin.
- **Labels.** Removing all 63 labels would not change connectivity. They only display the original net names.
- **Isolation barrier.** The red dash-dot line marks the barrier. The router was not allowed to cross it, so only these parts straddle it: T1, T2, U3, U5, U12 and CYISO1.
- **Primary and secondary grounds.** PGND and SGND stay separate nets. They meet only through CYISO1 (2.2 nF Y1), exactly as in the original.

## 4. Net names

- **Kept.** 65 of the 106 nets keep their original name.
- **Auto-named.** The other 41 carry KiCad's automatic name, because no label was placed on them. Their connectivity is identical. The mapping (original name → new automatic name) is in `_build/verify_result.json` under `connectivity.renamed_nets`. Examples: `AC_L → Net-(F1-Pad1)`, `GATE → Net-(Q1-G)`, `VSNS → Net-(DVAC1-K)`, `HVG → Net-(U2-HVG)`.

## 5. Existing design points (reported, not changed)

No electrical errors were found by ERC or by the comparison. The original design files already flag the following items, which this work keeps unchanged:

- **Unverified pinouts.** The pinout must still be checked against the datasheet for these parts: U4 LT1431, U6 LT1004-2.5, U8/U9/U10 LTC6702 and U11 TNY285. The original MPN and value text say "pinout to verify" or "generated from model node order".
  - Example: on U4, pins 1 and 8 are both on net K. Pin 8 is named "V+" in the symbol.
- **Aux supply not simulated.** The aux supply (U11, T2 …) is a reference-design block that was not simulated, as noted on the original sheet 6.

## 6. Original project preserved

- **No writes to the original.** No file in `Hardware/KiCad/SDR240/`, `Hardware/BOM/`, `Hardware/Outputs/` or anywhere else under `Hardware/` was modified, created or deleted. The hash check covered 122 files.
- **Copied files.** The new folder holds copies of `SDR240.kicad_sym`, `SDR240.pretty/` and `fp-lib-table`, so it opens on its own.

## 7. Rebuild

Run these from `_build/`:

```
py -3.14 -I make_integrated.py    # placement.py + router.py -> ../SDR240_Integrated.kicad_sch (≈10 s)
py -3.14 -I verify.py             # netlist / ERC / hash checks -> verify_result.json
```
