S2 first execution attempt (2026-12-03 03:05-10:25), parallel 6-job batch, alternate solver.
- S2_T01_Steady_c4_alt_COMPLETE.raw/.log/.net: the only completed case (264 V/50 Hz). Its .meas block was lost
  (P_cm used V(0,N1), 'Voltage not found'); measurements recovered from the .raw by Simulation/S2_PFC/recover_meas.py
  (c4_alt_recovered.json, c4_recovery_check_output.txt). THD check: 6.135 % (recomputed) vs 6.1348 % (LTspice .four).
- aborted_partial/: runs stopped at 10:25 after diagnosis (concurrent LTspice processes livelock; see Documentation/09 sec. 4).
  Partial data only, not used for results.
- diagnostics/: Phase 0 solver/concurrency diagnostic netlists, logs and scripts.
