# Ares' relics: war helm, bloody grip, spear, war drum, trophy rack.
import kit
from kit import *
from shapes import *
from symbols import lump, hoopish, band
from machine import cut_plate

BRZ, AU, ST, RED, RED2 = K('bronze', 0xcf8a38), K('gold', 0xe8aa3c), K('steel', 0xb4bcc8), K('cloth', 0xb01c16), K('cloth', 0x74100e)
LEA, DARK, ROPE = K('leather', 0x7a3f1c), K('leather', 0x3c1e10), K('rope', 0xcdb487)

# ---------------- blood that has run over things ----------------
def bloodied(base, name, level, run=.32):
    fn, opt = KINDS[base]
    def f(g):
        c, r, m, h = fn(g); n = g.noise(g.mulv(g.P, (1, 1, run)), 9, 6, .6, .5) + (g.noise(g.P, 60, 3) - .5) * .12 + g.cav * .10; q = g.ramp(n, level, level + .030); deep = g.ramp(n, level + .02, level + .13)
        c = g.mix(q * .95, c, g.mix(deep, g.lin(0x86100c), g.lin(0x2e0204))); return c, r * (1 - q) + q * (.15 + g.noise(g.P, 26, 3) * .20), m * (1 - q), h + q * .0005 + deep * .0007
    KINDS[name] = (f, opt)
bloodied('steel', 'bsteel', .50, .22); bloodied('leather', 'bleather', .47); bloodied('gold', 'bgold', .60); bloodied('stone', 'bstone', .60, 1.0)
@kind('hide', round=.003)
def _(g):
    P = g.P; n1 = g.noise(P, 6, 5); n2 = g.noise(P, 40, 5, .6); w = g.addv(P, g.scale(g.noise3(P, 9), .05)); vein = g.ramp(g.abs(g.noise(w, 7, 6, .6) - .5), .020, .002) * g.ramp(n1, .42, .60)
    c = g.scale(g.tint, .74 + .46 * n1); c = g.mix(g.ramp(n2 + (n1 - .5) * .8, .52, .80) * .55, c, g.mulv(g.tint, (.80, .62, .42))); c = g.mix(vein * .35, c, g.mulv(g.tint, (.60, .40, .28))); c = g.mix(g.cav * .85, c, g.lin(0x2a160a)); return c, .52 + n2 * .18, 0.0, (g.noise(P, 22, 4) - .5) * .0020 + (n2 - .5) * .0006 + vein * .0006

def edged(o, t, c=(0, 0, 0)):
    """a sharp two-edged blade. o: (half width, height, thickness 0..1) from the hilt to the point"""
    vs, n = [], len(o)
    for x, y, k in o: x = max(.0003, x); q = t * k; vs += [V(c[0] + a * x, c[1] + y, c[2] + b * q) for a, b in ((-1, 0), (-.42, .62), (-.12, .74), (0, 1), (.12, .74), (.42, .62), (1, 0), (.42, -.62), (.12, -.74), (0, -1), (-.12, -.74), (-.42, -.62))]
    return vs, [(i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j) for i in range(n - 1) for j in range(12)] + [tuple(range(12))[::-1], tuple(range(n * 12 - 12, n * 12))]
def smooth(o, steps=6): return spline([tuple(q) for q in o], [0] * len(o), steps)[0]
def rag(path, w, col, seed=1, across=(0, 1, 0), tear=.24, nu=54, nv=16, fold=.0045, thick=.0020, slim=.10):
    """a strip of torn cloth flying along a path"""
    q, _ = spline(path, [0] * len(path), 12); P = [Vector(p) for p in q]; s = [0]; up = Vector(across)
    for a, b in zip(P, P[1:]): s.append(s[-1] + (b - a).length)
    at = lambda t: Vector([np.interp(t * s[-1], s, [p[i] for p in P]) for i in range(3)])
    def top(u, v):
        e = v * 2 - 1; t = u * (1 - tear * clamp(.10 + 1.5 * abs(noise.noise(Vector((v * 4.6 + seed * 3.1, seed * 1.7, .3)))) + .35 * abs(noise.noise(Vector((v * 15, seed, 9)))))); d = (at(min(1, t + .02)) - at(max(0, t - .02))).normalized(); a = (up - d * up.dot(d)).normalized(); n = d.cross(a)
        nib = 1 - .16 * max(0, noise.noise(Vector((t * 16, seed * 5 + (3 if e > 0 else 0), 1)))) * t; return at(t) + a * e * w / 2 * nib * (1 - slim * t) + n * fold * (math.sin(e * 3.4 + t * 8 + seed) * (.35 + t) + .5 * math.sin(e * 7 - t * 13))
    return grid_shell(top, nu, nv, thick), col
def rocks(spots, col, seed=1, amp=.22):
    return [(blob((x, y, z), r, seed + i * 1.7, amp, 1.9, 4, (1.15, .8, 1)), col) for i, (x, y, z, r) in enumerate(spots)]

# ---------------- a Corinthian helmet about 1.1 tall, crest running front to back ----------------
def helm(brz, trim, hair, seed=7, worn=True, tris=15000, thickhair=1.0, line_=None):
    rng = random.Random(seed); E, Pa = Clay.ell, Clay.path; c = Clay((-.36, -.53, -.49), (.36, .47, .45), .0058); lowz = lambda z: -.300 - .165 * np.clip((z + .02) / .20, 0, 1) ** 1.4 - .070 * np.clip((-z - .08) / .20, 0, 1)
    RX = lambda y: .254 - .014 * np.exp(-((y + .10) / .10) ** 2) + .036 * np.clip((-y - .15) / .30, 0, 1) ** 2
    RF = lambda y: .304 + .056 * np.clip(-y / .45, 0, 1); RB = lambda y: .300 - .022 * np.exp(-((y + .07) / .10) ** 2) + .135 * np.clip((-y - .12) / .27, 0, 1) ** 2
    def wall(grow, top):
        def f(x, y, z): rx = RX(y) + grow; rz = np.where(z > 0, RF(y), RB(y)) + grow; return np.maximum(np.hypot(x / rx, z / rz) * rx - rx, np.maximum(y - top, (lowz(z) if grow == 0 else -9) - y))
        return f
    c.add(E((0, .115, -.005), (.270, .300, .325)), .02).add(Clay.field((-.35, -.51, -.46), (.35, .14, .42), wall(0, .11)), .014); c.cut(E((0, .075, -.008), (.236, .300, .286)), .01).cut(Clay.field((-.30, -.60, -.42), (.30, .07, .36), wall(-.030, .06)), .01)
    for d in (-1, 1): c.cut(Clay.field((d * .15 - .15, -.14, .0), (d * .15 + .15, .12, .44), lambda x, y, z, d=d: np.maximum(np.hypot((x * d - .130) / 1.80, y + .012 - (x * d - .130) * .26) - .049, -z)), .008)
    c.cut(Clay.field((-.14, -.56, .0), (.14, .02, .46), lambda x, y, z: np.maximum(np.abs(x) - (.056 - .022 * np.clip((-.03 - y) / .15, 0, 1) + .040 * np.clip((-.22 - y) / .22, 0, 1) ** 1.3), np.maximum(y + .028, -z))), .009); c.add(Pa([(0, .20, .298), (0, .06, .318), (0, -.06, .328), (0, -.195, .322)], [.022, .032, .028, .0235], 6, (1, 1, .60)), .012)
    s = lambda pts, l=.002: [c.snap((x, y, .05), (0, 0, 1), .45, l) for x, y in pts]
    for d in (-1, 1):
        c.line(s([(d * x, y) for x, y in ((.026, .085), (.075, .112), (.145, .116), (.210, .092), (.250, .045))]), .014, .018); c.line(s([(d * x, y) for x, y in ((.030, .118), (.080, .146), (.150, .150), (.215, .126), (.258, .078))]), .008, .009); c.line(s([(d * x, y) for x, y in ((.066, -.080), (.110, -.078), (.165, -.066), (.215, -.032), (.243, .012))]), .010, .013); c.line(s([(d * x, y) for x, y in ((.070, -.10), (.066, -.18), (.080, -.28), (.108, -.42))]), .011, .014)
        c.line(s([(d * x, y) for x, y in ((.115, -.34), (.150, -.27), (.200, -.235), (.225, -.180), (.190, -.140), (.150, -.160), (.160, -.200), (.185, -.195))]), .0095, -.0135); c.line(s([(d * x, y) for x, y in ((.120, -.24), (.112, -.18), (.128, -.125))]), .0085, -.0115); c.line(s([(d * x, y) for x, y in ((.050, .180), (.070, .235), (.120, .245), (.140, .205), (.110, .185), (.095, .210))]), .0095, -.0125)
    c.line([c.snap((0, .08, 0), (0, math.cos(a), math.sin(a)), .6, 0) for a in np.linspace(1.2, -1.9, 16)], .022, .016)
    if worn:
        for pts in ([(.060, .320), (.105, .235), (.165, .125)], [(.105, .300), (.150, .215), (.205, .145)], [(-.225, -.03), (-.175, -.15), (-.140, -.28)], [(-.060, .29), (-.150, .23), (-.210, .19)]): c.line(s(pts, 0), .0080, -.0150)
    c.rough(.10, .0055, seed); vs, fs = lump(c, tris); D_ = (((.225, .250, .150), .085, .030), ((-.235, .150, .165), .070, .024), ((-.190, -.27, .270), .060, .022), ((.262, -.04, -.06), .080, .026), ((-.15, .38, .03), .075, .024)) if worn else (); out = []
    for v in vs:
        q = T(v); ax_ = Vector((0, min(q.y, .1) * .6 + .04, 0))
        for m_, r, amt in D_: q = q - (q - ax_).normalized() * amt * math.exp(-((T(v) - Vector(m_)).length / r) ** 2)
        out.append(V(*q))
    p = [((out, fs), brz)]; ring = []
    for a in np.linspace(math.radians(17.5), math.radians(342.5), 90):
        z0 = math.cos(a) * .33
        for _ in range(4): y = float(lowz(np.float32(z0))) + .010; z0 = math.cos(a) * float((RF if math.cos(a) > 0 else RB)(np.float32(y)))
        ring.append(Vector((math.sin(a) * float(RX(np.float32(y))) * .965, y, z0 * .965)))
    p.append((tube(ring, [.0185] * 90, 7), trim)); p += [(ball(Vector((q.x / .965, q.y + .038, q.z / .965)), .0100, sub=2), trim) for q in ring[3:-3:3]]
    top_ = lambda a, l=0: Vector(c.snap((0, .08, 0), (0, math.cos(a), math.sin(a)), .6, l)); arc = np.linspace(1.08, -2.02, 26); p.append((strap([top_(a, .012) for a in arc], (.092, 0, 0), .050, 2, .1), trim))
    for d in (-1, 1): p.append((tube([top_(a, .034) + Vector((d * .048, 0, 0)) for a in arc], [.0100] * 26, 7), trim)); p += [(ball(top_(a, .010) + Vector((d * .050, 0, 0)), .0115, sub=2), trim) for a in arc[1:-1:2]]
    n = int(62 * thickhair)
    for x in (-.036, -.018, 0, .018, .036):
        for t in np.linspace(0, 1, n):
            a = 1.06 + (-1.98 - 1.06) * clamp(t + rng.uniform(-.006, .006)); o = Vector((0, math.cos(a), math.sin(a))); back = clamp((-a - .9) / 1.0); L_ = .185 + .055 * math.sin(clamp((1.06 - a) / 1.7) * math.pi / 2) + .13 * back; p += tuft([top_(a, .020) + Vector((x, 0, 0))], [o + Vector((x * 2.4 + rng.uniform(-.05, .05), 0, -.18))], L_, .0150, hair, rng, (0, -.16 - .55 * back, -.22 + .10 * back), 5, .10)
    if line_: p.append((loft(lambda t, a: (math.sin(a) * .232 * (.35 + .65 * min(1, t * 2.4)) , .22 - t * .50, math.cos(a) * .270 * (.35 + .65 * min(1, t * 2.4)) - .012), 14, 40), line_))
    return p

def warhelm():
    p = helm(BRZ, AU, hexc(0xc8180e)); relic('warhelm', turned(p, .05, .62, 0, (0, 0, 0), .42), fit=(.50, .49), tex=1536)

def grip():
    E, Pa = Clay.ell, Clay.path; W = .041; BS, BL, BG = K('bsteel', 0xb6bfcc), K('bleather', 0x7c4420), K('bgold', 0xe0a038); c = Clay((-.056, .005, -.017), (.056, .262, .017), .0013); jag = [(-.045, .146), (-.034, .170), (-.026, .152), (-.014, .200), (-.005, .178), (.006, .222), (.015, .196), (.026, .246), (.035, .208), (.045, .222)]; jx, jy = zip(*jag)
    w = lambda y: W * (1 - .10 * np.clip((y - .02) / .22, 0, 1)); c.add(Clay.field((-.05, .008, -.016), (.05, .258, .016), lambda x, y, z: np.maximum(np.maximum((np.abs(x) * .0098 / w(y) + np.abs(z) - .0098) * .96, np.abs(z) - .0078), np.maximum(.010 - y, (y - np.interp(x + z * .5, jx, jy) + z * .55) * .62))), .0008)
    for s in (-1, 1): c.cut(Pa([(0, -.01, s * .0150), (0, .27, s * .0150)], [.0092, .0080], 1), .002); c.line([(-.0145, .02, s * .008), (-.0135, .22, s * .008)], .0012, -.0011, 1, False); c.line([(.0145, .02, s * .008), (.0135, .24, s * .008)], .0012, -.0011, 1, False)
    for x, y, r in ((-W, .062, .0045), (-.040, .108, .0032), (W, .085, .0052), (.040, .152, .0038), (.039, .180, .0028)): c.cut(E((x, y, 0), (r, r * .75, .03), (0, 0, .3)), .0008)
    for q in ([(-.026, .152, .008), (-.020, .118, .008), (-.024, .094, .008)], [(.015, .196, .008), (.010, .160, .008), (.017, .128, .008)]): c.line(q, .0011, -.0040)
    g = [(lump(c, 9000), BS)]; c = Clay((-.125, -.040, -.036), (.125, .058, .040), .0017); c.add(Pa([(-.098, .030, 0), (-.060, .008, 0), (0, .000, 0), (.060, .008, 0), (.098, .030, 0)], [.0098, .0135, .0175, .0135, .0098], 6, (1, 1, .92)), .006).add(E((0, .002, .0), (.030, .021, .024)), .008)
    for d in (-1, 1): c.add(E((d * .101, .033, 0), (.0165, .0160, .0150)), .004); c.line([(d * .034, .020, .014), (d * .060, .021, .0135), (d * .084, .034, .010)], .0020, -.0026); c.line([(d * .034, -.010, .015), (d * .060, -.004, .0135), (d * .084, .010, .011)], .0020, -.0026); c.line([(d * .086, .012, .012), (d * .089, .024, .014), (d * .084, .038, .012)], .0022, .0030)
    c.rough(.02, .0007, 2); g += [(lump(c, 7000), BG), (ball((0, .002, .0225), .0125, (1.15, .92, .55), 3), K('gem', 0xd01414)), (tube([(math.cos(a) * .0155, .002 + math.sin(a) * .0128, .0232) for a in np.linspace(0, math.tau, 33)], [.0024] * 33, 6), AU)]
    for d in (-1, 1): g += [(ball((d * .101, .033, .0145), .0062, (1, 1, .55), 3), K('gem', 0xd01414)), (loop((d * .101, .033, .0142), .0072, .0016), AU)]
    g += [(lathe([(.0150, -.150), (.0185, -.115), (.0200, -.080), (.0185, -.045), (.0150, -.012)], 24), DARK)]; turns = 12; g.append((tube([(math.cos(i / 24 * math.tau) * (.0180 + .0035 * math.sin(clamp(i / (24 * turns)) * math.pi)), -.139 + i / (24 * turns) * .118 + .0012 * math.sin(i * .37), math.sin(i / 24 * math.tau) * (.0180 + .0035 * math.sin(clamp(i / (24 * turns)) * math.pi))) for i in range(24 * turns + 1)], [.0062] * (24 * turns + 1), 6, .85), BL)); g += [(strap([(.010, -.034, .022), (.026, -.050, .026), (.034, -.080, .023), (.046, -.104, .028), (.044, -.128, .024)], (.004, .010, .002), .0030, 8), BL), (strap([(.008, -.038, .023), (.012, -.062, .030), (.004, -.088, .030), (.012, -.112, .034)], (.009, .003, 0), .0030, 8), BL)]
    g += [(lathe([(.0165, -.158), (.0245, -.154), (.0260, -.148), (.0245, -.142), (.0190, -.138), (.0165, -.134)], 28), BG), (lathe([(.0165, -.020), (.0215, -.016), (.0225, -.011), (.0200, -.004)], 28), BG), (facing([(.001, -.020), (.022, -.0195), (.0335, -.013), (.0370, 0), (.0335, .013), (.022, .0195), (.001, .020)], 40), BG)]; g[-1] = (([v + V(0, -.184, 0) for v in g[-1][0][0]], g[-1][0][1]), BG)
    for s in (-1, 1): g += [(ball((0, -.184, s * .0195), .0150, (1, 1, .52), 3), K('gem', 0xd01414)), (loop((0, -.184, s * .0195), .0172, .0028), AU)] + [(ball((math.cos(a) * .0262, -.184 + math.sin(a) * .0262, s * .0165), .0026, sub=2), AU) for a in np.arange(12) / 12 * math.tau]
    g = turned(g, 0, -.30, -.42); low_ = min(T(v).y for (vs, fs), c_ in g for v in vs); OFF = Vector((-.045, -.2135 - low_, 0)); g = turned(g, 0, 0, 0, OFF); m = Euler((0, -.30, -.42), 'XYZ').to_matrix(); WET = K('liquid', 0x8a0808)
    for x, y, z, l in ((-.062, -.008, .010, .046), (.018, -.016, .018, .030), (.072, .000, .010, .062), (-.012, -.018, .017, .020), (.046, -.008, .014, .040)):       # it still drips
        q = m @ Vector((x, y, z)) + OFF; g.append((curl([m @ Vector((x * .97, y + .017, z * .5)) + OFF, q + Vector((0, .002, 0)), q + Vector((0, -l * .35, .001)), q + Vector((0, -l * .80, .001)), q + Vector((0, -l, .001))], [.0050, .0078, .0032, .0038, .0026], 8), WET)); g.append((ball(q + Vector((0, -l * .90, .001)), .0056, (1, 1.35, 1), 3), WET))
    e = [Vector(q) for q in ((.028, -.2085, .030),)]; rng = random.Random(4)                      # a pool under it, with the snapped-off point lying in the red
    def pool(t, a): r = (1 + .20 * noise.noise(Vector((math.sin(a) * 1.5, math.cos(a) * 1.5, 2))) + .09 * noise.noise(Vector((math.sin(a) * 4, math.cos(a) * 4, 7)))); k = math.sin(min(1, t * 1.02) * math.pi / 2) if t < 1 else 1; return (.030 + math.sin(a) * .150 * r * k, -.2160 + .0070 * (1 - t ** 5), .012 + math.cos(a) * .070 * r * k)
    g.append((loft(pool, 26, 96), WET)); g += [(ball((x, -.2145, z), r, (1.2, .40, 1), 3), WET) for x, z, r in ((-.142, .040, .0085), (.196, .020, .0070), (.150, .072, .0060), (-.100, .078, .0062), (.206, -.02, .0048))]
    tip = [(.034, 0, 1), (.0325, .03, 1), (.028, .07, .95), (.018, .105, .8), (.001, .132, .2)]; tip = smooth(tip); g += turned(turned([(edged(tip, .0075), BS)], -math.pi / 2, 0, 0), 0, -1.05, 0, (.080, -.2015, .042)); relic('grip', g, fit=(.50, .50), tex=1536)

def spear():
    rng = random.Random(8); wood = K('wood', 0x8a5a30); s = [(curl([(.002, -.215, 0), (-.001, -.10, 0), (.001, .00, 0), (0, .085, 0)], [.0112, .0116, .0112, .0104], 14), wood)]
    o = smooth([(.010, .118, 1), (.0125, .130, 1), (.0300, .152, 1), (.0400, .176, 1), (.0370, .206, .92), (.0240, .246, .70), (.0110, .276, .42), (.0004, .298, .1)], 7); s.append((edged(o, .0072), BRZ)); s.append((curl([(0, .095, 0), (0, .150, 0), (0, .215, 0), (0, .272, 0)], [.0125, .0098, .0062, .0014], 10), BRZ))
    for d in (-1, 1):
        for z in (-1, 1): s.append((curl([(d * .009, .140, z * .0078), (d * .021, .158, z * .0064), (d * .026, .178, z * .0056), (d * .018, .206, z * .0058), (d * .010, .190, z * .0066)], [.0008, .0015, .0016, .0014, .0006], 6), AU))
    s += [vessel([(.001, .128), (.0128, .126), (.0150, .120), (.0132, .114), (.0128, .104), (.0170, .099), (.0182, .093), (.0168, .087), (.0132, .082), (.0136, .060), (.0165, .054), (.0170, .048), (.0128, .042), (.001, .041)], AU, 60, 48)]; s += [(ball((math.sin(a) * .0142, .071, math.cos(a) * .0142), .0030, sub=2), BRZ) for a in np.arange(6) / 6 * math.tau]
    s += [(tube([(math.cos(a) * .0132, y0 + a / math.tau * .0068, math.sin(a) * .0132) for a in np.linspace(0, math.tau * n, int(24 * n))], [.0036] * int(24 * n), 6), LEA) for y0, n in ((-.075, 9),)]; s += [(strap([(.012, -.070, .008), (.020, -.088, .012), (.015, -.112, .014), (.024, -.134, .018)], (.009, .003, 0), .0028, 8), LEA)]; s += [hp for y in (-.082, -.006) for hp in [(lathe([(.0110, y - .005), (.0160, y - .004), (.0172, y), (.0160, y + .004), (.0110, y + .005)], 24), AU)]]
    s += [rag([(.006, .036, .014), (.040, .050, .030), (.085, .034, .020), (.130, .046, .004), (.172, .026, .012)], .044, RED, 1), rag([(.004, .024, .015), (.034, .006, .036), (.066, -.018, .028), (.098, -.030, .010), (.128, -.058, .014)], .038, RED2, 2), rag([(-.006, .030, .013), (-.030, .020, .030), (-.052, -.008, .030), (-.066, -.040, .022)], .030, RED, 3, (1, .3, 0), .3)]
    c = Clay((-.036, -.004, -.034), (.036, .062, .036), .0014); E, Pa = Clay.ell, Clay.path                                   # the knot
    for k in range(5): a = k * 1.3; c.add(Pa([(math.sin(a + q) * .0165, .030 + math.sin(q * 1.5 + k) * .010, math.cos(a + q) * .0165) for q in np.linspace(0, 3.6, 8)], [.0068] * 8, 3), .003)
    c.add(E((.004, .030, .018), (.0125, .0120, .0095)), .004); s.append((lump(c, 4000), RED)); s = turned(s, .0, 0, -.06, (-.030, .004, 0))
    c = Clay((-.165, -.232, -.105), (.165, -.118, .110), .0023)                                                     # split rock
    for q, r, ro in (((-.020, -.198, .0), (.088, .056, .070), (0, .3, .1)), ((.070, -.206, .012), (.062, .040, .056), (0, -.4, -.15)), ((-.095, -.210, .010), (.050, .034, .050), (0, .5, .2)), ((.010, -.206, .050), (.075, .034, .040), (.2, 0, 0))): c.add(E(q, r, ro), .010)
    c.rough(.050, .0100, 4, 5); hole = (-.044, -.150, 0)
    for a, L_ in ((.2, .10), (1.35, .062), (2.5, .085), (3.6, .055), (4.6, .070), (5.5, .080)):
        q = [Vector((hole[0] + math.cos(a + .25 * math.sin(t * 7 + a)) * L_ * t, 0, math.sin(a + .25 * math.sin(t * 7 + a)) * L_ * t * .9)) for t in np.linspace(.02, 1, 7)]; c.line([c.snap((v.x, -.16, v.z), (0, 1, 0), .06, 0) for v in q], .0032, -.0150)
    c.cut(Pa([(-.042, -.14, 0), (-.044, -.20, 0)], [.0150, .0120], 1), .004); c.cut(Clay.slab((0, -.246, 0), (.3, .030, .3), .002), .002); s.append((lump(c, 14000), K('stone', 0x8e8276))); s += rocks([(-.060, -.142, .020, .0085), (-.030, -.140, -.020, .0070), (-.026, -.144, .024, .0060), (.128, -.206, .050, .0125), (-.140, -.207, .040, .0110), (.090, -.209, .076, .0085), (-.082, -.209, .076, .0095), (.150, -.210, -.01, .0080)], K('stone', 0x968a7c), 3); relic('spear', s, fit=(.50, .50), tex=1536)

def drum():
    R_ = lambda z: float(np.interp(z, [-.092, -.045, 0, .050, .080], [.1205, .1375, .1425, .1375, .1290])); d, n = [], 20
    for k in range(n):                                                                                          # barrel staves
        a0, a1 = (k + .035) / n * math.tau, (k + .965) / n * math.tau; f = lambda u, v, a0=a0, a1=a1: (lambda a, z: Vector((math.sin(a) * R_(z), math.cos(a) * R_(z), z)) * 1.0)(a0 + (a1 - a0) * v, -.092 + .172 * u); d.append((grid_shell(lambda u, v, f=f: f(1 - u, v), 14, 8, .0085), K('wood', 0x8c2a1a if k % 3 else 0x7a2216)))
    d.append((facing([(.001, -.080), (.116, -.080), (.128, -.045), (.133, 0), (.128, .05), (.119, .078), (.001, .078)], 64), K('wood', 0x2a120a)))
    d.append((facing([(.1310, .058), (.1385, .062), (.1400, .076), (.1360, .0880), (.1280, .0930), (.1180, .0950), (.1000, .0960), (.0850, .0964), (.0700, .0966), (.0400, .0969), (.0120, .0970), (.001, .0970)], 64), K('hide', 0xe6cf9e))); d += [(facing([(.1020, .0950), (.1026, .0966), (.1110, .0962), (.1118, .0945)], 72), K('paint', 0x8c1410)), (facing([(.1140, .0944), (.1144, .0958), (.1160, .0957), (.1166, .0940)], 72), K('paint', 0x8c1410))]
    ring = lambda r, z, th, col, n=80, s=8: (tube([(math.cos(k / n * math.tau) * r, math.sin(k / n * math.tau) * r, z) for k in range(n + 1)], [th] * (n + 1), s), col)
    d += [(facing([(.1240, -.094), (.1290, -.094), (.1320, -.088), (.1355, -.070), (.1330, -.064), (.1260, -.064)], 72), AU), ring(.1300, -.0925, .0040, AU), ring(.1360, -.0655, .0034, AU), (facing([(.1380, -.016), (.1455, -.014), (.1475, -.006), (.1475, .006), (.1455, .014), (.1380, .016)], 72), AU), ring(.1470, -.0135, .0026, AU), ring(.1470, .0135, .0026, AU), ring(.1405, .0600, .0040, K('rope', 0xb03020))]
    for k in range(26): a = k / 26 * math.tau; v = Vector((math.cos(a), math.sin(a), 0)); d.append((ball(v * .1392 + Vector((0, 0, .0785)), .0074, sub=3), AU))
    for k in range(20): a = (k + .5) / 20 * math.tau; d.append((ball((math.cos(a) * .1480, math.sin(a) * .1480, 0), .0050, sub=2), BRZ))
    lace, rope = [], []; m = 32
    for k in range(m + 1): a = k / m * math.tau; lace.append((a, .0540 if k % 2 else -.0600))
    for (a, z), (b, y) in zip(lace, lace[1:]):
        for j in range(8): t = j / 8; h = t * t * (3 - 2 * t) if 0 else t; q = a + (b - a) * h; w = z + (y - z) * t; r = R_(w) + .0052 + (.0068 if abs(w) < .019 else .0068 * clamp((.034 - abs(w)) / .015)); rope.append((math.cos(q) * r, math.sin(q) * r, w))
    d.append((tube(rope + rope[:1], [.0040] * (len(rope) + 1), 6), K('rope', 0xe0cc98)))
    for k in range(m): a = k / m * math.tau; z = .0560 if k % 2 else -.0620; r = R_(z) + .0060; d.append((loop((math.cos(a) * r, math.sin(a) * r, z), .0062, .0019, (-math.sin(a), math.cos(a), 0), 18, 6), BRZ))
    E, Pa = Clay.ell, Clay.path; c = Clay((-.034, -.160, -.030), (.034, .165, .030), .0019); c.add(Pa([(0, -.125, 0), (.002, -.05, 0), (-.001, .04, 0), (0, .118, 0)], [.0150, .0106, .0102, .0145], 6), .006)      # thigh-bone beaters
    for y, r in ((-.136, 1.0), (.130, 1.0)): c.add(E((-.0130, y, .002), (.0165, .0175, .0165)), .006).add(E((.0140, y + (.004 if y > 0 else -.004), -.001), (.0160, .0165, .0158)), .006)
    c.cut(Pa([(0, -.163, .018), (0, -.150, 0), (0, -.163, -.018)], [.005, .005, .005], 3), .004); c.rough(.018, .0010, 3); bone_ = lump(c, 5000)
    for sd in (-1, 1): b = [(bone_, K('bone', 0xe6d8b4))] + [(tube([(math.cos(a) * .0118, .040 + a * .00092, math.sin(a) * .0118) for a in np.linspace(0, 52, 210)], [.0036] * 210, 6), K('leather', 0x8a1a14)), (strap([(.010, .046, .008), (.020, .030, .014), (.018, .008, .012), (.026, -.010, .014)], (.008, .003, 0), .0024, 6), K('leather', 0x8a1a14))]; d += turned(b, 0, 0 if sd > 0 else math.pi, -sd * .66, (sd * .062, .080, -.118 - sd * .014), 1.05)
    P_ = K('wood', 0x6a4022); arc_ = [(math.sin(a) * .1500, -math.cos(a) * .1500) for a in np.linspace(.30, .98, 16)]                                    # cradle
    for sd in (-1, 1):
        for z in (-.046, .040): d.append((cut_plate([(x * sd, y) for x, y in arc_] + [(sd * .146, -.098), (sd * .150, -.150), (sd * .144, -.196), (sd * .040, -.196)], [], z - .013, z + .013, .0035), P_)); d += [(ball((sd * .118, -.150, z + .0145), .0070, (1, 1, .6), 3), AU)] if z > 0 else []
    d += [(cut_plate([(-.166, -.216), (.166, -.216), (.166, -.194), (.160, -.188), (-.160, -.188), (-.166, -.194)], [], -.078, .074, .004), K('wood', 0x573218)), (tube([(-.163, -.2000, .0760), (.163, -.2000, .0760)], [.0042, .0042], 8), AU)]; d += [(ball((x, -.2000, .0785), .0046, sub=2), AU) for x in np.linspace(-.145, .145, 9)]
    relic('drum', tipped(d, 0, -.34), lambda p, c: mix(c, (.42, .24, .12), clamp((math.hypot((p.x * math.cos(.34) + p.z * -math.sin(-.34) * -1), p.y) - .108) * 26) * .55) if kind_of(c) == 'hide' else c, fit=None, tex=1536)

def trophy():
    rng = random.Random(9); E, Pa = Clay.ell, Clay.path; wood = K('wood', 0x7a5230); BLU, NAVY = K('paint', 0x2450b4), K('cloth', 0x223f92); t = [(curl([(.004, -.208, -.006), (-.004, -.10, -.004), (.003, .02, -.004), (0, .16, 0)], [.0185, .0165, .0160, .0125], 12), wood), (curl([(-.190, .104, -.004), (-.09, .098, -.006), (0, .103, -.004), (.09, .099, -.006), (.190, .106, -.002)], [.0098, .0125, .0130, .0122, .0095], 12), K('wood', 0x8a6038))]
    for x, y, z, a in ((-.014, -.12, .010, 2.4), (.012, -.155, .010, .7), (-.120, .108, .004, 1.9), (.128, .110, .002, 1.2)): t.append((cone((x, y, z), (x + math.cos(a) * .020, y + math.sin(a) * .020, z + .006), .0062, 10), wood))
    for sx in (-.158, .158): t.append((tube([(sx + (i / 60 - .5) * .020, .104 + math.cos(i * .62) * .0135, math.sin(i * .62) * .0135 - .003) for i in range(61)], [.0027] * 61, 6), ROPE))
    c = Clay((-.092, -.034, -.062), (.092, .170, .066), .0016)                                                      # muscle cuirass
    c.add(E((0, .082, .0), (.066, .050, .040)), .01).add(E((0, .026, .0), (.053, .060, .034)), .020).add(E((0, -.016, .0), (.059, .020, .038)), .012)
    for d in (-1, 1): c.add(Pa([(d * .044, .104, -.024), (d * .047, .131, -.004), (d * .042, .112, .026)], [.0120, .0125, .0110], 5), .008); c.push((d * .027, .086, .038), (.021, .015, .014), .0085); c.push((d * .036, .034, .030), (.012, .020, .014), .0035)
    c.cut(E((0, .147, .004), (.0290, .0330, .0330)), .003); c.cut(Clay.slab((0, -.050, 0), (.1, .022, .1), .002), .002)
    for d in (-1, 1): c.cut(E((d * .083, .086, -.001), (.0270, .0330, .0300)), .003)
    s = lambda pts: [c.snap((x, y, 0), (0, 0, 1), .07, .0) for x, y in pts]; c.line(s([(0, .108), (.0005, .08), (0, .04), (0, -.012)]), .0024, -.0042)
    for d in (-1, 1): c.line(s([(d * x, y) for x, y in ((.004, .066), (.020, .062), (.040, .068), (.054, .084))]), .0028, -.0048); c.line(s([(d * x, y) for x, y in ((.026, .058), (.032, .030), (.028, .004), (.008, -.014))]), .0024, -.0034); c.line(s([(d * x, y) for x, y in ((.050, .050), (.042, .040), (.036, .026))]), .0018, -.0026); c.line(s([(d * x, y) for x, y in ((.052, .032), (.044, .022), (.037, .010))]), .0018, -.0026); c.push((d * .030, .080, .046), (.0032, .0032, .004), .0035)
    for y in (.046, .028, .010): c.line(s([(-.024, y - .002), (0, y), (.024, y - .002)]), .0020, -.0032)
    c.push((.040, .060, .036), (.014, .014, .014), -.006); c.rough(.03, .0009, 2); t.append((lump(c, 14000), BRZ)); ring = [Vector(c.snap((0, -.022, 0), (math.sin(a), 0, math.cos(a)), .1, 0)) for a in np.linspace(0, math.tau, 49)]; t += [(tube(ring, [.0036] * 49, 8), AU), (tube([q + Vector((0, .008, 0)) for q in ring], [.0020] * 49, 6), AU)]; t += [(ball((d * .040, .1080, .0370), .0062, (1, 1, .6), 3), AU) for d in (-1, 1)]
    for row, (y0, L_, k0, col) in enumerate(((-.022, .046, 0, DARK), (-.020, .034, .5, LEA))):                                                       # leather strips below it
        for k in range(17): a = (k + k0) / 17 * math.tau; q = Vector((math.sin(a) * (.054 + row * .003), y0, math.cos(a) * (.034 + row * .003))); o = Vector((math.sin(a) * .055, 0, math.cos(a) * .036)).normalized(); w = Vector((o.z, 0, -o.x)); t += [(strap([q, q + o * .006 - Vector((0, L_ * .5, 0)), q + o * .008 - Vector((0, L_, 0))], w * .0165, .0030, 6), col), (ball(q + o * .0100 - Vector((0, L_ * .86, 0)), .0036, sub=2), AU)]
    t.append(rag([(0, .114, -.022), (0, .080, -.034), (.004, .000, -.040), (-.004, -.080, -.036), (.003, -.150, -.044)], .250, NAVY, 5, (1, 0, 0), .22, 60, 60, .0090, .0022, .12)); t.append((tube([(x, .112 + .003 * math.sin(x * 90), -.004) for x in np.linspace(-.122, .122, 40)], [.0125 if abs(x) > .05 else .004 for x in np.linspace(-.122, .122, 40)], 8), NAVY))
    t += turned(helm(K('steel', 0xaab4c4), AU, hexc(0x2a58cc), 5, True, 9000, .55), .04, .34, 0, (0, .196, .004), .158)
    SH = [(.001, -.012), (.060, -.009), (.074, -.003), (.081, .001), (.082, .006), (.078, .009), (.071, .008), (.066, .0105), (.050, .0175), (.030, .0225), (.012, .0245), (.001, .025)]; gash = [(.012, .050), (.022, .040), (.034, .018), (.047, .004), (.040, .008), (.026, .030)]; sh = [(carve(facing(SH, 64), [plate(gash, .06, -.02)]), BLU)]
    ring = lambda r, z, th, col: (tube([(math.cos(k / 72 * math.tau) * r, math.sin(k / 72 * math.tau) * r, z) for k in range(73)], [th] * 73, 8), col); sh += [ring(.0785, .0070, .0058, ST), ring(.0640, .0122, .0016, ST)] + [(ball((math.cos(a) * .0785, math.sin(a) * .0785, .0122), .0030, sub=2), AU) for a in np.arange(24) / 24 * math.tau]
    for k in range(8): a = k / 8 * math.tau + .2; L_ = .054 if k % 2 == 0 else .042; q = lambda r: float(np.interp(r, [0, .012, .03, .05, .066], [.025, .0245, .0225, .0175, .0105])); d0 = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d0.y, d0.x, 0)); pts = [(d0 * r + w * e * wd + Vector((0, 0, q(r) + h))) for r, wd in ((.012, .0062), (.024, .0078), (.038, .0050), (L_, .0002)) for e, h in ((-1, -.001), (0, .0042), (1, -.001))]; sh.append((([V(*p) for p in pts], [f for i in range(3) for f in ((i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3), (i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4))] + [(2, 1, 0), (9, 10, 11)] + [(i * 3, i * 3 + 3, i * 3 + 5, i * 3 + 2) for i in range(3)]), ST))
    sh += [(ball((0, 0, .0235), .0150, (1, 1, .62), 4), ST), (loop((0, 0, .0255), .0156, .0020), AU)]; a0, a1 = Vector((-.026, -.024, .014)), Vector((-.066, -.050, .098)); f = (a1 - a0).normalized(); u = f.cross(Vector((0, 1, 0))).normalized(); v = f.cross(u); sh.append((tube([a0, a1], [.0030, .0028], 8), wood)); sh.append((tube([a1 - f * .002, a1 + f * .004], [.0036, .0032], 8), K('bone', 0xeadfc0)))
    for i in range(3): n_ = u * math.cos(i * 2.094) + v * math.sin(i * 2.094); sh.append((grid_shell(lambda p, q, n_=n_: a1 - f * (.034 - .030 * p + .008 * q * (1 - p)) + n_ * (.0026 + .0125 * q * min(1, p / .35) ** .6) , 14, 6, .0009), K('feather', 0xc82018 if i else 0xf0e6d0)))
    t += turned(sh, -.16, .10, .15, (.006, -.108, .062), 1.0)
    for sd in (-1, 1):                                                                                               # captured swords
        o = smooth([(.0120, -.052, 1), (.0128, -.075, 1), (.0142, -.115, 1), (.0132, -.150, .9), (.0085, -.178, .7), (.0003, -.200, .1)]); w = [(edged(o, .0042), ST), (curl([(-.030, -.040, 0), (-.016, -.048, 0), (0, -.050, 0), (.016, -.048, 0), (.030, -.040, 0)], [.0052, .0050, .0066, .0050, .0052], 9), AU), (tube([(math.cos(a) * .0056, -.045 + a * .00068, math.sin(a) * .0056) for a in np.linspace(0, 50, 220)], [.0024] * 220, 5), LEA), (ball((0, -.004, 0), .0100, (1, .92, .8), 3), AU), (ball((0, -.004, .0078), .0042, (1, 1, .5), 2), K('gem', 0x2a62e0))]; t += turned(w, .05, 0, sd * .10, (sd * .160, .078, .016), .98); t += cord([(sd * .160, .118, -.012), (sd * .160, .122, .006), (sd * .160, .100, .016), (sd * .1615, .058, .017), (sd * .1660, .050, .010), (sd * .160, .060, -.004), (sd * .158, .090, -.014), (sd * .160, .118, -.012)], .0022, ROPE, 2, 5, 5)
    t += rocks([(0, -.204, -.004, .046), (-.050, -.208, .012, .034), (.054, -.207, .004, .036), (-.022, -.208, .040, .026), (.034, -.210, .044, .022), (-.088, -.212, .008, .018), (.092, -.212, .020, .016), (.0, -.206, -.044, .032)], K('mossy', 0x867a6c), 2, .26); t = [(([V(T(v).x, max(-.2165, T(v).y), T(v).z) for v in vs], fs), col) for (vs, fs), col in t]; relic('trophy', t, fit=(.50, .50), tex=1536)

def build(part): {'warhelm': warhelm, 'grip': grip, 'spear': spear, 'drum': drum, 'trophy': trophy}[part]()
