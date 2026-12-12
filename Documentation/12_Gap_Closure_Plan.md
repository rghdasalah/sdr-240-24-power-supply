# 12 — Gap-closure plan (2026-12-07) — **SUPERSEDED the same day** by the hardware-mapping-first plan (doc 13). Kept as the gap register; items are re-assigned in doc 13.

**Your decision (2026-12-07):** close every open gap before the integrated simulation; nothing is built on incomplete or faulty parts. S2 and S3b/S3c are **unfrozen for the items below only**. Every change is listed here, approved first, time-boxed, and re-validated with logs. Results stay [Sim] from logs; choices of mine are [C].

## 1. Gap register (everything open in the project today)

| ID | Gap | Source | Type |
|---|---|---|---|
| G1 | **O-S3c-1** Opto open at full load → output stuck at ≈ 21 V, no protection acts (R21 gap) | doc 10 §10.6 | Protection defect |
| G2 | **O-S3c-2** DC OK chatters near 22 V with 100 Hz ripple | doc 10 §10.6 | Protection defect |
| G3 | **O-S3c-4** CC onset overshoot 16.18 A (≈ 1 % above the band) | doc 10 §10.6 | Tuning |
| G4 | **O-S3c-5** Fast-OCP peaks 7.3–9.5 A vs 5.5 A threshold | doc 10 §10.6 | Unverified stress |
| G5 | **O-S3b-1** No-load ripple 69 mVp-p (**R5 FAIL at 0 A**), no-load not settled; **O-S3c-3** hard switching after burst gaps | doc 10 §8, §10.6 | Design defect (burst logic) |
| G6 | **D-S3b-1** PM 39° at 0.1 A (< 45° target) | doc 10 §8.6 | Accepted deviation |
| G7 | **R6, R18, R25** only verified with the old C_z 4.7 nF | doc 06 §3 | Missing verification |
| G8 | **R22 OTP** not modelled | doc 06 §3 | Missing protection |
| G9 | **R23 input UVP / brown-out** not modelled; LLC has no bus UVLO (hold-up below 300 V outside the design envelope, L-S4-3) | doc 06 §3, doc 11 §6.5 | Missing protection |
| G10 | **S2** start-up voltage-loop wind-up; slow 115 V load-step recovery | doc 09, memory | Design defect (needed for system start-up) |
| G11 | **S1/S2** inrush discrepancy: 54.6 A (S1) vs 81.3 A (S2 T02), not investigated | doc 09 §10 item 5 | Unexplained result |
| G12 | **R10** DC input (124–370 VDC), **R11** 47/63 Hz not simulated | doc 06 §3 | Missing tests |
| — | L-S4-1/2/3 (integrated netlist) | doc 11 | **Phase 2**, not here |
| — | R26 isolation, R27 EMC, R28 thermal derating | doc 06 §3 | Not LTspice-simulatable; handled in the manufacturing phase (creepage/clearance, loss-based thermal [Calc]) |

## 2. Proposed fixes (need approval)

| ID | Proposed fix | Basis | Pass criterion | Time box |
|---|---|---|---|---|
| G1 | **OCP-active timer**: fast-OCP flag (OCH) → hold (same D3a 50 ms stretch) → timer **2 s × TSCALE** → same shutdown / 1 s restart (hiccup) path. Argument: with the opto open the converter either reaches OVP (light load) or is held by the OCP floor (heavy load), so OVP + OCP timer cover every load. Real LLC ICs have the same "OCP delay → hiccup" function, which helps the later IC mapping. | [C]; OCH = 0 in R4 peak and R19 overload runs (analysis_S3c.json), so it does not interfere with them | Opto open at 10 A and 5 A → shutdown + hiccup; R4/R19/R20 unchanged | 3 h |
| G2 | **DC OK close-delay** 10 ms (fixed, not scaled; opening stays immediate) | [C] | No chatter in the G1 fault run; thresholds 0.90/0.92 unchanged | 1 h |
| G3 | Retune CC PI (R_f/C_f) for less overshoot | [C] | ≤ 16.0 A instantaneous on the E1 ramp; no CC oscillation; R20 still PASS | 2 h |
| G4 | Verification, not redesign: compare the peaks with the MOSFET pulse rating (datasheet I_D,pulse) and the Lr/transformer saturation margin; document the margin | [A]/[Calc] | Margin ≥ 20 % stated with sources; if not met → propose a faster OCP | 1 h |
| G5 | **Diagnose first** (why the loop pins 200 kHz at 400 V no load while S3a shows open-loop regulation near 115–150 kHz), then choose: (a) higher f_max (e.g. 300 kHz), (b) tighter burst hysteresis, (c) burst packets with soft edges. Report options before changing. | [Sim]/[C] | **No-load ripple ≤ 50 mVp-p**, settled; no hard switching after burst gaps; loaded results unchanged | 4 h |
| G6 | Quantify first: light-load step at 0.1 A (3.3 nF). If ringing stays within ±1 % and decays → accept with evidence; otherwise add a light-load phase boost and re-run FRA | [Sim] | PM ≥ 45° **or** a measured, damped light-load step | 3 h |
| G7 | Re-run T09 (28 V), T10 (load step), T08 start-up with **C_z 3.3 nF** (and with any G5/G6 change) | — | R6, R18, R25 PASS on the final design | 1 h |
| G8 | **OTP** logic: behavioural heatsink temperature input (PWL ramp) → trip 95 °C, auto-recover at 85 °C [C, hysteresis not in datasheet] → shutdown path. Labelled "logic demonstration" (no thermal model) | [A] 95 ± 5 °C, [C] | Trip/recover at the set temperatures | 1 h |
| G9 | **Brown-out**: line-sense divider to the LT1248 **ENA** pin (real pin of the model): on > 80 VAC, off < 72 VAC [C]. **LLC bus UVLO**: start > 360 V, stop < 300 V [C] (also closes L-S4-3) | [C] | T18 ramp 100→60→100 VAC: clean off/on, no chatter; hold-up still ≥ 20 ms | 3 h |
| G10 | PFC start-up wind-up: C_SS ≈ 10 nF or V_AOUT clamp (proposed in S2); diagnose the slow 115 V recovery | [C] | Start-up without bus overshoot beyond OVP; recovery time reported and justified | 3 h |
| G11 | Investigate 54.6 vs 81.3 A (switch-on angle, source impedance, C_bulk charge path); run the limiter study only if needed (it is ON HOLD by your earlier decision — this lifts it if required) | [Sim] | Difference explained; inrush within ±20 % of 55 A or a documented cause | 2 h |
| G12 | S2 bench runs: DC input 124 V and 370 V; 47 Hz and 63 Hz at 230 VAC | — | Regulates; PF ≥ 0.93 at 47/63 Hz | 2 h |

## 3. Order of work (so nothing is redone)

1. **S3b first** (G5, G6): every later LLC run depends on the burst logic and compensator.
2. **G7** re-runs on the final S3b.
3. **S3c** (G1, G2, G3, G8 in one new `S3c_prot.sub`, new sha256), G4 check, then a **full S3c regression** (C0, E1, E1b, E2, E3a, E3b, E4 + new cases) and the timing bench at TSCALE = 1.
4. **S2/S1** (G9, G10, G11, G12) with an S2 regression (T01 c1–c4).
5. Update docs 06, 09, 10, the results tables, and the gap register → **review with you**, then Phase 2 (integrated simulation).

Runs stay strictly sequential, alternate solver, 40 ns max step for the LLC, process check before each batch. Estimated total: about 26 h of work time including runs.
