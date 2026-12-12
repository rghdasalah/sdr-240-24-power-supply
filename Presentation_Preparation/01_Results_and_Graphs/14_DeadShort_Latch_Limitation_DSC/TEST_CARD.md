# 14_DeadShort_Latch_Limitation_DSC — 10 mOhm dead short: L6599A latches off instead of auto-recovery (limitation D-SC)

**Presentation priority:** ESSENTIAL (main documented failure)

**Test IDs:** `C4-e2s_short` (reference), `C4-e2s_sby` (STBY offset), `C4-e2s_aw` (anti-windup diode), `C4-e2s_css47` (C_SS 0.47 uF), `C4-e2s_css22` (C_SS 0.22 uF), `C4-t08_css47` (cold start with 0.47 uF, no result).
**Stage:** LLC + L6599A + protection board, 10 mOhm short at the output.
**Requirement:** R20 (CC > 150 %, shutdown after 2 s, auto-recovery).
**Design version:** FINAL design (failed result, documented limitation). C_SS stays 2.2 uF.

**Mechanism [Sim + Calc]** (doc 15 section 4.4): short dumps the output caps (~1460 A for ~200 us) -> CC amp saturates, opto pulls STBY < 1.24 V (burst stop) -> output LC rings, shunt current negative, CC amp releases -> switching resumes at ~116 kHz into a shorted output: tank = L_r + C_r only, ~38 A build-up -> ISEN passes 0.8 V and 1.5 V within 1-2 cycles -> **latch** (safe: output 0 V, needs a power cycle).

| Run | Change | Result |
|---|---|---|
| e2s_short | reference (C_SS 2.2 uF) | latch, I_Lr pk ~38 A, ISEN 2.4 V |
| e2s_sby | STBY offset (burst boundary ~156-170 kHz) | still latches (30 A); no-load ripple 78 mVp-p -> rejected |
| e2s_aw | anti-windup diode on CC amp | still latches (37.8 A) |
| e2s_css47 | C_SS 0.47 uF | latch, I_Lr 38.5 A, ISEN 2.44 V |
| e2s_css22 | C_SS 0.22 uF | latch, I_Lr 37.2 A, ISEN 2.27 V |
| t08_css47 | cold start with 0.47 uF | no result (operating point did not converge, > 75 min, stopped) |

At 1.2 ohm (the specified overload) the protection works (folders 12, 13). Candidate hardware fixes (not simulated): ISEN RC filter + higher OCP ratio, burst-exit frequency clamp, faster CC loop.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL_C4_e2s_short__dead_short_LATCH_limitation.png` | FINAL | Dead short reference: latch | `Results/Waveforms/C4_e2s_short__dead_short_LATCH_limitation.png` |
| `figures/02_FINAL_C4_e2s_css22__dead_short_Css_0u22_still_latches.png` | FINAL | Dead short with C_SS 0.22 uF: still latches | `Results/Waveforms/C4_e2s_css22__dead_short_Css_0u22_still_latches.png` |
| `logs/01_FINAL_S3C_C4_e2s_short_20261208-1812.log` | FINAL | e2s reference | `Results/Logs/S3C_C4_e2s_short_20261208-1812.log` |
| `logs/02_FINAL_S3C_C4_e2s_sby_20261208-1853.log` | FINAL | STBY offset attempt | `Results/Logs/S3C_C4_e2s_sby_20261208-1853.log` |
| `logs/03_FINAL_S3C_C4_e2s_aw_20261208-2031.log` | FINAL | anti-windup attempt | `Results/Logs/S3C_C4_e2s_aw_20261208-2031.log` |
| `logs/04_FINAL_S3C_C4_e2s_css47_20261208-2123.log` | FINAL | C_SS 0.47 uF | `Results/Logs/S3C_C4_e2s_css47_20261208-2123.log` |
| `logs/05_FINAL_S3C_C4_e2s_css22_20261208-2256.log` | FINAL | C_SS 0.22 uF | `Results/Logs/S3C_C4_e2s_css22_20261208-2256.log` |
| `logs/06_FINAL_S3C_C4_t08_css47_FAILED_20261208-2238.log` | FINAL | cold start with 0.47 uF: no operating point | `Results/Logs/S3C_C4_t08_css47_FAILED_20261208-2238.log` |
