# Cerberus: one hell hound's head and neck, used three times in the dark behind Hades. Written in centimetres of a big mastiff
# (x from the middle, y up, z towards the nose, 0 is between the eyes and a little back), then made K bigger.
from kit import *

K_ = .042
C3 = lambda x, y, z: (x * K_, y * K_, z * K_)
def cE(c, r, rot=None): return Clay.ell(C3(*c), tuple(q * K_ for q in (r if hasattr(r, '__len__') else (r, r, r))), rot)
def cP(pts, r, steps=5, squash=None): return Clay.path([C3(*p) for p in pts], [q * K_ for q in r], steps, squash)
EYE, EYE_R = (4.25, 3.0, 3.05), 1.30                                                       # the same in game.js (HOUND_EYE)

def head(vox=.006):
    c = Clay(C3(-13, -21, -33), C3(13, 19, 19), vox); two = (-1, 1); cm = K_
    c.add(cE((0, 3.2, -7), (6.3, 5.6, 8.6)), .05)                                            # brain case
    c.add(cP([(0, -.5, -9), (0, -4, -19), (0, -9, -33)], [8.0, 9.4, 11.0]), .14)               # neck, thicker than the skull
    c.add(cP([(0, -7.5, 2), (0, -9, -8), (0, -12, -20)], [2.6, 5.6, 8.0]), .10)               # throat
    for d in two:
        c.add(cP([(d * 3.2, 6.0, -11), (d * 4.6, 3.6, -21), (d * 6.5, 0, -33)], [3.6, 4.4, 5.2]), .07)          # nape
        c.add(cP([(d * 3.2, -.4, 5.4), (d * 6.0, -.7, 1.0), (d * 7.2, -.2, -4), (d * 6.2, 1.0, -9.5)], [1.5, 1.9, 2.0, 1.8]), .11)      # cheekbone
        c.add(cE((d * 4.4, -2.0, 2.2), (2.5, 2.9, 4.6)), .09).add(cE((d * 5.0, 1.8, -2.6), (3.0, 3.2, 4.4)), .09).add(cE((d * 6.0, -3.7, -4.6), (2.8, 4.7, 4.6)), .09).add(cE((d * 4.2, 5.3, -6.4), (3.2, 3.9, 6.0)), .05)              # the two muscles that close the jaw
        c.add(cP([(d * 1.5, 3.7, 5.0), (d * 3.3, 5.0, 4.2), (d * 5.0, 5.2, 1.8), (d * 5.7, 4.0, -1.6), (d * 5.4, 3.0, -4.5)], [1.0, 1.30, 1.25, 1.2, 1.4]), .060)      # angry brow, low on the inside
    c.add(cP([(0, 1.3, 2), (0, .6, 7), (0, .0, 11.5), (0, -.3, 14.4)], [4.3, 3.6, 3.2, 2.6]), .06).add(cP([(0, 3.4, 3), (0, 2.9, 9), (0, 2.0, 14.2)], [1.6, 1.4, 1.3]), .045)      # muzzle and its bridge
    for d in two: c.add(cE((d * 2.2, -1.1, 12.0), (1.9, 1.9, 3.1)), .045)                       # whisker pads
    c.line([C3(0, 9.6, 2), C3(0, 9.9, -5), C3(0, 9.2, -13)], 1.3 * cm, -.9 * cm, 5); c.push(C3(0, 5.0, 4.6), (1.3 * cm, 1.7 * cm, 1.6 * cm), -.8 * cm)      # furrow over the skull, the stop between the eyes
    c.cut(Clay.slab(C3(0, -4.7, 9), tuple(q * cm for q in (3.9, 1.75, 9.6)), .8 * cm, (.05, 0, 0)), .02)                                  # open mouth
    for d in two:
        c.add(cP([(d * .8, -1.7, 15.0), (d * 2.5, -1.5, 13.4), (d * 3.4, -1.7, 10.6), (d * 4.1, -2.9, 6.4), (d * 4.8, -4.2, 2.4), (d * 5.0, -5.2, -.6)], [.75, .85, .90, 1.05, 1.15, 1.0]), .030)      # upper lip, pulled up off the fangs
        c.add(cP([(d * 4.8, -6.4, -2.4), (d * 3.8, -8.0, 3.2), (d * 2.8, -8.6, 8.0), (d * 1.6, -8.5, 12.0), (0, -8.4, 13.2)], [1.8, 1.55, 1.35, 1.25, 1.25]), .030)                       # lower jaw
        c.add(cE((d * 4.9, -5.6, -2.0), (1.5, 2.6, 2.6)), .040)                                  # corner of the mouth
        c.line([C3(d * 3.9, -7.0, 5.5), C3(d * 4.3, -6.4, 2.6), C3(d * 4.6, -5.6, .4)], .45 * cm, .30 * cm, 5)                             # ragged lower lip
    c.add(cE((0, -9.0, 6.4), (2.9, 1.3, 6.6)), .045)
    c.add(cE((0, 1.2, 15.9), (2.05, 1.55, 1.30)), .018)                                        # nose
    for d in two: c.cut(cE((d * 1.0, 1.15, 17.0), (.52, .48, .85), (0, d * .3, 0)), .010); c.cut(cP([(d * 1.25, .95, 16.9), (d * 1.9, .55, 16.2), (d * 2.15, .75, 15.4)], [.26, .22, .10]), .008)
    c.line([C3(0, .3, 17.1), C3(0, -.8, 16.3), C3(0, -1.9, 15.6)], .22 * cm, -.40 * cm, 5)
    # eyes sit deep, the lids slant down to the nose
    for d in two:
        c.cut(cE((d * 4.25, 3.0, 4.3), (1.75, .95, 1.7), (0, d * .35, d * .30)), .014); c.cut(cE((d * EYE[0], EYE[1], EYE[2]), EYE_R + .05), .006)
        c.add(cP([(d * 2.5, 2.7, 5.0), (d * 3.6, 3.75, 4.7), (d * 5.0, 4.15, 3.6), (d * 6.0, 3.6, 2.0)], [.42, .55, .55, .40]), .016)
        c.add(cP([(d * 2.6, 2.4, 5.0), (d * 3.9, 1.95, 4.7), (d * 5.2, 2.35, 3.5), (d * 6.0, 3.2, 2.0)], [.34, .42, .42, .32]), .018)
    # the snarl: skin bunches up over the nose and under the eyes
    on = lambda pts: [c.snap(C3(*p), (p[0], .9 * abs(p[0]) + 1.5, 0), 5 * cm) for p in pts]
    for d in two:
        for k in range(5): z = 6.0 + 1.55 * k; c.crease(on([(d * .35, 2.6, z - .3), (d * 1.6, 2.0, z), (d * 2.7, 1.0, z + .7), (d * 3.3, -.2, z + 1.7)]), .40 * cm, (.42 - .05 * k) * cm, .55)
        for k in range(3): c.crease([c.snap(C3(d * (3.1 + .7 * k), 1.1 - .8 * k, 4.6 - .9 * k), (d, .2, .8), 5 * cm), c.snap(C3(d * (4.5 + .7 * k), .8 - .8 * k, 3.4 - 1.0 * k), (d, .2, .8), 5 * cm), c.snap(C3(d * (5.9 + .5 * k), 1.0 - .7 * k, 1.0 - 1.0 * k), (d, .2, .6), 5 * cm)], .42 * cm, .30 * cm, .5)
        c.crease([c.snap(C3(d * .7, 5.6, 4), (0, .5, 1), 5 * cm), c.snap(C3(d * .9, 6.9, 2.6), (0, .8, 1), 5 * cm), c.snap(C3(d * 1.6, 8.0, .6), (0, 1, .6), 5 * cm)], .45 * cm, .35 * cm, .5)
        for k in range(4): c.crease([c.snap(C3(d * 9, -2.5 - 2.6 * k, -9 - 2.6 * k), (d, 0, 0), 8 * cm), c.snap(C3(d * 8, -6.5 - 2.3 * k, -8 - 2.4 * k), (d, -.4, 0), 8 * cm), c.snap(C3(d * 4.5, -11 - 1.6 * k, -6 - 2.8 * k), (d * .4, -1, 0), 8 * cm)], .7 * cm, .55 * cm, .5)      # loose skin at the throat
        # cropped ears, torn
        c.add(cP([(d * 4.6, 6.4, -7.0), (d * 6.3, 10.6, -8.2), (d * 7.5, 16.6, -9.6)], [2.7, 2.1, .35], 6, (1, 1, .60)), .045); c.cut(cP([(d * 5.75, 9.7, -5.9), (d * 6.6, 11.6, -6.7), (d * 7.4, 15.0, -8.2)], [1.25, 1.25, .25], 6), .016)
    c.cut(cE((9.0, 13.2, -8.6), (1.2, .8, 2.0), (0, 0, .5)), .008); c.cut(cE((-8.7, 11.2, -8.4), (.9, .55, 2.0), (0, 0, -.4)), .008)
    c.rough(.16, .0060, 4); c.rough(.045, .0016, 7, 2); return c

def fur(P, N, base):
    x, y, z = P[:, 0] / K_, P[:, 1] / K_, P[:, 2] / K_; ax = np.abs(x); C = np.tile(np.array([[.150, .140, .145]], np.float32), (len(P), 1)); blob = lambda cx, cy, cz, r: np.exp(-(((ax - cx) / r[0]) ** 2 + ((y - cy) / r[1]) ** 2 + ((z - cz) / r[2]) ** 2))
    def to(col, k): nonlocal C; k = np.clip(k, 0, 1)[:, None]; C = C * (1 - k) + np.array(col, np.float32) * k
    to((.27, .25, .25), blob(0, 3, 9, (3, 2.6, 6)) * .55 + blob(3.4, 6, 2, (2.4, 1.3, 2.4)) * .5); to((.035, .032, .036), blob(0, 1.2, 16.3, (2.5, 1.9, 1.7)) * 1.2); to((.06, .035, .04), np.clip(1 - np.abs(y + 5.0) / 2.4, 0, 1) * (z > -2) * (ax < 5.4) * .9)      # nose, lips and mouth
    to((.02, .02, .02), blob(4.25, 3.0, 4, (2.2, 1.3, 2)) * .95); return C

def tooth(a, way, ln, r, bend=(0, 0, -.18)):
    a, way, bend = Vector(a), Vector(way).normalized(), Vector(bend); return ([C3(*(a - way * ln * .22)), C3(*(a + way * ln * .12)), C3(*(a + way * ln * .58 + bend * ln * .35)), C3(*(a + way * ln + bend * ln))], [r * K_, r * K_ * 1.04, r * K_ * .66, r * K_ * .06])
def gear():
    """fangs, tongue and an iron collar"""
    ivory, iron, au = [0xcdbd90, 0xbda978, 0xd8cba2], K('blackiron', 0x3a3a42), K('oldgold', 0xb88c3c); parts = []; rng = random.Random(4); put = lambda t, k=0: parts.append((curl(t[0], t[1], 10, .86, 6), K('bone', ivory[k % 3])))
    for d in (-1, 1):
        put(tooth((d * 2.35, -2.2, 12.9), (d * .10, -1, .16), 4.6, .72)); put(tooth((d * 1.95, -7.6, 12.0), (d * .16, 1, .10), 4.1, .66), 1)                          # the four fangs
        for k in range(3): put(tooth((d * (.42 + .58 * k), -2.1, 14.6 - .35 * k), (0, -1, .15), 1.15 + .25 * k, .28), k); put(tooth((d * (.36 + .46 * k), -7.7, 13.4 - .28 * k), (0, 1, .12), .95 + .15 * k, .24), k + 1)
        for k in range(5): z = 10.2 - 2.0 * k; put(tooth((d * (3.0 + .30 * k), -2.8 - .36 * k, z), (d * .06, -1, 0), 1.35 + .28 * k + rng.uniform(-.1, .1), .52 + .06 * k, (0, 0, -.10)), k); put(tooth((d * (2.65 + .30 * k), -7.7 + .22 * k, z - .8), (d * .05, 1, 0), 1.25 + .22 * k + rng.uniform(-.1, .1), .48 + .05 * k, (0, 0, -.10)), k + 1)
    parts.append((tube([C3(0, y, z) for y, z in ((-7.0, -2), (-6.4, 2), (-6.3, 6), (-6.9, 9.4), (-7.3, 11.4))], [q * K_ for q in (1.7, 1.9, 1.8, 1.5, .7)], 18, .45), K('tongue', 0x5a2c34)))
    axis = Vector((0, -.42, -1)).normalized(); o = Vector((0, -4.6, -17.5)); up = Vector((0, 1, 0)); up = (up - axis * axis.dot(up)).normalized(); side = up.cross(axis); at = lambda a, r, s=0.0: o + side * math.cos(a) * r * 1.02 + up * math.sin(a) * r * 1.10 + axis * s
    n = 96; prof = [(-.05, -1.5), (.45, -1.5), (.65, -1.2), (.65, 1.2), (.45, 1.5), (-.05, 1.5)]; m = len(prof); vs = [V(*C3(*at(k / n * math.tau, 10.3 + q, s))) for k in range(n) for q, s in prof]
    parts.append(((vs, [(k * m + j, ((k + 1) % n) * m + j, ((k + 1) % n) * m + (j + 1) % m, k * m + (j + 1) % m) for k in range(n) for j in range(m)]), iron))
    for s in (-1.35, 1.35): parts.append((tube([C3(*at(k / 96 * math.tau, 10.9, s)) for k in range(97)], [.22 * K_] * 97, 8), au))
    for k in range(14): a = (k + .5) / 14 * math.tau; q = at(a, 10.8); w = (at(a, 12) - at(a, 10)).normalized(); parts.append((curl([C3(*(q)), C3(*(q + w * 1.6)), C3(*(q + w * 3.4)), C3(*(q + w * 5.2 - axis * .5))], [.85 * K_, .78 * K_, .45 * K_, .03 * K_], 10, 1.0, 5), iron)); parts.append((ball(C3(*(q + w * .1)), 1.05 * K_, (1, 1, 1), sub=2), au))
    return parts

def build(part):
    q = 1 if OPT['tex'] >= 1 else 1.6
    if part == 'head': me = head(.0060 * q).mesh(); make_clay('cerberus', me, thin(me.copy(), 34000), 'pelt', fur, tex=2048, fs=.55, cage=.012); make('cerberus_gear', gear(), tex=1024, fs=.6)
PARTS = ('head',)
