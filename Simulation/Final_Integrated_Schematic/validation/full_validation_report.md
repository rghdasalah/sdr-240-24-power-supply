# Full validation: SDR240_Final_Integrated_System.asc vs recorded D5 results

* run: LTspice batch on the schematic copy in `validation/full_run/` (inputs sha256 in run_state.json), started 2026-12-10T14:13:23, finished 2026-12-10T15:05:07, wall 3104 s
* reference: `Simulation/S4_System/D/D5_p1_230_full.log` (read only)
* conditions: identical to D5 (230 VAC 50 Hz, 6 line cycles, 40 ns max step, alt solver, pre-charge .ic + nodeset)

## Solver
| D5 | schematic |
|---|---|
| solver = Alternate | solver = Alternate |
| Direct Newton iteration failed to find operating point. | Direct Newton iteration failed to find operating point. |
| Gmin stepping succeeded in finding the operating point. | Gmin stepping succeeded in finding the operating point. |
| Total elapsed time: 2073.937 seconds. | Total elapsed time: 3029.368 seconds. |
| Total iterations: 33575763 | Total iterations: 33581096 |

## Measurements
| measurement | D5 | schematic | difference | rel. | verdict |
|---|---|---|---|---|---|
| pin | 257.011827586 | 257.01534062 | +0.003513 | +0.001 % | PASS (tol 1.29) |
| vin_rms | 229.944859562 | 229.944858819 | -7.43e-07 | -0.000 % | PASS (tol 1.15) |
| iin_rms | 1.12544788576 | 1.12546340698 | +1.552e-05 | +0.001 % | PASS (tol 0.00563) |
| pf | 0.99312522943 | 0.993125111093 | -1.183e-07 | -0.000 % | PASS (tol 0.00497) |
| iin_pk | 1.63842272758 | 1.641746521 | +0.003324 | +0.203 % | PASS (tol 0.0492) |
| vbus_avg | 399.69477681 | 399.69386689 | -0.0009099 | -0.000 % | PASS (tol 2) |
| vbus_avg0 | 399.053287011 | 399.053580145 | +0.0002931 | +0.000 % | PASS (tol 2) |
| vbus_max | 406.882507324 | 407.148284912 | +0.2658 | +0.065 % | PASS (tol 12.2) |
| vbus_min | 387.010803223 | 387.035858154 | +0.02505 | +0.006 % | PASS (tol 11.6) |
| vbus_max_all | 408.623138428 | 408.391357422 | -0.2318 | -0.057 % | PASS (tol 12.3) |
| va_avg | 3.52138567455 | 3.52139828773 | +1.261e-05 | +0.000 % | PASS (tol 0.0176) |
| vo | 23.9971340155 | 23.9971339655 | -5e-08 | -0.000 % | PASS (tol 0.12) |
| vo_avg0 | 23.9971340079 | 23.9971339039 | -1.04e-07 | -0.000 % | PASS (tol 0.12) |
| vo_pp | 0.0279769898463 | 0.0279693604287 | -7.629e-06 | -0.027 % | PASS (tol 0.0028) |
| vo_max | 24.0121211898 | 24.0121211927 | +2.9e-09 | +0.000 % | PASS (tol 0.72) |
| vo_min | 23.9841442 | 23.9841518322 | +7.632e-06 | +0.000 % | PASS (tol 0.72) |
| io | 9.98632293601 | 9.98632291522 | -2.079e-08 | -0.000 % | PASS (tol 0.0499) |
| po | 239.343981406 | 239.343980423 | -9.83e-07 | -0.000 % | PASS (tol 1.2) |
| pllc | 248.875663152 | 248.877965405 | +0.002302 | +0.001 % | PASS (tol 1.24) |
| eta | 0.931256680495 | 0.931243947719 | -1.273e-05 | -0.001 % | PASS (tol 0.00466) |
| eta_llc | 0.961701029239 | 0.961692129044 | -8.9e-06 | -0.001 % | PASS (tol 0.00481) |
| eta_fe_pfc | 0.968343229529 | 0.968338951308 | -4.278e-06 | -0.000 % | PASS (tol 0.00484) |
| fsw | 100.504328585 | 100.503399613 | -0.000929 | -0.001 % | PASS (tol 0.503) |
| fsw_min | 96.7120056152 | 96.7031936646 | -0.008812 | -0.009 % | PASS (tol 2.9) |
| fsw_max | 104.335678101 | 104.334663391 | -0.001015 | -0.001 % | PASS (tol 3.13) |
| bur_max | 0.0 | 0.0 | +0 | - | PASS (tol 0.001) |
| ilr_pk | 2.45184707642 | 2.45049285889 | -0.001354 | -0.055 % | PASS (tol 0.0736) |
| visen_max | 0.0203597787768 | 0.0203676633537 | +7.885e-06 | +0.039 % | PASS (tol 0.000611) |
| vline_min | 1.62571680546 | 1.6257199049 | +3.099e-06 | +0.000 % | PASS (tol 0.00813) |
| lat_max | 0.0 | 0.0 | +0 | - | PASS (tol 0.001) |
| dst_max | 0.0 | 0.0 | +0 | - | PASS (tol 0.001) |
| vdelay_max | 2.67032032752e-06 | 2.67032032752e-06 | +0 | +0.000 % | PASS (tol 0.001) |
| fla_max | 4.18441073347e-06 | 4.18441095373e-06 | +2.203e-13 | +0.000 % | PASS (tol 0.001) |
| dok_min | 11.9997358213 | 11.9997358242 | +2.9e-09 | +0.000 % | PASS (tol 0.06) |
| p_vcc_pfc | 0.175842870193 | 0.175843522789 | +6.526e-07 | +0.000 % | PASS (tol 0.000879) |
| p_vcc_llc | 0.0998138448092 | 0.0998138451585 | +3.493e-10 | +0.000 % | PASS (tol 0.000499) |
| p_vb_sec | 0.0235600859413 | 0.0235600299387 | -5.6e-08 | -0.000 % | PASS (tol 0.000118) |
| vsgnd_pp | 6.36904751161e-10 | 5.74410741194e-10 | -6.249e-11 | -9.812 % | PASS (tol 0.001) |
| t_reg | 5.37674842412e-05 | 5.37514937828e-05 | -1.599e-08 | -0.030 % | PASS (tol 1.61e-06) |
| vo_peak_all | 24.1711120589 | 24.1709327688 | -0.0001793 | -0.001 % | PASS (tol 0.725) |
| vds_pfc_max | 409.587371826 | 409.586517334 | -0.0008545 | -0.000 % | PASS (tol 12.3) |
| vds_llc_hi_max | 406.862754583 | 407.825172186 | +0.9624 | +0.237 % | PASS (tol 12.2) |
| vds_llc_lo_max | 407.293212891 | 407.460144043 | +0.1669 | +0.041 % | PASS (tol 12.2) |
| vr_d1_max | 50.1482181549 | 50.0952415466 | -0.05298 | -0.106 % | PASS (tol 1.5) |
| vr_d2_max | 50.0093631744 | 50.0321483612 | +0.02279 | +0.046 % | PASS (tol 1.5) |
| vcr_pp | 205.049972534 | 205.024116516 | -0.02586 | -0.013 % | PASS (tol 6.15) |
| vds_pfc_max_w | 407.82623291 | 407.806182861 | -0.02005 | -0.005 % | PASS (tol 12.2) |
| vref_min | 7.49258613586 | 7.49258613586 | +0 | +0.000 % | PASS (tol 0.0375) |

## .four I(Lsrc) at fline
* THD: D5 5.214995 %, schematic 5.215373 % -> PASS (tol 0.25 %-points)
* fundamental amplitude: D5 1.589, schematic 1.589

## Warnings/errors in the schematic run log (beyond the D5 ones)
* none

* `t_bus380` (WHEN V(BUS)=380 RISE=1): FAIL in D5 and FAIL here - the bus is pre-charged to 400 V and never rises through 380 V.

## RESULT: PASS - schematic reproduces D5 within tolerance
