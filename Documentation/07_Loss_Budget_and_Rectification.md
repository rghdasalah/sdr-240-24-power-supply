# 07 — Loss Budget and Output-Rectifier Decision (Schottky vs synchronous)

> §1–5: every number is a **[Calc] pre-simulation hand estimate**, kept unchanged for comparison. Measured [Sim] values are added stage by stage: **§6 front end + PFC (S2, 2026-12-03)**.
> Operating point: 230 VAC / 50 Hz, 24 V / 10 A (240 W), 25 °C (datasheet Note 1).

## 1. Inputs used

| Quantity | Value | Source |
|---|---|---|
| I_in,rms | ≈ 1.18 A | P_in/(V·PF), doc 02 §5.2 |
| Rectified average input current | ≈ 0.9·I_rms ≈ 1.06 A | Sinusoidal current |
| PFC switch RMS current | I_in,rms·√(1 − 8√2·V_in/(3π·V_o)) = 1.18·√(1 − 0.69) ≈ **0.66 A** | Standard CCM boost expression |
| Boost-diode average current | P_o,PFC/V_o ≈ 249/400 ≈ **0.62 A** | |
| LLC reflected load current (primary, RMS) | π·I_o/(2√2·n) = π·10/(2√2·8) ≈ **1.39 A** | FHA, n = 8 |
| LLC magnetising peak current | n·(V_o + V_F)/(4·L_m·f_r) ≈ 8·24.5/(4·600 µH·100 kHz) ≈ **0.82 A** | L_m ≈ 600 µH preliminary |
| LLC primary RMS | √(1.39² + (0.82/√3)²) ≈ **1.47 A** | |
| Secondary RMS per half-winding | (π/2·I_o)/2 = **7.85 A** (half-sine, 15.7 A peak) | |

## 2. Loss estimate per block

| Block | Element | Basis | Estimate |
|---|---|---|---|
| **Front end** | EMI choke DCR (2 × 0.15 Ω) | 1.18² × 0.3 | 0.4 W |
| | Bridge (2 diodes conducting, V_F ≈ 0.9 V) | 2 × 0.9 × 1.06 | 1.9 W |
| | NTC, hot (≈ 0.25 Ω) [C] | 1.18² × 0.25 | 0.35 W |
| | **Subtotal** | | **≈ 2.7 W** |
| **PFC (100 kHz)** | MOSFET conduction (R6020PNJ, R_ds,hot ≈ 0.38 Ω) | 0.66² × 0.38 | 0.2 W |
| | MOSFET switching (hard turn-on/off + C_oss) | ½·V·I·(t_r + t_f)·f + ½·C_oss,er·V²·f | ≈ 1.5 W |
| | Boost-diode conduction (Si ultrafast RFUH10TF6S, V_F ≈ 1.3 V) | 0.62 × 1.3 | 0.8 W |
| | Boost-diode reverse recovery (Q_rr ≈ T_t·I_F ≈ 40 nC) | Q_rr·V_o·f_sw | ≈ 1.7 W |
| | Inductor copper + core | Typical for ~700 µH powder/ferrite | ≈ 1.0 W |
| | Current sense + bulk-capacitor ESR | 1.18²·0.1 + 0.5²·0.3 | 0.2 W |
| | **Subtotal** | | **≈ 5.4 W** |
| **LLC primary** | 2 × MOSFET conduction (R6020PNJ, hot) | 2 × (1.47/√2)² × 0.38 | 0.8 W |
| | Turn-off (ZVS turn-on ≈ 0; turn-off at I_m,pk) | ½·400·0.82·20 ns·100 kHz per switch, reduced by C_oss snubbing | ≈ 0.3 W |
| | Resonant inductor + capacitor | Winding resistance, film-cap ESR | ≈ 0.35 W |
| **Transformer** | Copper (primary + 2 secondary halves) | 1.47²·0.25 + 2·7.85²·3 mΩ | ≈ 0.9 W |
| | Core (ferrite at 100 kHz) | Typical for an ~ETD34-class core at this flux swing [C] | ≈ 1.3 W |
| **Secondary** | **Rectifier, Schottky** (RB238NS100 / MBR20100CT, 100 V) | Numerical integration of the half-sine current with the **LTspice model I–V curves** | **6.0 – 6.2 W** (25 °C) |
| | *Rectifier, SR alternative* (2 × BSC082N10LS, R_ds = 8.2 mΩ nom. / 12 mΩ hot) | Same integration with i²R, plus ≈ 0.4 W for body-diode dead-time conduction and gate drive | *1.4 – 1.9 W* |
| | Output capacitors (ripple ≈ √(11.1² − 10²) ≈ 4.8 A RMS, 10 mΩ bank) + π-filter DCR | | ≈ 0.45 W |
| | Output current sense (OCP) | ≈ 3 mΩ | ≈ 0.3 W |
| **Housekeeping** | Controllers, gate drive, TL431/opto, DC OK relay coil, aux supply loss | [C] | ≈ 1.0 W |

## 3. Totals and efficiency forecast

| Configuration | Total loss | P_in | Efficiency forecast |
|---|---|---|---|
| **Schottky rectification** | ≈ 19.6 W | ≈ 259.6 W | **≈ 92.4 %** (plausible range 91.4 – 93.5 %, assuming ±3 W uncertainty) |
| **Synchronous rectification** | ≈ 15.4 W | ≈ 255.4 W | **≈ 94.0 %** (plausible range 92.9 – 95.0 %) |
| Datasheet | 15.3 W | 255.3 W | 94 % typ. |

At 115 VAC the input current roughly doubles, so front-end and PFC conduction losses rise by about ×2–4. The expected efficiency is about 1–2 points lower. The datasheet's 94 % applies only at 230 VAC (Note 1).

## 4. Engineering conclusion

1. **The output rectifier is the largest single loss: ≈ 6 W, about 2.4 % of input power with Schottky diodes.** The reason is fundamental: at 24 V output, a ≈ 0.55–0.6 V diode drop is ≈ 2.4 % of the output voltage. It cannot be designed away by choosing a different Schottky. A 60 V part would have a lower V_F, but the centre-tapped reverse voltage is 2·(V_o + V_F) ≈ 57 V at 28 V output and ≈ 66 V at the upper OVP limit (33 V). **100 V devices are therefore required.**
2. **With Schottky rectification, a realistic forecast is ≈ 92.4 %**, about 1.6 points below the 94 % typical figure. Reaching 94 % with Schottky diodes would require assuming optimistic core, switching and recovery losses. **I will not do that.**
3. **Synchronous rectification brings the forecast to ≈ 94 %.** This suggests that a real 94 % unit very likely uses SR or a similarly low-loss rectifier [C]. That is an inference only; there is no manufacturer confirmation.
4. **Decision (per your instruction):** start with **Schottky rectification** (S3b/S3c) because it is simpler, robust and easy to explain. Then add **SR as stage S3d** (behavioural SR gate control: V_ds sensing, turn-on/turn-off thresholds, as in commercial SR controllers) and report **both** measured efficiencies. If the measured Schottky efficiency is unexpectedly close to 94 %, the loss model will be audited before any claim is made, because the simulation omits some real losses (see §5).

## 5. Simulation loss-model caveats (to be stated next to every efficiency result)

| Loss | Represented in LTspice? |
|---|---|
| Semiconductor conduction, switching, C_oss, reverse recovery | Yes (device models). Accuracy depends on the vendor model. |
| Winding copper loss (DC) | Yes (series R). **AC resistance (skin/proximity effect) is not modelled.** |
| **Ferrite core loss** | **No.** Approximated by an equivalent parallel resistor sized from the estimate above, clearly labelled. |
| Capacitor ESR | Yes (R_ser) |
| Controller, auxiliary supply, relay coil | No. Added as an explicit fixed load or post-calculated loss, labelled. |
| PCB trace resistance, connector/terminal losses | No (≈ 0.2–0.5 W in reality). Stated as an omission. |
| Temperature effects (R_ds rises with T, V_F falls with T) | Partially. Simulations run at 25 °C device temperature. |

## 6. Stage S2 measured losses [Sim] vs the [Calc] budget (front end + PFC, 230 VAC / 50 Hz)

**Source.** All values come from `Results/Tables/S2_results.md` (T01 case 2, log `S2_T01_Steady_c2_20261203-1031.log`).

**Operating point.** The simulated load is 250 W of DC-DC input power. That is slightly more than the 249 W assumed in §1, so the currents are about 0.4 % higher. The [Calc] column is kept unchanged so the two can be compared.

| Element | [Calc] (§2) | [Sim] T01 230 V | Comment |
|---|---|---|---|
| EMI / CM choke | 0.4 | 0.38 | Agrees |
| Bridge | 1.9 | 1.74 | Agrees |
| **NTC, hot** | **0.35** | **1.16** | **The [Calc] value was wrong.** It assumed 0.25 Ω hot. In T01 the NTC is at its thermal equilibrium of 85 °C (`ntc_steady_state.py`, doc 08 §8.3), giving P/I² ≈ 0.92 Ω at 230 V. At 115 V the loss is 2.12 W. |
| MOSFET (conduction + switching) and boost diode (conduction + recovery) | 0.2 + 1.5 + 0.8 + 1.7 = 4.2 | 2.09 (Q1 + D_boost + D_bypass) | The [Calc] value was conservative: Q_rr ≈ 40 nC was assumed, and the model's recovery charge is smaller. **But** the MOSFET model is at 27 °C (no hot R_ds(on)), so the [Sim] value is optimistic. Only the sum is robust (doc 09 §5). |
| Boost inductor | ≈ 1.0 | 0.64 | Rser 0.1 Ω plus the core-loss R_par (an estimate, labelled [C] in doc 09 §2) |
| Sense resistor + bulk ESR | 0.2 | 0.36 | The bulk-capacitor RMS current is 0.86 A, against 0.5 A assumed |
| Bus divider, X-cap discharge, C_in | — | 0.21 | Not in the [Calc] budget |
| **Front end + PFC total** | **≈ 8.1** | **6.58** (real losses, energy balance closes within 0.05 W) | The [Sim] total is lower, but it contains no thermal effects |

**Consequences for the system forecast (§3):**
- The front-end + PFC efficiency is **0.974** at 230 V [Sim], against about 0.968 implied by §2.
- For the 94 % system target, the DC-DC stage must reach about 0.94/0.974 ≈ **96.5 %**. The §3 forecasts are otherwise unchanged until S3 replaces the LLC and rectifier estimates.
- At 115 VAC the front end + PFC loses **14.9 W** (η = 0.944). At 88 VAC with 225 W of DC-DC input power it loses **19.1 W** (η = 0.922). These figures are consistent with the §3 statement that low-line efficiency is 1–2 points lower.
