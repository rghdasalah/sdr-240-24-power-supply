"""
diag_solver.py - Phase 0 solver diagnostic (Documentation/09 sec. 4). Copies of the existing S2 case
netlists (originals untouched), run concurrently:
  DIAG_115_alt_2ms    T01 case 1 (115 V/60 Hz, 250 W), 0-2 ms, alternate solver (as in the original runs)
  DIAG_115_norm_2ms   same, normal solver                     -> speed + waveform consistency (same start state)
  DIAG_264_norm_full  T01 case 4 (264 V), full 12 cycles, normal solver, P_cm fixed -> compare with the
                      completed alternate-solver case 4 (measurements recovered from its .raw)
  DIAG_115_norm_full  T01 case 1, full 12 cycles, normal solver, P_cm fixed -> production candidate
Logs archived to Results/Logs as each run finishes; state in diag_state.json.
"""
import os, re, sys, json, time, datetime, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
from ltspice_run import LTSPICE, archive  # noqa: E402
STATE = os.path.join(HERE, "diag_state.json")


def make(src, dst, alt, short):
    t = open(os.path.join(HERE, src), encoding="latin-1").read()
    if not alt:
        t = re.sub(r"^\.options solver=alt\s*$", "* (normal solver - diagnostic)", t, flags=re.M)
    t = t.replace("V(0,N1)*I(Lcm2)", "(-V(N1))*I(Lcm2)")          # the P_cm fix
    if short:
        t = re.sub(r"^\.tran .*$", ".tran 0 2m 0 0.2u", t, flags=re.M)
        t = re.sub(r"^\.(meas|four) .*$\n", "", t, flags=re.M)
    p = os.path.join(HERE, dst + ".net")
    open(p, "w", encoding="latin-1", newline="\n").write(t)
    return p


RUNS = [("DIAG_115_alt_2ms", "S2_T01_Steady_c1.net", True, True),
        ("DIAG_115_norm_2ms", "S2_T01_Steady_c1.net", False, True),
        ("DIAG_264_norm_full", "S2_T01_Steady_c4.net", False, False),
        ("DIAG_115_norm_full", "S2_T01_Steady_c1.net", False, False)]

if __name__ == "__main__":
    only = sys.argv[1:]
    procs = []
    for name, src, alt, short in RUNS:
        if only and name not in only:
            continue
        n = make(src, name, alt, short)
        procs.append((name, n, datetime.datetime.now(), subprocess.Popen([LTSPICE, "-b", n])))
        print("start", name, flush=True)
    while procs:
        for item in list(procs):
            name, n, t0, p = item
            if p.poll() is None:
                continue
            procs.remove(item)
            wall = (datetime.datetime.now() - t0).total_seconds()
            log = archive(n[:-4] + ".log", os.path.join(ROOT, "Results", "Logs"), name)
            st = json.load(open(STATE)) if os.path.exists(STATE) else {}
            st[name] = dict(log=log, wall=wall)
            json.dump(st, open(STATE, "w"), indent=1)
            print(f"done {name}: wall {wall:.0f} s", flush=True)
        time.sleep(3)
