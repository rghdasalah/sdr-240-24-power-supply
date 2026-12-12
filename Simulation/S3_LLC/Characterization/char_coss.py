"""
char_coss.py - S3a pre-design characterisation: output charge Q_oss(V) and energy E_oss(V) of the
candidate LLC primary MOSFETs, and junction charge of the candidate 100 V Schottky rectifiers,
MEASURED on the LTspice library models [Sim-char]. Needed for the ZVS / dead-time calculation in
Simulation/Calculations/llc_design.py (the VDMOS C(V) laws are nonlinear; a hand estimate from Cjo
alone is unreliable).

Method: gate shorted to source; a 1 mA DC current source charges drain-source (diode: cathode-anode)
from 0 V. Q(V) = I * t(V);  E(V) = I * integral(V dt) up to t(V)  (energy stored in C_oss).
Run: py -3.14 -I char_coss.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from ltspice_run import simulate, parse_log, archive  # noqa: E402

MOS = ["SPA11N60C3", "R6020PNJ", "IPB65R420CFD"]
DIO = ["RB238NS100", "MBR20100CT"]
I = 1e-3
lines = ["* S3a characterisation: Q_oss / E_oss of candidate devices (1 mA charge)"]
for k, m in enumerate(MOS):
    lines += [f"M{k} D{k} 0 0 {m}", f"I{k} 0 D{k} {I}"]
for k, d in enumerate(DIO):
    lines += [f"Dd{k} 0 K{k} {d}", f"Id{k} 0 K{k} {I}"]
# Q(V) sampled on a grid; E_oss = integral V dQ is formed in Python (trapezoid)
VGRID = [1, 2, 5, 10, 20, 30, 50, 75, 100, 150, 200, 250, 300, 350, 400]
DGRID = [1, 2, 5, 10, 20, 30, 45, 60]
meas = []
for k in range(len(MOS)):
    for v in VGRID:
        meas.append(f".meas TRAN t_m{k}_{v} WHEN V(D{k})={v}")
for k in range(len(DIO)):
    for v in DGRID:
        meas.append(f".meas TRAN t_d{k}_{v} WHEN V(K{k})={v}")
LIB = "C:/Users/pc/AppData/Local/LTspice/lib/cmp/"
lines += [f".lib {LIB}standard.dio", f".lib {LIB}standard.mos"]
lines += meas + [".options plotwinsize=0", ".tran 0 300u 0 5n uic", ".end"]
if __name__ == "__main__":
    net = os.path.join(HERE, "C5_coss.net")
    open(net, "w", encoding="latin-1", newline="\n").write("\n".join(lines) + "\n")
    log, wall = simulate(net, timeout=600)
    r = parse_log(log)
    print("archived:", archive(log, os.path.join(ROOT, "Results", "Logs"), "S3_C5_coss"))
    print(f"elapsed {r['elapsed']} s, warnings: {r['warnings'] or 'none'}")
    m = r["meas"]
    def val(k):
        v = m.get(k)
        return list(v.values())[0] if isinstance(v, dict) else v
    def qe(prefix, grid):
        pts = [(0.0, 0.0)] + [(v, I * val(f"{prefix}_{v}")) for v in grid]
        e = sum(0.5 * (pts[j][0] + pts[j - 1][0]) * (pts[j][1] - pts[j - 1][1]) for j in range(1, len(pts)))
        return dict(pts), e
    for k, name in enumerate(MOS):
        q, e = qe(f"t_m{k}", VGRID)
        print(f"{name:14s} Qoss(100/200/400 V) = {q[100]*1e9:.1f} / {q[200]*1e9:.1f} / {q[400]*1e9:.1f} nC, "
              f"Eoss(400 V) = {e*1e6:.2f} uJ, Co(tr)@400 = {q[400]/400*1e12:.0f} pF, "
              f"Co(er)@400 = {2*e/400**2*1e12:.0f} pF")
    for k, name in enumerate(DIO):
        q, e = qe(f"t_d{k}", DGRID)
        print(f"{name:14s} Qj(30/45/60 V) = {q[30]*1e9:.2f} / {q[45]*1e9:.2f} / {q[60]*1e9:.2f} nC")
