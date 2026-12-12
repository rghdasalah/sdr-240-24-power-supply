"""make_runkits.py - build self-contained, portable LTspice run kits (one folder per stage) in RunKits/.

Each kit holds copies of the chosen schematics/netlists plus every project file they include (models,
sub-circuits, symbols, PWL files), with paths rewritten to the kit folder and LTspice library paths reduced
to library names, so the kit runs on any PC with LTspice installed. Sources are only read, never changed.
    py -3.14 -I make_runkits.py
"""
import os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.dirname(HERE)
ROOT = os.path.dirname(SIM)
OUT = os.path.join(ROOT, "RunKits")
SYM = os.path.join(SIM, "Schematics")

KITS = {
    "1_S1_FrontEnd": ["S1_FrontEnd/S1_T01_Inrush.asc", "S1_FrontEnd/S1_T02_Leakage.asc",
                      "S1_FrontEnd/S1_T03_SwitchOn.asc"],
    "2_S2_PFC": ["S2_PFC/S2_T01_Steady.asc", "S2_PFC/S2_T02_Startup.asc", "S2_PFC/S2_T03_LoadStep.asc"],
    "3_S3_LLC_behavioural": ["Schematics/S3b_LLC_feedback_frozen.asc", "Schematics/S3c_LLC_protection_frozen.asc"],
    "4_S3_LLC_L6599A": ["S3_LLC/C/C2_a_full.net", "S3_LLC/C/C4_p0_full.net", "S3_LLC/C/C4_e2_cc12.net",
                        "S3_LLC/C/C4t_t1_ovl13.net", "S3_LLC/C/C4t_t3_cc.net", "S3_LLC/C/C4t_t4_ovp.net",
                        "S3_LLC/C/C4t_t5_dok.net"],
    "5_S4_System": ["Schematics/S4_one_way_cascade_r230.asc"],
}

LTLIB = re.compile(r"[A-Za-z]:[\\/][^\s\"']*?[\\/]LTspice[\\/]lib[\\/](?:sub|cmp)[\\/]([^\s\"'\\/]+)", re.I)
REF = re.compile(r"""(?P<kw>\.include|\.inc|\.lib|file=)\s*"?(?P<p>[^\s"]+)"?""", re.I)


def localize(text, src_dir, kit):
    """Copy referenced project files into the kit and rewrite the references to bare file names."""
    text = LTLIB.sub(lambda m: m.group(1), text)

    def fix(m):
        p = m.group("p")
        cand = p if os.path.isabs(p) else os.path.normpath(os.path.join(src_dir, p))
        if not os.path.isfile(cand):
            return m.group(0)          # library name LTspice resolves itself (LTC.lib, standard.dio, ...)
        name = os.path.basename(cand)
        dst = os.path.join(kit, name)
        if not os.path.exists(dst):
            sub = open(cand, encoding="utf-8", errors="surrogateescape").read()
            open(dst, "w", encoding="utf-8", errors="surrogateescape", newline="").write(
                localize(sub, os.path.dirname(cand), kit))
        q = '"' if m.group("kw").lower() == "file=" else ""
        sep = "" if m.group("kw").lower() == "file=" else " "
        return f"{m.group('kw')}{sep}{q}{name}{q}"
    return REF.sub(fix, text)


def main():
    os.makedirs(OUT, exist_ok=True)
    for kit, files in KITS.items():
        kd = os.path.join(OUT, kit)
        os.makedirs(kd, exist_ok=True)
        for rel in files:
            src = os.path.join(SIM, rel)
            t = open(src, encoding="utf-8", errors="surrogateescape").read()
            t = localize(t, os.path.dirname(src), kd)
            open(os.path.join(kd, os.path.basename(src)), "w", encoding="utf-8", errors="surrogateescape",
                 newline="").write(t)
            if src.endswith(".asc"):    # custom symbols the sheet uses
                for s in set(re.findall(r"^SYMBOL (\S+)", t, re.M)):
                    for d in (os.path.dirname(src), SYM):
                        a = os.path.join(d, s + ".asy")
                        if os.path.isfile(a):
                            shutil.copy2(a, kd)
                            break
        left = []
        for f in os.listdir(kd):
            if f.endswith((".asc", ".net", ".sub", ".lib")):
                left += [ln.strip() for ln in open(os.path.join(kd, f), encoding="utf-8", errors="replace")
                         if re.search(r"[A-Za-z]:[\\/]Users", ln) and not ln.startswith("*")]
        print(f"{kit}: {len(os.listdir(kd))} files; absolute paths left: {len(left)}")
        for ln in left[:3]:
            print("   ", ln[:120])


if __name__ == "__main__":
    main()
