# 14 — Phase B: S1/S2 real-part fixes and missing tests (started 2026-12-07)

Scope (doc 13 §6–7, approved 2026-12-07): G11 (inrush discrepancy), G10 (PFC start-up wind-up, slow low-line recovery), G9 (AC brown-out, PFC side), G12 (DC input, 47/63 Hz), with a regression of the S2 steady state.
Benches: `Simulation/S2_PFC/B/` (`build_B.py` derives every bench from a frozen S2 netlist with asserted text edits; `run_B.py` runs them one at a time; logs `Results/Logs/S2B_*`). The frozen S2 files are unchanged.

## 1. G11 — inrush 54.6 A (S1) vs 81.3 A (S2 T02): CLOSED, no discrepancy [Sim, existing logs]

The two numbers are **different quantities**, not different results:

| Quantity (230 V, stiff source 0.05 Ω + 20 µH, switch-on at 90°) | S1 T01 case 3 | S2 T02 case 1 |
|---|---|---|
| Line-current peak `MAX(abs(I(Lsrc)))` (includes the X-capacitor) | **82.0 A** (log: 81.96 A) | **81.3 A** |
| Bulk-charging peak (NTC → bridge → Dbyp) | **54.6 A** | not measured |
| X-capacitor peak | 46.8 A | (same circuit) |

- S1 reported the bulk-charging peak as the inrush (doc 08 §4.1) and listed the line peak separately (82.0 A). S2 T02 measured the line peak. They agree within 0.8 %; the small difference comes from the maximum time step (S1: 2 µs; S2: 0.2 µs) and the 0.1 Ω PFC sense resistor in the S2 return path.
- The 82 A line peak is dominated by the **X-capacitor ringing** with the stiff 20 µH source: Z₀ = √(20 µH / 0.47 µF) = 6.5 Ω, so 325 V / 6.5 Ω ≈ 50 A [Calc], with a period of ≈ 19 µs. The S2 raw file shows V(L) ringing up to 584 V in the first 20 µs (`B/diag_G11.py`).
- With the IEC reference impedance (0.4 Ω + 796 µH) the X-cap peak is only 3.7 A and the line peak 43.0 A (S1 case 1).
- **Comparison with the datasheet (R15, 55 A typ.)** stays as reported in doc 06: the bulk-charging peak (54.6 A). The datasheet does not state its source impedance [D].

Corrections to make in the documents: doc 09 §10 item 5 and doc 06 R15 note ("open discrepancy") → closed by this section.

### 1.1 Finding for the BOM (real hardware): bridge and bypass diodes
- The model uses **ROHM RR2LAM6S** (600 V, **2 A**, I_FSM **50 A**, 8.3 ms half-sine [B, RR2LAM6STF datasheet / distributors]) for the bridge (D1–D4) and the bypass diode (Dbyp).
- Stresses from our simulations: cold inrush 54.6 A through NTC → bridge → Dbyp (I²t 1.80 A²s [Sim]); **hot restart 147.6 A** (doc 08 §6, T03 case 5); input current at 88 VAC / 225 W ≈ 2.7 A rms [Calc].
- The cold inrush is within the I²t of a 50 A / 8.3 ms surge (≈ 10 A²s [Calc]), but the hot-restart peak and the 88 V average current are not comfortable for a 2 A part.
- **Action for the BOM (Phase C/E):** a bridge-rectifier package of ≈ 8 A / 600 V class with I_FSM ≥ 150 A (e.g. GBU8J class [C]) and a bypass diode with an equivalent surge rating. The forward-voltage model in the simulation changes only marginally; the loss tables will be updated with the chosen part.

## 2. Design changes under test (Phase B)

| ID | Change | Gap | Basis |
|---|---|---|---|
| B1 | C_SS 0.1 µF → **10 nF** — **tested and WITHDRAWN** (§3.1) | G10 | doc 09 §6.3 proposal 1: soft start ≈ 6.7 ms (12 µA to 8 V [B]) instead of 65 ms, so the voltage amplifier has no time to wind up |
| B1b | **Anti-wind-up diode** Dvac (1N4148) from V_AOUT to V_SNS; C_SS stays **0.1 µF** — **ADOPTED** (§3.1) | G10 | clamps V_AOUT to V_SNS + V_F while the loop is open (bus below set-point); reverse biased in regulation [C, standard practice] |
| B2 | **AC brown-out on LT1248 EN:** line sense by two diodes from L2/N1 (independent of C_in and load), divider 3 MΩ / 116 kΩ, C_ENA 270 nF | G9 | EN rising 2.6 V typ. (2.2–2.85), hysteresis 0.40 V [B, third-party copy of the LT1248 datasheet; analog.com unreachable today] → on **77.6 VAC**, off **65.7 VAC** typ. [Calc]; worst-case on ≤ 85 VAC (below the 88 VAC rating) |
| B3 | LLC bus UVLO (L6599A LINE, doc 13 §3.2) represented in the PFC bench: load on > ~~360~~ **380 V**, off < 300 V (changed after T18 v2, §3.4) | G9 | [C]; L6599A LINE: 1.24 V threshold, 13 µA sink while below [A] → V_off = 1.24·(1 + R_u/R_l), V_on = V_off + 13 µA·R_u → R_u = 80 V / 13 µA ≈ 6.15 MΩ (3 × 2.05 MΩ in series, for voltage rating), R_l = R_u/(300/1.24 − 1) ≈ 25.5 kΩ [Calc] (corrected 2026-12-08; first written as 20.1 kΩ by a wrong formula; the T18b bench represented the thresholds directly and is unaffected) |
| — | Separate OVP divider (doc 09 §6.3) now also in the steady-state benches | — | current design |

**Model limitation (stated):** the LT1248 vendor model has no ENABLE (doc 09 §10). The EN pin is therefore **emulated** as the datasheet describes it (gate driver off and SS discharged while disabled) by a behavioural state with the datasheet thresholds. The divider, filter and diodes are real parts.

**Why line sensing by two diodes:** sensing V_RECT would read the line *peak* when the PFC is off and unloaded (C_in holds it) but the *rectified average* when running; the reading would shift by peak / rectified average = π/2 ≈ 1.57× and the PFC would start at ≈ 49 VAC and then chatter. The diode pair sees the rectified line whatever C_in does [C, standard practice].

## 3. Results

All runs: LTspice batch, alternate solver, strictly sequential, benches derived from the frozen S2 netlists by asserted edits (`Simulation/S2_PFC/B/build_B.py`, runner `run_B.py`, results `B/run_state_B.json`, logs `Results/Logs/S2B_<case>_<stamp>.log`). The behavioural S2 model stays frozen as golden reference. All values [Sim] unless tagged.

### 3.1 G10 part 1 — start-up overshoot / voltage-amplifier wind-up

| Case | Fix | Line | Bus peak | Bus at end (loaded) | t_rise | Solver |
|---|---|---|---|---|---|---|
| T02b_c1 | B1: C_SS 10 nF | 230 V | 442.2 V | 417.2 V | 7.5 ms | 0 warn |
| T02b_c2 | B1: C_SS 10 nF | 115 V | 441.9 V | 421.1 V | 26.1 ms | 0 warn |
| T02c_c1 | **B1b: Dvac, C_SS 0.1 µF** | 230 V | 434.7 V | **401.3 V** | 62 ms | 0 warn |
| T02c_c2 | **B1b: Dvac, C_SS 0.1 µF** | 115 V | 438.7 V | **408.8 V** (still converging, ≈ −1.5 V / 10 ms) | 74 ms | 0 warn |
| T02d_c1 | Dvac + C_SS 10 nF | 230 V | 433.8 V | 419.8 V | 10 ms | 2 relaxed |
| T02d_c2 | Dvac + C_SS 10 nF | 115 V | 437.9 V | 400.5 V | 34 ms | 0 warn |

Diagnosis (`diag_G10.py`, 10 ms buckets):
- **B1 alone does not fix wind-up.** V_AOUT still saturates (11.6 V) during the rise; the bus is held at the OVP level and V_SNS needs ≈ 140 ms to creep back to 7.5 V. A faster soft start only moves the problem earlier.
- **Dvac removes the wind-up.** V_AOUT peaks at 4.35 V (230 V) / 7.8 V (115 V) instead of 11.6 V, and the loop regulates as soon as load is applied.
- **The remaining peak (≈ 435–439 V) is a no-load artefact of the T02 bench.** The bus rises while no load is connected; OVP stops switching at ≈ 429 V (as designed) and nothing discharges the bus until the load step at ≈ 0.23 s. It stays below the 450 V bulk-capacitor rating (margin ≈ 2.5 %, tight). In the real system the LLC draws load from 380 V (B3), which will absorb part of this overshoot → **re-check in Phase D (integrated sim)**.
- **Decision [C]: adopt B1b (Dvac, C_SS 0.1 µF); withdraw B1.** Best settling of the four variants with no solver issues; a 10 nF C_SS gives worse settling at 230 V (419.8 V).

Clamp headroom at low line — **T03c_88** (88 V / 60 Hz, 50 → 100 % step, with Dvac): **identical to T03b_88** to ≥ 4 digits (Vbus_min 321.17 V, VA_end 6.959 V, Vbus 399.16 V after 32 cycles; 0 warnings). Dvac never conducts at 88 V full load (V_AOUT 6.96 V vs clamp ≈ V_SNS + 0.6 ≈ 8.1 V), so it does not limit low-line power. Because it is reverse biased by ≥ 1.1 V at 88 V and by ≈ 4 V at 230 V, the 230 V steady-state regression (§3.2) is unaffected and was **not** re-run with Dvac [C, value vs effort].

### 3.2 Regression and steady state (current design: separate OVP divider)

| Case | Condition | P_in | PF | THD | V_bus avg | Notes |
|---|---|---|---|---|---|---|
| REG_T01c2 | 230 V / 50 Hz / 250 W, B1 + B2 | 256.85 W | 0.9932 | — | 400.15 V | PASS: +0.18 W vs frozen T01 c2 (the separate OVP divider, doc 09 §6.3 predicted +0.16 W); EN network inactive in steady state |
| T21_230_47 | 230 V / **47 Hz** | 256.81 W | 0.9937 | — | 400.16 V | ripple 388.2–407.9 V; η_PFC stage 98.6 %, incl. EMI/bridge/NTC 97.3 % (first attempt failed with "Unexpected file format" on the raw; retry clean) |
| T21_230_63 | 230 V / **63 Hz** | — | 0.9904 | 5.75 % | 400.12 V | 0 warnings |
| T21_115_47 | 115 V / 47 Hz | — | 0.9994 | 3.02 % | 400.5 V | ripple 383.7–412.4 V |
| T20_124 | **124 V DC** | — | n/a | n/a | 400.66 V | η 94.28 %; not fully settled (≈ 4 V drift in the window) |
| T20_370 | **370 V DC** | — | n/a | n/a | 400.50 V | η 98.22 % |

All 0 warnings. DC input works at both ends of the rated DC range (the PFC runs as a plain boost; at 370 V DC it barely switches).

### 3.3 G10 part 2 — low-line load step (50 → 100 %, 40 cycles)

| Case | Vbus_min | after 12 cycles | after 16 | after 32 | Notes |
|---|---|---|---|---|---|
| T03b_115 | 332.0 V (−17 %) | 402 V | — | 400.2 V | 0 warnings |
| T03b_88 | 321.2 V (−20 %) | 397.6 V | 409.7 V (overshoot) | 399.2 V | 21 V above the 300 V LLC UVLO-off; 0 warnings |
| T03c_88 | 321.2 V | 397.6 V | 409.7 V | 399.2 V | with Dvac: identical (§3.1) |

The earlier "slow recovery" was only a too-short window (12 cycles in the frozen T03): the bus recovers in ≈ 12–16 cycles and settles within 32. **G10 part 2 closed.**

### 3.4 G9 — AC brown-out (B2 + B3), 115 V bench, 225 W, Vamp 100 → 60 → 100 VAC

Profile: 100 VAC to 0.10 s, ramp to 60 VAC at 0.40 s, hold to 0.50 s, ramp to 100 VAC at 0.80 s, hold to 0.95 s.

| Run | Config | EN off | EN on | LLC off | LLC on | Bus min | Bus end | Solver |
|---|---|---|---|---|---|---|---|---|
| T18 v1 | C_SS 10 nF, B3 360/300, load edge τ = 1 µs | 0.35 s | — | stalled at 0.3637 s | — | — | — | **solver stall** (44 575 relaxed steps at the hard 225 W load switch-off; stopped with the user's approval) |
| T18 v2 | same, load-enable taper τ = 100 µs | 0.3508 s (≈ 66 VAC) | 0.6476 s (≈ 80 VAC) | 0.3638 s | 0.7198 s, **off again 0.7510 s**, on again ≈ 0.77 s | 292.6 V | 399.9 V | 0 relaxed, 2 warnings (only "second event" measurements that did not occur) |
| **T18b** | **final: Dvac, C_SS 0.1 µF, B3 380/300** | 0.3511 s | 0.6476 s | 0.3583 s | **0.7866 s, once** | 291.1 V (unloaded bus while LLC off) | 377.9 V avg in window; 392 V at 0.94 s and rising ≈ 7 V / 10 ms | 0 relaxed, 3 warnings (only "second event" measurements that did not occur) |

Findings:
- **The brown-out thresholds match the prediction** (§2: off 65.7 VAC, on 77.6 VAC typ. [Calc]). The PFC turns on at ≈ 80 VAC, still below the 88 VAC rating (the extra ≈ 2 VAC is the C_ENA filter lag on a rising ramp).
- **T18 v2 showed one LLC on-off-on bounce.** The LLC load came on at 360 V while the line was only ≈ 89 VAC. The hard 0 → 225 W step pulled the bus below 300 V within 30 ms (the voltage loop must first slew V_AOUT from 4.5 to 6.5 V).
- **T18b with a 380 V turn-on has no bounce.** After the hard step the bus dips to 310.2 V, 10 V above the off threshold, and then recovers. The trajectory matches the T03b load-step recovery. A hard 0 → 90 % step is pessimistic: the real L6599A ramps its output through soft-start, so the real margin is larger. **Re-check with the real LLC soft start in Phase C/D.**
- With C_SS 0.1 µF the PFC restart after EN is ≈ 50 ms later than with 10 nF (soft-start ramp), which is harmless here.
- Peak input current 4.7 A; peak inductor current 18.3 A (T18b), 20.0 A (T18 v2). These lie within the existing current-rating checks (T03b: 19.3 A).
- **G9 closed in simulation**, with the B2 network and B3 at 380/300 V. Model limitation: EN is an emulated behavioural state with datasheet thresholds (§2).

### 3.5 Summary of Phase B

| Gap | Status | Design change carried forward |
|---|---|---|
| G11 inrush mismatch | closed (definitions, §1) | BOM: ~8 A / 600 V bridge with I_FSM ≥ 150 A (GBU8J class) instead of RR2LAM6S for the bridge and Dbyp (§1.1) |
| G10 part 1 start-up wind-up | closed | **B1b: Dvac 1N4148 V_AOUT → V_SNS; C_SS 0.1 µF unchanged** (B1 withdrawn). Residual no-load peak 439 V < 450 V → Phase D re-check |
| G10 part 2 low-line step | closed (window length) | none |
| G9 brown-out | closed in simulation | **B2:** EN line-sense network (2 diodes, 3 MΩ / 116 kΩ, 270 nF). **B3:** L6599A LINE 380 V on / 300 V off (≈ 6.15 MΩ / 25.5 kΩ) |
| 47 / 63 Hz, DC input | verified | none |
| Regression 230 V | PASS | separate OVP divider confirmed (+0.18 W) |

Open items carried forward:
- Phase C: L6599A soft-start ramp; LINE divider in the real-IC bench.
- Phase D: start-up peak with a real LLC load; brown-out margin with the real soft start.
- Report correction: the no-load ripple is ≈ 130 mVp-p, not 69 mV (doc 13, G5).
