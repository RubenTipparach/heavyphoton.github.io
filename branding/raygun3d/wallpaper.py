#!/usr/bin/env python3
"""Floral damask wallpaper for the wall render, drawn from scratch.

One tile that repeats both ways: a peony with leaves and buds in a frame of
curling stems, and the same again half a tile over and down. White is the
raised flock, grey levels are the veins and petal lines cut in it.

    python3 wallpaper.py OUT.png
"""
import sys

import cv2
import numpy as np

W, H, SS = 1200, 1680, 2


def bez(p, n=60):
    """A smooth curve through control points (de Casteljau)."""
    t = np.linspace(0, 1, n)[:, None]
    q = [np.repeat(np.array([v], float), n, 0) for v in p]
    while len(q) > 1:
        q = [a * (1 - t) + b * t for a, b in zip(q, q[1:])]
    return q[0]


class Tile:
    def __init__(self):
        self.im = np.zeros((H * SS, W * SS), np.uint8)

    def fill(self, pts, v=255):
        """Mirrored in the motif's axis, at both places, wrapped at the edges."""
        for m in (1, -1):
            for ox, oy in ((0, 0), (W / 2, H / 2)):
                for wx in (-W, 0, W):
                    for wy in (-H, 0, H):
                        q = np.stack([pts[:, 0] * m + W / 2 + ox + wx, pts[:, 1] + H / 2 + oy + wy], 1)
                        if q[:, 0].max() < 0 or q[:, 1].max() < 0 or q[:, 0].min() > W or q[:, 1].min() > H:
                            continue
                        cv2.fillPoly(self.im, [np.round(q * SS * 16).astype(np.int32)], v, cv2.LINE_AA, 4)

    def stem(self, p, w0, w1, v=255):
        c = bez(p)
        d = np.gradient(c, axis=0)
        n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        w = np.linspace(w0, w1, len(c))[:, None] / 2
        self.fill(np.vstack([c + n * w, (c - n * w)[::-1]]), v)
        for e, r in ((c[0], w0 / 2), (c[-1], w1 / 2)):
            self.dot(e, r, v)

    def dot(self, c, r, v=255):
        a = np.linspace(0, 2 * np.pi, 40)
        self.fill(np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1), v)

    def leaf(self, p, w, lobes=5, veins=True):
        """An acanthus leaf along a curve: scalloped edge, cut veins."""
        c = bez(p, 160)
        d = np.gradient(c, axis=0)
        d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        n = np.stack([-d[:, 1], d[:, 0]], 1)
        t = np.linspace(0, 1, len(c))
        env = np.sin(np.pi * t ** .72) ** .8 * (1 - .15 * t)
        r = (w / 2 * env * (.74 + .26 * np.abs(np.sin(np.pi * lobes * t ** .9)) ** .7))[:, None]
        back = d * r * .35
        self.fill(np.vstack([c + n * r - back * 0, (c - n * r)[::-1]]))
        if veins:
            self.stem(p, 5, 1.5, 70)
            for k in range(1, lobes):
                i = int((k / lobes) ** 1.1 * 150)
                for s in (1, -1):
                    e = c[i] + (n[i] * s * .72 + d[i] * .62) * r[i]
                    self.stem([c[i], (c[i] + e) / 2 + d[i] * 3, e], 3.6, 1.2, 70)

    def petals(self, c, r, n, w, turn=0.0, cut=70, squash=1.0):
        """A ring of heart shaped petals with a dark line round each."""
        for i in range(n):
            a = turn + 2 * np.pi * i / n
            t = np.linspace(-1, 1, 60)
            rr = r * (1 - .10 * np.cos(np.pi * t * 2) - .30 * np.abs(t) ** 3.2)
            aa = a + t * w
            p = np.stack([np.cos(aa) * rr, np.sin(aa) * rr * squash], 1)
            p = np.vstack([p, [[0, 0]]]) + c
            m = p.mean(0)
            self.fill(m + (p - m) * 1.07, cut)
            self.fill(p)
            for s in (-.4, 0, .4):
                b = a + s * w
                u = np.array([np.cos(b), np.sin(b) * squash])
                self.stem([c + u * r * .55, c + u * r * .84], 3.2, 1.0, cut)


def draw():
    t = Tile()
    # The frame: two long stems that meet above and below, making the ogee.
    t.stem([(0, -770), (70, -560), (420, -470), (300, -120), (560, 60), (300, 420), (60, 520), (0, 660)], 13, 13)
    t.stem([(300, -395), (420, -470), (520, -360), (450, -290), (400, -350)], 10, 5)
    t.stem([(330, 330), (470, 350), (500, 230), (420, 190), (395, 255)], 10, 5)
    for p, w in ((((286, -400), (180, -470), (120, -400), (60, -430)), 92), (((335, -190), (460, -210), (500, -130), (575, -170)), 92),
                 (((375, 60), (300, 40), (262, 110), (205, 95)), 84), (((345, 300), (240, 330), (210, 420), (130, 400)), 92),
                 (((205, 470), (300, 500), (330, 590), (420, 590)), 100), (((130, -600), (240, -640), (300, -560), (390, -610)), 92)):
        t.leaf(p, w)
    for x, y, r in ((400, -350, 15), (395, 255, 15), (470, 20, 12), (505, 60, 9), (120, 590, 12), (75, -655, 10)):
        t.dot((x, y), r)
    # The plant inside it: a stalk, big leaves, side buds, then the peony.
    t.stem([(0, 470), (0, 0)], 15, 15)
    t.leaf([(0, 400), (90, 330), (210, 330), (225, 190)], 128, 6)
    t.leaf([(0, 270), (110, 230), (150, 130), (270, 60)][:4], 96, 5)
    t.leaf([(0, -130), (100, -190), (150, -270), (110, -375)], 104, 6)
    t.leaf([(0, -200), (6, -260), (6, -340), (0, -440)], 96, 5)
    t.stem([(0, 330), (60, 420), (150, 470), (118, 545)], 9, 7)
    t.petals(np.array([110., 560.]), 46, 5, .60, .3)
    t.dot((110, 560), 13, 70)
    t.dot((110, 560), 8)
    # A small blossom on two leaves in the head of the frame.
    t.leaf([(8, -548), (60, -540), (100, -570), (128, -520)], 58, 4)
    t.petals(np.array([0., -598.]), 62, 5, .60, -np.pi / 2)
    t.dot((0, -598), 16, 70)
    t.dot((0, -598), 10)
    c = np.array([0., -40.])
    t.petals(c, 196, 8, .43, np.pi / 8)
    t.petals(c, 150, 8, .43, 0)
    t.petals(c, 106, 6, .56, np.pi / 2)
    t.petals(c, 64, 5, .66, np.pi / 2)
    t.dot(c, 24, 70)
    t.dot(c, 17)
    for i in range(8):
        a = i * np.pi / 4
        t.dot(c + 11 * np.array([np.cos(a), np.sin(a)]), 2.6, 70)
    return cv2.resize(t.im, (W, H), interpolation=cv2.INTER_AREA)


if __name__ == "__main__":
    cv2.imwrite(sys.argv[1], draw())
