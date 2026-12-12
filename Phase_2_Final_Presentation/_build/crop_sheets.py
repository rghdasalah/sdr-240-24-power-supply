"""crop_sheets.py - crop KiCad sheet page renders (Figures/08 hw_schematic_sheet_N) for the decision slides:
fixed 2.1 % page margin removed, then cropped to the non-white content box (title block ignored).
Output -> Figures/06_Engineering_Decisions (originals untouched)."""
import os
from PIL import Image, ImageOps, ImageChops
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Figures")
for k in range(2, 8):
    im = Image.open(os.path.join(FIG, "08_PCB_and_Manufacturing", "hw_schematic_sheet_%d.png" % k)).convert("RGB")
    W, H = im.size; m = int(0.021 * W)
    inner = im.crop((m, m, W - m, H - m))
    g = ImageOps.invert(inner.convert("L")).point(lambda v: 255 if v > 40 else 0)
    tb = Image.new("L", g.size, 255); tb.paste(0, (int(g.width * 0.70), int(g.height * 0.80), g.width, g.height))
    bb = ImageChops.multiply(g, tb).getbbox(); pad = 20
    out = inner.crop((max(bb[0] - pad, 0), max(bb[1] - pad, 0), min(bb[2] + pad, g.width), min(bb[3] + pad, g.height)))
    out.save(os.path.join(FIG, "06_Engineering_Decisions", "hw_schematic_sheet_%d.png" % k), optimize=True)
    print(k, out.size)
