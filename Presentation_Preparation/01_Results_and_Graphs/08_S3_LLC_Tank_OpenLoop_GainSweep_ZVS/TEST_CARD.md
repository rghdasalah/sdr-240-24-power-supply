# 08_S3_LLC_Tank_OpenLoop_GainSweep_ZVS — LLC power stage open loop: gain sweep and ZVS (S3a T04)

**Presentation priority:** SUPPLEMENTARY (design validation of the resonant tank)

**Test IDs:** `S3a-T04` c1 (400 V, 100 %), c2 (400 V, 50 %), c3 (400 V, no load), c4 (300 V, 100 %, hold-up end), plus `c3_noload_long`.
**Stage:** LLC half-bridge power stage (L_r 65 uH, C_r 39 nF, L_m 320 uH, n = 8, IPB65R420CFD, RB238NS100), open loop, fixed frequency per point (51 points).
**Design version:** tank = FINAL; drive = Phase 1 ideal gate drive / dead time (HIST). The ZVS check with the real L6599A 0.3 us dead time is in folder 09 (C2 a_full, margins 200-219 ns).

**Key results [Sim]** (`S3a_results.md`, doc 10 section 6): measured gain within +/-1.2 % of the FHA calculation near resonance; ZVS at all 51 points (V_DS ~ -0.7 V at turn-on); at 400 V / 100 kHz / 100 %: V_o 24.104 V, eta 96.3 % (no core loss). At no load the stage needs > 15 ms to settle (slow drift), which is why no-load regulation needs burst mode (folder 10).

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_HIST_S3a_T04_zvs_400V_100pct_100k.png` | HIST | 400 V, full load, 100 kHz: tank current, V_DS, gates | `Results/Waveforms/S3a_T04_zvs_400V_100pct_100k.svg` |
| `figures/02_HIST_S3a_T04_zvs_400V_100pct_100k_deadtime.png` | HIST | Same, dead-time zoom (ZVS) | `Results/Waveforms/S3a_T04_zvs_400V_100pct_100k_deadtime.svg` |
| `figures/03_HIST_S3a_T04_zvs_300V_100pct_65k.png` | HIST | 300 V, full load, 65 kHz | `Results/Waveforms/S3a_T04_zvs_300V_100pct_65k.svg` |
| `figures/04_HIST_S3a_T04_zvs_300V_100pct_65k_deadtime.png` | HIST | Same, dead-time zoom | `Results/Waveforms/S3a_T04_zvs_300V_100pct_65k_deadtime.svg` |
| `figures/05_HIST_S3a_T04_zvs_400V_noload_200k.png` | HIST | 400 V, no load, 200 kHz | `Results/Waveforms/S3a_T04_zvs_400V_noload_200k.svg` |
| `figures/06_HIST_S3a_T04_zvs_400V_noload_200k_deadtime.png` | HIST | Same, dead-time zoom | `Results/Waveforms/S3a_T04_zvs_400V_noload_200k_deadtime.svg` |
| `figures/07_HIST_wf_s3a_zvs.png` | HIST | LTspice GUI screenshot ZVS | `Presentation/assets/ltspice/wf_s3a_zvs.png` |
| `figures/08_HIST_wf_s3a_deadtime.png` | HIST | LTspice GUI screenshot dead time | `Presentation/assets/ltspice/wf_s3a_deadtime.png` |
| `results/01_HIST_S3a_results.md` | HIST | Gain sweep tables, all 51 points | `Results/Tables/S3a_results.md` |
| `logs/01_HIST_S3_T04_GainSweep_c1_20261203-1626.log` | HIST | c1 400 V 100 % | `Results/Logs/S3_T04_GainSweep_c1_20261203-1626.log` |
| `logs/02_HIST_S3_T04_GainSweep_c2_20261203-1649.log` | HIST | c2 400 V 50 % | `Results/Logs/S3_T04_GainSweep_c2_20261203-1649.log` |
| `logs/03_HIST_S3_T04_GainSweep_c3_20261203-1701.log` | HIST | c3 400 V no load | `Results/Logs/S3_T04_GainSweep_c3_20261203-1701.log` |
| `logs/04_HIST_S3_T04_GainSweep_c4_20261203-1707.log` | HIST | c4 300 V 100 % | `Results/Logs/S3_T04_GainSweep_c4_20261203-1707.log` |
| `logs/05_HIST_S3_T04_c3_noload_long_20261203-1709.log` | HIST | c3 long no-load settling run | `Results/Logs/S3_T04_c3_noload_long_20261203-1709.log` |
