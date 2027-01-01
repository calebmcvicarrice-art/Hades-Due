# A human skull, measured off two plates in Gray's Anatomy (1918, out of copyright): 190 from the front, 188 from the side.
# Written in their pixels: 578 from the crown to the chin, 0 is between the eye sockets, x from the middle, y up, z towards the viewer with 0 at the brow.
# S_ makes that about one unit tall. skull_parts(open_) gives the parts for make() and for tools/sprites.py
from kit import *
S_ = .00185
_ = lambda x, y, z: (x * S_, y * S_, z * S_)
def _E(c, r, rot=None): return Clay.ell(_(*c), tuple(q * S_ for q in r), rot)
def _P(pts, r, steps=6, squash=None): return Clay.path([_(*p) for p in pts], [q * S_ for q in r], steps, squash)
def _F(lo, hi, f):                                                                          # any shape: f gets the plate's pixels and gives a distance in them
    return Clay.field(_(*lo), _(*hi), lambda x, y, z: f(x / S_, y / S_, z / S_) * S_)
TWO = (-1, 1)

def _orbit(d):
    """a rounded square that leans outwards and down, and runs back towards the middle like a cone"""
    c, s = math.cos(d * .16), math.sin(d * .16)
    def f(x, y, z):
        t = np.clip((8 - z) / 175, 0, 1); k = 1.0 - .80 * t ** 1.25; u = x - d * (87 - 44 * t); v = y - (5 - 6 * t); a = u * c - v * s; b = u * s + v * c
        return ((np.abs(a / 48.5) ** 2.9 + np.abs(b / 43) ** 2.9 + 1e-6) ** (1 / 2.9) - k) * 42
    return _F((-150 if d < 0 else 18, -60, -165), (-18 if d < 0 else 150, 62, 70), f)
def _nose():
    """the pear shaped hole, two rounded lobes at the bottom"""
    ys = np.array([-122, -114, -104, -88, -66, -44, -28, -16, -8]); ws = np.array([2, 20, 29.5, 32.5, 29, 20.5, 13, 7, 1.5])
    def f(x, y, z): w = np.interp(y, ys, ws).astype(np.float32); return np.maximum(np.abs(x) - w, np.maximum(y + 10, -118 + 5 * np.cos(x / 32 * math.pi) * 0 - y)) * .8
    return _F((-44, -126, -95), (44, -4, 80), f)

# half the arch of the upper teeth, from the middle to the back: x and z
ARCH = [(0, 42), (23, 38.5), (43, 27), (60, 8), (72, -17), (80, -48), (85, -82), (86, -112)]
def _along(pts, l):
    p = np.array(spline([(a, 0, b) for a, b in pts], [1] * len(pts), 24)[0]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); i = int(np.clip(np.searchsorted(d, l), 1, len(d) - 2)); t = p[i + 1] - p[i - 1]; t = t / np.linalg.norm(t); return p[i], t
#        width, height, depth, kind, up: the arch of the upper jaw; the lower one bites just inside it
UPPER = [(22.5, 36, 17, 'i'), (18, 32, 15, 'i'), (20.5, 36, 18, 'c'), (18, 29, 20, 'p'), (17.5, 27, 20, 'p'), (26, 24, 24, 'm'), (24, 22, 23, 'm')]
LOWER = [(14.5, 27, 14, 'i'), (16, 27, 14, 'i'), (18.5, 31, 17, 'c'), (18, 27, 18, 'p'), (18, 25, 19, 'p'), (27, 22, 23, 'm'), (26, 21, 23, 'm')]
def _tooth(w, h, dep, kind, rng):
    """one tooth, crown down, its neck at y 0: (points in pixels, faces). Narrow at the neck, widest near the biting edge, thin there if it cuts"""
    n, rows = 28, 15; P, F = [], []; wob = rng.uniform(-.05, .05)
    for j in range(rows):
        t = j / (rows - 1); y = -h * (t * 1.16 - .16); q = max(0, t * 1.16 - .16)
        a = w * .5 * np.interp(q, [0, .18, .62, .9, 1], {'i': [.70, .80, .97, 1.0, .95], 'c': [.72, .84, 1.0, .74, .30], 'p': [.74, .86, 1.0, .90, .62], 'm': [.82, .90, 1.0, .97, .80]}[kind])
        b = dep * .5 * np.interp(q, [0, .25, .62, .9, 1], {'i': [.95, 1.0, .70, .42, .30], 'c': [.95, 1.0, .84, .55, .26], 'p': [.90, 1.0, 1.0, .88, .58], 'm': [.90, 1.0, 1.0, .95, .78]}[kind]); e = 2.0 + 1.1 * min(1, q * 1.5)
        for k in range(n):
            s = k / n * math.tau; c0, s0 = math.cos(s), math.sin(s); r = (abs(c0) ** e + abs(s0) ** e) ** (-1 / e); x, z = c0 * r * a, s0 * r * b
            if s0 > 0: z += b * .16 * (1 - (x / max(a, .1)) ** 2) * math.sin(math.pi * min(1, q + .12)); z -= .55 * math.exp(-((abs(x) / max(a, .1) - .36) / .13) ** 2) * (q > .1)           # a full front with two faint furrows
            dy = 0
            if kind == 'i' and j > rows - 4: dy = .7 * math.cos(x / max(a, .1) * 7) * (j - rows + 4) / 3 + wob * x
            if kind in 'mp' and j > rows - 3: dy = -1.6 * math.cos(x / max(a, .1) * (3.2 if kind == 'm' else 6.2)) * (1 if s0 > 0 else .6)
            P.append((x, y + dy, z))
    for j in range(rows - 1):
        for k in range(n): F.append((j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k))
    F.append(tuple(range(n))[::-1]); F.append(tuple(range((rows - 1) * n, rows * n))); return P, F
def _row(teeth, up, inset, edge, rng):
    """a whole row: where each tooth sits, which way it looks. edge(x): the height of the biting edge"""
    out = []; l = 0.0; arch = [(x * (1 - inset / 90), z - inset) for x, z in ARCH]
    for w, h, dep, kind in teeth:
        mid = l + w * .5; l += w * .935; p, t = _along(arch, mid)
        for d in TWO:
            P, F = _tooth(w, h, dep, kind, rng); px = Vector((d * p[0], edge(p[0]) + (h if up else -h) + rng.uniform(-1.1, 1.1), p[2])); tx = Vector((t[0], 0, d * t[2])).normalized(); nz = Vector((-tx.z, 0, tx.x)); nz = nz if nz.z > 0 or kind in 'mp' and nz.x * d > 0 else -nz; lean = rng.uniform(-.035, .035); tip = .10 if kind in 'ic' else .04
            q = []
            for x, y, z in P:
                y = y if up else -y; x2, y2 = x * math.cos(lean) - y * math.sin(lean), x * math.sin(lean) + y * math.cos(lean); v = px + tx * x2 + Vector((0, 1, 0)) * y2 + nz * (z - dep * .18 + (-y2 if up else y2) * tip); q.append(V(*_(*v)))
            out.append(((q, F if up else [f[::-1] for f in F]), 1))
    return out

def _top(vox):
    c = Clay(_(-205, -215, -575), _(205, 300, 75), vox)
    # the brain case: widest high and far back, a full forehead
    c.add(_E((0, 100, -277), (191, 184, 286))).add(_E((0, 92, -125), (142, 118, 128)), 40 * S_).add(_E((0, 30, -330), (150, 120, 190)), 50 * S_)
    for d in TWO: c.add(_E((d * 146, 18, -268), (36, 74, 112)), 34 * S_)
    c.add(_E((0, 38, -92), (134, 62, 90)), 22 * S_).add(_E((0, -60, -95), (92, 90, 84)), 26 * S_)                         # the bone behind the brows, the middle of the face
    for d in TWO:
        c.push(_(d * 176, 26, -92), (44 * S_, 74 * S_, 74 * S_), -30 * S_)                                                # the hollow of the temple
        # brow, the outer rim of the socket, and round under it: one ring of bone
        c.add(_P([(d * 20, 50, -3), (d * 48, 60, 3), (d * 84, 64, -4), (d * 118, 52, -24), (d * 138, 24, -50), (d * 141, -8, -62), (d * 133, -36, -52)], [14, 15.5, 15, 13.5, 12, 12, 14]), 15 * S_)
        c.add(_P([(d * 133, -38, -52), (d * 112, -53, -32), (d * 82, -56, -14), (d * 54, -48, -6), (d * 38, -30, -8)], [15, 14.5, 12, 10.5, 9]), 12 * S_)
        c.add(_P([(d * 16, 58, 4), (d * 38, 66, 8), (d * 66, 72, 2)], [13, 15, 11]), 17 * S_)                               # the swelling over the inner brow
        # cheekbone: a broad plate that turns the corner of the face, its lower edge cut off square
        c.add(_E((d * 122, -56, -56), (32, 34, 27), (0, d * .62, d * .30)), 16 * S_)
        c.add(_P([(d * 148, -44, -92), (d * 136, -68, -68), (d * 112, -84, -46), (d * 92, -96, -36), (d * 82, -122, -30)], [13, 15.5, 15.5, 14, 13]), 13 * S_)
        c.add(_P([(d * 140, -46, -76), (d * 157, -42, -120), (d * 168, -36, -185), (d * 166, -28, -250), (d * 156, -20, -290)], [15, 11, 9.5, 11, 18], 6, (.72, 1.15, 1)), 10 * S_)           # the arch back to the ear
        # the side of the nose
        c.add(_P([(d * 17, 40, -16), (d * 22, 12, -8), (d * 31, -22, 0), (d * 41, -58, 8), (d * 46, -92, 15)], [13, 12, 12, 12.5, 14]), 12 * S_)
    c.add(_P([(0, 46, -12), (0, 24, -8), (0, 4, 6), (0, -14, 21)], [14, 12, 12.5, 11]), 11 * S_)                           # nose bones
    # upper jaw and the ridge that holds the teeth
    for d in TWO: c.add(_E((d * 84, -84, -62), (27, 36, 44)), 16 * S_)
    c.add(_E((0, -112, -40), (76, 48, 72)), 20 * S_)
    c.add(_P([(d_ * x * .93, -144 + 15 * (x / 86) ** 2, z - 13) for d_, x, z in [(-1, a, b) for a, b in ARCH[:0:-1]] + [(1, a, b) for a, b in ARCH]], [11, 12.5, 14, 15, 16, 16.5, 17, 17, 17, 16.5, 16, 15, 14, 12.5, 11], 4, (1, 1.55, 1)), 14 * S_)
    for d in TWO:
        c.cut(_orbit(d), 7 * S_)
        c.push(_(d * 64, -92, 16), (17 * S_, 24 * S_, 26 * S_), -9 * S_)                                                  # the hollow beside the canine
        c.push(_(d * 104, -116, -22), (20 * S_, 20 * S_, 34 * S_), -12 * S_)
    c.cut(_nose(), 4.5 * S_)
    # inside the nose: the thin wall in the middle, slightly bent, and the scrolls on either side
    c.add(_P([(1, -12, -6), (-3, -42, -12), (2, -74, -10), (0, -104, 6)], [4, 3.4, 3.4, 5], 6, (.75, 1, 6)), 3 * S_)
    for d in TWO: c.add(_P([(d * 27, -56, -34), (d * 19, -66, -14), (d * 21, -78, -8), (d * 29, -84, -28)], [7, 6, 6, 7]), 4 * S_); c.add(_P([(d * 19, -28, -40), (d * 12, -38, -20), (d * 17, -48, -30)], [5, 4.5, 5]), 3 * S_)
    c.add(_P([(0, -121, 22), (0, -117, 38), (0, -113, 47)], [8, 5.5, 2.5]), 7 * S_)                                         # the spine under it
    l = 0
    for w, h, dep, kind in UPPER[:5]:                                                                                     # the roots push the bone out a little
        p, t = _along(ARCH, l + w * .5); l += w
        for d in TWO: y0 = -156 + 15 * (p[0] / 86) ** 2; c.add(_P([(d * p[0], y0, p[2] - 1), (d * p[0] * .97, y0 + 22, p[2] - 3), (d * p[0] * .92, y0 + (46 if kind == 'c' else 34), p[2] - 9)], [w * .36, w * .33, 3]), 8 * S_)
    for d in TWO:
        c.cut(_E((d * 67, -74, 4), (5.2, 4.2, 15), (0, d * .4, d * .5)), 3 * S_); c.cut(_E((d * 52, 53, 12), (5, 5.5, 13)), 3.5 * S_); c.cut(_E((d * 128, -52, -26), (2.6, 2.6, 12)), 2 * S_)        # the small holes for nerves
        c.line([_(d * 137, 54, -46), _(d * 146, 92, -74), _(d * 142, 140, -112), _(d * 120, 196, -160)], 6 * S_, 2.6 * S_, 8)      # where the chewing muscle starts
        zig = lambda pts, amp, seed: [_(x + amp * math.sin(i * 2.3 + seed), y + amp * math.cos(i * 3.1 + seed), z) for i, (x, y, z) in enumerate(spline(pts, [1] * len(pts), 9)[0])]
        c.line(zig([(d * 30, 281, -230), (d * 88, 250, -196), (d * 140, 194, -176), (d * 168, 130, -172), (d * 174, 78, -170)], 3.2, 1), 2.6 * S_, -2.6 * S_, 2, False); c.line(zig([(d * 128, 22, -42), (d * 148, 15, -54)], 1.5, 2), 2.2 * S_, -2.0 * S_, 2, False); c.line(zig([(d * 104, -40, -24), (d * 100, -66, -22), (d * 92, -94, -26)], 1.6, 3), 2.2 * S_, -1.6 * S_, 2, False)
    c.line([_(-4, 36, 10), _(0, 30, 10), _(4, 36, 10)], 2.2 * S_, -1.4 * S_, 3, False); c.line([_(0, 32, 12), _(0, 6, 22), _(0, -12, 34)], 1.8 * S_, -1.3 * S_, 4, False)
    c.line(zig([(62, 262, -90), (48, 214, -50), (66, 176, -22), (44, 134, 0), (50, 108, 6)], 4.5, 5), 2.4 * S_, -4.2 * S_, 2); c.line(zig([(66, 176, -22), (94, 158, -34), (106, 138, -40)], 3, 6), 2.0 * S_, -3.2 * S_, 2)       # an old crack in the forehead
    c.rough(.16, .0036, 3); c.rough(.045, .0015, 5, 2); c.rough(.014, .0007, 9, 2); return c

def _jaw(vox):
    c = Clay(_(-160, -312, -245), _(160, -30, 80), vox)
    for d in TWO:
        c.add(_P([(0, -270, 36), (d * 30, -272, 32), (d * 62, -258, 6), (d * 92, -232, -42), (d * 112, -196, -108), (d * 116, -176, -138)], [20, 20, 18, 16.5, 16, 15], 6, (1, 1.12, 1)), 14 * S_)           # the lower edge, chin to corner
        c.add(_P([(0, -234, 24), (d * 24, -233, 19), (d * 47, -228, 1), (d * 66, -218, -32), (d * 80, -204, -78), (d * 90, -186, -112)], [15, 15, 14, 14, 13, 12], 6, (1, 1.25, 1)), 18 * S_)               # the ridge for the teeth
        c.add(_P([(d * 115, -188, -128), (d * 121, -146, -146), (d * 124, -100, -158), (d * 124, -58, -170)], [33, 33, 32, 30], 6, (.40, 1, 1.25)), 14 * S_)                                          # the branch goes up behind the cheekbone
        c.add(_P([(d * 78, -214, -52), (d * 98, -184, -94), (d * 112, -140, -118), (d * 117, -96, -128)], [9, 9, 8, 7]), 11 * S_); c.add(_P([(d * 108, -208, -110), (d * 124, -184, -138), (d * 130, -150, -160)], [9, 9, 7]), 12 * S_)
        c.add(_E((d * 24, -283, 44), (15, 10, 12)), 12 * S_)
    c.add(_E((0, -272, 50), (19, 17, 12)), 14 * S_); c.push(_(0, -246, 46), (26 * S_, 9 * S_, 18 * S_), -6 * S_); c.push(_(0, -297, 40), (11 * S_, 8 * S_, 18 * S_), -4 * S_)          # chin, the dip above it and the notch below
    l = 0
    for w, h, dep, kind in LOWER[:5]:
        p, t = _along([(x * .92, z - 8) for x, z in ARCH], l + w * .5); l += w
        for d in TWO: y0 = -222 + 15 * (p[0] / 86) ** 2; c.add(_P([(d * p[0], y0, p[2] - 2), (d * p[0], y0 - 18, p[2] - 3), (d * p[0], y0 - 32, p[2] - 7)], [w * .38, w * .34, 3]), 7 * S_)
    for d in TWO: c.cut(_E((d * 70, -246, 18), (5, 4.4, 15), (0, d * .7, 0)), 3 * S_)
    c.rough(.14, .0032, 6); c.rough(.045, .0014, 8, 2); c.rough(.014, .0007, 2, 2); return c

_MADE = {}
def skull_parts(open_=.10, tris=90000, vox=.0052, col=0xd2bd92, jaw=True):
    """parts of the skull. open_: how far the jaw hangs, in radians"""
    key = (tris, vox)
    if key not in _MADE:
        rng = random.Random(5); lift = lambda x: 17 * (x / 86) ** 2
        _MADE[key] = (geo_of(thin(_top(vox).mesh(), int(tris * .72))), geo_of(thin(_jaw(vox).mesh(), int(tris * .28))), _row(UPPER, True, 0, lambda x: -199 + lift(x), rng), _row(LOWER, False, 7, lambda x: -193 + lift(x) * .95, rng))
    a, b, up, low = _MADE[key]; BONE, IVORY = K('bone', col), K('bone', mix(hexc(col), (.93, .87, .72), .62)); out = [(a, BONE)] + [(g, IVORY) for g, _q in up]
    if jaw:
        m = [(b, BONE)] + [(g, IVORY) for g, _q in low]; px, py, pz = _(0, -18, -235)                                       # it hinges in front of the ear
        out += turned(turned(m, 0, 0, 0, (-px, -py, -pz)), open_, 0, 0, (px, py, pz - open_ * 16 * S_))
    return out
def socket(d): return _(d * 74, 3, -52)