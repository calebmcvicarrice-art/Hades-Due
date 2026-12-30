# The shop: marble pillars that carry the offerings, and the tip jar full of teeth.
import kit
from kit import *
from shapes import *
from bones import *
from room import slab_at, amphora, pottery, pot_mask
from machine import keys, scroll, leafy, GOLD, OLD, BRZ, IRONC

def pillar():
    ma, mb, dk, p = K('marble', 0xd6cab6), K('marble', 0xb0a48e), K('blackmarble', 0x1d1a20), []
    p += [(slab_at((0, .045, 0), (.66, .09, .66), seed=3, n=13, rnd=.010, rough=.004, chips=7, deep=.045), mb), (slab_at((0, .118, 0), (.565, .058, .565), seed=4, n=11, rnd=.008, rough=.003, chips=4, deep=.02), ma)]
    p.append((lathe([(.20, .146), (.256, .147), (.271, .156), (.278, .172), (.271, .188), (.257, .196), (.249, .198), (.249, .205), (.237, .213), (.231, .226), (.237, .240), (.246, .244), (.246, .250), (.253, .255), (.257, .265), (.252, .275), (.238, .281), (.226, .284), (.220, .292), (.20, .294)], 64), ma))
    def shaft(t, a):                                                                            # twenty flutes with flat ridges between them, knocked about by time
        y = .992 - t * .706; r = .208 - .029 * (1 - t) ** 1.5; e = min(1, min(t, 1 - t) / .045); u = (a / math.tau * 20) % 1 - .5; d = .0195 * math.sqrt(max(0, 1 - (u / .41) ** 2)) * math.sqrt(max(0, 1 - (1 - e) ** 2)); q = Vector((math.sin(a) * .2, y, math.cos(a) * .2)); chip = max(0, noise.noise(q * 17 + Vector((3, 1, 7))) - .40) * .05 * (1 if abs(u) > .33 else .3) + max(0, noise.noise(q * 5.5) - .46) * .09
        r -= d + chip; return (math.sin(a) * r, y, math.cos(a) * r)
    p.append((loft(shaft, 46, 200), ma)); p.append((lathe([(.17, .982), (.186, .984), (.191, .991), (.186, .999), (.180, 1.001), (.181, 1.012), (.192, 1.018), (.214, 1.034), (.228, 1.056), (.230, 1.074), (.17, 1.076)], 64), ma))
    for k in range(20): a = (k + .5) / 20 * math.tau; p.append((ball((math.sin(a) * .216, 1.043, math.cos(a) * .216), .021, (.75, 1.15, .75), 2), GOLD if k % 2 else ma))
    for z in (-1, 1):                                                                           # scrolls at the four corners, joined by a cushion
        for x in (-1, 1): p += scroll((x * .218, 1.070, z * .232), .066, 2.1, .0135, GOLD, d=x, a0=math.pi / 2); p.append((facing([(.001, .012), (.050, .012), (.064, .006), (.070, -.006), (.066, -.02), (.001, -.02)], 24) if z > 0 else turned([(facing([(.001, .012), (.050, .012), (.064, .006), (.070, -.006), (.066, -.02), (.001, -.02)], 24), ma)], 0, math.pi)[0][0], ma)); g = p.pop(); p += turned([g], 0, 0, 0, (x * .218, 1.070, z * .218))
        p.append((box((0, 1.100, z * .205), (.44, .046, .040)), ma))
    for x in (-1, 1): p.append((curl([(x * .218, 1.070, -.205), (x * .212, 1.070, -.10), (x * .206, 1.070, 0), (x * .212, 1.070, .10), (x * .218, 1.070, .205)], [.062, .050, .042, .050, .062], 16), ma)); p.append((tube([(x * .206 + math.cos(t) * .046, 1.070 + math.sin(t) * .046, 0) for t in np.linspace(0, math.tau, 25)], [.009] * 25, 6), GOLD))
    p.append((box((0, 1.096, 0), (.40, .056, .40)), ma)); p += [(slab_at((0, 1.133, 0), (.575, .026, .575), seed=8, n=9, rnd=.006, rough=.001, chips=2, deep=.01), ma), (slab_at((0, 1.176, 0), (.615, .064, .615), seed=9, n=11, rnd=.007, rough=.0015, chips=4, deep=.016), dk), (slab_at((0, 1.214, 0), (.575, .014, .575), seed=10, n=9, rnd=.005, rough=.0, chips=0), ma)]
    for k in range(4): p += turned(keys(-.288, .288, 1.153, .046, .3035, .0075, 9, GOLD), 0, k * math.pi / 2)
    # a bronze shield strapped to the front carries the god's sign
    p += [((lathe([(.193, .628), (.209, .629), (.211, .634), (.211, .666), (.209, .671), (.193, .672)], 64)), OLD), (facing([(.001, .222), (.082, .220), (.098, .215), (.103, .224), (.112, .231), (.122, .227), (.127, .214), (.126, .15), (.001, .15)], 48), BRZ)]; g = p.pop(); p += turned([g], 0, 0, 0, (0, .650, 0))
    p += [(ball((math.sin(k / 16 * math.tau) * .112, .650 + math.cos(k / 16 * math.tau) * .112, .230), .0075, sub=2), GOLD) for k in range(16)]; p += [(ball((math.sin(a) * .212, .650, math.cos(a) * .212), .012, sub=2), GOLD) for a in (.95, 1.35, -.95, -1.35, 2.2, -2.2, math.pi)]
    make('pillar', p, lambda q, c: mix(c, (.30, .34, .22), clamp((.30 - q.y) * 2.2 + noise.noise(q * 9) * .35, 0, .55)) if kind_of(c) == 'marble' else c, tex=2048, fs=1.0)

# ---------------- the jar ----------------
def altar():
    st, ma, p = K('stone', 0x8c8072), K('marble', 0xc6b9a4), []; p += [(slab_at((0, .045, 0), (.56, .09, .56), seed=21, n=12, rnd=.010, chips=7, deep=.04), st), (slab_at((0, .113, 0), (.485, .050, .485), seed=22, n=10, rnd=.008, chips=4, deep=.02), ma)]
    p.append((lathe([(.15, .136), (.224, .138), (.232, .150), (.226, .164), (.210, .170), (.203, .182), (.197, .22), (.194, .40), (.197, .60), (.203, .628), (.214, .636), (.232, .650), (.240, .668), (.236, .678), (.15, .680)], 64), ma)); p.append((slab_at((0, .716, 0), (.56, .078, .56), seed=23, n=12, rnd=.009, chips=6, deep=.03), st)); on = lambda a, y, r=.198: Vector((math.sin(a) * r, y, math.cos(a) * r)); rng = random.Random(8)
    for k in range(4):
        a0 = k * math.pi / 2; p += turned(skull(2600), .10, a0, 0, tuple(on(a0, .535, .222)), .118)                                                    # skulls, with laurel hung between them
        path = [(a0 + .20 + t * (math.pi / 2 - .40), .575 - .150 * math.sin(math.pi * t) ** .8) for t in np.linspace(0, 1, 27)]; p.append((tube([on(a, y, .206) for a, y in path], [.0085 + .008 * math.sin(math.pi * i / 26) for i in range(27)], 6), K('wood', 0x4c3a20)))
        for i, (a, y) in enumerate(path[1:-1]):
            t = (i + 1) / 26; b = path[i + 2]; d = on(b[0], b[1], .206) - on(a, y, .206); d = d.normalized() * (1 if t < .5 else -1); n = on(a, 0, 1); s = n.cross(d); w = .7 + .5 * math.sin(math.pi * t)
            for q in (-1, 0, 1): e = (d * .75 + s * q * .75 + n * (.34 if q == 0 else .16)).normalized(); r0 = on(a, y, .212); p += leaf(r0, r0 + e * .062 * w * rng.uniform(.85, 1.1), .0145 * w, K('leaf', rng.choice((0x5f7a34, 0x6d8a3c, 0x546c2c, 0x7f8f44))), 0, tuple(n), thick=.002, nu=7, nv=4, stalk=0)
            if i % 6 == 3: p.append((ball(tuple(on(a, y - .012, .226)), .0095, sub=2), K('fruit', 0x8c1f1a)))
        for s in (-1, 1): p.append((ball(tuple(on(a0 + s * .20, .575, .206)), .017, sub=2), GOLD)); p += [(curl([on(a0 + s * .20, .572, .208), on(a0 + s * (.17 + o), .52, .216), on(a0 + s * (.21 + o * 2), .47, .209), on(a0 + s * (.17 + o * 3), .405 - o, .216)], [.009, .017, .015, .021], 9, .16, 6), K('velvet', 0x8a1c18)) for o in (0, .035)]
    for a, r, y in ((.5, .235, .757), (2.0, .24, .757), (4.1, .235, .757), (5.3, .245, .757), (.75, .25, .09), (5.6, .262, .09)): p += turned(tooth(int(a * 3) % 3), 1.45, a * 5, a * 2, (math.sin(a) * r, y + .012, math.cos(a) * r), .046)
    make('jar_stand', p, tex=2048, fs=1.0)

def jar():
    pottery('jarpot', pot_mask('amphora'), ruin=.30); make('jar', amphora(1.0, (0, .752, 0), K('jarpot', 0xb8602c)) + [(tube([(math.cos(k / 48 * math.tau) * .155, 1.424, math.sin(k / 48 * math.tau) * .155) for k in range(49)], [.0075] * 49, 8), GOLD), (tube([(math.cos(k / 48 * math.tau) * .101, 1.308, math.sin(k / 48 * math.tau) * .101) for k in range(49)], [.0065] * 49, 8), GOLD)], tex=1024, fs=1.0)
    ink, p = K('glaze', 0x1c1512), [(lathe([(.10, 1.436), (.150, 1.437), (.160, 1.443), (.160, 1.455), (.148, 1.465), (.120, 1.474), (.085, 1.486), (.050, 1.500), (.030, 1.506), (.028, 1.512), (.001, 1.514)], 48), K('glaze', 0x1c1512))]
    p += [(tube([(math.cos(k / 48 * math.tau) * r, y, math.sin(k / 48 * math.tau) * r) for k in range(49)], [.0055] * 49, 8), GOLD) for r, y in ((.160, 1.449), (.086, 1.488), (.031, 1.510))]; p += turned(skull(3000), -.12, 0, 0, (0, 1.566, .010), .105); make('jar_lid', p, tex=1024, fs=1.0)
    rng, p = random.Random(12), []
    for i in range(64):
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.random()) * .064; h = 1.378 + (1 - (r / .066) ** 2) * .052 * rng.uniform(.5, 1); p += turned(tooth(rng.choice((0, 0, 1, 2)), gold=rng.random() < .10), rng.uniform(-1.4, 1.4), rng.uniform(0, 6.28), rng.uniform(-1.4, 1.4), (math.cos(a) * r, h, math.sin(a) * r), rng.uniform(.040, .050))
    make('jar_teeth', p, tex=1024, fs=1.0)

def build(part): {'pillar': pillar, 'altar': altar, 'jar': jar}[part]()
