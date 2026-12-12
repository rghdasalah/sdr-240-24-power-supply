"""verify.py - prove the integrated sheet is electrically identical to the original final design.

1. kicad-cli exports both netlists (each from a private temporary copy, so no project file is touched).
2. Components: same reference set; value, footprint, MPN, Datasheet and library symbol compared per part.
3. Connectivity: every net compared as a set of (ref, pin) nodes, independent of net names
   (power-symbol / flag references '#...' excluded); unconnected (no-connect) pins compared too.
4. ERC of both schematics with kicad-cli (project settings of each).
5. SHA-256 of every original file under Hardware/ (excluding this folder) vs the snapshot taken before work began.
Writes verify_result.json and prints a summary. Run: py -3.14 -I verify.py
"""
import os, sys, json, re, hashlib, shutil, subprocess, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import orig_design as od

NEWDIR = os.path.abspath(os.path.join(HERE, ".."))
NEW = os.path.join(NEWDIR, "SDR240_Integrated.kicad_sch")
ORIGSCH = os.path.join(od.ORIG, "SDR240.kicad_sch")


def erc(sch, out):
    tmp = tempfile.mkdtemp(prefix="sdr240_erc_")
    src = os.path.dirname(sch)
    for f in os.listdir(src):
        p = os.path.join(src, f)
        if os.path.isfile(p) and (f.split(".")[-1] in ("kicad_sch", "kicad_pro", "kicad_sym") or f.endswith("lib-table")):
            shutil.copy2(p, tmp)
    if os.path.isdir(os.path.join(src, "SDR240.pretty")):
        shutil.copytree(os.path.join(src, "SDR240.pretty"), os.path.join(tmp, "SDR240.pretty"))
    subprocess.run([od.KCLI, "sch", "erc", "--severity-all", "-o", out, os.path.join(tmp, os.path.basename(sch))],
                   capture_output=True, text=True)
    shutil.rmtree(tmp, ignore_errors=True)
    t = open(out, encoding="utf-8", errors="replace").read()
    m = re.search(r"ERC messages: (\d+)\s+Errors (\d+)\s+Warnings (\d+)", t)
    return dict(messages=int(m.group(1)), errors=int(m.group(2)), warnings=int(m.group(3)), report=os.path.basename(out))


def main():
    res = {}
    ox = od.export_netlist(ORIGSCH, os.path.join(HERE, "ref_original_netlist.xml"))
    nx = od.export_netlist(NEW, os.path.join(HERE, "new_integrated_netlist.xml"))
    oc, on = od.read_netlist(ox)
    nc, nn = od.read_netlist(nx)
    nc = {k: v for k, v in nc.items() if not k.startswith("#")}
    # ---- components
    comp_diff = []
    if set(oc) != set(nc):
        comp_diff.append(f"ref sets differ: only original {sorted(set(oc) - set(nc))}, only new {sorted(set(nc) - set(oc))}")
    for r in sorted(set(oc) & set(nc)):
        a, b = oc[r], nc[r]
        for k in ("value", "footprint", "part"):
            if a[k] != b[k]:
                comp_diff.append(f"{r} {k}: {a[k]!r} vs {b[k]!r}")
        for k in ("MPN", "Datasheet", "Footprint"):
            if a["fields"].get(k, "") != b["fields"].get(k, ""):
                comp_diff.append(f"{r} field {k}: {a['fields'].get(k)!r} vs {b['fields'].get(k)!r}")
    res["components"] = dict(original=len(oc), new=len(nc), differences=comp_diff)

    # ---- connectivity
    def partition(nets):
        out = {}
        for name, nodes in nets.items():
            nodes = tuple(sorted(x for x in nodes if not x[0].startswith("#")))
            if nodes:
                out[nodes] = name
        return out
    po, pn = partition(on), partition(nn)
    only_o = [(po[k], k) for k in po if k not in pn]
    only_n = [(pn[k], k) for k in pn if k not in po]
    multi_o = [k for k in po if len(k) > 1]
    single_o = [k for k in po if len(k) == 1]
    names_kept = sum(1 for k in multi_o if k in pn and pn[k].split("/")[-1] == po[k].split("/")[-1])
    res["connectivity"] = dict(original_nets=len(multi_o), original_unconnected_pins=len(single_o),
                               new_nets=len([k for k in pn if len(k) > 1]),
                               new_unconnected_pins=len([k for k in pn if len(k) == 1]),
                               pin_count_original=sum(len(k) for k in po), pin_count_new=sum(len(k) for k in pn),
                               nets_only_in_original=[f"{n}: {list(k)}" for n, k in only_o],
                               nets_only_in_new=[f"{n}: {list(k)}" for n, k in only_n],
                               identical=not only_o and not only_n, net_names_identical=names_kept)
    # name map of nets whose names differ (auto-named in the new sheet)
    res["connectivity"]["renamed_nets"] = sorted(f"{po[k].split('/')[-1]} -> {pn[k]}" for k in multi_o
                                                 if k in pn and pn[k].split("/")[-1] != po[k].split("/")[-1])
    # ---- ERC
    res["erc_original"] = erc(ORIGSCH, os.path.join(HERE, "erc_original.rpt"))
    res["erc_new"] = erc(NEW, os.path.join(HERE, "erc_integrated.rpt"))
    # ---- original files untouched
    root = od.ROOT
    before = {}
    for line in open(os.path.join(HERE, "original_hashes_before.txt"), encoding="utf-8"):
        h, p = line.strip().split(" ", 1)
        before[p.lstrip("*")] = h
    changed, missing, added = [], [], []
    for p, h in before.items():
        fp = os.path.join(root, p)
        if not os.path.exists(fp):
            missing.append(p)
        elif hashlib.sha256(open(fp, "rb").read()).hexdigest() != h:
            changed.append(p)
    for dp, dn, fn in os.walk(os.path.join(root, "Hardware")):
        if "Final_Integrated_KiCad_Schematic" in dp:
            continue
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), root).replace("\\", "/")
            if rel not in before:
                added.append(rel)
    res["original_files"] = dict(checked=len(before), changed=changed, missing=missing, new_files_outside_folder=added)
    json.dump(res, open(os.path.join(HERE, "verify_result.json"), "w"), indent=1)
    c = res["connectivity"]
    print(f"components: {len(oc)} vs {len(nc)}, differences {len(comp_diff)}")
    print(f"nets: {c['original_nets']} vs {c['new_nets']}, NC pins {c['original_unconnected_pins']} vs "
          f"{c['new_unconnected_pins']}, pins {c['pin_count_original']} vs {c['pin_count_new']}, identical={c['identical']}, "
          f"names kept {c['net_names_identical']}, renamed {len(c['renamed_nets'])}")
    for x in c["nets_only_in_original"][:10] + c["nets_only_in_new"][:10]:
        print("  diff:", x)
    print("ERC original", res["erc_original"], "| new", res["erc_new"])
    print("original files: checked", len(before), "changed", changed, "missing", missing, "added", added)
    ok = not comp_diff and c["identical"] and not changed and not missing and not added
    print("VERIFY", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
