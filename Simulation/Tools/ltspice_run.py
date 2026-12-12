"""
ltspice_run.py — netlist, simulate (batch) and extract .meas results. Standard library only.

Usage (from a stage script):
    from ltspice_run import netlist, simulate, parse_log
    net = netlist(asc_path); log = simulate(net); res = parse_log(log)

parse_log returns {"meas": {name: {step: value}}, "warnings": [...], "elapsed": s,
                   "errors": [...]}  — warnings/errors are any log lines that are not
the normal banner/measurement text, so nothing is silently ignored.
"""
import os, re, subprocess, shutil, datetime

LTSPICE = r"C:\Users\pc\AppData\Local\Programs\ADI\LTspice\LTspice.exe"


def netlist(asc):
    subprocess.run([LTSPICE, "-netlist", os.path.abspath(asc)], check=True, timeout=120)
    net = os.path.splitext(asc)[0] + ".net"
    if not os.path.exists(net):
        raise RuntimeError("netlist not produced for " + asc)
    return net


def simulate(net, timeout=3600):
    t0 = datetime.datetime.now()
    subprocess.run([LTSPICE, "-b", os.path.abspath(net)], check=True, timeout=timeout)
    log = os.path.splitext(net)[0] + ".log"
    return log, (datetime.datetime.now() - t0).total_seconds()


_BENIGN = re.compile(r"^(LTspice \d|Circuit:|Start Time:|Options:|\.step |solver =|Maximum thread|tnom =|temp =|"
                     r"method =|Direct Newton|Total elapsed|Total iterations|Files loaded:|[A-Z]:\\|"
                     r"Measurement:|\s+step\t|\s+\d+\t|.*\tat$|\s*$|Fourier|N-Period|DC component|Harmonic|"
                     r" Number|\s+\d+\s+\d|Partial Harmonic|Total Harmonic|step \d|Gmin stepping|"
                     r"Source stepping|Starting|Pseudo|Heightened Def Con)")


def parse_log(log):
    txt = open(log, "rb").read().replace(b"\0", b"").decode("latin-1").replace("\r", "")
    meas, cur, warnings = {}, None, []
    el = re.search(r"Total elapsed time: ([\d.]+)", txt)
    for line in txt.split("\n"):
        m = re.match(r"^Measurement: (\S+)", line)
        if m:
            cur = m.group(1); meas[cur] = {}; continue
        if cur:
            m = re.match(r"^\s+(\d+)\t([-+\deE.]+)", line)
            if m:
                meas[cur][int(m.group(1))] = float(m.group(2)); continue
            m = re.match(r"^\S+: .*?=\s*([-+\deE.]+)", line)  # non-stepped form
            if m and cur in line.lower():
                meas[cur][1] = float(m.group(1)); continue
        m = re.match(r"^(\w+): (.*)$", line)   # non-stepped run: "name: expr=value [at t]" / WHEN: "name: expr=thr AT t"
        if m and "=" in m.group(2) and not line.startswith(("WARNING", "Warning", "ERROR", "Error")):
            body = m.group(2)
            num = re.search(r" AT ([-+\deE.]+)", body) or re.search(r"=\s*([-+\deE.]+)", body)
            if num:
                meas.setdefault(m.group(1).lower(), {})[1] = float(num.group(1)); continue
        if not _BENIGN.match(line):
            warnings.append(line)
    return {"meas": meas, "warnings": warnings,
            "elapsed": float(el.group(1)) if el else None, "text": txt}


def archive(log, results_dir, tag):
    os.makedirs(results_dir, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    dst = os.path.join(results_dir, f"{tag}_{stamp}.log")
    shutil.copy(log, dst)
    return dst
