#!/usr/bin/env python3
"""Cut the charge and fire film from fire_passes.py's light passes.

    python3 fire_film.py PASSES OUT.mp4 [--sheet SHEET.jpg]

The storyboard: pitch dark; the barrel's bars, the stock's bar and the
magazine charge together; HEAVY PHOTON blinks on letter by letter; every other
light joins and the whole gun swells; the back light comes up and holds; the
shot; dark. All the timing is in the block below, in seconds.
"""
import math
import os
import subprocess
import sys
import wave
from multiprocessing import Pool

import cv2
import numpy as np

FPS, END = 30, 15.0
CHARGE, BAR, STOCK, CELL = .8, .34, .20, .38     # first bar; gaps between barrel bars, stock steps, magazine cells
HEAVY, PHOTON, LETTER = 3.75, 4.55, .13          # first letter of each word; gap between letters
ALL, SURGE, BACK, BACKUP = 5.65, 5.95, 6.25, 1.0  # other lights on; peak of the swell; back light starts, and its rise
FIRE = 13.6
SQUEEZE = [0, 0, 1, 1, 2, 3, 3, 3, 3]                 # trigger position in the last frames before the shot
STEPS = [None, 0, 1, 2, 3, 4, 5]                 # recoil position in each frame from the shot
GUN = [1.5, 1.0, .34, .10, .02]                  # what is left in the gun's lights, frame by frame
FLASH = [1, .92, .55, .33, .20, .12, .07, .04, .022, .011, .005]
EXPO, FLASHGAIN = 1.0, 5.0

ON = {}
for i in range(8):
    ON["barrel%d" % i] = CHARGE + i * BAR
for i in range(10):
    ON["stock%d" % i] = CHARGE + .12 + i * STOCK
for i in range(4):
    ON["tick%d" % i] = CHARGE + .12 + 10 * STOCK + .08 + i * .11
for i in range(7):
    ON["mag%d" % i] = CHARGE + .06 + i * CELL
for i in range(5):
    ON["H%d" % i] = HEAVY + i * LETTER
for i in range(6):
    ON["P%d" % i] = PHOTON + i * LETTER
for k in ("strips", "ember", "nozzle"):
    ON[k] = ALL
ss = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x)))


def surge(t):
    """The swell when every light is on, then a slow breath through the hold."""
    if t < ALL:
        return 1.0
    s = 1 + 1.15 * (ss((t - ALL) / (SURGE - ALL)) if t < SURGE else math.exp(-((t - SURGE) / .30) ** 1.5))
    return s + .035 * math.sin((t - BACK) * 2.6) * ss((t - BACK) / 1.5)


def level(k, t):
    if k == "back":
        return 1.0 * ss((t - BACK) / BACKUP) * (surge(t) if t > BACK + BACKUP else 1)
    u = t - ON[k]
    if u < 0:
        return 0
    if k[0] in "HP":                              # a sign striking: on, off, half, off, on
        for end, v in ((.067, 1.5), (.134, 0), (.20, .7), (.267, .06)):
            if u < end - 1e-6:
                return v
        return (1 + .5 * math.exp(-(u - .267) / .10)) * surge(t)
    if k in ("strips", "ember", "nozzle"):
        return ss(u / .16) * surge(t)
    # Charging: each one lands bright, then holds a little low, and lifts with every bar after it.
    n = sum(1 for i in range(8) if ON["barrel%d" % i] <= t)
    late = t - max(ON["barrel%d" % i] for i in range(8) if ON["barrel%d" % i] <= t) if n else 9
    return (ss(u / .06) * (.62 + .038 * n) + 1.1 * math.exp(-u / .11) + .16 * math.exp(-late / .10)) * surge(t)


def tone(c):
    """Khronos PBR Neutral, the view the stills use, then sRGB."""
    c = c * 2 ** .1
    x = c.min(2)
    c = c - np.where(x < .08, x - 6.25 * x * x, .04)[..., None]
    p = c.max(2)
    d = 1 - .76
    q = 1 - d * d / np.maximum(p + d - .76, 1e-6)
    hot = p >= .76
    c = np.where(hot[..., None], c * (q / np.maximum(p, 1e-6))[..., None], c)
    g = (1 - 1 / (.15 * (p - q) + 1))[..., None]
    c = np.where(hot[..., None], c * (1 - g) + q[..., None] * g, c)
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055).astype(np.float32)


def paint_shot(f, w, h):
    """Flare, bolt and sparks, in linear light. The muzzle is at the claws."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    k = w / 1920
    kick = [0, -15, -36, -30, -20, -11, -5][f] if f < 7 else 0
    mx, my = (1732 + kick) * k, 353 * k
    dx, dy = x - mx, y - my
    e = FLASH[f] if f < len(FLASH) else 0
    r2 = dx * dx + dy * dy
    a = 6 * e * np.exp(-r2 / (2 * (25 * k * (1 + .06 * f) * (1 if f < 3 else .8)) ** 2)) + .55 * e * np.exp(-np.sqrt(r2) / (75 * k))
    a += 3.2 * e ** 1.5 * np.exp(-np.abs(dy) / (3.2 * k)) * np.exp(-np.abs(dx) / (330 * k))      # the lens streak
    ang = np.arctan2(dy, dx)
    if f < 3:                                     # the star at the claws
        a += 9 * e * np.maximum(0, np.cos(ang * 3 + .5)) ** 18 * np.exp(-np.sqrt(r2) / (58 * k))
    th = [11, 13, 6, 2.6, 1.0][f] if f < 5 else 0
    out = a[..., None] * np.array([.30, .72, 1.0], np.float32)
    if th:
        ahead = 1 / (1 + np.exp(-np.clip(dx / (5 * k), -40, 40)))
        s = [1, 1, .5, .22, .07][f]
        out += (s * ahead * np.exp(-(dy / (th * k)) ** 2))[..., None] * np.array([7, 9, 10], np.float32)
        out += (s * ahead * np.exp(-np.abs(dy) / (th * 3.2 * k)))[..., None] * np.array([.1, 1.0, 2.4], np.float32)
    rng = np.random.default_rng(7)
    sp = np.zeros((h, w, 3), np.float32)
    for _ in range(26):
        v, an, life = rng.uniform(14, 52), rng.normal(0, .55), rng.uniform(4, 11)
        warm = rng.random() < .3
        if f >= life:
            continue
        pos = lambda q: (int((mx + math.cos(an) * v * k * q) * 16), int((my + math.sin(an) * v * k * q + 1.1 * k * q * q) * 16))
        c = np.array([3.4, 1.1, .25] if warm else [1.0, 2.6, 4.0]) * (1 - f / life) ** 1.4
        cv2.line(sp, pos(f), pos(f + .6), c.tolist(), max(1, round(2 * k)), cv2.LINE_AA, 4)
    return out + sp


def frame(n):
    t = n / FPS
    f = n - round(FIRE * FPS)
    any_ = next(iter(P.values()))
    h, w = any_.shape[:2]
    if f < 0 or f == 0:
        im = np.zeros((h, w, 3), np.float32)
        # The trigger comes back while everything holds, and is still back at the shot.
        q = f + len(SQUEEZE)
        for k in LIT:
            v = level(k, t) * (GUN[0] if f == 0 else 1)
            if v > 1e-3:
                im += P[k].astype(np.float32) * v
        if q >= 0:
            # Only its guard is replaced, matched to the light already there: all
            # lights rendered at once come out a shade off the same lights added up.
            y, x = np.mgrid[0:1080:h * 1j, 0:1920:w * 1j].astype(np.float32)
            m = (np.clip((95 - np.abs(x - 1048)) / 18, 0, 1) * np.clip((62 - np.abs(y - 572)) / 18, 0, 1))[..., None]
            soft = lambda c: cv2.GaussianBlur(c, (0, 0), w * .02) + 1e-4
            k = np.clip(soft(im) / soft(P["trigrest"].astype(np.float32)), .2, 4)
            im = im * (1 - m) + P["trig%d" % SQUEEZE[min(q, len(SQUEEZE) - 1)]].astype(np.float32) * k * m
        glow = surge(t) if f < 0 else 1.6
    else:
        im, glow = np.zeros((h, w, 3), np.float32), 1.0
        if f < len(GUN):
            im += P["kgun%d" % STEPS[f]].astype(np.float32) * GUN[f]
    im *= EXPO
    if 0 <= f < len(FLASH):
        im += P["kflash%d" % STEPS[f] if f and f < len(STEPS) else "flash"].astype(np.float32) * FLASH[f] * FLASHGAIN
    if 0 <= f < 12:
        im += paint_shot(f, w, h)
        a = 9 * w / 1920 * math.exp(-f / 2.2)
        im = cv2.warpAffine(im, np.float32([[1, 0, -a * math.cos(f * 2.4)], [0, 1, a * .6 * math.sin(f * 2.9 + .6)]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
    c = tone(im)
    lin = c ** 2.2
    # Glow, as bloom.py does it for the stills; the big blurs run small.
    m, sat = c.max(2), c.max(2) - c.min(2)
    src = lin * np.clip((m - .62) * 3, 0, 1)[..., None] * np.clip(sat * 2.2, .10, 1)[..., None] * min(glow, 2.2)
    g = .35 * cv2.GaussianBlur(src, (0, 0), w * .003)
    s4 = cv2.resize(src, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    g += cv2.resize(sum(k * cv2.GaussianBlur(s4, (0, 0), w / 4 * s) for s, k in ((.011, .32), (.04, .30))), (w, h), interpolation=cv2.INTER_LINEAR)
    o = (1 - (1 - lin) * (1 - np.clip(g, 0, 1))) ** (1 / 2.2)
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
    o = o * (1 - .28 * np.clip(x * x * .7 + y * y * .5, 0, 1))[..., None]
    # A grain of dither, or the dark blues band.
    o = o * 255 + (np.random.default_rng(n).random((h, w, 1)) - .5) * np.minimum(1, o.max(2, keepdims=True) * 60) * 1.6
    return np.clip(o, 0, 255).round().astype(np.uint8)


# ---- sound -------------------------------------------------------------------

def sound(path):
    sr = 48000
    n = int(END * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(3)
    env = lambda t0, a, d: np.where(t < t0, 0, np.minimum((t - t0) / a, 1) * np.exp(-np.maximum(t - t0 - a, 0) / d))

    def band(x, lo, hi):
        F = np.fft.rfft(x)
        q = np.fft.rfftfreq(len(x), 1 / sr)
        return np.fft.irfft(F * (1 / (1 + (lo / np.maximum(q, 1)) ** 4)) * (1 / (1 + (q / hi) ** 4)), len(x))
    noise = band(rng.standard_normal(n), 30, 16000)
    sine = lambda f: np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, (n,))) / sr)
    prog = np.clip((t - CHARGE) / (8 * BAR), 0, 1)
    alive = (t < FIRE) * np.clip((t - CHARGE) / .5, 0, 1)
    sw = np.array([surge(v) for v in t[::480]]).repeat(480)[:n]
    # The hum climbs as it charges, then sits, and swells with the lights.
    f0 = 41 + 41 * prog ** 1.4
    hum = sum(a * sine(f0 * k * d) for k, a, d in ((1, .5, 1), (2, .30, 1.003), (3, .16, .998), (4, .10, 1.004), (6, .05, .997)))
    out = hum * alive * (.10 + .16 * prog) * sw ** 1.1
    out += sine(180 + 900 * prog ** 2) * alive * np.where(prog < 1, prog, np.exp(-(t - CHARGE - 8 * BAR) / .35)) * .05
    out += band(noise, 300, 2600) * alive * .05 * prog * sw
    for i in range(8):
        t0 = ON["barrel%d" % i]
        out += sine(310 * 2 ** (i * 2 / 12)) * env(t0, .004, .10) * .13 + band(noise, 90, 500) * env(t0, .002, .04) * .5
    for i in range(10):
        out += sine(1250 + 90 * i) * env(ON["stock%d" % i], .002, .025) * .035
    for i in range(7):
        out += sine(150 + 14 * i) * env(ON["mag%d" % i], .003, .07) * .10
    # Letters strike like a neon sign.
    buzz = np.sign(sine(120.0)) * .5 + noise * .35
    buzz = band(buzz, 500, 5200)
    for k in [k for k in ON if k[0] in "HP"]:
        t0 = ON[k]
        g = ((t >= t0) & (t < t0 + .067)) * 1.0 + ((t >= t0 + .134) & (t < t0 + .20)) * .5 + (t >= t0 + .267) * np.exp(-np.maximum(t - t0 - .267, 0) / .07)
        out += buzz * g * .34 + sine(2100.0 if k[0] == "H" else 2700.0) * env(t0 + .267, .001, .035) * .05
    out += (sine(55.0) * .30 + sine(82.4) * .2 + sine(164.8) * .10 + band(noise, 200, 1500) * .10) * np.where(t < ALL, 0, ss_arr((t - ALL) / .28) * np.exp(-np.maximum(t - SURGE, 0) / .45))
    out += (sine(110.0) + sine(164.8) * .7 + sine(220.6) * .4) * .035 * ss_arr((t - BACK) / BACKUP) * (t < FIRE)
    # The trigger's click, then the shot.
    c0 = FIRE - 4 / FPS
    out += (band(noise, 1500, 9000) * env(c0, .001, .010) + sine(1900.0) * env(c0, .001, .014) * .5) * .45
    u = np.maximum(t - FIRE, 0)
    on = t >= FIRE
    zap = np.sin(2 * np.pi * (70 * u + (2300 - 70) * .055 * (1 - np.exp(-u / .055))))
    out = out + on * (zap * np.exp(-u / .13) * .55 + np.sin(2 * np.pi * (38 * u + 90 * .05 * (1 - np.exp(-u / .05)))) * np.exp(-u / .28) * .85 + band(noise, 150, 9000) * np.exp(-u / .045) * .8 + band(noise, 60, 700) * np.exp(-u / .30) * .5)
    # A room, in stereo.
    ch = []
    for s in (0, 1):
        m = int(1.5 * sr)
        ir = band(np.random.default_rng(20 + s).standard_normal(m), 150, 5000) * np.exp(-np.arange(m) / sr / .28)
        ir /= np.sqrt((ir ** 2).sum())
        N = n + m
        ch.append(out + .22 * np.fft.irfft(np.fft.rfft(out, N) * np.fft.rfft(ir, N), N)[:n])
    x = np.stack(ch, 1) * np.minimum(1, (END - t) / .25)[:, None]
    x = np.tanh(x * 1.15) * .92
    with wave.open(path, "wb") as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(sr)
        f.writeframes((x * 32767).astype("<i2").tobytes())


ss_arr = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1))
SHOTS = [("Dark", .2), ("Charging", CHARGE + 3.3 * BAR), ("Charged", HEAVY - .1), ("HEAVY blinks on", HEAVY + 2.9 * LETTER), ("PHOTON blinks on", PHOTON + 3.5 * LETTER), ("Everything on, swell", SURGE),
         ("Back light up, hold", FIRE - .6), ("Trigger pulled", FIRE - .99 / FPS), ("Fire", FIRE + 1.01 / FPS), ("Dying", FIRE + 4.01 / FPS), ("Dark", END - .2)]

if __name__ == "__main__":
    d, out = sys.argv[1], sys.argv[2]
    P = {f[:-4]: (lambda q: q[:q.shape[0] // 2 * 2, :q.shape[1] // 2 * 2])(np.load(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".npy")}
    LIT = list(ON) + ["back"]
    miss = [k for k in LIT + ["flash"] + ["kflash%d" % i for i in range(6)] + ["kgun%d" % i for i in range(4)] + ["trig%d" % i for i in range(4)] + ["trigrest"] if k not in P]
    assert not miss, miss
    h, w = P["back"].shape[:2]
    # The stock's bar was rendered in ten stretches; even out the faint seams
    # between them against the pass that has it whole.
    box = np.s_[int(h * .294):int(h * .318), int(w * .145):int(w * .293)]
    whole, parts = P["trigrest"][box].astype(np.float32), sum(P["stock%d" % i][box].astype(np.float32) for i in range(10)) * .924
    fix = np.where(parts.max(2, keepdims=True) > .15, np.clip(whole / np.maximum(parts, 1e-3), .4, 2.5), 1)
    for i in range(10):
        q = P["stock%d" % i].copy()
        q[box] = q[box] * fix
        P["stock%d" % i] = q
    if "--sheet" in sys.argv:
        with Pool(4) as pool:
            fr = pool.map(frame, [int(t * FPS) for _, t in SHOTS])
        cells = []
        for i, ((name, t), im) in enumerate(zip(SHOTS, fr)):
            c = cv2.copyMakeBorder(cv2.resize(im[..., ::-1], (800, 450), interpolation=cv2.INTER_AREA), 0, 44, 5, 5, cv2.BORDER_CONSTANT, value=(24, 20, 18))
            cv2.putText(c, "%d. %s  %.1fs" % (i + 1, name, t), (14, 482), cv2.FONT_HERSHEY_SIMPLEX, .75, (233, 240, 242), 1, cv2.LINE_AA)
            cells.append(c)
        if len(cells) % 2:
            cells.append(np.zeros_like(cells[0]))
        cv2.imwrite(sys.argv[sys.argv.index("--sheet") + 1], np.vstack([np.hstack(cells[i:i + 2]) for i in range(0, len(cells), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    if out != "-":
        sound(out + ".wav")
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (w, h), "-r", str(FPS), "-i", "-", "-i", out + ".wav",
                               "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for im in pool.imap(frame, range(round(END * FPS)), chunksize=4):
                ff.stdin.write(im.tobytes())
        ff.stdin.close()
        ff.wait()
        os.remove(out + ".wav")
        print("OK", out)
