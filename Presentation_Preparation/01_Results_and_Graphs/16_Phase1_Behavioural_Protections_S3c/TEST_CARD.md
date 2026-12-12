# 16_Phase1_Behavioural_Protections_S3c — Phase 1 behavioural protections (S3c) - superseded by the real board (folders 12-14)

**Presentation priority:** SUPPLEMENTARY (history: explains gaps G1/G2 that Phase 2 closed)

**Test IDs:** `S3c-C0` regression, `E1` ramp, `E1b` overload, `E2` CC/short, `E3a/E3b` OVP, `E4` reset, timing bench `B1a-B1d`, `B2*`.
**Stage:** LLC with behavioural protection blocks (`S3c_prot.sub`), switching bench (scaled timers) + timing bench (TSCALE = 1).
**Design version:** HISTORICAL, superseded by the real protection board (Phase C4).

**Results [Sim]** (`S3c_results.md`): R4 15 A peak PASS; R19 overload shutdown 3.0000 s, off 1.0000 s PASS; R20 CC 15.48 A, shutdown 2.0000 s PASS; R21 OVP 31.00 V PASS at no load; R24 DC OK opens 0.9004 / closes 0.9199 of V_set. **Open issue O-S3c-1:** with the opto open at full load the output was held at ~21 V by the fast OCP and no protection acted (closed in Phase 2 by C4 e3b, folder 13). O-S3c-2: DC OK chatter in that state (closed by C4t t5).

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_HIST_wf_s3c_ovp_fullload.png` | HIST | Phase 1: opto open at full load, no protection acts (O-S3c-1) | `Presentation/assets/ltspice/wf_s3c_ovp_fullload.png` |
| `figures/02_HIST_wf_s3c_ovp_noload.png` | HIST | Phase 1: OVP at no load | `Presentation/assets/ltspice/wf_s3c_ovp_noload.png` |
| `figures/03_HIST_wf_s3c_ovp_hiccup.png` | HIST | Phase 1: OVP hiccup | `Presentation/assets/ltspice/wf_s3c_ovp_hiccup.png` |
| `figures/04_HIST_wf_s3c_cc_short.png` | HIST | Phase 1: CC / short | `Presentation/assets/ltspice/wf_s3c_cc_short.png` |
| `results/01_HIST_S3c_results.md` | HIST | S3c summary table | `Results/Tables/S3c_results.md` |
| `results/02_HIST_analysis_S3c.json` | HIST | Switching-bench analysis values | `Simulation/S3_LLC/S3c/analysis_S3c.json` |
| `results/03_HIST_timing_S3c.json` | HIST | Timing-bench values | `Simulation/S3_LLC/S3c/timing_S3c.json` |
| `logs/01_HIST_S3c_e1_ramp_20261204-0047.log` | HIST | E1 ramp | `Results/Logs/S3c_e1_ramp_20261204-0047.log` |
| `logs/02_HIST_S3c_e1b_ovl_20261204-0051.log` | HIST | E1b overload | `Results/Logs/S3c_e1b_ovl_20261204-0051.log` |
| `logs/03_HIST_S3c_e2_ref_20261204-0334.log` | HIST | E2 CC / short | `Results/Logs/S3c_e2_ref_20261204-0334.log` |
| `logs/04_HIST_S3c_e3a_ovp0_20261204-0057.log` | HIST | E3a OVP no load | `Results/Logs/S3c_e3a_ovp0_20261204-0057.log` |
| `logs/05_HIST_S3c_e3b_ovp10_20261204-0339.log` | HIST | E3b OVP full load (O-S3c-1) | `Results/Logs/S3c_e3b_ovp10_20261204-0339.log` |
| `logs/06_HIST_S3c_e4_rst_20261204-0108.log` | HIST | E4 reset | `Results/Logs/S3c_e4_rst_20261204-0108.log` |
| `logs/07_HIST_S3c_timing_B1a_20261204-0340.log` | HIST | timing B1a | `Results/Logs/S3c_timing_B1a_20261204-0340.log` |
| `logs/08_HIST_S3c_timing_B1b_20261204-0340.log` | HIST | timing B1b | `Results/Logs/S3c_timing_B1b_20261204-0340.log` |
| `logs/09_HIST_S3c_timing_B2ovl_20261204-0348.log` | HIST | timing overload | `Results/Logs/S3c_timing_B2ovl_20261204-0348.log` |
| `logs/10_HIST_S3c_timing_B2cc12_20261204-0355.log` | HIST | timing CC 1.2 ohm | `Results/Logs/S3c_timing_B2cc12_20261204-0355.log` |
| `logs/11_HIST_S3c_timing_B2ccsc_20261204-0402.log` | HIST | timing CC short | `Results/Logs/S3c_timing_B2ccsc_20261204-0402.log` |
| `logs/12_HIST_S3c_timing_B2ovp_20261204-0409.log` | HIST | timing OVP | `Results/Logs/S3c_timing_B2ovp_20261204-0409.log` |
