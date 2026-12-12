"""crop_renders.py - trim the uniform background around the KiCad 3D renders / placement view (copies in Figures only)."""
import os
from PIL import Image, ImageChops
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Figures")
for rel in ["08_PCB_and_Manufacturing/pcb_3d_top.png", "08_PCB_and_Manufacturing/pcb_3d_bottom.png", "08_PCB_and_Manufacturing/pcb_3d_iso.png",
            "08_PCB_and_Manufacturing/pcb_placement_top.png", "07_Physical_Components/pcb_3d_top.png", "07_Physical_Components/pcb_placement_top.png",
            "01_Project_Overview/pcb_3d_iso_title.png"]:
    p = os.path.join(FIG, rel); im = Image.open(p).convert("RGB")
    bg = Image.new("RGB", im.size, im.getpixel((2, 2)))
    d = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 18 else 0)
    bb = d.getbbox(); pad = 12
    out = im.crop((max(bb[0] - pad, 0), max(bb[1] - pad, 0), min(bb[2] + pad, im.width), min(bb[3] + pad, im.height)))
    out.save(p, optimize=True); print(rel, im.size, "->", out.size)
