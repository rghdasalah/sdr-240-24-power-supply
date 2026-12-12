"""gen_bom.py - BOM (CSV + Markdown) from parts.py. Standard library only.  py -3.14 -I gen_bom.py"""
import os, sys, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "BOM")
SHEETS = {"1_Input": "AC input / EMI / bridge", "2_PFC": "PFC (LT1248)", "3_LLC_Primary": "LLC primary (L6599A)",
          "4_LLC_Secondary": "LLC secondary / output / feedback", "5_Protection": "Secondary protection board",
          "6_Aux_Supply": "Auxiliary supply (not simulated)"}


def natural(ref):
    i = len(ref.rstrip("0123456789"))
    return (ref[:i], int(ref[i:] or 0))


def main():
    os.makedirs(OUT, exist_ok=True)
    groups = collections.OrderedDict()
    for p in sorted(parts.P, key=lambda p: (p["sheet"], natural(p["ref"]))):
        key = (p["sheet"], p["value"], p["mpn"], p["fp"])
        groups.setdefault(key, []).append(p)
    rows = []
    for (sheet, value, mpn, fp), ps in groups.items():
        notes = "; ".join(sorted({p["note"] for p in ps if p["note"]}))
        src = "hardware addition (not simulated)" if all(p["src"] == "HW" for p in ps) else "simulated"
        rows.append(dict(Sheet=SHEETS[sheet], Qty=len(ps), References=" ".join(p["ref"] for p in ps), Value=value,
                         Part=mpn, Footprint=fp.split(":")[-1], Evidence=src, Notes=notes))
    with open(os.path.join(OUT, "SDR240_BOM.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    md = ["# SDR-240-24 bill of materials (generated from `Hardware/parts.py`)", "",
          f"{len(parts.P)} placed parts, {len(rows)} line items. 'simulated' = the part (or its model) is in the "
          "validated LTspice netlists; 'hardware addition' = needed on a real board but not simulated.", ""]
    for sk, title in SHEETS.items():
        md += [f"## {title}", "", "| Qty | References | Value | Part | Footprint | Evidence | Notes |",
               "|---|---|---|---|---|---|---|"]
        for r in rows:
            if r["Sheet"] == title:
                md.append(f"| {r['Qty']} | {r['References']} | {r['Value']} | {r['Part']} | {r['Footprint']} | "
                          f"{r['Evidence']} | {r['Notes']} |")
        md.append("")
    md += ["## Simulation-only elements (not in the BOM)", ""]
    md += [f"- `{k}`: {v}" for k, v in parts.SIM_ONLY.items()]
    md += ["", "## Not yet specified to part-number level", "",
           "- Custom magnetics (L1 PFC choke, L2 resonant inductor, T1 LLC transformer, T2 aux transformer, "
           "LCM1 if not catalog): electrical specs given; winding specs are future work.",
           "- Heatsinks HS1 (PFC: Q1, D1), HS2 (LLC: Q2, Q3), HS3 (D3, D4): sized from the loss budget (doc 07); "
           "mechanical parts, shown in the 3D model."]
    open(os.path.join(OUT, "SDR240_BOM.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(f"{len(parts.P)} parts, {len(rows)} lines -> {OUT}")


if __name__ == "__main__":
    main()
