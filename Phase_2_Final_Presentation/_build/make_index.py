"""make_index.py - write Figure_Source_Index.md from used_figures.json (written by build_deck.js) + source table."""
import json, os, collections
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H)
used = json.load(open(os.path.join(H, "used_figures.json"), encoding="utf-8"))
slides = collections.defaultdict(set); cls = {}
for n, f, c in used:
    slides[f].add(n); cls.setdefault(f, c)
RD = "re-plotted from RAW (graphs_*.py, data unchanged; CSV in Figures/_source_data)"
SRC = {  # basename -> (source, revision, processing)
 "overload_13A_timer_C4t_t1.png": ("Simulation/S3_LLC/C/C4t_t1_ovl13 RAW; log Results/Logs/S3C_C4t_t1_*", "Phase C4 (final protection board)", RD),
 "cc_16A_timer_C4t_t3.png": ("C4t_t3 RAW; Results/Logs/S3C_C4t_t3_*", "Phase C4 final", RD),
 "cc_1p2ohm_overload_C4_e2_timescaled.png": ("C4_e2_cc12 RAW; Results/Logs/S3C_C4_e2_cc12_*", "Phase C4 final (timers x0.025)", RD),
 "ovp_opto_open_fullload_C4_e3b.png": ("C4_e3b_ovp10 RAW; Results/Logs/S3C_C4_e3b_ovp10_*", "Phase C4 final (TSC=0.01)", RD),
 "brownout_100_60_100VAC_T18b.png": ("Simulation/S2_PFC/B T18b RAW; Results/Logs/S2B_T18b_*", "Phase B final (B2+B3)", RD),
 "D5_output_voltage_regulation.png": ("Final_Integrated_Schematic/validation/full_run RAW (= D5 design)", "Phase D rev 5 = final", RD),
 "D5_input_voltage_current_PF.png": ("same validation RAW", "Phase D rev 5 = final", RD),
 "D5_dc_bus_400V.png": ("same validation RAW", "Phase D rev 5 = final", RD),
 "LLC_C4_p0_full_400V_10A_regulation.png": ("Simulation/S3_LLC/C/C4_p0_full.raw; log S3C_C4_p0_full_20261208-1358", "Phase C4 final", RD + "; label uses time-weighted average"),
 "LLC_ZVS_switching_C4_p0_full.png": ("C4_p0_full.raw (45 ms window)", "Phase C4 final", RD),
 "PFC_startup_230V_B_T02c_c1.png": ("Simulation/S2_PFC/B T02c_c1 RAW; log S2B_T02c_c1_*", "Phase B final (B1b)", RD),
 "FrontEnd_inrush_230V_S1_T01_case3.png": ("S1 T01 stepped RAW, step 3", "Phase 1 front-end bench (bridge part upgraded in Phase 2)", RD),
 "LLC_noload_burst_C2_b3_169.png": ("Results/Waveforms/C2_b3_noload_169__no_load_burst_Rfmax_1k69_PASS.png", "Phase C2 (final RFMX 1.69k)", "copied, downscaled; RAW not kept"),
 "integrated_schematic_overview.png": ("Simulation/Final_Integrated_Schematic/images/SDR240_overview_circuit_hires.png", "final (wired .asc)", "copied, downscaled to 3000 px"),
 "integrated_schematic_LTspice_window.png": ("Final_Integrated_Schematic/images/SDR240_overview_LTspice_window.png", "final", "copied"),
 "pcb_3d_iso_title.png": ("kicad-cli pcb render of Hardware/KiCad/SDR240/SDR240.kicad_pcb", "hardware first pass", "new render (high quality), cropped to board"),
 "pcb_3d_top.png": ("kicad-cli pcb render (top) of SDR240.kicad_pcb", "hardware first pass", "new render, cropped to board; zone overlays added in the deck"),
 "pcb_3d_bottom.png": ("kicad-cli pcb render (bottom) of SDR240.kicad_pcb", "hardware first pass", "new render, cropped to board"),
 "pcb_3d_iso.png": ("kicad-cli pcb render (isometric) of SDR240.kicad_pcb", "hardware first pass", "new render, cropped to board"),
 "pcb_copper_top_F_Cu.png": ("kicad-cli pcb export svg F.Cu+Edge.Cuts of SDR240.kicad_pcb", "hardware first pass", "SVG rendered to PNG (Edge), downscaled"),
 "pcb_copper_bottom_B_Cu.png": ("kicad-cli pcb export svg B.Cu+Edge.Cuts", "hardware first pass", "SVG rendered to PNG, downscaled"),
 "pcb_copper_both_layers.png": ("kicad-cli pcb export svg F.Cu+B.Cu+Edge.Cuts", "hardware first pass", "SVG rendered to PNG; zone overlays added in the deck"),
 "enclosure_drawing_sheet_1.png": ("Presentation/assets/v2/enc/p01.png (page 1 of Hardware/FreeCAD/v2/SDR240_Enclosure_v2_Drawing.pdf)", "enclosure v2", "copied"),
 "enclosure_drawing_sheet_2.png": ("Presentation/assets/v2/enc/p02.png (page 2 of the same PDF)", "enclosure v2", "copied"),
 "fab_drawing_sheet_1.png": ("Presentation/assets/v2/fab/p01.png (page 1 of SDR240_PCB_Fab_Assembly_Drawings.pdf)", "hardware first pass", "copied"),
 "fab_drawing_sheet_3.png": ("Presentation/assets/v2/fab/p03.png (page 3)", "hardware first pass", "copied"),
}
for v in ("iso_open", "iso_closed", "front_open", "top", "side"):
    SRC["enclosure_v2_%s.png" % v] = ("Hardware/FreeCAD/v2/views (model geometry JSON) -> _build/figures_enclosure.py", "enclosure v2", "recreated as line drawing from model geometry")
for sname in ("section_1_input_emi_inrush_bridge", "section_2_pfc_power_stage_and_bus", "section_3_pfc_controller_LT1248", "section_4_llc_power_transformer_output", "section_5_llc_controller_L6599A", "section_6_secondary_feedback_and_protection"):
    SRC[sname + ".png"] = ("Simulation/Final_Integrated_Schematic/images/" + sname + ".png", "final (wired .asc)", "copied, downscaled to 2400 px")
for k in range(2, 8):
    SRC["hw_schematic_sheet_%d.png" % k] = ("Presentation/assets/v2/sch/p0%d.png (page %d of Hardware/Outputs/SDR240_schematic.pdf)" % (k, k), "hardware schematic (ERC 0)", "copied")
for n in ("1_Overload_13A", "2_OVP", "3_LLC_400V_10A"):
    SRC["SDR240_Demo%s_schematic_full.png" % n] = ("Live_Demo_Files wired demo .asc, rendered with Final_Integrated_Schematic/_build/render_svg.py (_build/render_demos.py)", "final, netlist-equivalent copy", "rendered from .asc")
for ic in ("ltspice", "python", "kicad", "freecad"):
    SRC[ic + ".png"] = ("icon extracted from the installed program executable", "-", "32 px icon, unchanged")
lines = ["# Figure source index", "", "Every figure used in `SDR240_Phase_2_Final_Presentation.pptx`. Paths are relative to `Phase_2_Final_Presentation/`.",
         "Original project files were only read; all derived images are in `Figures/`. Re-plotted graphs use the project RAW data without changing it.", "",
         "| File | Slide(s) | Classification | Source | Revision | Processing |", "|---|---|---|---|---|---|"]
for f in sorted(slides):
    b = os.path.basename(f)
    if b.startswith("hw_schematic_sheet") and "06_" in f:
        s, r, p = SRC[b][0], SRC[b][1], "cropped to the drawn area (_build/crop_sheets.py)"
    else:
        s, r, p = SRC.get(b, ("?", "?", "?"))
    lines.append("| %s | %s | %s | %s | %s | %s |" % (f, ", ".join(str(x) for x in sorted(slides[f])), cls[f], s, r, p))
lines += ["", "Conceptual diagrams, flow charts, tables and the illustrative waveforms on the protection 'problem' slides are native PowerPoint shapes; each carries its own classification label on the slide.",
          "", "Unused figures generated during preparation were moved to `_build/_unused_figures/`. Data behind the re-plotted graphs: `Figures/_source_data/*.csv`."]
open(os.path.join(ROOT, "Figure_Source_Index.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(len(slides), "figures;", sum(1 for f in slides if SRC.get(os.path.basename(f)) is None and "06_" not in f), "without source")
