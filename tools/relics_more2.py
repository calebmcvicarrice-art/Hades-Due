# The relics added on 31 December 2026, second half: sunken chest, message in a bottle, war hammer, notched sword,
# storm cloud, laurel wreath, pomegranate, Hades' ledger. Then the cursed four: minotaur's horn, Tantalus' branch,
# Prometheus' torch, hydra's head.
from relics_more import *
from bones import skull
from relics_poseidon import branch as coral, starfish, pool
from relics_ares import rag
from relics_zeus import zigzag, jolt, storm, cloud_paint
from relics_hades import phalanx
import relics_poseidon, relics_ares, relics_zeus, relics_hades

FE2, STEEL, BONE_ = K('iron', 0x8a8f98), K('steel', 0xc2c8d2), K('bone', 0xd8c69c)
RED = K('velvet', 0xa01c1c)
def lst(x): return x if isinstance(x, list) else [x]
def size_of(parts): P = np.concatenate([np.array([T(v)[:] for v in vs]) for (vs, fs), c in parts]); return P.min(0), P.max(0)
def rivet(p, n, r, col=OLD): X, Y, Z = frame(n); return put(ball((0, 0, 0), 1, (1, 1, .62), 2), p, X * r, Y * r, Z * r), col
def barnacles(p, n, rng, cnt=6, spread=.013):
    """a family of barnacles on a surface"""
    X, Y, Z = frame(n); out = []; g = vessel([(.0005, .32), (.20, .34), (.34, .78), (.48, .74), (.80, .22), (1.0, -.10)], (0, 0, 0), 14, 16, lambda r, y, a: (r * (1 + .10 * math.cos(a * 6)), y))[0]
    for i in range(cnt): a = i * 2.4 + rng.uniform(-.3, .3); d = spread * math.sqrt((i + .1) / cnt); r = rng.uniform(.0042, .0086) * (1.15 - .5 * i / cnt); out.append((put(g, Vector(p) + X * math.cos(a) * d + Y * math.sin(a) * d, X * r, Z * r * 1.15, Y * r), K('shell', rng.choice((0xd8cfc0, 0xc4b8a8, 0xe6dccb)))))
    return out
def bow(kn, col, k=1.0, tails=((-1, .070), (1, .092))):
    """a ribbon tied in a bow at kn"""
    kn = Vector(kn); q = lambda x, y, z=0: kn + Vector((x, y, z)) * k; p = [(ball(kn, .0100 * k, (1.1, .9, .8), 3), col)]
    for d in (-1, 1): p.append((strap([kn, q(d * .026, .016, .007), q(d * .050, .004, .008), q(d * .028, -.011, .007), kn], [(.004 * k, .015 * k, 0)] * 5, .0024 * k, 8), col))
    for d, L_ in tails: p.append((strap([kn, q(d * .016, -L_ * .30, .012), q(d * .036, -L_ * .62, .008), q(d * .030, -L_, .018)], [(.015 * k, .004 * k, 0), (.016 * k, 0, -.005 * k), (.017 * k, 0, .006 * k), (.019 * k, .004 * k, 0)], .0022 * k, 9), col))
    return p
def heap(spots, rng, r=.0165):
    """coins lying at (x, y, z, how far tipped)"""
    out = []
    for x, y, z, tip in spots: a = rng.uniform(0, 6.28); n = Vector((math.sin(a) * tip, 1, math.cos(a) * tip)).normalized(); X, Z_, N = frame(n, (0, 0, 1)); out.append((put(coin(r, .0021), (x, y + .0030 + tip * r * .6, z), X, N, Z_), rng.choice((AU, AU, OLD))))
    return out

# ---------------- Poseidon: sunken chest ----------------
def chest():
    rng = random.Random(14); W, D, H, t = .114, .072, .088, .009; WOOD = K('wood', 0x7a5230); VG = K('verdigris', 0xb8843c); c = Clay((-W - .012, -.008, -D - .012), (W + .012, H + .010, D + .012), .0018)
    c.add(Sl((0, H / 2, 0), (W, H / 2, D), .004), .001); c.cut(Sl((0, H / 2 + t, 0), (W - t, H / 2, D - t), .003), .002)
    for y in (.030, .059):
        for z in (-D, D): c.line([(-W, y, z), (0, y + rng.uniform(-.001, .001), z), (W, y, z)], .0022, -.0045, 3, False)
        for x in (-W, W): c.line([(x, y, -D), (x, y, D)], .0022, -.0045, 1, False)
    c.rough(.040, .0012, 2, 3); b = [(lump(c, 9000), WOOD)]
    lo, hi = (-W - .012, -.006, -.014), (W + .012, .072, 2 * D + .014); ry = .046; c = Clay(lo, hi, .0018); arch = lambda x, y, z, k: np.maximum(np.maximum(np.where(y > .012, np.hypot((z - D) / (D - k), (y - .012) / (ry - k)) * (ry - k) - (ry - k), np.abs(z - D) - (D - k)), -y - (k > 0) * .01), np.abs(x) - (W - k))
    c.add(Clay.field(lo, hi, lambda x, y, z: arch(x, y, z, 0)), .001); c.cut(Clay.field(lo, hi, lambda x, y, z: arch(x, y, z, t)), .002); on = lambda a, o=0.0: ((.012 + (ry + o) * math.sin(a)), D - (D + o) * math.cos(a))
    for a in (.50, 1.05, 1.57, 2.09, 2.64): y, z = on(a); c.line([(-W, y, z), (0, y + .0006, z), (W, y, z)], .0022, -.0045, 3, False)
    c.rough(.040, .0012, 5, 3); lid = [(lump(c, 10000), WOOD)]
    for x, w in ((-W + .009, .019), (W - .009, .019), (-.050, .017), (.050, .017)):                                             # bands of green bronze
        for z in (-1, 1): b.append((strap([(x, H + .0005, z * (D + .0012)), (x, H * .5, z * (D + .0016)), (x, .001, z * (D + .0012))], (w, 0, 0), .0042, 4, .2), VG)); b += [rivet((x, y, z * (D + .0036)), (0, 0, z), .0033) for y in (.012, .044, .076)]
        lid.append((strap([(x, .0005, -.0012)] + [(x, *on(a, .0014)) for a in np.linspace(.08, math.pi - .08, 11)] + [(x, .0005, 2 * D + .0012)], (w, 0, 0), .0042, 4, .2), VG)); lid += [rivet((x, *on(a, .0036)), (0, math.sin(a) * D, -math.cos(a) * ry), .0033) for a in (.35, .95, 1.57, 2.2, 2.8)]
    for x in (-W, W): s = math.copysign(1, x); b += [(strap([(x + s * .0014, y, -D), (x + s * .0014, y, D)], (0, .013, 0), .0040, 4, .2), VG) for y in (.010, H - .009)]; b.append((curl([(x + s * .003, .052, -.022), (x + s * .012, .038, -.018), (x + s * .014, .032, 0), (x + s * .012, .038, .018), (x + s * .003, .052, .022)], [.0034] * 5, 9, 1, 6), FE2)); b += [rivet((x + s * .003, .053, z), (s, 0, 0), .0058, VG) for z in (-.022, .022)]
    c = Clay((-.024, H - .046, D - .004), (.024, H + .004, D + .012), .0009); c.add(Sl((0, H - .021, D + .002), (.0175, .0190, .0042), .0035), .001); c.cut(E((0, H - .018, D + .006), (.0040, .0040, .006)), .0006); c.cut(Sl((0, H - .026, D + .006), (.0016, .0070, .006), .0004), .0006); b.append((lump(c, 1800), OLD)); b.append((box((0, H - .022, D + .0016), (.009, .020, .002)), INK)); b += [rivet((x, y, D + .0060), (0, 0, 1), .0022, VG) for x in (-.013, .013) for y in (H - .007, H - .035)]
    lid += [(strap([(0, .010, 2 * D + .0020), (0, -.004, 2 * D + .0050), (0, -.022, 2 * D + .0060)], (.015, 0, 0), .0036, 5, .3), OLD), (loop((0, -.017, 2 * D + .0085), .0052, .0017, (1, 0, 0), 24, 8), OLD)]
    g = [(put(ball((0, 0, 0), 1, sub=4), (0, H - .034, .004), (W - t - .001, 0, 0), (0, .034, 0), (0, 0, D - t - .001)), K('oldgold', 0x8a6420))]; pile = []      # the gold
    for i in range(130): x, z = rng.uniform(-.92, .92), rng.uniform(-.88, .88); q = 1 - x * x * .8 - z * z * .8; pile.append((x * (W - t - .017), H - .034 + .034 * math.sqrt(max(.10, q)) - .0025, z * (D - t - .016), rng.uniform(.05, .55)))
    g += heap(pile, rng, .0150); g += [(ball((x, H + y, z), r, sub=3), K(k, h)) for x, y, z, r, k, h in ((-.052, .004, .026, .0095, 'gem', 0x1f8ac8), (.040, .006, .030, .0085, 'gem', 0xc01838), (-.012, .008, .018, .0068, 'nacre', 0xf4ecdc), (.004, .007, .028, .0062, 'nacre', 0xf4ecdc), (.018, .009, .016, .0066, 'nacre', 0xf4ecdc), (.076, .000, .010, .0080, 'gem', 0x20a870))]
    b += barnacles((-.092, .022, D), (0, 0, 1), rng, 8, .016) + barnacles((.086, .046, D), (0, 0, 1), rng, 6, .011) + barnacles((W, .034, -.030), (1, 0, 0), rng, 8, .016) + barnacles((-W, .060, .030), (-1, 0, 0), rng, 6, .012)
    for x, a, n in ((-.078, 1.9, 8), (.082, 1.25, 7), (.018, 2.5, 6)): y, z = on(a, -.0006); lid += barnacles((x, y, z), (0, math.sin(a) * D, -math.cos(a) * ry), rng, n, .013)
    b += turned(lid, -.60, 0, 0, (0, H, -D)); b += g; e = turned(b, .055, -.30, .060, (.004, F + .016, -.012)); gr = done(mound(.142, .122, .020, 6)); top = lambda x, z: gr.snap((x, -.20, z), (0, 1, 0), .1)[1]; e.append((lump(gr, 10000), K('dirt', 0xcdb385)))
    e += heap([(x, top(x, z) - .001, z, tp) for x, z, tp in ((-.028, .092, .1), (.012, .098, .2), (.052, .084, .08), (-.062, .080, .25), (.030, .080, .35), (-.004, .078, .15), (.086, .066, .1))], rng, .0150)
    e += lst(starfish((.092, top(.092, .050) + .002, .058), .024, K('coral', 0xe07038), (.25, 1, .30), .4)); c = Clay((-.160, F, -.110), (-.060, -.060, -.020), .0022); coral(c, (-.112, F + .006, -.058), (-.004, .036, .002), .0082, 3, rng, .0028); e.append((lump(c, 5000), K('coral', 0xd84a5a)))
    for x, z, h, w in ((.112, -.054, .165, .0120), (.126, -.030, .120, .0100), (.100, -.074, .200, .0125), (-.128, -.004, .085, .0100)):                                                             # weed
        p = rng.uniform(0, 6); way = [(x + math.sin(p + q * 5.5) * .010 * (.4 + q), top(x, z) - .006 + h * q, z + math.cos(p * 2 + q * 4.6) * .008 * (.4 + q)) for q in np.linspace(0, 1, 9)]; e.append((strap(way, [(w * 2 * math.sin(math.pi * (.18 + .78 * q)) * math.cos(q * 1.8 + p), 0, w * 2 * math.sin(math.pi * (.18 + .78 * q)) * math.sin(q * 1.8 + p)) for q in np.linspace(0, 1, 9)], .0020, 5, .5), K('leaf', rng.choice((0x2f7a48, 0x3f8c3c, 0x27643c)))))
    stood('chest', e, None, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- Poseidon: message in a bottle ----------------
GLASS_ = [(.001, .012), (.020, .010), (.036, .004), (.046, .001), (.054, .005), (.0575, .016), (.0575, .165), (.0550, .186), (.0440, .207), (.0290, .224), (.0205, .240), (.0185, .256), (.0185, .284), (.0225, .287), (.0240, .294), (.0225, .301), (.0185, .303), (.0165, .302)]
TILT = (-.10, 0, -.34); FOOT_ = (-.052, F + .008, -.010)                                         # the game blows the glass itself, see STIR.bottle in game.js: keep these the same there
def bottle():
    rng = random.Random(9); b = []; PAP = K('paper', 0xead6a4); L_, r0 = .150, .0215; n = 130; pts = [(math.sin(-i / n * 3.4 * math.tau) * (r0 - .0120 * i / n), math.cos(i / n * 3.4 * math.tau) * (r0 - .0120 * i / n)) for i in range(n + 1)]
    roll = [(grid_shell(lambda u, v: (lambda i: Vector((pts[i][0], L_ * (1 - v) + .0010 * math.sin(i * .21), pts[i][1])))(round(u * n)), n, 6, -.0010), PAP), (around((0, L_ * .52, 0), r0 + .0010, .0024, K('velvet', 0xb01c1c), 48)), (around((0, L_ * .52 + .0045, 0), r0 + .0010, .0022, K('velvet', 0xb01c1c), 48)), (ball((0, L_ * .52 + .002, r0 + .0020), .0095, (1, 1, .34), 3), K('wax', 0xb8141c))]
    roll += [(curl([(-.004, L_ * .52 + .001, r0 + .0045), (0, L_ * .52 + .006, r0 + .0058), (.004, L_ * .52 + .001, r0 + .0045)], [.0011] * 3, 6), K('wax', 0x8a0c14)), (curl([(0, L_ * .52 - .005, r0 + .0050), (0, L_ * .52 + .006, r0 + .0060)], [.0011] * 2, 6), K('wax', 0x8a0c14))]
    b += turned(roll, .085, .5, -.150, (-.012, .020, -.004)); c = Clay((-.06, -.002, -.06), (.06, .040, .06), .0017); c.add(Clay.field((-.06, -.002, -.06), (.06, .04, .06), lambda x, y, z: np.maximum(np.hypot(x, z) - .0530, y - .017 - x * .20)), .001); c.cut(Sl((0, 0, 0), (.1, .0075, .1), .0005), .001); c.rough(.012, .0012, 3, 3); b.append((lump(c, 1600), K('dirt', 0xd8c290)))                                      # a little sand got in
    b.append((lathe([(.001, .264), (.0140, .264), (.0162, .270), (.0166, .302), (.0190, .306), (.0196, .322), (.0180, .327), (.001, .328)], 28), K('wood', 0xc09058))); b += cord([(math.sin(a) * .0205, .250 + a * .00095, math.cos(a) * .0205) for a in np.linspace(0, math.tau * 4, 60)], .0024, K('rope', 0xc8a468), 2, 3, 6)
    b += cord([(0, .252, .0205), (.010, .236, .030), (.006, .214, .040), (.014, .196, .052)], .0020, K('rope', 0xc8a468), 2, 8, 6); tag = turned([(plate([(-.013, -.032), (.013, -.032), (.013, 0), (.007, .009), (-.007, .009), (-.013, 0)], .0022, 0), K('wood', 0xb08048)), (hoopish((0, .002, .0014), .0030, .0012), OLD)], .30, .1, .35, (.0150, .192, .0545)); b += tag
    b += barnacles((-.0565, .118, .010), (-1, 0, .18), rng, 9, .017) + barnacles((.030, .052, .0495), (.52, 0, .86), rng, 7, .013); w = []
    for i, a in enumerate(np.linspace(-.6, 4.9, 24)): w.append((math.sin(a) * .0600, .150 - a * .0135 + .004 * math.sin(a * 3), math.cos(a) * .0600))
    b.append((strap(w, [(math.sin(a) * .004, .0150 * math.sin(math.pi * (.10 + .85 * i / 23)), math.cos(a) * .004) for i, a in enumerate(np.linspace(-.6, 4.9, 24))], .0018, 3, .5), K('leaf', 0x2f7a48)))
    glass = turned([(vessel(GLASS_[::-1], K('gem', 0x7fd8c4), 70, 64))], *TILT, FOOT_); e = turned(b, *TILT, FOOT_); gr = done(mound(.142, .118, .022, 4)); top = lambda x, z: gr.snap((x, -.20, z), (0, 1, 0), .1)[1]; e.append((lump(gr, 10000), K('dirt', 0xd8c090)))
    e += lst(starfish((.072, top(.072, .058) + .003, .062), .030, K('coral', 0xe0603c), (.10, 1, .45), .2)); c = Clay((-1.1, -.1, -1.1), (1.1, 1.0, 1.1), .036)                                                    # a cockle shell
    c.add(Clay.field((-1.1, -.1, -1.1), (1.1, 1.0, 1.1), lambda x, y, z: np.maximum(np.abs(np.hypot(np.hypot(x, z - .1) / (1.0 + .05 * np.cos(np.arctan2(x, z + .85) * 26)), y / .52) - .90) - .055, -y)), .02); sh = lump(c, 2600); e.append((put(sh, (-.092, top(-.092, .072) - .001, .070), (.024, 0, -.006), (0, .024, 0), (.006, 0, .024)), K('shell', 0xf0c8a8)))
    e.append((put(sh, (.108, top(.108, .010) - .001, .008), (.012, 0, .008), (0, .015, 0), (-.008, 0, .012)), K('shell', 0xe8dcc8))); e += [(blob((x, top(x, z) + r * .4, z), r, i, .16, 1.8, 3, (1.2, .8, 1)), K('stone', h)) for i, (x, z, r, h) in enumerate(((-.040, .092, .0085, 0x7a828c), (.024, .096, .0065, 0x9a8c7c), (.100, -.050, .0100, 0x6a727c), (-.110, -.030, .0085, 0x8a8078)))]
    stood('bottle', e, None, mid=(0, 0), extra={'glass': glass} if kit.OPT.get('preview') else None, tex=2048, fs=1.6)

# ---------------- Ares: war hammer ----------------
def hammer():
    y0 = F + .082; rng = random.Random(31); c = Clay((-.165, y0 - .074, -.070), (.182, y0 + .074, .070), .0018); c.add(Sl((.002, y0, 0), (.054, .046, .042), .011), .002).add(Sl((-.060, y0, 0), (.022, .034, .031), .006), .008).add(Sl((-.100, y0, 0), (.025, .058, .054), .009), .004)
    for yy in (-1, 0, 1):
        for zz in (-1, 0, 1): c.add(Clay.field((-.165, y0 - .074, -.07), (-.110, y0 + .074, .07), lambda x, y, z, a=y0 + yy * .0345, b=zz * .0325: np.maximum((np.maximum(np.abs(y - a), np.abs(z - b)) - .0165 * (1 - (-.122 - x) / .030)) * .8, x + .115)), .0015)               # nine points
    c.add(Pa([(.045, y0, 0), (.088, y0 + .006, 0), (.128, y0 - .008, 0), (.162, y0 - .046, 0)], [.0370, .0270, .0170, .0012], 8, (1, 1, .70)), .008); c.line([(.070, y0 + .004, .020), (.105, y0 + .003, .017), (.140, y0 - .018, .009)], .0045, -.0030); c.line([(.070, y0 + .004, -.020), (.105, y0 + .003, -.017), (.140, y0 - .018, -.009)], .0045, -.0030)
    for i in range(16): x, y = rng.uniform(-.12, .10), rng.uniform(-.045, .045); d = rng.choice((-1, 1)); p = c.snap((x, y0 + y, 0), (0, 0, d), .1); c.push(p, (rng.uniform(.004, .010),) * 3, -rng.uniform(.0008, .0020))                                                                             # it has been used
    for i in range(7): p = (-.126 + rng.uniform(0, .05), y0 + rng.choice((-1, 1)) * .057, rng.uniform(-.05, .05)); c.cut(E(p, (.006, .0032, .005), (rng.uniform(0, 3), 0, rng.uniform(0, 3))), .002)
    c.rough(.030, .0010, 3, 3); e = [(lump(c, 30000), K('iron', 0x9298a2))]
    for x in (-.038, .042): q = Clay((x - .014, y0 - .060, -.056), (x + .014, y0 + .060, .056), .0014); q.add(Sl((x, y0, 0), (.0085, .0500, .0460), .0065), .001); q.rough(.03, .0006, 2, 2); e.append((lump(q, 4200), BRZ)); e += [rivet((x, y0 + y, s * .0462), (0, 0, s), .0034) for y in (-.034, 0, .034) for s in (-1, 1)]
    for s in (-1, 1):
        g = [(facing([(.001, .0080), (.0140, .0078), (.0180, .0060), (.0205, .0082), (.0240, .0080), (.0262, .0040), (.0262, -.004), (.001, -.004)][::-1], 56), BRZ), (ball((0, 0, .0070), .0135, (1, 1, .55), 4), K('gem', 0xc01414))]; g += [(put(ball((0, 0, 0), 1, (.0019, .0042, .0018), 2), (math.sin(a) * .0218, math.cos(a) * .0218, .0082), (math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)), AU) for a in np.arange(16) / 16 * math.tau]; e += turned(g, 0, 0 if s > 0 else math.pi, 0, (.002, y0, s * .0420))
    top = .232; e.append((tube([(0, y0 - .050, 0), (0, y0 + .10, 0), (0, .10, 0), (0, top - .006, 0)], [.0140, .0136, .0128, .0132], 18), K('wood', 0x5a3218))); e.append((lathe([(.0130, y0 + .044), (.0215, y0 + .044), (.0225, y0 + .050), (.0190, y0 + .057), (.0145, y0 + .060)], 32), BRZ))
    for s in (-1, 1): q = Clay((-.012, y0 + .04, .008), (.012, y0 + .165, .022), .0011); q.add(Sl((0, y0 + .098, .0142), (.0080, .0560, .0024), .0018), .001).add(E((0, y0 + .152, .0142), (.0088, .0090, .0026)), .003); e += turned([(lump(q, 1400), K('iron', 0x9298a2))] + [rivet((0, y0 + y, .0166), (0, 0, 1), .0032) for y in (.072, .100, .128, .152)], 0, 0 if s > 0 else math.pi, 0)
    y = .045; k = 0
    while y < .196: e.append((loop((0, y, 0), .0142, .0042, (.10 * math.sin(k * 1.7), 1, .16), 30, 8), K('leather', (0x5a2a18, 0x6a3420, 0x4c2214)[k % 3]))); y += .0068; k += 1
    e += [around((0, q, 0), .0158, .0034, BRZ, 40) for q in (.040, .201)]; e.append((lathe([(.001, .250), (.0060, .2495), (.0115, .246), (.0170, .238), (.0190, .229), (.0170, .220), (.0135, .213), (.0170, .208), (.0135, .204), (.001, .204)][::-1], 36), BRZ)); e.append((loop((0, .2545, 0), .0072, .0022, (0, 0, 1), 28, 8), FE2))
    e += [rag([(.010, .034, .014), (.040, .028, .026), (.066, -.006, .026), (.070, -.052, .034), (.086, -.092, .026)], .034, RED, 3), rag([(.008, .032, .016), (.026, .008, .032), (.032, -.036, .034), (.046, -.074, .040)], .026, RED, 5)]; e += [(loop((0, .034 + i * .004, 0), .0150, .0046, (.2, 1, .2 * (-1) ** i), 30, 8), RED) for i in range(2)]; e.append((ball((.010, .035, .014), .0090, (1.1, .9, .8), 3), RED))
    TILE, tp = K('marble', 0xe6d8b8), .019; out = lambda a: min(.140 / max(1e-6, abs(math.cos(a))), .112 / max(1e-6, abs(math.sin(a)))); an = sorted([.18, .75, 1.35, 1.95, 2.45, 3.05, 3.65, 4.25, 4.9, 5.55]); cx = Vector((-.040, .004))                                                                       # a slot tile, broken to bits
    for i, a in enumerate(an):
        b = an[(i + 1) % len(an)] + (math.tau if i == len(an) - 1 else 0); mid = (a + b) / 2; P_ = [Vector((0, 0)), Vector((math.cos(a), math.sin(a))) * out(a), Vector((math.cos(mid), math.sin(mid))) * min(out(mid), .172), Vector((math.cos(b), math.sin(b))) * out(b)]; P_[0] = cx; ce = sum(P_, Vector((0, 0))) / 4; q = [ce + (p - ce) * .955 for p in P_]; jag = []
        for j in range(4):
            u, v = q[j], q[(j + 1) % 4]; m = 1 if j in (1, 2) else 6
            for s in range(m): w = u.lerp(v, s / m); nrm = Vector((-(v - u).y, (v - u).x)).normalized(); jag.append(w + (nrm * .0030 * noise.noise(Vector((w.x * 90, w.y * 90, i * 3))) if s else Vector((0, 0))))
        c = Clay((min(p.x for p in jag) - .006, -.008, min(-p.y for p in jag) - .006), (max(p.x for p in jag) + .006, tp + .008, max(-p.y for p in jag) + .006), .0020); J = np.array([(p.x, -p.y) for p in jag])
        def poly(x, y, z, J=J):
            d = np.full(np.broadcast(x, y, z).shape, 9.0, np.float32); ins = np.zeros(d.shape, bool); n_ = len(J)
            for k_ in range(n_):
                (ax, az), (bx, bz) = J[k_], J[(k_ + 1) % n_]; ex, ez = bx - ax, bz - az; t_ = np.clip(((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez + 1e-12), 0, 1); d = np.minimum(d, np.hypot(x - ax - ex * t_, z - az - ez * t_)); ins ^= ((az > z) != (bz > z)) & (x < ex * (z - az) / (bz - az + 1e-12) + ax)
            return np.maximum(np.where(ins, -d, d), np.abs(y - tp / 2) - tp / 2)
        c.add(Clay.field(tuple(c.lo) if hasattr(c, 'lo') else (min(J[:, 0]) - .006, -.008, min(J[:, 1]) - .006), tuple(c.hi) if hasattr(c, 'hi') else (max(J[:, 0]) + .006, tp + .008, max(J[:, 1]) + .006), poly), .001); c.rough(.03, .0012, i, 3); ti = Vector((ce.x, 0, -ce.y)); out_ = ti.normalized() * .0035; e += turned([(lump(c, 1500), TILE)], ti.z * .16 * (.4 + (i % 3) * .3), rng.uniform(-.03, .03), -ti.x * .16 * (.4 + (i % 2) * .4), (out_.x, F + .001, out_.z))
    e += [(blob((x, F + r * .55, z), r, i, .3, 2.2, 2, (1.2, .8, 1)), TILE) for i, (x, z, r) in enumerate(((-.128, .104, .008), (.060, .118, .007), (-.030, .120, .006), (.132, .070, .008), (.020, .116, .005), (-.148, .040, .006)))]
    e = [p for p in e]; lo = min(T(v).y for (vs, fs), c in e for v in vs); e = [(([V(T(v).x, max(T(v).y, F), T(v).z) for v in vs], fs), c) for (vs, fs), c in e]; stood('hammer', turned(e, 0, .50, 0), None, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- Ares: notched sword ----------------
def notch():
    L_ = .292; rng = random.Random(77); Wd = lambda t: np.interp(t, [0, .05, .16, .42, .66, .84, .95, 1.0], [.0215, .0195, .0178, .0225, .0245, .0180, .0080, .0006]); TH = lambda t: np.interp(t, [0, .7, 1], [.0064, .0054, .0012])
    NICK = ((.11, 1, .0040, .0052), (.22, -1, .0066, .0070), (.30, 1, .0032, .0040), (.385, 1, .0118, .0105), (.45, -1, .0038, .0048), (.52, -1, .0058, .0058), (.575, 1, .0050, .0060), (.66, -1, .0100, .0092), (.71, 1, .0040, .0046))             # where, which edge, how deep, how wide
    CUTS = []                                                                                            # and one scratch for every debt
    for g in range(3):
        for i in range(5): x, y = -.0062 + i * .0032, -.040 - g * .034; CUTS.append(((x, y), (x + .0008, y - .0185)) if i < 4 else ((-.0092, y - .0150), (.0066, y - .0035)))
    def blade(front):
        def top(u, v):
            t = u * .999; e = v * 2 - 1; y = -t * L_; w = float(Wd(t)); k = 0
            for t0, d, deep, half in NICK:
                if d * e > 0: q = abs((t - t0) * L_ + d * .0012 * (1 - abs(t - t0) * L_ / half)) / half; k = max(k, deep * max(0, 1 - q ** .8))
            w = max(.0004, w - k); h = float(TH(t)); x = e * w; a = abs(x) / float(Wd(t)); z = h * (1 - a ** 1.45) if abs(e) < 1 else 0; z = min(z, (1 - abs(e)) * w * .55 + .0002)            # a nick has an edge of its own
            if t < .72: z -= .0021 * math.exp(-(x / .0030) ** 2) * min(1, (.72 - t) * 9)
            for (ax, ay), (bx, by) in CUTS:
                if min(ay, by) - .003 < y < max(ay, by) + .003: L2 = (bx - ax) ** 2 + (by - ay) ** 2; q = clamp(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L2); z -= .0017 * math.exp(-(math.hypot(x - ax - q * (bx - ax), y - ay - q * (by - ay)) / .00075) ** 2)
            return Vector((x * front, y, max(.0002, z) * front))
        n, m = 330, 40; return [top(i / n, j / m) for i in range(n + 1) for j in range(m + 1)], [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
    f1, q1 = blade(1); f2, q2 = blade(-1); k = len(f1); s = [(([V(*p) for p in f1] + [V(*p) for p in f2], [q[::-1] for q in q1] + [tuple(i + k for i in q[::-1]) for q in q2]), K('steel', 0xc4cad4))]
    c = Clay((-.066, -.022, -.018), (.066, .026, .018), .0012); c.add(Pa([(-.050, .010, 0), (-.030, -.002, 0), (0, .000, 0), (.030, -.002, 0), (.050, .010, 0)], [.0068, .0082, .0112, .0082, .0068], 7, (1, 1, .95)), .002)
    for d in (-1, 1): c.add(E((d * .053, .013, 0), (.0100, .0100, .0088)), .003); c.line([(d * .040, .002, .0085), (d * .024, -.002, .0100)], .0030, -.0020); c.line([(d * .040, .002, -.0085), (d * .024, -.002, -.0100)], .0030, -.0020)
    c.rough(.02, .0006, 2, 2); s.append((lump(c, 5200), BRZ)); s.append((tube([(0, .004, 0), (0, .110, 0)], [.0105, .0100], 18), K('wood', 0x4a2614))); y = .014; k = 0
    while y < .106: s.append((loop((0, y, 0), .0108 + .0016 * math.sin((y - .014) / .092 * math.pi), .0036, (.12, 1, .10), 28, 8), K('leather', (0x6a1c14, 0x7c2418, 0x5a1610)[k % 3]))); y += .0059; k += 1
    s += [around((0, y, 0), .0118, .0030, BRZ, 36) for y in (.011, .109)]; pm = facing([(.001, .0100), (.0120, .0098), (.0165, .0072), (.0190, .0020), (.0190, -.0020), (.0165, -.0072), (.0120, -.0098), (.001, -.0100)][::-1], 44); s += turned([(pm, BRZ), (ball((0, 0, .0086), .0080, (1, 1, .5), 3), K('gem', 0xc01414)), (ball((0, 0, -.0086), .0080, (1, 1, .5), 3), K('gem', 0xc01414))], 0, 0, 0, (0, .1290, 0))
    s += [rag([(.006, .008, .012), (.030, -.006, .024), (.044, -.040, .024), (.060, -.076, .030)], .024, RED, 8), rag([(.004, .006, .012), (.010, -.022, .026), (.024, -.056, .026), (.020, -.092, .036)], .020, RED, 2), (loop((0, .006, 0), .0128, .0044, (.3, 1, .1), 30, 8), RED)]
    e = turned(s, .06, -.22, .135, (.022, .098, -.004)); c = Clay((-.150, F - .006, -.130), (.150, -.090, .130), .0025)
    for x, y, z, r in ((0, -.190, 0, .064), (-.062, -.202, .012, .050), (.066, -.200, -.010, .050), (.010, -.204, .056, .046), (-.010, -.200, -.054, .048), (-.092, -.212, -.030, .030), (.098, -.212, .034, .028), (-.026, -.168, -.008, .034)): c.add(E((x, y, z), (r * 1.12, r * .86, r)), .012)
    c.rough(.040, .0115, 12, 5)
    for a in (.4, 1.6, 2.7, 3.9, 5.2): c.crease([(math.sin(a) * r + .012, c.snap((math.sin(a) * r + .012, -.19, math.cos(a) * r), (0, 1, 0), .12)[1], math.cos(a) * r + .008 * math.sin(r * 90 + a)) for r in (.012, .030, .050, .072)], .0040, .0100, .1, 5, .003)
    e.append((lump(done(c), 11000), K('stone', 0x7a6860))); stood('notch', e, None, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- Zeus: storm cloud ----------------
def cloud():
    rng = random.Random(19); puffs = [((0, .140, -.004), .062), ((-.068, .122, .004), .048), ((.070, .124, -.004), .050), ((-.036, .178, -.008), .046), ((.040, .176, .002), .044), ((-.116, .108, .002), .032), ((.120, .110, .0), .033), ((-.024, .116, .040), .040), ((.034, .118, .036), .036), ((.0, .118, -.042), .042), ((.004, .206, -.004), .030)]
    e = [storm(puffs, 18000, 6, .0026)]; z = lambda path, w, ry, off, k=1.0: turned(zigzag(path, w, .0105, .006), 0, ry, 0, off, k); B1 = [(.016, .100), (-.030, .018), (.010, .012), (-.036, -.076), (.004, -.082), (-.024, -.200)]
    e += z(B1, [.0190, .0165, .0165, .0130, .0130, .0012], .10, (.004, 0, .010)); e += z([(.010, .090), (-.026, .030), (.004, .026), (-.030, -.050), (.000, -.055), (-.020, -.196)], [.0140, .0120, .0120, .0095, .0095, .0010], -.7, (-.062, 0, -.012)); e += z([(-.010, .092), (.024, .026), (-.004, .021), (.030, -.060), (.002, -.064), (.022, -.196)], [.0140, .0120, .0120, .0095, .0095, .0010], .6, (.060, 0, -.010))
    foot = [(-.020, -.190, .012), (-.078, -.196, -.024), (.078, -.196, -.022)]; rk = crag([(0, -.200, .004, .050), (-.060, -.206, -.014, .046), (.062, -.206, -.012, .046), (.010, -.208, .046, .038), (-.098, -.213, .010, .026), (.100, -.213, .014, .026), (.0, -.208, -.046, .040)], K('stone', 0x5a5662), 8, 9000); e.append(rk)
    for x, y, z_ in foot:                                                                                                                                         # cracks that still glow where it hit
        for k in range(5): a = k * 1.26 + rng.uniform(-.3, .3); L_ = rng.uniform(.018, .036); way = [Vector((x + math.sin(a) * L_ * t + rng.uniform(-.003, .003) * (t > 0), y, z_ + math.cos(a) * L_ * t)) for t in np.linspace(0, 1, 5)]; e.append((tube([on_rock(rk[0], p) for p in way], [.0020, .0017, .0014, .0010, .0003], 5), Tint((1.0, .66, .16) if k % 2 else (.52, .82, 1.0), 'glow')))
    sp = []
    for a, b in (((-.12, .10, .02), (-.03, .09, .06)), ((.03, .10, .058), (.12, .10, .02)), ((-.05, .19, .034), (.05, .185, .040)), ((-.090, .088, .010), (-.070, -.18, .02)), ((.100, .09, .008), (.060, -.185, .024)), ((.0, .09, .045), (.020, -.175, .040))): sp += jolt(a, b, .0021, rng, .012, 1)
    fl = (((-.062, .100, .044), .034, (1, .84, .46)), ((.060, .100, .036), .036, (.62, .82, 1)), ((.004, .096, .046), .030, (1, .90, .60)), ((.0, .185, .036), .026, (.60, .78, 1)))
    stood('cloud', e, lambda p, c: cloud_paint(p, c, .070, .215, fl) if kind_of(c) == 'cloud' else mul(c, .45 + .55 * clamp(min((Vector((p.x, 0, p.z)) - Vector((x, 0, z_))).length for x, y, z_ in foot) / .045)) if kind_of(c) == 'stone' else c, mid=(0, 0), extra={'spark': sp}, tex=1536, glow=1.5)
def on_rock(geo, p):
    q = np.array([T(v)[:] for v in geo[0]]) if not hasattr(on_rock, 'k') or on_rock.k is not geo else on_rock.q; on_rock.k, on_rock.q = geo, q; d = np.hypot(q[:, 0] - p.x, q[:, 2] - p.z); near = q[d < .006]; return Vector((p.x, (near[:, 1].max() if len(near) else p.y) + .0006, p.z))

# ---------------- Zeus: laurel wreath ----------------
def wreath():
    rng = random.Random(2); R = .142; C = Vector((0, .006, 0)); e = []; GL = (K('gold', 0xf4c044), K('gold', 0xe0a42c), K('goldfeather', 0xf8cc5c))
    for d in (-1, 1):
        at = lambda a: C + Vector((d * math.sin(a) * R, -math.cos(a) * R, 0)); n = 17; end = 2.78; e.append((curl([at(a) + Vector((0, 0, -.004 * d)) for a in np.linspace(-.10, end, 16)], [.0062 - .0038 * t for t in np.linspace(0, 1, 16)], 9, 1, 3), OLD))
        for i in range(n):
            t = i / (n - 1); a = .10 + t * (end - .12); p = at(a); Tn = Vector((d * math.cos(a), math.sin(a), 0)); O = Vector((d * math.sin(a), -math.cos(a), 0)); Z = Vector((0, 0, 1)); L_ = .064 * (1 - .30 * t) * (.72 + .28 * min(1, i / 2))
            for way, f, k in ((Tn * .70 + O * .72 + Z * .10, Z + O * .35, 1.0), (Tn * .78 - O * .62 + Z * .10, Z - O * .35, .92), (Tn * .92 + Z * .42 + O * rng.uniform(-.12, .16), Z * .8 - Tn * .3 + O * .1, .84)): q = p + Z * .004; e += leaf(q, q + way.normalized() * L_ * k * rng.uniform(.94, 1.06), .0112 * k, rng.choice(GL), 0, tuple(f), .10, .0015, 16, 8, stalk=.02)
            if i % 2 and i < n - 2:
                for s in (-1, 1): q = p + O * s * .010 + Z * .016 + Tn * .006; e.append((curl([p + Z * .004, p + O * s * .005 + Z * .012, q], [.0013] * 3, 5), OLD)); e.append((ball(q, .0058, sub=3), K('gem', 0x2a6ad8) if s > 0 else K('nacre', 0xf2ecdc)))
        tip = at(end); Tn = Vector((d * math.cos(end), math.sin(end), 0)); e += leaf(tip, tip + Tn * .044, .0095, GL[0], 0, (0, 0, 1), .06, .0015, 16, 8, stalk=.02)
    y1 = C.y - R; BL = K('velvet', 0x2440a8); top = y1 - .012; e.append(vessel([(.001, top), (.056, top), (.060, top - .003), (.061, top - .009), (.056, top - .013), (.050, top - .020), (.050, F + .032), (.056, F + .026), (.066, F + .021), (.070, F + .016), (.082, F + .013), (.084, F + .004), (.082, F), (.001, F)], K('marble', 0xf0ece4), 70, 80))
    e += [around((0, top - .0065, 0), .0608, .0024, AU, 80), around((0, F + .0185, 0), .0690, .0024, AU, 80)]; h0 = (top - .020 + F + .032) / 2; k = (top - .020 - F - .032) * .42
    for a in np.arange(7) / 7 * math.tau: zz = turned([(g, AU) for g, c in zigzag([(.30, 1), (-.45, .10), (.12, .02), (-.25, -1)], [.30, .30, .26, .02], .09, .05)], 0, 0, 0, (0, 0, 0), k); e += turned(turned(zz, 0, 0, 0, (0, h0, .0495)), 0, a, 0)            # little bolts round the foot
    q = Clay((-.028, top - .004, -.018), (.028, y1 + .018, .022), .0013); q.add(Sl((0, (top + y1) / 2, 0), (.0200, (y1 - top) / 2 + .004, .0120), .004), .001).add(Pa([(-.020, y1 + .002, 0), (0, y1 - .002, 0), (.020, y1 + .002, 0)], [.0100, .0105, .0100], 5), .004); e.append((lump(q, 2600), AU)); e += bow((0, y1 + .003, .014), BL, 1.15, ())
    for d, x1, L_ in ((-1, .030, .052), (1, .038, .066)): r_ = lambda x: math.sqrt(max(0, .0625 ** 2 - x * x)); e.append((strap([(0, y1 + .002, .022), (d * .010, top + .0035, .036), (d * x1 * .75, top + .0016, r_(x1 * .75) - .004), (d * x1, top - .007, r_(x1) + .0022), (d * x1 * 1.05, top - L_ * .55, r_(x1) + .0030), (d * x1 * .98, top - L_, r_(x1) + .0075)], [(.014, .002, 0), (.017, 0, -.004 * d), (.018, 0, -.010 * d), (.018, 0, -.010 * d), (.019, 0, -.010 * d), (.021, 0, -.012 * d)], .0024, 9), BL))
    stood('wreath', e, None, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- Hades: pomegranate ----------------
def pome():
    rng = random.Random(41); r = .092; SEED = (0xc8102e, 0xa00a24, 0xe02848, 0xb80c30); D0 = Vector((.16, .20, 1)).normalized(); X, Y, Z = frame(D0); open_ = lambda f: .80 + .17 * np.cos(3 * f + .6) + .07 * np.cos(7 * f + 2); lo, hi = (-r * 1.12,) * 3, (r * 1.12, r * 1.42, r * 1.12); c = Clay(lo, hi, .0021); body = lambda x, y, z: np.sqrt(x * x + (y * 1.05) ** 2 + z * z) / (1 + .022 * np.cos(6 * np.arctan2(x, z)) - .05 * np.exp(-((y / r - .95) / .3) ** 2))
    c.add(Clay.field(lo, hi, lambda x, y, z: body(x, y, z) - r), .001); c.add(Pa([(0, r * .84, 0), (0, r * 1.02, 0), (0, r * 1.14, 0)], [.0250, .0190, .0215], 5), .012)
    for i in range(6): a = i / 6 * math.tau + .2; o = Vector((math.sin(a), 0, math.cos(a))); c.add(Pa([o * .013 + Vector((0, r * 1.10, 0)), o * .021 + Vector((0, r * 1.25, 0)), o * .030 + Vector((0, r * 1.33, 0))], [.0090, .0062, .0012], 5, (1.0, 1, .7)), .004)
    c.cut(Pa([(0, r * 1.05, 0), (0, r * 1.35, 0)], [.0110, .0170], 2), .003)
    def ang(x, y, z): n = np.sqrt(x * x + y * y + z * z) + 1e-9; u, v, w = (x * X.x + y * X.y + z * X.z), (x * Y.x + y * Y.y + z * Y.z), (x * Z.x + y * Z.y + z * Z.z); return np.arccos(np.clip(w / n, -1, 1)), np.arctan2(v, u)
    c.cut(Clay.field(lo, hi, lambda x, y, z: body(x, y, z) - r * .925), .002); c.cut(Clay.field(lo, hi, lambda x, y, z: (lambda th, f: (th - open_(f)) * r * .9)(*ang(x, y, z))), .002); c.rough(.030, .0011, 3, 3); SK = K('fruit', 0xb4242c); fr = [(lump(c, 22000), SK)]; CR = K('wax', 0xf2d8a0)
    c = Clay((-r,) * 3, (r,) * 3, .0024); c.add(Clay.field((-r,) * 3, (r,) * 3, lambda x, y, z: body(x, y, z) - r * .930), .001); c.cut(Clay.field((-r,) * 3, (r,) * 3, lambda x, y, z: (lambda th, f: np.maximum((th - open_(f) + .10) * r * .9, r * .80 - body(x, y, z) + 0 * th))(*ang(x, y, z))), .004); c.rough(.018, .0012, 5, 3); fr.append((lump(c, 9000), CR)); wall = [(.5 + k * math.tau / 5, .0) for k in range(5)]; d_ = lambda th, f: X * math.sin(th) * math.cos(f) + Y * math.sin(th) * math.sin(f) + Z * math.cos(th)
    for f, _ in wall: fr.append((curl([d_(th, f + .15 * math.sin(th * 4)) * r * (.845 + .05 * th) for th in np.linspace(.05, float(open_(f)) - .02, 7)], [.0030, .0036, .0036, .0034, .0032, .0030, .0026], 8, .7, 4), CR))
    n = 150
    for i in range(n):
        th = .95 * math.sqrt((i + .4) / n) * 1.03; f = i * 2.39996
        if th > float(open_(f)) - .075 or min(abs((f - w - .15 * math.sin(th * 4) + math.pi) % math.tau - math.pi) for w, _ in wall) * math.sin(th) < .040: continue
        q = d_(th, f); U, V_, N = frame(q); s = .0084 * rng.uniform(.88, 1.10); fr.append((put(ball((0, 0, 0), 1, (.90, 1.0, 1.20), 2 if s < .008 else 3), q * r * .835, U * s, V_ * s, N * s), K('gem', rng.choice(SEED))))
    e = turned(fr, .10, .10, .16, (-.034, F + .024 + r * .955, -.022)); e.append(vessel([(.001, F + .0190), (.090, F + .0190), (.112, F + .0215), (.126, F + .0290), (.131, F + .0300), (.134, F + .0285), (.130, F + .0225), (.112, F + .0120), (.080, F + .0080), (.074, F + .0040), (.078, F + .0010), (.074, F), (.001, F)], K('marble', 0x2c2a34), 80, 110)); e += [around((0, F + .0294, 0), .1310, .0025, AU, 110), around((0, F + .0030, 0), .0770, .0022, AU, 80)]
    lo, hi = (-r * 1.05,) * 3, (r * 1.05, r * .2, r * 1.05); c = Clay(lo, hi, .0018); edge = lambda x, y, z: (np.arccos(np.clip(-y / (np.sqrt(x * x + y * y + z * z) + 1e-9), -1, 1)) - (.60 + .10 * np.cos(3 * np.arctan2(x, z)) + .05 * np.cos(8 * np.arctan2(x, z) + 1))) * r * .9        # the piece that came off
    c.add(Clay.field(lo, hi, lambda x, y, z: np.maximum(np.maximum(body(x, y, z) - r, r * .925 - body(x, y, z)), edge(x, y, z))), .001); c.rough(.03, .0008, 8, 3); pc = [(lump(c, 5000), SK)]; c = Clay(lo, hi, .0020); c.add(Clay.field(lo, hi, lambda x, y, z: np.maximum(np.maximum(body(x, y, z) - r * .932, r * .845 - body(x, y, z)), edge(x, y, z) + .004)), .001); c.rough(.018, .0012, 9, 3); pc.append((lump(c, 3000), CR))
    for i in range(34):
        th = .50 * math.sqrt((i + .4) / 34); f = i * 2.39996
        if abs(math.sin(f + 1)) * th < .05: continue
        q = Vector((math.sin(th) * math.cos(f), -math.cos(th), math.sin(th) * math.sin(f))); U, V_, N = frame(q); s = .0082 * rng.uniform(.9, 1.1); pc.append((put(ball((0, 0, 0), 1, (.92, 1, 1.15), 3), q * r * .820, U * s, V_ * s, N * s), K('gem', rng.choice(SEED))))
    e += turned(pc, .26, 0, .30, (.074, F + .0215 + r * .985, .030)); y = F + .0190
    for i, (x, z) in enumerate(((-.070, .072), (-.046, .088), (-.020, .080), (.004, .096), (.026, .082), (-.030, .102))): a = rng.uniform(0, 6); e.append((put(ball((0, 0, 0), 1, (.0088, .0084, .0118), 3), (x, y + .0076 + max(0, math.hypot(x, z) - .090) * .12, z), (math.cos(a), 0, -math.sin(a)), (0, 1, 0), (math.sin(a), 0, math.cos(a))), K('gem', SEED[i % 4])))                                       # six seeds, one for every month she stays
    c = Clay((-.10, y - .004, .04), (.06, y + .006, .12), .0012); [c.add(E((x, y, z), (rx, .0016, rz)), .006) for x, z, rx, rz in ((-.045, .082, .034, .016), (-.010, .090, .026, .013), (.020, .084, .012, .008), (-.074, .074, .012, .008))]; e.append((lump(c, 2200), K('gem', 0x7a0a1c)))
    for a, b in (((-.118, F + .036, -.010), (-.150, F + .062, .036)), ((-.112, F + .034, -.030), (-.156, F + .082, -.020))): e += leaf(a, b, .0125, K('leaf', 0x3c7a34), 0, (-.3, .5, .8), .14, .0014, 18, 9)
    e.append((curl([(-.094, F + .036, -.030), (-.108, F + .034, -.022), (-.120, F + .038, -.012)], [.0030, .0026, .0020], 7), K('wood', 0x5a4020)))
    def paint(p, c):
        if kind_of(c) != 'fruit': return c
        k = noise.noise(p * 14 + Vector((3, 1, 7))) + .4 * noise.noise(p * 40); return mix(mix(c, (.90, .56, .22), clamp(k * 1.5 - .10) * .62), (.40, .05, .10), clamp(-k * 1.6 - .1) * .7)
    stood('pome', e, paint, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- Hades: ledger ----------------
def ledger():
    rng = random.Random(66); W, H, Z = .116, .158, .0300; LEA = K('leather', 0x3a1f3c); c = Clay((-W - .024, -H - .010, -Z - .016), (W + .014, H + .010, Z + .016), .0020)
    for s in (-1, 1): c.add(Sl((.002, 0, s * Z), (W, H, .0062), .0048), .002)
    c.add(Clay.field((-W - .024, -H - .01, -Z - .016), (-W + .020, H + .01, Z + .016), lambda x, y, z: np.maximum(np.maximum(np.abs(np.hypot((x + W - .006) / .62, z) - (Z + .0010)) - .0052, x + W - .008), np.abs(y) - H)), .003)
    for y in (-.118, -.060, 0, .060, .118): c.add(Clay.field((-W - .024, y - .02, -Z - .016), (-W + .020, y + .02, Z + .016), lambda x, yy, z, y=y: np.maximum(np.hypot(np.hypot((x + W - .006) / .62, z) - (Z + .0060), yy - y) - .0060, x + W - .010)), .003)      # ribs on its spine
    for s in (-1, 1):
        q = [(-W + .022, -H + .016), (W - .012, -H + .016), (W - .012, H - .016), (-W + .022, H - .016), (-W + .022, -H + .016)]; z = s * (Z + .0062); c.line([(x, y, z) for x, y in q], .0026, -.0026, 1, False); c.line([(x * .93 + .001, y * .945, z) for x, y in q], .0016, -.0018, 1, False)
    for i in range(12): x, y = rng.uniform(-.1, .1), rng.uniform(-.14, .14); c.push((x, y, Z + .006), (rng.uniform(.006, .02), rng.uniform(.004, .01), .008), -rng.uniform(.0006, .0016))
    c.rough(.020, .0009, 4, 3); b = [(lump(c, 22000), LEA)]; PAP = [K('paper', h) for h in (0xe6d2a2, 0xd8c08c, 0xecdcb4, 0xccb27c)]; n = 17
    for i in range(n): z = (i + .5) / n * 2 - 1; j = rng.uniform(-.0022, .0016); k = Clay((-W, -H, z * (Z - .0068) - .004), (W, H, z * (Z - .0068) + .004), .0030) if False else None; b.append((box((.004 + j / 2, rng.uniform(-.0008, .0008), z * (Z - .0066)), (2 * W - .018 + j, 2 * H - .016 + rng.uniform(-.002, .001), (Z - .0066) * 2 / n * .93)), rng.choice(PAP)))
    for z, x, y, rz in ((.010, .040, .012, -.05), (-.006, .020, .020, .04), (.002, .064, -.030, -.10)): b += turned([(grid_shell(lambda u, v: Vector((-.050 + .100 * u, -.130 + .260 * v, .0020 * math.sin(u * 5 + v * 3))), 14, 14, .0010), PAP[2])], 0, 0, rz, (x + .028, y, z))                                                                    # bills that did not fit any more
    cr = lambda: [(0, 0), (.044, 0), (.047, .004), (.040, .012), (.026, .016), (.018, .024), (.014, .038), (.006, .046), (0, .044)]
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        o = [((W + .0035) * sx + .002 - sx * x if sx > 0 else -W + .014 + x, sy * (H + .0015) - sy * y) for x, y in cr()]; o = o if sx * sy < 0 else o[::-1]
        for s in (-1, 1): b.append((plate(o if s > 0 else o[::-1] if False else o, .0042, s * (Z + .0072)), AU))
        b += [rivet((o[k][0] * .5 + o[(k + 4) % 9][0] * .5, o[k][1] * .5 + o[(k + 4) % 9][1] * .5, Z + .0094), (0, 0, 1), .0030) for k in (0, 2, 7)]
    for i, ch in enumerate('AIDHS'):                                                                      # his name in gold
        x0 = -.0535 + (0, .0145, .0330, .0570, .0810)[i]
        for st_ in GREEK[ch]: pts = [(x0 + u * .0165, .1290 - v * .0230, Z + .0068) for u, v in st_]; b += [(tube([p, q], [.0021] * 2, 8), AU) for p, q in zip(pts, pts[1:])] + [(ball(p, .0021, sub=2), AU) for p in pts]
    IR = K('blackiron', 0x7a808c); L0 = Vector((.004, -.010, Z + .006)); zf = Z + .0145                      # two chains, one lock
    for s in (-1, 1): way = [(-W - .012, s * .098, -Z - .004), (-W - .021, s * .100 - .002, .0), (-W - .010, s * .094, zf - .002), (-.050, s * .046 - .006, zf + .002), (.004, -.010, zf + .004), (.056, -s * .046 - .010, zf + .002), (W + .004, -s * .096, zf - .002), (W + .013, -s * .100, 0), (W + .004, -s * .098, -Z - .010)]; b += chain(way, .0092, .0030, IR)
    k = Clay((-.052, -.062, -.004), (.052, .056, .030), .0016); k.add(Clay.field((-.052, -.062, -.004), (.052, .056, .03), lambda x, y, z: np.maximum(np.maximum(np.hypot(x, y) - .0420, np.abs(z - .0090) - .0095), -9)), .002); k.add(Clay.field((-.052, -.062, -.004), (.052, .056, .03), lambda x, y, z: np.hypot(np.hypot(x, y) - .0390, (z - .0180) * 1.0) - .0044), .002); k.rough(.02, .0006, 3, 2); b += turned([(lump(k, 5200), IR)] + [rivet((math.sin(a) * .0390, math.cos(a) * .0390, .0218), (0, 0, 1), .0028, AU) for a in np.arange(12) / 12 * math.tau], 0, 0, 0, tuple(L0))
    sk = skull(7000, True, .16, 0xd8c69c); lo, hi = size_of(sk); s = .060 / (hi[1] - lo[1]); mid = (lo + hi) / 2; sk = turned(turned(sk, 0, 0, 0, tuple(-mid)), .06, 0, 0, tuple(L0 + Vector((0, .0, .0230))), s); b += [(g, K('oldgold', 0xd8a83c) if kind_of(c) == 'bone' else c) for g, c in sk]
    b.append((strap([(.030, -H + .012, .004), (.032, -H - .001, .012), (.036, -H + .0015, .046), (.052, -H + .0010, .066)], [(.015, 0, .002)] * 4, .0020, 8), K('velvet', 0xa81c24))); e = turned(b, -.10, -.40, 0, (0, F + H + .0015, 0))
    e = [(([V(T(v).x, max(T(v).y, F), T(v).z) for v in vs], fs), c) for (vs, fs), c in e]; stood('ledger', e, None, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- cursed: minotaur's horn ----------------
def maze(n=1000):
    img = canvas(n, n, 0xb8aa90); lay(img, fog(n, n, 9, 5) * .8 - .25, 0x8a7a60, .8); lay(img, fog(n, n, 70, 2, 3) - .5, 0x5a4c3a, .8); c = n / 2; rad = [n * k for k in (.135, .195, .255, .315, .375, .435)]; gap = [1.2, 4.1, 2.62, 1.30, 2.40, 1.05]; col = 0x22160e
    for i, (r, g) in enumerate(zip(rad, gap)): w = n * .030 / r; ink(img, [(c + math.sin(a) * r, c - math.cos(a) * r) for a in np.linspace(g + w, g + math.tau - w, 60)], n * .017, col, .95, bend=False)
    for i, a in ((0, 2.7), (1, .9), (2, 3.6), (3, .8), (4, 4.6), (1, 5.1), (3, 4.9), (4, 2.9), (2, .3)): ink(img, [(c + math.sin(a) * rad[i], c - math.cos(a) * rad[i]), (c + math.sin(a) * rad[i + 1], c - math.cos(a) * rad[i + 1])], n * .017, col, .95, bend=False)
    return img
def horn():
    rng = random.Random(13); y1 = F + .030; ST = K('stone', 0x9a8c76); e = [(lathe([(.001, F), (.128, F), (.132, F + .004), (.131, F + .011), (.124, F + .015), (.124, F + .022), (.121, y1 - .003), (.117, y1 - .0005), (.001, y1 - .0005)], 110), ST)]; e.append((lathe([(.0001, y1 - .002), (.1165, y1 - .002), (.1165, y1 + .0004), (.0001, y1 + .0004)], 110), picture('maze', maze(), o=(0, y1, 0), ux=(.1165, 0, 0), uy=(0, 0, -.1165), base='marble')))
    way = [(-.040, -.205, -.006), (-.064, -.128, -.004), (-.062, -.040, .002), (-.022, .048, .008), (.044, .108, .008), (.094, .164, .002), (.112, .232, -.006)]; rad = [.0500, .0495, .0445, .0360, .0250, .0135, .0010]; q, r_ = spline(way, rad, 14); P = [Vector(p) for p in q]; lo, hi = (-.130, F - .004, -.066), (.135, .245, .066); c = Clay(lo, hi, .00205); c.add(Pa(way, rad, 14, (1, 1, .92)), .002)
    fr = lambda i: (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
    for k in range(13):                                                                                    # a bull's horn has a ring for every year
        i = int(6 + k * 3.1); d = fr(i); u = Vector((0, 0, 1)); w = d.cross(u); c.crease([tuple(P[i] + (u * math.cos(a) * .92 + w * math.sin(a)) * r_[i]) for a in np.linspace(0, math.tau, 17)], .0044, .0038 * (1 - k / 16), .75, 4, .0010)
    for a, i0, i1 in ((.7, 2, 30), (2.0, 4, 44), (3.5, 1, 26), (5.0, 6, 40)): c.crease([tuple(P[i] + (Vector((0, 0, 1)) * math.cos(a) + fr(i).cross(Vector((0, 0, 1))) * math.sin(a)) * r_[i]) for i in range(i0, i1, 5)], .0022, .0024, .2, 4, .0012)
    c.cut(Pa(way[:3], [.0380, .0360, .0200], 8, (1, 1, .92)), .003)                                         # hollow, and torn off at the root
    for k in range(13): a = k / 13 * math.tau + rng.uniform(-.1, .1); h = rng.uniform(.016, .052); o = Vector((math.sin(a) * .050 - .040, y1, math.cos(a) * .046 - .006)); c.cut(Pa([o - Vector((0, .02, 0)), o + Vector((-.006, h * .55, 0)), o + Vector((-.010, h, 0))], [.0125, .0085, .0008], 4), .0015)
    c.cut(Sl((0, F, 0), (.3, y1 - F - .0006, .3), .001), .001); c.rough(.018, .0009, 7, 4); HN = K('horn', 0xb89a70); e.append((lump(c, 30000), HN)); i = 33; d = fr(i)
    for k, (r, th, col) in enumerate(((1.02, .0052, AU), (1.02, .0052, AU), (1.0, .0072, OLD))): j = (i - 3, i + 3, i)[k]; g = lathe([(r_[j] * r - .004, -th), (r_[j] * r + .0020, -th), (r_[j] * r + .0040, -th * .5), (r_[j] * r + .0040, th * .5), (r_[j] * r + .0020, th), (r_[j] * r - .004, th)], 48); e.append((aim(g, P[j], d), col))
    n = d.cross(Vector((0, 0, 1))).normalized(); e += [(ball(P[i] + (Vector((0, 0, 1)) * math.cos(a) + n * math.sin(a)) * (r_[i] + .0036), .0058, sub=3), K('gem', 0xb01414)) for a in np.arange(8) / 8 * math.tau]; j = 48; e += cord([tuple(P[j] + (Vector((0, 0, 1)) * math.cos(a) * 1.0 + fr(j).cross(Vector((0, 0, 1))) * math.sin(a)) * (r_[j] + .0024) + fr(j) * a * .0011) for a in np.linspace(0, math.tau * 3, 50)], .0026, K('leather', 0x5a2414), 2, 3, 6)
    s0 = P[j] + Vector((0, -.004, r_[j] + .004)); e += cord([tuple(s0), tuple(s0 + Vector((.004, -.030, .006))), tuple(s0 + Vector((.001, -.062, .004)))], .0020, K('leather', 0x5a2414), 2, 8, 6); e.append((ball(s0 + Vector((.001, -.066, .004)), .0072, sub=3), K('bone', 0xe8dcc0))); e += quill(s0 + Vector((.001, -.071, .004)), s0 + Vector((.010, -.122, .010)), .0095, K('feather', 0x7a1c18), .06, (0, 0, 1), .05, .0012, nu=16, nv=6)
    for i in range(11): a = rng.uniform(1.0, 5.4); rr = rng.uniform(.055, .104); x, z = -.040 + math.sin(a) * rr * .75, math.cos(a) * rr; r = rng.uniform(.0036, .0085); x = max(-.104, min(.104, x)); e.append((blob((x, y1 + r * .42, z), r, i, .32, 2.4, 2, (1.5, .7, .9)), HN if i % 2 else ST))
    arc = lambda r, a, b, n: [(math.sin(t) * r, -math.cos(t) * r) for t in np.linspace(a, b, n)]; red = arc(.1090, .80, 1.02, 3) + arc(.0944, 1.12, 2.30, 7) + arc(.0804, 2.40, 1.42, 6) + arc(.0664, 1.36, 2.52, 6) + arc(.0524, 2.62, 1.75, 4); e.append((curl([(x, y1 + .0020, z) for x, z in red], [.0019] * len(red), 7, 1, 6), K('rope', 0xb81818)))     # somebody found the way out
    def paint(p, c):
        if kind_of(c) != 'horn' or p.y < y1 + .012 and p.x > .03: return c
        t = clamp((p.y + .19) / .40); k = noise.noise(Vector((p.x * 60, p.y * 7, p.z * 60))) * .5; return mix(mix(c, (.90, .80, .60), clamp(1 - t * 3 + k) * .6), (.085, .055, .045), clamp((t - .34) * 1.9 + k * .6))
    stood('horn', e, paint, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- cursed: Tantalus' branch ----------------
def fruit_(k, col, pear=0.0):
    c = Clay((-.024, -.026, -.024), (.024, .036, .024), .0011); c.add(E((0, 0, 0), (.0178, .0162, .0178)), .002)
    if pear: c.add(Pa([(0, .004, 0), (.001, .020, 0), (.002, .028, 0)], [.0140, .0088, .0060], 5), .010)
    top = .029 if pear else .0118; c.cut(E((0, .0195 if not pear else .0350, 0), (.0062, .0070, .0062)), .006); c.cut(E((0, -.0178, 0), (.0036, .0036, .0036)), .004); c.rough(.012, .0004, 2, 2); return turned([(lump(c, 2800), col), (curl([(0, top, 0), (.0008, top + .010, .0008), (.0002, top + .022, 0)], [.0013, .0012, .0017], 6), K('wood', 0x4a3018))], 0, 0, 0, (0, 0, 0), k)
def branch():
    rng = random.Random(55); BK = K('wood', 0x5a4636); e = [(pool(.118, .092, F + .001, .016, (.022, .010), 3), K('water', 0x1f5f70))]; c = Clay((-.160, F - .006, -.125), (.160, -.150, .125), .0025)                                   # a pool that sinks when he bends to drink
    for i in range(15): a = i / 15 * math.tau; r = .0245 * (1 + .35 * math.sin(i * 2.7)); c.add(E((.020 + math.sin(a) * .116, F + .006 + r * .25, .006 + math.cos(a) * .096), (r * 1.15, r * .85, r)), .010)
    c.add(E((-.104, F + .016, -.018), (.044, .040, .044)), .012); c.rough(.036, .0090, 5, 5); e.append((lump(done(c), 11000), K('mossy', 0x6e6a62)))
    way = [(-.106, -.196, -.020), (-.130, -.110, -.022), (-.126, -.010, -.016), (-.094, .086, -.006), (-.030, .150, .004), (.040, .166, .010), (.096, .146, .012), (.132, .112, .014)]; rad = [.0265, .0205, .0175, .0150, .0118, .0088, .0060, .0024]; q, r_ = spline(way, rad, 10); P = [Vector(p) for p in q]; lo = (-.185, F, -.075); c = Clay(lo, (.150, .215, .060), .0022); c.add(Pa(way, rad, 10), .002)
    for i, d, L_, r in ((14, (-1, .5, .3), .052, .0085), (24, (-.9, .9, -.2), .058, .0075), (33, (-.3, 1, .5), .056, .0060), (45, (.2, 1, -.4), .046, .0046)): d = Vector(d).normalized(); a = P[i]; b = a + d * L_; c.add(Pa([a, a.lerp(b, .5) + Vector((0, .006, .003)), b, b + Vector((d.x * .010, .014, .004))], [r, r * .72, r * .45, .0010], 6), .005)
    for a in (.2, 1.4, 2.6, 4.0, 5.2): o = Vector((math.sin(a), 0, math.cos(a))); c.add(Pa([(-.108, -.178, -.020), tuple(Vector((-.108, -.200, -.020)) + o * .030), tuple(Vector((-.108, -.214, -.020)) + o * .050)], [.0120, .0085, .0020], 5), .006)
    for k in range(7): a = k * .9; c.crease([tuple(P[i] + (Vector((0, 0, 1)) * math.cos(a + i * .06) + Vector((1, 0, 0)) * math.sin(a + i * .06)) * r_[i]) for i in range(1, 34, 5)], .0032, .0032, .4, 5, .0016)
    c.rough(.016, .0016, 6, 4); e.append((lump(c, 17000), BK)); GOLD_, REDS, GRN = K('fruit', 0xf0b428), K('fruit', 0xc8241c), K('fruit', 0x9ab83c)
    for i, k, col, pear, drop, sp in ((56, 1.55, GOLD_, 0, .040, 0), (47, 1.28, REDS, 0, .026, -.010), (66, 1.28, GRN, 1, .022, .010), (38, 1.10, REDS, 0, .024, .012)):
        a = P[i] - Vector((0, r_[i] * .6, 0)); top = (.029 if pear else .0118) * k + .022 * k; f = Vector((a.x, a.y - drop - top + .022 * k, a.z + sp)); g = fruit_(k, col, pear); e += turned(g, 0, rng.uniform(0, 6), rng.uniform(-.10, .10), tuple(f)); e.append((curl([a, a.lerp(f + Vector((0, top, 0)), .5) + Vector((.003, 0, .002)), f + Vector((0, top - .004 * k, 0))], [.0021, .0017, .0017], 7), BK))
        for s in (-1, 1): o = a - Vector((0, .003, 0)); e += leaf(o, o + Vector((s * .034, -.014, .016)), .0105, K('leaf', rng.choice((0x4f8a34, 0x3c7030))), 0, (0, .4, 1), .14, .0013, 14, 8)
    for i in (12, 17, 22, 27, 30, 35, 41, 44, 50, 53, 59, 62, 68, 69):
        for s in (-1, 1): a = P[min(i, len(P) - 1)]; d = Vector((rng.uniform(-.9, .9), rng.uniform(-.2, 1.0), rng.uniform(-.6, .9))).normalized(); o = a + d * r_[min(i, len(P) - 1)] * .8; e += leaf(o, o + d * rng.uniform(.030, .044), .0098, K('leaf', rng.choice((0x4f8a34, 0x3c7030, 0x6a9a3c))), 0, (d.x * .3, .4, 1), .14, .0013, 14, 8)
    # what is left of him. A real hand: eight wrist bones are too small to count here, but every finger has its joints
    hb = []; MB = [(-.0095, .0110, .001), (-.0030, .0120, .002), (.0040, .0112, .001), (.0100, .0092, -.001)]; MH = [(-.0165, .0460, .003), (-.0050, .0490, .005), (.0068, .0462, .003), (.0172, .0405, 0)]; LEN = [(.0268, .0168, .0125), (.0300, .0195, .0132), (.0276, .0182, .0130), (.0214, .0128, .0112)]; FAN = [-.22, -.05, .10, .27]; CURL = [(.10, .34, .52), (.05, .22, .36), (.12, .30, .46), (.18, .44, .62)]
    for b0, h0, L_, f, cu in zip(MB, MH, LEN, FAN, CURL):
        hb += phalanx(b0, h0, .0043); p = Vector(h0); an = 0
        for i, (l, a) in enumerate(zip(L_, cu)): an = a if i == 0 else an + (a - cu[i - 1]); d = Vector((math.sin(f) * math.cos(an), math.cos(f) * math.cos(an), math.sin(an))); q = p + d * l; hb += phalanx(p, q, (.0040, .0034, .0029)[i], i == 2); p = q
    for a, b, r, last in (((-.0120, .0070, .003), (-.0305, .0250, .010), .0045, False), ((-.0305, .0250, .010), (-.0425, .0445, .013), .0040, False), ((-.0425, .0445, .013), (-.0475, .0600, .010), .0034, True)): hb += phalanx(a, b, r, last)
    hb += [(blob((x, y, z), r, i, .18, 1.6, 3), BONE_) for i, (x, y, z, r) in enumerate(((-.0085, .0050, .001, .0050), (-.0020, .0058, .002, .0052), (.0045, .0052, .001, .0050), (.0098, .0030, -.001, .0045), (-.0065, -.0022, 0, .0056), (.0010, -.0020, .001, .0056), (.0075, -.0032, -.001, .0050)))]
    hb += phalanx((-.0100, -.106, -.002), (-.0045, -.0050, 0), .0066) + phalanx((.0130, -.106, -.004), (.0070, -.0070, -.001), .0056); e += turned(hb, .04, .15, -.06, (.066, -.0960, .020), 1.24)
    stood('branch', e, lambda p, c: mix(mix(c, (.40, .30, .18), clamp(noise.noise(p * 40) * 1.2) * .5), (.20, .24, .16), clamp((-.165 - p.y) * 22) * .7) if kind_of(c) == 'bone' else mix(c, (.80, .20, .08), clamp(noise.noise(p * 30 + Vector((1, 2, 3))) * 1.4) * .4) if kind_of(c) == 'fruit' else c, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- cursed: Prometheus' torch ----------------
def torch():
    rng = random.Random(28); c = Clay((-.150, F - .006, -.125), (.150, -.075, .125), .0026)
    for x, y, z, r in ((0, -.186, -.004, .062), (-.066, -.196, -.010, .050), (.066, -.200, .004, .046), (-.034, -.164, -.030, .040), (.020, -.206, .056, .042), (-.040, -.208, .050, .036), (.100, -.212, -.030, .028), (-.104, -.212, .020, .028), (.030, -.170, -.034, .034)): c.add(E((x, y, z), (r * 1.05, r * .92, r)), .008)
    c.rough(.042, .0140, 21, 5); c = done(c); top = lambda x, z: c.snap((x, -.19, z), (0, 1, 0), .13)[1]; e = [(lump(c, 11000), K('stone', 0x6e6660))]; t = [(lathe([(.0130, -.170), (.0140, -.060), (.0165, .040), (.0190, .062)], 40, .12, 10), BRZ)]
    t += [(lathe([(r - .004, y - h), (r, y - h), (r + .0034, y - h * .4), (r + .0034, y + h * .4), (r, y + h), (r - .004, y + h)], 40), AU) for y, r, h in ((-.075, .0142, .0052), (.010, .0160, .0046), (.050, .0184, .0050))]; t.append(vessel([(.001, .094), (.030, .096), (.0405, .108), (.0445, .128), (.0480, .131), (.0510, .127), (.0480, .108), (.0390, .086), (.0270, .072), (.0200, .064), (.001, .062)], BRZ, 60, 72))
    t += [around((0, .1295, 0), .0480, .0030, AU, 72), around((0, .098, 0), .0452, .0026, AU, 72)]; t += [rivet((math.sin(a) * .0495, .1135, math.cos(a) * .0495), (math.sin(a), -.2, math.cos(a)), .0036, AU) for a in np.arange(14) / 14 * math.tau]
    for i in range(6): a = i / 6 * math.tau + .3; o = Vector((math.sin(a), 0, math.cos(a))); t.append((curl([o * .040 + Vector((0, .088, 0)), o * .056 + Vector((0, .112, 0)), o * .057 + Vector((0, .142, 0)), o * .046 + Vector((0, .164, 0)), o * .049 + Vector((0, .174, 0))], [.0046, .0044, .0040, .0032, .0006], 9, 1, 6), K('blackiron', 0x6c727c)))                                              # an iron basket round the fire
    for i in range(24): a, r = i * 2.4, .036 * math.sqrt((i + .3) / 24); y = .112 + .012 * (1 - (r / .036) ** 2); s = rng.uniform(.0085, .0125); t.append((blob((math.sin(a) * r, y, math.cos(a) * r), s, i, .28, 2.2, 3), Tint((1.0, .42, .06) if i % 3 == 0 else (1.0, .24, .02), 'glow') if i % 3 != 1 else K('stone', 0x1c1614)))
    IR = K('iron', 0x7e848e); hel = [(math.sin(a) * (.0265 + .0015 * math.sin(a)), -.128 + a * .0092, math.cos(a) * .0265) for a in np.linspace(-.6, math.tau * 2.35, 40)]; TW = (.05, 0, .10); OF = (.006, .010, 0); e += turned(t, *TW, OF); W_ = lambda p: tuple(T(turned([(([V(*p)], []), IR)], *TW, OF)[0][0][0][0]))
    a, b = W_(hel[0]), W_(hel[-1]); s1 = (-.070, top(-.070, .040) + .006, .046); s2 = (.080, top(.080, .042) + .006, .040); e += chain([s1, (-.052, -.146, .046), (-.022, -.140, .038), a] + [W_(p) for p in hel[1:-1:3]] + [b], .0118, .0036, IR); m = Vector(b).lerp(Vector(s2), .5) + Vector((.024, .004, .022)); e += chain([b, tuple(Vector(b) + Vector((.024, -.006, .010))), tuple(m), (.090, -.120, .046), s2], .0118, .0036, IR)
    for p, a in ((s1, .3), (s2, -.4)): p = Vector(p); e += [(curl([p + Vector((-.013, -.020, 0)), p + Vector((-.012, .002, .004)), p + Vector((0, .011, .006)), p + Vector((.012, .002, .004)), p + Vector((.013, -.020, 0))], [.0050] * 5, 9, 1, 6), IR)]
    c = Clay((-.044, -.020, -.044), (.044, .020, .044), .0014); c.add(Clay.field((-.044, -.02, -.044), (.044, .02, .044), lambda x, y, z: np.maximum(np.abs(np.hypot(x, z * 1.08) - .030) - .0042, np.abs(y) - .0135)), .003); c.cut(Sl((.0, 0, .034), (.0135, .03, .014), .001, (0, .2, 0)), .001); c.rough(.012, .0011, 3, 3); g = [(lump(c, 4200), IR)] + [rivet((math.sin(a) * .0345, y, math.cos(a) * .0320), (math.sin(a), 0, math.cos(a)), .0030, IR) for a in (1.2, 2.2, 3.14, 4.1, 5.1) for y in (-.008, .008)]     # the shackle he broke out of
    x, z = -.030, .078; e += turned(g, .55, .4, .15, (x, top(x, z) + .024, z)); x, z = -.098, -.018; o = Vector((x, top(x, z) - .004, z))
    for d, k, h, cc in ((-.38, .100, 1, 0x8a5c30), (-.12, .124, 0, 0x6e4622), (.20, .088, 1, 0xb08a58)): e += quill(o, o + Vector((math.sin(d) * k - .010, math.cos(d) * k, .010 * h)), .0140, K('feather', cc), .08 * (1 if d > 0 else -1), (.2, 0, 1), .05, .0014, nu=22, nv=8)                                              # the eagle left some
    fl = turned(flame((0, .120, 0), .118, .070, random.Random(5)), *TW, OF); stood('torch', e, None, mid=(0, 0), extra={'flame': fl} if kit.OPT.get('preview') else None, tex=2048, fs=1.6, glow=1.4)

# ---------------- cursed: hydra's head ----------------
def hydra():
    rng = random.Random(17); G1, G2, BEL = K('snakeskin', 0xffffff), K('snakeskin', 0xf0dcd4), (.90, .66, .34); gr = done(mound(.136, .118, .030, 9, amp=.0075)); e = [(lump(gr, 10000), K('mossy', 0x5e6450))]; top = lambda x, z: gr.snap((x, -.20, z), (0, 1, 0), .1)[1]
    under = lambda g: (([V(q.x, max(q.y, F + .004), q.z) for q in map(T, g[0])], g[1]))                       # nothing sticks out below the rock
    def neck(way, rad, look, up, k, col, jaw, face, plates, spines, hs=1.0):
        q, r_ = spline(way, rad, 10); P = [Vector(p) for p in q]; n = len(P); g_, c_ = coil(way, rad, col, 10, 28); e.append((under(g_), c_)); fr = lambda i: (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); s = [0]
        for a, b in zip(P, P[1:]): s.append(s[-1] + (b - a).length)
        at = lambda x: min(n - 1, int(np.searchsorted(s, x * s[-1])))
        for j in range(plates): i = at(.10 + .88 * j / plates); d = fr(i); f = Vector(face).lerp(Vector(look), j / plates); f = (f - d * f.dot(d)).normalized(); w = d.cross(f); r = r_[i]; d2 = (d + f * .15).normalized(); f2 = (f - d * .15).normalized(); e.append((under(put(ball((0, 0, 0), 1, sub=3), P[i] + f * r * .735, w * r * .79, d2 * s[-1] / plates * 1.12, f2 * r * .325)), Tint(mix(BEL, (.78, .34, .14), .10 + .16 * (j % 2)), 'belly')))
        for j in range(spines): i = at(.12 + .82 * j / spines); d = fr(i); f = Vector(face).lerp(Vector(look), j / spines); f = (f - d * f.dot(d)).normalized(); r = r_[i]; h = r * .85 * (.65 + .5 * math.sin(math.pi * j / spines)); a = P[i] - f * r * .86; e.append((curl([a, a - f * h * .55 + d * h * .10, a - f * h - d * h * .45], [r * .22, r * .15, .0005], 8, .55, 5), K('horn', 0x4a3a20)))
        e.extend(viper(P[-1], look, up, k, col, (1.0, .62, .06), jaw)); f = Vector(look).normalized(); u = Vector(up); u = (u - f * u.dot(f)).normalized(); r = u.cross(f); M = lambda x, y, z: P[-1] + (r * x + u * y + f * z) * k
        FL = K('flesh', 0x8a1c24); low = [(put(ball((0, 0, 0), 1, sub=3), (0, -.052, z), (w, 0, 0), (0, .030, 0), (0, 0, .13)), FL) for z, w in ((.22, .150), (.34, .150), (.46, .135), (.58, .115), (.69, .092), (.78, .066))]
        for d in (-1, 1): low += [(curl([(d * x, -.040, z), (d * x * 1.02, .010, z + .012), (d * x * .97, .052 + h, z + .004)], [.0170, .0120, .0012], 6), K('bone', 0xf0e6c8)) for x, z, h in ((.150, .42, 0), (.136, .53, .008), (.112, .64, 0), (.084, .75, .022), (.040, .845, .004))]
        mouth = turned(low, jaw, 0, 0, (0, -.02, .02)) + [(put(ball((0, 0, 0), 1, sub=3), (0, -.050, z), (w, 0, 0), (0, .026, 0), (0, 0, .13)), FL) for z, w in ((.28, .150), (.42, .140), (.56, .115), (.70, .080))] + [(ball((0, -.09, .16), .125, (1.15, .9, .9), 3), K('flesh', 0x4a0c14))]
        e.extend([(([V(*M(*T(v))) for v in vs], fs), c) for (vs, fs), c in mouth])
        for d in (-1, 1):                                                                                 # horns, brow and teeth of its own
            e.append((curl([M(d * .13, .16, .26), M(d * .20, .30, .10), M(d * .27, .40, -.14), M(d * .25, .45, -.38)], [.052 * k, .044 * k, .030 * k, .003 * k], 12, 1, 7), K('horn', 0xb8a070))); e.append((curl([M(d * .22, .02, .18), M(d * .33, .06, .00), M(d * .40, .06, -.18)], [.042 * k, .030 * k, .002 * k], 10, 1, 6), K('horn', 0xb8a070))); e.append((curl([M(d * .20, -.10, .16), M(d * .29, -.10, .02), M(d * .34, -.13, -.12)], [.034 * k, .024 * k, .002 * k], 9, 1, 6), K('horn', 0xb8a070)))
            for j in range(5): t = j / 4; x, z = d * (.165 - .085 * t), .40 + .40 * t; e.append((curl([M(x, -.030, z), M(x * 1.02, -.075, z + .008), M(x * .98, -.115 + .02 * (j % 2), z - .004)], [.0150 * k, .0110 * k, .0012 * k], 6), K('bone', 0xf0e6c8)))
    neck([(.046, -.262, -.030), (.022, -.200, -.036), (-.030, -.150, -.050), (-.056, -.070, -.044), (-.034, .014, -.030), (.008, .070, -.014), (.018, .112, .012)], [.0500, .0480, .0460, .0410, .0350, .0300, .0275], (.22, -.10, 1), (0, 1, 0), .190, G1, .44, (.5, .2, 1), 25, 14)
    neck([(-.048, -.110, -.030), (-.086, -.084, -.004), (-.122, -.040, .006), (-.126, .016, .012), (-.112, .050, .032)], [.0250, .0225, .0190, .0165, .0150], (-.32, .02, 1), (0, 1, 0), .100, G2, .42, (.2, .3, 1), 13, 8); neck([(-.046, -.120, -.030), (.012, -.112, .006), (.070, -.092, .018), (.112, -.044, .016), (.108, .004, .034)], [.0250, .0225, .0190, .0165, .0150], (.42, -.06, 1), (0, 1, 0), .100, G2, .46, (-.1, .4, 1), 13, 8)
    S0 = [(.060, -.196, .010), (.078, -.164, .034), (.080, -.136, .054)]; e.append(coil(S0, [.0270, .0250, .0235], G1, 8, 22)); d = (Vector(S0[2]) - Vector(S0[1])).normalized(); X, Y, Z = frame(d); p = Vector(S0[2]); c = Clay((-.028, -.028, -.010), (.028, .028, .012), .0012); c.add(E((0, 0, -.002), (.0242, .0242, .0068)), .001); c.cut(E((0, .002, .008), (.0060, .0060, .006)), .002); c.rough(.010, .0022, 5, 3); e.append((put(lump(c, 2200), p, X, Y, Z), K('flesh', 0x9a1420))); e.append((put(facing([(.001, .0062), (.0044, .0062), (.0062, .0045), (.0062, -.004), (.001, -.004)][::-1], 24), p + Y * .002, X, Y, Z), K('bone', 0xe6d8b4)))         # the one somebody cut off
    e.append((loop(p - d * .002, .0236, .0024, tuple(d), 40, 8), Tint(mix(G1, (.1, .1, .1), .4), 'snakeskin')))
    for x, z, r in ((.104, .062, .010), (-.092, .072, .013), (-.110, .040, .008), (.020, .098, .009), (.112, -.050, .012)): e.append((blob((x, top(x, z) + r * .3, z), r, x * 90, .2, 1.8, 3, (1.2, .8, 1)), K('stone', 0x6a6a60)))
    for i in range(22): a = rng.uniform(-1.9, 1.9); rr = rng.uniform(.76, .96); x, z = math.sin(a) * .130 * rr, math.cos(a) * .110 * rr; o = Vector((rng.gauss(0, .25), 1, rng.gauss(0, .25))).normalized(); h = rng.uniform(.022, .050); q = Vector((x, top(x, z) - .002, z)); e.append((curl([q, q + o * h * .6, q + o * h + Vector((o.x, 0, o.z)) * h * .5], [.0019, .0015, .0002], 6, .5, 4), K('leaf', rng.choice((0x4a7a3a, 0x3c6430, 0x6a8a40)))))
    stood('hydra', e, None, mid=(0, 0), tex=2048, fs=1.6)

def build(part): globals()[part]()
