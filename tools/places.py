# Two places in the room you can walk up to: the storage jar for spare relics, and the stand with the Great Scroll.
from kit import *
from shapes import *
from relics_more import GREEK
from relics_symbols import straw
from machine import keys, leafy, cut_plate, rrect, GOLD, OLD, BRZ
from room import slab_at
import room

# ---------------- the storage jar: old, fat, painted with octopuses. The relics lie in its straw (STRAW in game.js) ----------------
LIFT, TOP = .055, .895
def storage():
    prof = [(.20, .74), (.285, .80), (.283, .88), (.292, .912), (.318, .932), (.346, .930), (.357, .913), (.350, .892), (.318, .874), (.306, .856), (.318, .830), (.368, .780), (.420, .705), (.452, .610), (.456, .510), (.432, .400), (.382, .280), (.318, .160), (.274, .080), (.262, .048), (.270, .030), (.270, .0), (.001, 0)]
    H_, W_ = 1536, 4096; q = arc_rows(prof, H_ - 1); lip = int(np.argmax(q[:, 1])); row = lambda h: lip + int(np.argmax(q[lip:, 1] < h)); img = np.zeros((H_, W_, 3), np.float32); M_ = np.zeros((H_, W_), np.float32); seg = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    def band_(a, b): M_[row(a):row(b)] = 1
    M_[:row(.905)] = 1; band_(.862, .850); room.meander(M_, row(.822) / H_, row(.768) / H_, 28, wide=.15); band_(.838, .830); band_(.760, .750); band_(.300, .290); band_(.282, .276); room.meander(M_, row(.268) / H_, row(.205) / H_, 22, wide=.15); band_(.196, .188); band_(.150, .060)
    # the octopuses, in metres round the belly: three, with weed and shells between them
    y0 = seg[row(.545)]; px = lambda x, y: ((x / (math.tau * .452)) * W_, (y0 - y) / seg[-1] * H_); white, rng = 0xffffff, random.Random(4)
    def spot(x, y, rx, ry, c=white): cx, cy = px(x, y); ax, ay = rx / (math.tau * .452) * W_, ry / seg[-1] * H_; Y, X = np.mgrid[max(0, int(cy - ay - 2)):min(H_, int(cy + ay + 3)), max(0, int(cx - ax - 2)):min(W_, int(cx + ax + 3))].astype(np.float32); m = np.clip((1 - np.hypot((X - cx) / ax, (Y - cy) / ay)) * min(ax, ay) + .5, 0, 1); s = img[int(Y[0, 0]):int(Y[-1, 0]) + 1, int(X[0, 0]):int(X[0, -1]) + 1]; lay(s, m, c)
    C_ = math.tau * .452
    for k in range(3):
        X = (k + .5) / 3 * C_
        for d in (-1, 1):
            for j, (a0, L_, turn) in enumerate(((1.95, .30, -1), (1.10, .37, 1), (.35, .33, 1), (-.42, .30, -1))):                          # arms, each ending in a curl
                pts = []; x, y, a, n = X + d * .038 * math.cos(a0 * .8), -.02 + .018 * math.sin(a0), a0, 34
                for i in range(n): t = i / (n - 1); pts.append((x, y)); a += turn * (.02 + .30 * t ** 2.2) + .10 * math.cos(t * 9 + j) * (1 - t); st = L_ / n * (1.25 - .55 * t); x += d * math.cos(a) * st; y += math.sin(a) * st
                ink(img, [px(*p) for p in pts], 34, white, 1, .80)
                for i in range(3, n - 6, 2): t = i / n; p, u = Vector(pts[i]), Vector(pts[i + 1]) - Vector(pts[i - 1]); u = Vector((-u.y, u.x)).normalized() * (.0065 * (1 - t)); spot(p.x + u.x, p.y + u.y, .0036 * (1.15 - t), .0036 * (1.15 - t), 0)          # suckers
        spot(X, .062, .056, .086); spot(X, -.012, .046, .040)
        for d in (-1, 1): spot(X + d * .021, .012, .0175, .0195, 0); spot(X + d * .021, .012, .0095, .011)
        [spot(X + rng.uniform(-.036, .036), .062 + rng.uniform(-.004, .062), .0035, .0035, 0) for _ in range(9)]
        W0 = k / 3 * C_                                                                                                                  # weed
        for s in (-1, 1):
            stem = [(W0 + s * .006 + .022 * math.sin(t * 6 + s + k), s * (.02 + t * .165)) for t in np.linspace(0, 1, 9)]; ink(img, [px(*p) for p in stem], 9, white, 1, .5)
            for i, (x, y) in enumerate(stem[1:]): [ink(img, [px(x, y), px(x + d * .022, y + s * .020), px(x + d * .040, y + s * .022)], 24, white, 1, .75) for d in (-1, 1)]
        for x, y in ((W0 + .12, .165), (W0 - .11, -.150), (W0 + .10, -.175)): ink(img, [px(x + math.cos(a) * .024 * a / 9, y + math.sin(a) * .024 * a / 9) for a in np.linspace(1, 10, 30)], 11, white)
    room.pottery('pithos', np.maximum(M_, img[..., 0]), ruin=.55); clay = K('clay', 0xa85a2c); p = turned([vessel(prof, K('pithos', 0xffffff), 170, 132, lambda r, y, a: (r * (1 + .006 * math.sin(a * 2 + y * 5)), y))], 0, 0, 0, (0, LIFT, 0)); R = lambda y: float(np.interp(y, [a[1] for a in prof[:9:-1]], [a[0] for a in prof[:9:-1]]))
    for y, th in ((.725, .0125), (.335, .0125), (.105, .0110)): p.append((tube([(math.sin(a) * (R(y) + th * .35), LIFT + y, math.cos(a) * (R(y) + th * .35)) for a in np.linspace(0, math.tau, 97)], [th * (1 + .16 * math.sin(k * 2.1)) for k in range(97)], 9), clay)); p += [(ball((math.sin(a) * (R(y) + th * 1.05), LIFT + y, math.cos(a) * (R(y) + th * 1.05)), th * .62, (1, 1.25, 1), 1), clay) for a in np.arange(64) / 64 * math.tau]      # raised bands, pinched by thumbs
    for k in range(4):                                                                                                                   # eight lugs for ropes
        for y, s, off in ((.735, 1, 0), (.320, .82, .5)):
            a = (k + off + .5) / 4 * math.tau; o = Vector((math.sin(a), 0, math.cos(a))); at = lambda h, r: tuple(o * r + Vector((0, LIFT + h, 0))); p.append((curl([at(y + .070 * s, R(y + .07 * s) - .008), at(y + .076 * s, R(y) + .040 * s), at(y + .020 * s, R(y) + .070 * s), at(y - .040 * s, R(y) + .046 * s), at(y - .066 * s, R(y - .066 * s) - .008)], [.024 * s, .022 * s, .0205 * s, .022 * s, .026 * s], 12, .62, 6), clay))
    p.append((slab_at((0, LIFT / 2, 0), (.70, LIFT, .70), seed=61, n=14, rnd=.012, rough=.005, chips=8, deep=.05), K('stone', 0x746a5e)))
    # straw up to its neck
    rng = random.Random(8); hill = lambda r: TOP + .012 * math.cos(r * 9); p.append((loft(lambda t, a: (math.sin(a) * .292 * max(.002, t), hill(t * .29) - .010 + .006 * noise.noise(Vector((math.sin(a) * t * 7, math.cos(a) * t * 7, 3))), math.cos(a) * .292 * max(.002, t)), 14, 48), K('rope', 0x4e3a16)))
    def spot_(): a, r = rng.uniform(0, math.tau), math.sqrt(rng.random()) * .262; return Vector((math.sin(a) * r, hill(r) + rng.uniform(-.005, .007), math.cos(a) * r)), Vector((0, 1, 0))
    p += straw(760, rng, spot_, (.09, .19), .0030); p += [(g, c) for g, c in straw(16, rng, lambda: (lambda a: (Vector((math.sin(a) * .325, LIFT + .945, math.cos(a) * .325)), Vector((0, 1, 0))))(rng.uniform(0, 6.28)), (.07, .12), .0022)]
    make('storage', p, tex=2048, fs=1.0)

# ---------------- the stand: scrolls in a rack below, the great one open on top. Front at +z ----------------
def rolled(r, L_, col, rng, end=True):
    """a rolled up scroll lying along z, its front at 0"""
    n = max(4, int(r / .0065)); pr = [(.001, -L_), (r, -L_), (r, -.002), (r - .0015, 0)]
    for i in range(n): a = r - .003 - (r - .010) * i / n; pr += [(a, -.0050), (a - .0022, -.0050), (a - .0028, -.0004), (a - .0046, -.0006)]
    g = [(put_z(lathe(pr + [(.001, -.004)], 30), (0, 0, 0)), col)]
    if rng.random() < .55: c = rng.choice((0x8a1c18, 0x1c4a8a, 0x2a6a34, 0x7a1c5a)); g.append((put_z(lathe([(r - .001, -.105), (r + .0022, -.104), (r + .0022, -.088), (r - .001, -.087)], 30), (0, 0, 0)), K('velvet', c)))
    if rng.random() < .60: g += [(put_z(lathe([(.001, -L_ + .01), (.0062, -L_ + .01), (.0062, .006), (.0105, .009), (.0135, .017), (.0105, .026), (.0050, .030), (.001, .031)], 16), (0, 0, 0)), rng.choice((GOLD, OLD, K('wood', 0x5a2c16), K('bone', 0xe8dcc0))))]
    return g
def put_z(geo, o):
    vs, fs = geo; return [V(o[0] + T(v).x, o[1] - T(v).z, o[2] + T(v).y) for v in vs], fs
def write(img, x, y, w, s, words, rng, col, thick):
    """a line of Greek letters as wide as w, letters s high"""
    x1 = x + w
    while True:
        wd = rng.choice(words); L_ = sum((.50 if c == 'I' else 1.0) * s * .98 for c in wd)
        if x + L_ > x1: return
        for c in wd: g = .50 if c == 'I' else 1.0; j = rng.uniform(-1, 1); [ink(img, [(x + (u - (.25 if c == 'I' else 0)) * s * .74, y + v * s + j) for u, v in st_], thick, col, .92, bend=False) for st_ in GREEK[c]]; x += s * .98 * g
        x += s * .55
WORDS = ('SOPIA', 'TON', 'ATHENAS', 'GNWSIS', 'KAI', 'TEXNH', 'LOGOS', 'EPOS', 'NOMOS', 'POLIS', 'EN', 'DIKH', 'OLYMPOS', 'MHTIS')
WORDS = tuple(w for w in WORDS if all(c in GREEK for c in w))
def sheet(h, w):
    rng = random.Random(5); img = canvas(h, w, 0xecd6a4); lay(img, fog(h, w, 6, 4) - .35, 0xc0985a, .9); lay(img, fog(h, w, 50, 9, 3) - .5, 0xa07838, .7); fib = np.random.default_rng(3); [ink(img, [(0, y), (w, y + fib.uniform(-3, 3))], 1.3, 0xb89250, .28, bend=False) for y in fib.uniform(0, h, 150)]
    s = h * .050; n = 'ELYSION'; x = w / 2 - (len(n) - .5) * s * .98 / 2
    for c in n: g = .5 if c == 'I' else 1; [ink(img, [(x + (u - (.25 if c == 'I' else 0)) * s * .74, h * .055 + v * s) for u, v in st_], 8, 0x8a2010, .95, bend=False) for st_ in GREEK[c]]; x += s * .98 * g
    for y in (.125, .132): ink(img, [(w * .10, h * y), (w * .90, h * y)], 3, 0x8a2a14, bend=False)
    for i in range(8):                                                                                # the eight symbols, each with its story
        cx, cy = (i % 2) * w * .44 + w * .075, h * (.155 + (i // 2) * .203); k = int(h * .115); q = sprite('s%d' % i); f = np.stack([resize(q[..., j], k, k) for j in range(4)], -1); lum = f[..., :3] @ np.array((.3, .59, .11), np.float32); a = np.clip(f[..., 3], 0, 1); y0, x0 = int(cy), int(cx); part = img[y0:y0 + k, x0:x0 + k]; tone = rgb(0x4a2410) * (1 - lum[..., None]) + f[..., :3] * lum[..., None]; part[:] = part * (1 - a[..., None] * .9) + tone * a[..., None] * .9
        s = h * .0195; [write(img, x0 + k * 1.08, y0 + s * (.4 + 1.62 * j), w * .40 - k * 1.08, s, WORDS, rng, 0x8a2a14 if j == 0 else 0x2a160a, 3.4) for j in range(4)]; [write(img, x0, y0 + k + s * (.5 + 1.62 * j), w * .40, s, WORDS, rng, 0x2a160a, 3.4) for j in range(2)]
    return img
def lectern():
    ma, st, dk, wd, wl, p = K('marble', 0xc2b59e), K('stone', 0x7a7064), K('blackmarble', 0x19161d), K('wood', 0x4a2a16), K('wood', 0x6e4424), []; rng = random.Random(14)
    p += [(slab_at((0, .045, 0), (1.24, .09, .62), seed=71, n=16, rnd=.012, rough=.005, chips=8, deep=.045), st), (slab_at((0, .115, 0), (1.12, .052, .52), seed=72, n=14, rnd=.008, rough=.003, chips=5, deep=.02), ma)]; Y0, Y1, D = .141, .672, .20
    for s in (-1, 1):                                                                                 # fluted posts
        x = s * .475; p.append((slab_at((x, (Y0 + Y1) / 2, -.005), (.105, Y1 - Y0, .400), seed=73 + s, n=12, rnd=.006, rough=.0018, chips=3, deep=.014), ma)); p += [(tube([(x + k * .024, y, .196) for y in np.linspace(Y0 + .06, Y1 - .06, 5)], [.0088] * 5, 9), ma) for k in (-1.25, 0, 1.25)]
        for y, w in ((Y0 + .022, .124), (Y1 - .020, .124)): p.append((slab_at((x, y, 0), (w, .036, .425), seed=77 + s, n=8, rnd=.005, rough=.001, chips=1, deep=.01), ma))
        p += [(ball((x, y, .206), .0125, (1, 1, .6), 2), GOLD) for y in (Y0 + .055, Y1 - .053)]
    p += [(box((0, (Y0 + Y1) / 2, -.190), (.86, Y1 - Y0, .014)), K('wood', 0x24140a)), (box((0, Y0 + .008, 0), (.85, .016, .38)), wd), (box((0, Y1 - .008, 0), (.85, .016, .38)), wd), (box((0, (Y0 + Y1) / 2, 0), (.030, Y1 - Y0, .392)), wl)]
    for s in (-1, 1): p.append((box((s * .414, (Y0 + Y1) / 2, 0), (.020, Y1 - Y0, .390)), wd))
    lo, hi, th = Y0 + .016, Y1 - .016, .0075; mid = (lo + hi) / 2
    for s in (-1, 1):                                                                                 # each half is crossed by two boards, scrolls lie in the four corners
        x0, x1 = (.015, .404) if s > 0 else (-.404, -.015); cx = (x0 + x1) / 2; w, h = x1 - x0, hi - lo; an = math.atan2(h, w); L_ = math.hypot(w, h) - .004; p += [(box((cx, mid, .000), (L_, th * 2, .372), rz=an), wl), (box((cx, mid, .003), (L_, th * 2, .372), rz=-an), wl)]
        n1, n2 = Vector((-math.sin(an), math.cos(an))), Vector((math.sin(an), math.cos(an))); O = Vector((cx, mid)); d1 = lambda q: (q - O).dot(n1); d2 = lambda q: (q - O).dot(n2); got = []
        for region, (a, b) in enumerate(((-1, -1), (1, 1), (1, -1), (-1, 1))):                          # below, above, left, right
            for _ in range(11):
                best = None; r = rng.uniform(.027, .040)
                for _ in range(1500):
                    q = Vector((rng.uniform(x0 + r, x1 - r), rng.uniform(lo + r, hi - r)))
                    if a * d1(q) < r + th or b * d2(q) < r + th or (best and q.y >= best.y) or any((q - o).length < r + ro + .0006 for o, ro in got): continue
                    best = q
                if best and best.y < (hi - r - .012 if region != 0 else 9): got.append((best, r)); p += turned(rolled(r, .335, K('paper', rng.choice((0xe6cf98, 0xd8bc80, 0xeedcb0, 0xcfae70))), rng), 0, 0, rng.uniform(0, 6.28), (best.x, best.y, rng.uniform(.145, .186)))
    p += [(slab_at((0, .698, 0), (1.18, .052, .56), seed=81, n=15, rnd=.008, rough=.002, chips=5, deep=.02), ma)]; p += keys(-.545, .545, .679, .038, .2835, .0075, 17, OLD)
    # the desk
    TI, CY, CX = .55, .925, -.055; up = lambda parts: turned(parts, TI, 0, 0, (CX, CY, -.005))
    for s in (-1, 1):
        o = [(.262, .722), (.262, .752), (.225, .790), (.120, .848), (.0, .918), (-.13, .996), (-.235, 1.056), (-.246, .990), (-.215, .930), (-.222, .850), (-.262, .800), (-.268, .722)]; p += turned([(plate(o, .052, -.026), ma)], 0, -math.pi / 2, 0, (CX + s * .335, 0, 0))
        for z, y, r in ((.170, .762, .024), (-.185, .775, .032)): p += [(tube([(CX + s * (.335 + .0275), y + math.cos(a) * r * (1 - a / 16), z + math.sin(a) * r * (1 - a / 16)) for a in np.linspace(0, 12, 40)], [.0036] * 40, 6), OLD)]
    p.append((box((CX, .86, -.205), (.66, .27, .018)), wd)); b = [(slab_at((0, 0, 0), (.86, .034, .600), seed=83, n=15, rnd=.006, rough=.0012, chips=2, deep=.006), wd)]; b.append((box((0, .030, .290), (.86, .044, .022)), wl))
    b += [(ball((x, .030, .303), .0072, (1, 1, .7), 2), GOLD) for x in np.linspace(-.40, .40, 9)]; b += [(tube([(x0, .0185, z0), (x1, .0185, z1)], [.0042] * 2, 8), OLD) for x0, z0, x1, z1 in ((-.412, .262, .412, .262), (-.412, -.284, .412, -.284), (-.412, .262, -.412, -.284), (.412, .262, .412, -.284))]
    # the great scroll's two rods, thick with paper, gold at the ends
    PW, RT, RB, ZT, ZB = .315, .040, .033, -.238, .222
    for z, r in ((ZT, RT), (ZB, RB)):
        y = .0175 + r + .0015; ax = lambda g: turned([g], 0, 0, math.pi / 2, (0, y, z)); b += ax((lathe([(.001, -PW), (r * .30, -PW), (r * .32, -PW + .002), (r * .62, -PW + .001), (r * .64, -PW + .003), (r - .002, -PW + .0015), (r, -PW + .004)] + [(r + .0004 * math.sin(k * 2.2), -PW + .004 + (2 * PW - .008) * k / 14) for k in range(1, 14)] + [(r, PW - .004), (r - .002, PW - .0015), (r * .64, PW - .003), (r * .62, PW - .001), (r * .32, PW - .002), (r * .30, PW), (.001, PW)], 40), K('paper', 0xe2c88e)))
        for s in (-1, 1): b += ax((lathe([(q[0], s * q[1]) for q in ([(.001, PW - .01), (.0135, PW - .01), (.0135, PW + .012), (r + .004, PW + .013), (r + .007, PW + .017), (r + .004, PW + .022), (.016, PW + .025), (.0125, PW + .034), (.0185, PW + .046), (.0215, PW + .058), (.0165, PW + .070), (.0075, PW + .078), (.001, PW + .080)][::s])], 28), GOLD)); b.append((ball((s * (PW + .017), y + r + .001, z), .0062, (1, .6, 1), 2), K('gem', 0xb01828)))
    p += up(b); lean = Euler((TI, 0, 0), 'XYZ').to_matrix(); O = Vector((CX, CY, -.005))
    # candle dish on the right, ink and a pen in front of it
    c = (.47, 0, .02); p += [(lathe([(.001, .726), (.052, .727), (.056, .733), (.030, .741), (.013, .750), (.011, .775), (.018, .786), (.012, .797), (.011, .830), (.022, .842), (.046, .850), (.050, .860), (.047, .863), (.040, .856), (.001, .855)], 36, c=c), BRZ)]
    def wax(t, a): h = .995 - .858; drip = max(0, noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 5)))) * .007 * (1 - abs(t - .35)); r = (.0245 + drip) * (.04 + .96 * t / .14) if t < .14 else .0245 + drip + .012 * max(0, (t - .85) / .15) ** 2; y = .990 - .006 * (1 - min(1, t / .14)) if t < .14 else .990 - h * (t - .14) / .86 * .97; return (c[0] + math.sin(a) * r, y, c[2] + math.cos(a) * r)
    p += [(loft(wax, 34, 30), K('wax', 0xdccaa2)), (curl([(c[0], .985, c[2]), (c[0] + .001, 1.002, c[2]), (c[0] + .003, 1.008, c[2] + .001)], [.0016, .0016, .001], 6), K('dirt', 0x120c08))]
    i = (.465, 0, .185); p += [(lathe([(.001, .7245), (.026, .7245), (.032, .735), (.031, .752), (.021, .764), (.0185, .770), (.022, .775), (.0195, .778), (.015, .772), (.014, .758), (.001, .757)], 30, c=i), K('glaze', 0x1c1512)), (around_((i[0], .7745, i[2]), .0205, .0018), GOLD), (curl([(i[0] - .006, .760, i[2] - .004), (i[0] + .012, .81, i[2] + .004), (i[0] + .034, .880, i[2] - .004)], [.0020, .0032, .0036], 8), K('wood', 0xb8955a))]
    make('lectern', p, tex=2048, fs=1.0)
    # the open page is a model of its own, so its letters stay sharp
    X0 = PW - .006; z0, z1 = ZT + RT * .92, ZB - RB * .90; yt, yb = .0175 + RT * 1.35, .0175 + RB * 1.35
    def page_(u, v): z = z1 + (z0 - z1) * v; e = max(0, 1 - v / .10); f = max(0, 1 - (1 - v) / .10); y = .0215 + .0025 * math.sin(v * 8 + u * 3) + (yb - .0215) * e * e + (yt - .0215) * f * f; return O + lean @ Vector(((u - .5) * 2 * X0, y, z))
    mid_ = O + lean @ Vector((0, .0215, (z0 + z1) / 2)); H2 = (z1 - z0) / 2; h = 1500; pic = picture('great_page', sheet(h, int(h * X0 / H2)), o=tuple(mid_), ux=(X0, 0, 0), uy=tuple(lean @ Vector((0, 0, -H2))), base='paper')
    make('lectern_paper', [(grid_shell(page_, 40, 60, .0018), pic)], tex=1024, fs=1.0)
def around_(c, r, th): return tube([(c[0] + math.sin(a) * r, c[1], c[2] + math.cos(a) * r) for a in np.linspace(0, math.tau, 41)], [th] * 41, 7)

def build(part): {'storage': storage, 'lectern': lectern}[part]()
