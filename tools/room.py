# The cell: window arch, bars, columns, bones, pots, torches, chains, candles, plaques, beams.
import re, kit
from kit import *
from bones import *

# ---------------- rough stone blocks ----------------
def rock(size, place, seed=0, n=9, rnd=.022, rough=.012, chips=4, deep=.05):
    """a hewn block. size: (x, y, z). place(u, v, w) puts -1..1 coordinates into the world"""
    rng = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.0); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n, use_grid_fill=True); h = Vector(size) / 2; rnd = min(rnd, min(h) * .7); planes = []
    for _ in range(chips):
        k = Vector((rng.choice((-1, 1)) * rng.uniform(.4, 1), rng.choice((-1, 1)) * rng.uniform(.4, 1), rng.choice((-1, 1, 1)) * rng.uniform(.3, 1))).normalized(); reach = sum(abs(k[i]) * h[i] for i in range(3)); planes.append((k, reach - rnd * .4 - rng.uniform(.25, 1) * deep))
    o = Vector((rng.uniform(0, 90), rng.uniform(0, 90), rng.uniform(0, 90))); vs = []
    for v in bm.verts:
        p = Vector((v.co[i] * h[i] for i in range(3))); q = Vector((clamp(p[i], -(h[i] - rnd), h[i] - rnd) for i in range(3))); d = p - q; nrm = d.normalized() if d.length > 1e-6 else Vector((0, 0, 1)); p = q + nrm * rnd if d.length > 1e-6 else p
        for k, a in planes:
            e = p.dot(k) - a + noise.noise(p * 14 + o) * .012
            if e > 0: p = p - k * e
        w = noise.noise(p * 5 + o) * rough + noise.noise(p * 15 + o) * rough * .45; p = p + nrm * w; vs.append(V(*place(p.x / h.x, p.y / h.y, p.z / h.z)))
    bm.verts.index_update(); fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return vs, fs
def slab_at(c, size, rz=0, ry=0, rx=0, **k):
    m = Euler((rx, ry, rz), 'XYZ').to_matrix(); c = Vector(c); return rock(size, lambda u, v, w: c + m @ Vector((u * size[0] / 2, v * size[1] / 2, w * size[2] / 2)), **k)
STONES = (0x70665c, 0x7a7066, 0x665e56, 0x746a5c, 0x6c6660)
def wall_stone(i): return K('stone', STONES[i % 5])

# ---------------- the window ----------------
def arch():
    parts = []; rx, ry, cy = .90, .62, 1.99; n = 11
    for i in range(n):
        g = .012; a0, a1 = math.pi * i / n + g, math.pi * (i + 1) / n - g; key = i == n // 2; t = .46 if key else .34 + .03 * math.sin(i * 2.7); z0, z1 = -.06, .50 if key else .41 + .02 * math.sin(i * 1.9)
        def put(u, v, w, a0=a0, a1=a1, t=t, z0=z0, z1=z1, key=key):
            a = (a0 + a1) / 2 - u * (a1 - a0) / 2 * (1 + (.12 * v if key else 0)); r = (v + 1) / 2 * t; return (math.cos(a) * (rx + r), cy + math.sin(a) * (ry + r * .96), z0 + (z1 - z0) * (w + 1) / 2)
        parts.append((rock(((rx + t / 2) * (a1 - a0) * .92, t, z1 - z0), put, seed=i + 3, n=9), wall_stone(i)))
    for d in (-1, 1):
        y = 1.09
        for i, hh in enumerate((.30, .26, .33)): w = (.46, .33, .42)[i]; parts.append((slab_at((d * (.90 + w / 2), y + hh / 2, .165), (w, hh - .014, .47 + .02 * (i % 2)), seed=20 + i + (d > 0) * 5, n=9), wall_stone(i + (d > 0) * 2))); y += hh
    for i, (x, w) in enumerate(((-.96, .86), (-.06, .90), (.89, .96))): parts.append((slab_at((x, .965 - .004 * i, .25), (w, .23, .72), seed=40 + i, n=11, rnd=.03, rough=.015), wall_stone(i + 1)))
    # the horned skull on the keystone
    parts += turned(skull(5200), -.14, .05, -.04, (0, 2.84, .58), .40)
    for d in (-1, 1): parts.append((curl([(d * .10, 2.94, .50), (d * .26, 3.0, .53), (d * .40, 3.10, .52), (d * .45, 3.27, .50), (d * .40, 3.40, .52)], [.052, .05, .038, .022, .002], 10, 1.0, 6), K('horn', 0x564433)))
    for x, y, z, k, t, r in ((-1.10, 1.165, .505, .19, .35, .0), (.75, 1.165, .48, .19, -.50, .06)): parts += turned(skull(2600), -.1, t, r, (x, y, z), k)
    parts += bone_at((.62, 1.102, .57), (.40, 1.104, .52), .011) + bone_at((.45, 1.125, .585), (.60, 1.10, .48), .010)                                  # the left half of the ledge is his: his arm lies there
    make('arch', parts, tex=3072, fs=.9)

BARS = ((-.74, 0), (-.47, -.03), (-.17, -.15), (.17, .15), (.47, .03), (.74, 0))
def bars():
    """iron bars; he has been pulling at the middle two"""
    iron, parts = K('iron', 0x554c46), []
    def path(x, b): return [(x + b * math.exp(-((y - 1.93) / .24) ** 2) + .003 * math.sin(y * 9 + x * 20), y, .20 + .012 * b * math.sin(y * 14)) for y in np.linspace(1.04, 2.72, 40)]
    for i, (x, b) in enumerate(BARS):
        p = path(x, b); parts.append((tube(p, [.0235 + .0012 * noise.noise(Vector((i * 3.1, k * .4, 0))) for k in range(len(p))], 9), iron)); parts.append((lathe([(.024, -.012), (.042, -.012), (.044, .006), (.034, .024), (.024, .026)], 14, c=(x, 1.09, .20)), iron))
    for y in (2.42, 1.28):
        pts = [(x, y + .004 * math.sin(x * 9), .20) for x in np.linspace(-.93, .93, 30)]; parts.append((tube(pts, [.0215] * 30, 8, 1.0), iron))
        for x, b in BARS: q = x + b * math.exp(-((y - 1.93) / .24) ** 2); parts.append((slab_at((q, y, .20), (.074, .07, .066), n=3, rnd=.01, rough=.002, chips=0), iron)); parts += [(ball((q + e * .022, y, .235), .008, sub=2), iron) for e in (-1, 1)]
    make('bars', parts, tex=2048)

# ---------------- bones ----------------
_BONE = {}
def femur():
    if 'f' not in _BONE:
        c = Clay((-.62, -.16, -.12), (.62, .16, .12), .0085); E, Pa = Clay.ell, Clay.path; c.add(Pa([(-.44, .0, 0), (-.2, .02, 0), (.15, .018, 0), (.42, 0, 0)], [.052, .036, .036, .058], 5), .02)
        c.add(E((.50, .05, 0), (.075, .062, .055)), .035).add(E((.50, -.05, 0), (.075, .062, .055)), .035); c.push((.56, 0, 0), (.04, .02, .05), -.02); c.add(E((-.50, .065, 0), (.062, .062, .062)), .03).add(E((-.475, -.055, 0), (.06, .05, .045)), .03); c.rough(.1, .006, 3); c.rough(.03, .002, 4, 2)
        _BONE['f'] = geo_of(thin(c.mesh(), 1100))
    return _BONE['f']
def bone_at(a, b, r, col=0xc4b084):
    a, b = Vector(a), Vector(b); d = b - a; L_ = d.length; x = d.normalized(); y = Vector((0, 1, 0)); z = x.cross(y).normalized(); y = z.cross(x); k = r / .037; vs, fs = femur(); c = (a + b) / 2
    return [(([V(*(c + x * T(v).x * L_ + (y * T(v).z + z * T(v).y) * k)) for v in vs], fs), K('bone', col))]
def rib(c, r, a0, rot, col=0xbca67c):
    p = [(math.cos(t) * r, 0, math.sin(t) * r * .8) for t in np.linspace(a0, a0 + 2.5, 9)]; return turned([(tube(*spline(p, [.011, .013, .013, .012, .011, .010, .009, .008, .005], 3), 7, .55), K('bone', col))], *rot, c)
def bones():
    rng = random.Random(12); parts = []
    for x, y, z, k, t, rx, rz in ((-.14, .15, .05, .23, .5, -.25, .1), (.19, .11, .16, .215, -.45, -.15, -.12), (.04, .25, -.07, .22, .1, -.35, .3), (-.36, .10, .16, .20, .95, .1, .45)): parts += turned(skull(3600, jaw=x > 0 or z < 0), rx, t, rz, (x, y, z), k)
    for i in range(19):
        a, r = rng.random() * math.tau, .08 + rng.random() * .36; x, z, t, L_ = math.cos(a) * r, math.sin(a) * r * .55, rng.random() * math.pi, rng.uniform(.10, .17); y = .022 + max(0, .13 - r * .3) * rng.random(); parts += bone_at((x - math.cos(t) * L_, y, z - math.sin(t) * L_ * .7), (x + math.cos(t) * L_, y + rng.uniform(-.006, .07), z + math.sin(t) * L_ * .7), rng.uniform(.012, .017), rng.choice((0xc4b084, 0xb59e72, 0xcdbb94, 0xa8926a)))
    for i in range(7): parts += rib((rng.uniform(-.35, .35), .03 + .03 * rng.random(), rng.uniform(-.12, .22)), rng.uniform(.08, .13), rng.random() * 6, (rng.uniform(-.25, .25), rng.random() * 6, rng.uniform(-.2, .2)))
    make('bones', parts, tex=2048, fs=1.0)

# ---------------- columns ----------------
def shaft_field(x, y, z):
    a = np.arctan2(x, z); r = np.hypot(x, z); t = (y - .36) / 3.55; q = (y - .36) / .592; k = np.floor(q); f = q - k; R_ = .262 - .045 * t - .012 * t * (1 - t) * -2; n = 20; fl = np.abs(np.sin(a * n / 2)) ** .75; joint = np.exp(-(np.minimum(f, 1 - f) / .018) ** 2)
    off = np.sin(k * 12.9) * .004; return np.hypot(x - off, z - np.cos(k * 7.7) * .004) - (R_ - .021 * (1 - fl) * 0 - .02 * fl - joint * .014)
def column():
    lo, hi = (-.30, .34, -.30), (.30, 3.93, .30); c = Clay(lo, hi, .0062); c.add(Clay.field((-.29, .37, -.29), (.29, 3.90, .29), lambda x, y, z: np.maximum(shaft_field(x, y, z), np.abs(y - 2.135) - 1.765)), .001)
    big = cloud_noise(c.D.shape, .0062 / .13, 4, 3); y = c.ax[1][None, :, None]; q = (y - .36) / .592; f = q - np.floor(q); near = np.exp(-(np.minimum(f, 1 - f) / .13) ** 2); c.D = c.D + np.minimum(np.clip(big - .62 + near * .34, 0, 1) * .11, .034); c.rough(.12, .004, 5); c.rough(.03, .0022, 7, 2)
    rng = random.Random(3)
    for i in range(7): a, y0 = rng.uniform(-1.4, 1.4), rng.uniform(.6, 3.4); pts = [(math.sin(a + k * .09 * math.sin(i + k)) * .25, y0 + k * .07, math.cos(a + k * .09 * math.sin(i + k)) * .25) for k in range(6)]; c.line(pts, .006, -.012)
    me = c.mesh()
    def uv(P, lv):
        p = P[lv]; u = .5 + np.arctan2(p[:, 0], p[:, 2]) / math.tau; t = u.reshape(-1, 3); w = (t.max(1) - t.min(1)) > .5; t[w] = np.where(t[w] < .5, t[w] + 1, t[w]); return np.stack([t.ravel(), (p[:, 1] - .33) / 3.62], 1)
    base = np.array([.50, .47, .43], np.float32); make_clay('column', me, thin(me.copy(), 26000), 'stone', lambda P, N, b: base * (1 - .45 * np.clip(1 - P[:, 1:2] / .9, 0, 1)) * (1 + .1 * np.sin(np.floor((P[:, 1:2] - .36) / .592) * 5.1)), tex=2048, cage=.012, uv=uv)
    st_ = K('stone', 0x7c7368); parts = [(slab_at((0, .095, 0), (.84, .19, .84), seed=1, n=13, rnd=.02, chips=6), st_), (slab_at((0, .255, 0), (.68, .13, .68), seed=2, n=11, rnd=.018, chips=5), wall_stone(1))]
    parts += [(lathe([(.24, .315), (.292, .322), (.308, .345), (.292, .368), (.262, .376), (.258, .392), (.24, .40)], 32), st_), (lathe([(.2, 3.86), (.225, 3.875), (.222, 3.90), (.235, 3.915), (.30, 4.0), (.335, 4.06), (.33, 4.085), (.2, 4.09)], 36), st_), (slab_at((0, 4.16, 0), (.78, .15, .78), seed=5, n=11, chips=5), st_), (slab_at((0, 4.33, 0), (.66, .22, .66), seed=6, n=9), wall_stone(2))]
    make('column_ends', parts, tex=1024)

# ---------------- torch, chains, candles, beams ----------------
def torch():
    iron, br, parts = K('iron', 0x4c4642), K('bronze', 0x9c6e32), []
    parts += [(slab_at((0, -.12, -.105), (.13, .34, .028), n=5, rnd=.008, rough=.002, chips=0), iron)] + [(ball((e * .042, y, -.088), .0115, (1, 1, .7), sub=2), iron) for e in (-1, 1) for y in (-.25, .01)]
    parts += [(curl([(0, -.24, -.095), (0, -.30, -.03), (0, -.25, .025), (0, -.17, .008), (0, -.19, -.03)], [.013, .014, .013, .011, .006], 8, 1, 6), iron), (curl([(0, -.03, -.095), (0, -.05, -.04), (0, -.04, .0)], [.014, .013, .015], 8), iron)]
    parts.append((lathe([(.001, -.40), (.012, -.395), (.024, -.37), (.016, -.345), (.02, -.33), (.026, -.2), (.030, -.05), (.036, .1), (.04, .15)], 20, .10, 10), K('wood', 0x4a2e1a)))
    for y in (-.33, -.17, -.035, .10): parts.append((lathe([(.026, y - .016), (.042, y - .012), (.046, y), (.042, y + .012), (.026, y + .016)], 18), br))
    prof = [(.038, .13), (.05, .145), (.045, .165), (.07, .20), (.105, .255), (.128, .30), (.148, .335), (.150, .348), (.139, .346), (.115, .300), (.085, .262), (.001, .255)]; parts.append((lathe(prof, 32, .09, 14), br)); parts.append((hoop((0, .342, 0), .147, .0085, 48), br))
    for k in range(8): a = k / 8 * math.tau; parts.append((curl([(math.cos(a) * .10, .235, math.sin(a) * .10), (math.cos(a) * .158, .285, math.sin(a) * .158), (math.cos(a) * .172, .36, math.sin(a) * .172), (math.cos(a) * .152, .405, math.sin(a) * .152)], [.010, .010, .007, .001], 7), br))
    rng = random.Random(4)
    for k in range(26): a, r = rng.random() * math.tau, math.sqrt(rng.random()) * .088; hot = rng.random() < .55; parts.append((slab_at((math.cos(a) * r, .318 + rng.random() * .026 - r * .1, math.sin(a) * r), (.05, .035, .04), rng.random() * 3, rng.random() * 3, rng.random(), seed=k, n=2, rnd=.008, rough=.006, chips=2, deep=.012), Tint((1.0, .30 + rng.random() * .25, .05), 'glow') if hot else K('dirt', 0x1a1512)))
    make('torch', parts, tex=1024, glow=1.6)

def chain():
    iron, parts = K('iron', 0x5a5048), []
    def link_(y, turn, r=.0115):
        p = []
        for k in range(25): a = k / 24 * math.tau; x, h = math.cos(a) * .034, math.sin(a) * .034 + (.026 if math.sin(a) > 0 else -.026); p.append((x * math.cos(turn), y + h, x * math.sin(turn)))
        return (tube(p, [r] * 25, 8), iron)
    n = 14
    for i in range(n): parts.append(link_(4.36 - i * .093, (i % 2) * math.pi / 2 + .1 * math.sin(i * 1.7)))
    y = 4.36 - n * .093 - .06; ringp = [(math.cos(k / 40 * math.tau) * .092, y - .045 + math.sin(k / 40 * math.tau) * .092, 0) for k in range(41)]
    vs, fs = lathe([(.082, -.024), (.100, -.026), (.104, 0), (.100, .026), (.082, .024), (.080, 0)], 36); fs = fs[:-2]; m = 72; fs += [((5 * m + k), 5 * m + (k + 1) % m, (k + 1) % m, k) for k in range(m)]; parts += turned([((vs, fs), iron)], math.pi / 2, .35, 0, (0, y - .05, 0))
    parts += [(slab_at((0, y - .15, .0), (.05, .034, .05), n=3, rnd=.007, rough=.002, chips=0), iron), (ball((0, y - .172, 0), .012, sub=2), iron), (slab_at((0, y + .052, 0), (.034, .03, .03), n=3, rnd=.006, rough=.001, chips=0), iron)]
    make('chain', parts, tex=1024)

CANDLES = ((0, 0, .13, .030), (.075, .02, .085, .027), (-.066, .03, .10, .025), (.03, .075, .05, .029), (-.03, -.062, .16, .024))      # x, z, height, radius: the game puts flames on these
def candles():
    parts, wax = [], K('wax', 0xd8c49a); rng = random.Random(9)
    for i, (x, z, h, r) in enumerate(CANDLES):
        def f(t, a, h=h, r=r, x=x, z=z, i=i):
            drip = max(0, noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, i * 4.1)))) * .010 * (1 - abs(t - .35)); wave = .005 * math.sin(a * 3 + i)
            if t < .14: u = t / .14; rr = (r * .97 + drip) * (.04 + .96 * u); return (x + math.sin(a) * rr, h - .012 * (1 - u ** 3) + wave * u * u, z + math.cos(a) * rr)
            y = h * (1 - min(1, (t - .14) / .72)); rr = r * (1 + .10 * (1 - y / h) ** 2) + drip + (.030 * ((t - .80) / .2) ** 2 if t > .80 else 0); return (x + math.sin(a) * rr, max(.0004 + .0046 * min(1, (1 - t) / .14), y + wave * max(0, 1 - (t - .14) / .12)), z + math.cos(a) * rr)
        parts.append((loft(f, 42, 40), wax)); parts.append((curl([(x, h - .014, z), (x + .001, h + .008, z), (x + .004, h + .015, z + .002)], [.0017, .0017, .0012], 6), K('dirt', 0x120c08)))
        for k in range(5):
            a = rng.random() * math.tau; L_ = rng.uniform(.3, .85) * h; q = lambda t: (x + math.sin(a) * (r * 1.04 + .002), h - .002 - L_ * t, z + math.cos(a) * (r * 1.04 + .002)); parts.append((curl([q(0), q(.4), q(.85), q(1)], [.003, .0036, .0048, .0034], 7), wax))
    make('candles', parts, tex=1024, fs=1.2)

def beam():
    parts = [(rock((.32, .30, 8.8), lambda u, v, w: (u * .16 + .012 * math.sin(w * 5), v * .15 + .01 * math.sin(w * 7 + 1), w * 4.4), seed=3, n=17, rnd=.03, rough=.018, chips=5, deep=.04), K('wood', 0x4a3220))]; iron = K('iron', 0x4a4440)
    for z in (-3.6, -1.2, 1.2, 3.6):
        parts.append((slab_at((0, 0, z), (.36, .335, .10), n=4, rnd=.012, rough=.004, chips=0), iron)); parts += [(ball((d * .182, e * .08, z), .018, sub=2), iron) for d in (-1, 1) for e in (-1, 1)]
    make('beam', parts, tex=2048, fs=.7)

# ---------------- the cell door, behind the player ----------------
def door():
    """oak and iron in a stone arch, a barred peephole with torchlight behind it. The wall is at z 0"""
    from machine import cut_plate, moulding, rrect
    rng = random.Random(17); iron, br, parts = K('blackiron', 0x4c4540), K('bronze', 0x8c6230), []; W2, H1, RY = .62, 1.60, .46; top = lambda x: H1 + RY * math.sqrt(max(0, 1 - (x / W2) ** 2))
    for d in (-1, 1):                                                                           # jambs, then a ring of wedges with a big keystone
        y = 0
        for i, hh in enumerate((.42, .36, .44, .38)): w = (.38, .27, .35, .28)[i]; parts.append((slab_at((d * (W2 + .015 + w / 2), y + hh / 2, .10), (w, hh - .014, .30 + .02 * (i % 2)), seed=80 + i + (d > 0) * 5, n=10, rnd=.022, chips=5), wall_stone(i + (d > 0) * 2))); y += hh
    n = 9
    for i in range(n):
        g = .013; a0, a1 = math.pi * i / n + g, math.pi * (i + 1) / n - g; key = i == n // 2; t = .37 if key else .27 + .03 * math.sin(i * 2.7); z0, z1 = -.05, .33 if key else .25 + .015 * math.sin(i * 1.9)
        def put(u, v, w, a0=a0, a1=a1, t=t, z0=z0, z1=z1, key=key): a = (a0 + a1) / 2 - u * (a1 - a0) / 2 * (1 + (.12 * v if key else 0)); r = (v + 1) / 2 * t; return (math.cos(a) * (W2 + .015 + r), H1 + math.sin(a) * (RY + .015 + r * .96), z0 + (z1 - z0) * (w + 1) / 2)
        parts.append((rock(((W2 + t / 2) * (a1 - a0) * .9, t, z1 - z0), put, seed=i + 90, n=10, rnd=.022, chips=5), wall_stone(i + 1)))
    parts.append((slab_at((.02, .045, .30), (1.70, .09, .52), seed=101, n=14, rnd=.018, rough=.008, chips=7, deep=.05), wall_stone(1)))
    parts.append((cut_plate([(-W2 - .06, .05), (W2 + .06, .05)] + [(math.cos(a) * (W2 + .06), H1 + math.sin(a) * (RY + .06)) for a in np.linspace(0, math.pi, 25)], [], .006, .018, .003, 1), K('dirt', 0x050403)))      # the dark between door and frame
    m = 7
    for i in range(m):                                                                          # planks, each a little proud of its neighbour, worn hollow at the foot
        hw = W2 / m; mid = -W2 + hw * (2 * i + 1); z = .048 + rng.uniform(-.006, .008); lift = rng.uniform(.004, .022)
        def plank(u, v, w, mid=mid, hw=hw, z=z, lift=lift): x = mid + u * (hw - .0035); y0 = .094 + lift * (1 + .5 * math.sin(u * 3 + mid * 9)); return (x, y0 + (v + 1) / 2 * (top(x) - .004 - y0), z + w * .026 - .004 * math.exp(-(v + 1) * 6))
        parts.append((rock((2 * hw - .007, 1.9, .052), plank, seed=110 + i, n=22, rnd=.0075, rough=.0030, chips=3, deep=.008), K('wood', rng.choice((0x5a3a22, 0x4e3220, 0x62422a, 0x563624)))))
    def strap(y, x0, x1, h=.036):                                                               # long hinges beaten out into a leaf
        L_ = x1 - x0; q = [(x0, y - h), (x0 + L_ * .74, y - h * .80), (x0 + L_ * .80, y - h * 1.55), (x0 + L_ * .88, y - h * 1.30), (x1, y), (x0 + L_ * .88, y + h * 1.30), (x0 + L_ * .80, y + h * 1.55), (x0 + L_ * .74, y + h * .80), (x0, y + h)]; parts.append((cut_plate(q, [], .070, .090, .005, 2), iron))
        parts.extend([(ball((x0 + L_ * (.06 + .125 * k), y + (.012 if k % 2 else -.012), .091), .0125, (1, 1, .75), 2), iron) for k in range(7)]); parts.append((ball((x0 + L_ * .885, y, .091), .017, (1, 1, .7), 2), br)); parts.append((lathe([(.012, y - .062), (.024, y - .060), (.026, y - .05), (.026, y + .05), (.024, y + .060), (.012, y + .062), (.017, y + .072), (.001, y + .084)], 18, c=(x0 - .012, 0, .082)), iron))
    strap(.36, -.585, .56); strap(1.16, -.585, .56); strap(1.70, -.575, .40, .031)
    # peephole: a frame, four bars, somebody's torch on the other side
    X0, X1, Y0, Y1 = -.135, .135, 1.335, 1.535; parts += [(moulding(rrect(X0, Y0, X1, Y1, .02, 5), [(-.006, .060), (-.006, .100), (.004, .111), (.018, .113), (.030, .106), (.034, .092), (.034, .060)]), iron)]
    parts += [(tube([(x, y, .097 + .0015 * math.sin(y * 60 + x * 9)) for y in np.linspace(Y0 - .004, Y1 + .004, 9)], [.0088] * 9, 9), iron) for x in (-.081, -.027, .027, .081)] + [(tube([(x, 1.435, .103) for x in np.linspace(X0, X1, 9)], [.0072] * 9, 8), iron)] + [(ball((e * .158, y, .100), .0095, (1, 1, .7), 2), iron) for e in (-1, 1) for y in (1.36, 1.51)]
    N_ = 12; vs = [V(X0 + (X1 - X0) * i / N_, Y0 + (Y1 - Y0) * j / N_, .0875) for j in range(N_ + 1) for i in range(N_ + 1)]; parts.append(((vs, [(j * (N_ + 1) + i, j * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i) for j in range(N_) for i in range(N_)]), Tint((1, .5, .1), 'glow')))
    vs = [V(-.60 + 1.20 * i / 30, y, .10) for y in (.0915, .101) for i in range(31)]; parts.append(((vs, [(i, i + 1, i + 32, i + 31) for i in range(30)]), Tint((1, .4, .1), 'glow')))
    # ring pull on a bronze boss, and the lock
    parts += turned([(facing([(.001, .030), (.014, .030), (.024, .022), (.034, .020), (.046, .012), (.052, .012), (.058, .006), (.060, 0), (.001, 0)], 36), br)], 0, 0, 0, (.44, .985, .072)); parts += [(tube([(.44 + math.sin(a) * .058, .932 + math.cos(a) * .058, .104 + .010 * math.cos(a)) for a in np.linspace(0, math.tau, 41)], [.0085] * 41, 10), iron), (ball((.44, .988, .104), .0165, (1.1, .9, .9), 3), br)]
    hole = [(.44 + math.sin(a) * .011, .775 + math.cos(a) * .011) for a in np.linspace(-2.5, 2.5, 14)] + [(.4515, .738), (.4285, .738)]; plate = [(.385, .700), (.44, .680), (.495, .700), (.500, .765), (.490, .820), (.44, .842), (.390, .820), (.380, .765)]; parts += [(cut_plate(plate, [hole], .070, .086, .004, 2), iron), (box((.44, .757, .0725), (.05, .06, .002)), K('dirt', 0x040302))] + [(ball((x, y, .087), .0085, (1, 1, .7), 2), br) for x, y in ((.398, .712), (.482, .712), (.398, .808), (.482, .808))]
    def flame(P, N, C):
        lit = np.clip(1 - np.hypot((P[:, 0] - .03) / .16, (P[:, 1] - 1.40) / .15), 0, 1) ** 1.3; far = np.clip(1 - np.abs(P[:, 0]) / .62, 0, 1) ** .7; low = P[:, 1] < .2; k = np.where(low, far * .55, .05 + lit)[:, None]; return np.array((1.0, .40, .08)) * k + np.array((.0, .32, .20)) * k ** 3
    make('door', parts, tex=2048, fs=1.0, glow=1.7, gpaint=flame)

# ---------------- black-figure pottery ----------------
def art(n):
    """the painted figure from sprites.js as a mask, row 0 at the top"""
    s = open(os.path.join(ROOT, 'sprites.js')).read(); m = re.search(r'"?art%d"?\s*:\s*"data:image/(\w+);base64,([^"]+)"' % n, s); p = os.path.join(TMP, 'art%d.%s' % (n, m.group(1))); open(p, 'wb').write(base64.b64decode(m.group(2)))
    i = bpy.data.images.load(p); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]; return np.clip(a[..., 3] * (1 - a[..., :3].mean(2) * 1.6), 0, 1)
def resize(a, h, w):
    y, x = np.clip((np.arange(h) + .5) / h * a.shape[0] - .5, 0, a.shape[0] - 1.001), np.clip((np.arange(w) + .5) / w * a.shape[1] - .5, 0, a.shape[1] - 1.001); i, j = y.astype(int), x.astype(int); fy, fx = (y - i)[:, None], (x - j)[None]; b = lambda p, q: a[np.minimum(i + p, a.shape[0] - 1)][:, np.minimum(j + q, a.shape[1] - 1)]; return (b(0, 0) * (1 - fy) * (1 - fx) + b(0, 1) * (1 - fy) * fx + b(1, 0) * fy * (1 - fx) + b(1, 1) * fy * fx)
KEYPATH = ((0, 1), (0, 0), (.86, 0), (.86, .80), (.30, .80), (.30, .38), (.58, .38))
def meander(M_, y0, y1, n, on=1.0, wide=.13):
    """a Greek key band across the whole mask"""
    h, w = M_.shape; r0, r1 = int(y0 * h), int(y1 * h); Y, X = np.mgrid[0:r1 - r0, 0:w].astype(np.float32); u = (X / w * n) % 1; v = Y / (r1 - r0); d = np.full(u.shape, 9., np.float32)
    for (ax, ay), (bx, by) in zip(KEYPATH, KEYPATH[1:]): t = np.clip(((u - ax) * (bx - ax) + (v - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); d = np.minimum(d, np.maximum(np.abs(u - ax - t * (bx - ax)), np.abs(v - ay - t * (by - ay))))
    d = np.minimum(d, np.abs(v - 1) + 0 * u); d = np.minimum(d, np.where(u > .86, np.abs(v - 1), 9)); M_[r0:r1][d < wide / 2] = on
def pot_mask(kind_, W_=2048, H_=1024):
    """glaze mask for a pot, unrolled: row 0 is the lip"""
    m = np.zeros((H_, W_), np.float32); band = lambda a, b, v=1.0: m.__setitem__(slice(int(a * H_), int(b * H_)), v); U = np.arange(W_) / W_
    if kind_ == 'amphora':
        band(0, .17); band(.17, .33, 0)
        for k in range(26): x = (U * 26 - k) % 26; q = np.abs(x - .5) < .30; m[int(.185 * H_):int(.30 * H_)][:, q] = 1                      # tongues on the shoulder
        band(.325, .34); meander(m, .352, .40, 26); band(.412, .424)
        for k, a in ((0, 0), (1, 1), (2, 0), (3, 1)):
            q = resize(art(a), int(.34 * H_), int(.215 * W_)); x0, y0 = int((k / 4 + .018) * W_), int(.432 * H_); m[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = np.maximum(m[y0:y0 + q.shape[0], x0:x0 + q.shape[1]], (q > .4))
        band(.775, .79); band(.80, .83);
        for k in range(22): r = np.arange(int(.835 * H_), int(.93 * H_)); t = (r - r[0]) / len(r); x = np.abs((U * 22 - k - .5 + 11) % 22 - 11); m[r[0]:r[-1] + 1] = np.maximum(m[r[0]:r[-1] + 1], (x[None] < .42 * t[:, None]))
        band(.93, 1)
    return m
def pottery(name, mask, planar=None, ruin=1.0):
    """registers a material: clay with black glaze painted through a mask"""
    if name in KINDS: return
    h, w = mask.shape; i = bpy.data.images.new(name, w, h); i.colorspace_settings.name = 'Non-Color'; p = np.ones((h, w, 4), np.float32); p[..., 0] = p[..., 1] = p[..., 2] = mask; i.pixels.foreach_set(p[::-1].ravel()); i.pack()
    def f(g):
        P = g.P
        if planar: x0, y0, sx, sy = planar; x, y, z = g.sep(g.new('ShaderNodeTexCoord').outputs['Object']); uv = g.comb((x - x0) / sx, (z - y0) / sy, 0.0)
        else: x, y, z = g.sep(g.G); uv = g.comb(g.m('ARCTAN2', z, y) / math.tau + .5, 1.0 - g.along, 0.0)
        t = g.new('ShaderNodeTexImage', image=i, extension='REPEAT'); g.put(t.inputs[0], uv); n1, n2 = g.noise(P, 9, 5), g.noise(P, 70, 5); wear = g.ramp(g.noise(P, 13, 7, .7) + g.edge * .4, .66, .72) * ruin; m = g.ramp(S(g, t.outputs[0]) if False else g.sep(t.outputs[0])[0], .35, .65) * (1 - wear * .9)
        w_ = g.addv(P, g.scale(g.noise3(P, 12), .03)); crk = g.ramp(g.vor(w_, 5.5, 'DISTANCE_TO_EDGE'), .012, .003) * g.ramp(g.noise(P, 4, 2), .5, .56) * ruin; clay_ = g.scale(g.lin(0xb8602c), .6 + .6 * n1 + (n2 - .5) * .35); c = g.mix(m, clay_, g.scale(g.lin(0x17110f), .6 + n1)); c = g.mix(crk * .9, c, g.lin(0x0c0705)); c = g.mix(g.cav * .75, c, g.lin(0x140a06)); c = g.mix(g.edge * .3, c, g.scale(clay_, 1.5))
        return c, .66 - m * .44 + n2 * .16 + crk * .2, 0.0, m * .0007 - crk * .0022 - wear * .0004 + (n2 - .5) * .0008 + (g.noise(P, 17, 2) - .5) * .003
    KINDS[name] = (f, {'round': .003})
AMPH = [(.001, .012), (.09, .010), (.112, .004), (.118, .018), (.108, .034), (.075, .055), (.08, .078), (.12, .118), (.17, .175), (.21, .24), (.234, .31), (.238, .37), (.225, .43), (.19, .48), (.14, .515), (.105, .545), (.095, .59), (.098, .625), (.125, .642), (.152, .650), (.156, .668), (.150, .684), (.128, .688), (.108, .676), (.098, .64), (.09, .60)]
def finer(prof, k=4):
    p, _ = spline([(r, y, 0) for r, y in prof], [0] * len(prof), k); return [(max(.001, a[0]), a[1]) for a in p]
def amphora(k, c, mat_, handles=True):
    vs, fs = lathe([(r * k, y * k) for r, y in finer(AMPH)], 40, c=c); vs2, n = vs, 80; rows = len(vs) // n; order = [r for r in range(rows - 1, -1, -1)]; vs = [vs2[r * n + j] for r in order for j in range(n)]; parts = [((vs, [f[::-1] for f in fs[:-2]]), mat_)]                       # lip first, to match the mask
    if handles:
        for d in (-1, 1): parts.append((curl([(c[0] + d * .100 * k, c[1] + .625 * k, c[2]), (c[0] + d * .175 * k, c[1] + .650 * k, c[2]), (c[0] + d * .222 * k, c[1] + .57 * k, c[2]), (c[0] + d * .196 * k, c[1] + .475 * k, c[2])], [.020 * k, .021 * k, .020 * k, .026 * k], 10, .7, 6), K('glaze', 0x1c1512)))
    return parts
def pots():
    pottery('pot_amphora', pot_mask('amphora')); rng = random.Random(8); parts = amphora(.95, (0, 0, 0), K('pot_amphora', 0xffffff)); parts2 = []
    prof = np.array(finer(AMPH, 8)); k0 = int(np.argmax(prof[:, 1] > .085)); n, up_, down = 96, 26, 22; cx, cz = .47, .12                                                  # a smashed one
    at_ = [.03, .16, .21, .33, .40, .52, .66, .72, .83, .93]; hs = [.248, .262, .205, .150, .178, .118, .108, .165, .142, .232]; lim = np.interp(np.arange(n) / n, [at_[-1] - 1] + at_ + [at_[0] + 1], [hs[-1]] + hs + [hs[0]])
    tl = np.array([np.interp(l, prof[k0:, 1][:int(np.argmax(prof[k0:, 1] > .30))], np.arange(k0, k0 + int(np.argmax(prof[k0:, 1] > .30)))) for l in lim]); ix = np.arange(len(prof)); outer, inner = [], []
    pt = lambda t, off, j: (lambda r, y, a: V(cx + math.cos(a) * max(.002, r - off), y + off * .35, cz + math.sin(a) * max(.002, r - off)))(float(np.interp(t, ix, prof[:, 0])), float(np.interp(t, ix, prof[:, 1])), j / n * math.tau)
    for r in range(k0 + 1): outer += [pt(r, 0, j) for j in range(n)]
    for r in range(1, up_): outer += [pt(k0 + (tl[j] - k0) * r / (up_ - 1), 0, j) for j in range(n)]
    for r in range(down): inner += [pt(k0 + (tl[j] - k0) * (1 - r / (down - 1)), .013, j) for j in range(n)]
    ringf = lambda m: [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m - 1) for j in range(n)]; rows = k0 + up_; rim = [outer[(rows - 1) * n + j] for j in range(n)] + inner[:n]
    parts += [((outer, ringf(rows)), K('clay', 0xa85a2c)), ((inner, ringf(down) + [tuple(range((down - 1) * n, down * n))]), K('clay', 0x7c4422)), ((rim, ringf(2)), K('clay', 0xb4683a))]
    for k in range(13):
        x, z, a, s = .47 + rng.uniform(-.30, .36), .20 + rng.uniform(-.12, .26), rng.random() * 6.3, rng.uniform(.045, .095); pts = [(math.cos(a + q) * s * w, math.sin(a + q) * s * w) for q, w in ((0, 1), (1.3, .7), (2.4, 1.05), (3.6, .75), (4.9, .95))]; vs, fs = [], []; m = len(pts)
        for lev in (0, 1):
            for r in (1.0, .55, .0001): vs += [V(x + px_ * r, .008 + lev * .011 + .020 * (1 - r * r) * s / .07, z + pz * r) for px_, pz in pts]
        for lev in (0, 1):
            for r in (0, 1): o = (lev * 3 + r) * m; fs += [((o + j), o + (j + 1) % m, o + m + (j + 1) % m, o + m + j) for j in range(m)]
        fs += [(j, (j + 1) % m, 3 * m + (j + 1) % m, 3 * m + j) for j in range(m)]; parts.append(((vs, fs), K('glaze', 0x1c1512) if k % 3 == 0 else K('clay', (0xa85a2c, 0x94502a, 0xb8683a)[k % 3])))
    make('pots', parts, tex=2048)

def plaque(n):
    """a cracked votive panel: black figures on fired clay in a stone frame"""
    W_, H_ = 768, 1024; m = np.zeros((H_, W_), np.float32); m[:int(.030 * H_)] = 1; m[-int(.030 * H_):] = 1; meander(m, .042, .092, 9); meander(m, .908, .958, 9); m[int(.104 * H_):int(.112 * H_)] = 1; m[int(.888 * H_):int(.896 * H_)] = 1; q = resize(art(n), int(.80 * H_), int(.94 * W_)); y0, x0 = int(.10 * H_), int(.03 * W_); m[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = np.maximum(m[y0:y0 + q.shape[0], x0:x0 + q.shape[1]], (q > .4)); m[:, :int(.018 * W_)] = 1; m[:, -int(.018 * W_):] = 1
    pottery('plaque_paint%d' % n, m, planar=(-.5, -.667, 1.0, 1.333)); parts = [(rock((1.0, 1.333, .05), lambda u, v, w: (u * .5, v * .6665, w * .025), seed=n, n=15, rnd=.008, rough=.004, chips=3, deep=.016), K('plaque_paint%d' % n, 0xffffff))]; fr = .105
    for i, (x, y, sx, sy) in enumerate(((0, .667 + fr / 2, 1.0 + fr * 2, fr), (0, -.667 - fr / 2, 1.0 + fr * 2, fr), (-.5 - fr / 2, 0, fr, 1.36), (.5 + fr / 2, 0, fr, 1.36))): parts.append((slab_at((x * .985, y * .985, .012), (sx + .012, sy + .012, .11), seed=i + n * 7, n=11, rnd=.014, rough=.006, chips=4, deep=.03), wall_stone(i + n)))
    for sx in (-1, 1):
        for sy in (-1, 1): parts.append((lathe([(.001, .022), (.012, .021), (.021, .012), (.024, 0), (.001, 0)], 14), K('iron', 0x4c4642))); g = parts.pop(); parts += turned([g], math.pi / 2, 0, 0, (sx * (.5 + fr / 2), sy * (.667 + fr / 2), .066))
    make('plaque%d' % n, parts, tex=2048)

def build(part):
    {'arch': arch, 'bars': bars, 'bones': bones, 'column': column, 'torch': torch, 'chain': chain, 'candles': candles, 'beam': beam, 'door': door, 'pots': pots, 'plaque0': lambda: plaque(0), 'plaque1': lambda: plaque(1)}[part]()
