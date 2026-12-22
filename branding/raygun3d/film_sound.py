"""The logo film's soundtrack, cut from recordings in sfx/ (see sfx/CREDITS.md).

Nothing here is a synthesised tone. Every sound is a recording that has been cut,
slowed, filtered and placed on the picture's own timing, and the room is the
recorded echo of a steel tunnel. `mix(PATH, T)` takes fire_film's timing as T.
"""
import os
import subprocess
import wave

import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")
db = lambda v: 10 ** (v / 20)


def load(i):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(DIR, "%d.mp3" % i), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-"], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, "<f4").reshape(-1, 2).astype(np.float64)


def filt(x, lo=None, hi=None, order=2):
    if lo:
        x = sosfilt(butter(order, lo, "high", fs=SR, output="sos"), x, axis=0)
    if hi:
        x = sosfilt(butter(order, hi, "low", fs=SR, output="sos"), x, axis=0)
    return x


def play(x, rate, n):
    """n samples of x read at a rate that may change over time, looping with no seam."""
    f = SR // 2
    loop = x[:-f].copy()
    r = np.linspace(0, 1, f)[:, None]
    loop[:f] = loop[:f] * np.sqrt(r) + x[-f:] * np.sqrt(1 - r)
    p = np.cumsum(np.broadcast_to(rate, (n,))) % (len(loop) - 1)
    i = p.astype(int)
    return loop[i] + (loop[i + 1] - loop[i]) * (p - i)[:, None]


def cut(x, a, d, rate=1.0, lo=None, hi=None, fade=.05, pre=.006):
    """d seconds starting at the hit at a, peak at 1; pre is the run-up kept before it."""
    i = np.arange(int((d + pre) * SR)) * rate + (a - pre * rate) * SR
    i = np.clip(i, 0, len(x) - 2)
    k = i.astype(int)
    y = filt(x[k] + (x[k + 1] - x[k]) * (i - k)[:, None], lo, hi)
    m, q = int(.003 * SR), int(fade * SR)
    y[:m] *= np.linspace(0, 1, m)[:, None]
    y[-q:] *= (np.linspace(1, 0, q) ** 2)[:, None]
    return y / np.abs(y).max()


def rising(p):
    """Envelope points must run forward in time, or np.interp quietly returns nonsense."""
    at = [a for a, _ in p]
    assert at == sorted(at), at
    return at


def mix(path, T):
    ON, FIRE, END = T["ON"], T["FIRE"], T["END"]
    CHARGE, FULL = T["CHARGE"], T["CHARGE"] + 8 * T["BAR"]
    WIND, RELAY = T["WIND"], min(.55, 2.6 * T["BAR"])     # relays are cut short when the bars come fast
    n = int(END * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(11)
    S = {i: load(i) for i in (int(f[:-4]) for f in os.listdir(DIR) if f.endswith(".mp3"))}
    dry, wet = np.zeros((n, 2)), np.zeros((n, 2))
    curve = lambda *p: np.interp(t, rising(p), [b for _, b in p])[:, None]
    level = lambda *p: np.interp(t, rising(p), [db(b) for _, b in p])[:, None]

    def put(y, at, gain, pan=0.0, send=-14, pre=.006):
        i = int((at - pre) * SR)
        y = y[:n - i] * db(gain) * np.array([min(1, 1 - pan), min(1, 1 + pan)])
        dry[i:i + len(y)] += y
        wet[i:i + len(y)] += y * db(send)

    # The air in the room, then the transformer: it winds up with the bars, holds,
    # surges with the lights, and sucks away under the trigger.
    dry[:] += filt(play(S[516566], 1, n), 45, 700) * level((0, -60), (.5, -22), (FIRE - .3, -22), (FIRE - .1, -34), (FIRE, -34), (END, -30))
    spin = np.interp(t, [0, CHARGE, FULL, T["ALL"], T["SURGE"], T["BACK"] + 1], [.34, .34, .74, .74, 1.0, .86])
    hum = play(S[453445], spin, n)
    hum /= np.sqrt((hum ** 2).mean())
    dark, open_ = filt(hum, 38, 230), filt(hum, 90, 1900)
    dark, open_ = dark / dark.std(), open_ / open_.std()
    gate = level((0, -90), (CHARGE - .02, -90), (CHARGE + .25, -14), (FULL, -5), (T["HEAVY"], -7), (T["ALL"], -7), (T["SURGE"], 0), (T["BACK"] + .8, -7),
                 (FIRE - WIND, -7), (FIRE - .32, -3), (FIRE - .13, -26), (FIRE, -26), (FIRE + .02, -90), (END, -90))
    shine = curve((0, 0), (CHARGE, .12), (FULL, .55), (T["ALL"], .5), (T["SURGE"], 1.0), (T["BACK"] + 1, .3), (FIRE - WIND, .3), (FIRE - .3, .8), (END, .8))
    y = (dark * .10 + open_ * .055 * shine) * gate
    dry += y
    wet += y * db(-16)
    arc = filt(play(S[522690], 1, n), 1800, 11000)
    dry += arc / arc.std() * .012 * level((0, -90), (CHARGE, -90), (FULL, -6), (T["HEAVY"] + .2, -16), (T["ALL"], -14), (T["SURGE"], 0), (T["BACK"], -18), (FIRE - WIND + .2, -18), (FIRE - .3, -4), (FIRE - .13, -40), (FIRE, -90), (END, -90))

    # Power on: the big switch, then a heavy relay slams in for every bar, never the same take twice running.
    put(cut(S[131599], .32, 1.3, .80, 35, 7000, .5), CHARGE, -7, 0, -8)
    takes = [3.685, 5.81, 8.915, 11.35, 14.73, 2.04, 16.33, 19.815]
    for i, a in enumerate(takes):
        put(cut(S[870770], a, RELAY, rng.uniform(.66, .76), 45, 5200, min(.3, RELAY * .6)), ON["barrel%d" % i], -11.5 + .55 * i, .25 + .02 * i, -9)
    for i in range(7):
        put(cut(S[870770], [13.02, .215, 5.81, 16.33, 2.04, 11.35, 13.02][i], .22, rng.uniform(1.0, 1.15), 160, 6500, .14), ON["mag%d" % i], -22, .12, -12)
    for i in range(10):
        put(cut(S[202612], [1.0, 4.08, 7.6, 10.2, 13.0, 15.0][i % 6], .09, 1.2, 900, 9000, .05), ON["stock%d" % i], -31 + rng.uniform(-2, 2), -.5, -12)

    # Letters: a real tube striking, cut to the sign's own blinks.
    strikes = [.305, .88, 1.57, 2.53, 3.78, 4.63, 5.37, 7.09, 8.645, 12.625, 17.56]
    for i, k in enumerate(["H%d" % j for j in range(5)] + ["P%d" % j for j in range(6)]):
        y = cut(S[500693], strikes[i], .62, rng.uniform(.92, 1.06), 240, 9500, .3)
        u = np.arange(len(y)) / SR - .006
        g = np.interp(u, [0, .062, .072, .130, .136, .195, .205, .262, .268, .33, .62], [1, 1, .08, .08, .7, .7, .06, .06, 1, .5, 0])
        put(y * g[:, None], ON[k], -12 if i not in (4, 10) else -10, -.08 + .03 * i, -11)
        put(cut(S[870770], [2.04, 16.33, 5.81][i % 3], .12, rng.uniform(1.25, 1.45), 300, 8000, .08), ON[k] + .267, -24, 0, -12)

    # Everything on: the main breaker and a low push of air.
    put(cut(S[139970], 1.39, 1.2, .62, 35, 6000, .7), T["ALL"], -5, 0, -5)
    put(cut(S[870770], 19.815, .9, .5, 30, 2600, .5), T["ALL"] + .015, -7, 0, -6)
    put(cut(S[512389], .055, 2.2, .9, 28, 240, 1.4), T["ALL"] + .02, -11, 0, -20)

    # The trigger: a real one, slack taken up, then the break.
    put(cut(S[589848], .085, .05, .9, 500, 9000, .03), FIRE - 8 / T["FPS"], -25, .05, -16)
    put(cut(S[589848], 1.88, .16, .85, 180, 11000, .09), FIRE - 4 / T["FPS"], -9, .05, -14)

    # Everything before it sits well under the shot, so the shot is the event.
    dry *= db(-4.5)
    wet *= db(-4.5)
    die = lambda y, d, hold=.03: y * np.exp(-np.maximum(np.arange(len(y)) / SR - hold, 0) / d)[:, None]

    # The shot: a heavy rifle's crack, a tank gun's body, a high voltage discharge
    # for the photon in it, and thunder rolling off down the tunnel.
    put(die(cut(S[417148], .53, 1.3, .86, 70, None, .8), .16), FIRE, -1, .1, -9)
    put(die(cut(S[127845], .0, 1.38, .8, 38, 4200, .9, 0), .24), FIRE + .012, -5, 0, -13, 0)
    put(die(cut(S[512389], .055, 1.38, .8, 28, 150, .9), .26), FIRE + .012, -6, 0, -40)
    z = cut(S[415962], 2.395, .9, .8, 500, 12000, .5)
    put(die(z, .13, .02), FIRE + .008, -9, .35, -9)
    put(die(cut(S[840628], .655, 1.3, .7, 45, 1200, .8), .45), FIRE + .09, -19, .2, -10)

    # The tunnel, recorded.
    ir = S[846029][:int(4.5 * SR)] * np.exp(-np.arange(int(4.5 * SR)) / SR / 1.3)[:, None]
    ir = filt(ir, 110, 6500)
    ir /= np.sqrt((ir ** 2).sum(0))
    x = dry + np.stack([fftconvolve(wet[:, c], ir[:, c])[:n] for c in (0, 1)], 1) * 1.1
    x = filt(x, 24)
    x *= np.clip((END - t) / .45, 0, 1)[:, None] ** 1.5
    # A look-ahead limiter: it turns the shot's peak down instead of clipping it.
    x *= db(T.get("GAIN", 3))
    look = int(.004 * SR)
    need = np.minimum(1, .89 / np.maximum(np.abs(x).max(1), 1e-9))
    need = minimum_filter1d(need, 2 * look + 1)
    env, rel = np.empty(n // 48 + 1), np.exp(-.001 / .09)
    slow = need[::48] if len(need[::48]) == len(env) else np.append(need[::48], 1)
    g = 1.0
    for i, v in enumerate(np.minimum(slow, np.append(slow[1:], 1))):
        g = min(v, 1 - (1 - g) * rel)
        env[i] = g
    if T.get("TALK"):
        print("limiter", {round(k * .1, 1): round(20 * np.log10(env[k * 100:k * 100 + 100].min()), 1) for k in range(int(END * 10)) if env[k * 100:k * 100 + 100].min() < .97})
    g = np.minimum(np.interp(np.arange(n), np.arange(len(env)) * 48, env), need)
    x = np.clip(x * uniform_filter1d(g, look)[:, None], -.98, .98)
    with wave.open(path, "wb") as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(SR)
        f.writeframes((x * 32767).astype("<i2").tobytes())
