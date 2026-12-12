# 04_S2_PFC_SteadyState_Line_Frequency_DC — PFC steady state over line voltage, line frequency and DC input (S2 T01, Phase B REG/T20/T21)

**Presentation priority:** ESSENTIAL (T01 230 V and 115 V, REG_T01c2); T20/T21/T00 supplementary

**Test IDs:** `S2-T01` c1-c4 (Phase 1), `B-REG_T01c2` (final regression), `B-T21` 47/63 Hz, `B-T20` 124/370 V DC, `S2-T00` device comparison.
**Stage:** S2 boost PFC with LT1248 (700 uH, SPA11N60C3, RFUH10TF6S, 180 uF), loaded by a constant-power sink (250 W; 225 W at 88 V).
**Design version:** T01 = Phase 1 frozen PFC. The final PFC adds the separate OVP divider, the anti-wind-up diode Dvac and the EN brown-out network; `REG_T01c2` re-ran 230 V with the final changes: +0.18 W only, so the T01 table stays valid (doc 14 section 3.2). Dvac is reverse-biased in steady state.

**T01 key results [Sim]** (source `S2_results.md`; stiff source, last 4 line cycles):

| | 115 V/60 Hz 250 W | 230 V/50 Hz 250 W | 88 V/60 Hz 225 W | 264 V/50 Hz 250 W |
|---|---|---|---|---|
| PF | 0.9993 | 0.9932 | 0.9995 | 0.9902 |
| I_in rms | 2.325 A | 1.124 A | 2.843 A | 0.979 A |
| Bus avg | 399.83 V | 400.16 V | 398.10 V | 400.14 V |
| THD of I_in | 2.88 % | 5.23 % | 3.00 % | 6.20 % |
| Front end + PFC efficiency (dE/dt corrected) | 94.39 % | 97.42 % | 92.17 % | 97.72 % |

**Phase B (final) [Sim]** (doc 14 section 3.2): REG_T01c2 230 V/250 W: P_in 256.85 W, PF 0.9932, bus 400.15 V. 47 Hz: PF 0.9937; 63 Hz: PF 0.9904 (THD 5.75 %); 115 V/47 Hz: PF 0.9994. DC input 124 V: bus 400.66 V (eta 94.28 %, ~4 V drift, not fully settled); 370 V: bus 400.50 V (eta 98.22 %). -> R10/R11/R12/R14 PASS.

**T00 (supplementary, an engineering decision):** MOSFET/diode comparison at 115 V; baseline SPA11N60C3 + RFUH10TF6S chosen (see `S2_results.md` T00 table).

**Figures:** SVGs converted to PNG (line-cycle view and switching zoom per case); `B_*` PNGs are envelope plots exported from the final-design RAW files.

## Files in this folder

Tag in the file name: **FINAL** = final design; **FINAL-DIAG** = final design, diagnostic/failed run; **HIST** = Phase 1 model or a superseded variant (historical).

| File | Tag | What it shows | Original source (project-relative) |
|---|---|---|---|
| `figures/01_FINAL_B_REG_T01c2__PFC_230V_250W_steady_final.png` | FINAL | Final PFC 230 V / 250 W steady state (regression) | `Results/Waveforms/B_REG_T01c2__PFC_230V_250W_steady_final.png` |
| `figures/02_HIST_S2_T01_case2_230V.png` | HIST | T01 230 V: bus, line current, V_AOUT | `Results/Waveforms/S2_T01_case2_230V.svg` |
| `figures/03_HIST_S2_T01_case2_230V_switching.png` | HIST | T01 230 V switching zoom | `Results/Waveforms/S2_T01_case2_230V_switching.svg` |
| `figures/04_HIST_S2_T01_case1_115V.png` | HIST | T01 115 V | `Results/Waveforms/S2_T01_case1_115V.svg` |
| `figures/05_HIST_S2_T01_case1_115V_switching.png` | HIST | T01 115 V switching zoom | `Results/Waveforms/S2_T01_case1_115V_switching.svg` |
| `figures/06_HIST_S2_T01_case3_88V.png` | HIST | T01 88 V (225 W) | `Results/Waveforms/S2_T01_case3_88V.svg` |
| `figures/07_HIST_S2_T01_case3_88V_switching.png` | HIST | T01 88 V switching zoom | `Results/Waveforms/S2_T01_case3_88V_switching.svg` |
| `figures/08_HIST_S2_T01_case4_264V.png` | HIST | T01 264 V | `Results/Waveforms/S2_T01_case4_264V.svg` |
| `figures/09_HIST_S2_T01_case4_264V_switching.png` | HIST | T01 264 V switching zoom | `Results/Waveforms/S2_T01_case4_264V_switching.svg` |
| `figures/10_HIST_wf_s2_230v.png` | HIST | LTspice GUI screenshot 230 V steady state (Phase 1 deck) | `Presentation/assets/ltspice/wf_s2_230v.png` |
| `figures/11_FINAL_B_T21_230_47__PFC_230V_47Hz.png` | FINAL | Final PFC at 230 V / 47 Hz | `Results/Waveforms/B_T21_230_47__PFC_230V_47Hz.png` |
| `figures/12_FINAL_B_T20_dc124__PFC_124V_DC_input.png` | FINAL | Final PFC with 124 V DC input | `Results/Waveforms/B_T20_dc124__PFC_124V_DC_input.png` |
| `results/01_HIST_S2_results.md` | HIST | S2 result tables: T01 (incl. loss breakdown, stresses), T00, T02, T03 | `Results/Tables/S2_results.md` |
| `results/02_FINAL_run_state_B.json` | FINAL | Phase B runner state with measured values of all B cases | `Simulation/S2_PFC/B/run_state_B.json` |
| `logs/01_HIST_S2_T01_Steady_c1_20261203-1019.log` | HIST | T01 c1 115 V | `Results/Logs/S2_T01_Steady_c1_20261203-1019.log` |
| `logs/02_HIST_S2_T01_Steady_c2_20261203-1031.log` | HIST | T01 c2 230 V | `Results/Logs/S2_T01_Steady_c2_20261203-1031.log` |
| `logs/03_HIST_S2_T01_Steady_c3_20261203-1025.log` | HIST | T01 c3 88 V | `Results/Logs/S2_T01_Steady_c3_20261203-1025.log` |
| `logs/04_HIST_S2_T01_Steady_c4_20261203-0320.log` | HIST | T01 c4 264 V (meas recovered from raw, see S2_results.md) | `Results/Logs/S2_T01_Steady_c4_20261203-0320.log` |
| `logs/05_FINAL_S2B_REG_T01c2_20261207-1934.log` | FINAL | Final regression 230 V | `Results/Logs/S2B_REG_T01c2_20261207-1934.log` |
| `logs/06_FINAL_S2B_T21_230_47_FAILED_20261207-1949.log` | FINAL | 47 Hz first attempt: raw read error (retried) | `Results/Logs/S2B_T21_230_47_FAILED_20261207-1949.log` |
| `logs/07_FINAL_S2B_T21_230_47_20261207-2141.log` | FINAL | 230 V / 47 Hz | `Results/Logs/S2B_T21_230_47_20261207-2141.log` |
| `logs/08_FINAL_S2B_T21_230_63_20261207-1954.log` | FINAL | 230 V / 63 Hz | `Results/Logs/S2B_T21_230_63_20261207-1954.log` |
| `logs/09_FINAL_S2B_T21_115_47_20261207-2000.log` | FINAL | 115 V / 47 Hz | `Results/Logs/S2B_T21_115_47_20261207-2000.log` |
| `logs/10_FINAL_S2B_T20_124_20261207-2006.log` | FINAL | 124 V DC | `Results/Logs/S2B_T20_124_20261207-2006.log` |
| `logs/11_FINAL_S2B_T20_370_20261207-2012.log` | FINAL | 370 V DC | `Results/Logs/S2B_T20_370_20261207-2012.log` |
| `logs/12_HIST_S2_T00_R6020PNJ_c1_20261203-1108.log` | HIST | T00 MOSFET alternative R6020PNJ | `Results/Logs/S2_T00_R6020PNJ_c1_20261203-1108.log` |
| `logs/13_HIST_S2_T00_UPSC600_c1_20261203-1113.log` | HIST | T00 diode alternative UPSC600 | `Results/Logs/S2_T00_UPSC600_c1_20261203-1113.log` |
