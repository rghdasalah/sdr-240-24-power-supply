import sys, os
from PIL import Image
src, w = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1000
im = Image.open(src).convert("RGB"); im.thumbnail((w, w * 2))
out = os.path.join(os.environ.get("PREV", "."), "prev.jpg"); im.save(out, quality=72); print(out, os.path.getsize(out))
