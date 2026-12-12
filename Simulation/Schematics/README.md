# Schematics for the netlist-only stages (S3b, S3c, S4), 2026-12-04

These `.asc` files close gap D-V3 of `Results/Verification/GUI_verification_20261204.md`. Until now, S3b, S3c and S4 existed only as generated netlists.

**No design change.**
- The frozen netlists are the source of truth and were only read.
- All existing project files and results are unchanged.

| Schematic | Drawn from (frozen source) | Content |
|---|---|---|
| `S3b_LLC_feedback_frozen.asc` | `S3_LLC/S3b/S3b_adopted_reference.net` | The S3a power stage plus the S3b feedback: divider, LT1431 type III with **C_z 3.3 nF**, PC817 opto, soft start; and the behavioural primary controller (VCO, 55 kHz floor, burst) |
| `S3c_LLC_protection_frozen.asc` | `S3_LLC/S3c/c0_reg.net` | The S3b circuit plus the S3c protections: CC loop with the **F1** tracking clamp; fast OCP; restart soft start; OVP divider; DC OK; the `S3C_PROT` block from `S3c_prot.sub` (sha256 `0f38cd9c…`, containing the **F2** smooth-cap qualifier); fault injection (idle) |
| `S4_one_way_cascade_r230.asc` | `S4_System/s4c_r230.net` | The S3c circuit with `VBUS` = PWL of the **recorded** S2 bus at 230 VAC (`bus_r230.pwl`). Labelled on the sheet as a **one-way coupled cascade, not an integrated PFC–LLC circuit** |

Custom symbols, in this folder, with pin SpiceOrder equal to the node order of the netlist line:
- `LT1431_8pin.asy`
- `PC817_4pin.asy`
- `S3C_PROT_blk.asy`

**Drawing style (stated plainly).**
- The sheets are generated, functionally grouped component layouts.
- Every pin has a short stub ending in a **net label** carrying the netlist node name. Connectivity is by label, not by drawn wires between parts.
- This was chosen because it reproduces the frozen connectivity exactly and can be proven by LTspice's own netlister.
- The sheets are not hand-routed circuit diagrams.
- Behavioural sources keep their full expressions as the Value text.
- All directives are on the sheet as SPICE-directive text, copied verbatim in their original order.

## Verification (`verify_schematics.py` → `verify_report.txt`; GUI runs of the schematics)

| Check | S3b | S3c | S4 |
|---|---|---|---|
| Generator layout checks (no diagonal wires, all pins connected, no wire through a symbol) | pass, 0 warnings | pass, 0 warnings | pass, 0 warnings |
| Opens in the LTspice 26.1.1 GUI, no missing symbols | yes | yes | yes |
| GUI netlist generation | error code 0 | error code 0 | error code 0 |
| Elements vs frozen netlist (name, nodes, parameter text) | 50 / 50 identical | 82 / 82 identical | 82 / 82 identical |
| Directives vs frozen netlist (same text, same order) | 33 / 33 | 39 / 39 | 43 / 43 |
| Netlister-only differences | `X1`, `X2` → `X§X1`, `X§X2`; `;§pnba` pin-name comments | as S3b, plus `XP` → `X§XP` | as S3c |
| Smoke run in the GUI (the bench as written, 50 ms) | 157.6 s, 0 warnings | 219.1 s, 5 floating-node `.op` warnings, the same as the archived C0 run | 276.5 s; warnings as S3c |
| V_out vs archived log | 23.997908 vs 23.997905 V | 23.997901 vs 23.997905 V | 23.9979064 vs 23.9979064 V |
| Ripple vs archived | 39.293 vs 39.322 mVp-p (−0.07 %) | 39.312 vs 39.360 mVp-p (−0.12 %) | 25.404 vs 25.381 mVp-p (+0.09 %) |
| P_bus vs archived | 248.675 vs 248.696 W | 248.688 vs 248.702 W | 248.797 vs 248.789 W; η 96.207 vs 96.210 % |
| Other checks | — | Protections idle as in C0: SD, OCH, OLF, CCF, PSS = 0; DOK = 1 | Replayed bus p-p 13.381 V, identical to the archived run (same PWL input) |
| Archived reference | `S3_T08_t08_100_cz33_20261203-2100.log` | `S3c_c0_reg_20261204-0031.log` | `S4c_r230_20261204-0914.log` |

**About the renames and annotations.**
- The `X§` prefix is how LTspice always names subcircuit instances placed from a symbol, as it did for `X§U1` (LT1248) and `X§NTC1` in S2/S1.
- No directive or behavioural source refers to these names.
- The `;§pnba` text is an inline comment, which SPICE ignores.

**About the small numerical differences.**
- The schematic netlister writes the identical elements in a different order. That changes the solver's matrix ordering and adaptive time steps.
- The original netlist re-run in the GUI was bit-identical to its archived log (GUI verification, same day), which supports this explanation [C].
- Every difference is ≤ 0.12 %.

**Not covered.**
- **Fault cases:** the smoke runs exercise the regulated operating point only. The protection responses (E1–E4, B1/B2) were not re-run from these schematics. Their logic is the identical `S3c_prot.sub` and identical netlist connections.
- **Other variants:** separate schematics for the other S3c fault benches and for the other S4 line and hold-up cases were not drawn. They differ from these only in the lines listed in doc 11 §6.1 and in `run_S3c.py`.

## Full system: `SDR240_full_system.asc` (one wired sheet, all stages)

**What it is.**
- One complete, fully connected LTspice schematic of the whole SDR-240-24 **simulation model**. It is the project's own design, not Mean Well's circuit.
- It is drawn from `S4_System/s4_0_smoke.net`, which `build_S4.py` assembled from two frozen netlists:
  - frozen S2 (`S2_PFC/S2_T03_LoadStep_c2.net`: front end and PFC);
  - frozen S3c (`S3_LLC/S3c/c0_reg.net`: LLC with C_z 3.3 nF, the F1 clamp, and `S3c_prot.sub` sha256 `0f38cd9c…` with F2).
- The two are joined at the 400 V bus (BUS/PGND). The bench load `Bload` and the bench source `VBUS` are therefore absent.
- It is a **presentation/documentation drawing; no simulation was run on it**. The integrated transient of this exact netlist did **not converge** (L-S4-1, doc 11 §5).
- Validated results remain the stage benches (S1–S3c) and the one-way cascade (S4).

**Stages drawn as dashed boxes.**

| Box | Content |
|---|---|
| 1 | AC input, EMI filter, NTC, bridge |
| 2 | PFC power stage; PFC controller (LT1248) |
| 3 | DC link |
| 4 | LLC half-bridge and resonant tank (Cr, Lr, Lm = Lp) |
| 5 | Transformer and secondary rectification |
| 6 | Output filter, load and output-short injection |
| 7 | LLC control: primary behavioural VCO and the secondary LT1431/PC817 feedback |
| 8 | Protection: primary fast OCP and restart boost; secondary CC loop, OVP divider, DC OK and `S3C_PROT` |

A dotted line marks the isolation barrier.

**Method.**
- `make_full_system.py` places one symbol per netlist element and draws every connection as a wire. Net labels only name nodes.
- Values and directives are copied unchanged, with µ written as u.
- Custom symbols are in this folder, with SpiceOrder equal to the netlist node order: `LT1431_sys.asy`, `PC817_sys.asy`, `S3CPROT_sys.asy`, and `NTC_5R.asy` (an identical copy of `Models/Symbols/NTC_5R.asy`). LT1248 uses the LTspice library symbol.

**Verification.**

| Check | Result |
|---|---|
| Geometric check by the generator (`SDR240_full_system_layout_check.txt`): nets derived from the drawn wires and pins compared with the netlist nodes | 0 errors: no open, no short, no wire through a symbol, no collinear overlap of different nets. 37 cosmetic warnings (short pin stubs) |
| LTspice `-netlist` of the sheet vs `s4_0_smoke.net` (`verify_full_system.py` → `SDR240_full_system_verify.txt`) | **IDENTICAL**: 128/128 elements, 58/58 directives in the same order, auto-generated lines identical. Only the netlister's `X§` prefix and its `;§pnba` comments differ |
| Provenance | 47 elements identical to S2 c2 and 67 to S3c c0_reg. The other 14 are S3c lines after the documented `build_S4.py` renames (Q1→QH, D1/D2→DR1/DR2, Cf→Cfo, Rz/Cz/Cp→Rzl/Czl/Cpl, Css→Cssl, node SS→SSL) and the LLC primary ground remap 0→PGND (Q2, BGL, Lp) |
| Opened in the LTspice 26.1.1 GUI | No missing symbols. All regions inspected at zoom and as a whole, after the text-placement fixes |

**Reading the sheet (limitations stated).**
- **Connections by name, not by wire.** Behavioural sources read other nodes inside their expressions, as in SPICE itself: V(PHI), V(FSW), V(BST), V(SD), I(Lr), I(VRT), V(OCH), V(PSS), V(K), V(OUT1), V(CCR), V(CCN), V(OPI) and I(Dcc). These are listed on the sheet and beside the parts concerned.
- **Behavioural and idealised parts [B] are kept as implemented:**
  - B1 line source;
  - BGH/BGL ideal gate drivers, whose long V= expressions are printed in the top strip of stage 4;
  - the VCO, burst and phase sources (BF, BBN, Bphi);
  - Boch, Bpss, the CC amplifier and its clamp (Bccop, Bccout, Bcch, Bccin), and Bdcr;
  - the `S3C_PROT` logic;
  - the idle fault-injection switches Ssc/Vscc and Vinj (0 V).
  The LT1248 model has no UVLO/ENABLE behaviour.
- **Grounds.** Three grounds are kept as in the netlist:
  - node 0: line neutral and simulation reference, also used by the behavioural primary controller;
  - PGND: power ground, via Rsense to RTN;
  - SGND: secondary ground, tied to 0 only by Riso = 10 Meg.
- **14 wire crossings.** All perpendicular with no junction dot, so they are not connected (the geometric check confirms it): N1×RTN, VRECT×RTN, PGND×GATE, PGND×BUS, VSNS×GATE, OVPS×GATE, VDIV×OVPS, SGND×OUT1, SGND×RTNS, K×OUT1 (twice), K×RTNS, SD×SGND, DOK×SGND.
- **Running it is not supported.** It would reproduce the L-S4-1 non-convergence of the source netlist. That was not repeated here.
