# The three songs of January 2027, built with the instruments in sounds.py. The first song is still in sounds.py.
# blender --background --factory-startup --python tools/songs.py -- ferry      writes sounds/song_ferry.js (also: feast, gates)
import os, sys, re
HERE_ = os.path.dirname(os.path.abspath(__file__)); NAME = sys.argv[-1]; P_ = os.path.join(HERE_, 'sounds.py')
__file__ = P_; exec(open(P_, encoding='utf8').read().split('\nargs = sys.argv')[0]); rng = np.random.default_rng(23)

def held(m, parts):
    """low notes that never stop, never quite still"""
    n = m.n; t = np.arange(n) / SR; L = n / SR
    for s, g, p in parts:
        for k in range(1, 13): f = round(hz(s) * k * L) / L; w = .6 + .4 * np.sin(TAU * t / L * rng.integers(2, 9) + rng.uniform(0, 6)); m.put(0, np.sin(TAU * f * t + rng.uniform(0, 6)) * w / k ** 1.15, g, p + rng.uniform(-.2, .2), .4)
def short(s, d, v, kind, k): return note(s, d, v, kind) * np.exp(-T(d) / k)
def tune(kind, notes, g):
    """tunes for the instruments sing() does not have"""
    m = Loop(4, False, 2.6)
    if kind == 'brass':
        run = [(s, e * E, ln * E * .95, .95 if ln > 2 else .8) for e, s, ln in notes]; m.put(0, norm(brass(run, 4 * BAR + .5)), g, -.1, .55); m.put(0, norm(brass([(s - 12, *q) for s, *q in run], 4 * BAR + .5)), g * .55, .25, .55)
    else:
        for e, s, ln in notes: d = ln * E + .5; m.put(e * E, voices([hz(s), hz(s - 12)], d, curve(d, [(0, 0), (.16, 1), (ln * E, .85), (d, 0)]), 4, ((560, 0, 1), (980, -4, 1), (2500, -14, 1))), g, 0, .7)
    return m.done()

if NAME == 'ferry':      # G minor out of the same notes, six slow beats: pull and glide
    E = .34; BAR = 6 * E; SCALE = [0, 1, 4, 5, 7, 8, 10]; BLOCKS = 'ABAB'; HARM = {'A': 'GECD', 'B': 'GCDG'}; CH = {'G': (-7, 0, 5, 8, 12), 'E': (-11, -4, 1, 5, 8), 'C': (-14, -2, 1, 5, 10), 'D': (-12, 0, 4, 7, 10)}
    def base():
        m = Loop(16); held(m, ((-12, .040, -.25), (0, .022, .2))); oar = [whoosh(1.5, [(0, 260), (.45, 850), (1.5, 320)], curve(1.5, [(0, 0), (.35, 1), (.8, .45), (1.5, 0)])) for _ in range(3)]; oar = [norm(x) for x in oar]; drip = [norm(FX['drip'][0](i)) for i in range(FX['drip'][3])]
        for b in range(16):
            ch = CH[HARM[BLOCKS[b // 4]][b % 4]]
            for e, i, v in (((0, 0, 1), (1, 2, .5), (2, 3, .62), (3, 4, .85), (4, 3, .52), (5, 2, .45)), ((0, 0, 1), (2, 2, .55), (3, 3, .8), (4, 4, .6)))[b % 2]: m.put((b * 6 + e) * E + rng.uniform(0, .014), note(ch[i], 2.6, .75 + .4 * v, 'lyre'), .21 * v, -.3 + .15 * i, .55)
            m.put(b * BAR, skin(1.1, .74), .19, 0, .5); m.put((b * 6 + 3) * E, skin(.8, .86), .055, .15, .5); m.put((b * 6 + 5) * E, tek(1), .022, .3, .6)
            m.put(b * BAR - .10, oar[b % 3], .050, (-.45, .45)[b % 2], .5); m.put((b * 6 + 3.15) * E, modes([196, 311, 523], [.06, .045, .025], [.6, .45, .25], .25), .040, (-.4, .4)[b % 2], .5)
            if b % 2: m.put((b * 6 + rng.choice([1.5, 2.5, 4.3])) * E, drip[rng.integers(len(drip))], .045, rng.uniform(-.7, .7), 1.6)
        return m.done()
    def tense():
        m = Loop(8)
        for b in range(8):
            r = CH[HARM[BLOCKS[b // 4]][b % 4]][0]
            for e in range(6): s = r + 12 if e in (2,) else step(r, 1) if e == 5 else r; v = 1 if e in (0, 3) else .6; m.put((b * 6 + e) * E, string(hz(s), .6, 1.0 * v + .3, 'bouz') * np.exp(-T(.6) / .16), .25 * v, -.15, .25); m.put((b * 6 + e) * E, short(s + 12, .5, .9, 'bouz', .11), .09 * v, .2, .25)
            for e, v, k in ((0, .30, 0), (1.5, .10, 0), (2, .09, 1), (3, .24, 0), (4, .08, 1), (5, .13, 1), (5.5, .10, 1)): m.put((b * 6 + e) * E, tek(1) if k else skin(1, .84), v, .25 * k, .35)
        return m.done()
    TUNES = {'tuneA1': lambda: sing('reed', [(0, 12, 3), (3, 17, 3), (6, 20, 4), (10, 19, 1), (11, 17, 1), (12, 22, 3), (15, 20, 1), (16, 19, 1), (17, 17, 1), (18, 19, 3), (21, 16, 3)], g=.34), 'tuneB1': lambda: sing('reed', [(0, 17, 4), (4, 19, 1), (5, 20, 1), (6, 22, 3), (9, 20, 1), (10, 19, 1), (11, 17, 1), (12, 19, 3), (15, 16, 2), (17, 19, 1), (18, 17, 6)], g=.34),
             'tuneA2': lambda: sing('lyre', [(0, 24, 3), (3, 20, 3), (6, 25, 4), (10, 24, 1), (11, 22, 1), (12, 22, 3), (15, 25, 3), (18, 24, 3), (21, 19, 2), (23, 16, 1)], g=.34), 'tuneB2': lambda: sing('reed', [(0, 24, 5), (5, 22, 1), (6, 22, 3), (9, 17, 3), (12, 19, 1), (13, 20, 1), (14, 19, 2), (16, 16, 2), (18, 17, 6)], g=.32)}
elif NAME == 'feast':    # D Hijaz, the dark Greek one. A four to dance to, but down in the pit
    E = .236; BAR = 8 * E; SCALE = [0, 1, 4, 5, 7, 8, 10]; BLOCKS = 'ABAB'; HARM = {'A': 'DCGD', 'B': 'GDCD'}; CH = {'D': (-12, 0, 4, 7, 12), 'C': (-14, -2, 1, 5, 10), 'G': (-7, 5, 8, 12, 17)}
    def clap(): return norm(add(*[at(rng.uniform(0, .016), burst(.09, rng.uniform(.007, .014), 750, 2900) * rng.uniform(.4, 1)) for _ in range(6)], modes([880, 1240, 1710], [.012, .010, .007], [.4, .4, .3], .08) * .5))
    def shake(p=1.): return norm(add(zill(.25, .8 * p) * np.exp(-T(.25) / .045), burst(.10, .022, 3500, 9000) * .5))
    def base():
        m = Loop(16); held(m, ((-12, .042, -.2), (0, .016, .2))); jing = [shake(p) for p in (.94, 1, 1.05)]
        for b in range(16):
            ch = CH[HARM[BLOCKS[b // 4]][b % 4]]; t = b * BAR
            for e, i, v in ((0, 0, 1), (4, 1 if ch[1] - ch[0] == 12 else 0, .75)) + (((7, 0, .5),) if b % 2 else ()): m.put(t + e * E, short(ch[i], 1.2, 1.15, 'bouz', .30), .30 * v, -.1, .2); m.put(t + e * E, short(ch[i] + 12, 1.0, 1, 'lyre', .28), .16 * v, -.1, .2)
            for e, v in ((2, 1), (3, .42), (6, .95), (7, .5)):                                      # the strum on the off beats
                for j, s in enumerate(ch[2:] if e % 2 == 0 else ch[:1:-1]): m.put(t + e * E + j * .009 + rng.uniform(0, .004), short(s, 1.2, .8 + .3 * v, 'lyre', .20), .150 * v, .35 - .1 * j, .3)
            for e, i in ((0, 3), (1, 4), (4, 3), (5, 2)): m.put(t + e * E + rng.uniform(0, .006), note(ch[i] + 12, 1.4, .8, 'lyre'), .075, -.45, .4)
            for e, v, k in ((0, .24, 0), (3, .13, 1), (4, .17, 0), (5, .06, 1), (6, .13, 1)) + (((7, .10, 1), (7.5, .12, 1)) if b % 4 == 3 else ()): m.put(t + e * E, tek(1) if k else skin(1.1, .84), v, .2 * k, .4)
            for e in range(8): m.put(t + e * E, jing[rng.integers(3)], 0.021 if e % 2 else .012, .5, .4)
            if b % 8 == 7:
                for q in np.arange(4, 8, .5): m.put(t + q * E, jing[1], .018 + .006 * (q - 4), .5, .4)
        return m.done()
    def tense():
        m = Loop(8); jing = [shake(p) for p in (.94, 1, 1.05)]
        for b in range(8):
            r = CH[HARM[BLOCKS[b // 4]][b % 4]][0]; t = b * BAR
            for e in range(8): s = (r, r, r + 12, r, r, r, step(r, 1), r + 12)[e]; v = 1 if e in (0, 3, 6) else .62; m.put(t + e * E, string(hz(s), .5, v + .3, 'bouz') * np.exp(-T(.5) / .11), .25 * v, -.15, .2); m.put(t + e * E, short(s + 12, .5, .9, 'bouz', .09), .11 * v, .2, .2)
            for q in range(16): v = (.20, .05, .07, .10, .06, .05, .17, .06, .16, .05, .07, .10, .14, .06, .12, .10)[q]; k = q in (0, 6, 8, 12); m.put(t + q * E / 2, skin(1, .92) if k else tek(1), v * (1.35 if k else .8), 0 if k else .3, .3)
            for q in range(16): m.put(t + q * E / 2, jing[q % 3], .016, -.5, .4)
        return m.done()
    a1 = [(0, 16, 1), (1, 17, 1), (2, 19, 2), (4, 24, 1), (5, 22, 1), (6, 19, 2), (8, 17, 1), (9, 16, 1), (10, 13, 2), (12, 17, 1), (13, 16, 1), (14, 13, 1), (15, 10, 1), (16, 12, 1), (17, 13, 1), (18, 17, 2), (20, 20, 1), (21, 19, 1), (22, 17, 2), (24, 16, 1), (25, 19, 1), (26, 16, 1), (27, 13, 1), (28, 12, 4)]
    b1 = [(0, 20, 2), (2, 20, 1), (3, 22, 1), (4, 24, 2), (6, 20, 2), (8, 19, 2), (10, 16, 1), (11, 17, 1), (12, 19, 3), (15, 17, 1), (16, 17, 1), (17, 16, 1), (18, 13, 1), (19, 16, 1), (20, 17, 2), (22, 13, 2), (24, 12, 1), (25, 13, 1), (26, 16, 1), (27, 13, 1), (28, 12, 4)]
    TUNES = {'tuneA2': lambda: sing('bouz', a1, (), True, .27), 'tuneB1': lambda: sing('bouz', b1, (), True, .27), 'tuneA1': lambda: sing('reed', [(0, 24, 3), (3, 22, 1), (4, 20, 1), (5, 22, 1), (6, 24, 2), (8, 22, 3), (11, 20, 1), (12, 19, 2), (14, 17, 2), (16, 20, 3), (19, 19, 1), (20, 17, 1), (21, 19, 1), (22, 20, 2), (24, 19, 1), (25, 17, 1), (26, 16, 2), (28, 12, 4)], g=.32),
             'tuneB2': lambda: sing('bouz', [(0, 17, 4), (4, 20, 4), (8, 19, 6), (14, 16, 2), (16, 17, 3), (19, 16, 1), (20, 13, 4), (24, 12, 2), (26, 16, 2), (28, 12, 4)], (0, 1, 2, 4, 6, 9), True, .27)}
else:                    # D Hijaz down low, a slow march
    E = .30; BAR = 8 * E; SCALE = [0, 1, 4, 5, 7, 8, 10]; BLOCKS = 'ABAB'; HARM = {'A': 'DDED', 'B': 'GECD'}; CH = {'D': (-12, 0, 7, 12, 16), 'E': (-11, 1, 5, 8, 13), 'G': (-7, 5, 8, 12, 17), 'C': (-14, -2, 5, 10, 13)}; LOW = {'D': (-12, -5, 0), 'E': (-11, -4, 1), 'G': (-7, 0, 5), 'C': (-14, -2, 5)}
    def war(p=1.): return norm(add(skin(1.25, .62 * p), drop(98 * p, 42 * p, .36, 1.2, .05) * .9, burst(.10, .020, 160, 2000) * .5))
    def base():
        m = Loop(16); held(m, ((-12, .046, -.2), (0, .018, .2))); drums = [war(p) for p in (.97, 1, 1.04)]; d = BAR + 1.1; dead = {c: voices([hz(s) for s in LOW[c]], d, curve(d, [(0, 0), (.45, 1), (BAR, .8), (d, 0)]), 3, ((480, 0, 1), (830, -4, 1), (2400, -16, 1))) for c in LOW}; chain = [norm(FX['chain'][0](i)) for i in range(3)]; anvil = modes([293, 471, 742, 1163, 1690, 2520], [1.0, .75, .5, .32, .2, .12], [.5, .45, .42, .28, .16, .08], 2.0)
        for b in range(16):
            c = HARM[BLOCKS[b // 4]][b % 4]; r = CH[c][0]; t = b * BAR; m.put(t - .05, dead[c], .125, (-.12, .12)[b % 2], .75)
            for e, v in (((0, 1), (3, .5), (4, .82), (6, .45)), ((0, 1), (2, .4), (3, .55), (4, .85), (6, .5), (6.5, .35), (7, .6)))[b % 2]: m.put(t + e * E, drums[rng.integers(3)], .40 * v, rng.uniform(-.2, .2), .5)
            for e, v in ((2, .05), (5, .06), (7, .07)): m.put(t + e * E, tek(1), v, .35, .5)
            for e, k, v in ((0, 0, 1), (2, 0, .6), (3, 1, .7), (4, 0, .9), (6, 2, .7), (7, 1, .65)): s = step(r, k); m.put(t + e * E, string(hz(s), .9, v + .35, 'bouz') * np.exp(-T(.9) / .24), .22 * v, -.2, .3); m.put(t + e * E, short(s + 12, .8, .9, 'bouz', .20), .10 * v, .22, .3)
            for e, i, v in ((0, 2, .8), (2, 3, .5), (5, 4, .7)): m.put(t + e * E + rng.uniform(0, .01), note(CH[c][i], 2.4, .9, 'lyre'), .10 * v, .4 - .2 * (e == 2), .6)
            if b % 4 == 1: m.put(t + 4 * E, anvil, .055, -.4, .9)
            if b % 4 == 3: m.put(t + 5 * E, chain[b // 4 % 3], .035, .5, .9)
        return m.done()
    def tense():
        m = Loop(8); drums = [war(p) for p in (1.1, 1.16)]
        for b in range(8):
            r = CH[HARM[BLOCKS[b // 4]][b % 4]][0]; t = b * BAR
            for q in range(16): v = 1 if q % 6 in (0, 3) and q < 12 or q in (12, 14) else .55; s = r + (12 if q in (6, 14) else 0); m.put(t + q * E / 2, string(hz(s), .4, v + .3, 'bouz') * np.exp(-T(.4) / .085), .24 * v, -.15, .2); m.put(t + q * E / 2, short(s + 12, .4, .9, 'bouz', .08), .10 * v, .2, .2)
            for q, v in ((0, .30), (3, .16), (6, .20), (8, .26), (11, .16), (12, .20), (14, .22), (15, .16)): m.put(t + q * E / 2, drums[q % 2], v, .15, .4)
            for q in range(0, 16, 2): m.put(t + q * E / 2, tek(1), .09 if q % 4 else .05, .35, .3)
        t = np.arange(m.n) / SR; L = m.n / SR; sw = np.sin(np.pi * t / L) ** 2
        for s in (24, 25): f = round(hz(s) * L) / L; m.put(0, sum(np.sin(TAU * f * k * t + k) / k ** 1.3 for k in range(1, 7)) * sw * (.6 + .4 * np.sin(TAU * t / L * 120)), .015, .6 - (s - 24) * 1.2, .8)
        return m.done()
    TUNES = {'tuneA1': lambda: tune('brass', [(0, 0, 3), (3, 0, 1), (4, 7, 4), (8, 8, 3), (11, 7, 1), (12, 5, 2), (14, 4, 2), (16, 5, 3), (19, 4, 1), (20, 1, 4), (24, 4, 2), (26, 1, 2), (28, 0, 4)], .26), 'tuneB1': lambda: tune('choir', [(0, 8, 4), (4, 12, 4), (8, 13, 6), (14, 12, 2), (16, 10, 4), (20, 13, 4), (24, 12, 7)], .24),
             'tuneA2': lambda: sing('bouz', [(0, 12, 6), (6, 13, 2), (8, 12, 4), (12, 16, 4), (16, 17, 3), (19, 16, 1), (20, 13, 4), (24, 12, 7)], (0, 1, 2, 3, 4, 5, 6, 7), True, .30), 'tuneB2': lambda: tune('brass', [(0, 5, 3), (3, 7, 1), (4, 8, 4), (8, 8, 2), (10, 7, 1), (11, 5, 1), (12, 1, 4), (16, 5, 2), (18, 1, 2), (20, -2, 4), (24, 0, 7)], .26)}

# ---------- as loud as the first song, on a phone speaker ----------
old = open(os.path.join(OUT, 'music.js')).read(); was = json.loads(re.search(r'SOUND\.pack\((\{.*?\}),\{\n', old).group(1))
def heard(n): f = os.path.join(TMP, 'o.mp3'); open(f, 'wb').write(base64.b64decode(re.search(r'"%s":"([^"]+)"' % n, old).group(1))); return db(eq(np.asarray(aud.Sound.file(f).data()).mean(1) * was[n][0], PHONE))
parts = {'base': base(), 'tense': tense()}; parts.update({k: f() for k, f in TUNES.items()}); meta, pack = {'bar': BAR, 'pad': PAD, 'blocks': BLOCKS}, {}; k = int(PAD * SR); tunes = np.mean([heard(n) for n in was if n.startswith('tune')])
for name, x in parts.items():
    loop = name in ('base', 'tense'); now = db(eq(x.mean(1), PHONE)); want = heard(name) if loop else now + {'feast': -2.2}.get(NAME, 0); lift = 10 ** ((want - now) / 20)
    peak = np.abs(x).max(); L = len(x) / SR; y = x / peak * .85; y = np.concatenate([y[-k:], y, y[:k]]) if loop else np.concatenate([np.zeros((k, 2)), y]); pack[name] = mp3(y, 128000); meta[name] = [round(float(peak / .85 * lift), 4), 0] + ([round(L, 6)] if loop else [])
    print('SAY %-7s %6.2f s %4d KB  phone %.1f dB, moved %+.1f (old tunes %.1f), seam %.4f' % (name, L, len(pack[name]) // 1024, want, want - now, tunes, np.abs(y[k] - y[k - 1]).max()), flush=True)
write('song_' + NAME, '// written by tools/songs.py\nSOUND.pack(%s,{\n%s},"%s");\n' % (json.dumps(meta, separators=(',', ':')), ',\n'.join('"%s":"%s"' % (a, base64.b64encode(b).decode()) for a, b in pack.items()), NAME))
print('ALLOK', flush=True)
