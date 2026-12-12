# 11 — Project status and next-step recommendation (2026-12-04; S4 executed as a one-way stage cascade, §6)

**Starting point.**
- S1 is complete.
- S2 (PFC) is frozen.
- S3a, S3b and S3c (LLC) are complete and frozen. By user decision (2026-12-04), the S3c protection design receives no further features or changes. Its open issues (O-S3c-1…5) stay as documented limitations (doc 10 §10.6–10.7).

The recommendation below adds no features and does not reopen any frozen stage.

Tags: [A] = datasheet; [Calc] = hand calculation; [C] = my engineering choice; [D] = datasheet does not specify; [Sim] = simulation.

## 1. Requirement coverage today

> **Superseded (2026-12-04).** This table is the pre-S4 snapshot that motivated §2. The final status is the requirement comparison in **doc 06 §3** and §6 below.

| Req. | Requirement [A] | Evidence so far | Level | Still needed |
|---|---|---|---|---|
| R1, R2 | 24 V ±1 % at 10 A | 23.998 V at 10 A, 400 V bus with injected 100 Hz ripple (S3b, C0) [Sim] | LLC stage | **System confirmation (S4)** |
| R3, R8 | 0–10 A, load regulation ±1 % | ±0.05 % (S3b) [Sim] | LLC stage | — |
| R4, R19, R20, R21, R24 | Peak load, overload, CC/short, OVP, DC OK | S3c [Sim], with documented limitations | LLC stage | — (frozen) |
| R5 | Ripple ≤ 50 mVp-p | 39–44 mVp-p loaded with a **modelled** 19.1 Vp-p bus ripple (S3b); no load 69 mVp-p (O-S3b-1) | LLC stage | **Confirmation with the real PFC bus ripple (S4)**, the main integration risk |
| R6 | 24–28 V adjust | 28 V regulates (S3b) | LLC stage | — |
| R7, R9 | Line regulation ±0.5 %; 88–264 VAC | PFC bus 398.1–400.2 V at 88–264 VAC (S2) | PFC stage | **System at 88 V (9 A) and 264 V (S4)** |
| R12, R14 | PF; AC input current | PF 0.9932 / 0.9993; I_in 1.124 / 2.325 A, measured with a constant-power sink (S2) | PFC stage | **System with the real LLC load (S4)** |
| R13 | η 94 % typ. | Front end + PFC 97.4 % at 230 V (S2) [Sim]; LLC 96.3 % (S3a), excluding core loss ≈ 1.3 W [C] and gate drive [Sim] | Stages | **System η (S4).** Product of the stages: 0.974 × 0.963 ≈ 93.8 % before core loss and housekeeping [Calc] |
| R15, R16 | Inrush, leakage | 54.6 A; 0.200 mA (S1) | Front end | — (the 81.3 A seen in T02 is open, limiter study on hold) |
| R17 | Hold-up ≥ 20 ms | — | — | **System (S4/S5)** |
| R18 | Rise time ≈ 60 ms | 59.4 ms (S3b) | LLC stage | System start-up is blocked by the frozen PFC start-up item (doc 09 open item 1); the stage result is cited |
| R25 | Transient response | ±0.7 % load step (S3b) | LLC stage | — |
| R10, R11 | DC input; 47/63 Hz | — | — | Optional |
| R22, R23 | OTP; input UVP | Not modelled | — | **Not proposed** (would add features) |
| R26–R28 | Isolation, environment, derating | Out of scope / applied in the test loads | — | — |

**Conclusion.** Every remaining requirement that the stage benches cannot settle depends on one thing: **the real PFC bus feeding the real LLC**. That is stage S4.

## 2. Recommended next step: S4 integration with a minimal test set

**Build (no new design):**
- `build_S4.py` assembles the **frozen netlists as text**, as `build_S3c.py` already does with S3b:
  - S2 front end + PFC, with its constant-power DC-DC sink removed;
  - S3c LLC with protections included and idle, with its ideal bus source removed.
- No `.asc` hierarchy is needed. The netlist route is faster and keeps each frozen stage byte-for-byte identical, checked by diff as in S3c.
- Start from the regulated state using `.ic`: bus 400 V, the LLC operating point from S3b, and the PFC voltage-loop initial values from S2. This avoids the frozen PFC start-up wind-up item.

**Settings.**
- 40 ns maximum step: the LLC requires it (S3c calibration).
- Alternate solver: S2 requires it.

**Runtime.**
- Stage costs measured so far:
  - LLC ≈ 4 s per simulated ms in steady state (C0: 50 ms in 203 s); up to ≈ 12 s per ms in faults;
  - PFC ≈ 1.1–1.4 s per ms (S2 T01: 200–240 ms in 4.3–5.4 min); 3.7 s per ms at 264 V.
- **Combined cost unknown; measured first** with one 20 ms smoke run. Estimate: 5–8 s/ms, so about 8–15 min for 100 ms (5 line cycles).

| Run | Content | Requirements | Est. wall |
|---|---|---|---|
| S4-0 | Smoke: 230 VAC, 10 A, 20 ms; netlist diff vs the frozen stages; cost per ms | — | 3–5 min |
| T05 | 230 VAC / 50 Hz, 10 A, 5 line cycles (measure the last 2) | R1, R2, R5, R12, R13, R14 | 8–15 min |
| T06 | 115 VAC / 60 Hz, 10 A | R1, R5, R12, R13, R14 | 8–15 min |
| T07a / b | 88 VAC at 9.0 A (derating); 264 VAC at 10 A | R7, R9, R28 | 2 × 8–15 min |
| T12a / b | Hold-up at 230 and 115 VAC: AC removed at a zero crossing, run until V_out < 23.76 V or for 40 ms | R17, R24 (DC OK opening) | 2 × 8–12 min |

**Total ≈ 1–1.5 h of simulation, run strictly one at a time with a process check before each batch.**

**Stop rule.** If S4-0 shows more than about 15 s per simulated ms (more than 25 min per test), I stop and report before running the test set. The fallback in doc 05 §5 is to keep the stage-level evidence and give system η, PF and ripple as [Calc] combinations of the stage results, labelled as such.

## 3. Not recommended now, and why

- **S3d synchronous rectification.** This is an added feature.
  - Doc 07 forecast ≈ 92.4 % for Schottky rectification [Calc].
  - The measured stage efficiencies (§1) already point to ≈ 93–94 % [Calc].
  - S4 will give the measured number. Report it against 94 % with a loss breakdown and the doc 07 SR forecast [Calc], instead of building S3d.
- **OTP (R22) and input UVP (R23).** These are new protection features, excluded by the user decision.
- **System-level start-up (T13 at system level), system-level overload/short, and load steps.**
  - These are already verified at stage level (S3b, S3c).
  - System start-up would expose the frozen PFC start-up item.
  - Cite the stage results and list them as limitations.
- **DC input (R10) and 47/63 Hz (R11).** Optional. Each is one more T05-type run (about 10–15 min) if time allows after S4. They are not needed for the main comparison.
- **Reopening the PFC transient items, the limiter study or the S3c open issues.** Frozen or on hold by user decision.

## 4. After S4: S6 reporting

- Fill doc 06 §3 (the R1–R28 comparison table, still empty) **only from logs**, with each row tagged system or stage level.
- Add the key waveforms, the loss breakdown and the list of limitations, collected from docs 08–11.
- S5 is reduced to the S4 hold-up runs plus the cited stage results; no extra S5 bench is proposed.

## 5. S4-0 smoke run result [Sim] (2026-12-04): stop rule triggered

**Bench.**
- `Simulation/S4_System/build_S4.py` assembles the frozen netlists.
- Every edit of a frozen-stage line is asserted in the script and listed in `integration_check_s4_0_smoke.txt`:
  - S2 constant-power sink removed;
  - LLC ideal bus source removed;
  - LLC power ground moved to PGND;
  - name clashes renamed;
  - hold-up switch-off term added to the line source.
- None of the 130 element names is duplicated.

**Result.**
- **Timed out at 900 s after 15.43 ms of simulated time**, about 58 s per simulated ms.
- The 15 s/ms stop rule in §2 applies, so no test was started.
- Log: `Results/Logs/S4_s4_0_smoke_FAILED_20261204-0856.log`. The partial raw file is kept.

**Where the cost comes from.**
- The integrated bench takes about **74 k time points per simulated ms**, against about 25 k for the LLC alone (40 ns maximum step), and each point is much more expensive (larger circuit, LT1248 model, alternate solver).
- Outside the warning bursts the cost is still about 50 s/ms.
- So a 100 ms test would take about **85 min**, and the six-test set about **8–9 h**.

**Electrical sanity over 0–15.4 ms** (from the pre-charged state; not a steady-state measurement):
- V_OUT 23.99–24.01 V;
- bus 388–406 V (≈ 18 Vp-p, consistent with the 19.1 Vp-p assumed in S3b);
- sine-shaped input current;
- no fast OCP, burst or shutdown.

**Unresolved numerical issue.**
- The run logged **20,740 "tolerance relaxed" warnings** in bursts (≈ 1.9, 3, 4.5, 6.5 and 14.5 ms).
- They coincide with excursions of V(PGND) (down to −185 V during the positive half-cycle, where the bridge should hold it near 0 V) and with dips of the bus minimum to 363–379 V.
- Neither S2 nor S3c showed this alone. It is **not assessed as physical**: it is recorded as an integration/convergence issue of the combined netlist.
- No design change was made.

**Assessment (user decision, 2026-12-04).**
- The convergence issue of the integrated netlist is recorded as an **unresolved limitation (L-S4-1)**.
- It was not investigated further: not essential to the agreed tests.
- The integrated route is replaced by option 1 (§6).

## 6. S4 executed as a sequential, one-way coupled stage cascade (option 1, user decision 2026-12-04) [Sim]

### 6.1 Method

- **This is a sequential, one-way coupled validation, not a fully integrated simultaneous simulation.**
- Each stage is simulated with its frozen netlist. The PFC result is then handed to the LLC as a recorded stimulus.
  - **Step 1 (PFC, S2 frozen).** The S2 runs use a constant-power sink (DC-DC input power).
    - Line cases: the existing T01 runs (`S2_T01_Steady_c1..c4`).
    - Hold-up: new runs, edited only in their stimuli (below).
  - **Step 2 (LLC, S3c frozen).** V(BUS) − V(PGND) from step 1 is resampled on a 0.5 µs grid and drives the LLC bench as a PWL source, `VBUS BUS 0 PWL file=… Rser=10m`.
    - This line is the **only** change to the frozen S3c netlist (asserted in `cascade_S4.py`). Measurement lines are added.
    - Start: from the S2 measurement window (t = 8/f_line), with the LLC `.ic` of S3b; 40 ns maximum step; alternate solver.
    - Measurement: the last full line cycle of a 50 ms run. The window-to-window drift of V_out is ≤ 0.03 mV.
- **Operating-point consistency, particularly at 88 VAC.**
  - The S2 sink was 250 W in every case except 88 VAC, where it was 225 W: input derating to 90 %, doc 02a.
  - The LLC replays therefore use 10 A (RL = 2.4 Ω), and 9 A (RL = 24/9 Ω) at 88 VAC.
  - The measured LLC input power is within **0.44–0.55 %** of the S2 sink in every case: 248.8–248.9 W against 250 W; 223.8 W against 225 W at 88 VAC.
  - The S2 PF, I_in, THD and front-end efficiency are therefore those of the actual LLC load, within this margin.
- **Hold-up stimulus.** The edits apply to copies of the frozen S2 T03 netlists, c2 at 230 V and c4 at 115 V. All are asserted in `holdup_S4.py`, with diffs kept as `netlist_diff_T03c*_vs_s4h_pfc*.txt`:
  - `kstep = 1` (no load step);
  - the line voltage multiplied by `(t < toff)`, with toff = 8/f_line at a positive-going zero crossing;
  - the stop time and the measurements.
  - The PFC design is unchanged.

### 6.2 What this approach captures and what it cannot capture

**Captured:**
- The real PFC bus as the LLC sees it, at each line voltage:
  - 100/120 Hz ripple amplitude and shape;
  - 100 kHz PFC switching ripple, down to 0.5 µs resolution;
  - bus level and the slow drift at 115/88 VAC.
- The resulting output voltage, ripple, frequency excursion and LLC stage efficiency.
- The bus decay after AC removal, set by the bulk capacitor and the load, with the LLC regulating through it: hold-up time and the frequency floor.

**Not captured:**
1. **LLC input-current ripple acting back on the bus.**
   - The S2 sink draws a smooth current I = P/V. The real LLC draws a 100 kHz half-bridge current from the bulk capacitor.
   - The extra ESR ripple is small: ESR 0.3 Ω, so a few hundred mV, against a 13–20 Vp-p bus ripple [Calc]. It is not in the replayed bus.
2. **Dynamic PFC–LLC interaction.**
   - The S2 sink is an ideal constant-power load. Its negative incremental resistance interacts with the PFC voltage loop.
   - The real LLC is constant power only inside its loop bandwidth (crossover about 5.6 kHz, S3b), which is far above the PFC voltage loop.
   - The approximation is good for steady state. Loop interaction and transients across both stages are **not verified**.
3. **System-level start-up, load steps, overload and short.**
   - These were not run on the cascade. The stage results (S3b, S3c) are cited.
   - The PFC start-up item stays frozen (doc 09).
4. **Sub-0.5 µs content of the bus, and what the S2 "bus ripple p-p" contains** (corrected 2026-12-04 in the final consistency check; analysis of the recorded raw files: `Simulation/S4_System/bus_ripple_decomp.py` → `bus_ripple_decomp.txt`).
   - The S2 bus ripple p-p (raw samples over 4 cycles: 27.70 / 19.06 / 34.35 / 18.83 Vp-p at 115 / 230 / 88 / 264 V) includes three parts:
     - the line-frequency ripple;
     - the 100 kHz PFC switching ripple;
     - isolated single-sample edge spikes.
   - The low-line runs also include the window drift (+4 V over the 4 cycles at 88 V).
   - **The line-frequency component** (p-p of 10 µs averages, per cycle) is **9.5–10.2 Vp-p at 115/88 V and 11.5–11.6 Vp-p at 230/264 V.**
   - The replay (0.5 µs grid) keeps the line-frequency and switching ripple: 13.4–19.8 Vp-p in the measured cycle. It drops only the sub-0.5 µs spikes.
   - The replay keeps everything at ≥ 0.5 µs. The LLC loop cannot respond to sub-µs spikes, so the effect on output ripple is assessed as negligible [C]. It is not verified.
   - The S3b ripple test, with its modelled 19.1 Vp-p, 100 Hz sine, was therefore conservative. It took the raw 230 V p-p as if it were all line-frequency ripple, about 1.7× the real 100 Hz component. It gave 39–44 mVp-p, against 25–29 mVp-p here.
   - The doc 10 §8.6 open item "low-line ripple not simulated (≈ 65 mVp-p expected at 88 VAC)" is now covered at system level: **27.8 mVp-p at 88 VAC, 9 A** [Sim]. The earlier estimate assumed a larger line-frequency bus ripple.
5. **Input-side effect of LLC losses.**
   - The S2 efficiency was measured at 250 W (225 W) of sink, against the LLC's 248.8 W (223.8 W). The 0.5 % difference is ignored.
6. **T01 bus drift at low line.** The S2 T01 bus was still drifting by +2.96 V (115 V) and +5.49 V (88 V) between its two 4-cycle windows. The replayed bus contains that drift.
7. **T01 runs predate the separate OVP divider** (0.16 W). They differ from the final S2 netlist only by that divider. The hold-up runs use the final T03 netlists.
8. **Hold-up line removal.**
   - After toff the source is 0 V behind 0.05 Ω + 20 µH, i.e. a short at the source rather than an open.
   - The bridge blocks the bus from it, so the bus decay is not affected. Only the input-filter discharge differs.
9. **Hold-up load model.**
   - In the PFC run the sink stays at 250 W for the whole decay.
   - The LLC replay confirms it draws 248.6–248.9 W while regulating, so the decay is consistent up to the 23.76 V crossing.
   - After that crossing the real load would fall, so V_out after that point is pessimistic.

### 6.3 Results (full table: `Results/Tables/S4_results.md`, generated from the logs by `report_S4.py`)

**Measured stage values [Sim]:**

| Case | V_out [V] | Ripple [mVp-p] | LLC η [Sim] | Front end + PFC η [Sim] (S2) | PF / I_in [A] (S2) |
|---|---|---|---|---|---|
| 230 VAC / 50 Hz, 10 A | 23.9979 | 25.4 | 96.21 % | 97.42 % | 0.9932 / 1.124 |
| 115 VAC / 60 Hz, 10 A | 23.9980 | 29.1 | 96.17 % | 94.39 % | 0.9993 / 2.325 |
| 88 VAC / 60 Hz, 9 A | 24.0001 | 27.8 | 96.31 % | 92.17 % | 0.9995 / 2.843 |
| 264 VAC / 50 Hz, 10 A | 23.9979 | 24.9 | 96.17 % | 97.72 % | 0.9902 / 0.979 |

**Calculated overall efficiency [Calc]** (not measured; the product of the two measured stage efficiencies):

| Case | Product of stage η [Calc] | Including 2.3 W not simulated [Calc] |
|---|---|---|
| 230 VAC | **93.73 %** | 92.87 % |
| 115 VAC | 90.77 % | 89.94 % |
| 88 VAC | 88.77 % | 87.87 % |
| 264 VAC | 93.98 % | 93.12 % |

- The 2.3 W not simulated are transformer core loss (≈ 1.3 W) and housekeeping (≈ 1.0 W), both estimates from doc 07 [C].
- No simulation contained both stages at once, so there is **no directly measured overall efficiency**.

**Line regulation:** 23.9979–24.0001 V over 88–264 VAC, **±0.005 %** (criterion ±0.5 %) [Sim]. This includes the 9 A/10 A load difference at 88 VAC.

**Hold-up (T12) [Sim]:**

| | 230 VAC | 115 VAC |
|---|---|---|
| AC removal to V_out < 23.76 V | **39.5 ms** | **39.1 ms** |
| Bus 20 ms after AC removal | 322.6 V | 320.9 V |
| V_out 20 ms after AC removal | 23.99 V | 23.99 V |
| Bus at loss of regulation | 223.0 V | 223.1 V |
| f_sw at loss of regulation | 55 kHz floor | 55 kHz floor |
| DC OK, 40 ms after AC removal | still closed (V_out 23.56 V) | still closed (V_out 23.36 V) |

- Plausibility checks:
  - Energy check: ½·180 µF·(V_off² − V_20ms²)/20 ms = 250.4 W [Calc], equal to the sink.
  - At a 300 V bus the LLC runs at about 67–68 kHz, matching the S3b point op4 (300 V, 10 A: 67.5 kHz).
  - The OCP never acted (I_Lr ≤ 4.2 A, threshold 5.5 A).
- **Below 300 V the LLC is outside its design envelope** (doc 10 point P2); ZVS was not checked there.
  - The robust statement is that the 20 ms requirement is met with the bus still above 300 V.
  - The hold-up time follows from the 180 µF bulk capacitor chosen in S2 [C]. It is not tuned to the datasheet's 20 ms typical.

### 6.4 Runs and runtimes (strictly sequential, process check before each batch)

| Run | Wall [s] | Log | Warnings |
|---|---|---|---|
| LLC replay 230 / 115 / 88 / 264 VAC | 289 / 278 / 347 / 240 | `S4c_r{230,115,88,264}_*.log` | 5 floating-node .op warnings each. The same 5 appear in the frozen S3c C0 log (timer integrator nodes defined by `.ic`, idle in these tests). No convergence warnings. |
| PFC hold-up 230 / 115 VAC | 286 / 238 | `S4h_pfc{230,115}_*.log` | none |
| LLC hold-up replay 230 / 115 VAC | 503 / 435 | `S4h_llc{230,115}_*.log` | as above |

**Total ≈ 43 min of simulation.** PWL conversion took about 4 s per case.

- The 115 VAC hold-up was added to the plan because doc 06 T12 lists both lines. It cost 11 min.
- All raw files, PWL files, netlists and logs are kept in `Simulation/S4_System/` and `Results/Logs/`.

### 6.5 S4 limitations (in addition to §6.2)

- **L-S4-1 (unresolved).** The integrated PFC + LLC netlist (S4-0 smoke, §5):
  - is about 58 s per simulated ms;
  - logged 20,740 "tolerance relaxed" warnings;
  - showed V(PGND) excursions to −185 V.
  - It is not investigated further, by user decision. No system-level result in this project comes from a simultaneous simulation of both stages.
- **L-S4-2.** System η, PF and I_in are stage results combined under the one-way assumption. The overall efficiency is [Calc] only.
- **L-S4-3.** Hold-up below a 300 V bus is outside the LLC design envelope (ZVS not checked). DC OK opening after AC removal was not reached within the 40 ms run.
