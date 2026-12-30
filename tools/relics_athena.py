# Athena's relics: owl feather, owl eyes, aegis, loom, war plan.
import kit
from kit import *
from shapes import *
from symbols import lump, hoopish
from room import meander
from machine import gorgon_clay, cut_plate

AU, OLD, BRZ, OAK, BLUE = K('gold', 0xf0b23a), K('oldgold', 0xc8902c), K('bronze', 0xc88434), K('wood', 0x7a4c26), K('velvet', 0x1f3f86)
ring_ = lambda c, r, th, col, n=48, s=8: (tube([(c[0] + math.cos(k / n * math.tau) * r, c[1], c[2] + math.sin(k / n * math.tau) * r) for k in range(n + 1)], [th] * (n + 1), s), col)

def feather():
    H, W = 1536, 512; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); y = 1 - Y / H; x = (X / W - .5) * 2; f1, f2 = fog(H, W, 5, 3), fog(H, W, 40, 4, 3); s = y - np.abs(x) * .085 + (f1 - .5) * .035 + (f2 - .5) * .010       # barred like an owl's wing
    img = canvas(H, W, 0xf3e6c8); lay(img, (1 - y) * .55 + .1, 0xe0c394); lay(img, f1 * .55, 0xd2ae78); w = np.sin(s * 47.0); k = np.clip((w - .10) * 2.6, 0, 1) * np.clip((y - .16) * 6, 0, 1); lay(img, k * (.55 + .45 * np.clip(np.abs(x) * 4, 0, 1)), 0x5e3f22); lay(img, np.clip((w - .62) * 3, 0, 1) * k, 0x3c2614); lay(img, np.clip((f2 - .60) * 5, 0, 1) * .5, 0x6b4a2a); lay(img, np.clip((y - .955) * 24, 0, 1) * .8, 0xf6ecd4)
    a, b = Vector((-.030, -.135, 0)), Vector((.052, .245, 0)); d = b - a; L_ = d.length; d = d.normalized(); s_ = Vector((d.y, -d.x, 0)); F = Vector((0, 0, 1)); rng = random.Random(3); mid = lambda t: a + d * L_ * t + s_ * (-.085 * L_ * 4 * t * (1 - t)) + F * (.05 * L_ * math.sin(t * 2.6))
    gaps = [(sd, rng.uniform(.18, .92), rng.uniform(.05, .22), rng.uniform(.008, .016)) for sd in (-1, 1) for _ in range(6)]
    def top(u, v):
        e = v * 2 - 1; sd = 1 if e > 0 else -1; t = 1 - (1 - u) ** 1.25; w = .062 * min(1, t / .16) ** .8 * (1 if t < .62 else math.sqrt(max(0, 1 - ((t - .62) / .38) ** 2.3))) * (.86 if sd > 0 else 1.10) + .001; cut = 1.0
        for g, at, dp, wd in gaps:
            if g == sd: cut -= dp * max(0, 1 - abs(t - at) / wd) * abs(e)
        q = mid(min(1, t + .055 * abs(e) * (1 - t * .75))); return q + s_ * e * w * cut + F * (.020 * abs(e) ** 1.5 * math.sin(t * 9 + sd) * .35 - abs(e) ** 1.5 * w * .26 + .0010 * math.sin(t * 210 + sd))
    c = (a + b) / 2 - s_ * .030; e = [(grid_shell(top, 110, 30, .0022), picture('owlbars', img, c, s_ * .105, d * (L_ / 2 * 1.02), 'feather')), (tube([mid(t) + F * .0022 + d * 0 for t in np.linspace(-.20, .97, 24)], [.0062 * (1.08 - t) + .0006 for t in np.linspace(0, 1, 24)], 9), K('horn', 0xe8d6ac))]
    roots, dirs = [], []
    for i in range(120): t = rng.uniform(.0, .17); sd = rng.choice((-1, 1)); roots.append(mid(t) + F * rng.uniform(-.003, .003)); dirs.append(s_ * sd * rng.uniform(.6, 1) + d * rng.uniform(.15, .9) + F * rng.uniform(-.6, .6))
    e += tuft(roots, dirs, .040, .0024, hexc(0xf4ead6), rng, (0, -.25, 0), 4, .4); base = a - d * .070                          # down at the foot of the vane
    e += [(vessel([(.001, -.196), (.020, -.196), (.0235, -.170), (.0270, -.160), (.0310, -.1575), (.0335, -.162), (.0300, -.170), (.0275, -.178), (.034, -.190), (.052, -.203), (.060, -.216), (.056, -.229), (.042, -.238), (.036, -.243), (.046, -.249), (.062, -.254), (.066, -.262), (.063, -.268), (.001, -.268)], BRZ, 70, 72, None, (base.x, .0, 0)))]
    e += [ring_((base.x, -.1590, 0), .0312, .0030, AU), ring_((base.x, -.2185, 0), .0600, .0034, AU), ring_((base.x, -.2590, 0), .0655, .0036, AU), (lathe([(.001, -.181), (.0238, -.181), (.0238, -.184), (.001, -.184)][::-1], 24, c=(base.x, 0, 0)), K('liquid', 0x0c0c12))]
    for k in range(9): a_ = k / 9 * math.tau; e.append((ball((base.x + math.sin(a_) * .0585, -.2060, math.cos(a_) * .0585), .0052, sub=2), AU if k % 3 else K('gem', 0x2f6fd0)))
    relic('feather', e, fs=1.3)

def eyes():
    E, Pa = Clay.ell, Clay.path; c = Clay((-.245, -.180, -.045), (.245, .245, .125), .0031); X = .083
    for d in (-1, 1): c.add(E((d * X, .012, .0), (.114, .114, .052)), .02)
    c.add(E((0, .080, -.004), (.125, .085, .050)), .03).add(E((0, -.092, .0), (.085, .078, .044)), .03)
    for d in (-1, 1): c.push((d * X, .012, .055), (.088, .088, .05), -.017); c.add(Pa([(d * .010, .050, .060), (d * .052, .104, .058), (d * .125, .142, .036), (d * .190, .208, .0), (d * .205, .240, -.012)], [.012, .021, .023, .014, .003], 6, (1, 1, .85)), .012)
    for d in (-1, 1): c.cut(E((d * .080, .014, .062), (.0545, .0545, .042)), .004); c.cut(E((d * .188, -.012, .0), (.0065, .0065, .05)), .003)
    c.cut(Clay.field((-.25, -.2, -.05), (.25, .25, -.012), lambda x, y, z: z + .014), .004); c.rough(.03, .0010, 4); S = lambda x, y: Vector(c.snap((x, y, .02), (0, 0, 1), .12, 0)); FE, FE2 = K('bronze', 0xcf8f3a), K('oldgold', 0xd8a038); e = [(lump(c, 16000), BRZ)]
    for d in (-1, 1):
        for r0, r1, n, w, col, up in ((.066, .113, 30, .0125, FE, -.0010), (.060, .088, 24, .0115, FE2, .0022)):
            for k in range(n): a = k / n * math.tau + .1; u, v = (d * X + math.cos(a) * r0, .012 + math.sin(a) * r0), (d * X + math.cos(a) * r1, .012 + math.sin(a) * r1); e += quill(S(*u) + Vector((0, 0, up)), S(*v) + Vector((0, 0, up + .0010)), w, col, d * .06, (0, 0, 1), .02, .0026, .5, 8, 6, True, .22)
    for row in range(6):
        y = -.066 - row * .0165; n = 7 - row
        for k in range(n): x = (k - (n - 1) / 2) * .0215; e += quill(S(x, y) + Vector((0, 0, -.0006)), S(x * 1.02, y - .030) + Vector((0, 0, .0040)), .0135, FE2 if (row + k) % 3 == 0 else FE, 0, (0, -.1, 1), .02, .0026, .45, 8, 6, False, .25)
    for row in range(5):
        y = .160 - row * .0190; n = 6 - row
        for k in range(n): x = (k - (n - 1) / 2) * .0225; e += quill(S(x, y) + Vector((0, 0, -.0006)), S(x * .92, y - .031) + Vector((0, 0, .0036)), .0140, FE2 if (row + k) % 3 == 1 else FE, 0, (0, .2, 1), .02, .0026, .45, 8, 6, False, .25)
    for d in (-1, 1):
        for k in range(8): t = k / 7; a = Vector((d * (.034 + .135 * t), .098 + .085 * t ** 1.3, 0)); a = S(a.x, a.y) + Vector((0, 0, .001)); b = a + Vector((d * (.030 + .012 * t), .030 + .024 * t, -.010 - .010 * t)); e += quill(a, b, .0125, FE2 if k % 2 else FE, -d * .10, (0, 0, 1), .06, .0028, .5, 8, 6, False, .22)
    for d in (-1, 1):
        o = (d * .080, .014, .040); e += [(hoopish((o[0], o[1], .0600), .0565, .0072), AU), (hoopish((o[0], o[1], .0560), .0650, .0030), OLD), (ball(o, .0510, (1, 1, .62), 4), K('eye', 0xffa012))]
        e += [(hoopish((o[0], o[1], .0665), .0275, .0019), Tint((1, .78, .16), 'glow')), (ball((o[0] - d * .004, o[1], .0645), .0235, (1, 1, .36), 3), K('glaze', 0x040302)), (ball((o[0] + .012, o[1] + .015, .0720), .0052, (1, 1, .5), 2), Tint((1, 1, .94), 'glow'))]; e += [(ball((o[0] + math.cos(a) * .0650, o[1] + math.sin(a) * .0650, .0585), .0036, sub=2), AU) for a in np.arange(20) / 20 * math.tau]
        e += [(strap([(d * .176, -.012, -.010), (d * .196, -.014, .012), (d * .214, -.060, .006), (d * .196, -.120, .014), (d * .222, -.196, .004)], [(0, .026, 0), (.006, .026, 0), (.028, .006, 0), (.028, 0, .008), (.031, .004, 0)], .0036, 8), BLUE), (strap([(d * .178, -.012, -.010), (d * .200, -.010, .002), (d * .238, -.050, -.012), (d * .232, -.105, -.004), (d * .256, -.150, -.014)], [(0, .024, 0), (.006, .024, 0), (.024, .010, 0), (.026, .0, .006), (.028, .006, 0)], .0034, 8), BLUE)]
    e += [(curl([(0, .052, .062), (0, .020, .092), (0, -.026, .098), (0, -.066, .076), (0, -.078, .062)], [.014, .021, .019, .009, .001], 11, .95, 7), AU)]; e += [(ball((d * .0075, .022, .1055), .0030, (1, 1.6, .6), 2), K('glaze', 0x080503)) for d in (-1, 1)]; e += [(ball((0, .086, .0665), .0125, (1, 1.25, .7), 3), K('gem', 0x2f7fe8)), (hoopish((0, .086, .0635), .0140, .0028), AU)]; relic('eyes', e, tex=1536)

def aegis():
    rng = random.Random(6); e = [(facing([(.001, -.034), (.150, -.028), (.196, -.010), (.204, .002), (.201, .016), (.192, .021), (.180, .018), (.150, .028), (.100, .040), (.001, .048)], 60), BRZ)]
    for row, (r0, r1, n, z0, z1, w) in enumerate(((.142, .192, 30, .027, .024, .0205), (.110, .160, 26, .037, .034, .0195), (.080, .128, 21, .044, .041, .0190))):                                                # overlapping scales, outside row first
        for k in range(n): a = (k + .5 * (row % 2)) / n * math.tau; d = Vector((math.cos(a), math.sin(a), 0)); e += quill(d * r0 + Vector((0, 0, z0)), d * r1 + Vector((0, 0, z1 + .004)), w, rng.choice((K('gold', 0xe0a838), K('oldgold', 0xc08a30), K('bronze', 0xb87a34), K('gold', 0xcf9a34))), 0, (0, 0, 1), .0, .0032, .45, 7, 6, False, .30)
    e += [(tube([(math.cos(a) * .1985, math.sin(a) * .1985, .014) for a in np.linspace(0, math.tau, 121)], [.0092] * 121, 10), AU), (tube([(math.cos(a) * .1850, math.sin(a) * .1850, .0240) for a in np.linspace(0, math.tau, 121)], [.0036] * 121, 8), OLD)]; e += [(ball((math.cos(a) * .1985, math.sin(a) * .1985, .0225), .0058, sub=2), AU) for a in np.arange(40) / 40 * math.tau]
    face = turned([(geo_of(thin(gorgon_clay(.0040).mesh(), 16000)), K('gold', 0xe2ac40))], 0, 0, 0, (0, .004, .046), .60); e += face; IV = K('bone', 0xf6ecd0)
    bite = [(curl([(d * x, -.058 + abs(x) * .14, .098 - x * x * 5), (d * x * 1.02, -.076 + abs(x) * .14, .107 - x * x * 5), (d * x * 1.0, -.092 + abs(x) * .14 - (.020 if x == .050 else 0), .104 - x * x * 5)], [.0072 if x < .05 else .0092, .0062 if x < .05 else .0078, .0040 if x < .05 else .0006], 8, .8), IV) for d in (-1, 1) for x in (.007, .021, .035, .050)] + [(curl([(d * .043, -.098, .098), (d * .047, -.078, .112), (d * .045, -.050, .110)], [.0082, .0068, .0005], 8), IV) for d in (-1, 1)]; e += turned(bite, 0, 0, 0, (0, .004, .046), .60)
    for d in (-1, 1): e += [(ball((d * .060 * .60, .020 * .60 + .004, .046 + .0800 * .60), .0098, (1, 1, .7), 3), K('gem', 0xd8200c)), (ball((d * .060 * .60, .020 * .60 + .004, .046 + .0920 * .60), .0036, (.5, 1.3, .5), 2), K('glaze', 0x050302))]
    for k in range(12):                                                                          # live snakes for hair and fringe
        a = math.radians(-52 + k * 284 / 11); d, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); s = 1 if k % 2 else -1; L_ = rng.uniform(.92, 1.08); pts = [d * (.082 + r * L_ * .142) + t * s * .0150 * math.sin(r * 7.4) * (.5 + r) + Vector((0, 0, .058 + .012 * math.sin(r * 5))) for r in np.linspace(0, 1, 8)]; col = rng.choice((hexc(0x1f8a48), hexc(0x2a9a44), hexc(0x178050), hexc(0x389c3c)))
        e.append(coil(pts, [.0100, .0100, .0098, .0094, .0088, .0082, .0076, .0070], col, 5, 12)); f = (pts[-1] - pts[-2]).normalized(); e += viper(pts[-1], f + Vector((0, 0, .15)), (0, 0, 1), .0390, col, (1.0, .75, .12), .42, True, True)
    relic('aegis', e, tex=2048)

def tapestry(H=900, W=800):
    """indigo cloth with golden chevrons between key borders, an owl at the top"""
    img = canvas(H, W, 0x24427c); f = fog(H, W, 60, 2, 3); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); x, y = np.abs(X / W - .5), Y / H; gold, cream, red = 0xe2ac42, 0xf4e6c0, 0xa3221c
    for j, (y0, col) in enumerate(((.60, gold), (.70, cream), (.80, gold), (.90, red))): d = np.abs(y - (y0 - x * .85)); lay(img, (d < .030) & (x < .40), col); lay(img, (np.abs(d - .034) < .004) & (x < .40), 0x101c3c)
    m = np.zeros((H, W), np.float32); meander(m, .030, .085, 11); meander(m, .915, .970, 11); lay(img, (y < .10) | (y > .90), 0x7c1a18); lay(img, m * ((y < .10) | (y > .90)), gold); lay(img, (np.abs(y - .104) < .004) | (np.abs(y - .896) < .004), cream)
    lay(img, x > .425, 0x7c1a18); lay(img, (x > .425) & (np.abs(((Y / H * 26) % 1) - .5) + np.abs((x - .462) * 26 * W / H) < .42), gold); lay(img, np.abs(x - .425) < .005, cream); cx, cy = 0, .235; q = np.hypot(x * W / H / .092, (y - cy) / .085); lay(img, q < 1, cream)            # a woven owl
    lay(img, np.hypot((x * W / H - .040) / .034, (y - .215) / .034) < 1, 0x1a2c56); lay(img, np.hypot((x * W / H - .040) / .021, (y - .215) / .021) < 1, gold); lay(img, np.hypot((x * W / H - .040) / .010, (y - .215) / .010) < 1, 0x0c0c14); lay(img, (np.abs(y - .250) < .016 - x * 1.4), 0xc8741c); lay(img, (y > .145) & (y < .165 + x * .02) & (np.abs(x * W / H - .062) < .020 - (y - .145) * .4), cream); lay(img, (q < 1) & (y > .265) & (((x * 60).astype(int) + (Y / H * 60).astype(int)) % 2 == 0), 0xb98c4a)
    img *= (.80 + .40 * f)[..., None]; img *= (1 - .16 * (np.sin(X * .9) > .2) * (np.sin(Y * .9) > -.2))[..., None]; return img
def loom():
    rng = random.Random(2); e = []; H = .30
    for d in (-1, 1):
        e += [(curl([(d * .170, -.222, .028), (d * .168, -.10, .012), (d * .165, .06, 0), (d * .164, .205, -.004)], [.0150, .0140, .0132, .0120], 10, .85, 6), OAK), (curl([(d * .164, .190, -.004), (d * .176, .215, -.002), (d * .190, .238, .0)], [.0105, .0090, .0050], 9), OAK), (curl([(d * .164, .190, -.004), (d * .152, .214, .006), (d * .150, .238, .012)], [.0100, .0088, .0055], 9), OAK)]
        e += [(slab_foot, OAK) for slab_foot in [box((d * .170, -.226, .0), (.044, .020, .135))]]; e += [ring_((d * .166, .150, -.001), .0142, .0030, K('rope', 0xcaa468)), ring_((d * .166, .156, -.001), .0142, .0030, K('rope', 0xcaa468)), ring_((d * .166, .162, -.001), .0142, .0030, K('rope', 0xcaa468))]
    e += [(tube([(x, .206, .004) for x in np.linspace(-.212, .212, 9)], [.0130, .0135, .0132, .0136, .0130, .0135, .0132, .0136, .0130], 14), OAK), (tube([(-.186, -.142, .020), (.186, -.142, .020)], [.0095, .0095], 12), OAK), (tube([(-.190, -.036, .034), (.190, -.036, .034)], [.0070, .0070], 12), OAK)]
    for d in (-1, 1): e += [(lathe([(.001, -.012), (.014, -.011), (.0175, -.004), (.0175, .004), (.014, .011), (.001, .012)][::-1], 24), AU)]; g = e.pop(); e += turned([g], 0, 0, math.pi / 2, (d * .216, .206, .004)); e.append((curl([(d * .164, -.034, .002), (d * .166, -.038, .024), (d * .170, -.028, .042)], [.0070, .0066, .0050], 8), OAK))
    # the finished cloth hangs from the beam, warp threads run on to clay weights
    y1, y0 = .190, -.030; c = ((0, (y1 + y0) / 2, .0)); cloth = lambda u, v: ((u - .5) * .272 * (1 + .010 * math.sin(v * 11)), y1 + (y0 - y1) * v + .0022 * math.sin(u * 23 + 1) * v, .0165 + .0024 * math.sin(u * 17 + v * 5) + .0020 * math.sin(v * 13 + u * 4)); e.append((grid_shell(lambda u, v: cloth(u, 1 - v), 60, 60, .0034), picture('weave', tapestry(), c, (.140, 0, 0), (0, (y1 - y0) / 2, 0), 'cloth')))
    e.append((tube([(x, .207, .004) for x in np.linspace(-.138, .138, 15)], [.0175 + .0004 * math.sin(i * 2.2) for i in range(15)], 24), K('cloth', 0x7c1a18))); TH = K('rope', 0xf0e4c4)
    for i in range(38):
        x = -.132 + i * .264 / 37; g = round((i - 1.5) / 4); xw = -.132 + (g * 4 + 1.5) * .264 / 37; f = -1 if i % 2 else 1; e.append((tube([(x, .0, .0165), (x, -.036, .0165 + f * .0085), (x * .985 + xw * .015, -.100, .016 + f * .004), (xw + (x - xw) * .30, -.158, .014)], [.0013] * 4, 5), TH if i % 4 else K('rope', 0xd6b98a)))
    for g in range(10):
        xw = -.132 + (min(g, 9) * 4 + 1.5) * .264 / 37 if g < 9 else .1275; y = -.176 - .004 * (g % 2); w = [(-.0125, -.022), (.0125, -.022), (.0085, .016), (-.0085, .016)]; o, _ = spline([(a, b, 0) for a, b in w + w[:1]], [0] * 5, 1); e += turned([(cut_plate([(a, b) for a, b in w], [[(math.cos(t) * .0030, .0095 + math.sin(t) * .0030) for t in np.linspace(0, math.tau, 13)[:-1]]], -.0085, .0085, .0028), K('clay', rng.choice((0xb4683a, 0xa85a2c, 0xc07a48))))], rng.uniform(-.1, .1), rng.uniform(-.35, .35), rng.uniform(-.08, .08), (xw, y, .014)); e.append((loop((xw, y + .0155, .014), .0075, .0014, (1, 0, 0), 16, 5), TH))
    e += turned([(lathe([(.001, -.052), (.0035, -.046), (.0095, -.022), (.0125, 0), (.0095, .022), (.0035, .046), (.001, .052)][::-1], 16), K('wood', 0xa8632c)), (lathe([(.0095, -.018), (.0145, -.012), (.0160, 0), (.0145, .012), (.0095, .018)][::-1], 16), K('rope', 0xb02a20))], 0, .25, 1.38, (.030, -.020, .044)); e.append((curl([(.070, -.012, .046), (.105, -.030, .050), (.120, -.020, .035), (.132, -.004, .022)], [.0014] * 4, 5), K('rope', 0xb02a20))); relic('loom', e, tex=1536)

def war_map(H=820, W=1160):
    img = canvas(H, W, 0xe9d3a0); f, g, n = fog(H, W, 5, 11, 6), fog(H, W, 26, 5, 4), fog(H, W, 7, 2, 5); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); land = f + .16 * np.cos(X / W * 5.2 + .4) - .20 * (Y / H - .5) - .02; k = .50; sea = land < k; lay(img, sea, 0x9db7a8, .72); d = np.clip((k - land) * 60, 0, 1)
    for i in range(1, 5): lay(img, (np.abs(land - k + i * .016) < .0011) & sea, 0x3f6a6c, .55)
    lay(img, np.abs(land - k) < .0030, 0x3a2414); lay(img, n * .55, 0xc89a58, .42); I, R, B = 0x3a2414, 0xa81c14, 0x1c3f8c
    for x, y in ((.60, .24), (.65, .20), (.70, .25), (.66, .29), (.745, .22), (.55, .29)): x, y = x * W, y * H; ink(img, [(x - 34, y + 26), (x, y - 26), (x + 34, y + 26)], 5, I, bend=False); [ink(img, [(x + 5 + j * 8, y - 14 + j * 12), (x + 8 + j * 6, y + 20)], 2.4, I, .8) for j in range(3)]
    ink(img, [(.70 * W, .30 * H), (.66 * W, .42 * H), (.71 * W, .54 * H), (.65 * W, .66 * H), (.68 * W, .82 * H)], 9, 0x4c7f96)
    for x, y in ((.22, .72), (.26, .76), (.19, .78), (.24, .82), (.30, .71)): x, y = x * W, y * H; lay(img, np.hypot(X - x, (Y - y) * 1.1) < 17, 0x6d8a4a); lay(img, np.abs(np.hypot(X - x, (Y - y) * 1.1) - 17) < 2, I); ink(img, [(x, y + 16), (x, y + 30)], 5, I)
    for x, y, c, a in ((.30, .34, B, .25), (.36, .44, B, .25), (.30, .54, B, .25), (.80, .42, R, -.3), (.82, .56, R, -.3), (.78, .68, R, -.3)):
        x, y = x * W, y * H; u, v = (X - x) * math.cos(a) + (Y - y) * math.sin(a), -(X - x) * math.sin(a) + (Y - y) * math.cos(a); b = (np.abs(u) < 44) & (np.abs(v) < 21); lay(img, b, c, .92); lay(img, b & (np.abs(((u + 44) % 14.6) - 7) > 6.2), 0xe9d3a0); lay(img, (np.maximum(np.abs(u) - 44, np.abs(v) - 21) > -3) & b, I)
    for pts, c in (([(.36, .33), (.48, .27), (.60, .36), (.725, .40)], B), ([(.42, .45), (.52, .50), (.63, .50), (.735, .545)], B), ([(.36, .56), (.46, .68), (.60, .74), (.705, .69)], B)):
        q = [(x * W, y * H) for x, y in pts]; ink(img, q, 13, c, .95); a = Vector((q[-1][0] - q[-2][0], q[-1][1] - q[-2][1], 0)).normalized(); e = Vector((*q[-1], 0)); [ink(img, [tuple((e + a * 12)[:2]), tuple((e - a * 30 + Vector((-a.y, a.x, 0)) * s * 24)[:2])], 12, c, .95) for s in (-1, 1)]
    x, y = .115 * W, .20 * H; [ink(img, [(x, y), (x + math.cos(j * math.pi / 4) * (62 if j % 2 == 0 else 34), y + math.sin(j * math.pi / 4) * (62 if j % 2 == 0 else 34))], 7, I, 1, .9) for j in range(8)]; lay(img, np.abs(np.hypot(X - x, Y - y) - 42) < 2, I); x, y = .885 * W, .53 * H; [ink(img, [(x - 26, y + s * 26), (x + 26, y - s * 26)], 10, R) for s in (-1, 1)]
    for x, y, L in ((.44, .13, 7), (.08, .92, 9), (.50, .90, 6)):                                # captions in a made-up scrawl
        for j in range(L): rng = random.Random(int(x * 99) + j); px_ = x * W + j * 26; ink(img, [(px_ + rng.uniform(-5, 5), y * H + rng.uniform(-14, 14)) for _ in range(3)], 4, I, .9, bend=False)
    m = np.zeros((H, W), np.float32); e = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)); m[(np.abs(e - 22) < 3) | (np.abs(e - 32) < 1.5)] = 1; lay(img, m, I); lay(img, np.clip((34 - e) / 34, 0, 1) * (.3 + g * .8), 0x7a4f24); r = np.hypot(X - .52 * W, Y - .64 * H); lay(img, (np.abs(r - 60 - g * 10) < 5), 0x7a3a22, .5); return img
def warplan():
    ox, oy = .222, .152; roll = lambda y: 0.0; e = []; tilt = .62; F = lambda p: Vector(p)
    def sheet(u, v):
        x, y = (u - .5) * 2 * ox, (v - .5) * 2 * oy; k = max(0, abs(x) - .178) / .044; return (x, y, .0035 * math.sin(x * 17 + y * 9) + .0025 * math.sin(y * 26) + .040 * k ** 2)
    pg = picture('battle', war_map(), (0, 0, 0), (ox, 0, 0), (0, oy, 0), 'paper'); e.append((grid_shell(sheet, 70, 44, .0032), pg)); wood = K('wood', 0x5a3018)
    for d in (-1, 1):
        cx = d * (ox + .004); e += [(tube([(cx, y, .052) for y in np.linspace(-.150, .150, 9)], [.0215 + .0006 * math.sin(i * 2) for i in range(9)], 20), K('paper', 0xd9bd84)), (tube([(cx, -.176, .052), (cx, .176, .052)], [.0088, .0088], 12), wood)]
        for s in (-1, 1): e += turned([(lathe([(.0088, 0), (.0150, .002), (.0165, .007), (.0120, .012), (.0095, .016), (.0140, .021), (.0160, .028), (.0130, .035), (.001, .039)][::-1], 20), AU)], 0 if s > 0 else math.pi, 0, 0, (cx, s * .166, .052)); e.append((tube([(cx + math.cos(a) * .0232, s * .1385 + a * .0002, .052 + math.sin(a) * .0232) for a in np.linspace(0, math.tau * 2, 60)], [.0016] * 60, 5), K('rope', 0xa8221c)))
    def soldier(x, y, col, k=1.0, a=0.0):                                                         # a bronze hoplite helmet on a round base stands for each company
        p = [(lathe([(.001, 0), (.0155, 0), (.0165, .002), (.0165, .005), (.0145, .0065), (.0085, .008), (.0060, .013), (.0070, .017), (.001, .018)][::-1], 24), col), (vessel([(.001, .0445), (.0052, .0435), (.0090, .0395), (.0104, .0335), (.0100, .0265), (.0108, .0200), (.0092, .0175), (.001, .0170)], BRZ, 24, 28)), (box((0, .0270, .0098), (.0024, .0110, .0030)), BRZ)]; p += [(ball((s * .0045, .0310, .0092), .0026, (1.3, .7, .7), 2), K('glaze', 0x060403)) for s in (-1, 1)]
        p += [(curl([(0, .0390, .0115), (0, .0470, .0070), (0, .0495, -.0020), (0, .0450, -.0100), (0, .0330, -.0140)], [.0026, .0042, .0046, .0042, .0022], 8, .55, 5), Tint(col, 'velvet'))]; return turned(p, math.pi / 2, 0, a, (x, y, .004), k)
    blue, red = K('paint', 0x2450b8), K('paint', 0xb81c14)
    for x, y, c, a in ((-.128, .070, blue, .3), (-.088, .034, blue, .2), (-.120, -.008, blue, .1), (.094, .048, red, -.3), (.122, .006, red, -.2), (.088, -.040, red, -.4)): e += soldier(x, y, c, 1.25, a)
    b = [(K('steel', 0xd4dae2))]; blade = lambda t: .0135 * (1 if t < .55 else math.sqrt(max(0, 1 - ((t - .55) / .45) ** 1.7))) + .0002; n = 22; vs, fs = [], []                                                         # the dagger that settled the argument
    for i in range(n + 1):
        t = i / n; w = blade(t); y = -t * .118; th = .0042 * (1 - .55 * t); vs += [V(-w, y, 0), V(-w * .35, y, th), V(0, y, th * .62), V(w * .35, y, th), V(w, y, 0), V(w * .35, y, -th), V(0, y, -th * .62), V(-w * .35, y, -th)]
    for i in range(n): fs += [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for j in range(8)]
    kn = [((vs, fs + [tuple(range(8))[::-1], tuple(range(n * 8, n * 8 + 8))]), b[0]), (curl([(-.036, -.007, 0), (-.020, .003, 0), (0, .005, 0), (.020, .003, 0), (.036, -.007, 0)], [.0056, .0066, .0082, .0066, .0056], 10, .9), AU), (lathe([(.0072, .006), (.0084, .020), (.0094, .038), (.0084, .056), (.0072, .062)][::-1], 16), K('leather', 0x4a2412)), (ball((0, .072, 0), .0125, (1, .95, .9), 3), AU), (ball((0, .072, .0105), .0058, (1, 1, .6), 2), K('gem', 0xd01c14))]; kn += [(ball((s * .037, -.008, 0), .0072, sub=3), AU) for s in (-1, 1)]; kn += [(tube([(math.cos(a) * (.0082 + .0010 * math.sin((a / 40) * 3)), .010 + a * .00118, math.sin(a) * (.0082 + .0010 * math.sin((a / 40) * 3))) for a in np.linspace(0, 42, 180)], [.0014] * 180, 5), AU)]
    e += turned(kn, 1.02, 0, -.30, (.030, -.026, .072), 1.12); m = Euler((-tilt, 0, 0), 'XYZ').to_matrix(); PICS['battle'] = [m @ q for q in PICS['battle']]; relic('warplan', turned(e, -tilt), tex=1536)

def build(part): {'feather': feather, 'eyes': eyes, 'aegis': aegis, 'loom': loom, 'warplan': warplan}[part]()
