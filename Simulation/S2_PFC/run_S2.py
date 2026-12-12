"""
run_S2.py - rebuild, netlist, simulate (cases in parallel) and tabulate Stage S2. Standard library only.

  py -3.14 -I run_S2.py [test ...]      (default: all tests in build_S2.TESTS)
  py -3.14 -I run_S2.py --report-only   (re-tabulate from existing logs/raw files)

Each stepped test bench is netlisted once by LTspice; the `.step param case ...` line is then
replaced by `.param case=k` to make one netlist per case, and the cases run as parallel LTspice
batch processes (the alternate solver is slow; see Documentation/09). Logs are archived verbatim
in Results/Logs. Every number in Results/Tables/S2_results.md is copied from those logs, and the
THD is cross-checked with an independent DFT of the .raw waveform.
"""
import os, sys, re, math, subprocess, datetime, shutil, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "Tools"))
from ltspice_run import LTSPICE, netlist, parse_log, archive  # noqa: E402
from rawplot import read_raw, svg_plot  # noqa: E402
import build_S2  # noqa: E402

STATE = os.path.join(HERE, "run_state.json")


def split_cases(net, n):
    txt = open(net, encoding="latin-1").read()
    out = []
    for k in range(1, n + 1):
        t = re.sub(r"^\.step param case .*$", f".param case={k}", txt, count=1, flags=re.M)
        p = net[:-4] + f"_c{k}.net"
        open(p, "w", encoding="latin-1", newline="\n").write(t)
        out.append(p)
    return out


def preflight(net):
    """Every V()/I()/Id() referenced by a .meas must be a saved vector (one bad reference makes LTspice drop
    the whole .meas block - this is how the P_cm V(0,N1) error lost the first T01 results)."""
    t = open(net, encoding="latin-1").read()
    m = re.search(r"^\.save (.*)$", t, re.M)
    if not m:
        return
    save = {x.upper() for x in re.findall(r"\b(?:V|I|Id|Ix)\([^)]*\)", m.group(1))}
    nodes = {s[2:-1] for s in save if s.startswith("V(")}
    bad = []
    for mm in re.finditer(r"^\.meas TRAN (\w+) (.*)$", t, re.M):
        for kind, args in re.findall(r"\b(V|I|Id)\(([^)]*)\)", mm.group(2)):
            if kind == "V":
                bad += [(mm.group(1), nd) for nd in args.split(",") if nd.strip().upper() not in nodes]
            elif f"{kind}({args})".upper() not in save:
                bad.append((mm.group(1), f"{kind}({args})"))
    if bad:
        raise SystemExit(f"PREFLIGHT FAILED {os.path.basename(net)}: .meas references not saved: {bad}")


def run_parallel(nets):
    t0 = datetime.datetime.now()
    procs = [(n, subprocess.Popen([LTSPICE, "-b", n])) for n in nets]
    for n, p in procs:
        p.wait()
    return (datetime.datetime.now() - t0).total_seconds()


def parse_four(txt):
    m = re.search(r"Total Harmonic Distortion: ([-+\deE.]+)%", txt)
    h = {}
    for line in txt.split("\n"):
        mm = re.match(r"^\s+(\d+)\s+([-+\deE.]+)\s+([-+\deE.]+)\s+([-+\deE.]+)\s+([-+\deE.]+)", line)
        if mm and "Fourier" in txt:
            h[int(mm.group(1))] = float(mm.group(3))
    return (float(m.group(1)) if m else None), h


def dft_thd(t, y, f, ncyc=4, nh=40):
    """Independent check: Fourier coefficients by trapezoidal integration on the native time grid."""
    T = ncyc / f
    t1 = t[-1]; t0 = t1 - T
    idx = [i for i in range(len(t)) if t[i] >= t0 - 1e-12]
    amps = {}
    for n in range(1, nh + 1):
        w = 2 * math.pi * n * f
        re_ = im_ = 0.0
        for a, b in zip(idx, idx[1:]):
            dt = t[b] - t[a]
            ya = y[a]; yb = y[b]
            re_ += 0.5 * (ya * math.cos(w * t[a]) + yb * math.cos(w * t[b])) * dt
            im_ += 0.5 * (ya * math.sin(w * t[a]) + yb * math.sin(w * t[b])) * dt
        amps[n] = 2 / T * math.hypot(re_, im_)
    thd = 100 * math.sqrt(sum(amps[n] ** 2 for n in range(2, nh + 1))) / amps[1]
    return thd, amps


MAXJOBS = 1   # ONE LTspice process at a time: concurrent multi-threaded LTspice processes livelock (Documentation/09 sec. 4)


def run(tests):
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "build_S2.py")], check=True, stdout=subprocess.DEVNULL)
    jobs = []
    nets = {}
    for spec in tests:                       # "TEST" (all cases) or "TEST:2,3" (selected cases), in priority order
        name, _, sel = spec.partition(":")
        cfg = build_S2.TESTS[name]
        if name not in nets:
            nets[name] = split_cases(netlist(os.path.join(HERE, name + ".asc")), len(cfg["cases"]))
        ks = [int(x) for x in sel.split(",")] if sel else range(1, len(cfg["cases"]) + 1)
        for k in ks:
            preflight(nets[name][k - 1])
            jobs.append((name, k, nets[name][k - 1]))
    pending, running = list(jobs), []
    t0 = {}
    while pending or running:
        while pending and len(running) < MAXJOBS:
            j = pending.pop(0)
            t0[j] = datetime.datetime.now()
            running.append((j, subprocess.Popen([LTSPICE, "-b", j[2]])))
        for item in list(running):
            j, p = item
            if p.poll() is not None:
                running.remove(item)
                name, k, n = j
                state = json.load(open(STATE)) if os.path.exists(STATE) else {}
                log = archive(n[:-4] + ".log", os.path.join(ROOT, "Results", "Logs"), f"{name}_c{k}")
                state.setdefault(name, {})[str(k)] = dict(log=log, wall=(datetime.datetime.now() - t0[j]).total_seconds())
                json.dump(state, open(STATE, "w"), indent=1)
                print(f"done {name} case {k}: {state[name][str(k)]}", flush=True)
        import time
        time.sleep(5)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--report-only" not in sys.argv:
        run(args or list(build_S2.TESTS))
    if "--no-report" not in sys.argv:
        import report_S2
        report_S2.main()
