#!/usr/bin/env python3
"""Trace a concept's flat side view into vector silhouettes.

    pip install potracer pillow numpy scipy
    python3 silhouette.py NAME_flat.png OUT_PREFIX [LINE]

Nothing is drawn by hand: the outline is the 3D model seen square on. Writes
OUT_PREFIX-solid.svg (one shape) and OUT_PREFIX-cut.svg (the same shape with
the model's own part lines cut into it and the plasma in cyan)."""
import sys

import numpy as np
import potrace
from PIL import Image
from scipy import ndimage as nd

INK, BONE, CYAN = "#0B0E14", "#F2F0E9", "#3EE0FF"
src, out = sys.argv[1:3]
LINE = int(sys.argv[3]) if len(sys.argv) > 3 else 13  # width of the cut part lines
im = np.asarray(Image.open(src).convert("RGBA")).astype(float) / 255
al = im[..., 3] > .5
r, g, b = im[..., 0], im[..., 1], im[..., 2]
body, glow = al & (g > .5), al & (b > .5) & (g <= .5)
void = al & (r <= .5) & ~body & ~glow  # shadow behind a vent: always ink
dark = al & ~body & ~glow & ~void


def disk(n):
    y, x = np.ogrid[-n:n + 1, -n:n + 1]
    return x * x + y * y <= n * n


def clean(m, lo):
    """Drop specks and pinholes smaller than lo pixels."""
    for v in (True, False):
        lab, n = nd.label(m == v)
        sz = nd.sum(m == v, lab, range(1, n + 1))
        for i, s in enumerate(sz):
            if s < lo:
                m[lab == i + 1] = not v
    return m


ys, xs = np.where(al)
P = 90
x0, y0, w, h = xs.min() - P, ys.min() - P, np.ptp(xs) + 2 * P, np.ptp(ys) + 2 * P


def path(m, fill):
    d = ""
    f = lambda p: "%.1f %.1f" % (p.x - x0, p.y - y0)
    for c in potrace.Bitmap(~m).trace(turdsize=60, alphamax=1.0, opttolerance=.6):
        d += "M" + f(c.start_point)
        for s in c.segments:
            d += ("L%s L%s" % (f(s.c), f(s.end_point)) if s.is_corner else "C%s %s %s" % (f(s.c1), f(s.c2), f(s.end_point)))
        d += "Z"
    return '<path fill="%s" fill-rule="evenodd" d="%s"/>' % (fill, d)


def save(kind, *paths):
    open("%s-%s.svg" % (out, kind), "w").write(
        '<svg xmlns="http://www.w3.org/2000/svg" data-origin="%d %d" viewBox="0 0 %d %d">%s</svg>\n' % (x0, y0, w, h, "".join(paths)))


solid = clean(nd.binary_closing(np.pad(al, 20), disk(max(7, LINE - 4)))[20:-20, 20:-20], 2500)
save("solid", path(solid, BONE))
gap = LINE
near = lambda m, n=gap: nd.binary_dilation(m, disk(n))
# Small dark fittings (screws, clips) stay as holes; big dark parts become
# bone, held off the body by an ink line.
opened = nd.binary_propagation(nd.binary_opening(dark, disk(16)), mask=dark)
dk = opened & ~near(body) & ~near(glow, LINE)
gl = clean(glow & ~near(body, round(LINE * .4)), 700)
bd = clean(nd.binary_opening(body & ~near(gl, round(LINE * .6)), disk(3)), 900)
dk = clean(nd.binary_opening(dk, disk(5)), 900)
save("cut", path(bd | dk, BONE), path(gl, CYAN))
print("OK", out)
