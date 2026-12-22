#!/usr/bin/env python3
"""Trial lettering on the Nightwatch logo cut: HEAVY cut out of the slab
barrel, PHOTON cut out of the photon tube, in the v2 finals' alphabet.

    python3 lettering.py NIGHTWATCH-cut.svg OUT.svg"""
import contextlib
import importlib.util
import io
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SPAN, TX, TZ = 9.6, 1.55, -.75      # nightwatch's camera in logo_guns.py
PPU = 3200 / (SPAN * 1.06)


def v2():
    """genlogos.py rewrites its files on import, so load a private copy."""
    tmp = tempfile.mkdtemp()
    shutil.copy(os.path.join(HERE, "..", "genlogos.py"), tmp)
    spec = importlib.util.spec_from_file_location("g2", os.path.join(tmp, "genlogos.py"))
    m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    shutil.rmtree(tmp, ignore_errors=True)
    return m


G = v2()
HGT = 80  # cap height of the v2 alphabet
src, out = sys.argv[1:3]
s = open(src).read()
ox, oy = map(float, re.search(r'data-origin="(\S+) (\S+)"', s).groups())
X = lambda x: 1600 + (x - TX) * PPU - ox
Y = lambda z: 1000 - (z - TZ) * PPU - oy


def fit(word, x0, x1, z0, z1, space, k=1.0):
    """Letters k times as wide as drawn, spread evenly over x0..x1."""
    sy = (Y(z0) - Y(z1)) / HGT
    sx = sy * k
    w = sum(G.GLYPHS2[c]["w"] for c in word)
    gap = ((X(x1) - X(x0)) / sx - w) / (len(word) - 1) if space is None else space
    total = (w + gap * (len(word) - 1)) * sx
    x = (X(x0) + X(x1) - total) / 2
    return '<g fill="%s" transform="translate(%.1f %.1f) scale(%.4f %.4f)">%s</g>' % (G.INK, x, Y(z1), sx, sy, G.wordmark2_grouped(word, gap, prefix=word.lower()))


art = fit("HEAVY", 1.0, 4.76, .70, 1.46, None, 1.12) + fit("PHOTON", 1.5, 4.42, .04, .34, None, 1.55)
open(out, "w").write(s.replace("</svg>", art + "</svg>"))
