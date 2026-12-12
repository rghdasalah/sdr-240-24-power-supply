# Phase C (L6599A real-IC LLC) — checkpoint

Single source for resuming after a session ends. Update it after every batch or decision.
Numeric results live in `run_state_C.json` (per case, with netlist hash); logs in `Results/Logs/S3C_*`.

## How runs are executed (resilient)
- Launch detached (survives the terminal session):
  `powershell -NoProfile -ExecutionPolicy Bypass -File launch_C.ps1 BUILDER CASE ... [--wait] [--force]`
- Progress: one log per launch in `runs/runner_<stamp>.out` (START / result / SKIP / FAILED / `RUNNER DONE`); `runner_C.out` = older launches.
- `run_C.lock` = PID of the active runner. Only one runner runs LTspice at a time; `--wait` queues behind it.
- Resume = relaunch the same command: finished cases are skipped (same netlist + include hash, or
  legacy result newer than the builder and board files); failed or unfinished ones rerun.
- Never `py -3.14 -I -` (stdin Python hangs). Leave the user's LTspice GUI / bridge instance alone.

## Status (2026-12-08 16:50)
| Item | State |
|---|---|
| C1 macro checks, C2 LLC (G5 closed, G6 accepted, FRA, ZVS PASS) | done, doc 15 §3 |
| C4t timing bench (OL 3.12 s, CC 2.04 s, off 1.03–1.06 s, OVP 30.94 V hiccup, DC OK 21.56/22.07 V, 10 ms) | PASS |
| C4 p1_300v (no false CC, vo 23.996 V, η 95.4 %, ISEN pk 0.13 V) | PASS |
| C4 e1_ramp (CC onset) | PASS: CC 15.4–15.5 A, onset delay ≈4 ms (CCO slews 12→6 V) → peak 17.1 A on a 0.33 A/ms ramp (G3 accepted, no clamp). One 20 µs spike (43 A, I(Lr) unchanged) = solver glitch (14 084 'relaxed') |
| C4 e2_cc12 (1.2 Ω) | PASS: CC 15.5 A, ISEN pk 0.59 V (<0.8), trip 50 ms scaled (= 2 s), hiccup, no latch. CC runs in burst (bur 35 %) |
| C4 e2s_short (dead short) | **FAIL: L6599A LATCHED** (ISEN 2.4 V, I_Lr 38 A). Cause below (D-SC) |
| C4 e3b_ovp10 (LED open, full load) | PASS (G1): OVP 30.97 V → hiccup, ISEN pk 0.89 V (OCP acts, no latch), I_Lr pk 11.7 A |
| C4 e1b_ovl e3a_ovp0 e4_rst t08_start t10_step t09_28v p7_otp p8_line p0_full | queued (detached runner, --wait) |

## Decisions
- R_fmax 1.69 kΩ; R_SN 24.9 Ω (ISEN 0.8 V at ≈10.5 A peak → L_r / transformer I_sat ≥ 12 A to document).
- CC amp clamp REMOVED: every zener (7V5LY, 8V2L, 10L) blocked the operating point (opdiag/opbisect3–5).
  Idle CCO ≈ 11.9 V. G3 (CC-onset overshoot) to be judged from e1_ramp. Backup: opdiag/C4_secprot_v3clamp.bak.
- Timer v3: OLB inverted flag + 2N7002 reset to 0 V (removes residual that shortened the 2nd trip).
- DC OK opening during the OVP off-time is accepted (output decays below 21.6 V).

- D-SC (open): dead short → cap dump saturates CC amp → opto drives STBY < 1.24 V (burst stop) →
  CC amp recovers ~300 µs later → burst EXIT at ≈116 kHz into the short. Shorted tank = Lr+Cr (fr 100 kHz):
  |X| at 116 kHz = 12 Ω → ≈21 A steady, 38 A build-up → 1.5 V latch [Calc+Sim]. Any short-circuit CC needs
  f > burst boundary, so restarts always happen at the burst-exit frequency. Candidate fix: raise the burst
  boundary to ≈156–170 kHz by offsetting STBY above OPC (diode + 1 MΩ pull-up) — short |X| ≈ 37–45 Ω → ≤ 7 A.
  Re-checks needed: e2s_short, C2 no-load (G5), light load. User approved testing it (2026-12-08): queue stopped 18:39 (e1b_ovl lost, rerun later). Option `STBY=` in build_C2/C4 case(); tests e2s_sby (C4) + b4_noload_sby (C2) launched 18:41.

## Next
1. Analyse the C4 cases above; fix only what fails.
2. Write doc 15 §4 (ZVS, protection design, C4t/C4 results, G1/G2/G3/G7/G8/G9, I_sat ≥ 12 A).
3. Update doc 06 rows, stage run kits, memory; report to user and pause before Phase D.

## Log
- 18:53 e2s_sby (STBY offset only): STILL LATCHED, I_Lr 30 A. Burst exit now at ≈167 kHz as predicted, but f then
  falls 167→105 kHz in < 50 µs: CC-amp integrator windup during the cap dump (CCO rises ≈90 V/ms on release).
  → test anti-windup diode DAW CCN→CCO (C4_secprot_aw.sub, option AW): s_op_aw, e2s_aw (AW only), e2s_aw_sby
  (AW + STBY), queued 18:56 behind b4_noload_sby. If e2s_aw passes alone, keep G5 as is (no STBY change).
- 19:27 b4_noload_sby: vo_pp 78.2 mVp-p > 50 mVp-p (R5) → STBY offset FAILS G5 (burst 116–188 kHz, avg 150 kHz).
  STBY offset rejected unless the AW diode alone is not enough. s_op_aw: operating point OK (4 s) with DAW.
- 20:31 e2s_aw (anti-windup diode only): STILL LATCHED, I_Lr 37.8 A → diode does not help (not adopted).
  Real mechanism: output LC (Lf/Cf + 3000 µF) rings after the dump → I(Rsh) goes to −15 A → CC amp drives f to
  ≈88 kHz at the burst restart. e2s_aw_sby stopped (STBY already fails G5; AW ineffective).
- Datasheet [A] s7.4: the 1.5 V latch "may occur if the soft-start capacitor CSS is too large, so that its
  discharge is not fast enough" (120 Ω switch). Our C_SS 2.2 µF → τ_dis 264 µs. Test: e2s_css47 (0.47 µF,
  τ 56 µs) and e2s_css22 (0.22 µF, τ 26 µs), launched 20:33. If one passes: re-check start-up (t08_start,
  soft-start τ drops from 5.1 ms) before adopting.
- 20:35 ALL RUNS STOPPED by user request for a project reassessment (e2s_css47 interrupted, e2s_css22 not run).
  No new modifications/simulations until the revised plan is agreed. CSS option + cases remain in build_C4.py (unused).

- 22:55 C_SS runs done. e2s_css47 latch (38.5 A), e2s_css22 latch (37.2 A), t08_css47 op-point stuck >75 min (stopped).
  DECISION: C_SS stays 2.2 uF; D-SC documented as a limitation (doc 15 §4.6, §5). Phase C CLOSED. No runs queued.
