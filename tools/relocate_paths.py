"""relocate_paths.py - make a fresh clone runnable on another PC or in another folder.

Many stage netlists (.net) and some scripts contain absolute paths of the PC the project was made on:
    C:/Users/pc/Desktop/SDR-240-24-Project            the project folder
    C:/Users/pc/AppData/Local/LTspice                 the LTspice user library
    C:/Users/pc/AppData/Local/Programs/ADI/LTspice    the LTspice program
This script replaces them with the paths of this PC. Records (.log, .md, .json, .txt ...) are never touched.

    py -3 tools/relocate_paths.py            show what would change (default, changes nothing)
    py -3 tools/relocate_paths.py --apply    write the changes
    options: --ltspice-lib DIR   folder that contains lib/      (default %LOCALAPPDATA%/LTspice)
             --ltspice-exe DIR   folder that contains LTspice.exe (default %LOCALAPPDATA%/Programs/ADI/LTspice)

Not needed for RunKits/, Simulation/Final_Integrated_Schematic/ and the live demos: their .asc files are portable.
`git checkout -- .` undoes it. Standard library only.
"""
import argparse, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = {".net", ".asc", ".sub", ".lib", ".nodeset", ".py", ".ps1", ".js", ".mjs"}
SKIP = {".git", "node_modules", "__pycache__", "Tools_ext", "tools"}
SEP = rb"(\\\\|\\|/)"            # \\ (escaped), \ or / : the style found is kept


def rule(old, new):
    parts = [re.escape(p.encode()) for p in old.split("/")]
    body = parts[0] + SEP + rb"\1".join(parts[1:])
    words = os.path.abspath(new).replace("\\", "/").rstrip("/").split("/")
    return (re.compile(body + rb"(?![\w-])", re.I),
            lambda m: m.group(1).join(w.encode("ascii") for w in words))


def main():
    local = os.environ.get("LOCALAPPDATA", "")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--ltspice-lib", default=os.path.join(local, "LTspice"))
    ap.add_argument("--ltspice-exe", default=os.path.join(local, "Programs", "ADI", "LTspice"))
    a = ap.parse_args()
    for p in (ROOT, a.ltspice_lib, a.ltspice_exe):
        if not p.isascii():
            sys.exit("path contains non-ASCII characters, move it first: " + ascii(p))
        if " " in p:
            print("WARNING: path contains a space, unquoted .include/.lib lines may fail:", p)
    for p in (os.path.join(a.ltspice_lib, "lib"), os.path.join(a.ltspice_exe, "LTspice.exe")):
        if not os.path.exists(p):
            print("WARNING: not found (use the options to set it):", p)
    rules = [rule("C:/Users/pc/Desktop/SDR-240-24-Project", ROOT),
             rule("C:/Users/pc/AppData/Local/Programs/ADI/LTspice", a.ltspice_exe),
             rule("C:/Users/pc/AppData/Local/LTspice", a.ltspice_lib)]
    files = total = 0
    for d, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if x not in SKIP]
        for f in fs:
            if os.path.splitext(f)[1].lower() not in EXT:
                continue
            p = os.path.join(d, f)
            with open(p, "rb") as h:
                old = new = h.read()
            n = 0
            for rx, fn in rules:
                new, k = rx.subn(fn, new)
                n += k
            if new != old:
                files += 1
                total += n
                if a.apply:
                    with open(p, "wb") as h:
                        h.write(new)
    print(f"{'changed' if a.apply else 'would change'}: {total} paths in {files} files")


if __name__ == "__main__":
    main()
