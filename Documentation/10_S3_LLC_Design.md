# 10 — S3 LLC DC-DC Stage: Design Calculations (for review before S3a implementation)

> **Status, 2026-12-03:** §1–5 are design calculations (approved). **§6 adds the S3a open-loop simulation results [Sim]**; everything before §6 is [Calc]/[C] as originally reviewed. **§7 is the S3b closed-loop design [Calc] (approved, option B); §8 adds the S3b closed-loop results [Sim]: with C_z 4.7 nF all criteria pass except the 100 Hz ripple (53–69 mVp-p vs 50); §8.5 re-check with C_z 3.3 nF: ripple 39–44 mVp-p loaded (PASS), but PM 39° at 0.1 A (< 45°); no-load burst ripple 69 mVp-p still open.** **§8.6: C_z = 3.3 nF ADOPTED, S3b FROZEN (deviation D-S3b-1: PM 39° at 0.1 A; open issue O-S3b-1: no-load burst ripple 69 mVp-p).** **§9 S3c plan (approved); §10 S3c results [Sim], 2026-12-04: R4, R19, R20 PASS (TSCALE = 1 on the timing bench), R21 PASS at no load with a full-load gap (O-S3c-1), R24 PASS as specified. **S3c CLOSED/FROZEN 2026-12-04 by user decision (no further protection changes); O-S3c-1…5 kept as documented limitations (§10.6–10.7).**
> - Numbers are **[Calc]** (first-harmonic approximation, FHA) unless tagged.
> - Device data tagged **[Sim-char]** were measured on the LTspice library models with two small characterisation runs:
>   - `Simulation/S3_LLC/Characterization/char_coss.py`, log `Results/Logs/S3_C5_coss_20261203-1531.log`, 0.7 s;
>   - `char_vf.py`, log `S3_C6_vf_20261203-1532.log`, 0.3 s.
>   - The only log messages are informational: "skipping operating point" (requested by `uic`) and "OP point found by inspection".
> - The full calculation is reproducible: `Simulation/Calculations/llc_design.py` writes `Results/Tables/S3_design_calculations.md`, which holds every table referred to below.
> - The S2 PFC stage is frozen and unchanged. S2 values are used here only as inputs.

## 1. What this stage must do

**Input:** the PFC bus.
- 400 V nominal [Sim, S2].
- 377.8–388.5 V ripple trough at full load [Sim, S2].
- Down to 300 V at the end of the 20 ms hold-up [C, doc 02 §5.4].
- Up to 443 V at the start-up peak [Sim, S2].

**Output:** isolated 24 V / 10 A (240 W) [A].
- Adjustable to 28 V at 240 W (8.57 A) [A].
- 15 A peak for 3 s [A].
- Constant-current limit at about 15–16 A [A, R20].
- Ripple ≤ 50 mVp-p [A].

## 2. Why an LLC half-bridge (our engineering choice, not Mean Well's confirmed design)

The SDR-240-24's internal topology is not published. The LLC is the topology chosen for this project (doc 03, approved 2026-12-03 in doc 05). **It is not a claim about the real unit.** The reasons:

| Requirement | Why the LLC fits |
|---|---|
| 94 % typ. system efficiency [A] | Primary MOSFETs switch on at zero voltage (ZVS) and the secondary diodes turn off at near-zero current. That removes most switching loss at 100 kHz. |
| 400 V PFC bus available | A half-bridge sees only V_bus per switch, so 650 V MOSFETs have 32 % margin even at the 443 V start-up peak. |
| 20 ms hold-up from a 180 µF bus | The LLC can *boost* (gain M > 1 below resonance). It keeps regulating while the bus falls to 300 V, which is what makes 180 µF sufficient. |
| Isolation (3 kVAC) | Transformer isolation, with feedback through an opto (S3b). |
| Simulatable with real devices | The power stage uses real library MOSFETs and diodes. Only the controller (VCO, dead time, protections) is behavioural. No vendor LLC controller model is used. |

**Fallback** (doc 05 §5): active-clamp forward with the LT3752-1 vendor model, if the behavioural LLC controller proves unworkable.

## 3. Design flow and results

### 3.1 Rectifier drop → turns ratio

**Rectifier:** centre-tapped, 2 × RB238NS100 (100 V Schottky). Why 100 V parts:
- The reverse voltage is 2·(V_o + V_F): 49 V at 24 V, 57 V at 28 V and 67 V at the 33 V OVP maximum.
- That leaves no room for 60 V parts (doc 07 §4).

**Effective drop.** Each diode carries a half-sine of peak (π/2)·I_o = 15.7 A. Integrating over the measured I–V curve [Sim-char] gives V_F,eff = 0.673 V and a diode loss of **6.73 W at 10 A**.
- Doc 07 [Calc] gave 6.0–6.2 W. The difference comes from the model I–V curve at high current.
- Adding the [C] winding and output-path drops gives **V_o' = 24.76 V**.

**Turns ratio.**
- Resonance (M = 1) at 400 V would need n = 200/24.76 = 8.08.
- **Chosen n = 8** (32 : 4 + 4). This puts the nominal point at M = 0.990, just above resonance, in the inductive (ZVS) region.

### 3.2 Operating points that size the tank

| Point | V_bus | Output | M_req | Load (Q/Q_full) |
|---|---|---|---|---|
| P1 Nominal | 400 V | 24 V / 10 A | 0.990 | 1.00 |
| P2 Hold-up end | 300 V | 24 V / 10 A | **1.321** | 1.00 |
| P3 Max adjust | 380 V | 28 V / 8.57 A | 1.210 | 0.74 |
| P4 Peak load | 380 V | 24 V / 15 A | 1.047 | 1.49 |
| P5 Current limit | 380 V | 24 V / 16 A | 1.048 | **1.59** |
| P6 No load | 412 V | 24 V / 0 A | 0.947 | 0 |
| P7 No load, start-up peak | 443 V | 24 V / 0 A | 0.881 | 0 |

**The 380 V bus for P3–P5** is a [C] value just below the S2 ripple trough. It is used because peak load and current limit happen at full bus ripple.

### 3.3 L_n and Q

For L_n = 3…8, I searched for the largest full-load Q at which the FHA peak gain reaches ≥ 1.10 × M_req at every loaded point (table in S3_design_calculations §3).

**Findings:**
- **The binding point is always P5, the 16 A current limit at 380 V.** It is not the hold-up point P2.
- **L_m comes out at 270–370 µH for every L_n.** The gain requirement fixes L_m; L_n only moves the rest between L_r and C_r.
- **The magnetising current at the nominal point is therefore 1.3–1.8 A**, about 6× what ZVS needs. This circulating current is the price of the hold-up and current-limit gain. Doc 07 assumed L_m ≈ 600 µH, so the primary conduction loss will be somewhat above that forecast. At 27 °C it is ≈ 2 × 1.16² × 0.378 ≈ 1.0 W, against 0.8 W assumed.

**Chosen: L_n = 5**, Q at 90 % of its limit.
- L_n ≤ 4 has the largest magnetising current.
- L_n ≥ 7 has the widest frequency range.
- L_n = 8 also fails the no-load gain at the start-up peak.

### 3.4 Resonant tank (as built)

| Component | Value | Note |
|---|---|---|
| C_r | **39 nF** | E12 polypropylene, ≥ 630 V DC. Peak voltage 292 V nominal, 348 V at the current limit [Calc] |
| L_r | **65 µH** | Discrete resonant inductor |
| f_r | **100.0 kHz** | |
| L_m | **320 µH** (L_n = 4.92) | Transformer magnetising inductance |
| Q_full | **0.318** (R_ac = 128 Ω) | |

### 3.5 Predicted operating range (FHA)

| Point | f_sw | FHA gain margin | Region |
|---|---|---|---|
| P1 | 102.4 kHz | 1.69 | Above f_r, ZVS |
| P2 | 63.2 kHz | 1.27 | Below f_r, right of the peak, ZVS |
| P3 | 72.0 kHz | 1.81 | ZVS |
| P4 | 89.4 kHz | 1.19 | ZVS |
| P5 | 89.0 kHz | 1.15 | ZVS |
| P6 / P7 | 117.5 / 173.2 kHz | M_∞ = 0.831 < M_req | Regulates at no load (FHA) |

**The controller's VCO range therefore needs about 55–200 kHz.** Doc 05 proposed 60–250 kHz, which still fits.

**No-load caveat.** The no-load prediction is the least reliable FHA result. If S3a shows a loss of regulation at no load, the remedy is burst mode in the controller, not a retuned tank.

### 3.6 Primary switches and ZVS

| Candidate | Q_oss(400 V) [Sim-char] | Current needed to swing the node in 250 ns | Decision |
|---|---|---|---|
| **IPB65R420CFD** (650 V, 0.42 Ω) | 25.9 nC | 0.24 A | **Chosen**: lowest Q_oss; fast-body-diode series for resonant converters [B] |
| SPA11N60C3 (the PFC switch) | 34.3 nC | 0.31 A | Alternative |
| R6020PNJ | 114.5 nC | 0.95 A | Rejected for the LLC |

**Plausibility check of the measurement.** SPA11N60C3 measures Co(tr) = 86 pF at 400 V [Sim-char]. This is close to the ~85 pF published for that part [B, from memory of the Infineon datasheet, not re-checked].

**ZVS margin.**
- With I_m,pk = 1.3–2.5 A, the half-bridge node swings in 24–46 ns, well inside the **250 ns dead time** at every point (S3_design_calculations §7).
- The dead time could be shortened. It is kept at the approved 250 ns because the extra body-diode conduction costs < 0.1 W.

**Model limitation.** Neither 600 V VDMOS model includes body-diode reverse recovery (no TT parameter). Hard-commutation events (start-up, overload, capacitive mode) will therefore look more benign in simulation than in hardware.

### 3.7 Output filter

**First bank:** 3 × 1000 µF / 35 V, ESR ≈ 7 mΩ [C].
- It carries 4.83 A RMS ripple current.
- Its ripple is ≈ 110 mVp-p (ESR-dominated), above the 50 mV limit.

**Post filter:** 1 µH + 470 µF [C].
- It reduces the switching ripple to ≈ 3 mVp-p [Calc].
- Its 7.3 kHz resonance has to be damped and kept clear of the S3b loop crossover.
- The 100 Hz bus ripple is a feedback-loop task for S3b.

### 3.8 Hold-up cross-check

- From the S2 ripple trough (383–388 V) to 300 V at 251 W: **20.3–21.7 ms** (datasheet 20 ms typ.).
- This assumes η_LLC = 0.955 [C, doc 07].
- The margin is thin. The real figure comes from S5 (T12).

## 4. Assumptions to confirm in review

| # | Assumption | Effect if changed |
|---|---|---|
| A1 | Bus 300 V minimum for regulation [C] | A higher minimum (e.g. 320 V) lowers M_req at P2 but shortens the hold-up below 20 ms with 180 µF |
| A2 | 16 A current-limit point must have FHA gain with 10 % margin at 380 V [C] | **This sets L_m.** Requiring gain only for 15 A (P4) would allow a slightly higher L_m and less circulating current |
| A3 | f_r = 100 kHz [C, doc 05] | Higher f_r shrinks the magnetics but lengthens simulation runtime |
| A4 | Transformer modelled as coupled inductors (k ≈ 0.999), ideal core: no core loss, no saturation, no winding capacitance unless added | Core loss (~1.3 W, doc 07) is not simulated and will be added as a stated estimate |
| A5 | Behavioural controller: VCO, fixed 250 ns dead time, 50 % duty | No vendor LLC controller model is used; it is labelled behavioural |
| A6 | 27 °C device models | Hot R_ds(on) and V_F are not represented |

## 5. S3a plan (after your review)

**Bench.** `S3_LLC/build_S3.py` generates the schematic via `asc_builder.py`:
- 400 V DC source;
- half-bridge with 2 × IPB65R420CFD driven by an ideal gate source at a set frequency (open loop);
- the tank above, the transformer as coupled inductors, the RB238NS100 centre tap, and the output filter;
- a resistive load.

**T04 gain sweep.**
- f stepped about 0.55–2.0 f_r.
- Loads: no load (a 1 kΩ bleed), 50 % and 100 %, plus the 300 V bus case at 100 %.
- Measured: M(f) = n·V_o'/(V_bus/2), compared with the FHA curve. Differences are explained, not tuned away.

**ZVS check.** At P1, P2 and P6: V_DS reaches ≈ 0 before the gate rises, and the primary current direction at turn-off.

**Runtime control.** Short `.tran` per point with an output-capacitor pre-charge. One sequential run per load (MAXJOBS = 1). I'll report the elapsed time of the first point before running the rest.

## 6. S3a results: open-loop gain sweep (T04) and ZVS check [Sim]

### 6.1 What was run

**Bench.** `Simulation/S3_LLC/build_S3.py` builds the bench through `asc_builder.py`, with exactly the §3 values:
- ideal 400 V or 300 V DC bus;
- 2 × IPB65R420CFD, driven by ideal 12 V PULSE gate sources (5 Ω, 50 % duty minus a 250 ns dead time);
- C_r 39 nF, L_r 65 µH;
- transformer as coupled inductors: L_p = 320 µH, 2 × 5 µH, k = 0.999;
- 2 × RB238NS100;
- 3000 µF / 7 mΩ → 1 µH → 470 µF / 30 mΩ;
- resistive load.

**Initial conditions.** C_r starts at V_bus/2 and the output capacitors at the FHA-estimated V_o. Each point runs 3 ms. The last 0.4 ms is measured and compared with the 0.4 ms before it (the drift).

**Runner.** `run_S3a.py` runs the cases strictly one after another and archives every log. Results: `Results/Tables/S3a_results.md` (all 51 points, all columns).

| Case | Condition | Frequencies | Log | Solver / wall time / log messages |
|---|---|---|---|---|
| c1 | 400 V, 2.4 Ω (100 %) | 60–150 kHz, 14 pts | `S3_T04_GainSweep_c1_20261203-1626.log` | normal / 1548 s / none |
| c2 | 400 V, 4.8 Ω (50 %) | 60–150 kHz, 14 pts | `…_c2_20261203-1649.log` | normal / 1415 s / "Changing Tseed to 4e-12" (informational time-step seed message, no failure) |
| c3 | 400 V, 1 kΩ bleed (no load) | 80–200 kHz, 9 pts | `…_c3_20261203-1701.log` | normal / 732 s / same Tseed message |
| c4 | 300 V, 2.4 Ω (hold-up end) | 60–150 kHz, 14 pts | `…_c4_20261203-1707.log` | **alternate** / 60 s / none |
| — | 100 kHz, c1 conditions (single-point probe) | 100 kHz | `S3_T04_probe100k_20261203-1559.log` | normal / 71 s / none |
| — | No-load long check | 120, 200 kHz, 15 ms | `S3_T04_c3_noload_long_20261203-1709.log` | alternate / 106 s / none |

**c4 numerical failure, kept on record.**
- With the normal solver, c4 stopped at the start of its 80 kHz point: "Simulation Failed: Iteration limit reached" (`S3_T04_GainSweep_c4_FAILED_20261203-1705.log`).
- The output voltage swung non-physically in the first time steps after a valid operating point. This is a numerical start-up failure, not circuit behaviour.
- c4 was re-run with the alternate solver (as in S2).
- **Cross-check:** the alternate-solver gains at 300 V match the normal-solver gains at 400 V with the same load resistance, as FHA expects (same Q): 1.136 vs 1.135 at 80 kHz, and 0.995 vs 0.995 at 100 kHz.

### 6.2 Gain: measured vs FHA

**Measured gain** uses the design definition: M = n·V_o'/(V_bus/2), with V_o' = V_o + V_F,eff + I·R. The FHA value uses the Q of the *measured* operating point. Points marked † had not fully settled (|drift| > 10 mV).

| f [kHz] | c1 400 V/100 %: M meas / FHA / Δ | c2 400 V/50 % | c4 300 V/100 % |
|---|---|---|---|
| 60 | 1.511† / 1.380 / **+9.5 %** | 1.593† / 1.511 / +5.5 % | 1.516† / 1.382 / +9.7 % |
| 70 | 1.270 / 1.216 / +4.4 % | 1.300 / 1.254 / +3.7 % | 1.268 / 1.217 / +4.2 % |
| 80 | 1.135 / 1.114 / +1.9 % | 1.146 / 1.125 / +1.9 % | 1.136 / 1.114 / +1.9 % |
| 90 | 1.051 / 1.047 / +0.4 % | 1.055 / 1.049 / +0.5 % | 1.051 / 1.047 / +0.4 % |
| 100 | 0.995 / 1.000 / −0.5 % | 0.998 / 1.000 / −0.2 % | 0.995 / 1.000 / −0.5 % |
| 110 | 0.953 / 0.964 / −1.2 % | 0.959 / 0.965 / −0.7 % | 0.954 / 0.964 / −1.1 % |
| 120 | 0.915 / 0.936 / −2.2 % | 0.929 / 0.940 / −1.2 % | 0.916 / 0.936 / −2.1 % |
| 150 | 0.831† / 0.874 / −4.9 % | 0.870† / 0.892 / −2.5 % | 0.833† / 0.875 / −4.7 % |

**Interpretation:**
- **Within ±1.2 % of FHA from 85 to 110 kHz** at every load. Near resonance the tank current is nearly sinusoidal, which is the FHA assumption.
- **Below resonance the real gain is higher than FHA** (+1.9 % at 80 kHz, rising to about +10 % at 60 kHz at full load). This is the known FHA error. Below f_r the series resonance completes its half-cycle before the switching half-period ends. The secondary current is then not sinusoidal: there is a magnetising-only interval, and FHA does not represent the energy transfer correctly.
  - The error is in the **conservative direction** for this design. The §3 gain margins, all from FHA, are therefore not optimistic.
- **Above resonance the real gain is lower than FHA** (−2 to −5 % at 120–150 kHz). The higher harmonics of the square-wave drive, which FHA ignores, deliver less power than its sinusoidal assumption. Part of this is also the unsettled drift at 135–150 kHz.

**Operating frequencies for 24.0 V (interpolated from the measured points) vs FHA (§3.5):**

| Point | Measured | FHA |
|---|---|---|
| P1 (400 V, 10 A) | **101.0 kHz** | 102.4 kHz |
| P2 (300 V, 10 A) | **67.5 kHz** | 63.2 kHz |
| 400 V, 5 A | **102.8 kHz** | — |

P2 sits at a higher frequency than FHA predicted because the real boost-region gain is higher. At 300 V and 60 kHz the converter still gives 27.6 V. That is at least 15 % gain margin at the hold-up end, measured.

**Not simulated in S3a.** P3 (28 V), P4 (15 A) and P5 (16 A current limit) were not run, because the sweep used the approved fixed-resistor loads. Their margins are still [Calc] only, and they are checked in S3b/S3c under closed loop.

### 6.3 ZVS: observed at every point

**At all 51 points (c1–c4)**, the incoming switch's V_DS is **−0.5 to −0.7 V when its gate reaches 5 V**. Its body diode is already conducting, which is ZVS turn-on.

**Tank current at turn-off.** It has the correct sign at every point (positive at Q1 turn-off, negative at Q2 turn-off):
- minimum magnitude 0.63 A (no load, 200 kHz);
- maximum 3.12 A (c2, 60 kHz);
- the §3.6 requirement was 0.24 A.

**Detailed dead-time timing at the last Q1 turn-off (`zvs_timing.py`):**

| Point | Node swing | Node at 10 V after Q1 gate off | Q2 gate reaches 4 V | Margin |
|---|---|---|---|---|
| 400 V / 100 % / 100 kHz | 390 → 10 V in 27 ns | +64 ns | +267 ns | **203 ns** |
| 300 V / 100 % / 65 kHz | 292 → 10 V in 21 ns | +57 ns | +269 ns | **212 ns** |
| 400 V / no load / 200 kHz | 390 → 10 V in 61 ns | +109 ns | +266 ns | **158 ns** |

Plots are in `Results/Waveforms/`:
- `S3a_T04_zvs_400V_100pct_100k.svg`
- `S3a_T04_zvs_300V_100pct_65k.svg`
- `S3a_T04_zvs_400V_noload_200k.svg`
- each with a `_deadtime.svg` zoom.

### 6.4 Currents, stresses and efficiency at the nominal point (400 V, 100 kHz, 2.4 Ω)

| Quantity | [Sim] | [Calc] §3/S3_design_calculations | Comment |
|---|---|---|---|
| V_o / I_o | 24.10 V / 10.03 A | — | Open loop |
| I_Lr,rms | 1.72 A | 1.64 A | +5 %: the real current is not purely sinusoidal plus triangular |
| I_Lr at turn-off (≈ magnetising peak) | 1.54 A | 1.51 A | Agrees |
| V_Cr peak | 300 V | 292 V | 630 V capacitor: 48 % |
| Diode reverse voltage | 49.3 V | 49 V | 100 V diode |
| Diode peak current | 16.3 A | 15.7 A | |
| Output switching ripple | 2.5 mVp-p | 2.6 mVp-p | No 100 Hz ripple in this bench (ideal DC bus) |
| Efficiency, stored-energy corrected | **96.3 %** (251.1 W in, 241.8 W out) | 95.5 % (doc 07, with core loss and housekeeping) | **Not included:** transformer core loss (≈ 1.3 W [C]) and gate drive (ideal sources, ≈ 0.1 W [Calc]). Adding these gives ≈ 95.8 %. 27 °C models. |

**Efficiency elsewhere (corrected, same exclusions).**
- 400 V, 50 %: 96.8 %.
- 300 V, 100 %: 95.2–95.7 % at the settled points, from higher RMS currents. The load current is lower at fixed R, so these points are not at 10 A.

### 6.5 No load: regulates near 400 V; not at the start-up bus peak within 200 kHz

**The 3 ms sweep was not enough at no load.** V_o was still rising at every point (+15 to +39 mV per 0.4 ms), because the output capacitors charge through a very small current. The 15 ms check at 400 V:

| f | V_o at 3 / 6 / 9 / 12 / 15 ms [V] | Trend |
|---|---|---|
| 120 kHz | 23.343 / 23.452 / 23.521 / 23.568 / 23.604 | Increments 109 → 69 → 47 → 36 mV: converging |
| 200 kHz | 21.595 / 21.746 / 21.852 / 21.943 / 22.018 | Increments 151 → 106 → 91 → 75 mV: converging more slowly |

**Extrapolated final values.** A geometric series fitted to the increments gives about **23.7 V at 120 kHz** and about **22.3 V at 200 kHz**. These are [Calc] extrapolations from [Sim] data, uncertain by roughly ±0.15 V. They correspond to M ≈ 0.96 and ≈ 0.91, against FHA 0.941 / 0.868. The real no-load gain floor is higher than FHA, as §3.5 cautioned.

**Consequences:**
- **At a 400–412 V bus (P6), the open-loop converter can regulate 24 V at no load** at about 115–150 kHz, inside the 200 kHz VCO limit.
- **At the 443 V start-up bus peak (P7), M_req = 0.881 is below the ≈ 0.91 reached at 200 kHz.** Without burst mode, the output would rise to about 22.3 × 443/400 ≈ 24.7 V (+3 %) while the bus is at its peak.
  - This is a transient, start-up-only, no-load corner case.
  - It is to be handled in S3b by burst/skip mode in the behavioural controller (already foreseen in doc 05 §2.3), or by a higher f_max. **Decision deferred to S3b design.**
- **No-load input power** is 1.8–2.4 W at 15 ms, including 0.5 W in the 1 kΩ bleed. This is circulating-current loss with a 320 µH L_m (§3.3). The datasheet gives no no-load power figure.

### 6.6 S3a exit criteria (doc 05 §3)

| Criterion | Result | Verdict |
|---|---|---|
| Measured M(f) consistent with FHA, differences explained | ±1.2 % at 85–110 kHz. Higher below resonance (up to +10 % at 60 kHz) and lower above (−2 to −5 %); both explained (§6.2). | **PASS** |
| ZVS observed on the primary switches | At all 51 points; 158–212 ns of dead-time margin at the three detailed points (§6.3) | **PASS** |

**Open items carried to S3b:**
1. No-load regulation at the 443 V start-up bus peak (burst mode or a higher f_max).
2. P3, P4 and P5 gain margins to be confirmed under closed loop.
3. The c4 solver dependency (normal solver failed at one point). The alternate solver was 25× faster here (60 s vs 1548 s for 14 points) with matching results, so it is the proposed default for S3b; this is to be confirmed on the first S3b run.

## 7. S3b closed-loop design (for review before implementation)

> **Evidence used in this section:**
> - **[Sim-char]:** characterisations of the LTspice models.
>   - Feedback parts: `Characterization/char_fb.py`, logs `S3_C7a/b/c_*`.
>   - Control-to-output plant: `char_plant.py`, 30 runs, logs `S3_C8_plant_*`, 0 warnings. The 31st `op1_10000` log is an earlier test run of the same point that carried a floating-node warning; that warning was fixed by a 1 TΩ resistor before the 30 runs used here.
> - **[Calc]:** design scripts `Simulation/Calculations/llc_loop_design.py` (→ `Results/Tables/S3b_loop_design.md`) and `llc_loop_options.py` (→ `Results/Tables/S3b_loop_options.md`).
> - **[C]:** stated assumptions.
>
> No closed-loop LLC has been simulated yet.

### 7.1 Architecture

```
 OUT1 ──R_up (84.5k + VR)──┬── REF ┐                 V_bias 12 V [C]
   │   └─R_lead 10k─C_lead 220p┘    │                    │ R_LED 2.7k
   │   └─C_ss 0.33µ─D_ss──────►REF  │   LT1431 (TL431    ├─ PC817B LED (R_B 1k across)
   │                    R_low 10k   │   mode), Z_f =     │
   │                      │         └── R_z+C_z ∥ C_p ── K (cathode)
  SGND ─────────────────┴──────────────────────────────────┘
                               ║ isolation (opto)
  Primary: PC817B collector → RT pin (held at 2.0 V) ; R_fmin 3.64k → f_min 55 kHz
  Behavioural oscillator: f = 1e8 Hz/A × I_RT, clamped 55–200 kHz, fixed 250 ns dead time
  Burst mode: stop switching when demand > f_max +5 %, restart at −5 %
  Primary soft start: frequency floor starts at 200 kHz, decays with τ ≈ 5 ms
```

**Why this structure:**
- **TL431-type shunt regulator + optocoupler.** This is the standard isolated feedback for this power class [C]. The LT1431 is used as the vendor TL431-type model (2.500 V, regulates from ≥ 1 mA [Sim-char]).
- **The LED runs from a separate 12 V bias** (an ideal source in the model; in hardware an auxiliary winding plus regulator [C]). This removes the "fast lane" through the LED, so the compensator alone shapes the loop and the design is easier to explain.
- **The loop senses OUT1, before the 1 µH / 470 µF post filter.** That keeps the filter's 7.3 kHz resonance out of the loop. The price is a 20 mV DC drop at 10 A (0.08 %), well inside the ±1 % load-regulation limit.
- **Behavioural oscillator.** f is proportional to the current drawn from the RT pin, as in common LLC controllers [C]. It is behavioural, as approved for S3 (doc 05 §2.3). The phase-integrator core is the same one used for the plant measurement.

### 7.2 Measured plant: what makes this loop difficult [Sim-char]

The control-to-output gain G = v_OUT1/f_sw was measured by injecting a ±1 kHz frequency modulation (±0.5 kHz at 300 V) at 100 Hz–10 kHz:

| Point | G at 100 Hz | Dominant pole (fit) | Comment |
|---|---|---|---|
| 400 V, 10 A | 0.106 V/kHz | 1.8 kHz (+2.2 kHz) | Near-double pole; phase falls quickly above 1 kHz |
| 400 V, 5 A | 0.099 V/kHz | 1.8 kHz | |
| 400 V, 1 A | 0.081 V/kHz | **153 Hz** | |
| 300 V, 10 A (hold-up end) | **0.384 V/kHz** | 401 Hz | 3.6× the DC gain of nominal |
| 400 V, 0.1 A | 0.018 V/kHz (≈ 0.08 at DC) | **22 Hz** | Explains the slow no-load settling seen in S3a |

The fit reproduces the measured points within 0.4–1.2 dB and 2.7–6°. **The dominant pole moves by almost two decades with load**, and the DC gain changes by 3.6× with bus voltage. The compensator has to be stable over this whole range.

### 7.3 The 100 Hz ripple requirement drives the compensator

**Open-loop ripple.** At a fixed switching frequency, V_o' is proportional to V_bus, so the PFC bus ripple reaches the output scaled by 24.76/400 = 0.062 [Calc].
- The S2 bus ripple at 230 VAC is 19.1 Vp-p [Sim], which gives **1.18 Vp-p at 100 Hz open loop**.
- Meeting 50 mVp-p (R5, at the 230 VAC datasheet test condition, minus 3 mV of switching ripple) needs |1 + L(100 Hz)| ≥ 25, i.e. **28 dB**.

**Search.** Both structures were searched against the fitted plant at all five points (zero/pole placement and crossover; PM ≥ 45–50°, GM ≥ 10 dB, crossover ≤ 8 kHz):

| Structure | Best \|1+L(100 Hz)\| with PM ≥ 45° at all 5 points | 230 V ripple | 88 V ripple (120 Hz) |
|---|---|---|---|
| Type II (R_z, C_z, C_p on the LT1431) | 11.8 dB | 303 mVp-p ✗ | 579 mVp-p ✗ |
| **Type III** (+ R_lead–C_lead across R_up) | **28.8 dB** | **43 mVp-p** ✓ | 90 mVp-p ✗ |

**Why type II fails.** Its single zero cannot cover both requirements at once:
- the 1.8–2.2 kHz near-double pole at full load, which needs phase lead around 2–7 kHz for a high crossover;
- the 22–153 Hz light-load poles, which need the zero low.

Type III adds a second zero (7.5 kHz from the lead network). That allows a **7 kHz crossover at full load** while light load stays stable.

### 7.4 Proposed values (option B, E12), re-checked with the rounded values [Calc]

| Part | Value | Sets |
|---|---|---|
| R_low / R_up | 10 kΩ / 84.5 kΩ + VR (0–20 kΩ, 1.5 kΩ at 24.0 V) | 23.6–28.6 V adjust range (R6) |
| C_z, R_z, C_p (cathode–REF) | 4.7 nF, 120 kΩ, 22 pF → **C_z adopted 3.3 nF (§8.6)** | Integrator; zero 282 Hz (402 Hz with 3.3 nF); pole 60 kHz |
| R_lead, C_lead (across R_up) | 10 kΩ, 220 pF | Zero 7.5 kHz, pole 72 kHz |
| R_LED / R_B | 2.7 kΩ / 1 kΩ | Gain; LT1431 current ≥ 1.1 mA in every state; cathode 5.2–7.9 V (headroom) |
| PC817B | CTR 122–167 % (incremental 1.55–1.96) [Sim-char] | Lowest gain used for the design |
| R_fmin, oscillator | 3.64 kΩ at RT (2.0 V); 1e8 Hz/A; 55–200 kHz | f_min / f_max from S3a |
| C_ss, D_ss, 1 MΩ reset (from the C_ss/D_ss junction to SGND, corrected §8.1) | 0.33 µF | 10–90 % rise ≈ 62 ms (datasheet 60 ms typ., R18) |

**Predicted margins** (fit of each measured plant, opto pole assumed at 10 kHz):

| Point | Crossover | Phase margin | Gain margin |
|---|---|---|---|
| 400 V, 10 A | 6.96 kHz | 54° | ≥ 29 dB at all points |
| 400 V, 5 A | — | 61° | |
| 400 V, 1 A | — | 91° | |
| 300 V, 10 A | — | 49° | |
| 400 V, 0.1 A | — | 48° | |

**Predicted 100 Hz ripple:** 42 mVp-p at 230 VAC; with the 3 mV switching ripple, ≈ 45 mVp-p against 50 mVp-p.

**Risks I want you to see before approving:**
1. **The ripple margin at 230 VAC is thin** (≈ 45 vs 50 mV). At low line the bus ripple is larger and **the prediction exceeds 50 mV**: 89 mVp-p at 88 VAC. The datasheet ripple figure applies at 230 VAC (Note 1), but this will be reported, not hidden. Option C (zero 737 Hz) would give 17/37 mV, but its phase margin at the 0.1 A point is 33°, below the 45° criterion. I don't recommend it unless you accept that.
2. **The 7 kHz crossover is close to the assumed 10 kHz opto pole**, and the gain margin relies on the plant fit slightly beyond the measured 10 kHz. The PC817 model has no pole below 100 kHz, so **the simulation will look better than hardware here**. The 10 kHz assumption is a deliberate margin.
3. **CTR spread.** A higher CTR (1.96) raises the loop gain by 2 dB and moves the crossover to about 8.5 kHz. The closed-loop FRA (T11) must confirm the margins at both CTR extremes.
4. **Small-value parts.** 22 pF and 220 pF are sensitive to stray capacitance in hardware. In the model they are exact.

### 7.5 Burst mode, soft start, no-load (S3a open item 1)

- **Burst mode.** Switching stops when the feedback demands more than f_max, and restarts with ±5 % hysteresis. This covers no load at the 443 V start-up bus peak, where the S3a gain floor is ≈ 0.91 against 0.881 needed. It also covers the first part of start-up, while V_o is below what the LLC can produce at f_max. **It is behavioural, labelled as such.**
- **Soft start.**
  - Output (secondary): C_ss sets an exponential rise with τ = R_up·C_ss = 28 ms. The output-capacitor charging current is ≈ 3 A on top of the load.
  - Primary: the oscillator starts at f_max.

### 7.6 S3b implementation and test plan (after approval)

**Bench.** S3a power stage + the network above + the behavioural controller. The bus is 400 V DC **plus a 100 Hz, 19.1 Vp-p sine** (the S2 230 VAC ripple), as doc 05 requires. The alternate solver is the default.

| Test | Content | Criterion (doc 05 / 06) |
|---|---|---|
| T08a | Steady state at 0 / 10 / 50 / 100 % load | 24.0 V ±1 %; ripple ≤ 50 mVp-p at OUT through the 0.1 µF ∥ 47 µF termination |
| T08b | Load regulation over the same points | ≤ ±1 % |
| T09 | VR at 24 V and 28 V, full load (28 V at 8.57 A) | Regulates |
| T10 | 50 → 100 → 50 % load step | Recovers to ±1 %, no oscillation |
| T11 | FRA by injection in the loop at 0 %, 50 %, 100 % | PM ≥ 45°, GM ≥ 10 dB |

**Runtime estimate.** The alternate solver runs about 1–1.5 s per simulated ms. Each steady-state point needs about 30–60 ms (soft start plus settling), so about 1 min each; the FRA needs about 15 points per load. **Total ≈ 45–60 min of simulation.**

## 8. S3b closed-loop results [Sim] (2026-12-03)

> **Sources:**
> - Benches and scripts:
>   - `Simulation/S3_LLC/build_S3b.py`: the bench builder.
>   - `run_S3b.py`: T08–T10.
>   - `fra_S3b.py`: T11.
>   - `S3b/ripple_split.py`.
>   - `report_S3b.py`, which generates `Results/Tables/S3b_results.md` and `Results/Waveforms/S3b_T11_loop_gain.svg`.
> - **Runs:** 7 + 36 LTspice runs, all with the alternate solver, all executed sequentially, **0 warnings**.
> - **Logs:** `Results/Logs/S3_T08_*`, `S3_T09_*`, `S3_T10_*`, `S3_T11_fra_*`. One smoke-test log (`S3_T08_smoke_*-1833`) lost its measurements because I(VBUS) was not saved; it was fixed and re-run (`-1835`).
> - **Bench:**
>   - The approved S3a power stage, unchanged. The frozen S2 is not touched.
>   - The option B network with the values of §7.4.
>   - The behavioural controller of §7.1.
>   - The bus is 400 V DC plus a 100 Hz sine of 19.1 Vp-p.
>   - The datasheet ripple termination, 47 µF (20 mΩ [C]) ∥ 0.1 µF, is at OUT.

### 8.1 Implementation correction to §7 (reported, not hidden)

**Problem.** §7.4 / `S3b_loop_design.md` §6 placed the 1 MΩ soft-start reset resistor *across* C_ss. Placed there, it would forward-bias D_ss in steady state: about 22 µA into REF, which is about 1.9 V of output error.

**Correction.** The bench places it from the C_ss/D_ss junction to SGND. In steady state D_ss then carries only a capacitive ±3–5 µA at switching frequency, with zero average (checked: `S3b/chk_dss.py` on the smoke run).

### 8.2 Steady state, regulation, 28 V, load step, start-up (T08–T10)

| Test | Result | Criterion | Verdict |
|---|---|---|---|
| V_OUT at 10 / 5 / 1 / 0 A (0 = 1 kΩ bleed) | 23.998 / 24.008 / 24.016 / 23.994 V | 24.0 V ±1 % | PASS |
| Load regulation 0–100 % | ±0.046 % | ±1 % | PASS |
| VR at 28 V, 8.56 A | 28.004 V at f_sw 79 kHz | regulates | PASS |
| Load step 50→100→50 % | −166 mV (−0.69 %) / +160 mV (+0.67 %); settles to within ±4 mV of the pre-step value; no oscillation | ±1 % | PASS |
| Start-up, full load, both soft starts | 10–90 % = 59.4 ms; no overshoot (max 24.024 V); 99 % at 110 ms | 60 ms typ. (R18) | PASS |
| No load (400 V) | Regulates in **burst mode**: f pinned at 200 kHz, LT1431 2.4 mA. The two last 10 ms windows differ by 69 mV, so it is not fully settled. | regulates | PASS, with a settling note |
| **Ripple at OUT, 230 VAC bus ripple** | **53.0 / 55.8 / 59.2 / 68.9 mVp-p** at 10 / 5 / 1 / 0 A | ≤ 50 mVp-p | **FAIL** |
| Ripple at 28 V, 8.56 A | 39.6 mVp-p | ≤ 50 mVp-p | PASS |

**Ripple decomposition** (`ripple_split.py`):
- The switching-frequency residue is only 0.6–3.3 mV. **The excess is the 100 Hz component.**
- At full load the predicted ripple matches the T11 loop gain exactly: open loop 1182 mVp-p / |1+T(100 Hz)| = 52 mVp-p, against 51.8 mVp-p measured.
- **Shortfall at full load.** The design predicted |1+L(100 Hz)| = 29 dB (42 mVp-p); the measurement is 27.1 dB.
- **Shortfall at lighter load.** The ripple rises because the loop gain at 100 Hz falls (25.1 dB at 1 A). §7.3 evaluated ripple at op1 (full load) only. **This is a design omission.**

Start-up times are measured from the start of LLC switching. The input-side start-up delay (S1/S2) is not included.

### 8.3 Loop gain (T11)

Measured by 20 mV series injection at the sense point, on a pure DC bus.

| Point | Crossover | PM (model) | PM with the assumed 10 kHz opto pole | Design PM (§7.4) | Gain at 100 Hz |
|---|---|---|---|---|---|
| 400 V, 10 A | 5.63 kHz | 86° | 56° | 54° | 27.1 dB |
| 400 V, 5 A | 5.43 kHz | 92° | 64° | 61° | 27.1 dB |
| 400 V, 1 A | 1.11 kHz | 95° | 88° | 91° | 25.1 dB |
| 300 V, 10 A | 3.09 kHz | 80° | 62° | 49° | 36.1 dB |

- **Phase margin PASS.** PM is ≥ 45° at every point, including after subtracting the assumed opto pole.
- **The model's PM is higher than the design value** because the PC817 model has no pole below 100 kHz ([Sim-char] C7c). With the assumed pole subtracted, the PMs agree with the design within 3° at 400 V. At 300 V the measured margin is better than designed (crossover 3.1 kHz, design not tabulated).
- **Gain margin is not measured.** The phase does not reach −180° up to 20 kHz. Above crossover, |T| stays between −3 and −6 dB at full load up to 20 kHz; this is the lead-network plateau. Its robustness relies on the real opto pole, which the model does not contain. This is the main hardware-transfer risk.
- **No load was not measured.** It runs in burst, so a small-signal loop gain is not defined there.

### 8.4 Status and open items

**S3b exit criteria:**
- Regulation, load step, VR range, start-up and phase margin: **PASS**.
- **The 100 Hz output ripple at 230 VAC: FAIL**, by 3–9 mV loaded and 19 mV at no load.

**Proposed fix, not applied, awaiting approval:**
- **Change.** C_z 4.7 nF → 3.3 nF. Below the zero, the gain rises as 1/C_z. Above the zero, the gain is set by R_z, so the crossover and the HF plateau do not move.
- **Calculated effect.**
  - Gain at 100 Hz: +2.8 dB.
  - Ripple, scaled from the measured values: about 37 / 40 / 43 mVp-p at 10 / 5 / 1 A.
  - Phase margin: −1° at 10 A and about −6° at 1 A.
- **Risk.** The 0.1 A point (22 Hz plant pole) loses margin; §7.3 option C (1.8 nF) was rejected for exactly this reason.
- **Re-check needed.** It would have to be re-checked by T08 (ripple at four loads) and T11 at 10 A, 1 A and 0.1 A, about 35 min of simulation.
- **No-load burst ripple (69 mV)** is a separate issue. It depends on the behavioural burst hysteresis [C], not on C_z.

**Other open items:**
- GM above 20 kHz is not measured.
- CTR spread is not simulated, because the PC817 model has a fixed CTR.
- Low-line ripple is not simulated: §7.3 predicted 89 mVp-p at 88 VAC.
- At the 443 V start-up bus peak, burst mode is designed in but not separately run.

### 8.5 Re-check with C_z = 3.3 nF (approved 2026-12-03) [Sim]

**Runs:** 4 T08 + 19 T11, sequential, 0 warnings. All other parts are unchanged. The 4.7 nF results above are kept. Tables: `Results/Tables/S3b_results.md` ("Re-check" section).

**Ripple at OUT, 230 VAC bus ripple:**

| Load | C_z 4.7 nF | C_z 3.3 nF | Predicted in §8.4 | Verdict (≤ 50 mVp-p) |
|---|---|---|---|---|
| 10 A | 53.0 | **39.3** | 37 | PASS |
| 5 A | 55.8 | **40.8** | 40 | PASS |
| 1 A | 59.2 | **43.6** | 43 | PASS |
| 0 % (burst) | 68.9 | **69.1** | unchanged (burst) | FAIL (behavioural burst, separate issue) |

All values are in mVp-p. V_OUT and regulation are unchanged (23.998–24.016 V loaded).

**Loop gain:**

| Point | Crossover | PM, model | PM with the assumed 10 kHz opto pole | Gain at 100 Hz | With 4.7 nF |
|---|---|---|---|---|---|
| 10 A | 5.62 kHz | 84° | 55° | 29.8 dB | 86° / 27.1 dB |
| 1 A | 1.13 kHz | 89° | 83° | 27.9 dB | 95° / 25.1 dB |
| **0.1 A** | **183 Hz** | **39°** | **38°** | 10.8 dB | not measured (design 48°) |

**Result:**
- The fix works as calculated. Measured ripple is within 1–2 mV of the prediction, and the 10 A and 1 A margins moved by only −2° and −6°.
- **The 0.1 A point has PM ≈ 39°, below the 45° criterion.** This is the risk named in §8.4. The 22 Hz plant pole and the integrator leave about −150° of phase at 60–100 Hz. The 4.7 nF baseline at 0.1 A was not measured, so how much of this C_z costs is shown by the design calculation only (48° at 4.7 nF), not by simulation.
- **Decision pending:** accept C_z = 3.3 nF with a documented light-load PM deviation (39° at 0.1 A), or iterate further.

### 8.6 Adopted S3b design and accepted results (user decision 2026-12-03) — **S3b FROZEN**

**Adopted compensator.**
- Type III, option B, with **C_z = 3.3 nF**: R_z 120 kΩ, C_p 22 pF, R_lead 10 kΩ, C_lead 220 pF, R_up 84.5 kΩ + VR, R_low 10 kΩ, R_LED 2.7 kΩ, R_B 1 kΩ.
- Soft start: C_ss 0.33 µF and D_ss 1N4148, with the 1 MΩ reset **from the C_ss/D_ss junction to SGND** (§8.1).

**Circuit files:**
- `Simulation/S3_LLC/build_S3b.py` now defaults to C_z = 3.3 nF.
- The 4.7 nF cases in `run_S3b.py` / `fra_S3b.py` pass 4.7 nF explicitly, so their archived results stay reproducible.
- Reference netlist: `Simulation/S3_LLC/S3b/S3b_adopted_reference.net`, written by `S3b/make_reference.py`. It is identical, apart from comments, to the simulated case `t08_100_cz33`.

**Accepted S3b results:**

| Item | Result | Evidence |
|---|---|---|
| Output ripple at OUT, 230 VAC bus ripple | **39.3 / 40.8 / 43.6 mVp-p at 10 / 5 / 1 A ≤ 50 mVp-p: PASS** | [Sim], 3.3 nF, §8.5 |
| Output voltage, load regulation | 23.998 / 24.008 / 24.016 V at 10 / 5 / 1 A; ±0.05 % over 0–100 % | [Sim], 3.3 nF, §8.5 |
| Loop gain at 10 A | fc 5.62 kHz, PM 84° (model) / 55° with the assumed 10 kHz opto pole | [Sim], 3.3 nF, §8.5 |
| Loop gain at 1 A | fc 1.13 kHz, PM 89° / 83° | [Sim], 3.3 nF, §8.5 |
| Loop gain at 0.1 A | fc 183 Hz, **PM 39°: deviation D-S3b-1** | [Sim], 3.3 nF, §8.5 |
| Loop gain at 5 A and 300 V / 10 A | PM 92° / 80° (model), 64° / 62° with the opto pole | [Sim], **4.7 nF** (§8.3) |
| VR at 28 V; load step 50→100→50 % (±0.7 %); start-up 10–90 % = 59.4 ms | PASS | [Sim], **4.7 nF** (§8.2) |

**4.7 nF results carried over, not re-simulated with 3.3 nF.** C_z changes the loop gain only below about 400 Hz (+2.8 dB at 100 Hz). The measured crossover and the gain above 1 kHz are unchanged at 10 A and 1 A: 5.63 → 5.62 kHz and 1.11 → 1.13 kHz.
- The load-step response is set by the crossover region, and the start-up rise by C_ss.
- Both are therefore expected to stay within their criteria.
- They are **[Sim] for 4.7 nF and an engineering inference for 3.3 nF**. A confirmation run is listed under open items.

#### Deviation D-S3b-1: phase margin 39° at 0.1 A (criterion 45°), accepted

- **Condition.** 400 V DC bus (no ripple), 0.1 A load (240 Ω, 2.4 W, 1 % of rated), C_z 3.3 nF. Crossover 183 Hz, PM 39° (38° with the assumed opto pole, which costs only 1° at 183 Hz).
- **Cause.** At 0.1 A the plant has a 22 Hz dominant pole (§7.2). The compensator integrator and that pole leave about −150° of phase at 60–100 Hz. Raising the low-frequency gain for ripple (C_z 4.7 → 3.3 nF) moved the crossover into that region.
- **Implications.**
  - The loop is **stable** (PM > 0, phase never reaches −180° in the measured range), but **less damped at light load**.
  - Closed-loop peaking near the crossover is about 1/(2·sin(PM/2)) ≈ 1.5 (+3.5 dB) [Calc]. Disturbances around 150–250 Hz are amplified slightly instead of rejected, and a light-load transient would ring at about 180 Hz with visible overshoot.
  - 100 Hz ripple rejection at 0.1 A is still 10.8 dB.
  - CTR spread upward (up to +2 dB) would move the crossover up along a phase curve that is flat at about −140 to −150°, so the PM stays in the 30–40° range [inference, not simulated].
- **Not simulated:**
  - a load step at light load;
  - the region between 0.1 A and the burst threshold;
  - the 4.7 nF baseline at 0.1 A (design calculation 48°).
- **Why accepted (user decision 2026-12-03).** It is a light-load-only condition that keeps a positive margin. It meets the 50 mVp-p datasheet ripple figure at all loaded points. In hardware it would be addressed by a light-load-dependent compensation or a burst-mode threshold above 0.1 A.

#### Open issue O-S3b-1: no-load output ripple 69 mVp-p (burst mode), unresolved

- **Condition.** 400 V + 230 VAC bus ripple, 0 % load (1 kΩ bleed, 24 mA), both C_z values: 68.9 mVp-p (4.7 nF) and 69.1 mVp-p (3.3 nF), against the 50 mVp-p limit.
- **Mechanism.** At no load the loop demands more than f_max, so the **behavioural burst-mode** controller (§7.5) stops and restarts switching. Its hysteresis (±5 % of the f_max current) and the absence of any burst-frequency or burst-amplitude control set the output ripple. The steady state was also not fully settled: the last two 10 ms windows differ by 69 mV.
- **Not a compensator issue.** C_z does not change it (68.9 → 69.1 mVp-p).
- **The burst model is a simplification [C].** Real LLC controllers regulate burst with a defined hysteresis on the feedback level, minimum burst packets and soft burst entry. Its parameters are not derived from any datasheet, so this result is **not representative of a real controller**.
- **Possible resolution, deferred and not approved:**
  - a more realistic burst model (FB-voltage hysteresis with a burst repetition limit);
  - or a higher f_max;
  - or a minimum dummy load.

#### Other S3b open items (carried forward)

- GM above 20 kHz is not measured. HF robustness relies on the real opto pole, which the model lacks.
- CTR spread is not simulated (the PC817 model has a fixed CTR).
- Low-line ripple is not simulated: §7.3 predicted 89 mVp-p at 88 VAC with 4.7 nF; with 3.3 nF expect about 65 mVp-p [Calc, scaled by +2.8 dB]. **Update 2026-12-04 (documentation cross-reference only; S3 unchanged):** measured at system level in the S4 cascade with the real 88 VAC PFC bus, 9 A: 27.8 mVp-p [Sim] (doc 11 §6.3).
- The 443 V start-up bus-peak no-load case is not run separately.
- Optional confirmation runs with 3.3 nF: T10 load step and T08 start-up.

**Freeze.** S3b is frozen as of 2026-12-03 with the content above. Further changes need explicit user approval, as for S2.

## 9. S3c protections: requirements review and plan (approved 2026-12-03 as §9.6; results in §10)

### 9.1 Requirements in scope (doc 02 §6, doc 05 §2.4, doc 06 T14–T17, T19)

| Req. | Datasheet [A] / assumption | S3c deliverable | Test |
|---|---|---|---|
| R4 peak load | 15 A / 360 W for 3 s max | No shutdown and no current limiting during the peak window | T14 |
| R19 overload 110–150 % | Works > 3 s, then shuts down, auto-recovery | Timer-based shutdown + auto-restart | T15 |
| R20 overload > 150 % / short | Constant-current limit, auto-recovery within 2 s, may shut down after 2 s | CC limit at about 15–16 A with V_out foldback; shutdown after 2 s; auto-restart | T16a (1.2 Ω), T16b (10 mΩ short) |
| R21 OVP | 29–33 V, shut down, auto-recovery | Independent OVP at about 31 V | T17 |
| R24 DC OK | Contact closed = OK; **threshold not specified [D]** | Behavioural comparator + contact | T19, inside T16/T17 |

**Not in S3c:**
- R22 OTP: logic only, low priority. Proposed deferral to S5.
- R23 input UVP: it needs the AC front end, so it belongs to S4/S5.

### 9.2 Calculated facts that shape the design [Calc]

1. **The tank is sized for the CC point.** §3 (P5) designed the tank to deliver 16 A at 380 V, so CC at 15–16 A needs no change to the frozen S3a/S3b power stage.
2. **A dead short cannot be held by frequency alone.** With the output shorted, L_m is shorted through the transformer, so the tank is L_r + C_r only. At f_max = 200 kHz the reactance is 81.7 − 20.4 = 61 Ω. The fundamental of the ±200 V half-bridge square wave is 255 V peak, which gives about 4.2 A primary peak, about 33 A secondary peak and **about 21 A average output current, above the 16 A limit**. A short therefore drives the controller into its f_max/burst region, and needs the 2 s shutdown and hiccup.
3. **A short applied at the normal operating point (about 101 kHz, near resonance) is limited only by resistance** until the loop reacts. The voltage loop crosses over at about 5.6 kHz, so it reacts in roughly 0.1 ms. **A fast primary-side current limit is therefore needed**, as in commercial LLC controllers [C].

### 9.3 Proposed design decisions (need your approval)

| # | Decision | Proposal | Basis / alternative |
|---|---|---|---|
| D1 | CC limit method | **Secondary current loop**: the existing 3 mΩ shunt (46.5 mV at 15.5 A) feeds a current error amplifier (behavioural op-amp, PI compensated). Its output is diode-OR'ed onto the LT1431 cathode, so above the limit it takes over the opto LED current. **CC setpoint 15.5 A** [C, centre of 15–16 A]. | Gives a true CC curve with V_out foldback (R20). Alternative: primary-only frequency push-up. Simpler, but the CC level is imprecise and depends on bus voltage. |
| D2 | Fast primary current limit | Behavioural comparator on I_Lr: **peak > 5.5 A** sets the frequency floor to f_max for one cycle, then releases with τ ≈ 0.5 ms. | Normal peaks: about 2.4 A at full load (S3a: 1.72 A rms [Sim], sine-equivalent peak [Calc]) and 3.66 A in the initial transient of the S3b smoke run (started from initial conditions) [Sim]. The peak at the 15 A peak load is not yet known. 5.5 A clears these and stays below the IPB65R420CFD pulse rating. To be checked in T14 (it must not trip at 15 A). |
| D3 | Overload timer (R19) | Up-count while **I_out > 11 A** (110 %); reset when I_out < 10.5 A; **shutdown at 3.0 s × TSCALE**. | The datasheet allows the 15 A peak for "3 s max", so the peak window and the timer coincide at 3.0 s. The T14 peak test uses **2.9 s** to avoid a race. Alternative: timer 3.3 s (+10 %) with T14 at a full 3.0 s. |
| D4 | CC timer (R20) | While the CC loop is active (flag from D1), up-count; **shutdown at 2.0 s × TSCALE**. Reset when CC ends. | Datasheet "may cause to shut down if over 2 seconds". |
| D5 | Auto-recovery | After any shutdown (overload, CC, OVP): switching off, output soft-start capacitor discharged, **restart after 1.0 s × TSCALE** with the normal soft starts. A persistent fault gives a hiccup. | The datasheet gives no restart time [D]; 1 s is assumed [C]. |
| D6 | OVP | Independent divider on OUT1 + behavioural comparator, **trip at 31.0 V** [C, band centre 29–33 V]. Same shutdown/restart path as D5. | Must not share the regulation divider (single-fault independence). |
| D7 | DC OK | Behavioural comparator on V_OUT1/V_set: **opens below 90 %, closes above 92 %** [C/D]. Relay = voltage-controlled switch; contact bounce and delay not modelled. | Threshold not in the datasheet. Relative to V_set so that it works across the 24–28 V VR range. |
| D8 | Isolation of the protection signals | CC, OVP and timer flags cross to the primary as **ideal isolated logic** (behavioural), as already done for the 12 V bias. | No second opto model. Stated as a limitation. |
| D9 | Burst logic at short circuit | Keep the S3b burst logic unchanged. In a dead short the demand exceeds f_max, so the converter bursts while the CC timer runs; this behaviour is reported, not hidden. | Changing the burst logic would modify frozen S3b. |
| D10 | Effect on frozen S3b | All additions are inactive in normal operation (diode OR reverse-biased, comparators idle). **One regression run** (full load, 230 VAC bus ripple) must reproduce t08_100_cz33 (V_OUT and ripple within ±1 mV). | Proves S3b is unchanged. |
| D11 | Timer scaling | Development runs at **TSCALE = 0.02** (3 s → 60 ms, 2 s → 40 ms, 1 s → 20 ms), labelled **SCALED TEST**. Final **TSCALE = 1** runs for T15 and T16a only, on this stage bench (stated as stage-level). | Measured cost ≈ 3 s per simulated ms at full load: a 3 s run is about 2.5–3 h, a 2 s run about 2 h. Alternatives: (a) all tests at TSCALE = 1 (about 8–10 h); (b) no TSCALE = 1 runs, compliance by construction (weaker evidence). |

### 9.4 Test plan (sequential runs, one at a time, alternate solver)

| Test | Condition (400 V bus + 230 VAC ripple, unless stated) | Measured | Criterion | Sim time | Est. wall |
|---|---|---|---|---|---|
| Reg | Full load, protections present, inactive | V_OUT, ripple vs S3b | Within ±1 mV of S3b | 50 ms | 3 min |
| T14 | 10 A → 15 A for 2.9 s × TSCALE → 10 A | V_OUT, I_out, flags | No shutdown, no CC, no fast OCP | ≈ 90 ms | 6 min |
| T15 | 10 A → 13 A (130 %) and held | t_shutdown, restart | Shutdown at 3 s × TSCALE, auto-restart | ≈ 200 ms | 12 min |
| T16a | 10 A → 1.2 Ω and held | I_out (CC), V_out foldback, t_shutdown, restart | CC at 15–16 A; shutdown at 2 s × TSCALE; hiccup | ≈ 150 ms | 10 min |
| T16b | 10 A → 10 mΩ short and held | Peak I_Lr, I_out, burst, t_shutdown | Fast OCP limits I_Lr; no runaway; shutdown/hiccup | ≈ 150 ms | 10 min |
| T17 | Opto LED forced open at 1 A and at 10 A | Trip voltage, restart, re-trip; fault removed → normal | Trip 29–33 V; auto-recovery | ≈ 150 ms each | 2 × 10 min |
| T19 | Taken from T16/T17/start-up | DC OK state vs V_OUT | Opens < 90 %, closes > 92 % | — | — |
| **Final** | T15 and T16a at **TSCALE = 1** | t_shutdown | 3.0 s / 2.0 s | 3.2 s / 2.2 s | **≈ 3 h + 2 h** |

**Totals.**
- Scaled set: about 1.2 h of simulation.
- Final TSCALE = 1 runs: about 5 h, best run back to back unattended.
- Each run's start and end are checked against the process list, so only one LTspice batch runs at a time.

**Exit criteria (doc 05 §3).** Each protection trips within its datasheet band, with auto-recovery shown. Results are tagged [Sim], with SCALED TEST rows labelled.

### 9.5 Faster verification strategy (review requested 2026-12-03; supersedes the timing part of D11; nothing run yet)

**What dominates the runtime.**
- The S3b switching benches cost **≈ 3 s per simulated ms at full load and 4–7 s/ms at light load** [measured wall times].
- Logs show 9.0 M solver iterations for 50 ms at 10 A (`S3_T08_t08_100_cz33_*`), i.e. about 180 k iterations per ms. The `.tran` maximum step of 40 ns alone forces 25 k steps per ms (250 per 100 kHz cycle).
- A 3 s run is therefore **≈ 9 000 s of switching**, every cycle identical once the operating point has settled.

#### Alternatives evaluated

| # | Alternative | Sim time | Verifies | Limitation | Replaces the 5 h runs without weakening the evidence? |
|---|---|---|---|---|---|
| A1 | **Behavioural protection logic** (comparators, timers, latch, auto-restart) as one shared subcircuit `S3c_prot.sub`. The power stage, tank, rectifiers, CC/OVP sensing and feedback stay at full switching detail. | No saving by itself | Protection logic in the same form as a controller IC function | The logic is ideal (no comparator offset or delay beyond what is set) [C]. This is already the S3 rule for the controller (behavioural, doc 05 §2.3). | Prerequisite for A2. No change in evidence quality (the timers were always going to be behavioural). |
| A2 | **Split electrical and timing verification.** (a) Short detailed switching runs (20–60 ms) for every fast event: the fault entry, the CC/fast-OCP response, settling into a periodic steady fault state, shutdown initiation, discharge, and restart into the fault. (b) The **same `S3c_prot.sub`** at **TSCALE = 1** on a timing bench, driven by the sense signals measured in (a), for the full 3 s / 2 s / 1 s sequences. | (a) ≈ 15–25 min total; (b) ≈ 1–3 min | (a) R20 CC level, foldback, fast-OCP peak, burst, OVP trip level, DC OK, shutdown and restart electrically. (b) R4 / R19 / R20 / R21 timing at full datasheet length, including hiccup. | The 2–3 s fault interval is not simulated cycle by cycle. **Justification:** the stage bench has no state slower than about 0.1 ms after settling (ideal bus source, no thermal model). (a) shows that the flags reach a constant periodic steady state, after which every further cycle is identical. **Validation link:** one (a) run is repeated on the timing bench at the same scaled TSCALE, and the shutdown instants must agree. | **Yes for S3c.** The 5 h runs would only show the same behavioural integrator counting on a periodic steady state. A2 shows that, plus a cross-validation. Caveat: on the full system (S4/S5) the PFC bus can sag over seconds in overload, so the system-level T15 keeps its own check. |
| A3 | **Simulation settings.** (i) Drop the 40 ns maximum step for S3c runs and rely on the gate sources' `tripdt` edge control. (ii) Start every run from the regulated state (`.ic`, as S3b). (iii) Alternate solver (kept). | Unknown until measured; likely 1.5–3× faster per ms | Same as the runs it applies to | Risk: coarser steps in the tank waveform, so I_Lr peaks and ripple could be wrong. **Must be calibrated before use:** one full-load case at 40 ns and without the cap. Accept only if V_OUT is within ±1 mV, ripple within ±1 mV and I_Lr peak within ±2 %. Otherwise keep 40 ns. | Yes, if the calibration passes. If it fails, A2 still holds the total at about 30–40 min. |
| A4 | **Test consolidation (worst-case selection).** One slow **load-line sweep** run (2.4 Ω → 1.2 Ω ramp, timers held) covers in a single run: the 11 A overload flag threshold, 15 A peak capability (R4 electrical), absence of fast-OCP trips up to CC, CC onset at 15.5 A, and CC regulation with foldback (T16a). 13 A (T15) is electrically a subset of the 15 A point. Separate runs stay only where the physics differ: hard short (T16b), OVP (T17), restart into a short. DC OK (T19) is read from those runs. | Removes 3 runs (≈ 25 min) | T14, T15 (electrical), T16a, T19 | A ramp is not a step. The step response at the CC onset is covered by the hard-short run (the most severe step). OVP runs at one condition only, 1 A (the fastest open-loop rise, so the worst-case overshoot), not also at 10 A. | Yes. Each requirement keeps a direct measurement; only duplicate conditions are dropped. |
| A5 | **Regression of frozen S3b.** (i) Netlist diff: the S3c bench equals `S3b_adopted_reference.net` plus only the added protection lines. (ii) One run of exactly the `t08_100_cz33` case (50 ms, 40 ns), compared with the archived V_OUT, V_OUT1, ripple, f_sw and V_K. This run is also calibration case 1 for A3. | ≈ 2.5 min | Frozen S3b unchanged with protections present and inactive | Loaded full-power case only. The light-load cases are unaffected by an inactive diode-OR and comparators (the netlist diff shows no other change). | Yes. It uses the archived baseline as reference; no long re-runs. |

#### Protection-logic details that the split approach requires (added to D3/D4, for approval)

- **D3a.** Timer inputs must not chatter with the 100 Hz bus ripple, or the timer never completes. Overload flag: I_out > 11 A on a 1 ms-filtered shunt signal. CC flag: the CC amplifier is in control (its OR diode is conducting), which stays asserted through burst gaps in a short. **Timer reset:** only after the flag has been absent continuously for 50 ms × TSCALE [C]. (a) must show the flags staying continuously asserted.
- **D5a.** At TSCALE = 1 the 1 s off-time fully discharges the output (τ = 3470 µF × 24 Ω ≈ 83 ms even at 1 A). Each **restart-into-fault** switching run therefore starts from a discharged output and a reset C_ss, matching the full-length state. A scaled 20 ms off-time would not reproduce this.

#### Recommended plan (A1 + A2 + A3 + A4 + A5)

| Run | Bench | Content | Sim | Est. wall |
|---|---|---|---|---|
| C0 | Switching, 40 ns | A5 regression = A3 calibration case 1 (t08_100_cz33 with protections inactive) | 50 ms | 2.5 min |
| C1 | Switching, no max step | A3 calibration case 2 (same case) → speed and accuracy decision | 50 ms | ≈ 1–2.5 min |
| E1 | Switching | Load-line sweep 2.4 → 1.2 Ω (+ hold), timers held: T14 / T15 electrical, T16a, T19 | ≈ 70 ms | ≈ 4–7 min |
| E2 | Switching | Hard short (10 mΩ) from full load: fast OCP, I_Lr peak, burst, CC flag continuity, shutdown initiation (scaled CC timer), DC OK | ≈ 40 ms | ≈ 3–5 min |
| E3 | Switching | OVP at 1 A, opto LED forced open: trip voltage, overshoot, shutdown, DC OK | ≈ 30 ms | ≈ 3–4 min |
| E4 | Switching | Restart into a persistent short from the discharged state (D5a): re-entry, peak currents, renewed CC flag | ≈ 30 ms | ≈ 2–3 min |
| B1 | Timing (`S3c_prot.sub` only) | Same scaled TSCALE as E2 with E2's measured flags; the shutdown instant must match E2 (validation link) | — | < 1 min |
| B2 | Timing | **TSCALE = 1:** 15 A for 2.9 s (no trip) → 10 A for 1 s (reset) → 13 A held (trip at 3.0 s) → 1 s off → restart → re-trip (hiccup); CC 2.0 s sequence; OVP 1 s restart sequence | ≈ 12 s of logic | ≈ 1–3 min |

**Estimated total for S3c: ≈ 20–30 min of simulation**, against ≈ 1.2 h + 5 h for §9.4. All runs are sequential, with a process check before each batch.

**What is not verified, stated with the results:**
- the 2–3 s fault interval switched cycle by cycle (justified by A2);
- the OVP at 10 A;
- a CC-onset step other than the hard short;
- the system-level overload with the PFC bus, which is S5.

**Policy change requiring approval.** Doc 06 §1a says the final runs use TSCALE = 1 "where runtime allows". This plan meets TSCALE = 1 on the **timing bench**, not on the switching bench. It would be recorded as the S3c interpretation of that rule.

### 9.6 Revised S3c plan after review questions (2026-12-03; APPROVED with D1–D10, D3a, D5a; executed, see §10)

#### Q1: Validity of the timing bench over the full 2–3 s interval

The timing bench is accepted only if all four checks below pass. A failed check means that fault is re-run on the switching bench for a longer interval; it is not waived.

1. **Same logic, byte for byte.** `S3c_prot.sub` is included unchanged by both benches (file hash recorded in the results). Only its sense inputs differ: switching-bench nodes on one side, the replayed waveforms on the other.
2. **Replay of the real waveform, not a constant.** The timing bench is driven by the sense signals recorded in the switching run (I_out shunt signal, CC-amplifier state, V_OUT1, OVP divider), not by idealised flags. The entry transient is replayed as recorded. The last two settled bus-ripple periods (20 ms) are then **repeated periodically** for the rest of the 2–3 s, so the 100 Hz ripple and the burst gaps that could make a flag chatter are present for the whole interval.
3. **Evidence that the recorded window is a true steady state.** Each fault switching run measures two consecutive 10 ms windows after settling. Checks:
   - the means of I_out, V_OUT, f_sw, V_K and the CC-amplifier output must agree within 0.5 %;
   - every timer flag must stay asserted for 100 % of both windows;
   - the minimum margin of each sense signal from its threshold and its release level is reported.
4. **No slower state can change the fault condition later.** All states of the stage bench, with the evidence for each:

| State | Time constant | Why it cannot change the fault condition after the recorded window | Evidence |
|---|---|---|---|
| Output caps, CC/voltage loop, C_z, C_lead | ≤ about 5 ms | Settled in the recorded window | Window agreement (check 3) |
| Soft-start network C_ss–R_ss | 0.33 s (**slowest**) | It acts only through D_ss. During foldback V(SS) is driven below V(REF) and only relaxes toward 0 V, so D_ss stays reverse-biased for the whole fault. | I(D_ss) ≈ 0 and V(SS) < V(REF) − 0.5 V measured over both windows |
| PFC bus | — | Ideal source on this bench (bus droop in overload is an S5 system test) | Stated limitation |
| Thermal | — | Not modelled (no thermal model in the project) | Stated limitation |

**Cross-validation runs:**
- B1a: replay of the **whole** E2 run (constant-current timer active at scaled TSCALE).
- B1b: replay of the whole E1b run (overload timer active at scaled TSCALE).
- Both use the same scaled TSCALE. Shutdown instants and timer states must match the switching bench **within 0.1 ms**.
- B2 then runs at TSCALE = 1.

#### Q2: Load-ramp coverage (E1), with revisions

E1 is now **up and down**: 2.4 Ω → 1.2 Ω over 30 ms, a 10 ms hold, then back to 2.4 Ω over 30 ms. Timers are held, the fast OCP is active, and I_out ramps at about 0.33 A/ms.

| Threshold / behaviour | Direct measurement in E1 |
|---|---|
| Overload flag **11 A** (assert) / 10.5 A (release) | I_out at both flag edges. The 1 ms filter lag at 0.33 A/ms (≈ 0.33 A) is reported, and the comparator threshold is also read on the filtered signal itself. |
| **15 A** peak capability (R4, electrical) | V_OUT at 15 A within 24 V ±1 %, CC flag not asserted, fast OCP not triggered, I_Lr peak and its margin to 5.5 A, f_sw |
| CC onset **15.5 A** and CC release | I_out at CC-flag assert and release, and V_OUT at onset |
| CC regulation and foldback | I_out–V_OUT curve down to 1.2 Ω (expected ≈ 15.5 A at ≈ 18.6 V); I_out flatness within the band 15–16 A |
| DC OK (R24) | Contact state vs V_OUT/V_set at 90 % / 92 % (foldback below 21.6 V occurs at R < 1.39 Ω) |

**What a ramp cannot verify, and where it is covered:**

| Behaviour | Covered by |
|---|---|
| A step into **moderate** overload, where the CC loop alone must catch the current without the fast OCP: current overshoot, voltage dip, settling into CC | **E2, new first stage:** step 2.4 → 1.2 Ω and 15 ms hold (T16a as a step). The hard short alone would not cover this, because the fast OCP acts there. |
| Hard short: fast OCP trip level (5.5 A) and response, I_Lr / I_D peaks, burst, continuity of the CC flag through burst gaps | E2, second stage: 1.2 Ω → 10 mΩ, 20 ms hold, CC timer active (scaled) → shutdown initiation |
| Overload shutdown and its electrical sequence | **E1b (new):** step 10 → 13 A with the overload timer active at scaled TSCALE = 0.01 (30 ms) → shutdown, discharge, DC OK opening |
| Step to 15 A (peak-load entry transient) | E1b's step to 13 A is the same direction and type. The 15 A point itself is in E1. **Not run as a separate step.** |

#### Q3: OVP worst case

- **Earlier justification corrected.** The earlier text in §9.5 chose 1 A as the fastest-rise case. That was wrong. With the opto LED open, both the voltage loop and the CC loop (which acts through the same LED) are lost, and the controller runs at f_min = 55 kHz. The output then rises at dV/dt = (I_charge − I_load)/C_out, where C_out = 3470 µF. I_charge is limited by the tank, and by the fast OCP when it trips. **dV/dt, and so the overshoot past the trip point, is largest at minimum load**, not at 1 A. The overshoot is roughly dV/dt × (detection + one half-cycle of residual rectifier current) plus the tank energy dumped after the gates stop. That tank energy is ≈ ½·L_r·I² ≈ 0.8 mJ, about 7 mV [Calc].
- **A second, different risk exists at full load.** At 400 V / 2.4 Ω / 60 kHz the open-loop S3a sweep reached 36.9 V with I_Lr = 3.45 A rms (`S3a_results.md`, unsettled point). At f_min the tank current may reach the **fast-OCP limit (5.5 A peak) before the output reaches 31 V**. The OCP then limits the output and the OVP might never trip, a possible protection gap.
- **Revised OVP tests:**
  - **E3a, no load** (1 kΩ bleed): worst-case overshoot.
  - **E3b, full load 10 A:** fast-OCP/OVP interaction; it must show whether the OVP trips and at what voltage.
  - Intermediate loads lie between these two bounds: I_charge is about the same, I_load lies between the two.

#### Q4: Timestep calibration on fast fault waveforms

Calibration now includes the most violent fault event. **E2 (step to 1.2 Ω, then hard short) is run twice:** at 40 ns maximum step (reference, also a valid E2 result) and without the step limit.

| Quantity compared (fault window ± 2 ms around each event) | Tolerance |
|---|---|
| I_Lr peak; I_D1/D2 peak; I_out peak after each step | ±2 % |
| Fast-OCP trip instant; CC-flag assert instant; burst start; shutdown instant | ±1 µs (≈ 0.1 switching period) |
| Number of switching cycles between short and fast-OCP trip | Identical |
| V_SW at each MOSFET turn-on (ZVS, V_DS before turn-on) and dead-time interval | ±5 V / ±10 ns |
| V_OUT minimum after each step | ±2 mV |
| Waveform overlay SVG (I_Lr, V_SW, I_out, flags) of both runs over the fault windows | Visual inspection, archived |

Steady-state calibration: C0 (40 ns, also the S3b regression) against C1 (no limit), with V_OUT and ripple within ±1 mV and I_Lr peak within ±2 %.

**Decision rule:**
- If both calibrations pass, the relaxed step is used for E1, E1b, E3a/b and E4.
- If either fails, one further try at a 100 ns maximum step.
- If that also fails, everything stays at 40 ns.

#### Final revised run list and estimate

| Run | Content | Step | Est. wall |
|---|---|---|---|
| C0 | S3b regression = t08_100_cz33 with protections inactive (+ netlist diff) | 40 ns | 2.5 min |
| C1 | Same, relaxed | none | 1–2 min |
| E2-ref | Step to 1.2 Ω (15 ms) → 10 mΩ short (20 ms), CC timer at TSCALE 0.01 → shutdown | 40 ns | 5–7 min |
| E2-cal | Same, relaxed (timestep calibration) | none | 2–4 min |
| E1 | Load ramp up and down: thresholds, 15 A, CC, foldback, DC OK | chosen | 4–8 min |
| E1b | 10 → 13 A step, overload timer at TSCALE 0.01 → shutdown | chosen | 2–4 min |
| E3a / E3b | OVP, opto open, no load / full load | chosen | 2–4 min + 2–3 min |
| E4 | Restart into a persistent short from the discharged state (D5a) | chosen | 2–3 min |
| B1a / B1b | Timing-bench cross-validation against E2 / E1b | — | ≈ 1 min |
| B2 | TSCALE = 1 sequences (peak 2.9 s, overload 3.0 s, CC 2.0 s, restart 1 s, hiccup), driven by the replayed recorded windows | — | 2–3 min |

**Total ≈ 27–40 min if the relaxed step passes; ≈ 45–55 min if everything stays at 40 ns.** All runs are sequential, with a process check before each batch.

**Remaining stated limitations:**
- the 2–3 s fault interval is not switched cycle by cycle (justified by Q1, checks 1–4);
- ideal bus and no thermal model, so the system-level overload with PFC bus droop is S5;
- ideal isolated protection signals (D8);
- behavioural burst logic (O-S3b-1).

## 10. S3c protection results [Sim] (2026-12-04)

Plan §9.6 was approved on 2026-12-03 together with D1–D10, D3a and D5a. All runs were strictly sequential, with a process check before each batch. **S3b stayed frozen**: the netlist diff in check A5 (i) is archived as `Simulation/S3_LLC/S3c/netlist_diff_S3b_ref_vs_C0.txt`. It shows only the four edits listed in `build_S3c.py`:
- gate shutdown term;
- two frequency floors;
- LED fault switch;
- the `.ic` and `.save` lists.

Everything else in the diff is an addition.

Tags: [Sim] = this simulation; [Calc] = hand calculation; [C] = my engineering choice; [D] = datasheet does not specify. **SCALED** marks switching runs whose timers are scaled by TSCALE.

### 10.1 Verdict per requirement

| Req. | Criterion | Result | Evidence | Verdict |
|---|---|---|---|---|
| D10 / A5 | S3b unchanged with protections idle | C0 vs `t08_100_cz33`: V_OUT +0.16 µV, ripple 39.36 vs 39.32 mVp-p (+0.04 mV), f_sw 101.160 vs 101.160 kHz, I_Lr peak 4.809 vs 4.808 A. The netlist diff contains only the planned edits. | C0 [Sim] | **PASS** |
| R4 peak load | 15 A for up to 3 s: no shutdown, no limiting | **Electrical (E1, E1b):** at 15 A V_OUT = 23.97–23.99 V; no CC flag (OR-diode current ≤ 1.9 µA vs 20 µA); no fast OCP; I_Lr peak 3.39 A (margin 2.1 A to 5.5 A). **Timing (B2ovl, TSCALE = 1):** 15 A for 2.9 s, overload timer reached 0.967 of full scale, no trip; reset 50 ms after the flag cleared (D3a). | E1, E1b, B2ovl | **PASS** |
| R19 overload 110–150 % | Shutdown after 3 s, auto-recovery | Overload flag at 11.000 A on / 10.500 A off (1 ms-filtered signal). **Electrical (E1b):** 13 A held at 23.99 V; overload timer 50.0008 ms against 50 ms expected (SCALED 1/60). **Timing (B2ovl):** 13 A → shutdown after **3.0000 s**, off **1.0000 s**, restart, re-trip after 3.0000 s (hiccup period 4.002 s). | E1, E1b, B1b, B2ovl | **PASS** |
| R20 > 150 % / short | CC 15–16 A; shutdown after 2 s; auto-recovery | **1.2 Ω (E2):** CC holds **15.48 A at 18.62 V**. **Hard short (E2):** **15.48 A at 0.20 V**. **Ramp (E1):** CC band 15.41–15.61 A; onset overshoot up to **16.18 A instantaneous** (≈ 15.8 A 1 ms-averaged) for ≈ 1 ms (§10.4). **Timing:** CC timer 50.0007 ms against 50 expected (E2, SCALED 0.025); **2.0000 s** at TSCALE = 1 (B2cc12, B2ccsc); off 1.0000 s; restart into the fault; hiccup 2 s on / 1 s off. | E1, E2, E4, B1a, B2cc12, B2ccsc | **PASS**, with the onset overshoot noted |
| R21 OVP | Trip 29–33 V, shut down, auto-recovery | **No load (E3a):** trip at **31.00 V**, maximum V_OUT1 31.0018 V (+1.8 mV); restart after exactly 1 s × TSCALE. **Timing (B2ovp, TSCALE = 1):** off 1.0000 s, restart, re-trip, hiccup period 1.012 s. **Full load (E3b): OVP is never reached** (see O-S3c-1). | E3a, E3b, B2ovp | **PASS at no load; gap at full load (open issue)** |
| R24 DC OK | Opens < 90 %, closes > 92 % [C/D] | E1: opens at 0.9004, closes at 0.9199 of V_set. Opens in every shutdown (E1b, E2). Stays closed during no-load OVP (E3a), because the output never falls. **Chatters at full-load LED open (E3b).** | E1, E1b, E2, E3a, E3b | **PASS as specified**; chatter noted (O-S3c-2) |

### 10.2 As-built implementation and changes during execution

**Files (`Simulation/S3_LLC/`):**
- `build_S3c.py`: the frozen S3b bench plus the D1, D2, D5 and D6 additions and fault injection.
- `S3c/S3c_prot.sub`: D3–D7 logic, shared byte for byte by both benches. **Final sha256 `0f38cd9c689acd06…`.**
- `run_S3c.py`: the switching runs.
- `analyze_S3c.py`: post-processing.
- `timing_S3c.py`: timing bench B1 and B2.
- `S3c/analysis_S3c.json`, `S3c/run_state_S3c.json`, `S3c/timing_S3c.json`: results.

**Final as-built protection parameters** (the values in `build_S3c.py` and in `S3c_prot.sub` sha256 `0f38cd9c…`):

| Function | Implementation | Values | Basis |
|---|---|---|---|
| D1 CC loop (secondary) | 3 mΩ shunt → R_in 10 kΩ → PI integrator (R_f 390 kΩ + C_f 390 pF) on a behavioural op-amp; diode-OR (1N4148) from the LT1431 cathode to the amplifier output | Reference 46.5 mV (15.5 A). Op-amp gm 1 mS, 100 MΩ, 160 pF (A0 1e5, GBW ≈ 1 MHz). Output clamped 0.2 V … **V(K) + 0.3 V** (F1). | §9.3 D1 [C] |
| D2 fast OCP (primary) | \|I_Lr\| > 5.5 A → frequency floor f = 55 + 145·V(OCH) kHz | OCH charges in ≈ 0.1 µs, decays with τ = 0.5 ms | §9.3 D2 [C] |
| D3 overload flag and timer | 1 ms-RC-filtered I_out; comparator 11 A on / 10.5 A off | Timer 3 s × TSCALE | §9.3 D3 |
| D4 CC flag and timer | OR-diode current > 20 µA **for 100 µs** sets the flag (F2); < 10 µA clears it | Timer 2 s × TSCALE | §9.3 D4; F2 approved 2026-12-04 |
| D3a holds | Flag stretched: linear decay over TRST once the flag clears; timers reset only after the hold expires | **TRST = 50 ms, fixed** (not scaled) | §9.5 D3a |
| D5 shutdown and restart | Latch from either timer or from OVP. Gates off; primary soft-start node PSS → 1 (decays with τ = 5 ms after restart); C_ss reset switch 100 Ω | Off-time 1 s × TSCALE | §9.3 D5 [C/D] |
| D6 OVP | Separate divider 114 kΩ / 10 kΩ on V_OUT1; comparator 2.5 V | Trip 31.0 V | §9.3 D6 [C] |
| D7 DC OK | V_OUT1 / V_set comparator; ideal contact | Opens < 0.90, closes > 0.92 | §9.3 D7 [C/D] |
| D8 isolation | Protection signals cross as ideal logic | — | §9.3 D8 (limitation) |

**Implementation note: D3a hold time.** TRST is a fixed **50 ms**, not 50 ms × TSCALE. The anti-chatter hold must bridge 100 Hz ripple gaps, which do not scale. At TSCALE = 1 this is exactly D3a. In SCALED runs the hold is long compared with the scaled timers (this mattered in F2).

**Finding F1 (CC amplifier clamp wind-up), fixed.**
- **Defect:** in the first build the CC amplifier's upper clamp was a fixed 9 V, below the LT1431 cathode level during start-up and faults.
- **Effects in the first-version runs [Sim]:**
  - (a) Integrator wind-up: on the E1 ramp, CC took over late, at **16.40 A filtered / 16.73 A instantaneous** (30.3 ms).
  - (b) A **false CC flag** whenever V_OUT was below regulation. It falsely shut down E3b at 25.4 ms and set a flag after shutdown in E1b.
- **Fix:** the clamp now tracks the cathode, `Bcch VCH SGND V=V(K,SGND)+0.3`, and the initial condition V(OPI) = 9 was removed. This implements approved D1 and changes no decision.
- **Re-runs:** C0, E1, E1b, E2, E3a (extended to 35 ms to show the restart), E3b and E4.
- **First-version evidence:** kept in `S3c/v1_clamp9V/` (raw files, netlists, logs, analysis).

**Finding F2 (transient false CC flag), fixed with option A (approved 2026-12-04).**
- **Defect:** after F1, the LT1431 cathode still jumps by 1–2 V within microseconds at start-up, at the LED-open fault and at shutdown. The behavioural CC amplifier slews at only about 0.3 V/µs. The OR diode therefore conducted for **4–10 µs** each time (up to 155 µA), and the fixed 50 ms hold stretched each pulse.
- **Effect in SCALED runs:** the CC timer ran from t ≈ 0. E2 shut down at 50.0 ms and E3b at 20.0 ms; both are artefacts.
- **Fix:** the CC flag now sets only after the OR-diode current has stayed **above 20 µA for 100 µs** (10 switching cycles). Release is unchanged (< 10 µA).
- **Re-runs:** E2 and E3b.
- **F1-only evidence:** `S3c/v2_F1/`.

**First F2 implementation stalled the solver (failed run, reported).**
- **Defect:** the 100 µs qualifier ramp had a hard on/off cap at 1.2 V. Together with its 1 GΩ leak, the cap chattered.
- **Effect:** E2 stopped advancing at t = 6.968 ms. LTspice logged 103,616 "tolerance relaxed" warnings and hit the **7200 s** runner timeout. E3b had not started.
- **Fix:** the cap is now smooth: the full rate up to 1.1 V, then an exponential approach to 1.2 V (τ 10 µs). The 100 µs qualification time is unchanged.
- **Runner timeout:** lowered to **2400 s** (about 4.5× the longest normal case).
- **Evidence:** log `S3c_e2_ref_FAILED_20261204-0320`; raw file, netlist and the stalled subcircuit in `S3c/v3_F2cap_stall/`.

**Effect of F2 on runs not re-run.**
- C0, E1, E1b, E3a and E4 used the pre-F2 subcircuit (sha256 `8baa12c1…`). Only their CC-flag *timing* differs, and in none of them does the CC flag drive anything electrical:
  - C0: no fault;
  - E1: timers held;
  - E1b: shutdown by the overload timer;
  - E3a: shutdown by OVP;
  - E4: no shutdown within the run.
- Their final-subcircuit CC flag was therefore obtained exactly by replaying their recorded sense signals on the timing bench (**B1c** = E1, **B1d** = E4).
- E1b's replay (B1b) also used the final subcircuit.

### 10.3 Runs and runtimes (all, including failures)

**Switching bench (maximum step 40 ns, alternate solver):**

| Run | Version | Wall | Result |
|---|---|---|---|
| C0 (first attempt) | v1 | — | LTspice parse error (`max()` with three arguments). The log was deleted before archiving, **a rule breach, reported**. The runner now archives failed logs. |
| E2 / E4 (first attempts) | v1 | — | Name clash Bgl/BGL; PWL not monotonic for a short at t = 0. Logs `S3c_e2_ref_FAILED_20261203-2344`, `S3c_e4_rst_FAILED_20261204-0013`. |
| C0, C1, E2, E1, E1b, E3a, E3b, E4 | v1 (9 V clamp) | 301, 568, 739, 384, 228, 164, 135, 451 s | Superseded by F1; kept as evidence. |
| C0, E2, E1, E1b, E3a, E3b, E4 | F1 | 203, 527, 406, 274, 324, 157, 539 s | E2 and E3b shutdowns invalid (F2); the others are final. |
| E2 | F2 (hard cap) | 7200 s (timeout) | Solver stall, see §10.2. |
| **E2, E3b** | **F2 final** | **694, 281 s** | Final. E2 logged one "tolerance relaxed" warning, at 35.56 ms in the short. |

**Timing bench (TSCALE as stated):**

| Run | Wall | Result |
|---|---|---|
| B1a, B1b | 7, 6 s | Final. |
| B2ovl (first attempt) | — | LTspice rejected `REPEAT FOREVER` data whose last value differs from its first. Fixed: each window now ends on its first sample at exactly 20 ms. Log `S3c_timing_B2ovl_FAILED_20261204-0341`. |
| B2ovl, B2cc12, B2ccsc | 417, 317, 287 s | Final. |
| B2ovp (three attempts) | 10, 6, 6 s | (1) Error: helper nodes floating, log `…B2ovp_FAILED_20261204-0403`. (2) No trip, log `…B2ovp_NOTRIP_20261204-0408` (§10.5). (3) An unintended identical repeat of (2), after one of my patch scripts failed. |
| **B2ovp (final)** | **7 s** | Final. |
| B1c, B1d | 9, 4 s | Final. |

**Other notes:**
- **Event extraction:** my event extractor missed edges that landed exactly on 0.5 V. It now uses a half-open crossing test, and events were re-extracted from the existing raw files without re-simulation.
- **Warnings:** every S3c switching and timing run has five floating-node warnings (HOL, HCC, TOL, TCC, TRS). These are current-source integrator nodes whose operating point comes from `.ic`; they are expected and harmless. The new qualifier node CQ has a 1 GΩ DC path and adds none.
- **Total wall time:** 14,650 s ≈ **4.1 h**:
  - 2.0 h was the stalled run;
  - about 1.0 h the superseded v1 runs and the F1 E2/E3b runs;
  - the final evidence set took about **1.2 h** (C0, E1, E1b, E3a and E4 from F1; C1 from v1; final E2 and E3b; final timing runs), against the 45–55 min estimate in §9.6. The excess comes from the 40 ns step on every case and from E2/E4 (≈ 9–12 min each).

### 10.4 Electrical results (switching bench)

**Timestep calibration (Q4).**
- C1 (no maximum step) vs C0 (40 ns):
  - ripple 40.64 vs 39.36 mVp-p (**+1.28 mV, tolerance ±1 mV: FAIL**);
  - f_sw −1.44 %;
  - I_Lr peak +1.8 %;
  - C1 was also slower (568 vs 301 s).
- **Decision (user instruction):** everything stays at 40 ns. E2-cal and the 100 ns retry in §9.6 were not run; a relaxed step had already failed and was slower.

**E1, load ramp 2.4 → 1.2 → 2.4 Ω, timers held.**

| Item | Value [Sim] |
|---|---|
| Overload flag on | 14.04 ms: filtered 11.0004 A, instantaneous 11.32 A (filter lag 0.32 A) |
| Overload flag off | 79.46 ms at 10.4996 A filtered |
| At 15 A | V_OUT 23.968 V, f_sw 95.0 kHz, I_Lr peak 3.33 A, no fast OCP, no CC flag |
| CC OR diode first conducts | 27.49 ms at 15.45 A filtered |
| Qualified CC flag (B1c, final subcircuit) | **set once** at 28.57 ms (15.81 A filtered, 16.15 A instantaneous), **cleared once** at 64.56 ms (15.29 A filtered) |
| Without the qualifier (F1 subcircuit) | 768 flag edges during onset and release |
| Maximum instantaneous I_out | **16.18 A at 28.68 ms**: CC onset overshoot during the ramp, about 0.2 A above the 15–16 A band for about 1 ms; 1 ms-averaged it stays ≤ 15.8 A |
| CC hold at 1.2 Ω | 15.48 A (15.41–15.61 A) at 18.62 V |
| Foldback | 15.4–15.7 A from 22.6 V down to 18.6 V |
| DC OK | Opens at V_OUT1/V_set = 0.9004 (32.08 ms); closes at 0.9199 (59.33 ms) |

**E1b, 10 → 13 A (5 ms) → 15 A (30 ms); overload timer SCALED 1/60.**
- Overload flag at 5.45 ms; shutdown at 55.45 ms, so **timer 50.0008 ms** against 50 ms expected.
- Steady state, two 10 ms windows each:
  - 13 A: 23.992 V; window agreement 1e-5 %.
  - 15 A: 23.988 V; window agreement 4e-7 %.
- Voltage dip after each step: 23.867 V (13 A) and 23.934 V (15 A).
- No CC flag (OR-diode current ≤ 1.9 µA) and no fast OCP.
- DC OK opens 0.58 ms after shutdown.

**E2, 1.2 Ω step (5 ms) → 10 mΩ short (30 ms); CC timer SCALED 0.025.**
- **Step into CC (no fast OCP):**
  - I_Lr peak 5.01 A (below 5.5 A);
  - I_out peak 19.9 A;
  - V_OUT minimum 17.60 V;
  - CC flag 184 µs after the step (including the 100 µs qualifier);
  - DC OK opens at 5.60 ms.
  - ZVS kept: V_DS at turn-on ≤ 0.63 V; dead time 239–243 ns.
- **CC at 1.2 Ω:** 15.48 A at 18.62 V, f_sw 142.1 kHz. Both windows agree within 0.023 %. CC flag and overload flag 100 %. Minimum OR-diode current 1.21 mA.
- **Short:**
  - fast OCP from the first cycle after the short;
  - I_Lr peak 9.33 A;
  - rectifier diode peak 74.5 A;
  - burst from 30.0 ms.
  - **Output-capacitor discharge peak through the ideal 10 mΩ switch: 823 A (F1 run) and 1056 A (final run).** This peak lasts nanoseconds and depends on where the time steps land, so it is not a meaningful design value; it reflects the ideal short and the capacitor ESR model.
- **Short steady state:** **15.48 A at 0.200 V**, f_sw 198.3 kHz, burst 31 % of the time. Windows agree within 0.09 %. CC flag 100 %; minimum OR-diode current 1.48 mA.
- **Hard switching after burst gaps in the short (finding, carried forward):** V_DS at turn-on up to **258 V (low side) and 209 V (high side)**; mean dead time 817 ns, because the tank current is too low to commutate after a gap. The S3b burst logic is frozen (D9).
- **Shutdown:** 55.18 ms, **CC timer 50.0007 ms** against 50 expected.

**E3a, OVP at no load (1 kΩ bleed), opto LED opened at 5 ms; SCALED 0.01.**
- Fast OCP active 34 % of the time during the rise; I_Lr peak 7.46 A, because the fast OCP is a frequency floor, not a cycle-by-cycle cut-off.
- **Trip:** 17.03 ms, 12.03 ms after the fault; maximum V_OUT1 **31.0018 V**.
- **Restart:** 27.03 ms, exactly 1 s × TSCALE after the trip.
- The output had only fallen to 30.77 V (no load). No re-trip within the remaining 8 ms; the re-trip is shown at TSCALE = 1 in B2ovp.
- DC OK stays closed: V_OUT1 never falls below 90 %.

**E3b, OVP at full load, opto LED opened at 5 ms.**
- **The output never rises.** The fast OCP (active ≈ 70 % of the time, I_Lr peak 7.28 A) limits the converter.
- From 6 ms to 30 ms V_OUT1 stays at **20.8–21.6 V** (2 ms means) with I_out 8.7–9.0 A and f_sw ≈ 142–148 kHz.
- No overload flag (I_out < 11 A), no CC flag, and OVP is far away. **Nothing shuts the unit down: a permanent degraded state in this model (O-S3c-1).**
- DC OK opens at 6.80 ms but closes briefly on ripple peaks above 22.08 V (O-S3c-2).

**E4, restart into a persistent short from the discharged state (D5a); SCALED 0.025.**
- I_Lr peak 9.52 A; peak output current 23.4 A.
- Fast OCP from 4.5 µs and active 99.6 % of the time; burst 29 % of the time.
- CC holds 15.48 A from 10 to 30 ms; V_OUT maximum 0.30 V.
- Qualified CC flag at **0.24 ms** (B1d); CC timer running. No shutdown within 30 ms; the timer is 50 ms SCALED.

### 10.5 Timing bench

**Q1 check 1 (same logic).** Every timing run uses `S3c_prot.sub` sha256 `0f38cd9c…`, recorded in `timing_S3c.json`.

**Q1 check 2 (replay).** B1 replays the whole recorded run on a 0.5 µs grid. B2 repeats the settled 20 ms windows with `PWL REPEAT FOREVER`, each window closed on its first sample.

| Run | Purpose | Result [Sim] |
|---|---|---|
| **B1a** (E2, TSCALE 0.025) | Cross-validation of the CC timer | Shutdown 55.163 ms vs 55.185 ms on the switching bench: **Δ = −21 µs** (criterion 0.1 ms). The CC flag sets 21 µs earlier because the 0.5 µs replay grid shifts the 20 µA crossing. **PASS** |
| **B1b** (E1b, TSCALE 1/60) | Cross-validation of the overload timer | Shutdown 55.4474 vs 55.4474 ms: **Δ < 1 µs**. **PASS**. The final subcircuit also sets the CC flag 157 µs after shutdown, while the output collapses. Harmless, because timers and holds are cleared during shutdown; noted. |
| **B1c** (E1) | Final-subcircuit CC flag on the ramp | One set (28.57 ms) and one clear (64.56 ms); the overload-flag and DC OK edges match E1 (§10.4). |
| **B1d** (E4) | Final-subcircuit CC flag on restart into a short | CC flag at 0.24 ms; overload flag at 0.73 ms. |
| **B2ovl** (TSCALE 1) | R4 then R19, hiccup | 10 A → 15 A at 0.5 s: flag on 0.5002 s; timer at half scale at 2.0002 s (1.5 s, as designed). 15 A ends at 3.4 s (2.9 s): **no shutdown**. Flag off 3.4023 s, hold expired 3.4273 s, timer reset 3.4522 s (D3a). 13 A from 4.4 s: flag 4.4004 s → **shutdown 7.4004 s (3.0000 s)** → off **1.0000 s** → restart 8.4004 s → flag 8.4023 s (1 ms filter from zero) → **re-trip 11.4023 s (3.0000 s)**. Hiccup period 4.002 s. |
| **B2cc12** (TSCALE 1) | R20 at 1.2 Ω, hiccup | CC flag 0.5001 s → **shutdown 2.5001 s (2.0000 s)** → off **1.0000 s** → restart 3.5001 s → CC flag 3.5002 s → shutdown 5.5002 s (2.0000 s) → restart 6.5002 s. The overload timer also runs but its 3 s is never reached. Hiccup 2 s on / 1 s off. |
| **B2ccsc** (TSCALE 1) | R20 at the 10 mΩ short | Identical timing to B2cc12: 2.0000 s on, 1.0000 s off. |
| **B2ovp** (TSCALE 1) | R21 auto-recovery | The recorded E3a rise is replayed to the 2.5 V crossing, then continued for 5 ms at its last-2 ms mean slope, 0.0317 V/ms at the divider [Calc]. The switching run shut down there, so the rise beyond it is not recorded. Without this extension the replay touched 2.5002 V for about 7 µs and did not latch (attempt 2). **Trip** 12.26 ms after the fault (switching bench 12.03 ms; Δ +0.23 ms from the extension) → off **1.0000 s** → restart → re-trip after 12.26 ms. Hiccup period 1.012 s. During the off-time the output decays with τ = 3.47 s [Calc] to about 23.2 V (0.97 V_set), so **DC OK stays closed** through the whole OVP hiccup at no load. |

**Q1 check 3 (true steady state).**
- **Two-window agreement:**
  - E2 1.2 Ω ≤ 0.023 %;
  - E2 short ≤ 0.09 % (V_K, CC-amplifier output);
  - E1b 13 A and 15 A ≤ 0.003 %.
  - Criterion 0.5 %: **PASS**.
- **Flags 100 % asserted in both windows:**
  - E2 1.2 Ω and short: CC and overload flags;
  - E1b: overload flag.
- **Margins:**
  - minimum OR-diode current 1.21 mA (1.2 Ω) and 1.48 mA (short), against the 10 µA release;
  - minimum I_out at 13 A was 12.96 A, against the 10.5 A release.

**Q1 check 4 (no slower state).**
- V(SS) − V(REF) ≤ −6.8 V (1.2 Ω) and ≤ −21.5 V (short) in both windows.
- I(D_ss) ≤ 3.7 µA, the same order as the unfaulted regression C0 (5.2 µA), so D_ss is reverse-biased and does not conduct.
- **PASS.**

**B2 replay simplifications (stated):**
- On restart, the sense inputs switch instantly to the recorded fault window; the restart soft start is in E4.
- DC OK input = 1 when switching, so the closing of DC OK at restart in B2ovl, B2cc12 and B2ccsc is a replay artefact. The switching runs show DC OK electrically.
- In B2ovp the rise restarts from 24 V, not from the decayed level.
- None of these affects the timer and latch durations, which are what B2 verifies.

### 10.6 Open issues and remaining limitations

| ID | Issue | Impact | Proposed handling |
|---|---|---|---|
| **O-S3c-1** | **Opto-LED open at full load: the output settles at about 21 V with no protection acting.** The fast OCP (a frequency floor) limits the converter before 31 V. I_out ≈ 8.8 A is below the 11 A overload flag, and CC is not active. | Permanent degraded output (−12 %) after a single feedback fault. Real controllers usually time out a sustained OCP or f_max condition [C]; the datasheet says nothing [D]. | Decision needed (§10.7). Options: (a) accept and document; (b) add an "OCP active > t" timer into the same shutdown/restart path; (c) add an undervoltage-with-fault timer from DC OK. |
| **O-S3c-2** | DC OK chatters when the output sits near 22 V with 100 Hz ripple (E3b). The 0.90/0.92 hysteresis is 0.48 V against about 1 V of ripple there. | Contact bounce in a fault state only. | Add about 10 ms of delay or a filter to DC OK, or wider hysteresis [C]. Low priority. |
| **O-S3c-3** | Hard switching after burst gaps in a short (V_DS at turn-on up to 258 V, E2). | Switching loss and stress during a short lasting up to 2 s. The device is not damaged in the model; the stress is not quantified. | Belongs to the frozen S3b burst logic (D9, O-S3b-1). Revisit if burst mode is reworked; otherwise report. |
| **O-S3c-4** | CC onset overshoot on a slow ramp: 16.18 A instantaneous (≈ 15.8 A averaged) for about 1 ms before CC settles at 15.48 A. | About 1 % above the 15–16 A band, instantaneous only. | Accept and report, or tune the CC PI (Rf/Cf). That would be a design change; not done. |
| O-S3c-5 | Fast-OCP peaks exceed its 5.5 A threshold: 7.3–9.5 A in E2, E3 and E4. It is a frequency floor with τ 0.5 ms, not a cycle-by-cycle cut-off. | Peaks remain within the MOSFET pulse rating used in §9.3 D2 [C]. | Stated. |

**Remaining limitations (unchanged from §9.6, confirmed):**
- the 2–3 s fault interval is not switched cycle by cycle (justified by Q1 checks 1–4, which pass);
- ideal bus and no thermal model, so system-level overload with PFC bus droop is S5;
- ideal isolated protection signals (D8);
- behavioural burst logic (O-S3b-1);
- logic and comparators are ideal (no offsets);
- OTP and input UVP are deferred (S5 and S4/S5).
- The 100 µs CC-flag qualifier (F2) and the fixed 50 ms hold (D3a) are my choices [C], not datasheet values [D].

### 10.7 Status

**User decision, 2026-12-04: no further protection features and no further changes to the protection design at this stage. S3c is CLOSED (frozen) with the implementation in §10.2.**
- O-S3c-1 to O-S3c-5 stay open as **documented limitations**. No fix was made for any of them, including the options listed for O-S3c-1.
- All results and evidence files are preserved as listed in §10.2–10.3:
  - `S3c/` (final runs);
  - `S3c/v1_clamp9V/`, `S3c/v2_F1/`, `S3c/v3_F2cap_stall/` (superseded and failed runs);
  - `Results/Logs/S3c_*`.

**Summary at closure:**
- R4, R19 and R20 pass on both benches. R20 has the noted onset overshoot (O-S3c-4).
- R21 passes at no load and **has a gap at full load (O-S3c-1)**.
- R24 passes as specified, with chatter in one fault state.

Both earlier open decisions are settled by the user decision above:
- O-S3c-1 to O-S3c-5 are carried as documented limitations, with no rework;
- S3c is frozen at this stage.

The project-level next step is in `Documentation/11_Project_Status_and_Next_Step.md`.
