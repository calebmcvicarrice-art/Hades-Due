# Hades' relics: black candle, Cerberus' collars, Charon's coin, the stolen crown, the soul lantern.
# What the game draws unlit or switches on and off is a model of its own: relic_<id>_glow and relic_collar_lit1..3
import kit
from kit import *
from shapes import *
from symbols import lump
from bones import skull
from hades import cut_gem
from king import crown_parts
from mathutils.bvhtree import BVHTree

E, Pa = Clay.ell, Clay.path
SOUL = Tint((.10, .88, .72), 'glow'); LIT = (.10, .62, .52)
IRON, STEEL, AU, OAU, STONE = K('blackiron', 0x666c78), K('steel', 0xa4acb6), K('gold', 0xe8b03a), K('oldgold', 0xc08e36), K('stone', 0x7a746c)

def surface(parts):
    """finds the skin of some parts: hit(inside point, direction) -> (point, normal)"""
    vs, fs = [], []
    for (v, f), _ in parts: n = len(vs); vs += v; fs += [tuple(i + n for i in q) for q in f]
    tree = BVHTree.FromPolygons(vs, fs)
    def hit(p, d, last=True):
        o, dr, best = V(*p), V(*d).normalized(), None
        for _ in range(8):
            q, n, _, _ = tree.ray_cast(o, dr, 2.0)
            if q is None: break
            best = (T(q), T(n)); o = q + dr * 1e-5
            if not last: break
        return best
    return hit
def aim(geo, at, d, k=1.0):
    """stand a lathe (axis y) at a point, pointing along d"""
    q = Vector((0, 1, 0)).rotation_difference(Vector(d).normalized()); o = Vector(at); vs, fs = geo; return [V(*(q @ T(v) * k + o)) for v in vs], fs
def oval(a, b, roll, r=.0046, w=.0125, col=IRON):
    """one chain link from a to b"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); L_ = (b - a).length / 2 + r * 1.05; c = (a + b) / 2; s1 = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))).normalized(); side = s1 * math.cos(roll) + d.cross(s1) * math.sin(roll)
    return tube([c + d * (math.cos(t) * w * .95 + (L_ - w * .95) * clamp(math.cos(t) * 3, -1, 1)) + side * math.sin(t) * w for t in np.linspace(0, math.tau, 41)], [r] * 41, 8), col
def run(js, r=.0046, w=.0125, col=IRON): return [oval(a, b, .75 if i % 2 else -.75, r, w, col) for i, (a, b) in enumerate(zip(js, js[1:]))]
def ramp3(t, stops):
    t = np.clip(t, 0, 1); x = [s[0] for s in stops]; return np.stack([np.interp(t, x, [s[1][i] for s in stops]) for i in range(3)], 1)
def smooth(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

# ---------------- soul fire ----------------
def fires(spots):
    """tongues of soul fire at (x, y, z, size)"""
    return [(curl([(x, y + .001 * s, z), (x + .0010 * s, y + .014 * s, z), (x - .0022 * s, y + .034 * s, z), (x + .0045 * s, y + .062 * s, z), (x + .0005 * s, y + .094 * s, z)], [.0034 * s, .0138 * s, .0152 * s, .0072 * s, .0004], 14, 1, 7), SOUL) for x, y, z, s in spots]
def fire_paint(spots, orbs=()):
    def f(P, N, C):
        d = np.stack([np.hypot(P[:, 0] - x, P[:, 2] - z) + np.maximum(0, y - .004 - P[:, 1]) * 9 for x, y, z, s in spots], 1); j = d.argmin(1); y0, s0 = np.array([q[1] for q in spots])[j], np.array([q[3] for q in spots])[j]; t = np.clip((P[:, 1] - y0) / (.094 * s0), 0, 1); face = np.clip(np.abs(N[:, 2]), 0, 1)
        edge = ramp3(t, ((0, (.02, .16, .38)), (.22, (.02, .55, .60)), (.65, (.06, .84, .68)), (1, (.22, 1, .82)))); k = (face ** 2.0 * smooth(.05, .30, t) * (1 - smooth(.52, .95, t)))[:, None]; out = edge * (1 - k) + np.array((.88, 1, .95)) * k
        for (x, y, z), r in orbs: q = np.linalg.norm(P - np.array((x, y, z)), axis=1) < r * 1.3; k = (face ** 1.6)[:, None]; out = np.where(q[:, None], np.array((.03, .66, .56)) * (1 - k) + np.array((.88, 1, .95)) * k, out)
        return out
    return f

# ---------------- three black candles guttering on a skull ----------------
def candle():
    rng = random.Random(13); k = .262; O = (0, -.046, .014); Rm = Euler((-.04, .20, 0), 'XYZ').to_matrix(); W = lambda *p: Rm @ Vector(p) * k + Vector(O); sk = turned(skull(9500, True, .10, 0xd8c69c), -.04, .20, 0, O, k); hit = surface(sk); e = list(sk) + [(ball(W(d * .150, -.035, .135), .090 * k, (1, 1, .9), 3), K('bone', 0x3a2c1e)) for d in (-1, 1)]; WAX = K('wax', 0x3a3444)
    c = Clay((-.158, -.216, -.140), (.158, .200, .178), .0024); c.add(E((0, .070, -.006), (.067, .027, .074)), .010); spots = []
    for x, z, r, top in ((-.0515, .006, .0225, .134), (.0505, -.002, .0215, .106), (.002, -.010, .0275, .184)):                 # the candles, side ones first
        b = hit((x, .0, z), (0, 1, 0))[0].y; c.add(Pa([(x, b - .014, z), (x * 1.01, b + .006, z), (x + .0014, (b + top) / 2, z - .001), (x, top, z)], [r * 1.50, r * 1.12, r, r * .97], 5), .010); c.cut(Clay.slab((x, top + .034, z), (r * 1.04, .034, r * 1.04), .002), .005); c.cut(E((x, top + .002, z), (r * .70, .0085, r * .70)), .004); spots.append((x, top - .004, z, r / .0262))
        for i in range(9):                                                                                                   # runs of wax
            a = i / 9 * math.tau + x * 20 + rng.uniform(-.2, .2); l_ = rng.uniform(.22, 1.0) * (top - b); f = lambda m, y: (x + math.sin(a) * r * m, y, z + math.cos(a) * r * m); w = rng.uniform(.85, 1.25); c.add(Pa([f(.84, top - .0025), f(1.0, top - .008), f(1.03, top - l_ * .6), f(1.07, top - l_)], [.0042 * w, .0044 * w, .0036 * w, .0052 * w], 4), .004); c.add(E(f(1.09, top - l_ - .001), (.0060 * w, .0088 * w, .0060 * w)), .003)
        e.append((curl([(x, top - .010, z), (x + .0005, top + .004, z), (x + .0032, top + .0125, z)], [.0024, .0022, .0014], 8), K('cloth', 0x120d0c)))
    C0 = W(0, .14, -.06)
    for a, reach, w, floor in ((.12, 1.24, .0112, 0), (-.42, 1.12, .0100, 0), (.56, 1.16, .0108, 0), (.98, 1.70, .0124, 0), (-.92, 1.86, .0126, 0), (1.48, 2.10, .0126, 1), (-1.42, 2.12, .0130, 1), (2.0, 1.9, .013, 0), (-2.0, 1.8, .013, 0), (2.6, 2.1, .013, 0), (3.14, 2.3, .013, 0), (-2.6, 2.0, .013, 0), (.32, .90, .0090, 0), (-.16, .98, .0088, 0), (.76, .96, .0094, 0), (-.66, .92, .0094, 0)):
        ts = np.linspace(.40, reach, 15); D = [Vector((math.sin(a + .2) * math.sin(t), math.cos(t), math.cos(a + .2) * math.sin(t))) for t in ts]; r = [(hit(C0, d)[0] - C0).length for d in D]
        for _ in range(30): r = [r[0]] + [max(r[i], (r[i - 1] + r[i + 1]) / 2 - .0002) for i in range(1, 14)] + [r[14]]
        pts = [C0 + d * (q + w * .22) for d, q in zip(D, r)]; c.add(Pa([tuple(p) for p in pts], [w * (1.18 - .52 * i / 14) for i in range(15)], 2), .006)
        if floor: p = pts[-1]; q = Vector((p.x * 1.04, -.199, p.z * 1.04)); c.add(Pa([tuple(p), tuple(p.lerp(q, .5) + Vector((p.x * .06, 0, 0))), tuple(q)], [w * .68, w * .56, w * .85], 4), .005); c.add(E((q.x * .98, -.2035, q.z), (.036, .0060, .032)), .006)
        else: c.add(E(tuple(pts[-1] + Vector((0, -w * .20, 0))), (w * .84, w * 1.22, w * .84)), .004)
    for x, z, a, b in ((-.030, .108, .034, .020), (.055, .098, .026, .018), (-.02, -.09, .05, .03), (.0, .02, .10, .08)): c.add(E((x, -.2035, z), (a, .0056, b)), .008)
    c.rough(.020, .0010, 3, 3); e.append((lump(c, 30000), WAX)); BR = K('bronze', 0xb87c38)
    e.append((lathe([(.001, -.2065), (.118, -.2065), (.130, -.2030), (.139, -.1950), (.1435, -.1870), (.1470, -.1862), (.1488, -.1890), (.1460, -.1975), (.1370, -.2075), (.1190, -.2140), (.001, -.2145)], 64, c=(0, 0, .010)), BR)); e.append((loop((0, -.1868, .010), .1462, .0034, (0, 1, 0), 96, 8), BR))
    e += [(ball((math.sin(a) * .1430, -.2010, .010 + math.cos(a) * .1430), .0038, sub=2), BR) for a in np.arange(36) / 36 * math.tau]                # a dish to carry them in
    e.append((curl([(.143, -.196, .014), (.166, -.200, .016), (.189, -.184, .017), (.188, -.160, .017), (.170, -.152, .016), (.156, -.166, .015), (.146, -.185, .014)], [.0062, .0066, .0062, .0058, .0062, .0060, .0050], 10, .8, 6), BR)); e += leaf((.150, -.166, .015), (.192, -.140, .017), .011, BR, 0, (-.4, 1, 0), .10, .0030, 14, 8, stalk=0)
    orbs = [(tuple(W(d * .124, -.030, .245)), .0066) for d in (-1, 1)]; sock = [Vector(o) for o, _ in orbs]
    def paint(p, c):
        k = kind_of(c)
        if k == 'wax': g = max(math.exp(-((p - Vector((x, y - .001, z))).length / (.026 * s)) ** 2) for x, y, z, s in spots); return mix(mix(c, (.40, .36, .50), clamp(noise.noise(p * 26) * .7 + (p.y + .02) * 1.6) * .6), LIT, g * .85)
        if k == 'bone': g = max(math.exp(-((p - q).length / .021) ** 2) for q in sock); return mix(mix(mix(c, (.42, .30, .16), clamp(noise.noise(p * 15) * 1.2) * .6), (.20, .14, .09), clamp((-.13 - p.y) * 10) * .7), LIT, g * .9)
        return c
    relic('candle', e, paint, extra={'glow': fires(spots) + [(ball(o, r, (1, 1.1, .8), 3), SOUL) for o, r in orbs]}, gpaint=fire_paint(spots, orbs), tex=1536, glow=1.5)

# ---------------- three spiked collars on one chain ----------------
SPOTS = [((-.113, -.100, .014), .16, -.06), ((0, .050, -.030), 0, .04), ((.113, -.100, .014), -.16, .08)]
GLYPH = [[(-.5, -1, -.5, 1), (-.5, 1, .6, .4), (.6, .4, -.5, 0)], [(-.7, -1, -.7, 1), (.7, -1, .7, 1), (-.7, .4, .7, -.4)], [(-.7, -1, 0, 1), (0, 1, .7, -1)], [(0, -1, 0, 1), (-.7, .3, 0, 1), (.7, .3, 0, 1)], [(-.6, 1, .6, 0), (.6, 0, -.6, -1)], [(-.6, -1, -.6, 1), (-.6, 1, .6, .2), (-.6, 0, .6, -.8)]]
def runes(R, r, col, h=.0098):
    out = []
    for i in range(12):
        a = (i + .5) / 12 * math.tau
        for x0, y0, x1, y1 in GLYPH[i % 6]: out.append((tube([(math.sin(a + (x0 + (x1 - x0) * t) * .085) * R, (y0 + (y1 - y0) * t) * h, math.cos(a + (x0 + (x1 - x0) * t) * .085) * R) for t in np.linspace(0, 1, 6)], [r] * 6, 6), col))
    return out
def dog_collar():
    LEA, EDGE, pw = K('leather', 0x6a2c1c), K('leather', 0x34150e), lambda v, k: math.copysign(abs(v) ** k, v)
    vs, fs = loft(lambda t, a: (lambda r, y: (math.sin(a) * r, y, math.cos(a) * r))(.0712 + .0060 * pw(math.cos(t * math.tau), .6), .0222 * pw(math.sin(t * math.tau), .75)), 40, 96); p = [((vs, fs[:-2]), LEA)]
    for y in (-.0208, .0208): p.append((loop((0, y, 0), .0722, .0046, (0, 1, 0), 72, 8), EDGE)); p += stitches([(math.sin(a) * .0776, y * .73, math.cos(a) * .0776) for a in np.linspace(0, math.tau, 73)], .0108, .0072, .0012, K('rope', 0xe0b878))
    base, spike = lathe([(.0001, -.003), (.0138, -.003), (.0142, .0012), (.0126, .0034), (.0098, .0046), (.0094, .0062), (.0001, .0062)], 14), lathe([(.0001, .004), (.0080, .004), (.0082, .0070), (.0070, .0120), (.0047, .0200), (.0024, .0268), (.0003, .0312)], 12)
    for i in range(1, 12): a = i / 12 * math.tau; d = Vector((math.sin(a), 0, math.cos(a))); p += [(aim(base, d * .0768, d), IRON), (aim(spike, d * .0768, d), STEEL)]
    p += runes(.0770, .0013, K('glaze', 0x120806)); p.append((aim(lathe([(.0001, -.003), (.0202, -.003), (.0208, .0014), (.0196, .0036), (.0172, .0050), (.0162, .0042), (.0001, .0036)], 24), (0, 0, .0772), (0, 0, 1)), AU))
    for k in range(6): a = (k + .5) / 6 * math.tau; d = Vector((math.cos(a), math.sin(a), 0)); p.append((curl([d * .0185 + Vector((0, 0, .0800)), d * .0168 + Vector((0, 0, .0870)), d * .0112 + Vector((0, 0, .0885))], [.0030, .0026, .0012], 7), AU))
    return p + [(g, Tint(mix(c, (.05, .16, .15), .80), 'gem')) for g, c in cut_gem(Vector((0, 0, .0802)), Vector((0, 0, 1)), Vector((0, 1, 0)), .0152, 1.0, (.10, .60, .52))]
def collar():
    rng = random.Random(17); e, extra = [], {}; vs, fs = loft(lambda t, a: (lambda r, y: (math.sin(a) * r, y, math.cos(a) * r))(.0656 + .0014 * math.cos(t * math.tau), .0140 * math.sin(t * math.tau)), 28, 144); inner = (vs, fs[:-2])
    for i, (c, ry, rz) in enumerate(SPOTS):
        e += turned(dog_collar(), .8, ry, rz, c); on = cut_gem(Vector((0, 0, .0808)), Vector((0, 0, 1)), Vector((0, 1, 0)), .0156, 1.0, (.22, 1.0, .84)) + runes(.0778, .0016, Tint((.45, 1, .88), 'glow')) + [(inner, SOUL)]; extra['lit%d' % (i + 1)] = turned(on, .8, ry, rz, c)
    e.append((loop((0, -.060, .060), .0190, .0062, (0, .15, 1), 44, 10), IRON)); up = Vector((0, .717, -.697))
    for a, b in (((0, -.012, .034), (0, -.047, .060)),): e += run([a, tuple((Vector(a) + Vector(b)) / 2 + Vector((0, 0, .004))), b], .0044, .0110)
    for d in (-1, 1): a, b = Vector((d * .0150, -.070, .062)), Vector((d * .0420, -.118, .042)); e += run([tuple(a.lerp(b, t) + Vector((0, 0, .010 * math.sin(math.pi * t)))) for t in (0, .5, 1)], .0044, .0110); e.append((loop((d * .0430, -.122, .038), .0088, .0032, (d, .5, .2), 20, 7), IRON))
    e.append((loop((0, -.010, .030), .0088, .0032, (0, .6, .8), 20, 7), IRON)); e += run([(0, -.078, .061), (.004, -.110, .068), (-.001, -.143, .077), (.007, -.175, .090), (.034, -.200, .100), (.066, -.206, .094), (.094, -.206, .078)], .0046, .0120)
    e.append(crag([(0, -.196, -.005, .068), (-.112, -.172, -.004, .046), (.112, -.172, -.004, .046), (0, -.030, -.052, .046), (0, -.110, -.045, .062), (-.062, -.192, .035, .046), (.062, -.192, .035, .046), (-.058, -.150, -.045, .048), (.058, -.150, -.045, .048), (0, -.202, .070, .044), (-.13, -.205, .03, .03), (.13, -.205, .03, .03)], STONE, 5, 15000, amp=.0130))
    e += [(blob((x, -.2085, z), r, i, .24, 1.9, 3, (1.15, .8, 1)), STONE) for i, (x, z, r) in enumerate(((-.115, .080, .010), (.150, .060, .009), (-.150, .055, .007), (.03, .122, .006), (-.03, .118, .008)))]
    e += femur((-.105, -.200, .072), (-.028, -.203, .108), .0092)                                              # something one of them was chewing on
    up_ = [(np.array(c), np.array([T(v)[:] for v in turned([(([V(0, 1, 0)], []), SOUL)], .8, ry, rz, (0, 0, 0))[0][0][0]])[0]) for c, ry, rz in SPOTS]
    def fire(P, N, C):                                                                          # soul fire running round the inside, white hot along the middle and gone at the rims
        on = np.abs(C - np.array(SOUL[:3])).max(1) < .02; d = np.stack([np.linalg.norm(P - c, axis=1) for c, _ in up_], 1).argmin(1); h = np.stack([(P - c) @ a for c, a in up_], 1)[np.arange(len(P)), d]
        lick = np.array([noise.noise(Vector((x * 46, y * 46, z * 46))) for x, y, z in P]) if on.any() else np.zeros(len(P)); k = np.clip(1.06 - (np.abs(h) / .0140) ** 1.5 + lick * .55, 0, 1.25)[:, None]
        q = np.array((.0, .10, .09)) + np.array((.02, .50, .44)) * k + np.array((.34, .42, .40)) * np.clip(k - .55, 0, 1) ** 1.2; return np.where(on[:, None], q, C)
    relic('collar', e, lambda p, c: mix(c, (.10, .035, .02), clamp(noise.noise(p * 30) * 1.0) * .6) if kind_of(c) == 'leather' else c, extra=extra, gpaint=fire, tex=1536, glow=1.6)
def femur(a, b, r, col=K('bone', 0xdccaa0)):
    """a long bone with knobbly ends"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.cross(Vector((0, 1, 0))).normalized(); c = Clay(tuple(np.minimum(a, b) - r * 3), tuple(np.maximum(a, b) + r * 3), r * .16); c.add(Pa([tuple(a), tuple(a.lerp(b, .18)), tuple(a.lerp(b, .5) + Vector((0, r * .25, 0))), tuple(a.lerp(b, .82)), tuple(b)], [r * .95, r * .66, r * .56, r * .68, r * .95], 5), r * .3)
    for p, k in ((a, 1.0), (b, 1.1)):
        for q in (-1, 1): c.add(E(tuple(p + s * q * r * .62), (r * .86 * k,) * 3), r * .35)
    c.rough(r * 1.6, r * .10, 4, 3); return [(lump(c, 1500), col)]

# ---------------- a dead hand paying the ferryman ----------------
def phalanx(a, b, r, last=False, col=K('bone', 0xd8c69c)):
    """a finger bone: two knobs at the far end, a cup at the near one"""
    a, b = Vector(a), Vector(b); d = (b - a); L_ = d.length; d = d.normalized(); s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .8 else Vector((1, 0, 0))).normalized(); up = s.cross(d)
    pro = ((-.035, .45), (.0, .90), (.07, 1.08), (.16, .92), (.32, .68), (.52, .60), (.70, .64), (.84, .84), (.93, .94), (1.0, .66)) if not last else ((-.035, .45), (.0, .88), (.08, 1.02), (.20, .80), (.42, .58), (.64, .50), (.80, .58), (.90, .56), (.97, .38), (1.02, .06))
    out = [(curl([a + d * L_ * t + up * r * .22 * math.sin(math.pi * clamp(t)) for t, _ in pro], [r * q for _, q in pro], 10, 1, 3), col)]
    if not last: out += [(ball(b - d * r * .30 + s * q * r * .50, r * .62, (1, 1, 1), 3), col) for q in (-1, 1)]
    return out
def charon():
    rng = random.Random(23); Y = .085; R = .094; Z = .0062; c = Clay((-.103, Y - .103, -.0155), (.103, Y + .103, .0225), .00108); at = lambda x, y, z: (x, y + Y, z)
    rim = lambda x, y: R * (1 + .010 * np.sin(3 * np.arctan2(y, x) + .6) + .006 * np.sin(7 * np.arctan2(y, x)))
    c.add(Clay.field((-.103, Y - .103, -.012), (.103, Y + .103, .012), lambda x, y, z: np.maximum(np.hypot(x, y - Y) - rim(x, y - Y), np.abs(z) - Z)), .002)
    for z in (-Z, Z): c.add(Clay.field((-.103, Y - .103, z - .006), (.103, Y + .103, z + .006), lambda x, y, zz, z=z: np.sqrt((np.hypot(x, y - Y) - rim(x, y - Y) + .0060) ** 2 + ((zz - z) * 1.25) ** 2) - .0044), .003)
    for a in np.arange(54) / 54 * math.tau: c.add(E(at(math.cos(a) * .0785, math.sin(a) * .0785, Z + .0004), (.0029, .0029, .0026)), .0010)
    hull = [(-.0600, .0180), (-.0500, -.0020), (-.0240, -.0135), (.0240, -.0135), (.0500, -.0020), (.0610, .0260)]; c.add(Pa([at(x, y, Z) for x, y in hull], [.0030, .0062, .0100, .0100, .0062, .0026], 7, (1, 1, .52)), .002); c.add(Pa([at(x * .985, y + .0072 - .10 * abs(y - .0135) * (y > 0), Z + .0030) for x, y in hull[:-1]] + [at(.0605, .0255, Z + .0028)], [.0020, .0024, .0026, .0026, .0024, .0020], 7, (1, 1, .8)), .0010)
    for k in (.0010, .0060): c.line([at(x * (.94 - k * 14), y - k + .001, Z + .0050) for x, y in hull[:-1]], .0014, -.0018, 6)
    for d in (1,): c.add(Pa([at(.0608, .0255, Z + .002), at(.0640, .0360, Z + .002), at(.0585, .0400, Z + .002), at(.0560, .0360, Z + .002)], [.0022, .0020, .0018, .0014], 6), .001)
    c.add(Pa([at(-.0010, .0160, Z), at(-.0020, .0000, Z), at(-.0030, -.0060, Z)], [.0225, .0270, .0285], 4, (1, 1, .30)), .003).add(E(at(-.0010, .0225, Z + .0006), (.0245, .0130, .0088)), .006).add(E(at(.0, .0430, Z + .0010), (.0182, .0212, .0106)), .005).add(Pa([at(-.0010, .0600, Z + .0020), at(-.0060, .0685, Z + .0010)], [.0080, .0020], 1), .005)       # the ferryman
    c.cut(E(at(.0, .0405, Z + .0125), (.0112, .0150, .0095)), .0018); c.line([at(math.sin(t) * .0138, .0408 + math.cos(t) * .0176, Z + .0080) for t in np.linspace(-2.6, 2.6, 13)], .0016, .0016, 3)
    c.add(E(at(0, .0418, Z + .0010), (.0078, .0092, .0052)), .002).add(E(at(0, .0318, Z + .0006), (.0050, .0062, .0046)), .002)
    for d in (-1, 1): c.cut(E(at(d * .0034, .0415, Z + .0062), (.0025, .0030, .0026)), .0008)
    c.cut(E(at(0, .0360, Z + .0058), (.0012, .0020, .0020)), .0006)
    for x0, x1, y1 in ((-.0190, -.0235, -.0040), (-.0125, -.0150, -.0080), (-.0045, -.0050, -.0080), (.0045, .0060, -.0080), (.0120, .0150, -.0070)): c.line([at(x0 * .8, .0220, Z + .0070), at(x0, .0090, Z + .0072), at(x1, y1, Z + .0060)], .0018, -.0028, 5)
    c.add(Pa([at(.0170, .0230, Z + .0040), at(.0260, .0130, Z + .0060), at(.0318, .0180, Z + .0050)], [.0076, .0062, .0040], 5), .003); c.add(Pa([at(.0220, .0640, Z + .0034), at(.0440, -.0330, Z + .0040)], [.0025, .0027], 1), .0010); c.add(E(at(.0458, -.0440, Z + .0016), (.0064, .0135, .0032), (0, 0, .20)), .0015)
    for q in range(4): c.add(Pa([at(.0290 + q * .0006, .0215 - q * .0032, Z + .0050), at(.0342 + q * .0006, .0212 - q * .0032, Z + .0066), at(.0362 + q * .0006, .0190 - q * .0032, Z + .0046)], [.0016, .0016, .0012], 4), .0006)
    for x, y, r in ((-.0420, .0480, .0100),): c.add(Clay.field(np.array(at(x, y, Z)) - .014, np.array(at(x, y, Z)) + .014, lambda X, Y_, Z_: np.maximum(np.maximum(np.hypot(X - x, Y_ - Y - y) - r, r * .92 - np.hypot(X - x - r * .55, Y_ - Y - y - r * .18)), np.abs(Z_ - Z) - .0024)), .0010)                    # moon and stars
    for x, y, r in ((-.0290, .0640, .0024), (-.0560, .0310, .0022), (.0430, .0530, .0024), (.0330, .0640, .0018)): c.add(E(at(x, y, Z), (r, r, r)), .0008)
    for row, (y, w) in enumerate(((-.0330, .0600), (-.0440, .0520), (-.0550, .0400), (-.0655, .0220))): c.add(Pa([at(-w + 2 * w * i / 16, y + .0026 * math.sin(i * 1.35 + row * 1.5), Z + .0004) for i in range(17)], [.0024 * max(.25, math.sin(math.pi * (.05 + .9 * i / 16)) ** .5) for i in range(17)], 3), .0010)
    for _ in range(9): a, r = rng.uniform(0, 6.28), rng.uniform(.02, .088); c.push(at(math.cos(a) * r, math.sin(a) * r, Z), (.009, .009, .008), -rng.uniform(.0004, .0011))
    c.rough(.012, .0004, 3, 3); e = [(lump(c, 42000), K('silver', 0xd4d8dc))]
    FING = [[(.018, -.082, -.034), (.047, .0, -.036), (.087, .056, -.040), (.1125, .108, -.018), (.085, .117, .0200)], [(.007, -.080, -.037), (.017, .012, -.041), (.025, .100, -.047), (.029, .190, -.021), (.025, .168, .0215)], [(-.006, -.081, -.036), (-.015, .010, -.041), (-.030, .094, -.047), (-.040, .183, -.020), (-.034, .1585, .0210)], [(-.018, -.084, -.033), (-.044, -.006, -.036), (-.082, .046, -.040), (-.1105, .092, -.018), (-.086, .1045, .0200)], [(.026, -.096, -.022), (.064, -.050, .010), (.067, -.004, .0315), (.041, .036, .0245)]]
    for f in FING:
        for i in range(len(f) - 1): e += phalanx(f[i], f[i + 1], (.0100, .0098, .0090, .0080)[i if len(f) == 5 else i], i == len(f) - 2)
    for i, (x, y, z, r) in enumerate(((-.0205, -.0920, -.031, .0092), (-.0070, -.0895, -.034, .0096), (.0070, -.0895, -.034, .0096), (.0205, -.0945, -.030, .0098), (-.0150, -.1060, -.029, .0098), (-.0010, -.1035, -.033, .0100), (.0130, -.1065, -.029, .0102))): e.append((blob((x, y, z), r, i, .20, 1.6, 3), K('bone', 0xd0bc90)))
    for a, b, r in (((-.0260, -.224, -.010), (-.0125, -.1150, -.029), .0122), ((.0270, -.224, -.010), (.0115, -.1155, -.028), .0150)): e += phalanx(a, b, r)
    c = Clay((-.150, -.222, -.110), (.150, -.150, .120), .0024); P_ = [(0, -.208, -.004, .078), (-.070, -.212, .010, .050), (.072, -.212, .006, .050), (.0, -.212, .050, .050), (.01, -.212, -.05, .050)]                       # it broke up through the ground
    for x, y, z, r in P_: c.add(E((x, y, z), (r * 1.15, r * .34, r)), .014)
    for a in (.3, 1.1, 1.9, 2.8, 3.7, 4.5, 5.4): c.add(Clay.slab((math.cos(a) * .052, -.182 + .004 * math.sin(a * 5), -.010 + math.sin(a) * .038), (.021, .0085, .017), .003, (math.sin(a) * .55, -a, -math.cos(a) * .55)), .003)
    c.rough(.030, .0060, 6, 5); c.cut(E((0, -.170, -.012), (.040, .022, .026)), .006); c.cut(Clay.slab((0, -.2665, 0), (.4, .05, .4), .002), .002); e.append((lump(c, 13000), K('dirt', 0x6a5642)))
    for i, (x, z, r) in enumerate(((-.105, .050, .010), (.108, .045, .011), (.060, .078, .008), (-.040, .082, .007), (.125, .01, .007), (-.13, .01, .008))): e.append((blob((x, -.2095, z), r, i + 3, .24, 1.9, 3, (1.15, .8, 1)), K('dirt', 0x5a4a3a)))
    ob = lathe([(.0001, -.0022), (.0150, -.0022), (.0162, .0), (.0150, .0022), (.0132, .0022), (.0124, .0013), (.0060, .0013), (.0050, .0020), (.0001, .0022)], 20)
    for x, z, tx, tz in ((-.066, .080, .18, .10), (-.050, .094, -.05, .22), (.036, .100, .12, -.16)): e.append((aim(ob, (x, -.2085 + abs(tz) * .010, z), (tz, 1, tx)), K('bronze', 0xc08a48)))                      # and his change
    lamp = at(.0595, .0330, Z + .0030); eyes = [(at(d * .0034, .0415, Z + .0050), .00185) for d in (-1, 1)] + [(lamp, .0036)]
    def paint(p, c):
        k = kind_of(c)
        if k == 'silver': low = clamp((Z + .0022 - p.z) / .0030) * (1 if p.z > 0 and p.y > -.02 else .3); return mix(mix(mix(c, (.20, .22, .25), low * .72), (.16, .48, .40), clamp(noise.noise(p * 19 + Vector((8, 2, 5))) * 2.4 - .62) * .5), LIT, .7 * math.exp(-((p - Vector(at(0, .0415, Z + .005))).length / .0070) ** 2) + .8 * math.exp(-((p - Vector(lamp)).length / .010) ** 2))
        if k == 'bone': return mix(mix(c, (.42, .30, .16), clamp(noise.noise(p * 24) * 1.1) * .55), (.24, .17, .10), clamp((-.12 - p.y) * 9) * .75)
        return c
    relic('charon', e, paint, extra={'glow': [(ball(q, r, sub=2), SOUL) for q, r in eyes]}, gpaint=lambda P, N, C: np.array((.10, .85, .70)) * (1 - np.abs(N[:, 2:]) ** 1.5) + np.array((.90, 1, .96)) * np.abs(N[:, 2:]) ** 1.5, tex=1536, glow=1.6)

# ---------------- his crown, off his head ----------------
def scrown():
    rng = random.Random(4); K_ = .70; tilt = lambda ps: turned([(([V(T(v).x, T(v).y - .216, (T(v).z + .030) * .74) for v in vs], fs), c) for (vs, fs), c in ps], .15, .14, -.05, (0, -.082, .004), K_); parts, gems = crown_parts(); e = tilt(parts); VEL, AUC = K('velvet', 0x8a1c58), K('gold', 0xe8b23c)
    def pillow(t, a):
        sq = (abs(math.cos(a)) ** 3.6 + abs(math.sin(a)) ** 3.6) ** (-1 / 3.6); h = math.cos(t * math.pi); r = max(.004, math.sin(t * math.pi) ** .60); cor = abs(math.sin(2 * a)) ** 6; ring = r * sq
        y = h * .056 * (1 - .50 * cor * r) - .162 + (.0052 * math.sin(a * 22 + math.sin(a * 5) * 1.5) + .0060 * math.sin(a * 9 + 1)) * r ** 3 * (1 - r) ** .6 * 1.6
        if h > 0: y -= .024 * math.exp(-((r - .92) / .30) ** 2) * .55 + .012 * math.exp(-(r / .55) ** 4)                      # pressed down by the weight
        return Vector((math.sin(a) * ring * .206, max(-.2155, y), math.cos(a) * ring * .150))
    e.append((loft(pillow, 72, 160), VEL)); seam = [pillow(.5, a) for a in np.linspace(0, math.tau, 161)]; e += cord(seam, .0062, AUC, 2, 1, 6); e += stitches([pillow(.360, a) + Vector((0, .0008, 0)) for a in np.linspace(0, math.tau, 121)], .0108, .0072, .0014, AUC)
    for a0 in (.94, -.94, math.pi - .94, math.pi + .94):
        p = max((pillow(.5, a0 + j * .02) for j in range(-14, 15)), key=lambda q: abs(q.x) + abs(q.z)); o = Vector((p.x, 0, p.z)).normalized(); s = Vector((o.z, 0, -o.x)); q = p + o * .012; e += [(ball(q, .0112, (1, 1, 1), 4), AUC), (loop(q + o * .0095 - Vector((0, .003, 0)), .0070, .0030, tuple(o - Vector((0, .4, 0))), 24, 7), AUC)]
        for j in range(26):
            b = j / 26 * math.tau * 3; f = math.sqrt((j + .5) / 26); n = q + o * .010 + s * math.cos(b) * .0066 * f + Vector((0, math.sin(b) * .0066 * f - .004, 0)); w = n + o * .012 + s * math.cos(b) * .008 * f + Vector((0, -.018, 0)); w.y = max(-.2120, w.y); z = w + o * rng.uniform(.018, .026) + s * math.cos(b) * .010 * f; z.y = -.2125 + rng.uniform(0, .003); e.append((curl([n, w, z], [.0017, .0021, .0014], 6, 1, 4), Tint(mul(AUC, rng.uniform(.75, 1.15)), 'gold')))
    relic('scrown', e, lambda p, c: mix(c, (.22, .02, .14), clamp(noise.noise(p * 11) * .9) * .7) if kind_of(c) == 'velvet' else c, extra={'glow': tilt(gems)}, tex=1536, glow=1.2)

# ---------------- four souls in an iron lantern ----------------
def wrought(pts, r, turns, col, steps=10):
    """a square iron bar with a twist in its middle"""
    p, _ = spline(pts, [0] * len(pts), steps); P = [Vector(q) for q in p]; n, m = 16, len(P); vs, prev = [], None
    for i, q in enumerate(P):
        d = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); a = (prev - d * prev.dot(d)).normalized() if prev else d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); prev = a; b = d.cross(a); t = i / (m - 1); tw = turns * math.tau * smooth(.25, .75, np.array(t)).item()
        for k in range(n): h = k / n * math.tau; f = r * min(1.30, 1 / max(abs(math.cos(h)), abs(math.sin(h)))); vs.append(V(*(q + a * math.cos(h + tw) * f + b * math.sin(h + tw) * f)))
    return (vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]), col
def lantern():
    rng = random.Random(29); FE = K('blackiron', 0x747a86); at = lambda a, r, y: Vector((math.sin(a) * r, y, math.cos(a) * r)); A6 = [(k + .5) / 6 * math.tau for k in range(6)]
    e = [(lathe([(.001, -.1970), (.106, -.1970), (.1120, -.1935), (.1130, -.1880), (.1085, -.1835), (.0990, -.1795), (.0945, -.1725), (.0960, -.1665), (.1010, -.1640), (.1005, -.1580), (.0950, -.1555), (.0880, -.1560), (.0860, -.1590), (.001, -.1590)], 60), FE)]
    e.append(vessel([(.001, .0480), (.090, .0480), (.0985, .0520), (.1160, .0545), (.1210, .0600), (.1190, .0665), (.1080, .0730), (.0920, .0850), (.0770, .1000), (.0620, .1140), (.0480, .1250), (.0390, .1360), (.0395, .1430), (.0455, .1470), (.0445, .1540), (.0320, .1600), (.0220, .1670), (.0120, .1720), (.001, .1735)], FE, 90, 144, lambda r, y, a: (r * (1 + (.030 * abs(math.cos(a * 3)) ** 3 - .012) * (1 if .058 < y < .13 and r > .05 else 0)), y)))
    for y, r, t in ((-.1605, .1010, .0036), (-.1905, .1135, .0034), (.0600, .1212, .0040), (.1470, .0455, .0034)): e.append((loop((0, y, 0), r, t, (0, 1, 0), 84, 8), OAU if y > .1 or y < -.18 else FE))
    for a in A6:
        e.append(wrought([at(a, .0905, -.160), at(a, .1040, -.118), at(a, .1080, -.055), at(a, .1030, .004), at(a, .0915, .050)], .0050, 2.5, FE)); e.append((ball(at(a, .1115, -.055), .0092, (1, 1, 1), 3), OAU)); e.append((loop(at(a, .1085, -.055), .0092, .0026, tuple(at(a, 1, 0)), 24, 7), OAU))
        for y in (-.150, .040): e.append((loop(at(a, .0945 if y < 0 else .0940, y), .0074, .0030, tuple(at(a, .25, 1)), 20, 7), OAU))
        e.append((curl([at(a, .106, .0640), at(a, .130, .0680), at(a, .1440, .0820), at(a, .1470, .1060)], [.0086, .0074, .0052, .0006], 10), FE)); e.append((curl([at(a, .1195, .0640), at(a, .1000, .0815), at(a, .0790, .1015), at(a, .0560, .1215), at(a, .0400, .1370)], [.0050, .0048, .0044, .0040, .0036], 8), FE)); b = a + math.tau / 6
        e.append((curl([at(a, .1015, .012), at(a + .16, .1000, .030), at(a + math.tau / 12, .0980, .0485), at(b - .16, .1000, .030), at(b, .1015, .012)], [.0034, .0032, .0034, .0032, .0034], 7, 1, 6), FE)); e.append((curl([at(a, .1010, -.124), at(a + .17, .0990, -.142), at(a + math.tau / 12, .0965, -.158), at(b - .17, .0990, -.142), at(b, .1010, -.124)], [.0034, .0032, .0034, .0032, .0034], 7, 1, 6), FE))
    e.append((loop((0, -.055, 0), .1078, .0040, (0, 1, 0), 84, 8), FE)); e += [(blob(at(a, .088, -.2050), .0125, i, .10, 1.4, 3, (1, .92, 1)), FE) for i, a in enumerate((.785, 2.356, 3.927, 5.498))]
    e += turned(skull(4200, False, 0, 0xe2d2a8), -.10, 0, 0, (0, .098, .098), .066)
    for a in (math.tau / 3, -math.tau / 3): e += turned(skull(1800, False, 0, 0xe2d2a8), -.10, a, 0, tuple(at(a, .098, .098)), .060)
    e += [(loop((0, .2080, 0), .0310, .0060, (0, 0, 1), 52, 10), FE), (loop((0, .1740, 0), .0105, .0042, (1, 0, 0), 26, 8), FE), (ball((0, .2390, 0), .0082, sub=3), OAU)]
    heads = [Vector(q) for q in ((-.043, -.026, .038), (.045, .008, .032), (-.020, .012, -.040), (.034, -.080, .044))]; look = [Vector(q).normalized() for q in ((-.30, .05, 1), (.34, -.05, 1), (-.2, .2, 1), (.15, .25, 1))]; c = Clay((-.082, -.166, -.080), (.082, .046, .078), .00165); eyes = []
    for i, (h, f) in enumerate(zip(heads, look)):
        s = Vector((0, 1, 0)).cross(f).normalized(); u = f.cross(s); a1 = math.atan2(h.x, h.z); r1 = math.hypot(h.x, h.z); turn = (2.6, -2.9, 3.2, -2.4)[i]; path_, rad = [], []
        for t in np.linspace(0, 1, 11): g_ = r1 * (1 - .15 * t) if t < .6 else r1 * .91 * (1 - (t - .6) / .4 * .75); path_.append((math.sin(a1 - turn * t * 1.35) * g_, h.y - .012 - (h.y + .142) * t ** 1.05, math.cos(a1 - turn * t * 1.35) * g_)); rad.append(.0128 * (1 - t) ** 1.25 + .0016)
        c.add(Pa(path_, rad, 4), .004); c.add(E(tuple(h + u * .005), (.0205, .0220, .0205)), .006).add(E(tuple(h - u * .0105 + f * .004), (.0140, .0150, .0140)), .007)
        for k in (0, 1): t0 = Vector(path_[2 + k * 2]); w = Vector((math.sin(i * 2 + k * 2.6), .35, math.cos(i * 2 + k * 2.6))) * .016; c.add(Pa([tuple(t0), tuple(t0 + w * .7 - Vector((0, .006, 0))), tuple(t0 + w * 1.3 - Vector((0, .020, 0)))], [.0070, .0042, .0010], 5), .004)
        for d in (-1, 1): q = h + s * d * .0082 + u * .0062 + f * .0185; c.cut(E(tuple(q), (.0056, .0074, .0070)), .0014); eyes.append((q - f * .003, .0072))
        q = h - u * .0135 + f * .0175; c.cut(E(tuple(q), (.0050, .0080, .0080)), .0014); eyes.append((q - f * .003, .0078)); c.push(tuple(h + u * .001 + f * .019), (.003, .005, .004), .0014)
    souls = [(lump(c, 15000), SOUL), (ball((0, -.1585, 0), .0800, (1, .070, 1), 4), Tint((.03, .42, .38), 'glow'))] + [(ball((math.sin(q) * r, y, math.cos(q) * r), k, sub=2), Tint((.75, 1, .94), 'glow')) for q, r, y, k in [(rng.uniform(0, 6.28), rng.uniform(.01, .080), rng.uniform(-.14, .035), rng.uniform(.0012, .0027)) for _ in range(22)]]
    for k in range(6): a = k / 6 * math.tau; souls.append((curl([at(a, .0985, .0800), at(a, .0915, .0865), at(a, .0830, .0950), at(a, .0750, .1030)], [.0010, .0062, .0058, .0006], 9, .7, 5), Tint((.40, 1, .86), 'glow')))
    ey, er = np.array([tuple(q) for q, _ in eyes]), np.array([r for _, r in eyes])
    def ghost(P, N, C):
        v = N @ np.array((0, .15, .989)); rim_ = np.clip(1 - np.abs(v), 0, 1) ** 1.4; up = np.clip((P[:, 1] + .15) * 6.5, 0, 1); base = np.array((.02, .34, .34)) * (1 - up[:, None]) + np.array((.08, .74, .62)) * up[:, None]; k = np.clip(rim_ * 1.15 + .22 * up * np.clip(N[:, 1], 0, 1), 0, 1)[:, None]; out = base * (1 - k) + np.array((.86, 1, .96)) * k; soul = np.linalg.norm(C[:, :3] - np.array(SOUL[:3]), axis=1) < .02
        dark = np.max(np.clip(1.25 - np.linalg.norm(P[:, None] - ey[None], axis=2) / er[None], 0, 1), 1); out = out * (1 - np.clip(dark * 2.4, 0, 1)[:, None] * .93); return np.where(soul[:, None], out, C[:, :3])
    def paint(p, c):
        if kind_of(c) == 'glow': return c
        if kind_of(c) == 'bone': return mix(c, (.40, .30, .17), clamp(noise.noise(p * 30) * 1.2) * .5)
        r = math.hypot(p.x, p.z); inside = clamp((float(np.interp(p.y, (-.16, -.118, -.055, .004, .05), (.0905, .1040, .1080, .1030, .0915))) - .001 - r) / .004) if -.1595 < p.y < .049 else 0; return mix(c, (.12, .62, .54), inside * .55)
    relic('lantern', e, paint, extra={'glow': souls}, gpaint=ghost, tex=2048, glow=1.35)

def build(part): {'candle': candle, 'collar': collar, 'charon': charon, 'scrown': scrown, 'lantern': lantern}[part]()
