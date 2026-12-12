"""
run_S4.py - S4 system runs, strictly sequential (doc 11 s2).
Run: py -3.14 -I run_S4.py CASE [CASE ...]   -> run_state_S4.json, logs Results/Logs/S4_<case>_<stamp>.log
Failed runs keep their log (archived as S4_<case>_FAILED_<stamp>.log).
"""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "Tools")); sys.path.insert(0, HERE)
from ltspice_run import simulate, parse_log, archive  # noqa: E402
import build_S4  # noqa: E402

TIMEOUT = {"s4_0_smoke": 900}          # smoke: 20 ms at <= 45 s/ms; tests: set after the smoke run (doc 11 stop rule)

if __name__ == "__main__":
    sf = os.path.join(HERE, "run_state_S4.json")
    st = json.load(open(sf)) if os.path.exists(sf) else {}
    for name in sys.argv[1:]:
        net = build_S4.build(name)
        try:
            log, wall = simulate(net, timeout=TIMEOUT.get(name, 2400))
        except Exception:
            lg = net[:-4] + ".log"
            if os.path.exists(lg):
                print("FAILED, archived:", archive(lg, os.path.join(ROOT, "Results", "Logs"), "S4_" + name + "_FAILED"))
            raise
        r = parse_log(log)
        dst = archive(log, os.path.join(ROOT, "Results", "Logs"), "S4_" + name)
        it = re.search(r"Total iterations: (\d+)", r["text"])
        st[name] = {"case": build_S4.CASES[name], "meas": {k: list(v.values())[0] for k, v in r["meas"].items() if v},
                    "warnings": r["warnings"], "wall": wall, "iterations": int(it.group(1)) if it else None,
                    "log": dst, "raw": net[:-4] + ".raw"}
        json.dump(st, open(sf, "w"), indent=1)
        print(f"{name}: wall {wall:.0f} s, iterations {st[name]['iterations']}, warnings: {r['warnings'] or 'none'}", flush=True)
        for k, v in st[name]["meas"].items():
            print(f"   {k} = {v}", flush=True)
