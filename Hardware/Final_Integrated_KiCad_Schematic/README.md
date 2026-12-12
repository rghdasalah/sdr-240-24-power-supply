# Final_Integrated_KiCad_Schematic

This folder holds the complete final SDR-240-24 hardware on **one physically wired KiCad sheet**. It is electrically identical to `Hardware/KiCad/SDR240` (see `VERIFICATION_REPORT.md`).

## Files

| File | Purpose |
|---|---|
| `SDR240_Integrated.kicad_pro` / `.kicad_sch` | The project and the editable schematic. Open the `.kicad_pro` in KiCad 10. |
| `SDR240_Integrated_Schematic.pdf` | A0 vector PDF for viewing and presenting. Zoom in for detail. |
| `SDR240.kicad_sym`, `SDR240.pretty/`, `fp-lib-table` | Copies of the original symbol and footprint libraries. |
| `SDR240_Power.kicad_sym`, `sym-lib-table` | The PGND and SGND ground symbols, PWR_FLAG, and the library table. |
| `VERIFICATION_REPORT.md` | Component completeness, connectivity equivalence, ERC, and preservation of the original files. |
| `_build/` | The generator and the checks (see below). |

## Sheet layout

The power path runs left to right along the top row:

1. AC input, fuse, EMI filter, NTC and bridge
2. Boost PFC stage
3. LLC half bridge and resonant tank
4. T1, then the secondary rectifier and output filter, ending at **J2 24 V** on the far right

The controllers sit directly under their power stages:

- the LT1248 PFC controller (2)
- the L6599A LLC controller with current sense, line sense and OTP (3)
- the LT1431 output-voltage feedback (4)
- the secondary protection board (5)

The auxiliary standby supply (6) sits at the bottom, straddling the red isolation barrier.

The primary side is to the left of the barrier and the secondary side to its right.

## Regenerating

The `_build/` folder contains these scripts:

- `orig_design.py` reads the original design without modifying it.
- `placement.py` holds the hand placement of all 167 parts.
- `router.py` is the grid maze router that draws the wires.
- `make_integrated.py` writes the schematic.
- `verify.py` runs the checks.

Run them with:

```
py -3.14 -I make_integrated.py
py -3.14 -I verify.py
```
