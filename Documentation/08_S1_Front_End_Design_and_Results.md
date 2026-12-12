# 08 — Stage S1: Input Front End: Design, Component Justification and Results

**Status: S1 complete. Exit criteria met (see §6). Final review (§8) done 2026-12-03; one open architecture question (§8.3, NTC bypass) is raised for decision.**
Files: `Simulation/S1_FrontEnd/` (schematics, build and run scripts), `Simulation/Models/`, `Results/Logs/S1_*`, `Results/Tables/S1_results.md`, `Results/Waveforms/S1_T01_*.svg`.

> **Reproduce:** `py -3.14 -I Simulation/S1_FrontEnd/run_S1.py`. This rebuilds the `.asc` files, netlists them with LTspice, simulates them in batch, archives the logs and regenerates the table and figures. Every number below was copied from those logs by the script.

## 1. What S1 represents

S1 is the part of the power supply between the AC terminals and the high-voltage bulk capacitor, at the moment of **cold switch-on**. At that moment the PFC controller is still in under-voltage lockout and the DC-DC stage has not started (the datasheet setup time is 650 ms), so:
- the PFC MOSFET is off. **It is omitted in S1** and added in S2.
- there is no load on the bus. The constant-power load element is present but set to 0 W.

```
B1 (mains, ideal switch-on at 90°) ─ Lsrc (line impedance) ─┬─ Cx1 ∥ Rdis ─ CM choke (Lcm1/Lcm2) ─┬─ Cy1/Cy2 → FG(earth)
                                                              │                                      └─ NTC1 ─ bridge D1–D4 ─ Cin
                                                              N (earthed)                     VRECT ─┬─ Lboost ─ Dboost ─┬─ BUS ─ Cbulk ─ Bload
                                                                                                     └──── Dbyp ─────────┘
```

## 2. Component-by-component justification

| Ref | Value / model | Function | Why this value | Class |
|---|---|---|---|---|
| B1 | `V = Vpk·sin(2πft)` switched on at t_on over 1 µs | Mains source with an ideal switch | Switch-on at the voltage **peak** (90°) is the worst case for capacitor-input inrush. 1 µs closure avoids an infinite dv/dt (convergence). | [B] standard test practice |
| Lsrc | 796 µH + 0.4 Ω (cases 1, 2); 20 µH + 0.05 Ω (cases 3, 4) | Line (source) impedance | Case 1/2: IEC 60725 reference impedance (0.4 Ω + j0.25 Ω at 50 Hz), a defined, reproducible "public grid". Case 3/4: a stiff laboratory source. The datasheet does **not** state the test-source impedance [D], so both bounds are simulated. | [B] / [C] |
| Cx1 | 0.47 µF X2, 10 mΩ ESR | Differential-mode EMI filter capacitor | Typical for 240 W Class B. Its reactive current also affects PF at high line (relevant in S2). | [C] |
| Rdis | 1 MΩ | X-cap discharge resistor | Safety: discharges Cx1 after unplugging. τ = 0.47 s, well inside the usual 1–2 s requirement. Standby loss 53 mW at 230 V. | [B] safety practice |
| Lcm1/Lcm2, K = 0.99 | 10 mH per winding, 0.15 Ω DCR, **Rpar = 2 kΩ** | Common-mode choke | Wound so that differential-mode flux cancels and common-mode flux adds. 1 − k gives ≈ 200 µH differential leakage. Rpar models ferrite **core loss**: real CM chokes are strongly resistive above ~10 kHz. Without it the choke and Y-caps form an undamped resonance (Q ≈ 10⁴), which corrupted the first leakage result (§5). | [C] |
| Cy1, Cy2 | 2.2 nF Y-class, to FG | Common-mode EMI capacitors | Sized against the datasheet leakage limit (< 1 mA at 240 VAC): 240·2π·60·2.2 nF = 0.199 mA | [A] limit / [C] value |
| NTC1 | `NTC_5R`: R25 = 5 Ω, B = 3000 K, Rth = 50 K/W, Cth = 1.6 J/K | Inrush-current limiter with a self-heating thermal model | R25 chosen from the datasheet numbers: 325 V/55 A ≈ 5.9 Ω total cold-path impedance. The thermal values only affect the steady-state hot resistance (S2+), not the first-cycle peak. | [A]-derived / [C] |
| D1–D4 | RR2LAM6S (Rohm, 600 V, standard recovery) | Full-wave bridge | Standard-recovery rectifier class; V_F ≈ 0.91 V at 2 A and 0.98 V at 4 A, like a GBU bridge. **Limitation:** the model's rated I_ave is 2 A versus 4–8 A for a real bridge; ratings are not enforced in SPICE. | [C] |
| Cin | 0.47 µF film, 10 mΩ | PFC input high-frequency capacitor | Supplies the switching-frequency ripple current of the boost inductor (S2) | [C] |
| Lboost | 700 µH, 0.1 Ω | PFC boost inductor | From doc 05 (30 % ripple at 88 VAC, 100 kHz). Linear in S1: no saturation model. | [Calc] |
| Dboost | RFUH10TF6S (600 V, 10 A ultrafast) | PFC boost diode | 600 V fast-recovery diode, the best available library model (no SiC Schottky in the library) | [C] |
| **Dbyp** | RR2LAM6S | **Inrush bypass diode** | Charges the bulk directly from VRECT at switch-on, so the inrush does not flow through the boost inductor (saturation) or the fast boost diode (surge rating). It is reverse-biased in normal operation because V_bus (400 V) > V_rect,pk. | [C] common practice |
| Cbulk | 180 µF / 450 V, 0.3 Ω ESR | HV DC link | Hold-up of 20 ms from 390 V down to 300 V needs ≥ 160 µF (doc 02 §5.4) | [Calc] |
| Bload | `I = P/max(V,Vmin)` | Constant-power load (the DC-DC stage) | Set to 0 W in S1 (converter not started during inrush) | [C] |

Not modelled in S1 (stated deliberately): fuse (no electrical effect), **MOV/varistor** (not in the datasheet; would clamp the switch-on overshoot seen in case 3), PCB parasitics, and any NTC bypass relay (unknown [D]; the NTC stays in circuit).

## 3. Test benches

| File | Test | Directives (summary) |
|---|---|---|
| `S1_T01_Inrush.asc` | T01 cold-start inrush | `.step case 1..4` (230 V/50 Hz and 115 V/60 Hz × two source impedances), switch-on at the 3rd positive peak, `.tran 150 ms`, max step 2 µs |
| `S1_T02_Leakage.asc` | T02 earth leakage | `.step case 1..3` (240 V/60 Hz, 240 V/50 Hz, 264 V/50 Hz), RMS of I(Cy1)+I(Cy2) over 100–200 ms (an integer number of cycles at both frequencies), `.four` of I(Cy1) |

Validation chain: the Python builder checks the layout and connectivity, then **LTspice `-netlist`** (connectivity confirmed against the intended node list), then batch simulation, then the log is parsed. Any unrecognised log line is reported. Result: **none** in either final run. Both runs found their operating point by direct Newton iteration, with no convergence warnings. LTspice elapsed times: T01 12.8 s (4 steps), T02 8.5 s (3 steps).

## 4. Results [Sim]

### 4.1 T01 inrush (NTC at 25 °C, no load, switch-on at 90°)

| Case | Condition | **Bulk-charging peak** [A] | Datasheet typ. [A] | Δ | Line-current peak incl. X-cap [A] | X-cap peak [A] | I²t [A²s] | V_bus [V] |
|---|---|---|---|---|---|---|---|---|
| 1 | 230 V/50 Hz, IEC ref. impedance | 42.8 | 55 | −22 % | 43.0 | 3.7 | 1.54 | 322.8 |
| 2 | 115 V/60 Hz, IEC ref. impedance | 20.9 | 33 | −37 % | 21.0 | 1.9 | 0.35 | 160.4 |
| 3 | 230 V/50 Hz, stiff source | **54.6** | 55 | **−1 %** | 82.0 | 46.8 | 1.80 | 322.9 |
| 4 | 115 V/60 Hz, stiff source | **26.8** | 33 | **−19 %** | 40.8 | 23.5 | 0.41 | 160.4 |

Additional measured facts:
- **The bypass diode carries 98–99 % of the inrush.** The boost-inductor peak is only 0.37–0.89 A, which confirms the purpose of Dbyp.
- **NTC temperature rise during the charging event:** 25.0 → 29.4 °C (case 1). Cross-check [Calc]: charging a capacitor through a resistance dissipates energy equal to the stored energy, ½·180 µF·323² ≈ 9.4 J. The NTC takes about 85 % of the series resistance, so ≈ 8 J / 1.6 J/K ≈ 5 K expected, against 4.4 K simulated. Consistent.
- Figures: `Results/Waveforms/S1_T01_inrush_case1.svg` and `S1_T01_inrush_case3.svg`.

### 4.2 T02 earth leakage

| Condition | I_leak,rms [Sim] | Hand calc. | Datasheet |
|---|---|---|---|
| 240 V / 60 Hz | **0.200 mA** | 0.199 mA | **< 1 mA at 240 VAC: PASS** |
| 240 V / 50 Hz | 0.166 mA | 0.166 mA | — |
| 264 V / 50 Hz | 0.183 mA | 0.182 mA | — |

## 5. Interpretation, deviations and honesty notes

1. **Inrush at 230 VAC matches the datasheet (−1 %) with a stiff source.** With the IEC reference grid impedance it is 22 % lower. The datasheet value is therefore consistent with a measurement on a low-impedance laboratory source. That is an inference: the test conditions are not stated [D].
2. **Inrush at 115 VAC is 19 % below the datasheet (33 A), even with a stiff source.** This was **not tuned away.** Any linear series limiter gives I_pk ∝ V, so the model's 115/230 ratio is 0.49. The datasheet ratio is 33/55 = 0.60. One resistor value cannot match both points. Possible reasons, all [D]: a different limiting arrangement in the real unit, different source impedance or switch-on phase in the 115 V test, or "typ." values from different test setups. It is within the ±20 % criterion of doc 06, but only just, and is flagged as such.
3. **Case 3 line-voltage overshoot (≈ 600 V peak, 52 kHz ring):** switching an ideal stiff source onto Cx1 through only 20 µH and 0.05 Ω is an almost lossless LC step response (Q ≈ 130). It is physically correct for that idealised source, but over-states a real switch-on: real wiring is more lossy, and real units clamp the input with an MOV. The X-cap spike (46.8 A) is therefore reported **separately** from the bulk-charging current (the datasheet-comparable quantity).
4. **Superseded first leakage run (kept for transparency):** the first T02 run (CM choke without Rpar) gave 0.219 / 0.204 / 0.203 mA. A `.four` analysis showed that the 50/60 Hz component exactly equalled the hand calculation and that the excess was high-frequency ringing (THD 14–23 %) from the lossless choke resonating with the Y-caps. Adding the physically justified core-loss resistance (Rpar = 2 kΩ) removed it. Inrush results changed by < 2 % (case 3 line peak 83.7 → 82.0 A; bulk-charging peak 54.6 A, unchanged).
5. Leakage is reported with the **neutral earthed** (TN system). Because Cy1 = Cy2, swapping L and N gives the same value.

## 6. Exit criteria (doc 05, stage S1)

| Criterion | Result |
|---|---|
| Inrush peak reported at 115/230 VAC at the worst-case phase | ✅ Done (90° switch-on, two source impedances) |
| Y-cap leakage < 1 mA | ✅ 0.200 mA at 240 V/60 Hz |
| No convergence warnings; netlist verified | ✅ |
| Datasheet comparison | 230 V ✅ (−1 %); 115 V ⚠ −19 % (explained, not tuned) |

## 7. Known open items carried forward

- ~~Schematic not visually inspected~~: **closed in §8.1.**
- The NTC stays in circuit at full load. Its hot state was analysed in §8.3; the bypass question is open for decision.
- The bridge diode model's current rating (2 A) is below a real bridge's (4–8 A). Its conduction behaviour (V_F at the operating current) is representative.

## 8. Final review (Part A of the S2 approval)

### 8.1 Visual inspection of the schematic in LTspice

`S1_T01_Inrush.asc` was opened in the LTspice 26.1.1 GUI and inspected on screen.

**Connectivity:** correct. Every component, wire, flag and measurement node (SRC, L, L1, N1, L2, VRECT, PFC_SW, BUS, PGND, T_NTC) is present and attached where intended. Diode orientations, as drawn:
- the bridge cathodes face VRECT;
- Dbyp runs anode at VRECT, cathode at BUS;
- Dboost runs anode at PFC_SW, cathode at BUS.

**Defects found (text placement only; no electrical error):**
1. The value text of the bridge diodes D1/D3 and D2/D4 overlapped, because the two columns were only 96 px apart.
2. The NTC1/NTC_5R text overlapped the T pin wire and the T_NTC flag.
3. The PFC_SW flag overlapped Dboost's vertical text.
4. Dboost's value text touched the bypass wire.
5. The Y-cap earth symbol overlapped the Cy2 label.

**Fixes, all in `build_S1.py`:**
- bridge columns moved 192 px apart, with the right-hand section shifted 96 px;
- NTC text moved below the body with instance `WINDOW` overrides;
- PFC_SW placed on a 64 px stub;
- bypass wire raised by 96 px;
- earth symbol moved left of Cy1.

**Proof of no electrical change:** the builder's net list is identical, and a full rerun of T01/T02 reproduced every table entry exactly (diff of the result tables: identical).

### 8.2 NTC and bypass-diode current paths

| Phase | Path | Evidence |
|---|---|---|
| Cold switch-on (PFC in UVLO) | L → Cx1 / CM choke → **NTC1** → bridge → **Dbyp** → Cbulk. Lboost + Dboost form a parallel path whose 700 µH makes it slow. | [Sim] T01: Dbyp carries 98–99 % of the charging current; the Lboost peak is 0.37–0.89 A |
| PFC off, bus charged (before PFC start-up) | Cbulk is topped up at each line peak through NTC1 → bridge → Dbyp. Bus = V_pk − 2·V_F ≈ 323 V at 230 V. | [Sim] T01: V_bus 322.8 V |
| **Normal operation (PFC running)** | NTC1 → bridge → Lboost → MOSFET/Dboost. **Dbyp is reverse-biased** by V_bus − V_rect,pk = 400 − 373 = 27 V at 264 VAC (worst case), less the bus ripple. | [Calc]; to be verified in S2 (I(Dbyp) measured) |
| Bus sag below the line peak (overload, start-up, dropout) | Dbyp conducts again and bypasses the PFC, so the PFC loses control of the input current for those instants. | [Calc] standard behaviour |

- **Orientation:** correct. The anode at VRECT lets the bulk charge; the cathode at BUS blocks once the bus is boosted above the line peak.
- **Rating caveat:** the RR2LAM6S model is a 2 A-class part. A real bypass diode must be rated for the inrush surge (I_FSM ≳ 150 A, see §8.3) [C]. SPICE does not enforce ratings.

### 8.3 NTC at full load: steady-state temperature and loss (major item)

`Simulation/Calculations/ntc_steady_state.py` [Calc] solves T − T_amb = R_th·I²·R(T) with the same model parameters as the netlist:

| Operating point | I_rms | T_amb | T_NTC | R_hot | P_NTC |
|---|---|---|---|---|---|
| 230 VAC, 240 W | 1.18 A | 25 / 60 °C | 87 / 103 °C | 0.89 / 0.62 Ω | **1.24 / 0.86 W** |
| 115 VAC, 240 W | 2.24 A | 25 / 60 °C | 125 / 138 °C | 0.40 / 0.31 Ω | **2.00 / 1.57 W** |
| 88 VAC, 216 W (90 % derating) | 2.69 A | 25 / 60 °C | 138 / 151 °C | 0.31 / 0.25 Ω | **2.27 / 1.82 W** |

**Assumptions behind this table:**
- B = 3000 K and R_th = 50 K/W are [C] typical disc-NTC values, not those of a specific part. The result scales strongly with both.
- The 0.25 Ω hot value used in the doc 07 loss budget holds only at 88 VAC. At the reference point (230 VAC, 25 °C) this model gives 0.89 Ω and 1.24 W, not 0.35 W.

**Consequences:**
- About +0.9 W against the budget at 230 V, and about 2 W at 115 V. That is roughly 0.4–0.8 % of efficiency.
- A body temperature of 125–150 °C at low line is near the usual 170 °C maximum of power NTCs.

**Hot restart [Sim], T03 cases 5–6:** with the NTC still hot, the bulk-charging peak is **147.6 A at 230 V** (vs 54.6 A cold) and 82.6 A at 115 V. The bus also rings above the line peak, to 352 V. The datasheet states inrush for *cold start* only [A], which is consistent with NTC-only limiting, but this is a real stress on the bridge and Dbyp surge ratings.

**Inconsistency found in our own documents:**
- Doc 05 (§ inrush limiter) says the NTC is "shorted by a relay/bypass after start-up".
- The S1 model and the doc 07 budget leave it in circuit.
- Whether the real unit has a bypass is unknown [D].

**Decision needed (not changed unilaterally):**
- (a) Keep the NTC in circuit. Accept about 1.2 W at 230 V and the hot-restart behaviour. This is what S2 uses.
- (b) Add a relay/SCR bypass after start-up. The NTC loss becomes ≈ 0, plus coil/drive ≈ 0.2–0.4 W [C], and hot-restart inrush is solved if the relay opens on power loss.

S2 is run with **(a)**, the NTC at its computed hot equilibrium, so the S2 input-stage losses are conservative.

### 8.4 The 115 VAC inrush discrepancy (open, documented)

[Sim] 26.8 A with a stiff source and 20.9 A with the IEC impedance, against **33 A [A]** in the datasheet (−19 % / −37 %).

**Why it cannot be closed by tuning:**
- With a linear series limiter, I_pk ∝ V_pk, so the model ratio I(115)/I(230) is 0.49 against the datasheet's 0.60.
- Raising the 115 V result to 33 A by lowering R would push the 230 V result to about 67 A (+22 %).
- No single resistance satisfies both points. **It was not tuned.**

**Candidate explanations, all [D] and untestable without the real unit:**
1. A different limiter characteristic, such as a non-linear or partly heated NTC (a pre-heated NTC raises the 115 V value: T03 case 6 shows 82.6 A at 138 °C, so a partly warm NTC lies between).
2. Different source impedance or switch-on phase in Mean Well's 115 V test.
3. "Typ." values taken in independent test setups.

**Status:** inside the doc 06 ±20 % band only for the stiff-source case, and marginally. Carried as an open item.

### 8.5 The ≈600 V switch-on transient: artifact vs real behaviour

New test `S1_T03_SwitchOn.asc` (6 cases, stiff source 0.05 Ω + 20 µH; results table in `Results/Tables/S1_results.md`; figure `Results/Waveforms/S1_T03_switch_on_sensitivity.svg`). The baseline peak is **588 V** across Cx1; the earlier "≈ 600 V" was read from a plot.

| Case | Change | abs(V(L)) peak | What it shows |
|---|---|---|---|
| 1 | baseline, 90° | 588 V | LC step of 20 µH with Cx1 (52 kHz). Theoretical bound 2·V_pk = 650 V, reduced by the damping of the NTC/bulk path. |
| 2 | switch-on at 45° | 416 V | Scales with the instantaneous voltage at closure (sin 45° × 588 ≈ 416). |
| 3 | + MOV (275 VAC class, power law through 1 mA @ 430 V and 100 A @ 710 V [B] typ.) | 585 V | **A standard MOV does not clamp this** (1.2 A, 4 mJ). It sits below the clamping region. |
| 4 | lossy wiring (Rpar 65 Ω across Lsrc, Q ≈ 10) [C] | 548 V | Source damping only modestly reduces the first peak. |
| all | max bridge-diode reverse voltage | **324 V** (cold) | **The overshoot does not reach the bridge, Cin, the bus or the PFC.** The CM-choke leakage, NTC and bulk isolate it. |

**Conclusion.** The overshoot is **real physics**: hot-plugging an X-capacitor into a stiff source near the voltage peak does ring. Several parts of the model are idealised:
- an ideal source with zero impedance at 52 kHz and no other loads on the line;
- an instant, bounce-free 1 µs contact closure;
- lossless wiring.

Real installations are usually more damped, so 588 V is an **upper bound**, not a prediction. The stress falls only on components rated for it: X2 capacitors are surge-tested to 2.5 kV (IEC 60384-14 [B]), and the CM-choke insulation. No component outside the EMI input section is affected.
