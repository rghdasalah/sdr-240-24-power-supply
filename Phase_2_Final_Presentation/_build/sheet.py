import sys, os
from PIL import Image
# sheet.py n1 n2 [n3 n4] : 2x2 contact sheet of the listed slides (or a range a b if two args and a<b-1) -> qa/sheet.jpg
ns = [int(v) for v in sys.argv[1:]]
if len(ns) == 2 and ns[1] - ns[0] > 1: ns = list(range(ns[0], ns[1] + 1))
W, H = 900, 506; im = Image.new("RGB", (2 * W + 10, 2 * H + 10), "black")
for i, n in enumerate(ns[:4]):
    s = Image.open("qa/s%02d.png" % n).convert("RGB").resize((W, H), Image.LANCZOS)
    im.paste(s, ((i % 2) * (W + 10), (i // 2) * (H + 10)))
im.save("qa/sheet.jpg", quality=80); print(os.path.getsize("qa/sheet.jpg"))
