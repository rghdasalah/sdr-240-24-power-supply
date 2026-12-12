"""
run_full_validation.py - full D5 validation of the new schematic, run on the schematic itself (LTspice -b on the .asc,
unchanged D5 configuration: N=6 line cycles, 40 ns max step, alt solver, pre-charge .ic, nodeset, .save/.meas/.four).

The run happens in validation/full_run/ on a byte-identical copy of the deliverable (.asc, .asy, models/ - sha256
checked), so the deliverable folder stays clean and the original D5 RAW/LOG are never touched.
Sequential-only: refuses to start while another LTspice batch run (-b) or the Phase D runner lock is alive.
Afterwards compare_with_d5() writes validation/full_validation_report.md.
  py -3.14 -I run_full_validation.py [--compare-only]
Detached launch: powershell -NoProfile -ExecutionPolicy Bypass -File launch_full_validation.ps1
"""
import os, sys, json, shutil, hashlib, subprocess, datetime, glob

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.abspath(os.path.join(HERE, ".."))
SIM = os.path.abspath(os.path.join(OUTDIR, ".."))
sys.path.insert(0, os.path.join(SIM, "Tools"))
from ltspice_run import parse_log, LTSPICE  # noqa: E402

RUN = os.path.join(OUTDIR, "validation", "full_run")
ASC = "SDR240_Final_Integrated_System.asc"
D5LOG = os.path.join(SIM, "S4_System", "D", "D5_p1_230_full.log")
STATE = os.path.join(RUN, "run_state.json")
LOCK = os.path.join(RUN, "run.lock")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def ltspice_batches():
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "Get-CimInstance Win32_Process -Filter \"Name='LTspice.exe'\" | % { \"$($_.ProcessId)|$($_.CommandLine)\" }"],
                         capture_output=True, text=True).stdout
    return [l for l in out.splitlines() if " -b " in l.lower() or l.lower().rstrip().endswith(" -b")]


def pid_alive(pid):
    return str(pid) in subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout


def prepare():
    os.makedirs(os.path.join(RUN, "models"), exist_ok=True)
    files = [ASC] + [os.path.basename(p) for p in glob.glob(os.path.join(OUTDIR, "*.asy"))] + \
            ["models/" + os.path.basename(p) for p in glob.glob(os.path.join(OUTDIR, "models", "*"))]
    for f in files:
        src, dst = os.path.join(OUTDIR, f), os.path.join(RUN, f)
        shutil.copyfile(src, dst)
        assert sha(src) == sha(dst), f
    return {f: sha(os.path.join(RUN, f)) for f in files}


def run():
    if os.path.exists(LOCK):
        old = int(open(LOCK).read().strip() or 0)
        if old and pid_alive(old):
            sys.exit(f"validation runner PID {old} is still running")
    d_lock = os.path.join(SIM, "S4_System", "D", "run_D.lock")
    if os.path.exists(d_lock) and pid_alive(int(open(d_lock).read().strip() or 0)):
        sys.exit("Phase D runner is active; not starting")
    b = ltspice_batches()
    if b:
        sys.exit(f"another LTspice batch run is active: {b}")
    os.makedirs(RUN, exist_ok=True)
    open(LOCK, "w").write(str(os.getpid()))
    try:
        st = {"start": datetime.datetime.now().isoformat(timespec="seconds"), "inputs_sha256": prepare(), "status": "running"}
        json.dump(st, open(STATE, "w"), indent=1)
        t0 = datetime.datetime.now()
        r = subprocess.run([LTSPICE, "-b", os.path.join(RUN, ASC)], timeout=4 * 3600)
        st.update(end=datetime.datetime.now().isoformat(timespec="seconds"), wall_s=(datetime.datetime.now() - t0).total_seconds(),
                  returncode=r.returncode, status="finished")
        json.dump(st, open(STATE, "w"), indent=1)
    finally:
        os.remove(LOCK)
    compare_with_d5()


# ---------------------------------------------------------------------------------------------------- comparison
# tolerance: |new - D5| <= max(REL * |D5|, ABS). The netlist is identical to D5 but LTspice's own netlister writes the
# elements in a different order (and from a different file), which changes matrix ordering, so results agree to
# numerical-noise level rather than bit-for-bit. REL 0.5 % for the regulated/averaged quantities, wider for peaks
# and ripple that depend on where individual switching edges fall.
TOL = {"default": (0.005, 1e-9)}
for k in ("vo_pp", "vo_max", "vo_min", "iin_pk", "vbus_max", "vbus_min", "vbus_max_all", "ilr_pk", "fsw_min", "fsw_max",
          "vds_pfc_max", "vds_llc_hi_max", "vds_llc_lo_max", "vr_d1_max", "vr_d2_max", "vcr_pp", "vds_pfc_max_w",
          "vo_peak_all", "visen_max", "t_reg"):
    TOL[k] = (0.03, 1e-9)
for k in ("vdelay_max", "fla_max", "vsgnd_pp", "bur_max", "lat_max", "dst_max"):
    TOL[k] = (0.0, 1e-3)          # ~zero quantities: absolute only (V or logic level)
TOL["vo_pp"] = (0.10, 2e-3)


def compare_with_d5():
    new_log = os.path.join(RUN, os.path.splitext(ASC)[0] + ".log")
    a, b = parse_log(D5LOG), parse_log(new_log)
    ma = {k.lower(): v.get(1) for k, v in a["meas"].items()}
    mb = {k.lower(): v.get(1) for k, v in b["meas"].items()}
    rows, fails = [], 0
    for k in sorted(set(ma) | set(mb), key=lambda k: list(ma).index(k) if k in ma else 999):
        ra, rb = ma.get(k), mb.get(k)
        if ra is None or rb is None:
            ok = ra is None and rb is None
            rows.append((k, ra, rb, "", "", "PASS (both failed/absent)" if ok else "FAIL (present in only one)"))
            fails += not ok
            continue
        rel, ab = TOL.get(k, TOL["default"])
        lim = max(rel * abs(ra), ab)
        d = rb - ra
        ok = abs(d) <= lim
        fails += not ok
        rows.append((k, ra, rb, f"{d:+.4g}", f"{100 * d / ra:+.3f} %" if ra else "-", ("PASS" if ok else "FAIL") + f" (tol {lim:.3g})"))
    t1 = a["text"]; t2 = b["text"]
    import re
    def four(t):
        m = re.search(r"Total Harmonic Distortion:\s*([\d.]+)%", t); f = re.search(r"\n\s+1\s+[\d.e+]+\s+([\d.e+-]+)", t)
        return (float(m.group(1)) if m else None, float(f.group(1)) if f else None)
    thd_a, thd_b = four(t1), four(t2)
    thd_ok = thd_a[0] is not None and thd_b[0] is not None and abs(thd_a[0] - thd_b[0]) <= 0.25
    fails += not thd_ok
    def solver(t):
        return [l for l in t.splitlines() if re.match(r"^(solver|Direct Newton|Gmin|Source stepping|Total elapsed|Total iterations)", l)]
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    L = ["# Full validation: SDR240_Final_Integrated_System.asc vs recorded D5 results", "",
         f"* run: LTspice batch on the schematic copy in `validation/full_run/` (inputs sha256 in run_state.json), "
         f"started {st.get('start')}, finished {st.get('end')}, wall {st.get('wall_s', 0):.0f} s",
         "* reference: `Simulation/S4_System/D/D5_p1_230_full.log` (read only)",
         "* conditions: identical to D5 (230 VAC 50 Hz, 6 line cycles, 40 ns max step, alt solver, pre-charge .ic + nodeset)", "",
         "## Solver", "| D5 | schematic |", "|---|---|"]
    sa, sb = solver(t1), solver(t2)
    for i in range(max(len(sa), len(sb))):
        L.append(f"| {sa[i] if i < len(sa) else ''} | {sb[i] if i < len(sb) else ''} |")
    L += ["", "## Measurements", "| measurement | D5 | schematic | difference | rel. | verdict |", "|---|---|---|---|---|---|"]
    for k, ra, rb, d, r, v in rows:
        L.append(f"| {k} | {ra if ra is not None else 'FAIL/absent'} | {rb if rb is not None else 'FAIL/absent'} | {d} | {r} | {v} |")
    L += ["", "## .four I(Lsrc) at fline", f"* THD: D5 {thd_a[0]} %, schematic {thd_b[0]} % -> {'PASS' if thd_ok else 'FAIL'} (tol 0.25 %-points)",
          f"* fundamental amplitude: D5 {thd_a[1]}, schematic {thd_b[1]}", "",
          "## Warnings/errors in the schematic run log (beyond the D5 ones)"]
    extra = [w for w in b["warnings"] if w not in a["warnings"]]
    L += [f"* `{w}`" for w in extra[:40]] or ["* none"]
    L += ["", f"## RESULT: {'PASS - schematic reproduces D5 within tolerance' if fails == 0 else f'{fails} item(s) outside tolerance - see table'}"]
    p = os.path.join(OUTDIR, "validation", "full_validation_report.md")
    open(p, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    return fails == 0


if __name__ == "__main__":
    if "--compare-only" in sys.argv:
        sys.exit(0 if compare_with_d5() else 1)
    run()
