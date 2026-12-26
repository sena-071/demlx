"""DEMLX - finishing the Blender stills for the web.

    python design/blender/post.py <in.png> <out.webp> <dark|light> [width] [glow]

Blender renders with the Standard view on the page's own background
colour, so the edges of every still are exactly the page and blend into
it. This adds the soft glow of the red light (a bloom: the bright red
parts, blurred at two sizes and laid back over the picture), scales to
the width the site serves and writes a WebP. On the light theme the glow
is a faint red haze instead, since added light disappears on white.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

src, dst, theme = sys.argv[1], sys.argv[2], sys.argv[3]
width = int(sys.argv[4]) if len(sys.argv) > 4 else 0
amount = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0

img = Image.open(src).convert('RGB')
a = np.asarray(img).astype(np.float32) / 255
r, g, b = a[..., 0], a[..., 1], a[..., 2]
# the red light: strong red, little green or blue
red = np.clip((r - np.maximum(g, b) - 0.25) / 0.6, 0, 1)
mask = Image.fromarray((red * 255).astype(np.uint8))
near = np.asarray(mask.filter(ImageFilter.GaussianBlur(img.width / 90))).astype(np.float32) / 255
far = np.asarray(mask.filter(ImageFilter.GaussianBlur(img.width / 26))).astype(np.float32) / 255
glow = np.clip(near * 0.55 + far * 0.45, 0, 1) * amount

tint = np.array([1.0, 0.06, 0.05], dtype=np.float32)
if theme == 'dark':
    # screen blend: light added without blowing out
    out = 1 - (1 - a) * (1 - glow[..., None] * tint)
else:
    haze = glow[..., None] * 0.28
    out = a * (1 - haze) + tint * haze
img = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))
if width and img.width != width:
    img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
img.save(dst, 'WEBP', quality=80, method=6)
print(dst, img.size)
