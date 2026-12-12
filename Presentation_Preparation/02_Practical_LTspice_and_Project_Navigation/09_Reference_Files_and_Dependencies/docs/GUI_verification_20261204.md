# LTspice GUI verification of the final circuit files (2026-12-04)

**Scope and method.**
- Each file was opened and run in the user's LTspice 26.1.1 GUI (PID 25308, through the LTspice MCP bridge), one at a time.
- No batch jobs ran in parallel.
- **Copies of the frozen files** were used, in `Simulation/Verify_GUI/`. They are byte-identical to the originals, with hashes in `copies_sha256.txt`. This way no existing `.raw`/`.log` result was overwritten.
- No design file, component value or result was changed.
- Three schematic copies carry a `_v` suffix (same bytes) because the first open of the un-suffixed copy happened before the NTC symbol was available (D-V1).
- All new outputs are in `Simulation/Verify_GUI/`.

## 1. Checklist

| Stage | File opened in LTspice GUI | Type | Netlist from GUI | Run in GUI | Result vs documented / archived | Verdict |
|---|---|---|---|---|---|---|
| S1 | `S1_T01_Inrush.asc` | schematic | OK, identical to the batch netlist | Yes, 14.3 s, 4 steps, no warnings | I_bulk,pk 42.76 / 20.90 / 54.58 / 26.82 A; I_in,pk 42.97 / 20.98 / 81.96 / 40.79 A; V_bus,pk 322.8 / 160.4 V; T_NTC 29.4 / 26.1 / 29.8 / 26.2 °C. Equal to `S1_results.md` | **PASS** |
| S1 | `S1_T02_Leakage.asc` | schematic | OK, identical | Yes, 10.5 s, no warnings | I_leak 0.1995 / 0.1661 / 0.1828 mA. Equal to `S1_results.md` (0.200 / 0.166 / 0.183) | **PASS** |
| S2 (final PFC) | `S2_T03_LoadStep.asc` | schematic | OK (error code 0). Same element values as the frozen `S2_T03_LoadStep_c2.net` | Not run as a schematic (4 stepped cases ≈ 30 min) | — | Netlist **PASS** |
| S2 (final PFC) | `S2_T03_LoadStep_c2.net` (230 V / 50 Hz, 250 → 125 W) | netlist generated from that schematic | — | Yes, 373.9 s, no warnings | V_bus before step 399.585 V; max 429.69; min 393.68; end 405.31 V; V_AOUT 3.522 → 2.851 V; I_L,max 8.507 A; V_DS,max 430.92 V. **Identical to all printed digits** to `Results/Logs/S2_T03_LoadStep_c2_20261203-1347.log` | **PASS** |
| S3a | `S3_T04_c1.asc` (gain sweep, 14 points) | schematic | OK (error code 0) | Not run (≈ 26 min) | — | Netlist **PASS**; run not verified |
| S3a | `S3_T04_s3b.asc` (power-stage template used by the S3b/S3c builders) | schematic | OK (error code 0); power-stage lines identical to the frozen S3c netlist | **Run refused by LTspice**: `.step param fsw list 100000` gives "This results in only one step" | — | **Discrepancy D-V2** |
| S3b (frozen, C_z 3.3 nF) | `S3b/S3b_adopted_reference.net` | netlist (no `.asc` exists, D-V3) | — | Yes, 160.4 s, 0 warnings | V_OUT 23.9979052 V; ripple 39.3219 mVp-p; I_o 9.98664 A; f_sw 101.160 kHz (89.6–111.8); V_K 7.2497 V; P_bus 248.696 W. **Identical to all printed digits** to `S3_T08_t08_100_cz33_20261203-2100.log` | **PASS** |
| S3c (frozen protections) | `S3c/e3a_ovp0.net` (no-load OVP, SCALED TEST TSCALE 0.01) | netlist (no `.asc` exists, D-V3) | — | Yes, 318.3 s. 5 floating-node `.op` warnings, the same as the archived run; no errors | OVP trip at 17.033 ms (archived 17.030 ms), OVS 2.5008 V (threshold 2.5 V ≙ 31.0 V); restart 10.00 ms later (1 s × TSCALE) in both | **PASS**, with numerical difference D-V4 |
| S4 cascade | `S4_System/s4c_*.net`, `s4h_*.net`, `bus_*.pwl` | netlists + PWL | Static check only, not re-run (runs done today in batch, logs `S4c_*`, `S4h_*`) | — | See §3 | **PASS** (static) |

## 2. Frozen-design checks (static, on the files actually simulated)

| Item | Expected (docs) | Found | Verdict |
|---|---|---|---|
| S3b compensator | R_z 120 k, **C_z 3.3 nF**, C_p 22 p | `Rz K ZZ 120k`, `Cz ZZ REF 3.3n`, `Cp K REF 22p` in the S3b reference, C0 and E3a netlists | PASS |
| S3b reference = simulated case | identical to `t08_100_cz33` | 0 differing non-comment lines | PASS |
| S3c protection subcircuit | sha256 `0f38cd9c689acd06…` | `0f38cd9c689acd06501f4d70bc80ef95299b738b368c7af2e51e6ed71668bdb7` | PASS |
| F1 tracking clamp | `Bcch VCH SGND V=V(K,SGND)+0.3` | present in C0 and E3a | PASS |
| F2 qualifier with smooth cap | `BQ … min(1, max(0, (1.2-V(CQ,G))/0.1))` | present in `S3c_prot.sub` line 34 | PASS |
| Thresholds | overload 11 / 10.5 A; OVP 2.5 V tap at 31 V; DC OK 0.90 / 0.92 | `BOL` 11 / 10.5; OVS comment 2.5 V ≙ 31.0 V; `BDK` 0.92 / 0.90 | PASS |
| LLC power stage | L_r 65 µH, C_r 39 nF, L_m 320 µH, n = 8, IPB65R420CFD, RB238NS100 | schematic netlist and frozen C0 netlist: all 15 power-stage lines identical | PASS |
| S2 final PFC | separate OVP divider 1 MΩ / 19.1 kΩ; LT1248; 100 kHz (15 k / 1 n); 180 µF; alt solver | present in the `S2_T03_LoadStep.asc` netlist | PASS |

## 3. S4 cascade setup (static verification; it is a sequential one-way cascade, **not** an integrated PFC–LLC simulation)

- **`s4c_r230.net` vs the frozen `S3c/c0_reg.net`.** The only circuit change is
  `VBUS BUS 0 SINE(400 9.55 100) Rser=10m` → `VBUS BUS 0 PWL file=".../bus_r230.pwl" Rser=10m`.
  - Other differences: the window TW 0.01 → 0.02, one comment line and 4 added `.meas` lines.
  - r115 and r264: 11 changed lines. r88: 13 (RL = 2.66667 Ω = 24/9 Ω for 9 A, and TW = 1/60 s).
  - Hold-up netlists: 37 lines, because the S3b measurement block is replaced by the hold-up measurements. The bus source is again the only circuit change.
- **PWL files.**
  - Line cases: 102,001 points on a 0.5 µs grid (0–51 ms).
  - Hold-up: 152,001 points (0–76 ms).
  - Each starts at the S2 window start (8/f_line) or at toff − 35 ms.
  - Independent spot check against the source raw files at 5 off-grid times each:
    - max |PWL − raw| = 0.014 V (r88), 0.034 V (h230), 0.62 V (r230).
    - The 0.62 V case sits on a PFC switching edge, inside the 0.5 µs interpolation (the known resampling limitation, doc 11 §6.2 item 4).

## 4. Discrepancies found (identified, not fixed)

- **D-V1 (verification setup, not a project defect).** Every S1/S2 schematic uses the custom symbol `NTC_5R`.
  - The symbol file is kept beside each stage's schematics: `S1_FrontEnd/`, `S2_PFC/` and `Models/Symbols/`, all three identical.
  - A schematic copied to another folder without it opens with "Couldn't find symbol(s): NTC_5R".
  - For the verification, the symbol was copied into `Verify_GUI/`. The project files are unchanged.
- **D-V2. `S3_T04_s3b.asc` is not runnable on its own.**
  - It is the power-stage template that `build_S3.py` regenerates on every S3b/S3c/S4 build: its comment shows the last writer, the S4 hold-up build at 09:47.
  - Its `.step param fsw list 100000` has a single value, which LTspice 26 refuses in the GUI.
  - The builders always replace that line with `.param fsw=100k` before simulating. The power-stage content is verified identical to the frozen netlists.
  - The S3a sweep schematics `S3_T04_c1…c4.asc` are complete and netlist without error.
- **D-V3. There are no `.asc` schematics for S3b, S3c or S4. These stages exist only as netlists**, generated as text by `build_S3b.py`, `build_S3c.py` and `cascade_S4.py`/`holdup_S4.py`:
  - from the S3a power-stage schematic;
  - plus the feedback, the controller and `S3c_prot.sub`.
  - The netlists open and run in the LTspice GUI and are the files that produced every reported result.
  - **Gap against the plan.** Doc 05 §1 planned "one full-system switching-level schematic (hierarchical)" and an `S4_FullSystem` `.asc`. Neither exists. The only integrated attempt was the netlist `s4_0_smoke.net`, which failed (L-S4-1).
- **D-V4. S3c E3a: the GUI re-run is not bit-identical to the archived run**, unlike S1, S2 and S3b, which matched to every printed digit.

  | Quantity | GUI re-run | Archived run |
  |---|---|---|
  | Time points | 2,639,258 | 2,645,057 |
  | OVP trip | 17.0327 ms | 17.0299 ms |
  | Max V(OUT1) − V(SGND) | 31.0115 V | 31.0345 V |

  - The netlist, the options and the solver are identical.
  - The run is a hard-switching fault transient, with fast OCP active about 34 % of the time. The difference is assessed as adaptive-time-step sensitivity [C], not a design inconsistency.
  - Trip threshold, shutdown and restart timing agree. The documented "trip at 31.00 V" holds: the tap was at 2.5 V in both runs.
  - **Definition note:** the documented "V_OUT1 max 31.0018 V" (`analyze_S3c.py`) is taken on absolute V(OUT1), not V(OUT1) − V(SGND), so it differs from the 31.03 V sample maximum above. That is a difference of definition, not of the circuit.

## 5. Not verified in this session (time)

- **S1:** T03 switch-on and the T04 limiter study (on hold). Not run.
- **S2:**
  - T01 steady state (its schematic predates the OVP divider), T02 start-up, and T03 cases 1, 3 and 4. Not re-run.
  - The PF, THD and efficiency values were not re-derived in the GUI. Only the T03 c2 bus measurements were compared.
- **S3a:** the gain sweeps c1–c4 (≈ 25 min each). Netlists checked only.
- **S3b:** T09 (28 V), T10 (load step), T11 (loop gain) and the start-up run. Not re-run.
  - R6, R18 and R25 remain verified at C_z 4.7 nF only (doc 06 §3).
- **S3c:**
  - C0, E1, E1b, E2, E3b and E4 and the timing bench B1/B2 (full 3 s / 2 s timers). Not re-run.
  - Only the no-load OVP path (E3a) was exercised in the GUI.
- **S4:** cascade runs not repeated in the GUI. Static check only (§3).

**Update (same day): D-V3 addressed.** Schematics for S3b, S3c and the S4 one-way cascade were drawn from the frozen netlists, in `Simulation/Schematics/`; method and checks are in its README.md. Their LTspice netlists are identical to the frozen netlists at element and directive level, apart from the netlister's X§ instance prefix. GUI smoke runs agree with the archived logs within 0.12 %. The full-system hierarchical schematic of doc 05 still does not exist: the S4 sheet is the one-way cascade, not an integrated design.

**Update 2 (same day): full-system schematic.** `Simulation/Schematics/SDR240_full_system.asc` is one fully wired sheet of the whole model (front end, PFC, DC link, LLC, transformer and rectifier, output filter, feedback, protections).
- It draws `S4_System/s4_0_smoke.net`, the integrated netlist. Its LTspice netlist is identical to that file at element and directive level.
- It opens in the GUI with no missing symbols.
- It was **not simulated**. That netlist's integrated run did not converge (L-S4-1), so the sheet documents the circuit and is not a validated whole-system result.
- Details are in `Simulation/Schematics/README.md`, section "Full system".
