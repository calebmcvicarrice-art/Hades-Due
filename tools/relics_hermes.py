# Hermes' relics: winged sandals, messenger's satchel, caduceus, thief's glove, quick feet.
import kit
from kit import *
from shapes import *
from bones import tooth
from machine import cut_plate
from symbols import lump

LEA, DARK, TAN, THREAD = K('leather', 0xa4622c), K('leather', 0x4a2710), K('leather', 0xc98a48), K('rope', 0xf0dcae)
AU, AU2, WHITE = K('gold', 0xf0b23a), K('gold', 0xc88a20), K('feather', 0xfaf3e2)

def sewn(path, across, col, c, thick=.008, gap=.0105):
    """a strap with a row of stitches down both edges. c: a point inside, so the stitches sit on the outside"""
    q, _ = spline(path, [0] * len(path), 6); w, c = Vector(across), Vector(c); out = [(strap(path, across, thick), col)]
    for s in (-.36, .36):
        line = []
        for p in q[1:-1]: p = Vector(p); n = p - c; n = (n - w.normalized() * n.dot(w.normalized())).normalized(); line.append(p + w * s + n * thick * .58)
        out += stitches(line[::2], gap, gap * .62, .0011, THREAD)
    return out
def round_(c, rx, rz, h, th, col, a0=0.0, n=14, bow=0.0):
    """a strap closed round an upright axis, joined at angle a0 (0 is the front)"""
    return strap([(c[0] + math.sin(a0 + k / n * math.tau) * rx, c[1] + bow * math.cos(k / n * math.tau), c[2] + math.cos(a0 + k / n * math.tau) * rz) for k in range(n + 1)], (0, h, 0), th, 5), col
def boss(c, r, col, look=0.0, gem=None):
    p = [(facing([(.001, .010), (.45, .010), (.62, .006), (.74, .010), (.90, .008), (1.0, 0), (1.0, -.012), (.001, -.012)], 28), col)]; p = [(([V(T(v).x * r, T(v).y * r, T(v).z * r / .06) for v in vs], fs), c_) for (vs, fs), c_ in p]
    if gem: p.append((ball((0, 0, r * .16), r * .42, (1, 1, .6), 3), gem))
    return turned(p, 0, look, 0, c)

def sandal():
    half = [(-.168, .0), (-.160, .034), (-.128, .056), (-.075, .054), (-.015, .047), (.045, .058), (.100, .069), (.145, .062), (.176, .038), (.190, .004)]; q, _ = spline([(x, z, 0) for x, z in half], [0] * len(half), 5); hp = [(a[0], a[1]) for a in q]; out = hp + [(x, -z * .84) for x, z in hp[::-1][1:-1]]; grow_ = lambda k: [(x + (.010 - x) * (1 - k) * .55, z * k) for x, z in out]
    lay = lambda k, y0, y1, b: turned([(cut_plate([(x, -z) for x, z in grow_(k)][::-1], [], y0, y1, b), TAN)], -math.pi / 2)[0][0]; e = [(lay(1.0, -.112, -.098, .004), DARK), (lay(.975, -.098, -.088, .003), LEA), (lay(.93, -.089, -.080, .003), TAN)]
    e += stitches([(x, -.0795, -z * 1) for x, z in grow_(.86)] + [(grow_(.86)[0][0], -.0795, 0)], .0092, .0056, .0012, THREAD); bend = lambda x: .012 * math.exp(-((x + .02) / .06) ** 2) + .020 * clamp((x - .10) / .09) ** 2; e = [(([V(T(v).x, T(v).y + bend(T(v).x), T(v).z) for v in vs], fs), c) for (vs, fs), c in e]; top = -.082
    for x, hw, h, wide, lean in ((.118, .068, .050, .025, -.008), (.050, .058, .074, .026, -.012)):
        y0 = top + bend(x) - .004; e += sewn([(x, y0, hw), (x + lean * .3, y0 + h * .55, hw * .97), (x + lean * .8, y0 + h * .94, hw * .52), (x + lean, y0 + h * 1.04, -hw * .04), (x + lean * .8, y0 + h * .94, -hw * .50), (x + lean * .3, y0 + h * .55, -hw * .84), (x, y0, -hw * .82)], (wide, 0, 0), LEA, (x, top - .01, 0)); e += boss((x + lean, y0 + h * 1.04 + .003, 0), .0001, AU)
        e += [(ball((x + lean, y0 + h * 1.04 + .005, -hw * .04), .0095, (1, .55, 1), 3), AU)] + [(ball((x + s * wide * .10, y0 + h * .38, z), .0050, (1, 1, .6), 2), AU) for s, z in ((0, hw * .99), (0, -hw * .83))]
    e += sewn([(.150, top + bend(.15) - .004, .010), (.142, top + .040, .006), (.110, top + .062, .001), (.050, top + .084, -.002), (.0, top + .102, -.002), (-.036, top + .118, 0)], (0, 0, .015), DARK, (.03, top - .05, 0), .007)
    def heel(u, v): a = (u - .5) * 3.7; hgt = .046 + .040 * math.cos(a * .5) ** 2; r = 1 + .05 * math.sin(v * math.pi); return (-.100 - math.cos(a) * .062 * r + .010 * v, top - .006 + bend(-.12) + hgt * v, math.sin(a) * .0535 * r)
    e.append((grid_shell(lambda u, v: heel(1 - u, v), 36, 12, .0065), LEA)); e.append((tube([heel(k / 40, 1.0) for k in range(41)], [.0044] * 41, 8), AU)); e += stitches([Vector(heel(k / 30, .80)) * 1.0 + Vector((-math.cos((k / 30 - .5) * 3.7), 0, math.sin((k / 30 - .5) * 3.7))) * .0012 for k in range(31)], .0092, .0056, .0012, THREAD)
    for z in (1, -1): e += sewn([(-.022, top + bend(-.02) - .004, .0485 * (z if z > 0 else -.84)), (-.045, top + .050, .0495 * (z if z > 0 else -.84)), (-.078, top + .108, .047 * (z if z > 0 else -.86))], (.021, .006, 0), LEA, (-.05, top + .04, 0))
    c = (-.086, top + .128, 0); e += [round_(c, .0565, .0505, .034, .009, LEA, .9), round_((c[0], c[1] + .044, 0), .0500, .0450, .017, .008, DARK, .9)]; e += [(tube([(c[0] + math.sin(a) * rx, c[1] + y, math.cos(a) * rz) for a in np.linspace(0, math.tau, 49)], [r] * 49, 8), AU) for y, rx, rz, r in ((.0165, .0585, .0525, .0036), (-.0165, .0585, .0525, .0036))]
    e += turned(buckle((0, 0, 0), .030, .034, .0032, AU), 0, .75, 0, (c[0] + math.sin(.75) * .062, c[1], math.cos(.75) * .058)) + turned(buckle((0, 0, 0), .018, .021, .0026, AU), 0, .75, 0, (c[0] + math.sin(.75) * .055, c[1] + .044, math.cos(.75) * .051))
    e += cord([(-.036, top + .115, .012), (-.040, top + .142, -.012), (-.042, top + .150, .012), (-.044, top + .168, -.010)], .0028, K('rope', 0xd8b070)) + cord([(-.036, top + .115, -.012), (-.040, top + .142, .012), (-.042, top + .150, -.012), (-.044, top + .168, .010)], .0028, K('rope', 0xd8b070))
    rng = random.Random(3); e += wing((-.094, top + .118, .060), -1, .250, WHITE, (7, 8, 8), (1.30, .12), rng=rng) + turned(wing((-.090, top + .118, 0), -1, .215, WHITE, (6, 7, 6), (1.45, .30), rng=rng), 0, 0, 0, (0, .006, -.060)) + boss((-.090, top + .124, .062), .0165, AU, 0, K('gem', 0x2fb0c8)); relic('sandal', tipped(e, .36, -.42), tex=1536)

def bag():
    E, Pa, Sl = Clay.ell, Clay.path, Clay.slab; c = Clay((-.17, -.17, -.08), (.17, .08, .08), .0028); c.add(Sl((0, -.048, 0), (.122, .088, .040), .026)).add(Pa([(-.096, -.112, 0), (0, -.120, .002), (.096, -.112, 0)], [.040, .046, .040]), .03)
    for x, y, r, a in ((-.05, -.10, .05, .006), (.06, -.09, .05, .005), (0, -.02, .05, -.004)): c.push((x, y, .045), (r, r * .8, .03), a)
    for pts in ([(-.118, -.05, .030), (-.095, -.085, .044), (-.085, -.135, .040)], [(.118, -.06, .030), (.10, -.095, .044), (.082, -.14, .038)], [(-.03, -.150, .038), (-.02, -.125, .048), (.01, -.115, .049)]): c.line(pts, .005, -.0045)
    c.rough(.05, .002, 4); e = [(geo_of(thin(c.mesh(), 9000)), LEA)]
    for z in (.031, -.031): e.append((curl([c.snap((0, -.05, z), (math.cos(a), math.sin(a), 0), .3, .0004) for a in np.linspace(.35, -math.pi - .35, 34)], [.0050] * 34, 8, 1.0, 2), DARK))
    prof, _ = spline([(.030, -.047, 0), (.052, -.036, 0), (.060, .0, 0), (.050, .040, 0), (.018, .058, 0), (-.02, .0605, 0)], [0] * 6, 6); Lp = len(prof) - 1
    def flap(u, v):
        x = (u - .5) * .276; end = -.082 + .052 * abs(u * 2 - 1) ** 2.6; t = v * 1.5
        if t < 1: y, z, _ = prof[int(t * Lp)]; f = t * Lp - int(t * Lp); y2, z2, _ = prof[min(Lp, int(t * Lp) + 1)]; y, z = y + (y2 - y) * f, z + (z2 - z) * f
        else: k = (t - 1) / .5; y, z = -.02 + (end + .02) * k, .0605 + .004 * math.sin(k * 3) - .010 * k * abs(u * 2 - 1) ** 2
        return (x * (1 - .05 * v), y, z + .0035 * math.sin(u * 9 + 1) * v)
    e.append((grid_shell(lambda u, v: flap(1 - u, v), 44, 40, .008), TAN)); rim = [flap(0, v) for v in np.linspace(.42, 1, 14)] + [flap(u, 1) for u in np.linspace(0, 1, 40)[1:-1]] + [flap(1, v) for v in np.linspace(1, .42, 14)]; e.append((tube([Vector(p) + Vector((0, 0, -.003)) for p in rim], [.0042] * len(rim), 8), DARK))
    inner = [Vector(flap(.055, v)) for v in np.linspace(.45, .88, 12)] + [Vector(flap(.055 + .89 * k, .965 - .085 * abs(k * 2 - 1) ** 4)) for k in np.linspace(0, 1, 40)] + [Vector(flap(.945, v)) for v in np.linspace(.88, .45, 12)]; e += stitches([p + Vector((0, 0, .0012)) for p in inner], .0098, .0060, .0013, THREAD)
    e.append((strap([(-.128, -.045, 0), (-.134, .020, 0), (-.118, .110, 0), (-.062, .178, 0), (0, .198, 0), (.062, .178, 0), (.118, .110, 0), (.134, .020, 0), (.128, -.045, 0)], (0, 0, .034), .008, 8), DARK))
    for d in (-1, 1): e += turned(buckle((0, 0, 0), .044, .030, .0034, AU), 0, d * math.pi / 2, 0, (d * .139, .034, 0)); e.append((ball((d * .1335, -.030, 0), .0068, (.6, 1, 1), 2), AU))
    e += [(curl([(-.004, -.045, .066), (0, -.085, .069), (.002, -.112, .066)], [.013, .0125, .011], 9, .35), DARK)]; rng = random.Random(5)
    for d in (-1, 1): e += wing((d * .016, -.046, .068), d, .105, K('goldfeather', 0xf2b640), (6, 6, 5), (1.15, .0), rng=rng)
    e += boss((0, -.044, .072), .0235, AU, 0, K('gem', 0x1fa0c0))
    def roll(c, r, L_, rz, rx, col, band):                                                       # a rolled letter
        g = [(tube([(0, t * L_, 0) for t in np.linspace(-.5, .5, 9)], [r * (1 + .03 * math.sin(k * 2.1)) for k in range(9)], 12), col)]
        for s in (-1, 1): g.append((tube([(math.cos(a) * r * (1 - a / 26), s * L_ * .5, math.sin(a) * r * (1 - a / 26)) for a in np.linspace(0, 16, 60)], [r * .075] * 60, 5), mul(col, .8)))
        g += [(lathe([(r * .98, -.006), (r * 1.10, -.004), (r * 1.10, .004), (r * .98, .006)], 24), band)]; return turned(g, rx, 0, rz, c)
    e += roll((.072, .070, .004), .0165, .125, -.30, .10, K('paper', 0xecd9a8), K('velvet', 0xa81a1c)) + roll((.034, .066, -.010), .0135, .115, -.08, -.06, K('paper', 0xdcc48c), K('velvet', 0x1c4a8a)) + [(ball((.083, .073, .021), .0095, (1, 1, .45), 3), K('wax', 0xb81414))]
    e += [(grid_shell(lambda u, v: (-.095 + u * .075 + v * .012, .012 + v * .085 + .008 * u, .006 + .006 * math.sin(u * 3)), 12, 12, .0022), K('paper', 0xf2e4bc)), (ball((-.050, .080, .013), .0088, (1, 1, .4), 3), K('wax', 0xb81414))]; relic('bag', turned(e, .10, -.22, 0, (0, .012, 0)))

def cad():
    e = [(lathe([(.001, -.236), (.012, -.234), (.020, -.224), (.022, -.212), (.016, -.200), (.011, -.194), (.013, -.188), (.0125, -.184), (.0105, -.178), (.0100, -.05), (.0095, .08), (.0098, .170), (.014, .174), (.015, .180), (.0105, .186), (.013, .192), (.019, .198), (.014, .204), (.001, .206)], 24), AU2)]
    e += [(tube([(math.cos(a) * .0112, -.176 + a * .00135, math.sin(a) * .0112) for a in np.linspace(0, 52, 260)], [.0021] * 260, 5), K('leather', 0x5a2c14)), (ball((0, .232, 0), .0290, sub=4), AU), (loop((0, .232, 0), .0305, .0034, (0, 1, .12), 40), AU2), (ball((0, .232, .0245), .0120, (1, 1, .7), 3), K('gem', 0x2ab8d8)), (loop((0, .232, .0245), .0128, .0024, (0, 0, 1), 28), AU2), (cone((0, .256, 0), (0, .284, 0), .0060, 8), AU)]
    rng = random.Random(4)
    for d in (-1, 1): e += wing((d * .010, .166, -.004), d, .245, WHITE, (8, 8, 8), (1.12, -.05), rng=rng); e += turned([(facing([(.001, .012), (.010, .011), (.014, .006), (.016, 0), (.001, 0)], 16), AU)], 0, 0, 0, (d * .016, .172, .012))
    for d, col, eye in ((-1, K('scales_leopard', 0xe6d6a8), (1.0, .42, .10)), (1, K('scales_olive', 0x86943a), (1.0, .78, .14))):          # two snakes that live in Greece: a leopard snake and an olive one
        n = 44; path, rad = [], []
        for t in range(n + 1):
            u = t / n; th = u * 2.5 * math.pi; r = .064 - .020 * u; path.append((d * math.sin(th) * r, -.180 + u * .275, d * math.cos(th) * (.036 - .006 * u))); rad.append(.0028 + .0135 * min(1, u * 2.6) - .0025 * max(0, u - .7))
        neck = [(d * .0555, .112, .010), (d * .0635, .134, .020), (d * .0600, .153, .031), (d * .0500, .160, .041)]; path = path[:-1] + neck; rad = rad[:-1] + [.0145, .0136, .0126, .0116]; e.append(coil(path, rad, col, 2, 16)); e += viper(neck[-1], (-d * .24, -.05, .97), (0, 1, .1), .066, col, eye)
    relic('cad', e, tex=2048)

# thief's glove: the hand from hand.py, open and relaxed, posed by its bones into a pinch, then sewn. A stolen tooth sits between thumb and index
def dashes(pts, gap, L_, r, col):
    """stitches out of very few triangles"""
    P = [Vector(p) for p in pts]; s = [0]
    for a, b in zip(P, P[1:]): s.append(s[-1] + (b - a).length)
    at = lambda x: Vector([np.interp(x, s, [p[i] for p in P]) for i in range(3)]); return [(tube([at((i + .5) * gap + L_ * k) for k in (-.5, -.3, .3, .5)], [r * .55, r, r, r * .55], 5), col) for i in range(max(1, int(s[-1] / gap)))]
def thief(vox=.060):
    import hand as hd
    from mathutils import geometry, kdtree
    U, tilt, fall = .0242, math.radians(9), math.radians(62); ct, st = math.cos(tilt), math.sin(tilt); turn = np.array([[ct, -st, 0], [st, ct, 0], [0, 0, 1]]); LE, SIDE, THR = K('leather', 0x742818), K('leather', 0x2e1410), K('rope', 0xe8c87a)
    c, H = hd.rest(vox); me = c.mesh(); A, k, t, miss = hd.solve(H, hd.PINCH, hd.START); hd.aim_arm(A, (-math.cos(fall - tilt), -math.sin(fall - tilt), 0)); R0 = verts_np(me); fs = [tuple(p.vertices) for p in me.polygons]; tree = BVHTree.FromPolygons([Vector(p) for p in R0.tolist()], fs); ob, ar = hd.rig(me, H, A); pm = hd.posed(ob); D = hd.creases(R0, normals_np(pm), verts_np(pm), H, A)
    x, y, z = R0.T                                                                                                      # three raised points on the back of the hand
    ROWS = [((-1.75, 3.6), (-1.72, 8.0)), ((-.10, 3.6), (.32, 8.1)), ((1.50, 3.5), (2.18, 7.4))]; N = normals_np(pm)
    for a, b in ROWS: a, b = np.array(a), np.array(b); d = b - a; q = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1); D += N * ((z < -.4) * .085 * np.sin(np.pi * np.clip(q, .03, .97)) ** .4 * np.exp(-((x - a[0] - q * d[0]) ** 2 + (y - a[1] - q * d[1]) ** 2) / .0225))[:, None]
    W3 = lambda P: (np.asarray(P, float) * k + t) @ turn.T * U; D = W3(D); w3 = lambda p: Vector(W3(np.array([tuple(p)]))[0].tolist())
    for o in (ob, ar): bpy.data.objects.remove(o)
    D3 = [Vector(p) for p in D.tolist()]; pm.vertices.foreach_set('co', np.stack([D[:, 0], -D[:, 2], D[:, 1]], 1).astype(np.float32).ravel()); pm.update(); e = [(geo_of(thin(pm.copy(), 46000)), LE)]; skin = BVHTree.FromPolygons(D3, fs)
    def on(p, off=0.0):
        """a point near the open hand, carried along to where that bit of skin is now"""
        q, n, f, _ = tree.find_nearest(Vector(p)); v = fs[f]; a, b, c_ = v[0], v[1], v[2]
        if len(v) == 4 and (q - Vector(R0[v[3]].tolist())).length < (q - Vector(R0[v[1]].tolist())).length: b, c_ = v[2], v[3]
        w = geometry.barycentric_transform(q, *(Vector(R0[i].tolist()) for i in (a, b, c_)), D3[a], D3[b], D3[c_]); m = (D3[b] - D3[a]).cross(D3[c_] - D3[a]).normalized(); return w + m * off * U * (1 if m.dot(Vector(N[a].tolist()).to_3d()) > -2 else -1), n
    def seam(path, welt=True, gap=.30):
        q = [Vector(p) for p in spline([tuple(p) for p in path], [0] * len(path), 6)[0]]; keep = [q[0]]
        for p in q[1:]:
            if (p - keep[-1]).length > .12: keep.append(p)
        q = [tree.find_nearest(p)[0] for p in keep]
        if welt: e.append((tube([on(p, .012)[0] for p in q], [.052 * U] * len(q), 6), SIDE))
        for s in (-1, 1):
            row = []
            for i, p in enumerate(q): d = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); row.append(on(p + d.cross(on(p)[1]).normalized() * s * .165, .018)[0])
            e.extend(dashes(row, gap * U, .18 * U, .033 * U, THR))
    side = lambda n, s, a, b, m=9: [H[n].at(v, s, -.06) for v in np.linspace(a, b, m)]; tip = lambda n: [H[n].at(H[n].L - H[n].cap * q, s * w, -.06) for s, q, w in ()]; path = [(-3.55, 5.9, -.2), (-3.72, 7.4, -.2)]
    def round_tip(n, s, a, b):
        L = H[n]; up = side(n, s, a, L.L - L.cap, 9); arc = [L.at(L.L - L.cap * (1 - math.sin(q)), s, -.06) for q in (.45, .85, 1.2)]; back = [L.at(L.L - L.cap * (1 - math.sin(q)), -s, -.06) for q in (1.2, .85, .45)]; return up + arc + [L.o + L.d * L.L] + back + side(n, -s, L.L - L.cap, b, 9)
    s0 = 1 if (H['index'].at(1, 1) - H['index'].at(1, -1)).x < 0 else -1
    for i, n in enumerate(hd.ORDER):
        P1 = H[n].j[1]; path += round_tip(n, s0, P1 * (.15 if i == 0 else .56), P1 * (.56 if i < 3 else .1))
        if i < 3: m = hd.ORDER[i + 1]; a, b = H[n].at(P1 * .56, -s0, -.06), H[m].at(H[m].j[1] * .56, s0, -.06); path.append((a + b) / 2 + Vector((0, -.45, 0)))
    seam(path + [(4.10, 6.4, -.1), (4.02, 5.0, -.05), (3.75, 3.2, 0), (3.25, 1.4, 0), (2.60, .0, -.1), (2.35, -1.4, -.15)]); A1 = H['thumb'].j[1]; seam(round_tip('thumb', 1, A1 * .80, A1 * .80)); seam([H['thumb'].at(A1 * (.80 + .05 * math.cos(q)), math.sin(q), math.cos(q)) for q in np.linspace(0, math.tau, 17)])
    for a, b in ROWS:
        for s in (-1, 1): e.extend(dashes([on((a[0] + (b[0] - a[0]) * q + s * .17, a[1] + (b[1] - a[1]) * q, -2.2), .018)[0] for q in np.linspace(.04, .96, 24)], .30 * U, .18 * U, .033 * U, THR))
    # the cuff: stiff leather flaring down to a level gold rim, so the glove can stand
    dn = Vector((-math.cos(fall), -math.sin(fall), 0)) * U; wrist = w3((0, 0, 0)) if False else Vector((np.asarray(t, float) @ turn.T * U).tolist()); top_, foot = wrist + dn * 1.35, wrist + dn * 3.5 + Vector((-.8 * U, -2.6 * U, 0)); ax0 = -dn.normalized(); q_ = lambda v: top_.lerp(foot, v) + Vector((-math.sin(v * math.pi) * .22 * U, 0, 0)); rw = lambda v: (2.52 + 1.45 * v ** 1.7) * U
    def ring(v, a, o=0.0, up=0.0): m = clamp(v); y = ax0.lerp(Vector((0, 1, 0)), m ** .8).normalized(); x = Vector((y.y, -y.x, 0)); r = rw(m) + o * U; return q_(m) + y * (up * U) + x * (math.sin(a) * r) + Vector((0, 0, 1)) * (math.cos(a) * r * (.93 + .03 * m))
    prof = [(0, -.30), (0, 0)] + [(q / 24, 0) for q in range(1, 25)] + [(1, -.30), (.75, -.34), (.45, -.34)]; CU = K('leather', 0x35140e); e.append((loft(lambda v, a: ring(prof[round(v * 28)][0], a, prof[round(v * 28)][1]), 28, 96), CU)); C_ = np.linspace(0, math.tau, 81); band = lambda v, o, th, col, up=0.0: e.append((tube([ring(v, a, o, up) for a in C_], [th * U] * 81, 9), col))
    band(1, -.10, .27, AU); band(0, .0, .17, AU); band(.80, .04, .075, AU2); band(.42, .04, .075, AU2)
    for v in (.87, .35): e += dashes([ring(v, a, .05) for a in np.linspace(0, math.tau, 121)], .34 * U, .20 * U, .042 * U, THR)
    e.append((strap([ring(.19, a, .14) for a in np.linspace(0, math.tau, 33)], tuple(ax0 * .84 * U), .19 * U, 3), LE)); e += [(ball(ring(.19, a, .26), .115 * U, sub=2), AU) for a in np.linspace(.7, math.tau - .7, 13)]
    lean = math.atan2(ax0.x, ax0.y); m = ring(.19, 0, .30); e += turned(buckle((0, 0, 0), 1.15 * U, 1.22 * U, .115 * U, AU), 0, 0, -lean * .9, m); rng = random.Random(9); m = ring(.63, 0, .16); wg = []
    for d in (-1, 1): wg += wing((d * .30 * U, 0, 0), d, 2.25 * U, K('goldfeather', 0xf2b640), (6, 6, 5), (1.10, .05), rng=rng)
    e += turned(wg, .20, 0, -lean * .4, m) + turned(boss((0, 0, 0), .52 * U, AU, 0, K('gem', 0x2fb0c8)), .20, 0, -lean * .4, m + Vector((0, .02 * U, .10 * U)))
    # the stolen tooth, held between the pads and exactly as wide as the gap
    pad = lambda n, f: on(H[n].at(H[n].j[2] + (H[n].L - H[n].j[2]) * f, 0, 1))[0]; a, b = pad('thumb', .66), pad('index', .70); u = b - a; mid = (a + b) / 2; hit = [skin.ray_cast(mid, d)[3] for d in (-u.normalized(), u.normalized())]; tt = tooth(0, 900); Q = np.array([T(v)[:] for (vs, f_), _ in tt for v in vs]); lo, hi = Q.min(0), Q.max(0); g = sum(h or 0 for h in hit); mid += u.normalized() * ((hit[1] or 0) - (hit[0] or 0)) / 2; print('SAY gap %.2f cm' % (g / U), [round(v / U, 2) for v in a], [round(v / U, 2) for v in b])
    s_ = (g + .16 * U) / (hi[0] - lo[0]); X = u.normalized(); Y = (Vector((0, 1, 0)) - X * X.y).normalized(); B_ = Matrix((X, Y, X.cross(Y))).transposed(); cc = Vector(((lo[0] + hi[0]) / 2, hi[1] - (hi[1] - lo[1]) * .27, (lo[2] + hi[2]) / 2)); e += [(([V(*(B_ @ ((T(v) - cc) * s_) + mid)) for v in vs], f_), col) for (vs, f_), col in tt]
    # wear: dark in the folds, paler where it rubs
    kd = kdtree.KDTree(len(D3)); [kd.insert(p, i) for i, p in enumerate(D3)]; kd.balance(); worn = np.ones(len(R0), np.float32); flat = D - W3(verts_np(pm)) * 0; vn = normals_np(pm); worn_y = {n: H[n].local(x, y, z) for n in H}
    for n, (t_, u_, v_) in worn_y.items():
        r = np.hypot(u_, v_) < 1.35; worn += r * .16 * np.exp(-((t_ - H[n].L + .3) / .6) ** 2)
        for j in H[n].j[1:]: worn += r * (np.where(v_ < 0, .16, -.20) * np.exp(-((t_ - j) / .42) ** 2))
    worn = np.clip(worn, .62, 1.30); relic('thief', e, lambda p, col: mul(col, float(worn[kd.find(p)[1]])) if tuple(col) == tuple(LE) and kd.find(p)[2] < .004 else col, tex=2048, fs=1.5)

def feet():
    e, rng = [], random.Random(6)
    for d in (-1, 1):
        cx, cy = d * .088, -.055 - d * .018; r = .064; tilt = .30; g = [round_((0, 0, 0), r, r * .92, .064, .012, LEA, .38 * d, 18)]
        for y in (-.0315, .0315): g.append((tube([(math.sin(a) * (r + .003), y, math.cos(a) * (r + .003) * .92) for a in np.linspace(0, math.tau, 65)], [.0058] * 65, 8), AU))
        for y in (-.021, .021): g += stitches([(math.sin(a) * (r + .0078), y, math.cos(a) * (r + .0078) * .92) for a in np.linspace(.75, math.tau - .75, 60)], .0112, .0068, .0015, THREAD)
        for a in (1.25, 1.75, 2.25, -1.25, -1.75, -2.25): g.append((ball((math.sin(a) * (r + .008), 0, math.cos(a) * (r + .008) * .92), .0068, (1, 1, 1), 3), AU))
        g += buckle((0, 0, r * .92 + .013), .050, .054, .0060, AU); on = lambda a, o, y=0.0: Vector((math.sin(a) * (r + o), y, math.cos(a) * (r + o) * .92)); A = np.linspace(.30, -1.25, 13); g.append((strap([on(a * d, .0145 if a < .12 else .0085) for a in A], [(0, .036 if k < 11 else (.028, .006)[k - 11], 0) for k in range(13)], .008, 3), LEA)); g += [(ball(on(a * d, .0190), .0032, (1, 1, 1), 2), DARK) for a in (-.50, -.98)]
        t = Vector((math.cos(-.74 * d), 0, -math.sin(-.74 * d) * .92)).normalized() * .015; g.append((strap([on(-.74 * d, -.006, -.0375), on(-.74 * d, .012, -.0385), on(-.74 * d, .0215, -.024), on(-.74 * d, .0235, 0), on(-.74 * d, .0215, .024), on(-.74 * d, .012, .0385), on(-.74 * d, -.006, .0375)], tuple(t), .006, 5), DARK))
        g += wing((d * (r - .006), .004, .010), d, .205, WHITE, (7, 8, 8), (1.12, -.10), rng=rng) + turned(boss((0, 0, 0), .0190, AU, 0, K('gem', 0x2fb0c8)), 0, d * .75, 0, (d * (r + .000), .006, .038)); e += turned(g, tilt, 0, -d * .10, (cx, cy, 0))
    relic('feet', [(([v * .80 for v in vs], fs), c) for (vs, fs), c in e])

def build(part): {'sandal': sandal, 'bag': bag, 'cad': cad, 'thief': thief, 'feet': feet}[part]()
