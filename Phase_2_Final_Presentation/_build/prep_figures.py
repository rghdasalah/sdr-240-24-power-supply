"""prep_figures.py - copy selected original project images into Figures/<section>, downscaled (max width) only.
Originals are read, never modified. Run with the FreeCAD python (PIL)."""
import os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
FIG = os.path.abspath(os.path.join(HERE, "..", "Figures"))
I = "Simulation/Final_Integrated_Schematic/images/"
P = "Hardware/Outputs/pcb/"
A = "Presentation/assets/v2/"
JOBS = [  # (source rel to project or _build, section, out name, max width)
    (I + "SDR240_overview_circuit_hires.png", "03_Integrated_System", "integrated_schematic_overview.png", 3000),
    (I + "SDR240_overview_LTspice_window.png", "03_Integrated_System", "integrated_schematic_LTspice_window.png", 2400),
    (I + "section_1_input_emi_inrush_bridge.png", "03_Integrated_System", "section_1_input_emi_inrush_bridge.png", 2400),
    (I + "section_2_pfc_power_stage_and_bus.png", "03_Integrated_System", "section_2_pfc_power_stage_and_bus.png", 2400),
    (I + "section_3_pfc_controller_LT1248.png", "03_Integrated_System", "section_3_pfc_controller_LT1248.png", 2400),
    (I + "section_4_llc_power_transformer_output.png", "03_Integrated_System", "section_4_llc_power_transformer_output.png", 2400),
    (I + "section_5_llc_controller_L6599A.png", "03_Integrated_System", "section_5_llc_controller_L6599A.png", 2400),
    (I + "section_6_secondary_feedback_and_protection.png", "03_Integrated_System", "section_6_secondary_feedback_and_protection.png", 2400),
    ("Results/Waveforms/C2_b3_noload_169__no_load_burst_Rfmax_1k69_PASS.png", "04_Individual_Stages", "LLC_noload_burst_C2_b3_169.png", 2000),
    (P + "render_top.png", "08_PCB_and_Manufacturing", "pcb_3d_top.png", 2400),
    (P + "render_bottom.png", "08_PCB_and_Manufacturing", "pcb_3d_bottom.png", 2400),
    (P + "render_iso.png", "08_PCB_and_Manufacturing", "pcb_3d_iso.png", 2400),
    (P + "place_top.png", "08_PCB_and_Manufacturing", "pcb_placement_top.png", 2400),
    ("Phase_2_Final_Presentation/_build/_svg/pcb/F_Cu.png", "08_PCB_and_Manufacturing", "pcb_copper_top_F_Cu.png", 2400),
    ("Phase_2_Final_Presentation/_build/_svg/pcb/B_Cu.png", "08_PCB_and_Manufacturing", "pcb_copper_bottom_B_Cu.png", 2400),
    ("Phase_2_Final_Presentation/_build/_svg/pcb/both.png", "08_PCB_and_Manufacturing", "pcb_copper_both_layers.png", 2400),
] + [(A + "sch/p0%d.png" % k, "08_PCB_and_Manufacturing", "hw_schematic_sheet_%d.png" % k, 2500) for k in range(1, 8)] \
  + [(A + "fab/p0%d.png" % k, "08_PCB_and_Manufacturing", "fab_drawing_sheet_%d.png" % k, 2500) for k in range(1, 5)] \
  + [(A + "enc/p0%d.png" % k, "09_Mechanical_Design", "enclosure_drawing_sheet_%d.png" % k, 2500) for k in range(1, 3)]
for src, sec, name, mw in JOBS:
    s = os.path.join(PROJ, src)
    im = Image.open(s)
    if im.mode not in ("RGB", "L"):
        bg = Image.new("RGB", im.size, "white"); bg.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[3]); im = bg
    if im.width > mw:
        im = im.resize((mw, round(im.height * mw / im.width)), Image.LANCZOS)
    os.makedirs(os.path.join(FIG, sec), exist_ok=True)
    o = os.path.join(FIG, sec, name); im.save(o, optimize=True)
    print(sec, name, im.size, os.path.getsize(o) // 1024, "KB")
