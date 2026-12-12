# SDR-240-24 run kits: ready-to-run LTspice simulations

Each folder is self-contained. It holds the schematic or netlist plus every model, sub-circuit, symbol and data file it needs, and runs on any PC with LTspice (tested with LTspice 26.1).

**Ways to run:**
- **To see waveforms:** open the `.asc` (or `.net`) in the LTspice GUI and press Run. For a `.net`, use View → Plot traces on the node names listed below.
- **To get the numbers only:** run `py -3 run_kit.py <kit folder> [file]`. It runs LTspice in batch mode and prints every `.meas` result.

Evidence tags as in the reports: [Sim] simulation, [Calc] calculation, [A] datasheet. Expected values are the results recorded in the project documents. A re-run should reproduce them to the shown digits.

## 1_S1_FrontEnd: EMI filter, NTC inrush limiter, bridge, bulk capacitor (doc 08)

| File | Shows | Expected [Sim] | Requirement |
|---|---|---|---|
| `S1_T01_Inrush.asc` | Cold-start inrush at the 230 V peak | case 3: `ibulk_pk` 54.6 A (typ. 55 A); `iin_pk` 82.0 A is the line peak incl. X-cap ring (doc 14 §1) | R15 |
| `S1_T02_Leakage.asc` | Earth leakage at 240 VAC | 0.200 mA (< 1 mA) | R16 |
| `S1_T03_SwitchOn.asc` | Switch-on transient of the front end | Bulk charges with no overshoot fault | — |

## 2_S2_PFC: boost PFC with the LT1248 (doc 09, doc 14)

| File | Shows | Expected [Sim] | Requirement |
|---|---|---|---|
| `S2_T01_Steady.asc` | Steady state, 230 VAC, full load | PF 0.993, bus ≈ 400 V, I_in 1.12 A | R12, R14 |
| `S2_T02_Startup.asc` | PFC start-up (Phase 1 frozen PFC, **before** the Phase B wind-up fix B1b) | bus peak 443.3 / 442.3 V, end 417.2 / 421.1 V (OVP-limited wind-up, doc 09 open item 1; fixed in doc 14 §3.1) | — |
| `S2_T03_LoadStep.asc` | Load step | Bus recovers, stays under OVP (max 433 V, min 329 V over the 4 cases) | — |

## 3_S3_LLC_behavioural: the frozen golden-reference LLC (doc 10)

| File | Shows | Expected [Sim] |
|---|---|---|
| `S3b_LLC_feedback_frozen.asc` | LLC + TL431/opto feedback, behavioural controller | 23.998 V at 10 A, ripple ≈ 40 mVp-p |
| `S3c_LLC_protection_frozen.asc` | As S3b plus the behavioural protections | Regulation as S3b; protections idle |

The controller in these files is **behavioural** (a model of the function, not a real IC). Kit 4 replaces it with the real L6599A.

## 4_S3_LLC_L6599A: the LLC with the real controller and the real protection board (doc 15)

| File | Shows | Expected [Sim] | Run time | Requirement |
|---|---|---|---|---|
| `C2_a_full.net` | L6599A LLC at 400 V, 10 A | 23.997 V, 43 mVp-p, 100.9 kHz, η 96.15 % | ≈ 3.5 min | R1, R5, R13 |
| `C4_p0_full.net` | As C2 plus the real protection board | 23.997 V, η 96.13 %, no false trips | ≈ 10 min | R1 |
| `C4_e2_cc12.net` | 1.2 Ω overload: constant current, then shutdown and auto-restart | CC 15.5 A, ISEN < 0.8 V, trip after 2 s (**time-scaled ×0.025**) | ≈ 37 min | R20 |
| `C4t_t1_ovl13.net` | 13 A overload: timer at real time scale | trip 3.12 s, off 1.03 s, second trip 3.12 s | ≈ 5 s | R19 |
| `C4t_t3_cc.net` | Constant-current fault at real time scale | trip 2.04 s, off 1.06 s | ≈ 7 s | R20 |
| `C4t_t4_ovp.net` | Over-voltage: hiccup | trip 30.94 V, DELAY max 4.56 V | ≈ 4 s | R21 |
| `C4t_t5_dok.net` | DC OK with 100 Hz ripple | open 21.56 V, close 22.07 V after 10 ms, no chatter | ≈ 8 s | R24 |

**How these benches are built:**
- The `C4t_*` benches have no switching: the LLC is replaced by a current source gated by the IC run state. That is why they simulate seconds in seconds.
- The `C2`/`C4` benches simulate every switching cycle, and take minutes.

Useful nodes: `V(OUT)`, `I(Rsh)` (output current), `I(Lr)` (tank current), `V(xu1:fsw)` (switching frequency in kHz), `V(ISEN)`, `V(DELAY)`, `V(xs:tmr)` (fault timer).

## 5_S4_System: PFC bus feeding the LLC (doc 11 §6)

| File | Shows | Expected [Sim] | Requirement |
|---|---|---|---|
| `S4_one_way_cascade_r230.asc` | The S3c LLC fed by the **recorded** 230 VAC PFC bus (`bus_r230.pwl`) | 23.998 V, ripple 25.4 mVp-p | R1, R5, R7 |

This is a **one-way cascade**: the recorded bus waveform is replayed into the LLC. It is not one combined circuit. The fully integrated netlist is documented in doc 13 (L-S4-1).

## Limitations

Each item is stated in its own document:
- The L6599A model is our own datasheet-based macro (doc 15 §1).
- Several benches use time scaling, labelled above.
- A dead output short latches the L6599A off in simulation (doc 15 §4.4–4.6).

## Validation run (2026-12-09)

Every kit was run with `run_kit.py --clean` (LTspice 26.1.1, this PC); logs in `_validation/`. All results match the
expected values above. Measured run times: S1 12 / 8 / 43 s; S2 T01 21 min, T02 11 min, T03 21 min; S3b 2.5 min,
S3c 3.5 min; C4t t1–t5 3–5 s each; C2_a_full 3.7 min; C4_p0_full 10 min; S4 4 min. `C4_e2_cc12` (≈ 37 min) was
not re-run here; its result is in doc 15 §4.3.

**Disk space:** the PFC and LLC benches write 1–3 GB `.raw` waveform files each. Use `--clean` for a
numbers-only check, or make sure several GB are free before running a kit with waveforms.
