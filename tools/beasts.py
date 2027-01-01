# Pictures that are only ever seen flat on the reels: the Minotaur who walks the board (Minotaur's Horn).
# tools/sprites.py renders them. The head is lowered to charge, so the long face of the bull points straight at you.
# Written in centimetres (x from the middle, y up, z towards the viewer), then made K_ bigger.
from kit import *
from symbols import lump

K_ = .042
C3 = lambda x, y, z: (x * K_, y * K_, z * K_)
def cE(c, r, rot=None): return Clay.ell(C3(*c), tuple(q * K_ for q in (r if hasattr(r, '__len__') else (r, r, r))), rot)
def cP(pts, r, steps=6, squash=None): return Clay.path([C3(*p) for p in pts], [q * K_ for q in r], steps, squash)
EYE, EYE_R = (7.35, 1.9, 5.0), 1.75

def bull(vox=.0075):
    c = Clay(C3(-23, -25, -15), C3(23, 17, 18), vox); two = (-1, 1); cm = K_
    c.add(cE((0, 3.6, -1.5), (8.6, 8.4, 8.6)), .05).add(cE((0, 9.6, -2.5), (7.4, 3.6, 5.6)), .10)                        # skull, and the ridge the horns grow from
    c.add(cP([(0, 3, 1.6), (0, -4, 3.4), (0, -10, 5.0), (0, -14, 6.2)], [7.6, 6.2, 5.0, 4.9]), .10)                      # the long face
    c.add(cP([(0, 5.0, 6.8), (0, -2, 8.6), (0, -9, 9.6)], [2.6, 2.3, 2.1]), .10)                                         # flat bone down the nose
    c.add(cE((0, -14.6, 7.2), (6.5, 4.3, 5.0)), .07).add(cE((0, -18.8, 5.4), (4.5, 2.6, 4.2)), .05)                      # muzzle and chin
    c.add(cP([(0, 2, -8), (0, -6, -10), (0, -13, -12)], [9.6, 9.4, 8.6]), .12)                                          # neck, in shadow behind
    for d in two:
        c.add(cE((d * 6.6, -4.6, -.6), (3.3, 7.4, 6.2), (0, 0, d * -.16)), .09)                                          # jaw muscle
        c.add(cP([(d * 7.6, .2, 4.2), (d * 6.4, -3.4, 5.6), (d * 5.0, -7.6, 6.8)], [1.5, 1.3, .9]), .08)                 # cheekbone running down the face
        c.add(cP([(d * 2.4, 3.3, 8.2), (d * 4.6, 4.9, 8.0), (d * 7.4, 5.4, 6.2), (d * 9.4, 4.0, 3.0)], [1.3, 1.7, 1.75, 1.4]), .055)      # heavy brow, low on the inside
        c.add(cE((d * 4.1, -13.4, 10.0), (2.7, 2.5, 2.5)), .05).add(cE((d * 2.7, -16.6, 9.6), (3.0, 1.9, 2.7)), .05)      # rim of the nostril, upper lip
        c.add(cP([(d * 7.6, 7.2, -2.4), (d * 12.2, 6.0, -1.6), (d * 16.6, 3.6, -.6), (d * 20.2, .8, .4)], [1.7, 2.4, 2.2, .3], 7, (1, 1, .55)), .045)                                                    # ears stick out below the horns
        c.cut(cP([(d * 11.0, 5.7, .4), (d * 14.6, 4.2, .9), (d * 18.4, 1.9, 1.4)], [1.0, 1.35, .25], 7, (1, 1, .8)), .018)
        c.cut(cP([(d * 2.6, -14.7, 13.2), (d * 3.9, -14.3, 13.4), (d * 5.3, -13.0, 12.2), (d * 5.6, -11.9, 10.6)], [.72, 1.15, .95, .35]), .014)                                                       # nostrils, curled like commas
        c.cut(cE((d * EYE[0], EYE[1], 6.9), (2.15, 1.25, 2.0), (0, d * .42, d * .26)), .016); c.cut(cE((d * EYE[0], EYE[1], EYE[2]), EYE_R + .06), .008)
        c.add(cP([(d * 5.1, 1.0, 7.3), (d * 6.3, 2.6, 7.3), (d * 8.2, 3.3, 6.2), (d * 9.6, 2.7, 4.3)], [.50, .72, .72, .5]), .020)
        c.add(cP([(d * 5.1, .8, 7.2), (d * 6.7, .15, 7.0), (d * 8.5, .7, 5.9), (d * 9.6, 1.9, 4.3)], [.42, .55, .55, .42]), .022)
    c.crease([C3(x, -17.5 - .10 * (abs(x) - 2) ** 1.0 * (1 if abs(x) > 2 else 0), 14) for x in (-6, -3.6, -1.6, 0, 1.6, 3.6, 6)], .42 * cm, .62 * cm, .35)                                                  # mouth
    c.line([C3(0, -13.6, 13), C3(0, -15.4, 13), C3(0, -17.0, 12.6)], .30 * cm, -.42 * cm, 5)
    on = lambda p, w=(0, 0, 1): c.snap(C3(*p), w, 9 * cm)
    for d in two:                                                                                                       # a face that is always angry
        for k in range(3): c.crease([on((d * (.55 + .75 * k), 6.8 + .3 * k, 6)), on((d * (.75 + .85 * k), 4.6, 6)), on((d * (.6 + .8 * k), 2.6 - .5 * k, 6))], .42 * cm, (.44 - .08 * k) * cm, .5)
        for k in range(4): c.crease([on((d * .5, -7.0 - 1.25 * k, 7)), on((d * 2.4, -7.8 - 1.2 * k, 7)), on((d * 4.0, -7.0 - 1.1 * k, 6))], .38 * cm, (.34 - .04 * k) * cm, .5)
        for k in range(3): c.crease([on((d * (5.4 + .3 * k), -.6 - 1.0 * k, 5)), on((d * (7.0 + .2 * k), -1.1 - 1.0 * k, 4)), on((d * (8.6 - .1 * k), -.4 - 1.0 * k, 2))], .40 * cm, .28 * cm, .5)
        c.line([on((d * 6.4, -2.0, 4)), on((d * 5.6, -5.4, 5)), on((d * 4.6, -9.0, 6))], .40 * cm, .24 * cm, 6)          # a vein down the cheek
    c.crease([on((3.6, 8.4, 5)), on((4.8, 5.8, 6)), on((5.4, 3.8, 6))], .34 * cm, .46 * cm, .6); c.crease([on((-1.2, -2.4, 7)), on((-3.0, -4.8, 6)), on((-4.4, -5.6, 6))], .30 * cm, .40 * cm, .6)              # old scars
    c.rough(.20, .0075, 4); c.rough(.055, .0022, 7, 3); return c

def minotaur():
    rng = random.Random(8); HIDE, HN, DARK = K('pelt', 0x6a3e26), K('horn', 0xc8ac80), K('hair', 0x24120a); c = bull(); e = [(lump(c, 60000), HIDE)]
    for d in (-1, 1):
        way = [(d * 5.8, 9.2, -2.6), (d * 10.4, 11.0, -2.2), (d * 15.8, 11.6, -.4), (d * 20.6, 14.2, 1.8), (d * 22.4, 19.2, 3.0), (d * 20.2, 24.6, 3.4)]; rad = [3.5, 3.25, 2.75, 2.05, 1.20, .06]; q, r_ = spline([C3(*p) for p in way], [r * K_ for r in rad], 14); P = [Vector(p) for p in q]
        h = Clay(C3(*((3, 5, -7) if d > 0 else (-26, 5, -7))), C3(*((26, 26, 8) if d > 0 else (-3, 26, 8))), .0062); h.add(Clay.path(q, r_, 1), .002); fr = lambda i: (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        for k in range(11):                                                                                             # a ring for every year
            i = int(5 + k * 3.0); t = fr(i); u = Vector((0, 0, 1)); u = (u - t * u.dot(t)).normalized(); w = t.cross(u); h.crease([tuple(P[i] + (u * math.cos(a) + w * math.sin(a)) * r_[i]) for a in np.linspace(0, math.tau, 17)], .012, .0105 * (1 - k / 14), .7, 4, .002)
        h.rough(.05, .0022, 5 + d, 3); e.append((lump(h, 14000), HN))
        i = 34; t = fr(i); u = (Vector((0, 0, 1)) - t * t.z).normalized(); w = t.cross(u)                                # a bronze band on each horn
        for s, th in ((-.030, .016), (0, .023), (.030, .016)): e.append((tube([P[i] + t * s + (u * math.cos(a) + w * math.sin(a)) * (r_[i] + .006) for a in np.linspace(0, math.tau, 41)], [th] * 41, 10), K('gold', 0xe0a030)))
        x, y, z = d * EYE[0], EYE[1], EYE[2]; e.append((ball(C3(x, y, z), EYE_R * K_, sub=4), K('eye', 0x1a0504))); n = Vector((d * .30, -.10, 1)).normalized(); o = Vector(C3(x, y, z))
        e.append((ball(tuple(o + n * EYE_R * K_ * .42), EYE_R * K_ * .70, sub=4), K('glow', 0xff2408))); e.append((ball(tuple(o + n * EYE_R * K_ * 1.04), EYE_R * K_ * .34, (1.45, .55, .4), 3), K('glow', 0x140000)))
        e.append((tube([C3(d * x, y, z) for x, y, z in ((10.8, 6.2, .9), (12.6, 5.6, 1.3))], [.02, .02], 8), HIDE))
    hoop_ = [C3(math.sin(a) * 2.75, -17.3 - math.cos(a) * 2.75, 13.0 + .9 * math.cos(a)) for a in np.linspace(-2.75, 2.75, 60)]; e.append((tube(hoop_, [.46 * K_] * 60, 14), K('gold', 0xf0b63c)))                       # the ring through his nose
    # the shag between the horns: locks that start on the ridge and curl down over the brow
    for k in range(190):
        x = rng.uniform(-6.4, 6.4); row = k / 189; y0 = 6.6 + 5.6 * row - abs(x) * .16 + rng.uniform(-.5, .5); p = Vector(c.snap(C3(x, y0, 4), (0, .30, 1), 9 * K_)); ln = rng.uniform(4.2, 6.6) * (1 - abs(x) * .045) * K_; o = Vector((x * .055 + rng.uniform(-.22, .22), -1, .22 + .16 * row)).normalized(); b = rng.choice((-1, 1)) * rng.uniform(.10, .24) * ln
        way = [p - Vector((0, 0, .03)), p + o * ln * .25 + Vector((b, 0, .030)), p + o * ln * .52 + Vector((-b, 0, .040)), p + o * ln * .80 + Vector((b, 0, .034)), p + o * ln + Vector((-b * .7, 0, .010))]; e.append((curl(way, [.026, .036, .031, .022, .002], 8, .55, 5), mix(DARK, K('hair', 0x4a2412), rng.random() * .8)))
    return turned(e, .06, -.16, .03)

def hide(P, N, base):
    """dark round the eyes and nose, paler where the bone is close to the skin"""
    C = base['rgb'].copy(); on = (C[:, 0] > .39) & (C[:, 0] < .44) & (C[:, 2] < .18); x, y, z = P[:, 0] / K_, P[:, 1] / K_, P[:, 2] / K_; ax = np.abs(x)
    b = lambda cx, cy, r: np.exp(-(((ax - cx) / r[0]) ** 2 + ((y - cy) / r[1]) ** 2))
    def to(col, k): nonlocal C; k = (np.clip(k, 0, 1) * on)[:, None]; C = C * (1 - k) + np.array(col, np.float32) * k
    to((.66, .42, .26), b(0, 0, (2.0, 7)) * .5 + b(6.4, 5.4, (2.4, 1.2)) * .5); to((.95, .82, .66), b(0, -10.6, (7.4, 2.3)) * 1.05 + b(0, -20.2, (5, 2.0)) * .9)       # a mealy ring round the muzzle
    to((.055, .035, .035), b(0, -15.2, (6.4, 2.5)) * 1.5); to((.05, .02, .015), b(7.4, 1.8, (3.0, 1.9)) * 1.3); to((.16, .08, .05), np.clip((-z - 1) / 6, 0, 1) * .8); return C

# ---------- double or nothing: the skull that lands three times in a row. s9 in sprites.js, the game sets it on fire ----------
def doom():
    from skull import skull_parts, socket
    e = skull_parts(.12)
    for d in (-1, 1): e.append((ball(socket(d), .0120, (1.1, 1, .8), 4), K('glow', 0xff8a2c)))       # a coal deep in each eye, sprites.py puts its light round it
    return turned(e, .03, 0, 0)
def doom_bone(P, N, base):
    """old bone: darker where it folds, paler where it stands out, stained at the roots of the teeth"""
    C = base['rgb'].copy(); q = np.array([.6 * noise.noise(Vector(p) * 5.5) + .4 * noise.noise(Vector(p) * 15) for p in P.tolist()], np.float32); k = np.clip(.5 + q, 0, 1)[:, None]; C = C * (.80 + .30 * k); k = np.clip(-N[:, 1] * .5 + .1, 0, 1)[:, None] * .35; C = C * (1 - k) + np.array([[.40, .27, .15]], np.float32) * k; return np.clip(C, 0, 1)
# ---------- Cerberus lying on a whole column of the reels: his three heads, one above the other ----------
DOG = [(.16, .34, .05, (-.03, 1.17, -.10), 1.0), (.02, -.30, -.04, (.05, .05, .10), 1.02), (-.06, .22, .03, (-.03, -1.09, .30), 1.06)]      # tilt, turn, lean, where, how big
DOG_N = []                                                                                                               # which vertices belong to which head, for the paint
def _dog_m(k):
    a, b, c, at, s = DOG[k]; return Matrix.Translation(Vector(at)) @ (Matrix.Rotation(c, 4, 'Z') @ Matrix.Rotation(b, 4, 'Y') @ Matrix.Rotation(a, 4, 'X')) @ Matrix.Scale(s, 4)
def dog():
    import cerberus as cb
    me = lump(cb.head(.0062), 70000); rest = cb.gear(); out = []; DOG_N.clear(); n = 0
    for k in range(3):
        M_ = _dog_m(k); mv = lambda vs: [V(*(M_ @ T(v))) for v in vs]; eyes = [(ball((d * cb.EYE[0] * cb.K_, cb.EYE[1] * cb.K_, cb.EYE[2] * cb.K_), cb.EYE_R * cb.K_, sub=4), K('glow', 0x7dffa0)) for d in (-1, 1)] + [(ball((d * (cb.EYE[0] + .15) * cb.K_, cb.EYE[1] * cb.K_, (cb.EYE[2] + 1.02) * cb.K_), .42 * cb.K_, (.5, 1.5, .5), 3), K('glow', 0x04180c)) for d in (-1, 1)]
        for (vs, fs), c in [(me, K('pelt', 0x26242a))] + rest + eyes:
            if kind_of(c) != 'glow': DOG_N.append((n, n + len(vs), k, c == K('pelt', 0x26242a))); n += len(vs)
            out.append(((mv(vs), fs), c))
    return out
def dog_fur(P, N, base):
    import cerberus as cb
    C = base['rgb'].copy()
    for a, b, k, skin in DOG_N:
        if not skin: continue
        inv = np.array(_dog_m(k).inverted()); q = P[a:b] @ inv[:3, :3].T + inv[:3, 3]; C[a:b] = np.clip(cb.fur(q.astype(np.float32), N[a:b], None) * 1.55 + .018, 0, 1)
    return C
