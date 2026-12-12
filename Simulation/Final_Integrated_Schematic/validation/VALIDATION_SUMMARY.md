# SDR240_Final_Integrated_System.asc - equivalence and validation summary (2026-12-10)

| check | method | result |
|---|---|---|
| Geometric/layout check | `_build/make_final_schematic.py` (union-find connectivity on the drawn wires) | 0 errors. 134/134 elements drawn; 532 wire segments; 7 dot-less crossings. Isolation boundary crosses only Riso, Cyiso, X1, X3. |
| Electrical equivalence | `LTspice.exe -netlist` on the `.asc`, compared with D5 (`equivalence_report.md`) | **EQUIVALENT**: 134/134 element lines identical (nodes in pin order, values, models, parameters); 82/82 nets identical; 75/75 directives identical and in D5 order; all 11 included model files sha256-identical to the ones D5 loads; 0–SGND coupling only via Riso and Cyiso, as in D5 |
| Smoke test | isolated copy, `.tran` cut to 2 ms, `LTspice -b` on the `.asc` (`smoke_test_summary.md`) | **PASS**: runs from its own folder; same operating-point path as D5 (alt solver, Gmin stepping); all models resolve through portable paths |
| Full validation | byte-identical copy, unchanged D5 setup, `LTspice -b` on the `.asc` (`full_validation_report.md`) | **PASS**: all 48 numeric measurements within tolerance (the 49th, t_bus380, FAILs identically in both runs); THD 5.215 % vs 5.215 %; no new warnings |

Key results (D5 → schematic):

| quantity | D5 | schematic |
|---|---|---|
| Vo | 23.99713 V | 23.99713 V |
| Io | 9.98632 A | 9.98632 A |
| Po | 239.344 W | 239.344 W |
| Pin | 257.012 W | 257.015 W |
| Overall efficiency | 93.126 % | 93.124 % |
| PF | 0.99313 | 0.99313 |
| Input-current THD | 5.215 % | 5.215 % |
| Vbus avg | 399.695 V | 399.694 V |
| LLC fsw avg | 100.504 kHz | 100.503 kHz |
| Vo ripple p-p | 27.98 mV | 27.97 mV |
| Q1 Vds max | 406.86 V | 407.83 V (+0.24 %) |

The largest deviations are in switching-edge peaks: iin_pk +0.20 % and Q1 Vds max +0.24 %. LTspice's netlister writes the elements in a different order from D5, which changes the matrix ordering and the time-step history; the circuit itself is identical.

`t_bus380` does not trigger in either run, because the bus is pre-charged to 400 V and never rises through 380 V.

Run time: 3029 s, against 2074 s for D5. Iterations: 33.58 M, against 33.58 M for D5.

The full run's RAW file (1.46 GB) is in `validation/full_run/`. It duplicates the size of the D5 RAW and can be deleted once it is no longer needed; the log and the reports hold all the results.
