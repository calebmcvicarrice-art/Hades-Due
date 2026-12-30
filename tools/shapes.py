# Small natural and crafted things used all over: feathers, leaves, rope, chain, stitches, rivets, flames.
from kit import *

def grid_shell(top, nu, nv, thick):
    """a thin curved sheet from top(u, v) -> (x, y, z), u and v 0..1, closed at the back"""
    P = [[Vector(top(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; vs, back = [], []
    for i in range(nu + 1):
        for j in range(nv + 1):
            a = P[min(i + 1, nu)][j] - P[max(i - 1, 0)][j]; b = P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]; n = a.cross(b); n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)); vs.append(V(*P[i][j])); back.append(V(*(P[i][j] - n * thick)))
    m = nv + 1; N = len(vs); f = lambda i, j: i * m + j; fs = []
    for i in range(nu):
        for j in range(nv): fs += [(f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)), (N + f(i, j), N + f(i, j + 1), N + f(i + 1, j + 1), N + f(i + 1, j))]
    for i in range(nu): fs += [(f(i, 0), N + f(i, 0), N + f(i + 1, 0), f(i + 1, 0)), (f(i, nv), f(i + 1, nv), N + f(i + 1, nv), N + f(i, nv))]
    for j in range(nv): fs += [(f(0, j), f(0, j + 1), N + f(0, j + 1), N + f(0, j)), (f(nu, j), N + f(nu, j), N + f(nu, j + 1), f(nu, j + 1))]
    return vs + back, fs

def quill(base, tip, width, col, bend=.12, face=(0, 0, 1), lift=.0, thick=.006, tip_=.58, nu=18, nv=8, shaft=True, cup=.22, notch=0.0):
    """one feather from base to tip. bend curves it sideways, lift raises the middle, cup folds it round its shaft"""
    a, b, f = Vector(base), Vector(tip), Vector(face).normalized(); d = b - a; L_ = d.length; d = d.normalized(); s = f.cross(d).normalized(); f = d.cross(s)
    mid = lambda t: a + d * L_ * t + s * bend * L_ * 4 * t * (1 - t) + f * lift * L_ * 4 * t * (1 - t)
    prof = lambda t: width * (min(1, (t / .22)) ** .7) * (1 if t < tip_ else math.sqrt(max(.0, 1 - ((t - tip_) / (1 - tip_)) ** 2.2))) + width * .04
    def top(u, v):
        e = v * 2 - 1; t = 1 - (1 - u) ** 1.45; w = prof(t); q = mid(min(1, t + .035 * abs(e) * (1 - t))) if notch == 0 else mid(t); return q + s * e * w - f * abs(e) ** 1.4 * w * cup
    out = [(grid_shell(top, nu, nv, thick), col)]
    if shaft: out.append((tube([mid(t) + f * thick * .3 for t in np.linspace(-.03, .93, 9)], [width * .075 * (1.25 - t) + .0006 for t in np.linspace(0, 1, 9)], 4), mix(col, (1, .95, .82), .45)))
    return out

def wing(root, d, k, col, n=(7, 8, 9), spread=(1.25, .12), z=0.0, tint2=None, face=(0, 0, 1), rng=None, sweep=.55, kind2=None):
    """bird wing in three layers of feathers opening to side d. k is its length"""
    rng = rng or random.Random(4); out = []; root = Vector(root); c2 = tint2 or mul(col, .8)
    bone_ = lambda t: root + Vector((d * k * (.42 * t), k * (.30 * math.sin(t * 2.0)), z))
    for layer, (cnt, ln, wd, zz) in enumerate(((n[0], 1.0, .085, 0.0), (n[1], .66, .075, .018), (n[2], .38, .062, .034))):
        for i in range(cnt):
            t = i / (cnt - 1); a = spread[0] + (spread[1] - spread[0]) * (1 - t) ** 1.1; a = spread[1] + (spread[0] - spread[1]) * t; L_ = k * ln * (.52 + .48 * math.sin(.45 + t * 1.9)) * rng.uniform(.95, 1.05); p = bone_(t) + Vector((0, 0, zz * k * 2)); q = p + Vector((d * math.cos(a) * L_, math.sin(a) * L_, -zz * k * .4)); c = mix(col, c2, clamp(rng.random() * .5 + (.25 if layer == 0 else 0)))
            out += quill(p, q, wd * k * rng.uniform(.92, 1.06), c, bend=-d * .07 * (1 - t * .6), thick=.006 * k, lift=.03, nu=18, nv=6, face=face)
    pts = [tuple(bone_(t) + Vector((0, 0, .075 * k))) for t in np.linspace(0, 1, 6)]; out.append((curl(pts, [.055 * k, .060 * k, .052 * k, .044 * k, .036 * k, .018 * k], 8, .7), col)); return out

def leaf(base, tip, width, col, lobes=0, face=(0, 0, 1), curl_=.12, thick=.004, nu=22, nv=12, teeth=0, depth=.45, stalk=.12):
    """a leaf: lobes=0 is olive or laurel, lobes=5 is vine or ivy"""
    a, b, f = Vector(base), Vector(tip), Vector(face).normalized(); d = b - a; L_ = d.length; d = d.normalized(); s = f.cross(d).normalized(); f = d.cross(s)
    if lobes:
        def top(u, v):                                                                       # polar sheet round the stalk
            an = (v - .5) * 2 * 2.55; q = abs(an) / 2.55; edge = (1 - depth * abs(math.sin(an * lobes * .598)) ** 1.15) * (1 - .30 * q ** 1.5) * (.93 + .09 * abs(math.sin(an * 8.5))); r = u * edge; x, y = math.sin(an) * r * width * 1.15, math.cos(an) * r * L_ * .72; h = -curl_ * L_ * r * r * (.8 + .5 * math.cos(an * lobes / 2.55)) + .02 * L_ * math.sin(an * 5) * r; return a + d * (y + L_ * .24) + s * x + f * h
    else:
        def top(u, v):
            e = v * 2 - 1; w = width * math.sin(math.pi * min(1, u * .97 + .015) ** .85) ** .85 * (1 + (.05 * math.sin(u * teeth * math.tau) if teeth else 0)); return a + d * L_ * u + s * e * w + f * (curl_ * L_ * math.sin(u * 2.6) - abs(e) ** 1.3 * w * -.35)
    out = [(grid_shell(top, nu, nv * (4 if lobes else 1), thick), col)]
    if stalk: out.append((tube([a - d * L_ * stalk, a, a + d * L_ * (.30 if lobes else .8)], [thick * 1.6, thick * 1.5, thick * .7], 5), mul(col, .7)))
    return out

def chain(pts, r, th, col, flat_=1.0):
    """links along a curve"""
    q, _ = spline(pts, [0] * len(pts), 14); P = [Vector(p) for p in q]; s = [0]
    for a, b in zip(P, P[1:]): s.append(s[-1] + (b - a).length)
    n = max(2, round(s[-1] / (r * 1.62))); out = []; at = lambda x: Vector([np.interp(x, s, [p[i] for p in P]) for i in range(3)])
    for i in range(n):
        x = (i + .5) / n * s[-1]; c = at(x); d = (at(x + r * .4) - at(x - r * .4)).normalized(); up = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0)); u = d.cross(up).normalized(); w = u.cross(d); side = u if i % 2 else (w * .92 + u * .38).normalized()
        out.append((tube([c + d * math.cos(k / 16 * math.tau) * r * 1.08 + side * math.sin(k / 16 * math.tau) * r * .70 for k in range(17)], [th] * 17, 6), col))
    return out

def cord(pts, r, col, twist=2, steps=8, n=6):
    """rope of twisted strands"""
    q, _ = spline(pts, [0] * len(pts), steps); P = [Vector(p) for p in q]; s = [0]
    for a, b in zip(P, P[1:]): s.append(s[-1] + (b - a).length)
    m = max(8, int(s[-1] / (r * .8))); at = lambda x: Vector([np.interp(x, s, [p[i] for p in P]) for i in range(3)]); out = []; frames = []; prev = None
    for i in range(m + 1):
        x = i / m * s[-1]; d = (at(min(s[-1], x + r)) - at(max(0, x - r))).normalized(); a = (prev - d * prev.dot(d)).normalized() if prev else d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))).normalized(); prev = a; frames.append((at(x), a, d.cross(a), x))
    for j in range(twist): out.append((tube([c + (a * math.cos(x / r * .62 + j * math.tau / twist) + b * math.sin(x / r * .62 + j * math.tau / twist)) * r * .52 for c, a, b, x in frames], [r * .56] * len(frames), n), col))
    return out

def stitches(pts, gap, L_, r, col, lift=(0, 0, 0)):
    """a running stitch along a line"""
    q, _ = spline(pts, [0] * len(pts), 12); P = [Vector(p) for p in q]; s = [0]; lf = Vector(lift)
    for a, b in zip(P, P[1:]): s.append(s[-1] + (b - a).length)
    at = lambda x: Vector([np.interp(x, s, [p[i] for p in P]) for i in range(3)]); n = max(1, int(s[-1] / gap)); return [(curl([at((i + .5) * gap - L_ / 2), at((i + .5) * gap) + lf, at((i + .5) * gap + L_ / 2)], [r * .6, r, r * .6], 5), col) for i in range(n)]

def tuft(roots, dirs, length, r, col, rng, sag=(0, -.3, 0), n=6, var=.25, kind='hair'):
    """locks of coarse hair: horsehair crests, manes, tassels"""
    out = []; g = Vector(sag)
    for p, d in zip(roots, dirs):
        p, d = Vector(p), Vector(d).normalized(); L_ = length * rng.uniform(1 - var, 1 + var); side = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * .16; pts = [p + (d + side * t) * L_ * t + g * L_ * t * t for t in np.linspace(0, 1, 5)]; q = rng.uniform(.8, 1.2)
        out.append((curl(pts, [r * .55, r * q, r * q * .95, r * .6 * q, r * .08], n, .72, 4), Tint(mul(col, rng.uniform(.62, 1.25)), kind)))
    return out

def blob(c, r, seed=0, amp=.12, freq=3.0, sub=4, s=(1, 1, 1)):
    """lumpy ball: coals, clouds, fruit"""
    vs, fs = ball((0, 0, 0), 1, sub=sub); o = Vector((seed * 7.3, seed * 1.7, 0)); c = Vector(c); out = []
    for v in vs: p = T(v); k = 1 + amp * noise.noise(p * freq + o) + amp * .5 * noise.noise(p * freq * 2.3 + o); out.append(V(*(c + Vector((p.x * s[0], p.y * s[1], p.z * s[2])) * r * k)))
    return out, fs

def flame(c, h, w, rng, layers=((1, (.9, .22, .02)), (.72, (1, .55, .06)), (.42, (1, .92, .55))), n=5, dark=1.0):
    """stylised tongues of fire, drawn unlit"""
    out = []; c = Vector(c)
    for k, (s, col) in enumerate(layers):
        for i in range(n if k == 0 else max(1, n - 1 - k)):
            a = (i / max(1, n - 1) - .5) * 1.6 * (1 - k * .25); x = math.sin(a) * w * .6 * s; top = h * s * (1 - abs(a) * .45) * rng.uniform(.85, 1.12); lean = rng.uniform(-.25, .25) * w; out.append((curl([c + Vector((x * .5, -.02 * h, k * w * .10)), c + Vector((x * 1.15, top * .30, k * w * .13)), c + Vector((x * .85 + lean, top * .68, k * w * .10)), c + Vector((x * 1.05 + lean * 1.8, top, k * w * .06))], [w * .20 * s, w * .30 * s, w * .17 * s, .0008], 8, .6, 6), Tint(tuple(q * dark for q in col), 'glow')))
    return out

# ---------------- more building blocks for the relics ----------------
def strap(path, across, thick=.008, steps=6, puff=.35, n=12):
    """a leather strap with soft edges. across: direction and width, one vector or one per point"""
    many = hasattr(across[0], '__len__'); pts, _ = spline(path, [0] * len(path), steps); P = [Vector(p) for p in pts]; W = [Vector(w) for w in spline(across, [0] * len(across), steps)[0]] if many else [Vector(across)] * len(P); vs, prev = [], None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); w = W[i] - d * W[i].dot(d); h = w.length / 2; w = w.normalized(); m = d.cross(w)
        if prev and m.dot(prev) < 0: m = -m
        prev = m
        for k in range(n): a = k / n * math.tau; c, s = math.cos(a), math.sin(a); x = math.copysign(abs(c) ** .5, c); vs.append(V(*(p + w * h * x + m * math.copysign(abs(s) ** .7, s) * thick / 2 * (1 + puff * (1 - x * x)))))
    r = len(P); return vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(r - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple(range((r - 1) * n, r * n))]

def loop(c, r, th, axis=(0, 0, 1), n=32, sides=8, k=1.0):
    """a closed ring round an axis; k squashes it"""
    a = Vector(axis).normalized(); u = a.cross(Vector((0, 1, 0)) if abs(a.y) < .9 else Vector((0, 0, 1))).normalized(); w = a.cross(u); c = Vector(c); return tube([c + u * math.cos(i / n * math.tau) * r + w * math.sin(i / n * math.tau) * r * k for i in range(n + 1)], [th] * (n + 1), sides)

def buckle(c, w, h, th, col, right=(1, 0, 0), up=(0, 1, 0), prong=True):
    """a rounded square buckle with its pin"""
    c, r, u = Vector(c), Vector(right).normalized(), Vector(up).normalized(); f = r.cross(u); q = [(math.copysign(abs(math.cos(a)) ** .4, math.cos(a)) * w / 2, math.copysign(abs(math.sin(a)) ** .4, math.sin(a)) * h / 2) for a in np.linspace(0, math.tau, 41)]; out = [(tube([c + r * x + u * y for x, y in q], [th] * 41, 8), col)]
    if prong: out += [(curl([c - r * w * .5 + f * th * .6, c + f * th * 1.5, c + r * w * .56 + f * th * .9], [th * .75, th * .7, th * .45], 7), col)]
    return out

scaly = lambda col: kind_of(col) if kind_of(col) in SNAKES else 'scales'                # dyed green or whatever the colour is, unless it asks for one of the other skins
def coil(pts, radii, col, steps=6, n=9):
    """the scaly body of a snake"""
    return (curl(pts, radii, n, 1.0, steps), Tint(col, scaly(col)))

_SER = {}
def viper(at, look, up, k, col, eye=(1.0, .72, .10), jaw=.35, tongue=True, lite=False):
    """a snake's head about k long. at: where the neck ends, look: where it points"""
    key = (round(jaw, 2), lite)
    if key not in _SER:
        E, Pa = Clay.ell, Clay.path; c = Clay((-.42, -.42, -.22), (.42, .42, 1.15), .017)
        c.add(Pa([(0, .0, -.15), (0, .01, .10), (0, .05, .36), (0, .055, .66), (0, .02, .92)], [.185, .200, .215, .165, .095], 6, (1.22, .74, 1)), .04)
        for d in (-1, 1): c.add(E((d * .20, -.01, .26), (.135, .12, .24)), .06); c.add(Pa([(d * .13, .175, .30), (d * .175, .185, .46), (d * .135, .135, .66)], [.035, .050, .030]), .04); c.cut(E((d * .195, .115, .485), (.062, .066, .085)), .02); c.cut(E((d * .062, .055, .985), (.018, .018, .03)), .01); c.push((d * .21, .02, .68), (.05, .05, .10), -.022)
        c.cut(Clay.field((-.42, -.42, .22), (.42, .10, 1.15), lambda x, y, z: np.maximum(y + .055 + .03 * np.sin((z - .2) * 4) + (z - .25) * .02, .24 - z)), .015); c.rough(.09, .006, 2, 2); top = geo_of(thin(c.mesh(), 1100 if lite else 2600)); c = Clay((-.40, -.45, -.10), (.40, .25, 1.05), .017); c.add(Pa([(0, -.05, .05), (0, -.075, .34), (0, -.075, .64), (0, -.055, .86)], [.165, .175, .135, .080], 6, (1.25, .42, 1)), .03); c.cut(Pa([(0, .01, .30), (0, .005, .62), (0, .01, .85)], [.10, .085, .05], 4, (1.2, .5, 1)), .02); low = geo_of(thin(c.mesh(), 420 if lite else 1100)); _SER[key] = (top, low)
    top, low = _SER[key]; skin_ = Tint(col, scaly(col)); parts = [(top, skin_)] + turned([(low, Tint(mix(col, (.85, .80, .62), .45), scaly(col)))], jaw, 0, 0, (0, -.02, .02))
    for d in (-1, 1): parts += [(ball((d * .190, .118, .490), .062, (.85, 1, 1.15), 3), Tint(eye, 'gem')), (ball((d * .236, .122, .505), .030, (.45, 1.25, .50), 2), K('glaze', 0x050302)), (curl([(d * .075, -.035, .86), (d * .080, -.13, .88), (d * .072, -.215, .83)], [.022, .015, .002], 7), K('bone', 0xf4ead0))]
    if tongue: parts += [(curl([(0, -.10, .45), (0, -.12, .90), (0, -.10, 1.12)], [.030, .020, .017], 6, .5), K('flesh', 0xb01828))] + [(curl([(0, -.10, 1.10), (d * .05, -.08, 1.24), (d * .10, -.10, 1.36)], [.016, .012, .002], 6, .6), K('flesh', 0xb01828)) for d in (-1, 1)]
    f = Vector(look).normalized(); u = Vector(up); u = (u - f * u.dot(f)).normalized(); r = u.cross(f); a = Vector(at); M = lambda p: a + (r * p.x + u * p.y + f * p.z) * k; return [(([V(*M(T(v))) for v in vs], fs), c) for (vs, fs), c in parts]

# ---------------- every relic: about .45 tall, standing in the middle of its own little space ----------------
def relic(name, parts, paint=None, fit=(.50, .50), extra=None, gpaint=None, **k):
    """scales the model down if it is too big and stands it in the middle; fit=None leaves it where it is. extra: {ending: parts} are models of their own that stay in place on it"""
    extra = extra or {}
    if fit:
        P = np.concatenate([np.array([T(v)[:] for v in vs]) for (vs, fs), c in parts + [q for x in extra.values() for q in x]]); lo, hi = P.min(0), P.max(0); s = min(1, fit[0] / (hi[0] - lo[0]), fit[1] / (hi[1] - lo[1])); h = (hi[1] - lo[1]) * s; c0 = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2)); o = Vector((0, .027 if h < .486 else -.216 + h / 2, 0))
        move = lambda ps: [(([V(*((T(v) - c0) * s + o)) for v in vs], fs), c) for (vs, fs), c in ps]; parts = move(parts); extra = {n: move(x) for n, x in extra.items()}; PICS.update({n: [(O - c0) * s + o, A * s, B * s] for n, (O, A, B) in PICS.items()}); pt, gp = paint, gpaint; paint = (lambda q, c: pt((q - o) / s + c0, c)) if pt else None; gpaint = (lambda P, N, C: gp((P - np.array(o)) / s + np.array(c0), N, C)) if gp else None; print('SAY %s fitted x%.2f' % (name, s), flush=True)
    k = dict(dict(tex=1024, fs=1.7, reach=.05), **k); make('relic_' + name, parts, paint, gpaint=gpaint, **k)
    for n, x in extra.items(): make('relic_%s_%s' % (name, n), x, paint, gpaint=gpaint, **k)

# ---------------- pots, liquids and painted pictures ----------------
@kind('liquid', round=.002)
def _(g):
    P = g.P; n = g.noise(P, 11, 4, .5, .6); c = g.scale(g.tint, .55 + .8 * n); c = g.mix(g.edge * .35, c, g.scale(g.tint, 1.9)); c = g.mix(g.cav * .6, c, g.scale(g.tint, .22)); return c, .05 + g.noise(P, 30, 3) * .07, 0.0, (n - .5) * .0022

def arc_rows(prof, rows):
    """points spread evenly along a profile"""
    P = np.array(spline([(r, y, 0) for r, y in prof], [0] * len(prof), 6)[0])[:, :2]; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t = np.linspace(0, s[-1], rows + 1); return np.stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], 1)
def vessel(prof, col, rows=70, n=96, warp=None, c=(0, 0, 0)):
    """a thrown pot. prof runs from inside the mouth over the lip and down to the foot: (radius, height). warp(r, y, a) may bend it"""
    q = arc_rows(prof, rows)
    def f(t, a): r, y = q[round(t * rows)]; r, y = warp(r, y, a) if warp else (r, y); r = max(.0005, r); return (c[0] + math.sin(a) * r, c[1] + y, c[2] + math.cos(a) * r)
    return loft(f, rows, n), col
def bunch(c, r, rng, hues, rows=(1, 4, 6, 6, 5, 3, 1), stem=None, sub=3, squash=.85):
    """a heavy bunch of grapes hanging from c"""
    c, p = Vector(c), []
    for j, m in enumerate(rows):
        R = 0 if m == 1 else r * m * .92 / math.pi * 1.0
        for k in range(m): a = (k + .5 * (j % 2)) / m * math.tau + rng.uniform(-.12, .12); q = c + Vector((math.sin(a) * R, -(j + .8) * r * 1.34, math.cos(a) * R * squash)) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * r * .10; p.append((ball(q, r * rng.uniform(.92, 1.08), (1, 1.06, 1), sub), K('fruit', rng.choice(hues))))
    p.append((curl([c + Vector(stem or (0, r * 1.6, 0)), c + Vector((0, r * .2, 0)), c - Vector((0, len(rows) * r * .8, 0))], [r * .26, r * .22, r * .10], 7), K('wood', 0x6a5a2c))); return p

PICS = {}
def picture(name, img, o=(0, 0, 0), ux=(.5, 0, 0), uy=(0, .5, 0), base='paper', wrap=False):
    """registers a material: another recipe with a picture on it. img: rows from the top, colours 0..1. o: its middle, ux and uy: half its width and height as vectors in game space. wrap rolls it round a loft"""
    h, w = img.shape[:2]; i = bpy.data.images.new(name, w, h); p = np.ones((h, w, 4), np.float32); p[..., :3] = np.clip(img[..., :3], 0, 1); i.pixels.foreach_set(p[::-1].ravel()); i.pack(); PICS[name] = [Vector(o), Vector(ux), Vector(uy)]; fn, opt = KINDS[base]
    def f(g):
        c, r, m, hh = fn(g)
        if wrap: x, y, z = g.sep(g.G); uv = g.comb(g.m('ARCTAN2', z, y) / math.tau + .5, 1.0 - g.along, 0.0)
        else: O, A, B = [V(*q) for q in PICS[name]]; A = A * (.5 / A.length_squared); B = B * (.5 / B.length_squared); x, y, z = g.sep(g.new('ShaderNodeTexCoord').outputs['Object']); uv = g.comb(x * A.x + y * A.y + z * A.z + (.5 - A.dot(O)), x * B.x + y * B.y + z * B.z + (.5 - B.dot(O)), 0.0)
        t = g.new('ShaderNodeTexImage', image=i, extension='REPEAT' if wrap else 'EXTEND'); g.put(t.inputs[0], uv); return g.mulv(c, t.outputs[0]), r, m, hh
    KINDS[name] = (f, opt); return K(name, 0xffffff)
def rgb(c): return np.array(tuple(hexc(c)) if isinstance(c, int) else tuple(c), np.float32)
def canvas(h, w, c): return np.tile(rgb(c), (h, w, 1)).astype(np.float32)
def lay(img, m, c, k=1.0): m = np.clip(m, 0, 1)[..., None] * k; img[:] = img * (1 - m) + rgb(c) * m
def ink(img, pts, width, c, k=1.0, taper=0.0, bend=True):
    """a brush stroke through pixel points (x, y)"""
    h, w = img.shape[:2]; q = [p[:2] for p in spline([(x, y, 0) for x, y in pts], [0] * len(pts), 8)[0]] if bend and len(pts) > 2 else pts; m = np.zeros((h, w), np.float32); n = max(1, len(q) - 1)
    for i, ((ax, ay), (bx, by)) in enumerate(zip(q, q[1:])):
        t0 = width / 2 * (1 - taper * i / n); x0, x1, y0, y1 = int(max(0, min(ax, bx) - width - 2)), int(min(w, max(ax, bx) + width + 3)), int(max(0, min(ay, by) - width - 2)), int(min(h, max(ay, by) + width + 3))
        if x1 <= x0 or y1 <= y0: continue
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); L2 = (bx - ax) ** 2 + (by - ay) ** 2 + 1e-9; t = np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / L2, 0, 1); d = np.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)); m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], np.clip(t0 - d + .5, 0, 1))
    lay(img, m, c, k)
def fog(h, w, cells, seed=1, octaves=4):
    """soft flat noise, 0..1"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        cy, cx = max(1, round(cells * h / w)) * 2 ** o, cells * 2 ** o; g = r.random((cy + 2, cx + 2)).astype(np.float32); y, x = np.linspace(0, cy, h, endpoint=False), np.linspace(0, cx, w, endpoint=False); i, j = y.astype(int), x.astype(int); fy, fx = y - i, x - j; fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
        out += amp * (g[i][:, j] * (1 - fy) * (1 - fx) + g[i][:, j + 1] * (1 - fy) * fx + g[i + 1][:, j] * fy * (1 - fx) + g[i + 1][:, j + 1] * fy * fx); tot += amp; amp *= .5
    return out / tot
def sprite(key):
    """a picture out of sprites.js as rows from the top, with see-through"""
    import re, base64, tempfile
    s = open(os.path.join(ROOT, 'sprites.js')).read(); m = re.search(r'"?%s"?\s*:\s*"data:image/(\w+);base64,([^"]+)"' % key, s); p = os.path.join(tempfile.gettempdir(), 'hd_%s.%s' % (key, m.group(1))); open(p, 'wb').write(base64.b64decode(m.group(2))); i = bpy.data.images.load(p); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, w, 4)[::-1]

def resize(a, h, w):
    """smooth resampling of a flat picture"""
    H, W = a.shape; y, x = np.clip((np.arange(h) + .5) * H / h - .5, 0, H - 1), np.clip((np.arange(w) + .5) * W / w - .5, 0, W - 1); i, j = np.minimum(y.astype(int), H - 2), np.minimum(x.astype(int), W - 2); fy, fx = (y - i)[:, None], (x - j)[None]; return a[i][:, j] * (1 - fy) * (1 - fx) + a[i][:, j + 1] * (1 - fy) * fx + a[i + 1][:, j] * fy * (1 - fx) + a[i + 1][:, j + 1] * fy * fx
def slot_reel(r, hw, order=(2, 6, 1, 4)):
    """a reel out of the machine with the real symbols on it, axle upright"""
    au = K('gold', 0xeab040); W_ = 300; H_ = max(250, round(W_ * 2 * hw * len(order) / (math.tau * r))); strip = []
    for i in order:
        q = sprite('s%d' % i); k = 252; f = np.stack([resize(q[..., j], k, k) for j in range(4)], -1); cell = canvas(W_, H_, 0xf3e6c4); y0, x0 = (W_ - k) // 2, (H_ - k) // 2; a = np.zeros((W_, H_), np.float32); full = np.zeros((W_, H_, 3), np.float32); u0, u1 = max(0, x0), min(H_, x0 + k); a[y0:y0 + k, u0:u1] = f[:, u0 - x0:u1 - x0, 3]; full[y0:y0 + k, u0:u1] = f[:, u0 - x0:u1 - x0, :3]; sh = np.roll(np.roll(a, 6, 0), 5, 1); cell *= (1 - .35 * sh * (1 - a))[..., None]; cell = cell * (1 - a[..., None]) + full * a[..., None]; cell[:5] = rgb(0x8a6428); strip.append(np.rot90(cell, -1))
    img = np.concatenate(strip, 1); lay(img, fog(H_, W_ * len(order), 24, 3) * .5 - .1, 0x9a7a44); reel = [(loft(lambda t, a: (math.sin(a) * r, hw - t * hw * 2, math.cos(a) * r), 10, 128), picture('strip', img, base='bone', wrap=True))]
    for s in (-1, 1):
        y = s * (hw + .006); reel += [(loop((0, y, 0), r + .002, .0085, (0, 1, 0), 64, 10), au), (loop((0, y, 0), r - .014, .0045, (0, 1, 0), 56, 8), au), (lathe([(.001, y + s * .016), (.013, y + s * .015), (.019, y + s * .010), (.021, y + s * .002), (.021, y - s * .012), (.001, y - s * .012)][::-s], 24), au), (lathe([(.001, y - s * .004), (r - .012, y - s * .004), (r - .012, y - s * .009), (.001, y - s * .009)][::-s], 32), K('wood', 0x4a2a18))]
        reel += [(curl([(math.sin(a) * .015, y, math.cos(a) * .015), (math.sin(a) * .045, y + s * .003, math.cos(a) * .045), (math.sin(a) * (r - .004), y, math.cos(a) * (r - .004))], [.0065, .0048, .0068], 8), au) for a in np.arange(8) / 8 * math.tau]; reel += [(ball((math.sin(a) * (r + .004), y + s * .007, math.cos(a) * (r + .004)), .0038, sub=2), K('oldgold', 0xd8a040)) for a in np.arange(24) / 24 * math.tau]
    return reel

def crag(spots, col, seed=1, tris=9000, y=-.2165, vox=.0024, amp=.0110):
    """a lump of rock, flat underneath. spots: (x, y, z, size)"""
    P = np.array([s[:3] for s in spots]); R = max(s[3] for s in spots); c = Clay(tuple(P.min(0) - R * 1.5), tuple(P.max(0) + R * 1.4), vox)
    for x, y0, z, r in spots: c.add(Clay.ell((x, y0, z), (r * 1.15, r * .85, r)), .012)
    c.rough(.040, amp, seed, 5); c.cut(Clay.slab((0, y - .05, 0), (.8, .05, .8), .002), .002); return geo_of(thin(c.mesh(), tris)), col
