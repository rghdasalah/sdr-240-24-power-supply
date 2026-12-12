# Equivalence report - SDR240_Demo3_LLC_400V_10A.asc

* source netlist: `RunKits/4_S3_LLC_L6599A/C4_p0_full.net` (identical to `Simulation/S3_LLC/C/C4_p0_full.net` except portable include paths)
* schematic netlist: `SDR240_Demo3_LLC_400V_10A.net`, written by LTspice's own netlister (`LTspice.exe -netlist`, no simulation)

| check | result |
|---|---|
| element lines (name, nodes in pin order, value, model, parameters) | 75/75 identical; missing none; extra none |
| differing elements | none |
| directives (multiset) | identical (64 vs 64); same order: True |
| netlister auto-models (.model D/NMOS/PMOS) | identical |
| model/library files loaded (sha256) | identical (8 files); unresolved: none |

**Verdict: EQUIVALENT**

