# The signs of the gods. The same models are rendered as reel symbols (sprites.py) and baked as pillar emblems.
# Modelled about 1.1 units tall, facing +z.
import kit
from kit import *
from shapes import *
from bones import *

def lump(c, tris): return geo_of(thin(c.mesh(), tris))
def band(c, r, h, th, col, rx=None, n=30, bulge=.0):
    """a flat ring round an upright axis"""
    vs, fs = lathe([(r - .004, -h / 2), (r + th * .8, -h / 2), (r + th + bulge * .6, -h * .30), (r + th + bulge, 0), (r + th + bulge * .6, h * .30), (r + th * .8, h / 2), (r - .004, h / 2)], n); k = (rx or r) / r; return ([V(c[0] + T(v).x * k, c[1] + T(v).y, c[2] + T(v).z) for v in vs], fs), col

# ---------------- Hermes: winged boot ----------------
def boot():
    tan, dark, au = K('leather', 0xd08a2c), K('leather', 0x54290e), K('gold', 0xf2b63a); c = Clay((-.34, -.48, -.24), (.54, .56, .24), .0075); E, Pa, Sl = Clay.ell, Clay.path, Clay.slab
    c.add(Pa([(-.045, .43, 0), (-.058, .27, 0), (-.064, .09, 0), (-.054, -.07, 0), (-.045, -.20, 0)], [.150, .146, .120, .104, .112], 6), .03); c.add(E((-.080, -.285, 0), (.122, .125, .108)), .05)
    c.add(Pa([(-.02, -.185, 0), (.085, -.230, 0), (.20, -.288, 0), (.29, -.318, 0)], [.110, .104, .096, .090], 6, (1, 1, 1.12)), .05); c.add(E((.325, -.322, 0), (.125, .080, .100)), .04); c.cut(Sl((.1, -.50, 0), (.6, .125, .4), .01), .010); c.cut(Pa([(-.045, .62, 0), (-.052, .36, 0)], [.135, .120], 2), .010)
    for z in (-1, 1):
        for k in range(4): c.line([(-.155, -.045 - k * .034, z * .05), (-.085, -.070 - k * .038, z * .105), (.0, -.080 - k * .040, z * .115), (.062, -.075 - k * .040, z * .07)], .010, -.010 + k * .0014)
        c.line([(.185, -.185, 0), (.205, -.225, z * .075), (.232, -.300, z * .105), (.240, -.372, z * .108)], .0065, -.010); c.line([(-.215, -.25, 0), (-.16, -.215, z * .085), (-.085, -.20, z * .112), (.0, -.26, z * .118), (.03, -.372, z * .112)], .0065, -.010); c.line([(-.052, .42, z * .150), (-.060, .20, z * .135), (-.056, -.02, z * .108)], .006, -.007)
        c.push((.02, -.16, z * .06), (.05, .05, .05), .006)
    c.rough(.10, .0045, 3); p = [(lump(c, 12000), tan)]
    s = Clay((-.26, -.50, -.24), (.52, -.32, .24), .0075); s.add(Pa([(-.088, -.392, 0), (.03, -.392, 0), (.17, -.392, 0), (.30, -.390, 0), (.350, -.386, 0)], [.112, .098, .104, .106, .096], 6, (1, .34, 1)), .01).add(Sl((-.092, -.436, 0), (.096, .036, .092), .02), .008); p.append((lump(s, 3200), K('leather', 0x96602c))); p += stitches([(-.17, -.402, .128), (-.05, -.402, .112), (.12, -.402, .117), (.27, -.400, .122), (.38, -.394, .108), (.442, -.390, .050)], .034, .022, .0042, K('rope', 0xf0d8a0))
    p += [band((-.045, .425, 0), .152, .075, .017, au, bulge=.010), band((-.060, .235, 0), .141, .052, .012, dark), band((-.063, .070, 0), .117, .048, .012, dark), band((-.055, -.055, 0), .105, .040, .011, dark)]
    p += [(ball((-.045 + math.sin(a) * .176, .425, math.cos(a) * .176), .016, sub=2), K('gem', 0xd8341a)) for a in np.arange(-3, 4) * .42]
    for y, r, x, k in ((.235, .141, -.060, 1), (.070, .117, -.063, .92), (-.055, .105, -.055, .8)):
        a = .42; q = Vector((x + math.sin(a) * (r + .019), y, math.cos(a) * (r + .019))); u = Vector((math.cos(a), 0, -math.sin(a))); p.append((tube([q + u * math.cos(t) * .030 * k + Vector((0, math.sin(t) * .037 * k, 0)) for t in np.linspace(0, math.tau, 21)], [.0085 * k] * 21, 6), au)); p.append((tube([q - u * .026 * k, q + u * .036 * k + Vector((0, 0, .004))], [.0065 * k] * 2, 6), au))
    p += stitches([(.200, -.190, .045), (.222, -.235, .092), (.246, -.300, .114), (.252, -.365, .114)], .024, .015, .0032, K('rope', 0xf0d8a0)); rng = random.Random(2); p += wing((-.120, -.010, .112), -1, .52, K('feather', 0xf8f0dc), (7, 8, 8), (1.30, .05), rng=rng); p += turned(wing((-.120, .0, 0), -1, .47, K('feather', 0xdccba6), (7, 7, 6), (1.45, .30), rng=rng), 0, 0, 0, (.03, .02, -.115))
    p += turned([(facing([(.001, .030), (.030, .026), (.044, .014), (.050, 0), (.001, 0)], 18), au), (ball((0, 0, .026), .017, (1, 1, .6), 2), K('gem', 0xd8341a))], 0, 0, 0, (-.112, .008, .142)); return p

# ---------------- Dionysus: grapes ----------------
def grapes():
    rng = random.Random(3); p = []; wood = K('wood', 0x6e4522)
    for row, (n, y) in enumerate(((4, .150), (5, .055), (4, -.045), (4, -.140), (3, -.235), (2, -.325), (1, -.410))):
        for layer, z in ((0, .105), (1, .0)):
            m = n - layer * (1 if n > 2 else 0)
            for k in range(m):
                x = (k - (m - 1) / 2) * .138 + rng.uniform(-.012, .012); q = z * (1 - abs(x) * 1.4) + rng.uniform(-.015, .02); r = rng.uniform(.077, .088); col = K('fruit', rng.choice((0x8a2cc4, 0x7424b0, 0x9a3ad0, 0x6a1f98, 0x8230a8))); p.append((ball((x, y + rng.uniform(-.012, .012), q), r, (1, 1.07, 1), 3), col))
    p.append((curl([(.0, .16, .02), (.01, .28, .01), (.05, .38, .0), (.13, .455, -.01), (.20, .50, .0)], [.022, .024, .025, .030, .040], 8), wood)); p.append((ball((.205, .505, .0), .044, (.8, .9, 1), 2), wood))
    p.append((tube([(.09 + t * .30 + math.sin(t * 17) * .030, .36 - t * .16 + math.cos(t * 17) * .034, .07 + .02 * t) for t in np.linspace(0, 1, 40)], [.0105 * (1.15 - t) for t in np.linspace(0, 1, 40)], 6), K('leaf', 0x7a9a3a)))
    p += leaf((-.03, .29, .10), (-.36, .43, .13), .22, K('leaf', 0x5a9a2e), 5, curl_=.16, thick=.007, nu=14, nv=16, stalk=.1); p += leaf((.03, .27, .11), (.25, .26, .16), .15, K('leaf', 0x6fae38), 5, curl_=.18, thick=.007, nu=14, nv=16, stalk=.1); p += leaf((-.02, .33, .02), (-.10, .56, .0), .14, K('leaf', 0x4a842a), 5, curl_=.12, thick=.007, nu=14, nv=14, stalk=.1); return p

# ---------------- Athena: owl ----------------
def owl():
    rng = random.Random(5); cream, tan, br = K('feather', 0xf4e8ca), K('feather', 0xcaa870), K('feather', 0x8a6638); p = []; c = Clay((-.40, -.50, -.30), (.40, .44, .34), .010); E, Pa = Clay.ell, Clay.path
    c.add(E((0, -.12, .0), (.255, .315, .215)), .02).add(E((0, .205, .03), (.270, .195, .200)), .07); p.append((lump(c, 4000), tan))
    def on(x, y):                                                                                    # front surface of the body
        q = 1 - (x / .262) ** 2 - ((y + .12) / .322) ** 2; return .218 * math.sqrt(max(0, q))
    for row in range(7):
        y = .080 - row * .066; n = 7 if row % 2 else 6
        for k in range(n):
            x = (k - (n - 1) / 2) * .074 * (1 - row * .035); z = on(x, y); z2 = on(x * 1.02, y - .11); p += quill((x, y, z - .006), (x * 1.04, y - .115, z2 + .020), .046, rng.choice((cream, cream, K('feather', 0xe6d2a4))), bend=0, face=(x * 1.6, .25, .8), thick=.006, tip_=.45, nu=8, nv=6, shaft=False, cup=.35)
    for d in (-1, 1):
        for layer, (cnt, ln, zz, col) in enumerate(((5, .46, .0, br), (5, .33, .022, tan), (5, .20, .040, cream))):       # folded wings
            for i in range(cnt):
                t = i / (cnt - 1); a = (d * (.225 + .035 * t), .115 - .16 * t - layer * .01, .115 - .10 * t + zz); b = (d * (.120 + .090 * t + .03 * layer), a[1] - ln * (1 - .18 * t), .090 - .12 * t + zz * .5); p += quill(a, b, .058, mix(col, br, rng.random() * .35), bend=d * .05, face=(d * .75, .1, .65), thick=.008, tip_=.55, nu=12, nv=6, shaft=layer == 0)
        ex, ey, ez = d * .122, .205, .205
        for ring_, (r0, r1, w, cnt, col, z0, z1) in enumerate(((.060, .168, .027, 24, tan, .008, -.030), (.050, .128, .024, 20, cream, .024, .0))):                       # face discs
            for k in range(cnt):
                a = k / cnt * math.tau + ring_ * .13; s = 1.05 if math.sin(a) * 1 > .2 else 1; dx = math.cos(a)
                if dx * d < -.72: s = .80
                p += quill((ex + dx * r0, ey + math.sin(a) * r0, ez + z0), (ex + dx * r1 * s, ey + math.sin(a) * r1 * s * .96, ez + z1 - .035 * max(0, dx * d)), w, mix(col, br, .5 * (ring_ == 0) * rng.random()), bend=0, thick=.005, tip_=.6, nu=6, nv=4, shaft=False, cup=.1)
        p += [(ball((ex, ey, ez - .012), .066, (1, 1, .75), 4), K('eye', 0xffa614)), (ball((ex + d * -.004, ey, ez + .024), .036, (1, 1, .55), 3), K('glaze', 0x060403)), (ball((ex + .016, ey + .020, ez + .040), .0075, (1, 1, .5), 2), Tint((1, 1, .95), 'glow')), (hoopish((ex, ey, ez + .012), .063, .0085), K('horn', 0x2a1a0c))]
        for i in range(5): t = i / 4; p += quill((d * (.040 + .055 * t), .300 + .018 * t, .185 - .03 * t), (d * (.145 + .195 * t), .505 - .135 * t, .10 - .05 * t), .030, mix(br, tan, t * .6), bend=d * -.10, face=(0, .3, 1), thick=.006, nu=10, nv=4, shaft=False)
        for t in (-1, 0, 1): p.append((curl([(d * .098 + t * .034, -.405, .085), (d * .098 + t * .042, -.425, .160), (d * .098 + t * .042, -.480, .172)], [.021, .023, .012], 7), K('horn', 0xd8942a))); p.append((curl([(d * .098 + t * .042, -.468, .170), (d * .098 + t * .042, -.505, .165), (d * .098 + t * .040, -.525, .140)], [.012, .008, .001], 6), K('horn', 0x1c140e)))
    p.append((curl([(0, .235, .222), (0, .180, .285), (0, .110, .300), (0, .060, .272)], [.030, .037, .026, .002], 9, 1.0, 6), K('horn', 0xc8882c))); p.append((curl([(-.33, -.472, .115), (-.10, -.462, .125), (.12, -.470, .118), (.35, -.455, .110)], [.030, .034, .032, .026], 9), K('wood', 0x6a4424)))
    p += leaf((.27, -.45, .13), (.46, -.36, .16), .040, K('leaf', 0x7f9a4a), 0, thick=.006, nu=10, nv=6) + leaf((-.27, -.46, .13), (-.46, -.40, .16), .040, K('leaf', 0x8aa552), 0, thick=.006, nu=10, nv=6); return p
def hoopish(c, r, th): return tube([(c[0] + math.cos(k / 30 * math.tau) * r, c[1] + math.sin(k / 30 * math.tau) * r, c[2]) for k in range(31)], [th] * 31, 6)

# ---------------- Artemis: bow and arrow ----------------
def bow():
    lac, au, st, a = K('paint', 0x2c9c50), K('gold', 0xe8b03c), K('silver', 0xdfe8ea), math.radians(38); R_ = lambda x, y, z=0: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z); p = []
    lim = [(-.15, .535), (-.115, .475), (.02, .430), (.170, .315), (.200, .170), (.135, .055), (.120, 0), (.135, -.055), (.200, -.170), (.170, -.315), (.02, -.430), (-.115, -.475), (-.15, -.535)]; p.append((curl([R_(*q) for q in lim], [.012, .026, .040, .054, .050, .040, .036, .040, .050, .054, .040, .026, .012], 12, .62, 6), lac))
    for t in (.300, -.300, .195, -.195): x = np.interp(abs(t), [.17, .315], [.200, .176]); s = 1 if t > 0 else -1; p.append((tube([R_(x + .004, t - s * .016), R_(x - .002, t + s * .016)], [.060, .060], 12, .70), au))
    for s in (-1, 1): p += [(curl([R_(-.10, s * .468), R_(-.145, s * .525), R_(-.20, s * .520), R_(-.205, s * .475)], [.024, .021, .015, .003], 9, .8, 6), au), (ball(R_(-.122, s * .495, .012), .023, sub=2), K('gem', 0x1fae62))]
    p.append((tube([R_(.124, -.085), R_(.120, 0), R_(.124, .085)], [.050, .052, .050], 12, .85), K('leather', 0x5a3418))); p += [(tube([R_(.074, y, .044), R_(.170, y + .012, .044)], [.0055, .0055], 5), K('rope', 0xc8a868)) for y in np.linspace(-.075, .070, 9)]; p.append((tube([R_(-.128, .505), R_(-.318, 0), R_(-.128, -.505)], [.0075, .0085, .0075], 6), K('rope', 0xf2ead2)))
    z = .070; p.append((tube([R_(-.335, 0, z), R_(.40, 0, z)], [.0175, .0175], 10), K('wood', 0xc08a4a))); g = lambda u, v, w: R_(.385 + u, v, z + w); vs = [V(*g(*q)) for q in ((.205, 0, 0), (.030, .078, 0), (-.030, .030, 0), (-.030, -.030, 0), (.030, -.078, 0), (.0, 0, .036), (.0, 0, -.036))]; p.append(((vs, [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5), (1, 0, 6), (2, 1, 6), (3, 2, 6), (4, 3, 6), (0, 4, 6)]), st)); p.append((tube([R_(.33, 0, z), R_(.385, 0, z)], [.0245, .0265], 10), au))
    for s, f in ((1, (0, 0, 1)), (-1, (0, 0, 1))):
        for k in range(2): p += quill(R_(-.170 - k * .012, s * .010, z + .004 + k * .012), R_(-.395 - k * .010, s * (.098 - k * .020), z + k * .012), .046 - k * .008, K('feather', 0x3fc070 if k == 0 else 0xe8f6e6), bend=s * -.10, face=f, thick=.006, nu=12, nv=6, shaft=False)
    p.append((ball(R_(-.345, 0, z), .024, sub=2), au)); return p

# ---------------- Ares: helmet ----------------
def helmet():
    br, au, rng = K('bronze', 0xd08a34), K('gold', 0xeab044), random.Random(7); c = Clay((-.36, -.52, -.36), (.36, .46, .38), .0085); E, Pa = Clay.ell, Clay.path
    c.add(E((0, .115, .0), (.282, .300, .305)), .02); c.add(Clay.field((-.31, -.44, -.33), (.31, .14, .36), lambda x, y, z: np.maximum(np.hypot(x / (.268 + .030 * np.clip(-y - .2, 0, 1)), (z - .02 * np.clip(-y, 0, 1)) / (.292 + .07 * np.clip(-y, 0, .4))) * .27 - .27, np.maximum(y - .13, -.43 - y + .22 * np.clip(-z + .05, 0, 1) - .10 * np.clip(np.abs(x) / .27, 0, 1) * 0))), .05)
    c.cut(E((0, .02, -.01), (.238, .330, .248)), .01); c.cut(Clay.field((-.26, -.6, -.28), (.26, .02, .25), lambda x, y, z: np.maximum(np.hypot(x / .238, z / .25) * .24 - .24, y)), .01)
    for d in (-1, 1):
        c.cut(Clay.field((d * .15 - .15, -.13, .0), (d * .15 + .15, .12, .42), lambda x, y, z, d=d: np.maximum(np.hypot((x * d - .132) / 1.75, (y + .012 + (x * d - .132) * -.22) * 1.0) - .052, -z)), .008)
    c.cut(Clay.field((-.12, -.54, .0), (.12, .02, .44), lambda x, y, z: np.maximum(np.abs(x) - (.046 + .030 * np.clip((-.18 - y) / .28, 0, 1)), np.maximum(y + .03, -z))), .010)
    c.add(Pa([(0, .20, .296), (0, .06, .318), (0, -.06, .326), (0, -.185, .318)], [.024, .030, .030, .036], 6, (1, 1, .55)), .012)
    for d in (-1, 1):
        s = lambda pts: [c.snap((d * x, y, .05), (0, 0, 1), .4, .002) for x, y in pts]; c.line(s([(.030, .080), (.075, .098), (.140, .100), (.205, .078), (.245, .035)]), .013, .016); c.line(s([(.040, -.085), (.085, -.082), (.150, -.075), (.205, -.045), (.238, .0)]), .010, .012); c.line(s([(.062, -.12), (.070, -.24), (.088, -.40)]), .010, .012); c.line(s([(.012, .13), (.070, .155), (.150, .160), (.215, .135), (.262, .080)]), .007, -.008)
    c.rough(.11, .005, 5); p = [(lump(c, 16000), br)]; pts = lambda r, z: [(math.cos(t) * r, .115 + math.sin(t) * r * 1.03, z) for t in np.linspace(math.radians(-8), math.radians(188), 26)]
    p.append((tube(pts(.300, -.035), [.030] * 26, 8, 1.7), au)); p += [(ball(q, .0125, sub=2), au) for q in pts(.298, .020)[1:-1:2]]; roots, dirs = [], []
    for z in (-.075, -.048, -.020, .006):
        for t in np.linspace(math.radians(-8), math.radians(188), 46): t += rng.uniform(-.03, .03); roots.append((math.cos(t) * .312, .115 + math.sin(t) * .320, z)); dirs.append((math.cos(t), math.sin(t), rng.uniform(-.12, .12)))
    p += tuft(roots, dirs, .195, .0165, hexc(0xd41c10), rng, (0, -.02, 0), 5, .13); p += [(ball((d * .262, -.02, .11), .018, sub=2), au) for d in (-1, 1)]; return p

# ---------------- Poseidon: trident ----------------
def trident():
    st, au, dk = K('silver', 0x4d8cf0), K('gold', 0xe6b040), K('silver', 0x24509c); p = [(tube([(0, -.50, 0), (0, .12, 0)], [.042, .046], 14), st)]
    p.append((curl([(-.285, .345, 0), (-.292, .200, 0), (-.215, .090, 0), (-.095, .050, 0), (0, .046, 0), (.095, .050, 0), (.215, .090, 0), (.292, .200, 0), (.285, .345, 0)], [.036, .043, .050, .054, .058, .054, .050, .043, .036], 12, .9, 6), st)); p.append((tube([(0, .06, 0), (0, .36, 0)], [.050, .040], 12), st))
    for x, y, k in ((-.285, .335, .92), (0, .355, 1.08), (.285, .335, .92)):
        o = [(0, .255), (.062, .105), (.100, .020), (.040, .048), (.030, -.02), (-.030, -.02), (-.040, .048), (-.100, .020), (-.062, .105)]; n = len(o); vs = [V(x + a * k, y + b * k, 0) for a, b in o] + [V(x, y + .085 * k, .042), V(x, y + .085 * k, -.042)]; p.append(((vs, [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]), K('silver', 0xa8ccff))); p.append(band((x, y - .012, 0), .040, .038, .014, au, bulge=.006))
    p += [band((0, .0, 0), .046, .085, .020, au, bulge=.014), band((0, -.075, 0), .046, .026, .014, au), band((0, -.44, 0), .042, .030, .014, au), (ball((0, -.515, 0), .064, (1, 1.12, 1), 3), K('gem', 0x1a5ae0)), band((0, -.480, 0), .046, .032, .022, au, bulge=.008), (ball((0, .010, .060), .034, (1, 1.1, .6), 3), K('gem', 0x35c0ff))]
    p += [(tube([(math.cos(t * 26) * .046, -.40 + t * .29, math.sin(t * 26) * .046) for t in np.linspace(0, 1, 90)], [.0105] * 90, 6), K('rope', 0xd8c08a))]
    for d in (-1, 1): p.append((curl([(d * .035, .015, .02), (d * .13, -.045, .03), (d * .205, -.010, .03), (d * .19, .055, .03), (d * .140, .040, .03)], [.024, .022, .018, .012, .003], 9, .8, 6), au))
    return p

# ---------------- Zeus: thunderbolt ----------------
def bolt():
    o = [(.10, .555), (-.35, -.005), (-.075, .005), (-.215, -.555), (.375, .125), (.095, .115), (.345, .555)]; A, B, C = (.225, .500), (-.085, .060), (.110, .055); rng = random.Random(9)
    def gemmed(s, z0, dz, off=(0, 0)):
        q = [((x - .02) * s + .02 + off[0], y * s + off[1]) for x, y in o + [A, B, C]]; n = len(q); vs = [V(x, y, z0 + (dz if i >= 7 else 0)) for i, (x, y) in enumerate(q)] + [V(x, y, z0 - (dz if i >= 7 else 0)) for i, (x, y) in enumerate(q)]; f = [(0, 1, 8, 7), (1, 2, 8), (2, 9, 8), (2, 3, 9), (3, 4, 9), (4, 5, 9), (5, 8, 9), (5, 6, 7, 8), (6, 0, 7)]; return vs, f + [tuple(n + i for i in g[::-1]) for g in f]
    p = [(gemmed(1.0, 0, .125), K('bolt', 0xffcf1e)), (gemmed(1.13, -.10, .06), K('silver', 0x3a6ce0))]
    for path in ([(-.42, .37), (-.34, .29), (-.37, .22), (-.27, .15), (-.29, .10)], [(.44, -.14), (.36, -.10), (.34, -.19), (.24, -.17), (.22, -.24)], [(-.46, -.20), (-.37, -.21), (-.35, -.30), (-.25, -.29), (-.20, -.36)], [(.48, .33), (.41, .28), (.43, .20), (.36, .15)]):
        pts = [(x, y, .05) for x, y in path]; p.append((tube(pts, [.004] + [.0125] * (len(pts) - 2) + [.004], 5), Tint((.62, .86, 1.0), 'glow')))
    return p
@kind('bolt', round=.002)
def _(g):
    P = g.P; n = g.noise(P, 30, 5, .6, .6); c = g.mix(g.ramp(n, .40, .66), g.scale(g.tint, .82), g.lin(0xfff3a0)); c = g.mix(g.edge * .9, c, g.lin(0xfffbe0)); c = g.mix(g.cav * .35, c, g.lin(0xc06a08)); return c, .16 + n * .16, 0.0, (g.noise(P, 40, 3) - .5) * .0016

# ---------------- Hades: bident and skull ----------------
def fork():
    ir, te, au, gl = K('blackiron', 0x55605e), K('silver', 0x35c8b0), K('gold', 0xe0a83a), Tint((.10, 1.0, .80), 'glow'); p = [(tube([(0, -.50, 0), (0, -.02, 0)], [.040, .046], 14), ir)]
    p.append((curl([(-.225, .375, 0), (-.252, .215, 0), (-.180, .070, 0), (-.080, .010, 0), (0, .0, 0), (.080, .010, 0), (.180, .070, 0), (.252, .215, 0), (.225, .375, 0)], [.040, .050, .060, .066, .070, .066, .060, .050, .040], 12, .85, 6), te))
    for d in (-1, 1):
        k = 1.0; o = [(d * -.045, .290), (d * .055, .120), (d * .102, .010), (d * .040, .040), (d * .034, -.02), (d * -.034, -.02), (d * -.040, .040), (d * -.078, .030), (d * -.062, .120)]; n = len(o); x, y = d * .225, .345; vs = [V(x + a, y + b, 0) for a, b in o] + [V(x - d * .010, y + .085, .046), V(x - d * .010, y + .085, -.046)]; p.append(((vs, [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]), K('silver', 0x9af0de))); p.append(band((x, y - .012, 0), .044, .036, .014, au, bulge=.006))
        p.append((curl([(d * .235, .130, 0), (d * .330, .150, 0), (d * .390, .225, 0), (d * .385, .315, 0)], [.040, .034, .022, .002], 9, .8, 6), te)); p.append((curl([(d * .215, .335, .040), (d * .240, .215, .046), (d * .172, .080, .054), (d * .105, .030, .060)], [.004, .0095, .0095, .004], 6), gl))
    p += turned(skull(9000, True), -.10, 0, 0, (0, .035, .125), .315); p += [(ball((d * .0385, .026, .195), .0155, sub=2), gl) for d in (-1, 1)]
    p += [band((0, -.115, 0), .046, .070, .020, au, bulge=.012), band((0, -.43, 0), .040, .028, .014, au), (curl([(0, -.47, 0), (0, -.52, 0), (0, -.575, 0)], [.052, .046, .002], 10), te), band((0, -.465, 0), .046, .030, .020, au, bulge=.008)]
    p += chain([(-.045, -.150, .055), (-.105, -.235, .062), (-.02, -.305, .068), (.060, -.255, .062), (.045, -.170, .055)], .021, .0062, K('steel', 0x8a9290)); p += [(tube([(math.cos(t * 20) * .044, -.40 + t * .20, math.sin(t * 20) * .044) for t in np.linspace(0, 1, 60)], [.0100] * 60, 6), K('leather', 0x3a2418))]; return p

# ---------------- cursed things and sigils ----------------
def curse():
    """a cracked black heart-stone with an eye, throttled by briars"""
    rng = random.Random(11); p = [(blob((0, 0, 0), .285, 3, .10, 1.8, 4), K('stone', 0x2c3626))]; gl = Tint((.50, 1.0, .12), 'glow'); p += [(ball((0, .02, .215), .125, (1.25, .80, .55), 4), K('eye', 0xb8d04a)), (ball((0, .02, .2745), .030, (.42, 1.75, .30), 3), K('glaze', 0x040502)), (hoopish((0, .02, .262), .058, .0085), gl)]
    for s in (-1, 1): p.append((curl([(-.185, .02 + s * .010, .200), (-.085, .02 + s * .098, .262), (.0, .02 + s * .115, .272), (.085, .02 + s * .098, .262), (.185, .02 + s * .010, .200)], [.018, .034, .036, .034, .018], 9), K('stone', 0x394632)))
    for j, (tilt, off, k) in enumerate(((.5, 0, 1.0), (-.65, 1.4, 1.03), (1.35, 2.6, 1.0))):
        pts = []
        for i in range(41): a = i / 40 * math.tau * 1.02 + off; r = .318 * k + .022 * math.sin(a * 5 + j); v = Vector((math.cos(a) * r, math.sin(a) * r * .30, math.sin(a) * r)); v = Matrix.Rotation(tilt, 3, 'Z') @ v; pts.append(v)
        p.append((tube(pts, [.021 + .004 * math.sin(i * 1.9) for i in range(41)], 7), K('wood', 0x3c4a22)))
        for i in range(1, 40, 2): v = pts[i]; n = (v.normalized() + Vector((rng.uniform(-.5, .5), rng.uniform(-.5, .5), rng.uniform(-.3, .3)))).normalized(); p.append((curl([v, v + n * .045, v + n * .098 + Vector((0, .014, 0))], [.016, .010, .0008], 6), K('horn', 0x5a2a1a)))
    return p
def sigil():
    """a seal of the underworld: cut stone in a rayed gold ring"""
    au, p = K('gold', 0xeab84a), []; gem = [(0.001, .125), (.070, .118), (.128, .070), (.150, .0), (.120, -.05), (.001, -.07)]; vs, fs = lathe(gem, 4); p.append((([V(T(v).x, T(v).z * 1.22, T(v).y) for v in vs], [f[::-1] for f in fs]), K('gem', 0xffe27a)))
    p += [(tube([(math.cos(k / 48 * math.tau) * r, math.sin(k / 48 * math.tau) * r, z) for k in range(49)], [th] * 49, 8), au) for r, th, z in ((.215, .022, 0), (.345, .026, 0), (.280, .008, .010))]
    for k in range(24): a = k / 24 * math.tau; p.append((ball((math.cos(a) * .280, math.sin(a) * .280, .012), .0145, sub=2), au))
    for k in range(12): a = k / 12 * math.tau; L_ = .165 if k % 3 == 0 else .100; p.append((curl([(math.cos(a) * .355, math.sin(a) * .355, 0), (math.cos(a) * (.355 + L_ * .5), math.sin(a) * (.355 + L_ * .5), 0), (math.cos(a) * (.355 + L_), math.sin(a) * (.355 + L_), 0)], [.030, .024, .001], 6, .7), au))
    for k in range(4): a = (k + .5) / 4 * math.tau; p.append((curl([(math.cos(a) * .215, math.sin(a) * .215, .0), (math.cos(a) * .170, math.sin(a) * .185, .04), (math.cos(a) * .118, math.sin(a) * .140, .058)], [.020, .016, .010], 7), au))
    return p

ICONS = (boot, grapes, owl, bow, helmet, trident, bolt, fork, curse, sigil)
def emblem(i):
    k = .29 if i != 9 else .34; make('emblem%d' % i, turned(ICONS[i](), 0, 0, 0, (0, .0, 0), k), tex=1024 if i in (0, 1, 2, 4) else 512, fs=.30 / k, glow=1.8)
def build(part):
    if part == 'all':
        for i in range(10): emblem(i)
    else: emblem(int(part))
