# Hades: a cold, handsome god in his forties. Everything about his head is written in centimetres of a real man's head
# (x from the middle, y up from the pupils, z forward from the ear holes), so it can be checked against an anatomy book.
from kit import *
from hair import *
from bones import *

U = .0315; Y0 = Z0 = -.014                                                                        # one centimetre, and where the pupils and ear holes are in the model
C3 = lambda x, y, z: (x * U, Y0 + y * U, Z0 + z * U)
E, Pa = Clay.ell, Clay.path
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def cE(c, r, rot=None): return E(C3(*c), tuple(q * U for q in (r if hasattr(r, '__len__') else (r, r, r))), rot)
def cP(pts, r, steps=6): return Pa([C3(*p) for p in pts], [q * U for q in r], steps)

# ---------------- the head as slices: half outlines from the middle of the face round to the back ----------------
SLICES = {
    11.3: (0, [(0, 2.0), (1.3, 1.5), (2.2, .2), (2.3, -1.2), (1.5, -2.9), (0, -3.5)]),
    10.2: (0, [(0, 4.9), (2, 4.5), (3.6, 3.0), (4.6, .6), (4.6, -2), (3.4, -4.6), (1.7, -5.8), (0, -6.1)]),
    8.3: (0, [(0, 7.6), (2, 7.3), (4, 6.0), (5.4, 4.0), (6.3, 1), (6.4, -2.5), (5.2, -6.2), (2.6, -8.2), (0, -8.7)]),
    6.0: (0, [(0, 9.2), (2, 9.0), (4, 7.9), (5.5, 6.1), (6.5, 3.5), (7.2, 0), (7.3, -3), (5.9, -7.2), (3, -9.4), (0, -9.9)]),
    3.6: (0, [(0, 9.75), (2, 9.65), (4, 8.8), (5.3, 7.3), (6.1, 5.2), (7.0, 1.5), (7.4, -2.5), (6.1, -7), (3, -9.6), (0, -10.1)]),
    2.1: (0, [(0, 9.95), (1.2, 10.0), (2.5, 9.85), (4.0, 9.2), (5.2, 7.9), (5.9, 6.2), (6.5, 4.0), (7.1, .8), (7.4, -2.5), (6.2, -6.9), (3, -9.7), (0, -10.2)]),
    .9: (0, [(0, 9.2), (.9, 8.9), (1.8, 8.4), (3.2, 8.5), (4.5, 8.0), (5.3, 7.2), (6.0, 5.5), (6.8, 2.2), (7.3, -2), (6.3, -6.9), (3, -9.7), (0, -10.2)]),
    -.3: (0, [(0, 9.1), (1.0, 8.6), (1.8, 7.9), (3.2, 7.9), (4.5, 7.5), (5.3, 6.9), (6.2, 5.3), (6.85, 3), (7.0, 1), (7.2, -2), (6.2, -7), (3, -9.7), (0, -10.1)]),
    -1.8: (0, [(0, 8.9), (1.2, 8.65), (2.2, 8.4), (3.3, 8.3), (4.6, 7.8), (5.55, 6.8), (6.25, 5.1), (6.6, 3.5), (6.7, 1.5), (6.85, -2), (6.0, -6.8), (3, -9.4), (0, -9.9)]),
    -3.2: (0, [(0, 9.0), (1.4, 8.8), (2.6, 8.55), (3.8, 8.15), (4.9, 7.3), (5.75, 6.0), (6.35, 4.3), (6.5, 2.8), (6.5, 1), (6.5, -2), (5.7, -6.5), (3, -9.1), (0, -9.6)]),
    -5.0: (0, [(0, 9.6), (1.4, 9.3), (2.6, 8.65), (3.8, 7.8), (4.7, 6.55), (5.40, 4.9), (5.8, 3.1), (5.9, 1.2), (5.9, -1.5), (5.1, -5.5), (2.8, -8), (0, -8.6)]),
    -6.8: (0, [(0, 9.65), (1.3, 9.40), (2.4, 8.80), (3.4, 7.75), (4.5, 6.2), (5.3, 4.5), (5.7, 2.6), (5.7, 1), (5.2, -1), (4.6, -4), (2.6, -6.3), (0, -7)]),
    -8.5: (1.5, [(0, 9.1), (1.3, 8.9), (2.4, 8.25), (3.5, 7.0), (4.4, 5.3), (4.9, 3.5), (4.9, 1.8), (4.2, .3), (3.0, -1.6), (1.6, -2.6), (0, -3)]),
    -10.0: (4.5, [(0, 9.75), (1.2, 9.5), (2.3, 8.7), (3.3, 7.2), (3.9, 5.5), (3.9, 4.0), (3.0, 2.6), (1.5, 1.7), (0, 1.4)]),
    -11.1: (6.2, [(0, 9.1), (1.0, 8.85), (1.8, 8.0), (2.3, 6.7), (2.2, 5.5), (1.3, 4.5), (0, 4.2)])}
def smooth_rows(ys, V_, q):
    """a smooth curve through rows of numbers, never overshooting"""
    h = np.diff(ys)[:, None]; d = np.diff(V_, axis=0) / h; m = np.zeros_like(V_); w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; same = d[:-1] * d[1:] > 0; m[1:-1] = np.where(same, (w1 + w2) / (w1 / np.where(same, d[:-1], 1) + w2 / np.where(same, d[1:], 1)), 0); m[0], m[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(ys, q) - 1, 0, len(ys) - 2); t = ((q - ys[i]) / (ys[i + 1] - ys[i]))[:, None]; H = h[i]; a, b = V_[i], V_[i + 1]
    return a * (1 + 2 * t) * (1 - t) ** 2 + m[i] * H * t * (1 - t) ** 2 + b * t * t * (3 - 2 * t) + m[i + 1] * H * t * t * (t - 1)
def slices(c):
    """fill the clay with the solid that runs smoothly through every slice"""
    ys = np.array(sorted(SLICES)); T_ = np.linspace(0, math.pi, 241); R, zc = [], []
    for y in ys:
        z0, pts = SLICES[float(y)]; full = [(-x, 0, z) for x, z in pts[3:0:-1]] + [(x, 0, z) for x, z in pts] + [(-x, 0, z) for x, z in pts[-2:-5:-1]]; p, _ = spline(full, [1] * len(full), 10); p = np.array(p); th = np.unwrap(np.arctan2(p[:, 0], p[:, 2] - z0)); r = np.hypot(p[:, 0], p[:, 2] - z0); o = np.argsort(th); R.append(np.interp(T_, th[o], r[o])); zc.append(z0)
    q = (c.ax[1] - Y0) / U; n = len(q); inside = (q >= ys[0]) & (q <= ys[-1]); q_ = np.clip(q, ys[0], ys[-1]); R = smooth_rows(ys, np.array(R), q_); zc = smooth_rows(ys, np.array(zc, float)[:, None], q_)[:, 0]
    X, Z = np.meshgrid(c.ax[0] / U, (c.ax[2] - Z0) / U, indexing='ij'); X = np.abs(X); D = np.empty(c.D.shape, np.float32)
    for j in range(n):
        z = Z - zc[j]; D[:, j] = np.hypot(X, z) - np.interp(np.arctan2(X, z), T_, R[j]) + abs(q[j] - q_[j])
    k = c.vox / U; g = np.zeros(D.shape, np.float32)
    for a in range(3): d = np.gradient(D, k, axis=a); g += d * d
    c.D = np.minimum(D / np.sqrt(np.maximum(g, .5)) * U, .2).astype(np.float32); return c

EYE_C, EYE_R = [C3(-3.2, 0, 7.05), C3(3.2, 0, 7.05)], 1.2 * U
def lid_edges(x):
    """upper and lower rim of the eye opening at x (cm from the pupil, towards the ear)"""
    a = np.clip((x + 1.55) / 3.2, 0, 1); tilt = -.20 + .36 * a; arch = lambda p: np.clip(np.sin(np.pi * a ** p), 0, 1); return tilt + .315 * arch(.86) ** .75, tilt - .43 * arch(1.12) ** .85
def face(vox=.002):
    c = Clay(C3(-9.4, -17.2, -10.9), C3(9.4, 12.4, 13.0), vox); slices(c); c.soften(1); cm = U
    on = lambda pts, lift=0.0: [c.snap(C3(x, y, 6), (0, 0, 1), 8 * U, lift * U) for x, y in pts]
    c.add(cP([(0, -7.5, -1.6), (0, -12, -2.4), (0, -18, -3.4)], [4.6, 4.9, 5.2]), .05)                                    # a stump that hides inside the neck
    # the brow is a shelf over the eyes, the cheekbone is where the front turns into the side
    for d in (-1, 1):
        c.add(cP([(d * .95, 1.35, 9.30), (d * 2.3, 1.62, 9.40), (d * 3.9, 2.05, 8.70), (d * 5.10, 1.72, 7.30), (d * 5.65, .4, 6.10)], [.42, .56, .54, .46, .30]), .050)
        c.add(cP([(d * 6.25, -2.4, 2.2), (d * 5.80, -2.45, 4.4), (d * 4.75, -2.70, 6.20), (d * 3.6, -3.0, 7.1)], [.36, .54, .72, .66]), .075)
        c.push(C3(d * 4.9, -5.6, 6.3), (1.25 * cm, 1.5 * cm, 1.5 * cm), -.16 * cm); c.push(C3(d * 6.3, 1.6, 4.4), (.9 * cm, 1.7 * cm, 1.6 * cm), -.22 * cm)          # hollow cheek and temple
        c.add(cP([(d * 6.0, -4.2, .8), (d * 5.65, -6.7, 1.5), (d * 4.7, -8.6, 3.3), (d * 3.0, -10.0, 6.3), (d * 1.3, -10.5, 8.2)], [.50, .64, .66, .72, .80]), .050)       # the edge of the jaw
        c.cut(cE((d * 3.0, .0, 9.60), (1.75, .90, 1.40), (0, 0, d * .08)), .040); c.cut(cE((d * 1.62, .35, 9.35), (.36, .62, .60)), .030)                        # socket, deepest beside the nose
    c.add(cE((0, -10.1, 8.75), (1.35, .85, .95)), .03); c.push(C3(0, -10.4, 9.8), (.22 * cm, .5 * cm, .6 * cm), -.07 * cm)                                       # chin
    # nose: one straight line from the brow to the tip, side planes, wings, an underside
    ny = np.array([-5.0, -4.75, -4.45, -4.1, -3.65, -3.0, -2.0, -1.0, 0, .9, 1.7, 2.5]); nf = np.array([9.7, 10.15, 10.85, 11.50, 11.78, 11.58, 11.08, 10.58, 10.10, 9.78, 9.75, 9.6]); nw = np.array([.8, 1.10, 1.45, 1.62, 1.62, 1.50, 1.30, 1.14, 1.02, 1.0, 1.15, 1.3]); ng = np.array([8.6, 8.6, 8.7, 8.7, 8.7, 8.6, 8.4, 8.2, 8.1, 8.2, 8.8, 9.0])
    def nose(x, y, z):
        x, y, z = np.abs(x) / U, (y - Y0) / U, (z - Z0) / U; f, w, g = (smooth_rows(ny, a[:, None], np.clip(y.ravel(), -5, 2.5))[:, 0].reshape(y.shape).astype(np.float32) for a in (nf, nw, ng)); q = np.clip((z - g) / (f - g), 0, None); k = ((x / w) ** 1.9 + q ** 1.9) ** (1 / 1.9) - 1
        return np.maximum(k * np.minimum(w, f - g) * .9, np.maximum(-5.0 - y, y - 2.4)) * U
    c.add(Clay.field(C3(-1.8, -5.0, 8), C3(1.8, 2.4, 12), nose), .018)
    for d in (-1, 1): c.add(cE((d * .40, -3.72, 11.10), (.52, .54, .56)), .014); c.add(cE((d * 1.20, -4.00, 9.90), (.56, .62, 1.05), (0, d * .40, 0)), .020)
    c.add(cP([(0, -3.9, 11.1), (0, -4.35, 10.5), (0, -4.6, 9.9)], [.32, .28, .30]), .012)
    for d in (-1, 1):
        c.cut(cE((d * .70, -4.72, 10.35), (.27, .40, .60), (.30, d * .35, 0)), .008)
        c.crease([C3(d * .95, -3.18, 10.6), C3(d * 1.52, -3.32, 10.1), C3(d * 1.86, -3.85, 9.5), C3(d * 1.72, -4.45, 9.3)], .15 * cm, .13 * cm, .12)
    # mouth: lips are soft volumes on a curved muzzle, the upper one thinner, corners a little down
    c.push(C3(0, -5.6, 9.9), (.24 * cm, .75 * cm, .5 * cm), -.09 * cm)
    for d in (-1, 1): c.push(C3(d * .40, -5.7, 9.9), (.14 * cm, .7 * cm, .5 * cm), .06 * cm)
    base = Clay(C3(-4, -9, 4), C3(4, -4, 12), vox * 2); g = np.stack(np.meshgrid(*base.ax, indexing='ij'), -1).reshape(-1, 3); base.D = c.at(g).reshape(base.D.shape).astype(np.float32); lie = lambda pts, l: [base.snap(C3(x, y, 7.5), (0, 0, 1), 4.5 * U, l * U) for x, y in pts]
    for d in (-1, 1):
        c.add(Pa(lie([(d * 2.60, -6.86), (d * 1.75, -6.55), (d * .85, -6.36), (d * .38, -6.30), (0, -6.39)], -.10), [q * U for q in (.10, .24, .31, .32, .30)], 6), .012); c.add(Pa(lie([(d * 2.45, -6.98), (d * 1.6, -7.16), (d * .7, -7.22), (0, -7.22)], -.10), [q * U for q in (.10, .25, .32, .33)], 6), .015)
        c.push(C3(d * 2.85, -6.95, 8.4), (.40 * cm, .45 * cm, .6 * cm), -.05 * cm)
    c.crease(on([(-2.72, -6.98), (-1.7, -6.82), (-.6, -6.77), (0, -6.82), (.6, -6.77), (1.7, -6.82), (2.72, -6.98)]), .095 * cm, .26 * cm, .15)
    c.push(C3(0, -8.35, 9.2), (1.5 * cm, .42 * cm, .8 * cm), -.16 * cm)
    # eyes: a ball in the socket, lids with real thickness wrapped over it, a fold of brow skin above
    for d, e in zip((-1, 1), EYE_C):
        c.add(E(e, (EYE_R + .20 * U,) * 3), .012)
        c.add(cP([(d * 1.75, .54, 8.02), (d * 2.5, .86, 8.42), (d * 3.5, .98, 8.38), (d * 4.5, .72, 7.74), (d * 5.15, .14, 6.98)], [.24, .38, .44, .42, .26]), .013)                    # the fold, lower and heavier at the outside
        c.add(cP([(d * 1.85, -.78, 7.95), (d * 2.7, -1.22, 8.10), (d * 3.7, -1.22, 7.90), (d * 4.7, -.72, 7.30)], [.20, .27, .27, .20]), .018)                                           # lower lid settles into the cheek
        def slit(x, y, z, e=e, d=d):
            x, y, z = (x - e[0]) * d / U, (y - e[1]) / U, (z - e[2]) / U; up, lo = lid_edges(x); q = np.maximum(np.maximum(y - up, lo - y), np.maximum(-1.55 - x, x - 1.65) * .6); return np.maximum(q, .2 - z) * U
        c.cut(Clay.field((e[0] - .070, e[1] - .035, e[2]), (e[0] + .070, e[1] + .035, e[2] + .07), slit), .0022); c.cut(E(e, (EYE_R + .0004,) * 3), .0008)
        c.add(cE((d * 1.74, -.13, 7.86), (.17, .15, .20)), .006)                                                                                                   # the pink corner beside the nose
        X = lambda pts, l=0.0: [c.snap(C3(d * (3.2 + a), b, 7), (0, 0, 1), 3 * U, l * U) for a, b in pts]
        c.crease(X([(-1.35, .36), (-.6, .72), (.4, .74), (1.3, .46), (1.9, .10)]), .080 * cm, .12 * cm, .1)                                                      # upper lid crease
        c.crease(X([(-1.4, -.62), (-.75, -1.22), (.1, -1.55), (1.0, -1.55)]), .20 * cm, .10 * cm, .3)                                                         # tear trough
    # what forty hard years leave: a frown, two forehead lines, the fold beside the nose
    for d in (-1, 1):
        c.push(C3(d * 1.40, 1.50, 9.9), (.65 * cm, .50 * cm, .7 * cm), .17 * cm); c.crease(on([(d * .54, 1.05), (d * .64, 1.8), (d * .50, 3.0)]), .16 * cm, .15 * cm, .25)
        c.crease(on([(d * 1.95, -3.75), (d * 2.55, -4.6), (d * 3.05, -5.6), (d * 3.25, -6.3)]), .30 * cm, .13 * cm, .25)
    for y, w, h in ((4.1, 3.6, .075), (5.1, 3.1, .055)): c.crease(on([(-w, y - .25), (-w * .5, y + .12), (0, y - .10), (w * .45, y + .14), (w * .95, y - .20)]), .11 * cm, h * cm, .35)
    # ears
    for d in (-1, 1):
        q = lambda y, z, x=0.0: (d * (7.15 + x + .030 * (2 - z)), y, z)
        c.add(cE(q(-1.0, -1.0, .15), (.42, 2.5, 1.45), (-.22, 0, 0)), .012); c.push(C3(*q(-1.1, -.6, .65)), (.6 * cm, 1.35 * cm, .72 * cm), -.55 * cm)
        c.add(cP([q(-.9, .55, .2), q(.75, .45, .42), q(1.55, -.7, .62), q(1.1, -2.0, .72), q(-.6, -2.35, .70), q(-2.3, -1.6, .55), q(-3.35, -.35, .35)], [.18, .22, .25, .25, .23, .24, .40]), .008)
        c.add(cP([q(.6, -.6, .30), q(-.3, -1.35, .52), q(-1.6, -1.25, .50), q(-2.2, -.35, .35)], [.14, .21, .20, .16]), .010); c.add(cE(q(-1.15, .35, .35), (.25, .42, .30)), .010)
    # a living face is never quite even
    X = c.ax[0][:, None, None]; Y = c.ax[1][None, :, None]; Z = c.ax[2][None, None, :]
    c.push(C3(2.4, 2.2, 9.7), (1.1 * cm, .5 * cm, .8 * cm), .05 * cm); c.push(C3(-3.0, -7.0, 8.6), (.5 * cm, .5 * cm, .6 * cm), -.05 * cm); c.push(C3(.12, -1.3, 10.4), (.4 * cm, .8 * cm, .5 * cm), .05 * cm)
    c.rough(.060, .0011, 3); c.rough(.016, .00030, 5, 2); return c

# ---------------- skin ----------------
SKIN = (.640, .632, .612)                                                                         # the grey of ash: he has been dead longer than anyone
FACE_CRACKS = [((4.9, .1, 7.0), (.9, -.25, -.5), 6.5, .150, 1), ((3.0, -1.6, 7.9), (.15, -1, .1), 6.0, .150, 1), ((4.3, 1.9, 8.0), (.45, 1, -.4), 6.5, .145, .95),
    ((-4.9, .1, 7.0), (-.9, .30, -.5), 5.5, .135, .9), ((-3.6, -1.6, 7.7), (-.35, -1, .1), 7.0, .165, 1), ((-2.2, 2.5, 9.2), (-.10, 1, -.1), 7.5, .175, 1), ((-1.8, -.7, 8.7), (.35, -1, .4), 3.4, .100, .8), ((1.8, 8.4, 7.4), (-.25, -1, .3), 5.0, .120, .35)]      # they start at his burning eyes, in cm
BODY_CRACKS = [((5.8, 7.5, -2.5), (.1, -1, .4), 12, .24, .95), ((-4.6, 8.0, -3.0), (-.1, -1, .3), 7, .18, .6), ((1.0, 5.0, -.5), (.25, -1, .1), 6, .15, .5), ((20.5, 1.6, -6.0), (.1, -1, .6), 17, .30, 1), ((17.0, 1.4, -5.0), (-1, -.35, .4), 14, .26, .95), ((3.0, -4.5, 1.0), (1, -.35, 0), 13, .24, .85), ((10.0, -7.0, 2.0), (.3, -1, 0), 12, .24, .7), ((23.8, -9.0, -7.0), (0, -1, .1), 10, .22, .5), ((.4, -.5, -.5), (.3, -1, .3), 9, .18, .6)]
HAIRLINE = ([0, .3, .62, 1.0, 1.3, 1.55, 1.9, 2.4, 3.15], [.222, .236, .212, .118, .020, -.060, -.110, -.200, -.240])
CHEEK = ([0, .20, .33, .45, .6, .85, 1.1, 1.3, 1.45, 1.6], [-.268, -.266, -.232, -.196, -.165, -.122, -.072, -.022, .020, .040])           # the top of the beard, by the angle round the face
def cm_of(P): return P[:, 0] / U, (P[:, 1] - Y0) / U, (P[:, 2] - Z0) / U
def face_zones(P, N):
    """fine lines only where skin really folds, and where it is oily, flushed or bristly"""
    x, y, z = cm_of(P); ax = np.abs(x); blob = lambda cx, cy, cz, r: np.exp(-(((ax - cx) / r[0]) ** 2 + ((y - cy) / r[1]) ** 2 + ((z - cz) / r[2]) ** 2)); ang = np.arctan2(np.abs(P[:, 0]), P[:, 2])
    a1 = sm(y, 2.6, 3.4) * (1 - sm(y, 6, 7.5)) * (1 - sm(ax, 3.6, 5)) * (z > 0) * .26; dx, dy = ax - 4.6, y - .1; r = np.hypot(dx, dy); a2 = sm(r, .3, .7) * (1 - sm(r, 1.4, 2.4)) * (dx > 0) * .09; dx3, dy3 = ax - 3.2, y; r3 = np.hypot(dx3, dy3); a3 = sm(-dy3, .75, 1.0) * (1 - sm(-dy3, 1.4, 2.2)) * (1 - sm(np.abs(dx3), 1.2, 1.9)) * (z > 4) * .15
    M = np.stack([a1, a2, a3], 1); i = M.argmax(1); k = np.arange(len(P)); f = np.stack([P[:, 1], np.arctan2(dy, dx) * 1.4 * U, r3 * U], 1)[k, i]; g_ = np.stack([P[:, 0], r * U, np.arctan2(dx3, -dy3) * 2 * U], 1)[k, i]
    oil = blob(0, -2.4, 11, (1.0, 2.6, 2)) * .8 + blob(0, 4.5, 9.5, (3, 2.2, 3)) * .6 + blob(4.6, -1.9, 7, (1.4, .9, 2)) * .6 + blob(0, -7.2, 10, (1.8, .5, 1.5)) * .7; red = blob(0, -3.8, 11, (1.7, 1.1, 2.2)) * .6 + blob(4.4, -3.0, 7, (1.8, 1.5, 2.4)) * .45 + blob(7.4, -1, -.5, (1, 2.6, 2)) * .5
    stub = sm(np.interp(ang, *CHEEK) - P[:, 1], -.030, .012) * (P[:, 1] > -.52) * (z > -2); lip = blob(0, -5.3, 10, (2.6, .75, 2.2)); return {'Flow': np.stack([f, g_, M[k, i]], 1), 'Zone': np.clip(np.stack([oil * .5, red, np.maximum(stub, lip)], 1), 0, 1), 'Crack': fractures(P, N, [(C3(*a), d, l * U, w * U, h) for a, d, l, w, h in FACE_CRACKS], 5)}
def face_paint(P, N, base):
    x, y, z = cm_of(P); ax = np.abs(x); C = np.tile(np.array(SKIN, np.float32), (len(P), 1)); blob = lambda cx, cy, cz, r: np.exp(-(((ax - cx) / r[0]) ** 2 + ((y - cy) / r[1]) ** 2 + ((z - cz) / r[2]) ** 2)); ang = np.arctan2(np.abs(P[:, 0]), P[:, 2])
    def to(col, k): nonlocal C; k = np.clip(k, 0, 1)[:, None]; C = C * (1 - k) + np.array(col, np.float32) * k
    to((.66, .65, .60), blob(0, 5, 9, (3.6, 2.4, 4)) * .5); to((.50, .47, .49), blob(0, -3.8, 11, (1.8, 1.1, 2.2)) * .40 + blob(4.4, -3.0, 7, (1.9, 1.6, 2.4)) * .30 + blob(7.4, -1, -.5, (1, 2.6, 2)) * .45)
    to((.15, .14, .17), blob(3.2, .1, 8, (2.2, 1.30, 1.6)) * .82 + blob(1.7, .2, 8, (.7, 1.0, 1.0)) * .40); to((.34, .33, .37), blob(4.7, -5.6, 6, (1.5, 1.8, 2.4)) * .50)                      # shadowed eyes, hollow cheeks
    dx = (ax - 3.2); up, lo = lid_edges(dx); on = (z > 6.4) & (np.abs(dx) < 1.95); to((.085, .055, .05), np.exp(-((y - up - .045) / .075) ** 2) * on * .92); to((.05, .05, .05), np.exp(-((y - lo + .04) / .075) ** 2) * on * .55); to((.10, .09, .10), blob(1.72, -.12, 7.9, (.16, .14, .3)) * .8)     # lash line, wet lower rim
    lipz = blob(0, -6.42, 10, (1.9, .30, 1.6)) + blob(0, -7.2, 10, (1.7, .36, 1.6)); to((.30, .28, .31), np.clip(lipz * 1.4, 0, .70)); to((.05, .04, .05), np.exp(-((y + 6.80 - .02 * np.sin(x * 2)) / .07) ** 2) * (ax < 2.7) * (z > 7.5) * .85)
    b = sm(np.interp(ang, *CHEEK) - P[:, 1], -.014, .016) * (z > -2) * (y > -16); to((.15, .115, .10), b * .80 * (1 - np.clip(lipz * 1.6, 0, 1))); to((.16, .125, .11), blob(0, -5.45, 10, (2.7, .62, 2.4)) * .85)                                           # skin seen between beard hairs
    to((.075, .06, .055), sm(P[:, 1] - np.interp(ang, *HAIRLINE), -.012, .020) * .96); brow = np.interp(ax, [.9, 2.3, 3.9, 5.0, 5.7], [1.22, 1.66, 2.28, 2.16, 1.60]); to((.13, .10, .09), np.exp(-((y - brow) / .34) ** 2) * sm(ax, .7, 1.4) * (1 - sm(ax, 5.0, 5.8)) * (z > 4) * .72); return C

# ---------------- neck, shoulders and chest: centimetres from the pit of the throat ----------------
W, PIT = .0334, (0, 1.345, .10); HS, HY = 1.06, 1.985                                              # his head sits at (0, HY, -.02) from his chest, HS times its own size
B3 = lambda x, y, z: (PIT[0] + x * W, PIT[1] + y * W, PIT[2] + z * W)
def bE(c, r, rot=None): return E(B3(*c), tuple(q * W for q in r), rot)
def bP(pts, r, steps=6): return Pa([B3(*p) for p in pts], [q * W for q in r], steps)
# ---------------- his right arm lies on the ledge. The cloak is sculpted over it in one piece and bends with it. Same numbers as ARM in game.js ----------------
OFF = Vector((.06, .10, -.35))                                                                        # from his chest to the window
ARM_S, ARM_W, ARM_P, ARM_1, ARM_2 = Vector((-.59, 1.31, -.46)), Vector((-.01, 1.195, .166)), Vector((-.18, -.095, 1.0)), 1.035, .87      # shoulder, resting wrist, which way the elbow points, then real lengths: 31 cm of upper arm, 26 cm of forearm
def limb():
    """shoulder, elbow, wrist and the way each half of the arm runs, seen from his chest"""
    d = ARM_W - ARM_S; D = d.length; d /= D; a = (ARM_1 ** 2 - ARM_2 ** 2 + D * D) / (2 * D); p = (ARM_P - d * ARM_P.dot(d)).normalized(); e = ARM_S + d * a + p * math.sqrt(ARM_1 ** 2 - a * a)
    return ARM_S - OFF, e - OFF, ARM_W - OFF, (e - ARM_S).normalized(), (ARM_W - e).normalized()
def along_arm(P):
    """points as seen from the forearm: the wrist at 0, the forearm along z"""
    s, e, w, u, z = limb(); y = (Vector((0, 1, 0)) - z * z.y).normalized(); x = y.cross(z); return (np.asarray(P, np.float32) - np.array(w, np.float32)) @ np.array((x, y, z), np.float32).T
def body(vox=.004, arm=False):
    c = Clay((-.93, .72, -.52), (.93, 1.92, .30), vox); on = lambda pts, l=0.0: [c.snap(B3(x, y, 0), (0, 0, 1), .45, l * W) for x, y in pts]
    c.add(bE((0, -14.5, -7.6), (15.0, 15.5, 10.0)), .05)                                                                                        # rib cage
    c.add(bP([(0, -4, -8.4), (0, 1, -7.5), (0, 6, -6.1), (0, 12, -4.9), (0, 17, -4.5)], [7.4, 6.6, 5.9, 5.75, 5.6]), .06)                                        # the neck leans forward
    for d in (-1, 1):
        c.add(bP([(d * 2.4, 13.5, -8.6), (d * 5.0, 6.5, -9.2), (d * 10.0, 2.7, -8.8), (d * 17.5, .6, -7.8)], [2.6, 3.1, 3.0, 2.6]), .060)                          # trapezius, from the skull to the point of the shoulder
        if arm and d < 0: continue                                                                # this one is no stump, it reaches forward: see sleeve()
        c.add(bP([(d * 19.6, -3.2, -7.6), (d * 21.4, -10, -7.6), (d * 22.0, -18, -7.0), (d * 22.4, -27, -6.2)], [5.0, 5.0, 4.4, 3.8]), .05)                                                  # upper arm
        c.add(bE((d * 20.4, -4.4, -6.2), (4.9, 7.4, 5.0), (0, 0, d * .16)), .035).add(bE((d * 21.4, -4.8, -8.8), (4.6, 7.2, 5.0), (0, 0, d * .18)), .030)             # front and side heads of the deltoid
    for d in (-1, 1):
        c.add(bE((d * 8.4, -9.6, -1.5), (8.4, 6.2, 4.3), (0, d * .22, d * .16)), .045)                                                                      # chest muscle, a fan that ends under the deltoid
        c.add(bP([(d * 4.0, -3.4, -1.6), (d * 9.5, -4.0, -2.0), (d * 14.5, -5.6, -3.4), (d * 18.6, -8.6, -5.0)], [2.5, 2.9, 2.7, 2.0]), .045)
        c.add(bP([(d * 1.5, -2.6, -4.0), (d * 5.5, -2.3, -4.3), (d * 10, -1.9, -5.2), (d * 17.5, -1.8, -7.2)], [3.3, 3.7, 3.7, 3.7]), .050)                                                # everything the collarbone rests on
        c.add(bP([(d * 10.5, -10.6, -2.6), (d * 15.0, -10.0, -4.2), (d * 18.6, -8.0, -6.0)], [3.6, 3.3, 2.6]), .05).add(bP([(d * 12.5, -15.5, -8.0), (d * 16.6, -10, -9.2), (d * 19, -6, -9)], [4.2, 3.9, 3.0]), .06)      # the chest tucks under the arm, the back closes the armpit
        c.push(B3(d * 7.4, 3.0, -4.2), (2.4 * W, 1.3 * W, 2.0 * W), -.45 * W)                                                                              # hollow behind the collarbone
        c.add(bP([(d * 1.9, -.45, -.95), (d * 5.5, .35, -.75), (d * 9.5, .95, -2.2), (d * 13.8, 1.50, -4.7), (d * 17.8, 1.55, -6.3)], [.95, .66, .60, .68, .88]), .030)      # collarbone: forward, then back to the shoulder
        c.add(bP([(d * 6.0, 16.0, -6.2), (d * 4.9, 10.0, -3.0), (d * 3.0, 4.0, -1.55), (d * 1.35, -.1, -.65)], [1.35, 1.20, .92, .60]), .036)                          # from behind the ear to the breastbone
        c.add(bP([(d * 5.5, 11.5, -4.6), (d * 5.0, 5.5, -3.5), (d * 4.8, 1.2, -2.2)], [.95, .80, .50]), .045)                                                     # and its second head, to the collarbone
    c.add(bP([(0, 9.5, -.9), (0, 4.5, -1.9), (0, 1.0, -2.0)], [1.55, 1.45, 1.35]), .035).add(bE((0, 6.6, -.35), (.95, 1.35, 1.10)), .022)                            # windpipe and Adam's apple
    c.push(B3(0, .5, -.7), (1.05 * W, 1.35 * W, 1.6 * W), -.75 * W)
    c.line(on([(0, -1.6), (0, -5), (0, -9), (0, -13.5)]), .95 * W, -.55 * W, 5)                                                                                # breastbone
    for d in (-1, 1):
        c.line(on([(d * 12.6, .1), (d * 14.4, -3.0), (d * 15.9, -6.4), (d * 17.0, -10.0)]), .62 * W, -.42 * W, 6)                                                   # the groove between chest and shoulder
        c.line(on([(d * 19.0, .2), (d * 20.9, -4.5), (d * 21.6, -9.5)]), .75 * W, -.16 * W, 6)
        for k in range(4): c.line(on([(d * (2.0 + .3 * k), -4.6 - 2.1 * k), (d * (7 + .6 * k), -5.2 - 1.7 * k), (d * (12.6 + .6 * k), -6.2 - 1.0 * k)]), .60 * W, -.075 * W, 5)      # fibres of the chest
        c.line(on([(d * 18.6, -2.2), (d * 19.3, -5.0), (d * 18.9, -8.2), (d * 19.8, -12)]), .17 * W, .10 * W, 6)                                                    # one vein over the shoulder
    c.line([c.snap(B3(-3.4, y, 0), (-.3, 0, 1), .3) for y in (10.5, 8, 5.4, 3)], .16 * W, .07 * W, 6)
    c.rough(.10, .0022, 3); c.rough(.026, .0005, 5, 2); return c
def hem(x, y, z):
    """how far a point lies under the cloak's edge, in cm: it runs from the right side of his neck down across his chest"""
    x, y = (x - PIT[0]) / W, (y - PIT[1]) / W; return (x + 3.6) * -.655 + (y - 3.0) * -.756 + .35 * np.sin(x * .42 + .6)
def cloak(b, arm=False):
    vox = b.vox; c = Clay(b.lo, b.lo + (np.array(b.D.shape) - 1) * vox, vox); c.D = (b.D - .75 * W).astype(np.float32); rng = random.Random(7)
    if not arm: c.add(bE((-19.8, -4.8, -7.4), (6.2, 8.2, 7.4)), .06)
    c.add(bP([(-5.0, 5.0, -8.8), (-10.5, 2.6, -7.8), (-17.5, .9, -7.4)], [3.4, 4.2, 4.3]), .06).add(bE((-8, -8.6, -2.6), (10.5, 8.4, 6.2)), .08).add(bE((3, -13, -3.2), (12, 6.5, 6.4)), .08); c.soften(3)
    X, Y, Z = c.ax[0][:, None, None], c.ax[1][None, :, None], c.ax[2][None, None, :]; h = hem(X, Y, Z); on = lambda pts: [c.snap(B3(x, y, 0), (0, 0, 1), .45) for x, y in pts]
    for k in range(15):                                                                      # folds are pulled tight at the shoulder and open out across him
        u = k / 14 + rng.uniform(-.018, .018); x0, y0, x1 = -5.4 - 12.6 * u, 2.4 - 1.3 * u, 16.5 - 34 * u; pts = [(x0 + (x1 - x0) * t ** (1.0 + .25 * u) + .5 * math.sin(t * 5 + k), y0 + (-15.5 - y0) * t ** (1.12 - .25 * u) - 1.3 * math.sin(t * math.pi) * (1 - u)) for t in np.linspace(0, 1, 9)]
        c.line(on(pts), (.62 + .40 * rng.random()) * W, (.62 if k % 2 else -.78) * W * rng.uniform(.75, 1.15), 5, False)
    for k, x in enumerate(() if arm else (-19.6, -21.4, -23.2, -24.8)): c.line([c.snap(B3(x + .5 * math.sin(y), y, 0), (-.45, 0, 1), .5) for y in (-1.5, -5, -9, -14)], .75 * W, (-.60 if k % 2 else .45) * W, 5)
    roll = np.exp(-((h - .55) / .55) ** 2) * .42 + np.exp(-((h - 2.7) / .70) ** 2) * .55 - np.exp(-((h - 1.65) / .45) ** 2) * .40 - np.exp(-((h - 3.9) / .55) ** 2) * .40; c.D = c.D - (roll * W).astype(np.float32)                         # the edge lies in thick rolls
    if arm: c = sleeve(c); X, Y, Z = c.ax[0][:, None, None], c.ax[1][None, :, None], c.ax[2][None, None, :]; h = hem(X, Y, Z)
    c.rough(.07, .0030, 5); k = .010; a, q = c.D, -h * W; t = np.clip(.5 + .5 * (q - a) / k, 0, 1); c.D = (a + (q - a) * t + k * t * (1 - t)).astype(np.float32); return c
def sleeve(c):
    """the same cloth goes on over his shoulder, down his arm to the elbow and on to the iron guard"""
    a, b = int(.13 / c.vox) + 1, int(.78 / c.vox) + 1; n = np.array(c.D.shape); r = Clay(c.lo, c.lo, c.vox); r.lo = c.lo - np.array((a * c.vox, 0, 0), np.float32); r.D = np.pad(c.D, ((a, 0), (0, 0), (0, b)), constant_values=.2); r.ax = [r.lo[i] + np.arange(r.D.shape[i], dtype=np.float32) * c.vox for i in range(3)]; c = r      # room for the arm
    s, e, w, u, f = limb(); up = Vector((0, 1, 0)); L = lambda k: s.lerp(e, k); rng = random.Random(11); inn = Vector((0, 1, 0)).cross(u).normalized(); inn = inn if inn.x > 0 else -inn; o = (u - f).normalized()
    c.add(Pa([tuple(s - u * .07 + up * .035 + inn * .05), tuple(s + up * .022), tuple(L(.22) + up * .008), tuple(L(.45)), tuple(L(.70)), tuple(L(.90)), tuple(e)], [.150, .176, .168, .144, .120, .108, .100], 6), .085)      # shoulder cap, upper arm
    c.add(Pa([tuple(L(.05) - up * .06), tuple(L(.30) - up * .055), tuple(L(.62) - up * .028)], [.150, .125, .092], 6), .06)                                                 # cloth hangs under the arm
    c.add(E(tuple(L(.16) + inn * .17 - up * .050), (.13, .085, .15)), .11)                                                                                    # and is caught between arm and chest
    c.add(E(tuple(e - o * .008), (.094, .094, .094)), .04).add(E(tuple(e + o * .060 - up * .020), (.040, .042, .040)), .045).add(Pa([tuple(e), tuple(e + f * .12), tuple(e + f * .25), tuple(e + f * .375)], [.102, .130, .142, .150], 6), .05)      # elbow, forearm
    lo, hi = np.array(tuple(s), np.float32) - .42, np.array(tuple(L(.55)), np.float32) + .42; q, X, Y, Z = c._cut(lo, hi); k = np.clip(((X - s.x) * u.x + (Y - s.y) * u.y + (Z - s.z) * u.z) / ARM_1, 0, 1); k = np.clip((.36 - np.sqrt((X - s.x - k * ARM_1 * u.x) ** 2 + (Y - s.y - k * ARM_1 * u.y) ** 2 + (Z - s.z - k * ARM_1 * u.z) ** 2)) / .12, 0, 1)[1:-1, 1:-1, 1:-1]
    for _ in range(4):                                                                       # no seam where the arm meets him
        D = c.D[q]; m = D[1:-1, 1:-1, 1:-1]; v = (m * 2 + D[2:, 1:-1, 1:-1] + D[:-2, 1:-1, 1:-1] + D[1:-1, 2:, 1:-1] + D[1:-1, :-2, 1:-1] + D[1:-1, 1:-1, 2:] + D[1:-1, 1:-1, :-2]) / 8; m += (v - m) * k
    out = lambda at, d, far=.17: Vector(c.snap(tuple(at + d * .06), tuple(d), far)); rnd = lambda ax, a: (up - ax * ax.dot(up)).normalized() * math.cos(a) + ax.cross(up).normalized() * math.sin(a) * (1 if ax.cross(up).dot(inn) > 0 else -1)
    for k in range(8):                                                                       # long folds start at his neck, cross the shoulder and run down to the elbow
        j = k / 7; a0, a1 = 1.25 - 2.75 * j + rng.uniform(-.08, .08), .55 - 2.0 * j + rng.uniform(-.15, .15); top = [Vector(c.snap(B3(x, 3.0, z), (0, 1, 0), .30)) for x, z in ((-7.5 - 2.6 * j, -4.6 - 5.0 * j), (-12.5 - 1.6 * j, -4.8 - 4.6 * j))]
        run = [out(L(t), rnd(u, a0 + (a1 - a0) * t)) for t in np.linspace(.06, (.70, .46, .80, .54)[k % 4], 5)]; c.crease([tuple(p) for p in (top if k % 3 != 1 else top[1:]) + run], .0165 + .007 * rng.random(), .0165 * rng.uniform(.75, 1.15), .45, 4)
    for k in range(4):                                                                       # tight folds fan out from the crook of the elbow
        t = .92 - .060 * k; a = 1.70 + rng.uniform(-.1, .1); b = (-.65, .10, -.35, .45)[k]; c.crease([tuple(out(L(t - (.05 + .055 * k) * i / 6 + .008 * math.sin(i * 1.4)), rnd(u, a + (b - a) * i / 6))) for i in range(7)], .0130 + .003 * rng.random(), .0150 * (1 - .10 * k), .50, 4)
    for k in range(4):
        t = .050 + .070 * k; a = 1.75 + rng.uniform(-.1, .1); b = -.9 + .15 * k + rng.uniform(-.2, .2); c.crease([tuple(out(e + f * (t + .030 * (1 - k * .25) * i / 6), rnd(f, a + (b - a) * i / 6))) for i in range(7)], .0110 + .003 * rng.random(), .0110, .50, 4)
    for a, b, g in ((.25, .82, .0085), (.85, .90, .0075)): c.crease([tuple(p) for p in (out(e - o * .01, (o + up * a * 2).normalized()), out(L(.94), (o * .4 + up * (a + .5)).normalized()), out(L(b), (up + inn * .5).normalized()))], .0140, g, .4, 5)      # pulled from the point of the elbow up to the crook
    v = f.cross(up).normalized(); v = v if v.z > 0 else -v
    for a, b, g in ((-.95, -.10, .0095), (-.35, .55, .0085), (.25, 1.15, .0075)): c.crease([tuple(out(e + f * (.37 * i / 6 - .035), (v + o * max(0, .9 - i * .35) + up * (a + (b - a) * i / 6)).normalized())) for i in range(6)], .0135, g, .45, 5)      # and twisted round the forearm
    sl, X, Y, Z = c._cut(np.array(tuple(e.lerp(w, .5)), np.float32) - .42, np.array(tuple(e.lerp(w, .5)), np.float32) + .42); G = np.broadcast_arrays(X, Y, Z); g = along_arm(np.stack([q.ravel() for q in G], 1)).reshape(G[0].shape + (3,)); near = np.hypot(g[..., 0], g[..., 1]); D = c.D[sl]
    D = np.maximum(D, np.where((near < .19) & (g[..., 2] > -.61) & (g[..., 2] < .1), .134 - near - np.clip(-.542 - g[..., 2], 0, 1) * 2.1, -9)); D = np.maximum(D, np.where((near < .19) & (g[..., 2] < .1), g[..., 2] + .530, -9)); c.D[sl] = D.astype(np.float32)      # an open cuff behind the iron guard
    Y, Z = c.ax[1][None, :, None], c.ax[2][None, None, :]; a, q = c.D, np.where(Z > .32, 1.079 - OFF.y - Y, -9).astype(np.float32); t = np.clip(.5 + .5 * (q - a) / .012, 0, 1); c.D = (a + (q - a) * t + .012 * t * (1 - t)).astype(np.float32); return c      # it lies flat on the stone
def robe_weights(P):
    """what moves each point of the cloak: 19 his chest, 18 the upper arm, 17 the forearm"""
    s, e, w, u, f = limb(); st = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1)); away = lambda a, b: (lambda t: (t, np.linalg.norm(P - np.array(a) - np.clip(t, 0, 1)[:, None] * np.array(b - a), axis=1)))(((P - np.array(a)) @ np.array(b - a)) / (b - a).length_squared)
    t, d = away(s, e); _, g = away(e, w); own = np.maximum(st((.27 - d) / .11) * st((t - .02) / .40), st((.27 - g) / .10)); k = st(((P - np.array(e)) @ np.array((u + f).normalized()) + .075) / .15)
    J_ = np.zeros((len(P), 4), np.uint16); J_[:, 0], J_[:, 1], J_[:, 2] = 17, 18, 19; W_ = np.zeros((len(P), 4), np.float32); W_[:, 0], W_[:, 1], W_[:, 2] = own * k, own * (1 - k), 1 - own; return J_, W_
def bare(b):
    """what shows of his skin: nothing is kept under the cloak"""
    X, Y, Z = b.ax[0][:, None, None], b.ax[1][None, :, None], b.ax[2][None, None, :]; c = Clay(b.lo, b.lo + (np.array(b.D.shape) - 1) * b.vox, b.vox); c.D = np.maximum(b.D, (hem(X, Y, Z) - 2.4) * W).astype(np.float32); return c
def bare_paint(P, N, base):
    x, y, z = (P[:, 0] - PIT[0]) / W, (P[:, 1] - PIT[1]) / W, (P[:, 2] - PIT[2]) / W; ax = np.abs(x); C = np.tile(np.array(SKIN, np.float32), (len(P), 1)); blob = lambda cx, cy, r: np.exp(-(((ax - cx) / r[0]) ** 2 + ((y - cy) / r[1]) ** 2))
    def to(col, k): nonlocal C; k = np.clip(k, 0, 1)[:, None]; C = C * (1 - k) + np.array(col, np.float32) * k
    to((.52, .50, .53), blob(19.5, -1, (4, 3)) * .30 + blob(0, 1.0, (2.4, 2.4)) * .35); to((.40, .39, .43), blob(7.6, 3.0, (3.0, 1.6)) * .30); to((.17, .13, .115), sm(y, 6.6, 9.5) * (z > -5.5) * .62)                       # beard shadow runs down his throat
    fuzz = np.exp(-(ax / (2.4 + np.clip(-y - 4, 0, 9) * .35)) ** 2) * sm(-y, 3.2, 7); to((.34, .25, .21), fuzz * .22); return C
def bare_zones(P, N):
    x, y, z = (P[:, 0] - PIT[0]) / W, (P[:, 1] - PIT[1]) / W, (P[:, 2] - PIT[2]) / W; neck = sm(y, 3, 5) * (1 - sm(y, 9, 12)) * .16; oil = np.exp(-(((np.abs(x) - 20) / 4) ** 2 + ((y + 2) / 5) ** 2)) * .5; stub = np.maximum(sm(y, 7.5, 10) * (z > -5.5), np.exp(-(x / 3.2) ** 2) * sm(-y, 4, 8) * .30)
    return {'Flow': np.stack([P[:, 1], P[:, 0], neck], 1), 'Zone': np.stack([oil * .5, np.zeros_like(x) + .06, stub], 1), 'Crack': fractures(P, N, [(B3(*a), d, l * W, w * W, h) for a, d, l, w, h in BODY_CRACKS], 9)}
def cloak_paint(P, N, base):
    """black wool with a worn gold key along its edge"""
    h = hem(*P.T); C = np.tile(np.array([[.108, .106, .128]], np.float32), (len(P), 1)); x, y = (P[:, 0] - PIT[0]) / W, (P[:, 1] - PIT[1]) / W; a = (x * .756 - y * .655 + (P[:, 2] - PIT[2]) / W * .5) / 1.30; b = (h - .28) / 1.05; u = a - np.floor(a); w = .15; key = np.zeros(len(P), bool)
    for x0, y0, x1, y1 in ((0, 0, 1, w), (0, 0, w, 1), (0, 1 - w, .80, 1), (.80 - w, .36, .80, 1), (.38, .36, .80, .36 + w)): key |= (u >= x0) & (u <= x1) & (b >= y0) & (b <= y1)
    C[key | ((b > 1.18) & (b < 1.30))] = (.56, .41, .17); q = along_arm(P); z = q[:, 2]; near = (np.hypot(q[:, 0], q[:, 1]) < .19) & (z < -.49); C[near & (((z > -.542) & (z < -.531)) | ((z > -.570) & (z < -.560)))] = (.56, .41, .17)
    a = np.arctan2(q[:, 1], q[:, 0]) / math.tau * 26; b = (z + .5595) / .017; u = a - np.floor(a); C[near & (b > .1) & (b < .9) & ((np.abs(u - .5) < .16) | ((b > .62) & (u < .5)) | ((b < .38) & (u > .5)))] = (.56, .41, .17); return C      # and round the cuff

# ---------------- hair and beard ----------------
def grown(c, me, shoulders, seed=12):
    """dark waves to his shoulders, a full short beard, straight brows"""
    rng = np.random.default_rng(seed); V_, N_ = verts_np(me), normals_np(me); ax = np.abs(V_[:, 0]); ang = np.arctan2(ax, V_[:, 2]); lo, hi = c.lo + .01, c.lo + (np.array(c.D.shape) - 1) * c.vox - .01; sl, sh = shoulders.lo + .02, shoulders.lo + (np.array(shoulders.D.shape) - 1) * shoulders.vox - .02
    def solid(P):
        P = np.asarray(P, np.float32); q = np.clip(P, lo, hi); a = c.at(q) + np.linalg.norm(P - q, axis=-1); p = P * HS + np.array([0, HY, -.02], np.float32); q = np.clip(p, sl, sh); return np.minimum(a, (shoulders.at(q) + np.linalg.norm(p - q, axis=-1)) / HS)
    outward = lambda p: unit(p - np.stack([p[..., 0] * .1, np.clip(p[..., 1], -.5, .10) * .85, np.full_like(p[..., 0], -.05)], -1))
    def pick(mask, n): i = rng.choice(np.where(mask)[0], n, replace=n > mask.sum()); return V_[i].astype(np.float64), N_[i].astype(np.float64)
    dark = lambda paths, deep, l0=.34: np.clip(l0 + (1 - l0) * np.clip(np.linspace(0, 1, paths.shape[1])[None] * 3.0, 0, 1), 0, 1) * np.asarray(deep)[:, None]
    tone = lambda n, grey: np.array([.215, .172, .150]) * rng.uniform(.6, 1.45, (n, 1)) * (1 - grey) + np.array([.60, .585, .56]) * rng.uniform(.7, 1.0, (n, 1)) * grey
    scalp = (V_[:, 1] > np.interp(ang, *HAIRLINE)) & (V_[:, 1] > -.27); inner = (V_[:, 1] > np.interp(ang, *HAIRLINE) + .045) | (V_[:, 2] < -.03); part_ = scalp & (ax < .035) & (V_[:, 2] > -.2); sets, wide = [], 0
    edge = lambda y: np.interp(y, [-.8, -.55, -.40, -.27, -.14, -.05, .06, .14, .22, .30], [.10, .125, .150, .190, .218, .222, .206, .186, .120, .03])                         # his face stays clear
    def comb(P, t):
        s = np.where(P[:, 0] >= 0, 1., -1.); a = np.abs(P[:, 0]); f = np.zeros_like(P); f[:, 0] = s * (.75 * np.clip(1 - a / .2, 0, 1) - .55 * np.clip((a - .30) / .08, 0, 1)); f[:, 2] = np.where(P[:, 1] > .08, -.34, .10 * (P[:, 2] > -.14)); return f
    def clear(P, t):
        s = np.where(P[:, 0] >= 0, 1., -1.); front = np.clip((P[:, 2] - .015) / .06, 0, 1); need = edge(P[:, 1]) + wide * .40; a = np.abs(P[:, 0]); P = P.copy(); P[:, 0] = s * np.where(a < need, a + (need - a) * front * min(1, t * 3.2), a); q = np.hypot(P[:, 0] / CROWN['rx'], (P[:, 2] - CROWN['zc']) / CROWN['rz']); f = np.where(np.abs(P[:, 1] - CROWN['y']) < .034, np.minimum(1, (.965 - wide * .25) / np.maximum(q, 1e-6)), 1); P[:, 0] *= f; P[:, 2] = CROWN['zc'] + (P[:, 2] - CROWN['zc']) * f; return P
    def locks(n, width, lift, amp, var, deep, ln, tint, freq=2.6):
        nonlocal wide
        R, nn = pick(scalp & (inner | (width[1] < .03)), n); k = n // 6; R[:k], nn[:k] = pick(part_, k); s = np.where(R[:, 0] >= 0, 1., -1.)[:, None]; back = R[:, 2:3] < -.05
        d = nn * .55 + np.where(back, nn * .2 + np.array([0, -.5, -.2]), s * np.array([.8, 0, 0]) + np.array([0, .30, -.55])); L_ = rng.uniform(*ln, n) + np.clip(R[:, 1], -.1, .4) * 1.0; wide = rng.uniform(*width, n)
        p = grow(R - nn * .004, d, L_, solid, 22, .72, .9, rng.uniform(*lift, n), comb, clear); p = clump(p, p[rng.choice(n, max(8, n // 8), replace=False)], .62, True); p = waves(p, outward(p), rng.uniform(.6, 1.3, n) * amp, freq, 3, 7.0); p = np.stack([clear(p[:, i], i / 21) for i in range(22)], 1); o = outward(p)
        grey = np.clip(np.exp(-((np.abs(R[:, 0]) - .20) / .035) ** 2) * (R[:, 2] > .0) * .45 + (rng.random(n) < .03) * .35, 0, 1)[:, None] * np.clip((.05 - wide) / .025, .05, 1)[:, None]
        sets.append(cards(p, o, wide, tone(n, grey) * tint, dark(p, rng.uniform(*deep, n)), rng.choice(var, n), twist=rng.uniform(-.45, .45, n), sdf=solid))
    locks(480, (.050, .075), (.006, .016), .010, [0, 0, 1], (.45, .65), (.36, .52), .8); locks(560, (.036, .060), (.018, .042), .026, [0, 1, 1], (.72, 1.), (.38, .60), 1.0); locks(380, (.020, .040), (.034, .064), .034, [1, 2, 2], (.95, 1.25), (.36, .62), 1.15, 3.0)
    locks(420, (.012, .024), (.004, .030), .015, [1, 2, 2], (.7, 1.05), (.36, .58), 1.0); locks(130, (.012, .022), (.044, .070), .034, [2, 3, 3], (1., 1.35), (.32, .58), 1.3, 3.2); long_ = join(sets); sets = []
    jaw = (V_[:, 1] < np.interp(ang, *CHEEK)) & (V_[:, 1] > -.43) & (ang < 1.62) & (N_[:, 1] > -.95) & (V_[:, 2] > -.05)
    def beard(n, width, lift, amp, var, deep, ln, tint):
        R, nn = pick(jaw, n); a = np.abs(R[:, 0]); mid = np.exp(-(a / .10) ** 2); low = sm(-R[:, 1], .16, .32); L_ = (.040 + .055 * low + .070 * mid * low) * rng.uniform(*ln, n); d = nn * .75 + np.array([0, -.85, .10])
        p = grow(R - nn * .004, d, L_, solid, 10, .45, .8, rng.uniform(*lift, n), lambda P, t: np.stack([-P[:, 0] * 1.2 * t, np.zeros(len(P)), .20 * (1 - t) * np.ones(len(P))], 1)); p = clump(p, p[rng.choice(n, max(8, n // 9), replace=False)], .55); o = unit(p - np.stack([p[..., 0] * .35, p[..., 1], np.full_like(p[..., 0], .02)], -1)); p = waves(p, o, rng.uniform(.5, 1.2, n) * amp, 1.05, 8, 14)
        grey = ((rng.random((n, 1)) < .05) * .5 + np.exp(-((a[:, None] - .045) / .016) ** 2) * low[:, None] * .22); sets.append(cards(p, o, rng.uniform(*width, n), tone(n, grey) * tint, dark(p, rng.uniform(*deep, n), .45), rng.choice(var, n), twist=rng.uniform(-.5, .5, n), tip=.5, sdf=solid))
    beard(620, (.026, .042), (.003, .010), .004, [0, 0, 1], (.48, .70), (.75, .95), .85); beard(760, (.018, .032), (.008, .022), .0065, [0, 1, 1], (.75, 1.), (.8, 1.1), 1.0); beard(460, (.010, .020), (.014, .030), .0085, [1, 2, 2], (.95, 1.3), (.7, 1.15), 1.2)
    n = 620; s = np.where(np.arange(n) % 2, 1., -1.); a = rng.uniform(.0, .092, n); y0 = -.162 - rng.uniform(0, 1, n) * .032 - a * .22; R = np.array([c.snap((s[i] * a[i], y0[i], .1), (0, 0, 1), .32, -.002) for i in range(n)], np.float64)      # moustache: parts under the nose and joins the beard
    p = grow(R, np.stack([s * (.35 + a * 5), np.full(n, -.62), np.full(n, .40)], 1), rng.uniform(.050, .080, n) * (1 - a * 1.6), solid, 9, .42, .85, rng.uniform(.004, .014, n), lambda P, t: np.stack([np.sign(P[:, 0]) * np.interp(np.abs(P[:, 0]), [0, .08, .12], [.30, .12, -.15]), np.zeros(n), np.full(n, -.05)], 1)); o = unit(p - np.array([0, -.2, .05])); p = waves(p, o, .004, 1.4, 21, 14)
    sets.append(cards(p, o, rng.uniform(.010, .022, n), tone(n, (rng.random((n, 1)) < .03) * .4), dark(p, rng.uniform(.7, 1.1, n), .5), rng.choice([0, 1, 1, 2], n), twist=rng.uniform(-.4, .4, n), tip=.55)); chin = join(sets)
    n = 300; s = np.where(np.arange(n) % 2, 1., -1.); u = rng.random(n); bx = (1.0 + u * 4.6) * U; by = Y0 + U * np.interp(1.0 + u * 4.6, [.9, 2.3, 3.9, 5.0, 5.7], [1.18, 1.62, 2.26, 2.14, 1.56]) + rng.uniform(-.0095, .0095, n) * (1 - u * .45); R = np.array([c.snap((s[i] * bx[i], by[i], .1), (0, 0, 1), .32, -.001) for i in range(n)], np.float64); nn = gradient(solid, R)
    p = grow(R, nn * .35 + np.stack([s * (.35 + u * .75), .80 - u * 1.05, np.zeros(n)], 1), rng.uniform(.022, .040, n), solid, 6, .06, .9, rng.uniform(.001, .005, n)); brow = cards(p, np.repeat(nn[:, None], 6, 1), rng.uniform(.008, .016, n), tone(n, (rng.random((n, 1)) < .04) * .4), dark(p, np.ones(n), .7), rng.choice([1, 2, 2], n), twist=rng.uniform(-.4, .4, n), tip=.6); return long_, chin, brow

# ---------------- eyes ----------------
def eye_parts():
    parts = []
    for d, e in zip((-1, 1), EYE_C):
        parts.append((ball(e, EYE_R, sub=4), K('eye', 0xc9beab))); g, a, b = gaze(d); vs, fs, R_, M_ = [], [], 40, 168
        for i in range(R_ + 1):
            for k in range(M_): q = i / R_ * 1.36; p = Vector(e) + (g * math.cos(q) + (a * math.cos(k / M_ * math.tau) + b * math.sin(k / M_ * math.tau)) * math.sin(q)) * (EYE_R * (1.006 + .030 * (1 - (i / R_) ** 2))); vs.append(V(*p))
        for i in range(R_):
            for k in range(M_): fs.append((i * M_ + k, i * M_ + (k + 1) % M_, (i + 1) * M_ + (k + 1) % M_, (i + 1) * M_ + k))
        parts.append(((vs, fs), Tint((d, 0, 0), 'glow')))
    return parts
def gaze(d): g = Vector((-d * .055, -.045, 1)).normalized(); a = g.cross(Vector((0, 1, 0))).normalized(); return g, a, a.cross(g)
def eye_paint(p, c):
    """no white, no pupil: a ball of green hellfire, white hot in the middle and torn at the rim"""
    if kind_of(c) != 'glow': return (.02, .03, .025)
    d = int(c[0]); q = p - Vector(EYE_C[(d + 1) // 2]); g, a, b = gaze(d); x, y = q.dot(a) / EYE_R, q.dot(b) / EYE_R; r = math.hypot(x, y * 1.15); t = math.atan2(y, x)
    n = noise.noise(Vector((math.cos(t) * 5, math.sin(t) * 5, r * 2.2 + d))) * .5 + noise.noise(Vector((math.cos(t) * 13, math.sin(t) * 13, r * 5 - d))) * .35; k = r + n * .34 * clamp(r * 3)
    c = mix((1.0, 1.0, .90), (.66, 1.0, .62), clamp((k - .10) / .22)); c = mix(c, (.20, .92, .40), clamp((k - .28) / .30)); return mix(c, (.02, .34, .12), clamp((k - .56) / .40))
def eyes(): make('head_eyes', eye_parts(), eye_paint, tex=512, glow=1.0)

# ---------------- crown of bone, brooch, bident ----------------
CROWN = dict(rx=.252, rz=.306, zc=-.030, y=.224)
def ring_at(f, y, o=0.0): q = CROWN; return Vector((math.sin(f) * (q['rx'] + o), q['y'] + y + .010 * math.cos(f), q['zc'] + math.cos(f) * (q['rz'] + o)))
def crown_parts():
    """long bones bound end to end round an iron band, tusks standing out of it, a small skull over the brow"""
    from room import bone_at
    iron, au, parts, glow = K('blackiron', 0x3a3a40), K('oldgold', 0xb88c3c), [], []; rng = random.Random(8); n = 128; prof = [(-.005, -.020), (.004, -.020), (.007, -.012), (.007, .012), (.004, .020), (-.005, .020)]; m = len(prof)
    vs = [V(*ring_at(k / n * math.tau, y, o)) for k in range(n) for o, y in prof]; parts.append(((vs, [(k * m + j, ((k + 1) % n) * m + j, ((k + 1) % n) * m + (j + 1) % m, k * m + (j + 1) % m) for k in range(n) for j in range(m)]), iron))
    for y in (-.021, .021): parts.append((tube([ring_at(k / 96 * math.tau, y, .003) for k in range(97)], [.0042] * 97, 8), au))
    N = 11; tones = (0xd8cba6, 0xc6b68c, 0xe0d4b2, 0xb8a67c)
    for k in range(N):
        a, b, s = (k + .43) / N * math.tau, (k + 1.57) / N * math.tau, 1 if k % 2 else -1; parts += bone_at(ring_at(a, -.012 * s, .023), ring_at(b, .012 * s, .023), .0128, tones[k % 4])
        f = (k + .5) / N * math.tau; c = ring_at(f, 0, .017); o, u = Vector((math.sin(f), 0, math.cos(f))), Vector((0, 1, 0)); t = u.cross(o)
        for e in (-.0065, 0, .0065): parts.append((tube([c + t * (e + .0025 * math.sin(q)) + (o * math.cos(q) * .021 + u * math.sin(q) * .031) for q in np.linspace(0, math.tau, 29)], [.0026] * 29, 7), au))      # wire holds every joint
    for f, h, r, fork in [(d * a, h, r, w) for d in (-1, 1) for a, h, r, w in ((.40, .215, .0165, 1), (.80, .150, .0145, 0), (1.18, .200, .0160, 1), (1.62, .140, .0140, 0), (2.05, .175, .0150, 1), (2.55, .130, .0140, 0))] + [(math.pi, .165, .0150, 0)]:
        o, u = Vector((math.sin(f), 0, math.cos(f))), Vector((0, 1, 0)); s = u.cross(o); p = ring_at(f, -.004, .010); sway = rng.uniform(-.012, .012); path = [p, p + u * h * .30 + o * .018 + s * sway * .5, p + u * h * .68 + o * .021 + s * sway, p + u * h - o * .004 + s * sway * .2]; parts.append((curl(path, [r, r * .92, r * .60, r * .05], 11, .86, 7), K('bone', rng.choice(tones))))
        parts.append((tube([p + u * .022 + (o * math.cos(q) + s * math.sin(q)) * r * 1.12 + u * .003 * math.sin(q * 2) for q in np.linspace(0, math.tau, 25)], [.0030] * 25, 7), au))
        if fork: w = (1 if f > 0 else -1); q = Vector(path[1]).lerp(path[2], .35); parts.append((curl([q - s * w * r * .3, q + s * w * h * .13 + u * h * .10 + o * .006, q + s * w * h * .19 + u * h * .30 + o * .002], [r * .66, r * .46, r * .04], 9, .9, 6), K('bone', rng.choice(tones))))
    k, c = .152, ring_at(0, .030, .030); parts += turned(skull(6000, True, 0.0, 0xe2d6b4), -.12, 0, 0, tuple(c), k); glow += [(ball(tuple(c + Vector((d * .120 * k, -.018 * k, .190 * k))), .0058, sub=2), Tint((.22, 1.0, .55), 'glow')) for d in (-1, 1)]
    return parts, glow
def crown(): parts, glow = crown_parts(); make('head_crown', parts + glow, tex=2048, glow=1.0)

def brooch(cl):
    """a skull on a worn gold boss pins the cloak to his shoulder"""
    au, p = K('oldgold', 0xb88c3c), []; at = Vector(cl.snap(B3(-12.4, -.9, 0), (0, 0, 1), .24)); disc = facing([(.001, .012), (.040, .013), (.052, .010), (.058, .018), (.066, .020), (.074, .015), (.078, .004), (.074, -.012), (.001, -.014)], 48)
    g = [(disc, au)] + [(ball((math.cos(a) * .0665, math.sin(a) * .0665, .019), .0052, sub=2), au) for a in np.linspace(0, math.tau, 19)[:-1]] + turned(skull(4200, True, 0.0, 0xd6caa8), -.05, 0, 0, (0, .002, .024), .098)
    for k in range(10): a = (k + .5) / 10 * math.tau; d = Vector((math.cos(a), math.sin(a), 0)); g.append((curl([d * .072 + Vector((0, 0, .004)), d * .090 + Vector((0, 0, .006)), d * .108 + Vector((0, 0, .000))], [.0085, .0065, .0006], 8, .8, 5), au))
    p += turned(g, -.22, -.26, .0, tuple(at + Vector((-.002, .002, .010)))); return p
def fork_parts():
    """the bident stands beside him"""
    st, au, le = K('steel', 0x6c727c), K('oldgold', 0xb88c3c), K('leather', 0x2c1c14); p = [(tube([(0, y, 0) for y in np.linspace(.78, 2.02, 12)], [.0165] * 12, 12), K('blackiron', 0x4a4a52))]
    for d in (-1, 1): p.append((curl([(0, 1.985, 0), (d * .050, 2.010, 0), (d * .088, 2.075, 0), (d * .102, 2.200, 0), (d * .116, 2.440, 0)], [.0175, .0175, .0165, .0125, .0006], 12, .72, 9), st)); p.append((curl([(d * .094, 2.110, 0), (d * .128, 2.105, 0), (d * .152, 2.150, 0)], [.0105, .0080, .0006], 9, .8, 6), st))
    for y, r, h in ((1.955, .024, .030), (1.900, .021, .014), (1.560, .021, .014), (1.240, .021, .014)): p.append((lathe([(.0150, -h), (r * .92, -h), (r, -h * .6), (r * 1.10, 0), (r, h * .6), (r * .92, h), (.0150, h)], 20, c=(0, y, 0)), au))
    p.append((tube([(math.cos(t * 190) * .0185, 1.255 + t * .29, math.sin(t * 190) * .0185) for t in np.linspace(0, 1, 640)], [.0052] * 640, 6), le)); p += turned(skull(4200, True, 0.0, 0xd6caa8), -.05, 0, 0, (0, 2.012, .024), .105); return p

# ---------------- final models ----------------
def uv_head(P, lv):
    """face-heavy round map; the seam runs down the back of the head"""
    p = P[lv] - np.array([0, -.03, .02]); th = np.arctan2(p[:, 0], p[:, 2]); u = .5 + (th + .6 * np.sin(th)) / math.tau; t = u.reshape(-1, 3); w = (t.max(1) - t.min(1)) > .5; t[w] = np.where(t[w] < .5, t[w] + 1, t[w]); ph = np.arctan2(p[:, 1], np.hypot(p[:, 0], p[:, 2])); return np.stack([t.ravel(), .5 + ph / 2.9], 1)
def build(part):
    q = 1 if OPT['tex'] >= 1 else 1.7
    if part == 'head': me = face(.0018 * q).mesh(); make_clay('head_skin', me, thin(me.copy(), 60000), 'deadskin', face_paint, tex=3072, fs=1.5, cage=.0022, uv=uv_head, zones=face_zones)
    if part == 'hair': c = face(.0026); write_hair('head_hair', join(list(grown(c, c.mesh(), cloak(body(.010))))))
    if part == 'eyes': eyes()
    if part == 'crown': crown()
    if part == 'chest': me = bare(body(.0034 * q)).mesh(); make_clay('chest_skin', me, thin(me.copy(), 34000), 'deadskin', bare_paint, tex=2048, fs=1.4, cage=.006, zones=bare_zones)
    if part == 'robe': me = cloak(body(.0040 * q, True), True).mesh(); make_clay('chest_robe', me, thin(me.copy(), 60000), 'cloth', cloak_paint, tex=3072, cage=.008, attach=robe_weights)
    if part == 'gear': make('chest_gear', brooch(cloak(body(.008, True), True)), tex=1024); make('hades_fork', fork_parts(), tex=1024)
PARTS = ('head', 'hair', 'eyes', 'crown', 'chest', 'robe', 'gear')
