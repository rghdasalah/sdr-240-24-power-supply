"""
char_vf.py - S3a pre-design characterisation: forward I-V curve of the candidate 100 V Schottky
rectifier models at 27 C [Sim-char]. Used by llc_design.py to get the effective (power-weighted)
forward drop for a centre-tapped LLC rectifier (each diode carries a half-sine, peak pi/2 * Io).
Run: py -3.14 -I char_vf.py   -> prints a table and writes vf_table.json next to this script.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from ltspice_run import simulate, parse_log, archive  # noqa: E402

DIO = ["RB238NS100", "MBR20100CT"]
IGRID = [0.05, 0.1, 0.2, 0.5, 1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30]
LIB = "C:/Users/pc/AppData/Local/LTspice/lib/cmp/"
# D2 is driven by a B-source copying the swept current through D1 (one .dc sweep for both)
lines =["* S3a characterisation: Schottky forward I-V (27 C)", "Isrc 0 A1 0", "B2 0 A2 I=I(Vm)", "Vm A1 A1x 0",
         f"D1 A1x 0 {DIO[0]}", f"D2 A2 0 {DIO[1]}", f".lib {LIB}standard.dio", ".dc Isrc 0 30 0.01"]
for k in (1, 2):
    for j, i in enumerate(IGRID):
        lines.append(f".meas DC v{k}_{j} FIND V(A{k}) AT={i}")
lines += [".end"]
if __name__ == "__main__":
    net = os.path.join(HERE, "C6_vf.net")
    open(net, "w", encoding="latin-1", newline="\n").write("\n".join(lines) + "\n")
    log, wall = simulate(net, timeout=300)
    r = parse_log(log)
    print("archived:", archive(log, os.path.join(ROOT, "Results", "Logs"), "S3_C6_vf"))
    print(f"elapsed {r['elapsed']} s, warnings: {r['warnings'] or 'none'}")
    m = r["meas"]
    tab = {}
    for k, name in ((1, DIO[0]), (2, DIO[1])):
        tab[name] = [(i, list(m[f"v{k}_{j}"].values())[0]) for j, i in enumerate(IGRID)]
        print(name, " ".join(f"{i:g}A:{v:.3f}" for i, v in tab[name]))
    json.dump(tab, open(os.path.join(HERE, "vf_table.json"), "w"), indent=1)
