# The other sixteen relics of January 2027: Lucky Find, Nepenthe, Spilled Wine, Pythagoras' Star, Painted Vase, Ostrakon, Tooth Necklace, Cadmus' Teeth,
# First Blood, Antikythera Machine, Steam Engine, Ixion's Wheel, Dung Beetle, Key to the Underworld, Scroll of the Dead and Mason's Chisel.
# Parts that move in the game are models of their own; the points they turn round are written next to them and repeated in STIR in game.js.
from relics_symbols import *
from relics_hades import femur, runes, chain as _c, run, oval
import room
from shapes import chain
BLOOD, WINE, BLK, DK = K('liquid', 0x5e0509), K('liquid', 0x6a0a20), K('blackiron', 0x4a4e58), K('stone', 0x4c4852)
def field(lo, hi, f): return Clay.field(lo, hi, f)
def grad(c, p, e=.004):
    """which way is out of the clay at p"""
    P = np.array([[p[0] + (e if i == j else 0) * s, p[1] + (e if i == 1 and j == 1 else 0) * s, p[2] + (e if i == 2 and j == 2 else 0) * s] if False else [p[k] + (e * s if k == j else 0) for k in range(3)] for j in range(3) for s in (1, -1) for i in (0,)], np.float32); d = c.at(P); return Vector((d[0] - d[1], d[2] - d[3], d[4] - d[5])).normalized()
CHIP = {}
def chip(r=.0165, t=.0020):
    if (r, t) not in CHIP: CHIP[(r, t)] = lathe([(.0001, -t), (r * .76, -t), (r * .82, -t * 1.5), (r * .97, -t * 1.4), (r, -t * .7), (r, t * .7), (r * .97, t * 1.4), (r * .82, t * 1.5), (r * .76, t), (.0001, t)], 13)
    return CHIP[(r, t)]
def lay_coin(p, n, rng, r=.0165, col=None): X, Z_, N = frame(n, (.13, 0, 1)); return put(chip(r), p, X, N, Z_), col or rng.choice((AU, AU, AU, OLD))
def pouch(H, R, folds=11, wall=.0055, seed=3, vox=.0021, flat=1.0, mouth=1.0):
    """a drawstring bag standing at 0, H tall and R fat, open at the top"""
    m = R * 1.35; lo, hi = (-m, -.006, -m), (m, H + .02, m); c = Clay(lo, hi, vox); ys = [H * q for q in (0, .08, .28, .50, .68, .78, .84, .92, 1.0)]; rs = [R * q for q in (.70, .92, 1.0, .93, .70, .50, .49, .62 * mouth, .74 * mouth)]; rad = lambda y: np.interp(y, ys, rs).astype(np.float32)
    fo = lambda x, y, z: 1 + .085 * np.sin(np.arctan2(x, z) * folds + .8 * np.sin(y * 26)) * np.clip((y - H * .45) / (H * .30), 0, 1) + .022 * np.sin(np.arctan2(x, z) * 4 + y * 38 + seed); top = lambda x, z: H + .006 * np.sin(np.arctan2(x, z) * folds * .5 + 1)
    c.add(field(lo, hi, lambda x, y, z: np.maximum(np.maximum(np.hypot(x, z * flat) / fo(x, y, z) - rad(y), y - top(x, z)), -y) * .75), .003); c.cut(field(lo, hi, lambda x, y, z: np.maximum(np.hypot(x, z * flat) / fo(x, y, z) - rad(y) + wall, H * .45 - y) * .75), .002)
    for a, h in ((.3, .22), (1.4, .34), (-.9, .26), (2.4, .30), (3.6, .22), (4.8, .36)): c.crease([(math.sin(a + d) * R * 1.02, H * h + q, math.cos(a + d) * R * 1.02 / flat) for d, q in ((-.30, .010), (-.08, 0), (.16, .005), (.36, -.009))], .0056, .0062, .5, 6, .002)
    c.rough(.03, .0016, seed, 3); return c

def find():
    rng = random.Random(41); LE, CO = K('leather', 0x8a4a22), K('leather', 0x3a1c0e); H, R = .235, .108; c = pouch(H, R, 12, .0060, 4); b = [(lump(c, 17000), LE)]
    b += [(loop((0, H * .81 + j * .0052, 0), R * .515 + .003, .0033, (.03 * (-1) ** j, 1, .02), 70, 6), CO) for j in range(2)]; kn = Vector((-.012, H * .82, R * .56)); b.append((ball(kn, .0100, (1.1, .9, .9), 2), CO))
    for d, L_ in ((-1, .070), (1, .056)): p = [kn, kn + Vector((d * .018, -.012, .014)), kn + Vector((d * .026, -.036, .034)), kn + Vector((d * .030, -L_, .044))]; b += cord(p, .0030, CO, 2, 8, 6) + [(ball(p[-1], .0068, sub=2), AU)]
    b += stitches([(math.sin(a) * R * 1.0, H * .45 + .02 * math.cos(a * 2), math.cos(a) * R * 1.0) for a in np.linspace(1.75, 2.9, 14)], .010, .006, .0011, K('rope', 0xe0c898))
    rx, rz = .10, -.36; spin_ = lambda ps, o=(0, 0, 0): turned(ps, rx, 0, rz, o); m_ = Euler((rx, 0, rz), 'XYZ').to_matrix(); sit = F + .004 - min((m_ @ Vector((math.sin(a) * R * .8, 0, math.cos(a) * R * .8))).y for a in np.linspace(0, 6.28, 40)) - .014; O = Vector((-.036, sit, -.020)); W = lambda p: m_ @ Vector(p) + O; e = turned(b, rx, 0, rz, O)
    for i in range(46): a, q = i * 2.4, math.sqrt((i + .4) / 46); r = q * R * .60; e.append(lay_coin(W((math.sin(a) * r, H * .93 + .030 * (1 - q * q) + rng.uniform(-.003, .003), math.cos(a) * r)), (rng.gauss(.30, .28), 1, rng.gauss(.1, .28)), rng))              # full to the brim
    for i in range(15):                                                                              # slid down over its fat side
        t = i / 14; a = 1.25 + rng.uniform(-.55, .55); y = H * (.74 - .30 * t); p = Vector(c.snap((math.sin(a) * .02, y, math.cos(a) * .02), (math.sin(a), 0, math.cos(a)), R * 1.25)); n = grad(c, p); e.append(lay_coin(W(p) + (m_ @ n) * .0028, m_ @ (n + Vector((rng.gauss(0, .08),) * 3)), rng))
    pile = lambda x, z: .046 * max(0, 1 - ((x - .098) / .070) ** 2 - ((z - .052) / .066) ** 2)
    for i in range(120):
        a, q = i * 2.4, math.sqrt((i + .3) / 120); x, z = .098 + math.sin(a) * .066 * q, .052 + math.cos(a) * .062 * q
        for h in np.arange(0, max(.004, pile(x, z)), .0062)[-2:]: e.append(lay_coin((x, F + .0032 + h, z), (rng.gauss(0, .16) + (x - .098) * 3 * (h > 0), 1, rng.gauss(0, .16) + (z - .052) * 3 * (h > 0)), rng))
    for x, z in ((-.004, .106), (-.050, .104), (.036, .128), (-.086, .082), (.148, -.012), (.146, .100)): e.append(lay_coin((x, F + .0032, z), (0, 1, 0), rng))
    e.append((put(chip(), (.020, F + .0155, .112), (.94, 0, .34), (-.33, .10, .93), (0, 1, .02)), AU)); stood('find', hug_floor(e), None, mid=(.018, .03), tex=2048, fs=1.5)

def poppy(c, n, r, rng, col=0xd81820, open_=.55):
    """a wild poppy: two crumpled petals inside two others, black heart, a ring of stamens"""
    X, Y, N = frame(n); c = Vector(c); out = []; at = lambda x, y, h: c + X * x + Y * y + N * h; a0 = rng.uniform(0, 3)
    for i in range(6):
        big = i < 3; a1 = a0 + i * math.tau / 3 + (0 if big else math.pi / 3); R_ = r * (1.0 if big else .86); lift = open_ + (0 if big else .16); s = rng.uniform(0, 9); wide = 1.16
        def f(u, v, a1=a1, R_=R_, lift=lift, s=s, wide=wide):
            v = v * 2 - 1; a = a1 + v * wide * (.30 + .70 * min(1, u * 1.6)); q = R_ * (.06 + .94 * u * (1 - .16 * v * v * u)); h = R_ * (lift * u ** 1.8 + .09 * u * u * math.sin(v * 8 + s) + .05 * u * math.sin(v * 17 + s * 2)) + (0 if big else .0016); return at(math.sin(a) * q, math.cos(a) * q, h)
        out.append((grid_shell(f, 12, 18, .0009), K('leaf', mix(hexc(col), hexc(0xff5030), rng.uniform(0, .35)))))
        def d(u, v, f=f): return f(u * .34, v) + N * .0009
        out.append((grid_shell(d, 4, 10, .0005), K('leaf', 0x1a0a14)))
    out += [(put(ball((0, 0, 0), 1, sub=2), at(0, 0, r * .10), X * r * .15, Y * r * .15, N * r * .17), K('leaf', 0x9ab060)), (put(ball((0, 0, 0), 1, sub=2), at(0, 0, r * .25), X * r * .13, Y * r * .13, N * r * .04), K('leaf', 0x4a5a24))]
    for i in range(22): a = i / 22 * math.tau + rng.uniform(-.1, .1); q = r * rng.uniform(.24, .36); t = at(math.sin(a) * q, math.cos(a) * q, r * rng.uniform(.18, .28)); out += [(tube([at(math.sin(a) * r * .10, math.cos(a) * r * .10, r * .05), t], [.0006, .0005], 5), K('leaf', 0x2a1020)), (ball(t, .0015, (1, 1, 1), 1), K('cloth', 0x14080e))]
    return out
def pod(c, n, r):
    X, Y, N = frame(n); c = Vector(c); g = K('leaf', 0x8aa868); out = [(put(lathe([(.001, -1.05), (.30, -1.0), (.42, -.85), (.80, -.50), (1.0, 0), (.86, .55), (.52, .84), (.44, .92), (.001, .94)][::-1], 24, .05, 9), c, X * r, N * r, Y * r), g), (put(lathe([(.001, .92), (.74, .98), (.80, 1.04), (.70, 1.10), (.001, 1.16)][::-1], 24, .16, 10), c, X * r, N * r, Y * r), K('leaf', 0xa89c60))]; return out
def nepenthe():
    rng = random.Random(17); prof = [(.034, .118), (.036, .140), (.043, .152), (.050, .160), (.053, .156), (.052, .149), (.045, .143), (.046, .136), (.060, .126), (.071, .108), (.073, .080), (.069, .050), (.058, .026), (.050, .015), (.050, .010), (.056, .006), (.055, 0), (.001, 0)]; M_ = np.ones((1024, 2048), np.float32); q = arc_rows(prof, 1023); lip = int(np.argmax(q[:, 1])); row = lambda h: lip + int(np.argmax(q[lip:, 1] < h)); a, b = row(.110), row(.042); M_[a:b] = 0; n = b - a; Y, X = np.mgrid[0:n, 0:2048].astype(np.float32); v = Y / n
    for i in range(7):                                                                               # poppy heads painted round its belly
        u = ((X / 2048 * 7 - i - .5 + 3.5) % 7 - 3.5) * 1.05; M_[a:b][(np.hypot(u, (v - .36) * 1.05) < .17)] = 1; M_[a:b][(np.abs(v - .17) < .030) & (np.abs(u) < .13)] = 1; M_[a:b][(np.abs(u - .05 * np.sin(v * 6)) < .016) & (v > .36) & (v < .96)] = 1; M_[a:b][np.hypot(u, (v - .36) * 1.05) < .05] = 0
        for s in (-1, 1): p_, q_ = (u - s * .15) * .7 + (v - .74) * s * -.7, (u - s * .15) * s * .7 + (v - .74) * .7; M_[a:b][(p_ / .055) ** 2 + (q_ / .17) ** 2 < 1] = 1
    for h0, h1 in ((.120, .1165), (.036, .0325), (.028, .0255)): M_[row(h0):row(h1)] = 0
    room.pottery('medjar', M_, ruin=.3); jx, jz = -.022, -.012; e = turned([vessel(prof, K('medjar', 0xffffff), 120, 110)], 0, 0, 0, (jx, F, jz))
    cl = Clay((-.075, .132, -.075), (.075, .205, .075), .0017); ca = lambda x, z: np.arctan2(x, z); cl.add(field((-.075, .132, -.075), (.075, .205, .075), lambda x, y, z: np.maximum(np.maximum(np.hypot(x, z) - np.interp(y, (.138, .146, .150, .156, .164), (.072, .058, .0495, .0555, .0560)).astype(np.float32) * (1 + .10 * np.sin(ca(x, z) * 13) * np.clip((.152 - y) / .012, 0, 1)), y - .1665 - .010 * np.clip(1 - (np.hypot(x, z) / .052) ** 2, 0, 1)), .137 + .004 * np.sin(ca(x, z) * 5) - y) * .7), .002)
    cl.cut(field((-.075, .13, -.075), (.075, .205, .075), lambda x, y, z: np.maximum(np.hypot(x, z) - np.interp(y, (.138, .146, .150, .156), (.068, .054, .0455, .0515)).astype(np.float32), y - .153) * .7), .002); cl.rough(.016, .0010, 4, 3); e += turned([(lump(cl, 7000), K('cloth', 0xe6d6b0))], 0, 0, 0, (jx, F, jz)); e += [(loop((jx, F + .1490 + j * .0034, jz), .0508, .0021, (.02, 1, .02 * (-1) ** j), 60, 6), K('rope', 0xa03a2a)) for j in range(2)]
    kn = Vector((jx + .010, F + .151, jz + .0535)); e += [(ball(kn, .0052, sub=2), K('rope', 0xa03a2a))] + cord([kn, kn + Vector((-.010, -.018, .012)), kn + Vector((-.008, -.044, .021))], .0018, K('rope', 0xa03a2a), 2, 8, 6) + cord([kn, kn + Vector((.012, -.014, .011)), kn + Vector((.016, -.032, .018))], .0018, K('rope', 0xa03a2a), 2, 8, 6)
    ST = K('leaf', 0x5a8238); tie = Vector((.058, F + .080, .030))
    heads = [((.112, F + .226, .040), (.35, .45, .82), .043, 0), ((.046, F + .262, -.004), (.0, .50, .86), .046, 0), ((.082, F + .172, .082), (.25, .20, .95), .040, 0), ((.136, F + .160, -.006), (.3, 1, .1), .0150, 1), ((-.008, F + .238, -.040), (-.2, 1, .1), .0165, 1)]
    for (p, n, r, isp) in heads:
        p, n = Vector(p), Vector(n).normalized(); base = tie + Vector((rng.uniform(-.005, .005), -.066, rng.uniform(-.004, .008))); e.append((curl([base, tie + Vector((rng.uniform(-.006, .006), 0, rng.uniform(-.004, .004))), tie.lerp(p, .62) + Vector((.0, .030, -.008)), p - n * r * .5, p - n * r * .02], [.0026, .0026, .0023, .0021, .0021], 7, 1, 6), ST)); e += pod(p, n, r) if isp else poppy(p, n, r, rng, rng.choice((0xd81820, 0xe02a18, 0xc81028)))
    e += [(loop(tie + Vector((0, h, 0)), .0098, .0021, (.1, 1, .1), 30, 6), ROPE) for h in (-.003, .001, .005)]
    e += cord([tie + Vector((-.009, .002, .003)), (jx + math.sin(1.0) * .076, F + .088, jz + math.cos(1.0) * .076), (jx + math.sin(.2) * .076, F + .092, jz + math.cos(.2) * .0765), (jx + math.sin(-.9) * .0762, F + .090, jz + math.cos(-.9) * .0762), (jx + math.sin(-2.2) * .0762, F + .090, jz + math.cos(-2.2) * .0762), (jx + math.sin(2.7) * .0762, F + .090, jz + math.cos(2.7) * .0762), (jx + math.sin(1.7) * .076, F + .088, jz + math.cos(1.7) * .076), tie + Vector((-.006, .002, -.007))], .0021, ROPE, 2, 7, 6)
    for a, b, w in (((.060, F + .030, .040), (.120, F + .026, .070), .018), ((.054, F + .026, .044), (.040, F + .012, .108), .018)): e += leaf(a, b, w, K('leaf', 0x6a9444), 0, (0, .8, .6), .16, .0012, 24, 8, 5, .4)
    sp = [(put(lathe([(.001, -.0070), (.5, -.0060), (.88, -.002), (1.0, .003), (.93, .0038), (.80, .0005), (.45, -.0030), (.001, -.0040)], 30), (0, .0085, 0), (.020, 0, 0), (0, 1, 0), (0, 0, .026)), K('wood', 0xb08048)), (curl([(0, .009, -.022), (.001, .0100, -.056), (0, .0085, -.096)], [.0038, .0032, .0044], 9), K('wood', 0xb08048)), (put(ball((0, 0, 0), 1, sub=3), (0, .0095, .002), (.0145, 0, 0), (0, .0052, 0), (0, 0, .019)), K('cloth', 0x5a3a24))]; e += turned(sp, 0, 1.95, 0, (-.078, F + .0015, .088)); stood('nepenthe', hug_floor(e), None, mid=(.012, .02), tex=2048, fs=1.5)

def spill():
    rng = random.Random(9); CUP = K('gold', 0xe8b23c); prof = [(.001, .062), (.020, .064), (.040, .074), (.054, .096), (.060, .125), (.0655, .152), (.0685, .1555), (.0700, .152), (.0655, .125), (.0590, .094), (.044, .068), (.024, .054), (.0100, .047), (.0085, .036), (.0145, .030), (.0085, .024), (.0110, .014), (.030, .008), (.043, .004), (.043, 0), (.001, .003)]; q = [vessel(prof, CUP, 130, 110)]; R_ = lambda y: float(np.interp(y, [.054, .068, .094, .125, .152], [.024, .044, .0590, .0655, .0700]))
    q += [around((0, y, 0), R_(y) + .0005, w, c_, 90) for y, w, c_ in ((.142, .0022, OLD), (.137, .0014, AU), (.092, .0020, OLD))]; q += [rivet((math.sin(a) * R_(.1145), .1145, math.cos(a) * R_(.1145)), (math.sin(a), -.1, math.cos(a)), .0088, K('gem', (0xc0182c, 0x1a8a5a)[i % 2])) for i, a in enumerate(np.arange(10) / 10 * math.tau)]
    q += [(put(hoopish((0, 0, 0), .0095, .0016), (math.sin(a) * (R_(.1145) + .0005), .1145, math.cos(a) * (R_(.1145) + .0005)), (math.cos(a), 0, -math.sin(a)), (0, 1, 0), (math.sin(a), 0, math.cos(a))), OLD) for a in np.arange(10) / 10 * math.tau]
    q += [(tube([(math.sin(a) * R_(y) * 1.004, y, math.cos(a) * R_(y) * 1.004) for y in np.linspace(.058, .088, 6)], [.0016, .0028, .0034, .0034, .0028, .0012], 6), OLD) for a in np.arange(16) / 16 * math.tau]
    for s in (-1, 1): q.append((curl([(0, .070, s * .046), (0, .078, s * .074), (0, .110, s * .096), (0, .146, s * .094), (0, .152, s * .078), (0, .140, s * .068)], [.0052, .0056, .0056, .0052, .0046, .0046], 9, 1, 6), CUP))
    g = turned(turned(q, 0, 0, -1.40), 0, -.50, 0); y = low(g); g = turned(g, 0, 0, 0, (-.118, F - y + .0035, -.030)); d = Vector((math.cos(.50), 0, math.sin(.50))); lipc = Vector((-.118, 0, -.030)) + d * .150; e = g
    c = Clay((-.150, F - .004, -.120), (.180, F + .070, .160), .0021); edge = lambda x, z: np.hypot((x - .040) / .118, (z - .040) / .094) + .10 * np.sin(np.arctan2(z - .04, x - .04) * 5 + 1) + .07 * np.sin(np.arctan2(z - .04, x - .04) * 3 - .6) + .03 * np.sin(np.arctan2(z - .04, x - .04) * 11)
    c.add(field((-.15, F - .004, -.12), (.18, F + .012, .16), lambda x, y, z: np.maximum(y - F - .0072 * np.clip((1 - edge(x, z)) * 9, 0, 1) ** .5 - .0008 * np.sin(x * 110 + z * 60), (edge(x, z) - 1) * .06) * .8), .001)
    c.add(Pa([tuple(lipc - d * .060 + Vector((0, F + .013, 0))), tuple(lipc - d * .02 + Vector((0, F + .011, 0))), tuple(lipc + d * .012 + Vector((0, F + .008, 0))), tuple(lipc + d * .052 + Vector((0, F + .003, 0)))], [.012, .017, .022, .014], 7, (1.3, .55, 1.3)), .010)
    for x, z, r in ((.166, .092, .0090), (.158, -.050, .0070), (-.052, .142, .0085), (.100, .148, .0060), (-.095, .098, .0100), (-.112, .080, .0050)): c.add(E((x, F, z), (r, .0045, r * .9)), .001)
    c.rough(.05, .0006, 3, 2); c.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .001); e.append((lump(c, 13000), WINE)); gr = [((.092, .070), 0), ((.108, .058), 1), ((.100, .084), 2), ((-.018, .112), 3)]; e += [(ball((x, F + .0135, z), .0135, (1, 1.04, 1), 3), K('fruit', (0x5a1c84, 0x6a2496, 0x4a1870, 0x7030a0)[k])) for (x, z), k in gr]; e += vine_like((.120, F + .010, .046), (.166, F + .016, .010), .036, rng) + [(curl([(.104, F + .020, .070), (.114, F + .024, .052), (.124, F + .012, .044)], [.0018, .0020, .0018], 6), K('wood', 0x6a4a2c))]
    stood('spill', hug_floor(e), None, mid=(.015, .015), tex=2048, fs=1.5)

def star():
    R, H, T0 = .150, .036, .0075; r = R * math.sin(math.radians(18)) / math.sin(math.radians(54)); ri = r * math.cos(math.radians(36)) ; nx, ny = math.cos(math.radians(72)), math.sin(math.radians(72)); ap = R * nx; lo, hi = (-R - .01, -R - .01, -.055), (R + .01, R + .01, .055); c = Clay(lo, hi, .0021)
    def f(x, y, z):
        a = np.arctan2(x, y); a = np.abs((a + math.pi / 5) % (2 * math.pi / 5) - math.pi / 5); q = np.hypot(x, y); s = (q * np.cos(a) * nx + q * np.sin(a) * ny) / ap; return np.maximum((s - 1) * ap, (np.abs(z) - T0 - H * (1 - np.clip(s, 0, 1.2))) * .72)
    c.add(field(lo, hi, f), .001); rng = random.Random(5); tip = [Vector((math.sin(k * math.tau / 5) * R, math.cos(k * math.tau / 5) * R, 0)) for k in range(5)]; z_ = lambda p: Vector(c.snap((p.x, p.y, .0), (0, 0, 1), .06))
    for k in range(5): a, b = tip[k], tip[(k + 2) % 5]; pts = [z_(a.lerp(b, t)) for t in np.linspace(.385, .615, 5)]; c.line(pts, .0024, -.0040, 3, False)                         # the lines carry on inside and draw another star's heart
    for k, ch in enumerate('YGIOA'):                                                                 # health, his followers' greeting, one letter to an arm
        o = tip[k] * .52; s = .0125; [c.line([tuple(z_(Vector((o.x + (x - .5) * s * 1.6, o.y + (.5 - y) * s * 2, 0)))) for x, y in st_], .0015, -.0034, 1 if len(st_) < 8 else 2, False) for st_ in GREEK[ch] + ([[(.2, .5), (.8, .5)]] if ch == 'O' else [])]
    for i in range(34): k = rng.randrange(5); a, b = tip[k], tip[(k + 1) % 5]; m = (a + b).normalized() * r; t = rng.random(); p = a.lerp(m, t) if i % 2 else b.lerp(m, t); c.cut(E((p.x, p.y, rng.uniform(-.006, .006)), (rng.uniform(.003, .008), rng.uniform(.003, .008), rng.uniform(.004, .010)), (0, 0, rng.uniform(0, 3))), .003)      # knocked about
    for k in range(5): c.cut(E(tuple(tip[k] * 1.015), (.0075, .0075, .012)), .004)
    c.rough(.024, .0013, 6, 4); y0 = F + .046; cy = y0 + R * math.cos(math.pi / 5) - .014; e = turned([(lump(c, 15000), K('bronze', 0xb8803c)), (put(ball((0, 0, 0), 1, sub=3), (0, 0, T0 + H - .004), (.0165, 0, 0), (0, .0165, 0), (0, 0, .0075)), AU), (put(tube([(math.sin(a), math.cos(a), 0) for a in np.linspace(0, math.tau, 41)], [.13] * 41, 8), (0, 0, T0 + H - .0065), (.0190, 0, 0), (0, .0190, 0), (0, 0, .019)), OLD)], -.05, 0, 0, (0, cy, 0))
    b = turned(block(.118, .023, .046, 7, 0xe8e2d8, 7), 0, 0, 0, (0, F + .023, 0)); e += b
    for s in (-1, 1): x = s * R * math.sin(math.pi / 5) * .965; e.append((strap([(x, y0 - .003, .034), (x, y0 + .006, .024), (x, y0 + .010, .0125), (x, y0 + .013, .0100)], (.020, 0, 0), .0042, 6, .2), OLD)); e += [rivet((x, y0 + .0035, .0330), (0, .7, .7), .0036, AU)]; e.append((strap([(x, y0 - .003, -.034), (x, y0 + .006, -.024), (x, y0 + .010, -.0125)], (.020, 0, 0), .0042, 6, .2), OLD))
    for i, ch in enumerate('OAK'): pass
    stood('star', e, None, mid=(0, 0), tex=2048, fs=1.5)

def vase():
    prof = [(.030, .300), (.034, .330), (.044, .350), (.056, .358), (.061, .353), (.059, .343), (.046, .335), (.038, .318), (.035, .285), (.038, .262), (.062, .245), (.094, .218), (.110, .182), (.108, .142), (.090, .100), (.064, .062), (.043, .036), (.036, .024), (.039, .019), (.058, .013), (.061, .007), (.060, 0), (.001, 0)]; W_, H_ = 4096 // 2, 1024; M_ = np.zeros((H_, W_), np.float32); q = arc_rows(prof, H_ - 1); lip = int(np.argmax(q[:, 1])); row = lambda h: lip + int(np.argmax(q[lip:, 1] < h)); U = np.arange(W_) / W_; M_[:row(.336)] = 1
    def band_(a, b, v=1.0): M_[row(a):row(b)] = v
    a, b = row(.318), row(.272); Y, X = np.mgrid[0:b - a, 0:W_].astype(np.float32); v = Y / (b - a); u = (X / W_ * 12) % 1 - .5                                                    # palmettes up the neck
    for k in range(-3, 4): an = k * .42; p_, q_ = u * math.cos(an) - (v - .80) * -math.sin(an), u * math.sin(an) * -1 + (v - .80) * -math.cos(an); M_[a:b][((p_ / .075) ** 2 + ((q_ - .38) / .30) ** 2 < 1)] = 1
    M_[a:b][np.hypot(u, (v - .86) * 1.1) < .10] = 1; band_(.334, .322); band_(.268, .262); a, b = row(.256), row(.236)
    for k in range(36): x = np.abs((U * 36 - k - .5 + 18) % 36 - 18); M_[a:b][:, x < .33] = 1
    band_(.232, .229); room.meander(M_, row(.226) / H_, row(.212) / H_, 24); band_(.209, .206); a, b = row(.202), row(.104); h = b - a
    fig = [room.art(0), room.art(1)]
    for k in range(4): g = fig[k % 2]; w = int(h * g.shape[1] / g.shape[0] * W_ / H_ * (np.interp(.5, [0, 1], [1, 1])) * .74); g = room.resize(g, h - 6, w); x0 = int((k + .5) / 4 * W_ - w / 2); s = M_[a + 3:a + 3 + g.shape[0], x0:x0 + w]; s[:] = np.maximum(s, g > .4)
    for k in range(4): x = ((U - k / 4 + .5) % 1 - .5) * W_; Yy = np.arange(h)[:, None]; M_[a:b][np.abs(x[None] - 9 * np.sin(Yy / h * 9)) < 4] = 1; [M_[a:b].__setitem__(np.hypot((x[None] - sd * 26 - 9 * np.sin(yy / h * 9)) / 24, (Yy - yy) / 11) < 1, 1) for yy in range(30, h - 20, 46) for sd in (-1, 1)]
    band_(.100, .096); room.meander(M_, row(.093) / H_, row(.080) / H_, 20); band_(.077, .073); a, b = row(.070), row(.036); t = np.linspace(0, 1, b - a)[:, None]; x = np.abs((U * 18) % 1 - .5)[None]; M_[a:b] = np.maximum(M_[a:b], (x < .44 * t) * 1.0); band_(.034, .010); room.pottery('vasepot', M_, ruin=.30); e = [vessel(prof, K('vasepot', 0xffffff), 150, 140)]
    for s in (-1, 1): e.append((curl([(s * .038, .300, 0), (s * .062, .318, 0), (s * .088, .306, 0), (s * .098, .272, 0), (s * .094, .238, 0), (s * .088, .222, 0)], [.0086, .0086, .0084, .0082, .0082, .0120], 11, .72, 7), K('glaze', 0x17110f))); e.append((ball((s * .088, .226, 0), .0125, (1, .7, 1), 2), K('glaze', 0x17110f)))
    e = turned(e, 0, .06, 0, (0, F + .020, 0)); b = Clay((-.090, F - .004, -.090), (.090, F + .028, .090), .0021); b.add(Sl((0, F + .010, 0), (.078, .010, .078), .003), .001); b.rough(.03, .0008, 2, 3); e.append((lump(b, 2600), K('marble', 0x4a4650))); stood('vase', e, None, mid=(0, 0), tex=2048, fs=1.4)

# ---------------- the ostrakon: a piece of a pot, and eight sets of scratches to put on it ----------------
SHARD = [(-.128, .062), (-.098, .118), (-.040, .136), (.022, .118), (.070, .128), (.122, .086), (.132, .020), (.104, -.050), (.062, -.092), (.030, -.128), (-.030, -.118), (-.070, -.088), (-.116, -.060), (-.136, .0)]
CUR = .30; face_z = lambda x, y: math.sqrt(max(0, CUR ** 2 - x * x)) - CUR - .10 * y * y
SCRATCH = [  # boot, grapes, owl, bow, helmet, trident, bolt, fork, all about -1..1
 [[(-.35, .85), (-.32, .1), (-.45, -.55), (.2, -.62), (.95, -.62), (1.0, -.35), (.62, -.15), (.25, .05), (.15, .85), (-.35, .85)], [(-.45, -.75), (.98, -.75)], [(-.34, .40), (.17, .40)], [(-.34, .15), (.19, .15)], [(-.42, .15), (-.75, .45), (-1.0, .85)], [(-.42, .05), (-.80, .20), (-1.1, .48)], [(-.44, -.08), (-.80, -.02), (-1.05, .15)]],
 [[(x + math.sin(a) * .21, y + math.cos(a) * .21) for a in np.linspace(0, 6.4, 12)] for x, y in ((-.48, .35), (0, .38), (.48, .35), (-.25, -.02), (.24, -.02), (0, -.40), (0, -.80))] + [[(0, .60), (.02, .85), (.12, 1.05)], [(.08, .80), (.35, 1.0), (.75, .92), (.55, .72), (.70, .55), (.35, .62), (.08, .80)]],
 [[(-.62, .95), (-.50, .72), (-.62, .30), (-.66, -.20), (-.42, -.72), (0, -.88), (.42, -.72), (.66, -.20), (.62, .30), (.50, .72), (.62, .95), (.25, .80), (-.25, .80), (-.62, .95)], [(0, .42), (-.10, .28), (0, .12), (.10, .28), (0, .42)], [(-.22, -.88), (-.22, -1.05)], [(.22, -.88), (.22, -1.05)], [(-.30, -.10), (-.15, -.25), (0, -.10), (.15, -.25), (.30, -.10)], [(-.30, -.42), (-.15, -.55), (0, -.42), (.15, -.55), (.30, -.42)]] + [[(s * .28 + math.sin(a) * r, .45 + math.cos(a) * r) for a in np.linspace(0, 6.4, 12)] for s in (-1, 1) for r in (.21, .07)],
 [[(-.35, 1.0), (-.10, .95), (.25, .70), (.50, .35), (.40, 0), (.50, -.35), (.25, -.70), (-.10, -.95), (-.35, -1.0)], [(-.35, 1.0), (-.35, -1.0)], [(-.95, 0), (1.05, 0)], [(.80, .16), (1.05, 0), (.80, -.16)], [(-.95, .16), (-.75, 0), (-.95, -.16)]],
 [[(-.50, -.90), (-.62, -.20), (-.58, .35), (-.25, .70), (.18, .72), (.52, .42), (.60, 0), (.62, -.40), (.60, -.90), (.32, -.95), (.26, -.30), (.02, -.05), (-.02, -.60), (-.20, -.62), (-.22, .0), (-.50, .06)], [(.02, .05), (.30, .12), (.50, .0)], [(-.62, .55), (-.30, .98), (.25, 1.02), (.75, .70), (.95, .15), (.92, -.40)], [(-.40, .60), (-.55, .75)], [(0, .75), (0, 1.0)], [(.38, .60), (.55, .85)], [(.60, .25), (.90, .35)]],
 [[(0, -1.1), (0, 1.0)], [(-.62, .85), (-.62, .35), (-.40, .08), (0, .0), (.40, .08), (.62, .35), (.62, .85)], [(-.16, .82), (0, 1.08), (.16, .82)], [(-.78, .68), (-.62, .94), (-.46, .68)], [(.46, .68), (.62, .94), (.78, .68)], [(-.18, -.20), (.18, -.20)]],
 [[(.30, 1.05), (-.50, .05), (-.02, .05), (-.38, -1.05), (.55, .28), (.08, .28), (.62, 1.05), (.30, 1.05)]],
 [[(0, -1.1), (0, .0)], [(-.52, 1.05), (-.55, .50), (-.38, .12), (0, .0), (.38, .12), (.55, .50), (.52, 1.05)], [(-.68, .82), (-.52, 1.08), (-.36, .82)], [(.36, .82), (.52, 1.08), (.68, .82)], [(-.18, -.22), (.18, -.22)], [(-.55, .50), (-.80, .62), (-.85, .82)], [(.55, .50), (.80, .62), (.85, .82)]]]
def ostrakon():
    lo, hi = (-.15, -.145, -.075), (.15, .155, .020); c = Clay(lo, hi, .0019); n = len(SHARD); area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(SHARD, SHARD[1:] + SHARD[:1]))
    def poly(x, y):
        best, ins = None, np.zeros(np.broadcast(x, y).shape, bool)
        for (ax, ay), (bx, by) in zip(SHARD, SHARD[1:] + SHARD[:1]):
            t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); d = np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)); best = d if best is None else np.minimum(best, d); ins ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay + 1e-9) + ax)
        return np.where(ins, -best, best)
    zf = lambda x, y: np.sqrt(np.maximum(0, CUR ** 2 - x * x)) - CUR - .10 * y * y; c.add(field(lo, hi, lambda x, y, z: np.maximum(poly(x, y), np.maximum(z - zf(x, y), zf(x, y) - .0175 - z))), .001); rng = random.Random(3)
    for i in range(26): k = rng.randrange(n); a, b = SHARD[k], SHARD[(k + 1) % n]; t = rng.random(); x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; c.cut(E((x, y, face_z(x, y) - rng.choice((0, .0175)) + rng.uniform(-.003, .003)), (rng.uniform(.004, .012), rng.uniform(.004, .012), rng.uniform(.003, .007)), (0, 0, rng.uniform(0, 3))), .002)
    c.rough(.040, .0008, 3, 4); rx = -.20; O = Vector((0, F + .172, .006)); p = [(lump(c, 16000), K('clay', 0xc4703a))]; e = turned(p, rx, 0, .06, O)
    m_ = Euler((rx, 0, .06), 'XYZ').to_matrix(); inv = m_.transposed()
    def paint(P, col):                                                                                # what is left of the picture: a key pattern and the hem of somebody's cloak, in black
        if kind_of(col) != 'clay': return col
        q = inv @ (P - O); x, y = q.x, q.y; blk = Tint((.085, .06, .05), 'clay'); f = clamp((q.z - face_z(x, y) + .0030) / .0012); core = Tint((.50, .22, .12), 'clay'); col = mix(core, col, f) if f < 1 else col
        k = 0
        if y > .098 or .088 < y < .092: k = 1
        elif .064 < y < .085:
            u, v = (x / .030) % 1, (.085 - y) / .021; d = 9
            for (ax, ay), (bx, by) in zip(room.KEYPATH, room.KEYPATH[1:]): t = clamp(((u - ax) * (bx - ax) + (v - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)); d = min(d, max(abs(u - ax - t * (bx - ax)), abs(v - ay - t * (by - ay))))
            k = clamp((.085 - d) * 30)
        elif .058 < y < .0615 or y < -.088: k = 1
        k *= f * clamp(1.5 - max(0, noise.noise(P * 40) * 3.2 + noise.noise(P * 11) * 1.4)); return mix(col, blk, k)
    st_ = Clay((-.115, F - .004, -.085), (.115, F + .062, .080), .0022); st_.add(Sl((0, F + .011, 0), (.092, .011, .056), .004), .001).add(Sl((0, F + .030, .030), (.080, .012, .011), .004), .004).add(Sl((0, F + .044, -.034), (.070, .032, .010), .004, (-.20, 0, 0)), .004); st_.rough(.03, .0010, 5, 3); st_.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .001); e.append((lump(st_, 5000), OAK))
    ex = {}; W = lambda x, y, l=0.0: m_ @ Vector((x, y, face_z(x, y) + l)) + O; tr = random.Random(8)
    for i, ls in enumerate(SCRATCH):
        g = []
        for l in ls:
            q = [(x * .066 + .004, y * .064 - .014) for x, y in l]; d = []
            for (ax, ay), (bx, by) in zip(q, q[1:]): m = max(1, int(math.hypot(bx - ax, by - ay) / .006)); d += [(ax + (bx - ax) * t / m + tr.gauss(0, .0004), ay + (by - ay) * t / m + tr.gauss(0, .0004)) for t in range(m)]
            d.append(q[-1]); g.append((tube([W(x, y, .0002) for x, y in d], [.0012] + [tr.uniform(.0021, .0029) for _ in d[2:]] + [.0010], 6, 1), Tint((.96, .80, .56), 'glow')))
        ex['s%d' % i] = g
    stood('ostrakon', e, paint, mid=(0, 0), extra=ex, tex=2048, fs=1.5)

def dragon_tooth(k, rng, col=0xe8dcbc):
    """a long curved fang, root down, about k tall"""
    b = rng.uniform(.75, 1.15); w = k * .135; g = [(curl([(0, -.10 * k, 0), (.0, .05 * k, 0), (.05 * k * b, .38 * k, 0), (.19 * k * b, .72 * k, 0), (.40 * k * b, 1.0 * k, 0)], [w * .78, w, w * .88, w * .54, w * .03], 14, .86, 7), K('bone', col))]; g.append((ball((0, -.08 * k, 0), w * .86, (1, .6, .9), 2), K('bone', mix(hexc(col), hexc(0x8a5a34), .5)))); return g
def cadmus():
    rng = random.Random(12); SK = K('snakeskin', 0x3f8a54); H, R = .150, .084; c = pouch(H, R, 10, .0052, 6, .0019, 1.0, 1.28); e = [(lump(c, 14000), SK)]; e += [(loop((0, H * .81 + j * .0050, 0), R * .515 + .0032, .0030, (.03 * (-1) ** j, 1, .02), 60, 6), K('leather', 0x6a2418)) for j in range(2)]; kn = Vector((.012, H * .82, R * .575)); e.append((ball(kn, .0085, (1.1, .9, .9), 2), K('leather', 0x6a2418)))
    for d, L_ in ((-1, .054), (1, .066)): p = [kn, kn + Vector((d * .016, -.010, .013)), kn + Vector((d * .024, -.030, .030)), kn + Vector((d * .026, -L_, .038))]; e += cord(p, .0026, K('leather', 0x6a2418), 2, 8, 6) + turned(dragon_tooth(.026, rng), math.pi, d * .5, 0, p[-1] + Vector((0, -.003, 0)))
    e = turned(e, 0, 0, 0, (-.010, F, -.016)); top = Vector((-.010, F + H * .86, -.016))
    for i in range(17):
        a, q = i * 2.4, math.sqrt((i + .3) / 17); o = Vector((math.sin(a) * q, 0, math.cos(a) * q)); p = top + o * R * .56 + Vector((0, .004 - .010 * q, 0)); up = (Vector((0, 1, 0)) + o * .75 * q + Vector((rng.gauss(0, .16), 0, rng.gauss(0, .16)))).normalized(); X, Y, N = frame(up, (math.sin(a * 3), .1, math.cos(a * 3))); k = rng.uniform(.058, .084) * (1.12 - .25 * q); e += [(put(g, p, X, N, Y), cc) for g, cc in dragon_tooth(k, rng, rng.choice((0xe8dcbc, 0xf0e8d0, 0xd8c69c)))]
    for x, z, ry, k in ((.078, .062, .4, .070), (.034, .090, 2.2, .062), (-.080, .070, 1.2, .066), (.096, .006, -.8, .058), (-.030, .098, -.3, .052)): e += turned(turned(dragon_tooth(k, rng), 0, 0, -1.50 - .1), 0, ry, 0, (x, F + k * .135, z))
    stood('cadmus', hug_floor(e), None, mid=(0, .02), tex=2048, fs=1.5)

def necklace():
    rng = random.Random(26); WD, IR, CO = K('wood', 0x8a6844), K('iron', 0x7a8088), K('leather', 0x5a2c14); y0, y1 = F + .010, F + .355; c = Clay((-.132, y0 - .006, -.030), (.132, y1 + .010, .016), .0021)
    for i, (x0, x1) in enumerate(((-.122, -.044), (-.042, .038), (.040, .122))): c.add(Sl(((x0 + x1) / 2, (y0 + y1) / 2 + (.004, -.003, .002)[i], -.008), ((x1 - x0) / 2, (y1 - y0) / 2 - .006, .0085), .0022), .001)
    for i in range(5): x = -.11 + i * .055; c.line([(x + rng.uniform(-.01, .01), y0 + .02, .0005), (x + rng.uniform(-.01, .01), y0 + .17, .0005), (x + rng.uniform(-.01, .01), y1 - .02, .0005)], .0014, -.0022)
    for i in range(12): c.cut(E((rng.choice((-.122, .122, rng.uniform(-.1, .1))), rng.choice((y0, y1)) if i % 2 else rng.uniform(y0, y1), rng.uniform(-.014, .002)), (rng.uniform(.004, .008), rng.uniform(.004, .012), .006)), .002)
    c.rough(.02, .0011, 7, 3); b = [(lump(c, 9000), WD)]; b += turned(block(.112, .008, .0095, 3, 0xffffff, 0)[:1], 0, 0, 0, (0, 0, 0))[:0]
    for y in (y0 + .050, y1 - .034): q = Clay((-.128, y - .020, -.034), (.128, y + .020, -.008), .0022); q.add(Sl((0, y, -.0225), (.112, .013, .0065), .002), .001); q.rough(.02, .0009, 3, 3); b.append((lump(q, 1200), OAK))
    nail = [(-.082, F + .322), (.082, F + .322)]
    for x, y in nail: b += [(tube([(x, y, -.004), (x, y + .001, .0215)], [.0034, .0034], 8), IR), (put(ball((0, 0, 0), 1, sub=2), (x, y + .001, .0225), (.0078, 0, 0), (0, .0078, 0), (0, 0, .0034)), IR)]
    zc = .0068; U = lambda t: Vector((-.082 + .164 * t, F + .322 - .0045 - .205 * (4 * t * (1 - t)) ** .72, zc + .0025)); pts = [U(t) for t in np.linspace(0, 1, 31)]; b += cord(pts, .0036, CO, 2, 3, 6)
    b += cord([(-.082, F + .3270, zc + .003), (-.050, F + .322, zc + .003), (-.010, F + .3155, zc + .003), (.016, F + .3155, zc + .003), (.052, F + .322, zc + .003), (.082, F + .3270, zc + .003)], .0034, CO, 2, 7, 6); b += [(ball((-.002, F + .3155, zc + .003), .0076, (1.2, .9, .8), 2), CO)]; b += cord([(-.004, F + .314, zc + .004), (-.014, F + .296, zc + .005), (-.012, F + .272, zc + .002)], .0022, CO, 2, 7, 6) + cord([(.002, F + .314, zc + .004), (.012, F + .300, zc + .005), (.014, F + .284, zc + .002)], .0022, CO, 2, 7, 6)
    s = [0]; P = [U(t) for t in np.linspace(0, 1, 200)]
    for a_, b_ in zip(P, P[1:]): s.append(s[-1] + (b_ - a_).length)
    at = lambda q: P[min(199, int(np.searchsorted(s, q * s[-1])))]; n = 13; kinds = [2, 0, 2, 1, 2, 0, 3, 0, 2, 1, 2, 0, 2]
    for i in range(n):
        t = .10 + .80 * i / (n - 1); p = at(t); d = (at(t + .01) - at(t - .01)).normalized(); mid_ = 1 - abs(i - 6) / 6; k = .034 + .024 * mid_ ** .8; dn = (Vector((0, -1, 0)) + Vector((d.y, -d.x, 0)).normalized() * -.25 * (1 if d.x > 0 else -1)).normalized(); side = Vector((-dn.y, dn.x, 0)) * -1; fw = Vector((0, 0, 1))
        if kinds[i] == 3: k = .078
        g = tooth(2 if kinds[i] in (2, 3) else kinds[i], 900, gold=(i in (3, 9))); g = g if isinstance(g, list) else [(g, K('bone', 0xeadcb8))]
        up = -dn if kinds[i] in (0, 1) else dn; q = p + dn * (.006 + k * (.52 if kinds[i] in (0, 1) else .56)) + Vector((0, 0, .001)); sx = up.cross(fw).normalized()
        b += [(put(gg, q, sx * k, up * k, fw * k), AU if i in (3, 9) else (cc if kind_of(cc) else K('bone', 0xeadcb8))) for gg, cc in g]
        r_ = p + dn * (.004 + k * .06); b += [(loop(r_ + dn * h, k * .20 + .002, .0014, tuple(dn), 24, 6), CO) for h in (0, .0028, .0056)]; b.append((loop(p + dn * .001, .0062, .0015, tuple(d), 20, 6), CO))
        if i < n - 1: m = at(t + .40 / (n - 1)); d2 = (at(t + .40 / (n - 1) + .01) - at(t + .40 / (n - 1) - .01)).normalized(); X, Y, N = frame(d2); b += [(put(lathe([(.36, -.8), (.9, -.45), (1, 0), (.9, .45), (.36, .8)], 14), m, X * .0066, N * .0066, Y * .0066), K('gem', 0x1f9a8a) if i % 2 else AU)]
    e = turned(b, -.13, 0, 0, (0, F * (1 - math.cos(.13)) + .0, 0)); lo = low(e); e = turned(e, 0, 0, 0, (0, F + .004 - lo, .018)); ft = Clay((-.125, F - .004, -.095), (.125, F + .030, .055), .0022); ft.add(Sl((0, F + .010, -.012), (.112, .010, .040), .003), .001); ft.rough(.03, .0010, 9, 3); e.append((lump(ft, 3000), OAK)); e += turned([(box((0, 0, 0), (.026, .250, .012)), OAK)], .30, 0, 0, (0, F + .128, -.066)); stood('necklace', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.5)

def blood():
    rng = random.Random(13); BR = K('bronze', 0xc89048); c = Clay((-.060, -.010, -.022), (.060, .262, .022), .00155); L0, L1 = .070, .252; hw = lambda y: .042 * np.clip(np.sin(np.clip((y - L0 + .012) / (L1 - L0 + .012), 0, 1) ** .78 * math.pi), 0, 1) ** .72
    bl = lambda g: field((-.060, L0 - .012, -.022), (.060, .262, .022), lambda x, y, z: np.maximum(np.maximum(np.abs(x) - hw(y) - g, np.abs(z) - g - .0008 - .0092 * np.clip(1 - np.abs(x) / (hw(y) + 1e-4), 0, 1) ** .9), np.maximum(y - L1, L0 - .010 - y)) * .7); c.add(bl(0), .001); c.add(Pa([(0, -.004, 0), (0, .040, 0), (0, .085, 0), (0, .150, 0), (0, .238, 0)], [.0170, .0145, .0112, .0074, .0026], 6), .003); c.cut(E((0, -.012, 0), (.0125, .040, .0125)), .001)
    for i in range(12): s = rng.choice((-1, 1)); y = rng.uniform(.10, .22); x = s * float(hw(np.float32(y))); c.cut(E((x, y, 0), (rng.uniform(.002, .0045), rng.uniform(.002, .005), .01)), .0015)
    c.rough(.02, .0007, 3, 3); p = [(lump(c, 9000), BR)]; p += [around((0, y, 0), r, .0026, AU, 40) for y, r in ((.002, .0172), (.012, .0165), (.052, .0140))] + [rivet((0, .030, .0152), (0, 0, 1), .0036, AU)]
    g = Clay((-.062, .000, -.024), (.062, .264, .024), .00155); cutl = lambda x, z: .152 + .020 * np.sin(x * 95 + 1) + .012 * np.sin(x * 210 + z * 60)                                                    # the wet half
    g.add(field((-.062, .10, -.024), (.062, .264, .024), lambda x, y, z: np.maximum(bl(.0017)[2](x, y, z), (cutl(x, z) - y) * .7)), .001); g.add(field((-.02, .10, -.024), (.02, .25, .024), lambda x, y, z: np.maximum(np.hypot(x, z) - np.interp(y, (.085, .15, .238), (.0112, .0074, .0026)).astype(np.float32) - .0016, (cutl(x, z) - y) * .7)), .002)
    for x, y0, y1, w in ((-.0230, .150, .092, .0030), (-.0120, .150, .072, .0034), (.0020, .150, .010, .0044), (.0150, .150, .100, .0030), (.0260, .152, .118, .0026)):
        for s in (1, -1):
            zz = lambda xx, y: s * max(.0010 + .0092 * max(0, 1 - abs(xx) / (float(hw(np.float32(y))) + 1e-4)) ** .9 if y > .07 else 0, math.sqrt(max(0, float(np.interp(y, (-.004, .040, .085, .150), (.0170, .0145, .0112, .0074))) ** 2 - xx * xx))) ; pts = [(x + .0012 * math.sin(y * 90), y, zz(x, y)) for y in np.linspace(y0 + .006, y1, 9)]; g.add(Pa(pts, [w] * 8 + [w * 1.4], 1), .002)
            if s < 0: break
    p.append((lump(g, 9000), BLOOD)); sh = Clay((-.022, -.090, -.022), (.022, .030, .022), .0015); sh.add(Pa([(0, -.082, 0), (0, .026, 0)], [.0142, .0130], 1), .001)
    for i in range(6): a = i * 1.05; sh.crease([(math.sin(a) * .0142, y, math.cos(a) * .0142) for y in (-.08, -.04, 0)], .0014, .0014, .3, 3)
    p.append((lump(sh, 1600), K('wood', 0x7a5230))); p += [(loop((0, -.012 - j * .0050, 0), .0152, .0028, (.03 * (-1) ** j, 1, 0), 34, 6), K('leather', 0x4a2010)) for j in range(6)]; q = Vector((.0, -.022, .0150)); p.append((rag([q, q + Vector((.020, -.014, .012)), q + Vector((.034, -.038, .010)), q + Vector((.038, -.066, .016))], .020, K('cloth', 0xa01820), 5, (.2, 0, 1), .3, 26, 8, .002, .0016, .3)))
    e = turned(p, .06, .22, .16, (.012, F + .112, .0)); r = crag([(0, F + .014, 0, .062), (-.062, F + .006, .006, .046), (.060, F + .008, -.010, .050), (.010, F + .004, .052, .042), (-.020, F + .006, -.050, .044)], K('stone', 0x6a6460), 17, 10000); e.append(r if isinstance(r, tuple) else r[0]); gs = [T(v) for v in e[-1][0][0]]; top = lambda x, z: max((q.y for q in gs if abs(q.x - x) < .007 and abs(q.z - z) < .007), default=F)
    b = Clay((-.110, F - .006, -.040), (.120, F + .110, .130), .0021); way = [(.016, .022), (.020, .040), (.030, .056), (.032, .074), (.036, .090), (.040, .108)]; b.add(Pa([(x, top(x, z) + .0005, z) for x, z in way], [.0125, .0100, .0080, .0070, .0072, .0085], 5, (1.2, .6, 1.2)), .005); w2 = [(-.004, .024), (-.022, .040), (-.030, .060), (-.034, .080)]; b.add(Pa([(x, top(x, z) + .0002, z) for x, z in w2], [.0085, .0068, .0055, .0065], 5, (1.2, .6, 1.2)), .004)
    b.add(E((.046, F, .104), (.036, .0052, .022)), .006).add(E((-.036, F, .090), (.020, .0045, .014)), .005); b.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .001); e.append((lump(b, 5000), BLOOD)); stood('blood', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.5)

# ---------------- the Antikythera machine: gears A to D turn round these points ----------------
GEARS = {'a': ((-.014, .020), .076, 48, 4), 'b': ((.0705, .0755), .0310, 20, 3), 'c': ((-.0755, -.0665), .0330, 21, 3), 'd': ((.0600, -.0580), .0300, 19, 0)}; AK_Y, AK_Z = F + .168, .010
def gear(R, n, spokes, th, z, broken=(), hub=.18):
    pit = math.tau / n; o = []
    for i in range(n):
        a = i * pit; tip = R * (1 + 1.9 / n) if i not in broken else R * (1 - 1.6 / n); base = R * (1 - 2.6 / n); o += [(math.sin(a - pit * .42) * base, math.cos(a - pit * .42) * base), (math.sin(a - pit * .10) * tip, math.cos(a - pit * .10) * tip), (math.sin(a + pit * .10) * tip, math.cos(a + pit * .10) * tip)]
    holes = []
    for k in range(spokes): a0, a1 = (k + .5 - .5) / spokes * math.tau + .16, (k + 1) / spokes * math.tau - .16; h0, h1 = R * (hub + .12), R * .74; holes.append([(math.sin(a) * h1, math.cos(a) * h1) for a in np.linspace(a0, a1, 12)] + [(math.sin(a) * h0, math.cos(a) * h0) for a in np.linspace(a1 - .10, a0 + .10, 5)])
    return cut_plate(o[::-1], [h for h in holes], z, z + th, .0010, 2)
def antik():
    rng = random.Random(70); W, H, D = .120, .150, .046; VG, BR = K('verdigris', 0xa8783c), K('bronze', 0xb8843c); ROT = K('wood', 0x5a4630); y = AK_Y; c = Clay((-W - .012, y - H - .012, -D - .012), (W + .012, y + H + .012, D + .012), .0023); c.add(Sl((0, y, 0), (W, H, D), .003), .001); c.cut(Sl((0, y, .012), (W - .013, H - .013, D), .003), .002)
    for p, r in (((W, y + H, D), (.050, .040, .060)), ((W + .004, y + .055, D), (.020, .030, .030)), ((-W, y - .02, D + .004), (.022, .034, .018)), ((-.05, y + H + .004, D), (.034, .018, .026)), ((-W, y + H, -D), (.020, .026, .030)), ((.04, y - H, D + .006), (.030, .012, .020))): c.cut(E(p, r), .004)                     # rotted away
    for i in range(16): x = rng.uniform(-W, W); c.crease([(x, y + rng.uniform(.06, .14), -D + .012), (x + .004, y, -D + .012), (x, y - .12, -D + .012)], .0018, .0024, .2, 4)
    for s in (-1, 1): [c.crease([(s * W, y - H * .9, z), (s * W, y, z + .003), (s * W, y + H * .9, z)], .0020, .0032, .3, 5) for z in (-.026, -.004, .020)]; [c.crease([(-W * .9, y + s * H, z), (0, y + s * H, z + .002), (W * .9, y + s * H, z)], .0020, .0030, .3, 5) for z in (-.022, .006)]
    c.rough(.014, .0030, 9, 4); e = [(lump(c, 17000), ROT)]; e += [(cut_plate(rrect(-W + .016, -H + .016, W - .016, H - .016, .004), [], 0, .004, .001), VG)] and turned([(cut_plate(rrect(-W + .016, -H + .016, W - .016, H - .016, .004), [], 0, .004, .001), VG)], 0, 0, 0, (0, y, -D + .0140))
    ex = {}; zs = {'a': .0010, 'b': .0010, 'c': .0010, 'd': .0010}
    for k, ((gx, gy), R, n, sp) in GEARS.items():
        g = [(gear(R, n, sp, .0075, AK_Z, (7, 8, 9, 31) if k == 'a' else (4, 5) if k == 'c' else ()), VG if k in 'ac' else BR)]; g += [(cut_plate([(math.sin(a) * R * .20, math.cos(a) * R * .20) for a in np.linspace(math.tau, 0, 25)[:-1]], [], AK_Z + .0070, AK_Z + .0125, .0010, 2), BR)]
        if k == 'a':
            g += [(gear(R * .50, 30, 4, .0050, AK_Z + .0074, (12,), .34), BR)]; g += [rivet((math.sin(a) * R * .86, math.cos(a) * R * .86, AK_Z + .0072), (0, 0, 1), .0026, AU) for a in np.arange(12) / 12 * math.tau]; g += [(tube([(math.sin(a) * R * r0, math.cos(a) * R * r0, AK_Z + .0076) for r0 in (.76, .985)], [.0011] * 2, 4), K('verdigris', 0x5a4020)) for a in ((.7, .74) if False else ())]
        elif not sp: g += [rivet((math.sin(a) * R * .62, math.cos(a) * R * .62, AK_Z + .0072), (0, 0, 1), .0036, AU) for a in np.arange(6) / 6 * math.tau]
        ex['g' + k] = turned(g, 0, 0, 0, (gx, y + gy, 0)); e += [(tube([(gx, y + gy, -D + .012), (gx, y + gy, AK_Z + .0165)], [.0046] * 2, 12), OLD), (put(ball((0, 0, 0), 1, sub=2), (gx, y + gy, AK_Z + .0170), (.0062, 0, 0), (0, .0062, 0), (0, 0, .0030)), AU)]
    sc = lambda pts, z: turned([(cut_plate(pts, [], 0, .0045, .0009, 2), VG)], 0, 0, 0, (0, y, z)); br = [(-W + .013, -H + .013), (.022, -H + .013), (.012, -H + .034), (-.012, -H + .040), (-.030, -.088), (-.066, -.092), (-.080, -.108), (-W + .013, -.100)]; e += sc(br, D - .008)
    for r_ in range(3):                                                                               # what is left of the front plate has instructions scratched in it
        for i in range(9 - 2 * r_):
            ch = GREEK['AGEHOKLMNPSTYWI'[(i * 5 + r_ * 4) % 15]]; ox, oy = -W + .022 + i * .0125, y - H + .042 - r_ * .0088 - .012
            if ox > .0 and r_ == 0: continue
            e += [(tube([(ox + u * .0066, oy + (1 - v) * .0056, D - .0030) for u, v in st_], [.00055] * len(st_), 4), K('oldgold', 0xe8c878)) for st_ in ch]
    dial = [(math.cos(a) * .104 - .006, math.sin(a) * .104 + .030) for a in np.linspace(1.95, 3.35, 22)] + [(math.cos(a) * .089 - .006, math.sin(a) * .089 + .030) for a in np.linspace(3.30, 2.02, 20)]; e += sc(dial, D - .010); e += [(tube([(math.cos(a) * r0 - .006, y + math.sin(a) * r0 + .030, D - .0050) for r0 in (.0905, .097 if i % 4 else .1015)], [.0007] * 2, 4), K('oldgold', 0xe8c878)) for i, a in enumerate(np.linspace(2.06, 3.26, 25))]
    e += [(tube([(math.cos(a) * .0965 - .006, y + math.sin(a) * .0965 + .030, -D + .012), (math.cos(a) * .0965 - .006, y + math.sin(a) * .0965 + .030, D - .008)], [.0034] * 2, 8), OLD) for a in (2.2, 3.1)] + [(tube([(x, y - .128, -D + .012), (x, y - .128, D - .006)], [.0034] * 2, 8), OLD) for x in (-.095, .008)]
    e += [(tube([(W - .010, y - .040, -.004), (W + .026, y - .040, -.004)], [.0062, .0062], 12), BR), (curl([(W + .024, y - .040, -.004), (W + .029, y - .058, -.002), (W + .030, y - .082, .002)], [.0056, .0052, .0050], 10), BR), (tube([(W + .022, y - .084, .002), (W + .050, y - .084, .002)], [.0068, .0060], 12), K('wood', 0x7a5a38))]                       # the crank
    ft = [(-.100, F + .006), (.100, F + .006)]; e += [(box((x, F + .009, 0), (.030, .018, .110)), OAK) for x, _ in ft]; e += barn(e, rng, y, W, H, D); stood('antik', hug_floor(e), None, mid=(0, 0), extra=ex, tex=2048, fs=1.5)
def barn(e, rng, y, W, H, D):
    """two thousand years on the sea bed leave their mark"""
    out = []
    for p, n in (((-W + .004, y + .110, D), (-.2, .3, 1)), ((W - .004, y - .120, D), (.2, -.1, 1)), ((-W - .001, y - .090, .010), (-1, 0, .1))): out += lst(barnacles(p, n, rng, 6, .015))
    out += lst(starfish((W - .010, y - .070, D + .002), .020, K('coral', 0xc85a34), (.1, .1, 1), .5)); return out

# ---------------- Hero's engine: the ball turns round the bar between its two pipes ----------------
STEAM_AT = (0, F + .300, 0)
def steam():
    rng = random.Random(30); BR, CP = K('bronze', 0xc8883c), K('bronze', 0xd8a060); x0, by, bz = STEAM_AT; yb = F + .112; pot = [(.001, yb + .062), (.030, yb + .061), (.062, yb + .054), (.088, yb + .038), (.096, yb + .030), (.100, yb + .026), (.100, yb + .018), (.094, yb + .014), (.092, yb), (.080, yb - .026), (.056, yb - .044), (.028, yb - .052), (.001, yb - .054)]; e = [vessel(pot, BR, 110, 110)]
    e += [around((0, yb + .022, 0), .1005, .0032, AU, 100), around((0, yb + .0440, 0), .0800, .0020, AU, 80)] + [rivet((math.sin(a) * .0985, yb + .031, math.cos(a) * .0985 * 1.0), (math.sin(a), .6, math.cos(a)), .0036, AU) for a in np.arange(24) / 24 * math.tau]
    for i in range(3): a = i / 3 * math.tau + math.pi / 3; o = Vector((math.sin(a), 0, math.cos(a))); at = lambda r, h: o * r + Vector((0, h, 0)); e.append((curl([at(.086, yb + .006), at(.108, yb - .020), at(.106, F + .056), at(.100, F + .024), at(.114, F + .008)], [.0100, .0105, .0085, .0078, .0095], 11, 1, 7), K('blackiron', 0x5c626c))); e.append((ball(at(.116, F + .0075), .0105, (1, .75, 1), 2), K('blackiron', 0x5c626c)))
    e.append((loop((0, F + .036, 0), .1010, .0040, (0, 1, 0), 60, 8), K('blackiron', 0x5c626c)))
    for s in (-1, 1): e.append((curl([(s * .076, yb + .040, 0), (s * .080, yb + .090, 0), (s * .080, by - .022, 0), (s * .078, by - .004, 0), (s * .066, by, 0), (s * .056, by, 0)], [.0088, .0080, .0078, .0078, .0072, .0066], 14, 1, 7), CP)); e += [band((s * .0765, yb + .052, 0), .0090, .012, .0034, AU, bulge=.002), band((s * .080, yb + .110, 0), .0078, .008, .0028, AU, bulge=.002)]; X_ = lambda x: s * x; e.append((put(lathe([(.0060, -.006), (.0120, -.006), (.0135, -.002), (.0135, .003), (.0110, .006), (.0060, .006)], 24), (s * .0615, by, 0), (0, 1, 0), (s, 0, 0), (0, 0, 1)), AU))
    b = [(put(ball((0, 0, 0), 1, sub=4), (0, 0, 0), (.0500, 0, 0), (0, .0520, 0), (0, 0, .0520)), CP), (put(tube([(math.cos(a), 0, math.sin(a)) for a in np.linspace(0, math.tau, 73)], [.050] * 73, 8), (0, 0, 0), (0, .0522, 0), (.0522, 0, 0), (0, 0, .0522)), AU)]
    b += [rivet((sx * .0110, math.cos(a) * .0508, math.sin(a) * .0508), (sx * .2, math.cos(a), math.sin(a)), .0022, AU) for sx in (-1, 1) for a in np.arange(20) / 20 * math.tau]; b += [(put(lathe([(.001, -.004), (.0160, -.004), (.0175, 0), (.0120, .005), (.001, .006)][::-1], 28), (s * .0480, 0, 0), (0, 1, 0), (s, 0, 0), (0, 0, 1)), AU) for s in (-1, 1)]
    for s in (-1, 1): b.append((curl([(0, s * .048, 0), (0, s * .070, 0), (0, s * .082, s * .004), (0, s * .085, s * .018), (0, s * .085, s * .034)], [.0068, .0064, .0062, .0056, .0042], 12, 1, 7), BR)); b.append(band((0, s * .055, 0), .0068, .008, .0028, AU, bulge=.002)); b.append((tube([(0, s * .085, s * .0335), (0, s * .085, s * .0350)], [.0028, .0028], 10), INK))
    b = turned(b, .45, 0, 0, STEAM_AT)
    for i, (a, r, l) in enumerate(((.3, .030, .080), (1.3, .034, .076), (2.4, .030, .082), (3.5, .034, .076), (4.6, .030, .080), (5.5, .026, .070))): o = Vector((math.sin(a), 0, math.cos(a))); e.append((curl([o * (r + l * .5) + Vector((0, F + .010, 0)), o * r + Vector((0, F + .018, 0)), o * -.004 + Vector((0, F + .034, 0))], [.0100, .0105, .0085], 9, 1, 5), K('wood', 0x3a281c if i % 2 else 0x5a3e28)))
    for i in range(26): a, r = i * 2.4, .056 * math.sqrt((i + .3) / 26); e.append((blob((math.sin(a) * r, F + .012 + .014 * (1 - (r / .056) ** 2), math.cos(a) * r), rng.uniform(.0080, .0120), i, .28, 2.2, 2), Tint((1.0, .40, .05) if i % 3 == 0 else (1.0, .22, .02), 'glow') if i % 3 != 1 else K('stone', 0x1c1614)))
    vl = [(tube([(0, yb + .060, .0), (0, yb + .082, 0)], [.0080, .0066], 12), CP), (put(ball((0, 0, 0), 1, sub=2), (0, yb + .086, 0), (.0100, 0, 0), (0, .0085, 0), (0, 0, .0100)), AU)]; e += vl
    stood('steam', hug_floor(e), None, mid=(0, 0), extra={'ball': b}, tex=2048, fs=1.5, glow=1.4)

# ---------------- Ixion's wheel ----------------
IX_AT, IX_R = (0, F + .196, 0), .138
def ixion():
    rng = random.Random(44); x0, cy, z0 = IX_AT; CH, IR = K('wood', 0x3a261a), K('blackiron', 0x6a6e78); w = Clay((-IX_R - .02, -IX_R - .02, -.024), (IX_R + .02, IX_R + .02, .024), .0023); w.add(field((-IX_R - .02,) * 2 + (-.024,), (IX_R + .02,) * 2 + (.024,), lambda x, y, z: np.maximum(np.abs(np.hypot(x, y) - IX_R + .014) - .0135, np.abs(z) - .0140)), .002)
    for k in range(8): a = k / 8 * math.tau; o = Vector((math.sin(a), math.cos(a), 0)); w.add(Pa([o * .024, o * .060, o * .095, o * (IX_R - .02)], [.0120, .0086, .0090, .0110], 4), .006)
    for i in range(16): a = i / 16 * math.tau + .1; w.crease([(math.sin(a + d) * (IX_R - .014 + q), math.cos(a + d) * (IX_R - .014 + q), .0142) for d, q in ((-.12, -.006), (0, .003), (.12, -.004))], .0022, .0040, .4, 5); w.cut(E((math.sin(a) * (IX_R - .001), math.cos(a) * (IX_R - .001), rng.uniform(-.012, .012)), (.008, .008, .007)), .004)
    w.rough(.014, .0026, 5, 4); g = [(lump(w, 15000), CH)]; g += turned([(lathe([(IX_R - .003, -.0125), (IX_R + .0030, -.0125), (IX_R + .0040, -.0100), (IX_R + .0040, .0100), (IX_R + .0030, .0125), (IX_R - .003, .0125)], 64), IR)], math.pi / 2, 0, 0); g = g[:1] + [((vs, fs[:-2]), c) for (vs, fs), c in g[1:]]
    g += turned([(lathe([(.001, -.0300), (.0120, -.0300), (.0180, -.0260), (.0190, -.0200), (.0280, -.0170), (.0300, -.0100), (.0300, .0100), (.0280, .0170), (.0190, .0200), (.0180, .0260), (.0120, .0300), (.001, .0300)], 44), K('bronze', 0xb87a34))], math.pi / 2, 0, 0); g += [rivet((math.sin(a) * .0235, math.cos(a) * .0235, .0182), (0, 0, 1), .0032, AU) for a in np.arange(8) / 8 * math.tau]
    for k in range(8): a = (k + .5) / 8 * math.tau; o = Vector((math.sin(a), math.cos(a), 0)); g += [(ball(o * (IX_R + .0035), .0052, (1, 1, 1), 2), IR)]
    for a in (.785, 2.356, 3.927, 5.498):                                                            # four open cuffs. He got away
        o = Vector((math.sin(a), math.cos(a), 0)); s = Vector((o.y, -o.x, 0)); p = o * (IX_R - .014) + Vector((0, 0, .0135)); g.append((loop(p, .0062, .0020, tuple(s), 20, 6), IR)); q = [p + Vector((0, 0, .004)), p + Vector((0, 0, .012)) - o * .012, p + Vector((0, 0, .010)) - o * .026, p + Vector((0, 0, .008)) - o * .038]; g += chain(q, .0062, .0018, IR); m = q[-1] - o * .014; g.append((tube([m + o * math.cos(t) * .0135 + s * math.sin(t) * .0135 for t in np.linspace(.0, 5.2, 22)], [.0032] * 22, 7), IR))
    for i in range(44): a = i / 44 * math.tau + rng.uniform(-.05, .05); r = IX_R - rng.uniform(.004, .024); g.append((blob((math.sin(a) * r, math.cos(a) * r, rng.choice((-1, 1)) * .0135), rng.uniform(.0040, .0075), i, .3, 2.2, 2, (1.3, 1, .55)), Tint((1.0, .42, .05) if i % 3 == 0 else (1.0, .20, .02), 'glow')))
    w_ = turned(g, 0, 0, 0, IX_AT); e = []
    for s in (-1, 1):                                                                                # two iron forks hold the axle
        z = s * .046; e += [(curl([(sx * .062, F + .020, z * 1.15), (sx * .040, F + .085, z * 1.08), (sx * .012, F + .160, z), (sx * .0095, cy + .004, z), (sx * .0135, cy + .022, z)], [.0092, .0078, .0072, .0066, .0040], 10, 1, 6), IR) for sx in (-1, 1)]; e.append((curl([(-.0135, F + .163, z), (0, F + .168, z), (.0135, F + .163, z)], [.0066] * 3, 9), IR))
    e.append((tube([(0, cy, -.058), (0, cy, .058)], [.0078] * 2, 14), K('steel', 0x9aa0a8))); e += [(put(ball((0, 0, 0), 1, sub=2), (0, cy, s * .058), (.0110, 0, 0), (0, .0110, 0), (0, 0, .0060)), K('bronze', 0xb87a34)) for s in (-1, 1)]
    e += [crag([(-.052, F + .006, 0, .046), (.052, F + .006, 0, .046), (0, F + .004, .040, .048), (0, F + .004, -.040, .048), (-.070, F + .002, .034, .030), (.072, F + .002, -.030, .030)], K('stone', 0x46424c), 23, 9000)]; e = [q for x in e for q in (x if isinstance(x, list) else [x])]
    ex = {'wheel': w_}
    if kit.OPT.get('preview'): ex['flame'] = flame((0, cy + IX_R - .01, .01), .12, .12, random.Random(5))
    stood('ixion', hug_floor(e), None, mid=(0, 0), extra=ex, tex=2048, fs=1.5, glow=1.5)

# ---------------- the dung beetle: its ball turns round this point ----------------
BALL_AT, BALL_R = (.056, F + .092, .0), .086
def beetle():
    rng = random.Random(51); SH = K('glaze', 0x1a1c2c); LG = K('glaze', 0x14141c); bx, by, bz = BALL_AT
    c = Clay((-.080, -.045, -.062), (.085, .060, .062), .0015); c.add(E((.012, .0, 0), (.0560, .0390, .0430)), .001); c.cut(Sl((.01, -.052, 0), (.2, .034, .2), .002), .006); el = lambda t, a: None                                                                       # body along x, tail to the right
    pr = E((-.044, -.002, 0), (.0250, .0300, .0390)); c.crease([(-.024, -.012, .042), (-.026, .018, .034), (-.0265, .037, 0), (-.026, .018, -.034), (-.024, -.012, -.042)], .0026, .0056, .3, 7); c.crease([(-.024, .0385, 0), (.012, .0400, 0), (.052, .026, 0), (.066, .004, 0)], .0018, .0044, .3, 7)
    for s in (-1, 1):
        for k in (.30, .56, .80): c.crease([(-.018, .036 * math.cos(k * 1.25), s * .042 * math.sin(k * 1.35)), (.014, .0385 * math.cos(k * 1.25), s * .0425 * math.sin(k * 1.35)), (.044, .029 * math.cos(k * 1.2), s * .034 * math.sin(k * 1.3))], .0012, .0016, .2, 6)
    p = [(lump(c, 12000), SH)]; h = Clay((-.120, -.045, -.050), (-.010, .045, .050), .0015); h.add(E((-.046, -.004, 0), (.0260, .0290, .0380)), .001); h.rough(.02, .0005, 3, 2); p.append((lump(h, 5000), SH)); q = Clay((-.125, -.045, -.045), (-.045, .025, .045), .0013); q.add(E((-.076, -.014, 0), (.0200, .0120, .0230)), .001)
    for a in (-.95, -.50, 0, .50, .95): q.add(Pa([(-.080 - math.cos(a) * .006, -.016, math.sin(a) * .016), (-.080 - math.cos(a) * .0205, -.021, math.sin(a) * .026)], [.0068, .0024], 2, (1, .5, 1)), .004)                       # the shovel on its head
    q.add(Pa([(-.082, -.006, 0), (-.088, .008, 0), (-.084, .021, 0)], [.0065, .0042, .0010], 5), .003); p.append((lump(q, 4200), SH))
    for s in (-1, 1): p += [(ball((-.0735, -.0085, s * .0185), .0040, sub=2), K('gem', 0xd87a18)), (curl([(-.082, -.016, s * .017), (-.094, -.012, s * .030), (-.101, -.004, s * .036)], [.0011, .0010, .0009], 6), LG)] + [(ball((-.103, -.002 + j * .0032, s * (.037 + j * .0012)), .0026, (1.3, .6, 1), 1), K('glaze', 0x6a3a18)) for j in range(3)]
    ang = -.52; m_ = Euler((0, 0, ang), 'XYZ').to_matrix(); O = Vector((-.076, F + .083, 0)); W = lambda v: m_ @ Vector(v) + O; e = turned(p, 0, 0, ang, O)
    def leg(a, b, d, f, w=.0056):
        a, b, d, f = map(Vector, (a, b, d, f)); o = [(curl([a, a.lerp(b, .5) + Vector((0, .002, 0)), b], [w * .9, w * 1.15, w * .8], 9, .8, 5), LG), (curl([b, b.lerp(d, .5), d], [w * .75, w * .92, w * .62], 8, .7, 5), LG), (curl([d, d.lerp(f, .5) + Vector((0, .002, 0)), f], [w * .40, w * .34, w * .22], 6, 1, 4), LG), (ball(b, w * .86, sub=2), LG)]; n = (d - b).normalized(); sd = n.cross(Vector((0, 0, 1))).normalized()
        for t in (.30, .50, .70, .90): r = b.lerp(d, t); o.append((cone(r, r + (sd * (-1 if sd.y > 0 else 1) + n * .7).normalized() * w * 1.5, w * .30, 6), LG))
        return o
    for s in (-1, 1):
        a = W((-.040, -.022, s * .026)); e += leg(a, a + Vector((-.020, -.002, s * .026)), Vector((-.142, F + .010, s * .050)), Vector((-.156, F + .002, s * .046)), .0062)          # front legs on the ground
        a = W((-.010, -.026, s * .030)); e += leg(a, a + Vector((-.012, .002, s * .034)), Vector((-.088, F + .016, s * .078)), Vector((-.092, F + .002, s * .092)))
        a = W((.022, -.026, s * .028)); u = Vector((-.62, .72, s * .40)).normalized(); f = Vector(BALL_AT) + u * (BALL_R + .003); d = Vector(BALL_AT) + Vector((-.90, .36, s * .46)).normalized() * (BALL_R + .008); b = a.lerp(d, .5) + Vector((-.006, .012, s * .030)); e += leg(a, b, d, f)                                         # hind legs on the ball
    g = Clay((bx - BALL_R - .02, by - BALL_R - .02, bz - BALL_R - .02), (bx + BALL_R + .02, by + BALL_R + .02, bz + BALL_R + .02), .0024); g.add(E(BALL_AT, (BALL_R,) * 3), .001)
    for i in range(46): d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized(); g.push(tuple(Vector(BALL_AT) + d * BALL_R), (rng.uniform(.008, .020),) * 3, rng.uniform(-.0045, .0045))
    g.rough(.014, .0040, 8, 4); b = [(lump(g, 13000), K('dirt', 0x6a4a2c))]; at = lambda d, l=0.0: Vector(g.snap(BALL_AT, tuple(Vector(d).normalized()), BALL_R * 1.25)) + Vector(d).normalized() * l; ds = []
    for i in range(48): h_ = 1 - 2 * (i + .5) / 48; a = i * 2.39996; ds.append(Vector((math.sqrt(1 - h_ * h_) * math.sin(a), h_, math.sqrt(1 - h_ * h_) * math.cos(a))))
    for i, d in enumerate(ds):                                                                       # bits of everything you fed him
        n = (d + Vector((rng.gauss(0, .5), rng.gauss(0, .5), rng.gauss(0, .5)))).normalized(); X, Y, N = frame(n, (rng.gauss(0, 1), .3, rng.gauss(0, 1))); p = at(d); k = i % 12
        if k in (0, 5): b.append((put(chip(.0140), p - d * .003, X, (N * .5 + X * .8).normalized(), Y), rng.choice((AU, OLD))))
        elif k == 1: b.append((put(ball((0, 0, 0), 1, sub=1), p, X * .0090, Y * .0072, N * .0080), K('gem', rng.choice((0xc0182c, 0x1a8a5a, 0x2a5ac8)))))
        elif k == 2: b += [(put(gg, p + d * .002, X * .026, N * .026, Y * .026), K('bone', 0xe0d0a8)) for gg, cc in lst(tooth(rng.choice((0, 2)), 420) if isinstance(tooth(0, 420), list) else [(tooth(rng.choice((0, 2)), 420), 0)])]
        elif k == 3: b.append((put(cut_plate(rrect(-.013, -.008, .011, .009, .002, 2), [], -.0014, .0014, .0005, 1), p + d * .001, X, (Y + N * .6).normalized(), (N - Y * .4).normalized()), K('bronze', 0xc08038)))
        elif k == 4: b.append((put(plate([(-.013, -.006), (.004, -.011), (.012, .003), (.001, .011), (-.009, .007)], .004, -.002), p, X, Y, N), K('glaze', 0xb8602c)))
        elif k == 6: b.append((put(tube([(math.sin(q) * .009, math.cos(q) * .009, 0) for q in np.linspace(0, math.tau, 25)], [.0020] * 25, 6), p + d * .001, X, Y, N), AU))
        elif k == 7: b += [(put(gg, p, X, N, Y), cc) for gg, cc in quill((0, -.004, 0), (.004, .030, .004), .0068, K('feather', rng.choice((0xf0e8d8, 0x8a5c30))), .1, (0, 0, 1), .03, .0011, nu=10, nv=6)]
        elif k == 8: b.append((put(plate([(-.004, 0), (.004, 0), (.003, .016), (0, .024), (-.003, .016)], .0022, -.0011), p - d * .003, X, N, Y), K('steel', 0xb0b8c2)))
        elif k == 9: b.append((put(box((0, 0, 0), (.020, .008, .007)), p, X, Y, N), K('wood', 0x8a5a30)))
        elif k == 10: b.append((put(blob((0, 0, 0), .0095, i, .3, 2.2, 2), p, X, Y, N), K('marble', 0xe8e2d8)))
        elif k == 11: b.append((put(curl([(-.012, 0, 0), (-.004, .008, 0), (.006, .007, 0), (.013, 0, 0)], [.0022] * 4, 6), p + d * .0005, X, N, Y), K('iron', 0x8a9098)))
    e.append((blob((-.150, F + .004, .060), .0080, 3, .3, 2, 2, (1.4, .6, 1)), K('dirt', 0x6a4a2c))); e += [(blob((x, F + r * .5, z), r, x * 50, .3, 2, 2, (1.3, .7, 1)), K('dirt', 0x6a4a2c)) for x, z, r in ((.030, .098, .0085), (.120, .076, .0070), (-.020, -.090, .0080), (.148, .010, .0060))]
    stood('beetle', hug_floor(e), None, mid=(0, 0), extra={'ball': b}, tex=2048, fs=1.5)

def key():
    IR, GN = K('blackiron', 0x6a707c), Tint((.30, 1.0, .55), 'glow'); y0 = F + .058; e = []; top = y0 + .222; sh = [(.0001, y0 - .012), (.0088, y0 - .012), (.0088, y0 + .012), (.0100, y0 + .014), (.0100, y0 + .018), (.0086, y0 + .020), (.0084, y0 + .118), (.0130, y0 + .121), (.0150, y0 + .127), (.0130, y0 + .133), (.0092, y0 + .136), (.0098, y0 + .146), (.0098, y0 + .158), (.0170, y0 + .163), (.0190, y0 + .169), (.0150, y0 + .175), (.0001, y0 + .177)]; e.append((lathe(sh, 36), IR)); e += [around((0, y, 0), r, .0020, AU, 40) for y, r in ((y0 + .127, .0150), (y0 + .169, .0190), (y0 + .016, .0101))]
    e.append((curl([(math.sin(a) * .0094, y0 + .030 + a * .0040, math.cos(a) * .0094) for a in np.linspace(math.tau * .8, math.tau * 3.3, 44)], [.0014] * 44, 6, 1, 1), AU))
    bit = [(.006, .006), (.066, .006), (.066, .022), (.050, .022), (.050, .030), (.066, .030), (.066, .046), (.040, .046), (.040, .054), (.066, .054), (.066, .072), (.054, .084), (.048, .072), (.040, .072), (.034, .084), (.026, .072), (.006, .072)]; e += turned([(cut_plate(bit, [[(.016, .012), (.016, .038), (.030, .038), (.030, .012)], [(.014, .050), (.014, .064), (.028, .064), (.028, .050)]], -.0058, .0058, .0016, 2), IR)], 0, 0, 0, (0, y0 + .022, 0)); e += [(tube([(.0225, y0 + .034, z), (.0225, y0 + .060, z)], [.0024] * 2, 6), AU) for z in (0,)]
    c0 = Vector((0, top + .010, 0)); R = .058                                                         # the bow: a ring of thorns with a skull in it
    e.append((loop(c0, R, .0088, (0, 0, 1), 72, 12), IR)); e += [(loop(c0 + Vector((0, 0, s * .0072)), R, .0022, (0, 0, 1), 72, 6), AU) for s in (-1, 1)]
    for a in np.linspace(-2.35, 2.35, 9): o = Vector((math.sin(a), math.cos(a), 0)); e.append((curl([c0 + o * (R + .004), c0 + o * (R + .016) + Vector((o.y, -o.x, 0)) * .002, c0 + o * (R + (.034 if abs(a) < .01 else .026)) + Vector((o.y, -o.x, 0)) * .006 * (1 if a > 0 else -1 if a < 0 else 0)], [.0080, .0052, .0005], 9), IR))
    sk = skull(9000, True, .0, 0xd8ccb0); e += turned(sk, 0, 0, 0, (0, c0.y + .002, .002), .084); lo, hi = size_of(turned(sk, 0, 0, 0, (0, 0, 0), .084)); e += [(curl([c0 + Vector((s * .024, .010, -.006)), c0 + Vector((s * .040, .018, -.006)), c0 + Vector((s * R, .020, -.002))], [.0052, .0046, .0050], 8), IR) for s in (-1, 1)] + [(curl([c0 + Vector((0, -.030, -.008)), c0 + Vector((0, -.046, -.004)), c0 + Vector((0, -R, 0))], [.0070, .0066, .0080], 9), IR), (curl([c0 + Vector((0, .034, -.008)), c0 + Vector((0, .046, -.004)), c0 + Vector((0, R, 0))], [.0070, .0056, .0060], 9), IR)]
    e += [(ball(c0 + Vector((s * .0135, .0045, .0250)), .0052, (1, 1, .6), 2), GN) for s in (-1, 1)]
    b = Clay((-.110, F - .004, -.080), (.110, F + .070, .080), .0023); b.add(Sl((0, F + .012, 0), (.094, .012, .062), .003), .001).add(Sl((0, F + .038, 0), (.074, .020, .048), .003), .002); [b.line([(-.066, F + .046 - h, .048), (0, F + .046 - h, .048), (.066, F + .046 - h, .048)], .0018, -.0026, 2) for h in (0, .018)]; b.cut(E((0, y0 + .002, 0), (.013, .010, .013)), .002); b.rough(.022, .0016, 6, 4); e.append((lump(b, 7000), DK)); e += [(tube([(x + u * .0100, F + .043 - v * .0110, .0485) for u, v in st_], [.0010] * len(st_), 5), GN) for x, ch in zip((-.044, -.026, -.008, .010, .028), 'HADES') for st_ in GREEK[ch if ch in GREEK else 'E']]
    ln = [(R * .72, c0.y - R * .72 - .004, .008), (.074, y0 + .150, .020), (.092, y0 + .080, .034), (.096, y0 + .010, .054), (.098, F + .010, .072), (.070, F + .006, .088), (.024, F + .006, .096), (-.026, F + .006, .092), (-.054, F + .006, .096)]; e += chain(ln, .0098, .0029, IR); stood('key', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.5, glow=1.2)

def necro():
    rng = random.Random(66); PA, GN = K('paper', 0x3a3038), Tint((.62, .22, 1.0), 'glow'); W, R0, yr, zr = .098, .0330, F + .290, .000; e = []; n = 130; turns = 3.4; pts = [(math.cos(-k / n * turns * math.tau) * (R0 - .017 * k / n), math.sin(-k / n * turns * math.tau) * (R0 - .017 * k / n)) for k in range(n + 1)]                                # rolled up from the front, seen from its end
    e.append((grid_shell(lambda u, v: (lambda i: Vector(((v - .5) * 2 * W, yr + pts[i][1] * -1, zr + pts[i][0])))(round(u * n)), n, 6, .0013), PA)); e.append((put(lathe([(.001, -W + .002), (R0 - .0015, -W + .002), (R0 - .0015, W - .002), (.001, W - .002)], 36), (0, yr, zr), (0, 1, 0), (1, 0, 0), (0, 0, 1)), mul(PA, .6)))
    low_ = F + .064; hang = lambda u, v: Vector(((v - .5) * 2 * W * (1 - .015 * math.sin(u * 7 + v * 3)), yr - .002 - (yr - low_) * u + (.012 * noise.noise(Vector((v * 9, 3, 1))) + .008 * noise.noise(Vector((v * 27, 1, 5)))) * (u > .97), zr + R0 + .0004 + .016 * u ** 2 * math.sin(u * 2.6) + .0035 * math.sin(v * 8 + u * 5) * u)); e.append((grid_shell(hang, 60, 44, .0016), PA))
    f = lambda x, y: hang((yr - y) / (yr - low_), x / W / 2 + .5) + Vector((0, 0, .0012)); rows = [(yr - .040 - r * .0205) for r in range(9)]
    for r, y in enumerate(rows):
        x = -W + .016
        while x < W - .022:
            if abs(x + .005) < .036 and .075 < yr - y < .175: x += .0135; continue
            ch = rng.choice('AGDEHKLMNPSTYW'); e += [(tube([f(x + u * .0082, y - v * .0098) for u, v in st_], [.00085] * len(st_), 4), GN) for st_ in GREEK[ch]]; x += .0135 if rng.random() > .16 else .0225
    c0 = f(0, yr - .125); X, Y, N = frame((0, .05, 1)); sl = Clay((-.044, -.044, -.010), (.044, .044, .012), .0013); sl.add(field((-.044, -.044, -.01), (.044, .044, .012), lambda x, y, z: np.maximum(np.hypot(x, y) - .0345 - .0022 * np.sin(np.arctan2(x, y) * 7) - .0012 * np.sin(np.arctan2(x, y) * 12), np.abs(z) - .0040) * .8), .003).cut(E((0, 0, .0070), (.0275, .0275, .0050)), .002); sl.rough(.012, .0006, 3, 2); e += [(put(q, c0 + Vector((0, 0, .003)), X, Y, N), cc) for q, cc in [(lump(sl, 3600), K('wax', 0x5c0a12))]]
    for s in (-1, 1): e.append((strap([c0 + Vector((s * .010, -.024, .002)), c0 + Vector((s * .017, -.050, .007)), c0 + Vector((s * .021, -.076, .006)), c0 + Vector((s * .020, -.098, .009))], (.0135, 0, .002), .0016, 6, .2), K('velvet', 0x8a1420)))
    sk = skull(7000, True, .0, 0xe0d4b8); e += turned(sk, 0, 0, 0, c0 + Vector((0, .002, -.004)), .052); e += [(ball(c0 + Vector((s * .0083, .0032, .0128)), .0030, (1, 1, .6), 2), GN) for s in (-1, 1)]
    for s in (-1, 1):                                                                                # it hangs between two bones, a knuckle on each end
        e += femur((s * .124, F + .034, -.004), (s * .122, yr - .012, -.002), .0150); e.append((tube([(s * (W - .01), yr, zr), (s * (W + .040), yr, zr)], [.0085, .0085], 12), K('bone', 0xd8ccb0))); e.append((put(ball((0, 0, 0), 1, sub=3), (s * (W + .046), yr, zr), (.0115, 0, 0), (0, .0145, 0), (0, 0, .0145)), K('bone', 0xd8ccb0))); e += [(loop((s * .123, yr - .004 + j * .0004, zr), .0178, .0024, (s * (.55 if j % 2 else -.55), .75, .2 * (j - 1)), 28, 6), K('leather', 0x3a1c14)) for j in range(4)]
    b = Clay((-.160, F - .004, -.070), (.160, F + .062, .075), .0024); b.add(Sl((0, F + .012, 0), (.146, .012, .054), .003), .001); [b.add(E((s * .124, F + .026, -.004), (.026, .018, .026)), .008) for s in (-1, 1)]; b.rough(.022, .0022, 4, 4); b.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .001); e.append((lump(b, 6500), DK)); stood('necro', hug_floor(e), None, mid=(0, 0), tex=2048, fs=1.5, glow=1.0)

def chisel():
    rng = random.Random(31); MB = K('marble', 0xf2eee6); W, H, D = .098, .086, .066; y = F + H; c = Clay((-W - .012, F - .004, -D - .012), (W + .012, F + 2 * H + .014, D + .016), .0022); c.add(Sl((0, y, 0), (W, H, D), .003), .001)
    for p, n in (((-W, y + H * .6, D), (-1, .7, .7)), ((W, y + H, .0), (.9, 1, .15)), ((-W * .3, y + H, -D), (0, 1, -1)), ((W, y - H * .2, D), (1, -.1, .6)), ((-W, y + H, -D * .4), (-1, .8, -.3))): n = Vector(n).normalized(); o = Vector(p) - n * rng.uniform(.014, .026); c.cut(field(tuple(Vector(p) - Vector((.07,) * 3)), tuple(Vector(p) + Vector((.07,) * 3)), lambda x, yy, z, n=n, o=o: -((x - o.x) * n.x + (yy - o.y) * n.y + (z - o.z) * n.z)), .003)       # rough lumps knocked off
    rc = Vector((-.018, y - .006, D)); c.cut(field((rc.x - .062, rc.y - .062, D - .03), (rc.x + .062, rc.y + .062, D + .016), lambda x, yy, z: np.maximum(np.hypot(x - rc.x, yy - rc.y) - .056, D - .0135 - z)), .002)                                                # a flower half cut out of it
    c.add(field((rc.x - .062, rc.y - .062, D - .03), (rc.x + .062, rc.y + .062, D + .016), lambda x, yy, z: np.maximum(np.abs(np.hypot(x - rc.x, yy - rc.y) - .0535) - .0030, np.abs(z - D + .007) - .0085)), .003)
    for k in range(8):
        a = k / 8 * math.tau + .2; o = Vector((math.sin(a), math.cos(a), 0))
        if k in (1, 2): c.add(E(tuple(rc + o * .030 + Vector((0, 0, -.011))), (.017, .020, .0050), (0, 0, -a)), .004); continue
        c.add(E(tuple(rc + o * .029 + Vector((0, 0, -.0085))), (.0115, .0215, .0090), (0, 0, -a)), .002); c.line([tuple(rc + o * t + Vector((0, 0, .001))) for t in (.014, .030, .046)], .0022, -.0030)
    c.add(E(tuple(rc + Vector((0, 0, -.006))), (.0125, .0125, .0110)), .002)
    for i in range(24): u, v = rng.uniform(-W * .9, W * .9), rng.uniform(-H * .85, H * .85); (math.hypot(u - rc.x, v + .006) > .062) and c.line([(u - .009, y + v - .010, D), (u, y + v, D), (u + .009, y + v + .010, D)], .0024, -.0024)
    c.rough(.020, .0013, 5, 4); c.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .001); e = [(lump(c, 17000), MB)]; tp = Vector(c.snap((.026, y - .002, 0), (0, 0, 1), .12)); d = Vector((.62, .52, .60)).normalized(); X, Y, N = frame(d, (-.5, .8, 0))
    ch = [(put(plate([(-.0085, .0), (.0085, .0), (.0070, .030), (.0048, .040), (-.0048, .040), (-.0070, .030)], .0060, -.0030), (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), K('bronze', 0xd89c48)), (lathe([(.0001, .036), (.0056, .036), (.0058, .090), (.0074, .096), (.0078, .104), (.0001, .104)], 24), K('bronze', 0xd89c48)), (lathe([(.0001, .100), (.0090, .100), (.0108, .108), (.0098, .128), (.0112, .146), (.0106, .152), (.0001, .154)], 28), K('wood', 0x9a6434)), around((0, .1035, 0), .0092, .0024, AU, 30), around((0, .1480, 0), .0110, .0022, AU, 30)]; e += [(put(g, tp - d * .004, X, N, Y), cc) for g, cc in ch]
    ml = [(lathe([(.0001, 0), (.0225, 0), (.0265, .004), (.0290, .016), (.0300, .036), (.0280, .056), (.0245, .064), (.0001, .066)], 40), K('wood', 0x8a5a30)), (lathe([(.0001, -.105), (.0080, -.105), (.0100, -.100), (.0088, -.070), (.0076, -.030), (.0090, .002), (.0001, .004)], 28), K('wood', 0xb8844c))] + [around((0, h, 0), r, .0024, BRZ, 60) for h, r in ((.012, .0285), (.053, .0286))]; a = 1.12; e += turned(ml, .10, 0, -a + math.pi, (-.082, F + .030, .098))[:0]; e += turned(ml, 0, 0, .0, (0, 0, 0))[:0]
    e += turned(turned(ml, 0, 0, -math.pi / 2), 0, -.28, 0, (.028, F + 2 * H + .0290, -.008))                 # the mallet lies on top
    for i in range(26): x, z = rng.uniform(-.115, .125), rng.uniform(D + .010, D + .056); r = rng.uniform(.0022, .0085) * (1.2 if i < 5 else .8); e.append((blob((x, F + r * .45, z), r, i, .34, 2.3, 2, (1.4, .7, 1)), MB))
    stood('chisel', hug_floor(e), None, mid=(0, .008), tex=2048, fs=1.5)

def build(part): globals()[part]()
