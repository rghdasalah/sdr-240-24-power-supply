"""run_kit.py - run the simulations of one run kit in LTspice batch mode and print the measurements.
Standard library only. Usage (from this folder):
    py -3 run_kit.py 4_S3_LLC_L6599A                # every file of the kit, one after another
    py -3 run_kit.py 4_S3_LLC_L6599A C4t_t3_cc.net  # one file
    py -3 run_kit.py --clean 2_S2_PFC                # delete the (multi-GB) .raw waveform files after each run
To look at waveforms, open the .asc (or .net) in the LTspice GUI instead and press Run.
"""
import os, re, sys, glob, time, subprocess

CANDIDATES = [os.path.expandvars(r"%LOCALAPPDATA%\Programs\ADI\LTspice\LTspice.exe"),
              r"C:\Program Files\ADI\LTspice\LTspice.exe", r"C:\Program Files\LTC\LTspiceXVII\XVIIx64.exe"]


def ltspice():
    for c in CANDIDATES:
        if os.path.isfile(c):
            return c
    sys.exit("LTspice.exe not found: edit CANDIDATES in run_kit.py")


def read_log(path):
    raw = open(path, "rb").read()
    txt = raw.decode("utf-16-le", "replace") if raw[1:2] == b"\x00" else raw.decode("utf-8", "replace")
    return txt


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    args = sys.argv[1:]
    clean = "--clean" in args
    args = [a for a in args if a != "--clean"]
    kit = os.path.join(here, args[0]) if args else sys.exit(__doc__)
    ascs = glob.glob(os.path.join(kit, "*.asc"))
    nets = [n for n in glob.glob(os.path.join(kit, "*.net"))           # skip netlists LTspice made from an .asc
            if os.path.splitext(n)[0] + ".asc" not in ascs]
    files = [os.path.join(kit, f) for f in args[1:]] or sorted(ascs + nets)
    exe = ltspice()
    for f in files:
        t0 = time.time()
        print(f"== {os.path.basename(f)} ... ", end="", flush=True)
        subprocess.run([exe, "-b", f], check=False)
        log = os.path.splitext(f)[0] + ".log"
        if not os.path.exists(log):
            print("no log produced"); continue
        txt = read_log(log)
        print(f"{time.time() - t0:.0f} s")
        table = False                      # .step runs print each .meas as a table: "Measurement: name" + rows
        for ln in txt.splitlines():
            if ln.startswith("Measurement:"):
                table = True
                print("   ", ln.strip()[:110])
                continue
            if table:
                if ln.strip():
                    print("     ", ln.strip()[:108])
                    continue
                table = False
            if re.match(r"^\w+[:=]", ln.strip()) and ("=" in ln) and not ln.startswith(("Options", "solver")):
                print("   ", ln.strip()[:110])
            elif "error" in ln.lower() or "failed" in ln.lower():
                print("   !", ln.strip()[:110])
        if clean:
            for ext in (".raw", ".op.raw", ".log.raw", ".db"):
                p = os.path.splitext(f)[0] + ext
                if os.path.exists(p):
                    os.remove(p)


if __name__ == "__main__":
    main()
