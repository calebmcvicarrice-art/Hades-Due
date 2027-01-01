# The five relics that only come off the anvil, each made of two gods: Stormwalkers (Hermes and Zeus), Bottomless Krater (Dionysus and Athena),
# Drowned King (Poseidon and Hades), Hippolyta's Belt (Artemis and Ares) and Eye of the Storm (Zeus and Poseidon).
from relics_more3 import *
from relics_hermes import round_, sewn
from relics_poseidon import branch as coral, starfish, reef, drops, froth, pool
from relics_zeus import zigzag, jolt, storm, cloud_paint
from skull import skull_parts, socket
from room import slab_at
import room, relics_poseidon

LEA, DKL, THR = K('leather', 0x8a4c22), K('leather', 0x3c1f10), K('rope', 0xf0dcae)
SPARK, TEAL = Tint((.52, .82, 1.0), 'glow'), Tint((.16, 1.0, .74), 'glow')
def skin_of(parts, O):
    """f(point): where the line from O through that point leaves the parts, and which way is out"""
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for (v, f), _ in parts: n = len(vs); vs += v; fs += [tuple(i + n for i in q) for q in f]
    tree = BVHTree.FromPolygons(vs, fs)
    def f(p): d = (Vector(p) - O).normalized(); q, n, _, _ = tree.ray_cast(V(*(O + d * .6)), V(*(-d)), 2.0); q, n = T(q), T(n); return q, (n if n.dot(d) > 0 else -n)
    return f
def foot(w, d, h, col, seed=3, y=F):
    """a small stone step to stand on"""
    b = Clay((-w - .010, y - .004, -d - .010), (w + .010, y + h + .010, d + .010), .0021); b.add(Sl((0, y + h / 2, 0), (w, h / 2, d), .004), .001); b.rough(.03, .0010, seed, 3); b.cut(Sl((0, y - .05, 0), (.5, .05, .5), .001), .001); return lump(b, 3600), col

# ---------------- Stormwalkers: two ankle cuffs with wings of lightning, each on a turned post ----------------
BOLT = [(.0, -.02), (.030, .30), (-.022, .385), (.040, .66), (-.010, .730), (.030, 1.0)]
def skywalk():
    rng = random.Random(6); e = [foot(.150, .062, .020, K('blackmarble', 0x1a1720))]; e += [(tube([(sx * .1505, F + .0205, sz * .0625) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], [.0026] * 5, 8), AU)]
    for d in (-1, 1):
        cx, top, r = d * .078, F + .190 + (.020 if d > 0 else 0), .052; y0 = F + .020
        e.append((lathe([(.001, y0), (.036, y0), (.037, y0 + .006), (.030, y0 + .012), (.016, y0 + .020), (.0125, y0 + .040), (.0190, y0 + .052), (.0120, y0 + .064), (.0150, top - .050), (.030, top - .040), (.038, top - .030), (.040, top + .034), (.034, top + .046), (.001, top + .050)], 40, c=(cx, 0, 0)), K('wood', 0x4a2614))); e.append(around((cx, y0 + .006, 0), .0375, .0026, AU, 48))
        g = [round_((0, 0, 0), r, r * .94, .062, .011, LEA, .38 * d, 20)]
        for y in (-.0305, .0305): g.append((tube([(math.sin(a) * (r + .003), y, math.cos(a) * (r + .003) * .94) for a in np.linspace(0, math.tau, 65)], [.0052] * 65, 9), AU))
        for y in (-.020, .020): g += stitches([(math.sin(a) * (r + .0072), y, math.cos(a) * (r + .0072) * .94) for a in np.linspace(.70, math.tau - .70, 60)], .0100, .0062, .0013, THR)
        zz = zigzag([(-.30, 1), (.34, .12), (-.06, .06), (.30, -1)], [.02, .26, .26, .02], .10, .05); g += turned(zz, 0, 0, 0, (0, 0, r * .94 + .0100), .0185); g += [(loop((0, 0, r * .94 + .0065), .0235, .0034, (0, 0, 1), 44, 9), AU)]
        g += [rivet((math.sin(a) * (r + .006), 0, math.cos(a) * (r + .006) * .94), (math.sin(a), 0, math.cos(a)), .0050, AU) for a in (.95, 1.35, 1.75, 2.15, -.95, -1.35, -1.75, -2.15)]
        root = Vector((d * (r + .004), .004, .006)); g.append((ball(tuple(root), .0150, (1, 1.15, 1), 3), AU)); g.append((ball(tuple(root + Vector((d * .003, 0, .0125))), .0068, (1, 1, .7), 3), K('gem', 0x49b6ff)))
        for i, (a, L_, w, z) in enumerate(((1.36, .172, 1.00, -.006), (1.04, .186, 1.00, .000), (.72, .168, .94, .005), (.42, .138, .86, .009), (.14, .102, .74, .012))):       # five bolts for feathers, the longest in the middle
            q = zigzag([(x * (1 if i % 2 else -1), y) for x, y in BOLT], [.020 * w, .060 * w, .058 * w, .054 * w, .048 * w, .0], .024, .016); g += turned(q, 0, 0, a * d - d * math.pi / 2 if d > 0 else math.pi / 2 - a, tuple(root + Vector((0, 0, z))), L_)
        for a0, a1 in ((1.15, .78), (.70, .32)): p = lambda a, l: root + Vector((d * math.cos(a) * l, math.sin(a) * l, .016)); g += jolt(p(a0, .118), p(a1, .100), .0017, rng, .010, 1); g += jolt(p(a0 - .10, .060), p(a1 + .1, .058), .0015, rng, .008, 1)
        e += turned(g, 0, d * -.20, d * -.06, (cx, top, 0))
    stood('skywalk', turned(e, 0, 0, 0, (0, 0, 0), .90), None, mid=(0, 0), tex=2048, fs=1.5, glow=1.5)

# ---------------- Bottomless Krater: owls round it, and the wine keeps coming ----------------
def krater_mask(prof, W_=2048, H_=1024):
    M_ = np.zeros((H_, W_), np.float32); q = arc_rows(prof, H_ - 1); lip = int(np.argmax(q[:, 1])); row = lambda h: lip + int(np.argmax(q[lip:, 1] < h)); U = np.arange(W_) / W_; M_[:] = 1
    a, b = row(.246), row(.222); M_[a:b] = 0; room.meander(M_, (a + 4) / H_, (b - 4) / H_, 26); a, b = row(.204), row(.096); M_[a:b] = 0; h = b - a                                     # the picture: four owls with olive sprigs between them
    Y, X = np.mgrid[0:h, 0:W_].astype(np.float32); u = (X / W_ * 4) % 1 - .5; u *= W_ / 4 / h * (.72 / H_ * W_ * .46); v = 1 - Y / h; el = lambda cx, cy, rx, ry: np.hypot((u - cx) / rx, (v - cy) / ry) < 1; Q = M_[a:b]; ab = np.abs(u)
    Q[el(0, .42, .235, .36) | el(0, .74, .25, .185) | ((ab - .17) ** 2 / .006 + (v - .90) ** 2 / .0100 < 1)] = 1                                       # an owl the way the Athenians put it on their coins
    for cx in (-1, 1): Q[el(cx * .105, .755, .088, .088)] = 0; Q[el(cx * .105, .755, .060, .060)] = 1; Q[el(cx * .105, .755, .026, .026)] = 0; Q[(np.abs(ab - (.145 + .085 * np.sin(np.clip((v - .10) / .5, 0, 1) * math.pi))) < .010) & (v > .12) & (v < .58)] = 0
    Q[(ab < .030 * np.clip((v - .62) / .08, 0, 1)) & (v < .70) & (v > .62)] = 0
    for i, yy in enumerate((.20, .28, .36, .44, .52)):
        for cx in np.arange(-2, 3) * .058 + (.029 if i % 2 else 0):
            if abs(cx) < .13: Q[el(cx, yy, .0125, .022)] = 0
    for cx in (-1, 1): Q[(np.abs(ab - .075) < .016) & (v > .03) & (v < .12)] = 1; Q[(ab > .03) & (ab < .125) & (v > .022) & (v < .045)] = 1
    Y, X = np.mgrid[0:h, 0:W_].astype(np.float32); u = ((X / W_ * 4 + .5) % 1 - .5) * W_ / 4; stem = np.abs(u - 7 * np.sin(Y / h * 7)); M_[a:b][(stem < 3.6) & (Y > 12) & (Y < h - 8)] = 1
    for yy in np.arange(24, h - 16, 30):
        for sd in (-1, 1): cx = 7 * math.sin(yy / h * 7) + sd * 23; p = (u - cx) * .92 + sd * (Y - yy) * .5; r = (Y - yy) * .92 - sd * (u - cx) * .5; M_[a:b][(p / 20) ** 2 + (r / 7.0) ** 2 < 1] = 1
    for y0, y1 in ((.212, .208), (.090, .086)): M_[row(y0):row(y1)] = 0
    a, b = row(.080), row(.046); t = np.linspace(0, 1, b - a)[:, None]; x = np.abs((U * 22) % 1 - .5)[None]; M_[a:b] = (x < .44 * t) * 1.0; a, b = row(.020), row(.010); M_[a:b] = 0; return M_
def krater():
    rng = random.Random(12); prof = [(.001, .196), (.060, .205), (.092, .222), (.100, .246), (.104, .262), (.110, .274), (.118, .277), (.121, .270), (.116, .262), (.108, .250), (.104, .226), (.106, .208), (.119, .190), (.124, .160), (.116, .120), (.090, .078), (.056, .050), (.034, .040), (.029, .034), (.033, .028), (.052, .020), (.066, .012), (.068, .003), (.064, 0), (.001, 0)]; room.pottery('kraterpot', krater_mask(prof), ruin=.22); e = turned([vessel(prof, K('kraterpot', 0xffffff), 170, 150)], 0, math.pi / 4, 0); GL = K('glaze', 0x17110f)
    R_ = lambda y: float(np.interp(y, [.012, .040, .078, .120, .160, .190, .208, .226, .250, .270], [.066, .034, .090, .116, .124, .119, .106, .104, .108, .121]))
    for s in (-1, 1):                                                                                                            # the handles climb from the shoulder past the lip and roll up
        path = [(s * .114, .186, 0), (s * .140, .200, 0), (s * .152, .228, 0), (s * .149, .262, 0), (s * .140, .288, 0)]; e.append((curl(path, [.0100, .0085, .0080, .0080, .0085], 12, 1, 7), GL)); c = Vector((s * .1285, .296, 0)); n = 46
        vol = [c + Vector((s * math.cos(a), math.sin(a), 0)) * (.0225 * (1 - .80 * i / n)) for i, a in enumerate(np.linspace(-.55, -.55 + 2.35 * math.tau, n + 1))]
        e.append((strap(vol, [(0, 0, .030 * (1 - .25 * i / n)) for i in range(n + 1)], .0052, 2, .2), GL)); e += [(put(ball((0, 0, 0), 1, sub=3), c + Vector((0, 0, z)), (.0066, 0, 0), (0, .0066, 0), (0, 0, .0044)), AU) for z in (-.0150, .0150)]
        for z in (-.0150, .0150): e.append((tube([p + Vector((0, 0, z * (1 - .25 * i / n))) for i, p in enumerate(vol)], [.0021] * (n + 1), 7), OLD))
        e.append((strap([(s * .150, .255, 0), (s * .146, .276, 0), tuple(vol[0]), tuple(vol[3])], [(0, 0, .017), (0, 0, .024), (0, 0, .030), (0, 0, .030)], .0080, 6, .3), GL)); e.append((curl([tuple(c + Vector((-s * .012, -.018, 0))), (s * .114, .272, 0)], [.0085, .0075], 9, 1, 3), GL))
    e += [around((0, .2745, 0), .1180, .0034, AU, 90), around((0, .0365, 0), .0335, .0042, AU, 60)]
    # wine: it swirls up over the rim and never stops running down
    c = Clay((-.150, -.004, -.150), (.150, .345, .160), .0024)
    swirl = lambda x, z: np.sin(3 * np.arctan2(z, x) - np.log(np.maximum(np.hypot(x, z), .012)) * 4.6)
    c.add(field((-.125, .20, -.125), (.125, .335, .125), lambda x, y, z: np.maximum(np.maximum(np.hypot(x, z) - .112, .262 - y), y - (.2855 - .046 * np.exp(-(np.hypot(x, z) / .030) ** 2) + .0075 * swirl(x, z) * np.clip(np.hypot(x, z) / .05, 0, 1) * np.clip((.118 - np.hypot(x, z)) / .03, 0, 1))) * .7), .004)
    for a, r, h in ((.5, .082, .030), (3.4, .078, .034)): o = Vector((math.sin(a), 0, math.cos(a))); w = Vector((o.z, 0, -o.x)); q = o * r + Vector((0, .282, 0)); c.add(Pa([q - w * .020, q + Vector((0, h * .7, 0)), q + w * .016 + Vector((0, h, 0)) - o * .006, q + w * .030 + Vector((0, h * .72, 0)) - o * .012], [.016, .0125, .0080, .0034], 6), .012)                  # it turns so fast that it throws crests
    for a, r, end in ((.78, .0120, .046), (-.80, .0085, .150), (.46, .0055, .218), (-1.35, .0080, .110), (2.5, .012, .06)):        # over the lip and down the belly
        at = lambda y, o: Vector((math.sin(a + .05 * math.sin(y * 30)) * (R_(y) + o), y, math.cos(a + .05 * math.sin(y * 30)) * (R_(y) + o))); ys = np.linspace(.262, end, 12)
        c.add(Pa([Vector((math.sin(a) * .096, .284, math.cos(a) * .096)), Vector((math.sin(a) * .114, .284, math.cos(a) * .114)), Vector((math.sin(a) * .1235, .275, math.cos(a) * .1235))] + [at(y, r * .22) for y in ys], [r * 1.3, r * 1.25, r * 1.05] + [r * (.80 - .12 * math.sin(i * 1.4)) for i in range(11)] + [r * 1.05], 3, (1, 1, 1)), .006)
    e1 = lambda x, z: np.hypot((x - .03) / .116, (z - .040) / .092) + .09 * np.sin(np.arctan2(z - .04, x - .03) * 5 + 1) + .05 * np.sin(np.arctan2(z - .04, x - .03) * 3)
    c.add(field((-.13, -.004, -.10), (.15, .012, .155), lambda x, y, z: np.maximum(y - .0058 * np.clip((1 - e1(x, z)) * 9, 0, 1) ** .5, (e1(x, z) - 1) * .06) * .8), .001); c.add(Pa([at_ for at_ in [(.026, .046, .026), (.040, .020, .040), (.052, .004, .052)]], [.010, .010, .014], 5), .008)
    c.rough(.05, .0006, 3, 2); c.cut(Sl((0, -.05, 0), (.5, .05, .5), .001), .001); e.append((lump(c, 30000), K('liquid', 0x5e0a20)))
    e += drops([Vector((rng.uniform(-.07, .07), rng.uniform(.312, .346), rng.uniform(-.05, .05))) for _ in range(12)], rng); e = [((g, K('liquid', 0x5e0a20)) if kind_of(c_) == 'water' else (g, c_)) for g, c_ in e]
    stood('krater', turned(e, 0, 0, 0, (0, 0, 0)), None, mid=(0, .0), tex=2048, fs=1.4)

# ---------------- Drowned King: the skull of a king who went down with his crown, and what the sea did with it ----------------
def drowned():
    rng = random.Random(7); k = .268; tilt, turn = -.10, .26; O = Vector((0, 0, 0)); M3 = Euler((tilt, turn, 0), 'XYZ').to_matrix(); W = lambda *p: M3 @ Vector(p) * k + Vector(O); sk = turned(skull_parts(.16, 36000, .0060, 0xa9a488), tilt, turn, 0, O, k); O = Vector((0, F + .046 - low(sk), 0)); sk = turned(sk, 0, 0, 0, O); hit = skin_of(sk, W(0, -.02, -.26)); e = list(sk)                                       # its own origin lies between the eyes; lo = low(sk); e += [(ball(W(*(Vector(socket(d)) + Vector((0, -.02, -.02)))), .070 * k * 1.3, (1, 1, .8), 3), K('dirt', 0x0c0f10)) for d in (-1, 1)]
    P = np.array([T(v)[:] for (vs, fs), c in sk[:1] for v in vs]); iv = M3.transposed(); Q = np.array([iv @ (Vector(p) - Vector(O)) for p in P]) / k; top, ymax = Q[Q[:, 1] > Q[:, 1].max() - .22], float(Q[:, 1].max()); cz = float((top[:, 2].max() + top[:, 2].min()) / 2); yb = ymax - .215; ring_ = Q[np.abs(Q[:, 1] - yb) < .02]; rx, rz0, rz1 = float(np.abs(ring_[:, 0]).max()) + .018, float(ring_[:, 2].min()) - .018, float(ring_[:, 2].max()) + .018; rz, cz = (rz1 - rz0) / 2, (rz1 + rz0) / 2
    at = lambda a, y, o=0.0: W(math.sin(a) * (rx + o), yb + y, cz + math.cos(a) * (rz + o)); n = 96; pr = [(0, -.040), (.012, -.040), (.018, -.030), (.018, .030), (.012, .040), (0, .040)]; m = len(pr); OG = K('oldgold', 0xb98a34)
    vs = [V(*at(j / n * math.tau, y, o)) for j in range(n) for o, y in pr]; e.append(((vs, [(j * m + i, ((j + 1) % n) * m + i, ((j + 1) % n) * m + (i + 1) % m, j * m + (i + 1) % m) for j in range(n) for i in range(m)]), OG))
    for y in (-.036, .036): e.append((tube([at(a, y, .018) for a in np.linspace(0, math.tau, 97)], [.0024] * 97, 8), AU))
    for j in range(9):                                                                                                         # every spike of the crown is a little trident
        a = j / 9 * math.tau; h = .30 if j == 0 else .235 if j % 2 == 0 else .195; u = (at(a, 1) - at(a, 0)).normalized(); o = (at(a, 0, .1) - at(a, 0)).normalized(); s = u.cross(o).normalized(); p = at(a, .035, .006); L_ = h * k
        if j in (3,): L_ *= .45                                                                                                # one has snapped off
        else:
            for x in (-1, 1): e.append((curl([p + u * L_ * .46, p + u * L_ * .50 + s * x * L_ * .17, p + u * L_ * .66 + s * x * L_ * .21, p + u * L_ * .90 + s * x * L_ * .19], [.0030, .0030, .0026, .0005], 8, 1, 5), OG))
        e.append((curl([p - u * .004, p + u * L_ * .30 + o * .004, p + u * L_ * .68 + o * .004, p + u * L_ + o * .001], [.0052, .0044, .0032, .0005], 9, 1, 5), OG)); e.append((ball(p + u * L_ * .46 + o * .003, .0046, (1, 1, 1), 2), AU)); b = at(a + math.pi / 9, 0, .020); e.append((ball(b, .0062, sub=3), K('gem', (0x1c8a80, 0x1a4ab0)[j % 2]) if j % 3 else K('nacre', 0xf2ecdc)))
    # a pearl in one eye, something alive in the other
    e.append((ball(W(*(Vector(socket(-1)) + Vector((0, -.012, .050)))), .0200, sub=4), K('nacre', 0xf4ecdc))); c0 = W(*(Vector(socket(1)) + Vector((0, 0, .035)))); e += [(ball(c0, .0060, sub=3), TEAL)]
    c = Clay((-.21, F - .004, -.15), (.24, F + .50, .18), .0023)                                                                # red coral out of the cheek and over the crown
    for p, d, r, n_ in ((W(.34, -.10, -.16), (.028, .030, .010), .0074, 4), (W(.30, .30, -.40), (.016, .038, -.004), .0064, 3), (W(-.34, -.06, -.14), (-.028, .022, .010), .0068, 3)):
        q = hit(p); g0 = q[0] - q[1] * .006; c.add(E(tuple(g0), (r * 2.1,) * 3), .004); c.add(Pa([g0, g0 + q[1] * .012 + Vector(d) * .15], [r * 1.5, r * 1.05], 3), .006); coral(c, g0 + q[1] * .010 + Vector(d) * .10, d, r, n_, rng, .0026)
    c.rough(.010, .0010, 2, 2); e.append((lump(c, 16000), K('coral', 0xd8402c)))
    for p, n_, r in ((W(.13, .15, .02), 10, .0130), (W(-.17, -.17, .02), 7, .0105), (W(.20, -.20, -.02), 6, .0100), (W(-.34, .14, -.22), 9, .0130), (W(-.12, .40, -.20), 6, .0110), (W(.30, .12, -.30), 8, .0120)):
        q = hit(p); e += barnacles(tuple(q[0]), tuple(q[1]), rng, n_, r)
    q = hit(W(-.15, .16, .02)); e.append(starfish(tuple(q[0] + q[1] * .0006), .030, K('coral', 0xe08a3a), tuple(q[1]), .5))
    for a, L_, s in ((.55, .105, .006), (.80, .135, -.008), (-.70, .120, .008), (-1.05, .085, -.006), (2.4, .12, .006), (-2.3, .10, -.008)):                                              # weed hanging out of the crown
        p = at(a, -.02, .022); o = (at(a, 0, .1) - at(a, 0)).normalized(); t_ = Vector((0, 1, 0)).cross(o).normalized(); pts = [p + Vector((0, .010, 0)), p + o * .006, p + o * .010 - Vector((0, L_ * .35, 0)) + t_ * s, p + o * .009 - Vector((0, L_ * .7, 0)) - t_ * s, p + o * .012 - Vector((0, L_, 0)) + t_ * s * 1.5]; e.append((strap(pts, [tuple(t_ * w) for w in (.009, .011, .013, .012, .004)], .0016, 7, .2, 8), K('leaf', rng.choice((0x2f5a2a, 0x4a6a24, 0x38603a)))))
    c, tr, col = reef([(0, F + .006, 0, .066), (.075, F + .002, .02, .052), (-.075, F + .004, .015, .054), (.02, F - .004, .060, .050), (-.03, F + .004, -.055, .056)], 5, F); e.append((lump(c, tr), col)); e += [(ball((x, F + .010, z), .0075, sub=3), K('nacre', 0xf2ecdc)) for x, z in ((.108, .052), (-.100, .060))]
    def paint(p, c_):
        k_ = kind_of(c_); w = noise.noise(p * 17) + .5 * noise.noise(p * 41)
        if k_ == 'bone': return mix(mix(c_, (.24, .34, .22), clamp(w * 1.5 + .25 - (p.y - F - .10) * 3.2) * .75), (.16, .30, .30), clamp(noise.noise(p * 11 + Vector((5, 0, 0))) * 1.8 - .25) * .5)                     # weed and slime where the water stood longest
        if k_ == 'oldgold': return mix(c_, (.22, .50, .42), clamp(w * 1.9 + .05) * .8)
        return c_
    stood('drowned', hug_floor(e), paint, mid=(0, 0), tex=2048, fs=1.4, glow=1.3)

# ---------------- Hippolyta's Belt: an Amazon queen's war belt, moon on the buckle, an arrow and a spear behind it ----------------
def belt():
    rng = random.Random(10); Rx, Rz, Y0, H = .128, .088, F + .262, .066; on = lambda a, y=0.0, o=0.0: Vector((math.sin(a) * (Rx + o), Y0 + y, math.cos(a) * (Rz + o))); nr = lambda a: Vector((math.sin(a) * Rz, 0, math.cos(a) * Rx)).normalized(); e = []
    PY = [(0, .01), (.02, .42), (.07, .74), (.16, .95), (.34, 1.04), (.52, 1.0), (.66, .945), (.80, .90), (.90, .80), (.96, .58), (.99, .30), (1, .01)]; yb, yt = F + .112, Y0 + .088; body = lambda t, a: (lambda r, y: (math.sin(a) * (Rx - .006) * r, y, math.cos(a) * (Rz - .006) * r))(float(np.interp(t, [q[0] for q in PY], [q[1] for q in PY])), yb + (yt - yb) * t)
    e.append((loft(body, 110, 90), K('velvet', 0x6e1420))); e += [(tube([Vector(body(t, a)) * 1.002 + Vector((0, .0004, 0)) for t in np.linspace(.06, .93, 40)], [.0011] * 40, 5), K('rope', 0xb08a4a)) for a in (.0, math.pi, math.pi / 2, -math.pi / 2)]
    e.append((lathe([(.001, yt - .006), (.020, yt - .005), (.022, yt), (.012, yt + .006), (.0085, yt + .013), (.0125, yt + .021), (.0085, yt + .030), (.001, yt + .033)][::-1], 32), AU)); e.append((lathe([(.030, yb + .010), (.022, yb - .004), (.0110, yb - .012), (.0105, F + .050), (.0165, F + .044), (.0105, F + .036), (.0150, F + .024)], 30), BRZ))
    e.append((lathe([(.001, F), (.104, F), (.106, F + .006), (.098, F + .012), (.092, F + .016), (.090, F + .024), (.001, F + .026)], 64), K('blackmarble', 0x1a1720))); e.append(around((0, F + .0125, 0), .1000, .0024, AU, 80))
    A = np.linspace(0, math.tau, 57); e.append((strap([on(a) for a in A], (0, H, 0), .0078, 3), LEA))
    for y in (-H / 2 + .003, H / 2 - .003): e.append((tube([on(a, y, .0036) for a in np.linspace(0, math.tau, 129)], [.0046] * 129, 9), AU))
    for j in range(13):                                                                                                       # bronze plates all the way round, each with a raised rim and a boss
        a = math.pi / 7.2 + j * (math.tau - 2 * math.pi / 7.2) / 12; f = nr(a); X, Y, N = frame(f); p = on(a, 0, .0062)
        pl = cut_plate(rrect(-.0150, -.0220, .0150, .0220, .0040), [], 0, .0042, .0014) if j == 0 else None
        o = [(-.0150, -.0220), (.0150, -.0220), (.0165, -.012), (.0150, 0), (.0165, .012), (.0150, .0220), (-.0150, .0220), (-.0165, .012), (-.0150, 0), (-.0165, -.012)]; e.append((put(plate(o, .0040, 0), p, X, Y, N), BRZ)); e.append((put(tube([(x * .84, y * .88, .0042) for x, y in o + o[:1]], [.0011] * 11, 6), p, X, Y, N), AU)); e.append((put(ball((0, 0, 0), 1, sub=3), p + N * .0040, X * .0072, Y * .0072, N * .0042), K('gem', 0xb01c20) if j % 2 else AU)); e += [(put(ball((0, 0, 0), 1, sub=2), p + X * x + Y * y + N * .0042, X * .0019, Y * .0019, N * .0015), AU) for x in (-.0105, .0105) for y in (-.0165, .0165)]
    for j in range(17):                                                                                                       # leather strips with studs, like a hoplite's skirt
        a = (j + .5) / 17 * math.tau; f = nr(a); X, Y, N = frame(f); L_ = .098 + .010 * math.sin(j * 2.1); p = on(a, -H / 2 + .006, .0005); sway = rng.uniform(-.004, .004); pts = [p, p + N * .006 - Y * L_ * .33, p + N * .010 - Y * L_ * .68 + X * sway, p + N * .011 - Y * L_ + X * sway * 1.6]; e.append((strap(pts, [tuple(X * w) for w in (.0250, .0250, .0245, .0235)], .0046, 7, .3), DKL if j % 2 else LEA))
        for t in (.30, .55, .80): q = pts[0].lerp(pts[3], t) + N * (.0060 if t < .4 else .0055); e.append((put(ball((0, 0, 0), 1, sub=2), q, X * .0038, Y * .0038, N * .0024), AU))
        e.append((put(plate([(-.0112, -.008), (0, -.016), (.0112, -.008), (.0112, .007), (-.0112, .007)], .0026, 0), pts[3] + N * .0026 + Y * .004, X, Y, N), BRZ))
    # the buckle: a shield of gold with Artemis' moon on it
    bc = on(0, .002, .0110); R_ = .050; g = [(facing([(.001, .0060), (.030, .0060), (.0375, .0072), (.0405, .0100), (.0440, .0112), (.0480, .0095), (R_, .0030), (R_, -.0030), (.001, -.0030)][::-1], 72), AU)]; g += [(put(ball((0, 0, 0), 1, sub=2), (math.sin(a) * .0440, math.cos(a) * .0440, .0108), (.0027, 0, 0), (0, .0027, 0), (0, 0, .0020)), OLD) for a in np.arange(28) / 28 * math.tau]
    g += turned([(crescent(.0225, .0088, .62, 80, flat=.62), K('nacre', 0xf4f2e6)), (rim(.0225, .0088, .62, .0016, 1, lift=.0006), AG), (rim(.0225, .0088, .62, .0014, -1, lift=.0004), AG)], 0, 0, 0, (0, -.0040, .0110)); g += [(ball((0, .0035, .0090), .0070, (1, 1, .7), 3), K('gem', 0x1fae62)), (hoopish((0, .0035, .0092), .0082, .0013), AG)]; e += turned(g, 0, 0, 0, tuple(bc))
    for s in (-1, 1): e.append((strap([on(s * .36, 0, .0100), on(s * .20, 0, .0135), on(s * .02, 0, .0120)], (0, .034, 0), .0050, 6), DKL)); e += [rivet(on(s * .33, y, .0130), nr(s * .33), .0030, AU) for y in (-.010, .010)]
    # an arrow and a spear, crossed behind it
    SH = K('wood', 0xb8834a); zb = -Rz - .022
    ar = [(tube([(0, -.205, 0), (0, .165, 0)], [.0042, .0042], 12), SH)]; ar += fletch(-.200, -.140, .0200, (K('feather', 0x63d089), K('feather', 0xf6f0dc), K('feather', 0x2f8a50)), .35); ar += [(loft(lambda t, a: (math.sin(a) * .0125 * math.sin(math.pi * min(1, t * .9 + .1)) ** .8 * (1 - t) ** .25, .158 + .046 * t, math.cos(a) * .0040 * (1 - t) ** .5), 20, 20), AG)]
    sp = [(tube([(0, -.210, 0), (0, .150, 0)], [.0058, .0054], 14), K('wood', 0x5a3018)), (lathe([(.0050, .136), (.0084, .138), (.0078, .160), (.0050, .164)], 20), BRZ)]; sp += [(loft(lambda t, a: (math.sin(a) * .0175 * math.sin(math.pi * (.12 + .88 * t)) ** .75, .156 + .072 * t, math.cos(a) * .0052 * (1 - t) ** .6), 26, 24), K('steel', 0xc8ced8)), (lathe([(.001, -.232), (.0058, -.214), (.0074, -.206), (.0060, -.198)][::-1], 16), BRZ)]
    e += turned(ar, 0, 0, .62, (.004, Y0 + .012, zb)) + turned(sp, 0, 0, -.62, (-.004, Y0 + .012, zb - .012)); e.append((tube([(-.012, Y0 + .030, zb + .004), (.0, Y0 + .012, zb + .012), (.012, Y0 - .006, zb + .004)], [.0036] * 3, 8), DKL)); e.append((put(tube([(0, 0, 0), (0, 0, .030)], [.0060, .0060], 12), (0, Y0 + .012, zb - .002), (1, 0, 0), (0, 1, 0), (0, 0, 1)), BRZ))
    stood('belt', hug_floor(e), None, mid=(0, -.012), tex=2048, fs=1.5)
def sm_(t, a, b): t = clamp((t - a) / (b - a)); return t * t * (3 - 2 * t)

# ---------------- Eye of the Storm: a hurricane seen from above, held up by a waterspout ----------------
def storm_map(n=1400):
    """spiral arms of cloud over a black sea, round a clear blue eye"""
    Y, X = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (X / n - .5) * 2, (Y / n - .5) * 2; r = np.hypot(x, y) + 1e-4; a = np.arctan2(y, x); sm = lambda v, p, q: (lambda t: t * t * (3 - 2 * t))(np.clip((v - p) / (q - p), 0, 1))
    wa = fog(n, n, 7, 5) - .5; fi = fog(n, n, 34, 8) - .5; ph = a * 2 - np.log(r) * 4.4 + wa * 1.7; arm = .5 + .5 * np.sin(ph * 1.0); arm2 = .5 + .5 * np.sin(ph * 3 + 1 + fi * 3); streak = .5 + .5 * np.sin(a * 5 - np.log(r) * 22 + wa * 6 + fi * 4)
    cloud = np.clip(.95 * arm ** .8 + .35 * arm2 + .25 * streak + fi * 1.0 + wa * .8 - .30 - .35 * sm(r, .55, 1.0), 0, 1); wall = np.exp(-((r - .310) / .080) ** 2); cloud = np.clip(cloud * sm(r, .20, .28) + wall * (.85 + fi), 0, 1)
    sea = np.zeros((n, n, 3), np.float32); k = np.clip(1 - r, 0, 1)[..., None]; sea[:] = rgb(0x061a38) * (1 - k) + rgb(0x0e4a86) * k; lo, hi = rgb(0x5a6c8c), rgb(0xeef3fb); c = np.clip(cloud * .75 + .35 * streak * cloud + fi * .5, 0, 1)[..., None]; cloud *= 1 - sm(r, .70, .93); flat = sm(r, .76, .95)[..., None]; sea = sea * (1 - flat) + rgb(0x0a2e5e) * flat; out = sea * (1 - cloud[..., None]) + (lo * (1 - c) + hi * c) * cloud[..., None]
    e = sm(r, .245, .195)[..., None]; iris = .5 + .5 * np.sin(a * 46 + np.sin(a * 7) * 3); blue = rgb(0x1470d8) * (1 - iris[..., None] * .5) + rgb(0x8ff0ff) * iris[..., None] * .5; blue *= (.45 + .75 * sm(r, .03, .20))[..., None]; out = out * (1 - e) + blue * e; pu = sm(r, .082, .068)[..., None]; return np.clip(out * (1 - pu) + rgb(0x01060f) * pu, 0, 1)
def tempest():
    rng = random.Random(14); R, C = .118, Vector((0, F + .290, .004)); PIC = picture('storm_eye', storm_map(), o=tuple(C), ux=(R * 1.02, 0, 0), uy=(0, R * 1.02, 0), base='glaze')
    def orb(t, a):
        p = Vector((math.sin(t * math.pi) * math.sin(a), math.cos(t * math.pi), math.sin(t * math.pi) * math.cos(a))); r = math.hypot(p.x, p.y); q = math.atan2(p.y, p.x); up = 0
        if p.z > 0: up = .0042 * math.sin(2 * -q - math.log(max(r, .02)) * 4.4) * clamp((r - .2) * 4) * clamp((1 - r) * 5) + .0085 * math.exp(-((r - .32) / .085) ** 2) - .008 * math.exp(-(r / .20) ** 4)
        return C + p * (R + up)
    e = [(loft(orb, 150, 190), PIC)]
    # bronze trident under it, its three points curl up and hold it
    for a, L_ in ((math.pi / 2, 1), (-math.pi / 2, 1), (math.pi, .96)):
        o = Vector((math.sin(a), 0, math.cos(a))); b = Vector((0, F + .118, .004)); q = lambda r, y: b + o * r + Vector((0, y, 0)); e.append((curl([q(0, .0), q(.045, .012), q(.098, .050), q(.1265, .110), q(.1285, .172), q(.1215, .205)], [.0115, .0110, .0100, .0090, .0072, .0010], 12, 1, 7), BRZ)); t = Vector((o.z, 0, -o.x)); p = q(.1275, .176); e += [(curl([p, p + t * s * .010 + Vector((0, -.006, 0)) + o * .002, p + t * s * .017 + Vector((0, -.022, 0)) + o * .005], [.0052, .0044, .0006], 8, 1, 4), BRZ) for s in (-1, 1)]; e.append((ball(q(.098, .050) + o * .007, .0082, sub=3), K('gem', 0x2a8aff)))
    e += [(lathe([(.001, F + .140), (.016, F + .139), (.022, F + .130), (.019, F + .119), (.012, F + .110), (.0155, F + .102), (.0100, F + .092), (.0100, F + .040), (.018, F + .030), (.001, F + .020)][::-1], 36, c=(0, 0, .004)), BRZ), around((0, F + .104, .004), .0160, .0026, AU, 40)]
    # the sea climbs up the shaft
    c = Clay((-.165, F - .004, -.120), (.165, F + .150, .135), .0024); edge = lambda x, z: np.hypot(x / .150, z / .104) + .05 * np.sin(np.arctan2(z, x) * 5 + 1) + .03 * np.sin(np.arctan2(z, x) * 9)
    c.add(field((-.165, F - .004, -.12), (.165, F + .060, .135), lambda x, y, z: np.maximum(y - F - (.018 + .034 * np.exp(-(np.hypot(x, z * 1.25) / .050) ** 2) + .0062 * np.sin(np.arctan2(z, x) * 3 - np.log(np.hypot(x, z) + .012) * 6) * np.clip(np.hypot(x, z) / .05, 0, 1)) * np.clip((1 - edge(x, z)) * 5, 0, 1) ** .6, (edge(x, z) - 1) * .09) * .7), .001)
    c.add(field((-.085, F + .004, -.085), (.085, F + .112, .085), lambda x, y, z: np.maximum(np.hypot(x, z - .004) - (.015 + .062 * np.exp(-(y - F - .004) / .030) + .006 * np.sin(3 * np.arctan2(z - .004, x) + (y - F) * 95) * np.clip(1.15 - (y - F) / .12, .3, 1)), np.maximum(y - F - .106, F + .006 - y)) * .7), .010)                       # a waterspout winds up the shaft
    for a, r, h in ((.5, .105, .034), (2.6, .098, .030), (4.4, .088, .026)):                                                       # waves breaking at its foot
        o = Vector((math.cos(a), 0, math.sin(a) * .72)); t = Vector((-math.sin(a), 0, math.cos(a) * .72)); p = Vector((0, F, 0)) + o * r; c.add(Pa([p - t * .030 + Vector((0, .010, 0)), p + Vector((0, h * .75, 0)), p + t * .020 + Vector((0, h, 0)) - o * .006, p + t * .034 + Vector((0, h * .78, 0)) - o * .012], [.016, .014, .0095, .0035], 6), .012)
    c.rough(.030, .0012, 5, 3); c.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .001); e.append((lump(c, 22000), K('tidewater', 0x1260a4)))
    c2 = Clay((-.165, F - .004, -.120), (.165, F + .130, .135), .0019); pts = []
    for a, r, h in ((.5, .105, .034), (2.6, .098, .030), (4.4, .088, .026)):
        o = Vector((math.cos(a), 0, math.sin(a) * .72)); t = Vector((-math.sin(a), 0, math.cos(a) * .72)); p = Vector((0, F, 0)) + o * r; pts += [p + t * rng.uniform(.004, .036) + Vector((0, h * rng.uniform(.72, 1.06), 0)) - o * rng.uniform(.002, .014) for _ in range(26)]
    for _ in range(420): a = rng.uniform(0, math.tau); q = rng.uniform(.80, 1.0) ** .5; pts.append(Vector((math.cos(a) * .147 * q, F + rng.uniform(.000, .006) + .020 * (1 - q), math.sin(a) * .101 * q)))
    for _ in range(150): a = rng.uniform(0, math.tau); q = rng.uniform(.030, .060); pts.append(Vector((math.cos(a) * q, F + .030 + .020 * (1 - q / .06) + rng.uniform(0, .010), .004 + math.sin(a) * q * .9)))
    froth(c2, pts, rng, .0016, .0042, .0025); c2.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .001); e.append((lump(c2, 15000), K('foam', 0xf4fbff)))
    # thunderclouds round its waist, and what comes out of them
    puffs = []
    for i in range(21):                                                                                                       # banked up round the back, thin at the front, below the eye
        u = i / 20; a = math.pi * .30 + u * math.pi * 1.40; k_ = math.sin(u * math.pi) ** .6; r = .022 + .020 * k_; y = C.y - .088 + .050 * k_ + rng.uniform(-.006, .006); q = math.sqrt(max(.0001, R * R - (y - C.y) ** 2)) + r * .55
        puffs += [((math.sin(a) * q, y, .004 + math.cos(a) * q), r), ((math.sin(a + .07) * (q + .012), y + r * .62, .004 + math.cos(a + .07) * (q + .012)), r * .62)]
    e.append(storm(puffs, 30000, 4, vox=.0022)); S_ = lambda a, el, r=R + .010: C + Vector((math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el))) * r
    for a0, e0, a1, e1 in ((-1.15, .0, -.55, .72), (1.10, -.05, .62, .66), (-.95, -.25, -.20, -.80), (.95, -.28, .25, -.85), (-.5, .95, .5, 1.0)):
        ps = [S_(a0 + (a1 - a0) * t, e0 + (e1 - e0) * t, R + .012) for t in (0, .5, 1)]; e += jolt(ps[0], ps[1], .0023, rng, .010, 1) + jolt(ps[1], ps[2], .0019, rng, .010, 1)
    e += [(q, c_) for q, c_ in drops([S_(rng.uniform(-2, 2), rng.uniform(-.9, 1.2), R + rng.uniform(.016, .034)) for _ in range(20)], rng, .0011, .0030)]
    relic_ = lambda p, c_: cloud_paint(p, c_, C.y - .125, C.y + .005, (((-.10, C.y - .07, .07), .030, (.62, .82, 1)), ((.11, C.y - .08, .06), .026, (.62, .82, 1)))) if kind_of(c_) == 'cloud' else (Tint(mix(mix(hexc(0x06224e), hexc(0x1260a4), clamp((p.y - F) * 22)), hexc(0x38c4cc), clamp((p.y - F - .030) * 14 + noise.noise(p * 30) * .5)), 'tidewater') if kind_of(c_) == 'tidewater' else c_)
    stood('tempest', e, relic_, mid=(0, 0), tex=2048, fs=1.4, glow=1.6)

def build(part): globals()[part]()
