"""gen_libtables.py - project library tables so the KiCad project opens self-contained.
- SDR240.kicad_sym: the embedded symbols extracted from the generated sheets (one library file).
- sym-lib-table: SDR240 -> ${KIPRJMOD}/SDR240.kicad_sym
- fp-lib-table: SDR240 -> ${KIPRJMOD}/SDR240.pretty, plus every stock footprint library parts.py uses
  (${KICAD10_FOOTPRINT_DIR}).
Run: py -3.14 -I gen_libtables.py < /dev/null
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parts  # noqa: E402

PRJ = os.path.join(HERE, "KiCad", "SDR240")


def blocks(txt, head):
    """Yield balanced s-expression blocks starting with '(' + head."""
    i = 0
    while True:
        i = txt.find("(" + head, i)
        if i < 0:
            return
        d = 0
        for j in range(i, len(txt)):
            if txt[j] == "(":
                d += 1
            elif txt[j] == ")":
                d -= 1
                if d == 0:
                    yield txt[i:j + 1]
                    i = j + 1
                    break


syms = {}
for fn in sorted(os.listdir(PRJ)):
    if fn.endswith(".kicad_sch"):
        t = open(os.path.join(PRJ, fn), encoding="utf-8").read()
        ls = next(blocks(t, "lib_symbols"), "")
        for s in blocks(ls[1:], 'symbol "SDR240:'):
            name = re.match(r'\(symbol "SDR240:([^"]+)"', s).group(1)
            syms[name] = s.replace(f'(symbol "SDR240:{name}"', f'(symbol "{name}"', 1)
with open(os.path.join(PRJ, "SDR240.kicad_sym"), "w", encoding="utf-8") as f:
    f.write('(kicad_symbol_lib\n  (version 20241209)\n  (generator "gen_libtables")\n')
    for n in sorted(syms):
        f.write("  " + syms[n] + "\n")
    f.write(")\n")
with open(os.path.join(PRJ, "sym-lib-table"), "w") as f:
    f.write('(sym_lib_table\n  (version 7)\n  (lib (name "SDR240")(type "KiCad")(uri "${KIPRJMOD}/SDR240.kicad_sym")'
            '(options "")(descr "SDR240 generated symbols"))\n)\n')
libs = sorted({p["fp"].split(":")[0] for p in parts.P} - {"SDR240"})
with open(os.path.join(PRJ, "fp-lib-table"), "w") as f:
    f.write('(fp_lib_table\n  (version 7)\n  (lib (name "SDR240")(type "KiCad")(uri "${KIPRJMOD}/SDR240.pretty")'
            '(options "")(descr "SDR240 custom magnetics"))\n')
    for lib in libs:
        f.write(f'  (lib (name "{lib}")(type "KiCad")(uri "${{KICAD10_FOOTPRINT_DIR}}/{lib}.pretty")'
                f'(options "")(descr ""))\n')
    f.write(")\n")
print(f"symbols {len(syms)}: {sorted(syms)}\nfootprint libs: {libs}")
