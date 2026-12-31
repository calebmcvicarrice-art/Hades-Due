# The relics of January 2027 that belong to one symbol: a golden statue of each, something stuffed with it (baskets),
# something that makes a noise (repeats) and a load of goods for Hades (tributes). The other sixteen are in relics_more3.py.
from relics_more2 import *
from relics_ares import helm
from relics_hades import femur, aim
from relics_artemis import *
import symbols, room
from symbols import lump, hoopish, band

E, Pa, Sl = Clay.ell, Clay.path, Clay.slab
F = -.2165
AU, OLD, BRZ, AG, FE = K('gold', 0xecae38), K('oldgold', 0xc0903a), K('bronze', 0xc08038), K('silver', 0xdfe6ee), K('blackiron', 0x6c727c)
OAK, PINE, REED, ROPE = K('wood', 0x7a5230), K('wood', 0xa87a48), K('rope', 0xb98a4c), K('rope', 0xc8a468)
def hug_floor(parts): return [(([V(T(v).x, max(T(v).y, F), T(v).z) for v in vs], fs), c) for (vs, fs), c in parts]
def low(parts): return min(T(v).y for (vs, fs), c in parts for v in vs)
def on_floor(parts, y=F, sink=0.0): return turned(parts, 0, 0, 0, (0, y - low(parts) - sink, 0))
def scaled(parts, tris):
    """the same parts with about so many triangles in all"""
    out = []; n = sum(len(f) - 2 for (vs, fs), c in parts for f in fs); k = tris / n
    if k >= 1: return parts
    for g, c in parts: me, _ = mesh_from('s', [(g, c)]); m = sum(len(p.vertices) - 2 for p in me.polygons); out.append((geo_of(thin(me, max(24, int(m * k)))), c))
    return out
def ringed(prof, col, n=72): return lathe(prof, n), col

# ---------------- weaving: stakes standing up, reeds going in front and behind ----------------
def wicker(prof, rows, stakes, th, col, k=1.0, col2=None, seed=1, sag=0.0):
    """prof: (radius, height) from the foot up. k: how deep it is for its width"""
    rng = random.Random(seed); y0, y1 = prof[0][1], prof[-1][1]; R = lambda y: float(np.interp(y, [p[1] for p in prof], [p[0] for p in prof])); out = []; n = stakes * 4
    for j in range(rows):
        y = y0 + (y1 - y0) * (j + .5) / rows; r = R(y); pts = []
        for i in range(n + 1): a = i / n * math.tau; w = r + math.cos(a * stakes / 2 + j * math.pi) * th * 1.05; pts.append((math.sin(a) * w, y + sag * math.cos(a) ** 2 + rng.uniform(-.0004, .0004), math.cos(a) * w * k))
        out.append((tube(pts, [th * rng.uniform(.92, 1.06)] * (n + 1), 5), mul(col if j % 5 != 3 or not col2 else col2, rng.uniform(.86, 1.12))))
    for i in range(stakes): a = (i + .5) / stakes * math.tau * 1.0; out.append((tube([(math.sin(a) * R(y), y, math.cos(a) * R(y) * k) for y in np.linspace(y0, y1 + th, 8)], [th * .95] * 8, 5), mul(col, .82)))
    return out
def braid(r, y, th, col, k=1.0): return cord([(math.sin(a) * r, y, math.cos(a) * r * k) for a in np.linspace(0, math.tau, 40)], th, col, 3, 3, 6)
def lining(prof, col, k=1.0, floor=.004):
    """what you see between the reeds"""
    q = [(max(.001, r - .006), y) for r, y in prof]; vs, fs = lathe([(.001, prof[0][1] + floor)] + q + [(max(.001, q[-1][0] - .004), q[-1][1])] + [(max(.001, r - .004), y) for r, y in q[::-1]] + [(.001, prof[0][1] + floor + .004)], 40); return [(([V(T(v).x, T(v).y, T(v).z * k) for v in vs], fs), col)]
def straw(n, rng, spot, L_=(.03, .07), r=.0011, flat=.5):
    """loose stalks. spot(): a point and which way is out"""
    out = []
    for _ in range(n): p, up = spot(); d = Vector((rng.gauss(0, 1), rng.gauss(0, .35), rng.gauss(0, 1))).normalized(); d = (d + up * rng.uniform(.0, .5)).normalized(); h = rng.uniform(*L_) / 2; bend = Vector((rng.uniform(-1, 1), rng.uniform(-.2, .8), rng.uniform(-1, 1))) * h * .35; out.append((curl([p - d * h, p + bend * .7, p + d * h + bend * -.3], [r * .8, r, r * .6], 5, flat, 2), K('rope', rng.choice((0xe0bc68, 0xcfa850, 0xecd088, 0xb8923e)))))
    return out

# ---------------- eight golden statues, on marble ----------------
GILT = {'leather': 'gold', 'wood': 'oldgold', 'rope': 'gold', 'leaf': 'gold', 'feather': 'goldfeather', 'fruit': 'gold', 'gem': 'gold', 'horn': 'oldgold', 'paint': 'gold', 'silver': 'gold', 'bronze': 'oldgold', 'hair': 'goldfeather', 'bone': 'gold', 'blackiron': 'oldgold', 'steel': 'gold', 'bolt': 'gold', 'eye': 'oldgold', 'gold': 'gold'}
def gild(parts):
    out = []
    for g, c in parts:
        k = kind_of(c)
        if k == 'glow': continue
        if k == 'glaze': out.append((g, c)); continue
        l = clamp((c[0] * .35 + c[1] * .5 + c[2] * .15) * 1.15); out.append((g, Tint(mix(hexc(0xc98a22), hexc(0xffd768), l), GILT.get(k, 'gold'))))
    return out
def plinth(tone=0xf0ece4, r=.078, h=.056):
    y = F; e = [ringed([(.001, y), (r + .014, y), (r + .016, y + .004), (r + .016, y + .010), (r + .010, y + .015), (r + .003, y + .018), (r, y + .023), (r, y + h - .014), (r + .004, y + h - .010), (r + .009, y + h - .006), (r + .009, y + h - .002), (r + .005, y + h), (.001, y + h)], K('marble', tone), 56)]
    e += [around((0, y + .0170, 0), r + .0050, .0024, AU, 80), around((0, y + h - .0125, 0), r + .0022, .0020, AU, 80)]; pl = [(plate(rrect(-.030, -.008, .030, .008, .003, 4), .0090, -.0055), OLD)] + [rivet((x, 0, .0037), (0, 0, 1), .0018, AU) for x in (-.025, .025)]; e += turned(pl, 0, 0, 0, (0, y + .031, r - .0045)); return e, y + h
def statue(i, name):
    k = .30; p = gild(symbols.ICONS[i]())
    if i == 6: p = p[:2]                                                                             # the sparks stay behind
    tone = (0xf0ece4, 0xe6dcea, 0xf2ecdc, 0xdfe8dc, 0xe8d6cc, 0xdce4ec, 0xf0ead6, 0x3a3a44)[i]; e, y = plinth(tone); ry = (-.35, 0, 0, 0, -.35, 0, 0, 0)[i]; p = turned(p, 0, ry, 0, (0, 0, 0), k); lo, hi = size_of(p); mid = Vector(((lo[0] + hi[0]) / 2, 0, (lo[2] + hi[2]) / 2))
    rod = lambda a, b, r=.0042: [(tube([a, b], [r, r], 12), OLD), ringed([(.001, y - .001), (.013, y - .001), (.013, y + .003), (.008, y + .006), (.006, y + .010), (.001, y + .010)], OLD, 24)]
    if i == 1: p = turned(p, 0, 0, 0, (-.003, y + .020 - lo[1], 0)); p += rod((0, y, -.004), (0, y + .13, -.004))
    elif i == 2: p = turned(p, 0, 0, 0, (0, y - lo[1] - .006, -.004)); p += [(blob((x, y + .002, .012), .017, x * 99, .12, 2, 3, (1.3, .55, 1)), OLD) for x in (-.040, .0, .042)]
    elif i == 3: p = turned(p, 0, 0, 0, (-mid.x * .5, y + .026 - lo[1], 0)); q = min((T(v) for (vs, fs), c in p for v in vs if abs(T(v).x) < .012), key=lambda q: q.y); p += rod((0, y, 0), (0, q.y + .010, 0), .0050)
    elif i in (5, 7): p = turned(p, 0, 0, 0, (0, y - lo[1] - .012, 0)); p.append(ringed([(.001, y - .001), (.027, y - .001), (.028, y + .003), (.023, y + .007), (.0195, y + .018), (.0205, y + .022), (.0165, y + .023), (.001, y + .021)], OLD, 40))
    elif i == 6: tip = min((T(v) for (vs, fs), c in p for v in vs), key=lambda q: q.y); p = turned(p, 0, 0, 0, (-tip.x - .022, y - lo[1] - .022, .004)); p += [(blob((-.022 + math.sin(a) * .017, y + .001, .004 + math.cos(a) * .015), .0095, a * 9, .2, 2, 3, (1.1, .75, 1)), OLD) for a in np.arange(7) / 7 * math.tau]
    else: p = turned(p, 0, 0, 0, (-mid.x, y - lo[1] - .0015, -mid.z))
    stood(name, e + p, None, mid=(0, 0), tex=2048, fs=1.3)

# ---------------- baskets ----------------
def fruit():
    rng = random.Random(8); P_ = [(.078, F + .004), (.094, F + .030), (.106, F + .070), (.112, F + .100)]; c1 = K('rope', 0xb07c40); e = wicker(P_, 13, 22, .0036, c1, .86, K('rope', 0x7a4a24)); e += lining(P_, K('wood', 0x3a2412), .86); top = P_[-1][1]
    e += braid(.114, top + .003, .0062, K('rope', 0xc08c4c), .86) + braid(.082, F + .0065, .0052, c1, .86)
    H = [(-.113, top - .02, 0), (-.112, top + .06, 0), (-.078, top + .125, 0), (0, top + .152, 0), (.078, top + .125, 0), (.112, top + .06, 0), (.113, top - .02, 0)]; e += cord(H, .0070, K('rope', 0xb98448), 3, 9, 6); e += [(loop((s * .113, top - .004 + j * .006, 0), .0098, .0026, (s * .2, 1, 0), 22, 6), ROPE) for s in (-1, 1) for j in range(4)]
    PUR, GRN = (0x6a2496, 0x7c30ac, 0x5a1c84, 0x8a3cbc), (0x9ab84a, 0xb0c85a, 0x86a83c); y = top + .004
    e += bunch((-.045, y + .056, .052), .0165, rng, PUR, (1, 4, 6, 6, 5, 3, 1), (-.012, .030, -.02), 2); e += bunch((.062, y + .050, .044), .0150, rng, GRN, (1, 4, 6, 5, 4, 2), (.012, .028, -.02), 2); e += bunch((.022, y + .068, -.044), .0165, rng, PUR, (1, 4, 6, 6, 4), (.0, .032, -.01), 2)
    dome = lambda x, z: y - .018 + .050 * max(0, 1 - (x / .115) ** 2 - (z / .098) ** 2)
    for i in range(46):                                                                              # the heap they lie on
        a, r = i * 2.4, math.sqrt((i + .4) / 46); x, z = math.sin(a) * .100 * r, math.cos(a) * .084 * r; e.append((ball((x, dome(x, z), z), rng.uniform(.0140, .0165), (1, 1.05, 1), 2), K('fruit', rng.choice(PUR + PUR + GRN))))
    fig = Clay((-.030, -.030, -.030), (.030, .046, .030), .0013); fig.add(E((0, 0, 0), (.0215, .0205, .0215)), .002).add(Pa([(0, .008, 0), (.001, .024, 0), (.002, .036, 0)], [.0150, .0072, .0036], 5), .009); [fig.crease([(math.sin(a) * r, h, math.cos(a) * r) for r, h in ((.006, .024), (.017, .010), (.0215, -.002), (.012, -.018))], .0022, .0009, .2, 5) for a in np.arange(9) / 9 * math.tau]; fig = lump(fig, 2200)
    for x, z, rx, rz, h, col in ((.004, .066, .9, .3, .016, 0x4a2450), (-.006, .024, -.5, .8, .028, 0x5c2c58), (.044, -.004, .3, -1.0, .026, 0x3e1e48), (-.074, -.006, .2, 1.2, .010, 0x54284e), (-.040, -.040, -.6, .5, .024, 0x4a2450)): e += turned([(fig, K('fruit', col))], rx, 0, rz, (x, dome(x, z) + h, z))
    for a, b, w in (((-.10, y + .012, .040), (-.150, y - .012, .078), .030), ((.012, y + .036, .066), (.030, y - .016, .108), .028), ((.100, y + .016, .020), (.146, y + .004, .052), .028), ((.0, y + .070, -.01), (-.052, y + .098, .012), .026)): e += vine_like(a, b, w, rng)
    stood('fruit', e, None, mid=(0, 0), tex=2048, fs=1.5)
def vine_like(a, b, w, rng): return leaf(a, b, w, K('leaf', rng.choice((0x4c8a30, 0x5c9a38, 0x3c7628))), 5, (0, .5, .85), .16, .0014, 10, 14, 0, .46, .14)

def owlet(rng, k=1.0, wink=False, open_=False):
    """a ball of down with a face, about .09 tall, feet at 0"""
    p = []; c = Clay((-.05, -.004, -.046), (.05, .104, .05), .0016); c.add(E((0, .034, 0), (.034, .035, .032)), .002).add(E((0, .070, .004), (.032, .028, .029)), .010); c.rough(.012, .0022, rng.randrange(99), 3); down = (0xe8dcc4, 0xd8c8a8, 0xf4ecdc, 0xc4b08c); p.append((lump(c, 1800), K('feather', 0xd8c8a8)))
    for i in range(120):
        t = (i + .5) / 120; h = 1 - 2 * t; a = i * 2.39996; d = Vector((math.sqrt(1 - h * h) * math.sin(a), h, math.sqrt(1 - h * h) * math.cos(a))); s = Vector(c.snap(tuple(Vector((0, .050, 0)) + d * .02), tuple(d), .06))
        if s.y < .006 or (s.z > .018 and abs(s.x) < .029 and .052 < s.y < .092): continue
        f = (d * .10 + Vector((0, -1, 0)) + Vector((rng.gauss(0, .22), rng.gauss(0, .12), rng.gauss(0, .22)))); f = (f - d * (f.dot(d) - .16)).normalized(); L_ = rng.uniform(.011, .016); p += quill(s - d * .0014 - f * .003, s + f * L_ + d * .0012, .0048, K('feather', rng.choice(down)), bend=rng.uniform(-.15, .15), face=tuple(d), thick=.0008, tip_=.5, nu=5, nv=3, shaft=False, cup=.3)
    for d in (-1, 1):
        ex, ey = d * .0135, .0725
        for i in range(16): a = i / 16 * math.tau; r1 = .0155 * (.82 if math.cos(a) * d < -.6 else 1); z = .0285; p += quill((ex + math.cos(a) * .006, ey + math.sin(a) * .006, z + .0022), (ex + math.cos(a) * r1, ey + math.sin(a) * r1, z - .0045), .0032, K('feather', 0xf8f0e0 if i % 2 else 0xeadcc0), bend=0, thick=.0007, tip_=.6, nu=4, nv=3, shaft=False, cup=.1)
        if wink and d > 0: p.append((curl([(ex - .006, ey + .001, .0315), (ex, ey - .0022, .0335), (ex + .006, ey + .001, .0315)], [.0008, .0013, .0008], 6), K('horn', 0x2a1a10)))
        else: p += [(ball((ex, ey, .0265), .0072, (1, 1, .8), 3), K('eye', 0xffb01c)), (ball((ex - d * .0008, ey, .0310), .0044, (1, 1, .52), 2), K('glaze', 0x060403)), (ball((ex + .0016, ey + .0020, .0332), .0010, sub=1), K('nacre', 0xffffff)), (hoopish((ex, ey, .0300), .0068, .0009), K('horn', 0x33241a))]
    if open_: p += [(curl([(0, .0690, .0300), (0, .0675, .0385), (0, .0635, .0400)], [.0046, .0034, .0004], 7), K('horn', 0xd89a3c)), (curl([(0, .0600, .0300), (0, .0570, .0360), (0, .0565, .0378)], [.0040, .0028, .0004], 7), K('horn', 0xd89a3c)), (ball((0, .0635, .0290), .0042, (1, .9, 1), 2), K('flesh', 0xb03038))]
    else: p.append((curl([(0, .0690, .0300), (0, .0645, .0365), (0, .0575, .0365), (0, .0540, .0330)], [.0042, .0044, .0028, .0003], 7), K('horn', 0xd89a3c)))
    return turned(p, 0, 0, 0, (0, 0, 0), k)
def nest():
    rng = random.Random(12); e = []; y0 = F + .058; TW = (0x6a4a2c, 0x8a6a42, 0x54381e, 0xa08258, 0x7a5a38)
    c = Clay((-.13, F - .006, -.11), (.13, y0 + .02, .11), .0026); c.add(Pa([(0, F - .01, 0), (0, F + .02, 0), (0, y0, 0)], [.070, .060, .066], 6), .004)          # an old stump
    for a in (.3, 1.5, 2.6, 3.7, 4.9): o = Vector((math.sin(a), 0, math.cos(a))); c.add(Pa([tuple(o * .040 + Vector((0, F + .034, 0))), tuple(o * .076 + Vector((0, F + .012, 0))), tuple(o * .108 + Vector((0, F - .002, 0)))], [.030, .020, .009], 5), .014)
    for i in range(24): a = i / 24 * math.tau + rng.uniform(-.08, .08); c.crease([(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((.070, y0), (.062, F + .034), (.074, F + .010))], .0034, .0050, .5, 5, .003)
    c.rough(.02, .0022, 4, 4); c.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .002); e.append((lump(c, 9000), K('wood', 0x6a5038)))
    e.append((lathe([(.001, y0 + .008), (.050, y0 + .010), (.078, y0 + .026), (.090, y0 + .042), (.098, y0 + .030), (.086, y0 + .004), (.060, y0 - .006), (.001, y0 - .006)], 40), K('wood', 0x3a2816)))
    for i in range(230):                                                                             # twigs, laid round and round
        t = i / 230; y = y0 - .004 + .052 * t; r = .066 + .034 * math.sin(min(1, t * 1.15) * math.pi / 2) + rng.uniform(-.006, .006) - (.012 if t > .85 else 0); a0 = rng.uniform(0, math.tau); arc = rng.uniform(.5, 1.25); tilt = rng.uniform(-.007, .007); out = rng.uniform(-.004, .012); q = []
        for u in np.linspace(0, 1, 6): a = a0 + arc * u; rr = r + out * (2 * u - 1) ** 2 + rng.uniform(-.0012, .0012); q.append((math.sin(a) * rr, y + tilt * (2 * u - 1) + rng.uniform(-.001, .001), math.cos(a) * rr * .96))
        w = rng.uniform(.0013, .0027); e.append((curl(q, [w * .7, w, w, w * .9, w * .8, w * .5], 5, 1, 1), K('wood', rng.choice(TW))))
    e += straw(60, rng, lambda: ((lambda a, r: (Vector((math.sin(a) * r, y0 + .018 + .020 * (r / .08) ** 2, math.cos(a) * r)), Vector((0, 1, 0))))(rng.uniform(0, 6.28), rng.uniform(.02, .080))), (.02, .045), .0010)
    for x, z, ry, k, w, o in ((-.040, .006, .35, 1.12, False, False), (.040, .000, -.35, 1.05, False, True), (.002, -.036, .0, 1.32, True, False)): e += turned(owlet(rng, k, w, o), .06, ry, -x * .8, (x, y0 + .014, z))
    for a, b, s in (((.098, y0 + .02, .030), (.150, y0 + .052, .050), 5), ((-.090, y0 + .03, .040), (-.136, y0 + .010, .078), 4)):
        a, b = Vector(a), Vector(b); e.append((curl([a, a.lerp(b, .5) + Vector((0, .006, 0)), b], [.0028, .0022, .0010], 6), K('wood', 0x7a6a44)))
        for i in range(s): t = (i + .6) / s; q = a.lerp(b, t); d = (b - a).normalized(); sd = 1 if i % 2 else -1; e += leaf(q, q + d * .022 + Vector((0, sd * .020, .010)), .0062, K('leaf', rng.choice((0x8aa060, 0x74904c))), 0, (0, .3, 1), .1, .0010, 10, 6)
    e += quill((-.030, F + .008, .100), (.036, F + .016, .108), .0100, K('feather', 0xcbb48c), .10, (0, .6, .8), .04, .0010, nu=18, nv=8); stood('nest', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.6)

def small_bow(h, col, grip, trim=AU, s=1):
    """a recurved bow standing up, belly to the right"""
    q = [(-.15, .535), (-.115, .475), (.02, .430), (.150, .315), (.176, .170), (.125, .055), (.112, 0), (.125, -.055), (.176, -.170), (.150, -.315), (.02, -.430), (-.115, -.475), (-.15, -.535)]; k = h / 1.07; r = [.010, .020, .030, .040, .038, .033, .031, .033, .038, .040, .030, .020, .010]
    p = [(curl([(x * k * s, y * k, 0) for x, y in q], [a * k for a in r], 9, .62, 3), col), (tube([(s * (x * k), y * k, 0) for x, y in ((.117, -.085), (.112, 0), (.117, .085))], [.040 * k] * 3, 8, .85), grip), (tube([(s * -.128 * k, .505 * k, 0), (s * -.128 * k, -.505 * k, 0)], [.0060 * k + .0004] * 2, 5), K('rope', 0xf0e6cc))]
    p += [(tube([(s * x * k, (y - .016) * k, 0), (s * (x - .004) * k, (y + .016) * k, 0)], [.047 * k] * 2, 8, .72), trim) for x, y in ((.153, .285), (.153, -.300))]; p += [(ball((s * -.150 * k, y * k, 0), .017 * k, sub=1), trim) for y in (.535, -.535)]; return p
def arrow(a, b, col=0xc83a2a, tip=False):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); p = [(tube([a, b], [.0021, .0021], 6), K('wood', 0xc09458))]; s = d.cross(Vector((0, 0, 1))).normalized()
    for i in range(3): t = i / 3 * math.tau + .5; w = s * math.cos(t) + d.cross(s) * math.sin(t); q = b - d * .044; p += quill(q + w * .0018, q + w * .0085 + d * .040, .0052, K('feather', col), .0, tuple(d.cross(w)), 0, .0006, nu=6, nv=4, shaft=False)
    p.append((ball(b, .0027, sub=1), K('horn', 0xe0c890))); return p
def bowrack():
    rng = random.Random(3); W, D = .125, .062; e = []; plank = lambda c, s, rz=0, ry=0, rx=0, col=OAK, sd=1: (lump((lambda q: q.rough(.03, .0009, sd, 3))(Clay(tuple(-x / 2 - .006 for x in s), tuple(x / 2 + .006 for x in s), max(.0014, min(s) / 7)).add(Sl((0, 0, 0), tuple(x / 2 for x in s), min(s) * .16), .001)), 700), col)
    def pl(c, s, rz=0, ry=0, rx=0, col=OAK, sd=1): return turned([plank(c, s, col=col, sd=sd)], rx, ry, rz, c)
    for s in (-1, 1):
        e += pl((s * W, F + .010, 0), (.020, .020, 2 * D + .030), sd=1 + s); e += pl((s * W, F + .165, -.020), (.017, .300, .017), sd=4 + s); e += pl((s * W, F + .075, .026), (.013, .150, .013), 0, 0, -.42, PINE, 7); e.append((lathe([(.001, F + .330), (.0065, F + .328), (.0115, F + .320), (.0085, F + .313), (.0110, F + .309), (.001, F + .309)][::-1], 20, c=(s * W, 0, -.020)), BRZ))
    e += pl((0, F + .285, -.020), (2 * W - .004, .020, .013), sd=11) + pl((0, F + .028, D - .012), (2 * W - .010, .036, .009), sd=12) + pl((0, F + .028, -D + .012), (2 * W - .010, .036, .009), sd=13) + pl((0, F + .016, 0), (2 * W - .010, .008, 2 * D - .02), sd=14, col=PINE)
    for x in np.linspace(-.096, .096, 6): e.append((curl([(x, F + .288, -.012), (x, F + .287, .006), (x, F + .296, .012)], [.0034, .0032, .0024], 7), BRZ))                      # pegs
    e += [rivet((s * x, F + .028, D - .0075), (0, 0, 1), .0036, BRZ) for s in (-1, 1) for x in (.108, .06)] + [rivet((s * W, y, -.0110), (0, 0, 1), .0034, BRZ) for s in (-1, 1) for y in (F + .285, F + .240)]
    BOWS = ((-.092, .286, 0x2c8c4a, 0x5a3418, 1, .05), (-.050, .300, 0x7a3a1c, 0xd8c090, 1, -.03), (-.004, .310, 0xb08a4c, 0x3a5a2c, 1, .03), (.040, .296, 0x2a5a78, 0xc8a878, 1, -.05), (.084, .286, 0x8a2a24, 0x4a2c18, 1, .04))
    for i, (x, h, c1, c2, s, rz) in enumerate(BOWS): e += turned(small_bow(h, K('paint', c1), K('leather', c2), AU if i % 2 == 0 else AG, s), -.10, .62, rz, (x - .006, F + .021 + h * .502, .012 + .004 * (i % 2)))
    for i in range(9): x = .098 + rng.uniform(-.012, .012); z = .034 + rng.uniform(-.010, .010); e += arrow((x, F + .024, z), (x + rng.uniform(-.018, .024), F + rng.uniform(.176, .208), z + rng.uniform(-.004, .022)), (0xc83a2a, 0xf0e4cc, 0x3a8a4a)[i % 3])
    e.append((lathe([(.001, F + .022), (.024, F + .022), (.027, F + .060), (.029, F + .100), (.026, F + .1005), (.023, F + .060), (.020, F + .028), (.001, F + .028)], 32, c=(.100, 0, .036)), K('leather', 0x6a3a1c))); e += [around((.100, F + y, .036), r, .0028, BRZ, 40) for y, r in ((.026, .0245), (.097, .0285))]
    stood('bowrack', e, None, mid=(0, 0), tex=2048, fs=1.5)

def planks(W, D, y0, y1, rng, col=OAK, n=3, th=.0085):
    """the four sides of a crate, board by board"""
    e = []; h = (y1 - y0) / n
    for j in range(n):
        for s in (-1, 1):
            for (cx, cz, sx, sz) in ((0, s * D, 2 * W, th), (s * W, 0, th, 2 * D - th)):
                hh = h - .0016; c = Clay((-sx / 2 - .004, -hh / 2 - .004, -sz / 2 - .004), (sx / 2 + .004, hh / 2 + .004, sz / 2 + .004), .0017); c.add(Sl((0, 0, 0), (sx / 2, hh / 2, sz / 2), .0016), .001); c.rough(.035, .0010, rng.randrange(99), 3); e += turned([(lump(c, 900), mul(col, rng.uniform(.82, 1.14)))], rng.uniform(-.008, .008) if sz < .02 else 0, 0, rng.uniform(-.006, .006) if sx > .02 else 0, (cx, y0 + h * (j + .5), cz))
    return e
def armour():
    rng = random.Random(21); W, D, H = .118, .086, .092; e = planks(W, D, F + .006, F + H, rng, K('wood', 0x8a6038), 3); e.append((box((0, F + .008, 0), (2 * W, .008, 2 * D)), OAK))
    for sx in (-1, 1):
        for sz in (-1, 1): e += [(strap([(sx * (W + .0052), F + .003, sz * (D - .013)), (sx * (W + .0052), F + H + .002, sz * (D - .013))], (0, 0, .024), .0032, 3, .2), FE), (strap([(sx * (W - .013), F + .003, sz * (D + .0052)), (sx * (W - .013), F + H + .002, sz * (D + .0052))], (.024, 0, 0), .0032, 3, .2), FE)]; e += [rivet((sx * (W - .013), F + y, sz * (D + .0070)), (0, 0, sz), .0032, BRZ) for y in (.016, .048, .080)] + [rivet((sx * (W + .0070), F + y, sz * (D - .013)), (sx, 0, 0), .0032, BRZ) for y in (.016, .080)]
        e += cord([(sx * (W + .005), F + .060, -.034), (sx * (W + .020), F + .044, -.024), (sx * (W + .026), F + .036, 0), (sx * (W + .020), F + .044, .024), (sx * (W + .005), F + .060, .034)], .0052, ROPE, 3, 8, 6); e += [(ball((sx * (W + .007), F + .060, z), .0085, sub=2), ROPE) for z in (-.034, .034)]
    pl = [(cut_plate(rrect(-.026, -.022, .026, .022, .004), [], 0, .0034, .0008), BRZ)]; sp = [(0, .016), (.007, .004), (.004, .004), (.004, -.014), (-.004, -.014), (-.004, .004), (-.007, .004)]; pl += turned([(plate([(x, y) for x, y in sp][::-1], .0014, .0034), K('blackiron', 0x3a3a40))], 0, 0, .6) + turned([(plate([(x, y) for x, y in sp][::-1], .0014, .0036), K('blackiron', 0x3a3a40))], 0, 0, -.6); e += turned(pl, 0, 0, 0, (0, F + .050, D + .0045))
    dome = lambda x, z: F + H - .020 + .030 * max(0, 1 - (x / W) ** 2 - (z / D) ** 2); e.append((grid_shell(lambda u, v: Vector(((v - .5) * 2 * (W - .006), dome((v - .5) * 2 * W, (u - .5) * 2 * D) - .008, (u - .5) * 2 * (D - .006))), 10, 14, .003), K('rope', 0xa07c34)))
    def spot(): x, z = rng.uniform(-.96, .96) * W, rng.uniform(-.96, .96) * D; return Vector((x, dome(x, z) + rng.uniform(-.004, .006), z)), Vector((0, 1, 0))
    e += straw(190, rng, spot, (.030, .075)); e += straw(26, rng, lambda: (Vector((rng.uniform(-1, 1) * W, F + H + .002, rng.choice((-1, 1)) * (D + .003))), Vector((0, -1, .6))), (.022, .05))
    H1 = lambda brz, trim, hair, sd: scaled(helm(K('bronze', brz), K('gold', trim), hair, sd, True, 7000, .85), 15000)
    for brz, trim, hair, sd, k, rx, ry, rz, p in ((0xc8873a, 0xe8b040, hexc(0xb01c18), 7, .150, -.10, .30, .06, (-.056, F + H + .058, .022)), (0xa86a30, 0xd8a038, hexc(0x24408c), 9, .146, -.14, -.42, -.08, (.056, F + H + .054, .018)), (0xd8a050, 0xf0c050, hexc(0xe8dcc4), 5, .152, -.08, -.04, .02, (.002, F + H + .082, -.042))): e += turned(H1(brz, trim, hair, sd), rx, ry, rz, p, k)
    for x, z, ry in ((-.070, D + .030, .4), (.030, D + .034, -.3)): e += straw(7, rng, lambda: (Vector((x + rng.uniform(-.02, .02), F + .002, z + rng.uniform(-.01, .01))), Vector((0, 0, 0))), (.03, .05))
    stood('armour', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.5)

def small_trident(k, col=K('silver', 0x6f9cd8), sh=K('wood', 0x6a4a2c)):
    p = [(tube([(0, -.62, 0), (0, .05, 0)], [.026, .029], 8), sh), (curl([(-.21, .27, 0), (-.215, .15, 0), (-.15, .07, 0), (0, .045, 0), (.15, .07, 0), (.215, .15, 0), (.21, .27, 0)], [.024, .029, .034, .040, .034, .029, .024], 8, .85, 4), col), (tube([(0, .03, 0), (0, .30, 0)], [.036, .026], 8), col), band((0, .010, 0), .036, .060, .016, OLD, bulge=.010), band((0, -.090, 0), .029, .022, .010, OLD)]
    for x, y in ((-.21, .26), (0, .29), (.21, .26)): o = [(0, .20), (.045, .085), (.072, .015), (.028, .035), (.020, -.02), (-.020, -.02), (-.028, .035), (-.072, .015), (-.045, .085)]; n = 9; vs = [V(x + a, y + b, 0) for a, b in o] + [V(x, y + .07, .030), V(x, y + .07, -.030)]; p.append(((vs, [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]), K('silver', 0xc0dcff)))
    return turned(p, 0, 0, 0, (0, 0, 0), k)
def fish(L_, col=0x7fa8b8, belly=0xe8e4d8, seed=1):
    """a fish lying along x, nose to the right"""
    c = Clay((-L_ * .62, -L_ * .28, -L_ * .14), (L_ * .56, L_ * .28, L_ * .14), L_ / 74); c.add(Pa([(-L_ * .36, 0, 0), (-L_ * .16, 0, 0), (L_ * .12, .0, 0), (L_ * .34, 0, 0), (L_ * .47, -L_ * .01, 0)], [L_ * .034, L_ * .098, L_ * .140, L_ * .108, L_ * .034], 6, (1, 1, .55)), .002)
    c.crease([(L_ * .27, L_ * .10, L_ * .05), (L_ * .22, 0, L_ * .07), (L_ * .27, -L_ * .10, L_ * .05)], L_ * .010, L_ * .014, .5, 5); c.crease([(L_ * .27, L_ * .10, -L_ * .05), (L_ * .22, 0, -L_ * .07), (L_ * .27, -L_ * .10, -L_ * .05)], L_ * .010, L_ * .014, .5, 5); c.crease([(L_ * .47, -L_ * .018, L_ * .01), (L_ * .40, -L_ * .035, L_ * .04)], L_ * .008, L_ * .012, .2, 5); p = [(lump(c, 3600), K('nacre', col))]
    fin = lambda a, b, w, n=1.0: quill(a, b, w, K('leaf', mix(hexc(col), hexc(0x304858), .45)), 0, (0, 0, 1), 0, L_ * .008, .75, 10, 6, False, .1)
    for s in (-1, 1): p += fin((-L_ * .34, 0, 0), (-L_ * .55, s * L_ * .17, 0), L_ * .055)
    p += fin((L_ * .10, L_ * .11, 0), (-L_ * .10, L_ * .20, 0), L_ * .060) + fin((-L_ * .02, -L_ * .11, 0), (-L_ * .14, -L_ * .17, 0), L_ * .036)
    for s in (-1, 1): p += [(ball((L_ * .345, L_ * .030, s * L_ * .050), L_ * .026, (1, 1, .6), 2), K('eye', 0xe8d060)), (ball((L_ * .348, L_ * .030, s * L_ * .062), L_ * .014, (1, 1, .5), 2), INK)]; p += quill((L_ * .20, -L_ * .02, s * L_ * .075), (L_ * .06, -L_ * .06, s * L_ * .098), L_ * .030, K('leaf', mix(hexc(col), hexc(0x304858), .45)), 0, (0, 0, s), 0, L_ * .006, .7, 8, 5, False, .1)
    return p
def creel():
    rng = random.Random(33); k = .70; P_ = [(.086, F + .004), (.100, F + .030), (.104, F + .066), (.096, F + .106), (.078, F + .140)]; c1 = K('rope', 0xa87c44); e = wicker(P_, 17, 24, .0034, c1, k, K('rope', 0x5f7a5a)); e += lining(P_, K('wood', 0x30200f), k); top = P_[-1][1]; e += braid(.080, top + .002, .0054, K('rope', 0xbc9050), k) + braid(.090, F + .006, .0050, c1, k); LE = K('leather', 0x6a3a1c)
    lid = [((lambda q: ([V(T(v).x, T(v).y, T(v).z * k) for v in q[0]], q[1]))(lathe([(.001, .010), (.030, .0095), (.060, .007), (.083, .001), (.083, -.003), (.001, -.001)], 44)), K('wood', 0x4a3018))]
    for j in range(9): r = .012 + j * .0088; lid.append((tube([(math.sin(a) * r, .0105 - (r / .085) ** 2 * .009 + .0016 * math.cos(a * (6 + 2 * j) + j * math.pi), math.cos(a) * r * k) for a in np.linspace(0, math.tau, 49 + 6 * j)], [.0040] * (49 + 6 * j), 5), mul(c1, rng.uniform(.88, 1.12))))
    lid += braid(.0845, .000, .0048, K('rope', 0xbc9050), k); lid = turned(lid, 0, 0, 0, (0, 0, .0845 * k)); e += turned(lid, -1.02, 0, 0, (0, top + .010, -.0845 * k + .006))                       # hinged at the back, wide open
    for x in (-.034, .034): e += [(strap([(x, top - .030, -.0845 * k - .004), (x, top + .004, -.0845 * k - .006), (x, top + .040, -.0845 * k + .002)], (.012, 0, 0), .0030, 5, .3), LE)]
    s_ = [(-.099, F + .100, .010), (-.116, F + .150, .040), (-.080, F + .086, .092), (0, F + .056, .1005), (.080, F + .072, .090), (.110, F + .110, .030), (.0985, F + .104, .004)]; e.append((strap([(-.1005, F + .100, .0), (-.114, F + .070, .040), (-.080, F + .040, .076), (0, F + .026, .0880), (.080, F + .040, .076), (.114, F + .070, .040), (.1005, F + .100, .0)], (0, .014, 0), .0034, 8, .3), LE)); e += buckle((0, F + .026, .0905), .020, .020, .0024, BRZ)
    for x, z, ry, rz, h, kk in ((-.030, -.006, .35, .20, .115, .205), (.026, .010, -.25, -.16, .125, .205), (.002, -.022, .0, .02, .165, .215)): e += turned(small_trident(kk), .04 if z > 0 else -.02, ry, rz, (x, top + h - .070, z))
    for x, z, L_, rx, ry, rz, col in ((.052, .016, .130, .1, .3, 1.15, 0x7fa8b8), (-.050, .020, .124, -.1, -.4, 1.95, 0x9a8c60)): e += turned(turned(fish(L_, col), 0, math.pi, 0), rx, ry, rz, (x, top + .018, z))
    def spot(): a, r = rng.uniform(0, 6.28), rng.uniform(0, .070); return Vector((math.sin(a) * r, top + rng.uniform(-.004, .006), math.cos(a) * r * k)), Vector((0, 1, 0))
    e.append(((lambda q: ([V(T(v).x, T(v).y, T(v).z * k) for v in q[0]], q[1]))(lathe([(.001, top + .002), (.040, top - .002), (.076, top - .012), (.001, top - .014)], 30)), K('leaf', 0x2c5a34)))
    for i in range(24): p, _ = spot(); d = Vector((rng.gauss(0, 1), rng.uniform(.0, .9), rng.gauss(0, 1))).normalized(); e.append((strap([p, p + d * .016 + Vector((0, .004, 0)), p + d * .034 + Vector((0, -.004, 0))], [(.006, 0, .004), (.008, 0, -.004), (.003, 0, .003)], .0014, 4, .4), K('leaf', rng.choice((0x2f7a48, 0x3f8c3c, 0x27643c)))))
    e += lst(starfish((.076, F + .062, .058), .022, K('coral', 0xe07038), (.62, .05, .78), .4)); stood('creel', e, None, mid=(0, 0), tex=2048, fs=1.5)

def cyclops():
    rng = random.Random(5); W, D, H = .108, .082, .112; IR = K('blackiron', 0x7a828e); c = Clay((-W - .010, F - .004, -D - .010), (W + .010, F + H + .006, D + .010), .0020); c.add(Sl((0, F + H / 2, 0), (W, H / 2, D), .006), .001); c.cut(Sl((0, F + H / 2 + .010, 0), (W - .010, H / 2, D - .010), .004), .002)
    for i in range(26): x, z, y = rng.choice(((rng.uniform(-W, W), D), (rng.uniform(-W, W), -D), (W, rng.uniform(-D, D)), (-W, rng.uniform(-D, D)))) + (F + rng.uniform(.01, H - .01),); c.push((x, y, z), (rng.uniform(.005, .012),) * 3, -rng.uniform(.0008, .0022))
    c.rough(.030, .0010, 3, 3); e = [(lump(c, 12000), IR)]
    for y in (F + .012, F + H - .010): e.append(((lambda q: q)(tube([(math.copysign(min(W + .003, abs(x)), x), y, math.copysign(min(D + .003, abs(z)), z)) for x, z in ((-W - .003, -D - .003), (W + .003, -D - .003), (W + .003, D + .003), (-W - .003, D + .003), (-W - .003, -D - .003))], [.0072] * 5, 4)), K('blackiron', 0x5c626c)))
    for s in (-1, 1):
        for x in (-W + .010, W - .010): e.append((strap([(x, F + .006, s * (D + .0014)), (x, F + H - .004, s * (D + .0014))], (.018, 0, 0), .0046, 3, .2), K('blackiron', 0x5c626c))); e += [rivet((x, F + y, s * (D + .0036)), (0, 0, s), .0040, BRZ) for y in (.030, .056, .082)]
        e += [rivet((s * (W + .0004), F + y, z), (s, 0, 0), .0042, BRZ) for y in (.040, .076) for z in (-.050, 0, .050)]; e.append((curl([(s * (W + .001), F + .070, -.024), (s * (W + .016), F + .054, -.020), (s * (W + .019), F + .046, 0), (s * (W + .016), F + .054, .020), (s * (W + .001), F + .070, .024)], [.0044] * 5, 9, 1, 6), FE))
    q = Clay((-.050, -.036, -.010), (.050, .036, .018), .0010); al = lambda x: .0245 * np.clip(1 - (np.abs(x) / .044) ** 1.8, 0, 1); q.add(Clay.field((-.05, -.036, -.010), (.05, .036, .018), lambda x, y, z: np.maximum(np.maximum(np.abs(y) - al(x) - .006, np.abs(x) - .047), np.abs(z) - .005)), .002); q.cut(Clay.field((-.05, -.036, .0), (.05, .036, .03), lambda x, y, z: np.maximum(np.maximum(np.abs(y) - al(x), np.abs(x) - .040), .001 - z)), .001)              # one eye
    for k in range(9): a = (k - 4) * .30; q.add(Pa([(math.sin(a) * .036, .012 + math.cos(a) * .014, .002), (math.sin(a) * .049, .013 + math.cos(a) * .021, .002)], [.0030, .0008], 2), .001)
    ey = [(lump(q, 4200), BRZ), (ball((0, 0, .001), .0205, (1, 1, .5), 3), K('nacre', 0xe8dcc0)), (ball((0, 0, .0075), .0125, (1, 1, .42), 3), K('gem', 0xffb01c)), (ball((0, 0, .0110), .0058, (1, 1, .42), 2), INK)]; e += turned(ey, 0, 0, 0, (0, F + H * .5, D + .004), 1.12)
    B = symbols.bolt(); top = F + H
    for x, z, h, rz, ry, kk in ((-.060, .020, .064, .30, .25, .150), (.056, .026, .058, -.34, -.25, .145), (.0, -.030, .108, .0, 0, .195)): e += turned(B[:2], 0, ry, rz, (x, top + h - .012, z), kk)
    e.append((grid_shell(lambda u, v: Vector(((v - .5) * 2 * (W - .010), top - .026 + .008 * math.sin(u * 9 + v * 13) * math.sin(v * 7), (u - .5) * 2 * (D - .010))), 16, 20, .003), Tint((1.0, .62, .10), 'glow'))); sp = []
    for a, b in (((-.05, top + .05, .05), (.05, top + .06, .06)), ((-W, top - .002, D), (-.03, top + .07, .05)), ((W, top - .002, D), (.05, top + .09, .03)), ((-.10, F + .02, D + .010), (-.052, F + .10, D + .012)), ((.105, F + .015, D + .010), (.060, F + .10, D + .014)), ((-.02, top + .11, .0), (.05, top + .12, .01))): sp += jolt(a, b, .0020, rng, .012, 1)
    stood('cyclops', e, None, mid=(0, 0), extra={'spark': sp}, tex=2048, fs=1.5, glow=1.3)

def bident(k, col=K('silver', 0x4cb8a4), sh=K('blackiron', 0x5a6266)):
    """hangs from its prongs: they point up"""
    p = [(tube([(0, -.52, 0), (0, -.02, 0)], [.026, .030], 8), sh), (curl([(-.150, .34, 0), (-.168, .20, 0), (-.120, .07, 0), (0, .015, 0), (.120, .07, 0), (.168, .20, 0), (.150, .34, 0)], [.024, .032, .040, .046, .040, .032, .024], 8, .85, 4), col), band((0, -.055, 0), .032, .050, .014, OLD, bulge=.010), band((0, -.40, 0), .027, .022, .010, OLD), (curl([(0, -.50, 0), (0, -.55, 0), (0, -.60, 0)], [.036, .030, .002], 8), col)]
    for d in (-1, 1): p.append((curl([(d * .150, .32, 0), (d * .149, .40, 0), (d * .142, .50, 0)], [.036, .026, .001], 8, .6, 4), K('silver', 0xa8ecdc))); p.append(band((d * .150, .325, 0), .028, .024, .010, OLD))
    return turned(p, 0, 0, 0, (0, 0, 0), k)
def bonerack():
    rng = random.Random(9); BN, y1 = K('bone', 0xdccaa0), .175; e = [crag([(-.112, F + .010, 0, .036), (.112, F + .010, 0, .036), (-.070, F + .010, .004, .034), (.070, F + .010, .004, .034), (0, F + .006, .012, .044), (-.045, F + .006, -.030, .034), (.045, F + .006, -.026, .034), (.0, F + .004, -.036, .030)], K('stone', 0x5a565e), 14, 8000)]
    for s in (-1, 1): e += femur((s * .118, F + .014, -.004), (s * .122, y1 - .004, -.004), .0158)
    e += femur((-.150, y1 + .008, -.004), (.150, y1 + .008, -.004), .0140)
    for s in (-1, 1):
        for j in range(5): e.append((loop((s * .121, y1 + .004 + (j - 2) * .0002, -.004), .0185, .0024, (s * (.62 if j % 2 else -.62), .62, .25 * (j - 2)), 28, 6), ROPE))
    for i, (x, k) in enumerate(((-.073, .196), (.0, .206), (.073, .196))):
        e += turned(bident(k), .05, 0, (.03, -.02, -.04)[i], (x, y1 - .118, .020)); a = Vector((x, y1 + .010, -.004)); y = y1 - .118 + .035 * k
        e += cord([(x - .004, y1 + .023, -.004), (x - .010, y1 + .006, .0135), (x - .008, y1 - .050, .020), (x, y + .004, .028), (x + .008, y1 - .050, .020), (x + .010, y1 + .006, .0135), (x + .004, y1 + .023, -.004)], .0019, K('leather', 0x5a3018), 2, 8, 6); e.append((loop((x, y1 + .008, -.004), .0162, .0024, (1, 0, 0), 28, 6), K('leather', 0x5a3018)))
    sk = skull(6000, True); e += turned(sk, -.06, .30, 0, (-.028, F + .058, .046), .072); e += turned(sk, -.10, -.55, .1, (.052, F + .050, .034), .060)
    e += phalanx((.004, F + .030, .066), (.032, F + .034, .072), .0042) + phalanx((-.080, F + .032, .032), (-.062, F + .031, .046), .0040) + femur((-.104, F + .034, .026), (-.062, F + .034, .020), .0068)
    stood('bonerack', e, None, mid=(0, 0), tex=2048, fs=1.5)

# ---------------- repeats: whatever makes a noise ----------------
def footprint(k=1.0, n=60):
    """the sole of a right foot, toes up, about 1 long"""
    q = [(.02, -.48), (.12, -.44), (.150, -.33), (.130, -.18), (.118, -.02), (.150, .14), (.178, .27), (.165, .38), (.110, .455), (.02, .485), (-.075, .470), (-.130, .40), (-.150, .28), (-.135, .12), (-.105, -.03), (-.105, -.18), (-.125, -.33), (-.095, -.44), (.02, -.48)]; p, _ = spline([(x, y, 0) for x, y in q], [0] * len(q), 5); return [(x * k, y * k) for x, y, _ in p[:-1]]
def clapper():
    L_ = .285; o = footprint(L_); LE, DK = K('leather', 0x9a5a28), K('leather', 0x5a2e14); sole = lambda th, col, rnd=.0022: turned([(cut_plate(o, [], 0, th, rnd, 3), col)], -math.pi / 2, 0, 0)               # flat on the ground, toes away from us
    a = .235; back = Vector((0, 0, L_ * .46)); low_ = sole(.0170, K('wood', 0xa8743c)); up_ = sole(.0150, K('wood', 0xb8844a)); bz = lambda r: lathe([(.001, .0052), (r * .30, .0052), (r * .36, .0022), (r * .92, -.0012), (r, -.0034), (r, -.0046), (r * .90, -.0026), (r * .34, .0008), (r * .28, .0036), (.001, .0036)][::-1], 40)
    lo_, hi_ = [], []
    for x in (-.006, ): pass
    lo_ += [(put(bz(.0300), (.002, .0205, -L_ * .30), (1, 0, 0), (0, -1, 0), (0, 0, 1)), AU), (tube([(.002, .014, -L_ * .30), (.002, .0205, -L_ * .30)], [.0040] * 2, 8), BRZ)]                                             # a little pair of cymbals under the toes
    hi_ += [(put(bz(.0300), (.002, -.0045, -L_ * .30), (1, 0, 0), (0, 1, 0), (0, 0, 1)), AU), (tube([(.002, .002, -L_ * .30), (.002, -.0045, -L_ * .30)], [.0040] * 2, 8), BRZ)]; T0 = .0150
    hi_.append((strap([(-.040, T0 - .004, -L_ * .215), (-.041, T0 + .016, -L_ * .22), (-.018, T0 + .034, -L_ * .225), (.012, T0 + .036, -L_ * .225), (.040, T0 + .020, -L_ * .22), (.0445, T0 - .004, -L_ * .215)], (0, 0, .030), .0036, 8, .3), LE)); hi_ += stitches([(-.038, T0 + .018, -L_ * .22 + .012), (-.017, T0 + .0365, -L_ * .225 + .012), (.012, T0 + .0385, -L_ * .225 + .012), (.038, T0 + .022, -L_ * .22 + .012)], .008, .005, .0009, K('rope', 0xf0dca8))
    hi_ += [rivet((s * .0415 + .0015, T0 + .004, -L_ * .217 + d), (s, .1, 0), .0030, BRZ) for s in (-1, 1) for d in (-.008, .008)]
    ank = [(-.0345, T0 - .004, L_ * .26), (-.036, T0 + .030, L_ * .27), (-.031, T0 + .066, L_ * .285), (0, T0 + .078, L_ * .235), (.031, T0 + .066, L_ * .285), (.036, T0 + .030, L_ * .27), (.0355, T0 - .004, L_ * .26)]; hi_.append((strap(ank, [(0, .004, .016)] * 7, .0034, 8, .3), LE)); hi_.append((strap([(-.031, T0 + .064, L_ * .285), (-.026, T0 + .066, L_ * .365), (0, T0 + .066, L_ * .405), (.026, T0 + .066, L_ * .365), (.031, T0 + .064, L_ * .285)], (0, .016, 0), .0034, 8, .3), LE))
    hi_.append((strap([(0, T0 + .036, -L_ * .19), (0, T0 + .050, -L_ * .02), (0, T0 + .077, L_ * .225)], (.013, 0, 0), .0032, 8, .3), LE)); hi_ += buckle((.0355, T0 + .050, L_ * .279), .019, .017, .0021, BRZ, (0, 0, -1), (-.1, 1, 0)); hi_.append((strap([(-.024, T0 - .002, L_ * .40), (-.024, T0 + .030, L_ * .425), (-.022, T0 + .066, L_ * .395)], (.012, 0, .006), .0032, 6, .3), DK)); hi_.append((strap([(.024, T0 - .002, L_ * .40), (.024, T0 + .030, L_ * .425), (.022, T0 + .066, L_ * .395)], (.012, 0, -.006), .0032, 6, .3), DK))
    hi_.append((put(plate(footprint(L_ * .93), .0014, 0), (0, T0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), DK))
    p = turned(low_ + lo_, 0, 0, 0, (0, 0, 0)); h = turned(hi_ + up_, 0, 0, 0, -back); h = turned(h, a, 0, 0, back + Vector((0, .0190, 0))); hinge = [(tube([(-.026, .0180, L_ * .462), (.026, .0180, L_ * .462)], [.0052] * 2, 10), BRZ)] + [(strap([(x, .002, L_ * .452 + .0035), (x, .018, L_ * .485), (x, .036, L_ * .462)], (.012, 0, 0), .0024, 5, .2), BRZ) for x in (-.014, .014)]
    e = turned(p + h + hinge, 0, math.pi + .52, 0, (0, F, 0)); stood('clapper', e, None, tex=2048, fs=1.6)

def tambour():
    rng = random.Random(4); R = .128; c = Vector((0, F + .150, 0)); W2 = .021; hd = canvas(1000, 1000, 0xeadcb8); lay(hd, fog(1000, 1000, 6, 3) * .9 - .30, 0xc0a070, .55); lay(hd, fog(1000, 1000, 40, 5, 3) - .55, 0x8a6a40, .6); m = np.hypot(*np.mgrid[-500:500, -500:500]); lay(hd, np.clip((m - 330) / 200, 0, 1), 0xa8804c, .55)
    a4 = room.resize(room.art(1), 520, 340); Y0, X0 = 235, 330; q = np.zeros((1000, 1000), np.float32); q[Y0:Y0 + 520, X0:X0 + 340] = a4 > .4; lay(hd, q, 0x7a2018, .92); lay(hd, ((m > 372) & (m < 384)).astype(np.float32), 0x7a2018, .9); lay(hd, ((m > 424) & (m < 432)).astype(np.float32), 0x7a2018, .9)
    for i in range(28): a = i / 28 * math.tau; ink(hd, [(500 + math.sin(a) * 388, 500 - math.cos(a) * 388), (500 + math.sin(a + .11) * 418, 500 - math.cos(a + .11) * 418), (500 + math.sin(a + .224) * 388, 500 - math.cos(a + .224) * 388)], 7, 0x2a4a8a, .9)
    t = [(facing([(.0001, .0010), (R - .002, .0010), (R - .002, -.0010), (.0001, -.0010)][::-1], 64), picture('drumhead', hd, (0, F + .150, .0155), (R, 0, 0), (0, R, 0), 'leather'))]; t = turned(t, 0, 0, 0, (0, 0, .0155)); WD = K('wood', 0x8a4a20)
    slots = [(i + .5) / 7 * math.tau for i in range(7)]; fr = Clay((-R - .012, -R - .012, -W2 - .004), (R + .012, R + .012, W2 + .004), .0020); fr.add(Clay.field((-R - .012,) * 2 + (-W2 - .004,), (R + .012,) * 2 + (W2 + .004,), lambda x, y, z: np.maximum(np.abs(np.hypot(x, y) - R - .0015) - .0052, np.abs(z) - W2 + .003)), .0015)
    for a in slots: fr.cut(Sl((math.sin(a) * R, math.cos(a) * R, -.0035), (.0215, .012, .0075), .002, (0, 0, -a)), .001)
    t.append((lump(fr, 9000), WD)); t += [(tube([(math.sin(a) * (R + .0045), math.cos(a) * (R + .0045), z) for a in np.linspace(0, math.tau, 97)], [.0030] * 97, 6), AU) for z in (.0155, -.0170)]
    t += [rivet((math.sin(a) * (R + .0068), math.cos(a) * (R + .0068), .0095), (math.sin(a), math.cos(a), 0), .0030, AU) for a in np.arange(42) / 42 * math.tau]; jg = lathe([(.001, .0032), (.0050, .0032), (.0062, .0010), (.0142, -.0002), (.0142, -.0012), (.0060, .0000), (.0046, .0020), (.001, .0020)][::-1], 26)
    for a in slots:
        o = Vector((math.sin(a), math.cos(a), 0)); u = Vector((math.cos(a), -math.sin(a), 0)); q = o * (R + .0015) + Vector((0, 0, -.0035)); t.append((tube([q - o * .0085, q + o * .0090], [.0013] * 2, 6), FE))
        for s in (-1, 1): d = (o + u * rng.uniform(-.10, .10)).normalized(); t.append((put(jg, q + Vector((0, 0, 0)) + d * s * .0024, u, d * s, Vector((0, 0, 1))), AU))
    e = turned(t, -.10, 0, 0, tuple(c)); PU, RE, GO = K('velvet', 0x6a1c8c), K('velvet', 0xb0202c), K('velvet', 0xd89a2c)
    for i, (s, col, w, L_, p) in enumerate(((-1, PU, .016, .120, 0), (-1, RE, .013, .090, 1.4), (-1, GO, .012, .072, 2.6), (1, PU, .015, .104, .8), (1, RE, .013, .124, 2.0), (1, GO, .012, .082, 3.2))):
        a = s * (1.05 + .10 * (i % 3)); q = c + Vector((math.sin(a) * (R + .006), math.cos(a) * (R + .006), .004 - .006 * (i % 3))); path = [q + Vector((s * (.004 + .020 * t + .010 * math.sin(p + t * 5)), .004 - L_ * t, .012 * math.sin(p + t * 6) + .010 * t)) for t in np.linspace(0, 1, 9)]; e.append((strap(path, [(w * math.cos(p + t * 3.2), 0, w * math.sin(p + t * 3.2)) for t in np.linspace(0, 1, 9)], .0018, 5, .3), col))
    for s in (-1, 1): a = s * 1.12; e += bow(c + Vector((math.sin(a) * (R + .010), math.cos(a) * (R + .010), .006)), PU if s < 0 else RE, .52, ())
    for s in (-1, 1): e += [(curl([(s * .060, F + .008, .034), (s * .058, F + .016, .020), (s * .056, F + .021, -.012), (s * .054, F + .012, -.040), (s * .054, F + .006, -.056)], [.0062, .0062, .0062, .0066, .0066], 9, 1, 6), BRZ), (curl([(s * .060, F + .008, .034), (s * .061, F + .026, .040), (s * .062, F + .040, .036)], [.0062, .0056, .0030], 9), BRZ), (ball((s * .062, F + .042, .0355), .0062, sub=2), AU), (ball((s * .060, F + .0065, .034), .0072, (1, .9, 1), 2), BRZ), (ball((s * .054, F + .0065, -.056), .0072, (1, .9, 1), 2), BRZ)]
    e += [(tube([(-.054, F + .009, -.050), (.054, F + .009, -.050)], [.0046] * 2, 8), BRZ), (curl([(0, F + .009, -.050), (0, F + .060, -.052), (0, F + .120, -.040)], [.0052, .0050, .0044], 8), BRZ), (ball((0, F + .122, -.0385), .0066, sub=2), AU)]
    lo = min(T(v).y for (vs, fs), c_ in turned(t, -.10, 0, 0, tuple(c)) for v in vs); e = [q for q in e]; stood('tambour', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.5)

def whistle():
    """a fired clay owl you blow into at the tail"""
    CL, y0 = K('clay', 0xd08a52), F; c = Clay((-.115, y0 - .004, -.135), (.115, y0 + .270, .120), .0021); c.add(E((0, y0 + .088, -.004), (.084, .090, .076)), .002).add(E((0, y0 + .186, .010), (.074, .062, .064)), .022).add(Pa([(0, y0 + .060, -.050), (0, y0 + .046, -.090), (0, y0 + .050, -.116)], [.044, .024, .0165], 6, (1.15, .85, 1)), .018)
    for d in (-1, 1): c.add(Pa([(d * .046, y0 + .224, .014), (d * .058, y0 + .248, .010), (d * .066, y0 + .262, .006)], [.0190, .0110, .0030], 5), .012); c.add(E((d * .030, y0 + .012, .050), (.0230, .0130, .0270)), .007); [c.crease([(d * .030 + q, y0 + .014, .084), (d * .030 + q * .8, y0 + .024, .066)], .0026, .0040, .4, 4) for q in (-.008, .008)]
    c.cut(Sl((0, y0 - .05, 0), (.3, .05, .3), .001), .002); f = lambda x, y, l=0.0: Vector(c.snap((x, y, .02), (0, 0, 1), .16, l))
    for d in (-1, 1): c.line([f(d * .031 + math.cos(a) * .0285, y0 + .192 + math.sin(a) * .0275) for a in np.linspace(0, math.tau, 22)], .0040, .0034, 2, False); c.push(tuple(f(d * .031, y0 + .192)), (.020, .020, .02), -.0050); w = [Vector(c.snap((d * .02, y, z), (d, 0, 0), .16, 0)) for y, z in ((y0 + .150, .030), (y0 + .120, .038), (y0 + .080, .032), (y0 + .046, .008), (y0 + .034, -.030))]; c.line(w, .0042, .0050, 5); c.push(tuple(w[2] + Vector((0, .01, -.03))), (.03, .05, .04), .004)
    for x, y in ((-.026, .098), (.026, .098), (-.022, .064), (.022, .064)): q = f(x, y0 + y); c.cut(E(tuple(q + Vector((0, 0, .001))), (.0068, .0068, .0130)), .0024)                              # finger holes
    c.cut(E((0, y0 + .050, -.120), (.0070, .0050, .020)), .001); c.rough(.05, .0011, 3, 3); e = [(lump(c, 30000), CL)]; DK, WH, RD = K('glaze', 0x1c1210), K('glaze', 0xf2e6cc), K('glaze', 0xa03020)
    for d in (-1, 1): q = f(d * .031, y0 + .192); e += [(ball(q + Vector((0, 0, -.0045)), .0185, (1, 1, .46), 3), WH), (ball(q + Vector((-d * .002, 0, .0020)), .0105, (1, 1, .40), 3), DK), (ball(q + Vector((.003, .004, .0060)), .0022, (1, 1, .4), 2), WH)]
    e.append((curl([f(0, y0 + .190, -.006), f(0, y0 + .184, .006), f(0, y0 + .170, .012), f(0, y0 + .158, .004)], [.0100, .0112, .0072, .0010], 10, .9, 6), K('glaze', 0xc87a24)))
    top = Vector((0, y0 + .244, -.004)); e.append((loop(top + Vector((0, .006, 0)), .0095, .0030, (1, 0, 0), 28, 8), CL)); e += cord([top + Vector((0, .014, 0)), top + Vector((.030, .010, -.030)), top + Vector((.078, -.040, -.050)), Vector((.108, y0 + .100, -.030)), Vector((.116, y0 + .030, .010)), Vector((.104, y0 + .005, .050)), Vector((.066, y0 + .005, .092)), Vector((.028, y0 + .005, .098))], .0027, K('leather', 0x5a2e16), 2, 8, 6); e += [(ball((.028, y0 + .008, .098), .0078, sub=2), K('glaze', 0x2a6a9a)), (ball((.014, y0 + .007, .100), .0066, sub=2), RD)]
    def paint(p, col):
        if kind_of(col) != 'clay': return col
        y = p.y - y0; a = math.atan2(p.x, p.z); r = math.hypot(p.x, p.z); dk, rd, wh = Tint((.10, .06, .05), 'clay'), Tint((.52, .14, .09), 'clay'), Tint((.94, .88, .74), 'clay'); s = lambda v, w=.0016: clamp((w - abs(v)) / .0012 + .5)
        if y < .134 and p.z > -.02 and abs(a) < .80 and y > .024:                                    # breast feathers, one row over the other
            row = (y - .030) / .0170; k = math.floor(row); u = (a * 9 + .5 * (k % 2)) % 1 - .5; edge = abs((row - k) - 1.0 + 1.02 * (1 - min(1, abs(u) * 1.9) ** 2) ** .5 * .72); col = mix(mix(col, wh, .85), dk if k % 2 else rd, clamp((.16 - edge) * 9))
        elif .040 < y < .150 and abs(a) >= .80: g = (y * 90 + p.z * 46) % 1; col = mix(mix(col, dk, .86), wh, clamp((.20 - abs(g - .5)) * 9) * .9)
        for h, w in ((.1385, .0024), (.1435, .0011)): col = mix(col, dk, s(y - h, w))
        if y > .150:
            e_ = min(math.hypot(abs(p.x) - .031, y - .192), 1); q = p.z > .02; col = mix(col, wh, clamp((.0295 - e_) * 260) * q * .9); col = mix(col, dk, clamp((.0024 - abs(e_ - .0315)) * 700) * q); rays = abs(((math.atan2(y - .192, abs(p.x) - .031) * 14 / math.tau) % 1) - .5); col = mix(col, rd, clamp((rays - .30) * 9) * clamp((.0290 - e_) * 400) * clamp((e_ - .0190) * 500) * q)
            if y > .226 or p.z < .0: col = mix(col, dk, clamp((abs(((a * 7) % 1) - .5) - .28) * 9) * .8)
        if y < .022: col = mix(col, dk, .75)
        return col
    stood('whistle', e, paint, mid=(0, 0), tex=2048, fs=1.4)

def lyre():
    y0 = F + .128; R = (.092, .084, .050); SH, HR = K('horn', 0x8a5a28), K('horn', 0xc8a878); c = Clay((-.108, y0 - .100, -.064), (.108, y0 + .102, .070), .0019); c.add(E((0, y0, .000), R), .002); c.cut(Sl((0, y0, -.060), (.2, .2, .052), .001), .003); c.add(Clay.field((-.108, y0 - .100, -.02), (.108, y0 + .102, .012), lambda x, y, z: np.hypot(np.hypot(x / R[0], (y - y0) / R[1]) * .088 - .0895, z + .004) - .0062), .004)
    on = lambda x, y, l=0.0: Vector(c.snap((x, y0 + y, 0), (0, 0, 1), .09, l)); hx = lambda cx, cy, r, k=1.0: [(cx + math.sin(a) * r * k, cy + math.cos(a) * r) for a in np.arange(7) / 6 * math.tau]                    # scutes: a row down the middle, more round them
    lines = [hx(0, 0, .027, 1.15), hx(0, .051, .024, 1.2), hx(0, -.051, .024, 1.2)]
    for s in (-1, 1): lines += [[(s * .027, .013), (s * .052, .026), (s * .056, .062)], [(s * .027, -.013), (s * .052, -.026), (s * .056, -.062)], [(s * .052, .026), (s * .052, -.026)], [(s * .052, .026), (s * .086, .034)], [(s * .052, -.026), (s * .086, -.034)], [(s * .052, 0), (s * .090, 0)]]
    for q in lines: c.crease([tuple(on(x, y)) for x, y in q], .0030, .0052, .35, 5)
    for cx, cy, r in [(0, 0, 1), (0, .051, .9), (0, -.051, .9)] + [(s * .070, y, .7) for s in (-1, 1) for y in (.014, -.014)] + [(s * .040, y, .8) for s in (-1, 1) for y in (.040, -.040)]: [c.line([tuple(on(cx + x * k * r, cy + y * k * r)) for x, y in hx(0, 0, .027, 1.1)], .0013, -.0007, 2, False) for k in (.36, .54, .72)]; c.push(tuple(on(cx, cy)), (.016 * r, .016 * r, .02), .0030)
    c.rough(.02, .0008, 4, 3); e = [(lump(c, 26000), SH)]; e.append((put(ball((0, 0, 0), 1, sub=3), (0, y0, -.010), (.086, 0, 0), (0, .080, 0), (0, 0, .012)), K('leather', 0xe0c898)))
    top = F + .392
    for s in (-1, 1):
        way = [(s * .050, y0 + .046, -.012), (s * .082, y0 + .094, -.016), (s * .104, y0 + .150, -.010), (s * .096, y0 + .206, .002), (s * .070, y0 + .248, .010), (s * .062, y0 + .284, .006)]; e.append((curl(way, [.0135, .0140, .0126, .0106, .0084, .0040], 14, 1, 8), HR)); P, r_ = spline(way, [.0135, .0140, .0126, .0106, .0084, .0040], 8)
        for i in range(8, 30, 2): d = (Vector(P[i + 1]) - Vector(P[i - 1])).normalized(); e.append((loop(P[i], r_[i] * 1.01, .0014, tuple(d), 28, 6), mul(HR, .7)))
        e.append(band((s * .0705, y0 + .247, .0098), .0090, .012, .0034, AU, bulge=.003)); d = (Vector(way[1]) - Vector(way[0])).normalized(); e += [(loop(Vector(way[0]).lerp(Vector(way[1]), t), .0162, .0030, tuple(d), 30, 6), K('leather', 0x5a2c14)) for t in (.10, .24, .38)]
    yk = y0 + .236; e.append((tube([(-.096, yk, .006), (.096, yk, .006)], [.0078] * 2, 12), K('wood', 0x7a4a22))); e += [(ball((s * .098, yk, .006), .0115, sub=2), AU) for s in (-1, 1)] + [(tube([(s * .088, yk, .006), (s * .094, yk, .006)], [.0100] * 2, 12), AU) for s in (-1, 1)]
    br = Vector((0, y0 - .040, 0)); bz = on(0, -.040).z; q = Clay((-.044, y0 - .056, bz - .012), (.044, y0 - .022, bz + .020), .0011); q.add(Sl((0, y0 - .040, bz + .004), (.036, .0050, .0085), .003), .001); [q.cut(E((x, y0 - .044, bz - .004), (.0085, .010, .0090)), .002) for x in (-.020, 0, .020)]; e.append((lump(q, 1600), K('bone', 0xeadcb8)))
    for i in range(7): x = (i - 3) * .0100; x2 = (i - 3) * .0175; e += [(tube([(x * .55, y0 - .080, on(0, -.076).z + .004), (x, y0 - .038, bz + .0135), (x2, yk + .002, .0150)], [.0010] * 3, 6), K('rope', 0xf4ecd4)), (loop((x2, yk, .006), .0090, .0019, (1, 0, 0), 22, 6), K('leather', 0xa06a38)), (tube([(x2, yk + .004, .000), (x2 + .002, yk + .021, -.002)], [.0021, .0014], 6), K('bone', 0xe8d8b0))]
    e.append((tube([(-.022, y0 - .079, on(0, -.076).z + .003), (.022, y0 - .079, on(0, -.076).z + .003)], [.0042] * 2, 8), AU)); e += [rivet((s * .024, y0 - .079, on(0, -.076).z + .003), (s, 0, 0), .0050, AU) for s in (-1, 1)]
    st_ = Clay((-.075, F - .004, -.060), (.075, F + .070, .060), .0022); st_.add(Sl((0, F + .016, 0), (.064, .016, .046), .005), .001).add(Sl((0, F + .038, 0), (.052, .010, .036), .004), .002); st_.cut(E((0, y0, 0), (.0955, .0875, .056)), .002); st_.rough(.04, .0008, 2, 3); e.append((lump(st_, 4200), K('marble', 0xf0ece0))); e.append((box((0, F + .0285, .0), (.110, .0022, .078)), AU))
    rng = random.Random(6)
    for s in (-1, 1):
        for i in range(7): t = i / 6; q = Vector((s * (.022 + .055 * t), F + .034 - .012 * t, .040 + .008 * math.sin(t * 3))); e += leaf(q, q + Vector((s * .024, .012 * (-1) ** i + .004, .010)), .0068, K('goldfeather', 0xf0c048), 0, (0, .4, 1), .10, .0012, 12, 6, stalk=.04)
    stood('lyre', e, None, mid=(0, 0), tex=2048, fs=1.6)

def trumpet():
    BR = K('bronze', 0xd09440); L_ = .400; prof = [(.0052, 0), (.0056, .10), (.0064, .20), (.0078, .27), (.0105, .315), (.0160, .350), (.0270, .378), (.0400, .394), (.0455, .399), (.0462, .402), (.0440, .403), (.0380, .398), (.0250, .383), (.0140, .356), (.0075, .325), (.0010, .315)]; t = [vessel(prof, BR, 90, 56)]
    for y in (.030, .115, .200, .268): r = float(np.interp(y, [p[1] for p in prof[:9]], [p[0] for p in prof[:9]])); t += [(lathe([(r - .001, y - .008), (r + .0026, y - .008), (r + .0042, y - .004), (r + .0042, y + .004), (r + .0026, y + .008), (r - .001, y + .008)], 28), AU)]
    t += [around((0, .4015, 0), .0450, .0024, AU, 60), (lathe([(.001, -.026), (.0085, -.026), (.0105, -.023), (.0096, -.018), (.0052, -.010), (.0046, .004), (.001, .004)], 28), K('bone', 0xeadcb8))]
    t += [(loop((0, y, r + .0085), .0062, .0017, (1, 0, 0), 22, 6), AU) for y, r in ((.115, .0060), (.268, .0080))]; a = 1.02; O = Vector((-.165, F + .066, .004)); e = turned(t, 0, 0, -a, tuple(O)); at = lambda s, side=0.0: O + Vector((math.sin(a) * s - math.cos(a) * side, math.cos(a) * s + math.sin(a) * side, 0))
    RD = K('velvet', 0xa81c1c); A, B = at(.115), at(.268); A.z += .0205; B.z += .0225; e += cord([A, A + Vector((.012, -.050, .010)), A.lerp(B, .5) + Vector((0, -.075, .010)), B + Vector((-.014, -.060, .008)), B], .0027, RD, 2, 9, 6)
    q = A.lerp(B, .42) + Vector((-.004, -.072, .012)); e.append((ball(q, .0095, sub=2), AU)); rg = random.Random(3); e += tuft([q + Vector((math.sin(k) * .005, -.006, math.cos(k) * .005)) for k in np.linspace(0, 6.2, 26)], [(math.sin(k) * .10, -1, math.cos(k) * .10) for k in np.linspace(0, 6.2, 26)], .040, .0021, hexc(0xb41c1c), rg, (0, -.05, 0), 5, .1)
    ban = [at(.198) + Vector((0, 0, .012)), at(.204) + Vector((.002, -.034, .017)), at(.196) + Vector((.004, -.066, .012)), at(.200) + Vector((.0, -.098, .018))]
    for s0 in (.085, .300):                                                                          # a bronze fork holds it at both ends
        p = at(s0); r = float(np.interp(s0, [q_[1] for q_ in prof[:9]], [q_[0] for q_ in prof[:9]])) + .004; e.append((tube([(p.x, F + .010, 0), (p.x, p.y - r - .016, 0)], [.0066, .0056], 10), BRZ)); e.append((curl([(p.x, p.y - r - .018, 0), (p.x, p.y - r - .010, .010), (p.x, p.y - .004, r + .005), (p.x, p.y + .010, r + .006)], [.0056, .0052, .0044, .0022], 8, 1, 6), BRZ)); e.append((curl([(p.x, p.y - r - .018, 0), (p.x, p.y - r - .010, -.006), (p.x, p.y - .004, -r + .001), (p.x, p.y + .010, -r)], [.0056, .0052, .0044, .0022], 8, 1, 6), BRZ))
        e += [(ball((p.x, p.y + .012, r + .006), .0042, sub=2), AU), band((p.x, F + .040, 0), .0066, .010, .0030, AU, bulge=.002)]
    b = Clay((-.150, F - .004, -.056), (.150, F + .026, .056), .0020); b.add(Sl((0, F + .0065, 0), (.136, .0065, .044), .004), .001).add(Sl((0, F + .0150, 0), (.124, .0050, .034), .003), .001); b.rough(.03, .0007, 5, 3); e.append((lump(b, 3600), OAK)); e += [rivet((s * .118, F + .020, z), (0, 1, 0), .0040, BRZ) for s in (-1, 1) for z in (-.022, .022)]
    stood('trumpet', e, None, mid=(0, 0), tex=2048, fs=1.5)

def dolphin():
    """leaping to the right, nose down, about .2 long"""
    c = Clay((-.125, -.075, -.050), (.125, .085, .050), .0015); c.add(Pa([(-.092, -.026, 0), (-.066, .016, 0), (-.030, .040, 0), (.014, .044, 0), (.052, .022, 0), (.076, -.008, 0), (.090, -.034, 0)], [.0062, .0125, .0205, .0245, .0215, .0140, .0050], 8, (1, 1, .88)), .002); c.add(E((.062, .014, 0), (.0165, .0165, .0150)), .010); c.add(Pa([(.076, -.010, 0), (.090, -.030, 0), (.098, -.044, 0)], [.0095, .0062, .0042], 5, (1, 1, .9)), .004)
    c.add(Pa([(-.002, .060, 0), (-.018, .078, 0), (-.036, .080, 0)], [.0110, .0060, .0010], 5, (1, 1, .34)), .006)
    for s in (-1, 1): c.add(Pa([(.026, .030, s * .016), (.014, .008, s * .034), (-.004, -.006, s * .042)], [.0095, .0065, .0012], 5, (1, .55, 1)), .005); c.add(Pa([(-.088, -.024, 0), (-.104, -.040, s * .014), (-.120, -.046, s * .032)], [.0070, .0066, .0012], 5, (1, .45, 1)), .005); c.crease([(.098, -.040, s * .003), (.084, -.018, s * .0095), (.070, .000, s * .0140)], .0018, .0028, .3, 5); c.push((.064, .016, s * .013), (.004, .004, .004), .002)
    c.rough(.03, .0004, 2, 2); return lump(c, 9000)
def bell():
    BR, VG = K('bronze', 0xc88a3c), K('verdigris', 0xb8843c); y = F; prof = [(.001, y + .185), (.030, y + .183), (.050, y + .174), (.060, y + .158), (.065, y + .130), (.070, y + .095), (.080, y + .058), (.096, y + .026), (.110, y + .010), (.113, y + .004), (.111, y), (.100, y), (.094, y + .010), (.080, y + .030), (.066, y + .060), (.058, y + .100), (.054, y + .140), (.040, y + .165), (.001, y + .170)]; e = [vessel(prof[::-1], BR, 110, 110)]; R = lambda h: float(np.interp(h, [p[1] for p in prof[9::-1]], [p[0] for p in prof[9::-1]]))
    e += [around((0, h, 0), R(h) + .0008, w, AU if i % 2 else BR, 100) for i, (h, w) in enumerate(((y + .150, .0030), (y + .142, .0020), (y + .070, .0032), (y + .030, .0026), (y + .012, .0036)))]
    n = 9                                                                                             # a running wave round its belly
    for i in range(n):
        a0 = i / n * math.tau; pts = [(a0 + (u - .5) * .62, y + .094 + v * .024) for u, v in ((-.05, -.72), (.30, -.60), (.62, -.05), (.60, .58), (.24, .74), (.02, .34), (.20, .02), (.36, .20))]; e.append((curl([(math.sin(a) * (R(h) + .0010), h, math.cos(a) * (R(h) + .0010)) for a, h in pts], [.0020, .0032, .0034, .0032, .0028, .0024, .0022, .0014], 7, .8, 5), AU))
    e += [(lathe([(.001, y + .182), (.030, y + .182), (.032, y + .186), (.028, y + .192), (.020, y + .195), (.001, y + .196)], 40), AU)]; e += turned([(dolphin(), K('bronze', 0xd8a050))], 0, 0, 0, (.004, y + .236, 0), 1.0)
    for x, h0, h1 in ((-.090, .192, .206), (.094, .188, .196)): pass
    for s, x in ((-1, -.086), (1, .096)):                                                            # nose and tail rest on the crown, on two waves
        e.append((curl([(s * .018, y + .190, 0), (s * .050, y + .186, 0), (x * .80, y + .186, 0), (x * .98, y + (.196 if s > 0 else .204), 0)], [.0100, .0090, .0075, .0052], 10, 1, 6), BR)); e.append((curl([(s * .026, y + .192, .004), (s * .044, y + .203, .006), (s * .060, y + .198, .006), (s * .056, y + .190, .006)], [.0055, .0045, .0032, .0010], 8, 1, 5), AU))
    for s in (-1, 1): e += [(ball((.074, y + .252, s * .0150), .0030, sub=2), K('gem', 0x1a4a9a))]
    e += [(tube([(0, y + .165, 0), (0, y + .030, 0)], [.004, .004], 8), FE), (ball((0, y + .022, 0), .017, sub=2), FE)]; e += cord([(.020, y + .197, .010), (.060, y + .182, .040), (.092, y + .100, .070), (.112, y + .030, .076), (.108, y + .006, .096), (.060, y + .005, .118), (.014, y + .005, .124)], .0042, ROPE, 3, 8, 6); e += [(ball((.010, y + .009, .125), .0088, sub=2), ROPE)]; e += tuft([(.004, y + .008 + .003 * math.sin(k), .125 + .004 * math.cos(k)) for k in np.linspace(0, 6.2, 16)], [(-1, .10 * math.sin(k) - .10, .24 * math.cos(k)) for k in np.linspace(0, 6.2, 16)], .024, .0015, hexc(0xd0ac70), random.Random(2), (0, -.05, 0), 5, .15, 'rope')
    stood('bell', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.5)

def gong():
    """the bronze cauldron at Dodona rang for hours once you had hit it"""
    BR = K('bronze', 0xb87a34); y0 = F + .115; prof = [(.108, y0 + .110), (.118, y0 + .112), (.127, y0 + .113), (.129, y0 + .108), (.124, y0 + .102), (.114, y0 + .096), (.124, y0 + .076), (.129, y0 + .050), (.124, y0 + .020), (.106, y0 - .012), (.076, y0 - .036), (.040, y0 - .048), (.001, y0 - .052)]; ins = [(.001, y0 - .044), (.040, y0 - .040), (.074, y0 - .028), (.102, y0 - .006), (.119, y0 + .022), (.123, y0 + .050), (.118, y0 + .074), (.107, y0 + .094)]
    e = [vessel(ins + prof, BR, 120, 120)]; e += [around((0, y0 + .110, 0), .1275, .0032, AU, 110), around((0, y0 + .096, 0), .1145, .0024, AU, 100), around((0, y0 + .050, 0), .1292, .0022, AU, 110)]; rng = random.Random(7); st_ = [(.0001, 0)]
    for i in range(20): a = i / 20 * math.tau; e.append((put(ball((0, 0, 0), 1, (.0058, .0058, .0034), 2), (math.sin(a) * .1246, y0 + .074, math.cos(a) * .1246), (math.cos(a), 0, -math.sin(a)), (0, 1, 0), (math.sin(a), 0, math.cos(a))), AU))
    for i in range(3):                                                                               # three legs that end in lion's paws
        a = i / 3 * math.tau + math.pi / 3; o = Vector((math.sin(a), 0, math.cos(a))); s = Vector((math.cos(a), 0, -math.sin(a))); at = lambda r, y, w=0.0: o * r + s * w + Vector((0, y, 0)); e.append((curl([at(.118, y0 + .008), at(.124, y0 - .024), at(.112, F + .058), at(.106, F + .026), at(.112, F + .010)], [.0105, .0125, .0105, .0098, .0112], 12, 1, 7), BR)); e += [(curl([at(.108, F + .012, w), at(.124, F + .015, w * 1.3), at(.131, F + .006, w * 1.4)], [.0072, .0076, .0050], 8, 1, 5), BR) for w in (-.0085, 0, .0085)]
        e.append((put(plate(rrect(-.016, -.018, .016, .018, .006, 5), .0050, 0), at(.1195, y0 + .018), s, (Vector((0, 1, 0)) - o * .28).normalized(), o), AU)); e += [rivet(at(.1250, y0 + .018 + h, w), tuple(o - Vector((0, .28, 0))), .0026, BR) for w in (-.010, .010) for h in (-.011, .011)]
    e.append((loop((0, F + .046, 0), .1055, .0044, (0, 1, 0), 60, 8), BR))
    for s in (-1, 1):                                                                                # ring handles held by lions' mouths
        o = Vector((s, 0, 0)); p = Vector((s * .1275, y0 + .062, 0)); c = Clay((-.024, -.024, -.012), (.024, .026, .024), .0012); c.add(E((0, .002, .002), (.0165, .0170, .0110)), .001).add(E((0, -.006, .012), (.0085, .0075, .0085)), .005).add(E((0, .001, .015), (.0040, .0070, .0055)), .003); [c.add(E((d * .0125, .0155, .002), (.0052, .0052, .0040)), .003).push((d * .0065, .004, .0125), (.0032, .0028, .004), -.0040) for d in (-1, 1)]; [c.add(E((math.sin(q) * .0180, .002 + math.cos(q) * .0185, -.001), (.0062, .0062, .0050)), .003) for q in np.arange(12) / 12 * math.tau]; e.append((put(lump(c, 2400), p, (0, 0, -s), (0, 1, 0), o), AU)); e.append((loop(p + Vector((s * .017, -.027, 0)), .0215, .0036, (1, 0, 0), 40, 8), AU))
    for a, b, w in (((.030, y0 + .108, .070), (-.034, y0 + .134, .108), .024), ((-.010, y0 + .112, .076), (-.090, y0 + .128, .096), .022), ((.044, y0 + .110, .060), (.100, y0 + .138, .092), .022), ((.010, y0 + .112, .070), (.036, y0 + .150, .086), .022)): e += leaf(a, b, w * .55, K('leaf', rng.choice((0x5a8a34, 0x44742c, 0x7a9a3c))), 0, (0, .8, .6), .10, .0014, 26, 10, 5)
    e.append((curl([(.090, y0 + .108, .030), (.040, y0 + .112, .058), (-.020, y0 + .116, .076), (-.064, y0 + .122, .082)], [.0048, .0042, .0034, .0020], 8), K('wood', 0x6a4a2c))); acorn = lambda p, d: [(put(ball((0, 0, 0), 1, (.0085, .0115, .0085), 3), p, *frame(d)[:3]), K('wood', 0xb8803c))]
    for p in ((-.012, y0 + .128, .096), (.024, y0 + .126, .092)): e += [(ball(p, .0088, (1, 1.25, 1), 3), K('fruit', 0xb8863c)), (ball(Vector(p) + Vector((0, .0075, 0)), .0094, (1, .62, 1), 3), K('wood', 0x5a3a1c)), (curl([Vector(p) + Vector((0, .012, 0)), Vector(p) + Vector((.004, .019, -.006))], [.0016, .0014], 6), K('wood', 0x5a3a1c))]
    m0, m1 = Vector((-.150, F + .012, .075)), Vector((-.060, F + .019, .118)); d = (m1 - m0).normalized(); e.append((tube([m0, m1], [.0058, .0052], 10), OAK)); e.append((aim(lathe([(.001, -.022), (.013, -.021), (.0185, -.013), (.0195, 0), (.0185, .013), (.013, .021), (.001, .022)], 32), m1 + d * .016, d), K('leather', 0xb08a5a))); e += [(loop(m1 + d * (.016 + q), .0197, .0016, tuple(d), 36, 6), ROPE) for q in (-.006, 0, .006)]; e.append((loop(m0 + d * .006, .0070, .0022, tuple(d), 24, 6), K('leather', 0x5a2c14)))
    stood('gong', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.5)

def chimes():
    rng = random.Random(15); WD = K('wood', 0x7a6a56); e = [crag([(-.040, F + .008, -.010, .046), (.040, F + .006, .010, .044), (.0, F + .010, -.028, .040), (-.010, F + .004, .038, .040)], K('stone', 0x5e5a62), 6, 6500)]; way = [(-.062, F + .010, -.016), (-.092, F + .110, -.022), (-.100, F + .220, -.018), (-.078, F + .320, -.006), (-.030, F + .372, .004), (.018, F + .372, .006), (.044, F + .350, .006)]; rad = [.0170, .0140, .0125, .0110, .0092, .0070, .0030]
    c = Clay((-.150, F, -.060), (.080, F + .40, .050), .0024); c.add(Pa(way, rad, 9), .002).add(Pa([(-.098, F + .200, -.018), (-.128, F + .244, -.020), (-.136, F + .280, -.014)], [.0085, .0056, .0015], 6), .005).add(Pa([(-.066, F + .334, -.004), (-.076, F + .372, .004), (-.066, F + .394, .008)], [.0070, .0044, .0012], 6), .005)
    for a in (.6, 2.0, 3.6, 5.0): o = Vector((math.sin(a), 0, math.cos(a))); c.add(Pa([(-.064, F + .034, -.016), tuple(Vector((-.064, F + .022, -.016)) + o * .028), tuple(Vector((-.064, F + .012, -.016)) + o * .050)], [.012, .008, .002], 5), .006)
    for k in range(6): a = k * 1.05; c.crease([(x + math.sin(a + y * 5) * r, y, z + math.cos(a + y * 5) * r) for (x, y, z), r in zip(way[:5], rad)], .0028, .0034, .4, 6, .0016)
    c.rough(.014, .0014, 3, 4); e.append((lump(c, 11000), WD)); H = Vector((.006, F + .372 - .058, .006)); R = .070; hook = Vector((.006, F + .3665, .006))
    e.append((loop(H, R, .0050, (0, 1, 0), 60, 8), WD)); e += [(loop(H + Vector((math.sin(a) * R, 0, math.cos(a) * R)), .0066, .0019, (math.cos(a), 0, -math.sin(a)), 18, 6), ROPE) for a in np.arange(18) / 18 * math.tau]; e.append((loop(hook + Vector((0, .002, 0)), .0092, .0019, (1, .3, 0), 26, 6), ROPE))
    for i in range(4): a = i / 4 * math.tau + .4; e.append((tube([hook - Vector((0, .006, 0)), H + Vector((math.sin(a) * R, .004, math.cos(a) * R))], [.0012] * 2, 6), ROPE))
    n = 9
    for i in range(n):                                                                               # finger bones, two to a string
        a = i / n * math.tau + .2; x, z = H.x + math.sin(a) * R, H.z + math.cos(a) * R; y = H.y - .010; L1 = rng.uniform(.018, .034); e.append((tube([(x, H.y, z), (x, y - L1, z)], [.0010] * 2, 6), ROPE)); y -= L1; b = rng.uniform(.040, .050); e += phalanx((x, y, z), (x, y - b, z), .0056); e.append((loop((x, y - .004, z), .0052, .0013, (0, 1, 0), 18, 6), ROPE)); y -= b; e.append((tube([(x, y + .002, z), (x, y - .016, z)], [.0010] * 2, 6), ROPE)); y -= .014; b2 = rng.uniform(.028, .036); e += phalanx((x, y, z), (x, y - b2, z), .0046, True)
    sk = turned(skull(7000, True), 0, 0, 0, (0, 0, 0), .078); e += turned(sk, .04, .10, 0, (H.x, H.y - .078, H.z + .004)); e.append((tube([(H.x, hook.y - .004, H.z), (H.x, H.y - .036, H.z)], [.0013] * 2, 6), ROPE)); e += [(ball((H.x, H.y - .030, H.z), .0062, sub=2), K('gem', 0x18a890)), (ball((H.x, H.y - .019, H.z), .0046, sub=2), OLD)]
    y = H.y - .120; e.append((tube([(H.x, y + .012, H.z - .008), (H.x, y - .022, H.z - .004)], [.0011] * 2, 6), ROPE)); e += [(ball((H.x, y - .024, H.z - .004), .0056, sub=2), OLD)]; e += quill((H.x, y - .030, H.z - .004), (H.x + .010, y - .092, H.z), .0092, K('feather', 0x2c2a34), .08, (0, 0, 1), .04, .0012, nu=18, nv=8); stood('chimes', e, None, mid=(0, 0), tex=2048, fs=1.5)

# ---------------- tributes: a load of goods for Hades ----------------
def folded(y, w, d, th, layers, col, rng, seed):
    """a hide folded over and over: the folds show at the front"""
    out = []; r = th * .5; way = []
    for j in range(layers): s = 1 if j % 2 else -1; yy = y + th * (j + .5) * 1.04; way += [(0, yy, -s * d), (0, yy + rng.uniform(-.001, .001), 0), (0, yy, s * d)]
    n = len(way); return (strap(way, [(w * (1 + .035 * math.sin(i * 1.9 + seed)), 0, .0) for i in range(n)], th * .92, 8, .10, 18), col), y + th * layers * 1.04
def hides():
    rng = random.Random(2); e = []; y = F + .001
    for i, (w, d, n, col) in enumerate(((.226, .082, 3, 0x8a5c34), (.206, .076, 3, 0x5a4638), (.214, .078, 3, 0xb08a58))):
        p, y2 = folded(y, w, d, .0125, n, K('pelt', col), rng, i * 2.1); e += turned([p], 0, (.05, -.07, .03)[i], 0); y0 = y; y = y2 + .0006
        for s in (-1, 1): x = s * w * .34; e.append((rag([(x, y - .010, d * .90), (x + .004, y - .012, d + .012), (x + .008 * s, y - .030, d + .018), (x + .012 * s, y - .050 + .012 * i, d + .016)], .030, K('pelt', col), 3 + i * 2 + s, (1, 0, 0), .20, 26, 10, .003, .0030, .45)))                     # a leg hangs out
    L_ = .200; n = 150; turns = 3.6; r0 = .036; roll = lambda k: (r0 - .021 * k); pts = [(math.sin(-k / n * turns * math.tau) * roll(k / n), math.cos(k / n * turns * math.tau) * roll(k / n)) for k in range(n + 1)]
    fur = [(grid_shell(lambda u, v: (lambda i: Vector((L_ * (v - .5) * (1 + .02 * math.sin(i * .13)), pts[i][0] + .0007 * noise.noise(Vector((i * .3, v * 20, 0))), pts[i][1])))(round(u * n)), n, 14, -.0026), K('pelt', 0xc49a62))]; e += turned(fur, -.9, .10, 0, (0, y + r0 + .001, -.004))
    for x in (-.056, .056): e += turned([(loop((x, 0, 0), r0 + .0030, .0030, (1, .05, .02 * s), 48, 8), ROPE) for s in (-1, 1)], 0, .10, 0, (0, y + r0 + .001, -.004))
    e += turned(cord([(-.056, r0 + .004, .004), (-.020, r0 + .012, .010), (.020, r0 + .012, .010), (.056, r0 + .004, .004)], .0030, ROPE, 2, 8, 6), 0, .10, 0, (0, y + r0 + .001, -.004)); kn = Vector((.056, y + r0 * .70, r0 * .82)); e += turned([(ball((.056, r0 * .55, r0 * .90), .0070, sub=2), ROPE)] + cord([(.056, r0 * .55, r0 * .92), (.062, .004, r0 + .010), (.060, -.022, r0 + .012)], .0024, ROPE, 2, 8, 6), 0, .10, 0, (0, y + r0 + .001, -.004))
    def paint(p, c):
        if kind_of(c) != 'pelt': return c
        k = noise.noise(p * 26) * .5 + noise.noise(p * 70) * .3; c = mix(c, mul(c, .45), clamp(k * 1.3)); return mix(c, (.92, .84, .70), clamp((noise.noise(p * 34 + Vector((5, 2, 8))) - .34) * 9) * .8) if c[0] > .58 else c
    stood('hides', hug_floor(e), paint, mid=(0, 0), tex=2048, fs=1.6)

def amphora_(h, col, seal, rng, name):
    """a wine jar that comes to a point, foot at 0"""
    k = h / .30; prof = [(.016, .276), (.0175, .296), (.0240, .300), (.0265, .295), (.0262, .286), (.0210, .280), (.0185, .262), (.0190, .236), (.0250, .220), (.0420, .204), (.0530, .182), (.0565, .155), (.0530, .118), (.0430, .078), (.0290, .042), (.0165, .018), (.0130, .006), (.0120, 0), (.001, 0)]; p = [vessel([(r * k, y * k) for r, y in prof], col, 80, 72)]
    for s in (-1, 1): p.append((curl([(s * .0205 * k, .268 * k, 0), (s * .040 * k, .278 * k, 0), (s * .054 * k, .262 * k, 0), (s * .055 * k, .226 * k, 0), (s * .047 * k, .197 * k, 0)], [.0066 * k, .0066 * k, .0064 * k, .0062 * k, .0078 * k], 9, .75, 6), col))
    p += [(lathe([(.001, .310 * k), (.0120 * k, .309 * k), (.0205 * k, .303 * k), (.0235 * k, .297 * k), (.0150 * k, .294 * k), (.001, .294 * k)][::-1], 30), seal)]; p += [(curl([(math.sin(a) * .0225 * k, .298 * k, math.cos(a) * .0225 * k), (math.sin(a) * .0275 * k, .291 * k, math.cos(a) * .0275 * k), (math.sin(a) * .0268 * k, (.283 - q) * k, math.cos(a) * .0268 * k)], [.0036 * k, .0036 * k, .0024 * k], 7), seal) for a, q in ((.2, .010), (1.3, .003), (2.6, .006), (3.9, .002), (5.1, .008))]
    st_ = [(ball((0, -.008, 0), .0040, (1, 1, .5), 2), K('glaze', 0x54206a))]; g = [((j - (m - 1) / 2) * .0092, .012 - i * .0082) for i, m in enumerate((4, 3, 2, 1)) for j in range(m)]; rr = lambda y: float(np.interp(y, [q[1] for q in prof[::-1]][1:], [q[0] for q in prof[::-1]][1:])); hit = lambda x, y: (x * k, (.152 + y) * k, math.sqrt(max(0, rr(.152 + y) ** 2 - x * x)) * k); p += [(put(ball((0, 0, 0), 1, (.0048 * k, .0048 * k, .0022 * k), 2), hit(x, y), (1, 0, 0), (0, 1, 0), (0, 0, 1)), K('glaze', 0x5a2478)) for x, y in g]; p.append((curl([hit(0, .016), hit(.002, .024), hit(.009, .030)], [.0018 * k] * 3, 6), K('glaze', 0x2c5a2a))); return p
def jars():
    rng = random.Random(6); WX = K('wax', 0x8a1420); CL = [K('clay', h) for h in (0xb8683a, 0xc87c4c, 0xa85a34)]; e = []; y = F + .016
    for x, z, rx, rz, h, i in ((-.056, .020, -.02, .06, .330, 0), (.056, .020, -.02, -.07, .322, 1), (.0, -.036, .03, .0, .352, 2)): e += turned(amphora_(h, CL[i], WX if i != 1 else K('wax', 0x3a2a24), rng, i), rx, (.10, -.15, 0)[i], rz, (x, y, z))
    W, D = .120, .086; pl = lambda c, s, sd: turned([(lump(Clay(tuple(-q / 2 - .005 for q in s), tuple(q / 2 + .005 for q in s), max(.0016, min(s) / 6)).add(Sl((0, 0, 0), tuple(q / 2 for q in s), min(s) * .2), .001).rough(.03, .0009, sd, 3), 800), mul(OAK, .9 + .06 * (sd % 4)))], 0, 0, 0, c)
    for j, z in enumerate((-.062, -.021, .021, .062)): e += pl((0, F + .010, z), (2 * W, .012, .038), j)
    for s in (-1, 1): e += pl((s * (W - .006), F + .086, 0), (.012, .016, 2 * D), 5 + s) + pl((0, F + .086, s * (D - .006)), (2 * W - .024, .016, .012), 8 + s); e += [q for z in (-1, 1) for q in pl((s * (W - .007), F + .055, z * (D - .007)), (.016, .090, .016), 12 + s + z)]
    e += [rivet((s * x, F + .086, D + .0004), (0, 0, 1), .0034, BRZ) for s in (-1, 1) for x in (.104, .064)]; e += cord([(-.108, F + .094, D - .004), (-.050, F + .080, D + .008), (.010, F + .072, D + .010), (.070, F + .082, D + .007), (.108, F + .094, D - .004)], .0030, ROPE, 2, 8, 6)
    def spot(): return Vector((rng.uniform(-.100, .100), F + .018 + rng.uniform(0, .008), rng.uniform(-.070, .076))), Vector((0, 1, 0))
    e += straw(110, rng, spot, (.03, .06)); stood('jars', e, None, mid=(0, 0), tex=2048, fs=1.6)

def oil():
    rng = random.Random(14); y = F; prof = [(.020, .268), (.0215, .286), (.031, .291), (.034, .286), (.033, .277), (.0245, .270), (.0215, .252), (.0240, .236), (.050, .218), (.078, .190), (.092, .152), (.092, .112), (.078, .070), (.056, .036), (.044, .020), (.043, .012), (.050, .006), (.049, 0), (.001, 0)]
    M_ = np.ones((1024, 2048), np.float32); q = arc_rows(prof, 1023); lip = int(np.argmax(q[:, 1])); row = lambda h: lip + int(np.argmax(q[lip:, 1] < h)); U = np.arange(2048) / 2048; a, b = row(.188), row(.098); M_[a:b] = 0; n = b - a; Y, X = np.mgrid[0:n, 0:2048].astype(np.float32); v = Y / n; u = X / 2048 * 26                                       # a wreath of olive leaves
    M_[a:b][np.abs(v - .5 - .06 * np.sin(u * 2)) < .022] = 1
    for i in range(26):
        for s in (-1, 1): du = (u - i - .25 * (s > 0) + 13) % 26 - 13; dv = v - .5 - s * .22; c_, s_ = math.cos(s * .9), math.sin(s * .9); p_, q_ = du * c_ + dv * 2.2 * s_, -du * s_ + dv * 2.2 * c_; M_[a:b][(p_ / .50) ** 2 + (q_ / .15) ** 2 < 1] = 1
        if i % 2: M_[a:b][np.hypot((u - i - .6 + 13) % 26 - 13, (v - .5) * 2.4 + .52) < .16] = 1
    a, b = row(.212), row(.197); M_[a:b] = 0; room.meander(M_, a / 1024, b / 1024, 30); a, b = row(.090), row(.082); M_[a:b] = 0; a, b = row(.052), row(.022); M_[a:b] = 0; v2 = np.linspace(0, 1, b - a)[:, None]; M_[a:b] = (np.abs((U * 22) % 1 - .5)[None] < .46 * v2); room.pottery('oilpot', M_, ruin=.35)
    e = turned([vessel(prof, K('oilpot', 0xffffff), 130, 128)], 0, 0, 0, (-.030, y, -.018)); X0, Z0 = -.030, -.018
    for s in (-1, 1): e.append((curl([(X0 + s * .024, y + .272, Z0), (X0 + s * .054, y + .276, Z0), (X0 + s * .076, y + .250, Z0), (X0 + s * .076, y + .208, Z0), (X0 + s * .066, y + .200, Z0)], [.0080, .0080, .0080, .0076, .0110], 10, .8, 6), K('glaze', 0x1a1210)))
    e.append((lathe([(.001, .282), (.0180, .282), (.0205, .290), (.0200, .306), (.0165, .312), (.001, .313)][::-1], 28, c=(X0, y, Z0)), K('wood', 0xc09058))); e += [around((X0, y + .2905, Z0), .0310, .0024, AU, 60)]
    bx, bz = .066, .050; bw = [(.001, .012), (.030, .014), (.044, .026), (.050, .036), (.053, .036), (.052, .030), (.044, .016), (.028, .008), (.024, .004), (.026, 0), (.001, 0)]; e.append(vessel(bw, K('clay', 0xb8683a), 60, 72, c=(bx, y, bz))); e.append((lathe([(.001, .0285), (.0455, .0285), (.0455, .0265), (.001, .0265)][::-1], 48, c=(bx, y, bz)), K('gem', 0xc8a824)))
    for i in range(9): a_, r = i * 2.4, .034 * math.sqrt((i + .3) / 9); e.append((put(ball((0, 0, 0), 1, (.0088, .0118, .0088), 3), (bx + math.sin(a_) * r, y + .032 + .004 * (r < .02), bz + math.cos(a_) * r), *[tuple(q_) for q_ in frame((rng.gauss(0, 1), .6, rng.gauss(0, 1)))]), K('fruit', rng.choice((0x5a7a2c, 0x74923a, 0x3a2a44, 0x4a6a28)))))
    def twig(a, b, n, bow_=.02):
        a, b = Vector(a), Vector(b); o = [(curl([a, a.lerp(b, .5) + Vector((0, bow_, .004)), b], [.0032, .0026, .0010], 7), K('wood', 0x7a6a4c))]; d = (b - a).normalized(); sd = d.cross(Vector((0, 0, 1))).normalized()
        for i in range(n):
            t = (i + .7) / (n + .3); q = a.lerp(b, t) + Vector((0, bow_ * 4 * t * (1 - t) * .8, .003)); s = 1 if i % 2 else -1; o += leaf(q, q + (d * .55 + sd * s * .8 + Vector((0, 0, .25))).normalized() * .040, .0068, K('leaf', rng.choice((0x7c9a5a, 0x6a8a4c, 0x90a870))), 0, (0, .25, 1), .10, .0011, 14, 8)
            if i % 3 == 1: p = q + Vector((0, -.010, .008)); o += [(ball(p, .0068, (1, 1.3, 1), 3), K('fruit', rng.choice((0x4a6a28, 0x3a2a44)))), (curl([q, p + Vector((0, .007, 0))], [.0010] * 2, 5), K('wood', 0x7a6a4c))]
        return o
    e += twig((X0 + .040, y + .262, .010), (.118, y + .172, .046), 11, .024); e += twig((-.030, y + .005, .078), (-.136, y + .012, .056), 10, .006); drip = [(X0 + .010, y + .288, Z0 + .031), (X0 + .012, y + .278, Z0 + .0345), (X0 + .014, y + .262, Z0 + .024)]; e.append((curl(drip, [.0040, .0044, .0052], 8), K('gem', 0xd8b428)))
    stood('oil', hug_floor(e), None, tex=2048, fs=1.5)

def log(L_, r, seed, rng, bark=0x6a4c30):
    """a felled log along x, both ends sawn"""
    f = lambda t, a: (L_ * (.5 - t), math.cos(a) * r * (1 + .045 * noise.noise(Vector((math.sin(a) * 1.3, math.cos(a) * 1.3, seed + t * 1.5))) + .055 * abs(noise.noise(Vector((math.sin(a) * 9, math.cos(a) * 9, seed + t * 2.2))))), math.sin(a) * r * (1 + .045 * noise.noise(Vector((math.sin(a) * 1.3, math.cos(a) * 1.3, seed + t * 1.5))) + .055 * abs(noise.noise(Vector((math.sin(a) * 9, math.cos(a) * 9, seed + t * 2.2)))))); vs, fs = loft(f, 26, 60); p = [((vs, fs[:-2]), K('wood', bark))]
    for s in (-1, 1): p.append((put(facing([(.0001, .0008), (r * .32, .0010), (r * .62, .0004), (r * .985, 0), (r * .985, -.004), (.0001, -.004)][::-1], 40), (s * (L_ / 2 + .0002), 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0)), K('wood', 0xd8ac6c)))
    return p
def timber():
    rng = random.Random(8); r = .036; e = []; LG = .285; Y = [F + r + .010, F + r + .010 + r * 1.74, F + r + .010 + r * 3.48]; spots = [(-2 * r, 0), (0, 0), (2 * r, 0), (-r, 1), (r, 1), (0, 2)]; mid = []
    for i, (z, j) in enumerate(spots): L_ = LG * rng.uniform(.93, 1.05); q = r * rng.uniform(.95, 1.0); mid.append((Y[j], z, q)); e += turned(turned(log(L_, q, i * 3.7, rng, rng.choice((0x6a4c30, 0x5a3e26, 0x7a5a3a))), rng.uniform(0, 6), 0, 0), 0, 0, 0, (rng.uniform(-.008, .008), Y[j], z))
    for x in (-.090, .090): e += turned([(box((0, 0, 0), (.022, .012, .20)), OAK)], 0, 0, 0, (x, F + .006, 0))
    for x in (-.070, .072):
        o = [(Y[0] - r - .0030, -2 * r), (Y[0] - r - .0030, 2 * r)] + [(Y[0] + math.sin(t) * (r + .003), 2 * r + math.cos(t) * (r + .003)) for t in np.linspace(-1.2, .52, 5)] + [(Y[2] + math.sin(t) * (r + .003), math.cos(t) * (r + .003)) for t in np.linspace(.52, math.pi - .52, 7)] + [(Y[0] + math.sin(t) * (r + .003), -2 * r + math.cos(t) * (r + .003)) for t in np.linspace(math.pi - .52, math.pi + 1.2, 5)]; o = o[1:] + o[:1]; e += cord([(x + .0014 * math.sin(i), y, z) for i, (y, z) in enumerate(o + o[:1])], .0042, ROPE, 3, 5, 6)
    kn = Vector((-.070, Y[1] + .020, r * 1.86)); e.append((ball(kn, .0095, (1, 1, .9), 2), ROPE)); e += cord([kn, kn + Vector((-.010, -.026, .010)), kn + Vector((-.006, -.054, .014))], .0036, ROPE, 3, 8, 6)
    for x, y, z, d, k in ((.020, Y[2] + r * .92, .010, (.3, 1, .4), 0), (-.040, Y[2] + r * .9, -.006, (-.2, 1, .1), 1)): p = Vector((x, y, z)); e.append((curl([p - Vector(d).normalized() * .006, p + Vector(d).normalized() * .016], [.0075, .0056], 9), K('wood', 0x5a3e26))); e.append((put(facing([(.0001, .0004), (.0052, 0), (.0052, -.002), (.0001, -.002)][::-1], 16), p + Vector(d).normalized() * .0162, *[tuple(q) for q in frame(d)]), K('wood', 0xd8ac6c)))
    ax = []; ax.append((curl([(0, .012, 0), (.004, -.060, .001), (-.002, -.130, 0), (.006, -.170, 0)], [.0078, .0066, .0070, .0084], 10, .75, 6), K('wood', 0x9a6a3a))); q = Clay((-.075, -.045, -.018), (.030, .045, .018), .0012); q.add(Sl((0, 0, 0), (.0150, .0175, .0110), .003), .001).add(Clay.field((-.075, -.045, -.018), (.0, .045, .018), lambda x, y, z: np.maximum(np.maximum(np.abs(y) - (.0140 + .020 * np.clip((-x - .008) / .055, 0, 1) ** 1.6), np.hypot(x + .004, y * .6) - .062), np.abs(z) - .0095 * np.clip((x + .068) / .058, 0.02, 1))), .003); ax.append((lump(q, 3400), K('steel', 0xb4bcc6))); ax += [around((0, .0185, 0), .0088, .0018, BRZ, 30)]
    e += turned(ax, 0, .25, 1.02, (.052, Y[2] + r + .046, .012), 1.0)                                    # somebody left the axe in
    def paint(p, c):
        if kind_of(c) != 'wood': return c
        if c[0] > .8: d = min(math.hypot(p.y - y, p.z - z) for y, z, q in mid); w = .5 + .5 * math.sin((d + .0016 * noise.noise(p * 90)) * 1500); return mix(mix(c, (.52, .30, .13), w * .55 * (.4 + d / r)), (.30, .17, .08), clamp((d - r * .84) * 200))
        return mix(c, (.34, .42, .22), clamp((noise.noise(p * 18) - .12) * 3) * .6)
    stood('timber', e, paint, mid=(0, 0), tex=2048, fs=1.6)

def oxhide(W, D, h, seed, mark=True):
    """an ingot the shape of a stretched hide"""
    c = Clay((-W - .026, -.006, -D - .022), (W + .026, h + .008, D + .022), .0019); ed = lambda x, z: np.maximum(np.abs(x) - (W * .80 + W * .26 * (np.abs(z) / D) ** 2.6), np.abs(z) - (D * .74 + D * .30 * (np.abs(x) / W) ** 2.6)); c.add(Clay.field((-W - .026, -.006, -D - .022), (W + .026, h + .008, D + .022), lambda x, y, z: np.maximum(ed(x, z) + .10 * (y - h / 2), np.abs(y - h / 2) - h / 2 + .0025) - .0025), .002)
    if mark:                                                                                          # stamped with a helmet
        for q in ([(-.018, .012), (-.018, -.006), (-.008, -.020), (.010, -.020), (.020, -.006), (.020, .010), (.008, .012), (.004, .002), (-.002, .004), (-.004, .014), (-.018, .012)], [(-.020, -.014), (-.006, -.029), (.014, -.028), (.026, -.010)]): c.line([(x * 1.1, h, z * 1.1) for x, z in q], .0024, -.0040, 2, False)
    c.push((W * .4, h, D * .2), (.03, .02, .03), -.0022); c.push((-W * .5, h, -D * .4), (.025, .02, .02), -.0020)
    for i in range(16): r = random.Random(seed * 31 + i); c.push((r.uniform(-W, W), h, r.uniform(-D, D)), (r.uniform(.003, .008),) * 3, -r.uniform(.0006, .0016))
    c.rough(.024, .0014, seed, 4); return lump(c, 6500)
def ingots():
    e = []; h = .0235; W, D = .104, .066; g = [oxhide(W, D, h, s) for s in (1, 2)]; y = F; cols = (0xb87838, 0xc88844, 0xa86a30, 0xd09850, 0xbc7c3c)
    for i in range(5): e += turned([(g[i % 2], K('bronze', cols[i]))], .0 + .012 * (i % 2), (.04, .24, -.10, .12, -.22)[i], .010 * (-1) ** i, ((.0, .004, -.006, .003, -.002)[i], y, (.0, -.004, .003, .002, .0)[i] - .006)); y += h - .0008
    e += turned([(g[0], K('bronze', 0x8a5428))], .95, .0, .0, (.012, F + .062, .082), .86); rng = random.Random(3)
    for s in (0, 1): a = .12 if s else .12; x = (-.050, .050)[s]; e += cord([(x, F + .001, .066), (x * 1.02, F + .06, .064), (x, y - .004, .062), (x, y + .003, .040), (x, y + .003, -.050), (x, y - .006, -.076), (x, F + .05, -.080), (x, F + .002, -.078)], .0038, ROPE, 3, 7, 6)
    e += heap([(-.108, F, .092, .1), (-.082, F, .104, .25), (.122, F, .070, .1)], rng, .0150); stood('ingots', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.6)

def salt():
    rng = random.Random(19); SK, WT = K('cloth', 0xc0a074), K('marble', 0xffffff); y0 = F; lo, hi = (-.135, F - .006, -.120), (.135, F + .250, .125); c = Clay(lo, hi, .0022); R = lambda y: np.interp(y, [F, F + .020, F + .070, F + .120, F + .165, F + .190, F + .22], [.088, .102, .106, .096, .078, .080, .086]).astype(np.float32); fold = lambda x, y, z: 1 + .030 * np.sin(np.arctan2(x, z) * 9 + 1.5 * np.sin(y * 30)) * np.clip((y - F - .06) / .11, 0, 1) + .018 * np.sin(np.arctan2(x, z) * 5 + y * 40)
    c.add(Clay.field(lo, hi, lambda x, y, z: np.maximum(np.maximum(np.hypot(x, z * 1.10) / fold(x, y, z) - R(y), y - F - .192 - .006 * np.sin(np.arctan2(x, z) * 6)), F - y) * .8), .002); c.cut(Clay.field(lo, hi, lambda x, y, z: np.maximum(np.hypot(x, z * 1.10) / fold(x, y, z) - R(y) + .0060, F + .060 - y) * .8), .002); c.add(Clay.field(lo, hi, lambda x, y, z: np.hypot(np.hypot(x, z * 1.10) / fold(x, y, z) - R(y) - .002, y - F - .186 - .006 * np.sin(np.arctan2(x, z) * 6)) - .0085), .005)              # its rim is rolled down
    for a, y in ((.4, .03), (1.5, .05), (-.8, .04), (-2, .05), (2.6, .03), (3.6, .06)): c.crease([(math.sin(a + d) * .11, F + y + h, math.cos(a + d) * .10) for d, h in ((-.35, .012), (-.1, 0), (.15, .006), (.4, -.008))], .0060, .0075, .5, 6, .003)
    c.rough(.040, .0024, 3, 3); e = [(lump(c, 20000), SK)]; s = Clay((-.10, F + .13, -.10), (.10, F + .27, .10), .0021); s.add(Clay.field((-.10, F + .13, -.10), (.10, F + .27, .10), lambda x, y, z: np.maximum((y - F - .172 - .062 * np.clip(1 - np.hypot(x, z * 1.08) / .084, 0, 1) ** .85) * .72, np.hypot(x, z * 1.10) - .0765)), .003); s.rough(.012, .0034, 8, 4); e.append((lump(s, 12000), WT))
    def crystals(n, f, r0=.0022, r1=.0052): return [(box(f(), (rng.uniform(r0, r1),) * 3, rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)), K('gem', 0xf0f6fa) if rng.random() < .35 else WT) for _ in range(n)]
    top = lambda x, z: s.snap((x, F + .2, z), (0, 1, 0), .06)[1]
    def in_(): a, r = rng.uniform(0, 6.28), .070 * math.sqrt(rng.random()); x, z = math.sin(a) * r, math.cos(a) * r * .9; return (x, top(x, z) + .001, z)
    e += crystals(95, in_); g = Clay((-.02, F - .004, .06), (.140, F + .040, .145), .0020); g.add(Clay.field((-.02, F - .004, .06), (.14, F + .04, .145), lambda x, y, z: np.maximum((y - F - .024 * np.clip(1 - np.hypot((x - .062) / .056, (z - .100) / .032), 0, 1) ** .8) * .7, F - y)), .002); g.rough(.010, .0026, 4, 4); g.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .001); e.append((lump(g, 4200), WT))
    e += crystals(46, lambda: (rng.uniform(.004, .122), F + rng.uniform(.001, .006), .100 + rng.uniform(-.026, .032)), .0020, .0045)
    e += [(loop((0, F + .158 + j * .0048, 0), .0830 - .0008 * j, .0030, (.02 * (-1) ** j, 1, .02), 70, 6), ROPE) for j in range(3)]; kn = Vector((-.020, F + .163, .080)); e.append((ball(kn, .0090, (1.1, .9, .9), 2), ROPE)); e += cord([kn, kn + Vector((-.014, -.030, .012)), kn + Vector((-.010, -.062, .016))], .0030, ROPE, 2, 8, 6) + cord([kn, kn + Vector((.012, -.026, .012)), kn + Vector((.016, -.048, .016))], .0030, ROPE, 2, 8, 6)
    sc = []; q = Clay((-.032, -.020, -.040), (.032, .026, .046), .0013); q.add(E((0, .004, .004), (.0245, .0170, .0330)), .002); q.cut(E((0, .0150, .008), (.0205, .0190, .0290)), .002); q.cut(Sl((0, .030, 0), (.1, .018, .1), .001), .002); sc.append((lump(q, 2600), PINE)); sc.append((curl([(0, .004, -.026), (0, .014, -.052), (0, .026, -.078)], [.0070, .0056, .0066], 9), PINE)); e += turned(sc, .45, 2.65, .10, (.022, F + .236, .018)); stood('salt', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.6)

def block(w, h, d, seed, veins=0xf0ece6, chip=6):
    c = Clay((-w - .008, -h - .008, -d - .008), (w + .008, h + .008, d + .008), .0021); c.add(Sl((0, 0, 0), (w, h, d), .0032), .001); rng = random.Random(seed)
    for i in range(chip): s = [rng.choice((-1, 1)) for _ in range(3)]; k = rng.randrange(3); p = [s[0] * w, s[1] * h, s[2] * d]; p[k] *= rng.uniform(-.8, .8); c.cut(E(tuple(p), (rng.uniform(.005, .012), rng.uniform(.005, .011), rng.uniform(.005, .012)), (rng.uniform(0, 3), rng.uniform(0, 3), 0)), .002)
    for i in range(7): x0 = -w + (i + .5) / 7 * 2 * w; [c.line([(x0 + rng.uniform(-.004, .004) + .006, h * .7, sg * d), (x0 + rng.uniform(-.004, .004) - .006, -h * .7, sg * d)], .0026, -.0016) for sg in (-1, 1)]      # marks of the point chisel
    c.rough(.030, .0011, seed, 3); return [(lump(c, 7000), K('marble', veins))]
def marble():
    e = turned(block(.120, .042, .080, 1, 0xf2eee8), 0, .04, 0, (0, F + .042 + .012, 0)); e += turned(block(.074, .036, .062, 2, 0xe8e2d8), 0, -.16, 0, (-.034, F + .012 + .084 + .036, -.006))
    dr = [(lathe([(.001, 0), (.046, 0), (.047, .002), (.047, .058), (.046, .060), (.001, .060)], 60, .075, 16), K('marble', 0xf6f2ea)), (lathe([(.001, .0595), (.0100, .0595), (.0100, .0560), (.001, .0560)], 20), K('wood', 0x4a3018))]; e += turned(dr, 0, .2, 0, (.070, F + .012 + .084, .010)); e += turned(block(.040, .026, .040, 4, 0xdcd4c8, 4), 0, .5, 0, (-.040, F + .012 + .084 + .072 + .026, -.004))
    for x in (-.078, .078): e.append((tube([(x, F + .0062, -.100), (x, F + .0062, .100)], [.0062] * 2, 12), OAK))                                                                       # rolled here on logs
    y = F + .012 + .084; IRN = K('iron', 0x7a8088)
    for s in (-1, 1): e.append((strap([(s * .108, y - .030, .0815), (s * .108, y + .0022, .0815), (s * .108, y + .0022, .062)], (.012, 0, 0), .0034, 4, .2), IRN)); e.append(rivet((s * .108, y - .016, .0838), (0, 0, 1), .0030, IRN))
    a = Vector((-.050, y - .020, .083)); X_ = -.034; q = [(X_ + .010, y - .086, .084), (X_ + .010, y + .0, .086), (X_ + .012, y + .040, .064), (X_ + .008, y + .078, .052), (X_ + .006, y + .080, -.050), (X_ + .010, y + .030, -.074), (X_ + .010, y - .006, -.085), (X_ + .010, y - .084, -.084)]; e += cord(q, .0040, ROPE, 3, 7, 6); rng = random.Random(4)
    for i in range(16): x, z = rng.uniform(-.13, .13), rng.uniform(.090, .112); r = rng.uniform(.0025, .0080); e.append((blob((x, F + r * .45, z), r, i, .32, 2.3, 2, (1.4, .7, 1)), K('marble', 0xeee8de)))
    ch = [(lathe([(.001, .118), (.0070, .117), (.0074, .110), (.0056, .104), (.0050, .030), (.0060, .012), (.0010, .010)][::-1], 20), BRZ), (box((0, .006, 0), (.0135, .016, .0026)), BRZ)]; e += turned(ch, 1.30, .9, .0, (.034, F + .009, .096)); wd = [(plate([(-.016, 0), (.016, 0), (.016, .012), (-.016, .002)], .020, -.01), PINE)]; e += turned(wd, 0, 0, 0, (.040, y - .0004, .064)); stood('marble', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.6)

def ore():
    rng = random.Random(23); ST, SV = K('stone', 0x54505a), K('silver', 0xe4ecf4); spots = [((0, -.130, 0), (.098, .080, .078)), ((-.052, -.168, .020), (.066, .050, .062)), ((.058, -.166, .012), (.062, .054, .060)), ((.012, -.070, -.012), (.062, .062, .054)), ((-.018, -.010, -.010), (.036, .042, .034))]; c = Clay((-.150, F - .004, -.110), (.150, .062, .110), .0024)
    for p, r in spots:                                                                               # each one broken off along flat faces
        ns = [Vector((math.cos(i * 2.4 + rng.gauss(0, .3)) * math.sqrt(max(0, 1 - h * h)), h, math.sin(i * 2.4 + rng.gauss(0, .3)) * math.sqrt(max(0, 1 - h * h)))).normalized() for i, h in ((i, 1 - 2 * (i + .5) / 15) for i in range(15))]; ds = [rng.uniform(.74, .96) for _ in ns]; k = min(r)
        c.add(Clay.field(tuple(p[j] - r[j] * 1.25 for j in range(3)), tuple(p[j] + r[j] * 1.25 for j in range(3)), lambda x, y, z, p=p, r=r, ns=ns, ds=ds, k=k: np.maximum.reduce([((x - p[0]) / r[0] * n.x + (y - p[1]) / r[1] * n.y + (z - p[2]) / r[2] * n.z - d) * k for n, d in zip(ns, ds)])), .006)
    c.rough(.022, .0034, 3, 4); c.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .002); veins = [[(-.10, -.10), (-.060, -.120), (-.020, -.085), (.020, -.100), (.052, -.060)], [(-.020, -.085), (-.030, -.040), (-.006, .004), (-.014, .030)], [(.020, -.100), (.040, -.140), (.086, -.150), (.110, -.180)], [(-.060, -.120), (-.080, -.160), (-.060, -.200)], [(.0, -.150), (.012, -.176), (-.004, -.205)]]; vs_ = []
    for v in veins:
        q, _ = spline([(x, y, 0) for x, y in v], [0] * len(v), 6); P = [Vector(c.snap((x + rng.uniform(-.004, .004), y + rng.uniform(-.003, .003), 0), (0, 0, 1), .14)) for x, y, _ in q]; c.crease([tuple(p) for p in P], .0070, .0080, .2, 2); vs_.append(P)
    e = [(lump(c, 17000), ST)]
    for P in vs_:                                                                                    # the silver swells out of the cracks
        g = Clay(tuple(np.min([p[:] for p in P], 0) - .02), tuple(np.max([p[:] for p in P], 0) + .02), .0017); [g.add(E(tuple(p + Vector((0, 0, -.004))), (rng.uniform(.0060, .0105), rng.uniform(.0055, .0095), rng.uniform(.0060, .0090))), .004) for p in P]; g.rough(.012, .0032, 5, 3); e.append((lump(g, 2600), SV))
    for d, k in (((-.5, .5, .8), .030), ((.65, .15, .8), .034), ((.15, .85, .5), .030), ((-.8, -.1, .6), .028), ((.3, -.3, .9), .024)):
        n0 = Vector(d).normalized(); p = Vector(c.snap((0, -.11, 0), tuple(n0), .22))
        for j in range(6): n = (n0 + Vector((rng.gauss(0, .42), rng.gauss(0, .42), rng.gauss(0, .42)))).normalized(); h = k * rng.uniform(.5, 1.0); w = h * rng.uniform(.20, .30); X, Y, Z = frame(n); o = p + X * rng.uniform(-.010, .010) + Y * rng.uniform(-.010, .010) - n * .006; e.append((put(lathe([(.001, 0), (w, 0), (w * 1.05, h * .72), (.0005, h)], 3), o, X, n, Y), SV))
    for x, z, r in ((-.112, .086, .0150), (-.082, .104, .0110), (.098, .092, .0170), (.128, .060, .0110), (.050, .110, .0100), (.004, .108, .0130)): e.append((blob((x, F + r * .62, z), r, x * 77, .30, 2.0, 3, (1.2, .85, 1)), SV if r > .0105 else ST))
    pk = [(curl([(0, -.10, 0), (.002, 0, 0), (0, .105, 0)], [.0076, .0066, .0076], 10, .8, 6), PINE), (curl([(-.074, .078, 0), (-.040, .097, 0), (0, .102, 0), (.040, .097, 0), (.074, .078, 0)], [.0010, .0066, .0095, .0066, .0010], 9, .9, 6), K('iron', 0x9aa2ac)), (box((0, .101, 0), (.024, .020, .020)), K('iron', 0x9aa2ac))]; e += turned(pk, -.42, .25, .55, (.092, -.110, .066), 1.0)
    stood('ore', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.6)

STATUES = {'gboots': 0, 'ggrapes': 1, 'gowl': 2, 'gbow': 3, 'ghelm': 4, 'gtrident': 5, 'gbolt': 6, 'gfork': 7}
def build(part): statue(STATUES[part], part) if part in STATUES else globals()[part]()
