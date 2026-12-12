"""
char_LT1248.py - black-box characterisation of the (encrypted) LTspice LT1248 model.

Why: LT1248.sub is a binary/encrypted file, so its internals cannot be read, and the
official datasheet could not be downloaded in this session. Every controller parameter
the S2 design relies on is therefore MEASURED on the model itself [Sim] and compared with
the published equations (third-party datasheet copies, [B], to be re-checked against the
official ADI datasheet):
    f_osc = 1.5/(Rset*Cset);  IM = IAC*IEA^2/(200uA)^2, IEA = (VAOUT-2V)/25k;  IM(max) = 3.75V/Rset

Pin order (from lib/sym/PowerProducts/LT1248.asy):
 GND PKlim CAout Isense Mout Iac VAout OVP Ref Enable Vsense Rset SS Cset Vcc GTDR

Run: py -3.14 -I char_LT1248.py   (writes C*.net, runs LTspice -b, prints a table, archives logs)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from ltspice_run import simulate, parse_log, archive  # noqa: E402

PINS = "0 PK CAO ISN MO IAC VAO OVP REF ENA VSN RSET SS CSET VCC GT"
# common passive set: Rset 15k, Cset 1n (=100 kHz per the published formula), SS 0.1u, 1 nF gate load
COMMON = """Rset RSET 0 15k
Cset CSET 0 1n
Css SS 0 0.1u
Cg GT 0 1n
.lib LT1248.sub
.options plotwinsize=0
"""

BENCHES = {
 # 1) UVLO, reference, oscillator, max duty, gate level: Vcc ramps up then down, loops open with
 #    the current amplifier forced to request full duty (Mout above Isense).
 "C1_supply_osc": """* LT1248 characterisation 1: UVLO / Vref / oscillator / max duty / gate drive
XU1 %s LT1248
Vcc VCC 0 PWL(0 0 20m 20 21m 20 41m 0)
Vvs VSN 0 0
Iiac 0 IAC 100u
Rmo MO 0 4k
Risn ISN 0 4k
Rpk PK REF 10k
Rov OVP 0 10k
%s.tran 0 42m 0 20n
.meas TRAN t_on WHEN V(GT)=5 RISE=1
.meas TRAN vcc_on FIND V(VCC) AT t_on
.meas TRAN t_off WHEN V(GT)=5 RISE=LAST
.meas TRAN vcc_off FIND V(VCC) AT t_off
.meas TRAN vref AVG V(REF) FROM 15m TO 20m
.meas TRAN t1 WHEN V(GT)=5 RISE=2000
.meas TRAN t2 WHEN V(GT)=5 RISE=2100
.meas TRAN fosc PARAM 100/(t2-t1)
.meas TRAN dmax AVG (V(GT)>5) FROM 19m TO 20m
.meas TRAN vgt_hi MAX V(GT) FROM 19m TO 20m
.meas TRAN vgt_lo MIN V(GT) FROM 19m TO 20m
.meas TRAN viac AVG V(IAC) FROM 19m TO 20m
.meas TRAN vss AVG V(SS) FROM 19m TO 20m
.meas TRAN icc AVG -I(Vcc) FROM 19m TO 20m
.end
""",
 # 2) multiplier transfer: Mout held at 0 V (its current measured), VAout forced, Iac forced
 "C2_multiplier": """* LT1248 characterisation 2: multiplier IM = f(IAC, VAOUT)
XU1 %s LT1248
Vcc VCC 0 18
Vmo MO 0 0
Vva VAO 0 {va}
Vvs VSN 0 0
Iiac 0 IAC {iac}
Risn ISN 0 4k
Rpk PK REF 10k
Rov OVP 0 10k
%s.step param iac list 25u 50u 100u 200u 400u
.step param va list 3 4 5 6 7
.tran 0 2m 0 1u
.meas TRAN im AVG -I(Vmo) FROM 1m TO 2m
.meas TRAN viac AVG V(IAC) FROM 1m TO 2m
.end
""",
 # 3) thresholds: OVP, PKlim and Enable stepped; the gate activity is measured
 "C3_thresholds": """* LT1248 characterisation 3: OVP / PKlim / Enable thresholds
XU1 %s LT1248
Vcc VCC 0 18
Vvs VSN 0 0
Iiac 0 IAC 100u
Rmo MO 0 4k
Risn ISN 0 4k
Vpk PK 0 {vpk}
Vov OVP 0 {vov}
Ven ENA 0 {ven}
%s.step param test list 1 2 3
.step param x list 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20
.param vov=if(test==1, 7.0+0.15*x, 0) vpk=if(test==2, -0.10+0.01*x, 1) ven=if(test==3, 0.15*x, 5)
.tran 0 1.2m 0 50n
.meas TRAN gmax MAX V(GT) FROM 0.7m TO 1.2m
.meas TRAN duty AVG (V(GT)>5) FROM 0.7m TO 1.2m
.meas TRAN vss AVG V(SS) FROM 1.1m TO 1.2m
.end
""",
}

if __name__ == "__main__":
    res = {}
    for name, txt in BENCHES.items():
        net = os.path.join(HERE, name + ".net")
        open(net, "w", encoding="latin-1", newline="\n").write(txt % (PINS, COMMON))
        log, wall = simulate(net, timeout=1800)
        r = parse_log(log)
        r["arch"] = archive(log, os.path.join(ROOT, "Results", "Logs"), "S2_" + name)
        res[name] = r
        print(f"== {name}: elapsed {r['elapsed']} s, warnings: {r['warnings'] or 'none'}")
        for k, v in r["meas"].items():
            print(f"   {k}: " + ", ".join(f"{s}:{x:.5g}" for s, x in sorted(v.items())))
