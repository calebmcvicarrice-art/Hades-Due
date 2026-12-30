# The relics added on 31 December 2026, first half: loaded dice, merchant's scale, theatre mask, thyrsus,
# wisdom scroll, Arachne's web, hunting snare, golden hind. The other half is in relics_more2.py.
import kit
from kit import *
from shapes import *
from symbols import lump, hoopish
from bones import tooth
from machine import cut_plate, rrect
from machine import scroll as volute
from relics_hades import aim
from relics_cursed import stood, coin

E, Pa, Sl = Clay.ell, Clay.path, Clay.slab
F = -.2165                                                                                       # the shelf
AU, OLD, BRZ, AG, FE = K('gold', 0xecae38), K('oldgold', 0xc0903a), K('bronze', 0xc08038), K('silver', 0xdfe6ee), K('blackiron', 0x6c727c)
INK, IVY, IVY2, WINE = K('glaze', 0x0a0706), K('leaf', 0x3f7a2c), K('leaf', 0x2a5a24), K('velvet', 0x6a1c8c)

def put(geo, p, X, Y, Z):
    """one shape with its own x, y and z axes laid along X, Y and Z at p"""
    vs, fs = geo; p, X, Y, Z = Vector(p), Vector(X), Vector(Y), Vector(Z); out = []
    for v in vs: q = T(v); out.append(V(*(p + X * q.x + Y * q.y + Z * q.z)))
    return out, fs
def frame(n, up=(0, 1, 0)):
    """right, up and out for a surface that looks along n"""
    n = Vector(n).normalized(); u = Vector(up); u = (u - n * u.dot(n)); u = (u if u.length > 1e-4 else Vector((0, 0, 1)) - n * n.z).normalized(); return u.cross(n), u, n
def around(c, r, th, col, n=72, s=8): return (tube([(c[0] + math.sin(k / n * math.tau) * r, c[1], c[2] + math.cos(k / n * math.tau) * r) for k in range(n + 1)], [th] * (n + 1), s), col)

def mound(rx, rz, h, seed=1, edge=.013, amp=.0055, vox=.0024):
    """a patch of ground with a thick edge; done() gives it its flat bottom"""
    lo, hi = (-rx * 1.12, F - .010, -rz * 1.12), (rx * 1.12, F + edge + h + .045, rz * 1.12); c = Clay(lo, hi, vox)
    c.add(Clay.field(lo, hi, lambda x, y, z: np.maximum((np.hypot(x / rx, z / rz) - 1) * min(rx, rz), (y - F - edge - h * np.clip(1 - (x / rx) ** 2 - (z / rz) ** 2, 0, 1) ** .8) * .8)), .002); c.rough(.045, amp, seed, 4); return c
def done(c): c.soften(1); c.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .002); return c

# ---------------- Hermes: loaded dice ----------------
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
def die(s, top, front, right, seed, col, broken=None):
    """a bone die with the old dot in a ring. broken: a corner that came off and shows the lead inside"""
    h = s / 2; c = Clay((-h - .008,) * 3, (h + .008,) * 3, .00165); c.add(Sl((0, 0, 0), (h, h, h), s * .115), .001); out = []
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    for n, (N, U, W) in zip((top, front, right, 7 - top, 7 - front, 7 - right), ((Y, X, Z), (Z, X, Y), (X, Z, Y), (-Y, X, Z), (-Z, X, Y), (-X, Z, Y))):
        for u, v in PIPS[n]:
            q = N * h + (U * u + W * v) * s * .255
            if broken and (q - Vector(broken) * h).length < s * .30: continue
            c.cut(E(tuple(q), (s * .078,) * 3), .0012); c.line([tuple(q + (U * math.cos(a) + W * math.sin(a)) * s * .118) for a in np.linspace(0, math.tau, 26)], .0015, -.0020, 1, False); out.append((ball(q - N * s * .040, s * .070, sub=3), INK))
    if broken:
        b = Vector(broken) * h; c.cut(E(tuple(b * 1.02), (s * .27, s * .24, s * .26), (.4, .3, .2)), .0015)
        for i in range(9): r = random.Random(seed + i); d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); c.cut(E(tuple(b * .92 + d * s * .20), (s * .075, s * .055, s * .065), (i, i * 2, 0)), .001)
        g = Clay((-h,) * 3, (h,) * 3, .0022); g.add(E(tuple(b * .62), (s * .20,) * 3), .002); g.rough(.02, .003, seed, 3); out.append((lump(g, 1600), K('steel', 0x5c626c)))
        for k in range(3): a = Vector(broken); a[k] *= -.1; c.crease([tuple(b * .80 + (a * h - b * .8) * t + Vector((math.sin(t * 9 + k), math.cos(t * 7 + k), math.sin(t * 11))) * .004) for t in np.linspace(.15, .95, 7)], .0011, .0030, .1, 5, .002)
    c.rough(.05, .0011, seed, 3); return [(lump(c, 26000), col)] + out
def dice():
    s, t = .182, .152; th = math.radians(24); r_ = lambda k: k * .115 * .29; e = turned(die(s, 6, 5, 4, 3, K('bone', 0xe8d8b0)), 0, 0, 0, (-.092, F + s / 2, -.012))
    x0 = t * math.sin(th) - r_(t) * .5 + .0005; low = Vector((x0, F, 0)); m = Euler((0, 0, th), 'XYZ').to_matrix(); mid = low + m @ Vector((t / 2, t / 2, 0)) - Vector((0, r_(t) * 1.15, 0)); e += turned(die(t, 1, 6, 3, 8, K('bone', 0xdcc696), (1, 1, 1)), 0, 0, th, (mid.x, mid.y, .004))
    foot = low + m @ Vector((t - r_(t), 0, 0)); rng = random.Random(4); k = 0; y = F; r, th_ = .0300, .0030
    while y + th_ * 2.9 < foot.y - .001: e.append((spun(coin(r, th_), rng.uniform(0, 6)), rng.choice((AU, OLD)))); e[-1] = (put(e[-1][0], (foot.x + .004 + rng.uniform(-.003, .003), y + th_ * 1.45, .004 + rng.uniform(-.004, .004)), (1, 0, 0), (0, 1, 0), (0, 0, 1)), e[-1][1]); y += th_ * 2.9
    for x, z, a, b in ((-.060, .118, 0, 0), (.030, .112, 0, 0), (-.012, .128, .30, .1), (.118, .094, 0, 0), (-.150, .108, 0, 0)):
        n = Vector((math.sin(b), math.cos(a), math.sin(a))).normalized(); X, Z_, N = frame(n, (0, 0, 1)); e.append((put(coin(r * .92, th_), (x, F + th_ * 1.45 + math.sin(a) * r * .9, z), X, N, Z_), AU if x < .1 else OLD))
    stood('dice', turned(e, 0, -.36, 0), None, mid=None, tex=1536, fs=1.5)

# ---------------- Hermes: merchant's scale ----------------
def scale():
    e = []; Y0, W, tilt = .128, .148, .085; prof = [(.001, .150), (.0095, .148), (.0120, .140), (.0085, .131), (.0125, .122), (.0165, .112), (.0125, .101), (.0082, .094), (.0110, .086), (.0085, .078), (.0078, .060)]; e.append(vessel(prof, BRZ, 60, 48))
    e.append((lathe([(.0078, .062), (.0105, -.020), (.0128, -.128), (.0145, -.134)], 20, .16, 10), BRZ)); e.append(vessel([(.001, -.126), (.0150, -.127), (.0205, -.133), (.0185, -.140), (.0150, -.146), (.0230, -.154), (.0330, -.163), (.0300, -.170), (.0260, -.173), (.0420, -.180), (.0660, -.190), (.0800, -.200), (.0850, -.208), (.0840, -.2145), (.0800, F), (.001, F)], BRZ, 90, 80))
    e += [around((0, y, 0), r, t, AU) for y, r, t in ((-.1355, .0200, .0026), (-.1645, .0328, .0024), (-.2060, .0846, .0030))]; e += [(ball((math.sin(a) * .0615, -.1870, math.cos(a) * .0615), .0044, (1, .7, 1), 2), AU) for a in np.arange(20) / 20 * math.tau]
    m = Euler((0, 0, tilt), 'XYZ').to_matrix(); at = lambda x, y, z=0: Vector((0, Y0, 0)) + m @ Vector((x, y, z))                            # the beam tips to the side with the tooth
    for d in (-1, 1):
        e.append((curl([at(0, 0), at(d * .040, .010), at(d * .090, .004), at(d * W * .92, -.004), at(d * (W + .006), .006), at(d * (W + .004), .018), at(d * (W - .010), .016)], [.0092, .0082, .0062, .0052, .0044, .0036, .0010], 12, .8, 6), BRZ)); e.append((ball(at(d * .040, .010), .0092, (.7, 1.1, 1), 3), AU)); e.append((ball(at(d * .094, .004), .0074, (.7, 1.1, 1), 3), AU))
        for k in range(4): e += quill(at(d * (.0035 + k * .0012), .046 - k * .0055), at(d * (.060 - k * .008), .078 - k * .016), .0070, K('goldfeather', 0xf0bc48), -d * .10, (0, 0, 1), .04, .0012, nu=14, nv=6)                                                       # Hermes' wings
    e += [(put(lathe([(.001, .058), (.0030, .0565), (.0045, .053), (.0028, .049), (.0052, .045), (.0062, .036), (.0056, .026), (.0085, .018), (.0100, .010), (.001, .008)][::-1], 24), (0, Y0, 0), m @ Vector((1, 0, 0)), m @ Vector((0, 1, 0)), (0, 0, 1)), AU), (ball((0, Y0, 0), .0150, (1, 1, .9), 4), AU), (hoopish((0, Y0, .0120), .0098, .0022), BRZ), (ball((0, Y0, .0135), .0060, (1, 1, .6), 3), K('gem', 0xe8a010))]; tip = at(0, -.050, .0170); e.append((curl([at(0, 0, .0150), at(0, -.026, .0168), tip], [.0030, .0026, .0006], 8), AU))
    for d, drop in ((-1, .172), (1, .172)):
        h = at(d * W * .985, -.0055); e.append((loop(h - Vector((0, .0062, 0)), .0068, .0015, (0, 0, 1), 28, 8), AU)); top = h - Vector((0, .0150, 0)); pan = h - Vector((0, drop, 0)); R = .0600; e.append((loop(top, .0052, .0014, (1, 0, 0), 24, 8), AU))
        q = [(.0005, .0016), (.030, .0030), (.050, .0100), (R - .0020, .0205), (R, .0222), (R + .0020, .0212), (R + .0006, .0185), (.052, .0070), (.031, -.0006), (.010, -.0028), (.0005, -.0030)]; e.append(vessel(q, BRZ, 60, 80, c=tuple(pan))); e.append(around(tuple(pan + Vector((0, .0216, 0))), R, .0019, AU))
        for a in (.5, .5 + math.tau / 3, .5 + math.tau * 2 / 3): b = pan + Vector((math.sin(a) * R, .0215, math.cos(a) * R)); e += chain([top - Vector((0, .0050, 0)), top.lerp(b, .5), b], .0046, .00125, AU); e.append((ball(b, .0034, sub=2), AU))
        if d < 0:
            g = tooth(0, 2600, False); e += turned(g, -.30, .5, 1.15, tuple(pan + Vector((.002, .0270, .004))), .066)
        else:
            rng = random.Random(6)
            for i, (x, z) in enumerate(((0, .014), (-.028, -.008), (.026, -.012), (.004, -.032), (-.024, .024), (.028, .018), (0, .002), (.016, .006), (-.014, -.006), (.004, .016), (.002, -.004))): lift = .0062 + .0055 * (i >= 5) + .0055 * (i >= 7) + .0055 * (i >= 9) + .005 * (i >= 10) + .010 * (x * x + z * z) / .0016 * .35; n = (Vector((-x * 6, 1, -z * 6)) + Vector((rng.uniform(-.12, .12), 0, rng.uniform(-.12, .12)))).normalized(); X, Z_, N = frame(n, (0, 0, 1)); e.append((put(coin(.0170, .0021), pan + Vector((x * .8, lift, z * .8)), X, N, Z_), rng.choice((AU, AU, OLD))))
    stood('scale', e, None, mid=(0, 0), tex=1536, fs=1.7)

# ---------------- Dionysus: theatre mask ----------------
def theatre(sad, col, hair):
    c = Clay((-.150, -.190, -.030), (.150, .200, .135), .00205); on = lambda pts, l=0.0: [c.snap((x, y, .05), (0, 0, 1), .16, l) for x, y in pts]; lo, hi = (-.16, -.2, -.05), (.16, .2, .14)
    c.add(E((0, .010, 0), (.110, .146, .082)), .01).add(E((0, .078, .004), (.111, .086, .078)), .03).add(E((0, -.094, .014), (.074, .070, .064)), .035)
    for d in (-1, 1): c.add(E((d * .058, -.022 - .012 * sad, .050), (.034, .030 + .008 * sad, .030)), .025)
    c.add(Pa([(0, .056, .074), (0, .022, .092), (0, -.006, .106)], [.0095, .0130, .0165], 5), .014)
    for d in (-1, 1): c.add(E((d * .0165, -.010, .092), (.0120, .0105, .0120)), .008); c.cut(E((d * .0095, -.019, .100), (.0050, .0045, .008)), .002)
    brow = (lambda d: [(d * .014, .084), (d * .044, .070), (d * .078, .044), (d * .098, .020)]) if sad else (lambda d: [(d * .016, .054), (d * .040, .082), (d * .070, .082), (d * .096, .050)])
    eye = (lambda d: [(d * .026, .046), (d * .052, .032), (d * .080, .006)]) if sad else (lambda d: [(d * .024, .022), (d * .052, .042), (d * .080, .018)])
    mouth = [(-.062, -.126), (-.038, -.082), (0, -.064), (.038, -.082), (.062, -.126)] if sad else [(-.074, -.042), (-.044, -.084), (0, -.100), (.044, -.084), (.074, -.042)]; mr = [.0070, .0165, .0215, .0165, .0070] if sad else [.0070, .0200, .0275, .0200, .0070]
    for d in (-1, 1):
        c.add(Pa(on(brow(d), -.002), [.0085, .0110, .0100, .0045], 6), .009); c.add(Pa(on(eye(d), -.004), [.0120, .0185, .0115], 6), .006)
        if sad: c.crease(on([(d * .026, -.012), (d * .050, -.040), (d * .060, -.080)]), .0060, .0050, .5, 6)
        else: c.crease(on([(d * .024, -.004), (d * .058, -.022), (d * .086, -.030)]), .0055, .0045, .5, 6); [c.crease(on([(d * .090, .020 + k * .013), (d * .101, .024 + k * .018)]), .0028, .0026, .3, 5) for k in (-1, 0, 1)]
    for y, w in ((.108, .046), (.123, .036)) if sad else (): c.crease(on([(-w, y - .012), (-w * .4, y), (0, y - .006), (w * .4, y), (w, y - .012)]), .0040, .0034, .4, 6)
    c.add(Pa(on(mouth, -.004), [r + .0110 for r in mr], 7), .007); front = [on([p])[0][2] for p in mouth]
    c.cut(Pa([(x, y, z - .02) for (x, y), z in zip(mouth, front)], mr, 7, (1, 1, 4.5)), .0025)
    for d in (-1, 1): c.cut(Pa([(x, y, .058) for x, y in eye(d)], [.0058, .0115, .0052], 6, (1, 1, 6)), .0025)
    c.cut(Clay.field(lo, hi, lambda x, y, z: z + .001), .002).cut(E((0, .004, -.012), (.098, .136, .072)), .004); c.rough(.05, .0009, 5 + sad, 3); p = [(lump(c, 34000), col)]
    p.append(((lambda g: g)(grid_shell(lambda u, v: Vector(((u - .5) * .176 * math.sin(math.pi * (v * .86 + .09)) ** .6, (v - .5) * .240 - .004, .012 + .030 * math.sin(math.pi * u) * math.sin(math.pi * v))), 20, 24, .003)), K('velvet', 0x0c0610)))        # darkness behind the eyes
    for row, (n, R, y0, z0, r) in enumerate(((13, .104, .070, .046, .0165), (12, .088, .064, .064, .0150))):                                                                                                                              # rows of snail-shell curls
        for i in range(n):
            a = (i / (n - 1) - .5) * (3.7 if row == 0 else 2.7); x, y = math.sin(a) * R * 1.10, y0 + math.cos(a) * R * .92; z = z0 - .030 * abs(math.sin(a)) ** 3; d = 1 if x > 0 else -1; p.append((ball((x, y, z - .004), r * .92, (1, 1, .62), 3), hair)); p.append(volute((x, y, z + r * .42), r * .84, 1.7, r * .20, hair, d=d, a0=a)) if not isinstance(volute((0, 0, 0), .01, 1, .001, hair), list) else p.extend(volute((x, y, z + r * .42), r * .84, 1.7, r * .20, hair, d=d, a0=a))
    for d in (-1, 1):                                                                                                                                                                                                                    # a wine red ribbon tied at each temple
        p.append((ball((d * .112, .020, .026), .0100, (1, 1.1, .8), 3), WINE)); p.append((strap([(d * .112, .018, .028), (d * .128, -.020, .036), (d * .118, -.064, .030), (d * .130, -.108, .024)], [(.014, 0, .004), (.016, 0, -.006), (.016, 0, .008), (.018, 0, -.002)], .0026, 9), WINE))
    return p
def mask():
    e = []; k = .80; y = F + .032
    e += turned(theatre(1, K('silver', 0xb8b4c8), K('blackiron', 0x584a70)), -.05, .30, -.17, (.088, y + .190 * k + .034, -.034), k); e += turned(theatre(0, K('gold', 0xf0b840), K('oldgold', 0x9a5a20)), -.05, -.20, .13, (-.072, y + .190 * k + .002, .022), k)
    e.append(vessel([(.001, F + .034), (.118, F + .034), (.126, F + .031), (.129, F + .026), (.124, F + .020), (.128, F + .014), (.138, F + .010), (.140, F + .004), (.137, F), (.001, F)], K('marble', 0x5a3a6a), 60, 96)); e.append(around((0, F + .0265, 0), .1288, .0026, AU, 96))
    for x, h, z in ((.080, .150, -.062), (-.066, .120, -.030)): e.append((tube([(x, F + .030, z), (x, F + h, z + .004)], [.0075, .0062], 14), BRZ)); e.append(around((x, F + .036, z), .0100, .0030, AU, 40)); e.append((curl([(x, F + h - .004, z + .004), (x, F + h + .004, z + .014), (x, F + h - .002, z + .030)], [.0062, .0060, .0050], 10), BRZ))
    stood('mask', e, None, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- Dionysus: thyrsus ----------------
def thyrsus():
    rng = random.Random(12); e = [crag([(-.036, -.200, .004, .050), (.034, -.202, -.006, .052), (.004, -.196, .034, .044), (-.004, -.198, -.036, .044), (.074, -.212, .018, .030), (-.080, -.212, -.010, .028)], K('mossy', 0x7a7068), 4, 7000)]
    lean = lambda y: Vector(((y + .19) * -.045, y, 0)); e.append((tube([lean(y) for y in np.linspace(-.205, .090, 24)], [.0105 + .0014 * abs(math.sin((y + .2) * 34)) ** 8 for y in np.linspace(-.205, .090, 24)], 14), K('wood', 0x9a6a34)))
    c0 = lean(.150); H = .148; n = 74; R = lambda t: .0560 * math.sin(math.pi * (.13 + .860 * t ** .95)) ** .72; sc = Clay((-1.15, -1.15, -.5), (1.15, 1.2, .5), .055)                       # a real pine cone: scales in spirals, open below and shut at the top
    sc.add(E((0, -.10, 0), (.92, 1.0, .20)), .02).add(E((0, .52, .10), (.66, .44, .24)), .18).add(E((0, .60, .30), (.17, .13, .16)), .10); sc.crease([(-.55, .30, .33), (0, .47, .38), (.55, .30, .33)], .09, .05, .5, 5); sc = lump(sc, 420)
    e.append((loft(lambda t, a: tuple(c0 + Vector((math.sin(a) * R(1 - t) * .72, (.5 - t) * H * .96, math.cos(a) * R(1 - t) * .72))), 24, 32), K('wood', 0x2c170a)))
    for i in range(n):
        t = ((i + .5) / n) ** .96; a = i * 2.39996; out = Vector((math.sin(a), 0, math.cos(a))); tilt = .98 - 1.10 * t; D = Vector((0, 1, 0)) * math.cos(tilt) + out * math.sin(tilt); N = out * math.cos(tilt) - Vector((0, 1, 0)) * math.sin(tilt); w = .0172 * (.50 + .62 * math.sin(math.pi * clamp(t * .80 + .16))) * rng.uniform(.95, 1.05); p = c0 + Vector((0, (t - .5) * H - .004, 0)) + out * R(t) * .84
        e.append((put(sc, p, D.cross(N) * w, D * w * 1.20, N * w * .95), K('wood', rng.choice((0xb07a3c, 0xa06a30, 0xc08a48)))))
    for lane, (ph, turns) in enumerate(((0, 3.1), (2.6, 2.7))):                                                                                    # ivy climbs it
        way = [lean(y) + Vector((math.sin(ph + t * turns * math.tau), 0, math.cos(ph + t * turns * math.tau))) * (.0165 + .010 * math.sin(math.pi * t)) for t, y in zip(np.linspace(0, 1, 40), np.linspace(-.178, .068, 40))]; e.append((curl(way, [.0030 - .0014 * t for t in np.linspace(0, 1, 40)], 7, 1, 2), K('wood', 0x5a4a20)))
        for j in range(2, 39, 4 if lane else 3):
            p = way[j]; o = (p - lean(p.y)).normalized(); s = (o.cross(Vector((0, 1, 0))) * rng.choice((-1, 1)) + Vector((0, rng.uniform(-.7, .5), 0)) + o * .75).normalized(); L_ = rng.uniform(.038, .056); e.append((curl([p, p + s * .008 + Vector((0, .003, 0)), p + s * .014], [.0014, .0012, .0010], 5), IVY2)); e += leaf(p + s * .013, p + s * (.013 + L_), L_ * .46, rng.choice((IVY, IVY2, K('leaf', 0x5a9238))), 5, tuple((o + Vector((0, .35, .55))).normalized()), .10, .0014, 12, 7, depth=.34)
    for x, z, y in ((.034, .030, -.040), (-.040, .024, .040)): e += [(g, c) for g, c in bunch((x, y, z), .0085, rng, (0x5a1c8c, 0x7030a8, 0x48146e), (1, 3, 5, 5, 4, 2, 1), None, 2)]
    kn = lean(.066) + Vector((0, 0, .013)); e.append((ball(kn, .0095, (1.2, .85, .8), 3), WINE)); e.append((strap([lean(.066) + Vector((math.sin(a) * .0130, 0, math.cos(a) * .0130)) for a in np.linspace(0, math.tau, 13)], [(0, .013, 0)] * 13, .0026, 4), WINE))
    for d in (-1, 1):
        e.append((strap([kn, kn + Vector((d * .026, .016, .006)), kn + Vector((d * .046, .004, .008)), kn + Vector((d * .026, -.010, .006)), kn], [(.004, .013, 0)] * 5, .0022, 7), WINE)); e.append((strap([kn, kn + Vector((d * .016, -.030, .014)), kn + Vector((d * .040, -.062, .010)), kn + Vector((d * .034, -.104, .022))], [(.013, .004, 0), (.014, 0, -.005), (.015, 0, .006), (.018, .004, 0)], .0022, 8), WINE))
    stood('thyrsus', e, None, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- Athena: wisdom scroll ----------------
GREEK = {'A': [[(0, 1), (.5, 0), (1, 1)], [(.22, .62), (.78, .62)]], 'G': [[(.1, 1), (.1, 0), (.9, 0)]], 'D': [[(0, 1), (.5, 0), (1, 1), (0, 1)]], 'E': [[(.9, 0), (.1, 0), (.1, 1), (.9, 1)], [(.1, .5), (.7, .5)]], 'H': [[(.05, 0), (.05, 1)], [(.95, 0), (.95, 1)], [(.05, .5), (.95, .5)]], 'O': [[(.5 + .5 * math.sin(a), .5 - .5 * math.cos(a)) for a in np.linspace(0, math.tau, 13)]], 'K': [[(.1, 0), (.1, 1)], [(.9, 0), (.1, .55), (.9, 1)]], 'L': [[(0, 1), (.5, 0), (1, 1)]], 'M': [[(0, 1), (.1, 0), (.5, .7), (.9, 0), (1, 1)]], 'N': [[(.05, 1), (.05, 0), (.95, 1), (.95, 0)]], 'P': [[(.1, 1), (.1, 0), (.9, 0), (.9, 1)]], 'S': [[(.9, 0), (.1, 0), (.6, .5), (.1, 1), (.9, 1)]], 'T': [[(0, 0), (1, 0)], [(.5, 0), (.5, 1)]], 'Y': [[(0, 0), (.5, .5), (1, 0)], [(.5, .5), (.5, 1)]], 'W': [[(.1, 1), (.35, 1), (.1, .4), (.5, 0), (.9, .4), (.65, 1), (.9, 1)]], 'I': [[(.5, 0), (.5, 1)]]}
def page(h, w):
    rng = random.Random(21); img = canvas(h, w, 0xf0dcae); lay(img, fog(h, w, 7, 4) - .35, 0xc8a466, .8); lay(img, fog(h, w, 60, 9, 3) - .5, 0xa8803e, .7); fib = np.random.default_rng(3); [ink(img, [(0, y), (w, y + fib.uniform(-3, 3))], 1.2, 0xc09a58, .28, bend=False) for y in fib.uniform(0, h, 110)]
    q = sprite('s2'); k = int(h * .30); f = np.stack([resize(q[..., j], k, k) for j in range(4)], -1); lum = f[..., :3] @ np.array((.3, .59, .11), np.float32); y0, x0 = int(h * .045), (w - k) // 2; a = np.clip(f[..., 3], 0, 1) * np.clip(1.15 - lum * 1.05, .12, 1); part = img[y0:y0 + k, x0:x0 + k]; part[:] = part * (1 - a[..., None]) + rgb(0x3a1c0c) * a[..., None]
    for sx in (-1, 1):                                                                              # an olive twig on either side of the owl
        pts = [(w / 2 + sx * (k * .58 + t * w * .16), y0 + k * (.86 - .62 * t)) for t in np.linspace(0, 1, 6)]; ink(img, pts, 4, 0x4a3414)
        for (x, y), s in [(q, k) for q in pts[1:] for k in (1, -1)]: ink(img, [(x, y), (x + sx * 20 * s, y - 13), (x + sx * 38 * s, y - 22)], 19, 0x55702a, .95, .8)
    y = int(h * .40); ink(img, [(w * .10, y), (w * .90, y)], 3, 0x8a2a14); y += int(h * .035); s = h * .030; words = ('SOPIA', 'TON', 'ATHENAS', 'GNWSIS', 'KAI', 'TEXNH', 'LOGOS', 'EPOS', 'MANTEIA', 'NOMOS', 'POLIS', 'EN', 'DIKH', 'OLYMPOS', 'MHTIS')
    first = True
    while y < h * .93:
        x = w * .10; col = 0x8a2a14 if first else 0x2a160a
        while True:
            wd = rng.choice(words); L_ = sum((.50 if c == 'I' else 1.0) * s * .98 for c in wd if c in GREEK)
            if x + L_ > w * .91: break
            for c in wd:
                if c not in GREEK: continue
                g = .50 if c == 'I' else 1.0; j = rng.uniform(-1.2, 1.2); [ink(img, [(x + (u - (.25 if c == 'I' else 0)) * s * .74, y + v * s + j) for u, v in st_], 3.1, col, .92, bend=False) for st_ in GREEK[c]]; x += s * .98 * g
            x += s * .55
        y += s * 1.62; first = False
    return img
def scroll():
    H, X0, R0 = .286, .112, .0300; y0 = F + .050; e = []; img = page(1100, int(1100 * (2 * X0) / H)); mid = (0, y0 + H / 2, 0); pic = picture('scrollpage', img, o=mid, ux=(X0, 0, 0), uy=(0, H / 2, 0)); z = lambda x: .0290 - .016 * math.cos(x / X0 * math.pi / 2)
    e.append((grid_shell(lambda u, v: Vector((-X0 + 2 * X0 * u, y0 + H * v + .0022 * math.sin(u * 9) * (v > .98 or v < .02), z(-X0 + 2 * X0 * u))), 60, 40, .0016), pic)); PAP = K('paper', 0xe6cf98)
    for d in (-1, 1):
        cx, cz = d * (X0 + .004), z(X0) - R0 + .0008; n = 150; turns = 4.3; pts = []                                                                         # the rolled up part, a true spiral you can see from above
        for i in range(n + 1): t = i / n; a = -t * turns * math.tau; r = R0 - (R0 - .0125) * t; pts.append((cx + d * math.sin(-a) * r * 1.0, cz + math.cos(a) * r))
        e.append((grid_shell((lambda u, v, pts=pts, d=d: (lambda i: Vector((pts[i][0], y0 + H * (v if d > 0 else 1 - v), pts[i][1])))(round(u * n))), n, 3, -.0011 if d > 0 else -.0011), PAP)); e.append((lathe([(.001, y0 + .0012), (R0 - .0012, y0 + .0012), (R0 - .0012, y0 + H - .0040), (.001, y0 + H - .0040)][::-1], 40, c=(cx, 0, cz)), mul(PAP, .55)))
        W = K('wood', 0x6a3a1c); e.append((lathe([(.001, y0 - .012), (.0095, y0 - .012), (.0095, y0 + H + .012), (.001, y0 + H + .012)][::-1], 24, c=(cx, 0, cz)), W))
        for s, y in ((1, y0 + H), (-1, y0)):                                                                                                                 # gold caps, a turned knob on top and a foot below
            cap = [(.001, .0070), (.0290, .0070), (.0345, .0050), (.0350, .0022), (.0335, .0002), (.001, .0002)]; kn = [(.001, .0445), (.0070, .0435), (.0125, .0385), (.0140, .0315), (.0110, .0250), (.0085, .0220), (.0120, .0180), (.0150, .0135), (.0110, .0095), (.0100, .0060)] if s > 0 else [(.001, .0500), (.0230, .0500), (.0250, .0470), (.0220, .0420), (.0120, .0370), (.0090, .0290), (.0120, .0220), (.0165, .0170), (.0110, .0110), (.0100, .0060)]
            for pr, col in ((cap, AU), (kn, AU)): g = lathe([(r, y + s * h) for r, h in pr][::s], 40, c=(cx, 0, cz)); e.append((g, col))
            e.append((around((cx, y + s * .0036, cz), .0350, .0017, OLD, 64)))
        e.append((ball((cx, y0 + H + .0315, cz + .0128), .0050, (1, 1, .6), 3), K('gem', 0x3a78c8)))
    for t in (0, 1): e.append((tube([(x, y0 + (H - .0015) * t + .0008, z(x) + .0012) for x in np.linspace(-X0 * .97, X0 * .97, 30)], [.0013] * 30, 6), K('rope', 0xb82a1c)))
    relic('scroll', e, None, fit=None, tex=2048, fs=1.5)

# ---------------- Athena: Arachne's web ----------------
def web():
    rng = random.Random(5); BARK = K('wood', 0x5a4632); e = [crag([(-.030, -.200, .004, .046), (.036, -.203, -.006, .046), (.004, -.198, .030, .040), (.070, -.212, .014, .026), (-.070, -.212, -.008, .026)], K('mossy', 0x807a74), 9, 6000)]
    L = [(-.006, -.190, 0), (-.046, -.150, .004), (-.112, -.098, .002), (-.160, -.018, -.004), (-.158, .072, .002), (-.112, .150, .004), (-.036, .196, -.002), (.030, .204, .002)]; R = [(.010, -.192, 0), (.052, -.146, -.004), (.118, -.080, .002), (.158, .006, .004), (.150, .096, -.002), (.100, .164, .002), (.046, .198, .004), (.004, .212, .008)]
    knob = lambda pts, rad: curl(pts, rad, 12, 1, 7); e += [(knob(L, [.0225, .0175, .0145, .0125, .0105, .0082, .0056, .0018]), BARK), (knob(R, [.0210, .0165, .0135, .0118, .0098, .0076, .0050, .0016]), BARK)]
    for p, q, r in (((-.160, -.018, 0), (-.196, .036, .014), .0060), ((-.112, -.098, 0), (-.176, -.096, -.012), .0062), ((.158, .006, 0), (.198, .050, -.010), .0058), ((.118, -.080, 0), (.178, -.074, .014), .0062), ((-.112, .150, 0), (-.150, .186, .006), .0046), ((.100, .164, 0), (.140, .204, -.006), .0044)):
        a, b = Vector(p), Vector(q); m = a.lerp(b, .55) + Vector((0, -.010, .004)); e.append((curl([a, m, b], [r, r * .72, r * .12], 9, 1, 6), BARK)); e.append((curl([m, m + (b - a) * .30 + Vector((.012 * (1 if b.x < 0 else -1), .018, .006))], [r * .55, r * .1], 7, 1, 4), BARK)); e += leaf(b, b + Vector(((b.x > 0) * .044 - .022, .026, .008)), .0085, K('leaf', 0x7c9a5c), 0, (0, .2, 1), .1, .0013, 10, 6)
    ring = [Vector(q[:2]) for q in spline(L, [0] * 8, 8)[0]] + [Vector(q[:2]) for q in spline(R, [0] * 8, 8)[0]][::-1]; C0 = Vector((.004, .022)); SILK = K('silver', 0xf2f6fb)
    def reach(a):
        d = Vector((math.sin(a), math.cos(a))); best = .3
        for p, q in zip(ring, ring[1:] + ring[:1]):
            s = q - p; k = d.x * s.y - d.y * s.x
            if abs(k) < 1e-9: continue
            w = p - C0; t = (w.x * s.y - w.y * s.x) / k; u = (w.x * d.y - w.y * d.x) / k
            if t > .02 and -.001 <= u <= 1.001: best = min(best, t)
        return best
    n = 17; an = [(i + rng.uniform(-.16, .16)) / n * math.tau for i in range(n)]; far = [reach(a) for a in an]; at = lambda i, r: Vector((C0.x + math.sin(an[i % n]) * r, C0.y + math.cos(an[i % n]) * r, .004 - .010 * (r / .18) ** 2 + .006))
    for i in range(n): e.append((tube([at(i, .004), at(i, far[i] * .5), at(i, far[i] * .995) - Vector((0, 0, .004))], [.00125] * 3, 5), SILK))
    for j in range(13):                                                                                                                                 # the thread goes round and round, and sags between the spokes
        t = .10 + j * .0685
        for i in range(n):
            if j > 9 and (i * 7 + j * 3) % 11 < 3: continue                                                                                          # torn here and there
            a, b = at(i, far[i] * (t + .0685 * i / n)), at(i + 1, far[(i + 1) % n] * (t + .0685 * (i + 1) / n)); m = (a + b) / 2; m += (Vector((C0.x, C0.y, m.z)) - m) * .10; e.append((curl([a, m, b], [.00095] * 3, 5, 1, 3), SILK))
    S0 = Vector((.006, .016, .0140)); BODY, LEG = K('silver', 0xcfd6e6), K('silver', 0x9aa6bc)                                                       # the spider hangs head down in the middle
    e += [(ball(S0 + Vector((0, .034, .012)), .0300, (.86, 1.12, .84), 4), K('gem', 0x5a2c9c)), (ball(S0 + Vector((0, -.004, .006)), .0165, (.92, 1.08, .74), 4), BODY), (ball(S0 + Vector((0, -.021, .006)), .0095, (1, .9, .8), 3), BODY), (ball(S0 + Vector((0, .013, .008)), .0070, (1, 1, .9), 3), AU)]
    e.append((hoopish(tuple(S0 + Vector((0, .034, .026))), .0150, .0018), AU)); e += [(ball(S0 + Vector((x, .034 + y, .0365 - abs(x) * .12 - abs(y) * .10)), .0040, (1, 1, .6), 2), AU) for x, y in ((0, .010), (0, -.010), (.008, 0), (-.008, 0), (0, 0))]
    for d in (-1, 1):
        e += [(ball(S0 + Vector((d * .0040, -.0275, .0100)), .0022, sub=2), K('gem', 0xc01818)), (ball(S0 + Vector((d * .0075, -.0235, .0110)), .0016, sub=2), K('gem', 0xc01818)), (curl([S0 + Vector((d * .004, -.028, .006)), S0 + Vector((d * .0065, -.036, .006)), S0 + Vector((d * .003, -.042, .002))], [.0030, .0024, .0004], 7), LEG)]
        for (a0, l1, l2, l3), y in zip(((-.95, .036, .044, .030), (-.35, .034, .040, .026), (.25, .034, .042, .028), (.85, .038, .052, .036)), (-.012, -.005, .002, .008)):
            v = Vector((d * math.cos(a0), math.sin(a0), 0)); o = S0 + Vector((d * .012, y, .008)); k1 = o + v * l1 * .55 + Vector((0, 0, .024)); k2 = o + v * (l1 * .55 + l2 * .62) + Vector((0, math.copysign(.004, a0), .022)); k3 = o + v * (l1 + l2 + l3) * .80; k3.z = .006
            e.append((curl([o, k1, k2, k2.lerp(k3, .6) + Vector((0, 0, .004)), k3], [.0042, .0036, .0028, .0019, .0006], 9, 1, 6), LEG)); e += [(ball(k1, .0042, sub=2), AU), (ball(k2, .0032, sub=2), AU)]
    for i, r, k in ((3, .70, 1.0), (12, .62, .85)):                                                                                                    # somebody's lunch, wrapped for later
        p = at(i, far[i] * r); c = Clay((-.024, -.032, -.022), (.024, .032, .022), .0012); c.add(E((0, 0, 0), (.0135, .0215, .0125)), .002); c.rough(.012, .0022, i, 2); w = [c.snap((math.sin(a) * .002, -.020 + .040 * a / 34, math.cos(a) * .002), (math.sin(a), .1, math.cos(a)), .03, .0002) for a in np.linspace(0, 34, 200)]; e += turned([(lump(c, 1500), K('cloth', 0xe6e8ee)), (tube(w, [.0008] * 200, 5), SILK)], 0, 0, .3 * (1 if i < 9 else -1), tuple(p + Vector((0, 0, .006))), k)
    stood('web', e, None, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- Artemis: hunting snare ----------------
def snare():
    rng = random.Random(8); BARK, CUT, RP = K('wood', 0x6a5638), K('wood', 0xd8b880), K('rope', 0xc8a468); c = Clay((-.175, -.235, -.130), (.175, -.120, .130), .0024)
    c = mound(.150, .112, .026, 3); c.add(E((-.100, -.190, -.012), (.044, .022, .038)), .02); c = done(c); top = lambda x, z: c.snap((x, -.20, z), (0, 1, 0), .1)[1]; e = [(lump(c, 11000), K('dirt', 0x5a4430))]
    trunk = [(-.104, -.190, -.010), (-.122, -.110, -.012), (-.134, -.010, -.010), (-.122, .092, -.006), (-.070, .170, -.002), (.004, .196, .002), (.064, .170, .004), (.086, .132, .004)]; rad = [.0170, .0140, .0122, .0106, .0090, .0072, .0054, .0036]; e.append((curl(trunk, rad, 13, 1, 9), BARK))                                                       # a young tree bent right over
    q, r_ = spline(trunk, rad, 10); P = [Vector(p) for p in q]
    for j, d, L_ in ((16, (-.5, .6, .5), .052), (27, (-.8, .5, -.2), .060), (38, (-.3, 1, .3), .056), (48, (.2, 1, -.3), .050), (57, (.6, .8, .4), .046), (64, (1, .2, -.3), .036)):
        d = Vector(d).normalized(); a = P[j]; b = a + d * L_; e.append((curl([a, a + d * L_ * .5 + Vector((0, .004, 0)), b], [r_[j] * .52, r_[j] * .36, .0008], 8, 1, 5), BARK))
        for k in range(5): t = .35 + k * .16; o = a.lerp(b, min(1, t)); s = (d * .6 + Vector((rng.uniform(-1, 1), rng.uniform(-.2, .9), rng.uniform(-.8, .8)))).normalized(); e += leaf(o, o + s * rng.uniform(.026, .036), .0082, K('leaf', rng.choice((0x4f9a4a, 0x3c803c, 0x74b058))), 0, (0, .3, 1), .10, .0012, 10, 6, teeth=0)
    e.append((curl([(-.108, -.200, .006), (-.140, -.196, .026), (-.156, -.206, .034)], [.0110, .0070, .0016], 9), BARK)); e.append((curl([(-.100, -.200, -.012), (-.072, -.196, -.040), (-.060, -.206, -.052)], [.0110, .0070, .0016], 9), BARK))
    knot = Vector(trunk[-1]) + Vector((-.004, .006, 0)); e += [around((knot.x, knot.y + (k - 1) * .0062, knot.z), .0062, .0030, RP, 28) for k in range(3)]                                                                                  # the line runs down to the trigger, then into the noose
    N0 = Vector((.070, top(.070, .024) + .040, .024)); e += cord([tuple(knot + Vector((.004, -.008, .004))), tuple(knot.lerp(N0, .45) + Vector((.002, 0, 0))), tuple(N0)], .0040, RP, 3, 8, 7)
    for k in range(4): e.append((loop(N0 + Vector((0, .010 - k * .0056, 0)), .0068, .0027, (.15 * (k % 2), 1, .1), 26, 8), RP))
    R0, cx, cz = .062, .040, .040; way = [(cx + math.sin(a) * R0 * 1.12, top(cx + math.sin(a) * R0 * .98, cz + math.cos(a) * R0 * .84) + .0065 + .034 * max(0, math.cos(a - .85)) ** 7, cz + math.cos(a) * R0 * .92) for a in np.linspace(.85, .85 + math.tau, 34)]; e += cord([tuple(N0 - Vector((0, .008, 0)))] + way[1:-1] + [tuple(N0 - Vector((.003, .009, .002)))], .0038, RP, 3, 4, 7)
    for x, z, h, a in ((.104, -.006, .062, -.12), (-.004, -.012, .050, .15)):                                                                                                                                                         # two notched pegs hold it open
        y = top(x, z); g = [(tube([(0, -.026, 0), (0, h, 0)], [.0068, .0062], 11), CUT), (lathe([(.001, h + .0030), (.0045, h + .0026), (.0062, h)], 16), K('wood', 0xe8d0a0)), (tube([(0, -.026, 0), (0, h * .62, 0)], [.0076, .0070], 11), BARK)]; e += turned(g, .05, 0, a, (x, y, z))
    a, b = Vector((-.012, top(-.004, -.012) + .034, -.010)), Vector((.112, top(.104, -.006) + .040, -.002)); e.append((curl([a, (a + b) / 2 + Vector((0, .003, 0)), b], [.0050, .0054, .0046], 10), CUT)); e += cord([tuple(N0 + Vector((0, .004, 0))), tuple(N0.lerp((a + b) / 2, .6) + Vector((0, .006, 0))), tuple((a + b) / 2 + Vector((.016, .004, .003)))], .0026, RP, 2, 6, 6); e += [(loop((a + b) / 2 + Vector((.016 + k * .005, .003, 0)), .0068, .0020, (1, 0, 0), 24, 7), RP) for k in (-1, 0, 1)]
    ap = Vector((cx - .004, top(cx, cz) + .0150, cz + .002)); c = Clay((-.024, -.022, -.024), (.024, .026, .024), .0011); c.add(E((0, 0, 0), (.0175, .0158, .0175)), .002); c.cut(E((0, .0190, 0), (.0062, .0070, .0062)), .006); c.cut(E((0, -.0175, 0), (.004, .004, .004)), .004); e += turned([(lump(c, 2600), K('fruit', 0xc02a1c)), (curl([(0, .010, 0), (.001, .020, .001), (.004, .027, .002)], [.0012, .0011, .0015], 6), K('wood', 0x4a3018))], .3, 0, -.35, tuple(ap)); e += leaf(ap + Vector((.006, .020, .001)), ap + Vector((.024, .030, .008)), .0060, IVY, 0, (0, .5, 1), .1, .0012, 10, 6)      # the bait
    for i in range(34):                                                                                                                                                                                                             # grass and fallen leaves
        a = rng.uniform(0, math.tau); r = rng.uniform(.72, .97); x, z = math.sin(a) * .150 * r, math.cos(a) * .106 * r; y = top(x, z) - .002; o = Vector((rng.gauss(0, .3), 1, rng.gauss(0, .3))).normalized(); h = rng.uniform(.020, .044)
        e.append((curl([(x, y, z), Vector((x, y, z)) + o * h * .55, Vector((x, y, z)) + o * h + Vector((o.x, 0, o.z)) * h * .5], [.0017, .0014, .0002], 6, .5, 4), K('leaf', rng.choice((0x5a8a3a, 0x3f6e2c, 0x86a04c)))))
    for i in range(9): x, z = rng.uniform(-.12, .12), rng.uniform(.03, .085); y = top(x, z) + .003; a = rng.uniform(0, 6); e += leaf((x, y, z), (x + math.cos(a) * .026, y + .003, z + math.sin(a) * .022), .0080, K('leaf', rng.choice((0xa8702a, 0x8a5a24, 0xb89038))), 0, (0, 1, .15), .12, .0012, 10, 6)
    stood('snare', e, None, mid=(0, 0), tex=2048, fs=1.6)

# ---------------- Artemis: golden hind ----------------
def hoof(p, d, k=1.0):
    """a cloven hoof with its two dew claws. d: the way the leg points"""
    c = Clay((-.014, -.001, -.012), (.020, .021, .012), .0007); lo, hi = (-.014, -.001, -.012), (.020, .021, .012)
    c.add(Clay.field(lo, hi, lambda x, y, z: np.maximum(np.maximum((np.hypot((x - .0055 * (1 - y / .016)) / (.0125 - .0045 * np.clip(y / .016, 0, 1)), z / (.0086 - .0020 * np.clip(y / .016, 0, 1))) - 1) * .0086, -y), y - .0165)), .0008)
    c.cut(Sl((.011, .004, 0), (.0100, .0125, .0009), .0003), .0008); c.soften(1); g = lump(c, 1500); Y = -Vector(d).normalized(); X = Vector((1, 0, 0)); X = (X - Y * X.dot(Y)).normalized(); Z = X.cross(Y); col = K('bronze', 0x7a4a20)
    return [(put(g, p, X * k, Y * k, Z * k), col)] + [(put(ball((0, 0, 0), 1, (.0028, .0040, .0022), 2), Vector(p) + (X * -.0078 + Y * .0185 + Z * s * .0040) * k, X * k, Y * k, Z * k), col) for s in (-1, 1)]
def deer(run=False):
    """Artemis' golden hind, standing or in full leap; its hooves are at y = 0"""
    lo, hi = ((-.25, .03, -.075), (.24, .40, .075)) if run else ((-.165, .010, -.075), (.215, .40, .110)); c = Clay(lo, hi, .00195)
    c.add(Pa([(-.092, .192, 0), (-.050, .190, 0), (0, .185, 0), (.044, .184, 0), (.078, .190, 0)], [.0355, .0345, .0360, .0395, .0345], 7, (1, 1, .80)), .012)                                                               # a tucked up belly, deep only at the chest
    c.add(E((.070, .172, 0), (.036, .043, .0300)), .016).add(E((.052, .208, 0), (.034, .0185, .0165)), .016).add(E((-.096, .200, 0), (.033, .0290, .0280)), .016)
    N = [(.074, .204, 0), (.104, .234, .001), (.134, .262, .002), (.152, .284, .003)] if run else [(.076, .204, 0), (.100, .243, .002), (.117, .281, .006), (.124, .310, .010)]; c.add(Pa(N, [.0325, .0225, .0170, .0158], 7, (1, 1, .82)), .016)
    FEET = []
    for d in (-1, 1):
        z = d * .0190; c.add(E((-.087, .172, z * .95), (.031, .046, .0195), (0, 0, .25)), .014).add(E((.066, .172, z * .95), (.0235, .040, .0155), (0, 0, -.12)), .014)
        if run: H_ = [(-.082, .150, z), (-.116, .134, z), (-.158, .137, z), (-.186, .112, z), (-.205, .094, z), (-.213, .086, z)] if d > 0 else [(-.080, .150, z), (-.106, .124, z), (-.146, .118, z), (-.170, .090, z), (-.188, .071, z), (-.195, .063, z)]; F_ = [(.066, .150, z), (.096, .136, z), (.130, .134, z), (.156, .118, z), (.174, .106, z), (.183, .100, z)] if d > 0 else [(.066, .148, z), (.090, .126, z), (.117, .127, z), (.120, .098, z), (.111, .078, z), (.106, .069, z)]
        else: h_, f_ = (-.016 if d < 0 else .008), (.018 if d < 0 else 0); H_ = [(-.074, .146, z), (-.090 + h_ * .5, .116, z * 1.02), (-.120 + h_, .096, z), (-.114 + h_ * 1.2, .058, z), (-.108 + h_ * 1.4, .027, z), (-.102 + h_ * 1.4, .014, z)]; F_ = [(.064, .146, z), (.066 + f_ * .4, .116, z), (.067 + f_, .080, z), (.064 + f_, .048, z), (.064 + f_, .027, z), (.068 + f_, .014, z)]
        c.add(Pa(H_, [.0215, .0132, .0086, .0056, .0062, .0060], 7), .006); c.add(Pa(F_, [.0165, .0100, .0076, .0051, .0058, .0056], 7), .006); c.add(E(H_[2], (.0088, .0100, .0076)), .004); c.add(E(F_[2], (.0080, .0092, .0076)), .004)              # hock and knee
        for L_ in (H_, F_): q = Vector(L_[5]) - Vector(L_[4]); FEET.append((Vector(L_[5]) + (q.normalized() * .0140 if run else Vector((.0015, -.0140, 0))), q if run else Vector((0, -1, 0))))
        c.push((-.048, .182, d * .036), (.020, .026, .010), -.0030)
    c.add(Pa([(-.122, .212, 0), (-.136, .216, 0), (-.146, .226, 0)] if run else [(-.124, .206, 0), (-.136, .194, 0), (-.138, .178, 0)], [.0080, .0088, .0020], 6), .005)
    A = Euler((0, -.10 if run else -.62, -.02 if run else -.12), 'XYZ').to_matrix(); O = Vector((.154, .290, .003) if run else (.124, .316, .010)); h = lambda x, y, z=0: tuple(O + A @ Vector((x, y, z)))                                                              # standing, it turns to look at you
    c.add(Pa([h(-.002, .002), h(.020, .004), h(.044, -.007), h(.066, -.017)], [.0185, .0182, .0122, .0088], 7, (1, 1, .9)), .008).add(E(h(.070, -.0195), (.0092, .0078, .0086)), .005)
    for d in (-1, 1): c.add(E(h(.018, .0105, d * .0120), (.010, .0060, .006)), .005); c.cut(E(h(.021, .0050, d * .0168), (.0058, .0047, .0042)), .0015); c.cut(E(h(.0735, -.0175, d * .0048), (.0022, .0018, .0030)), .001); c.crease([h(.030, -.012, d * .0145), h(.044, -.017, d * .0110), h(.058, -.023, d * .0080)], .0030, .0014, .3, 5)
    c.line([h(.0755, -.0238, -.006), h(.0775, -.0243, 0), h(.0755, -.0238, .006)], .0014, -.0018); c.rough(.028, .0006, 4, 3); G_ = K('gold', 0xf0b63c); e = [(lump(c, 46000), G_)]
    for p, q in FEET: e += hoof(p, q)
    for d in (-1, 1):
        a, b = Vector(h(.002, .012, d * .0138)), Vector(h(-.020, .020, d * .050)); f = (A @ Vector((.75, .25, d * .25))).normalized(); e += leaf(a, b, .0095, G_, 0, tuple(f), -.10, .0026, 16, 10, stalk=0); e.append((ball(h(.0215, .0050, d * .0158), .0049, sub=3), K('gem', 0x0c3a20)))
        back = .045 if run else 0; beam = [h(.004 - back * .1, .018, d * .0085), h(-.010 - back * .5, .040, d * .025), h(-.026 - back, .066, d * .044), h(-.022 - back * 1.3, .096, d * .053), h(-.006 - back * 1.4, .121, d * .047)]; e.append((curl(beam, [.0054, .0047, .0041, .0033, .0008], 10, 1, 8), AU))              # antlers: only one hind ever had them
        for i, (dx, dy, dz) in ((1, (.032, .015, .006)), (2, (.028, .022, .012)), (3, (-.018, .026, .010))): p = Vector(beam[i]); t = p + A @ Vector((dx, dy, d * dz)); e.append((curl([p, p.lerp(t, .5) + A @ Vector((.006, -.004, 0)), t], [.0037, .0029, .0005], 9, 1, 6), AU))
        e.append((loop(h(.003, .0178, d * .0088), .0060, .0019, tuple(A @ Vector((-.3, 1, d * .5))), 24, 7), OLD))
    p0, p1 = Vector(N[1]), Vector(N[2]); ax = (p1 - p0).normalized(); mid = p0.lerp(p1, .30); u = Vector((0, 0, 1)).cross(ax).normalized(); w = ax.cross(u); way = [mid + (u * math.cos(a) * .0245 + w * math.sin(a) * .0215) - ax * .008 * math.cos(a + 3.1) for a in np.linspace(0, math.tau, 13)]; e.append((curl(way, [.0021] * 13, 7, 1, 4), IVY2))
    for i, p in enumerate(way[:-1]):
        for q in (0, .5): r = p.lerp(way[i + 1], q); o = (r - mid).normalized(); s = (way[i + 1] - p).normalized(); e += leaf(r, r + s * .015 + o * .008 + ax * .005 * (-1) ** i, .0046, IVY if i % 3 else K('leaf', 0x6aa84a), 0, tuple(o), .1, .0011, 8, 5, stalk=0)
    return e
def hind():
    g = F + .030; e = turned(deer(), 0, 0, 0, (0, g, 0)); rock_ = crag([(-.112, -.214, .006, .040), (-.040, -.212, -.010, .046), (.026, -.212, .010, .046), (.086, -.214, -.004, .042), (.0, -.214, .036, .034), (-.070, -.214, -.036, .030), (.060, -.214, -.040, .030)], K('mossy', 0x6e7464), 7, 7000, vox=.0024, amp=.006); rng = random.Random(3); e.append((carve_flat(rock_[0], g + .0006), rock_[1]))
    for i in range(26): a = rng.uniform(0, math.tau); x, z = math.sin(a) * .120, math.cos(a) * .046; o = Vector((rng.gauss(0, .3), 1, rng.gauss(.1, .3))).normalized(); L_ = rng.uniform(.018, .036); p = Vector((x, F + .006, z)); e.append((curl([p, p + o * L_ * .6, p + o * L_ + Vector((o.x, 0, o.z)) * L_ * .5], [.0017, .0014, .0002], 6, .5, 4), K('leaf', rng.choice((0x4f9a4a, 0x3c803c, 0x74b058)))))
    stood('hind', turned(e, 0, -.10, 0), None, mid=(.010, 0), tex=2048, fs=1.4)
def carve_flat(geo, y):
    """nothing of this stands higher than y"""
    vs, fs = geo; out = []
    for v in vs: q = T(v); out.append(V(q.x, y + (q.y - y) * .04 if q.y > y else q.y, q.z))
    return out, fs

def build(part): globals()[part]()
