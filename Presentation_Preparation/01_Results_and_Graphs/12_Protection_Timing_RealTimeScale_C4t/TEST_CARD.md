# 12_Protection_Timing_RealTimeScale_C4t — Protection board at REAL time scale: overload, CC, OVP, DC OK (C4t t1-t5)

**Presentation priority:** ESSENTIAL (R19, R20, R21, R24 evidence)

**Test IDs:** `C4t-t1_ovl13`, `C4t-t2_r4`, `C4t-t3_cc`, `C4t-t4_ovp`, `C4t-t5_dok`.
**Stage:** real secondary protection board (`C4_secprot.sub`: LT1004-2.5, LT1638, LTC6702, 2N7002, PC817 fault opto -> L6599A DELAY) with the L6599A macro. No switching: the converter is a current source gated by the IC run state, so seconds simulate in seconds. Real (unscaled) timers.
**Design version:** FINAL.

**Results [Sim]** (doc 15 section 4.2; the logs give absolute simulation times of the events, e.g. t1 `t_stop1` 3.620 s, which include the time before the fault is applied; the table gives the durations from doc 15):

| Case | Requirement | Result | Verdict |
|---|---|---|---|
| t1 overload 13 A | trip > 3 s, auto-restart | trip **3.119 s**, off 1.030 s, second trip 3.121 s | PASS (R19) |
| t2 15 A -> 10 A -> 13 A | timer resets when load returns | reset to 0 V, trip 3.120 s | PASS |
| t3 CC 16 A | trip ~2 s | trip **2.040 s**, off 1.059 s, second trip 2.040 s | PASS (R20) |
| t4 OVP | 29-33 V, auto-recovery | trip **30.94 V**, hiccup, DELAY max 4.56 V (< 5 V abs. max) | PASS (R21) |
| t5 DC OK with 100 Hz ripple | no chatter | open **21.557 V**, close **22.068 V** after 10.03 ms, no chatter | PASS (R24, G2 closed) |

No figures exist for these benches (numbers only, from the logs).

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `logs/01_FINAL_S3C_C4t_t1_ovl13_20261208-1359.log` | FINAL | t1 overload 13 A | `Results/Logs/S3C_C4t_t1_ovl13_20261208-1359.log` |
| `logs/02_FINAL_S3C_C4t_t2_r4_20261208-1400.log` | FINAL | t2 timer reset | `Results/Logs/S3C_C4t_t2_r4_20261208-1400.log` |
| `logs/03_FINAL_S3C_C4t_t3_cc_20261208-1400.log` | FINAL | t3 constant current 16 A | `Results/Logs/S3C_C4t_t3_cc_20261208-1400.log` |
| `logs/04_FINAL_S3C_C4t_t4_ovp_20261208-1400.log` | FINAL | t4 OVP | `Results/Logs/S3C_C4t_t4_ovp_20261208-1400.log` |
| `logs/05_FINAL_S3C_C4t_t5_dok_20261208-1400.log` | FINAL | t5 DC OK | `Results/Logs/S3C_C4t_t5_dok_20261208-1400.log` |
