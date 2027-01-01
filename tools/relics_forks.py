# The four Fork relics of January 2027: Titan's Shackles, Furies' Whip, Asphodel and Miasma.
from relics_more3 import *
from relics_more import GREEK
from relics_hades import surface, ramp3
from mathutils.bvhtree import BVHTree
SOULS = K('glow', 0x06b48c)
def sit(parts, x=0.0, z=0.0): return turned(parts, 0, 0, 0, (x, F - low(parts), z))

# ---------------- Titan's Shackles: two iron cuffs made for wrists as thick as a tree, and what is left of the chain ----------------
CUFF_R, CUFF_H, CUFF_T = .058, .060, .0115
def cuff(seed, letters, out=0.0, back=math.pi):
    """a hinged cuff lying round the y axis, its middle at 0: hinge at -x, lock at +x. out, back: which way the words outside and inside face"""
    rng = random.Random(seed); R, H, t = CUFF_R, CUFF_H / 2, CUFF_T; lo, hi = (-R - .034, -H - .010, -R - .040), (R + .034, H + .010, R + .046); c = Clay(lo, hi, .0016); IRN = K('blackiron', 0x969eac)
    def shell(x, y, z):
        q = np.hypot(x, z); b = np.abs(y); lip = .0034 * np.clip((b - H + .013) / .003, 0, 1); belly = .0022 * np.cos(np.clip(y / H, -1, 1) * 1.57); return np.maximum(np.maximum(q - R - t - lip - belly, R - q), b - H) * .85
    c.add(field(lo, hi, shell), .0018)
    c.cut(field(lo, hi, lambda x, y, z: np.abs(z) - .0013 + x * 0 + y * 0), .0008)                      # where the two halves meet
    # the hinge: knuckles and a pin
    for k in range(5): h = -H + .006 + k * (2 * H - .012) / 4; c.add(field((-R - .034, h - .0056, -.016), (-R + .004, h + .0056, .016), lambda x, y, z, h=h: np.maximum(np.hypot(x + R + t + .0045, z) - .0092, np.abs(y - h) - .0050)), .0010)
    # the lock: a hasp folded over a staple
    c.add(Sl((R + t + .004, 0, 0), (.0070, .0190, .0165), .003), .003); c.cut(Sl((R + t + .012, 0, 0), (.0040, .0125, .0050), .001), .001)
    for i in range(46):                                                                              # hammered, and pitted by a few thousand years down there
        a = rng.uniform(0, math.tau); y = rng.uniform(-H * .62, H * .62); r = rng.uniform(.005, .012); c.push((math.sin(a) * (R + t + .002), y, math.cos(a) * (R + t + .002)), (r, r, r), -rng.uniform(.0004, .0011))
    c.rough(.014, .0005, seed, 3); e = [(lump(c, 12000), IRN)]; q = R + t + .0046
    for a in np.arange(12) / 12 * math.tau + .13:
        for y in (-H + .0068, H - .0068):
            if abs(((a - math.pi / 2 + math.pi) % math.tau) - math.pi) < .34 or abs(((a + math.pi / 2 + math.pi) % math.tau) - math.pi) < .30: continue
            e.append(rivet((math.sin(a) * q, y, math.cos(a) * q), (math.sin(a), 0, math.cos(a)), .0043, K('blackiron', 0xb0b8c4)))
    e.append((tube([(-R - t - .0045, -H - .004, 0), (-R - t - .0045, H + .004, 0)], [.0040, .0040], 14), K('steel', 0x8a9098))); e += [(ball((-R - t - .0045, s * (H + .004), 0), .0060, (1, .7, 1), 2), K('steel', 0x8a9098)) for s in (-1, 1)]
    e.append((curl([(R + t + .009, 0, .0052), (R + t + .0205, 0, .0050), (R + t + .0245, 0, 0), (R + t + .0205, 0, -.0050), (R + t + .009, 0, -.0052)], [.0031] * 5, 10, 1, 6), K('steel', 0x8a9098)))
    # words cut into the band, inside and out, still burning: nobody walks out of these
    n = len(letters); w = .0150
    for rad, mid_, way in ((R + t + .0021, out, 1), (R - .0004, back, -1)):
        if mid_ is None: continue
        for i, ch in enumerate(letters):
            a = (i - (n - 1) / 2) * w / rad * 1.12
            for st in GREEK[ch]:
                pts = []
                for (x0, y0), (x1, y1) in zip(st, st[1:]): pts += [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u) for u in np.linspace(0, 1, 4)[:-1]]
                pts.append(st[-1]); at = lambda x, y: (math.sin(mid_ + way * (a + (x - .5) * w * .70 / rad)) * rad, (.5 - y) * .0205, math.cos(mid_ + way * (a + (x - .5) * w * .70 / rad)) * rad); e.append((tube([at(x, y) for x, y in pts], [.00125] * len(pts), 6), SOULS))
    return e
def solid(parts):
    vs, fs = [], []
    for (v, f), _ in parts: n = len(vs); vs += v; fs += [tuple(i + n for i in q) for q in f]
    return BVHTree.FromPolygons(vs, fs)
def shackles():
    rng = random.Random(77); IRN = K('blackiron', 0x9ca4b2); ry = -math.pi / 2 - 1.12; rb = -.50     # one lies flat, its lock to the left
    A = cuff(3, 'TITAN', -.24 - ry, math.pi - ry); O = Vector((-.036, F - low(A), -.030)); A = turned(A, 0, ry, 0, O); la = Euler((0, ry, 0), 'XYZ').to_matrix() @ Vector((CUFF_R + CUFF_T + .0225, 0, 0)) + O; ta = solid(A)
    mb = Euler((1.02, 0, -.12), 'XYZ').to_matrix() @ Euler((0, rb, 0), 'XYZ').to_matrix(); B0 = turned(turned(cuff(8, 'DESMOS', None, math.pi - rb), 0, rb, 0), 1.02, 0, -.12); y, z = F - low(B0), .170       # the other leans back on its rim
    while not solid(turned(B0, 0, 0, 0, (.040, y, z))).overlap(ta): z -= .0010
    z += .0010; print('SAY shackles: they touch at %.4f' % z); B = turned(B0, 0, 0, 0, (.040, y, z)); lb = mb @ Vector((CUFF_R + CUFF_T + .0225, 0, 0)) + Vector((.040, y, z)); e = A + B; tb = solid(B)
    r, w = .0050, .0122; g = F + .0137                                                               # links lie on one edge, leaning left and right in turn
    c1 = run([tuple(la), (la.x + .002, F + .019, la.z + .018), (la.x + .010, g, la.z + .040), (la.x + .024, g, la.z + .062), (la.x + .046, g, la.z + .074), (la.x + .070, g, la.z + .076)], r, w, IRN)
    c2 = run([tuple(lb), (lb.x + .007, F + .019, lb.z + .015), (lb.x + .006, g, lb.z + .038), (lb.x - .010, g, lb.z + .056), (lb.x - .033, g, lb.z + .064)], r, w, IRN); e += c1 + c2; print('SAY shackles: chain in cuff %d %d' % (len(solid(c1).overlap(tb)), len(solid(c2).overlap(ta))))
    for (x0, z0), way in (((la.x + .083, la.z + .077), .2), ((lb.x - .046, lb.z + .067), 3.0)):              # the link they snapped: pulled open, still hot where it broke
        d = Vector((math.cos(way), 0, math.sin(way))); s = Vector((d.z, 0, -d.x)); o = Vector((x0, F + r + .0004, z0)); P = [o - d * (math.cos(q) * .0150) + s * (math.sin(q) * (.0115 + .0030 * abs(q) / 2)) + Vector((0, .0012 * abs(q), 0)) for q in np.linspace(-1.95, 1.95, 25)]; e.append((tube(P, [r * .84] + [r] * 23 + [r * .84], 10), IRN)); e += [(ball(P[k], r * .86, sub=2), SOULS) for k in (0, -1)]
    e += [(blob((rng.uniform(-.10, .12), F + .0020, rng.uniform(.070, .135)), rng.uniform(.0016, .0040), i, .35, 2.4, 1, (1.3, .7, 1)), K('stone', 0x4c4a52)) for i in range(16)]
    stood('shackles', hug_floor(e), None, tex=2048, fs=1.5, glow=1.15)
# ---------------- Furies' Whip: braided leather, coiled up, three tails with bronze barbs ----------------
def plait(pts, radii, col, col2, strands=8, turns=.95, n=6):
    """round braid: half the strands go one way, half the other, over and under"""
    q, rr = spline(pts, radii, 14); P = [Vector(p) for p in q]; s = [0]
    for a, b in zip(P, P[1:]): s.append(s[-1] + (b - a).length)
    ax = [[p[i] for p in P] for i in range(3)]; at = lambda x: Vector([np.interp(x, s, ax[i]) for i in range(3)]); rad = lambda x: float(np.interp(x, s, rr)); fr = []; prev = None; x = 0.0; ph = 0.0
    while x < s[-1]:
        R = rad(x); d = (at(min(s[-1], x + R * .6)) - at(max(0, x - R * .6))).normalized(); a = (prev - d * prev.dot(d)).normalized() if prev else frame(d)[0]; prev = a; fr.append((at(x), a, d.cross(a), R, ph)); st = max(.0009, R * .30); ph += st / R * turns; x += st
    out = [(tube([f[0] for f in fr], [f[3] * .74 for f in fr], 8), mul(col, .45))]
    for j in range(strands):
        w = 1 if j % 2 else -1; k = j // 2; m = strands // 2; pts2, rs = [], []
        for c, a, b, R, p in fr: an = w * p + k * math.tau / m + (math.pi / m if w > 0 else 0); lift = 1 + .13 * math.sin(p * m + (0 if w > 0 else math.pi) + k * math.pi); pts2.append(c + (a * math.cos(an) + b * math.sin(an)) * R * .80 * lift); rs.append(R * .335)
        out.append((tube(pts2, rs, n), col2 if j in (0, 1) else mul(col, rng_(j))))
    return out
def rng_(j): return (.92, 1.06, 1.0, .88, 1.1, .96, 1.03, .9)[j % 8]
def barb(p, d, n, k=1.0):
    """a cast bronze thorn on a collar, pointing along d and curling towards n"""
    p, d, n = Vector(p), Vector(d).normalized(), Vector(n).normalized(); BZ = K('bronze', 0xd2913c); return [(curl([p, p + d * .009 * k + n * .0006, p + d * .018 * k + n * .0040 * k, p + d * .024 * k + n * .0098 * k], [.0036 * k, .0030 * k, .0019 * k, .0002], 9, 1, 5), BZ)]
def whip():
    rng = random.Random(21); BK, RD, BZ = K('leather', 0x64504a), K('leather', 0xae2622), K('bronze', 0xc98a3a); e = []; r0 = .0088
    # turns lying on each other, each one climbing onto the last just before it comes round
    P, Rr = [], []; N_, turns_ = 170, 3.45; a0 = -math.pi / 2 - turns_ * math.tau
    for i in range(N_):
        t = i / (N_ - 1); n = t * turns_; k = int(n); q = clamp((n - k - .76) / .24); R = .086 + .0020 * math.sin(n * 5.1 + 1) + .0010 * (-1) ** k; a = a0 + n * math.tau; P.append((math.sin(a) * R * 1.05, F + r0 + .0004 + (k + q * q * (3 - 2 * q)) * r0 * 1.84, math.cos(a) * R * .95)); Rr.append(r0 * (1 - .12 * t))
    e0 = Vector(P[-1]); ring = Vector((-.050, F + .0125, .122)); P += [(e0.x - .003, e0.y - .003, .030), (-.090, F + .036, .070), (-.073, F + .015, .102), tuple(ring + Vector((-.013, .001, -.008)))]; Rr += [r0 * .80, r0 * .70, r0 * .62, r0 * .56]
    # the handle lies across the coil: a leather grip wound with cord, the thong comes out of its end and drops to the floor
    H0, H1 = Vector((.106, F + .0790, .034)), Vector((-.036, F + .0905, -.002)); d = (H1 - H0).normalized(); X, Y, Z = frame(d); L_ = (H1 - H0).length
    P = [tuple(H0 + d * .006), tuple(H0 - d * .016), (.134, F + .056, .040), (.131, F + .026, .030), (.110, F + .0100, .008)] + P[5:]; e += plait(P, [r0 * 1.08, r0 * 1.05] + [r0] * 3 + Rr[5:], BK, RD, 8)
    G = [(.0001, 0), (.0122, .0), (.0150, .003), (.0154, .010), (.0126, .014), (.0118, .020), (.0128, .050), (.0136, L_ * .55), (.0128, L_ - .024), (.0118, L_ - .016), (.0001, L_ - .015)]; e.append((aim(lathe(G, 40), H0, d), K('leather', 0x553a30)))
    for y, r, w in ((.0065, .0146, .0032), (.0165, .0118, .0024), (L_ * .52, .0134, .0026), (L_ - .020, .0122, .0028)): e.append((aim(tube([(math.sin(q) * r, y, math.cos(q) * r) for q in np.linspace(0, math.tau, 49)], [w] * 49, 8), H0, d), BZ))
    for i in range(2): e.append((aim(tube([(math.sin(q * 1.0 + i * math.pi) * (.0133 + .0002 * math.sin(q)), .021 + q / (math.tau * 7) * (L_ * .5 - .024), math.cos(q + i * math.pi) * .0133) for q in np.linspace(0, math.tau * 7, 190)], [.0014] * 190, 6), H0, d), K('rope', 0xb03028)))
    # the pommel is a Fury: a screaming woman's face with snakes for hair
    t = H1 + d * -.002; hd = Clay((-.032, -.036, -.032), (.032, .038, .034), .00085); hd.add(E((0, .004, -.002), (.0165, .0205, .0175)), .002).add(E((0, -.010, .004), (.0115, .0135, .0118)), .006)
    for s in (-1, 1): hd.push((s * .0105, -.004, .0115), (.0045, .0050, .0050), .0016); hd.cut(E((s * .0062, .0035, .0165), (.0040, .0030, .0050), (0, 0, s * .35)), .0010); hd.add(Pa([(s * .0018, .0068, .0166), (s * .0064, .0092, .0160), (s * .0112, .0084, .0126)], [.0013, .0018, .0011], 4), .0016)
    hd.add(Pa([(0, .0070, .0150), (0, .0015, .0186), (0, -.0022, .0192)], [.0016, .0019, .0025], 4), .0022); hd.cut(E((0, -.0108, .0150), (.0044, .0060, .0065)), .0010); hd.add(Pa([(-.0052, -.0092, .0128), (-.0042, -.0048, .0146), (0, -.0038, .0156), (.0042, -.0048, .0146), (.0052, -.0092, .0128)], [.0010] * 5, 4), .0010); hd.add(Pa([(-.0050, -.0125, .0122), (-.0034, -.0172, .0136), (0, -.0186, .0142), (.0034, -.0172, .0136), (.0050, -.0125, .0122)], [.0012] * 5, 4), .0010)
    for s in (-1, 1):
        hd.add(E((s * .0098, -.0024, .0098), (.0046, .0030, .0042)), .003); hd.add(Pa([(s * .0026, .0026, .0172), (s * .0064, .0062, .0166), (s * .0106, .0040, .0132)], [.0008, .0011, .0007], 5), .0008); hd.add(Pa([(s * .0026, .0024, .0172), (s * .0064, .0008, .0166), (s * .0106, .0038, .0132)], [.0007, .0009, .0006], 5), .0008)
        hd.line([(s * .0034, -.0010, .0168), (s * .0072, -.0052, .0150), (s * .0076, -.0108, .0118)], .0011, -.0009, 4)
    hd.rough(.006, .0003, 4, 2); face = [(lump(hd, 7000), BZ)] + [(ball((s * .0064, .0034, .0128), .0030, (1.15, .85, .9), 2), SOULS) for s in (-1, 1)]
    for i in range(6): x = (i - 2.5) * .0013; face.append((curl([(x * 1.4, -.0050, .0150), (x * 1.4, -.0074, .0153)], [.0008, .0002], 5), K('bone', 0xe8dcc0)))
    # her hair: three rows of little snakes from brow to nape, every one with a head of its own
    for row, (cnt, tilt, spread_, ln) in enumerate(((11, .30, 1.95, .020), (11, -.40, 2.20, .022), (9, -1.05, 2.30, .017))):
        for i in range(cnt):
            a = ((i + .5) / cnt - .5) * 2 * spread_ + rng.uniform(-.05, .05); up = Vector((math.sin(a) * math.cos(tilt), math.cos(a) * math.cos(tilt), math.sin(tilt))); b = Vector((up.x * .0158, .004 + up.y * .0194, -.002 + up.z * .0166)); sd = up.cross(Vector((0, 0, 1))).normalized() * (-1) ** (i + row); fw = Vector((0, 0, 1)) - up * up.z; L2 = ln * rng.uniform(.85, 1.15)
            pt = [b - up * .002, b + up * L2 * .28 + sd * .0032, b + up * L2 * .56 - sd * .0026, b + up * L2 * .82 + sd * .0022 + fw * .0018, b + up * L2 * .98 + sd * .0010 + fw * .0056]; face.append((curl([tuple(p) for p in pt], [.0027, .0026, .0022, .0017, .0014], 8, 1, 9), BZ))
            hd_ = (pt[-1] - pt[-2]).normalized(); hx, hy, hz = frame(hd_, tuple(up)); hp = pt[-1] + hd_ * .0012; face.append((put(ball((0, 0, 0), 1, sub=2), hp, hx * .0025, hy * .0016, hd_ * .0038), BZ)); face += [(ball(hp + hx * s * .0017 + hy * .0010 + hd_ * .0008, .0005, sub=1), K('gem', 0xc01818)) for s in (-1, 1)]
    look = Vector((-.05, .62, .78)).normalized(); fx, fy, fz = frame(look, d); e += [(put(g, t + d * .017, fx, fy, fz), c) for g, c in turned(face, 0, 0, 0, (0, 0, 0), 1.28)]; e.append((aim(lathe([(.0001, 0), (.0125, 0), (.0140, .003), (.0105, .008), (.0090, .013), (.0001, .014)], 32), t - d * .012, d), K('bronze', 0xb87c34)))
    # the tails
    e.append((loop(ring, .0105, .0027, (.15, 1, .10), 40, 10), BZ))
    for k, (q1, q2, q3) in enumerate((((-.066, 0, .141), (-.100, 0, .128), (-.126, 0, .098)), ((-.036, 0, .148), (-.010, 0, .150), (.022, 0, .138)), ((-.052, 0, .146), (-.057, 0, .162), (-.034, 0, .172)))):
        r = .0040; f = lambda v, h: tuple(Vector(v) + Vector((0, F + h, 0))); pts = [tuple(ring + (Vector(q1) + Vector((0, F + .010, 0)) - ring).normalized() * .0105), f(q1, .0062), f(q2, .0046), f(q3, .0046)]; e += plait(pts, [r, r, r * .85, r * .60], mul(BK, 1.1), RD, 6, 1.0, 5); sp, _ = spline(pts, [0] * 4, 12)
        for m in (13, 20, 27, 34): p, dd = Vector(sp[m]), (Vector(sp[m + 1]) - Vector(sp[m - 1])).normalized(); u = dd.cross(Vector((0, 1, 0))).normalized() * (-1) ** m; e.append((loop(p, .0048, .0015, dd, 20, 6), BZ)); e += barb(p + u * .003, u + Vector((0, .35, 0)) + dd * .2, dd, .62); e += barb(p - u * .003, -u + Vector((0, .45, 0)) + dd * .2, dd, .55)
        p, dd = Vector(sp[-1]), (Vector(sp[-1]) - Vector(sp[-3])).normalized(); e.append((ball(p, .0050, (1, .9, 1), 2), BZ)); e += barb(p, dd + Vector((0, .1, 0)), Vector((0, 1, 0)), .95)
    stood('whip', hug_floor(e), None, tex=2048, fs=1.5, glow=1.15)

# ---------------- Asphodel: the pale flower of the dead, growing out of a cracked skull ----------------
def asph_flower(c, n, r, rng, open_=1.0):
    """six narrow white petals with a dark rib, six long stamens"""
    X, Y, N = frame(n); c = Vector(c); out = []; at = lambda x, y, h: c + X * x + Y * y + N * h; a0 = rng.uniform(0, 1)
    for i in range(6):
        a = a0 + i * math.tau / 6; b = i % 2; q0 = r * (1 if b else .94); dx, dy = math.sin(a), math.cos(a); ex, ey = math.cos(a), -math.sin(a); tw = rng.uniform(-.12, .12); lift = rng.uniform(.10, .24) + (1 - open_) * 1.1
        def f(u, v, k=1.0, d=0.0):
            v = (v * 2 - 1) * k; w = r * .205 * math.sin(math.pi * min(1, u * .93 + .05) ** .80) ** .75; q = q0 * u * (1 - .10 * (1 - open_)); h = r * (lift * u + .20 * u * (1 - u) - .20 * u ** 3 * open_) + (abs(v) ** 1.5) * w * .42 + d + (0 if b else .0006); return at(dx * q + ex * w * (v + tw * u), dy * q + ey * w * (v + tw * u), h)
        out.append((grid_shell(lambda u, v: f(u, v), 14, 8, .0008), K('leaf', rng.choice((0xf4f0ea, 0xece8ee, 0xf8f4ec))))); out.append((grid_shell(lambda u, v: f(.03 + u * .93, v, .15, .0008), 12, 3, .0004), K('leaf', 0x7a4a52)))
    out.append((put(ball((0, 0, 0), 1, sub=2), at(0, 0, r * .07), X * r * .11, Y * r * .11, N * r * .13), K('leaf', 0x9ab86a)))
    for i in range(6): a = a0 + (i + .5) * math.tau / 6; t = at(math.sin(a) * r * .34, math.cos(a) * r * .34, r * .50); out += [(curl([at(math.sin(a) * r * .07, math.cos(a) * r * .07, r * .05), at(math.sin(a) * r * .15, math.cos(a) * r * .15, r * .34), t], [.0006, .0005, .0004], 5), K('leaf', 0xf0e8dc)), (put(ball((0, 0, 0), 1, sub=1), t, X * .0011, Y * .0011, N * .0020), K('leaf', 0xc8702a))]
    out.append((curl([at(0, 0, r * .10), at(r * .03, 0, r * .46), at(r * .05, r * .03, r * .62)], [.0007, .0005, .0005], 5), K('leaf', 0xf4ecd8))); return out
def asph_bud(c, n, k):
    X, Y, N = frame(n); g = lathe([(.0001, 0), (.34, .06), (.60, .40), (.62, .85), (.40, 1.30), (.12, 1.58), (.0001, 1.62)], 14); return [(put(g, c, X * k, N * k, Y * k), K('leaf', 0xe6dcd8))] + [(put(tube([(math.sin(a) * r * 1.02, y, math.cos(a) * r * 1.02) for r, y in ((.34, .06), (.60, .40), (.62, .85), (.40, 1.30), (.12, 1.58))], [.055, .075, .07, .06, .03], 4), c, X * k, N * k, Y * k), K('leaf', 0x8a5a5e)) for a in np.arange(6) / 6 * math.tau]
def spike(root, top, lean, rng, flowers, r, look):
    """one stem with flowers all the way up: open ones low, buds on top"""
    ST = K('leaf', 0x6a8a52); A, B = Vector(root), Vector(top); M_ = A.lerp(B, .5) + Vector(lean); pts, _ = spline([tuple(A), tuple(M_), tuple(B)], [0] * 3, 16); P = [Vector(p) for p in pts]; n = len(P) - 1; e = [(tube(P, [.0036 - .0021 * i / n for i in range(n + 1)], 9), ST)]
    for i in range(flowers):
        t = i / (flowers - 1); k = .40 + .57 * t ** .92; j = min(n - 1, int(k * n)); p = P[j].lerp(P[j + 1], k * n - j); d = (P[j + 1] - P[j]).normalized(); a = i * 2.39996 + look; X, Y, N = frame(d); o = (X * math.sin(a) + Y * math.cos(a)); o = (o + Vector((0, 0, .55))).normalized() if t < .60 else o; ln = .0165 * (1 - .45 * t); q = p + o * ln + d * ln * (.35 + .5 * t); e.append((curl([p, p + o * ln * .55 + d * ln * .10, q], [.0011, .0009, .0010], 6), ST)); e += leaf(tuple(p), tuple(p + o * .011 + d * .005), .0022, K('leaf', 0x9a7a62), 0, tuple(d), .1, .0005, 6, 4, 0, 0)
        if t < .60: e += asph_flower(q, (o + d * .30 + Vector((0, 0, .25))).normalized(), r * (1.04 - .25 * t) * rng.uniform(.94, 1.05), rng, 1.0 if t < .42 else .72)
        else: e += asph_bud(q - o * .001, (o * .7 + d).normalized(), .0072 * (1.25 - .62 * t))
    e += asph_bud(P[-1], (P[-1] - P[-2]).normalized(), .0046); return e
def asphodel():
    rng = random.Random(52); k = .150; rot = (-.06, .34, .04); m = Euler(rot, 'XYZ').to_matrix(); sk = skull(16000, True, 0, 0xd2c6a6); O = Vector((.004, F + .0155 - low(turned(sk, *rot, (0, 0, 0), k)), .010)); W = lambda *p: m @ Vector(p) * k + O
    # the ground it lies on: black earth with a few pebbles
    c = Clay((-.150, F - .006, -.120), (.150, F + .060, .150), .0022); edge = lambda x, z: np.hypot(x / .122, (z - .016) / .102) + .07 * np.sin(np.arctan2(z - .016, x) * 5 + 1) + .04 * np.sin(np.arctan2(z - .016, x) * 9); c.add(field((-.15, F - .006, -.12), (.15, F + .06, .15), lambda x, y, z: np.maximum(y - F - .024 * np.clip((1 - edge(x, z)) * 1.7, 0, 1) ** .55, (edge(x, z) - 1) * .08) * .8), .002)
    c.add(E((-.022, F + .016, -.044), (.062, .063, .046)), .022).add(E((.010, F + .012, .006), (.040, .018, .040)), .012)                     # heaped up behind, where the skull rests on it
    c.rough(.016, .0030, 5, 4); c.rough(.040, .0030, 9, 2); c.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .001); e = [(lump(c, 8000), K('dirt', 0x3c3230))]
    sk = turned(sk, *rot, tuple(O), k); hit = surface(sk); e += sk; e += [(ball(W(d * .125, -.032, .165), .088 * k, (1, 1, .8), 3), K('bone', 0x241c18)) for d in (-1, 1)] + [(ball(W(0, -.17, .20), .045 * k, (1, 1.2, .8), 2), K('bone', 0x241c18))]
    # where the crown has split: a dark star of cracks that the stems push through
    top = Vector((.02, .15, -.02)); hole = []
    for i in range(7): a = i / 7 * math.tau + .3; R_ = .075 * (1.15 if i % 2 else .85); q = hit(W(*top), m @ Vector((math.sin(a) * R_ * 2.3, 1, math.cos(a) * R_ * 2.3 + .10))); hole.append(q[0] + q[1] * .0004)
    mid = sum(hole, Vector()) / 7; mid = hit(W(*top), m @ Vector((0, 1, .10)))[0] + (m @ Vector((0, 1, 0))) * .0010; vs = [V(*(mid + (h - mid) * 1.0 + (m @ Vector((0, 1, 0))) * .0006)) for h in hole] + [V(*(mid + (m @ Vector((0, 1, 0))) * .0010))]; e.append(((vs, [(i, (i + 1) % 7, 7) for i in range(7)]), K('dirt', 0x1a1412)))
    for i, h in enumerate(hole):                                                                     # chips of bone standing round the hole, cracks running down from it
        o = (h - mid).normalized(); up = m @ Vector((0, 1, 0)); sd = o.cross(up); w = .0085 + .002 * (i % 3); g = plate([(-w, -.004), (w, -.004), (w * .7, .006 + .003 * (i % 2)), (0, .011 + .003 * (i % 3)), (-w * .8, .005)], .0034, -.0017); e.append((put(g, h + o * .0006, sd, (up * .75 + o * .62).normalized(), (o * .75 - up * .62).normalized()), K('bone', 0xcabd9c)))
        pts = []; a = i / 7 * math.tau + .3 + .22; T_ = .60 + .42 * (i % 3 == 0) + .16 * (i % 2)
        for u in np.linspace(0, 1, 9): th = .19 + T_ * u; an = a + .16 * math.sin(u * 9 + i * 2) * u; q = hit(W(*top), m @ Vector((math.sin(an) * math.sin(th * 1.3), math.cos(th * 1.3), math.cos(an) * math.sin(th * 1.3)))); pts.append(q[0] + q[1] * .00005) if q else None
        e.append((tube(pts, [.0013 * (1 - u) + .0003 for u in np.linspace(0, 1, len(pts))], 5), K('dirt', 0x1a1310)))
    base = mid + Vector((0, -.004, 0))
    e += spike(base + Vector((.004, 0, .004)), (.012, F + .398, .022), (.010, .0, .012), rng, 17, .0295, .4); e += spike(base + Vector((-.010, 0, .002)), (-.082, F + .322, .030), (-.004, .022, .006), rng, 12, .0265, 2.0); e += spike(base + Vector((.012, 0, -.004)), (.088, F + .292, .012), (.004, .024, .004), rng, 11, .0255, 3.6)
    # long grey-green leaves out of the crown, one through an eye, and roots that hold on to the bone
    for a, b, lift, w in (((-.004, 0, .006), (-.128, F + .150, .058), .30, .0068), ((.010, 0, .006), (.132, F + .142, .052), .30, .0066), ((.0, 0, .010), (.040, F + .232, .086), .10, .0062), ((-.008, 0, -.008), (-.090, F + .215, -.056), .16, .0062), ((.006, 0, -.010), (.076, F + .206, -.066), .16, .0062)): e += leaf(tuple(base + Vector(a)), b, w, K('leaf', rng.choice((0x7c9a72, 0x6e8e6a, 0x88a47c))), 0, (0, .35, 1), lift, .0009, 26, 6, 0, 0)
    ey = W(-.122, -.040, .24); e += leaf(tuple(ey), tuple(ey + Vector((-.030, .052, .046))), .0052, K('leaf', 0x7c9a72), 0, (0, .3, 1), .20, .0008, 18, 6, 0, 0); e += asph_flower(ey + Vector((.004, -.002, .010)), (.10, .25, 1), .0165, rng); e += asph_bud(ey + Vector((-.012, .012, .010)), (-.4, .8, .5), .0050)
    for a, T_, w in ((.55, 1.15, .0026), (-.75, 1.30, .0028), (1.55, 1.45, .0026), (-1.75, 1.40, .0026), (2.7, 1.3, .0025), (-2.6, 1.2, .0025), (-.15, .62, .0020)):
        pts = []
        for u in np.linspace(0, 1, 12): th = .10 + T_ * u; an = a + .20 * math.sin(u * 7 + a * 3) * u; q = hit(W(*top), m @ Vector((math.sin(an) * math.sin(th), math.cos(th), math.cos(an) * math.sin(th)))); pts.append(q[0] + q[1] * w * .35)
        e.append((tube(pts, [w * (1 - .75 * u) for u in np.linspace(0, 1, 12)], 7), K('wood', 0x5a4838)))
    e += [(blob((x, F + .008 + r * .4, z), r, i, .3, 2.3, 2, (1.2, .8, 1)), K('stone', (0x5a565e, 0x6c6870, 0x47444c)[i % 3])) for i, (x, z, r) in enumerate(((-.092, .070, .0095), (.100, .062, .0080), (.078, .088, .0055), (-.066, .096, .0060), (-.108, .020, .0070), (.112, .012, .0060)))]
    a = rng.uniform(0, 3); e += [(put(g, (.052, F + .0125, .100), (1, 0, 0), (0, 0, 1), (0, 1, 0)), cc) for g, cc in asph_flower((0, 0, 0), (0, 0, 1), .0200, rng)]              # one has dropped
    stood('asphodel', hug_floor(e), None, mid=(.002, .016), tex=2048, fs=1.5)

# ---------------- Miasma: a burial urn that split, and what was in it getting out ----------------
def inside(P, x, y):
    """how far x, y is from the edge of a flat shape, less than 0 inside it"""
    d = np.full(np.broadcast(x, y).shape, 9., np.float32); ins = np.zeros(d.shape, bool)
    for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
        ex, ey, wx, wy = bx - ax, by - ay, x - ax, y - ay; h = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, np.hypot(wx - ex * h, wy - ey * h)); ins ^= ((ay > y) != (by > y)) & (x < ex * (y - ay) / (ey or 1e-9) + ax)
    return np.where(ins, -d, d)
def miasma():
    rng = random.Random(66); prof = [(.030, .180), (.034, .205), (.044, .222), (.056, .228), (.061, .224), (.059, .216), (.047, .209), (.041, .199), (.043, .188), (.066, .176), (.092, .154), (.104, .124), (.100, .092), (.082, .062), (.058, .038), (.043, .024), (.041, .018), (.050, .012), (.055, .005), (.054, 0), (.001, 0)]
    q = arc_rows(prof, 400); lip = int(np.argmax(q[:, 1])); ry, rr = q[lip:, 1][::-1], q[lip:, 0][::-1]; R = lambda y: float(np.interp(y, ry, rr)); Y0 = F + .029; oz = -.012; CL, ROT, SLIME, SLIP = K('clay', 0x4e3d3c), K('liquid', 0x06211f), K('liquid', 0x04312b), K('clay', 0xd88c40)
    lo, hi = (-.146, Y0 - .006, -.128), (.146, Y0 + .240, .110); c = Clay(lo, hi, .0020)
    def girth(x, y, z):                                                                              # raised bands, and the curved flutes stone urns have
        h = y - Y0; a = np.arctan2(x, z - oz); g = np.interp(h, ry, rr).astype(np.float32); g = g + sum(.0022 * np.exp(-((h - b) / .0026) ** 2) for b in (.074, .150, .1585)); return g + .0016 * np.cos((a + (h - .05) * 9) * 26) * np.clip((h - .026) / .006, 0, 1) * np.clip((.069 - h) / .006, 0, 1)
    c.add(field(lo, hi, lambda x, y, z: np.maximum(np.hypot(x, z - oz) - girth(x, y, z), np.maximum(Y0 - y, y - Y0 - .2265)) * .75), .001)
    for s in (-1, 1): c.add(Pa([(s * .090, Y0 + .148, oz), (s * .120, Y0 + .162, oz), (s * .128, Y0 + .190, oz), (s * .106, Y0 + .212, oz), (s * .054, Y0 + .214, oz)], [.0100, .0088, .0082, .0080, .0076], 6, (1, 1, 1.35)), .004)
    c.cut(field(lo, hi, lambda x, y, z: np.maximum(np.hypot(x, z - oz) - np.interp(y - Y0, ry, rr).astype(np.float32) + .0085, Y0 + .016 - y) * .75), .001)
    gap = [(-.006, .196), (.010, .180), (.028, .166), (.034, .142), (.049, .120), (.037, .097), (.024, .078), (.006, .056), (-.010, .072), (-.024, .090), (-.041, .112), (-.031, .134), (-.036, .156), (-.018, .176)]; gp = [(x, y + Y0) for x, y in gap]
    c.cut(field((-.06, Y0 + .04, oz + .01), (.06, Y0 + .21, .110), lambda x, y, z: np.maximum(inside(gp, x, y) + z * 0, oz + .012 - z) * .9), .0012); c.rough(.016, .0011, 6, 4)
    for x, y, r in ((.060, .1575, .006), (-.050, .2235, .007), (.020, .226, .006), (-.078, .073, .005)): z = math.sqrt(max(0, R(y) ** 2 - x * x)) + oz; c.cut(E((x, Y0 + y, z), (r, r * .8, r * .7), (0, rng.uniform(0, 3), .4)), .002)       # knocked about
    urn = [(lump(c, 17000), CL)]; hit = surface(urn); e = list(urn); skin = lambda a, h, off=0.0: Vector((math.sin(a) * (R(h) + off), Y0 + h, math.cos(a) * (R(h) + off) + oz))
    # cracks run on from the corners of the hole, and it shines through them
    def crack(pts, w):
        P = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for u in np.linspace(0, 1, 5)[:-1]: P.append((x0 + (x1 - x0) * u + rng.uniform(-.018, .018), y0 + (y1 - y0) * u + rng.uniform(-.0022, .0022)))
        P.append(pts[-1]); out = []
        for a, h in P: o = hit((0, Y0 + h, oz), (math.sin(a), 0, math.cos(a))); out += [o[0] + o[1] * .0001] if o and (o[0] - Vector((0, Y0 + h, oz))).length > R(h) * .8 else []
        n = len(out) - 1; return [(tube(out, [w * 1.9 * (1 - .75 * i / n) for i in range(n + 1)], 6), K('clay', 0x120d10)), (tube([p + (p - Vector((0, p.y, oz))).normalized() * w * 1.1 for p in out], [w * (1 - .8 * i / n) for i in range(n + 1)], 6), SOULS)]
    A = lambda x, h: math.asin(max(-1, min(1, x / R(h)))); at = lambda i: (A(gap[i][0], gap[i][1]), gap[i][1])
    for i, rest, w in ((4, ((.72, .112), (.92, .126), (1.18, .104), (1.40, .112)), .0017), (4, ((.66, .134), (.84, .143)), .0012), (10, ((-.66, .122), (-.86, .106), (-1.10, .118), (-1.32, .098)), .0017), (10, ((-.60, .100), (-.74, .083)), .0012), (12, ((-.62, .163), (-.86, .168)), .0013), (2, ((.52, .164), (.80, .167)), .0014), (0, ((.06, .204),), .0013), (7, ((.16, .046), (-.02, .034)), .0014)): e += crack([at(i)] + list(rest), w * .78)
    # a key pattern in pale slip round the shoulder, and two lines under it
    def drawn(P, w):
        out, cur = [], []
        for a, h in P:
            o = hit((0, Y0 + h, oz), (math.sin(a), 0, math.cos(a))); o = o if o and (o[0] - Vector((0, Y0 + h, oz))).length > R(h) * .93 and (o[0] - Vector((0, Y0 + h, oz))).length < R(h) * 1.05 else None
            if o: cur.append(o[0] + o[1] * w * .25)
            if not o and cur or (a, h) == P[-1]:
                if len(cur) > 1: out.append((tube(cur, [w] * len(cur), 5), SLIP))
                cur = []
        return out
    n = 30
    for i in range(n): e += drawn([(math.pi + (i + u) / n * math.tau, .1310 + .0165 * v) for u, v in ((0, 0), (0, .5), (0, 1), (.36, 1), (.72, 1), (.72, .66), (.72, .32), (.36, .32), (.36, .64))], .00125)
    e += sum((drawn([(math.pi + k / 120 * math.tau, h) for k in range(121)], w) for h, w in ((.1285, .0011), (.1505, .0011), (.0735, .0013))), [])
    # the stone it stands on
    e += turned(block(.104, .0145, .092, 9, 0x5a5662, 9), 0, .05, 0, (0, F + .0145, 0))
    # what was in it: fills the belly, lifts the lid, runs down the front and creeps on over the edge
    lo, hi = (-.146, F - .004, -.120), (.146, Y0 + .275, .146); r_ = Clay(lo, hi, .0021); top = F + .029
    r_.add(E((0, Y0 + .120, oz), (.086, .056, .086)), .001).add(E((.002, Y0 + .124, oz + .064), (.034, .052, .038)), .010).add(E((-.012, Y0 + .100, oz + .076), (.021, .024, .029)), .010).add(E((.016, Y0 + .142, oz + .072), (.017, .018, .024)), .010)
    r_.add(E((.006, Y0 + .214, oz), (.043, .024, .043)), .004).add(E((.024, Y0 + .230, oz + .008), (.028, .020, .030)), .012)
    for P, w in ((((-.10, .090), (-.19, .066), (-.27, .040), (-.31, .010)), .0092), (((-.03, .068), (-.08, .046), (-.06, .022), (-.09, .002)), .0115), (((.07, .070), (.09, .046), (.14, .024), (.12, .002)), .0105), (((.16, .080), (.25, .056), (.32, .032), (.36, .006)), .0080)):             # over the edge of the hole and down the front
        r_.add(Pa([tuple(skin(a, h, .0015)) for a, h in P], [w * k for k in (1.05, .80, .72, 1.0)[:len(P)]], 6), .007); a, h = P[-1]; r_.add(E(tuple(skin(a, max(h, .004), .002)), (w * 1.15, w * 1.3, w * 1.1)), .005)
    for a, h1, w in ((.35, .176, .0080), (1.15, .160, .0072), (-.55, .186, .0070), (2.7, .172, .0070), (-2.5, .180, .0070), (.0, .196, .0066)):                       # over the lip
        r_.add(Pa([tuple(Vector((math.sin(a) * .038, Y0 + .222, math.cos(a) * .038 + oz))), tuple(Vector((math.sin(a) * .056, Y0 + .2300, math.cos(a) * .056 + oz))), tuple(Vector((math.sin(a) * .0640, Y0 + .222, math.cos(a) * .0640 + oz))), tuple(Vector((math.sin(a) * (max(.049, R((h1 + .21) / 2)) + .006), Y0 + (h1 + .213) / 2, math.cos(a) * (max(.049, R((h1 + .21) / 2)) + .006) + oz))), tuple(skin(a, h1, .003))], [w, w * .9, w * .8, w * .62, w * .95], 5), .007)
    r_.add(E((.002, top, .060), (.066, .0085, .040)), .008).add(E((-.030, top, .050), (.040, .0100, .036)), .008)
    arms = [((-.040, .076), (-.066, .090), (-.082, .104), (-.100, .118), (-.118, .112)), ((.008, .080), (.012, .092), (.006, .108), (.022, .124), (.044, .130)), ((.048, .070), (.080, .072), (.104, .080), (.118, .096), (.112, .116)), ((-.048, .056), (-.086, .046), (-.110, .034), (-.122, .010), (-.116, -.014))]
    for P in arms:
        hs = [top + .002 if abs(x) < .100 and z < .088 else top - .003 if abs(x) < .107 and z < .096 else F + .0035 for x, z in P]; r_.add(Pa([(x, h, z) for (x, z), h in zip(P, hs)], [.0105, .0092, .0084, .0074, .0062], 6, (1, .8, 1)), .008); x, z = P[-1]; r_.add(E((x, F + .003, z), (.0130, .0060, .0110)), .006); x, z = P[3]; r_.add(E((x, F + .002, z), (.0120, .0055, .0120)), .006)
    for P in (((-.020, .150), (-.014, .128), (-.022, .108), (-.012, .090)), ((.016, .160), (.022, .138), (.014, .120), (.020, .100)), ((.0, .166), (.002, .146), (-.004, .122))): r_.line([r_.snap((x, Y0 + h, oz + .02), (0, 0, 1), .12) for x, h in P], .0016, .0020, 5)           # veins
    r_.rough(.018, .0026, 8, 4); r_.rough(.050, .0014, 3, 2); r_.rough(.007, .0007, 5, 2); r_.cut(Sl((0, F - .05, 0), (.5, .05, .5), .001), .001); rot = [(lump(r_, 21000), ROT)]; sl = surface(rot); e += rot
    lights = []
    def boil(p, n, r): X, Y, Z = frame(n); lights.append((p - n * r * .30, r * 1.05, Z)); return [(put(ball((0, 0, 0), 1, (1, 1, .82), 3), p - n * r * .30, X * r, Y * r, Z * r), SOULS), (put(tube([(math.sin(a), math.cos(a), 0) for a in np.linspace(0, math.tau, 25)], [.26] * 25, 6), p + n * r * .04, X * r, Y * r, Z * r), SLIME)]
    def spore(p, n, L_, lean): b = p + n * L_ + lean; lights.append((b, .0044, Vector((0, .25, 1)).normalized())); return [(curl([p - n * .002, p + n * L_ * .5 + lean * .2, b], [.0030, .0016, .0013], 7, 1, 5), SLIME), (ball(b, .0036, (1, 1.12, 1), 2), SOULS)]
    for a, h, r in ((-.02, .130, .0100), (.17, .112, .0066), (-.20, .108, .0072), (.10, .152, .0058), (-.16, .150, .0050), (.02, .092, .0056), (-.30, .062, .0040), (.33, .058, .0036), (-.05, .036, .0048)): o = sl((0, Y0 + h, oz), (math.sin(a), 0, math.cos(a))); e += boil(o[0], o[1], r) if o else []
    for x, z, r in ((-.034, .078, .0062), (.022, .074, .0050), (-.008, .088, .0042), (.050, .070, .0040), (-.066, .090, .0040), (-.100, .118, .0052), (.022, .124, .0050), (.118, .096, .0050), (-.122, .010, .0050), (.044, .130, .0036), (.112, .116, .0038)): o = sl((x, F + .070, z), (0, -1, 0), False); e += boil(o[0], o[1], r) if o else []
    for x, z, h, lx, lz in ((-.052, .070, .020, -.006, .003), (-.018, .092, .016, .003, .005), (.036, .084, .022, .005, .004), (.066, .072, .015, .004, .002), (-.116, .112, .017, -.004, .003), (.034, .128, .014, .004, .003), (.114, .106, .018, .003, .002), (-.118, -.010, .016, -.004, -.002), (-.090, .044, .014, -.003, .004)): o = sl((x, F + .070, z), (0, -1, 0), False); e += spore(o[0], (o[1] + Vector((0, 1, 0))).normalized(), h, Vector((lx, 0, lz))) if o else []
    # the lid, pushed up on one side
    LD = [(.0001, .0), (.044, .0), (.0445, .004), (.0600, .0045), (.0625, .0075), (.0610, .0110), (.0520, .0145), (.0400, .0235), (.0220, .0300), (.0100, .0325), (.0065, .0360), (.0085, .0405), (.0125, .0455), (.0125, .0505), (.0080, .0555), (.0001, .0570)]; lid = [ringed([tuple(p) for p in arc_rows(LD, 60)], CL, 80)] + [around((0, .0165, 0), .0496, .0018, CL, 80), around((0, .0262, 0), .0332, .0016, CL, 80)]
    e += turned(lid, .10, 0, .30, (.004, Y0 + .2335, oz + .002))
    for x, z, rx, ry_, k in ((.070, .112, .2, .9, 1.0), (-.040, .122, -.15, 2.2, .85), (-.082, .078, .1, .3, .7)):                    # bits of the hole
        g = plate([(-.016, -.010), (.004, -.014), (.017, -.002), (.008, .012), (-.010, .010)], .0070, -.0035); y = (F if z > .096 or abs(x) > .108 else top) + .0044; e.append((put(g, (x, y, z), (math.cos(ry_) * k, rx * .2, math.sin(ry_) * k), (-math.sin(ry_) * k, 0, math.cos(ry_) * k), (0, 1, 0)), CL))
    def glow(P, N, C):                                                                               # hot in the middle, deep teal at the rim
        out = np.tile(np.array((.02, .50, .38)), (len(P), 1))
        for p, r, n in lights: q = np.linalg.norm(P - np.array(p), axis=1) < r * 1.25; f = np.clip(N[q] @ np.array(n), 0, 1); out[q] = ramp3(f, ((0, (.004, .10, .09)), (.55, (.01, .34, .27)), (.86, (.06, .80, .60)), (1, (.55, 1, .86))))
        return out
    stood('miasma', hug_floor(e), None, gpaint=glow, mid=(0, .010), tex=2048, fs=1.5, glow=1.25)

def build(part): globals()[part]()