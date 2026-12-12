"""
run_limiter_study.py - S1/T04 inrush-limiter study runner (incremental and resumable).

  py -3.14 -I run_limiter_study.py [--jobs N] [--report-only]

- One netlist per case (the `.step param case` line is replaced by `.param case=k`), so every case
  is its own LTspice process with its own log and .raw file.
- As soon as a case finishes, its log is archived verbatim to Results/Logs and recorded in
  limiter_state.json. Re-running skips cases already recorded there, so an interrupted session
  loses at most the cases that were in flight.
- Default: ONE case at a time (--jobs 1), to add minimal load when other simulations are running.
"""
import os, sys, re, json, time, datetime, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
from ltspice_run import LTSPICE, netlist, parse_log, archive  # noqa: E402
import build_limiter_study as B  # noqa: E402

STATE = os.path.join(HERE, "limiter_state.json")


def load_state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def split_cases(net, n):
    txt = open(net, encoding="latin-1").read()
    out = []
    for k in range(1, n + 1):
        t = re.sub(r"^\.step param case .*$", f".param case={k}", txt, count=1, flags=re.M)
        p = net[:-4] + f"_c{k}.net"
        open(p, "w", encoding="latin-1", newline="\n").write(t)
        out.append(p)
    return out


def run(jobs=1):
    B.build()
    nets = split_cases(netlist(os.path.join(HERE, B.NAME + ".asc")), B.N)
    state = load_state()
    pending = [(k, n) for k, n in enumerate(nets, 1) if str(k) not in state]
    print(f"{B.N - len(pending)} case(s) already done, {len(pending)} to run, {jobs} at a time", flush=True)
    running = []
    while pending or running:
        while pending and len(running) < jobs:
            k, n = pending.pop(0)
            running.append((k, n, datetime.datetime.now(), subprocess.Popen([LTSPICE, "-b", n])))
            print(f"start case {k}: {B.CASES[k-1][0]} ({B.CASES[k-1][1]} V)", flush=True)
        for item in list(running):
            k, n, t0, p = item
            if p.poll() is None:
                continue
            running.remove(item)
            wall = (datetime.datetime.now() - t0).total_seconds()
            log = archive(n[:-4] + ".log", os.path.join(ROOT, "Results", "Logs"), f"{B.NAME}_c{k}")
            r = parse_log(log)
            state = load_state()
            state[str(k)] = dict(log=log, wall=wall, elapsed=r.get("elapsed"), warnings=r.get("warnings"),
                                 meas={m: v.get(1) for m, v in r["meas"].items()})
            json.dump(state, open(STATE, "w"), indent=1)          # saved immediately, per case
            print(f"done case {k} in {wall:.0f} s: {state[str(k)]['meas']}", flush=True)
        time.sleep(2)


if __name__ == "__main__":
    j = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 1
    if "--report-only" not in sys.argv:
        run(j)
    print(json.dumps(load_state(), indent=1))
