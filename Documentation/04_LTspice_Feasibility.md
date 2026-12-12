# 04 — LTspice Feasibility

## 1. Installed environment (verified on this machine, 2026-12-02)

| Item | Finding | How verified |
|---|---|---|
| Executable | `C:\Users\pc\AppData\Local\Programs\ADI\LTspice\LTspice.exe` (per-user install) | File system |
| Version | **LTspice 26.1.1 for Windows** | Batch-run log header and the MCP bridge status |
| Libraries | `%LOCALAPPDATA%\LTspice\lib` with `sub/` (3241 model files), `sym/`, and `cmp/` (standard MOSFET/diode/BJT/cap/ind databases). Component change log dated 11/28/26, so the libraries are current. | File system |
| Examples | `%LOCALAPPDATA%\LTspice\examples\Applications` includes PFC (LT1248, LT1249, LT8312) and isolated DC-DC (LT3752, LTC3721, LTC3722) reference designs | File system |
| Batch mode | **Works.** `LTspice.exe -b rc_test.cir` produced `.log`, `.raw`, `.op.raw` and a **`.db` (SQLite `.meas` database)** in 0.12 s. `.meas` results appear in the log. | Test run in a scratch folder |
| Schematic → netlist | `LTspice.exe -netlist file.asc` (documented switch) converts `.asc` to `.net`, which validates every schematic file programmatically | LTspice reference docs |
| MCP bridge | `ltspice-mcp-bridge` attached to the user's running GUI (PID 5556). It can open and edit `.asc`, run simulations, and read `.log` and `.raw` data. | `status` call |
| Waveform post-processing | `.meas`, `.four` (THD), and FFT in the viewer. **Python 3.15.2 / 3.14.10 are installed** (Windows `py` launcher). Only the standard library is available, which includes `sqlite3` for `.db` `.meas` files and MCP waveform exports. *(Phase 1 wrongly reported "no Python": it checked only the bare `python` alias.)* | Shell check |

## 2. Simulation capabilities relevant to this project

| Capability | Use in this project |
|---|---|
| `.tran` with `startup`, `uic`, `.ic`, `steady` | Long switching transients; skipping start-up by pre-charging the bus and output |
| `savestate` / `loadstate` | **Key runtime saver:** simulate the PFC + DC-DC settling once, then start every test (load step, hold-up, OVP) from the settled state |
| `.meas` (AVG, RMS, PP, MAX, TRIG/TARG, PARAM) | All quantitative results: P_in, P_out, η, PF, ripple, hold-up time, rise time |
| `.four` | Input-current harmonics and THD (EN61000-3-2 information only) |
| `.step param` | Line/load sweeps, Vadj 24/28 V, frequency 47/63 Hz |
| FRA device (`@`/`&` probes, LTspice 26) | Loop-gain Bode plots of the switching converter, giving phase margin evidence for the transient design |
| Behavioural sources (B), switches (S), A-devices | Behavioural LLC VCO controller, opto, protection logic and timers, NTC |
| Coupled inductors (`K`) | Transformer, CM choke, LLC resonant tank |
| `.save` / Tstart | Keeping `.raw` files manageable for 100–300 ms runs |

## 3. Available models relevant to the proposed design

| Function | Model(s) found | Source | Notes |
|---|---|---|---|
| PFC controller (CCM, average current mode) | **LT1248**, LT1249 | ADI, `PowerProducts` | LT1248 pins: Isense, Iac, Mout, CAout, VAout, Vsense, OVP, PKlim, SS, Rset, Cset, Enable, Ref, GTDR. External sync is **not modelled** (per the symbol description). |
| PFC controller (CrM) | LT8312 | ADI | Alternative |
| Active-clamp forward controller | **LT3752-1** | ADI | Fallback DC-DC option |
| PWM (UC384x-class) | LT1243 | ADI | Possible two-switch forward option |
| LLC controller | **None** | — | A behavioural controller is required (VCO + dead time + soft start + burst/hiccup) |
| 600–650 V MOSFETs | SPA11N60C3 (650 V, 0.34 Ω), R6020PNJ (600 V, 0.19 Ω), AOD280A60, IPB65R420CFD, STP8NM60, STW11NM80 | `standard.mos` (VDMOS models) | Adequate for PFC and LLC primary switches |
| PFC boost diode (600 V fast) | UPSC600, RFN10/RFUH10/RFN20 (600 V, 10–20 A), MUR460 | `standard.dio` | |
| Bridge rectifier diodes | 1N4007 (1 A, too small for 2.6 A RMS in real hardware); RFN-series 600 V parts usable as a substitute | `standard.dio` | A generic bridge diode model with `Iave`/`Vpk` matched to a GBU-type bridge will be defined and **documented as such** |
| Secondary rectifiers (100–150 V) | MBR20100CT (10 A, 100 V), RB238NS100 (40 A, 100 V), RB228NS150 (30 A, 150 V) | `standard.dio` | 100 V or 150 V Schottky for a 24–28 V centre-tapped output |
| Synchronous rectifier MOSFETs | BSC082N10LS (100 V) and others (used in the LT3752-1 example) | `standard.mos` | Optional SR upgrade |
| Shunt reference | TLV431, LT1431 | ADI symbols | TL431-equivalent feedback |
| Optocoupler | 4N25…4N28, CNY17-x | ADI symbols | The CTR and bandwidth of these models are limited. A documented **behavioural opto** (CTR + pole) is preferred for loop clarity. |

## 4. What can be simulated accurately versus simplified

| Part | Fidelity | Comments |
|---|---|---|
| Bridge, boost PFC power stage, LT1248 control | **Switching level, vendor controller model** | Credible PF, THD, bus regulation and inrush |
| LLC power stage (MOSFETs, tank, transformer, rectifiers, output caps) | **Switching level** | Device models with real Rds(on), Coss, Qrr and Vf |
| LLC controller | **Behavioural** | The *functions* (VCO, dead time, soft start, OCP) are explicit and explainable. The IC is not real. |
| Feedback (TL431 + opto) | TL431 vendor model + behavioural opto | Gives a realistic loop for transient tests |
| Magnetics | **Simplified:** linear coupled inductors with DCR and leakage; **no core loss or saturation** | Core loss is added as an equivalent parallel resistance per winding, justified by a loss estimate and **listed as a model limitation**. LTspice's Chan model can show saturation if it is needed. |
| Capacitors | ESR/ESL via `Rser`/`Lser` | Values from typical datasheets of the capacitor class |
| Losses → efficiency | Conduction, switching (via device models), diode, and ESR losses modelled; core loss approximate; gate drive/aux/controller losses estimated and added as an explicit fixed load | The efficiency result is clearly labelled with what is and is not included |
| EMI filter | Lumped L/C with parasitic resistance | Enough for PF and inrush. Conducted EMI compliance is **not** claimed. |
| Protections | **Behavioural** detection logic acting on the real power stage | Thresholds from the datasheet; timers parameterised |
| Thermal (OTP, derating) | **Not simulated** | Logic demonstration only |
| Start-up 650 ms, overload 3 s timers | Real durations are **feasible but slow** | Running them at full duration once is planned as a validation run. Day-to-day tests use a parameterised, explicitly labelled timer scale. |

## 5. Numerical convergence and runtime risks

| Risk | Cause | Mitigation |
|---|---|---|
| **Long runtime** | Time scales differ by about 10⁴: 50 Hz line (20 ms) versus 100 kHz switching (10 µs) and ns-scale MOSFET edges. One full-system line cycle can need about 10⁵–10⁶ time steps. | Staged development; `savestate`/`loadstate`; `.ic` pre-charge of bus and output; `.save` subsets; Tstart windows. Runtimes will be **measured and reported**, not estimated. |
| Hard-switching edges / reverse recovery | PFC MOSFET + boost diode | Device models with realistic capacitances; small RC snubbers; gate resistors |
| LLC dead-time and ZVS transitions | Coss charging in ~100 ns | Explicit dead time (≈ 200–300 ns); keep MOSFET Coss in the model |
| Behavioural feedback loops (VCO, protection latches) | Instantaneous algebraic loops | Add RC poles or time delays; finite trise on A-devices; never feed a B-source straight back into itself |
| Coupled-inductor stiffness | K = 1 with large inductances | Use realistic K (0.98–0.995) or explicit leakage inductors |
| Start-up from 0 V | Large inrush plus controller soft start | Inrush is tested separately (bridge + NTC + bulk only); other tests start pre-charged |
| Raw file size | 100–300 ms of full-system data | `.save` only key nodes; disk space is monitored |
| PF/η measurement accuracy | `.meas` over a non-integer number of cycles | Always measure over an integer number of line cycles after settling; compression disabled (`.options plotwinsize=0`) |

**The LT1249 example runs its PFC at a 600 Hz "line"** to save runtime. That trick distorts PF and THD and will **not** be used for any reported number. It may only be used during early debugging.

## 6. Tooling gaps

1. **Python is available; packages are not.** Already possible with the standard library: `.meas` extraction (`sqlite3`, log parsing), calculations, CSV/Markdown result tables, and reading MCP waveform exports (SQLite).
   **Proposed installation (not done yet, awaiting your OK):** a project-local virtual environment `.venv` (`py -3.14 -m venv .venv`; 3.14 is preferred over 3.15 for wheel availability) containing:

   | Package | Purpose |
   |---|---|
   | `numpy` | Numerical arrays: independent RMS/PF/FFT cross-checks of the `.meas` results |
   | `matplotlib` | Waveform and result plots (PNG/SVG) for the report |
   | `spicelib` (optional) | Direct reading of LTspice binary `.raw` files, only if the MCP SQLite exports prove insufficient |

   Installation goes only into `.venv` inside the project, so the system Python is not modified. About 60 MB, from PyPI.
2. ~~PDF page rendering unavailable~~ Resolved: the page 3 graphs were extracted from the vector data (doc 02a).

## 7. How `.asc` files will be generated and validated

1. Read `SCHEMATIC-REFERENCE.md` (LTspice format reference) before writing any schematic.
2. Write the `.asc` file (and supporting `.lib`/`.sub` files in `Simulation/Models/`).
3. Validate with `LTspice.exe -netlist` or the MCP `get_schematic_netlist`, and check components, values and node connectivity against the intended netlist.
4. Run in batch (`-b`) or through the MCP bridge. Read the `.log` for **every** warning or error and record it.
5. Each test's `.log` and exported waveforms are kept in `Results/` and never edited by hand.
