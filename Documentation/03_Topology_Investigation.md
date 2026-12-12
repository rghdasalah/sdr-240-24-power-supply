# 03 — Topology Investigation

Goal: find the most likely internal architecture of the SDR-240-24 and separate clearly what is **known**, what is **supported**, what is **assumed** and what is **unknown**.

---

## 1. Evidence gathered

### 1.1 Manufacturer information [A]
The datasheet block diagram (page 2) contains these blocks, in signal order:

```
I/P → EMI FILTER & RECTIFIERS → PFC CIRCUIT → POWER SWITCHING → RECTIFIERS & FILTER → +V / −V
                                   ↑ PFC CONTROL      ↑ PWM & PFC CONTROL        ↑ DETECTION CIRCUIT
                                   U.V.P.            O.L.P.                     O.C.P., O.V.P.
FG                                                                              DC OK
```

The features list and specification table confirm:
- **"Built-in active PFC function, PF>0.93"**, so an active PFC stage exists.
- **DC input 124–370 VDC**, which is consistent with a diode bridge in front of the PFC.
- A **transformer-isolated** output (3 kVAC I/P-O/P withstand, > 100 MΩ isolation).
- **94 % efficiency**, free-air convection, **150 % peak** capability, and a **DC OK relay**.
- OTP sensing is "on heatsink of power switch".

### 1.2 External sources [B]
- Searches of distributor pages (Digi-Key, Mouser, Arrow, Octopart), Mean Well's DIN-rail short-form catalogue and installation manual, and repair forums found **no teardown, schematic or controller-IC identification** for the SDR-240. The only public information is the same block diagram.
- The general design practice below is well documented in semiconductor application notes (TI, ST, onsemi, Infineon): boost PFC for 75–1000 W, a 380–400 V bus, and an LLC or forward converter for the isolated stage.

### 1.3 What the block diagram does *not* say [D]
- The PFC mode (CCM, CrM/transition mode, interleaved, bridgeless).
- The DC-DC topology (forward, two-switch forward, active-clamp forward, LLC, half-bridge, flyback).
- Synchronous or diode output rectification.
- The controller ICs, switching frequencies and component values.
- The inrush limiting method, auxiliary supply type, and the DC OK and UVP thresholds.

> Note: the label **"PWM & PFC CONTROL"** could suggest a combined PFC + PWM controller IC (combo parts such as the CM6800 or FAN4800 family drive a PFC plus a forward converter, and the NCP1910 drives a PFC plus an LLC). Mean Well uses such generic labels across product families, so this is **weak evidence** and is not treated as proof of any specific topology.

## 2. Stage-by-stage assessment

| Stage | Exists? | Evidence | Proposed implementation for simulation |
|---|---|---|---|
| EMI filter | Yes | [A] block "EMI FILTER" | X-cap, common-mode choke (coupled inductors), Y-caps to FG. Values are typical [C], sized for a leakage current < 1 mA. |
| Inrush limiting | Yes (55 A/33 A specified) | [A] values; method [D] | NTC-equivalent resistance of ≈ 5 Ω cold (doc 02 §5.3), bypassed after start-up [C] |
| Input rectification | Yes | [A] "RECTIFIERS"; DC input supported | Full-wave diode bridge |
| Active PFC | Yes | [A] | Boost PFC, ≈ 400 V bus [C] |
| HV DC link | Yes (implied by PFC + hold-up) | [A] indirectly (20 ms hold-up) | ≈ 180 µF / 450 V electrolytic [Calc] |
| Isolated DC-DC | Yes | [A] "POWER SWITCHING" + isolation | **Topology [D].** See §3. |
| Transformer | Yes | [A] isolation rating | Coupled inductors with a realistic magnetising and leakage inductance |
| Secondary rectification | Yes | [A] "RECTIFIERS & FILTER" | Centre-tapped full-wave (Schottky first, synchronous optional) [C] |
| Output filter | Yes | [A] | LC filter with low-ESR caps, sized for 50 mVp-p |
| Feedback & isolation | Yes | [A] isolation + regulation spec | TL431-type reference + optocoupler (industry standard) [C] |
| Protections | Yes | [A] UVP, OLP, OCP, OVP, OTP, DC OK | Behavioural detection plus the real control action (see doc 05) |
| Auxiliary supply | Implied | [C] (every offline SMPS needs a controller bias supply) | Ideal bias source (not part of the power path) |

## 3. PFC stage: alternatives

| Option | Suitability at 240 W | LTspice model available | Assessment |
|---|---|---|---|
| **CCM boost, average current mode** | Industry default for ~150 W – 1 kW; low peak currents; PF > 0.99 at low line | **LT1248 / LT1249** (vendor models; LT1248 example uses an SPA11N60C3 MOSFET) | **Recommended.** Credible, explainable, and uses a vendor-validated controller model. |
| CrM / transition mode boost | Common up to about 250–300 W; peak current is 2× the average, so it is borderline at 240 W and 88 VAC | **LT8312** (vendor model) | A viable alternative. Variable frequency makes the analysis harder. |
| Interleaved / bridgeless / totem-pole | Used for higher power or > 95 % total efficiency | No ready controller model | Unlikely at 240 W in a cost-optimised DIN-rail unit [C]. Rejected. |

**Why the PF is lower at 230 VAC (0.94) than at 115 VAC (0.99) [B — standard PFC behaviour]:** at high line the input current is half as large. The fixed reactive current of the EMI-filter X-capacitors and the PFC input capacitor is therefore a larger fraction of it, and the current loop has less headroom near the zero crossings (crossover distortion). A credible model should **reproduce this trend**. That is a useful validation check, and it requires the EMI filter capacitance to be included.

## 4. Isolated DC-DC stage: alternatives

Requirements to satisfy: 400 V → 24 V (adjustable to 28 V), 10 A (15 A peak), a DC-DC efficiency of about 96–97 % (doc 02 §5.1), operation over the hold-up range (bus falling to ≈ 300 V), and free-air cooling.

| Option | Typical efficiency, 240 W / 24 V | LTspice controller model | Assessment |
|---|---|---|---|
| **LLC half-bridge resonant** (ZVS primary, ZCS-like secondary) | 95–97 % with diodes at 24 V; higher with SR | **None among ADI parts.** Needs a behavioural VCO/gate-drive controller (built from LTspice primitives) | **Recommended** [C]. It is the dominant topology for 150–500 W high-efficiency industrial PSUs with a PFC front end. It matches the 94 % total, free-air cooling and the 400 V regulated bus (LLC works best from a regulated bus). |
| Active-clamp forward | 92–95 % | **LT3752-1** (vendor model, high-voltage variant) | Strong alternative. It is PWM-controlled (matches the "PWM" wording), and the vendor model lowers implementation risk. The output inductor and its losses make 96–97 % stage efficiency harder. |
| Two-switch forward | 90–93 % | None directly (LT1243/UC384x-type PWM + behavioural gate drive) | A classic Mean Well topology in older/cheaper series. Hard to reconcile with a 94 % total efficiency. |
| Phase-shift full bridge | 93–95 % | LTC3722 | Overkill at 240 W (4 primary switches). Rejected. |
| Flyback (QR) | 88–91 % | LT3798 / LT8316 | Unsuitable for 10 A / 240 W at this efficiency. Rejected. |

### 4.1 Recommendation and its honesty statement
- **Proposed:** CCM boost PFC (LT1248 model) → 400 V bus → **LLC half-bridge** with a centre-tapped transformer, Schottky (optionally synchronous) rectification, a TL431 + opto feedback loop, and frequency control.
- This is an **engineering assumption [C]** chosen because it best fits the datasheet's efficiency, PFC and power-level evidence. **It is not claimed to be Mean Well's verified internal design.** All documentation and the interview material will state this.
- The **fallback** if the LLC behavioural controller proves numerically troublesome or too slow is an **active-clamp forward with the LT3752-1 vendor model**. Both options are explainable. The choice is open for the user's decision (see the summary questions).

### 4.2 Why LLC gains are relevant to the specification (for the interview)
- The 400 V bus is regulated by the PFC, so the LLC can be designed to operate near resonance at nominal conditions, which is its most efficient point.
- Primary ZVS eliminates turn-on switching loss in the 600 V MOSFETs.
- Secondary diodes turn off at near-zero current, so there is no reverse-recovery loss and EMI is lower.
- There is no output filter inductor: a capacitive output filter plus a small π-filter is enough.
- The hold-up requirement (bus falling to ≈ 300 V) sets the **maximum gain** requirement, M ≈ 1.3 [Calc, doc 05]. This drives the choice of the Lm/Lr ratio, which is a classic LLC design trade-off.
- Overload (150 % peak) and short circuit are handled by raising the switching frequency (current limiting) and then by hiccup. This maps directly to the datasheet's OLP/OCP behaviour.

## 5. Summary of classification

| Item | Class |
|---|---|
| EMI filter, bridge, active PFC, isolated switching stage, secondary rectifier and filter, OVP/OCP/OLP/UVP/OTP, DC OK | **[A]** |
| ~400 V bus, boost PFC, TL431 + opto feedback, NTC inrush limiting, centre-tapped secondary | **[C]** (strongly conventional) |
| CCM (versus CrM) PFC; LLC (versus forward) DC-DC | **[C]** (reasoned choice) |
| Exact ICs, frequencies, component values, thresholds of UVP/DC OK, auxiliary supply | **[D]** |
