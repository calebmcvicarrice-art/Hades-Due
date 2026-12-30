# Zeus' relics: storm jar, thunderclap, chain lightning, golden eagle, king's wrath.
import kit
from kit import *
from shapes import *
from symbols import lump, hoopish, band
from room import pottery, meander
from hades import finger

E, Pa = Clay.ell, Clay.path
AU, BRZ, IRON, STONE, LEA = K('gold', 0xf0b438), K('bronze', 0xd08a34), K('blackiron', 0x6a727e), K('stone', 0x8c847a), K('leather', 0x6a3a1c)
CORE, ZAP, BLUE, MELT = Tint((1.0, .98, .70), 'glow'), Tint((1.0, .74, .10), 'glow'), Tint((.52, .82, 1.0), 'glow'), Tint((1.0, .0, 1.0), 'glow')

# ---------------- lightning ----------------
def zigzag(path, w, depth=.0105, bevel=.006, z=0.0):
    """a solid thunderbolt with bevelled edges and a burning core. w: half width at each corner"""
    q = [Vector((p[0], p[1])) for p in path]; mit = []
    for i in range(len(q)):
        a, b = (q[max(i, 1)] - q[max(i, 1) - 1]).normalized(), (q[min(i + 1, len(q) - 1)] - q[min(i, len(q) - 2)]).normalized(); a, b = Vector((-a.y, a.x)), Vector((-b.y, b.x)); mit.append((a + b) / max(.55, 1 + a.dot(b)))
    def solid(sec):
        vs, k = [], 0
        for i, p in enumerate(q):
            s = sec(max(.0006, w[i])); k = len(s)
            for side, d in s: o = p + mit[i] * side; vs.append(V(o.x, o.y, z + d))
        return vs, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(q) - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple(range((len(q) - 1) * k, len(q) * k))]
    def outer(h): t = max(.0003, h - bevel); m = depth * min(1, h / .006 + .25); return [(-h, -m * .3), (-t, -m), (t, -m), (h, -m * .3), (h, m * .3), (t, m), (-t, m), (-h, m * .3)]
    def inner(h): t = max(.0002, (h - bevel) * .46); m = depth * min(1, h / .006 + .25) + .0006; return [(-t, -m), (t, -m), (t, m), (-t, m)]
    return [(solid(outer), K('bolt', 0xffc414)), (solid(inner), CORE)]
def jolt(a, b, r, rng, jag=.013, forks=1, col=BLUE, bow=(0, 0, 0)):
    """a thin crooked spark from a to b"""
    a, b = Vector(a), Vector(b); L_ = (b - a).length; n = max(6, int(L_ / .0085)); pts, drift = [], Vector((0, 0, 0)); jag = min(jag, L_ * .16)
    for i in range(n + 1):
        t = i / n; e = min(1, 4 * t * (1 - t) + .12) if 0 < i < n else 0; drift = drift * .55 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.5, .5))) * jag * .80; pts.append(a.lerp(b, t) + Vector(bow) * 4 * t * (1 - t) + drift * e)
    thin_ = lambda i: r * .82 * max(.10, math.sin(math.pi * (.03 + .94 * i / n)) ** .55); out = [(tube(pts, [thin_(i) for i in range(n + 1)], 6), col)]
    for _ in range(forks * 2):
        k = rng.randrange(1, n); q = pts[k]; d = (pts[min(n, k + 1)] - pts[k - 1]).normalized(); w = (d * .7 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.2, .5)))).normalized(); m = rng.randrange(3, 6); f = [q]
        for j in range(m): f.append(f[-1] + (w + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * .75).normalized() * L_ * .055)
        out.append((tube(f, [thin_(k) * .62 * (1 - j / m) + .0002 for j in range(m + 1)], 5), col))
    return out
def storm(puffs, tris=14000, seed=1, vox=.0027, floor=None):
    """heaped thunderclouds"""
    rng = random.Random(seed); P = np.array([p for p, _ in puffs]); R = max(r for _, r in puffs); c = Clay(tuple(P.min(0) - R * 1.6), tuple(P.max(0) + R * 1.6), vox)
    for (x, y, z), r in puffs:
        c.add(E((x, y, z), (r * 1.10, r * .92, r)), .010)
        for _ in range(9): d = Vector((rng.gauss(0, 1), rng.gauss(.35, .8), rng.gauss(.25, 1))).normalized(); q = r * rng.uniform(.26, .46); p = Vector((x, y, z)) + Vector((d.x * 1.1, d.y * .92, d.z)) * r * .92; c.add(E(tuple(p), q), .006)
    c.rough(.030, .0045, seed, 4)
    if floor is not None: c.cut(Clay.slab((0, floor - .05, 0), (.8, .05, .8), .002), .004)
    return lump(c, tris), K('cloud', 0x565a78)
def cloud_paint(p, c, y0, y1, flash=()):
    k = clamp((p.y - y0) / (y1 - y0) + noise.noise(p * 16) * .45); c = mix(mix(c, (.10, .10, .19), 1), (.33, .34, .50), clamp(k * 2)) if k < .5 else mix(mix(c, (.33, .34, .50), 1), (.80, .82, .94), clamp(k * 2 - 1))
    for q, r, col in flash: c = mix(c, col, .85 * math.exp(-((p - Vector(q)).length / r) ** 2))
    return c

# ---------------- a jar that cannot hold the storm ----------------
JAR = [(.080, .020), (.066, .055), (.059, .070), (.065, .084), (.078, .097), (.087, .102), (.096, .099), (.095, .090), (.079, .080), (.073, .070), (.079, .056), (.106, .036), (.130, .000), (.135, -.045), (.118, -.108), (.083, -.163), (.061, -.189), (.059, -.197), (.069, -.205), (.067, -.216), (.040, -.216), (.001, -.214)]
def jar_mask(W=2048, H=1024):
    q = arc_rows(JAR, H - 1); k = int(np.argmax(q[:, 1])); at = lambda y: k + int(np.argmax(q[k:, 1] < y)); m = np.ones((H, W), np.float32); U = np.arange(W) / W; a, b = at(.050), at(.028); m[a - 5:b + 5] = 0; meander(m, a / H, b / H, 20)
    a, b = at(.018), at(-.078); m[a:b] = 0; v = np.linspace(0, 1, b - a)[:, None]; tri = lambda n, o=0.0: np.abs(((U * n + o) % 1) - .5)[None] * 2; m[a:b] = np.maximum(m[a:b], (np.abs(v - .16 - .56 * tri(9)) < .10).astype(np.float32)); m[a:b] = np.maximum(m[a:b], (np.abs(v - .40 - .56 * tri(9)) < .022).astype(np.float32)); u = (U * 9 % 1 - .5)[None]; m[a:b][np.hypot(u * 2.2, (v - .14) * 1.0) < .085] = 1; u = ((U * 9 + .5) % 1 - .5)[None]; m[a:b][np.hypot(u * 2.2, (v - .93) * 1.0) < .055] = 1
    m[at(-.084):at(-.088)] = 0; a, b = at(-.118), at(-.186); m[a:b] = 0; v = np.linspace(0, 1, b - a)[:, None]; m[a:b] = (np.abs((U * 18) % 1 - .5)[None] < .46 * v).astype(np.float32); return m
def jar():
    rng = random.Random(11); pottery('stormclay', jar_mask(), ruin=.8); q = arc_rows(JAR, 300); k = int(np.argmax(q[:, 1])); i_, o_ = q[:k + 1], q[k:]; j = int(np.argmin(o_[:14 + int(300 * .12), 0])); RO = lambda y: float(np.interp(y, o_[::-1, 1][-250:], o_[::-1, 0][-250:])); RI = lambda y: float(np.interp(y, i_[:, 1], i_[:, 0]))
    def brim(a): d = lambda b: (a - b + math.pi) % math.tau - math.pi; return .108 - .050 * math.exp(-(d(.52) / .24) ** 4) - .020 * math.exp(-(d(-1.35) / .20) ** 4) - .026 * math.exp(-(d(2.6) / .30) ** 4) + .010 * noise.noise(Vector((a * 7, 0, 3)))
    def warp(r, y, a): t = brim(a); return (r, y) if y <= t else ((RO if r > (RI(y) + RO(y)) / 2 else RI)(t), t + .003 * noise.noise(Vector((a * 30, r * 60, 1))))
    e = [vessel(JAR, K('stormclay', 0xffffff), 130, 150, warp)]
    for d in (-1, 1): e.append((curl([(d * .072, .066, 0), (d * .112, .086, 0), (d * .150, .062, 0), (d * .154, .014, 0), (d * .124, -.012, 0)], [.0110, .0125, .0125, .0120, .0165], 11, .8, 6), K('glaze', 0x1c1512))); e.append((ball((d * .124, -.012, 0), .0180, (.7, 1, 1), 3), K('glaze', 0x1c1512)))
    def on(a, y, lift): s = (RO(y + .003) - RO(y - .003)) / .006; h = lift / math.hypot(1, s); r = RO(y) + h; return Vector((math.sin(a) * r, y - s * h, math.cos(a) * r))
    for line_, w in (([(.60, .066), (.52, .046), (.60, .030), (.36, .010), (.50, -.018), (.20, -.050), (.32, -.080), (.06, -.116), (.14, -.150), (.02, -.180)], 1.0), ([(.36, .010), (.12, .022), (.0, .000), (-.20, .014), (-.30, -.004)], .62), ([(.20, -.050), (-.06, -.048), (-.20, -.076), (-.42, -.066), (-.55, -.090)], .70), ([(.50, -.018), (.74, -.034), (.80, -.062), (1.02, -.070), (1.10, -.10)], .66), ([(.06, -.116), (-.14, -.118), (-.22, -.140)], .5), ([(-1.35, .078), (-1.28, .050), (-1.42, .024), (-1.30, .000), (-1.36, -.022)], .7)):
        pts = []
        for (a0, y0), (a1, y1) in zip(line_, line_[1:]):
            for s in range(4): t = s / 4; pts.append((a0 + (a1 - a0) * t + (rng.uniform(-.035, .035) if s else 0), y0 + (y1 - y0) * t + (rng.uniform(-.004, .004) if s else 0)))
        pts.append(line_[-1]); n = len(pts) - 1; tp = [w * (1 - .85 * (i / n) ** 1.6) * rng.uniform(.75, 1.2) for i in range(n + 1)]; e.append((tube([on(a, y, -.0022) for a, y in pts], [.0080 * t for t in tp], 6, .55), K('glaze', 0x0a0706))); e.append((tube([on(a, y, .0008) for a, y in pts], [.0050 * t for t in tp], 6, .55), ZAP)); e.append((tube([on(a, y, .0024) for a, y in pts], [.0026 * t for t in tp], 5, .6), CORE))
    puffs = [((0, .088, 0), .060), ((-.050, .138, .008), .044), ((.052, .130, .004), .046), ((-.092, .168, -.004), .034), ((.100, .160, -.008), .034), ((.004, .176, -.006), .054), ((-.042, .200, .010), .036), ((.050, .202, .006), .037), ((-.128, .170, 0), .020), ((.136, .156, -.004), .021), ((.042, .078, .058), .026), ((.056, .050, .092), .019), ((-.014, .118, .052), .032)]
    e.append(storm(puffs, 24000, 5)); e += place(zigzag([(.0, .0), (.034, -.030), (.014, -.044), (.050, -.082), (.036, -.094), (.066, -.146)], [.004, .017, .014, .013, .011, .0], .0085, .0045), .10, (.090, .150, .072)); e += place(zigzag([(.0, .0), (.024, .034), (.008, .042), (.038, .094)], [.004, .013, .011, .0], .0078, .004), -.2, (.056, .196, .030)); e += place(zigzag([(.0, .0), (-.036, .012), (-.026, .028), (-.084, .052)], [.004, .013, .011, .0], .0078, .004), .1, (-.100, .172, .020))
    for a, b in (((-.03, .150, .050), (.045, .158, .054)), ((.02, .200, .044), (-.055, .190, .038)), ((.055, .085, .085), (.085, .015, .105)), ((-.10, .150, .020), (-.128, .062, .010))): e += jolt(a, b, .0024, rng, .010, 2)
    relic('jar', e, lambda p, c: cloud_paint(p, c, .055, .225, (((.03, .11, .06), .045, (1, .80, .40)), ((-.06, .150, .03), .032, (.60, .80, 1)))) if kind_of(c) == 'cloud' else c, fit=(.50, .50), tex=1536, glow=1.5)

# ---------------- cymbals crashing on a thunderhead ----------------
def thunder():
    rng = random.Random(5); prof = [(.001, .0500), (.010, .0498), (.020, .0470), (.029, .0410), (.036, .0300), (.0405, .0215), (.0445, .0178)] + [(.0445 + .0820 * i / 60, .0178 - .0200 * (i / 60) ** 1.15 + (.0016 * math.exp(-((i - 56) / 1.6) ** 2)) + (.0014 * math.exp(-((i - 3.5) / 1.3) ** 2))) for i in range(1, 61)] 
    back = [(.0445 + .0830 * i / 40, .0128 - .0200 * (i / 40) ** 1.15 + .0006 * math.sin(i * 1.3)) for i in range(40, -1, -1)] + [(.037, .0195), (.029, .0330), (.016, .0420), (.001, .0435)]
    def beaten(r, y, a):
        d = abs((a / math.tau * 16) % 1 - .5) * math.tau / 16 * r; w = .0098 * (1 - (r - .052) / .058) ** .9 if .052 < r < .110 else 0; d2 = abs((a / math.tau * 16 + .5) % 1 - .5) * math.tau / 16 * r; return r, y + (.0052 * min(1, (w - d) / .0090) if d < w else 0) + (.0022 * math.sqrt(max(0, 1 - ((r - .1090) / .0052) ** 2 - (d2 / .0052) ** 2)))
    def cymbal(side):
        p = [vessel(prof, K('bronze', 0xe0a040), 150, 256, beaten), vessel(back, K('bronze', 0x9a6a2c), 60, 96), (tube([(math.cos(a) * .1276, -.0040, math.sin(a) * .1276) for a in np.linspace(0, math.tau, 97)], [.0052] * 97, 8), AU), (lathe([(.001, .0600), (.0120, .0592), (.0165, .0545), (.0150, .0505), (.001, .0495)], 20), LEA)]; p += [(ball((math.cos(a) * .0425, .0195, math.sin(a) * .0425), .0030, sub=2), AU) for a in np.arange(24) / 24 * math.tau]
        p.append((strap([(0, .054, -.010), (0, .080, -.032), (0, .104, -.014), (0, .104, .014), (0, .080, .032), (0, .054, .010)], (.020, 0, 0), .0050, 8), LEA)); return turned(p, 0, 0, -side * (math.pi / 2 + .27))
    e = turned(turned(cymbal(-1), off=(-.052, 0, 0)) + turned(cymbal(1), off=(.052, 0, 0)), .06, .62, 0, (0, .034, 0)); puffs = [((0, -.135, 0), .055), ((-.075, -.142, .010), .047), ((.075, -.142, .005), .047), ((-.132, -.168, 0), .034), ((.132, -.168, 0), .034), ((-.042, -.128, .052), .040), ((.046, -.132, .052), .040), ((-.095, -.172, .045), .032), ((.100, -.172, .042), .032), ((-.060, -.098, -.012), .036), ((.060, -.100, -.012), .036), ((0, -.104, .018), .036), ((0, -.140, -.050), .046), ((-.080, -.160, -.045), .038), ((.080, -.160, -.045), .038), ((-.03, -.186, .06), .036), ((.05, -.186, .055), .036), ((0, -.190, 0), .050)]
    e.append(storm(puffs, 22000, 3, floor=-.216)); e += place(zigzag([(.0, -.100), (.020, -.024), (-.014, .010), (.026, .078), (-.008, .100), (.032, .200)], [.004, .0175, .0170, .0160, .0145, .0], .0088, .005), 0, (-.012, .066, .014))
    for a, l, w in ((1.02, .104, .0110), (2.20, .104, .0110), (.40, .074, .0085), (2.77, .076, .0085), (1.62, .060, .0070)): e += place(zigzag([(.030, .0), (.030 + l * .36, .013), (.030 + l * .40, -.007), (.030 + l, .004)], [.002, w, w * .9, .0], .0060, .003), a, (0, .080, .034))
    for y0, y1, z in ((.02, .06, .03), (.07, .12, .02), (-.03, .0, .04), (.10, .06, .03)): e += jolt((-.062, y0, z), (.062, y1, z), .0024, rng, .012, 2)
    for a, b in (((-.10, -.14, .055), (-.02, -.120, .092)), ((.03, -.150, .092), (.115, -.150, .050))): e += jolt(a, b, .0022, rng, .010, 2)
    relic('thunder', e, lambda p, c: cloud_paint(p, c, -.205, -.075, (((0, -.09, .05), .040, (1, .82, .44)), ((-.10, -.155, .05), .030, (.60, .80, 1)))) if kind_of(c) == 'cloud' else c, fit=(.50, .50), tex=1536, glow=1.5)

# ---------------- a chain snapped in two, the current still jumping the gap ----------------
def chain_():
    rng = random.Random(21); ENDS = []
    def link(a, b, roll, r=.0112, w=.0250, gap=None):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); L_ = (b - a).length / 2 + r * 1.05; c = (a + b) / 2; s1 = d.cross(Vector((0, 0, 1))).normalized(); s2 = d.cross(s1); side = s1 * math.cos(roll) + s2 * math.sin(roll); lo, hi = (0, math.tau) if gap is None else (gap, math.tau - gap * .55)
        pts = [c + d * (math.cos(t) * w * .95 + (L_ - w * .95) * clamp(math.cos(t) * 3, -1, 1)) + side * math.sin(t) * w for t in np.linspace(lo, hi, 53)]; out = [(tube(pts, [r] * 53, 9), IRON)]
        if gap is None: q = c + side * w; out.append((loop(q, r * 1.10, r * .22, tuple(d), 20, 6), IRON))
        else:
            for q in (pts, pts[::-1]): ENDS.append(q[0]); m, _ = spline(q[:9], [0] * 9, 3); u = (q[0] - q[1]).normalized(); m = [q[0] + u * r * .55, q[0] + u * r * .38] + list(m); out.append((tube(m, [r * .30, r * .72] + [r * (1.045 - .0010 * i) * (1 - .10 * math.exp(-i / 2)) for i in range(len(m) - 2)], 12), MELT))
        return out
    c = Clay((-.235, -.222, -.095), (.235, -.140, .105), .0025); c.add(Clay.slab((0, -.196, .002), (.212, .020, .070), .010), .01)
    for x, z, r in ((-.150, .01, .066), (.150, -.01, .068), (.02, .035, .062), (-.06, -.04, .056), (.07, -.045, .058), (-.09, .055, .040), (.10, .052, .044)): c.add(E((x, -.198, z), (r * 1.25, r * .42, r)), .014)
    c.rough(.050, .0100, 4, 5); c.cut(E((-.006, -.160, .044), (.030, .014, .026)), .008)
    for a, L_ in ((.1, .085), (1.0, .050), (2.2, .060), (3.2, .090), (4.1, .062), (5.3, .066)): c.line([c.snap((-.006 + math.cos(a + .3 * math.sin(t * 6 + a)) * L_ * t, -.17, .044 + math.sin(a + .3 * math.sin(t * 6 + a)) * L_ * t * .8), (0, 1, 0), .05, 0) for t in np.linspace(.1, 1, 6)], .0036, -.0130)
    c.cut(Clay.slab((0, -.246, 0), (.4, .030, .3), .002), .002); e = [(lump(c, 13000), STONE)]; e += [(blob((x, -.2065, z), r, i, .24, 1.9, 3, (1.15, .8, 1)), STONE) for i, (x, z, r) in enumerate(((.03, .100, .010), (-.045, .098, .008), (.212, .06, .010), (-.215, .05, .009), (.06, .092, .006)))]
    for d in (-1, 1):                                                                                              # bronze posts
        X = d * .160; e.append((lathe([(.001, -.196), (.045, -.196), (.047, -.190), (.045, -.180), (.037, -.176), (.036, -.168), (.040, -.162), (.036, -.156), (.028, -.150)], 40, c=(X, 0, -.012)), BRZ)); e.append((lathe([(.0270, -.152), (.0262, -.05), (.0245, .098)], 48, .16, 14, (X, 0, -.012)), BRZ)); e.append((lathe([(.0240, .096), (.0300, .102), (.0320, .108), (.0300, .114), (.0360, .122), (.0390, .130), (.0380, .138), (.0300, .144), (.0180, .150), (.001, .152)], 40, c=(X, 0, -.012)), BRZ))
        for y, r, t in ((-.166, .0400, .0040), (.108, .0315, .0036), (.131, .0390, .0034), (-.146, .0285, .0032)): e.append((loop((X, y, -.012), r, t, (0, 1, 0), 48, 8), AU))
        e += [(ball((X, .170, -.012), .0230, sub=4), AU), (loop((X, .170, -.012), .0236, .0026, (0, 1, 0), 40, 6), BRZ), (cone((X, .190, -.012), (X, .220, -.012), .0070, 12), AU)]; e += [(ball((X, .078, .012), .0130, (1, 1, .8), 3), AU), (loop((X, .062, .024), .0200, .0062, (0, 0, 1), 32, 9), AU)] + [(ball((X + math.cos(a) * .0390, .130, -.012 + math.sin(a) * .0390), .0040, sub=2), AU) for a in np.arange(14) / 14 * math.tau]
    LJ, RJ = [(-.160, .046, .030), (-.146, -.006, .034), (-.110, -.050, .037), (-.056, -.054, .038)], [(.160, .046, .030), (.150, -.008, .034), (.118, -.055, .037), (.066, -.034, .038)]
    for J, s in ((LJ, 1), (RJ, -1)):
        for i in range(3): e += link(J[i], J[i + 1], (.75 if i % 2 else -.7) * s, gap=.62 if i == 2 else None)
    e.append((tube([(-.050 + math.cos(t) * .034, -.166 + math.sin(t * 2) * .003, .070 + math.sin(t) * .022) for t in np.linspace(.5, 5.7, 45)], [.0108] * 45, 9), IRON)); A, B = Vector((-.040, -.040, .044)), Vector((.050, -.018, .044))
    e += zigzag([(.052, .250), (-.022, .132), (.036, .140), (-.030, .030), (.030, .040), (-.018, -.052), (.018, -.046), (-.010, -.160)], [.0, .0185, .0185, .0175, .0165, .0135, .0120, .0], .0092, .005, .046)
    e += jolt(A, B, .0034, rng, .013, 2) + jolt(A, B, .0024, rng, .012, 1, CORE, (0, .020, .006)); e += jolt((-.160, .182, .0), (-.012, .128, .046), .0032, rng, .012, 3, BLUE, (0, .030, 0)) + jolt((.160, .182, .0), (.020, .138, .046), .0032, rng, .012, 3, BLUE, (0, .036, 0))
    for J in (LJ, RJ):
        for a, b in zip(J, J[1:]): e += jolt(Vector(a) + Vector((0, .004, .022)), Vector(b) + Vector((0, .004, .022)), .0020, rng, .010, 1)
    for k in range(5): a = .3 + k * .62; e += jolt((-.010, -.158, .046), (-.010 + math.cos(a) * .080, -.166, .046 + math.sin(a) * .050), .0018, rng, .008, 0)
    def melt(p, c):
        if c[0] == 1 and c[1] == 0 and c[2] == 1: t = min((p - q).length for q in ENDS) / .036 + noise.noise(p * 90) * .16; ramp_ = ((0, (1, .96, .66)), (.22, (1, .72, .22)), (.45, (.98, .30, .04)), (.72, (.42, .06, .02)), (1, (.06, .02, .02)), (9, (.05, .02, .02))); i = next(i for i in range(1, 6) if t <= ramp_[i][0]); (t0, a), (t1, b) = ramp_[i - 1], ramp_[i]; k = clamp((t - t0) / (t1 - t0)); return mix(Tint(a, 'glow'), b, k)
        return c
    relic('chain', e, lambda p, c: mix(c, (.06, .05, .05), .85 * math.exp(-(((p.x + .006) / .070) ** 2 + ((p.z - .044) / .050) ** 2)) * (1 if noise.noise(p * 24) > -.35 else .5)) if kind_of(c) == 'stone' else melt(p, c), fit=(.50, .50), tex=1536, glow=1.5)

# ---------------- his eagle landing on a bolt ----------------
def eagle_head(rng):
    """about 1 long, beak towards +z, neck going down"""
    c = Clay((-.52, -.75, -.55), (.52, .50, 1.00), .0165); c.add(E((0, .02, .02), (.335, .300, .390)), .05).add(E((0, -.05, .26), (.225, .200, .220)), .10).add(Pa([(0, -.10, -.05), (0, -.42, -.10), (0, -.80, -.12)], [.330, .345, .400], 5), .12)
    for d in (-1, 1): c.add(Pa([(d * .150, .165, .400), (d * .245, .165, .250), (d * .290, .110, .060)], [.050, .066, .040], 5), .04); c.cut(E((d * .275, .070, .250), (.075, .078, .100)), .025)
    head = lump(c, 5000); b = Clay((-.26, -.42, .22), (.26, .22, .98), .0115); b.add(Pa([(0, .055, .36), (0, .068, .54), (0, .040, .70), (0, -.060, .815), (0, -.200, .845)], [.150, .152, .124, .078, .018], 7, (.86, 1, 1)), .02).add(Pa([(0, -.095, .32), (0, -.105, .50), (0, -.110, .66)], [.120, .090, .046], 6, (1, .62, 1)), .014)
    for d in (-1, 1): b.line([(d * .150, -.075, .30), (d * .130, -.062, .46), (d * .100, -.062, .62), (d * .058, -.105, .745)], .014, -.034); b.cut(E((d * .118, .070, .520), (.030, .018, .034), (0, 0, d * .5)), .008); b.line([(d * .150, .14, .470), (d * .150, .03, .500), (d * .14, -.06, .490)], .012, .012)
    b.line([(0, .215, .40), (0, .222, .54), (0, .175, .70), (0, .06, .85)], .022, .010); p = [(head, K('feather', 0xb8782c)), (lump(b, 3800), K('horn', 0xf0b02a))]
    for d in (-1, 1): p += [(ball((d * .262, .072, .255), .070, (.72, 1, 1), 4), K('eye', 0xffb21c)), (ball((d * .301, .072, .270), .040, (.42, 1, 1), 3), K('glaze', 0x050302)), (ball((d * .312, .092, .288), .011, sub=2), Tint((1, 1, .95), 'glow'))]
    for row in range(13):                                                                                                 # hackles, longer and more golden towards the neck
        t = row / 12; n = 15 + row // 2
        for k in range(n):
            a = (k + .5 * (row % 2)) / n * math.tau; d = Vector((math.sin(a), 0, math.cos(a)))
            if t < .42: q = Vector((0, .02, .02)); up = 1.25 - t * 2.6; o = (d * math.cos(up) + Vector((0, math.sin(up), 0))).normalized()
            else: q = Vector((0, .02 - (t - .30) * 1.02, -.03)); o = d
            if o.z > .52 - .30 * max(0, o.y) and t < .55: continue
            s = Vector(c.snap(tuple(q), tuple(o), .7, 0)); back = Vector((0, -1, -.35 if t < .42 else -.05)); back = (back - o * back.dot(o)).normalized(); L_ = .15 + .16 * t; p += quill(s - o * .010, s + back * L_ + o * .030, .052 + .020 * t, mix(K('feather', 0xe8a840), (.62, .34, .10), rng.random() * .55), 0, tuple(o), .03, .012, .42, 7, 4, False, .30)
    return p
def eagle():
    rng = random.Random(9); DK, BR, GD, LT = K('feather', 0x4a2a12), K('feather', 0x7a4a1e), K('feather', 0xb87828), K('feather', 0xe6ac48); e = []; q_ = lambda *a, **k: quill(*a, **k)
    for d in (-1, 1):                                                                                                          # wings thrown up and open
        at = lambda t: Vector(spline([(d * .026, .046, -.012), (d * .058, .096, -.014), (d * .098, .128, -.016), (d * .120, .152, -.020)], [0] * 4, 10)[0][round(clamp(t) * 30)]); f = lambda p, deg, L_, w, col, z, bend=.0, lift=.02, sh=True, nu=13, nv=5: q_(p + Vector((0, 0, z)), p + Vector((d * math.cos(math.radians(deg)) * L_, math.sin(math.radians(deg)) * L_, z - .06 * L_)), w, col, -d * bend, (0, 0, 1), lift, .0016, .62, nu, nv, sh, .16)
        for i in range(10): t = i / 9; e += f(at(1 - .20 * t), 84 - 88 * t, .158 - .030 * abs(t - .35) - .022 * t, .0142, mix(DK, BR, .15 + .30 * (i % 2)), -.016 - .0011 * i, .10)                                          # primaries
        for i in range(9): t = i / 8; e += f(at(.78 - .66 * t), -8 - 62 * t, .118 - .020 * t, .0150, mix(DK, BR, .30 + .30 * (i % 2)), -.018 - .0008 * i, .06)                                                         # secondaries
        for i in range(10): t = i / 9; e += f(at(1 - .30 * t), 78 - 92 * t, .092 - .012 * t, .0128, mix(BR, GD, .20 + .25 * (i % 2)), -.007 - .0006 * i, .08)
        for i in range(9): t = i / 8; e += f(at(.74 - .64 * t), -14 - 58 * t, .072 - .010 * t, .0130, mix(BR, GD, .30 + .25 * (i % 2)), -.009, .05)
        for i in range(12): t = i / 11; e += f(at(1 - .90 * t), 72 - 142 * t, .054 - .006 * t, .0112, mix(GD, LT, .10 + .30 * (i % 2)), .000, .05, .03, False, 9, 4)
        for r_ in range(4):
            for i in range(12): t = i / 11; p = at(1.0 - .96 * t); s = Vector((d * -.30, .95, 0)) * (.0075 * r_); e += f(p + s, 62 - 128 * t + rng.uniform(-6, 6), .036, .0098, mix(GD, LT, .30 + .5 * rng.random()), .008 + .0042 * r_, .03, .05, False, 8, 4)
        e.append((curl([(d * .022, .034, -.004), (d * .058, .092, -.004), (d * .100, .128, -.006), (d * .122, .152, -.012), (d * .128, .166, -.018)], [.019, .0150, .0115, .0080, .002], 10, .55, 5), GD))
    c = Clay((-.085, -.135, -.075), (.085, .125, .075), .0021); c.add(Pa([(0, -.095, -.032), (0, -.055, -.014), (0, -.005, .004), (0, .045, .008), (0, .086, .004), (-.002, .104, .006)], [.020, .043, .054, .049, .036, .031], 6), .01)
    for d in (-1, 1): c.add(E((d * .032, .004, .002), (.034, .048, .036)), .012); c.add(Pa([(d * .026, -.045, .012), (d * .034, -.082, .022), (d * .037, -.112, .026)], [.035, .027, .0140], 5), .010)
    e.append((lump(c, 6000), BR))
    for row in range(17):                                                                                                      # breast, flanks and trousers
        y = .096 - row * .0122; n = 13 if row % 2 else 12
        for k in range(n):
            a = (k - (n - 1) / 2) * .34; o = Vector((math.sin(a), 0, math.cos(a)))
            if y < -.052 and abs(a) < .25: continue
            ax = 0 if y > -.055 else math.copysign(.034, a); zc = lambda y: float(np.interp(y, [-.11, -.05, .0, .1], [.02, .0, .003, .005])) if y > -.055 else .022; L_ = .027 + .005 * (row / 16); hit = lambda y: Vector(c.snap((ax, y, zc(y)), tuple(o), .10, 0)); s = hit(y); q = hit(max(-.105, y - L_)); q = Vector((q.x, y - L_, q.z)) + o * .0042; fc = (o + Vector((0, (Vector((q.x, 0, q.z)).length - Vector((s.x, 0, s.z)).length) / L_, 0))).normalized()
            e += quill(s + o * .0004, q, .0108, mix(mix(BR, GD, rng.random() * .75), LT, clamp((y - .05) * 12) * .6), 0, tuple(fc), .03, .0015, .42, 9, 4, False, .30)
    H = [(g, col) for g, col in eagle_head(rng)]; e += turned(H, .06, -.92, .04, (-.008, .137, .016), .086)
    for i in range(9): t = i / 8 * 2 - 1; r = Vector((t * .014, -.070, -.040)); a = -math.pi / 2 + t * .44; e += quill(r, r + Vector((math.cos(a) * (.112 - .012 * abs(t)), math.sin(a) * (.112 - .012 * abs(t)), -.012)), .0148, mix(DK, BR, .25 + .35 * (i % 2)), -t * .06, (0, 0, 1), .02, .0016, .66, 13, 5, True, .16)
    by = -.150; YL = K('horn', 0xe8a628)
    for d in (-1, 1):
        x = d * .037; f_ = Clay((x - .036, by - .036, -.012), (x + .036, by + .052, .066), .0016); f_.add(Pa([(x, -.104, .026), (x, by + .024, .027)], [.0095, .0100], 1), .004).add(E((x, by + .021, .028), (.0130, .0095, .0130)), .004)
        for k in (-1, 0, 1):
            pt = [(x + k * .005, by + .022, .030), (x + k * .013, by + .0205, .044), (x + k * .0165, by + .006, .0535), (x + k * .0170, by - .010, .0500)]; f_.add(Pa(pt, [.0076, .0070, .0064, .0052], 5), .0028)
            for u in (.25, .45, .65, .85): i = u * 3; a, b = Vector(pt[int(i)]), Vector(pt[min(3, int(i) + 1)]); f_.add(E(tuple(a.lerp(b, i - int(i)) + Vector((0, .0030, .0040))), (.0062, .0034, .0040)), .002)
            q = Vector(pt[-1]); e.append((curl([q + Vector((0, .003, .0005)), q + Vector((0, -.009, -.001)), q + Vector((0, -.017, -.010)), q + Vector((0, -.018, -.019))], [.0050, .0042, .0026, .0003], 9), K('horn', 0x241c18)))
        f_.add(Pa([(x, by + .021, .022), (x, by + .012, .004), (x, by - .008, .003)], [.0072, .0066, .0045], 5), .003); e.append((lump(f_, 3600), YL)); e.append((curl([(x, by - .005, .003), (x, by - .016, .006), (x, by - .022, .015)], [.0044, .0030, .0003], 8), K('horn', 0x241c18)))
    e += zigzag([(-.205, by - .030), (-.112, by + .006), (-.120, by - .018), (0, by + .005), (.112, by - .004), (.106, by + .021), (.205, by + .040)], [.0, .0150, .0150, .0168, .0150, .0150, .0], .0120, .006, .027); e += jolt((-.120, by, .042), (-.050, by - .014, .046), .0020, rng, .008, 1) + jolt((.055, by - .012, .046), (.130, by + .012, .042), .0020, rng, .008, 1)
    e.append(crag([(0, -.206, .010, .056), (-.055, -.212, .018, .038), (.060, -.210, .012, .040), (.0, -.186, .018, .030), (.02, -.212, .05, .030), (-.03, -.21, -.03, .036)], STONE, 6)); relic('eagle', e, fit=(.50, .50), tex=1536, glow=1.4)

# ---------------- the king's fist ----------------
def wrath():
    rng = random.Random(2); SK = K('skin', 0xc98a5e); NAIL = K('nail', 0xe09a80); X = (.0980, .0330, -.0325, -.0940); R = (.0315, .0325, .0312, .0275); KK = (.99, 1.05, 1.0, .88); e, J_ = [], []
    for x, r, k in zip(X, R, KK):                                                                                                # each finger is its own piece, so none can fuse
        J = [(x * .95, .020, -.076), (x, .090 * k, .012), (x, .024 * k, .086 * k), (x * .97, -.046 * k, .064)]; J_.append(J); ctr = Vector((x, .0, .010)); N = [ctr - Vector(j) for j in J]; N[0] = Vector((0, -.35, 1)); c = Clay((x - .058, -.110, -.130), (x + .058, .150, .150), .0026); finger(c, J, N, r); c.rough(.016, .0007, 5, 2); e.append((lump(c, 6500), SK))
        a, b = Vector(J[2]), Vector(J[3]); f = (b - a).normalized(); m = -(N[3].normalized()); m = (m - f * m.dot(f)).normalized(); w = f.cross(m); o = b + f * r * .10 + m * r * .50; e += nail(o, f, m, w, r)
    c = Clay((-.175, -.360, -.135), (.222, .075, .218), .0030)
    for (x, r, k), J in zip(zip(X, R, KK), J_): c.add(Pa([J[0], (x * .84, -.080, -.062), (x * .58, -.185, -.042), (x * .42, -.262, -.034)], [r * 1.08, r * 1.22, r * 1.20, r * .95], 5), .018)
    c.add(E((.066, -.126, .006), (.052, .068, .050), (0, 0, .25)), .025).add(E((-.074, -.112, -.004), (.045, .072, .046)), .025).add(E((0, -.128, -.010), (.060, .060, .036)), .03).add(Pa([(0, -.110, -.036), (0, -.180, -.032), (0, -.240, -.028), (0, -.360, -.028)], [.055, .064, .062, .068], 5, (1.05, 1, .80)), .03)
    T3 = [(.080, -.160, .004), (.140, -.098, .056), (.122, -.036, .126), (.036, -.008, .1430)]; TN = [Vector((-.2, .2, -1)), Vector((-.7, .3, -.6)), Vector((-.4, .1, -1)), Vector((0, .15, -1))]
    c.add(Pa([(.030, -.220, -.010), (.066, -.172, .010), (.104, -.132, .030)], [.052, .053, .040], 6), .035); finger(c, T3, TN, .0350)
    a, b = Vector(T3[2]), Vector(T3[3]); f = (b - a).normalized(); m = Vector((0, -.10, 1)); m = (m - f * m.dot(f)).normalized(); e += nail(b - f * .003 + m * .0180, f, m, f.cross(m), .0350)
    for x0, x1 in ((-.020, -.030), (.014, .024)): c.line([c.snap((x0 + (x1 - x0) * u, -.17 - .16 * u, 0), (0, 0, 1), .12) for u in (0, .33, .66, 1)], .0100, .0085, 4)                         # wrist tendons and veins
    for q in ([(-.045, -.17), (-.058, -.22), (-.046, -.27), (-.060, -.34)], [(.046, -.20), (.034, -.26), (.050, -.31), (.044, -.35)], [(-.046, -.27), (-.016, -.30), (-.010, -.35)]): c.line([c.snap((x, y, 0), (0, 0, 1), .12) for x, y in q], .0062, .0070, 5)
    for q in ([(-.078, -.070), (-.040, -.092), (.010, -.090), (.044, -.074)], [(.038, -.085), (.022, -.120), (.024, -.160), (.044, -.196)]): c.line([c.snap((x, y, 0), (0, 0, 1), .12) for x, y in q], .0050, -.0062, 5)                       # palm lines
    for y in (-.196, -.210): c.line([c.snap((x, y + .10 * x * x, 0), (0, 0, 1), .12) for x in (-.06, -.03, 0, .03, .06)], .0040, -.0055)
    c.rough(.05, .0018, 3); c.rough(.016, .0007, 5, 2); e.append((lump(c, 13000), SK)); k = .625; GY = .062; e = turned(e, 0, 0, 0, (0, GY, 0), k)
    Zc = -.028 * k; cuff = [(.0400, -.100), (.0475, -.098), (.0520, -.102), (.0520, -.110), (.0485, -.115), (.0490, -.140), (.0515, -.166), (.0560, -.171), (.0565, -.180), (.0530, -.185), (.0400, -.186)]; sq = lambda g: [(([V(T(v).x * 1.02, T(v).y, (T(v).z) * .90 + Zc) for v in vs], fs), col) for (vs, fs), col in g]; cf = [vessel(cuff, AU, 60, 96)] + [(loop((0, y, 0), r, t, (0, 1, 0), 72, 8), BRZ) for y, r, t in ((-.1195, .0492, .0020), (-.1625, .0518, .0020))]
    for d in (-1, 1):                                                                                                               # eagle wings chased on the cuff
        for i in range(7): a0, a1 = d * .16, d * (.34 + .085 * i); y0, y1 = -.1520 + .0008 * i, -.1240 - .0046 * i; on = lambda a, y, l: Vector((math.sin(a) * (.0495 + l), y, math.cos(a) * (.0495 + l))); cf += leaf(on(a0 * (1 + i * .10), y0, .0010), on(a1 + d * .10, y1, .0024), .0042, K('gold', 0xffcf60), 0, tuple(on((a0 + a1) / 2, 0, 0)), .04, .0014, 9, 5, stalk=0)
    cf += [(ball((0, -.1410, .0510), .0088, (1, 1.2, .55), 3), K('gem', 0x2c7cf0)), (hoopish((0, -.1410, .0515), .0104, .0021), K('gold', 0xffcf60))]; cf += [(ball((math.sin(a) * .0565, -.1760, math.cos(a) * .0565), .0032, sub=2), K('gold', 0xffcf60)) for a in np.arange(32) / 32 * math.tau]; e += sq(cf)
    e.append((lathe([(.001, -.216), (.092, -.216), (.095, -.212), (.092, -.205), (.082, -.201), (.080, -.196), (.086, -.191), (.084, -.186), (.070, -.182), (.001, -.182)][::-1], 56, c=(0, 0, Zc)), K('marble', 0xe8e4dc))); e.append((loop((0, -.2035, Zc), .0865, .0030, (0, 1, 0), 80, 8), AU))
    e += zigzag([(-.205, GY - .072), (-.146, GY + .006), (-.130, GY - .032), (-.080, GY + .0), (.082, GY + .0), (.126, GY + .036), (.142, GY - .002), (.205, GY + .084)], [.0, .0245, .0245, .0215, .0215, .0245, .0245, .0], .0190, .0085, .006)
    for a, b, bow in (((-.105, GY + .004, .026), (-.030, GY + .066, .034), (0, .022, .012)), ((.105, GY + .010, .026), (.034, GY + .070, .034), (0, .024, .012)), ((-.080, GY - .010, .055), (-.045, GY - .085, .030), (-.016, 0, .02)), ((.100, GY - .030, .040), (.052, GY - .120, .034), (.020, 0, .012)), ((-.050, GY - .115, .030), (.046, GY - .150, .026), (0, 0, .022))): e += jolt(a, b, .0024, rng, .008, 2, BLUE, bow)
    def paint(p, c):
        if kind_of(c) != 'skin': return c
        q = (p - Vector((0, GY, 0))) / k; h = max([1 - (q - Vector(j)).length / .050 for J in J_ for j in J[1:3]] + [1 - (q - Vector(T3[2])).length / .055, .8 - (q - Vector(T3[3])).length / .055]); return mix(mix(c, (.80, .40, .28), clamp(h * 1.1) * .75), (.50, .32, .22), clamp(noise.noise(q * 11) * .6))
    relic('wrath', e, paint, fit=(.50, .50), tex=1536, glow=1.5, fs=2.8)
@kind('nail', round=.001)
def _(g): P = g.P; n = g.noise(P, 14, 3); return g.mix(g.cav * .6, g.scale(g.tint, .85 + .3 * n), g.scale(g.tint, .35)), .24 + n * .12, 0.0, (g.noise(P, 40, 2) - .5) * .0004
def nail(o, f, m, w, r):
    """a fingernail with its pale free edge and half moon"""
    def sheet(a, b, h, k, n):
        def top(u, v): s = v * 2 - 1; t = (a + (b - a) * u) * (1 - .24 * s * s); q = r * .47 * (1 - .16 * max(0, -t) ** 3 - .10 * max(0, t) ** 3) * k; return Vector(o) + f * (t * r * .60) + w * (s * q) + m * (r * .15 * (1 - s * s) - r * .07 * t * t + h)
        return grid_shell(top, n, 12, r * .10)
    return [(sheet(-1, .88, 0, 1, 14), K('nail', 0xd89478)), (sheet(.84, 1.06, r * .003, .99, 5), K('nail', 0xecd2b4))]

def build(part): {'jar': jar, 'thunder': thunder, 'chain': chain_, 'eagle': eagle, 'wrath': wrath}[part]()
