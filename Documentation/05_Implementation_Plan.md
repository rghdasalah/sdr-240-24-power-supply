# 05 — Implementation Plan (approved 2026-12-03)

> **Decisions recorded 2026-12-03:**
> - LLC half-bridge is the primary topology. It is **our engineering design choice, not a verified Mean Well topology.** Active-clamp forward (LT3752-1) is kept as the fallback.
> - Schottky rectification first; synchronous rectification as stage S3d (doc 07).
> - Scaled timers are allowed for development only, labelled "SCALED TEST"; the final model keeps the datasheet timings, with full-duration confirmation runs.
> - Python is used for extraction and reporting; packages are installed only after approval.

> Nothing in this document has been built or simulated yet. All numbers are **[Calc] preliminary hand calculations** or **[C] assumptions**, to be refined and then verified by simulation.

## 1. Strategy decision

| Approach | Pros | Cons | Verdict |
|---|---|---|---|
| A. One complete switching-level schematic built in one go | Most "real" | Undebuggable when it fails; very slow iteration; convergence problems hard to localise | Rejected as a *development* method |
| B. Purely behavioural/averaged model | Fast | Does not show the real operating function (no switching, ripple, ZVS or PFC current shaping); weak in an interview | Rejected |
| **C. Staged switching-level development, then integration** (behavioural only where no real IC model exists: LLC controller, opto, protection logic) | Each stage is verified alone against clear criteria; the final model is fully switching-level; limitations are isolated and explainable | More files; integration effort | **Recommended** |

The final deliverable is **one full-system switching-level schematic** (hierarchical: one sub-block per stage), plus the stage-level test benches that prove each block works.

## 2. Proposed architecture (preliminary values)

See [00_System_Block_Diagram.svg](00_System_Block_Diagram.svg).

### 2.1 Input stage: EMI filter, inrush limiting, bridge
| Element | Preliminary value | Justification |
|---|---|---|
| Fuse | Not modelled (0 Ω) | No electrical effect in normal operation |
| X-capacitor | 0.47 µF (X2) | Typical for 240 W, Class B [C]. It also reproduces the reactive current that lowers PF at 230 VAC. |
| CM choke | 2 × 10 mH, k ≈ 0.99, DCR ≈ 0.15 Ω | Typical for this power level [C]. Leakage acts as DM inductance. |
| Y-capacitors | 2 × 2.2 nF to FG | Leakage current ≈ 2π·60·240·2.2 nF ≈ 0.2 mA per cap, below the 1 mA limit [Calc] |
| Inrush limiter | NTC ≈ 5 Ω cold (behavioural R, shorted by a relay/bypass after start-up) | Derived from the datasheet's 55 A / 33 A (doc 02 §5.3) [Calc] |
| Bridge | 4 × 600 V / ≥ 4 A diode model (GBU-class equivalent) | 2.6 A RMS input at low line |

### 2.2 Boost PFC (CCM, average current mode)
| Parameter | Preliminary value | Justification |
|---|---|---|
| Controller | **LT1248** (vendor model) | Average current mode CCM; the vendor model is credible |
| Output (bus) voltage | 400 V | Must exceed 264 V·√2 = 373 V [Calc] |
| Switching frequency | ≈ 100 kHz | Trade-off between magnetics size and switching loss [C] |
| Boost inductor | ≈ 700 µH | At 88 VAC full load: I_pk ≈ √2·255/88 ≈ 4.1 A, D ≈ 0.69, ΔI = 30 % → L = V·D/(ΔI·f) ≈ 0.70 mH [Calc] |
| MOSFET | SPA11N60C3 (650 V, 0.34 Ω) or R6020PNJ (600 V, 0.19 Ω) | Library models with a 650 V/600 V rating, giving ≥ 50 % margin over 400 V |
| Boost diode | 600 V ultrafast/SiC-like (UPSC600 or RFN10-class) | Reverse recovery matters in CCM |
| Bulk capacitor | ≈ 180 µF / 450 V, ESR ≈ 0.3 Ω | Hold-up 20 ms down to 300 V needs ≥ 160 µF (doc 02 §5.4) [Calc] |
| Current sense | ≈ 0.1 Ω (refined against the LT1248 datasheet) | Sets the current-loop gain and the peak limit |
| OVP | Bus OVP via the LT1248 OVP pin (~ 5 % above 400 V) | Protects the bulk cap at start-up and on load dump |
| Input UVP (brown-out) | ≈ 80 VAC off / 85 VAC on [C] | The datasheet does not give a threshold [D] |

### 2.3 LLC half-bridge DC-DC (behavioural controller, switching power stage)
| Parameter | Preliminary value | Justification |
|---|---|---|
| Input | 400 V nominal; 300 V minimum (hold-up); ~ 420 V max | From the PFC design |
| Primary switches | 2 × 600 V MOSFET (R6020PNJ-class), dead time ≈ 250 ns | ZVS requires Coss charging during the dead time |
| Resonant frequency f_r | ≈ 100 kHz [C] | Common choice; keeps the magnetics moderate and runtime acceptable |
| Turns ratio n (Np:Ns, each half of the centre tap) | ≈ 8 : 1 | At resonance M = 1, so n = (V_bus/2)/(V_o + V_F) = 200/24.5 ≈ 8.2 [Calc] |
| Gain range needed | M ≈ 0.98 (24 V at 400 V) up to ≈ 1.31 (24 V at 300 V hold-up); ≈ 1.14 (28 V at 400 V) | M = n·(V_o + V_F)/(V_bus/2) [Calc] |
| Lm / Lr ratio (Ln) and Q | Ln ≈ 5–7, Q chosen so M_max ≥ 1.4 at 110 % load | Classic FHA design trade-off. Final values come in implementation after FHA calculation and are then **verified in simulation** (not just FHA). |
| Equivalent AC load | R_ac = 8n²R_o/π² ≈ 124 Ω at full load | First-harmonic approximation (FHA) [Calc] |
| Secondary rectifiers | Centre-tapped, 2 × 100 V Schottky (e.g. MBR20100CT, RB238NS100) | Diode voltage stress ≈ 2·V_o + ringing ≈ 60–70 V. An SR upgrade is optional, to approach 94 %. |
| Output filter | Low-ESR bank (≈ 2–3 × 1000 µF) + small π-filter (≈ 1 µH + 470 µF) | LLC output caps carry ≈ 0.48·I_o RMS ripple current; 50 mVp-p target |
| Controller (behavioural) | VCO (f_min ≈ 0.6 f_r … f_max ≈ 2.5 f_r), 50 % duty, fixed dead time, soft start (high f → low f), OCP via frequency push-up, hiccup timer, burst at light load (optional) | Mirrors the functions of commercial LLC controllers. It is **explicitly behavioural**. |

### 2.4 Feedback, protection and supervisory
| Function | Implementation | Threshold source |
|---|---|---|
| Voltage regulation | TLV431/LT1431 + type-II compensation + behavioural opto (CTR ≈ 100 %, pole ≈ 10–20 kHz) → VCO control | 24 V set point [A] |
| Output adjust 24–28 V | Divider with a "VR" potentiometer parameter | [A] |
| OVP | Independent comparator, ≈ 31 V → shutdown, auto-restart after a delay | 29–33 V [A]; centre value [C] |
| Overload 110–150 % | Primary current sense → 3 s timer → shutdown/auto-restart | [A]. Timer = 3 s × `TSCALE`. `TSCALE` < 1 is allowed **only** in runs labelled "SCALED TEST"; final validation uses `TSCALE` = 1. |
| > 150 % / short | Constant-current limit (frequency push-up), shutdown after 2 s | [A] |
| OTP | Behavioural "T_heatsink" parameter → shutdown at 95 °C | [A]; **logic only, not thermal** |
| DC OK relay | Comparator on Vout (assumed ≈ 90 % of the set point, with hysteresis) → voltage-controlled switch | Threshold [D], assumption stated |
| Auxiliary / bias supply | Ideal 15 V source for the controllers; its estimated power (≈ 1 W) is added as a loss in the efficiency table | [C] |

## 3. Development stages and exit criteria

| Stage | Content | Exit criteria (all must be met and logged) |
|---|---|---|
| **S0** Setup | Folder structure, model library file, measurement-directive templates, a "hello-world" `.asc` validated with `-netlist` | Netlist generated with no errors |
| **S1** Front end | AC source → EMI → NTC → bridge → bulk cap → constant-power load | Inrush peak reported at 115/230 VAC at the worst-case phase; Y-cap leakage < 1 mA |
| **S2** PFC | Add the LT1248 boost; resistive load on 400 V | Bus 400 V ±2 %, PF ≥ 0.93 at 115 and 230 VAC, THD reported, stable current loop, no convergence warnings |
| **S3a** LLC open loop | LLC from a 400 V DC source, frequency stepped | Measured gain M(f) consistent with FHA (differences explained), ZVS observed on the primary switches |
| **S3b** LLC closed loop | Add TL431 + opto + VCO; 100 Hz ripple injected on the input | 24.0 V ±1 %, ripple ≤ 50 mVp-p, load regulation ≤ 1 %, phase margin ≥ 45° (FRA), stable load-step response |
| **S3c** LLC protections | OCP/CC limit, OVP, overload timer, DC OK | Each protection trips within its datasheet band, with auto-recovery shown |
| **S3d** Synchronous rectification | Replace the Schottky diodes with 2 × 100 V MOSFETs plus behavioural SR control (V_ds sensing) | Measured η gain versus Schottky; no shoot-through or reverse current (doc 07) |
| **S4** Integration | Full system (hierarchical), steady state at 230 VAC/50 Hz and 115 VAC/60 Hz, `savestate` | η, PF, I_in, ripple measured; results tabulated against R1–R28 |
| **S5** System tests | Hold-up, load transients, line extremes, peak load, short circuit, UVP, start-up/rise time | Measured results logged; every failure or deviation documented |
| **S6** Reporting | Comparison tables, waveforms, design document, component explanations, interview prep | Every number traceable to a `.log` file |

**Gate:** each stage's results are presented before the next stage depends on them. A failed criterion is reported and either fixed or documented. It is never hidden.

## 4. Proposed folder structure

```
SDR-240-24-Project/
├── Datasheet/                 (original, untouched)
├── the task/                  (original, untouched)
├── Documentation/             (01–06 + later design docs, interview prep)
├── Simulation/
│   ├── Models/                (SDR240_models.lib: diode/MOSFET/opto/NTC/controller subcircuits)
│   ├── S1_FrontEnd/           (.asc + test benches)
│   ├── S2_PFC/
│   ├── S3_LLC/
│   ├── S4_FullSystem/         (hierarchical top level + block .asc/.asy)
│   └── Netlists/              (exported .net for review)
└── Results/
    ├── Logs/                  (.log files as produced by LTspice)
    ├── Waveforms/             (exported PNG/CSV)
    └── Tables/                (datasheet-vs-simulation comparison)
```

## 5. Risks and fallbacks

| Risk | Impact | Fallback |
|---|---|---|
| Behavioural LLC controller unstable or slow to converge | Delays S3 | Switch the DC-DC stage to **active-clamp forward with LT3752-1** (vendor model) and re-baseline the documents |
| Full-system runtime too long (> ~1 h per run) | Fewer full-system tests | Use `loadstate`; run long tests (3 s overload, 650 ms start-up) on stage-level benches; time-scale timers with explicit labels |
| Simulated efficiency far from 94 % | Credibility | Report the honest number with a loss breakdown. Add SR and/or adjust device choices **with justification**. Never tune parameters just to hit 94 %. |
| PF at 230 VAC differs from 0.94 | Expected (the real EMI filter is unknown) | Report it and explain the sensitivity to X-cap value and current-loop bandwidth |
