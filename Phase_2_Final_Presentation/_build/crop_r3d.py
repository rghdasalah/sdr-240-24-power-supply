"""crop_r3d.py - crop kicad-cli 3D renders (_r3d/) to the green board area and place them in Figures."""
import os, shutil
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(H, "..", "Figures")
def crop(src, pad):
    im = Image.open(os.path.join(H, "_r3d", src)).convert("RGB"); a = np.asarray(im).astype(int)
    m = (a[:, :, 1] > a[:, :, 0] + 12) & (a[:, :, 1] > a[:, :, 2] + 5)
    ys = np.where(m.mean(axis=1) > 0.05)[0]; xs = np.where(m.mean(axis=0) > 0.05)[0]
    return im.crop((max(xs[0] - pad, 0), max(ys[0] - pad, 0), min(xs[-1] + pad + 1, im.width), min(ys[-1] + pad + 1, im.height)))
for src, pad, outs in [("top.png", 0, ["08_PCB_and_Manufacturing/pcb_3d_top.png", "07_Physical_Components/pcb_3d_top.png"]),
                       ("bottom.png", 0, ["08_PCB_and_Manufacturing/pcb_3d_bottom.png"]),
                       ("iso.png", 60, ["08_PCB_and_Manufacturing/pcb_3d_iso.png", "01_Project_Overview/pcb_3d_iso_title.png"])]:
    out = crop(src, pad)
    if out.width > 2600: out = out.resize((2600, round(out.height * 2600 / out.width)), Image.LANCZOS)
    for o in outs: out.save(os.path.join(FIG, o), optimize=True)
    print(src, out.size)
