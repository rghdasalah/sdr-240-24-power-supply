# Smoke test - SDR240_Final_Integrated_System.asc (isolated copy)

Purpose: prove that the schematic runs directly in LTspice from its own folder, with portable paths, and that every model loads. **Smoke numbers are not performance evidence.**

* Copy: `validation/smoke/SDR240_smoke_2ms.asc` plus the `.asy` symbols and `models/`.
* Only change in the copy: `.tran 0 {tstop} 0 40n` became `.tran 0 2m 0 40n` (`diff` shows that single line). The deliverable was not modified.
* Command: `LTspice.exe -b SDR240_smoke_2ms.asc`, a batch run of the schematic itself. The netlist is produced by LTspice from the `.asc`.
* LTspice 26.1.1 used the alternate solver, as D5 does. Direct Newton failed, then Gmin stepping succeeded (D5 shows the same sequence). Elapsed time 130.0 s; exit code 0; no errors.
* Files loaded: the four project files came from `./models/` (the `smoke/models` copy): `SDR240_models.lib`, `D5_merged.nodeset`, `L6599A_macro.sub`, `C4_secprot.sub`. The LTspice library files came from LTspice's own `lib/sub` and `lib/cmp` folders: `LT1248.sub`, `LT1431.sub`, `PC817.sub`, `LTC.lib`, `LTC3.lib`, `standard.dio` and `standard.mos`. No absolute project paths remain.
* Measurements: those whose window lies after 2 ms FAIL, as expected (D5 windows start at 40 ms). The ones inside the window:

| measurement | smoke (0-2 ms) | D5 full run |
|---|---|---|
| t_reg | 5.3751e-05 s | 5.377e-05 s |
| vdelay_max | 2.6703e-06 V | 2.67e-06 V |
| lat_max / dst_max | 0 / 0 | 0 / 0 |
| vo_peak_all (0-2 ms only) | 24.0 V | 24.17 V (whole run) |
| vbus_max_all (0-2 ms) | 400.69 V | 408.62 V (whole run) |

Result: **PASS** - the schematic simulates directly, with the D5 configuration, from a self-contained folder.
