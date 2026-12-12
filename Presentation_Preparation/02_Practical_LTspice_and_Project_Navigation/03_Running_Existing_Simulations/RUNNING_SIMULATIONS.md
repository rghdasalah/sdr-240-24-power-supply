# 03 — Running the existing simulations

Nothing was run to prepare this package. Run times come from the recorded `.log` files ("Total elapsed time") or from `RunKits/_validation/*.log`. They were measured on this PC (8 threads, 8 GB RAM).
Full verbatim directives and `.meas` lines for each bench: `09_Reference_Files_and_Dependencies/bench_digests/`.

## 1. How to run (two ways)

**GUI:** File > Open the `.asc` or `.net` > Run (toolbar, Alt+R). When it finishes, the waveform window opens. View > SPICE Output Log (Ctrl+L) shows the `.meas` results.
**Batch (command line):**
```powershell
& "C:\Users\pc\AppData\Local\Programs\ADI\LTspice\LTspice.exe" -b "C:\Users\pc\Desktop\SDR-240-24-Project\Simulation\S3_LLC\C\C4t_t1_ovl13.net"
```
This writes `.log` and `.raw` next to the netlist. **Running in the original folder overwrites the recorded `.log`/`.raw` of that bench.** The original logs have backup copies in `Results/Logs/` and in `09_.../netlists_FINAL/`, but during the presentation prefer a RunKit copy (section 5) or open the saved RAW.
The project's own batch wrapper is `Simulation/Tools/ltspice_run.py` (`simulate()` + `parse_log()`); for kits, `RunKits/run_kit.py`.

## 2. Cold start vs pre-charged — what to say

- **Pre-charged** means the transient starts with initial conditions already near the operating point: `.ic V(BUS)=400 … V(OUT)=24 …`. D5 also uses `.include …/bias/merged.nodeset` (operating-point hints from the solved stage benches). LTspice then solves the operating point ("Direct Newton iteration failed … Gmin stepping succeeded" in the D5 log).
- **Cold start** means starting from zero: mains switched on, bulk capacitor empty, controllers powering up.
- **Why D5 is pre-charged (limitation I-D1).** The vendor LT1248 model starts its internal 7.5 V reference only from a solved DC operating point. No cold operating point could be solved for the LLC half. The integrated cold start therefore does not start the PFC: in run D2, the bus stays at the line peak (321.5 V) and Vout is 0 V. Diagnosis runs D3_x0…x6 and D4 are in Phase 1 folder 02.
- **What is covered elsewhere.** Each start-up was verified per stage:
  - PFC start-up from cold: `B_T02c_c1`;
  - inrush: `S1_T01`;
  - LLC soft start with the L6599A: the C2/C4 benches start with `V(CSS)=0`, so soft start runs from `.ic`.
- **D2 file header.** The header of `D2_d1_230_full.net` still says "pre-charged start" (it shares the builder text). The recorded behaviour is the zero-state behaviour described above (Phase 1 folder 02 test card, report v2 §6.1).

## 3. Selected simulations

| Test ID | Phase 1 folder | Path (`<ROOT>/Simulation/…`) | Dependencies | Vin / f | Load | Initial conditions | Analysis | Run time (recorded) | Live demo? |
|---|---|---|---|---|---|---|---|---|---|
| **D5_p1_230_full** | 01 | `S4_System/D/D5_p1_230_full.net` | `Models/SDR240_models.lib`, `D/bias/merged.nodeset`, `Models/L6599A_macro.sub`, `S3_LLC/C/C4_secprot.sub`; library LT1248, LT1431, PC817, LTC.lib, LTC3.lib, standard.dio/.mos — all by **absolute path** | 230 VAC, 50 Hz (`.param case=2`); `Rline=0.05`, `Lline=20u` | `RL OUT RTNS {RL}`, RL = 2.4 Ω (10 A) | `.ic` bus 400 V, out 24 V, `V(SW)=Vb/2`, controller pins; `.nodeset` merged; Gmin stepping | `.tran 0 {tstop} 0 40n`, N = 6 → tstop = 120 ms; meas window 80–120 ms (`tm1`→`tstop`) | 2074 s ≈ 35 min, RAW 1458 MB | **No** — open the saved RAW |
| D5_p0_smoke | 01 | `S4_System/D/D5_p0_smoke.net` | same as D5 | same | same | same | `.param N=0 tstop=2m tm1=1m` | 62.6 s, RAW 40 MB | **Yes**, for "it runs". Its numbers are a 2 ms start transient, **not results** (its log shows eta = 1.82, which is impossible, because capacitor energy is being drawn) |
| D2_d1_230_full | 02 | `S4_System/D/D2_d1_230_full.net` | same family | 230 V / 50 Hz | 2.4 Ω | see section 2 | 120 ms | 439 s | No |
| B_REG_T01c2 | 04 | `S2_PFC/B/B_REG_T01c2.net` | `../../Models/SDR240_models.lib` (relative), LT1248 library | 230 VAC / 50 Hz (case 2) | `Bload BUS PGND I=Iload(time,V(BUS,PGND))`, constant power 250 W | `.ic V(BUS)=400 …` | `.param N=12 …`; `.tran 0 {tstop} {tm0} 0.2u` → 240 ms, **saved only from tm0 = 80 ms**; meas 160–240 ms | 552 s | No |
| B_T02c_c1 | 05 | `S2_PFC/B/B_T02c_c1.net` | as above | 230 VAC / 50 Hz (`.param case=1`; in this netlist `Vrms=table(case,1,230,2,115)`) | 250 W after `tload` | `.ic V(SS)=0 V(T_NTC)=25` (cold PFC start) | `tstop=tload+100m` | 267 s | No |
| B_T03c_88 | 06 | `S2_PFC/B/B_T03c_88.net` | as above | 88 VAC | 50→100 % step at `tstep=8/fline` | pre-charged `.ic` | `.tran` saved from `tstep-2/fline` | 1087 s | No |
| B_T18b_brownout | 07 | `S2_PFC/B/B_T18b_brownout.net` | as above | 100→60→100 VAC | 250 W with enable logic (`Bel`) | `.ic` | 0.95 s | 1192 s | No |
| S1_T01_Inrush | 03 | `S1_FrontEnd/S1_T01_Inrush.asc` | `../Models/SDR240_models.lib`, `NTC_5R.asy` | `.step param case list 1 2 3 4` | front end into bulk | none (cold) | `.tran 0 150m 0 2u` | 25 s (RunKit: 12 s) | **Yes** |
| S1_T02_Leakage | 03 | `S1_FrontEnd/S1_T02_Leakage.asc` | same | 240 VAC | — | none | `.tran 0 200m 0 5u` | 16 s (RunKit: 8 s) | **Yes** |
| C1_U1a | 09 | `S3_LLC/C/C1_U1a.net` | `L6599A_macro.sub` (absolute) | — (controller alone) | — | — | `.tran 0 1m 0 50n` | 0.7 s | **Yes** (model sanity: `fsw_int` 59.10 kHz) |
| **C2_a_full** | 09 | `S3_LLC/C/C2_a_full.net` | `L6599A_macro.sub` (absolute), LT1431, PC817, LTC libs | DC bus `VBUS BUS 0 SINE(400 9.55 100) Rser=10m` = 400 V + 100 Hz ripple | RL 2.4 Ω | `.ic V(SW)={Vb/2} … V(OUT)=24 … V(K)=7.25 V(CSS)=0` | `.tran 0 {TST} 0 40n`, TST 50 ms; meas 40–50 ms | 194 s (RunKit 221 s) | Possible (≈3.5 min), better pre-run |
| C2_b3_noload_169 | 10 | `S3_LLC/C/C2_b3_noload_169.net` | as C2 | 400 V, no ripple | RL = 1 kΩ | `.ic` | TST 150 ms, meas 50–150 ms | 1377 s | No |
| C2_g6_step | 11 | `S3_LLC/C/C2_g6_step.net` | as C2 | 400 V | RL 240 Ω + `RLS` 240 Ω switched by `VLST PULSE(0 1 0.1 1u 1u 0.03 1)` → 0.1→0.2→0.1 A at 100 ms, back at 130 ms | `.ic` | TST 160 ms | 1599 s | No |
| C4_p0_full | 13 | `S3_LLC/C/C4_p0_full.net` | + `C4_secprot.sub` (absolute) | 400 V + ripple | 2.4 Ω | `.ic` + `.nodeset` of the protection board | TST 50 ms | 559 s (RunKit 592 s) | No |
| C4_e3b_ovp10 | 13 | `S3_LLC/C/C4_e3b_ovp10.net` | as C4 | 400 V | 2.4 Ω | as C4 | TST 80 ms; opto LED opened by `Vledc LEDC SGND PWL(0 1 0.02 1 0.020001 0)` at 20 ms | 891 s | No |
| C4_e2_cc12 | 13 | `S3_LLC/C/C4_e2_cc12.net` | as C4 | 400 V | extra `Bload` → 1.2 Ω total from 20 ms (`table(time,…0.02001,0.416667…)`) | as C4 | TST 130 ms; **timers scaled ×0.025** (`TSC=0.025`) | 2159 s | No |
| C4_e2s_short | 14 | `S3_LLC/C/C4_e2s_short.net` | as C4 | 400 V | short switch `Ssc` closed at 20 ms (`Vscc PWL(… 0.020001 1)`) | as C4 | TST 130 ms, `TSC=0.025` | 656 s | No |
| **C4t_t1_ovl13** | 12 | `S3_LLC/C/C4t_t1_ovl13.net` | `L6599A_macro.sub`, `C4_secprot.sub` (absolute) | power stage replaced by sources | `VIP IP 0 PWL(0 10 0.5 10 0.5001 13)` → 10 A → 13 A at 0.5 s | `uic` | `.tran 0 8.5 0 1m uic` | 2.5 s | **Yes** |
| C4t_t3_cc | 12 | `S3_LLC/C/C4t_t3_cc.net` | same | — | header: "10 A -> 16 A at 0.5 s (R20 CC timer)" | `uic` | 6.5 s | 1.8 s | **Yes** |
| C4t_t4_ovp | 12 | `S3_LLC/C/C4t_t4_ovp.net` | same | — | header: "OVP 31 V trip, release, 1 s off, re-trip (R21)"; `BOU` current source into OUT1 | `uic` + `.ic` | 5.0 s | 1.9 s | **Yes** |
| C4t_t5_dok | 12 | `S3_LLC/C/C4t_t5_dok.net` | same | — | header: "DC OK 0.90/0.92 and 10 ms close delay"; `VOB` PWL 24→20→24→22 V on OUT1 | `uic` | `.tran 0 0.5 0 20u uic` | 6.1 s | **Yes** |
| s4c_r230 | 15 | `S4_System/s4c_r230.net` (Phase 1) | `PWL file="C:/…/S4_System/bus_r230.pwl"` | bus from recorded PFC run | 2.4 Ω | `.ic` | TST 50 ms | 276 s | No (RunKit 5: 236 s) |
| s4h_llc230 | 15 | `S4_System/s4h_llc230.net` (Phase 1) | `bus_h230.pwl` | hold-up: bus from PFC with line removed | 2.4 Ω | `.ic` | TST 75 ms | 490 s | No |

**What to expect (recorded values):**

| Test | Expected recorded values | Where to see them |
|---|---|---|
| D5 | Vo 23.997 V; Vo_pp 28.0 mV; PF 0.9931; η 93.13 %; fsw 100.5 kHz; bus avg 399.7 V | log |
| B_REG | PF 0.99319; Vbus avg 400.15 V | log |
| C2_a_full | Vo 23.997 V; 43.4 mVp-p; fsw 100.88 kHz | log |
| C4t_t1 | d_trip1 3.119 s; d_off1 1.030 s | log |
| C4t_t3 | d_trip1 2.040 s; d_off1 1.059 s | log |
| C4t_t4 | v_trip2 30.94 V; d_off1 1.340 s | log |
| C4t_t5 | v_open 21.56 V; v_close 22.07 V | log |

All values are in the digests.

## 4. Live-demo suitability summary

| Category | Runs |
|---|---|
| Run live (seconds) | C4t_t1/t3/t4/t5, C1_U1a, S1_T01, S1_T02 |
| Run live (about 1 min) | D5_p0_smoke |
| Start before the question, or show the saved RAW | C2_a_full (≈3.5 min), s4c/S4 RunKit (≈4 min) |
| Too slow — always open the saved RAW and log | D5_p1 (35 min, 1.46 GB), all B benches (4–20 min), C2_b3/C2_g6 (23–27 min), C4_p0 (10 min), C4_e* (11–36 min) |

## 5. The RunKits (copy in `RunKits_copy/`)

- **What they are.** These are self-contained copies: all includes are by file name, and the models sit in the same folder. They were validated on 2026-12-09 with `run_kit.py --clean`, from the original `<ROOT>/RunKits/` folder. The logs are in `RunKits_copy/_validation/`.
- **The copy in this package has not been run** from its new location. It should behave the same, because the includes are local, but that has not been verified here.
- **Usage**, from inside the kit root:
  ```powershell
  py -3 run_kit.py 4_S3_LLC_L6599A C4t_t1_ovl13.net --clean
  ```
  This prints every `.meas` result. `--clean` deletes the new RAW afterwards (numbers only).
- **Kit 1** (`1_S1_FrontEnd`): S1_T01/T02/T03 `.asc`.
- **Kit 2** (`2_S2_PFC`): S2_T01/T02/T03 `.asc`. These are the **Phase 1** PFC schematics, not the final B benches.
- **Kit 3** (`3_S3_LLC_behavioural`): S3b/S3c (Phase 1).
- **Kit 4** (`4_S3_LLC_L6599A`): **FINAL** — C2_a_full, C4_p0_full, C4_e2_cc12, C4t_t1/t3/t4/t5.
- **Kit 5** (`5_S4_System`): Phase 1 cascade with `bus_r230.pwl`.
- **D5 has no run kit.** It can only run on this PC at the original path.
- **Validation notes from the logs.** The first validation run recorded "no log produced" for S2_T03 and an exception for S3c. Both were rerun successfully in `validate2_20261209-0100.log` (S2_T03 1260 s, S3c 200 s); S2_T02 was rerun in `validate3_T02.log` (670 s).

## 6. Before rerunning anything (if ever asked)

- **Free disk space.** The final benches write 0.4–2.7 GB RAW files each.
- **Memory.** Opening a 1.5–2.7 GB RAW on an 8 GB machine is slow. Close other programs first.
- **Overwrites.** A rerun in the original folder replaces the recorded `.raw` and `.log` (see section 1).
