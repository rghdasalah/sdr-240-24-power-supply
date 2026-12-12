"""orig_design.py - read-only access to the original final KiCad design (Hardware/KiCad/SDR240).

The original project is never written: it is copied to a temporary folder and kicad-cli exports the netlist from the
copy. Returns components (ref, value, footprint, fields, lib part), nets (name -> [(ref, pin)]) and the embedded
library symbol definitions (s-expression text) taken from the original sheet files.
"""
import os, shutil, subprocess, tempfile, xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))            # project root
ORIG = os.path.join(ROOT, "Hardware", "KiCad", "SDR240")
KCLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
SHEETS = ["1_Input", "2_PFC", "3_LLC_Primary", "4_LLC_Secondary", "5_Protection", "6_Aux_Supply"]


def export_netlist(sch_path, out_xml):
    """export a kicadxml netlist of a schematic from a private copy of its folder."""
    tmp = tempfile.mkdtemp(prefix="sdr240_nl_")
    src = os.path.dirname(sch_path)
    for f in os.listdir(src):
        p = os.path.join(src, f)
        if os.path.isfile(p) and f.split(".")[-1] in ("kicad_sch", "kicad_pro", "kicad_sym") or f in ("sym-lib-table",):
            shutil.copy2(p, tmp)
    r = subprocess.run([KCLI, "sch", "export", "netlist", "--format", "kicadxml", "-o", out_xml,
                        os.path.join(tmp, os.path.basename(sch_path))], capture_output=True, text=True)
    shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0 or not os.path.exists(out_xml):
        raise RuntimeError("kicad-cli netlist export failed: " + r.stdout + r.stderr)
    return out_xml


def read_netlist(xml_path):
    t = ET.parse(xml_path).getroot()
    comps = {}
    for c in t.find("components"):
        ref = c.get("ref")
        fields = {f.get("name"): (f.text or "") for f in c.find("fields")} if c.find("fields") is not None else {}
        ls = c.find("libsource")
        comps[ref] = dict(ref=ref, value=c.findtext("value") or "", footprint=c.findtext("footprint") or "",
                          fields=fields, lib=ls.get("lib"), part=ls.get("part"))
    nets = {}
    for n in t.find("nets"):
        nets[n.get("name")] = sorted((nd.get("ref"), nd.get("pin")) for nd in n.findall("node"))
    return comps, nets


def grab(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == "(":
            d += 1
        elif s[j] == ")":
            d -= 1
            if d == 0:
                return s[i:j + 1]
    raise ValueError("unbalanced")


def lib_symbols():
    """{lib_id: sexpr text} of every embedded symbol in the original sheets (identical copies merged)."""
    out = {}
    for sh in SHEETS:
        s = open(os.path.join(ORIG, sh + ".kicad_sch"), encoding="utf-8").read()
        i = s.index("(lib_symbols")
        block = grab(s, i)
        k = len("(lib_symbols")
        while True:
            j = block.find('(symbol "', k)
            if j < 0:
                break
            sx = grab(block, j)
            name = sx.split('"')[1]
            if name in out and out[name] != sx:
                raise ValueError("conflicting definitions of " + name)
            out[name] = sx
            k = j + len(sx)
    return out


def instance_props():
    """{ref: {prop: value}} of the original symbol instances (Reference/Value/Footprint/Datasheet/MPN...)."""
    import re
    out = {}
    for sh in SHEETS:
        s = open(os.path.join(ORIG, sh + ".kicad_sch"), encoding="utf-8").read()
        k = 0
        while True:
            j = s.find("(symbol (lib_id", k)
            if j < 0:
                break
            sx = grab(s, j)
            props = dict(re.findall(r'\(property "([^"]*)" "([^"]*)"', sx))
            props["_lib_id"] = re.search(r'\(lib_id "([^"]*)"', sx).group(1)
            props["_sheet"] = sh
            out[props["Reference"]] = props
            k = j + len(sx)
    return out
