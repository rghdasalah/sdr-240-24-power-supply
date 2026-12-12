# 10_S3_NoLoad_Burst_Ripple — No-load output ripple and burst mode: Phase 1 FAIL -> final PASS (G5, R5)

**Presentation priority:** ESSENTIAL (a failed result that was fixed)

**Test IDs:** Phase 1 `S3b-T08_000` (behavioural burst); final `C2-b3_noload_133` (FAIL), `C2-b3_noload_169` (PASS); artefact runs `C2-b_noload`, `C2-b2_noload`; rejected variant `C2-b4_noload_sby`.
**Stage:** LLC at no load (1 kOhm bleed, 24 mA), 400 V bus.
**Requirement:** R5 ripple <= 50 mVp-p.

**Phase 1 (HIST) [Sim]:** behavioural burst at 200 kHz: 68.9 mVp-p in one 10 ms window (report 02: 69.1 mVp-p) -> FAIL. Phase 2 found it was one window of a ~25 Hz limit cycle, ~130 mVp-p over a full cycle (erratum, doc 17 section 4).

**Final (L6599A burst on STBY) [Sim]** (doc 15 section 3.2), DC bus (PFC ripple ~0 at no load):

| Case | R_fmax | Ripple | Burst duty | f_sw | Verdict |
|---|---|---|---|---|---|
| b3_noload_133 | 1.33 kOhm | 61.8 mVp-p | 31 % | 114-160 kHz | FAIL |
| **b3_noload_169** | **1.69 kOhm** | **45.2 mVp-p** | 31 % | 113-134 kHz | **PASS (10 % margin)** |

Decision: R_fmax = 1.69 kOhm (burst point ~130 kHz). Earlier runs `b_noload` (62.9 mV) and `b2_noload` (106 mV) kept the full-load 100 Hz bus ripple at no load = test artefact (the burst locked onto the 20 ms ripple). `b4_noload_sby` (STBY offset, tried for the dead-short problem, folder 14): 78 mVp-p -> rejected.
Note: the final no-load case was not re-run with the real PFC bus at no load.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL_C2_b3_noload_169__no_load_burst_Rfmax_1k69_PASS.png` | FINAL | No-load burst, R_fmax 1.69 k: 45.2 mVp-p PASS | `Results/Waveforms/C2_b3_noload_169__no_load_burst_Rfmax_1k69_PASS.png` |
| `figures/02_FINAL_C2_b3_noload_133__no_load_burst_Rfmax_1k33_FAIL.png` | FINAL | No-load burst, R_fmax 1.33 k: 61.8 mVp-p FAIL | `Results/Waveforms/C2_b3_noload_133__no_load_burst_Rfmax_1k33_FAIL.png` |
| `logs/01_FINAL_S3C_C2_b3_noload_169_20261208-0233.log` | FINAL | b3 1.69 k (PASS) | `Results/Logs/S3C_C2_b3_noload_169_20261208-0233.log` |
| `logs/02_FINAL_S3C_C2_b3_noload_133_20261208-0208.log` | FINAL | b3 1.33 k (FAIL) | `Results/Logs/S3C_C2_b3_noload_133_20261208-0208.log` |
| `logs/03_HIST_S3C_C2_b_noload_20261208-0035.log` | HIST | artefact run (full bus ripple), 1.33 k | `Results/Logs/S3C_C2_b_noload_20261208-0035.log` |
| `logs/04_HIST_S3C_C2_b2_noload_20261208-0056.log` | HIST | artefact run (full bus ripple), 1.69 k | `Results/Logs/S3C_C2_b2_noload_20261208-0056.log` |
| `logs/05_HIST_S3C_C2_b4_noload_sby_20261208-1926.log` | HIST | STBY-offset variant: 78 mVp-p, rejected | `Results/Logs/S3C_C2_b4_noload_sby_20261208-1926.log` |
| `logs/06_HIST_S3_T08_t08_000_20261203-1855.log` | HIST | Phase 1 behavioural no-load (68.9 mVp-p window) | `Results/Logs/S3_T08_t08_000_20261203-1855.log` |
| `logs/07_HIST_S3_T08_t08_000_cz33_20261203-2116.log` | HIST | Phase 1 behavioural no-load with final C_z 3.3 nF (69.1 mVp-p) | `Results/Logs/S3_T08_t08_000_cz33_20261203-2116.log` |
