"""
char_softstart.py - characterisation 4 of the encrypted LT1248 model: what the SS pin does to
(a) the voltage-amplifier output and (b) the OVP shutdown.  Added 2026-12-03 after T02 (start-up)
showed a 555 V bus overshoot with OVP apparently inactive until SS ~ 5.7 V (Documentation/09 sec. 6).

SS is forced by a voltage source (stepped 0..10 V) instead of the 0.1 uF capacitor.
  test 1: VSN = 0 V (VA demands maximum)  -> V(VAO) vs V(SS)         [is VA output clamped by SS?]
  test 2: VSN = 0 V, OVP = 9 V (above trip) -> gate duty vs V(SS)    [is OVP gated by SS?]
  test 3: VSN = 0 V, OVP = 5 V (normal)     -> gate duty vs V(SS)    [reference]
Run: py -3.14 -I char_softstart.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools")); sys.path.insert(0, HERE)
from ltspice_run import simulate, parse_log, archive  # noqa: E402
from char_LT1248 import PINS  # noqa: E402

NET = """* LT1248 characterisation 4: soft-start pin vs VA output clamp and OVP
XU1 %s LT1248
Rset RSET 0 15k
Cset CSET 0 1n
Cg GT 0 1n
Vcc VCC 0 18
Vss SS 0 {vss}
Vvs VSN 0 0
Iiac 0 IAC 100u
Rmo MO 0 4k
Risn ISN 0 4k
Rva VAO 0 100k
Vpk PK 0 1
Ven ENA 0 5
Vov OVP 0 {vov}
.step param test list 1 2 3
.step param vss list 0 1 2 3 4 5 5.5 6 6.5 7 7.5 8 9 10
.param vov=if(test==2, 9, 5)
.lib LT1248.sub
.options plotwinsize=0
.tran 0 1.2m 0 50n
.meas TRAN vao AVG V(VAO) FROM 1.1m TO 1.2m
.meas TRAN duty AVG (V(GT)>5) FROM 0.7m TO 1.2m
.end
""" % PINS

if __name__ == "__main__":
    net = os.path.join(HERE, "C4_softstart.net")
    open(net, "w", encoding="latin-1", newline="\n").write(NET)
    log, wall = simulate(net, timeout=1800)
    r = parse_log(log)
    print("archived:", archive(log, os.path.join(ROOT, "Results", "Logs"), "S2_C4_softstart"))
    print(f"elapsed {r['elapsed']} s, warnings: {r['warnings'] or 'none'}")
    vss = [0, 1, 2, 3, 4, 5, 5.5, 6, 6.5, 7, 7.5, 8, 9, 10]
    for k in ("vao", "duty"):
        v = r["meas"][k]
        keys = sorted(v)
        print(k, [round(v[s], 3) for s in keys][:3 * len(vss)])
