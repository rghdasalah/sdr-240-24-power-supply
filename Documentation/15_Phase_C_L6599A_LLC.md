# 15 — Phase C: S3 LLC with the real controller (ST L6599A) (started 2026-12-07)

Scope (doc 13 §7):
- L6599A macro-model and unit benches;
- port of the S3 regulation bench, including the opto pole and ZVS at 0.3 µs dead time;
- STBY burst and light-load loop (G5, G6);
- the real protection network, with the S3c cases as regression (G1–G3, G7, G8);
- stage run kits.

The behavioural S3 model stays **frozen** as golden reference. Every Phase C bench is derived from a frozen netlist by asserted edits.

Folders and files:
- Model: `Simulation/Models/L6599A_macro.sub`.
- Benches: `Simulation/S3_LLC/C/` (`build_C1.py`, `build_C2.py`, runner `run_C.py`, state `run_state_C.json`).
- Logs: `Results/Logs/S3C_<bench>_<case>_<stamp>.log`.

## 1. C1 — L6599A macro-model

### 1.1 What it is
A datasheet-based behavioural model of the L6599A (ST DocID15308 Rev 8 [A]).
- **Pins:** the same 15 functional pins as the SO16 part (NC pin 13 omitted), so the bench and the later KiCad schematic use the same connections.
- **External parts:** all real, as in the datasheet application circuit (R_fmin, R_fmax, R_SS/C_SS, C_DELAY/R_DELAY, LINE divider, ISEN network, bootstrap capacitor).
- **Why a macro-model:** ST offers no LTspice model (doc 13 §3.1).

**Stated simplifications [C]:**
- **CF is a parameter (CFV) of the model, not an external capacitor on pin 3.** The oscillator integrates f = I_RFmin / (6·CFV), which is exactly the datasheet law f = 1/(3·C_F·R) for a resistor R to GND. This keeps the fast phase-integrator method validated in S3a–S3c. In the schematic, CF is a real capacitor of that value.
- ISEN leading-edge blanking (250 ns) is not modelled. ISEN is RC-filtered (≫ 250 ns), as the datasheet requires anyway.
- The LINE > 6 V clamp shutdown is not modelled.
- Gate drivers: one 10 Ω output resistance (datasheet ≥ 0.3 A source / 0.8 A sink). Gate charge is not included in the VCC current.
- Logic states are 1 µs RC-filtered 0/1 V nodes, and every decision uses the boolean (state > 0.5).

Two model fixes found by the unit benches:
1. **Driver.** A first driver with an ideal-diode source/sink split collapsed the timestep (4 GB raw in 15 min). It was replaced by a single resistor, and the bench then ran in 3 s.
2. **DELAY gating.** Continuous gating let DELAY balance at 0.33 V and never restart. It was replaced by boolean gating.

### 1.2 Unit benches against the datasheet table (all 0 warnings) [Sim] vs [A]

| Test | Model | Datasheet (typ., min–max) | Result |
|---|---|---|---|
| U1a oscillator 12 kΩ / 470 pF | 59.10 kHz; LVG duty 48.2 % | 60 kHz (58.2–61.8); duty 48–52 % | PASS |
| U1b oscillator 2.7 kΩ / 470 pF | 262.7 kHz; duty 42.1 % | 250 kHz (240–260) | 1 % above max. The model follows the datasheet equation exactly; the real IC is ≈ 5 % slower at 250 kHz. Not in our operating range (≤ 200 kHz) |
| U1 dead time | duty consistent with 0.30 µs | 0.3 µs (0.2–0.4) | PASS |
| U2 DELAY charge current | 150.0 µA | 150 µA (100–200) | PASS |
| U2 forced f_max / PFC_STOP | at 2.05 V, t = 14.90 ms (calc. 14.7 ms with the 100 kΩ load); PFC_STOP low at the same time; f 59 → 286 kHz (CSS discharged) | 2.05 V; PFC_STOP low at DELAY > 2 V | PASS |
| U2 stop / restart | stop at 3.50 V (26.8 ms); restart at 0.33 V, 262.9 ms (calc. 26.8 + 236 ms); switching and PFC_STOP release resume | 3.5 V / 0.33 V | PASS |
| U3 LINE | on at a source voltage of 2.550 V through 100 kΩ (= 1.24 V + 13 µA × 100 kΩ); off at 1.230 V | 1.24 V; 13 µA (10–16) | PASS |
| U4 STBY | run at 1.290 V, idle at 1.240 V; PFC_STOP low (0.19 V) in idle | 1.24 V, +50 mV | PASS |
| U5 UVLO | on 10.70 V, off 8.149 V; 250 µA before turn-on; PFC_STOP open in UVLO | 10.7 / 8.15 V; 200–250 µA | PASS |
| U6 ISEN latch | latched at 1.5 V; holds with ISEN back at 0; cleared only by VCC < UVLO; switching resumes | 1.5 V latch, reset by UVLO | PASS |
| U7 soft start (3 kΩ / 1 µF) | 286 kHz at start, 142.7 kHz after 3 ms, 59.13 kHz settled | 286 / 146 / 59.1 kHz [Calc] | PASS |

## 2. C2 — S3 regulation bench with the L6599A: design [Calc]/[C]

### 2.1 Oscillator scaling and the RFmin pin current
- The behavioural model used 1e8 Hz/A, which corresponds to C_F = 1.67 nF.
- At that C_F, the RFmin pin current is I = 6·C_F·f: 2.0 mA at 200 kHz. **2 mA is the absolute maximum of the pin [A].** So keeping the model scale exactly is not acceptable for hardware.
- **Chosen C_F = 1 nF.** Max pin current at the 200 kHz soft-start start: 1.2 mA. Worst case with the opto saturated: 1.68 mA.
- **Loop gain kept.** The oscillator gain rises 1.667× (1.667e8 Hz/A). R_led and R_b of the opto LED network are both scaled by 1/0.6 (2.7 k → **4.53 k**, 1 k → **1.65 k**). This scales the LED current, and so the opto collector current per cathode volt, by 0.6 at the same LT1431 operating point. The PC817 model has a linear CTR, so the scaling is exact.

| Part | Value | Basis |
|---|---|---|
| C_F (CFV) | 1 nF | pin current < 2 mA |
| R_fmin | 6.04 kΩ | f_min = 2 V/6.04 kΩ/(6·1 nF) = 55.2 kHz (model: 55 kHz) |
| R_fmax (opto collector → RFmin) | ~~1.33 kΩ~~ → **1.69 kΩ** (final, §3.2) | sets the burst point (§2.2) and limits the opto branch to ≤ 1.2 mA |
| R_SS / C_SS | 2.32 kΩ / 2.2 µF | soft start from 199 kHz (model: 200 kHz), τ = 5.1 ms (model: 5 ms) |
| C_DELAY / R_DELAY | 2.2 µF / 191 kΩ | off-time 3.5 → 0.33 V = 2.36·RC ≈ 1.0 s (doc 13 §3.2 hiccup off-time [C]) |
| LINE divider | 3 × 2.05 MΩ / 25.5 kΩ, 10 nF | off 300 V, on 380 V (B3, doc 14 §2) |
| Bootstrap | 220 nF (integrated diode) | |
| Gate resistors | 2.2 Ω external + 10 Ω driver | 15 V drive (was 12 V / 5 Ω ideal) |
| VCC | 15 V ideal source in the stage bench | aux flyback in Phase D |

### 2.2 Burst point and the opto pole (STBY)
- **Wiring.** STBY sits on the opto collector node, at V = 2 V − I_Rfmax·R_fmax (datasheet block diagram). Burst idle starts when the node falls below 1.24 V: I = 0.76 V / 1.33 kΩ = 0.571 mA.
- **Burst thresholds [Calc].** Entry at f_b = (0.331 + 0.571) mA / 6 nF = **150 kHz**; switching resumes at 144 kHz.
- **Why 150 kHz.** It is above the ≈ 108 kHz (400 V) and ≈ 125 kHz (412 V ripple top) at which the stage regulates linearly at no load (doc 13 §1.2, doc 10 §6.5). So burst acts only where linear regulation runs out (the start-up bus peak).
- **Opto pole (new, real).** With a resistor in the collector, the phototransistor's collector–base capacitance appears multiplied by its gain: pole ≈ 1/(2π·β·C_cb·R_fmax) ≈ 1/(2π·1200·19 pF·1.33 kΩ) ≈ **5 kHz** [Calc, PC817 model parameters]. This is consistent with the datasheet behaviour of the PC817 (cut-off ≈ 80 kHz at R_L = 100 Ω).
  - The behavioural bench had no such pole: the collector sat at the fixed 2 V RT pin.
  - It was expected to cost phase near crossover. **Measured by FRA (§3.3): it does not.** Full-load PM is 57–62°, against 55° in the frozen design. No compensator change is needed.
  - **Final R_fmax 1.69 kΩ (§3.2):** burst entry at (0.331 + 0.450) mA / 6 nF = **130 kHz**. Opto pole ≈ 1/(2π·1200·19 pF·1.69 kΩ) ≈ **4.1 kHz**.
- **Design trade-off.** For a fixed 150 kHz burst point and the 2 mA pin limit, the pole stays ≈ 5 kHz whatever C_F is chosen. So it is designed around rather than avoided.

### 2.3 Current sense (ISEN), lossless (datasheet fig. 28b)
- **Tank order.** The tank is re-ordered SW–L_r–L_p–C_r–GND. This is the same series tank, and it gives C_r a ground-referenced end.
- **Sense branch.** C_s 220 pF in series with R_s 43 Ω, in parallel with C_r. It carries 0.56 % of the tank current. A 1N4148 peak rectifier with 1 kΩ / 4.7 nF and a 47 kΩ discharge (τ 220 µs ≈ 12/f_min, datasheet: ≈ 10/f_min) feeds ISEN.
- **Thresholds [Calc].** V_ISEN ≈ 0.241 V/A·I_pk − V_F. The 0.8 V frequency shift is at ≈ 5.4 A peak (behavioural OCP: 5.5 A); the 1.5 V latch is at ≈ 8.3 A.
- **Dissipation.** R_s ≈ 14 mA rms → 8 mW.
- **Effect on the tank.** C_s adds 0.56 % to C_r: f_r −0.28 %.

## 3. C2 — results

Bench: `Simulation/S3_LLC/C/build_C2.py`, runner `run_C.py`, loop gain `fra_C2.py` (results in `C/fra_C2.json`). Every run finished with 0 warnings. [Sim]

### 3.1 Regression against the frozen behavioural bench (c0_reg)

| Case | L6599A bench | Frozen c0_reg |
|---|---|---|
| Full load, 400 V | V_o 23.997 V, ripple 43.4 mVp-p, f_sw 100.88 kHz, η 96.15 % | 23.998 V, 39.4 mV, 101.16 kHz, 96.21 % |
| Full load, 300 V | f_sw 67.18 kHz, V_o 23.996 V | 67.5 kHz |

- No protection acted in any regulation run: DELAY 0 V, latch 0, ISEN well below 0.8 V.
- **ISEN at full load is 0.22 V peak.** The §2.3 estimate was ≈ 0.27 V, so the real-part sense is lower than calculated. **The OCP trip point is measured and set in C4.**

### 3.2 No-load and light-load ripple; choice of R_fmax (G5, spec R5 ≤ 50 mVp-p)

**The first runs kept the full-load bus ripple at every load.** That is ±9.55 V at 100 Hz. The burst and loop locked onto it with an exact 20 ms period:
- no load: 62.9 mV (1.33 k) and 106 mV (1.69 k);
- 0.1 A: 82 mV.

This is a test artefact. The PFC ripple scales with power: 0.09 V at 2.4 W [Calc], and practically zero at no load. Reruns with the ripple scaled to the load:

| Case | R_fmax | V_o ripple | Burst duty | f_sw | Verdict |
|---|---|---|---|---|---|
| No load (1 kΩ bleed), DC bus | 1.33 kΩ | 61.8 mVp-p | 31 % | 114–160 kHz | FAIL |
| No load (1 kΩ bleed), DC bus | **1.69 kΩ** | **45.2 mVp-p** | 31 % | 113–134 kHz | **PASS** (10 % margin) |
| 0.1 A, 0.09 V bus ripple | 1.33 kΩ | 0.67 mVp-p | — (linear) | 112 kHz | PASS |
| 0.1 A, 0.09 V bus ripple | 1.69 kΩ | 0.66 mVp-p | — (linear) | 112 kHz | PASS |

**Decision: R_fmax = 1.69 kΩ.** **G5 closed.** The burst point is now 130 kHz.

The final-report value of 69 mV at no load must be replaced by these figures (pending correction to the final PDF).

### 3.3 Loop gain (series injection) with the real opto [Sim]

| Point | Crossover | PM | Frozen design |
|---|---|---|---|
| Full load, 400 V, R_fmax 1.33 k | ≈ 4.9 kHz | ≈ 62° | 5.6 kHz / 55° |
| Full load, 400 V, R_fmax 1.69 k | ≈ 4.9 kHz | ≈ 57° | 5.6 kHz / 55° |
| Full load, 300 V, R_fmax 1.69 k | ≈ 3.0 kHz | ≈ 63° | — |
| 0.1 A, 400 V, R_fmax 1.69 k | ≈ 180 Hz | ≈ 37° | 183 Hz / 39° |

How to read the table:
- Crossover and PM are interpolated log-linearly between the measured points.
- Gain at low frequency is +18…+32 dB.
- Above crossover the phase stays at −107…−124°, so there is no gain-margin issue.

### 3.4 G6: light-load step, the doc 12 criterion

PM at 0.1 A is unchanged (≈ 37°, < 45°). Doc 12 rule: "light-load step at 0.1 A: if ringing stays within ±1 % and decays → accept with evidence".

Case `g6_step`: 400 V with 0.09 V ripple, R_fmax 1.69 k. The load steps 0.1 → 0.2 A at 100 ms and back at 130 ms.

| | Result |
|---|---|
| Pre-step | 24.0167 V |
| Load up | min 24.0047 V (**−12 mV, −0.05 %**); back to ±0.5 mV within ≈ 4 ms |
| Load down | max 24.0278 V (**+11 mV**); one damped undershoot to 24.0122 V, settled within ≈ 6 ms |
| After settling | only the ±0.4 mV 100 Hz bus-ripple residue; no sustained ringing, no burst |

**Result:** the deviation is 20× inside the ±1 % (±240 mV) limit, and the response decays. **G6 is closed as an accepted deviation with measured evidence.** The PM stays at 37°; no light-load phase boost is added (value vs effort).

### 3.5 ZVS with the real 0.3 µs dead time [Sim]

Case `a_full` (400 V, 10 A), every half-bridge transition scanned by `zvs_C2.py`.
- Margin between node arrival at the opposite rail and the opposite gate reaching 4 V: **214 / 219 / 208 / 200 ns** (four sampled windows).
- V_DS at gate turn-on ≈ **−0.65 V** (body diode conducting), so every turn-on is zero-voltage.
- Measured dead time 219–237 ns (datasheet 0.2–0.4 µs [A]).

**ZVS: PASS** at full load with the L6599A dead time.

## 4. C4 — the real protection network

### 4.1 Architecture [C]

All secondary-side protection lives on one sub-circuit, `C4_secprot.sub` (real parts: LT1004-2.5 reference, LT1638 op-amps, LTC6702 comparators, 2N7002, 1N4148). It reaches the primary through **one fault opto (PC817) into the L6599A DELAY pin**, so every shutdown uses the IC's own hiccup timing (DELAY > 3.5 V stop, restart < 0.33 V [A]).

| Function | Implementation | Threshold / timing |
|---|---|---|
| CC limit (R20) | LT1638 PI amp on the 3 mΩ return shunt, OR-diode into the TL431 cathode | 15.5 A |
| Overload flag (R19) | 1 ms filtered current monitor + LTC6702 with hysteresis | ≈ 11 A on / 10.5 A off |
| Fault timer | R-C timer on VB: OL only → **3.1 s**, OL + CC → **2.05 s**; 2N7002 resets to 0 V when the load returns | R19 > 3 s, R20 2 s |
| OVP (R21) | LTC6702 on OUT1, latched into the fault OR | **30.94 V** |
| DC OK (R24) | LTC6702 with hysteresis + 10 ms close delay (fixes G2) | open 21.56 V, close 22.07 V |
| OTP (R22) | Normally-open bimetal switch on the heatsink pulls LINE low (not latched, soft restart) | 95 °C close / 85 °C open [C] |
| Input UVP (R23, G9) | L6599A LINE divider from the bus (B3) | 380 V on / 300 V off |
| Primary OCP | Lossless ISEN sense (R_SN 24.9 Ω): 0.8 V ≈ 10.5 A peak, 1.5 V latch ≈ 15.4 A | needs L_r / transformer I_sat ≥ 12 A |

**Design note: no clamp on the CC amplifier [C].** Every zener clamp tried (BZX84C7V5LY, 8V2L, 10L) stopped LTspice from finding the operating point. Without it the idle CC output sits at the LT1638 rail (≈ 11.9 V) and the OR diode stays reverse-biased. The cost is a ≈ 4 ms CC onset delay (§4.3). The clamp is a simulation-convergence issue, not a hardware one; a hardware build may add it back.

### 4.2 Timing bench C4t (no switching, real time scale) [Sim]

The protection logic is checked at **real time scale** on a bench without switching (the converter is a current source gated by the IC run state). Each case runs in 4–12 s.

| Case | Requirement | Result |
|---|---|---|
| t1 overload 13 A | trip > 3 s, auto-restart | trip **3.119 s**, off 1.030 s, second trip after restart **3.121 s** — PASS |
| t2 15 A → 10 A → 13 A | timer resets when the load returns | reset to 0 V, trip 3.120 s — PASS |
| t3 CC 16 A | trip ≈ 2 s | trip **2.040 s**, off 1.059 s, second trip 2.040 s — PASS |
| t4 OVP | 29–33 V, auto-recovery | trip **30.94 V**, hiccup, DELAY max 4.56 V (< 5 V abs. max) — PASS |
| t5 DC OK with 100 Hz ripple | no chatter | open 21.557 V, close 22.068 V after 10.03 ms, no chatter — PASS (G2 closed) |

### 4.3 Switching bench C4 (L6599A + LLC + protection board) [Sim]

Timers are time-scaled (TSC) in the long cases, as labelled.

| Case | Result | Verdict |
|---|---|---|
| p0_full (400 V, 10 A) | 23.997 V, 43.4 mVp-p, 100.9 kHz, η 96.13 % (C2: 96.15 %) | PASS |
| p1_300v (300 V bus, 10 A) | 23.996 V, no false CC, 67 kHz, η 95.4 %, ISEN pk 0.13 V | PASS |
| e1_ramp (load ramp to 20 A) | CC holds 15.4–15.5 A; onset delay ≈ 4 ms, peak 17.1 A on a 0.33 A/ms ramp; output recovers to 24 V | PASS, G3 accepted (see below) |
| e2_cc12 (1.2 Ω) | CC 15.5 A, ISEN pk 0.59 V (< 0.8 V), trip at 2 s (scaled), hiccup, no latch | PASS (R20) |
| e3b_ovp10 (opto LED open at full load) | OVP 30.97 V → hiccup, ISEN pk 0.89 V, no latch, I_Lr pk 11.7 A | PASS, **G1 closed** |
| e2s_short (10 mΩ dead short) | **L6599A latches** (ISEN 2.4 V, I_Lr 38 A) | **FAIL → §4.4** |

**G3 (CC onset overshoot).** Without the clamp the CC output must slew from 11.9 V to ≈ 6 V, so on a slow ramp the current reaches 17.1 A for about 1 ms before CC takes over. The fault timer still controls the event. Accepted as a documented deviation.

A single 20 µs spike (43 A) in e1_ramp, with the tank current unchanged at the same instant, is a solver artefact (14 084 "relaxed" warnings) and not a circuit event.

### 4.4 Open issue D-SC: latch-off on a dead output short

**Mechanism (proven in simulation):**
1. The short dumps the output capacitors (≈ 1 460 A for ≈ 200 µs). The CC amplifier saturates low, and the opto pulls STBY below 1.24 V: **burst stop**.
2. The output filter (L_f / C_f with 3 000 µF) rings; the shunt current swings negative (−15 A). The CC amplifier reads "no current" and releases quickly.
3. Switching resumes at the burst-exit frequency (≈ 116 kHz). With the output shorted, the tank is just L_r + C_r (f_r = 100 kHz): |X| ≈ 12 Ω → ≈ 21 A steady, **38 A** build-up [Calc + Sim].
4. ISEN passes 0.8 V and then 1.5 V within one or two cycles → **latch**.

**Fixes tried [Sim]:**

| Attempt | Result |
|---|---|
| STBY offset (burst boundary ≈ 156–170 kHz) | Still latches (30 A); also no-load ripple 78 mVp-p > 50 mVp-p → **rejected** |
| Anti-windup diode on the CC amp | Still latches (37.8 A) → not adopted |
| Smaller C_SS (datasheet rule) | see §4.5 |

**Datasheet guidance [A] (§7.4):** the 1.5 V latch "may occur if the soft-start capacitor CSS is too large, so that its discharge is not fast enough". The ISEN-driven discharge switch is 120 Ω.

### 4.5 C_SS selection by calculation [Calc]

The OCP response is the time for C_SS to discharge enough that the RFmin current lifts the frequency out of the dangerous band. Lifting 116 → ≥ 150 kHz needs about +0.23 mA through R_SS (2.32 kΩ), i.e. V(CSS) from 2.0 V to ≈ 1.47 V: t = 0.31 · τ_dis.

| C_SS | τ_dis = 120 Ω·C | Time to reach 150 kHz | Soft-start τ = R_SS·C |
|---|---|---|---|
| 2.2 µF (C2 value) | 264 µs | ≈ 82 µs (≈ 8 cycles) | 5.1 ms |
| 0.47 µF | 56 µs | ≈ 17 µs (≈ 2 cycles) | 1.1 ms |
| 0.22 µF | 26 µs | ≈ 8 µs (≈ 1 cycle) | 0.51 ms |

The tank current grows by ≈ 4.6 A per half-cycle in the short [Sim e2s_short], so only the smaller values can react before 1.5 V. A faster primary soft start does not change the output rise time: that is set by the secondary soft start on the TL431 reference (C_ss 0.33 µF, R18 59.4 ms [Sim S3b]); the primary soft start only limits the start-up inrush.

**Confirmation runs:** `e2s_css47`, `t08_css47`, `e2s_css22` (results in §4.6).

### 4.6 Confirmation results [Sim]

| Run | C_SS | Result |
|---|---|---|
| `e2s_short` (reference) | 2.2 µF | latch; I_Lr peak ≈ 38 A |
| `e2s_css47` | 0.47 µF | **latch** (lat = 1); I_Lr peak 38.5 A, V_ISEN peak 2.44 V; wall time 798 s |
| `e2s_css22` | 0.22 µF | **latch** (lat = 1); I_Lr peak 37.2 A, V_ISEN peak 2.27 V; wall time 1 103 s |
| `t08_css47` (cold start, 0.47 µF) | 0.47 µF | **no result**: the operating point did not converge (source stepping > 75 min); run stopped. Start-up with a smaller C_SS is therefore not verified |

**Conclusion.** A smaller C_SS does not prevent the latch: even at 0.22 µF the tank current reaches ≈ 37 A
and ISEN crosses 1.5 V within the first cycles after burst exit. The §4.5 calculation assumed that one or two
cycles of faster frequency rise are enough; in the simulation the current build-up at burst exit is faster
than the C_SS discharge can act, because the cycle-by-cycle growth (≈ 4.6 A per half-cycle) starts from the
first switching edge after the burst stop. **C_SS stays at 2.2 µF** (the value validated in C2/C4), and the
dead-short behaviour is recorded as a limitation:

* At 1.2 Ω (R20, the specified overload test) the protection works: CC, hiccup and auto-recovery PASS (§4.2).
* At a 10 mΩ dead short the simulated L6599A latches off (safe state: switching stops, output 0 V) instead of
  the specified auto-recovery. Recovery needs a power cycle (VCC below UVLO).
* Candidate fixes for real hardware (not simulated): an RC filter on ISEN plus a higher OCP threshold
  ratio; a burst-exit frequency clamp (minimum-frequency lift through the opto, not through STBY); a faster
  CC loop that does not release on the output ring (larger C on the shunt amplifier input). These need bench
  verification with real magnetics, where the tank Q and core losses also damp the build-up.

## 5. Phase C status and limitations

| Item | Status |
|---|---|
| L6599A macro, oscillator, burst, soft start, ISEN, DELAY, LINE | Unit-tested against the datasheet (§1) |
| Regulation, efficiency, ZVS, loop (G5, G6) | PASS / accepted with evidence (§3) |
| G1 (opto open), G2 (DC OK chatter) | Closed (§4) |
| G3 (CC onset) | Accepted deviation, ≈ 1 ms at 17.1 A (§4.3) |
| R19, R20 (1.2 Ω), R21, R24 timing | PASS at real time scale (§4.2) |
| D-SC dead short (10 mΩ) | **Limitation**: latches off (safe, no auto-recovery); mechanism proven; STBY offset, anti-windup and C_SS 0.47/0.22 µF tried, none cures it (§4.4–4.6). R20 at 1.2 Ω PASS |
| G7 (T08/T09/T10 with the real IC), G8 (OTP), G9 (line UVP) on the switching bench | Not re-run on the real-IC bench. Covered by the design (§4.1) and by the behavioural-model results; listed as limitations |
| Real-hardware items | dead-short fix (ISEN filter / burst-exit clamp), real short-circuit test, magnetics I_sat ≥ 12 A, thermal and EMI: future work |
