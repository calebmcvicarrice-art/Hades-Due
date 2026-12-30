# The slot machine: black marble temple, spines for columns, a gorgon on top, hungry jaws at the bottom.
# Everything is in machine space (front towards +z, floor at y 0). The paw, lever and coin are placed by game.js.
import kit
from kit import *
from kit import _metal
from bones import *
from room import rock, slab_at, bone_at, wall_stone

GOLD, OLD, BRZ, IRONC, BLACK_M, BONE_C = K('gold', 0xd49a34), K('oldgold', 0xb98430), K('bronze', 0x8c6230), K('blackiron', 0x4a4340), K('blackmarble', 0x1d1a20), K('bone', 0xcdb98e)

@kind('blackmarble', round=.004)
def _(g):
    P = g.P; w = g.addv(P, g.scale(g.noise3(P, 2.4, 4), .42)); n1 = g.noise(P, 4, 5); n2 = g.noise(P, 55, 5, .6)
    v1 = g.ramp(g.abs(g.noise(w, 2.3, 6, .62) - .5), .011, .001) * g.ramp(g.noise(P, 2.1, 2), .40, .54); v2 = g.ramp(g.abs(g.noise(g.addv(w, (5.1, 2.2, 7.7)), 5.0, 6, .62) - .5), .016, .001) * g.ramp(n1, .47, .62)
    cl = g.ramp(g.noise(w, 2.6, 7, .62), .42, .78); s = g.scratches(P, .8)
    c = g.mix(cl * .7, g.scale(g.tint, .55), g.scale(g.tint, 2.3)); c = g.mix(v2 * .55, c, g.lin(0x857c78)); c = g.mix(v1 * .95, c, g.lin(0xc08a34)); c = g.mix(g.cav * .75, c, g.lin(0x120d09)); c = g.mix(g.edge * .55, c, g.scale(g.tint, 5.5)); dust = g.ramp(n2 + (n1 - .5) * .8, .56, .8); c = g.mix(dust * .16, c, g.lin(0x6a5a48))
    return c, .15 + n2 * .16 + g.cav * .45 + s * .18 + dust * .22, v1 * .85, (g.noise(P, 11, 3) - .5) * .0022 + (n2 - .5) * .0003 - s * .0003 - v2 * .0003
@kind('bronzescale', round=.002)
def _(g):
    c, r, M, h = _metal(g, .30, 0x120a04, 1.0, patina=.6, wear=1.8); x, y, z = g.sep(g.G); a = g.m('ARCTAN2', y, z); d = g.vor(g.comb(x * 88, a * 2.55, 0.0), 1.0, 'DISTANCE_TO_EDGE', .16); k = g.ramp(d, .02, .24)
    return g.mix((1 - k) * .8, c, g.lin(0x100904)), r + (1 - k) * .25, M, h + k * .0026

# ---------------- hard surface helpers ----------------
def rrect(x0, y0, x1, y1, r, n=8):
    """rounded rectangle, anticlockwise"""
    out = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)): out += [(cx + math.cos(math.radians(a0 + 90 * k / n)) * r, cy + math.sin(math.radians(a0 + 90 * k / n)) * r) for k in range(n + 1)]
    return out
def dense(path, step, closed=True):
    out = []
    for a, b in zip(path, path[1:] + path[:1] if closed else path[1:]):
        n = max(1, int(math.dist(a, b) / step)); out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out if closed else out + [path[-1]]
def cut_plate(outline, holes, z0, z1, bev=.012, res=3):
    """flat slab with bevelled edges and holes"""
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = (z1 - z0) / 2 - bev; cu.bevel_depth = bev; cu.bevel_resolution = res; cu.offset = -bev
    for poly in [outline] + holes:
        sp = cu.splines.new('POLY'); sp.points.add(len(poly) - 1); sp.use_cyclic_u = True
        for p, (x, y) in zip(sp.points, poly): p.co = (x, y, 0, 1)
    ob = bpy.data.objects.new('c', cu); scene.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); zc = (z0 + z1) / 2
    g = [V(v.co.x, v.co.y, v.co.z + zc) for v in me.vertices], [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(ob); return g
def moulding(path, prof, closed=True):
    """push a profile of (outward, z) points along a path of (x, y) points"""
    m, n = len(path), len(prof); vs = []; P = [Vector(p) for p in path]
    for i in range(m + (1 if closed else 0)):
        a, b, c = P[(i - 1) % m], P[i % m], P[(i + 1) % m]
        if not closed: a, c = P[max(i - 1, 0)], P[min(i + 1, m - 1)]
        t1, t2 = (b - a), (c - b); t1 = t1.normalized() if t1.length > 1e-7 else t2.normalized(); t2 = t2.normalized() if t2.length > 1e-7 else t1; n1, n2 = Vector((t1.y, -t1.x)), Vector((t2.y, -t2.x)); q = (n1 + n2) / max(.35, 1 + n1.dot(n2)); vs += [V(b.x + q.x * u, b.y + q.y * u, z) for u, z in prof]
    r = len(vs) // n; fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(r - 1) for k in range(n)]
    if not closed: fs += [tuple(range(n))[::-1], tuple(range((r - 1) * n, r * n))]
    return vs, fs
def beads(path, gap, r, z, col, closed=True, sub=1):
    """a string of pearls along a path"""
    L_ = sum(math.dist(a, b) for a, b in zip(path, path[1:] + path[:1] if closed else path[1:])); n = max(2, round(L_ / gap)); pts = dense(path, .004, closed); s = [0]
    for a, b in zip(pts, pts[1:]): s.append(s[-1] + math.dist(a, b))
    q = [np.interp((k + .5) * s[-1] / n, s, [p[i] for p in pts]) for k in range(n) for i in (0, 1)]; return [(ball((q[2 * k], q[2 * k + 1], z), r, sub=sub), col) for k in range(n)]
def ribbon(path, w):
    """outline of a bent strip of even width, anticlockwise"""
    P = [Vector(p) for p in path]; a, b = [], []
    for i, q in enumerate(P):
        t1 = (q - P[i - 1]).normalized() if i else (P[1] - q).normalized(); t2 = (P[i + 1] - q).normalized() if i < len(P) - 1 else t1; n1, n2 = Vector((-t1.y, t1.x)), Vector((-t2.y, t2.x)); m = (n1 + n2) / max(.35, 1 + n1.dot(n2)) * w / 2; a.append(tuple(q + m)); b.append(tuple(q - m))
    o = b + a[::-1]; return o if sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(o, o[1:] + o[:1])) > 0 else o[::-1]
def keys(x0, x1, y, h, z, d, n, col):
    """raised Greek key band"""
    w = (x1 - x0) / n; t = h * .17; e = min(d * .3, t * .16); out = [(cut_plate([(x0, y), (x1, y), (x1, y + t), (x0, y + t)], [], z, z + d * .92, e, 1), col)]
    for i in range(n): x = x0 + i * w; r = x + .80 * w - t / 2; l = x + .34 * w + t / 2; out.append((cut_plate(ribbon([(x + t / 2, y + t * .4), (x + t / 2, y + h - t / 2), (r, y + h - t / 2), (r, y + .30 * h + t / 2), (l, y + .30 * h + t / 2), (l, y + .68 * h)], t), [], z, z + d, e, 1), col))
    return out
def leafy(c, k, col, n=5, spread=1.9, rz=0.0):
    """palmette: a fan of petals standing at c"""
    out = []
    for i in range(n):
        a = (i / (n - 1) - .5) * spread; L_ = (1.0 - .34 * abs(a)) * k; s, co = math.sin(a), math.cos(a); out.append((curl([(0, 0, 0), (s * L_ * .55, co * L_ * .55, k * .06), (s * L_ * 1.02, co * L_ * .96, k * .02), (s * L_ * 1.14, co * L_ * .84, k * .10)], [.045 * k, .105 * k, .072 * k, .03 * k], 7, .5, 5), col))
    out.append((ball((0, 0, k * .05), k * .15, (1, .8, .8), 2), col)); return place(out, rz, c)
def scroll(c, r, turns, th, col, d=1, a0=0.0):
    """flat spiral"""
    n = int(turns * 26); pts, rad = [], []
    for i in range(n + 1): t = i / n; q = r * (1 - t) ** 1.15 + r * .10; a = a0 + t * turns * math.tau; pts.append((c[0] + d * math.cos(a) * q, c[1] + math.sin(a) * q, c[2] + .012 * t)); rad.append(th * (1 - .55 * t))
    return [(tube(pts, rad, 8), col), (ball((c[0] + d * r * .06, c[1], c[2] + .012), th * 1.3, sub=2), col)]
def moved(me, off):
    o = V(*off)
    for v in me.vertices: v.co += o
    me.update(); return me

# ---------------- body ----------------
W_, SPX, LIGHT_X = 1.30, 1.175, 1.018            # half width, where the spines stand, where the lights sit
WIN = (-.9, .65, .9, 2.07)
def body():
    p = []; hole = rrect(-.94, .61, .94, 2.11 - .012, .10)
    p.append((cut_plate([(-W_, .56), (W_, .56), (W_, 2.10), (-W_, 2.10)], [hole[::-1]], .02, .40, .016), BLACK_M))
    p.append((slab_at((0, .35, .06), (2.34, .44, .40), n=9, rnd=.012, rough=.0, chips=0), BLACK_M))
    for d in (-1, 1):                                                                           # the sides of the cabinet behind the reels, strapped with riveted iron
        p.append((box((d * 1.21, 1.19, -.24), (.05, 2.06, .40)), BLACK_M))
        x0, x1 = (.035, .445) if d > 0 else (-.445, -.035)
        for y in (.24, .86, 1.50, 2.12): p += turned([(cut_plate(rrect(x0, y - .034, x1, y + .034, .008, 3), [], 0, .016, .004, 2), IRONC)], 0, d * math.pi / 2, 0, (d * 1.233, 0, 0)); p += [(ball((d * 1.250, y, z), .0125, (.6, 1, 1), 2), OLD) for z in (-.40, -.24, -.08)]
    # entablature and the block that carries the sign
    p += [(box((0, 2.112, .22), (2.68, .046, .46)), BLACK_M), (box((0, 2.175, .21), (2.62, .09, .44)), BLACK_M), (box((0, 2.244, .24), (2.80, .042, .54)), BLACK_M), (cut_plate(rrect(-.66, 2.262, .66, 2.60, .012), [], .04, .40, .014), BLACK_M), (box((0, 2.612, .23), (1.42, .03, .42)), BLACK_M)]
    # stepped plinth in rough stone
    st = K('stone', 0x5c544c)
    for i, (x, w) in enumerate(((-1.50, 1.48), (0, 1.50), (1.50, 1.48))): p.append((slab_at((x, .036, .16), (w, .078, 1.42), seed=60 + i, n=13, rnd=.012, rough=.006, chips=5, deep=.05), wall_stone(i)))
    for i, (x, w) in enumerate(((-1.18, 1.14), (.03, 1.26), (1.23, 1.12))): p.append((slab_at((x, .106, .13), (w, .078, 1.20), seed=70 + i, n=13, rnd=.012, rough=.006, chips=5, deep=.05), st if i % 2 else wall_stone(i + 1)))
    make('machine_body', p, tex=3072, fs=1.0)

def pointer(d):
    """a drop cut ruby in a gold setting, its point towards the reels"""
    cx, cy, z = d * .926, 1.36, .4545; p = []; rng = random.Random(3 + d)
    def drop(k, out=0.0, n=16, turn=0.0):
        q = []
        for i in range(n):
            a = (i + turn) / n * math.tau; q.append(Vector((math.cos(a) * .043 * k, math.sin(a) * .043 * k * abs(math.sin(a / 2)) ** 1.05)))
        if out: q = [v + (Vector((v.x + .010, v.y * 1.2)).normalized() * out) for v in q]
        q = [(cx - d * v.x, cy + v.y) for v in q]; return q if d < 0 else q[::-1]
    # every facet its own shade, as if lit from inside
    n = 16; G_, M_, T_ = drop(1.0), drop(.78, turn=.5 if d < 0 else -.5), drop(.52); up = Vector((-.35, .62, .70)).normalized()
    def cut(*pts, shade=None):
        a, b, c = (Vector(q) for q in pts[:3]); N = (b - a).cross(c - a); N = N.normalized() if N.length > 1e-12 else Vector((0, 0, 1)); N = N if N.z > 0 else -N; b_ = clamp(shade if shade is not None else .16 + .66 * max(0, N.dot(up)) ** 4 + rng.uniform(-.10, .20), .07, 1.0); w = clamp(b_ - .72) * 1.1
        p.append((([V(*q) for q in pts], [tuple(range(len(pts)))]), Tint((min(1, b_ * 1.15), .045 + w * .55, .035 + w * .45), 'glow')))
    at = lambda q, i, h: (*q[i % n], z + h)
    for i in range(n): cut(at(G_, i, 0), at(G_, i + 1, 0), at(M_, i, .0105)); cut(at(G_, i + 1, 0), at(M_, i + 1, .0105), at(M_, i, .0105)); cut(at(M_, i, .0105), at(M_, i + 1, .0105), at(T_, i + 1, .0165)); cut(at(M_, i, .0105), at(T_, i + 1, .0165), at(T_, i, .0165))
    hub = (cx + d * .006, cy + .003, z + .0165)
    for i in range(n): cut(at(T_, i, .0165), at(T_, i + 1, .0165), hub, shade=(.62, .24, .44, .15)[i % 4] + .16 * math.sin(i * 1.3 + 1))
    fine = dense(drop(1.0, n=40), .003); p.append((moulding(fine, [(-.0035, z - .016), (-.0035, z + .0035), (.0005, z + .0068), (.0050, z + .0042), (.0078, z - .003), (.0078, z - .016)]), GOLD))
    p.append((cut_plate(drop(1.0, .017, 40), [], z - .022, z - .0085, .0035, 2), OLD)); p += beads(drop(1.0, .0125, 40), .0098, .0034, z - .006, GOLD, sub=2)
    p.append((cone((cx - d * .046, cy, z - .006), (cx - d * .070, cy, z - .010), .0062, 10), GOLD))
    for e in (-1, 1): p += scroll((cx + d * .030, cy + e * .0465, z - .010), .0165, 1.6, .0048, GOLD, d, e * 1.9)
    return p
def trim():
    p = []; win = dense(rrect(*WIN, .09), .05)
    p.append((moulding(win, [(.0, .20), (.0, .405), (.006, .428), (.020, .436), (.030, .428), (.034, .416), (.054, .416), (.058, .432), (.070, .447), (.084, .440), (.090, .420), (.090, .37)]), GOLD)); p += beads(rrect(-.944, .606, .944, 2.114, .13), .0285, .0098, .420, OLD)
    for c in range(6):
        x = (c - 2.5) * .35; p.append((box((x, 1.36, .20), (.020, 1.44, .20)), BRZ)); p.append((tube([(x, y, .305) for y in np.linspace(.645, 2.075, 12)], [.0125] * 12, 7), GOLD)); p += [(ball((x, y, .312), .017, (1, .8, 1), 2), GOLD) for y in (.86, 1.36, 1.86)]
    # rubies pointing at the pay rows, either side of the reels
    for d in (-1, 1): p += pointer(d)
    # settings for the lights
    for d in (-1, 1):
        for i in range(7):
            y = .745 + i * .205; r = [(d * LIGHT_X + math.cos(a / 24 * math.tau) * .036, y + math.sin(a / 24 * math.tau) * .036) for a in range(24)]; p.append((moulding(r, [(-.006, .392), (-.006, .412), (.002, .420), (.010, .414), (.014, .400), (.014, .392)]), GOLD))
            if i < 6: p.append((ball((d * LIGHT_X, y + .1025, .402), .013, (1, 1, .7), 2), OLD))
    # bases and capitals for the spines
    for d in (-1, 1):
        x = d * SPX; p.append((lathe([(.10, .585), (.128, .592), (.134, .612), (.118, .630), (.092, .638), (.088, .652), (.104, .660), (.108, .676), (.090, .690), (.05, .694)], 26, c=(x, 0, .445)), GOLD)); p.append((lathe([(.05, 2.008), (.082, 2.012), (.088, 2.026), (.074, 2.038), (.080, 2.05), (.105, 2.066), (.105, 2.076), (.06, 2.08)], 26, c=(x, 0, .445)), GOLD)); p.append((box((x, 2.083, .44), (.27, .018, .23)), GOLD))
        for e in (-1, 1): p += scroll((x + e * .098, 2.048, .535), .036, 1.7, .0095, GOLD, e, 1.57)
    # the base the lion is set into: mouldings round its foot and top, reeded corner posts, framed panels with palmettes
    ring_ = lambda prof: turned([(moulding(dense(rrect(-1.17, -.26, 1.17, .14, .012, 3), .12), prof), OLD)], -math.pi / 2); p += ring_([(-.012, .130), (.030, .130), (.035, .139), (.035, .156), (.027, .168), (.018, .174), (.018, .183), (.009, .192), (-.012, .192)]) + ring_([(-.012, .506), (.009, .506), (.018, .515), (.018, .523), (.028, .534), (.036, .546), (.036, .558), (-.012, .558)])
    fr = lambda x0, x1, y0, y1, z: (moulding(rrect(x0, y0, x1, y1, .012, 4), [(-.012, z - .006), (-.012, z + .005), (-.004, z + .011), (.004, z + .006), (.011, z + .010), (.016, z + .002), (.016, z - .006)]), GOLD)
    for d in (-1, 1):
        for x in (1.077, 1.110, 1.143): p.append((tube([(d * x, y, .262) for y in np.linspace(.196, .504, 9)], [.0155] * 9, 12), BRZ)); p += [(ball((d * x, y, .264), .0185, (1, .55, 1), 2), GOLD) for y in (.206, .494)]
        p.append(fr(*sorted((d * .66, d * 1.045)), .222, .478, .262)); p += turned([fr(-.225 if d > 0 else -.105, .105 if d > 0 else .225, .222, .478, 1.172)] + leafy((-.06 * d, .290, 1.176), .135, GOLD, 5, 1.9), 0, d * math.pi / 2)
    # friezes: meander, dentils, fillets, eggs
    p += keys(-1.29, 1.29, 2.137, .076, .428, .009, 26, GOLD); p += [(box((0, y, z), (w, .010, .012)), GOLD) for y, z, w in ((2.0945, .452, 2.70), (2.131, .452, 2.69), (2.262, .512, 2.82), (2.227, .510, 2.81), (2.625, .442, 1.44), (2.600, .440, 1.43))]
    n = 44
    for i in range(n): p.append((box((-1.33 + (i + .5) * 2.66 / n, 2.2215, .465), (.034, .022, .055)), OLD))
    p.append((moulding([(-1.32, .556), (1.32, .556)], [(-.004, .40), (-.004, .430), (.008, .438), (.020, .434), (.026, .420), (.030, .420), (.040, .408), (.040, .40)][::-1], False), GOLD)); n = 46
    for i in range(n): x = -1.29 + (i + .5) * 2.58 / n; p.append((ball((x, .548, .424), .0175, (1, 1.25, .8), 2), OLD)); p.append((cone((x + 1.29 / n, .562, .430), (x + 1.29 / n, .522, .430), .006, 4), GOLD))
    # frame of the sign, scrolls beside it, palmettes on the corners
    p.append((moulding(rrect(-.565, 2.302, .565, 2.572, .02, 5), [(0, .392), (0, .412), (.006, .424), (.018, .428), (.026, .420), (.030, .414), (.038, .420), (.044, .412), (.044, .39)]), GOLD)); p += beads(rrect(-.590, 2.277, .590, 2.597, .03), .026, .0062, .424, OLD)
    for d in (-1, 1): p += scroll((d * .755, 2.352, .33), .075, 2.0, .020, GOLD, d, 1.4) + [(curl([(d * .75, 2.435, .33), (d * .70, 2.48, .33), (d * .675, 2.55, .33), (d * .70, 2.60, .33), (d * .728, 2.585, .34)], [.018, .018, .017, .013, .006], 8), GOLD)]; p += leafy((d * 1.335, 2.268, .44), .115, GOLD, 5, 1.9)
    make('machine_trim', p, tex=3072, fs=1.1, glow=1.5)

# ---------------- spines ----------------
def vertebra():
    c = Clay((-.13, -.066, -.075), (.13, .066, .15), .0027); E, Pa = Clay.ell, Clay.path
    c.add(Clay.field((-.07, -.045, -.07), (.07, .045, .06), lambda x, y, z: np.maximum(np.hypot(x / 1.12, z + .004) - (.043 + .010 * (np.abs(y) / .04) ** 2), np.abs(y) - .041)), .003)
    c.add(Pa([(0, .014, .035), (0, .010, .078), (0, -.012, .116), (0, -.040, .132)], [.021, .015, .0125, .0125], 5, (.72, 1, 1)), .016)
    for d in (-1, 1):
        c.add(Pa([(d * .030, .010, .030), (d * .068, .020, .044), (d * .106, .012, .030)], [.018, .0115, .0135], 5), .014); c.add(E((d * .110, .010, .028), (.015, .018, .014)), .008)
        c.add(Pa([(d * .024, .010, .040), (d * .029, .050, .050)], [.0125, .0105], 1), .010); c.add(Pa([(d * .022, .0, .040), (d * .024, -.048, .040)], [.0125, .0105], 1), .010); c.push((d * .045, -.012, .05), (.014, .016, .02), -.007)
    c.rough(.035, .003, 3); c.rough(.011, .0011, 5, 2); return geo_of(thin(c.mesh(), 1500))
def spine():
    v = vertebra(); p = []; rng = random.Random(5); n = 13; cart = K('horn', 0x6a4a34)
    for d in (-1, 1):
        for i in range(n):
            t = i / (n - 1); k = 1.06 - .16 * t; y = .742 + 1.222 * t; p += turned([(v, K('bone', (0xcdb98e, 0xc3ad80, 0xd4c29a, 0xbfa777)[i * 7 % 4]))], rng.uniform(-.05, .05), rng.uniform(-.05, .05), rng.uniform(-.035, .035), (d * SPX, y, .435), k)
            if i < n - 1: p.append((lathe([(.030, -.012), (.043, -.009), (.047, 0), (.043, .009), (.030, .012)], 16, c=(d * SPX, y + .051, .430)), cart))
    make('machine_spine', p, tex=2048, fs=1.0)

# ---------------- gorgon ----------------
GOR = (0, 2.722, .455)
def snail(c, x, y, z, r, d=1, deep=.0042):
    """an archaic snail-shell curl pressed out of the clay"""
    c.add(Clay.ell((x, y, z), (r, r, r * .85)), .004); c.line([(x + d * math.cos(a) * r * (1 - a / 9.6) * .92, y + math.sin(a) * r * (1 - a / 9.6) * .92, z + r * (.42 + .42 * a / 9)) for a in np.linspace(0, 8.4, 18)], r * .17, -deep, 2, False)
def gorgon_clay(vox=.0030):
    c = Clay((-.26, -.23, -.09), (.26, .23, .17), vox); E, Pa = Clay.ell, Clay.path
    c.add(E((0, .0, .0), (.158, .150, .088)), .02).add(E((0, -.082, .018), (.118, .068, .076)), .03)
    for d in (-1, 1): c.add(E((d * .094, -.036, .042), (.052, .044, .044)), .022); c.add(Pa([(d * .013, .046, .096), (d * .055, .074, .090), (d * .112, .060, .054)], [.016, .021, .013], 5), .012)
    for d in (-1, 1): c.cut(E((d * .060, .021, .098), (.036, .021, .030), (0, 0, d * .20)), .008); c.add(E((d * .060, .020, .062), (.029, .023, .024)), .003)
    for d in (-1, 1):
        c.add(Pa([(d * .024, .010, .088), (d * .045, .040, .092), (d * .078, .040, .082), (d * .098, .020, .064)], [.0055, .0065, .0065, .005], 5), .004); c.add(Pa([(d * .024, .010, .088), (d * .046, -.002, .089), (d * .076, .001, .080), (d * .098, .020, .064)], [.0045, .0055, .0055, .004], 5), .004)
        c.cut(E((d * .060, .020, .088), (.0105, .0145, .012)), .002)
    c.add(Pa([(0, .056, .086), (0, .020, .102), (0, -.018, .118)], [.013, .0155, .022], 5), .012)
    for d in (-1, 1): c.add(E((d * .024, -.024, .103), (.0165, .0135, .018)), .009); c.cut(E((d * .0135, -.036, .116), (.007, .005, .009)), .003); c.line([(d * .032, -.014, .105), (d * .066, -.034, .094), (d * .098, -.074, .062)], .006, -.007)
    for k, y in enumerate((.088, .104)): c.line([(x, y + .008 * math.cos(x * 40 + k), .085 - abs(x) * .35) for x in np.linspace(-.07, .07, 7)], .0042, -.0042)
    c.line([(-.008, .068, .1), (-.011, .046, .108)], .004, -.006).line([(.008, .068, .1), (.011, .046, .108)], .004, -.006)
    mouth = [(-.098, -.046, .056), (-.062, -.070, .086), (-.02, -.074, .098), (.02, -.074, .098), (.062, -.070, .086), (.098, -.046, .056)]; c.cut(Pa(mouth, [.007, .0185, .022, .022, .0185, .007], 5), .006)
    c.add(Pa([(x, y + (.022 if abs(x) < .08 else .008), z + .006) for x, y, z in mouth], [.005, .0085, .0095, .0095, .0085, .005], 5), .006); c.add(Pa([(x, y - (.026 if abs(x) < .08 else .008), z + .001) for x, y, z in mouth], [.005, .0085, .0100, .0100, .0085, .005], 5), .006)
    c.add(Pa([(0, -.078, .070), (0, -.094, .108), (0, -.130, .112), (0, -.158, .104)], [.020, .0225, .0225, .014], 6, (1.35, 1, .55)), .004); c.line([(0, -.090, .118), (0, -.125, .124), (0, -.150, .116)], .0035, -.005)
    for i in range(11):
        a = (i - 5) * .262; snail(c, math.sin(a) * .152, .012 + math.cos(a) * .128, .050 - .030 * abs(math.sin(a)), .0205, 1 if i > 5 else -1)
    for i in range(9): a = (i - 4) * .262; snail(c, math.sin(a) * .176, .026 + math.cos(a) * .150, .020 - .020 * abs(math.sin(a)), .0195, 1 if i > 4 else -1)
    for d in (-1, 1): c.add(E((d * .158, -.010, .012), (.018, .032, .018), (0, 0, -d * .25)), .008); c.push((d * .160, -.010, .032), (.007, .016, .01), -.010); snail(c, d * .154, -.062, .020, .020, d); snail(c, d * .138, -.098, .020, .019, d); snail(c, d * .110, -.128, .024, .018, d); snail(c, d * .078, -.146, .034, .017, d)
    c.rough(.02, .0012, 6, 2); return c
def gorgon(): me = moved(gorgon_clay().mesh(), GOR); make_clay('machine_gorgon', me, thin(me.copy(), 26000), 'oldgold', lambda P, N, b: np.tile(np.array([[.76, .53, .20]], np.float32), (len(P), 1)), tex=1024, cage=.004)
def snake(pts, r, col, d=1):
    """body along pts, thick neck, arrow head at the end"""
    q, _ = spline(pts, [1] * len(pts), 9); n = len(q); rad = [r * (1.18 - .30 * i / n) * (1 - .20 * max(0, i / n - .75) * 4) for i in range(n)]; out = [(tube(q, rad, 8), col)]; a, b = Vector(q[-3]), Vector(q[-1]); f = (b - a).normalized(); up = Vector((0, 1, 0)) if abs(f.y) < .8 else Vector((0, 0, 1)); s = f.cross(up).normalized(); up = s.cross(f)
    h = lambda t, w, z: tuple(b + f * (t * r) + s * (w * r) + up * (z * r)); out.append((curl([h(-.8, 0, 0), h(.6, 0, .15), h(1.9, 0, .12), h(3.2, 0, -.05), h(3.9, 0, -.12)], [r * .8, r * 1.35, r * 1.45, r * .85, r * .30], 8, .62, 5), col))
    out += [(ball(h(2.1, e * .95, .55), r * .26, sub=2), K('gem', 0xb01808)) for e in (-1, 1)]; out += [(curl([h(3.7, 0, -.2), h(4.6, 0, -.25), h(5.3, e * .45, -.1)], [r * .10, r * .10, r * .03], 5), K('flesh', 0x8a1c1c)) for e in (-1, 1)]; return out
def snakes():
    p = []; c1, c2 = K('bronzescale', 0x7c6a38), K('bronzescale', 0x8a5e2c); X, Y, Z = GOR
    for d in (-1, 1):
        S_ = lambda pts, r, col: p.extend(snake([(X + d * x, Y + y, Z + z) for x, y, z in pts], r, col))
        S_([(.05, .06, -.02), (.10, .15, -.03), (.16, .185, -.03), (.23, .13, -.02), (.31, .03, -.03), (.39, -.03, .0), (.47, .02, .02), (.50, .09, .05)], .0205, c1)
        S_([(.09, .0, -.02), (.18, .035, .0), (.22, .02, .02), (.27, -.03, .03), (.34, -.075, .0), (.44, -.072, .02), (.53, -.078, .04), (.60, -.03, .06)], .0195, c2)
        S_([(.03, .07, -.02), (.05, .17, -.02), (.075, .215, -.02), (.13, .25, .0), (.19, .21, .02), (.24, .24, .05)], .0165, c2)
        S_([(.01, .08, -.03), (.012, .20, -.03), (.05, .265, -.01), (.035, .315, .03)] if d > 0 else [(.02, .08, -.03), (.052, .19, -.03), (.03, .245, -.01), (.07, .29, .03)], .0145, c1)
        S_([(.10, -.045, -.02), (.19, -.05, .01), (.22, -.065, .02), (.25, -.115, .03), (.33, -.150, .01), (.38, -.115, .05)], .0165, c1)
    # fangs and glowing eyes for the face
    for d in (-1, 1): x = X + d * .040; p += [(curl([(x, Y - .056, Z + .092), (x, Y - .078, Z + .100), (x + d * .004, Y - .098, Z + .099)], [.0085, .0062, .0008], 6), BONE_C), (curl([(X + d * .062, Y - .092, Z + .078), (X + d * .064, Y - .072, Z + .090), (X + d * .066, Y - .052, Z + .092)], [.0085, .0062, .0008], 6), BONE_C)]; p += [(slab_at((X + d * x2, Y - .062 + .001 * k, Z + .090 - x2 * .10), (.0125, .018, .010), n=3, rnd=.003, rough=.0, chips=0), BONE_C) for k, x2 in enumerate((.008, .024, .056))]; p.append((ball((X + d * .060, Y + .020, Z + .0745), .0098, (1, 1.35, .6), 2), Tint((.10, 1.0, .80), 'glow')))
    make('machine_snakes', p, tex=1024, fs=1.2, glow=2.2)

# ---------------- jaws ----------------
def jaw():
    """an archaic lion mask roaring out from under the machine, to go with the paws"""
    c = Clay((-.82, .02, .02), (.82, .62, .62), .0038); E, Pa = Clay.ell, Clay.path; rng = random.Random(4); on = lambda x, y, lift=0.0: c.snap((x, y, .30), (0, 0, 1), .32, lift)
    # skull, cheeks, lower jaw
    c.add(E((0, .400, .110), (.54, .190, .240)), .03)
    for d in (-1, 1): c.add(E((d * .405, .385, .215), (.150, .135, .165)), .05); c.add(E((d * .262, .476, .300), (.118, .072, .082)), .035)
    c.add(Pa([(-.47, .32, .13), (-.405, .190, .275), (-.215, .118, .405), (0, .104, .445), (.215, .118, .405), (.405, .190, .275), (.47, .32, .13)], [.085, .078, .068, .066, .068, .078, .085], 6), .035)
    # mane: flames of hair lying against the marble, the back row first
    def lock(d, x, y, z, a, L_, r):
        a = math.radians(a); u, v = (math.cos(a) * d, math.sin(a)), (-math.sin(a) * d, math.cos(a)); q = lambda f, s, h=0.0, o=0.0: (x * d + u[0] * f * L_ + v[0] * (s * L_ + o), y + u[1] * f * L_ + v[1] * (s * L_ + o), z + h)
        way = ((0, 0, 0), (.24, -.10, .010), (.50, -.13, .008), (.74, -.03, 0), (.92, .13, -.006), (1.0, .30, -.010)); rad = (r * .82, r, r * .92, r * .68, r * .38, r * .08); c.add(Pa([q(*w) for w in way], rad, 5), .004)
        for o in (-.48, 0, .48): c.line([q(w[0], w[1], w[2] + k * .88, o * k) for w, k in zip(way[:5], rad)], .0042, -.0080, 5)
    for d in (-1, 1):
        for x, y, a, L_, r in ((.530, .545, 26, .23, .032), (.555, .495, 12, .24, .034), (.565, .438, -1, .235, .034), (.565, .380, -14, .23, .034), (.555, .322, -27, .22, .033), (.535, .265, -40, .20, .031), (.500, .212, -54, .16, .028)): lock(d, x, y, .262, a, L_, r)
        for x, y, a, L_, r in ((.470, .545, 30, .17, .030), (.500, .505, 14, .18, .032), (.515, .455, 2, .185, .034), (.520, .400, -10, .185, .034), (.515, .345, -22, .18, .034), (.500, .290, -34, .17, .032), (.470, .238, -47, .15, .030), (.428, .195, -62, .12, .027)): lock(d, x, y, .292 + max(0, .30 - y) * .16, a, L_, r)
    # bridge of the nose, whisker pads, nose
    c.add(E((0, .530, .325), (.33, .062, .090)), .03).add(Pa([(0, .585, .330), (0, .535, .410), (0, .494, .460)], [.064, .055, .047], 6, (1.15, .8, 1)), .045)
    for d in (-1, 1): c.add(E((d * .125, .404, .392), (.140, .076, .108), (0, d * .30, -d * .12)), .026); c.add(Pa([(d * .150, .375, .400), (d * .255, .372, .352), (d * .345, .345, .290), (d * .410, .305, .235)], [.052, .056, .056, .050], 5), .026)
    c.add(Pa([(0, .462, .468), (0, .41, .458), (0, .362, .468)], [.026, .024, .022], 3), .018)
    c.cut(E((0, .262, .36), (.402, .100, .40)), .018)
    c.add(Pa([(-.050, .482, .470), (0, .490, .490), (.050, .482, .470)], [.021, .025, .021], 5), .010).add(E((0, .464, .490), (.036, .027, .022)), .010)
    for d in (-1, 1): c.add(E((d * .049, .470, .478), (.021, .020, .022)), .007); c.cut(Pa([(d * .027, .470, .516), (d * .044, .461, .507), (d * .058, .473, .492)], [.0070, .0088, .0045], 4), .003)
    c.line([on(x, y) for x, y in ((-.072, .478), (-.052, .500), (0, .512), (.052, .500), (.072, .478))], .0050, -.0100)
    # lips, with a crisp edge
    up = [(-.415, .262, .262), (-.325, .318, .362), (-.205, .336, .440), (-.088, .338, .484), (0, .358, .490), (.088, .338, .484), (.205, .336, .440), (.325, .318, .362), (.415, .262, .262)]; lo = [(-.415, .257, .262), (-.315, .190, .378), (-.140, .161, .470), (0, .156, .490), (.140, .161, .470), (.315, .190, .378), (.415, .257, .262)]
    c.add(Pa(up, [.015, .022, .027, .026, .018, .026, .027, .022, .015], 6), .008); c.add(Pa(lo, [.015, .022, .025, .025, .025, .022, .015], 6), .008)
    for d in (-1, 1): c.line([on(d * x, y) for x, y in ((.012, .388), (.090, .372), (.205, .371), (.330, .350), (.415, .296))], .0050, -.0095, 6)
    c.line([on(x, y) for x, y in ((-.36, .176), (-.24, .150), (-.12, .130), (0, .126), (.12, .130), (.24, .150), (.36, .176))], .0055, -.0095, 6)
    c.line([on(0, y) for y in (.452, .42, .39, .362)], .0065, -.0150, 4, False)
    for d in (-1, 1):
        # eyes under a heavy brow
        c.cut(E((d * .262, .467, .392), (.054, .029, .036), (0, 0, d * .22)), .006)
        c.add(Pa([(d * .098, .504, .436), (d * .180, .530, .432), (d * .272, .528, .408), (d * .350, .492, .345)], [.016, .024, .025, .013], 6), .020)
        c.add(Pa([(d * .206, .449, .384), (d * .234, .482, .394), (d * .278, .492, .386), (d * .322, .474, .352)], [.0065, .0085, .0085, .006], 6), .004); c.add(Pa([(d * .206, .449, .384), (d * .240, .440, .390), (d * .284, .445, .380), (d * .322, .474, .352)], [.006, .0072, .0072, .0055], 6), .004)
        c.line([on(d * x, y) for x, y in ((.150, .513), (.225, .511), (.300, .508))], .0055, -.0070)
        # the snarl
        for q, w, a in ((((.076, .474), (.128, .488), (.196, .468), (.262, .412), (.330, .368), (.392, .322)), .0095, -.0190), (((.072, .502), (.120, .512), (.176, .498)), .0070, -.0110), (((.205, .432), (.255, .417), (.318, .432)), .0060, -.0090), (((.345, .440), (.392, .385), (.424, .318)), .0085, -.0120), (((.402, .448), (.446, .380), (.462, .292)), .0080, -.0100)): c.line([on(d * x, y) for x, y in q], w, a, 6)
        for r in range(4):
            row = [(d * (.060 + k * .046 + r * .006), .440 - r * .0205 + k * .003 - k * k * .0028) for k in range(5 - (r == 3))]; c.line([on(*q) for q in row], .0036, -.0034, 4)
            for q in row[:: 1]: c.cut(E(on(*q), (.0066, .0066, .009)), .003)
    for k, y in enumerate((.524, .540, .556)): c.line([on(-.046, y - .010), on(0, y), on(.046, y - .010)], .0050, -.0085)
    # incised fur, in rows combed away from the nose
    def bare(x, y): return (x / .402) ** 2 + ((y - .262) / .100) ** 2 < 1.95 or ((x - .13) / .152) ** 2 + ((y - .405) / .068) ** 2 < 1 or ((x - .262) / .078) ** 2 + ((y - .467) / .048) ** 2 < 1 or (x < .085 and y > .43) or (x < .40 and .497 < y < .552)
    for i in range(20):
        ro = .10 + i * .0245; m = int(math.pi * 1.25 * ro / .0235)
        for k in range(m):
            a = 1.05 - (k + .5 * (i % 2)) / m * math.pi * .87 + rng.uniform(-.02, .02); w = [(math.cos(a - .05 * j) * (ro + j * .021), .455 + math.sin(a - .05 * j) * (ro + j * .021)) for j in (0, 1, 2)]
            if any(bare(x, y) or x < 0 for x, y in w): continue
            for d in (-1, 1):
                q = [on(d * x, y) for x, y in w]
                if min(z for _, _, z in q) > .278: c.line(q, .0036, -.0062, 3)
    c.rough(.05, .0014, 8, 2); me = c.mesh()
    def shine(P, N, b):
        """rubbed bright on the nose, brow and lips"""
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; k = np.clip((z - .455) / .05, 0, 1)[:, None]; return np.array([[.58, .395, .18]], np.float32) * (1 - k) + np.array([[.76, .54, .25]], np.float32) * k
    make_clay('machine_jaw', me, thin(me.copy(), 64000), 'bronze', shine, tex=2048, cage=.008)
def tooth(x, y, z, L_, r, d, lean=0.0, col=0xd2c29c):
    """d -1 hangs down, 1 stands up"""
    return (curl([(x, y - d * L_ * .35, z - .02), (x + lean * .3, y + d * L_ * .30, z + .004), (x + lean, y + d * L_, z + .002)], [r, r * .82, r * .10], 7, .8, 5), K('bone', col))
def teeth():
    rng = random.Random(6); p = []
    for i in range(13):
        x = (i - 6) * .062; a = abs(i - 6); z = .438 - x * x * .95; big = a == 3; y = .333 - (.012 if a < 2 else 0) - max(0, a - 4) * .014; p.append(tooth(x, y, z, .112 if big else .046 + rng.uniform(-.006, .008), .026 if big else .0205, -1, 0, rng.choice((0xd2c29c, 0xc4b083, 0xb99f6c))))
    for i in range(12):
        x = (i - 5.5) * .064; a = abs(i - 5.5); z = .438 - x * x * .95; big = a == 4.5; y = .178 + max(0, a - 3) * .013; p.append(tooth(x, y, z, .085 if big else .036 + rng.uniform(-.006, .006), .022 if big else .0195, 1, 0, rng.choice((0xd2c29c, 0xc4b083, 0xb99f6c))))
    # gums
    for ys, y1, col in ((.344, .300, 0x6e2622), (.160, .194, 0x742a24)): p.append((tube([(x, ys + (y1 - ys) * (abs(x) / .39) ** 2.2, .430 - x * x * .95) for x in np.linspace(-.345, .345, 26)], [.0215] * 26, 10), K('flesh', col)))
    # the tongue that holds your winnings
    def f(t, a):
        s = t; z = .06 + s * .56; y = .205 + .028 * math.sin(s * 3.0) - .115 * max(0, s - .72) ** 1.5 * 5; w = (.215 + .055 * math.sin(s * 2.6)) * (1 if s < .82 else math.sqrt(max(0, 1 - ((s - .82) / .18) ** 2)) * .98 + .02); h = .036 * (1 if s < .85 else .45 + .55 * math.sqrt(max(0, 1 - ((s - .85) / .15) ** 2))); x = math.sin(a) * w; up_ = math.cos(a) * h; e = abs(x) / max(w, .001); g_ = clamp((.97 - s) / .22)
        return (x, y + up_ + ((-.016 * g_ * math.exp(-(x / .022) ** 2) - .005 * g_ * math.exp(-((abs(x) - .11) / .03) ** 2) + .018 * (abs(x) / .25) ** 2 + .0024 * math.sin(s * 46 + 3 * abs(x) / .25) * e ** 2) if up_ > 0 else 0), z)
    p.append((loft(f, 70, 64), K('tongue', 0xa8504a))); p.append((slab_at((0, .28, .05), (.96, .34, .03), n=3, rnd=.01, rough=0, chips=0), K('flesh', 0x2a0808)))
    # eyes, slit like a cat's
    for d in (-1, 1): p.append((ball((d * .262, .466, .350), .037, (1.14, .84, .96), 5), Tint((.10, 1.0, .80), 'glow'))); p.append((ball((d * .257, .466, .3822), .0072, (.80, 3.1, .60), 3), K('gem', 0x020504)))
    def lick(q, c):
        """darker and bluer down the throat, pinker along the edge"""
        if kind_of(c) != 'tongue': return c
        t = clamp((q.z - .06) / .56); k = .34 + .66 * clamp(t * 1.9) ** 1.2; e = clamp((abs(q.x) - .16) / .10); return Tint((c[0] * k * (1 + .10 * e), c[1] * k * (1 + .22 * e), c[2] * k * (1.10 + .16 * e)), 'tongue')
    make('machine_teeth', p, paint=lick, tex=2048, fs=1.0, glow=2.0, gpaint=lambda P, N, C: C * (.10 + 1.05 * np.clip(N[:, 2:3], 0, 1) ** 3))

# ---------------- paw ----------------
def paw():
    c = Clay((-.20, -.012, -.21), (.20, .46, .27), .0042); E, Pa = Clay.ell, Clay.path; c.add(Pa([(0, .47, -.075), (0, .33, -.080), (0, .19, -.055), (0, .10, -.01)], [.118, .096, .086, .098], 7), .02); c.add(E((0, .076, .03), (.136, .072, .150)), .04)
    for x, z in ((-.100, .110), (-.035, .148), (.035, .148), (.100, .110)): c.add(Pa([(x * .8, .100, z - .085), (x, .088, z - .005), (x * 1.05, .046, z + .044)], [.036, .0405, .033], 6), .012); c.add(E((x * 1.05, .066, z + .046), (.026, .022, .024)), .008)
    for x, z in ((-.068, .13), (0, .15), (.068, .13)): c.line([(x * .7, .150, z - .11), (x, .105, z - .01), (x * 1.05, .02, z + .055)], .0085, -.020)
    for k in range(9): a = (k - 4) * .36; c.line([(math.sin(a) * .115, .44, -.075 + math.cos(a) * .115), (math.sin(a + .10) * .098, .32, -.075 + math.cos(a + .10) * .100), (math.sin(a - .08) * .092, .21, -.055 + math.cos(a - .08) * .100), (math.sin(a) * .100, .145, -.02 + math.cos(a) * .11)], .0090, -.0105)
    for k in range(8): a = (k - 3.5) * .36; c.line([(math.sin(a) * .105, .40, -.078 + math.cos(a) * .105), (math.sin(a + .06) * .094, .28, -.070 + math.cos(a + .06) * .098), (math.sin(a) * .094, .19, -.05 + math.cos(a) * .10)], .0060, -.0065)
    c.cut(Clay.field((-.25, -.2, -.25), (.25, .004, .3), lambda x, y, z: y - .003 + 0 * x + 0 * z), .004); c.rough(.03, .0018, 4, 2); me = c.mesh(); make_clay('machine_paw', me, thin(me.copy(), 12000), 'bronze', lambda P, N, b: np.tile(np.array([[.62, .42, .19]], np.float32), (len(P), 1)), tex=1024, cage=.006)
    p = [(curl([(x * 1.05, .072, z + .058), (x * 1.06, .074, z + .092), (x * 1.06, .036, z + .122), (x * 1.06, .003, z + .128)], [.0135, .0125, .0080, .0010], 8, 1, 5), GOLD) for x, z in ((-.100, .110), (-.035, .148), (.035, .148), (.100, .110))]
    p.append((lathe([(.09, .415), (.128, .420), (.134, .436), (.122, .452), (.112, .458), (.124, .470), (.142, .486), (.142, .505), (.09, .508)], 26, c=(0, 0, -.075)), GOLD)); make('machine_claws', p, tex=1024)

# ---------------- lever: a dead gambler's arm ----------------
ORB = (0, .905, .0, .128)
def lever():
    p = []; bc = 0xc9b488; B_ = lambda a, b, r, col=bc: p.extend(bone_at(a, b, r, col)); cx, cy, cz, R_ = ORB
    p += turned([(lathe([(.02, -.055), (.085, -.055), (.095, -.040), (.095, .040), (.085, .055), (.02, .055)], 24), BRZ), (lathe([(.01, -.075), (.040, -.075), (.046, -.062), (.046, .062), (.040, .075), (.01, .075)], 18), GOLD)], 0, 0, math.pi / 2); p.append((lathe([(.040, .070), (.062, .074), (.068, .094), (.060, .112), (.066, .122), (.060, .150), (.046, .156)], 24), GOLD))
    B_((-.020, .125, .006), (-.026, .640, .010), .0195); B_((.020, .125, -.008), (.030, .640, -.004), .0165, 0xbda676); p += [(lathe([(.044, .585), (.056, .590), (.060, .612), (.056, .634), (.044, .640)], 22), GOLD)] + [(ball((math.sin(a) * .060, .612, math.cos(a) * .060), .0095, sub=2), K('gem', 0x0f9c80)) for a in np.arange(8) * math.pi / 4]
    rng = random.Random(3); p += [(ball((x, y, z), .0165, (1.1, .85, 1), 3), K('bone', 0xc0aa7c)) for x, y, z in ((-.036, .668, .004), (-.012, .674, .012), (.014, .674, .008), (.038, .668, -.002), (-.026, .694, -.004), (.0, .698, .002), (.027, .694, -.006))]
    # four fingers over the far side and top, thumb across the front
    def on(lat, lon, lift=.0135): return (cx + math.cos(lat) * math.sin(lon) * (R_ + lift), cy + math.sin(lat) * (R_ + lift), cz + math.cos(lat) * math.cos(lon) * (R_ + lift))
    for k, (lon, last, r) in enumerate(((-1.22, .42, .0098), (-2.05, .74, .0104), (-2.90, .80, .0104), (-3.72, .60, .0098))):
        base = (-.034 + k * .023, .712, -.004 - .010 * abs(k - 1.5)); pts = [base, on(-1.02, lon), on(-.42, lon + .05), on(last - .55, lon + .08), on(last, lon + .10)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])): B_(a, b, r * (1.15 - i * .13), 0xc9b488 if i % 2 else 0xbfa878)
    pts = [(.040, .700, .012), on(-.98, 1.05), on(-.46, .82), on(.02, .60)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): B_(a, b, .0125 - i * .0016)
    make('machine_lever', p, tex=1536, fs=1.3)
def gear():
    """what the lever swings in, and the iron racks that carry your relics"""
    p = []; LX, LY, LZ = 1.47, 1.10, .15
    for x, w in ((LX - .105, .05), (LX + .105, .05)):
        n = 22; prof = [(math.cos(i / (n * 4) * math.tau) * (.205 if i % 4 < 2 else .182), math.sin(i / (n * 4) * math.tau) * (.205 if i % 4 < 2 else .182)) for i in range(n * 4)]; p += turned([(cut_plate(prof, [], -w / 2, w / 2, .006, 2), BRZ), (lathe([(.01, -w * .75), (.06, -w * .75), (.07, -w * .6), (.07, w * .6), (.06, w * .75), (.01, w * .75)], 20), GOLD)][:1], 0, math.pi / 2, 0, (x, LY, LZ)); p += turned([(facing([(.001, .040), (.045, .036), (.062, .026), (.070, .0), (.001, 0)], 20), GOLD)], 0, math.pi / 2, 0, (x + (.022 if x > LX else -.022), LY, LZ))
        for k in range(8): a = k * math.pi / 4; p.append((ball((x + (.026 if x > LX else -.026), LY + math.cos(a) * .135, LZ + math.sin(a) * .135), .013, sub=2), GOLD))
    p += [(box((1.36, LY, LZ), (.14, .16, .16)), BRZ), (box((LX, LY - .235, LZ), (.30, .05, .22)), BRZ), (curl([(LX, LY - .26, LZ), (LX, LY - .42, LZ), (LX - .06, .60, LZ)], [.045, .036, .05], 9), BRZ)]
    # racks
    for x, y0 in ((-1.56, .142), (-2.03, .072), (1.94, .072)):
        p.append((tube([(x, y, .02) for y in np.linspace(y0, 2.32, 26)], [.0225] * 26, 9), IRONC)); p.append((lathe([(.10, y0), (.10, y0 + .018), (.06, y0 + .030), (.040, y0 + .060), (.026, y0 + .080)], 20, c=(x, 0, .02)), IRONC)); p.append((curl([(x, 2.30, .02), (x - .02, 2.40, .02), (x + .03, 2.47, .02), (x + .07, 2.43, .02), (x + .05, 2.39, .02)], [.022, .019, .015, .010, .004], 8), IRONC))
        for y in (2.205, 1.705, 1.205): p.append((lathe([(.022, y - .025), (.034, y - .022), (.036, y), (.034, y + .022), (.022, y + .025)], 16, c=(x, 0, .02)), IRONC)); p.append((curl([(x, y, .03), (x, y + .012, .12), (x, y + .004, .20), (x, y - .035, .225), (x, y - .055, .195), (x, y - .035, .175)], [.0135, .0135, .012, .011, .009, .004], 8), IRONC))
        s, reach = (1, .27) if x > -1.7 and x < 0 else (1, .47) if x < 0 else (-1, .65); p += [(tube([(x, y, .02), (x + s * reach, y, .0)], [.0135, .0135], 8), IRONC) for y in ((.92, 1.98) if x > -1.7 else (1.06, 2.12))]
    make('machine_gear', p, tex=2048, fs=1.1)

def shelf():
    """an iron shelf that clamps on a rack, for the relics that stand: top at y 0, the rack's pole at z -.19 (SPOTS in game.js)"""
    W, D, R, Z = .172, .142, .030, -.19; q = lambda cx, cy, a0: [(cx + math.cos(a0 + k / 5 * math.pi / 2) * R, cy + math.sin(a0 + k / 5 * math.pi / 2) * R) for k in range(6)]
    prof = q(W - R, D - R, 0) + q(-W + R, D - R, math.pi / 2) + q(-W + R, -D + R, math.pi) + q(W - R, -D + R, math.pi * 1.5)
    p = turned([(cut_plate(prof, [], -.0055, .0055, .0022, 2), IRONC)], math.pi / 2, 0, 0, (0, -.0055, 0))
    p += [(ball((x, -.0002, z), .0062, (1, .45, 1), sub=2), IRONC) for x in (-W + .017, W - .017) for z in (-D + .017, D - .017)]
    p.append((lathe([(.0235, -.034), (.0335, -.031), (.0350, -.026), (.0350, .012), (.0335, .017), (.0235, .020)], 18, c=(0, -.004, Z)), IRONC)); p.append((box((0, -.0085, (Z - D) / 2 + .004), (.050, .013, .052)), IRONC))
    for x in (-.030, .030): p.append((curl([(x * .35, -.088, Z + .020), (x * .8, -.080, Z + .044), (x * 1.3, -.048, Z + .062), (x * 1.6, -.017, Z + .088), (x * 1.7, -.0130, Z + .125)], [.0070, .0072, .0068, .0062, .0045], 9), IRONC))
    p.append((lathe([(.0235, -.105), (.0315, -.102), (.0330, -.097), (.0330, -.080), (.0315, -.075), (.0235, -.072)], 18, c=(0, 0, Z)), IRONC)); p.append((ball((.0345, -.010, Z), .0085, sub=2), IRONC))
    make('shelf', p, tex=1024, fs=1.1)

# ---------------- money ----------------
def coin():
    """an obol with a skull on it"""
    v = .00075; c = Clay((-.052, -.052, -.011), (.052, .052, .011), v); X, Y, Z = np.meshgrid(*c.ax, indexing='ij'); a = np.arctan2(Y, X); r = np.hypot(X, Y); R_ = .0455 + .0009 * np.sin(a * 3 + 1) + .0005 * np.sin(a * 7)
    el = lambda x0, y0, rx, ry: 1 - np.sqrt(((X - x0) / rx) ** 2 + ((Y - y0) / ry) ** 2); st = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); dome = np.maximum(st(el(0, .006, .0225, .0195) * 2.2), st(el(0, -.012, .0135, .0125) * 2.2)); eyes = np.maximum(st(el(-.0088, .002, .0072, .0068) * 3), st(el(.0088, .002, .0072, .0068) * 3)); nose = st(el(0, -.0075, .0028, .0042) * 3); gaps = sum(np.exp(-((X - q * .0046) / .0008) ** 2) for q in (-2, -1, 0, 1, 2)) * (np.abs(Y + .0185) < .0052) * (dome > .1)
    dots = sum(np.exp(-(((X - math.cos(q) * .0375) ** 2 + (Y - math.sin(q) * .0375) ** 2) / .0014 ** 2)) for q in np.arange(26) / 26 * math.tau); h = .0044 + .0016 * dome - .0024 * eyes * dome - .0020 * nose - .0011 * np.clip(gaps, 0, 1) + .0012 * dots + .0019 * np.exp(-((r - .0430) / .0017) ** 2); side = r - R_ + .0009 * np.abs(np.sin(a * 60)); q = np.abs(Z) - h; k = .0012; c.D = (np.maximum(q, side) + np.maximum(0, k - np.abs(q - side)) ** 2 / (4 * k)).astype(np.float32); c.rough(.012, .0004, 2, 2)
    prof = [(.0008, .0045), (.022, .0050), (.040, .0056), (.0445, .0054), (.0458, .0036), (.0458, -.0036), (.0445, -.0054), (.040, -.0056), (.022, -.0050), (.0008, -.0045)]; low, _ = mesh_from('low', [(facing(prof, 18), (1, 1, 1))]); fix_normals(low); make_clay('coin', c.mesh(), low, 'gold', lambda P, N, b: np.tile(np.array([[.90, .66, .22]], np.float32), (len(P), 1)), tex=512, cage=.0035, fs=2.0)

def everything():
    for f in (body, trim, spine, gorgon, snakes, jaw, teeth, gear): f()
def build(part):
    {'body': body, 'trim': trim, 'spine': spine, 'gorgon': gorgon, 'snakes': snakes, 'jaw': lambda: (jaw(), teeth()), 'jawonly': jaw, 'teeth': teeth, 'paw': paw, 'lever': lever, 'gear': gear, 'shelf': shelf, 'coin': coin, 'all': everything}[part]()
