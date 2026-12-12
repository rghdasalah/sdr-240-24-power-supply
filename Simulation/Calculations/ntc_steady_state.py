"""
ntc_steady_state.py - steady-state temperature / resistance / loss of the NTC_5R model
when it stays in circuit at full load.  [Calc] - standard library only.

Model (identical to Models/SDR240_models.lib, subckt NTC_5R):
    R(T) = R25 * exp(B * (1/(T+273.15) - 1/298.15))
    thermal: Cth to "ground", Rth to an ambient source Tamb
Equilibrium:  T - Tamb = Rth * I_rms^2 * R(T)       (solved by bisection; f(T) is monotonic)

Parameter classes: R25 [A]-derived (S1 report), B, Rth, Cth [C] (typical for a 5 ohm / ~5 A
disc power NTC; a real part's datasheet would replace them).

Run: py -3.14 -I ntc_steady_state.py
"""
import math

R25, B, RTH, CTH = 5.0, 3000.0, 50.0, 1.6


def R(T):
    return R25 * math.exp(B * (1 / (T + 273.15) - 1 / 298.15))


def equilibrium(irms, tamb):
    f = lambda T: (T - tamb) - RTH * irms ** 2 * R(T)
    lo, hi = tamb, 400.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            hi = mid
        else:
            lo = mid
    T = 0.5 * (lo + hi)
    return T, R(T), irms ** 2 * R(T)


# Operating points: input RMS current through the NTC (series with the line).
#   I = P_in / (V * PF); P_in = P_out / eta_assumed
CASES = [
    # label, Vrms, Pout [W], eta [-] (system, assumed), PF [-]
    ("115 VAC, 240 W (eta 0.94 datasheet, PF 0.99 datasheet)", 115, 240, 0.94, 0.99),
    ("230 VAC, 240 W (eta 0.94, PF 0.94 datasheet)", 230, 240, 0.94, 0.94),
    ("88 VAC, 216 W = 90 % derating (eta 0.92 assumed, PF 0.99)", 88, 216, 0.92, 0.99),
    ("datasheet AC current 2.6 A @115 VAC (worst-case typ.)", None, None, None, None),
]

if __name__ == "__main__":
    print(f"NTC model: R25={R25} ohm, B={B} K, Rth={RTH} K/W, Cth={CTH} J/K, tau_th={RTH*CTH:.0f} s\n")
    print("| Operating point | I_rms [A] | T_amb [degC] | T_NTC [degC] | R_hot [ohm] | P_NTC [W] | P_NTC/P_in [%] |")
    print("|---|---|---|---|---|---|---|")
    for lab, v, po, eta, pf in CASES:
        if v is None:
            irms, pin = 2.6, 240 / 0.94
        else:
            pin = po / eta
            irms = pin / (v * pf)
        for tamb in (25, 60):
            T, r, p = equilibrium(irms, tamb)
            print(f"| {lab} | {irms:.2f} | {tamb} | {T:.0f} | {r:.3f} | {p:.2f} | {100*p/pin:.2f} |")
    # hot-restart: cold vs hot resistance and its effect on the first-peak inrush (linear estimate)
    print("\nHot-restart estimate (230 VAC stiff source, cold-path S1 result 54.6 A with R_NTC = 5 ohm):")
    Rrest = 325.3 / 54.6 - 5.0   # remaining path resistance implied by the S1 result [Calc]
    for lab, v, po, eta, pf in CASES[:1]:
        T, r, p = equilibrium(po / eta / (v * pf), 25)
        print(f"  implied rest-of-path R = {Rrest:.2f} ohm; hot R_NTC = {r:.3f} ohm "
              f"-> I_pk ~ {325.3/(Rrest+r):.0f} A (linear estimate, to be checked by simulation S1_T03 case 5)")
