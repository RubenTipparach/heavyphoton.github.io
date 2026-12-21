#!/usr/bin/env python3
"""Raygun v3: three new gun designs for the Heavy Photon logo, for review.

    python3 genlogos_v3.py        # writes raygun-v3/*.svg

Each design comes in the two final lockups' layouts, so only the gun changes:
the wide branded cut (HEAVY across the gun, PHOTON in relief on the beam) and
the compact cut (HEAVY across the gun, PHOTON small underneath). Lettering,
palette and the per-object group structure are the v2 finals', borrowed from
genlogos.py.

  A atomic       1950s pulp raygun, cut chamfered: a reactor ring at the back,
                 swept dorsal fin, coil rings, a flared emitter bell.
  B massdriver   An industrial cannon: capacitor tank with glowing windows
                 and heat-sink fins, barrel collars, a muzzle brake, a stock
                 and a fore grip.
  C blade        A faceted wedge: swept fins, a cyan crystal and energy line,
                 a needle emitter.

Gun coordinates follow v2: the beam axis is y107, and the body is solid bone
over x36..272, y88..120 (where HEAVY is stamped) and x36..150, y130..144
(where the compact's small PHOTON sits).

Nothing here touches the v2 finals. genlogos.py regenerates the v2 files when
it is imported, so its alphabet is loaded from a private copy instead.
"""
import importlib.util
import os
import shutil
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "raygun-v3")


def _v2():
    tmp = tempfile.mkdtemp()
    shutil.copy(os.path.join(HERE, "genlogos.py"), tmp)
    spec = importlib.util.spec_from_file_location("genlogos_copy", os.path.join(tmp, "genlogos.py"))
    mod = importlib.util.module_from_spec(spec)
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)      # writes its own files into tmp only
    shutil.rmtree(tmp, ignore_errors=True)
    return mod


V2 = _v2()
INK, BONE, CYAN = V2.INK, V2.BONE, V2.CYAN
wordmark2_grouped = V2.wordmark2_grouped


def poly(*pts):
    return '<polygon points="%s"/>' % " ".join("%g,%g" % p for p in pts)


def crect(x0, y0, x1, y1, c=0):
    """A rectangle with chamfered corners, as a point list."""
    if not c:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c),
            (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def octagon(cx, cy, r):
    c = r * 0.414
    return [(cx - c, cy - r), (cx + c, cy - r), (cx + r, cy - c), (cx + r, cy + c),
            (cx + c, cy + r), (cx - c, cy + r), (cx - r, cy + c), (cx - r, cy - c)]


def holed(outer, *holes):
    """An evenodd path: an outer outline with holes cut out of it."""
    d = ""
    for ring in (outer,) + holes:
        d += "M" + " L".join("%g,%g" % p for p in ring) + " Z "
    return '<path fill-rule="evenodd" d="%s"/>' % d.strip()


# Each design: named bone shapes (one <g id> each, like the v2 finals), cyan
# details keyed to the shape they belong to, the muzzle tip x, and its bbox.

ATOMIC = {
    "title": "A  Atomic",
    "shapes": [
        ("reactor", holed(octagon(-10, 110, 54), octagon(-10, 110, 34))),
        ("fin", poly((62, 76), (128, 76), (72, 22), (44, 22))),
        ("sight", poly(*crect(176, 58, 220, 76, 6))),
        ("body", poly(*crect(16, 70, 280, 154, 12))),
        ("grip", poly((64, 150), (124, 150), (108, 224), (52, 224), (44, 212))),
        ("trigger", poly((126, 150), (136, 150), (134, 172), (128, 174))),
        ("barrel", poly(*crect(276, 94, 336, 122))),
        ("coil-1", poly(*crect(282, 66, 294, 150, 4))),
        ("coil-2", poly(*crect(300, 72, 312, 144, 4))),
        ("coil-3", poly(*crect(318, 78, 330, 138, 4))),
        ("bell", poly((334, 94), (362, 68), (372, 68), (372, 148), (362, 148), (334, 122))),
    ],
    "accents": {
        "reactor": poly(*octagon(-10, 110, 24)),
        "barrel": (poly(*crect(294, 98, 300, 118)) + poly(*crect(312, 98, 318, 118))),
        "bell": poly((365, 78), (369, 78), (369, 138), (365, 138)) + poly((372, 100), (394, 108), (372, 116)),
    },
    "tip": 394,
    "bbox": (-64, 22, 394, 224),
}

MASSDRIVER = {
    "title": "B  Mass Driver",
    "shapes": [
        ("stock", holed([(-34, 84), (30, 84), (30, 142), (-22, 142), (-34, 130)],
                        [(-20, 96), (14, 96), (14, 130), (-10, 130), (-20, 120)])),
        ("heatsinks", "".join(poly(*crect(80 + i * 26, 24, 92 + i * 26, 44)) for i in range(6))),
        ("capacitor", poly(*crect(60, 38, 238, 76, 12))),
        ("body", poly(*crect(24, 68, 282, 154, 10))),
        ("grip", poly((60, 150), (120, 150), (104, 226), (48, 226), (40, 214))),
        ("trigger", poly((124, 150), (134, 150), (132, 170), (126, 172))),
        ("foregrip", poly((214, 150), (246, 150), (242, 200), (218, 200))),
        ("barrel", poly(*crect(278, 90, 352, 126))),
        ("collar-1", poly(*crect(286, 76, 298, 140, 4))),
        ("collar-2", poly(*crect(308, 76, 320, 140, 4))),
        ("collar-3", poly(*crect(330, 76, 342, 140, 4))),
        ("brake", holed(crect(350, 74, 384, 142, 6), crect(358, 84, 376, 94), crect(358, 122, 376, 132))),
    ],
    "accents": {
        "capacitor": "".join(poly(*crect(100 + i * 44, 46, 112 + i * 44, 66, 3)) for i in range(3)),
        "barrel": poly(*crect(298, 102, 308, 114)) + poly(*crect(320, 102, 330, 114)),
        "brake": poly(*crect(384, 98, 394, 116)),
    },
    "tip": 394,
    "bbox": (-34, 24, 394, 226),
}

BLADE = {
    "title": "C  Photon Blade",
    "shapes": [
        ("vane-1", poly(*crect(-14, 90, -4, 128, 3))),
        ("vane-2", poly(*crect(0, 82, 10, 136, 3))),
        ("fin", poly((84, 66), (156, 57), (74, 16), (54, 16))),
        ("ventral-fin", poly((228, 146), (286, 128), (268, 172), (250, 172))),
        ("body", poly((16, 84), (40, 68), (160, 54), (300, 82), (356, 100), (356, 114),
                      (300, 126), (212, 154), (28, 154), (16, 142))),
        ("grip", poly((60, 150), (118, 150), (100, 226), (44, 226), (38, 214))),
        ("trigger", poly((122, 150), (132, 150), (130, 170), (124, 172))),
    ],
    "accents": {
        "body": (poly((108, 72), (124, 61), (140, 72), (124, 83))
                 + poly((216, 148), (298, 122), (300, 127), (218, 153))),
        "emitter": poly((356, 99), (398, 107), (356, 115)),
    },
    "tip": 398,
    "bbox": (-14, 16, 398, 226),
}

DESIGNS = {"atomic": ATOMIC, "massdriver": MASSDRIVER, "blade": BLADE}


def gun_groups(d, fill=BONE, accent=CYAN):
    out = []
    names = [n for n, _ in d["shapes"]]
    for name, el in d["shapes"]:
        acc = d["accents"].get(name, "")
        out.append('<g id="%s"><g fill="%s">%s</g>%s</g>'
                   % (name, fill, el, '<g fill="%s">%s</g>' % (accent, acc) if acc else ""))
    for name, acc in d["accents"].items():
        if name not in names:
            out.append('<g id="%s" fill="%s">%s</g>' % (name, accent, acc))
    return "".join(out)


def heavy_stamp():
    heavy = wordmark2_grouped("HEAVY", 8, prefix="heavy")
    return ('<g id="word-heavy" fill="%s" transform="translate(36 88) scale(0.702 0.4)">%s</g>'
            % (INK, heavy))


def svg(name, w, h, body):
    os.makedirs(OUT, exist_ok=True)
    doc = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
           '<rect width="%d" height="%d" fill="%s"/>%s</svg>' % (w, h, w, h, w, h, INK, body))
    with open(os.path.join(OUT, name), "w") as f:
        f.write(doc)
    print("wrote", name)


def branded(key, d):
    """The wide cut: HEAVY across the gun, PHOTON in relief on a fat beam."""
    W, H = 1700, 460
    x0, y0, x1, y1 = d["bbox"]
    s = 700.0 / (x1 - x0)
    tx = 40 - x0 * s
    ty = 228 - 107 * s                     # the beam axis lands mid-beam
    bx = tx + d["tip"] * s - 6
    beam = ("M%g,202 L%g,152 L%d,152 L%d,304 L%g,304 L%g,254 Z"
            % (bx, bx + 100, W, W, bx + 100, bx))
    ws = 1.375
    wtx = bx + 150
    wsp = ((W - 80 - wtx) / ws - 360) / 5
    photon = wordmark2_grouped(
        "PHOTON", wsp, accents={2}, accent_fill=BONE, kern={2: -8, 3: -8}, prefix="photon",
        layers=(("#063C50", (7 / ws, 8 / ws)), ("#B9F4FF", (-3 / ws, -3 / ws)), (INK, (0, 0))))
    body = ('<g id="beam"><path fill="%s" d="%s"/></g>' % (CYAN, beam)
            + '<g id="word-photon" transform="translate(%g 173) scale(%g)">%s</g>' % (wtx, ws, photon)
            + '<g id="gun" transform="translate(%g %g) scale(%g)">%s%s</g>'
            % (tx, ty, s, gun_groups(d), heavy_stamp()))
    svg("raygun-v3-%s-branded.svg" % key, W, H, body)


def compact(key, d):
    """The compact cut: HEAVY across the gun, PHOTON small under HEA."""
    W, H = 700, 460
    x0, y0, x1, y1 = d["bbox"]
    s = min(620.0 / (x1 - x0), 400.0 / (y1 - y0))
    tx = (W - (x1 - x0) * s) / 2 - x0 * s
    ty = (H - (y1 - y0) * s) / 2 - y0 * s
    photon = wordmark2_grouped("PHOTON", 58.3, accents={2}, accent_fill=CYAN, prefix="photon")
    body = ('<g id="gun" transform="translate(%g %g) scale(%g)">%s%s'
            '<g id="word-photon" fill="%s" transform="translate(36 130) scale(0.175)">%s</g></g>'
            % (tx, ty, s, gun_groups(d), heavy_stamp(), INK, photon))
    svg("raygun-v3-%s-compact.svg" % key, W, H, body)


if __name__ == "__main__":
    for key, d in DESIGNS.items():
        branded(key, d)
        compact(key, d)
