"""run_D.py (copy of S3_LLC/C/run_C.py for Phase D) - runs, strictly sequential (one LTspice batch process at a time). Standard library only.
  py -3.14 -I run_C.py BUILDER CASE [CASE ...] [--force]   (BUILDER = module name, e.g. build_C1; CASE 'all' = every case)
Logs archived to Results/Logs/S3C_<builder>_<case>_<stamp>.log; state in C/run_state_D.json (key builder:case).
--wait: if another runner is alive, wait for it (poll 60 s) instead of refusing.
Resume: a case whose last run succeeded on an identical netlist (sha1 recorded) is skipped unless --force.
Lock: C/run_D.lock holds the runner PID; a second runner refuses to start while that PID is alive.
Detached (survives the terminal session): powershell -File launch_C.ps1 BUILDER CASE ... (output in C/runner_C.out)."""
import os, sys, json, datetime, importlib, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from ltspice_run import simulate, parse_log, archive  # noqa: E402

TIMEOUT = {}   # default 1800 s; builders may define their own TIMEOUT dict
LOCK = os.path.join(HERE, "run_D.lock")


def pid_alive(pid):
    out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
    return str(pid) in out


def take_lock(wait=False):
    import time
    while os.path.exists(LOCK):
        try:
            old = int(open(LOCK).read().strip() or 0)
        except ValueError:
            old = 0
        if not (old and old != os.getpid() and pid_alive(old)):
            break
        if not wait:
            sys.exit(f"another runner (PID {old}) holds {LOCK}; not starting")
        time.sleep(60)
    open(LOCK, "w").write(str(os.getpid()))


def sha(path):
    """sha1 of the netlist plus every local .include file it names (a board edit forces a rerun)."""
    h = hashlib.sha1(open(path, "rb").read())
    for ln in open(path, encoding="utf-8", errors="replace"):
        if ln.lower().startswith(".include"):
            f = ln.split(None, 1)[1].strip().strip('"')
            if os.path.isfile(f):
                h.update(open(f, "rb").read())
    return h.hexdigest()


def inputs_mtime(builder, path):
    """newest modification time of the builder module and the local .include files of a netlist."""
    fs = [os.path.join(HERE, builder + ".py")]
    for ln in open(path, encoding="utf-8", errors="replace"):
        if ln.lower().startswith(".include"):
            fs.append(ln.split(None, 1)[1].strip().strip('"'))
    return max(os.path.getmtime(f) for f in fs if os.path.isfile(f))


def done(old, h, builder, net):
    if "meas" not in old:
        return False
    if "net_sha" in old:
        return old["net_sha"] == h
    # legacy entry (no hash): done if the result is newer than every input it was built from
    ts = datetime.datetime.fromisoformat(old["stamp"]).timestamp() if old.get("stamp") else 0
    return ts > inputs_mtime(builder, net)


def save(st, sf):
    tmp = sf + ".tmp"
    json.dump(st, open(tmp, "w", encoding="utf-8"), indent=1)
    os.replace(tmp, sf)   # atomic: an interrupted write never corrupts the state


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a not in ("--force", "--wait")]
    force = "--force" in sys.argv
    take_lock(wait="--wait" in sys.argv)
    try:
        mod = importlib.import_module(args[0])
        nets = mod.build_all()
        sel = args[1:] or ["all"]
        cases = list(nets) if sel == ["all"] else sel
        tmo = getattr(mod, "TIMEOUT", {})
        sf = os.path.join(HERE, "run_state_D.json")
        st = json.load(open(sf, encoding="utf-8")) if os.path.exists(sf) else {}
        logs = os.path.join(ROOT, "Results", "Logs")
        for c in cases:
            key = f"{args[0]}:{c}"; net = nets[c]; h = sha(net)
            old = st.get(key, {})
            if not force and done(old, h, args[0], net):
                print(f"{c}: SKIP (done {old.get('stamp')}, netlist unchanged)", flush=True)
                continue
            print(f"{c}: START {datetime.datetime.now().isoformat(timespec='seconds')}", flush=True)
            try:
                log, wall = simulate(net, timeout=tmo.get(c, 1800))
            except Exception as e:
                lg = net[:-4] + ".log"
                dst = archive(lg, logs, "S4D_" + args[0].replace("build_", "") + "_" + c + "_FAILED") \
                    if os.path.exists(lg) else None
                st[key] = {"failed": repr(e)[:300], "log": dst, "net_sha": h,
                           "stamp": datetime.datetime.now().isoformat(timespec="seconds")}
                save(st, sf)
                print(f"{c}: FAILED {e!r:.200} log {dst}", flush=True)
                break   # Phase D: stop the queue at the first failure (time box)
            r = parse_log(log)
            dst = archive(log, logs, "S4D_" + args[0].replace("build_", "") + "_" + c)
            st[key] = {"wall": wall, "warnings": r["warnings"], "relaxed": r["text"].count("relaxed"),
                       "meas": {k: list(v.values())[0] if v else None for k, v in r["meas"].items()}, "log": dst,
                       "net_sha": h, "stamp": datetime.datetime.now().isoformat(timespec="seconds")}
            save(st, sf)
            print(f"{c}: wall {wall:.0f} s, relaxed {st[key]['relaxed']}, warnings {len(r['warnings'])}", flush=True)
            for k, v in st[key]["meas"].items():
                print(f"   {k} = {v}", flush=True)
        print("RUNNER DONE", flush=True)
    finally:
        if os.path.exists(LOCK) and open(LOCK).read().strip() == str(os.getpid()):
            os.remove(LOCK)
