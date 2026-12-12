"""
llc_design.py - Stage S3a: LLC half-bridge DC-DC design calculations. [Calc], standard library only.

Every value that Simulation/S3_LLC/build_S3.py will use is computed or justified here. The script
writes Results/Tables/S3_design_calculations.md. Nothing here is a simulation result of the LLC:
the gain curve, ZVS and currents are verified later in S3a (open-loop sweep).

Device data marked [Sim-char] were MEASURED on the LTspice library models by
Simulation/S3_LLC/Characterization/char_coss.py (Q_oss) and char_vf.py (Schottky I-V).

Method: first-harmonic approximation (FHA). FHA is exact only at resonance; below resonance it
under-estimates the real peak gain and the error grows with load, so every gain requirement carries
a 10 % margin and the real curve is measured in S3a.

Run: py -3.14 -I llc_design.py
"""
import math, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
VF_TAB = json.load(open(os.path.join(ROOT, "Simulation", "S3_LLC", "Characterization", "vf_table.json")))

# ---------------- specification [A] and system assumptions ----------------
VO, VO_MAX = 24.0, 28.0          # [A] nominal and maximum adjusted output
IO = 10.0                        # [A] rated current at 24 V
P_RATED = 240.0                  # [A] rated power -> 8.57 A at 28 V
I_PEAK = 15.0                    # [A] 15 A / 360 W for 3 s
I_CL = 16.0                      # [C] current-limit target 15-16 A (doc 02 R20); design uses 16 A
VBUS_NOM = 400.0                 # [Sim] S2 regulated bus (doc 09)
VBUS_LOW = 380.0                 # [C] bus during heavy load: S2 ripple trough 377.8-388.5 V (doc 09 s5)
VBUS_HOLD = 300.0                # [C] minimum bus for regulation; sets C_bulk = 180 uF (doc 02 s5.4)
VBUS_MAX_SS = 412.0              # [Sim] highest steady bus sample (doc 09 s5, 88 VAC)
VBUS_MAX_TR = 443.0              # [Sim] start-up peak after the OVP change (doc 09 s6.3)
C_BULK = 180e-6                  # S1/S2
FR = 100e3                       # [C] series resonance (doc 05 s2.3): magnetics size vs runtime
T_DEAD = 250e-9                  # [C] doc 05; checked below against the ZVS charge
R_SEC = 3e-3                     # [C] DCR per secondary half-winding (doc 07)
R_OUT = 5e-3                     # [C] pi-filter DCR + output-current shunt (doc 07: 3 mOhm shunt)
C_TX = 20e-12                    # [C] primary winding capacitance (typical ETD34-class)
MARGIN = 1.10                    # [C] FHA gain margin (FHA error + Lr/Cr tolerance)
RECT = "RB238NS100"              # chosen rectifier (see s3)
MOSFET = "IPB65R420CFD"          # chosen primary switch (see s3)
QOSS = {"SPA11N60C3": 34.3e-9, "R6020PNJ": 114.5e-9, "IPB65R420CFD": 25.9e-9}   # @400 V [Sim-char]
EOSS = {"SPA11N60C3": 4.72e-6, "R6020PNJ": 10.40e-6, "IPB65R420CFD": 2.62e-6}
RON = {"SPA11N60C3": 0.34, "R6020PNJ": 0.19, "IPB65R420CFD": 0.378}             # model Ron [B]
VDS = {"SPA11N60C3": 650, "R6020PNJ": 600, "IPB65R420CFD": 650}                 # datasheet rating [B]

out = []
P = out.append


def vf(i, name=RECT):
    """Forward drop at current i from the measured table (linear interpolation) [Sim-char]."""
    t = VF_TAB[name]
    if i <= t[0][0]:
        return t[0][1]
    for (i0, v0), (i1, v1) in zip(t, t[1:]):
        if i <= i1:
            return v0 + (v1 - v0) * (i - i0) / (i1 - i0)
    return t[-1][1]


def vf_eff(io, name=RECT, n=2000):
    """Effective drop V_F,eff = P_diodes / Io for a centre-tapped rectifier at resonance:
    each diode conducts a half-sine of peak (pi/2)*Io for half of the period."""
    ipk = math.pi / 2 * io
    p = sum(vf(ipk * math.sin(math.pi * (k + 0.5) / n), name) * ipk * math.sin(math.pi * (k + 0.5) / n)
            for k in range(n)) / n / 2 * 2          # average over one diode's half period, x2 diodes, /2 duty
    return p / io


def vo_eff(vo, io):
    """Output voltage reflected to the transformer: Vo + V_F,eff + resistive drops (secondary + output path)."""
    isec_rms = math.pi / 4 * io                       # half-sine per half-winding, RMS over the full period
    return vo + vf_eff(io) + (2 * isec_rms**2 * R_SEC) / io + io * R_OUT


def M_fha(fn, ln, q):
    """FHA voltage gain of the half-bridge LLC (normalised to n*Vo'/(Vbus/2))."""
    a = 1 + 1 / ln - 1 / (ln * fn * fn)
    b = q * (fn - 1 / fn)
    return 1 / math.sqrt(a * a + b * b)


def peak(ln, q):
    """Peak gain and its normalised frequency (search below resonance)."""
    best = (0, 0)
    fn = 0.15
    while fn < 1.0:
        m = M_fha(fn, ln, q)
        if m > best[0]:
            best = (m, fn)
        fn += 0.0005
    return best


def fn_for(mreq, ln, q, fn_lo, fn_hi=4.0):
    """Normalised frequency on the inductive (right) side of the peak where M = mreq (bisection)."""
    lo, hi = fn_lo, fn_hi
    if M_fha(hi, ln, q) > mreq:
        return None                                   # cannot regulate this low within fn_hi
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if M_fha(mid, ln, q) > mreq:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ======================= 1. Rectifier drop and turns ratio =======================
P("# S3 LLC design calculations (auto-generated by Simulation/Calculations/llc_design.py)\n")
P("All values are **[Calc]** (FHA hand calculation) unless tagged. Device data tagged **[Sim-char]** were "
  "measured on the LTspice library models (logs `Results/Logs/S3_C5_coss_*.log`, `S3_C6_vf_*.log`).\n")
P("## 1. Effective rectifier drop and turns ratio\n")
P(f"Rectifier: {RECT} (centre-tapped, one diode per half-winding). Each diode carries a half-sine of peak "
  "(π/2)·I_o. V_F,eff = (diode power)/I_o, integrated over the measured I-V curve [Sim-char].\n")
P("| I_o [A] | Diode peak [A] | V_F,eff [V] | Diode loss (2 diodes) [W] | V_o' = V_o + V_F,eff + I·R drops at 24 V [V] |")
P("|---|---|---|---|---|")
for io in (0.5, 2.5, 5, 8.57, 10, 15, 16):
    P(f"| {io:g} | {math.pi/2*io:.1f} | {vf_eff(io):.3f} | {vf_eff(io)*io:.2f} | {vo_eff(VO, io):.3f} |")
P("")
vo_full = vo_eff(VO, IO)
n_exact = (VBUS_NOM / 2) / vo_full
N = 8.0
P(f"- Resonant operation (M = 1) at the nominal point needs n = (V_bus/2)/V_o' = 200/{vo_full:.3f} = **{n_exact:.2f}**.")
P(f"- **Chosen n = {N:.0f}** (e.g. N_p : N_s = 32 : 4 + 4). Rounding down puts the nominal point at "
  f"M = {N*vo_full/200:.3f}, i.e. just *above* resonance: the inductive region, where ZVS is natural and "
  "the secondary diodes still commutate softly. Rounding up (n = 8.25) would put it below resonance and "
  "spend gain margin that the 300 V hold-up point needs.\n")

# ======================= 2. Operating points =======================
pts = [  # label, Vbus, Vo, Io
    ("P1 Nominal", VBUS_NOM, VO, IO),
    ("P2 Hold-up end", VBUS_HOLD, VO, IO),
    ("P3 28 V adjust, 240 W", VBUS_LOW, VO_MAX, P_RATED / VO_MAX),
    ("P4 Peak load 15 A", VBUS_LOW, VO, I_PEAK),
    ("P5 Current limit 16 A", VBUS_LOW, VO, I_CL),
    ("P6 No load, max steady bus", VBUS_MAX_SS, VO, 0.0),
    ("P7 No load, start-up bus peak", VBUS_MAX_TR, VO, 0.0),
]
R_NOM = vo_full / IO
RAC_NOM = 8 * N * N * R_NOM / math.pi**2
P("## 2. Operating points and required gain\n")
P(f"M_req = n·V_o'/(V_bus/2). Load expressed as Q/Q_full = R_ac,full/R_ac = I_o·V_o'(full)/(I_o,full·V_o'): "
  f"R_ac = 8n²R/π², R = V_o'/I_o. Full-load R_ac = 8·{N:.0f}²·{R_NOM:.3f}/π² = **{RAC_NOM:.1f} Ω**.\n")
P("| Point | V_bus [V] | V_o [V] | I_o [A] | V_o' [V] | M_req | Load (Q/Q_full) | Why it matters |")
P("|---|---|---|---|---|---|---|---|")
why = {"P1": "Efficiency point; sets n", "P2": "Highest gain at rated load (20 ms hold-up)",
       "P3": "Highest output voltage at rated power", "P4": "Datasheet peak load, no shutdown allowed",
       "P5": "Constant-current limit (R20); gain must still exist here", "P6": "Lowest gain: must regulate at no load",
       "P7": "Lowest gain during start-up overshoot"}
rows = []
for lab, vb, vo, io in pts:
    vop = vo_eff(vo, io) if io > 0 else vo + vf(0.05)
    mreq = N * vop / (vb / 2)
    qrel = (io / vop) / (IO / vo_full) if io > 0 else 0.0
    rows.append((lab, vb, vo, io, vop, mreq, qrel))
    P(f"| {lab} | {vb:.0f} | {vo:.0f} | {io:.2f} | {vop:.2f} | {mreq:.3f} | {qrel:.2f} | {why[lab[:2]]} |")
P("")

# ======================= 3. Ln / Q selection =======================
P("## 3. Choice of L_n = L_m/L_r and Q (FHA)\n")
P(f"For each L_n the largest full-load Q is found for which the FHA *peak* gain at every loaded point is ≥ "
  f"{MARGIN:.2f} × M_req at that point's own Q (= Q_full × load ratio). P6/P7 (no load) are checked separately.\n")
P("| L_n | Q_full,max | Limiting point | Q used (0.9×) | L_r [µH] | C_r [nF] | L_m [µH] | f at P2 [kHz] | f at P1 [kHz] | I_m,pk at P1 [A] | I_pri,rms at P1 [A] | M_∞ = L_n/(L_n+1) | Comment |")
P("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
loaded = [r for r in rows if r[3] > 0]
lnres = {}
for ln in (3, 4, 5, 6, 7, 8):
    qmax, lim = None, None
    q = 0.05
    while q < 1.5:
        ok = True
        for lab, vb, vo, io, vop, mreq, qrel in loaded:
            if peak(ln, q * qrel)[0] < MARGIN * mreq:
                ok, lim_now = False, lab
                break
        if not ok:
            lim = lim_now
            break
        qmax = q
        q += 0.005
    lnres[ln] = qmax
    qd = 0.9 * qmax
    z0 = qd * RAC_NOM
    lr, cr = z0 / (2 * math.pi * FR), 1 / (2 * math.pi * FR * z0)
    lm = ln * lr
    p1, p2 = rows[0], rows[1]
    f2 = fn_for(p2[5], ln, qd, peak(ln, qd)[1])
    f1 = fn_for(p1[5], ln, qd, peak(ln, qd)[1])
    im = N * vo_full / (4 * lm * f1 * FR)
    ip = math.sqrt((math.pi * IO / (2 * math.sqrt(2) * N)) ** 2 + im**2 / 3)
    minf = ln / (ln + 1)
    cm = ("too little M_∞ margin at no load (P7)" if minf > rows[6][5] else
          "largest magnetising current" if ln <= 3 else
          "widest frequency range" if ln >= 7 else "")
    P(f"| {ln} | {qmax:.3f} | {lim.split()[0]} | {qd:.3f} | {lr*1e6:.0f} | {cr*1e9:.1f} | {lm*1e6:.0f} | "
      f"{f2*FR/1e3:.1f} | {f1*FR/1e3:.1f} | {im:.2f} | {ip:.2f} | {minf:.3f} | {cm} |")
P("")

LN = 5.0
Q_DES = 0.9 * lnres[int(LN)]
P("**Observation.** L_m comes out at about 270–370 µH for every L_n: the gain needed at P2 and P5 essentially fixes "
  "L_m, and L_n only redistributes the rest between L_r and C_r. The magnetising current at the nominal point is therefore "
  "≈ 1.3–1.6 A whatever L_n is chosen, about 6× more than ZVS needs (§7). This is the price of the 300 V hold-up gain "
  "plus a 16 A current limit. The doc 07 loss forecast assumed L_m ≈ 600 µH (I_m,pk 0.82 A); the primary conduction loss "
  "will be somewhat higher than that forecast (§6).\n")
P(f"**Chosen L_n = {LN:.0f}.** Reasons: (a) L_n ≤ 4 gives the largest magnetising current (primary conduction loss at every "
  "load); (b) L_n ≥ 7 gives the widest frequency range and L_n = 8 leaves too little no-load gain margin at the start-up "
  "bus peak; (c) L_n = 5–6 is the usual compromise for 200–300 W LLCs [C], and 5 has the higher Q limit of the two. "
  f"Q is taken at 90 % of the limit for extra margin: **Q_full = {Q_DES:.3f}**. In every row the limiting point is P5 "
  "(16 A current limit at a 380 V bus), not the hold-up point P2.\n")

# ======================= 4. Resonant tank values =======================
Z0 = Q_DES * RAC_NOM
CR_EXACT = 1 / (2 * math.pi * FR * Z0)
LR_EXACT = Z0 / (2 * math.pi * FR)
CR = 33e-9 if abs(CR_EXACT - 33e-9) < abs(CR_EXACT - 27e-9) else 27e-9
for c in (15e-9, 18e-9, 22e-9, 27e-9, 33e-9, 39e-9, 47e-9, 56e-9, 68e-9):     # E6/E12 film values
    if abs(c - CR_EXACT) < abs(CR - CR_EXACT):
        CR = c
LR = 1 / ((2 * math.pi * FR) ** 2 * CR)
LR = round(LR * 1e6) * 1e-6
FR_ACT = 1 / (2 * math.pi * math.sqrt(LR * CR))
LM = round(LN * LR * 1e6 / 10) * 10e-6
LN_ACT = LM / LR
Q_ACT = math.sqrt(LR / CR) / RAC_NOM
P("## 4. Resonant tank\n")
P("| Quantity | Exact | Chosen | Note |")
P("|---|---|---|---|")
P(f"| Z_0 = Q·R_ac | {Z0:.1f} Ω | {math.sqrt(LR/CR):.1f} Ω | |")
P(f"| C_r = 1/(2π f_r Z_0) | {CR_EXACT*1e9:.1f} nF | **{CR*1e9:.0f} nF** | Nearest E12 film value (polypropylene, ≥ 630 V DC) |")
P(f"| L_r = 1/((2π f_r)² C_r) | {LR_EXACT*1e6:.1f} µH | **{LR*1e6:.0f} µH** | Recomputed from the chosen C_r |")
P(f"| f_r | 100 kHz | **{FR_ACT/1e3:.1f} kHz** | |")
P(f"| L_m = L_n·L_r | {LN*LR*1e6:.0f} µH | **{LM*1e6:.0f} µH** | Rounded to 10 µH |")
P(f"| L_n, Q_full (as built) | | **{LN_ACT:.2f}, {Q_ACT:.3f}** | |")
P(f"| f_p = 1/(2π√((L_r+L_m)C_r)) | | {1/(2*math.pi*math.sqrt((LR+LM)*CR))/1e3:.1f} kHz | Second resonance (no-load lower limit) |")
P("")

# ======================= 5. Frequencies at the operating points =======================
P("## 5. Predicted operating frequency at each point (FHA, as built)\n")
P("| Point | M_req | FHA peak gain at this load | Margin | f_n | f_sw [kHz] | Region |")
P("|---|---|---|---|---|---|---|")
freqs = {}
for lab, vb, vo, io, vop, mreq, qrel in rows:
    q = Q_ACT * qrel
    if io > 0:
        mp, fp = peak(LN_ACT, q)
    else:
        mp, fp = float("inf"), 0.2
    fn = fn_for(mreq, LN_ACT, q, max(fp, 0.2), 6.0)
    freqs[lab[:2]] = fn * FR_ACT if fn else None
    reg = "—" if fn is None else ("above f_r (inductive, ZVS)" if fn > 1.0 else "below f_r, right of peak (inductive, ZVS)")
    mps = "∞ (Q→0)" if io == 0 else f"{mp:.3f}"
    mg = "—" if io == 0 else f"{mp/mreq:.2f}"
    fs = "no solution ≤ 6 f_r" if fn is None else f"{fn*FR_ACT/1e3:.1f}"
    P(f"| {lab} | {mreq:.3f} | {mps} | {mg} | {'' if fn is None else f'{fn:.3f}'} | {fs} | {reg} |")
P("")
P(f"- No-load (P6/P7): the FHA high-frequency asymptote is M_∞ = L_n/(L_n+1) = {LN_ACT/(LN_ACT+1):.3f}, below "
  f"M_req = {rows[5][5]:.3f} / {rows[6][5]:.3f}, so FHA says the converter can regulate at no load. **This is the least "
  "reliable FHA prediction**: the reflected rectifier junction capacitance (below) and winding capacitance raise the real "
  "high-frequency gain. If S3a shows loss of regulation at no load, the remedy is burst mode in the controller (doc 05 s2.3), "
  "not a change of the tank.")
cj = 15.77e-9 / 45  # average junction capacitance 0..45 V of RB238NS100 [Sim-char]
P(f"- RB238NS100 junction charge 15.8 nC at 45 V [Sim-char] → average C_j ≈ {cj*1e9:.2f} nF per diode; reflected to the "
  f"primary ≈ 2·C_j/n² ≈ {2*cj/N**2*1e12:.0f} pF in parallel with L_m. Its self-resonance with L_m is "
  f"{1/(2*math.pi*math.sqrt(LM*2*cj/N**2))/1e3:.0f} kHz, about 15× above the FHA no-load frequencies "
  f"({freqs['P6']/1e3:.0f}–{freqs['P7']/1e3:.0f} kHz), so the parasitic gain rise should be small here. "
  "The diode capacitance still causes ringing at turn-off, which S3a will show.\n")

# ======================= 6. Currents and stresses =======================
P("## 6. Currents, voltages and component stresses (FHA)\n")


def currents(vb, vo, io, f):
    vop = vo_eff(vo, io)
    i_oe = math.pi * io / (2 * math.sqrt(2) * N)                           # reflected load, RMS
    i_m_pk = N * vop / (4 * LM * f)                                         # triangular magnetising peak
    i_m_rms = i_m_pk / math.sqrt(3)
    i_p = math.sqrt(i_oe**2 + i_m_rms**2)
    v_cr_pk = vb / 2 + math.sqrt(2) * i_p / (2 * math.pi * f * CR)
    return i_oe, i_m_pk, i_p, v_cr_pk


P("| Point | f_sw [kHz] | I_oe,rms [A] | I_m,pk [A] | I_pri,rms [A] | I_Q,rms each [A] | V_Cr,pk [V] | I_D,avg / I_D,pk [A] | I_sec,rms per half [A] |")
P("|---|---|---|---|---|---|---|---|---|")
stress = {}
for lab, vb, vo, io, vop, mreq, qrel in rows:
    f = freqs[lab[:2]]
    if io == 0 or f is None:
        continue
    i_oe, i_m_pk, i_p, vcr = currents(vb, vo, io, f)
    stress[lab[:2]] = (i_oe, i_m_pk, i_p, vcr)
    P(f"| {lab} | {f/1e3:.1f} | {i_oe:.2f} | {i_m_pk:.2f} | {i_p:.2f} | {i_p/math.sqrt(2):.2f} | {vcr:.0f} | "
      f"{io/2:.2f} / {math.pi/2*io:.1f} | {math.pi/4*io:.2f} |")
P("")
P("FHA RMS currents assume sinusoidal load current and a triangular magnetising current; S3a measures the real values.\n")

# ======================= 7. ZVS / dead time and device choice =======================
P("## 7. ZVS condition, dead time and primary switch choice\n")
P("At each transition the magnetising current (the primary current at the switching instant, ≈ I_m,pk when the switch "
  "turns off at or above f_r) must swing the half-bridge node through V_bus within the dead time. Charge to move: "
  "Q_sw = 2·Q_oss(V_bus) + C_tx·V_bus.\n")
P("| Device | Q_oss(400 V) [nC] [Sim-char] | E_oss(400 V) [µJ] [Sim-char] | R_ds(on) model [Ω] | Q_sw [nC] | I needed for t_d = 250 ns [A] | Comment |")
P("|---|---|---|---|---|---|---|")
for d in ("IPB65R420CFD", "SPA11N60C3", "R6020PNJ"):
    qsw = 2 * QOSS[d] + C_TX * 400
    cm = {"IPB65R420CFD": "**Chosen**: lowest Q_oss; fast-body-diode (CFD) series intended for resonant converters [B]",
          "SPA11N60C3": "Acceptable alternative (+32 % Q_oss)",
          "R6020PNJ": "Rejected: 4.4× the Q_oss, needs a much larger magnetising current"}[d]
    P(f"| {d} | {QOSS[d]*1e9:.1f} | {EOSS[d]*1e6:.2f} | {RON[d]} | {qsw*1e9:.0f} | {qsw/T_DEAD:.2f} | {cm} |")
P("")
qsw = 2 * QOSS[MOSFET] + C_TX * VBUS_MAX_SS
P("Margin of the chosen design (magnetising current only, worst case = highest frequency at load):\n")
P("| Point | f_sw [kHz] | I_m,pk [A] | Time to swing the node, t = Q_sw/I_m,pk [ns] | vs t_d = 250 ns |")
P("|---|---|---|---|---|")
for k in ("P1", "P2", "P3", "P4"):
    if k in stress:
        f = freqs[k]
        im = stress[k][1]
        t = qsw / im
        P(f"| {k} | {f/1e3:.1f} | {im:.2f} | {t*1e9:.0f} | {'OK' if t < T_DEAD else 'NOT met'} |")
f6 = freqs.get("P6")
if f6:
    im6 = N * (VO + vf(0.05)) / (4 * LM * f6)
    P(f"| P6 (no load) | {f6/1e3:.1f} | {im6:.2f} | {qsw/im6*1e9:.0f} | {'OK' if qsw/im6 < T_DEAD else 'NOT met'} |")
P("")
P(f"Upper bound for L_m from ZVS at nominal: L_m ≤ n·V_o'·t_d/(4·f·Q_sw) = "
  f"{N*vo_full*T_DEAD/(4*freqs['P1']*qsw)*1e6:.0f} µH (chosen {LM*1e6:.0f} µH).\n")
P(f"Switch voltage stress: V_bus = {VBUS_MAX_TR:.0f} V start-up peak [Sim, S2] on a {VDS[MOSFET]} V device "
  f"= {VBUS_MAX_TR/VDS[MOSFET]*100:.0f} % of rating. **Body-diode reverse recovery is not modelled** in either 600 V "
  "VDMOS model (no TT parameter), so the CFD advantage cannot be shown in simulation; it is a hardware argument only.\n")

# ======================= 8. Secondary side and output filter =======================
P("## 8. Secondary rectifier and output filter\n")
vr = {k: 2 * (v + vf(1)) for k, v in (("24 V", VO), ("28 V", VO_MAX), ("33 V (OVP max)", 33.0))}
P("| Quantity | Value | Basis |")
P("|---|---|---|")
for k, v in vr.items():
    P(f"| Diode reverse voltage at {k} | {v:.0f} V | 2·(V_o + V_F), centre tap, before ringing |")
P(f"| Diode rating / margin at 28 V | 100 V / {100 - vr['28 V']:.0f} V for ringing | 60 V parts excluded (doc 07 s4) |")
P(f"| Diode avg / peak at 10 A | {IO/2:.1f} A / {math.pi/2*IO:.1f} A | Half-sine at resonance |")
P(f"| Diode avg / peak at 16 A (current limit) | {I_CL/2:.1f} A / {math.pi/2*I_CL:.1f} A | RB238NS100: I_F(AV) 40 A [B, model Iave] |")
P(f"| Diode loss (both) at 10 A | {vf_eff(IO)*IO:.2f} W | [Sim-char] I-V integration; 27 °C |")
icap = IO * math.sqrt(math.pi**2 / 8 - 1)
P(f"| Output-capacitor ripple current at 10 A | {icap:.2f} A RMS | I_o·√(π²/8 − 1) |")
ESR_BANK = 7e-3
P(f"| First output bank C_o1 | 3 × 1000 µF / 35 V, ESR bank ≈ {ESR_BANK*1e3:.0f} mΩ [C] | Ripple current ≈ 1.6 A RMS per capacitor |")
v1 = math.pi / 2 * IO * ESR_BANK
P(f"| Ripple on C_o1 (ESR dominated, 2·f_sw) | ≈ {v1*1e3:.0f} mV p-p | (π/2)·I_o·ESR, above the 50 mV limit → second stage needed |")
LF, CF, ESRF = 1e-6, 470e-6, 30e-3
att = ESRF / (2 * math.pi * 2 * FR * LF)
P(f"| Post filter L_f, C_f | {LF*1e6:.0f} µH + {CF*1e6:.0f} µF (ESR ≈ {ESRF*1e3:.0f} mΩ [C]) | Attenuation at 2·f_r ≈ ESR/(ω L_f) = {att:.3f} |")
P(f"| Output switching ripple | ≈ {v1*att*1e3:.1f} mV p-p | Well below 50 mV; 100 Hz ripple is a loop task (S3b) |")
P(f"| Post-filter resonance | {1/(2*math.pi*math.sqrt(LF*CF))/1e3:.1f} kHz | Must be damped and kept above the loop crossover (S3b) |")
P("")

# ======================= 9. Hold-up check =======================
P("## 9. Hold-up consistency (system check)\n")
ETA_LLC = 0.955   # [C] doc 07 Schottky forecast for the DC-DC stage
pdc = P_RATED / ETA_LLC
for v1h in (388.0, 383.0):
    th = C_BULK * (v1h**2 - VBUS_HOLD**2) / (2 * pdc)
    P(f"- From V_bus = {v1h:.0f} V (S2 ripple trough) to {VBUS_HOLD:.0f} V at {pdc:.0f} W DC-DC input: "
      f"t = C(V₁² − V₂²)/(2P) = **{th*1e3:.1f} ms** (datasheet 20 ms typ.). η_LLC = {ETA_LLC} is the doc 07 forecast [C].")
P("")

# ======================= 10. Summary =======================
P("## 10. Summary of chosen values\n")
P("| Item | Value |")
P("|---|---|")
for k, v in [("Topology", "Half-bridge LLC, single resonant capacitor, centre-tapped Schottky secondary"),
             ("Turns ratio n = N_p/N_s", f"{N:.0f} (32 : 4 + 4)"),
             ("L_r / C_r / f_r", f"{LR*1e6:.0f} µH / {CR*1e9:.0f} nF / {FR_ACT/1e3:.1f} kHz"),
             ("L_m (L_n)", f"{LM*1e6:.0f} µH ({LN_ACT:.2f})"),
             ("Q at full load (R_ac)", f"{Q_ACT:.3f} ({RAC_NOM:.0f} Ω)"),
             ("Frequency range (FHA)", f"{freqs['P2']/1e3:.0f} kHz (P2, hold-up end) to {freqs['P1']/1e3:.0f} kHz "
                                       f"(P1, nominal) when loaded; {freqs['P6']/1e3:.0f}–{freqs['P7']/1e3:.0f} kHz at no load"),
             ("Primary switches", f"2 × {MOSFET}, dead time {T_DEAD*1e9:.0f} ns"),
             ("Rectifiers", f"2 × {RECT} (100 V Schottky)"),
             ("Output filter", "3 × 1000 µF + 1 µH + 470 µF")]:
    P(f"| {k} | {v} |")
P("")

txt = "\n".join(out) + "\n"
dst = os.path.join(ROOT, "Results", "Tables", "S3_design_calculations.md")
open(dst, "w", encoding="utf-8", newline="\n").write(txt)
print("written:", dst)
