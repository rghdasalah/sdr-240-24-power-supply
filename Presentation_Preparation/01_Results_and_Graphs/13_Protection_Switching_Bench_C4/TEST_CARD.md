# 13_Protection_Switching_Bench_C4 — LLC + L6599A + protection board, switching bench: regulation and fault cases (C4)

**Presentation priority:** ESSENTIAL (p0_full, e2_cc12, e3b_ovp10); p1/e1 supplementary

**Test IDs:** `C4-p0_full`, `C4-p1_300v`, `C4-e1_ramp`, `C4-e2_cc12`, `C4-e3b_ovp10`.
**Stage:** full switching LLC with the L6599A and the real protection board.
**Design version:** FINAL. Long fault cases use time-scaled timers (labelled TIMESCALED); real timing is in folder 12.

**Results [Sim]** (doc 15 section 4.3):

| Case | Conditions | Result | Verdict |
|---|---|---|---|
| p0_full | 400 V, 10 A | 23.997 V, 43.4 mVp-p, 100.9 kHz, eta 96.13 % (C2: 96.15 %), no false trip | PASS |
| p1_300v | 300 V bus, 10 A | 23.996 V, 67 kHz, eta 95.4 %, no false CC, ISEN pk 0.13 V | PASS |
| e1_ramp | load ramp to 20 A (0.33 A/ms) | CC holds 15.4-15.5 A; onset delay ~4 ms, peak 17.1 A for ~1 ms; recovers to 24 V | PASS; G3 overshoot accepted |
| e2_cc12 | 1.2 ohm overload | CC 15.5 A, ISEN pk 0.59 V (< 0.8 V), trip at 2 s (scaled), hiccup, no latch | PASS (R20) |
| e3b_ovp10 | feedback opto LED opened at full load | OVP 30.97 V -> hiccup, ISEN pk 0.89 V, no latch, I_Lr pk 11.7 A | PASS; closes Phase 1 gap O-S3c-1 / G1 |

Notes: `p0_full` log contains many "tolerance relaxed" warnings; e1_ramp shows one 20 us 43 A spike that is a solver artefact (14 084 relaxed warnings; tank current unchanged). No zener clamp on the CC amplifier (any clamp prevented the operating point), hence the ~4 ms CC onset delay.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL_C4_p0_full__L6599A_LLC_with_protection_10A.png` | FINAL | p0 full load with protection board | `Results/Waveforms/C4_p0_full__L6599A_LLC_with_protection_10A.png` |
| `figures/02_FINAL_C4_e3b_ovp10__opto_open_OVP_hiccup.png` | FINAL | e3b opto open at full load -> OVP hiccup | `Results/Waveforms/C4_e3b_ovp10__opto_open_OVP_hiccup.png` |
| `figures/03_FINAL_C4_e2_cc12__1p2ohm_overload_CC_hiccup_TIMESCALED.png` | FINAL | e2 1.2 ohm overload: CC then hiccup (time-scaled) | `Results/Waveforms/C4_e2_cc12__1p2ohm_overload_CC_hiccup_TIMESCALED.png` |
| `figures/04_FINAL_C4_e1_ramp__load_ramp_to_20A_CC.png` | FINAL | e1 load ramp to 20 A: CC | `Results/Waveforms/C4_e1_ramp__load_ramp_to_20A_CC.png` |
| `figures/05_FINAL_C4_p1_300v__300V_bus_10A.png` | FINAL | p1 300 V bus, 10 A | `Results/Waveforms/C4_p1_300v__300V_bus_10A.png` |
| `logs/01_FINAL_S3C_C4_p0_full_20261208-1358.log` | FINAL | p0 full load | `Results/Logs/S3C_C4_p0_full_20261208-1358.log` |
| `logs/02_FINAL_S3C_C4_p1_300v_20261208-1624.log` | FINAL | p1 300 V | `Results/Logs/S3C_C4_p1_300v_20261208-1624.log` |
| `logs/03_FINAL_S3C_C4_e1_ramp_20261208-1724.log` | FINAL | e1 ramp (large: solver warnings) | `Results/Logs/S3C_C4_e1_ramp_20261208-1724.log` |
| `logs/04_FINAL_S3C_C4_e2_cc12_20261208-1801.log` | FINAL | e2 1.2 ohm | `Results/Logs/S3C_C4_e2_cc12_20261208-1801.log` |
| `logs/05_FINAL_S3C_C4_e3b_ovp10_20261208-1828.log` | FINAL | e3b opto open | `Results/Logs/S3C_C4_e3b_ovp10_20261208-1828.log` |
