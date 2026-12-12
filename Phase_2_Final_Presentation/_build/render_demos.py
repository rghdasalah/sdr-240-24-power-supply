"""render_demos.py - images of the wired demo schematics with the project's .asc renderer (read-only reuse of
Simulation/Final_Integrated_Schematic/_build/render_svg.py). Output: Figures/05_Live_Demonstrations/."""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); PRES = os.path.dirname(HERE); PROJ = os.path.dirname(PRES)
spec = importlib.util.spec_from_file_location("rs", os.path.join(PROJ, "Simulation", "Final_Integrated_Schematic", "_build", "render_svg.py"))
rs = importlib.util.module_from_spec(spec); spec.loader.exec_module(rs)
OUT = os.path.join(PRES, "Figures", "05_Live_Demonstrations"); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(HERE, "_svg"); os.makedirs(TMP, exist_ok=True)
JOBS = [("03_LLC_Stage_400V_10A", "SDR240_Demo3_LLC_400V_10A", [("full", (2480, -420, 6240, 2560), 4400),
                                                                 ("power", (2480, -420, 5340, 900), 3600)]),
        ("01_Overload_Protection_13A", "SDR240_Demo1_Overload_13A", [("full", (130, -10, 3140, 2060), 3400)]),
        ("02_Overvoltage_Protection", "SDR240_Demo2_OVP", [("full", (130, -10, 3140, 2060), 3400)])]
for folder, tag, crops in JOBS:
    d = os.path.join(PRES, "Live_Demo_Files", folder)
    rs.SYMDIRS[0] = d
    body, vb = rs.render(os.path.join(d, tag + ".asc"))
    for name, box, width in crops:
        sp = os.path.join(TMP, f"{tag}_{name}.svg"); w, h = rs.write_svg(body, box, sp, width)
        png = os.path.join(OUT, f"{tag}_schematic_{name}.png")
        print(png, w, h, rs.rasterise(sp, png, w, h))
