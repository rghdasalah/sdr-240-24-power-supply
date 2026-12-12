"""svg2png.py - rasterise an SVG (or a crop of it) to PNG with headless Microsoft Edge (viewer aid only).
usage: py -3.14 -I svg2png.py in.svg out.png width_px [x0 y0 x1 y1 in mm of the drawing]"""
import sys, os, re, subprocess, tempfile
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
svg, out, wpx = sys.argv[1], sys.argv[2], int(sys.argv[3])
t = open(svg, encoding="utf-8").read()
m = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', t)
vx, vy, vw, vh = map(float, m.groups())
if len(sys.argv) > 4:
    x0, y0, x1, y1 = map(float, sys.argv[4:8])
    # kicad svg viewBox units are mm*? -> scale by ratio of viewBox to page width in mm given by width attr
    wm = re.search(r'width="([\d.]+)mm"', t); scale = vw / float(wm.group(1)) if wm else 1.0
    vx, vy, vw, vh = x0 * scale, y0 * scale, (x1 - x0) * scale, (y1 - y0) * scale
hpx = int(wpx * vh / vw)
t = re.sub(r'<svg([^>]*?)\swidth="[^"]*"', r'<svg\1', t, count=1)
t = re.sub(r'<svg([^>]*?)\sheight="[^"]*"', r'<svg\1', t, count=1)
t = re.sub(r'viewBox="[^"]*"', f'viewBox="{vx} {vy} {vw} {vh}" width="{wpx}" height="{hpx}"', t, count=1)
d = tempfile.mkdtemp()
p = os.path.join(d, "v.svg"); open(p, "w", encoding="utf-8").write(t)
h = os.path.join(d, "v.html")
open(h, "w").write(f'<html><body style="margin:0;background:white"><img src="v.svg" width="{wpx}" height="{hpx}"></body></html>')
subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", f"--window-size={wpx},{hpx}",
                f"--screenshot={os.path.abspath(out)}", "file:///" + h.replace("\\", "/")], capture_output=True, timeout=180)
print(out, wpx, hpx)
