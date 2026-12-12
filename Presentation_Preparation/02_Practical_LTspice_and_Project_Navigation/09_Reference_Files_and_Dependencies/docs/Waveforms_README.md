# Waveform snapshots

PNG files (`<test>__<what>.png`) are min/max-envelope snapshots exported 2026-12-09 by `Simulation/Tools/export_waveforms.py` from the LTspice .raw files, before RAW cleanup. The doc section for each test is written in its plot title. The SVG files are earlier exports (S1/S2 Phase 1). To see full interactive waveforms, open the matching .asc/.net in LTspice and run it (`RunKits/` has ready-to-run copies).

| File | RAW kept? |
|---|---|
| `B_REG_T01c2__PFC_230V_250W_steady_final.png` | yes |
| `B_T02c_c1__PFC_startup_230V_final_B1b.png` | yes |
| `B_T02c_c2__PFC_startup_115V_final_B1b.png` | yes |
| `B_T03b_115__PFC_loadstep_115V.png` | no (plot only) |
| `B_T03c_88__PFC_loadstep_88V_final.png` | yes |
| `B_T18b__AC_brownout_final.png` | yes |
| `B_T20_dc124__PFC_124V_DC_input.png` | no (plot only) |
| `B_T21_230_47__PFC_230V_47Hz.png` | no (plot only) |
| `C2_a_full__L6599A_LLC_400V_10A.png` | yes |
| `C2_b3_noload_133__no_load_burst_Rfmax_1k33_FAIL.png` | no (plot only) |
| `C2_b3_noload_169__no_load_burst_Rfmax_1k69_PASS.png` | no (plot only) |
| `C2_g6_step__light_load_step_0p1_0p2A.png` | yes |
| `C4_e1_ramp__load_ramp_to_20A_CC.png` | no (plot only) |
| `C4_e2_cc12__1p2ohm_overload_CC_hiccup_TIMESCALED.png` | yes |
| `C4_e2s_css22__dead_short_Css_0u22_still_latches.png` | no (plot only) |
| `C4_e2s_short__dead_short_LATCH_limitation.png` | yes |
| `C4_e3b_ovp10__opto_open_OVP_hiccup.png` | yes |
| `C4_p0_full__L6599A_LLC_with_protection_10A.png` | yes |
| `C4_p1_300v__300V_bus_10A.png` | no (plot only) |
