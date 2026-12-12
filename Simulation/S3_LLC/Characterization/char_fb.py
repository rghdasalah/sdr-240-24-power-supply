"""
char_fb.py - S3b pre-design characterisation of the feedback parts on the LTspice library models [Sim-char].
  C7a (.dc): PC817B (PC817.sub, Igain = 1.5m as in the PC817B symbol) CTR = I_C/I_F for I_F = 0.1..5 mA,
             collector held at 2.0 V (the behavioural controller's RT-pin voltage, see llc_loop_design.py).
  C7b (.dc): LT1431 in shunt (TL431) mode: Coll = V+ = cathode K, REF tied to K, GND-S = GND-F = 0,
             cathode current swept 0..5 mA -> reference voltage and the minimum regulating current.
  C7c (.ac): PC817B small-signal I_C/I_F vs frequency at I_F = 0.5 / 1 / 2 mA -> opto pole.
Run: py -3.14 -I char_fb.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from ltspice_run import simulate, parse_log, archive  # noqa: E402

SUB = "C:/Users/pc/AppData/Local/LTspice/lib/sub/"
IF = [0.1, 0.2, 0.5, 1, 1.5, 2, 3, 5]          # mA
IK = [0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5]      # mA

NETS = {
    "C7a_ctr": ["* C7a: PC817B CTR, collector at 2.0 V", "If 0 LED 0", "X1 LED 0 C 0 PC817 Igain=1.5m",
                "Vc CC 0 2.0", "Vm CC C 0", f".lib {SUB}PC817.sub", ".dc If 0 5.01m 10u"]
               + [f".meas DC ic_{k} FIND I(Vm) AT {x}m" for k, x in enumerate(IF)],
    "C7b_ref": ["* C7b: LT1431 shunt mode (Coll = V+ = K, REF = K)", "Ik 0 K 0",
                "X2 K NCOMP K NRT 0 0 NRM K LT1431", "Rc NCOMP 0 1G", "Rt NRT 0 1G", "Rm NRM 0 1G",
                f".lib {SUB}LT1431.sub", ".dc Ik 0 5.01m 5u"]
               + [f".meas DC vk_{k} FIND V(K) AT {x}m" for k, x in enumerate(IK)],
    "C7c_ac": ["* C7c: PC817B small-signal I_C/I_F, collector at 2.0 V", "If 0 LED DC {Iled} AC 1",
               "X1 LED 0 C 0 PC817 Igain=1.5m", "Vc CC 0 2.0", "Vm CC C 0", f".lib {SUB}PC817.sub",
               ".param Iled=1m", ".step param Iled list 0.5m 1m 2m", ".ac dec 50 10 1Meg"]
              + [f".meas AC g_{int(f)} FIND mag(I(Vm)) AT {f:g}" for f in (100, 1e3, 3e3, 1e4, 3e4, 1e5)]
              + [f".meas AC p_{int(f)} FIND ph(I(Vm)) AT {f:g}" for f in (1e3, 3e3, 1e4, 3e4)],
}

if __name__ == "__main__":
    res = {}
    for name, lines in NETS.items():
        net = os.path.join(HERE, name + ".net")
        open(net, "w", encoding="latin-1", newline="\n").write("\n".join(lines) + "\n.end\n")
        log, wall = simulate(net, timeout=600)
        r = parse_log(log)
        print(name, "archived:", archive(log, os.path.join(ROOT, "Results", "Logs"), "S3_" + name),
              f"| {r['elapsed']} s | warnings: {r['warnings'] or 'none'}")
        res[name] = r["meas"]
    v = lambda d, k, s=1: d[k].get(s, list(d[k].values())[0])
    print("\nPC817B CTR at V_CE = 2.0 V:")
    for k, x in enumerate(IF):
        ic = abs(v(res["C7a_ctr"], f"ic_{k}"))
        print(f"  I_F = {x:4.1f} mA: I_C = {ic*1e3:6.3f} mA, CTR = {ic/(x*1e-3)*100:5.0f} %")
    print("LT1431 shunt mode V(K):")
    for k, x in enumerate(IK):
        print(f"  I_K = {x:5.2f} mA: V_K = {v(res['C7b_ref'], f'vk_{k}'):.4f} V")
    print("PC817B small-signal |I_C/I_F| (dB) vs frequency (AC log is complex-valued; parsed from the text):")
    import re
    txt = open(os.path.join(HERE, "C7c_ac.log"), "rb").read().replace(bytes(1), bytes()).decode("latin-1")
    for f in (100, 1000, 3000, 10000, 30000, 100000):
        blk = txt.split(f"Measurement: g_{f}")[1].split("Measurement:")[0]
        vals = re.findall(r"\(([-\d.eE+]+)dB", blk)
        print(f"  {f/1e3:6g} kHz: " + ", ".join(f"I_F {l}: {float(v):.2f} dB" for l, v in zip(("0.5 mA", "1 mA", "2 mA"), vals)))
