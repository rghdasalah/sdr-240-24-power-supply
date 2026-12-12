# 02 — Datasheet Analysis (SDR-240-24)

Source: `Datasheet/SDR-240-SPEC.pdf`, file name "SDR-240-SPEC 2025-02-17". Every value in §1–§4 is **[A] confirmed** from that document unless it is marked otherwise. The datasheet covers SDR-240-24 and SDR-240-48; only the **-24** column is used here.

Datasheet Note 1: *"All parameters NOT specially mentioned are measured at 230VAC input, rated load and 25 °C of ambient temperature."* Every simulation default must therefore be **230 VAC, 10 A load, 25 °C**.

---

## 1. Output specifications

| Parameter | Value | Notes |
|---|---|---|
| DC voltage | 24 V | Nominal set point |
| Rated current | 10 A | |
| Current range | 0 – 10 A | No minimum load is required, so no-load operation must be stable |
| Rated power | 240 W | |
| Peak current | 15 A | |
| Peak power | 360 W for 3 s max | Note 6. Peak loading graph (1): 3 s at 360 W after 100 s at a 240 W base. Graph (2): 3 s at 360 W after 10 s at a 120 W base. See doc 02a §4. |
| Ripple & noise (max.) | 50 mVp-p | Note 2: 20 MHz bandwidth, 12" twisted pair terminated with 0.1 µF ∥ 47 µF |
| Voltage adjustment range | 24 – 28 V | Front-panel "+V ADJ." potentiometer |
| Voltage tolerance | ±1.0 % | Note 3: includes set-up tolerance, line regulation and load regulation |
| Line regulation | ±0.5 % | |
| Load regulation | ±1.0 % | |
| Setup time / rise time | 650 ms / 60 ms at 230 VAC; 1300 ms / 60 ms at 115 VAC (full load) | |
| Hold-up time (typ.) | 20 ms at 230 VAC; 20 ms at 115 VAC (full load) | |

## 2. Input specifications

| Parameter | Value | Notes |
|---|---|---|
| Voltage range | 88 – 264 VAC; 124 – 370 VDC | DC input is supported, which is consistent with a bridge + PFC front end |
| Frequency range | 47 – 63 Hz | |
| Power factor (typ.) | 0.94 at 230 VAC; 0.99 at 115 VAC (full load) | Features list: "Built-in active PFC function, PF>0.93" |
| Efficiency (typ.) | 94 % | Note 8: after 30 min burn-in |
| AC current (typ.) | 2.6 A at 115 VAC; 1.3 A at 230 VAC | See consistency check §5.2 |
| Inrush current (typ.) | 33 A at 115 VAC; 55 A at 230 VAC | Cold start. The limiting method is **not stated** [D]. |
| Leakage current | < 1 mA at 240 VAC | Set mainly by the Y-capacitors |

## 3. Protection functions

| Protection | Value / behaviour |
|---|---|
| Overload (110 – 150 % rated power) | "Normally works within 110 ~ 150 % rated output power for more than 3 seconds and then shut down o/p voltage with auto-recovery" |
| Overload (> 150 % rated power) | "Constant current limiting with auto-recovery within 2 seconds and may cause to shut down if over 2 seconds" |
| Over voltage | **29 – 33 V**. Protection type: shut down o/p voltage with auto-recovery |
| Over temperature | 95 ± 5 °C (TSW: detected on the heatsink of the power switch). Shuts down the o/p voltage and recovers automatically after cooling. |
| Block diagram labels | U.V.P. (input under-voltage), O.L.P. (overload), O.C.P. (over-current) detection, O.V.P., DC OK |
| DC OK relay | Contact closed = PSU on / DC OK; open = PSU off / DC fail. Ratings: 60 Vdc/0.3 A, 30 Vdc/1 A, 30 Vac/0.5 A. **The DC OK voltage threshold is not specified [D].** |

## 4. Environment, safety and other parameters

| Parameter | Value |
|---|---|
| Working temperature | −25 to +70 °C. **Derating (vertical mounting): 100 % up to 60 °C, linear to 75 % at 70 °C; 3 s peak 150 % → 112.5 % over the same range** (doc 02a §2). |
| Working humidity | 20 – 95 % RH non-condensing |
| Storage | −40 to +85 °C, 10 – 95 % RH |
| Temperature coefficient | ±0.03 %/°C (0 – 50 °C) |
| Cooling | Free-air convection |
| Withstand voltage | I/P-O/P 3 kVAC; I/P-FG 2 kVAC; O/P-FG 0.5 kVAC; O/P-DC OK 0.5 kVAC |
| Isolation resistance | > 100 MΩ / 500 VDC |
| EMC | EN55032 Class B, EN61000-3-2 (harmonics), -3-3, EN61000-6-2 immunity, SEMI F47 |
| MTBF | 1160.3 kh (Telcordia SR-332); 169.3 kh (MIL-HDBK-217F) |
| Dimensions / mass | 63 × 125.2 × 113.5 mm; 1.03 kg |
| Note 7 | "Derating may be needed under low input voltage". **Curve: 90 % load at 88 VAC, rising linearly to 100 % at 100 VAC; 100 % from 100 to 264 VAC** (doc 02a §3). |
| Note 9 | Altitude derating of 3.5 °C/1000 m for fanless models above 2000 m |

## 5. Engineering consistency checks [Calc]

These are hand calculations made to understand the numbers. They are **not** simulation results.

### 5.1 Power budget at the rated point
- P_out = 24 V × 10 A = **240 W**; R_load = 24/10 = **2.4 Ω** (1.6 Ω at the 15 A peak).
- P_in = 240 / 0.94 = **255.3 W**, so the total loss is about **15.3 W**.
- If the PFC stage reaches about 97–98 % (a typical figure for a CCM boost at 230 VAC [C]), the isolated DC-DC stage must reach about **96–97 %**. That is hard to achieve with a hard-switched converter and Schottky output diodes (10 A × ~0.5 V ≈ 5 W, or 2 %, from the diodes alone). This point carries a lot of weight in the topology discussion in doc 03.

### 5.2 AC input current: the "typical" figures look conservative
- Expected at 230 VAC: I = P_in/(V·PF) = 255.3/(230 × 0.94) = **1.18 A**. The datasheet says 1.3 A.
- Expected at 115 VAC: 255.3/(115 × 0.99) = **2.24 A**. The datasheet says 2.6 A.
- The datasheet figures are about 10–16 % higher. They probably include margin, or lower efficiency at low line. **Validation implication:** the simulated input current should be checked against the computed value, with the datasheet figure treated as an upper bound and not as an exact target.

### 5.3 Inrush current
- 230 VAC peak = 325 V. 325 V / 55 A ≈ **5.9 Ω** effective cold-start impedance.
- 115 VAC peak = 163 V. 163 V / 33 A ≈ **4.9 Ω**.
- Both are consistent with an NTC thermistor of about 5 Ω (cold) plus filter and line resistance [C]. A relay- or SCR-bypassed resistor is also possible [D]. The simulation will reproduce the datasheet numbers with a series limiting element whose value is justified by this calculation.

### 5.4 Hold-up time and bulk capacitance
- 20 ms at full load. DC-DC input power ≈ 240/0.965 ≈ 249 W [C].
- C ≥ 2·P·t / (V₁² − V₂²). With V₁ ≈ 390 V (400 V bus minus ripple) and V₂ = 300 V (assumed minimum bus for regulation [C]): C ≥ 2·249·0.02/(390² − 300²) ≈ **160 µF**. A practical choice would be about 180 µF / 450 V.

### 5.5 PFC output voltage
- Highest input peak = 264 × √2 = **373 V**, and the highest DC input is 370 VDC. A boost PFC must regulate above this, so a **~390–400 V** bus is required [C, industry standard].

### 5.6 Output OVP and adjustment range
- The maximum adjusted output is 28 V and OVP is 29–33 V. The OVP threshold must sit above 28 V plus tolerance and transient overshoot. A design target of **about 31 V** (centre of the band) is proposed [C].

## 6. Derating curves: resolved (2026-12-03)

*Phase 1 note, kept for traceability:* the curve breakpoints could not be read from text extraction. **Resolution:** they were extracted from the PDF vector data. Full record and coordinates: [02a_Derating_Curve_Extraction.md](02a_Derating_Curve_Extraction.md).

| Curve | Result [A] |
|---|---|
| Load vs ambient (vertical) | 100 % (continuous) / 150 % (3 s) up to 60 °C; linear to 75 % / 112.5 % at 70 °C |
| Load vs input voltage | 90 % at 88 VAC → 100 % at 100 VAC (linear); 100 % from 100 to 264 VAC |

*Superseded Phase 1 table:*

| Item | What was extracted | Missing |
|---|---|---|
| Derating vs ambient | Y ticks 60, 75, 100, 112.5, 150 %; X −25…70 °C; labels "Continuous" and "For 3 sec. (typ.)"; "(VERTICAL)" mounting | The breakpoint temperatures and slopes |
| Output derating vs input voltage | X ticks 88, 100, 110, 135, 155, 230, 264 V (60 Hz); Y 40…100 % | The load % at 88 V and the knee voltage |

Consequence: the low-line test at 88 VAC runs at **9.0 A (90 %)**. A 10 A run at 88 VAC is optional and labelled "outside rating".

## 7. Requirements traceability table

Status key: entries marked **S1 [Sim]** etc. carry measured results; full tables in `Results/Tables/`.

"Simulation target" is the value the model is designed to reproduce. "Not simulated" means the parameter is physically outside what an electrical circuit simulation can represent credibly.

| # | Requirement | Datasheet value [A] | Simulation target | Validation method |
|---|---|---|---|---|
| R1 | Output voltage | 24 V | 24.0 V ±1 % (23.76–24.24 V) at 230 VAC, 10 A | `.meas AVG V(out)` over the last 2 line cycles of steady state |
| R2 | Rated current / power | 10 A / 240 W | 10 A into 2.4 Ω (or a 10 A electronic-load model) | `.meas AVG` of I_out and V·I |
| R3 | Current range | 0 – 10 A | Stable regulation from 0 % (no load) to 100 % | Load sweep `.step` at 0, 10, 25, 50, 75, 100 % |
| R4 | Peak current / power | 15 A / 360 W for 3 s | Delivers 15 A without shutdown during the peak window | Load step to 15 A. The time scale is reduced and **explicitly labelled** (see doc 06). |
| R5 | Ripple & noise | ≤ 50 mVp-p (20 MHz BW, 0.1 µF ∥ 47 µF) | ≤ 50 mVp-p at the termination network | `.meas PP V(out_meas)` across a modelled 0.1 µF ∥ 47 µF termination. Switching ripple and 100 Hz ripple are reported separately. |
| R6 | Voltage adj. range | 24 – 28 V | The output regulates at 24 V and at 28 V | `.step` of the feedback-divider "VR" parameter |
| R7 | Line regulation | ±0.5 % | ≤ ±0.5 % across 88 / 115 / 230 / 264 VAC | Vout at each line. Load 10 A, except **9.0 A at 88 VAC** (derating curve). |
| R8 | Load regulation | ±1.0 % | ≤ ±1.0 % from 0 to 100 % load | Vout versus load sweep |
| R9 | Input voltage range | 88 – 264 VAC | Operates at 88 (9 A), 115, 230 and 264 VAC (10 A) | Steady-state runs at each line |
| R10 | DC input | 124 – 370 VDC | Operates from a DC source at 124 V and 370 V | Optional test with a DC source in place of the AC source |
| R11 | Frequency | 47 – 63 Hz | Runs at 50 Hz (230 V) and 60 Hz (115 V); spot check at 47 and 63 Hz | Line-frequency parameter `.step` |
| R12 | Power factor | 0.94 at 230 VAC, 0.99 at 115 VAC (typ.); > 0.93 | ≥ 0.93 at both lines. The trend (115 V higher than 230 V) should be reproduced. | PF = P_avg / (V_rms·I_rms) over an integer number of line cycles (`.meas`) — **S2 [Sim]: 0.9993 at 115 V, 0.9932 at 230 V (0.9995 at 88 V, 0.9902 at 264 V): PASS; trend reproduced; 230 V is 0.05 above the typ. value (doc 09 §8)** |
| R13 | Efficiency | 94 % typ. | ≥ 92 % with a documented loss model; 94 % is the design goal | η = P_out,avg / P_in,avg (`.meas`). The loss contributions are listed and their modelling limits stated. — **S2 [Sim], front end + PFC only: 97.4 % at 230 V, 94.4 % at 115 V; the system value needs S3 (doc 07 §6)** |
| R14 | AC input current | 1.3 A at 230 V, 2.6 A at 115 V (typ.) | ≤ datasheet value (≈1.18 A / 2.24 A expected, see §5.2) | `.meas RMS I(Vac)` — **S2 [Sim] with a 250 W DC-DC-input sink: 1.124 A at 230 V, 2.325 A at 115 V (≤ datasheet; final value at S4)** |
| R15 | Inrush current | 55 A at 230 V, 33 A at 115 V (typ.) | Peak of the same order (±20 %) at a worst-case switch-on angle (90°) | `.meas MAX abs(I(Vac))` with the source starting at its voltage peak — **S1 [Sim]: 54.6 A at 230 V (−1 %), 26.8 A at 115 V (−19 %), stiff source; 42.8 / 20.9 A with IEC ref. impedance (doc 08)** |
| R16 | Leakage current | < 1 mA at 240 VAC | < 1 mA from the Y-capacitor values | Hand calculation verified by a small-signal sim of the FG current. **Low priority.** — **S1 [Sim]: 0.200 mA at 240 V/60 Hz: PASS (doc 08)** |
| R17 | Hold-up time | 20 ms typ. at full load | ≥ 20 ms from AC removal to Vout leaving regulation | AC source stops at a zero crossing; `.meas` of the time until V(out) < 23.76 V |
| R18 | Setup / rise time | 650 ms / 60 ms at 230 V | Rise time ≈ 60 ms (soft-start); the setup delay is modelled as a parameter | `.meas` of 10–90 % rise. The 650 ms delay is a bias/start-up timer [C]; **simulating it in full is optional** (it costs runtime and adds no insight). |
| R19 | Overload 110–150 % | Shutdown after > 3 s, auto-recovery | Timer-based shutdown and auto-restart (hiccup) | Load step to 130 %. Development runs use `TSCALE` < 1 (labelled **SCALED TEST**). The final validation uses `TSCALE` = 1 (real 3 s). |
| R20 | Overload > 150 % / short | Constant-current limit, auto-recovery, shutdown possible after 2 s | Current limit at about 15–16 A, with output voltage foldback | Load step to 1.2 Ω and to a 10 mΩ short |
| R21 | OVP | 29 – 33 V, shut down with auto-recovery | Trips at about 31 V | Inject a feedback fault (open-loop opto) and `.meas` the trip voltage |
| R22 | OTP | 95 ± 5 °C on the switch heatsink | **Not simulated thermally.** Optional: a behavioural shutdown input driven by a "temperature" parameter. | Logic demonstration only, clearly labelled |
| R23 | UVP (input) | In the block diagram; threshold **not specified** | Brown-out lockout below an assumed threshold (≈ 80 VAC [C]) | Ramp the input down |
| R24 | DC OK relay | Closed = OK; threshold **not specified** | Behavioural comparator, assumed ≈ 90 % of Vset [C] | Logic signal versus Vout |
| R25 | Transient response | **Not specified** | Recovery to ±1 % after a 50→100 % step, deviation reported | Load-step test, slew rate assumed at 1 A/µs [C] |
| R26 | Isolation, withstand voltage | 3 kVAC I/P-O/P | Galvanic isolation represented by the transformer and a behavioural opto | Topology review. Withstand voltage is **not simulated**. |
| R27 | Temperature coefficient, humidity, vibration, MTBF, EMC emission | See §4 | **Not simulated** (outside the scope of a circuit simulator) | Documented as out of scope. EMC: the harmonic content of the input current is reported against EN61000-3-2 Class A limits for information only. |
| R28 | Derating curves | Input: 90 % at 88 VAC → 100 % at 100 VAC. Temperature: 100 % to 60 °C → 75 % at 70 °C (doc 02a). | Input derating applied in the test loads (T07). Temperature derating not simulated (no thermal model). | T07 at 9 A / 88 VAC. Temperature: documented only. |
