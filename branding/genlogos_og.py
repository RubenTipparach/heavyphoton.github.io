#!/usr/bin/env python3
"""The new raygun drawn by the OG logo's rules, for review.

    python3 genlogos_og.py        # writes raygun-og/*.svg

Hard-cut polygons, one solid bone mass, three heat fins, a cyan rail, HEAVY
along the whole gun and PHOTON on the beam: the v2 finals' vocabulary, with
the Nightwatch and Switchblade 3D models' shapes. Each part is one polygon in
GUNS, which raygun3d/og_render.py also extrudes, so the 3D and flat versions
cannot drift apart. The v2 finals are not touched."""
import contextlib
import importlib.util
import io
import os
import shutil
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "raygun-og")
INK, BONE, CYAN = "#0B0E14", "#F2F0E9", "#3EE0FF"

R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
FINS = [("fin-1", R(0, 52, 7, 156)), ("fin-2", R(11, 58, 18, 150)), ("fin-3", R(22, 64, 29, 144))]
GRIP = [("grip", [(46, 146), (104, 146), (85, 206), (28, 206)]), ("butt", [(26, 212), (83, 212), (79, 226), (21, 226)])]
TRIGGER = ("trigger", [(122, 148), (136, 148), (134, 170), (125, 174)])

# bone parts, cyan parts, HEAVY box (x0, x1, top, bottom), beam axis, and the
# beam's start: (x, half height) pairs before it reaches full height
GUNS = {
    "nightwatch": dict(
        bone=FINS + GRIP + [TRIGGER,
            ("body", [(33, 56), (41, 56), (48, 38), (72, 38), (88, 56), (266, 56), (266, 105), (116, 105), (131, 135), (260, 135), (260, 142), (246, 156), (33, 156)]),
            ("collar", R(262, 46, 280, 116)), ("step", R(278, 57, 291, 105)), ("tip", R(289, 69, 302, 93)),
            ("cap", R(247, 110, 263, 130))],
        cyan=[("tube", [(124.5, 110), (243, 110), (243, 130), (134.5, 130)])],
        heavy=(42, 254, 65, 97), axis=81, beam=[(302, 12)], tick=(306, 12, 38), small=(143, 237, 114, 126)),
    "switchblade": dict(
        bone=FINS + GRIP + [TRIGGER,
            ("blade-top", [(33, 48), (244, 48), (316, 98), (316, 101), (126, 101), (114, 113), (114, 119), (126, 131), (290, 131), (290, 134), (232, 156), (33, 156)])],
        cyan=[],
        heavy=(42, 246, 58, 90), axis=116, beam=[(129, 10), (322, 10)], tick=None, small=(137, 239, 110.5, 121.5)),
}


def v2():
    """genlogos.py rewrites its files on import, so load a private copy."""
    tmp = tempfile.mkdtemp()
    shutil.copy(os.path.join(HERE, "genlogos.py"), tmp)
    spec = importlib.util.spec_from_file_location("genlogos_copy", os.path.join(tmp, "genlogos.py"))
    m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    shutil.rmtree(tmp, ignore_errors=True)
    return m


V2 = v2()


def word(text, x0, x1, top, bottom, k, **kw):
    """Letters k times as wide as drawn, spread to fill x0..x1 exactly."""
    sy = (bottom - top) / 80
    sx = sy * k
    gap = ((x1 - x0) / sx - sum(V2.GLYPHS2[c]["w"] for c in text)) / (len(text) - 1)
    return '<g id="word-%s" transform="translate(%.2f %.2f) scale(%.4f %.4f)">%s</g>' % (
        text.lower(), x0, top, sx, sy, V2.wordmark2_grouped(text, gap, prefix=text.lower(), **kw))


def part(name, pts, fill):
    return '<path id="%s" fill="%s" d="M%sZ"/>' % (name, fill, " L".join("%g,%g" % p for p in pts))


def gun(g):
    s = "".join(part(n, p, BONE) for n, p in g["bone"]) + "".join(part(n, p, CYAN) for n, p in g["cyan"])
    x0, x1, t, b = g["heavy"]
    return s + '<g fill="%s">%s</g>' % (INK, word("HEAVY", x0, x1, t, b, 1.54))


def save(name, w, h, body):
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + ".svg"), "w").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %g %g">%s</svg>\n' % (w, h, body))
    print("wrote", name)


HALF, RUN = 39, 44          # beam half height, and how fast it opens


def beam_pts(g, x_end):
    ax, st = g["axis"], g["beam"]
    x = st[-1][0]
    top = [(p, ax - q) for p, q in st] + [(x + RUN, ax - HALF), (x_end, ax - HALF)]
    return top + [(p, 2 * ax - q) for p, q in reversed(top)]


def branded(name, g):
    """Wide lockup: the beam runs off the right edge."""
    x = g["beam"][-1][0] + RUN
    x0, x1 = x + 20, x + 20 + 398
    end = x1 + 36
    ax = g["axis"]
    body = '<g id="beam">%s</g>' % part("beam-shape", beam_pts(g, end), CYAN)
    body += '<g fill="%s">%s</g>' % (INK, word("PHOTON", x0, x1, ax - 28, ax + 28, 1.12, accents={2}, accent_fill=BONE, kern=None))
    top = min(min(p[1] for _, q in g["bone"] for p in q), ax - HALF)
    bot = 226
    save("raygun-og-%s-branded" % name, end, bot - top, '<g transform="translate(0 %g)">%s<g id="gun">%s</g></g>' % (-top, body, gun(g)))


def compact(name, g):
    """Gun only, with a charge at the muzzle."""
    ax = g["axis"]
    if g["tick"]:
        a, hh, ln = g["tick"]
        ch, end = [(a, ax - hh), (a + ln, ax), (a, ax + hh)], a + ln
    else:
        a, end = g["beam"][0][0], 330
        ch = [(a, ax - 10), (252, ax - 10), (end, ax), (252, ax + 10), (a, ax + 10)]
    x0, x1, t, b = g["small"]
    small = '<g fill="%s">%s</g>' % (INK, word("PHOTON", x0, x1, t, b, 1.25, accents={2}, accent_fill=BONE))
    body = part("charge", ch, CYAN) + gun(g) + small
    top = min(p[1] for _, q in g["bone"] for p in q)
    save("raygun-og-%s-compact" % name, end, 226 - top, '<g transform="translate(0 %g)">%s</g>' % (-top, body))


if __name__ == "__main__":
    for n, g in GUNS.items():
        branded(n, g)
        compact(n, g)
