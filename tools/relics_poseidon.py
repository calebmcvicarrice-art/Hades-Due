# Poseidon's relics: sea shell, tide, whirlpool, pearl, kraken arm.
import kit
from kit import *
from shapes import *
from symbols import lump, hoopish, band

DEEP, SEA, LITE, FOAM = hexc(0x06224e), hexc(0x1260a4), hexc(0x38c4cc), hexc(0xf4fbff)
AU, ROCK, SAND = K('gold', 0xeab040), K('mossy', 0x6c7480), K('stone', 0xd2b888)
E, Pa = Clay.ell, Clay.path

# ---------------- water that shows which way it runs ----------------
def sea(name, flow):
    """flow(g, x, y, z) gives texture coordinates that change slowly along the current and fast across it. A red-ish tint means foam"""
    @kind(name, round=.002)
    def _(g):
        x, y, z = g.sep(g.new('ShaderNodeTexCoord').outputs['Object']); q = flow(g, x, y, z); P = g.P; w = g.addv(q, g.scale(g.noise3(P, 9, 3), .9)); st = g.noise(w, 1.0, 6, .62); fine = g.noise(w, 3.4, 4, .6); fo = g.ramp(g.sep(g.tint)[0], .10, .85)
        lace = g.ramp(g.vor(g.addv(P, g.scale(g.noise3(P, 13, 3), .055)), 17, 'DISTANCE_TO_EDGE'), .060, .012) * g.ramp(g.noise(P, 7, 3), .44, .60); k = g.sat(g.ramp(st + (fine - .5) * .35 + fo * .42, .60, .70) * .9 + lace * (.04 + fo * .8))
        c = g.scale(g.tint, .42 + 1.15 * st); c = g.mix(g.ramp(st, .52, .38) * .45, c, g.scale(g.tint, .38)); c = g.mix(g.cav * .45, c, g.scale(g.tint, .30)); c = g.mix(k, c, g.lin(0xeef9ff)); return c, .06 + k * .50 + (1 - k) * g.noise(P, 40, 3) * .10, 0.0, (st - .5) * .0085 + (fine - .5) * .0016 + k * .0010
sea('tidewater', lambda g, x, y, z: g.comb(x * 9, y * 95, z * 9))
TILT = .52
def spiral(g, x, y, z):                                                       # the funnel is tipped towards us, so tip the coordinates back
    y = y; z = z - .012; c_, s_ = math.cos(TILT), math.sin(TILT); up = z * c_ + y * -s_; dp = z * s_ + y * c_; r = g.hi(g.m('SQRT', x * x + dp * dp), .006); a = g.m('ARCTAN2', dp, x); ph = a * 3.0 + g.m('LOGARITHM', r, math.e) * 5.5; return g.comb(g.sin(ph) * 6.5, g.sin(ph + math.pi / 2) * 6.5, r * 9)
sea('whirlwater', spiral)
sea('poolwater', lambda g, x, y, z: g.comb(x * 26, y * 34, z * 30))

def froth(c, pts, rng, lo=.0050, hi=.0105, k=.0030):
    for p in pts: r = rng.uniform(lo, hi); c.add(E(tuple(p), (r * 1.2, r * .9, r * 1.15)), k)
def drops(pts, rng, lo=.0013, hi=.0042): return [(ball(p, rng.uniform(lo, hi), (1, rng.uniform(1, 1.7), 1), 2), K('water', 0xc8ecf6)) for p in pts]
def pool(rx, rz, y=-.216, h=.020, c=(0, 0), seed=0, rows=30, n=120, wob=.10):
    """a round patch of sea to stand things in"""
    def f(t, a):
        k = 1 + wob * noise.noise(Vector((math.sin(a) * 1.6 + seed, math.cos(a) * 1.6, 3))) + wob * .45 * noise.noise(Vector((math.sin(a) * 4, math.cos(a) * 4, seed))); u = min(1, t / .86); r = math.sin(u * math.pi / 2) if t < .86 else 1 - .10 * (t - .86) / .14; hh = .0045 + h * (1 - u ** 7) if t < .86 else .0045 - .0040 * (t - .86) / .14
        x, z = math.sin(a) * rx * r * k, math.cos(a) * rz * r * k; return (c[0] + x, y + (hh + (.0040 * math.sin(math.hypot(x * 1.0, z * 1.4) * 150 + seed) + .0050 * noise.noise(Vector((x * 26, z * 26, seed)))) * (1 - u ** 4) if t < .86 else 0), c[1] + z)
    return loft(f, rows, n)
def branch(c, p, way, r, n, rng, k=.0028):
    """coral that keeps forking"""
    p, way = Vector(p), Vector(way); q = p + way; c.add(Pa([p, p.lerp(q, .5) + Vector((way.y, -way.x, 0)) * rng.uniform(-.16, .16), q], [r, r * .86, r * .80], 3), k)
    if not n: c.add(E(tuple(q), r * 1.02), k); return
    for s in (-1, 1): a = s * rng.uniform(.38, .66); branch(c, q, Vector((way.x * math.cos(a) - way.y * math.sin(a), way.x * math.sin(a) + way.y * math.cos(a), way.z + rng.uniform(-.013, .013))) * rng.uniform(.68, .84), r * .80, n - 1, rng, k)
def starfish(c0, r, col, face=(0, 0, 1), turn=0.0):
    c = Clay((-1.15, -1.15, -.3), (1.15, 1.15, .45), .034); c.add(E((0, 0, .06), (.36, .36, .19)), .1)
    for k in range(5): a = k / 5 * math.tau + math.pi / 2; d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); c.add(Pa([d * .1 + Vector((0, 0, .07)), d * .5 + s * .03 + Vector((0, 0, .09)), d * .82 - s * .02 + Vector((0, 0, .05)), d * 1.02 + s * .06 + Vector((0, 0, .03))], [.27, .20, .125, .055], 5, (1, 1, .72)), .12)
    for k in range(5):
        a = k / 5 * math.tau + math.pi / 2; d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0))
        for t in np.arange(.12, .98, .115):
            for e in ((0,) if t > .75 else (-.09 * (1 - t), 0, .09 * (1 - t))): q = c.snap(d * t + s * e, (0, 0, 1), .5, 0); c.add(E(q, .034 * (1.1 - t * .5)), .02)
    g = geo_of(thin(c.mesh(), 3200)); f = Vector(face).normalized(); u = Vector((0, 1, 0)) if abs(f.y) < .9 else Vector((0, 0, -1)); u = (u - f * u.dot(f)).normalized(); w = u.cross(f); m = lambda p: Vector(c0) + (w * (p.x * math.cos(turn) - p.y * math.sin(turn)) + u * (p.x * math.sin(turn) + p.y * math.cos(turn)) + f * p.z) * r; return ([V(*m(T(v))) for v in g[0]], g[1]), col
def reef(spots, seed, y=-.2165, col=ROCK, tris=9000, vox=.0024):
    """a lump of sea rock, flat underneath"""
    P = np.array([s[:3] for s in spots]); R = max(s[3] for s in spots); c = Clay(tuple(P.min(0) - R * 1.5), tuple(P.max(0) + R * 1.4), vox)
    for x, y0, z, r in spots: c.add(E((x, y0, z), (r * 1.15, r * .85, r)), .012)
    c.rough(.040, .0110, seed, 5); c.cut(Clay.slab((0, y - .05, 0), (.6, .05, .6), .002), .002); return c, tris, col

# ---------------- a queen conch in a bed of coral ----------------
def shell():
    rng = random.Random(3); turns, th0 = 6, .18; c = Clay((-.150, -.222, -.140), (.195, .222, .150), .0020); M = Vector((.052, -.056, .052))
    def W(t): g = math.exp(.0815 * (t - turns * math.tau)); return Vector((math.cos(t + th0) * .060 * g, .212 - .232 * g, math.sin(t + th0) * .060 * g)), .078 * g
    for k in range(turns): q = [W(t) for t in np.linspace(k * math.tau, (k + 1) * math.tau, 15 if k < 3 else 24)]; c.add(Pa([a for a, _ in q], [b for _, b in q], 1), .003 if k < 5 else .006)
    for i, t in enumerate(np.arange(2.2 * math.tau, 5.92 * math.tau, math.tau / 8.5)):                                                      # blunt horns along the shoulder
        p, r = W(t); o = Vector((p.x, 0, p.z)).normalized(); u = Vector((0, 1, 0)); c.add(Pa([p + o * r * .50 + u * r * .40, p + o * r * .98 + u * r * .66, p + o * r * 1.30 + u * r * .92], [r * .42, r * .27, r * .07], 3), r * .30)
    c.add(Pa([(.006, .0, .004), (.006, -.05, .008), (.010, -.10, .010), (.018, -.150, .014), (.034, -.202, .024)], [.066, .061, .045, .026, .012], 6), .030)
    R1 = lambda ph: .080 + .020 * np.cos(ph - .35) + .0026 * np.sin(ph * 10); zs = lambda ro: M.z - .030 + .62 * np.clip(ro - .030, 0, 1) - 4.0 * np.clip(ro - .070, 0, 1) ** 2; loc = lambda x, y: (np.arctan2(y - M.y, x - M.x), np.hypot(x - M.x, (y - M.y) * .64))
    def lip(x, y, z): ph, ro = loc(x, y); r1 = R1(ph); th = .0048 + .0042 * np.exp(-((ro - r1 + .006) / .009) ** 2); return np.maximum(np.maximum(np.abs(z - zs(ro)) * .90 - th, (ro - r1) * .72), np.maximum(.026 - ro, (np.abs(ph - .05) - 1.62) * ro * .6))
    c.add(Clay.field((M.x - .055, M.y - .160, M.z - .06), (M.x + .122, M.y + .160, M.z + .06), lip), .012); c.cut(E((M.x + .002, M.y + .004, M.z + .012), (.0310, .0950, .0640), (0, .25, .10)), .010)
    c.add(Pa([(.022, .020, .052), (.014, -.040, .058), (.016, -.105, .046), (.030, -.180, .034)], [.0060, .0120, .0110, .0070], 6), .016)
    X, Y, Z = np.meshgrid(*c.ax, indexing='ij', sparse=True); ph, ro = loc(X, Y); hole = ((X - M.x) / .042) ** 2 + ((Y - M.y) / .106) ** 2 + ((Z - M.z - .012) / .070) ** 2; front = (ro < R1(ph) + .004) & (np.abs(ph - .05) < 1.7) & (Z > zs(ro) - .001); smooth_ = np.where((hole < 1.25) | front, 0.0, 1.0)
    ang = np.arctan2(Z, X); c.D += (smooth_ * (.00075 * np.sin((Y + ang * .0040) * 760) + .00055 * np.sin(ang * 34 + Y * 60))).astype(np.float32); c.rough(.030, .0010, 2, 3); vs, fs = lump(c, 40000)
    def edge(p):
        """how deep inside the pink part a point is"""
        ph, ro = loc(p.x, p.y); h = 1 - math.sqrt(((p.x - M.x) / .036) ** 2 + ((p.y - M.y) / .101) ** 2 + ((p.z - M.z - .010) / .066) ** 2); l = min((R1(ph) - ro) * 14, (1.66 - abs(ph - .05)) * 1.2, (p.z - zs(ro)) * 60); g = min((p.x - .002 - .16 * abs(p.y + .056)) * 26, (M.x + .01 - p.x) * 30, (p.z - .030) * 40, (.040 - p.y) * 20); return max(h, l, g)
    pink = lambda p: edge(p) > 0
    out = {True: ([], [], {}), False: ([], [], {})}; T_ = [T(v) for v in vs]
    for f in fs:
        g = out[bool(pink(sum((T_[i] for i in f), Vector()) / len(f)))]; q = []
        for i in f:
            if i not in g[2]: g[2][i] = len(g[0]); g[0].append(vs[i])
            q.append(g[2][i])
        g[1].append(tuple(q))
    ln = .40; co, si = math.cos(ln), math.sin(ln); off = Vector((.012, .016, .0)); s = place([((out[False][0], out[False][1]), K('shell', 0xf6e2bc)), ((out[True][0], out[True][1]), K('nacre', 0xffa49a))], -ln, off)
    c2, tr, col = reef([(0, -.206, .0, .066), (-.075, -.210, .018, .040), (.080, -.210, .012, .042), (.03, -.212, .05, .034), (-.035, -.212, -.045, .036), (.055, -.2, -.045, .040)], 5); s.append((lump(c2, tr), col)); hue = (K('coral', 0xe8482c), K('coral', 0xf0a030), K('coral', 0xb8306c))
    for (x, z, way, r, n), h in zip(((-.112, -.004, (-.018, .058, 0), .0118, 3), (.122, -.014, (.012, .060, -.004), .0112, 3), (-.078, .052, (-.012, .030, .006), .0080, 2), (.092, .050, (.008, .028, .006), .0078, 2), (.035, -.062, (.010, .060, -.004), .0105, 3)), (hue[0], hue[2], hue[1], hue[0], hue[1])): q = Clay((x - .125, -.215, z - .055), (x + .125, .045, z + .055), .0021); branch(q, (x, -.200, z), way, r, n, rng); q.rough(.012, .0009, 3, 2); s.append((lump(q, 5200 if n > 2 else 2600), h))
    s += [starfish((-.030, -.176, .072), .034, K('coral', 0xf07a28), (-.1, .72, .72), .3), (blob((.058, -.182, .066), .019, 3, .06, 3, 4, (1.2, .85, 1)), K('coral', 0x3aa890))]; s += [(ball((x, -.2125, z), r, (1.1, .8, 1), 3), K('nacre', 0xf4ece0)) for x, z, r in ((-.120, .064, .0050), (.120, .072, .0044), (.012, .094, .0052))]
    def paint(p, c):
        k_ = kind_of(c); q = p - off; q = Vector((q.x * co - q.y * si, q.x * si + q.y * co, q.z))
        if k_ == 'shell': a = math.atan2(q.z, q.x); fl = noise.noise(Vector((a * 1.5, q.y * 22, 1))) + .45 * noise.noise(Vector((a * 4.5, q.y * 11, 5))) + .20 * math.sin(q.y * 95 + a); return mix(mix(mix(c, (.72, .36, .15), clamp(fl * 2.1 + .02) * .88), (.98, .92, .80), clamp((q.y - .15) * 14)), (1.0, .74, .62), clamp(1 + edge(q) * 5) * .9)
        if k_ == 'nacre' and p.y > -.19: k = edge(q); d = 1 - math.sqrt(((q.x - M.x) / .036) ** 2 + ((q.y - M.y) / .101) ** 2 + ((q.z - M.z - .010) / .066) ** 2); return mix(mix(c, (1.0, .74, .62), clamp(1 - k * 3.2)), (.88, .24, .36), clamp(d * 2.4 + (M.z - .004 - q.z) * 16))
        return c
    relic('shell', s, paint, fit=(.50, .50), tex=1536)

# ---------------- a breaker caught at the moment it falls ----------------
def tide():
    rng = random.Random(8); prof = [(-.205, -.205), (-.196, -.150), (-.170, -.070), (-.126, .022), (-.064, .108), (.016, .166), (.104, .180), (.176, .150), (.212, .098), (.208, .068), (.192, .078), (.160, .116), (.106, .128), (.050, .100), (.012, .038), (.000, -.040), (.018, -.108), (.074, -.150), (.146, -.170), (.196, -.188), (.200, -.205)]; q = np.array(spline([(x, y, 0) for x, y in prof], [0] * len(prof), 9)[0])[:, :2]; s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); N = 190; t_ = np.linspace(0, s_[-1], N); Q = np.stack([np.interp(t_, s_, q[:, 0]), np.interp(t_, s_, q[:, 1])], 1); Wd = .140; q = np.array(spline([(x, y, 0) for x, y in ((-.205, -.205), (-.198, -.160), (-.172, -.105), (-.130, -.050), (-.080, -.022), (-.030, -.030), (.010, -.066), (.040, -.110), (.080, -.146), (.130, -.168), (.190, -.188), (.200, -.205))], [0] * 12, 9)[0])[:, :2]; s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); t_ = np.linspace(0, s_[-1], N); Q2 = np.stack([np.interp(t_, s_, q[:, 0]), np.interp(t_, s_, q[:, 1])], 1); ease = lambda v: (lambda k: k * k * (3 - 2 * k))(clamp(v)); curlk = lambda z: ease((.98 - z) / .85) * ease((z + 1.12) / .62)
    def at(i, z):
        """profile point i at depth z (-1..1): the peak stands in the middle and sinks into the sea at both ends"""
        i = min(N - 1, max(0, i)); g = lambda A: np.array([np.interp(i, np.arange(N), A[:, 0]), np.interp(i, np.arange(N), A[:, 1])]); w_ = curlk(z); x, y = g(Q) * w_ + g(Q2) * (1 - w_); up = clamp((y + .205) / .37); h = max(0, 1 - abs(z) ** 7) ** .5; y2 = -.205 + (y + .205) * h; x2 = x * (.86 + .14 * h) + (-.035 * z * z + .010 * math.sin(z * 9)) * up
        w = .0026 * math.sin(z * 34 + 3 * noise.noise(Vector((i * .02, z * 3, 1)))) * up + .0070 * noise.noise(Vector((x2 * 11, y2 * 11, z * 2.2))); return Vector((x2 + w * .7, y2 + w * .8, z * Wd))
    cols = 88; Z = [-1 + 2 * k / cols for k in range(cols + 1)]; ring = [V(*at(i, z)) for z in Z for i in range(N)]; fs = [(a * N + i, a * N + (i + 1) % N, (a + 1) * N + (i + 1) % N, (a + 1) * N + i) for a in range(cols) for i in range(N)] + [tuple(range(N))[::-1], tuple(range(cols * N, (cols + 1) * N))]
    e = [((ring, fs), K('tidewater', 0x1260a4)), (pool(.225, .150, h=.026, c=(.004, .0), seed=2), K('poolwater', 0x1260a4))]; lipi = int(np.argmin(np.hypot(Q[:, 0] - .190, Q[:, 1] - .064))); top_ = int(np.argmin(np.hypot(Q[:, 0] - .024, Q[:, 1] - .156)))
    c = Clay((-.20, -.225, -.175), (.245, .235, .175), .0024); pts = []
    for k in range(380):
        z = rng.uniform(-.92, .88)
        if rng.random() > .25 + curlk(z): continue
        i = lipi - abs(rng.gauss(0, 1)) * (lipi - top_) * .42; p = at(max(top_ - 14, i), z); pts.append(p + Vector((rng.uniform(-.003, .005), rng.uniform(-.002, .005), rng.uniform(-.004, .004))))
    froth(c, pts, rng, .0048, .0098, .0040)
    for k in range(23):                                                                                                       # claws of spray hanging off the lip
        z = -.86 + 1.45 * k / 22 + rng.uniform(-.02, .02); p = at(lipi, z); L_ = rng.uniform(.026, .052) * curlk(z); d = Vector((.20 + rng.uniform(-.15, .15), -1, rng.uniform(-.25, .25))).normalized(); hook = Vector((-.55, .10, 0)); c.add(Pa([p + Vector((-.006, .010, 0)), p + d * L_ * .45 + Vector((.006, 0, 0)), p + d * L_ * .85, p + d * L_ + hook * L_ * .35], [.0105, .0074, .0046, .0014], 5), .005)
        for _ in range(3): r = rng.uniform(.0026, .0050); c.add(E(tuple(p + d * L_ * rng.uniform(.5, 1.1) + Vector((rng.uniform(-.010, .010), 0, rng.uniform(-.008, .008)))), r), .002)
        if k % 2: q0 = at(lipi - 26, z); c.add(Pa([q0, q0 + Vector((.012, .014, 0)), q0 + Vector((.030, .010, .003))], [.0075, .0052, .0012], 4), .004)
    ring_ = []                                                                                                               # froth where it meets the sea
    for k in range(420):
        if k % 3 == 0: ring_.append(Vector((rng.gauss(.150, .030), -.186 + rng.uniform(-.006, .016), rng.gauss(0, .062))))
        elif k % 3 == 1: z = rng.uniform(-1, 1); x = at(2, z).x; ring_.append(Vector((x - .006 + rng.gauss(0, .006), -.194 + rng.uniform(-.004, .008), z * Wd * 1.02)))
        else: a = rng.uniform(-1.0, 1.0); s0 = 1 if rng.random() < .5 else -1; x = rng.uniform(-.13, .17); ring_.append(Vector((x, -.192 + rng.uniform(-.004, .007), s0 * (Wd * .96 + rng.gauss(0, .006)) * (1 - .25 * abs(x) / .2))))
    froth(c, [p for p in ring_ if abs(p.x) < .222 and abs(p.z) < .16], rng, .0050, .0110, .0050); c.rough(.014, .0010, 4, 2); e.append((lump(c, 42000), K('foam', 0xf4fbff)))
    e += drops([at(rng.uniform(top_, lipi + 4), rng.uniform(-.8, .4)) + Vector((rng.uniform(-.01, .045), rng.uniform(.012, .055), rng.uniform(-.02, .02))) for _ in range(80)] + [Vector((rng.uniform(.10, .23), rng.uniform(-.17, -.08), rng.uniform(-.09, .09))) for _ in range(22)], rng)
    def paint(p, c):
        k_ = kind_of(c)
        if k_ == 'tidewater':
            q = Vector((p.x, p.y, p.z)); k = clamp((q.y + .205) / .36); hollow = clamp((q.x + .02) * 9) * clamp((q.y + .10) * 5); col = mix(DEEP, SEA, clamp(k * 1.9)) if k < .52 else mix(SEA, LITE, clamp((k - .52) * 2.3)); col = mix(col, LITE, hollow * .45); return Tint(mix(col, FOAM, clamp((q.y - .118 + noise.noise(q * 26) * .040) * 17) * .9), k_)
        if k_ == 'poolwater': d = math.hypot(p.x / .225, p.z / .150); return Tint(mix(mix(SEA, DEEP, clamp(.3 + noise.noise(p * 14))), LITE, clamp((d - .72) * 2.4) * .8), k_)
        return c
    relic('tide', turned(e, 0, -.46, 0), lambda p, c: paint(Euler((0, .46, 0), 'XYZ').to_matrix() @ p, c) if kind_of(c) != 'foam' else c, fit=(.50, .50), tex=1536)

# ---------------- a little warship ----------------
def trireme(k=1.0):
    """about 1.2 long, bow towards +x"""
    wood, dk, red = K('wood', 0x8a5228), K('wood', 0x5a3216), K('cloth', 0xb82418); c = Clay((-.62, -.20, -.18), (.66, .42, .18), .0105); pts = [(-.52, .10, 0), (-.40, -.01, 0), (-.18, -.055, 0), (.10, -.060, 0), (.34, -.030, 0), (.48, .02, 0)]; c.add(Pa(pts, [.030, .078, .112, .114, .078, .026], 7, (1, .92, 1)), .02).cut(Clay.slab((0, .16, 0), (.42, .125, .3), .01), .01)
    c.cut(Pa([(-.36, .055, 0), (-.18, .035, 0), (.10, .03, 0), (.32, .05, 0)], [.045, .085, .088, .045], 6, (1, .6, 1)), .008); c.add(Pa([(.44, -.045, 0), (.56, -.060, 0), (.63, -.058, 0)], [.036, .026, .010], 5), .015); c.add(Pa([(-.46, .08, 0), (-.56, .20, 0), (-.54, .33, 0), (-.44, .37, 0), (-.40, .32, 0)], [.034, .030, .026, .020, .010], 6, (1, 1, .7)), .012); c.add(Pa([(.42, .02, 0), (.50, .13, 0), (.55, .22, 0)], [.030, .026, .014], 5), .012)
    p = [(lump(c, 5200), wood)]
    for d in (-1, 1): p.append((curl([(-.42, .070, d * .058), (-.18, .045, d * .112), (.10, .045, d * .114), (.34, .062, d * .070), (.46, .10, d * .014)], [.011] * 5, 7), AU)); p += [(ball((.375, .0, d * .060), .026, (1, .8, .5), 3), K('paint', 0xf4ead0)), (ball((.380, .0, d * .073), .012, (1, 1, .5), 2), K('glaze', 0x0a0806))]; p += [(tube([(x, .035, d * .105), (x - .07, -.085, d * .255)], [.0065, .0065], 6), dk) for x in np.linspace(-.27, .24, 9)] + [(ball((x - .078, -.098, d * .270), .020, (.7, 1.3, .4), 2), dk) for x in np.linspace(-.27, .24, 9)]
    p += [(tube([(-.36 + .72 * i / 1, .032, 0) for i in (0, 1)], [.050, .050], 10, .35), dk), (tube([(.02, .02, 0), (.02, .62, 0)], [.015, .011], 9), dk), (tube([(.02, .565, -.225), (.02, .565, .225)], [.011, .011], 8), dk), (ball((.02, .635, 0), .022, sub=2), AU)]
    for i in range(6): v0, v1 = i / 6, (i + 1) / 6; p.append((grid_shell(lambda u, v, v0=v0, v1=v1: (lambda w: Vector((.035 + .115 * math.sin(u * math.pi * .86) * (1 - .55 * (w * 2 - 1) ** 2), .560 - u * .385, (w * 2 - 1) * .215 * (1 - .10 * u))))(v0 + (v1 - v0) * v), 16, 5, .005), red if i % 2 else K('cloth', 0xf0e2c0)))
    p += [(tube([(.02, .60, 0), (x, y, 0)], [.0035, .0035], 5), K('rope', 0xcab488)) for x, y in ((.50, .17), (-.48, .28))]; return p

def whirl():
    rng = random.Random(4); outer = [(.026, -.215), (.036, -.18), (.042, -.12), (.058, -.055), (.092, .010), (.142, .052), (.184, .074), (.194, .088)]; inner = [(.180, .090), (.142, .074), (.100, .036), (.064, -.022), (.036, -.090), (.014, -.140), (.002, -.152)]; prof = (outer + inner)[::-1]
    def wave(a, r): return math.sin(3 * a - math.log(max(r, .012)) * 5.5)
    def warp(r, y, a):
        a = math.pi / 2 - a; b = wave(a, r); f = math.sin(9 * a - math.log(max(r, .012)) * 16.5 + 1); return r * (1 + (.085 * b + .016 * f) * clamp(r / .03)), y + (.0130 * b + .0030 * f) * clamp((r - .055) * 14)
    fun = vessel(prof, K('whirlwater', 0x1260a4), 170, 180, warp); at = lambda a, r, lift=0.0: (lambda y: (lambda q, h: Vector((math.cos(a) * q, h + lift, math.sin(a) * q)))(*warp(r, y, math.pi / 2 - a)))(float(np.interp(r, [x for x, _ in inner[::-1]], [y for _, y in inner[::-1]])))
    c = Clay((-.225, .02, -.225), (.225, .135, .225), .0025); pts = []
    for _ in range(620):
        a = rng.uniform(0, math.tau); r = rng.gauss(.182, .0065)
        if wave(a, .182) + noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 3))) * 1.3 > -.45: pts.append(at(a, min(.1795, r)) + Vector((math.cos(a), 0, math.sin(a))) * max(0, r - .1795) + Vector((0, rng.uniform(-.002, .006), 0)))
    for k in range(3):                                                                                                       # foam riding the arms of the spiral
        for t in np.linspace(0, 1, 60):
            r = .176 - .125 * t; a = (math.pi / 2 + math.log(r) * 5.5) / 3 + k * math.tau / 3
            if rng.random() < .95 - t * .55: pts.append(at(a + rng.gauss(0, .035), r) + Vector((0, .0015, 0)))
    c2 = Clay((-.225, -.155, -.225), (.225, .135, .225), .0027); froth(c2, pts, rng, .0038, .0088, .0035); c2.rough(.014, .0009, 4, 2); e = [fun, (lump(c2, 26000), K('foam', 0xf4fbff))]
    e += [(q, col) for q, col in drops([at(rng.uniform(0, math.tau), .178) + Vector((rng.uniform(-.025, .025), rng.uniform(.010, .042), rng.uniform(-.025, .025))) for _ in range(30)], rng)]
    a, r = -2.02, .118; p = at(a, r, .010); m = Euler((-.30, -a + math.pi / 2 + .22, .40), 'XYZ').to_matrix(); e += [(([V(*(m @ T(v) * .108 + p)) for v in vs], fs), col) for (vs, fs), col in trireme()]
    for a, r, l in ((-.55, .135, .034), (.35, .120, .026), (1.35, .150, .030), (2.75, .105, .024)): q = at(a, r, .004); d = Vector((-math.sin(a), -.18, math.cos(a))).normalized(); e.append((strap([q - d * l / 2, q + d * l / 2], (math.cos(a) * .009, .004, math.sin(a) * .009), .0036, 3, .1, 8), K('wood', 0x7a4a24)))          # wreckage
    e = turned(e, TILT, 0, 0, (0, .012, 0)); FX = Vector((0, -.215 * math.cos(TILT), -.215 * math.sin(TILT))); e.append((pool(.150, .105, h=.024, c=(0, FX.z + .028), seed=5), K('poolwater', 0x1260a4))); c3 = Clay((-.17, -.222, -.24), (.17, -.13, .08), .0024); ff = Vector((0, -.196, FX.z + .010))
    froth(c3, [ff + Vector((math.cos(a) * r, rng.uniform(-.004, .008), math.sin(a) * r * .8)) for a, r in [(rng.uniform(0, math.tau), abs(rng.gauss(.052, .009))) for _ in range(230)]] + [Vector((math.cos(a) * .142, -.208, FX.z + .028 + math.sin(a) * .099)) for a in [rng.uniform(0, math.tau) for _ in range(150)]], rng, .0044, .0100, .0040); e.append((lump(c3, 13000), K('foam', 0xf4fbff)))
    MI = Euler((-TILT, 0, 0), 'XYZ').to_matrix()
    def paint(p, c):
        k_ = kind_of(c)
        if k_ == 'whirlwater': q = MI @ (p - Vector((0, .012, 0))); r = math.hypot(q.x, q.z); b = wave(math.atan2(q.z, q.x), r); col = mix(DEEP, SEA, clamp(.10 + r * 5.5)); col = mix(col, LITE, clamp(b * .75 + .05) * clamp(r * 9)); return Tint(mix(col, FOAM, clamp((b - .70 + noise.noise(q * 34) * .30) * 3) * clamp(r * 8 - .3) * .8), k_)
        if k_ == 'poolwater': d = math.hypot(p.x / .150, (p.z - FX.z - .028) / .105); return Tint(mix(mix(SEA, DEEP, clamp(.3 + noise.noise(p * 14))), LITE, clamp((d - .70) * 2.4) * .8), k_)
        return c
    relic('whirl', e, paint, fit=None, tex=1536)

# ---------------- an oyster. game.js adds the pearl at (0, -.055, .04) so that it can grow ----------------
def pearl():
    rng = random.Random(6)
    def valve(depth, thick, seed):
        def f(t, a, inside):
            r = .154 * (1 + .05 * math.sin(a) + .055 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, seed)))) * t * (.955 if inside else 1); fold = math.sin(a * 7 + seed) * .6 + math.sin(a * 12 + 2) * .4; rib = abs(math.sin(a * 9 + seed + noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, t * 2 + seed))) * .8)); q = t * 8 + 2.2 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, seed + 4))); step = q - math.floor(q)
            up = -depth * (1 - t ** 2.2) + .0110 * fold * t ** 5; out = 0 if inside else (.0105 * step ** 1.6 * t ** .6 + .0070 * (1 - rib) * t + .0040 * noise.noise(Vector((math.cos(a) * r * 60, math.sin(a) * r * 60, seed)))); lip = .007 * step ** 1.6 * t ** 3 if not inside else 0; return Vector((math.cos(a) * (r + lip) * 1.06, up + (thick * (1 - .75 * t ** 6) * (.45 if inside == 2 and t < .97 else 1) if inside else -out), math.sin(a) * (r + lip) * .92))
        n, m = 132, 84; mk = lambda ts, i_: ([V(*f(t, k / n * math.tau, i_)) for t in ts for k in range(n)])
        outer = mk([max(.02, i / m) for i in range(m + 1)], False) + mk([1, .985, .96, .9, .8, .65, .5, .35, .2, .02], 2); R = len(outer) // n; F = lambda R: [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(R - 1) for k in range(n)]; o_fs = F(R) + [tuple(range(n))[::-1], tuple(range((R - 1) * n, R * n))]
        inn = [v + V(0, .0010, 0) for v in mk([max(.004, i / m * .982) for i in range(0, m + 1, 2)], True)]; return (outer, o_fs), (inn, F(m // 2 + 1) + [tuple(range(n))[::-1]]), f
    low, low_in, f_lo = valve(.075, .014, 1.0); top_, top_in, f_up = valve(.058, .012, 4.0); OY, NA = K('shell', 0x6e6878), K('nacre', 0xf4e4ec); LT, LO = .22, Vector((0, -.085, .030)); M1 = Euler((LT, 0, 0), 'XYZ').to_matrix(); e = turned([(low, OY), (low_in, NA)], LT, 0, 0, LO) + turned([(top_, OY), (top_in, NA)], 1.42, 0, 0, (0, .038, -.118))
    fl, fr = K('flesh', 0xe09a9c), K('flesh', 0xa8586c); on = lambda a, r, y: M1 @ Vector((math.cos(a) * r * 1.06, y, math.sin(a) * r * .92)) + LO
    for j, (r0, r1, h, n_, col) in enumerate(((.082, .128, -.0135, 23, fr), (.066, .108, -.0290, 19, K('flesh', 0xd07c88)))):                 # frilled skirts of the mantle
        def top(u, v, r0=r0, r1=r1, h=h, n_=n_): a = -u * math.tau; w = math.sin(a * n_ + 1.3 * math.sin(a * 3)) * .75 + .35 * math.sin(a * n_ * 2.3 + j); return on(a, r0 + (r1 - r0) * v + .004 * w * v * v, h + .010 * math.sin(v * 2.4) + .0088 * w * v ** 1.6)
        e.append((grid_shell(top, 360, 8, .0030), col))
    c = Clay((-.110, -.170, -.080), (.110, -.055, .135), .0021); c.add(E((0, -.130, .036), (.078, .026, .064), (LT, 0, 0)), .01).add(E((-.046, -.116, .004), (.034, .022, .030)), .016).add(E((.050, -.117, .008), (.032, .021, .030)), .016).add(E((.0, -.112, -.022), (.044, .022, .024)), .016); c.push((0, -.100, .040), (.036, .020, .034), -.010)
    for k in range(9): a = -2.6 + k * .65; q = [on(a + .15 * math.sin(t * 5), .030 + .050 * t, 0) for t in np.linspace(0, 1, 5)]; c.line([c.snap((p.x, -.11, p.z), (0, 1, 0), .06, 0) for p in q], .0042, -.0030)
    c.rough(.025, .0016, 3); e.append((lump(c, 9000), fl)); c = Clay((-.062, -.115, -.140), (.062, -.045, -.070), .0019)
    for x in (-.030, 0, .030): c.add(E((x, -.080, -.106), (.021, .022, .022)), .006)
    c.rough(.02, .003, 5); e.append((lump(c, 2600), OY)); c2, tr, col = reef([(0, -.200, .018, .084), (-.090, -.206, .028, .044), (.096, -.206, .022, .046), (0, -.186, .0, .070), (.045, -.208, .085, .032), (-.05, -.208, .080, .034)], 7, col=SAND); e.append((lump(c2, tr), col))
    M2 = Euler((1.42, 0, 0), 'XYZ').to_matrix(); low_at = lambda t, a: M1 @ f_lo(t, a, False) + LO; up_at = lambda t, a: M2 @ f_up(t, a, False) + Vector((0, .038, -.118))
    for g_, t, a, r in ((low_at, .90, 2.2, .0110), (low_at, .80, 2.45, .0080), (low_at, .88, 1.0, .0100), (low_at, .74, .75, .0072), (low_at, .93, 1.75, .0070), (up_at, .97, -1.2, .0095), (up_at, .95, -.95, .0070), (up_at, .97, -2.3, .0085)):                    # barnacles
        x, y, z = g_(t, a); o = (g_(t, a + .06) - g_(t, a - .06)).cross(g_(t + .05, a) - g_(t - .05, a)).normalized(); o = o if o.dot(Vector((x, y, z)) - (Vector((0, -.02, .03)) if g_ is low_at else Vector((0, .05, 0)))) > 0 else -o; m = Vector((0, 1, 0)).rotation_difference(o).to_matrix(); e += [(([V(*(m @ T(v) * r + Vector((x, y, z)))) for v in g[0]], g[1]), K('shell', 0xd8ccb4)) for g in [vessel([(.001, .30), (.30, .32), (.42, .95), (.52, 1.0), (.72, .55), (1.0, -.1), (.9, -.3), (.001, -.3)], (1, 1, 1), 16, 24, lambda r_, y_, a: (r_ * (1 + .10 * math.cos(a * 6)), y_))[0]]]
    q = Clay((-.215, -.216, -.095), (-.045, -.02, .015), .0021); branch(q, (-.128, -.198, -.040), (-.014, .046, -.003), .0098, 3, rng); q.rough(.012, .0009, 3, 2); e.append((lump(q, 4600), K('coral', 0xe84a30))); q = Clay((.060, -.216, -.100), (.215, -.05, .000), .0021); branch(q, (.132, -.198, -.048), (.012, .036, 0), .0088, 2, rng); q.rough(.012, .0009, 3, 2); e.append((lump(q, 3000), K('coral', 0xf0a434)))
    e.append(starfish((.108, -.178, .084), .030, K('coral', 0xd85a8c), (.25, .75, .6), .5)); e += [(ball((x, -.2115, z), r, (1.1, .8, 1), 3), K('nacre', 0xf4ece0)) for x, z, r in ((-.135, .088, .0055), (-.012, .124, .0050), (.066, .122, .0042))]
    def paint(p, c):
        k_ = kind_of(c)
        if k_ == 'shell' and c[2] > c[0]: return mix(mix(c, (.72, .66, .56), clamp(.35 + noise.noise(p * 20) * 1.2)), (.22, .20, .30), clamp(noise.noise(p * 12 + Vector((3, 1, 4))) * 1.4))
        return c
    relic('pearl', e, paint, fit=None, tex=1536)

# ---------------- the kraken has hold of a reel ----------------
@kind('tentacle', round=.002)
def _(g):
    P = g.P; n = g.noise(P, 10, 5, .6); w = g.addv(P, g.scale(g.noise3(P, 24), .020)); sp = g.ramp(g.vor(w, 46), .36, .20) * g.ramp(g.noise(P, 9, 3), .42, .58); wr = g.noise(g.mulv(g.G, (150, 26, 26)), 1, 4, .6); fine = g.ramp(g.vor(P, 190), .0, .5)
    c = g.scale(g.tint, .50 + .85 * n); c = g.mix(sp * .8, c, g.mulv(g.tint, (2.6, 1.7, 1.35))); c = g.mix(g.ramp(n, .40, .28) * .6, c, g.scale(g.tint, .30)); c = g.mix(g.cav * .75, c, g.scale(g.tint, .10)); return c, .17 + (1 - fine) * .16, 0.0, (n - .5) * .0042 + (wr - .5) * .0020 + fine * .0004 + sp * .0008
def arm(pp, rr, face_, KR):
    """a tentacle along pp, with two rows of suckers on the side face_ looks towards"""
    n = 26; vs, e = [], []; m = len(pp)
    for i, p in enumerate(pp):
        d = (pp[min(i + 1, m - 1)] - pp[max(i - 1, 0)]).normalized(); f = (face_[i] - d * face_[i].dot(d)).normalized(); s = d.cross(f)
        for k in range(n): a = k / n * math.tau; cs, sn = math.cos(a), math.sin(a); bump = 1 + .030 * noise.noise(Vector((i * .16, cs * 1.6, sn * 1.6))) + .018 * math.sin(i * 1.15) * (cs < .2); vs.append(V(*(p + (f * cs * (.86 if cs > 0 else 1.04) + s * sn * 1.04) * rr[i] * bump)))
    e.append(((vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]), KR)); cum = nxt = 0; sg = 1; SU, SI = K('flesh', 0xf0b89c), K('flesh', 0x8a3438)
    for i in range(3, m - 5):
        cum += (pp[i] - pp[i - 1]).length
        if cum < nxt: continue
        d = (pp[i + 1] - pp[i - 1]).normalized(); f = (face_[i] - d * face_[i].dot(d)).normalized(); s = d.cross(f); r = rr[i]; nxt = cum + r * .50; sg = -sg; o = (f + s * sg * .50).normalized(); q = pp[i] + o * r * .925; R = r * .37; u = o.cross(d).normalized(); w = o.cross(u); prof = [(.001, .05), (.46, .10), (.66, .34), (.84, .50), (1.0, .42), (1.06, .16), (1.0, -.25)]; ns = 9 if r < .012 else 12; ring = lambda pr, col: e.append((([V(*(q + (u * math.cos(k / (2 * ns) * math.tau) * a + w * math.sin(k / (2 * ns) * math.tau) * a + o * h) * R)) for a, h in pr for k in range(2 * ns)], [(j * 2 * ns + k, j * 2 * ns + (k + 1) % (2 * ns), (j + 1) * 2 * ns + (k + 1) % (2 * ns), (j + 1) * 2 * ns + k) for j in range(len(pr) - 1) for k in range(2 * ns)]), col)); ring(prof[2:], SU); ring(prof[:3], SI)
    return e
def kraken():
    rng = random.Random(5); RR, HW = .082, .086; e = turned(turned(slot_reel(RR, HW, (5, 6, 1, 0)), 0, 0, math.pi / 2), .20); KR = K('tentacle', 0x0f6a74); path = [(-.170, -.207, .036, .050), (-.166, -.150, .050, .046), (-.146, -.085, .062, .042)]
    for i in range(21): t = i / 20; a = 2.3 - t * math.tau * 1.20; r_ = .038 - .013 * t; path.append((-.094 + .178 * t, math.cos(a) * (RR + r_ * .86), math.sin(a) * (RR + r_ * .86), r_))
    path += [(.126, .137, .052, .0215), (.156, .192, .042, .0185), (.192, .224, .036, .0155), (.221, .206, .036, .0125), (.220, .172, .037, .0098), (.195, .163, .038, .0072), (.186, .181, .039, .0036)]; pp, rr = spline([q[:3] for q in path], [q[3] for q in path], 7); pp = [Vector(p) for p in pp]; face_ = []; m = len(pp)
    for i, p in enumerate(pp):                                                                                                # suckers face us on the way in and out, and the near edge while it is coiled
        d = (pp[min(i + 1, m - 1)] - pp[max(i - 1, 0)]).normalized(); coiled = p.y < .130 and -.105 < p.x < .100 and p.y > -.14 and i > 14; f = Vector((0, 0, 1)); radial = Vector((0, p.y, p.z)).normalized(); f = (Vector((-.75, 0, 0)) + radial * .62) if coiled else f; f = (f - d * f.dot(d)).normalized(); face_.append(f)
    for _ in range(14): face_ = [((face_[max(0, i - 1)] + face_[i] * 2 + face_[min(m - 1, i + 1)])).normalized() for i in range(m)]
    e += arm(pp, rr, face_, KR)
    c2, tr, col = reef([(-.055, -.166, -.012, .044), (.070, -.166, -.012, .046), (.012, -.186, -.030, .050), (-.010, -.196, .040, .034)], 9, col=ROCK, tris=8000); e.append((lump(c2, tr), col)); e.append((pool(.222, .118, h=.022, c=(-.012, .012), seed=3), K('poolwater', 0x1260a4))); c = Clay((-.25, -.222, -.13), (.23, -.12, .15), .0025); pts = [Vector((-.170 + math.cos(a) * r, -.194 + rng.uniform(-.004, .010), .036 + math.sin(a) * r * .9)) for a, r in [(rng.uniform(0, math.tau), rng.gauss(.058, .006)) for _ in range(190)]] + [Vector((-.012 + math.cos(a) * .216, -.206, .012 + math.sin(a) * .113)) for a in [rng.uniform(0, math.tau) for _ in range(230)]]
    pts += [Vector((x + math.cos(a) * r, -.196 + rng.uniform(-.003, .005), z + math.sin(a) * r * .8)) for x, z, r in ((-.055, -.012, .052), (.070, -.012, .054), (-.010, .042, .040)) for a in [rng.uniform(0, math.tau) for _ in range(44)]]; froth(c, [p for p in pts if abs(p.x + .012) < .222 and abs(p.z - .012) < .125], rng, .0042, .0094, .0036); e.append((lump(c, 16000), K('foam', 0xf4fbff))); e += drops([Vector((-.170 + rng.uniform(-.07, .07), rng.uniform(-.18, -.10), .036 + rng.uniform(-.05, .06))) for _ in range(20)] + [pp[i] + face_[i] * rr[i] + Vector((0, -rng.uniform(.012, .030), .004)) for i in range(40, m - 30, 22)], rng, .0022, .0050)
    def paint(p, c):
        k_ = kind_of(c)
        if k_ == 'poolwater': d = math.hypot((p.x + .012) / .222, (p.z - .012) / .118); return Tint(mix(mix(SEA, DEEP, clamp(.3 + noise.noise(p * 14))), LITE, clamp((d - .72) * 2.4) * .8), k_)
        if k_ == 'tentacle': return mix(c, (.10, .20, .36), clamp(.15 + noise.noise(p * 13) * 1.5) * .8)
        return c
    relic('kraken', place(e, 0, (-.012, 0, 0), .97), paint, fit=None, tex=1536)

def build(part): {'shell': shell, 'tide': tide, 'whirl': whirl, 'pearl': pearl, 'kraken': kraken}[part]()
