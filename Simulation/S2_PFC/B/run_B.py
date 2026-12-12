"""
run_B.py - Phase B runs, strictly sequential (one LTspice process; doc 09 s4.1). Standard library only.
  py -3.14 -I run_B.py CASE [CASE ...]       (CASE = key of build_B.build_all(); 'all' = default order)
Logs are archived verbatim to Results/Logs/S2B_<case>_<stamp>.log; state in B/run_state_B.json.
Timeouts are ~4.5x the expected wall time, so a stalled run fails fast (rule from S3c).
"""
import os, sys, json, re, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from ltspice_run import simulate, parse_log, archive  # noqa: E402
import build_B  # noqa: E402

ORDER = ["REG_T01c2", "T02b_c1", "T02b_c2", "T21_230_47", "T21_230_63", "T21_115_47",
         "T20_124", "T20_370", "T03b_115", "T03b_88", "T18", "T03c_88", "T18b"]
TIMEOUT = {"REG_T01c2": 1800, "T02b_c1": 2000, "T02b_c2": 2000, "T03b_115": 6000, "T03b_88": 6000, "T18": 7200, "T03c_88": 6000, "T18b": 7200}

if __name__ == "__main__":
    nets = build_B.build_all()
    sel = sys.argv[1:] or ["all"]
    cases = ORDER if sel == ["all"] else sel
    sf = os.path.join(HERE, "run_state_B.json")
    st = json.load(open(sf)) if os.path.exists(sf) else {}
    for c in cases:
        net = nets[c]
        t0 = datetime.datetime.now()
        try:
            log, wall = simulate(net, timeout=TIMEOUT.get(c, 1800))
        except Exception as e:
            lg = net[:-4] + ".log"
            dst = archive(lg, os.path.join(ROOT, "Results", "Logs"), "S2B_" + c + "_FAILED") if os.path.exists(lg) else None
            st[c] = {"failed": repr(e)[:300], "log": dst}
            json.dump(st, open(sf, "w"), indent=1)
            print(f"{c}: FAILED {e!r:.200} log {dst}", flush=True)
            continue
        r = parse_log(log)
        dst = archive(log, os.path.join(ROOT, "Results", "Logs"), "S2B_" + c)
        st[c] = {"wall": wall, "warnings": r["warnings"], "relaxed": r["text"].count("relaxed"),
                 "meas": {k: list(v.values())[0] if v else None for k, v in r["meas"].items()}, "log": dst}
        json.dump(st, open(sf, "w"), indent=1)
        print(f"{c}: wall {wall:.0f} s, relaxed {st[c]['relaxed']}, warnings {len(r['warnings'])}", flush=True)
        for k, v in st[c]["meas"].items():
            print(f"   {k} = {v}", flush=True)
