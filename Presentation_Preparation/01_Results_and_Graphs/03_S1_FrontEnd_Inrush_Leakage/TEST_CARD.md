# 03_S1_FrontEnd_Inrush_Leakage — Front end: cold inrush, earth leakage, switch-on / hot restart (S1 T01-T03)

**Presentation priority:** ESSENTIAL (T01, T02); T03 supplementary but explains a BOM decision

**Test IDs:** `S1-T01` inrush (4 cases), `S1-T02` earth leakage (3 cases), `S1-T03` switch-on sensitivity + hot restart (6 cases).
**Stage:** S1 front end (EMI filter, X/Y caps, NTC 5 ohm, bridge, bypass diode, bulk capacitor), no load.
**Design version:** Phase 1 bench (2026-12-03). The front-end circuit is unchanged in the final design, so report v2 section 4.1 cites these values as CURRENT. Only the bridge/bypass diode PART changed in the BOM (RR2LAM6S -> GBU8J / 1N5408) because of T03 case 5; this was not re-simulated (forward-voltage model changes only marginally, doc 14 section 1.1). File tag HIST = produced in Phase 1.

**Purpose / conditions / key results [Sim]** (source `S1_results.md`):
- T01, switch-on at the 90 deg peak, NTC at 25 degC. Case 3 (230 V, stiff source 0.05 ohm + 20 uH): bulk-charging peak **54.6 A** vs datasheet 55 A typ. (R15 PASS). Line-current peak incl. X-cap ringing 82.0 A. With the IEC reference impedance (case 1) 42.8 A.
- Inrush "discrepancy" G11 (54.6 A vs 81.3 A in PFC T02) was closed in Phase 2: two different quantities (bulk-charging peak vs line peak incl. X-cap ring); doc 14 section 1.
- T02 earth leakage at 240 VAC / 60 Hz: **0.200 mA** (< 1 mA, R16 PASS); hand calculation 0.199 mA.
- T03 hot restart (NTC at 103 degC, 230 V): bulk-charging peak **147.6 A**, line peak 171.9 A -> the original 2 A / 50 A-surge bridge diodes were too weak -> BOM change to GBU8J (I_FSM 200 A) and 1N5408.

**Figures:** SVG plots converted to PNG (2x); `wf_s1_inrush.png` is an LTspice GUI screenshot from the Phase 1 deck.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_HIST_S1_T01_inrush_case3.png` | HIST | T01 case 3: 230 V stiff source, 54.6 A bulk / 82 A line peak | `Results/Waveforms/S1_T01_inrush_case3.svg` |
| `figures/02_HIST_S1_T01_inrush_case1.png` | HIST | T01 case 1: 230 V, IEC reference impedance | `Results/Waveforms/S1_T01_inrush_case1.svg` |
| `figures/03_HIST_S1_T03_switch_on_sensitivity.png` | HIST | T03 switch-on sensitivity incl. hot restart | `Results/Waveforms/S1_T03_switch_on_sensitivity.svg` |
| `figures/04_HIST_wf_s1_inrush.png` | HIST | LTspice GUI screenshot of the inrush (Phase 1 deck) | `Presentation/assets/ltspice/wf_s1_inrush.png` |
| `results/01_HIST_S1_results.md` | HIST | S1 result tables (auto-generated from logs) | `Results/Tables/S1_results.md` |
| `logs/01_HIST_S1_T01_Inrush_20261203-0111.log` | HIST | T01 log (final run) | `Results/Logs/S1_T01_Inrush_20261203-0111.log` |
| `logs/02_HIST_S1_T02_Leakage_20261203-0111.log` | HIST | T02 log (final run) | `Results/Logs/S1_T02_Leakage_20261203-0111.log` |
| `logs/03_HIST_S1_T03_SwitchOn_20261203-0113.log` | HIST | T03 log (final run) | `Results/Logs/S1_T03_SwitchOn_20261203-0113.log` |
