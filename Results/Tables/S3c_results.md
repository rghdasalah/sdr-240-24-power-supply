# S3c protection results — summary [Sim] (2026-12-04)

**S3c CLOSED/FROZEN 2026-12-04 (user decision): no further protection changes; open issues O-S3c-1…5 are documented limitations (doc 10 §10.6).**

Full results, findings and limitations: **Documentation/10_S3_LLC_Design.md §10**. The data sources are:
- `Simulation/S3_LLC/S3c/analysis_S3c.json`: switching bench;
- `Simulation/S3_LLC/S3c/timing_S3c.json`: timing bench;
- `Simulation/S3_LLC/S3c/run_state_S3c.json`: run log;
- logs `Results/Logs/S3c_*`.

The protection subcircuit `S3c_prot.sub` has sha256 `0f38cd9c689acd06…`.

| Req. | Key result | Verdict |
|---|---|---|
| S3b regression (C0) | ripple 39.36 vs 39.32 mVp-p; f_sw, V_OUT, I_Lr identical within 0.03 % | PASS |
| R4 15 A peak | 23.97–23.99 V, no CC, no fast OCP; 2.9 s at TSCALE = 1 → no trip | PASS |
| R19 overload | flag 11.000 / 10.500 A; shutdown 3.0000 s, off 1.0000 s, hiccup (TSCALE = 1) | PASS |
| R20 CC / short | 15.48 A at 18.62 V (1.2 Ω) and 0.20 V (short); shutdown 2.0000 s, off 1.0000 s, hiccup; onset overshoot 16.18 A instantaneous on the ramp | PASS (O-S3c-4 noted) |
| R21 OVP | trip 31.00 V (max 31.0018 V) at no load; off 1.0000 s, re-trip (hiccup) | PASS at no load |
| R21 at full load | output held at about 21 V by the fast OCP, no protection acts | **Open issue O-S3c-1** |
| R24 DC OK | opens 0.9004, closes 0.9199 of V_set; chatters in the O-S3c-1 state | PASS as specified (O-S3c-2) |
| Cross-validation | B1a Δ −21 µs, B1b Δ < 1 µs (criterion 0.1 ms) | PASS |
