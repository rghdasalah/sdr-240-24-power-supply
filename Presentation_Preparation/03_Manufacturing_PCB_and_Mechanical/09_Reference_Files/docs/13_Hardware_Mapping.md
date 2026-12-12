# 13 — Hardware mapping and real-component architecture (Phase A, 2026-12-07) — FOR REVIEW

**Purpose.** Replace every behavioural or ideal block of the frozen simulation model with a specific real part or circuit, keep what is already valid, and decide what is re-done in Phase C. The frozen behavioural model (S1–S4) stays unchanged as the **golden reference**.

**Guiding rule (your instruction, 2026-12-07).** For every choice, weigh quality, safety/manufacturability, time, complexity and the real value of the improvement; take the simpler adequate solution.

Tags: [A] datasheet of the SDR-240, [B] component datasheet, [Sim] from logs/raw files, [Calc], [C] my engineering choice.

---

## 1. A0 diagnoses (no design files changed)

### 1.1 G4 — fast-OCP peaks vs the MOSFET rating [B]/[Calc]
- Worst simulated peak: **9.5 A** (S3c E2/E3/E4, O-S3c-5).
- IPB65R420CFD pulsed drain current: **27 A** at T_C = 25 °C [B, Infineon CFD2 datasheet, mirror copy; to be confirmed on the Infineon PDF].
- Margin: 9.5 / 27 = 35 % of the rating → **MOSFET: PASS**, no change.
- **What remains:** the resonant inductor and the transformer are not designed yet (A4). Requirement carried into A4: **L_r saturation current ≥ 10 A**, or lower peak currents through the real OCP design in Phase C (L6599A ISEN, §3.2). G4 is closed for the MOSFET; the magnetics part moves to A4/C.

### 1.2 G5 — no-load ripple [Sim, existing raw file, `Simulation/S3_LLC/A0/diag_G5.py`]
The 69 mVp-p of O-S3b-1 is **not a burst ripple**. Streaming `t08_000_cz33.raw` (80 ms, 1 kΩ bleed) shows a **slow limit cycle with a period of about 40 ms (≈ 25 Hz)**:
- switching stopped (BST = 1) for ≈ 18 ms, output decays 24.08 → 23.95 V;
- switching resumes, the loop slews f from 200 kHz down to **≈ 108 kHz** over ≈ 10 ms, the output overshoots to 24.08 V, switching stops again.
- **Full-cycle amplitude: 23.952–24.082 V = 130 mVp-p** (the 10 ms measurement window only caught part of it: the earlier 69 mV figure under-states the problem, and the "not settled" note was in fact a limit cycle).

Conclusions:
1. At 400 V and no load the power stage **can regulate linearly at ≈ 108 kHz** (consistent with S3a: 115–150 kHz open loop). Burst is not needed there; it is needed only near the 443 V start-up bus peak.
2. The limit cycle comes from the light-load loop dynamics interacting with the behavioural burst comparator (±5 % hysteresis on the frequency demand). **G5 and G6 (PM 39° at 0.1 A) are the same root cause.**
3. Measurement rule for Phase C: no-load ripple windows must span **≥ 2 limit-cycle periods (≥ 100 ms)**.
4. The fix belongs to Phase C with the real burst function (L6599A STBY pin, §3.2), not to the behavioural model.

### 1.3 L-S4-1 — integrated PFC + LLC netlist [Sim, `Simulation/S4_System/A0/`]
- At the first warning burst (1.8846888 ms), time stops advancing and **V(SGND) jumps between −4.5 V and +2 V** from one Newton iteration to the next, while the primary nodes stay put (`diag_LS41.py`).
- **Root cause (hypothesis H1):** the secondary ground SGND is tied to the rest of the circuit only through `Riso` 10 MΩ. In the stage benches, node 0 was the bus minus, so this was harmless. In the integrated netlist, node 0 is the line neutral and the primary floats behind the bridge, so the solver loses the SGND potential at rectifier commutation.
- **Fix tested on a copy:** the primary–secondary **Y-capacitor** that every offline PSU has for EMI (`Cyiso SGND PGND 2.2n`). It is a real part and belongs in the hardware anyway.
- **Result, 4 ms** (covers the baseline bursts at 1.9 and 3 ms): **0 "tolerance relaxed" warnings** (baseline: bursts from 1.88 ms), **19.9 s per simulated ms** (baseline 58 s/ms), V(PGND) min −0.3 mV (baseline −185 V), V_out 24.002 V, bus 395.5 V.
- **Result, 20 ms (the full original S4-0 window, `A0_v1_ycap_20ms`, log in `Simulation/S4_System/`):**
  - **completed in 330 s = 16.5 s per simulated ms** (baseline: timed out at 15.4 ms after 900 s, 58 s/ms);
  - **1 "tolerance relaxed" warning** (at 9.48 ms, one step) instead of 20,740;
  - V(PGND) now behaves physically (`ls41_pgnd.py`): ≥ −6.5 V in the positive half-cycle (baseline −185 V). In the negative half-cycle it follows the line, as it must with node 0 = neutral (overall min −323 V), within 16 V near the zero crossing;
  - V_out 23.998 V, 24.9 mVp-p, I_out 9.987 A, bus 387–406 V; no burst, OCP, shutdown or DC-OK event;
  - the first **integrated** efficiency and PF figures: P_in 254.9 W, P_out 239.36 W, **η 93.9 %**, **PF 0.993**. **Indicative only:** the window is 10–20 ms, half a line cycle from a pre-charged start. Measurement rule §1 of doc 06 requires ≥ 2 whole cycles after steady state, so these are not results yet. Phase D measures them properly.
  - The five "floating node … defined by .ic" warnings concern the timer capacitors inside `S3C_PROT` (current-source integrators). They are benign and disappear with the real protection circuit.
- Consequence: a 100 ms integrated run costs ≈ 30 min, so a **full integrated simulation is feasible** (Phase D). **L-S4-1 root cause confirmed.**

---

## 2. A1 — protection requirements re-checked against the datasheet [A]

| Function | Datasheet | Implication |
|---|---|---|
| Overload 110–150 % | works > 3 s, then shuts down, **auto-recovery** | timer + hiccup |
| > 150 % / short | constant-current limiting, auto-recovery, may shut down after 2 s | CC loop + 2 s timer + hiccup |
| OVP | 29–33 V, shut down, **auto-recovery** | **not** a latched shutdown |
| OTP | 95 ± 5 °C on the power-switch heatsink, recovers after cooling | **not** latched |
| Setup / rise | 650 ms / 60 ms (230 V); 1300 ms / 60 ms (115 V) | set by the bias supply start-up + soft start |
| No load | no minimum load, must be stable | burst or linear regulation at 0 A |

Every protection must be **auto-recovering**. This rules out using the L6599A latched inputs (DIS, ISEN 1.5 V) for OVP/OTP (§3.2).

---

## 3. A2/A3 — controller selection

### 3.1 LLC controller: **ST L6599A (SO16, L6599ATD)** — recommended
Datasheet DocID15308 Rev 8, saved in `Datasheet/Components/` [B].

**Why it wins on value vs effort:**
- **Same control law as our model → S3a/S3b are reused almost unchanged.** The oscillator is set by the current out of the RFmin pin at a **2 V reference** (our model: `VRT RT 0 2`), with f = 1/(3·C_F·R) (datasheet: 60 kHz at 12 kΩ / 470 pF, 250 kHz at 2.7 kΩ). Our model's 1e8 Hz/A and R_fmin = 3.64 kΩ (55 kHz) correspond **exactly** to C_F ≈ 1.67 nF [Calc]. The opto and type III compensation design carries over.
- **It has natively the functions our gaps need:**
  - **DELAY pin:** ISEN > 0.8 V charges C_DELAY with 150 µA; at 2.05 V frequency forced to maximum; at 3.5 V switching stops; restart (soft start) when it decays below 0.33 V through R_DELAY → **delayed shutdown with automatic restart (hiccup)**. This closes **G1** (opto open at full load) by design.
  - **LINE pin:** 1.24 V threshold, 13 µA current hysteresis, **not latched** → bus brown-out / LLC UVLO (**G9**, LLC side; also L-S4-3).
  - **STBY pin:** burst mode, 1.24 V with 50 mV hysteresis, acting on the feedback signal → **G5/G6** in Phase C.
  - **PFC_STOP:** open-drain output to stop the PFC during burst and faults.
  - Integrated bootstrap diode (synchronous DMOS), 600 V floating driver, 0.3/0.8 A gate drive.
  - Dead time **0.3 µs typ. (0.2–0.4)** vs 250 ns in the model → ZVS must be re-checked in C (S3a margins: 158 ns transition at no load).
- **Status:** L6599ATD **Active** (ST product page / distributors).
- **Model:** ST offers models for SIMetrix/SIMPLIS (eDSim) and reportedly encrypted ones; **no LTspice model**. → a **datasheet-based macro-model** of the L6599A pins (§5).

**Alternatives considered (not recommended):**
- onsemi NCP1399, TI UCC256404 (current-mode / hybrid hysteretic control): better light-load and burst behaviour in theory, but a different control law → **S3b redesigned from scratch**, no LTspice models either, more design time. The extra value does not justify it for this project.
- Keeping a purely behavioural controller: rejected (not manufacturable).

### 3.2 Real protection architecture (all auto-recovering)

| Function | Implementation (real parts) | Replaces |
|---|---|---|
| Voltage loop | LT1431 + PC817 type III, existing values (C_z 3.3 nF), retuned for the L6599A in C | unchanged topology |
| CC (> 150 %) | Existing secondary CC loop: 3 mΩ shunt + op-amp PI, diode-OR into the LT1431 cathode (S3c D1, real-implementable) | behavioural op-amp → real op-amp |
| Overload 3 s / CC 2 s timers | Secondary dual comparator + two RC timers (S3c logic, now with real parts) → **fault opto #2** → injects into the L6599A **DELAY** pin above 3.5 V → stop → restart after R_DELAY·C_DELAY decay (off-time ≈ 1 s [C]) | `S3C_PROT` timers and latch |
| OVP 31 V | Separate divider + TL431/comparator → same fault opto #2 → DELAY → hiccup | behavioural comparator |
| Fast primary OCP | ISEN 0.8 V (frequency shift + DELAY timing) sized above the 15 A peak; 1.5 V latch only as last resort for a failure inside the converter | behavioural frequency floor (G4, O-S3c-5) |
| OTP 95 °C | **Normally-open bimetal thermal switch 95 ± 5 °C** on the LLC/PFC heatsink pulling the L6599A **LINE** pin low (not latched; resets when cooled; tolerance matches [A]) | not modelled (G8) |
| Bus UVLO (LLC) | L6599A LINE divider from the bus (start ≈ 360 V, stop ≈ 300 V [C]) | none (G9, L-S4-3) |
| AC brown-out (PFC) | LT1248 ENA from a filtered line-sense divider (on ≈ 80 VAC / off ≈ 72 VAC [C]); **ENA threshold and hysteresis to verify in the LT1248 datasheet (Phase B)** | none (G9) |
| PFC stop in burst/fault | L6599A PFC_STOP (open drain) wired to LT1248 ENA | none |
| DC OK | Comparator on V_out (0.90/0.92 V_set) + RC delay ≈ 10 ms + signal relay | behavioural (G2 closed by the RC) |
| Primary–secondary | 2 optos (feedback, fault), **Y-cap 2.2 nF SGND–PGND**, reinforced transformer insulation (3 kVAC, R26) | ideal isolation (D8) |

Thermal switch instead of an NTC + comparator: zero design and test effort, tolerance equal to the datasheet's ±5 °C. NTC only if a precise threshold were needed; it is not.

### 3.3 PFC controller: **keep LT1248** — recommended
- In production [B, analog.com], real LTspice model, already designed, validated and frozen in S2.
- The S2 open items (G10, G11, G12) and the PFC side of G9 are real-hardware issues → fixed in Phase B on this part.
- Replacing it would re-open the whole S2 for no requirement gain.

---

## 4. A4 — blocks that do not exist in the model yet

| Block | Recommendation | Value-vs-effort reasoning |
|---|---|---|
| **Auxiliary / bias supply** (today: ideal 15 V and 12 V) | Small **standby flyback (~3 W) with an integrated off-line switcher** and a **catalog transformer** from a vendor reference design; two outputs: ≈ 15 V primary (VCC of LT1248 + L6599A, UVLO 10.7/8.15 V [B]) and ≈ 12 V secondary (op-amps, comparators, opto LEDs) | Keeps the secondary protections powered during a short (an aux winding on the main transformer collapses then); the 650 ms setup delay comes naturally. Modelled in the system sim as sources with a start-up delay and UVLO, stated as such; its own correctness comes from the vendor reference design. Part choice in Phase C. |
| Gate drive | L6599A integrated drivers + bootstrap; LT1248 driver as today | no extra parts |
| **Resonant inductor L_r** 65 µH | **Discrete** inductor (custom or catalog), I_sat ≥ 10 A (G4) | Integrating L_r into the transformer leakage saves a part but makes the transformer harder to specify and reproduce |
| **Transformer** n = 8, L_m 320 µH, centre-tapped | Custom winding spec for a magnetics vendor: core, turns, gap, triple-insulated wire for 3 kVAC, leakage target | needed for manufacturing in any case |
| PFC choke 700 µH | Custom/catalog powder core, I_sat from S2 peak current | |
| Heatsinks | Sized from the loss budget (doc 07) [Calc]; mounting fixes the mechanical layout early | needed for 3D and PCB outline |

---

## 5. A5 — model strategy

| Part | Model used in simulation | Validation |
|---|---|---|
| LT1248, MOSFETs, diodes, LT1431, PC817 | Existing vendor/LTspice models | already validated in S1–S3 |
| **L6599A** | **New datasheet-based macro-model** (pins: RFmin/CF oscillator, CSS, DELAY, ISEN with 250 ns LEB, STBY, LINE, DIS, PFC_STOP, UVLO, 0.3 µs dead time). Built from the existing behavioural VCO, restructured to pin-accurate behaviour | Unit benches against the datasheet table: f at 12 kΩ/470 pF = 60 kHz, 2.7 kΩ = 250 kHz; DELAY 150 µA, 2.05/3.5/0.33 V; LINE 1.24 V + 13 µA; STBY 1.24/1.29 V |
| Op-amps / comparators / TL431 | Parts that have LTspice models (ADI parts preferred) | standard models |
| Aux flyback | Ideal sources + start-up delay + UVLO (stated) | vendor reference design |
| Thermal switch | Behavioural switch on a temperature input (stated) | datasheet threshold |

**Why a macro-model and not a vendor model:** the vendor model is not available in LTspice, and transistor-level IC models would also make the integrated run much slower. One validated macro serves both the stage benches and the system simulation.

---

## 6. Re-assignment of the 12 gaps

| Gap | Status after Phase A | Where it is closed |
|---|---|---|
| G1 opto open at full load | **solved by design** (L6599A DELAY hiccup + fault opto) | C (verify) |
| G2 DC OK chatter | solved by design (RC delay) | C (verify) |
| G3 CC overshoot | CC loop kept; retune with real op-amp | C |
| G4 OCP peaks | **MOSFET PASS (35 % of rating)**; L_r I_sat ≥ 10 A requirement | A4 / C |
| G5 no-load ripple | **root cause found: 25 Hz limit cycle, 130 mVp-p** | C (STBY burst + light-load loop) |
| G6 PM at 0.1 A | same root cause as G5 | C |
| G7 R6/R18/R25 at 3.3 nF | re-run on the real design | C |
| G8 OTP | solved by design (thermal switch → LINE) | C (logic check) |
| G9 brown-out | solved by design (LINE for the bus, ENA for the line) | B (PFC), C (LLC) |
| G10 PFC wind-up / 115 V recovery | real LT1248 issue | **B** |
| G11 inrush 54.6 vs 81.3 A | real front-end issue | **B** |
| G12 DC input, 47/63 Hz | tests | **B** |
| L-S4-1 integrated netlist | **root cause found and fixed (Y-cap)**, see §1.3 | D |

## 7. Next phases (updated)

- **B — S1/S2 real-part fixes** (G10, G11, G12, PFC brown-out via ENA), with an S2 regression.
- **C — S3 with the L6599A:** macro-model and unit benches; port S3a/S3b (C_F, R_fmin, ZVS at 0.3 µs dead time); real protection network; STBY burst and light-load loop (G5/G6); S3c test cases as regression (G1–G3, G7, G8); stage run kits.
- **D — integrated system simulation** with the Y-cap fix, system run kit.
- **E — KiCad manufacturing package. F — FreeCAD 3D.**

## 8. Decisions needed from you

1. L6599A as LLC controller (vs NCP1399/UCC256404).
2. Keep LT1248.
3. Protection architecture of §3.2 (fault opto → DELAY hiccup; thermal switch → LINE).
4. Standby flyback for bias power (vs aux windings).
5. Discrete L_r.
