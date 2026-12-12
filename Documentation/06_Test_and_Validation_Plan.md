# 06 — Test and Validation Plan

Default conditions (datasheet Note 1): **230 VAC, 50 Hz, rated load 10 A, 25 °C**. 115 VAC tests use 60 Hz [C, consistent with the "60Hz" label on the datasheet derating curve].

## 1. Measurement definitions (LTspice `.meas`)

All AC quantities are measured over an **integer number of line cycles** (N ≥ 2) **after steady state**, with waveform compression disabled (`.options plotwinsize=0`). The window is `t1 = T_ss`, `t2 = T_ss + N/f_line`.

| Quantity | Definition | Example directive (indicative; finalised during implementation) |
|---|---|---|
| V_in,rms | RMS of the line voltage | `.meas tran Vin_rms RMS V(L,N) FROM t1 TO t2` |
| I_in,rms | RMS of the source current | `.meas tran Iin_rms RMS I(Vac) FROM t1 TO t2` |
| P_in | Average of v·i | `.meas tran Pin AVG -V(L,N)*I(Vac) FROM t1 TO t2` |
| PF | P / (V_rms·I_rms) | `.meas tran PF PARAM Pin/(Vin_rms*Iin_rms)` |
| THD (I_in) | Fourier analysis of the input current, harmonics 2–40 | `.four {fline} 40 I(Vac)` |
| V_out | Average output voltage | `.meas tran Vout AVG V(out) FROM t1 TO t2` |
| P_out | Average of V_out·I_out | `.meas tran Pout AVG V(out)*I(Rload) FROM t1 TO t2` |
| η | P_out / P_in | `.meas tran Eff PARAM Pout/Pin` |
| Ripple & noise | p-p at a modelled measurement termination (0.1 µF ∥ 47 µF, per datasheet Note 2) | `.meas tran Ripple PP V(out_meas) FROM t1 TO t2` |
| Hold-up time | From AC removal to V_out < 23.76 V (−1 %) | `TRIG`/`TARG` |
| Rise time | 10 % → 90 % of V_out | `TRIG`/`TARG` |
| Inrush | Peak of the source current | `.meas tran Iinrush MAX abs(I(Vac))` |
| Loop gain | Crossover frequency and phase margin | FRA device |

**Measurement integrity rules**
1. Every reported number comes from a `.log` or `.db` file stored under `Results/Logs/`, tagged with its stage, file name and date.
2. A run with convergence warnings, "time step too small" or a non-settled window is **not** used for results. It is reported as a failed run with the warning text.
3. 20 MHz bandwidth limiting is approximated by the termination network plus `.meas` on a node behind a 20 MHz RC (documented). Simulated ripple will **under-represent real HF noise** (no PCB parasitics or radiated pickup). This limitation is stated with the result.

## 1a. Timer scaling policy (approved 2026-12-03)

- Every protection and start-up timer is written as `datasheet_value × {TSCALE}`.
- Runs with `TSCALE` < 1 are **development/debug only**. Their log file names and result-table rows carry the tag **`SCALED TEST (TSCALE=x)`**. They are never quoted as datasheet compliance.
- Final validation runs use `TSCALE = 1`: the full 3 s (110–150 % overload), 2 s (> 150 %) and 650 ms setup time, where runtime allows. When a full-duration run is done on a stage-level bench instead of the full system, that is stated.

## 2. Test matrix

| ID | Test | Conditions | Measured | Pass criterion | Req. |
|---|---|---|---|---|---|
| T01 | Inrush, cold start | 230 VAC and 115 VAC, switched on at 90° (peak), NTC cold | Peak I_in | Same order as 55 A / 33 A (±20 %) | R15 |
| T02 | Leakage (Y-caps) | 240 VAC / 60 Hz, FG current | I_FG,rms | < 1 mA | R16 |
| T03 | PFC steady state | Stage S2, 115/60 and 230/50, full load | V_bus, PF, THD, I_in | V_bus 400 V ±2 %; PF ≥ 0.93 | R12 |
| T04 | LLC gain curve | Stage S3a, open loop, f stepped 0.6–2 f_r, 3 loads | M(f) | Agrees with FHA within explained deviation; ZVS present | — (design verification) |
| T05 | Nominal operating point | Full system, 230 VAC/50 Hz, 10 A | V_out, I_out, P_out, P_in, η, PF, I_in, ripple | V_out 24 V ±1 %; ripple ≤ 50 mVp-p; PF ≥ 0.93; η reported versus 94 % | R1, R2, R5, R12–R14 |
| T06 | Low-line operating point | 115 VAC/60 Hz, 10 A | Same as T05 | Same; PF trend higher than at 230 V | R12–R14 |
| T07 | Line extremes | 88 VAC at **9.0 A (90 %, derating curve)**; 264 VAC at 10 A. Optional: 88 VAC at 10 A, labelled "outside rating". | V_out, PF, η | Line regulation ≤ ±0.5 % | R7, R9, R28 |
| T08 | Load regulation | 230 VAC, 0/10/25/50/75/100 % | V_out(load), η(load) | ≤ ±1 % | R3, R8 |
| T09 | Output adjust | VR at 24 V and 28 V, full load | V_out | Regulates at both ends | R6 |
| T10 | Load transient | 50 → 100 → 50 % at 1 A/µs [C] | ΔV, recovery time | Returns within ±1 %; no oscillation | R25 |
| T11 | Loop stability | FRA at 0 %, 50 %, 100 % load | f_c, PM, GM | PM ≥ 45°, GM ≥ 10 dB [C, standard practice] | R25 |
| T12 | Hold-up | 230 VAC and 115 VAC, AC removed at the zero crossing, full load | t_holdup | ≥ 20 ms | R17 |
| T13 | Rise time / start-up | Start from the pre-charged-bias condition | 10–90 % rise | ≈ 60 ms; setup delay modelled as a parameter | R18 |
| T14 | Peak load | Step to 15 A (360 W) for the peak window | V_out, shutdown state | No shutdown during the allowed window | R4 |
| T15 | Overload 110–150 % | Step to 13 A | Time to shutdown, auto-restart | Shutdown after 3 s × TSCALE. Development: SCALED TEST. **Final: TSCALE = 1 (full 3 s).** | R19 |
| T16 | Overload > 150 % / short | R_load → 1.2 Ω, then 10 mΩ | I_out limit, foldback | CC limiting; hiccup/auto-recovery | R20 |
| T17 | OVP | Feedback fault (opto forced off) | Trip voltage | 29–33 V; auto-recovery | R21 |
| T18 | Input UVP / brown-out | Slow ramp 100 → 60 VAC | Turn-off/on | Clean shutdown/restart (threshold assumed) | R23 |
| T19 | DC OK | Combined with T12 and T17 | Relay state versus V_out | Opens on DC fail, closes when OK | R24 |
| T20 | DC input | 124 VDC and 370 VDC | V_out | Regulates | R10 |
| T21 | Frequency extremes | 47 Hz and 63 Hz at 230 VAC | V_out, PF | Regulates; PF ≥ 0.93 | R11 |
| T22 | OTP logic | Behavioural T_heatsink > 95 °C | Shutdown/recovery | Logic demonstration only (labelled) | R22 |

**Priority for the interview demo:** T05, T06, T03, T10, T12, T16, T17, T01. The rest follow as time and runtime allow.

## 3. Results: requirement comparison (filled 2026-12-04 from the logs only)

**Level column.**
- **Cascade** = S4 sequential one-way cascade: the recorded S2 PFC bus drives the frozen S3c LLC (doc 11 §6). It is **not** a simultaneous simulation of both stages; that run failed, L-S4-1.
- **Stage** = result of a single-stage bench, cited.
- Tags: [Sim] measured; [Calc] arithmetic on measured values; [C] engineering estimate.

**Sources.**
- Full tables: `Results/Tables/S1_results.md`, `S2_results.md`, `S3b_results.md`, `S3c_results.md`, `S4_results.md`.
- Every log named is in `Results/Logs/`.
- The S3b values are those of the frozen design (C_z = 3.3 nF) wherever a 3.3 nF run exists; otherwise this is stated.

| Req. | Parameter | Datasheet [A] | Simulated | Δ | Pass/Fail | Log file | Level | Notes |
|---|---|---|---|---|---|---|---|---|
| R1 | V_out | 24 V ±1 % (230 VAC, 10 A) | 23.9979 V [Sim] | −0.01 % | PASS | `S4c_r230_20261204-0914.log` | Cascade | Real 230 V PFC bus replayed |
| R2 | Rated current / power | 10 A / 240 W | 9.987 A / 239.36 W into 2.4 Ω [Sim] | −0.13 % | PASS | `S4c_r230_20261204-0914.log` | Cascade | Resistive load sized for 10 A at 24 V |
| R3, R8 | Current range; load regulation | 0–10 A; ±1.0 % | 23.998 / 24.008 / 24.016 V at 10 / 5 / 1 A = ±0.04 % [Sim]; 0 A (1 kΩ bleed): 24.040 V in burst, window not settled (69 mV between the last two windows) | ±0.04 % (loaded); 0 A within ±0.2 % but unsettled | PASS (0 A value indicative only) | `S3_T08_t08_{100,050,010,000}_cz33_*.log` | Stage (S3b, C_z 3.3 nF) | At 0 A the LLC bursts (O-S3b-1) |
| R4 | Peak 15 A / 360 W for 3 s | No shutdown | 23.97–23.99 V; no CC, no OCP; 2.9 s at TSCALE = 1, no trip [Sim] | — | PASS | `S3c_e1_ramp_20261204-0047.log`, `S3c_e1b_ovl_20261204-0051.log`, `S3c_timing_B2ovl_20261204-0348.log` | Stage (S3c) | 2.9 s run: overload timer at 0.967 of full scale |
| R5 | Ripple & noise | ≤ 50 mVp-p (0.1 µF ∥ 47 µF) | 25.4 (230 V) / 29.1 (115 V) / 27.8 (88 V) / 24.9 (264 V) mVp-p [Sim] | −42 … −50 % | PASS (loaded) | `S4c_r{230,115,88,264}_*.log` | Cascade | **No load: 69.1 mVp-p, FAIL** (stage, behavioural burst, O-S3b-1, `S3_T08_t08_000_cz33_20261203-2116.log`). No 20 MHz bandwidth limit and no PCB parasitics, so it under-represents HF noise (§1, rule 3). |
| R6 | Adjust range | 24–28 V | 28.004 V at 8.56 A [Sim], **C_z 4.7 nF** | +0.01 % | PASS at 4.7 nF; **not verified with the frozen 3.3 nF design** | `S3_T09_t09_28v_20261203-1858.log` | Stage (S3b, pre-final compensator) | No 3.3 nF run exists. Expected unchanged because C_z only changes the loop gain below ≈ 400 Hz, not the DC set-point (engineering inference, doc 10 §8.6) |
| R7 | Line regulation | ±0.5 % | 23.9979–24.0001 V over 88–264 VAC = ±0.005 % [Sim] | — | PASS | `S4c_r*_20261204-09*.log` | Cascade | 88 V at 9 A (derating), so it includes the load difference |
| R9, R28 (input) | Input range and input derating | 88–264 VAC; 90 % at 88 VAC | Regulates at 88 (9 A), 115, 230, 264 VAC [Sim] | — | PASS | `S2_T01_Steady_c1..c4`, `S4c_r*` | Cascade | Temperature derating not simulated |
| R10 | DC input | 124–370 VDC | **Phase B:** bus 400.66 V at 124 VDC (η_PFC 94.3 %), 400.50 V at 370 VDC (98.2 %) [Sim] | — | PASS (PFC stage) | `S2B_T20_124_*`, `S2B_T20_370_*` (doc 14 §3.2) | Stage (S2) | 124 V: ≈ 4 V drift still in the window |
| R11 | Frequency | 47–63 Hz | **Phase B:** 230 V/47 Hz PF 0.9937, 230 V/63 Hz PF 0.9904 (THD 5.75 %), 115 V/47 Hz PF 0.9994; bus 400.1–400.5 V [Sim] | — | PASS (PFC stage) | `S2B_T21_*` (doc 14 §3.2) | Stage (S2) | V_out not in this bench (PFC stage only); the LLC sees the same 400 V bus |
| R12 | Power factor | > 0.93; 0.94 / 0.99 typ. at 230 / 115 V | 0.9932 (230 V), 0.9993 (115 V), 0.9995 (88 V), 0.9902 (264 V) [Sim] | +5.7 % / +0.9 % vs typ. | PASS; trend reproduced | `S2_T01_Steady_c1..c4_*.log` | Stage (S2) with a constant-power sink matched to the LLC within 0.55 % | One-way assumption (doc 11 §6.2) |
| R13 | Efficiency | 94 % typ. | **Measured stage values [Sim]:** LLC 96.21 %; front end + PFC 97.42 % (230 V). **Overall [Calc]:** 93.73 %, or 92.87 % including 2.3 W not simulated [C] | −0.3 / −1.1 points [Calc] | Below typ. by ≤ 1.1 points; ≥ 92 % target of doc 02 met [Calc] | `S4c_r230_20261204-0914.log`, `S2_T01_Steady_c2_20261203-1031.log` | **Calculated from two measured stages** | No simulation contained both stages, so there is no measured overall η. 115 V: 90.77 % [Calc] |
| R14 | AC input current | 1.3 A (230 V) / 2.6 A (115 V) typ. | 1.124 A / 2.325 A [Sim] | −14 % / −11 % | PASS (≤ typ.) | `S2_T01_Steady_c2/_c1` | Stage (S2) with a matched sink | As R12 |
| R15 | Inrush | 55 A (230 V) / 33 A (115 V) typ. | 54.6 A / 26.8 A, stiff source, 90° [Sim] | −1 % / −19 % | PASS (±20 %) | `S1_T01_Inrush_20261203-0111.log` | Stage (S1) | T02 81.3 A item **closed in Phase B** (doc 14 §1): different quantity (line peak incl. X-cap ring vs bulk-charging peak); BOM consequence: bridge/Dbyp I_FSM ≥ 150 A |
| R16 | Leakage | < 1 mA at 240 VAC | 0.200 mA [Sim] | — | PASS | `S1_T02_Leakage_20261203-0111.log` | Stage (S1) | |
| R17 | Hold-up | 20 ms typ., full load | **39.5 ms (230 V), 39.1 ms (115 V)** [Sim]; bus 322.6 / 320.9 V and V_out 23.99 V at +20 ms | +98 % / +96 % | PASS | `S4h_pfc230_20261204-0934.log`, `S4h_llc230_20261204-0943.log`, `S4h_pfc115_20261204-0947.log`, `S4h_llc115_20261204-0954.log` | Cascade | Set by the 180 µF bulk capacitor [C], not tuned. Below 300 V the LLC is outside its design envelope (ZVS not checked), L-S4-3 |
| R18 | Rise time | ≈ 60 ms (650 ms setup) | 10–90 % rise 59.4 ms [Sim], **C_z 4.7 nF** | −1 % | PASS at 4.7 nF; **not verified with the frozen 3.3 nF design** | `S3_T08_t08_start_20261203-1924.log` | Stage (S3b, pre-final compensator) | No 3.3 nF run exists. The rise is set by C_ss (τ 28 ms), so it is expected unchanged (inference, doc 10 §8.6). The 650 ms setup delay is not modelled. System start-up was not run (frozen PFC start-up item) |
| R19 | Overload 110–150 % | Shutdown > 3 s, auto-recovery | Shutdown at 3.0000 s, off 1.0000 s, hiccup (TSCALE = 1) [Sim] | — | PASS | `S3c_timing_B2ovl_20261204-0348.log`, `S3c_e1b_ovl_20261204-0051.log` | Stage (S3c) | |
| R20 | > 150 % / short | CC, auto-recovery, shutdown possible after 2 s | 15.48 A at 18.62 V (1.2 Ω) and at 0.20 V (short); shutdown at 2.0000 s; hiccup [Sim] | — | PASS | `S3c_e2_ref_20261204-0334.log`, `S3c_timing_B2cc12_20261204-0355.log`, `S3c_timing_B2ccsc_20261204-0402.log` | Stage (S3c) | Onset overshoot 16.18 A (O-S3c-4); OCP peaks 7.3–9.5 A (O-S3c-5) |
| R21 | OVP | 29–33 V, auto-recovery | 31.00 V at no load; off 1.0000 s; hiccup period 1.012 s [Sim] | — | PASS at no load | `S3c_e3a_ovp0_20261204-0057.log`, `S3c_timing_B2ovp_20261204-0409.log` | Stage (S3c) | **Full load, opto open: about 21 V, no protection acts (O-S3c-1, open)** `S3c_e3b_ovp10_20261204-0339.log` |
| R22 | OTP | 95 ± 5 °C | Not modelled | — | — | — | — | Not proposed (would add a feature) |
| R23 | Input UVP | Threshold not specified [D] | **Phase B:** LT1248 EN brown-out off ≈ 66 VAC, on ≈ 80 VAC; LLC load (L6599A LINE) off < 300 V, on > 380 V; clean shutdown and single restart with 225 W [Sim] | — | PASS (clean shutdown/restart) | `S2B_T18b_*` (doc 14 §3.4) | Stage (S2) + LLC UVLO as a load switch | EN emulated (vendor model lacks it); restart margin 10 V with a hard 0 → 225 W step → re-check with the L6599A soft start |
| R24 | DC OK | Not specified [D]; assumed opens < 90 %, closes > 92 % [C] | Opens at 0.9004, closes at 0.9199 of V_set [Sim] | — | PASS as specified | `S3c_e1_ramp_20261204-0047.log` | Stage (S3c) | Chatters in the O-S3c-1 state (O-S3c-2). Did not open within 40 ms of AC removal (V_out still 23.4–23.6 V) |
| R25 | Transient response | Not specified [D] | 50→100→50 %: −0.69 % / +0.67 %, recovers [Sim], **C_z 4.7 nF** | — | PASS at 4.7 nF (±1 % criterion [C]); **not verified with the frozen 3.3 nF design** | `S3_T10_t10_step_20261203-1901.log` | Stage (S3b, pre-final compensator) | No 3.3 nF step run. Supporting 3.3 nF evidence [Sim]: crossover unchanged, 5.63 → 5.62 kHz at 10 A (`S3_T11_fra_100_cz33_*`). PM at 0.1 A only 38–39° (D-S3b-1), so a light-load step would ring at ≈ 180 Hz (not simulated) |
| R26 | Isolation | 3 kVAC | Not simulated | — | Out of scope | — | — | Transformer and opto provide galvanic separation in the model |
| R27 | Temperature coefficient, environment, EMC | — | Not simulated | — | Out of scope | — | — | Harmonics reported in S2 (THD 2.9–6.2 %) |
| R28 (temperature) | Temperature derating | 75 % at 70 °C | Not simulated (no thermal model) | — | Out of scope | — | — | |

Cells marked "—" or "Not simulated" stay empty because no simulation produced a value.

**Summary.**
- **System-level (cascade):** R1, R2, R5 (loaded), R7, R9 and R17 pass.
- **R12–R14:** come from the S2 stage with a sink matched to the LLC load within 0.55 %. R13 is a **[Calc]** product, 93.7 % at 230 V (92.9 % including estimated unmodelled losses) against 94 % typical.
- **Stage-level, frozen design:** R3/R8, R4, R15, R16, R19, R20 and R24 pass.
- **Pass only with the pre-final compensator (C_z 4.7 nF):** R6, R18 and R25. They were **not re-verified** with the frozen 3.3 nF design; that they still pass is an engineering inference (doc 10 §8.6), not a result.
- **Limits:**
  - R21 passes at no load only (O-S3c-1);
  - R5 fails at no load (O-S3b-1);
  - R22 was not simulated (R10, R11 and R23 added in Phase B at PFC-stage level, doc 14);
  - R26–R28 are out of scope.
