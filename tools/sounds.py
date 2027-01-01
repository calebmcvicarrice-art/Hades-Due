# Makes the sounds and all the music from maths. The one recording is the wolf for Cerberus, see samples/SOURCES.txt.
# blender --background --factory-startup --python tools/sounds.py -- fx        writes sounds/fx.js
# blender --background --factory-startup --python tools/sounds.py -- music     writes sounds/music.js
# blender --background --factory-startup --python tools/sounds.py -- add a b c  makes only those and puts them in sounds/fx.js, the others stay exactly as they are
# add names after fx to only check those (nothing is written). Blender is used for numpy and its MP3 writer.
import numpy as np, aud, os, sys, json, base64, tempfile
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), 'sounds'); TMP = tempfile.mkdtemp(); rng = np.random.default_rng(11); TAU = 2 * np.pi
T = lambda d: np.arange(int(d * SR)) / SR
def eq(x, pts, wrap=False):
    """smooth equaliser: (Hz, dB) points. wrap keeps a loop seamless"""
    n = len(x); m = n if wrap else 1 << int(np.ceil(np.log2(n + 8192))); X = np.fft.rfft(x, m); f = np.log2(np.maximum(np.fft.rfftfreq(m, 1 / SR), 8))
    return np.fft.irfft(X * 10 ** (np.interp(f, [np.log2(p) for p, _ in pts], [d for _, d in pts]) / 20), m)[:n]
def hiss(d, lo, hi): return eq(rng.standard_normal(int(d * SR)), [(lo / 4, -40), (lo, 0), (hi, 0), (min(hi * 4, 21500), -40)])
def fade(x, a=.0006, r=.01):
    x = x.copy(); up = lambda e: e if x.ndim == 1 else e[:, None]; n = min(len(x), max(2, int(a * SR))); x[:n] *= up(np.linspace(0, 1, n)); n = min(len(x), max(2, int(r * SR))); x[-n:] *= up(np.linspace(1, 0, n)); return x
def modes(fs, ds, amps, d):
    """something solid being struck: every way it rings, with its pitch, fade and strength"""
    t = T(d); y = np.zeros(len(t))
    for f, k, a in zip(fs, ds, amps):
        if f < 19000: y += a * np.exp(-t / k) * np.sin(TAU * f * t + rng.uniform(0, .6))
    return fade(y)
def drop(f0, f1, k, d, sweep=.03): t = T(d); return fade(np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t / sweep)) / SR) * np.exp(-t / k))
def add(*xs):
    y = np.zeros(max(len(x) for x in xs))
    for x in xs: y[:len(x)] += x
    return y
def at(t, x): return np.concatenate([np.zeros(int(t * SR)), x])
def burst(d, k, lo, hi): return fade(hiss(d, lo, hi) * np.exp(-T(d) / k))
def curve(d, pts): t = T(d); return np.interp(t, [p for p, _ in pts], [v for _, v in pts])
def wobble(d, rate, lo, hi): n = max(3, int(d * rate)); return np.interp(T(d), np.linspace(0, d, n), rng.uniform(lo, hi, n))
def sweep(d, pts, width=.6):
    """wind with a moving pitch: noise passed through a few bands that fade into each other"""
    bands = np.geomspace(120, 9000, 15); c = np.log2(curve(d, pts)); y = np.zeros(len(c))
    for b in bands: y += hiss(d, b * .85, b * 1.18) * np.exp(-((c - np.log2(b)) / width) ** 2)
    return y
norm = lambda x: x / max(1e-9, np.abs(x).max())

# ---------- instruments ----------
D3 = 146.832; hz = lambda s: D3 * 2 ** (s / 12)                     # every note in here is counted in semitones from this D
def string(f, d=1.8, v=1.0, kind='lyre'):
    """a pair of strings plucked together. lyre: gut and warm. bouz: steel, bright, plucked near the bridge"""
    t = T(d); y = np.zeros(len(t)); steel = kind == 'bouz'; pos, roll, dull = (.115, .82, .034) if steel else (.17, 1.05, .05)
    for s in ((1, 1.0021) if steel else (1, 1.0016)):
        for k in range(1, 30 if steel else 22):
            q = f * s * k * np.sqrt(1 + (.00009 if steel else .00016) * k * k)
            if q < 14000: y += np.sin(k * np.pi * pos) / k ** roll * np.exp(-dull * k / v) * np.exp(-t * k ** .7 / ((.95 if steel else 1.1) * (220 / f) ** .4)) * np.sin(TAU * q * t + rng.uniform(0, .5))
    body = [(80, -8), (230, 3), (480, 1), (1100, -1), (2700, 5), (5200, 1), (11000, -10)] if steel else [(80, -6), (210, 3), (420, 2), (900, 0), (2600, 2), (9000, -6)]
    return fade(add(eq(y, body) * .42, burst(.014, .003, 2200 if steel else 1500, 8000 if steel else 6000) * (.16 if steel else .10) * v), .001, .12)
def voices(fs, d, env, each=4, form=((700, 0, 1), (1120, -4, 1), (2550, -13, 1)), vib=.006):
    """a choir of the dead: many throats on one vowel"""
    t = T(d); y = np.zeros(len(t))
    for f in fs:
        for _ in range(each):
            g = f * (1 + rng.normal(0, .0035)) * (1 + vib * np.sin(TAU * rng.uniform(4.4, 5.6) * t + rng.uniform(0, 6))); ph = TAU * np.cumsum(g) / SR; late = rng.uniform(0, .09)
            for k in range(1, int(min(34, 5200 / f)) + 1): y += np.sin(k * ph + rng.uniform(0, 6.28)) / k ** 1.1 * np.minimum(1, np.maximum(0, t - late) / .08)
    pts = [(60, -22)]; [pts.extend([(a * .72, b - 13), (a, b), (a * 1.3, b - 13)]) for a, b, _ in form]; return norm(eq(y, sorted(pts) + [(5000, -34), (12000, -60)]) + hiss(d, 600, 3000) * .02 * np.abs(y).max()) * env
def brass(notes, d):
    """salpinx, the Greek war trumpet: the harder it is blown the brighter it gets"""
    t = T(d); y = np.zeros(len(t))
    for s, st, ln, v in notes:
        n = int(ln * SR); i = int(st * SR); u = T(ln)[:n]; e = np.minimum(1, u / .035) * np.minimum(1, (ln - u) / .09) * (.78 + .22 * np.exp(-u / .12)) * v; f = hz(s) * (1 - .035 * np.exp(-u / .022)) * (1 + .004 * np.sin(TAU * 5.4 * u) * np.minimum(1, u / .4)); ph = TAU * np.cumsum(f) / SR; z = np.zeros(n)
        for k in range(1, int(9000 / hz(s))): z += np.sin(k * ph + k * .3) * e ** (1 + .16 * k) / k ** .55
        y[i:i + n] += z[:len(y) - i]
    return eq(y, [(100, -8), (400, 0), (1300, 3), (2600, 1), (6000, -9), (12000, -24)])
def reed(notes, d):
    """aulos, the double pipe: one breath, sliding between notes. notes are (semitone, start, length, strength)"""
    t = T(d); f = np.full(len(t), hz(notes[0][0])); e = np.zeros(len(t))
    for s, st, ln, v in notes: i, j = int(st * SR), min(len(t), int((st + ln) * SR)); f[i:] = hz(s); u = np.arange(j - i) / SR; e[i:j] = v * np.minimum(1, u / .05 + .35) * np.minimum(1, (ln - u) / .05 * .7 + .3)
    k = int(.030 * SR); ker = np.hanning(k); ker /= ker.sum(); f = np.convolve(np.pad(f, k, 'edge'), ker, 'same')[k:-k]; e = np.convolve(e, ker, 'same'); since = np.zeros(len(t))
    for s, st, ln, v in notes: i, j = int(st * SR), min(len(t), int((st + ln) * SR)); since[i:j] = np.arange(j - i) / SR
    f = f * (1 + .0075 * np.sin(TAU * 5.1 * t) * np.clip((since - .25) / .4, 0, 1)); ph = TAU * np.cumsum(f) / SR; y = np.zeros(len(t))
    for m in range(1, 26): y += np.sin(m * ph + m) / m ** .62 * (1.25 if m % 2 else .8)
    y += .5 * sum(np.sin(m * TAU * np.cumsum(np.full(len(t), hz(0))) / SR + m) / m ** .8 for m in range(1, 16)) * .35       # the second pipe holds one low note
    return eq((y * .3 + hiss(d, 1200, 5000) * .10) * e, [(120, -10), (330, -1), (900, 4), (1500, 0), (2700, 3), (4200, -9), (9000, -34)])
def skin(v=1.0, p=1.0):
    """a frame drum. The upper rings are strong on purpose: a phone speaker plays nothing of the deep part"""
    return add(drop(150 * p, 72 * p, .20, .8) * .55 * v, modes([112 * p, 178 * p, 239 * p, 330 * p, 468 * p, 610 * p, 845 * p], [.16, .13, .11, .10, .08, .055, .035], [.30, .36, .42, .46, .42, .34, .24], .6) * v, burst(.05, .010, 400, 4500) * .7 * v)
def tek(v=1.0): return add(modes([355, 590, 846, 1190, 1720], [.050, .040, .030, .022, .014], [.5, .45, .4, .3, .2], .22), burst(.03, .006, 1500, 8000) * .6) * v
def zill(d=1.1, p=1.0): return modes([3120 * p, 3145 * p, 5230 * p, 5290 * p, 7710 * p, 9480 * p, 11900 * p], [.42, .40, .30, .27, .18, .12, .08], [.5, .45, .42, .35, .28, .2, .15], d)

# ---------- metal, stone, bone ----------
def clink(f=3600, ring=.22, hard=1.0):
    """a coin is a small free disc: these are the pitches a flat round disc really rings at, each one slightly split"""
    fs, ds, am = [], [], []
    for r, k, a in zip((1, 1.73, 2.33, 3.91, 4.11, 6.30), (1, .82, .70, .46, .40, .22), (.55, .42, .55, .34, .30, .18)):
        for s in (1, 1 + rng.uniform(.004, .012)): fs.append(f * r * s); ds.append(max(.004, ring * k * rng.uniform(.8, 1.1))); am.append(a * rng.uniform(.6, 1.1))
    return add(modes(fs, ds, am, .03 + ring * 5), burst(.008, .0013, 5000, 16000) * .55 * hard)

# ---------- heavy coins: thick, short, knocking together. How the small hits follow each other was measured from a recording of a real coin dropped onto others ----------
LO, HI, TH, RI, CH_ = 1650, 2500, .72, 1.0, .84
soft = lambda y: eq(y, [(50, -14), (130, 0), (5200, 0), (7500, -6), (10500, -17), (18000, -36)])
def big(f, ring=.15, hard=1.0, thud=1.0):
    """a thick coin: low, short ring, and the weight of it landing"""
    fs, ds, am = [], [], []
    for r, k, a in zip((1, 1.73, 2.33, 3.91, 4.11, 6.30), (1, .80, .66, .36, .30, .16), (.85, .52, .40, .15, .11, .04)):
        for q in (1, 1 + rng.uniform(.004, .010)): fs.append(f * r * q); ds.append(max(.005, ring * k * RI * rng.uniform(.8, 1.1))); am.append(a * rng.uniform(.6, 1.1))
    p = rng.uniform(.88, 1.14); return add(modes(fs, ds, am, .04 + ring * 5), burst(.014, .003, 1400, 5500) * .34 * hard, drop(250 * p, 125 * p, .024, .11) * 1.1 * TH * thud, modes([335 * p, 540 * p, 820 * p], [.030, .022, .015], [.75, .62, .42], .13) * TH * thud)
HIT = [(0, .25), (5.7, .28), (7.9, .55), (11.9, .57), (14.9, .40), (15.8, .37), (19.8, .30), (21.6, .33), (24.6, .27), (26.4, .34), (30.4, .23), (32.1, .27), (34.8, .17), (38.3, .11), (41.4, .10), (61.2, .05), (67.4, .09), (81.5, .06), (182, .06), (185.5, .07)]
RAT = (1, 1.075, 1.73, 2.33, 2.47, 3.91, 4.15); AMP = (.42, .38, .55, .80, .62, .42, .26); DEC = (.0125, .0118, .0100, .0080, .0076, .0055, .0050)
def chink(f, v=1.0, last=20):
    """two coins knocking together: both ring, short because they touch, in a burst of tiny hits"""
    two = (f, f * rng.uniform(1.13, 1.36)); y = np.zeros(int(.42 * SR)); k = rng.uniform(.85, 1.2)
    for j, (ms, a) in enumerate(HIT[:last]):
        g = two[(j + int(rng.random() < .25)) % 2]; h = add(modes([g * r for r in RAT], [d * rng.uniform(.6, 1.3) for d in DEC], [q * rng.uniform(.25, 1.2) for q in AMP], .13), burst(.004, .0007, 2800, 7500) * .30); i = int(max(0, ms * k + rng.normal(0, .35)) / 1000 * SR); y[i:i + len(h)] += h * a / .57 * rng.uniform(.75, 1.2)
    return y * v
def land(f, ring=.14, thud=1.0):
    """one coin landing among others"""
    y = add(at(.009, add(big(f, ring * .8, .7, thud), at(.004, big(f * rng.uniform(.80, .90), ring * .55, .5, .3)) * .55)), chink(f * rng.uniform(1.0, 1.12), CH_)); t, a = .009, .42
    for _ in range(2): t += rng.uniform(.065, .115); y = add(y, at(t, big(f * rng.uniform(.96, 1.05), ring * .4, .6, .7)) * a, at(max(0, t - .008), chink(f * rng.uniform(1.0, 1.2), CH_, 15)) * a * .9); a *= .5
    return norm(soft(y))
BANK = [soft(big(rng.uniform(LO * .92, HI * 1.12), rng.uniform(.04, .13), 1, rng.uniform(.5, 1.2))) if q % 2 else soft(add(chink(rng.uniform(LO, HI * 1.15), .95, 15), at(.009, big(rng.uniform(LO, HI), .05, .5, .6)) * .6)) for q in range(44)]
def heap(d, dens, wide=.5):
    """coins over coins, each with its own place left to right. dens(t): how many a second"""
    n = int((d + .9) * SR); y = np.zeros((n, 2)); t = 0
    while t < d:
        k = max(2, dens(t)); t += rng.exponential(1 / k); c = BANK[rng.integers(44)] * rng.uniform(.25, 1) ** 1.5; i = int(t * SR); a = (rng.uniform(-wide, wide) + 1) * np.pi / 4; c = c[:max(0, n - i)]; y[i:i + len(c), 0] += c * np.cos(a); y[i:i + len(c), 1] += c * np.sin(a)
    u = np.arange(n) / SR; e = np.array([dens(q) for q in u[::441]]); e = np.interp(u, u[::441], e / max(e)); r = hiss(n / SR + .01, 800, 4000)[:n] * wobble(n / SR + .01, 40, .4, 1)[:n] * .13 + hiss(n / SR + .01, 140, 620)[:n] * wobble(n / SR + .01, 26, .3, 1)[:n] * .15; return y + (r * e)[:, None]
def pour(d, peak, tail): return heap(d + tail, lambda t: peak * (min(1, .45 + t / d / .12) * (1 - .55 * t / d) if t < d else .30 * max(.10, 1 - (t - d) / tail)))
def jackpot():
    """it blows, two more waves come out of the mouth, a third, then it rains and the last coin spins to a stop. Eleven seconds"""
    st = lambda x, p=0.: np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1); bump = lambda t, c, w: np.exp(-((t - c) / w) ** 2); coin = lambda v=1., p=.3: st(land(rng.uniform(LO, HI), .15) * v * .30, rng.uniform(-p, p)); y = np.zeros((int(10.8 * SR), 2))
    def put(t, x): i = int(t * SR); x = x[:len(y) - i]; y[i:i + len(x)] += x
    boom = lambda v: st(norm(add(drop(135, 44, .34, 1.3, .06) * 1.25, skin(1.25, .8) * .8, burst(.5, .085, 160, 2800) * .9, modes([96, 151, 214, 322, 455], [.30, .24, .18, .12, .08], [.5, .5, .45, .4, .3], 1.0) * .8)) * v)
    put(.01, heap(8.7, lambda t: 230 * bump(t, .05, .16) + 130 * bump(t, 1.0, .24) + 140 * bump(t, 1.85, .28) + 190 * bump(t, 2.95, .34) + (84 if t < 5.4 else 84 * max(.04, 1 - (t - 5.4) / 2.7)), .95) * .34)
    for t, v in ((0, .95), (.96, .55), (1.81, .62), (2.88, .85)): put(t, boom(v))
    for t, p in ((.01, .3), (.05, .9), (.10, .9), (2.91, .9), (2.96, .9)): put(t, coin(1.6, p))
    for k in range(12): put(4.2 + k * .30 + rng.uniform(0, .12), coin(1., .9))
    t, gap = 8.25, .115
    while gap > .014: put(t, st(BANK[5] * .30 * min(1, gap / .05 + .25), .1)); t += gap; gap *= .90
    y = y * min(1, 1.15 / np.abs(y).max()); return np.where(np.abs(y) < .6, y, np.sign(y) * (.6 + .3 * np.tanh((np.abs(y) - .6) / .3)))
    return add(y, rush)
def click(p=1.0): return add(modes([1450 * p, 2620 * p, 4100 * p], [.012, .008, .005], [.5, .4, .3], .07), burst(.02, .004, 1500, 9000) * .25, modes([310 * p], [.02], [.5], .08))
def clunk(): return add(drop(130, 58, .10, .4) * .9, modes([236, 381, 392, 640, 1010, 1630, 2480], [.16, .20, .19, .13, .09, .06, .04], [.5, .4, .35, .35, .3, .22, .15], .7), burst(.08, .016, 300, 5000) * .5)
def tick(p): return add(modes([760 * p, 1520 * p, 2890 * p], [.010, .007, .004], [.6, .4, .25], .05), burst(.012, .003, 2000, 9000) * .12)
def stop(k): p = 1 + .045 * k; return add(drop(170 * p, 74 * p, .05, .22) * .8, modes([284 * p, 455 * p, 733 * p, 1190 * p, 2050 * p], [.05, .045, .03, .02, .012], [.6, .5, .45, .35, .25], .25), burst(.03, .006, 700, 7000) * .4)
def iron(f, d, ring=1.0, bang=1.0):
    r = [1, 1.012, 1.49, 2.09, 2.11, 2.78, 3.93, 5.42, 7.13, 9.4, 12.2]; return add(modes([f * q for q in r], [1.5 * ring * k for k in (1, .93, .8, .67, .63, .53, .4, .28, .2, .13, .08)], [.36, .32, .46, .58, .52, .56, .50, .42, .30, .2, .12], d), burst(.25, .045, 300, 6000) * 1.2 * bang)
def rock(p=1.0, v=1.0): return add(drop(140 * p, 62 * p, .07, .3), modes([210 * p, 347 * p, 520 * p, 910 * p], [.05, .04, .03, .015], [.5, .4, .3, .2], .2), burst(.09, .018, 250, 3500) * .8) * v
def grit(d, rate, lo=700, hi=5000):
    y = np.zeros(int(d * SR) + 2000)
    for q in rng.uniform(0, d - .06, int(d * rate)): c = burst(.03, .005, lo, hi) * rng.uniform(.05, .3); i = int(q * SR); y[i:i + len(c)] += c[:len(y) - i]
    return y[:int(d * SR)]
def teeth(n, spread, v=1.0):
    y = np.zeros(1)
    for i in range(n):
        s = rng.uniform(0, spread) if i else 0; t = 0; a = 1.0; gap = rng.uniform(.12, .18); p = rng.uniform(.82, 1.22)
        for _ in range(6): y = add(y, at(s + t, add(modes([1880 * p, 3260 * p, 5350 * p], [.016, .012, .007], [.6, .5, .3], .09), burst(.01, .002, 2500, 10000) * .3) * a)); t += gap; gap *= .68; a *= .62; p *= rng.uniform(.97, 1.03)
    return y * v
def throat(d, f0, f1, env, rough=34, breath=.10, form=((430, 14), (930, 14), (2400, 12))):
    """something large breathing through a wet throat"""
    t = T(d); f = f0 + (f1 - f0) * t / d + wobble(d, 28, -1.6, 1.6); ph = TAU * np.cumsum(f) / SR; y = np.zeros(len(t))
    for k in range(1, int(min(70, 6000 / max(f0, f1)))): y += np.sin(k * ph + rng.uniform(0, 6.3)) / k ** .55
    r = wobble(d, rough, .25, 1); y *= (.55 + .45 * np.sin(ph / 2)) * r; pts = [(40, -16), (90, -9), (240, 0)]; [pts.extend([(a, b), (a * 1.5, b - 10)]) for a, b in form]
    return fade((norm(eq(y, pts + [(5000, -14), (11000, -40)])) * .9 + hiss(d, 350, 2600) * breath * r) * env, .02, .08)
def whoosh(d, pts, env): return norm(sweep(d, pts)) * env

FX = {}
def fx(name, v=.5, room=.2, n=1):
    """v: how loud it sits in the game. room: how much of the hall you hear. n: different takes, one is picked each time"""
    def deco(f): FX[name] = (f, v, room, n); return f
    return deco

# --- hands on things
fx('ui', .16, .08, 3)(lambda i: add(modes([520 * (1 + i * .06), 1130, 1980], [.018, .012, .007], [.6, .4, .3], .09), burst(.012, .003, 1200, 7000) * .3))
fx('page', .13, .12, 2)(lambda i: add(whoosh(.22, [(0, 900), (.1, 2600), (.22, 1500)], curve(.22, [(0, 0), (.05, 1), (.22, 0)])) * .5, at(.13, tick(.7) * .8)))
@fx('step', .17, .3, 4)
def _(i): p = rng.uniform(.88, 1.12); return add(drop(120 * p, 66 * p, .035, .16) * .8, burst(.07, .014, 350, 2600) * .7, at(.045, burst(.10, .028, 900, 4500) * .25))
fx('lever', .46, .3)(lambda i: add(*[at(q, click(1 + .05 * k) * (.34 + .05 * k)) for k, q in enumerate((0, .042, .078, .108, .134))], at(.165, clunk())))
@fx('reel', .13, .1)
def _(i):                                                                                    # one second, made to loop
    n = SR; t = T(1); y = eq(rng.standard_normal(n), [(25, -40), (90, 0), (700, 0), (2600, -40)], True) * (.6 + .4 * np.sin(TAU * 21 * t)) * .5
    for q in np.arange(0, 1, .040): c = tick(rng.uniform(.9, 1.12)) * rng.uniform(.6, 1); k = (int((q + rng.uniform(0, .004)) * SR) + np.arange(len(c))) % n; np.add.at(y, k, c)
    return y
for _k in range(5): fx('stop%d' % (_k + 1), .38 + .035 * _k, .24)(lambda i, k=_k: stop(k))
fx('hot', .17, .35)(lambda i: add(string(hz(12), .8, 1.2, 'bouz') * .5, zill(.7, .8) * .5))

# --- winning: each line is the next note up, D F# G A C, the scale the music is in
STEPS = [12, 16, 17, 19, 22, 24, 28, 29, 31, 34, 36, 40]
for _k, _s in enumerate(STEPS): fx('win%02d' % _k, .34 + .008 * _k, .36)(lambda i, s=_s, k=_k: add(string(hz(s), 1.9, 1.25), string(hz(s - 12), 1.5, 1.1, 'bouz') * (.35 + .03 * k), string(hz(s + 7), 1.1, 1) * (.10 + .02 * k)))
fx('coin', .20, .22, 8)(lambda i: land(LO + (HI - LO) * ((i * 5) % 8 + .5) / 8, .15))
fx('drop', .34, .3, 8)(lambda i: add(land(LO * .92 + 42 * i, .17 - .008 * i, 1.05), modes([205, 342, 515, 905], [.060, .045, .032, .015], [.5, .42, .3, .15], .22) * .27))
fx('pour1', .30, .25)(lambda i: pour(.55, 32, .45)); fx('pour2', .36, .28)(lambda i: pour(1.25, 52, .7)); fx('pour3', .42, .3)(lambda i: pour(2.6, 74, 1.1)); fx('jackpot', .74, .32)(lambda i: jackpot())
for _k in range(4): fx('hit%d' % (_k + 1), .30 + .07 * _k, .3 + .04 * _k)(lambda i, k=_k: add(skin(1, 1.06 - .05 * k), tek(.25 + .15 * k), burst(.12, .03, 2500, 9000) * .06 * k))
fx('zill', .10, .3, 2)(lambda i: zill(1.1, 1 + .04 * i))
fx('rise', .22, .3)(lambda i: whoosh(.9, [(0, 300), (.9, 6500)], curve(.9, [(0, 0), (.8, 1), (.9, 0)]) ** 1.6) + np.pad(norm(sum(np.sin(TAU * np.cumsum(curve(.9, [(0, hz(0) * m), (.9, hz(12) * m)])) / SR) / m for m in (1, 2, 3, 4))) * curve(.9, [(0, 0), (.8, .5), (.9, 0)]), (0, 0)))
fx('mult', .42, .35)(lambda i: add(whoosh(.22, [(0, 500), (.2, 5000)], curve(.22, [(0, 0), (.19, .7), (.22, 0)])), at(.18, add(skin(1), iron(330, 1.0, .3, .3) * .3, string(hz(12), 1.4, 1.4, 'bouz') * .8, string(hz(19), 1.4, 1.4, 'bouz') * .7))))
def strum(ss, gap=.032, d=2.4, v=1.2, kind='lyre'): return add(*[at(k * gap, string(hz(s), d, v, kind)) for k, s in enumerate(ss)])
fx('fin2', .44, .4)(lambda i: add(strum([0, 7, 12, 16, 19, 24]) * .55, strum([12, 16, 19], .03, 1.6, 1.3, 'bouz') * .4, skin(.8) * .6, at(.02, zill(1.2)) * .16))
fx('fin3', .54, .42)(lambda i: add(at(.0, skin(1)), at(.16, skin(.7, 1.15)), at(.32, add(skin(1.2, .9), strum([0, 7, 12, 16, 19, 24, 28], .026, 3) * .55, zill(1.6) * .24)), brass([(7, 0, .13, .75), (7, .16, .13, .8), (12, .32, 1.1, 1), (16, .34, 1.08, .8)], 1.7) * .55))
@fx('fin4', .66, .45)
def _(i):                                                                                    # the big one: trumpets, drums, strings and the dead cheering
    n = [(7, 0, .12, .8), (7, .14, .12, .8), (7, .28, .12, .9), (12, .42, .40, 1), (16, .84, .26, .95), (17, 1.12, .12, .9), (16, 1.26, .12, .9), (19, 1.40, 1.9, 1), (12, 1.40, 1.9, .8), (16, 1.42, 1.86, .8)]; ch = voices([hz(s) for s in (0, 7, 12, 16, 19)], 3.6, curve(3.6, [(0, 0), (1.3, .35), (1.6, 1), (2.6, .7), (3.6, 0)]), 3)
    return add(brass(n, 3.4) * .62, ch * .60, *[at(q, skin(a, p)) for q, a, p in ((0, .8, 1.1), (.14, .6, 1.15), (.28, .7, 1.1), (.42, 1.1, .95), (.84, .9, 1), (1.12, .6, 1.1), (1.26, .7, 1.1), (1.40, 1.35, .85))], at(1.4, strum([0, 7, 12, 16, 19, 24, 28, 31], .022, 3.2) * .55), at(.42, zill(1.2) * .2), at(1.40, zill(2) * .34))
# --- marks
fx('gold', .20, .4)(lambda i: add(clink(2500, .55, .5), at(.05, clink(3300, .5, .4)) * .8, at(.10, clink(4200, .5, .3)) * .7))
fx('ember', .28, .25)(lambda i: add(whoosh(.75, [(0, 250), (.18, 1500), (.75, 400)], curve(.75, [(0, 0), (.12, 1), (.35, .5), (.75, 0)])), grit(.75, 40, 1500, 8000) * curve(.75, [(0, 0), (.1, 1), (.75, 0)]) * 2))
fx('echo', .22, .9)(lambda i: add(*[at(k * .16, string(hz(24), 1.0, .9) * .8 ** k * (1, .55, .32, .18)[k]) for k in range(4)]))
fx('ghost', .36, .9)(lambda i: add(voices([hz(12), hz(16), hz(19)], 1.7, curve(1.7, [(0, 0), (.35, 1), (.8, .6), (1.7, 0)]), 3) * .5, *[at(.1 + k * .13, string(hz(s), 1.6, .9) * .5) for k, s in enumerate((12, 16, 19, 24))]))
fx('tooth', .30, .4, 3)(lambda i: teeth(1, 0)); fx('teeth', .34, .35)(lambda i: teeth(7, .5))
# --- relics that do something
@fx('thunder', .72, .5)
def _(i): d = 2.4; roll = eq(rng.standard_normal(int(d * SR)), [(30, -20), (70, 0), (420, 0), (1500, -14), (5000, -40)]) * wobble(d, 9, .15, 1) * curve(d, [(0, 1), (.3, .8), (2.4, 0)]); return add(burst(.35, .05, 900, 11000) * 1.2, at(.035, burst(.25, .03, 1800, 12000)), at(.09, burst(.4, .07, 400, 7000) * .8), norm(roll) * .9)
fx('zap', .20, .2, 3)(lambda i: norm(hiss(.16, 1200, 9000) * wobble(.16, 160, 0, 1) ** 2 * np.exp(-T(.16) / .05)) + np.sign(np.sin(TAU * 118 * T(.16))) * .12 * np.exp(-T(.16) / .04))
@fx('kraken', .44, .35)
def _(i):
    d = .55; y = whoosh(d, [(0, 200), (.35, 900), (.55, 350)], curve(d, [(0, 0), (.25, 1), (.55, 0)]))
    for q in rng.uniform(0, .45, 14): f = rng.uniform(260, 800); u = T(.05); y = add(y, at(q, fade(np.sin(TAU * np.cumsum(f * (1 + 9 * u)) / SR) * np.exp(-u / .014)) * rng.uniform(.2, .6)))
    return y
fx('slap', .60, .3)(lambda i: add(drop(160, 52, .09, .4) * 1.1, burst(.14, .022, 500, 6000) * 1.1, at(.03, burst(.22, .06, 1200, 5000) * .45), at(.10, grit(.4, 60, 600, 3000) * curve(.4, [(0, 1), (.4, 0)]) * 1.4)))
@fx('medusa', .40, .35)
def _(i): d = 1.15; return add(norm(hiss(d, 3200, 9500) * (.55 + .45 * np.sin(TAU * 27 * T(d) + 3 * np.sin(TAU * 3 * T(d)))) * wobble(d, 14, .4, 1)) * curve(d, [(0, 0), (.25, 1), (.8, .7), (1.15, 0)]) * .7, throat(d, 92, 64, curve(d, [(0, 0), (.4, .6), (1.15, 0)]), 40, .3) * .7, grit(d, 50, 500, 3500) * curve(d, [(0, 0), (.4, 1), (1.15, 1)]) * 2)
fx('stone', .60, .4)(lambda i: add(rock(.8, 1.3), at(.05, rock(1.2, .5)), grit(.5, 70, 500, 4000) * curve(.5, [(0, 1), (.5, 0)]) * 1.6))
@fx('candle', .44, .5)
def _(i): d = 1.5; w = eq(rng.standard_normal(int(d * SR)), [(300, -30), (900, 0), (1300, -8), (2600, 2), (3800, -10), (9000, -40)]) * wobble(d, 11, 0, 1) ** 2; return add(whoosh(d, [(0, 180), (.5, 1100), (1.5, 260)], curve(d, [(0, 0), (.3, 1), (.9, .7), (1.5, 0)])), norm(w) * curve(d, [(0, 0), (.4, .5), (1.5, 0)]), drop(98, 49, .8, 1.5, .5) * .4)
fx('beat', .30, .2, 2)(lambda i: skin(1, .92 + .05 * i))
@fx('dog', .52, .4, 2)
def _(i): bark = lambda p, v: throat(.20, 210 * p, 120 * p, curve(.20, [(0, 0), (.02, 1), (.09, .8), (.20, 0)]), 60, .5, ((620, 12), (1250, 13), (2700, 8))) * v; return add(bark(1 - .1 * i, 1), at(.24, bark(.9 - .08 * i, .9)), at(.46, throat(.7, 82, 60, curve(.7, [(0, 0), (.1, .6), (.7, 0)]))))
fx('snip', .34, .2)(lambda i: add(*[at(q, add(modes([2900 * p, 4700 * p, 7300 * p], [.09, .06, .03], [.5, .4, .3], .3), burst(.05, .012, 3000, 12000) * .8) * a) for q, p, a in ((0, .86, .6), (.13, 1.08, 1))]))
fx('pearl', .34, .6)(lambda i: add(fade(np.sin(TAU * np.cumsum(420 + 1500 * T(.12) / .12) / SR) * np.exp(-T(.12) / .04)), at(.10, clink(2200, .7, .2) * .5), at(.30, string(hz(28), 1.4) * .6)))
fx('aegis', .50, .5)(lambda i: add(iron(262, 2.4, .75, .6), zill(1.4, .7) * .25, skin(.7, 1.2) * .5))
fx('cad', .52, .5)(lambda i: add(string(hz(19), .6, 1.4, 'bouz') * .6, at(.12, burst(.3, .05, 2500, 13000)), at(.12, iron(520, 1.2, .3, .4) * .5), at(.16, sum(np.pad(clink(rng.uniform(3500, 6500), .09), (int(rng.uniform(0, .5) * SR), SR * 2))[:int(1.6 * SR)] * rng.uniform(.2, .7) for _ in range(16)))))
fx('bite', .46, .2)(lambda i: add(rock(1.6, .8), burst(.06, .012, 1500, 9000), at(.11, throat(.35, 130, 90, curve(.35, [(0, .5), (.35, 0)]), 50, .3) * .6)))
fx('box', .44, .6)(lambda i: add(*[at(.05 + q, modes([540 * p, 1190 * p, 2300 * p], [.03, .02, .01], [.5, .4, .3], .1) * .35) for q, p in zip(np.cumsum(rng.uniform(.02, .06, 11)), np.linspace(.9, 1.4, 11))], at(.45, voices([hz(0), hz(1), hz(6), hz(13)], 1.8, curve(1.8, [(0, 0), (.6, 1), (1.8, 0)]), 3, ((480, 0, 1), (900, -5, 1), (2400, -16, 1))))))
fx('hunt', .42, .4)(lambda i: add(string(hz(-5), .35, 1.5, 'bouz'), at(.03, whoosh(.22, [(0, 3000), (.22, 900)], curve(.22, [(0, 1), (.22, 0)])) * .5), at(.24, add(rock(1.7, .9), modes([196, 412], [.12, .07], [.5, .3], .4)))))
fx('phoenix', .56, .5)(lambda i: add(whoosh(1.7, [(0, 200), (.6, 2200), (1.7, 500)], curve(1.7, [(0, 0), (.5, 1), (1.7, 0)])), at(.45, norm(sum(np.sin(m * TAU * np.cumsum(curve(.7, [(0, 1300), (.12, 2350), (.4, 2050), (.7, 1500)]) * (1 + .02 * np.sin(TAU * 32 * T(.7)))) / SR) / m for m in (1, 2, 3))) * curve(.7, [(0, 0), (.06, .8), (.4, .5), (.7, 0)]) * .45), at(.5, strum([0, 7, 12, 16, 19], .07, 2) * .5)))
fx('moon', .30, .9)(lambda i: add(*[at(k * .11, clink(f, .8, .05) * .3) for k, f in enumerate((1175, 1480, 1760, 2350))], voices([hz(12), hz(19), hz(24)], 1.9, curve(1.9, [(0, 0), (.6, .5), (1.9, 0)]), 3) * .5))
@fx('roll', .20, .25)
def _(i): d = .8; return add(eq(rng.standard_normal(int(d * SR)), [(40, -10), (110, 0), (500, 0), (1600, -30)]) * wobble(d, 16, .3, 1) * curve(d, [(0, 0), (.15, 1), (.8, 0)]), grit(d, 40, 400, 2500) * curve(d, [(0, 0), (.2, 1), (.8, 0)]) * 1.5)
fx('hoot', .20, .6)(lambda i: add(*[at(q, norm(sum(np.sin(m * TAU * np.cumsum(f * curve(ln, [(0, .94), (.06, 1), (ln, .93)])) / SR) / m ** 2 for m in (1, 2, 3)) + hiss(ln, 300, 900) * .12) * curve(ln, [(0, 0), (.05, 1), (ln * .7, .8), (ln, 0)])) for q, ln, f in ((0, .20, 372), (.32, .14, 378), (.52, .42, 366))]))
fx('whirl', .40, .3)(lambda i: add(*[whoosh(1.0, [(0, 300 * p), (.25, 1400 * p), (.5, 400 * p), (.75, 1500 * p), (1, 300)], curve(1.0, [(0, 0), (.3, 1), (.8, .8), (1, 0)])) * .6 for p in (1, 1.6)]))
fx('tide', .40, .35)(lambda i: whoosh(1.2, [(0, 250), (.5, 2600), (1.2, 500)], curve(1.2, [(0, 0), (.45, 1), (1.2, 0)])))
@fx('drunk', .32, .25)
def _(i): t = T(.7); return add(norm(np.sin(TAU * np.cumsum(230 + 60 * np.sin(TAU * 5 * t)) / SR) + .4 * np.sin(2 * TAU * np.cumsum(230 + 60 * np.sin(TAU * 5 * t)) / SR)) * curve(.7, [(0, 0), (.1, .6), (.7, 0)]) * .6, *[at(q, fade(np.sin(TAU * np.cumsum(f * (1 + 7 * T(.06))) / SR) * np.exp(-T(.06) / .018))) for q, f in ((.05, 330), (.19, 420), (.31, 300), (.44, 510))])
# --- the relics added on 31 December 2026
def hoofs(p=1.0): return add(drop(210 * p, 105 * p, .022, .12) * .8, modes([540 * p, 980 * p, 1730 * p], [.018, .012, .008], [.5, .4, .3], .1), burst(.02, .004, 1200, 6000) * .3)
fx('hind', .42, .5)(lambda i: add(*[at(q + k * .42, hoofs(p) * v) for k in range(4) for q, p, v in ((0, 1.0, 1), (.075, 1.12, .8), (.15, .92, .9))], *[at(.05 + k * .062, string(hz(s), 1.6, 1.1) * .40) for k, s in enumerate((12, 16, 19, 24, 28, 31, 36, 40, 43))]))
fx('mask', .36, .3)(lambda i: add(whoosh(.34, [(0, 500), (.16, 2300), (.34, 700)], curve(.34, [(0, 0), (.14, 1), (.34, 0)])) * .6, at(.26, modes([430, 760, 1290, 2100], [.05, .04, .025, .015], [.6, .5, .3, .2], .3)), at(.28, string(hz(13), 1.1, 1.2, 'bouz') * .6), at(.36, string(hz(16), 1.3, 1.2, 'bouz') * .6)))
fx('vine', .36, .25)(lambda i: add(hiss(.62, 1800, 7500) * wobble(.62, 30, 0, 1) ** 2 * curve(.62, [(0, 0), (.3, 1), (.62, 0)]) * .5, *[at(q, modes([p, p * 1.7, p * 2.9], [.020, .014, .008], [.6, .4, .3], .1) * .7) for q, p in zip(np.linspace(.02, .42, 8), np.geomspace(260, 720, 8))], at(.40, string(hz(24), 1.0, 1.0) * .5), at(.46, string(hz(28), 1.1, 1.0) * .5)))
fx('hammer', .74, .3)(lambda i: add(drop(105, 38, .16, .7) * 1.1, burst(.16, .030, 300, 9000) * 1.1, iron(240, .8, .16, .5) * .5, *[at(q, rock(p, v)) for q, p, v in zip(np.sort(rng.uniform(.04, .34, 8)), rng.uniform(.9, 1.9, 8), rng.uniform(.25, .7, 8))], at(.03, grit(.55, 110, 700, 6000) * curve(.55, [(0, 1), (.55, 0)]) * 2)))
fx('dice', .46, .4)(lambda i: add(*[at(q, add(knuck(p), knuck(p * .74) * .6, drop(240 * p, 130 * p, .014, .05) * .4) * v) for q, p, v in ((0, 1, .8), (.09, 1.14, .6), (.17, .92, .9), (.27, 1.08, .6), (.36, .97, .8), (.48, 1.2, .5), (.56, .9, .65), (.70, 1.05, .5), (.78, 1.0, .4), (.90, .95, .32), (.98, 1.1, .2))]))
fx('munch', .62, .3)(lambda i: add(*[at(q, add(burst(.07, .014, 500, 5200), drop(420, 170, .018, .08) * .5, grit(.08, 130, 900, 5000) * 2) * v) for q, v in ((0, 1), (.17, .7), (.31, .5))], at(.10, voices([hz(-12), hz(-5), hz(3)], 1.7, curve(1.7, [(0, 0), (.4, 1), (1.7, 0)]), 3, ((420, 0, 1), (860, -5, 1), (2400, -16, 1))) * .35)))
fx('ledger', .74, .35)(lambda i: add(*[at(q, hiss(.13, 2600, 9000) * wobble(.13, 60, .2, 1) * curve(.13, [(0, 0), (.03, 1), (.13, 0)]) * .5) for q in (0, .14, .25, .39)], at(.56, whoosh(.22, [(0, 900), (.1, 2600), (.22, 1400)], curve(.22, [(0, 0), (.06, 1), (.22, 0)])) * .5), at(.76, add(drop(110, 52, .10, .4), rock(.8, .7), iron(180, .8, .12, .2) * .4))))
@fx('eagle', .48, .7)
def _(i):
    cry = lambda d, f0, f1: norm(np.sin(TAU * np.cumsum(curve(d, [(0, f0 * .8), (.06, f0), (d, f1)]) * (1 + .02 * np.sin(TAU * 31 * T(d)))) / SR + 1.4 * np.sin(TAU * np.cumsum(curve(d, [(0, f0 * .5), (d, f1 * .5)])) / SR)) + hiss(d, 1800, 7000) * .30) * curve(d, [(0, 0), (.04, 1), (d * .6, .7), (d, 0)])
    return add(cry(.75, 2900, 1750) * .7, at(.62, cry(.5, 2600, 1650) * .45), *[at(.35 + k * .27, whoosh(.24, [(0, 260), (.10, 900), (.24, 300)], curve(.24, [(0, 0), (.08, 1), (.24, 0)])) * .8) for k in range(3)], at(1.2, rock(1.2, .5)))
fx('lock', .40, .25)(lambda i: add(land(2100, .14), at(.16, clunk() * .7), at(.20, iron(520, .5, .10, .4) * .5), at(.33, click(1.0))))
fx('snare', .56, .3)(lambda i: add(norm(np.sin(TAU * np.cumsum(curve(.34, [(0, 95), (.34, 210)]) * (1 + .3 * np.sign(np.sin(TAU * 38 * T(.34))))) / SR)) * curve(.34, [(0, 0), (.2, .5), (.34, .8)]) * .30, hiss(.34, 900, 4200) * wobble(.34, 60, 0, 1) ** 3 * .35, at(.34, add(iron(690, .5, .07, .5) * .8, burst(.04, .006, 1200, 9000), clunk() * .4))))
fx('web', .28, .45)(lambda i: add(*[at(k * .055, modes([hz(s), hz(s) * 2.004, hz(s) * 3.01, hz(s) * 5.03], [.16, .10, .06, .03], [.5, .3, .22, .12], .6)) for k, s in enumerate((36, 31, 40, 34))], hiss(.3, 3500, 9000) * curve(.3, [(0, 0), (.05, .16), (.3, 0)])))
fx('bull', .62, .35)(lambda i: add(whoosh(.55, [(0, 900), (.12, 1500), (.55, 420)], curve(.55, [(0, 0), (.04, 1), (.30, .6), (.55, 0)])) * .8, throat(1.3, 88, 58, curve(1.3, [(0, 0), (.08, 1), (.5, .8), (1.3, 0)]), 30, .25), at(.50, add(drop(100, 46, .07, .3), rock(.8, .8))), at(.74, add(drop(96, 44, .07, .3), rock(.75, .6)))))
fx('crown', .52, .5)(lambda i: add(strum((12, 19, 24, 28, 31), .045, 2.2, 1.2) * .8, brass([(12, .02, .16, .8), (16, .20, .16, .85), (19, .38, .75, .95)], 1.5) * .34, *[at(.38 + k * .05, zill(.7, 1 + k * .1) * .10) for k in range(3)]))
fx('chest', .62, .35)(lambda i: add(norm(np.sin(TAU * np.cumsum(curve(.62, [(0, 330), (.3, 520), (.62, 400)]) * (1 + .4 * np.sign(np.sin(TAU * np.cumsum(curve(.62, [(0, 20), (.62, 46)])) / SR)))) / SR)) * curve(.62, [(0, 0), (.06, .8), (.62, .4)]) * .46, hiss(.62, 700, 3000) * wobble(.62, 40, 0, 1) ** 3 * .5, at(.60, clunk() * .8), *[at(.66 + k * .07, string(hz(s), 1.7, 1.2) * .5) for k, s in enumerate((12, 16, 19, 24, 28))]))
fx('wash', .44, .45)(lambda i: add(whoosh(1.7, [(0, 300), (.6, 1500), (1.1, 2600), (1.7, 900)], curve(1.7, [(0, 0), (.6, .9), (.9, 1), (1.7, 0)])) * .8, *[at(q, modes([f, f * 2.31, f * 4.2], [.24, .14, .07], [.5, .3, .2], .8) * v) for q, f, v in ((.95, 1650, .7), (1.12, 1840, .4), (1.24, 1580, .25))]))
fx('notch', .42, .4)(lambda i: add(hiss(.30, 2600, 11000) * wobble(.30, 90, .2, 1) * curve(.30, [(0, 0), (.05, .8), (.28, 1), (.30, 0)]) * .5, at(.28, modes([1180, 2390, 3710, 5920, 8130], [.9, .7, .5, .3, .2], [.5, .5, .4, .3, .2], 1.4) * .7), at(.28, burst(.03, .004, 2000, 10000) * .7)))
fx('hydra', .52, .45)(lambda i: add(*[at(q, norm(hiss(.8, 2600 * p, 8800 * p) * wobble(.8, 26, .3, 1)) * curve(.8, [(0, 0), (.12, 1), (.45, .6), (.8, 0)]) * v) for q, p, v in ((0, 1, .5), (.28, 1.2, .5), (.50, .85, .55))], at(.15, throat(1.1, 105, 70, curve(1.1, [(0, 0), (.2, .7), (1.1, 0)]), 44, .3)), *[at(q, burst(.08, .012, 300, 2600) * .7) for q in (.24, .46)]))
# --- the relics and tiles added in January 2027
fx('carve', .32, .4)(lambda i: add(*[at(q, add(modes([2100 * p, 3480 * p, 5300 * p, 7900 * p], [.07, .05, .03, .02], [.5, .45, .3, .2], .4) * .7, rock(1.9, .5), burst(.03, .005, 1500, 9000) * .6) * v) for q, p, v in ((0, 1, .7), (.13, 1.06, 1))], at(.16, grit(.4, 60, 900, 6000) * curve(.4, [(0, 1), (.4, 0)]) * 1.6)))
fx('tribute', .46, .4)(lambda i: add(skin(.9, .8) * .6, land(1700, .2) * .7, *[at(.05 + k * .06, land(1850 + 140 * k, .15) * .45) for k in range(4)], brass([(0, .02, .16, .7), (7, .18, .5, .85)], .9) * .24))
fx('steam', .42, .3)(lambda i: add(*[at(q, add(hiss(.17, 500, 5200) * curve(.17, [(0, 0), (.015, 1), (.17, 0)]), drop(112, 62, .05, .16) * .8) * v) for q, v in ((0, 1), (.27, .9), (.48, .8), (.64, .7), (.77, .65), (.88, .6))], at(.98, norm(sum(np.sin(m * TAU * np.cumsum(f * curve(.8, [(0, .9), (.07, 1), (.6, 1), (.8, .86)])) / SR) / m for f in (hz(24), hz(28)) for m in (1, 2, 3)) + hiss(.8, 2000, 8000) * .5) * curve(.8, [(0, 0), (.06, 1), (.5, .7), (.8, 0)]) * .42)))
fx('wheel', .42, .4)(lambda i: add(norm(np.sin(TAU * np.cumsum(curve(1.0, [(0, 170), (.5, 320), (1.0, 210)]) * (1 + .35 * np.sign(np.sin(TAU * np.cumsum(curve(1.0, [(0, 9), (1.0, 26)])) / SR)))) / SR)) * curve(1.0, [(0, 0), (.1, .6), (1.0, 0)]) * .34, whoosh(1.2, [(0, 260), (.55, 1500), (1.2, 400)], curve(1.2, [(0, 0), (.4, 1), (1.2, 0)])) * .8, *[at(q, rock(1.3, .4)) for q in (.08, .30, .48, .63, .76, .87)]))
fx('gears', .40, .35)(lambda i: add(*[at(k * .050, add(modes([1650 * p, 2900 * p, 4700 * p], [.020, .014, .008], [.5, .4, .3], .12), burst(.01, .002, 2500, 10000) * .3) * (.35 + .05 * k)) for k, p in enumerate((1, .84) * 6)], at(.62, clunk() * .5), at(.62, modes([hz(24), hz(24) * 2.76, hz(24) * 5.4], [.8, .4, .2], [.5, .3, .15], 1.6) * .8)))
fx('stow', .38, .4)(lambda i: add(hiss(.26, 1800, 7000) * wobble(.26, 40, .1, 1) * curve(.26, [(0, 0), (.1, 1), (.26, 0)]) * .5, at(.17, clay(.52, 1.8) * .8), at(.24, clay(.58, 1.2) * .35), at(.17, drop(150, 80, .06, .2) * .6)))
fx('scroll', .40, .35)(lambda i: add(hiss(.85, 900, 6500) * wobble(.85, 46, 0, 1) ** 1.6 * curve(.85, [(0, 0), (.12, .8), (.6, 1), (.85, 0)]) * .7, whoosh(.85, [(0, 500), (.6, 1700), (.85, 900)], curve(.85, [(0, 0), (.4, .6), (.85, 0)])) * .5, *[at(q, add(modes([310 * p, 640 * p, 1180 * p], [.06, .04, .02], [.6, .4, .3], .3), rock(1.4, .3)) * v) for q, p, v in ((0, 1, .5), (.80, .88, .9), (.86, 1.1, .5))]))
fx('paper', .12, .1, 3)(lambda i: hiss(.16, 1100, 6000) * wobble(.16, 60, 0, 1) ** 1.5 * curve(.16, [(0, 0), (.04, 1), (.16, 0)]))
fx('break', .46, .35)(lambda i: add(*[at(q, add(burst(.03, .004, 900, 9000), modes([620 * p, 1180 * p, 2050 * p], [.018, .012, .008], [.5, .4, .3], .1)) * v) for q, p, v in zip(np.cumsum(rng.uniform(.015, .07, 11)), rng.uniform(.8, 1.7, 11), rng.uniform(.4, 1, 11))], at(.30, hiss(.5, 1200, 6000) * wobble(.5, 34, 0, 1) ** 2 * curve(.5, [(0, 1), (.5, 0)]) * .4), at(.34, drop(170, 80, .05, .2) * .6)))
fx('star', .34, .7)(lambda i: add(strum([12, 19, 24, 28, 31, 36], .055, 2.0, 1.0) * .7, *[at(.2 + k * .06, modes([hz(s), hz(s) * 2.76], [.5, .2], [.4, .15], 1.0) * .3) for k, s in enumerate((36, 40, 43))]))
fx('blood', .50, .4)(lambda i: add(skin(1.2, .92), at(.20, skin(.8, .84)), at(.34, whoosh(.4, [(0, 400), (.25, 2400), (.4, 900)], curve(.4, [(0, 0), (.22, 1), (.4, 0)])) * .5), at(.52, fade(np.sin(TAU * np.cumsum(500 + 700 * T(.1) / .1) / SR) * np.exp(-T(.1) / .025)) * .4)))
# --- the shop
fx('buy', .44, .35)(lambda i: add(land(2000, .2), at(.10, string(hz(12), 1.5, 1.2)), at(.21, string(hz(16), 1.5, 1.2)), at(.32, string(hz(19), 1.9, 1.3)), at(.32, string(hz(24), 1.9, 1.1) * .6), at(.02, clunk() * .35)))
fx('curse', .36, .7)(lambda i: add(voices([hz(-12), hz(-11), hz(-5), hz(1)], 2.2, curve(2.2, [(0, 0), (.5, 1), (2.2, 0)]), 3, ((420, 0, 1), (800, -4, 1), (2300, -15, 1))), iron(98, 2.2, 1, .2) * .45, at(.1, hiss(1.6, 2500, 7000) * wobble(1.6, 12, 0, 1) ** 2 * curve(1.6, [(0, 0), (.5, .16), (1.6, 0)]))))
fx('feed', .46, .3)(lambda i: add(*[at(q, add(burst(.10, .020, 500, 5000), grit(.12, 160, 900, 6000) * 3, rock(1.5, .5)) * a) for q, a in ((0, 1), (.24, .8), (.45, .7))], at(.62, throat(.6, 74, 52, curve(.6, [(0, 0), (.1, .9), (.6, 0)])))))
fx('grind', .44, .35)(lambda i: add(hiss(1.6, 110, 1100) * wobble(1.6, 26, .3, 1) ** 1.4 * curve(1.6, [(0, 0), (.15, 1), (1.5, 1), (1.6, 0)]) * .5, grit(1.6, 55), at(1.55, rock(.8, 1))))
fx('slot', .44, .3)(lambda i: add(iron(410, .9, .25, .5) * .8, at(.17, iron(365, 1.2, .3, .6)), at(.17, clunk() * .6)))
# --- Hades
def slam():
    f = 138; r = [2.3 * f * q for q in (1.49, 2.09, 2.11, 2.78, 3.93, 5.42, 7.13)]; y = add(iron(f, 3.2), drop(120, 40, .24, 1.2))
    for t, a in ((.085, .42), (.15, .30), (.205, .22), (.25, .15), (.29, .10)): y = add(y, at(t, modes(r, [.2] * 7, [.4, .3, .3, .3, .25, .2, .15], .5) * a), at(t, burst(.04, .008, 900, 8000) * a))
    return y
fx('slam', .85, .4)(lambda i: slam())
fx('growl', .56, .35, 3)(lambda i: throat((2.2, 1.7, 2.6)[i], (66, 72, 60)[i], (49, 55, 46)[i], np.sin(np.pi * np.minimum(1, T((2.2, 1.7, 2.6)[i]) / (2.2, 1.7, 2.6)[i] * 1.02)) ** .7))
fx('inhale', .22, .3, 2)(lambda i: add(whoosh(1.7, [(0, 330), (.9, 720 + 80 * i), (1.7, 520)], curve(1.7, [(0, 0), (.85, 1), (1.6, .3), (1.7, 0)])), throat(1.7, 58, 66, curve(1.7, [(0, 0), (.9, .16), (1.7, 0)]), 22, .1)))
fx('exhale', .34, .35, 2)(lambda i: add(whoosh(2.2, [(0, 620), (.7, 420), (2.2, 240)], curve(2.2, [(0, 0), (.35, 1), (1.2, .7), (2.2, 0)])) * .8, throat(2.2, 60 - 3 * i, 47, curve(2.2, [(0, 0), (.4, .5), (1.4, .35), (2.2, 0)]), 26, .15)))
fx('tap', .28, .35, 4)(lambda i: add(modes([610 * (1 + .05 * i), 1340, 2460], [.022, .014, .008], [.6, .45, .3], .1), drop(190, 95, .03, .1) * .6, burst(.012, .003, 1500, 8000) * .3))
fx('arm', .30, .35)(lambda i: add(whoosh(.8, [(0, 250), (.4, 800), (.8, 400)], curve(.8, [(0, 0), (.3, 1), (.8, 0)])) * .6, *[at(q, iron(rng.uniform(900, 1500), .3, .08, .2) * rng.uniform(.15, .4)) for q in np.sort(rng.uniform(.05, .75, 12))]))
fx('fist', .42, .25)(lambda i: add(*[at(q, soft(chink(rng.uniform(LO, HI), 1, 15)) * a) for q, a in zip(np.sort(rng.uniform(0, .22, 13)), rng.uniform(.3, .9, 13))], at(.17, rock(1.3, .7)), at(.05, hiss(.25, 1500, 5000) * curve(.25, [(0, 0), (.12, .3), (.25, 0)]))))
fx('snuff', .46, .4)(lambda i: add(whoosh(.7, [(0, 1800), (.7, 200)], curve(.7, [(0, 0), (.05, 1), (.7, 0)])), at(.4, whoosh(.6, [(0, 1500), (.6, 200)], curve(.6, [(0, 0), (.05, .8), (.6, 0)])))))
fx('dead', .44, .5)(lambda i: add(norm(sum(np.sin(m * TAU * np.cumsum(curve(1.3, [(0, 330), (1.3, 52)])) / SR) / m for m in range(1, 9))) * curve(1.3, [(0, .8), (1.3, 0)]) * .6, at(.9, rock(.7, .8))))
fx('dread', .46, .35, 2)(lambda i: add(skin(1.2, .80 + .04 * i), at(.19, skin(.7, .76))))
fx('take', .56, .4)(lambda i: add(throat(1.5, 64, 50, curve(1.5, [(0, 0), (.2, 1), (1.5, 0)])), pour(.4, 40, .2).mean(1)[:int(1.0 * SR)][::-1] * .5, at(1.0, rock(.8, 1))))
fx('grab', .85, .3)(lambda i: add(whoosh(.28, [(0, 300), (.26, 2600)], curve(.28, [(0, 0), (.25, 1), (.28, 0)])), at(.25, add(rock(.9, 1.3), burst(.12, .03, 300, 4000), iron(420, .5, .12, .3) * .5))))
@fx('choke', .60, .25)
def _(i): d = 2.7; gag = throat(d, 128, 88, wobble(d, 7, 0, 1) ** 1.5 * curve(d, [(0, .4), (.3, 1), (1.6, .6), (2.7, 0)]), 48, .5, ((520, 12), (1080, 12), (2500, 10))); return add(gag * .8, *[at(q, skin(1, .74) * a) for q, a in ((.1, 1), (.27, .7), (.72, 1), (.89, .7), (1.42, .95), (1.60, .6), (2.25, .8))], grit(d, 26, 300, 1800) * 1.2)
@fx('tartarus', .60, .8)
def _(i): bell = modes([73.4 * r for r in (1, 2, 2.4, 3, 4, 5.33, 6.7, 8.2)], [3.2, 2.6, 2.2, 1.7, 1.2, .8, .5, .3], [.3, .5, .55, .42, .4, .3, .2, .15], 5); return add(bell, voices([hz(-12), hz(-5), hz(0), hz(1), hz(3)], 5, curve(5, [(0, 0), (1.2, 1), (3, .8), (5, 0)]), 3, ((450, 0, 1), (820, -4, 1), (2400, -16, 1))) * .7, at(2.4, bell[:int(2.6 * SR)] * .7 * curve(2.6, [(0, 1), (2.2, 1), (2.6, 0)])[:int(2.6 * SR)]))
@fx('elysium', .62, .7)
def _(i):
    d = 9.0; e = curve(d, [(0, 0), (1.2, 1), (6.5, .8), (9, 0)]); y = add(voices([hz(s) for s in (0, 7, 12, 16, 19)], d, e, 3) * .55, voices([hz(s) for s in (24, 28)], d, curve(d, [(0, 0), (3, 0), (4.4, .7), (9, 0)]), 3) * .3)
    for r, (st, ch) in enumerate(((.2, (0, 7, 12, 16, 19, 24, 28, 31)), (2.0, (5, 9, 12, 17, 21, 24, 29, 33)), (3.8, (0, 7, 12, 16, 19, 24, 28, 36)))): y = add(y, *[at(st + k * .13, string(hz(s), 2.6, 1.1) * .34) for k, s in enumerate(ch)])
    return add(y, at(0, brass([(12, .2, .4, .7), (16, .62, .4, .8), (19, 1.04, 1.6, .9), (24, 3.8, 2.6, .9)], 7) * .16))
# --- double or nothing, the ones he sends, and things you unlock
def recording(name, a, b, speed=1.0):
    """seconds a to b of a recording in tools/samples, in mono, with its steady hiss taken out. A lower speed is deeper and longer, like a bigger animal"""
    s = aud.Sound(os.path.join(HERE, 'samples', name)); r = int(s.specs[0]); x = s.data().astype(float).mean(1); n, h = 2048, 512; w = np.hanning(n + 1)[:n]; x = np.concatenate([np.zeros(n), x, np.zeros(n)])
    F = np.array([np.fft.rfft(x[i:i + n] * w) for i in range(0, len(x) - n, h)]); m = np.abs(F); floor = np.percentile(m[6:-6], 20, axis=0); floor = np.convolve(np.pad(floor, 8, 'edge'), np.ones(17) / 17, 'valid'); g = np.clip((m - 2.2 * floor) / np.maximum(m, 1e-9), .05, 1)
    g = (np.roll(g, 1, 0) + 2 * g + np.roll(g, -1, 0)) / 4; y = np.zeros(len(x)); u = np.zeros(len(x))
    for k, i in enumerate(range(0, len(x) - n, h)): y[i:i + n] += np.fft.irfft(F[k] * g[k]) * w; u[i:i + n] += w * w
    y = (y / np.maximum(u, .1))[n:-n][int(a * r):int(b * r)]; k = int(round(len(y) * SR / r / speed)); return np.fft.irfft(np.fft.rfft(y, len(y) // 2 * 2)[:k // 2 + 1], k // 2 * 2) * SR / r
def pixel(x, rate, bits):
    """sound with big pixels: fewer samples a second and fewer steps of loudness, like an old console"""
    x = norm(eq(x, [(20, 0), (rate * .42, 0), (rate * .55, -40)])); q = 2 ** (bits - 1); return np.round(x[(np.floor(np.arange(len(x)) * rate / SR) * SR / rate).astype(int)] * q) / q
HEADS = [(20.3, 24.2, .88, 2.6), (8.05, 11.6, .78, 2.5), (3.35, 6.4, .97, 1.7)]                # one wolf for each of Cerberus's heads: from, to, speed, when it starts to fade
@fx('howl', .46, .7, 3)
def _(i):                                                                                    # a real wolf, a little pixelated. The crunch comes before the fade, so the end dies away smoothly
    a, b, speed, out = HEADS[i]; x = recording('wolf_howls.ogg', a, b, speed); d = len(x) / SR; x = eq(x, [(150, -40), (330 * min(1, speed), 0), (3200, 0), (7000, -14)]); e = np.sqrt(np.convolve(x ** 2, np.ones(8820) / 8820, 'same')) + 1e-4; x = x / (e / e.max()) ** .5; x = pixel(x, 11025, 6)
    return fade(x * np.interp(T(d)[:len(x)], [0, .10, out, d], [0, 1, .9, 0]), .02, .05)
fx('skull', .74, .55)(lambda i: add(rock(.72, 1.1), modes([73.4 * r for r in (1, 2, 2.4, 3, 4, 5.33)], [1.5, 1.2, 1.0, .7, .5, .3], [.5, .5, .5, .35, .25, .15], 2.0) * .55, at(.02, modes([690, 1240, 2180], [.03, .02, .012], [.6, .5, .3], .12) * .8), whoosh(.9, [(0, 400), (.12, 1900), (.9, 300)], curve(.9, [(0, 0), (.05, 1), (.9, 0)])) * .45))
fx('gulp', .60, .3)(lambda i: add(heap(1.5, lambda t: 46 * min(1, .3 + t)).mean(1)[:int(1.9 * SR)] * curve(1.9, [(0, .5), (1.3, 1), (1.55, .8), (1.9, 0)])[:int(1.9 * SR)] * .9, whoosh(1.9, [(0, 260), (1.3, 1500), (1.9, 200)], curve(1.9, [(0, 0), (1.35, 1), (1.9, 0)])) * .5, throat(1.9, 52, 74, curve(1.9, [(0, 0), (1.2, .7), (1.9, 0)]), 30, .25) * .6, at(1.62, rock(.7, 1.2))))
fx('furies', .34, .6)(lambda i: add(*[at(q, norm(sum(np.sin(m * TAU * np.cumsum(f * curve(.75, [(0, 1.25), (.1, 1.4), (.75, .8)]) * (1 + .03 * np.sin(TAU * 27 * T(.75)))) / SR) / m for m in (1, 2, 3, 4))) * curve(.75, [(0, 0), (.06, 1), (.35, .5), (.75, 0)]) * .4) for q, f in ((0, 740), (.07, 880), (.13, 1046))], whoosh(.8, [(0, 2600), (.8, 500)], curve(.8, [(0, 0), (.06, 1), (.8, 0)])) * .5, skin(.9, .8) * .8))
fx('trouble', .66, .7)(lambda i: add(skin(1.3, .72), at(.22, skin(1.3, .72)), at(.50, add(iron(98, 3.0, 1.0, .5), skin(1.4, .66))), at(.50, voices([hz(-12), hz(-11), hz(-5)], 2.6, curve(2.6, [(0, 0), (.3, 1), (2.6, 0)]), 3, ((450, 0, 1), (820, -4, 1), (2400, -16, 1))) * .55)))
fx('unlock', .36, .5)(lambda i: add(iron(880, .5, .10, .25) * .4, at(.07, tick(1.3)), *[at(.12 + k * .065, string(hz(s), 1.5, 1.2) * .5) for k, s in enumerate((12, 16, 19, 24, 28))], at(.44, clink(3100, .5, .3) * .35)))
# --- the room
@fx('fire', .11, 0)
def _(i):                                                                                    # six seconds, made to loop
    n = 6 * SR; t = T(6); sway = .7 + .15 * np.sin(TAU * t / 6 * 5) + .15 * np.sin(TAU * t / 6 * 13 + 1); return add(eq(rng.standard_normal(n), [(40, -20), (90, 0), (420, 0), (1400, -20), (6000, -34), (15000, -60)], True) * sway)
@fx('wind', .12, 0)
def _(i): n = 12 * SR; t = T(12); w = lambda k, p: .5 + .5 * np.sin(TAU * t / 12 * k + p); return eq(rng.standard_normal(n), [(90, -30), (240, 0), (420, 0), (1100, -34)], True) * w(2, 0) ** 2 * .7 + eq(rng.standard_normal(n), [(250, -34), (560, 0), (760, 0), (2200, -40)], True) * w(3, 2) ** 3 * .6
fx('pop', .12, .2, 6)(lambda i: add(burst(.03, rng.uniform(.001, .005), rng.uniform(900, 2500), rng.uniform(5000, 12000)), at(rng.uniform(.004, .03), burst(.02, .002, 2000, 9000) * .5)))
fx('drip', .09, 1.0, 3)(lambda i: fade(np.sin(TAU * np.cumsum((760 + 130 * i) + 900 * T(.09) / .09) / SR) * np.exp(-T(.09) / .022)))
fx('chain', .07, .7, 3)(lambda i: add(*[at(q, modes([f, f * 1.51, f * 2.63, f * 4.1], [.09, .07, .04, .02], [.5, .4, .3, .2], .35) * a) for q, f, a in zip(np.cumsum(rng.uniform(.03, .16, 6)), rng.uniform(900, 1900, 6), rng.uniform(.3, 1, 6))]))
# the Oracle: fired clay on marble, bones in a hand, and a voice that is mostly breath
@fx('anvil', .74, .5, 2)
def _(i):                                                                                    # a big hammer on a big anvil: a thump you feel, a hard crack, a ring with some body to it, then the hammer hopping on the steel
    p = 1 - .035 * i; hit = lambda v, r: add(modes([212 * p, 418 * p, 655 * p, 1012 * p, 1530 * p, 2290 * p, 2304 * p, 3390 * p, 4710 * p, 6240 * p], [.16 * r, .30 * r, .46 * r, .72 * r, .80 * r, .62 * r, .60 * r, .38 * r, .22 * r, .12 * r], [.55, .50, .52, .60, .46, .30, .28, .17, .10, .06], 2.4), burst(.05, .006, 900, 9000) * .9) * v
    return add(drop(150, 46, .16, .7) * 1.3, drop(74, 38, .24, .8) * .8, hit(1, 1), burst(.10, .022, 200, 2600) * .9, at(.27, hit(.17, .5)), at(.43, hit(.085, .4)), at(.53, hit(.04, .35)))
@fx('whoosh', .46, .55)
def _(i): d = 1.25; return add(whoosh(d, [(0, 140), (.35, 900), (.52, 2100), (.75, 700), (d, 200)], curve(d, [(0, 0), (.30, .45), (.50, 1), (.66, .5), (d, 0)])), whoosh(d, [(0, 60), (.5, 210), (d, 70)], curve(d, [(0, 0), (.45, .9), (d, 0)])) * .8, at(.46, norm(voices([hz(-12), hz(-5), hz(0)], 1.1, curve(1.1, [(0, 0), (.15, 1), (1.1, 0)]))) * .30))
def clay(p=1.0, ring=1.0): return add(modes([1180 * p, 1960 * p, 3150 * p, 4420 * p, 6300 * p, 8100 * p], [.050 * ring, .042 * ring, .032 * ring, .022 * ring, .014, .010], [.5, .55, .42, .32, .2, .12], .32), drop(260 * p, 150 * p, .018, .08) * .5, burst(.02, .004, 1800, 10000) * .3)
def knuck(p=1.0): return add(modes([690 * p, 1240 * p, 2180 * p, 3560 * p, 5200 * p], [.016, .013, .010, .007, .004], [.6, .55, .4, .28, .16], .10), burst(.012, .0025, 1200, 7000) * .22)
def whisper(d, env): return norm(eq(hiss(d, 500, 7000), [(300, -20), (900, 0), (1500, -7), (2700, 1), (4200, -6), (9000, -20)]) * wobble(d, 13, .05, 1) ** 1.6) * env
fx('shard', .34, .35, 3)(lambda i: add(clay(rng.uniform(.86, 1.14)), at(.075, clay(rng.uniform(1.0, 1.2), .7) * .35), at(.125, clay(rng.uniform(1.0, 1.25), .5) * .15)))
fx('lift', .26, .45)(lambda i: add(grit(.30, 90, 1500, 7000) * curve(.30, [(0, 0), (.05, 1), (.30, 0)]) * 1.4, at(.10, clay(1.3, 1.6) * .35), whisper(.8, curve(.8, [(0, 0), (.15, .8), (.8, 0)])) * .5))
fx('oracle', .42, .8)(lambda i: add(voices([hz(-12), hz(-5), hz(2), hz(3)], 3.0, curve(3.0, [(0, 0), (.9, 1), (1.7, .7), (3.0, 0)]), 3, ((380, 0, 1), (820, -7, 1), (2500, -18, 1)), .010) * .55, whisper(2.6, curve(2.6, [(0, 0), (.5, 1), (1.6, .6), (2.6, 0)])) * .6))
fx('omen', .52, .6)(lambda i: add(clay(.72, 1.5), burst(.12, .030, 700, 7000) * .6, drop(120, 55, .22, .7) * .7, *[at(.10 + k * .075, modes([hz(24 + q), hz(24 + q) * 2.01, hz(24 + q) * 3.9], [.55, .30, .12], [.5, .25, .12], 1.3) * (.34 + k * .05)) for k, q in enumerate((0, 3, 7, 10, 15))], at(.05, whisper(1.6, curve(1.6, [(0, 0), (.2, 1), (1.6, 0)])) * .5)))
fx('bones', .34, .4, 2)(lambda i: add(*[at(q, knuck(p) * a) for q, p, a in zip(np.cumsum(rng.uniform(.025, .085, 9)), rng.uniform(.8, 1.35, 9), np.linspace(1, .35, 9))]))
fx('luck', .30, .35)(lambda i: add(knuck(1.0), at(.012, modes([hz(24), hz(31), hz(36) * 1.003], [.16, .13, .09], [.4, .3, .2], .5) * .6)))

# ---------- music: D Hijaz (D Eb F# G A Bb C) in seven beats, 3 + 2 + 2 ----------
E = .24; BAR = 7 * E; PAD = .1
CH = {'D': (-12, 0, 7, 12, 16), 'C': (-14, -2, 1, 5, 13), 'G': (-7, 5, 8, 12, 17), 'E': (-11, 1, 5, 8, 13)}; BLOCKS = 'DDGDDGGD'; HARM = {'D': 'DDCD', 'G': 'GGED'}
SCALE = [0, 1, 4, 5, 7, 8, 10]; step = lambda s, k: (lambda i: 12 * (i // 7) + SCALE[i % 7])(s // 12 * 7 + SCALE.index(s % 12) + k)     # k notes up the scale
_c = {}
def note(s, d, v, kind):
    k = (s, d, round(v, 1), kind, rng.integers(3));
    if k not in _c: _c[k] = string(hz(s), d, v, kind)
    return _c[k]
class Loop:
    """a stretch of music that ends where it starts: whatever rings past the end comes back in at the front"""
    def __init__(s, bars, wrap=True, tail=0): s.n = int(round((bars * BAR + tail) * SR)); s.dry = np.zeros((s.n, 2)); s.wet = np.zeros((s.n, 2)); s.wrap = wrap
    def put(s, t, x, g, pan=0, room=.3):
        i = int(round(t * SR)); a = (pan + 1) * np.pi / 4
        while len(x):
            i %= s.n; k = min(len(x), s.n - i)
            for c, w in ((0, np.cos(a)), (1, np.sin(a))): s.dry[i:i + k, c] += x[:k] * g * w * 1.3; s.wet[i:i + k, c] += x[:k] * g * w * 1.3 * room
            if not s.wrap: break
            x = x[k:]; i += k
    def done(s):
        out = np.zeros_like(s.dry); k = T(2.4)
        for c in (0, 1):
            ir = sum(eq(rng.standard_normal(len(k)), p) * np.exp(-6.9 * k / r) for p, r in (([(60, -20), (160, 0), (500, 0), (1100, -40)], 2.2), ([(200, -40), (600, 0), (2200, 0), (4500, -40)], 1.7), ([(1800, -40), (3500, -5), (8000, -10), (16000, -40)], .9))); ir[:int(.014 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum()); m = s.n if s.wrap else s.n + len(ir); q = np.zeros(m); q[:len(ir)] = ir[:m]; out[:, c] = s.dry[:, c] + np.fft.irfft(np.fft.rfft(s.wet[:, c], m) * np.fft.rfft(q), m)[:s.n]
        if not s.wrap: out[-SR // 2:] *= np.linspace(1, 0, SR // 2)[:, None]; out[:400] *= np.linspace(0, 1, 400)[:, None]
        return out
def base():
    m = Loop(32); n = m.n; t = np.arange(n) / SR; L = n / SR
    for s, g, p in ((-12, .045, -.25), (-5, .030, .25), (0, .020, 0)):                          # a low held note, never quite still
        for k in range(1, 15): f = round(hz(s) * k * L) / L; w = .6 + .4 * np.sin(TAU * t / L * rng.integers(2, 9) + rng.uniform(0, 6)); m.put(0, np.sin(TAU * f * t + rng.uniform(0, 6)) * w / k ** 1.15, g, p + rng.uniform(-.2, .2), .4)
    for b in range(32):
        ch = CH[HARM[BLOCKS[b // 4]][b % 4]]; pat = (((0, 0, 1), (2, 3, .7), (3, 2, .85), (4, 4, .6), (5, 3, .8), (6, 2, .55)), ((0, 0, 1), (1, 2, .5), (3, 3, .85), (5, 4, .8), (6, 3, .5)), ((0, 0, 1), (3, 2, .8), (4, 3, .6), (5, 4, .8)), ((0, 0, 1), (2, 2, .6), (3, 4, .85), (5, 2, .75), (6, 3, .6)))[b % 4]
        for e, i, v in pat: m.put((b * 7 + e) * E + rng.uniform(0, .010), note(ch[i], 2.2, .8 + .4 * v, 'lyre'), .20 * v, -.3 + .15 * i, .45)
        m.put((b * 7) * E, skin(1, .95), .13, 0, .35)
        for e, v in ((3, .055), (5, .06)) + (((6, .03),) if b % 2 else ()): m.put((b * 7 + e) * E, tek(1), v, .3, .5)
        if b % 8 == 7: m.put((b * 7 + 5) * E, zill(1.4, .92), .018, .5, .8)
    return m.done()
def tense():
    m = Loop(16)
    for b in range(16):
        for e, s in enumerate(((-12, -12, -11, -12, -5, -12, -11), (-12, -12, -8, -7, -8, -11, -12))[b % 2]): v = 1 if e in (0, 3, 5) else .6; x = string(hz(s), .5, 1.1 * v + .3, 'bouz'); m.put((b * 7 + e) * E, x * np.exp(-T(.5) / .13), .24 * v, -.15, .2); m.put((b * 7 + e) * E, note(s + 12, .5, .9, 'bouz') * np.exp(-T(.5) / .10), .10 * v, .2, .2)
        for e, v, k in ((0, .40, 0), (2, .10, 1), (3, .22, 1), (4, .08, 1), (5, .24, 1), (6, .12, 1)) + (((1, .14, 0), (4.5, .12, 1), (6.5, .16, 1)) if b % 4 == 3 else ()): m.put((b * 7 + e) * E, tek(1) if k else skin(1, .9), v, .25 * k, .3)
        for e in (0, 3, 5): m.put((b * 7 + e) * E, zill(.5, 1.05), .014 + .001 * b, -.5, .5)
    t = np.arange(m.n) / SR; L = m.n / SR; sw = np.sin(np.pi * t / L) ** 2
    for s in (24, 25): f = round(hz(s) * L) / L; m.put(0, sum(np.sin(TAU * f * k * t + k) / k ** 1.3 for k in range(1, 7)) * sw * (.6 + .4 * np.sin(TAU * t / L * 188)), .014, .6 - (s - 24) * 1.2, .8)
    return m.done()
def sing(kind, notes, trem=(), par=False, g=.30):
    """a tune of four bars with room to ring out. (start, note, length) in beats; the ones in trem are played as a bouzouki tremolo"""
    m = Loop(4, False, 2.6)
    if kind == 'reed':
        run = []
        for e, s, ln in notes: st = e * E; run += [(step(s, 1), st, .07, .8), (s, st + .07, ln * E - .07, 1)] if ln >= 2 else [(s, st, ln * E, .85)]
        m.put(0, reed(run, 4 * BAR + .3), g * .55, .12, .5); return m.done()
    for k, (e, s, ln) in enumerate(notes):
        for q, gg, pan in ((s, 1, -.12),) + (((step(s, 2), .7, .22),) if par else ()):
            if k in trem and kind == 'bouz':
                r = np.arange(0, ln * E - .02, .062)
                for j, u in enumerate(r): m.put(e * E + u + rng.uniform(0, .004), note(q, .7, 1.0, kind) * np.exp(-T(.7) / .22), g * gg * (.42 + .30 * np.sin(np.pi * (j + .5) / len(r))) * (1 if j % 2 else .85), pan, .35)
            else:
                if ln >= 2 and kind == 'bouz' and k % 2 == 0: m.put(e * E - .055, note(step(q, 1), .25, 1, kind), g * gg * .5, pan, .3)
                m.put(e * E, note(q, 1.9 if kind == 'lyre' else 1.5, 1.2, kind), g * gg, pan, .4)
    return m.done()
TUNES = {
 'tuneD1': lambda: sing('bouz', [(.3, 12, 2.7), (3, 19, 2), (5, 17, 2), (7, 16, 1), (8, 17, 1), (9, 16, 1), (10, 13, 2), (12, 12, 2), (14, 13, 3), (17, 10, 2), (19, 13, 2), (21, 12, 6)], (11,)),
 'tuneD2': lambda: sing('reed', [(0, 19, 5), (5, 20, 1), (6, 19, 1), (7, 17, 3), (10, 16, 2), (12, 13, 2), (14, 10, 3), (17, 13, 4), (21, 12, 6)]),
 'tuneD3': lambda: sing('bouz', [(0, 12, 1), (1, 13, 1), (2, 16, 1), (3, 17, 2), (5, 19, 2), (7, 20, 1), (8, 19, 1), (9, 17, 1), (10, 16, 2), (12, 17, 2), (14, 17, 1), (15, 13, 1), (16, 10, 1), (17, 13, 2), (19, 10, 2), (21, 12, 6)], (15,), True, .24),
 'tuneD4': lambda: sing('lyre', [(0, 24, 3), (3, 22, 2), (5, 20, 2), (7, 19, 7), (14, 17, 3), (17, 13, 4), (21, 16, 7)]),
 'tuneG1': lambda: sing('bouz', [(.3, 17, 2.7), (3, 20, 2), (5, 24, 2), (7, 22, 1), (8, 20, 1), (9, 19, 1), (10, 20, 4), (14, 20, 1), (15, 19, 1), (16, 17, 1), (17, 19, 2), (19, 17, 2), (21, 16, 3), (24, 13, 1), (25, 12, 3)], (6, 14)),
 'tuneG2': lambda: sing('reed', [(0, 24, 6), (6, 22, 1), (7, 20, 3), (10, 19, 2), (12, 17, 2), (14, 20, 3), (17, 17, 2), (19, 13, 2), (21, 16, 2), (23, 13, 1), (24, 12, 4)]),
 'tuneG3': lambda: sing('bouz', [(0, 20, 7), (7, 17, 7), (14, 17, 4), (18, 13, 3), (21, 12, 6)], (0, 1, 2, 3, 4), True, .24)}

# ---------- writing ----------
def mp3(x, rate):
    x = np.atleast_2d(x.T).T.astype(np.float32); p = os.path.join(TMP, 'a.mp3'); aud.Sound.buffer(np.ascontiguousarray(x), SR).write(p, SR, aud.CHANNELS_STEREO if x.shape[1] == 2 else aud.CHANNELS_MONO, aud.FORMAT_FLOAT32, aud.CONTAINER_MP3, aud.CODEC_MP3, rate); return open(p, 'rb').read()
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); PHONE = [(90, -60), (350, 0), (20000, 0)]
def bright(x): X = np.abs(np.fft.rfft(x)) ** 2; return (X * np.fft.rfftfreq(len(x), 1 / SR)).sum() / X.sum()
def write(name, js): os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, name + '.js'); open(p + '.part', 'w').write(js); os.replace(p + '.part', p); print('SAY wrote %s.js, %.2f MB' % (name, len(js) / 1048576), flush=True)
def do_fx(only, keep=False):
    pack, meta, secs = {}, {}, 0
    for name, (f, v, room, n) in FX.items():
        if only and name not in only: continue
        for i in range(n):
            x = np.nan_to_num(f(i)); loop = name in ('reel', 'fire', 'wind'); x = x / np.abs(x).max() * .89; two = x.ndim == 2
            if not loop: last = np.nonzero(np.abs(x) > .0025)[0].max() + 400; x = fade(x[:last], .0003, min(.03, last / SR * .2))
            else: k = int(PAD * SR); x = np.concatenate([x[-k:], x, x[:k]])                    # a little more on both ends, so the loop points never touch the edge of the file
            key = name + (str(i + 1) if n > 1 else ''); secs += len(x) / SR; pack[key] = mp3(x, 160000 if name == 'jackpot' else 128000 if two else 96000); meta[key] = [v, room] + ([round((len(x) - 2 * k) / SR, 5)] if loop else []); head = (x.mean(1) if two else x)[:int(.4 * SR)]
            print('SAY %-9s %5.2f s %4d KB  loud %4.0f phone %4.0f  bright %5.0f Hz' % (key, len(x) / SR, len(pack[key]) // 1024, db(head * v), db(eq(head * v, PHONE)), bright(x.mean(1) if two else x)), flush=True)
    print('SAY %d sounds, %.0f s' % (len(pack), secs))
    if keep:
        import re
        old = open(os.path.join(OUT, 'fx.js')).read(); m = re.search(r'SOUND\.pack\((\{.*?\}),\{\n', old); was = json.loads(m.group(1)); data = dict(re.findall(r'"(\w+)":"([^"]+)"', old[m.end():])); assert set(was) == set(data), 'fx.js is not as expected'
        for k in [k for k in was if k not in pack and k not in FX.keys() - only and any(re.fullmatch(re.escape(n) + r'\d?', k) for n in only)]: del was[k], data[k]     # a sound that now has more or fewer takes
        was.update(meta); data.update({k: base64.b64encode(b).decode() for k, b in pack.items()}); write('fx', '// written by tools/sounds.py: [loudness, room, loop length]\nSOUND.pack(%s,{\n%s});\n' % (json.dumps(was, separators=(',', ':')), ',\n'.join('"%s":"%s"' % q for q in data.items())))
    elif not only: write('fx', '// written by tools/sounds.py: [loudness, room, loop length]\nSOUND.pack(%s,{\n%s});\n' % (json.dumps(meta, separators=(',', ':')), ',\n'.join('"%s":"%s"' % (k, base64.b64encode(b).decode()) for k, b in pack.items())))
def do_music():
    parts = {'base': base(), 'tense': tense()}; parts.update({k: f() for k, f in TUNES.items()}); meta, pack = {'bar': BAR, 'pad': PAD, 'blocks': BLOCKS}, {}; k = int(PAD * SR)
    for name, x in parts.items():
        peak = np.abs(x).max(); L = len(x) / SR; x = x / peak * .85; x = np.concatenate([x[-k:], x, x[:k]]) if name in ('base', 'tense') else np.concatenate([np.zeros((k, 2)), x]); pack[name] = mp3(x, 128000); meta[name] = [round(float(peak / .85), 4), 0] + ([round(L, 6)] if name in ('base', 'tense') else []); mono = x.mean(1) * peak / .85
        print('SAY %-7s %6.2f s %4d KB  loud %4.0f phone %4.0f, was %.2f at its loudest, seam %.4f' % (name, L, len(pack[name]) // 1024, db(mono), db(eq(mono, PHONE)), peak, np.abs(x[k] - x[k - 1]).max()), flush=True)
    write('music', '// written by tools/sounds.py\nSOUND.pack(%s,{\n%s});\n' % (json.dumps(meta, separators=(',', ':')), ',\n'.join('"%s":"%s"' % (k, base64.b64encode(b).decode()) for k, b in pack.items())))
args = sys.argv[sys.argv.index('--') + 1:]
do_music() if args[0] == 'music' else do_fx(set(args[1:]), args[0] == 'add')
print('ALLOK', flush=True)
