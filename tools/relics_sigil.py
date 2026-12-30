# The sigil relics, the ones that put marks on the reel symbols: the nymph's ear, the siren's lyre, gold dust, the golden fleece,
# the rotten jaw, the pliers, the tinder box, Hephaestus' forge.
# game.js adds what moves: ripples at the ear (EAR), glints on the dust, sparks and smoke over the tinder, heat over the blade.
import kit
from kit import *
from kit import _metal, _rock
from shapes import *
from symbols import lump, hoopish
from bones import tooth
from relics_hades import aim, ramp3
from relics_cursed import stood, slim, st
from relics_ares import rag

E, Pa = Clay.ell, Clay.path
AU, OLD, BRZ, FE, ST = K('gold', 0xecae38), K('oldgold', 0xc0903a), K('bronze', 0xb87a3a), K('blackiron', 0x6c727c), K('steel', 0xaab2bc)

# ---------------- a votive ear, broken off a statue of a nymph ----------------
def nymph():
    k, oy = .345, .012; zf = lambda x: .032 + .135 * x; q = lambda x, y, dz=0.0: (x * k - .022, y * k + oy, zf(x) + dz); rng = random.Random(3)
    c = Clay((-.175, -.205, -.100), (.185, .255, .105), .0022)
    c.add(E((.004, .022, -.046), (.150, .205, .050)), .02).add(E((-.080, -.010, -.028), (.070, .150, .044)), .04).add(E((.050, .090, -.034), (.090, .110, .044)), .04)           # the piece of head it is on
    jag = lambda x, y, z: (.158 + .010 * np.sin(np.arctan2(y - .02, x) * 3 + .6) + .007 * np.sin(np.arctan2(y - .02, x) * 7 + 2) + .004 * np.sin(np.arctan2(y - .02, x) * 17) + z * .25 - np.sqrt((x * 1.08) ** 2 + ((y - .02) * .80) ** 2)) * .8
    c.cut(Clay.field((-.2, -.24, -.15), (.2, .27, .16), jag), .004)
    c.add(E(q(.07, .05, -.020), (.235 * k, .385 * k, .020), (0, -.29, 0)), .018)                                                                                                    # the shell of the ear
    for d, r in ((-.030, .020), (-.018, .016)): c.add(Pa([q(.10, .33, d), q(.20, .18, d), q(.21, .0, d), q(.13, -.16, d)], [r] * 4), .02)                                            # it stands off the head
    hel = [(-.005, .035, -.014), (-.085, .070, .004), (-.150, .165, .014), (-.158, .300, .019), (-.080, .430, .021), (.055, .487, .022), (.195, .447, .023), (.290, .330, .023), (.318, .165, .021), (.292, -.010, .017), (.232, -.160, .011), (.150, -.285, .005), (.085, -.365, .000)]
    c.add(Pa([q(*p) for p in hel], [.0070, .0098, .0118, .0128, .0132, .0136, .0136, .0132, .0124, .0110, .0100, .0098, .0090], 7), .006)
    c.add(E(q(.030, -.375, .000), (.118 * k, .128 * k, .0155), (0, -.29, .15)), .012)                                                                                                # the lobe
    c.cut(E(q(.035, -.030, .010), (.108 * k, .150 * k, .036), (0, -.29, -.10)), .010); c.cut(E(q(.020, .115, .006), (.090 * k, .055 * k, .024), (0, -.29, .35)), .010)
    anti = [(.050, -.225, .001), (.135, -.140, .006), (.182, -.010, .009), (.170, .125, .008), (.112, .235, .004), (.055, .335, -.002)]; c.add(Pa([q(*p) for p in anti], [.0078, .0092, .0098, .0098, .0088, .0058], 7), .009); c.add(Pa([q(.140, .180, .005), q(.050, .222, .002), (q(-.060, .225, -.004))], [.0086, .0074, .0052], 6), .009)
    c.cut(E(q(-.012, .295, .009), (.056 * k, .050 * k, .015), (0, -.29, -.35)), .008)                                                                                                # the hollow between its two legs
    c.line([q(.245, -.120, .001), q(.255, .040, .002), q(.248, .190, .003), q(.195, .325, .003), q(.095, .405, .003), q(-.020, .400, .000)], .0080, -.0135, 7)
    c.add(E(q(-.112, -.050, .010), (.043 * k, .070 * k, .0150), (0, .45, .20)), .008).add(E(q(.028, -.222, .008), (.052 * k, .034 * k, .0120), (0, -.29, .35)), .008); c.cut(E(q(-.040, -.160, .012), (.024 * k, .040 * k, .020), (0, 0, .5)), .008)
    c.cut(Pa([q(-.030, -.045, .000), q(-.070, -.040, -.030), q(-.100, -.030, -.070)], [.0125, .0105, .0085]), .006)
    # hair: carved locks combed over the top and round behind it
    for i in range(5):
        u = i / 4; o_ = lambda t: .0034 * math.sin(t * 9 + i * 1.9); w = [(-.140 + .004 * u, .046 + .070 * u, -.004), (-.110 + .008 * u, .126 + .050 * u, .006), (-.052, .184 + .040 * u, .009 - .006 * u), (.026, .197 + .046 * u, .009 - .012 * u), (.090 + .022 * u, .164 + .042 * u, .010 - .018 * u), (.121 + .036 * u, .092 + .022 * u, .008 - .022 * u), (.125 + .040 * u, .012, .000 - .024 * u), (.106 + .044 * u, -.062 - .012 * u, -.010 - .020 * u), (.074 + .050 * u, -.128 - .010 * u, -.020 - .016 * u)]
        w = [(x + o_(j) * .7, y + o_(j), z + .5 * o_(j + 2)) for j, (x, y, z) in enumerate(w)]; c.add(Pa(w, [.0080, .0112, .0120, .0124, .0122, .0116, .0108, .0092, .0050], 6), .0012)
        for o in (-.0040, .0032): c.line([(x + o * 1.1 * (1 if x > 0 else -1), y + o * .9, z + .0110) for x, y, z in w], .0014, -.0050, 5)
    side = [(-.112, .108), (-.126, .066), (-.112, .026), (-.128, -.014), (-.116, -.052), (-.128, -.080), (-.142, -.072), (-.138, -.058)]; c.add(Pa([c.snap((x, y, 0), (0, 0, 1), .09, .0020) for x, y in side], [.0090, .0096, .0092, .0088, .0080, .0070, .0056, .0034], 6), .003)                      # one that got away
    for o in (-.0030, .0030): c.line([c.snap((x + o, y, 0), (0, 0, 1), .09, .0) for x, y in side[:6]], .0014, -.0026, 5)
    c.cut(Clay.slab((0, .02, -.128), (.3, .3, .040), .004), .004); c.rough(.045, .0009, 4, 3); c.rough(.012, .0003, 7, 2); MAR = K('marble', 0xe8e4da); e = [(lump(c, 60000), MAR)]
    # an earring that was gold, and a drop the colour of deep water
    at = Vector(c.snap(q(.020, -.420, 0), (0, 0, 1), .06)); e += [(loop(at + Vector((.000, -.0125, -.0060)), .0175, .0021, (1, 0, .10), 48, 10), AU), (ball(at + Vector((0, -.0330, -.0060)), .0044, (1, 1, 1), 3), AU), (lathe([(.0001, -.034), (.0070, -.0310), (.0108, -.0240), (.0100, -.0160), (.0052, -.0070), (.0016, 0), (.0001, .001)], 22, c=tuple(at + Vector((0, -.0365, -.0060)))), K('gem', 0x1c62c8)), (lathe([(.0001, .002), (.0042, .0010), (.0056, -.0040), (.0050, -.0058), (.0001, -.0060)], 18, c=tuple(at + Vector((0, -.0365, -.0060)))), AU)]
    # a museum foot
    e += [(curl([(0, -.300, -.044), (0, -.215, -.044), (0, -.110, -.046)], [.0085, .0085, .0085], 12), BRZ), (lathe([(.0001, -.2705), (.0240, -.2700), (.0250, -.2650), (.0190, -.2600), (.0130, -.2560), (.0100, -.2440), (.0098, -.2350), (.0001, -.2340)], 26, c=(0, 0, -.044)), BRZ)]
    p = Clay((-.125, -.330, -.125), (.125, -.255, .045), .0026); p.add(Clay.slab((0, -.2985, -.040), (.112, .0150, .070), .0040), .001).add(Clay.slab((0, -.2775, -.040), (.098, .0085, .058), .0050), .002); p.rough(.05, .0007, 2); e.append((lump(p, 5000), K('marble', 0x34343c)))
    e.append((box((0, -.2985, .0302), (.074, .0145, .0024)), OLD)); print('SAY ear canal at', [round(v * .83, 3) for v in q(-.06, -.045, .008)], flush=True)
    stood('nymph', turned(e, 0, .16, 0, (0, 0, 0), .83), None, mid=(-.003, -.025), tex=2048, fs=2.0)

# ---------------- the siren's lyre, and the last ship that heard it ----------------
def hull(L_=.150, B=.036, H=.040):
    """the front half of a small ship, torn off behind the mast. The keel runs along x, bow at -x"""
    jag = lambda v: .84 + .10 * math.sin(v * 21) + .06 * math.sin(v * 47 + 1); bw = lambda u: B * math.sin(min(1, u * 1.25 + .02) * math.pi / 2) ** .75; top_ = lambda u: .010 + .026 * (1 - u) ** 2.4; low = lambda u: -H * min(1, (u * 2.6 + .05)) ** .55
    def skin(u, v, o=0.0, cutoff=True):
        u = u * (jag(v) if cutoff else 1); a = (v - .5) * math.pi; b = bw(u) - o; return Vector((L_ * (u - .42) - .020 * (1 - u) ** 3 * (1 - math.cos(a)), top_(u) + (low(u) - top_(u) + o) * abs(math.cos(a)) ** .72, b * math.copysign(abs(math.sin(a)) ** .85, math.sin(a))))
    WD, DK = K('wood', 0x80552e), K('wood', 0x4c3018); e = [(grid_shell(lambda u, v: skin(u, v), 44, 30, .0026), WD)]
    for v in (.012, .10, .20, .80, .90, .988): e.append((tube([skin(u, v, -.0010) for u in np.linspace(.0, .99, 26)], [.0023 if v in (.012, .988) else .0013] * 26, 6), DK))
    for i, u in enumerate((.20, .33, .46, .59, .72, .85, .97)):
        cut_ = (.0, 1.0) if i < 5 else ((.0, .72) if i == 5 else (.18, .60)); e.append((tube([skin(u, v, .0034, False) for v in np.linspace(cut_[0] + .02, cut_[1] - .02, 18)], [.0024] * 18, 6), DK))
    for u in (.26, .42, .58): a, b = skin(u, .06, .001, False), skin(u, .94, .001, False); e.append((box((a + b) / 2 - Vector((0, .003, 0)), (.0075, .0030, (b - a).length)), WD))
    e.append((curl([skin(0, .5) + Vector((.010, -.004, 0)), skin(0, .5) + Vector((-.004, .010, 0)), skin(0, .0) + Vector((-.010, .012, 0)), skin(0, .0) + Vector((-.002, .030, 0)), skin(0, .0) + Vector((.010, .028, 0))], [.0040, .0042, .0036, .0026, .0010], 8), DK))
    m = Vector((L_ * .10, -.026, 0)); top = m + Vector((.030, .108, -.006)); e += [(curl([m, m.lerp(top, .5), top], [.0042, .0038, .0034], 9), WD)] + [(curl([top, top + Vector((.002 + i * .002, .010 + .004 * math.sin(i * 5), math.sin(i * 2.4) * .003))], [.0020, .0003], 5), WD) for i in range(4)]
    y0 = m.lerp(top, .80); e.append((curl([y0 + Vector((-.012, .010, -.044)), y0 + Vector((.002, 0, .0)), y0 + Vector((.010, -.018, .040))], [.0016, .0026, .0014], 7), WD))
    for s, dz, ln, w in ((1, -.028, .046, .026), (2, .002, .058, .030), (3, .029, .034, .020)): a = y0 + Vector((.002 + dz * .24, -dz * .34 - .001, dz)); e.append(rag([a, a + Vector((.006, -ln * .35, .001)), a + Vector((.001, -ln * .72, .004)), a + Vector((.012, -ln, .002))], w, K('cloth', 0xcfc2a4), s, across=(0, -.35, 1), tear=.36, nu=30, nv=12, fold=.0028, thick=.0010, slim=.18))
    e.append((curl([top + Vector((0, -.006, 0)), (top + skin(.05, .0)) / 2 + Vector((0, -.018, 0)), skin(.05, .0)], [.0009] * 3, 5), K('rope', 0x8a7650))); return e
def siren():
    rng = random.Random(12); e = [crag([(0, -.176, -.012, .066), (-.062, -.192, .010, .052), (.050, -.200, -.036, .050), (-.018, -.196, .056, .044), (-.046, -.194, -.056, .046), (.018, -.150, -.022, .036), (-.030, -.156, .012, .034), (.094, -.212, .060, .030)], K('mossy', 0x6a6c70), 5, 17000, amp=.0125, vox=.0021)]; hit = Clay((-.16, -.24, -.14), (.16, -.06, .14), .004)
    # the sea it stands in: a round of water with the swell breaking on the rock
    R_ = .138; sea = lambda r, a: -.2075 + .0032 * math.sin(r * 105 - a * 2) * clamp(r / .05) + .0022 * math.sin(a * 5 + r * 60); n, m = 96, 26; vs = [V(math.sin(j / n * math.tau) * R_ * i / m, sea(R_ * i / m, j / n * math.tau), math.cos(j / n * math.tau) * R_ * i / m) for i in range(1, m + 1) for j in range(n)] + [V(math.sin(j / n * math.tau) * R_ * f, y, math.cos(j / n * math.tau) * R_ * f) for f, y in ((1.004, -.2130), (.985, -.2165)) for j in range(n)]
    fs = [((i - 1) * n + j, (i - 1) * n + (j + 1) % n, i * n + (j + 1) % n, i * n + j) for i in range(1, m + 2) for j in range(n)] + [tuple(range((m + 1) * n, (m + 2) * n))]; e.append(((vs, [f[::-1] for f in fs[:-1]] + [fs[-1]]), K('water', 0x1c6a86)))
    fo = Clay((-.145, -.222, -.145), (.145, -.180, .145), .0024)
    for x, z, r in ((-.112, .024, .017), (-.100, .058, .015), (-.066, .078, .016), (-.040, .098, .013), (.004, .100, .015), (.036, .082, .013), (-.088, -.060, .015), (-.110, -.022, .013), (.086, -.066, .014), (.100, -.026, .012), (.064, .018, .014), (.058, .100, .012), (.112, .036, .012), (.020, -.096, .013), (-.036, -.106, .012)):
        for i in range(5): a = rng.uniform(0, math.tau); d = r * rng.uniform(0, .9); fo.add(E((x + math.sin(a) * d, -.2064 + rng.uniform(-.001, .001), z + math.cos(a) * d), (r * rng.uniform(.5, .95), .0034, r * rng.uniform(.5, .95))), .004)
    fo.rough(.010, .0016, 3); e.append((lump(fo, 9000), K('foam', 0xe4f2f2)))
    e += turned(hull(), -.42, .72, -.24, (.062, -.179, .068), .98)
    # ---- the lyre. Built round its own middle, then stood in the cleft
    y = []; c = Clay((-.110, -.095, -.050), (.110, .030, .050), .0018); c.add(E((0, -.030, -.004), (.080, .056, .030)), .01).add(E((0, -.052, -.002), (.062, .036, .030)), .02); [c.add(E((d * .056, .000, -.002), (.026, .026, .020), (0, 0, -d * .5)), .016) for d in (-1, 1)]; c.cut(E((0, .036, 0), (.040, .034, .06)), .010)
    c.cut(E((0, -.034, .040), (.056, .036, .022)), .003); c.add(E((0, -.034, .004), (.060, .040, .0175)), .002)
    for d in (-1, 1): c.line([(d * .050, -.004, .022), (d * .072, -.026, .021), (d * .062, -.058, .022), (d * .028, -.080, .020), (0, -.085, .020)], .0030, .0034, 6)
    y += [(lump(c, 15000), AU), (lathe([(.0001, -.0010), (.0100, -.0008), (.0122, .0010), (.0110, .0026), (.0085, .0022), (.0001, .0008)], 26), OLD)]; y[-1] = (aim(y[-1][0], Vector((0, -.030, .0205)), Vector((0, .05, 1))), OLD)
    for d in (-1, 1):
        arm = [(d * .052, -.004, -.002), (d * .086, .040, .002), (d * .100, .092, .004), (d * .088, .142, .004), (d * .072, .180, .002), (d * .078, .214, .002), (d * .100, .228, .004), (d * .112, .214, .006), (d * .104, .202, .007)]; y.append((curl(arm, [.0150, .0126, .0112, .0104, .0098, .0090, .0076, .0062, .0046], 14, 1, 7), AU)); y.append((ball((d * .1035, .2060, .0072), .0072, (1, 1, 1), 3), AU))
        for t, r in (((d * .0665, .015, .000), .0166), ((d * .0965, .118, .004), .0128)): y += [(aim(lathe([(r * .7, -.0040), (r * .98, -.0038), (r * 1.06, 0), (r * .98, .0038), (r * .7, .0040)], 24), Vector(t), Vector((d * (.62 if t[1] < .05 else -.18), .8, 0))), OLD)]
        y.append((curl([(d * .082, .044, .016), (d * .094, .070, .0175), (d * .098, .094, .0170)], [.0010, .0034, .0010], 8), K('gem', 0x1e78c8)))
        y += [(g, Tint(cc, 'goldfeather')) for g, cc in wing((d * .078, .036, -.014), d, .118, K('goldfeather', 0xf2bc44), (8, 9, 8), (1.42, .16), 0.0, K('goldfeather', 0xc88a28), (0, 0, 1), random.Random(4 if d > 0 else 6))]
    y += [(curl([(-.104, .165, .012), (0, .168, .014), (.104, .165, .012)], [.0062, .0070, .0062], 12), OLD)] + [(ball((d * .107, .165, .012), .0094, (1, 1, 1), 3), AU) for d in (-1, 1)]
    for i in range(7):
        x = (i - 3) * .0118; X = x * 1.28; y += [(tube([(X, .150, .0215), (X * .9, .06, .0225), (x * .72, -.052, .0240)], [.0011] * 3, 6), Tint((.55, .86, 1.0), 'glow')), (loop((X, .167, .0135), .0086, .0019, (1, 0, 0), 22, 6), OLD), (curl([(X, .167, .0225), (X, .176, .0190), (X, .184, .0130)], [.0022, .0026, .0018], 7), BRZ)]
    y += [(box((0, -.054, .0215), (.066, .0060, .0075)), OLD), (box((0, -.0505, .0245), (.064, .0022, .0030)), K('bone', 0xe8dcc0))] + [(ball(((i - 3) * .0085, -.0585, .0245), .0024, (1, 1, 1), 2), AU) for i in range(7)]
    e += turned(y, -.05, -.10, .055, (-.006, -.062, -.006), 1.06)
    # what lives on the rock
    for x, yy, z, r in ((-.052, -.158, .046, .0060), (-.064, -.160, .040, .0046), (-.045, -.166, .055, .0050), (-.093, -.186, .024, .0052), (-.085, -.182, .034, .0040), (.030, -.158, .018, .0046)): e.append((aim(lathe([(.0001, r * .50), (r * .34, r * .55), (r * .50, r * 1.15), (r * .62, r * 1.05), (r * 1.05, -r * .9), (.0001, -r)], 14), Vector((x, yy, z)), Vector((x * 6, 1, z * 8))), K('shell', 0xd8cdb8)))
    s0 = Vector((-.024, -.174, .083)); fn = Vector((-.10, .50, .86)).normalized(); u_ = fn.cross(Vector((0, 1, 0))).normalized(); w_ = u_.cross(fn)
    for i in range(5): a = i / 5 * math.tau + .3; d = u_ * math.cos(a) + w_ * math.sin(a); e.append((curl([s0, s0 + d * .010 + fn * .0014, s0 + d * .0215 - fn * .0012], [.0062, .0050, .0016], 10, .7), K('coral', 0xd05a2c)))
    def paint(p, c_):
        if kind_of(c_) == 'mossy': return mix(mix(c_, (.13, .16, .17), clamp((-.180 - p.y) / .018)), (.16, .24, .10), clamp((noise.noise(p * 26) + .10) * 2) * clamp((p.y + .185) * 24) * .55)
        if kind_of(c_) == 'water': return mix(c_, (.34, .72, .74), clamp((noise.noise(p * 38) + .1) * 1.4) * .5)
        return c_
    stood('siren', e, paint, mid=(0, 0), tex=2048, fs=2.0, glow=1.0, gpaint=lambda P, N, C: C * (.62 + .38 * np.clip(N[:, 2:], 0, 1)))

# ---------------- gold dust ----------------
@kind('golddust', round=.0005)
def _(g):
    """a heap of gold dust: every grain catches the light its own way"""
    P = g.P; q = g.addv(P, g.scale(g.noise3(P, 220), .0016)); r1, r2, r3 = g.sep(g.vor(q, 330, out=1)); d = g.vor(q, 330); r4, r5, _r = g.sep(g.vor(P, 130, out=1)); n = g.noise(P, 24, 4); n2 = g.noise(P, 320, 3)
    c = g.scale(g.tint, .30 + .55 * r1 + .30 * n); c = g.mix(g.ramp(r2, .86, .93), c, g.lin(0xfff2b0)); c = g.mix(g.ramp(r3, .80, .88) * .7, c, g.lin(0x6a3206)); c = g.mix(g.ramp(d, .30, .62) * .55, c, g.lin(0x2a1202)); c = g.mix(g.cav * .5, c, g.lin(0x2a1202))
    return c, .20 + r3 * .42, .86 - g.ramp(d, .30, .62) * .4, (.5 - d) * .0030 + (r1 - .5) * .0016 + (r4 - .5) * .0010 + (n - .5) * .0040 + (n2 - .5) * .0004
def dust():
    rng = random.Random(8); FL = FLOOR = -.2165; LEA, LIN = K('leather', 0x8a5228), K('leather', 0xb48a5a)
    # the pouch: one skin from deep inside over the frilled lip and round the belly. Made upright, then tipped over and let slump
    out = [(.0001, -.108), (.030, -.107), (.058, -.099), (.082, -.080), (.0965, -.050), (.1000, -.012), (.0945, .028), (.080, .062), (.060, .088), (.0430, .105), (.0345, .117), (.0335, .125), (.0400, .134), (.0530, .147), (.0640, .160), (.0690, .170)]; inn = [(.0655, .1705), (.0590, .160), (.0480, .147), (.0350, .135), (.0285, .125), (.0290, .116), (.040, .100), (.060, .074), (.070, .040), (.060, -.02), (.0001, -.030)]
    prof = [q[:2] for q in spline([(r, y, 0) for r, y in out + inn], [0] * (len(out) + len(inn)), 6)[0]]; n = 144; KB = .94; Rm = Euler((0, -.62, 0), 'XYZ').to_matrix() * KB; c0 = Vector((-.052, FL + .092 * KB, -.030)); th = lambda y: .16 + 1.86 * st(y, .012, .150); Y_ = np.linspace(-.12, .19, 311); X1, Y1 = np.cumsum([math.sin(th(y)) for y in Y_]) * .001, np.cumsum([math.cos(th(y)) for y in Y_]) * .001; i0 = int(np.argmin(abs(Y_ + .108))); bend = lambda x, y, z: (lambda t: Rm @ Vector((np.interp(y, Y_, X1) - X1[i0] + x * math.cos(t), np.interp(y, Y_, Y1) - Y1[i0] - .108 - x * math.sin(t), z)) + c0)(th(y))
    def skin(r, y, a):
        gath = math.exp(-((y - .118) / .040) ** 2) + .75 * clamp((y - .13) / .03); w = 13 * a + .6 * math.sin(3 * a); r2 = r * (1 + gath * (.105 * math.sin(w) + .035 * math.sin(2 * w + 1))) if r > .002 else r; yy = y + clamp((y - .14) / .03) * .0075 * math.sin(w * .5 + 1) ; p = Vector((math.sin(a) * r2, yy, math.cos(a) * r2)); belly = clamp((.09 - y) / .05) * clamp(r / .03)
        p += Vector((math.sin(a), 0, math.cos(a))) * belly * (.0080 * noise.noise(p * 17) + .0036 * abs(noise.noise(p * 40)) - .0048 * math.exp(-(math.sin(a * 2.5 + y * 26) / .20) ** 2) * clamp((y + .02) / .06)); p = bend(*p); t = p.y - FL
        if t < .046: p.y = FL + .0008 + .046 * math.exp((t - .046) / .046) * .985 if t > -.12 else FL + .0008; k = clamp((.046 - t) / .05); p.x += (p.x - c0.x) * .10 * k; p.z += (p.z - c0.z) * .10 * k
        return p
    vs = [V(*skin(r, y, j / n * math.tau)) for r, y in prof for j in range(n)]; m = len(prof); fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]; e = [((vs, fs), LEA)]
    on = lambda y, a, lift=0.0: (lambda r: skin(r + lift, y, a))(float(np.interp(y, [q[1] for q in out], [q[0] for q in out])))
    # its seam, its drawstring and the two loose ends
    for a in (1.15, 1.15 + math.pi): pts = [on(y, a, .0008) for y in np.linspace(-.085, .100, 26)]; e.append((tube(pts, [.0024] * 26, 6), mul(LEA, .7))); e += stitches([on(y, a + .055, .0010) for y in np.linspace(-.080, .098, 24)], .0088, .0056, .0011, K('rope', 0xd8bc84))
    COR = K('rope', 0xa87c44); e += cord([on(.1205, a, .0022) for a in np.linspace(.2, .2 + math.tau * .985, 42)], .0036, COR, 2, 3)
    s0 = on(.1205, .2, .0030); ends = ([s0, s0 + Vector((-.004, .004, .012)), s0 + Vector((-.012, -.022, .018)), s0 + Vector((-.014, -.056, .017))], [s0, s0 + Vector((.006, .003, .012)), s0 + Vector((.006, -.016, .020)), s0 + Vector((.002, -.040, .021))])
    for w in ends:
        e += cord(w, .0030, COR, 2, 8); d = (Vector(w[-1]) - Vector(w[-2])).normalized(); b = Vector(w[-1]); e += [(aim(lathe([(.0022, -.0060), (.0056, -.0048), (.0068, 0), (.0056, .0048), (.0022, .0060)], 16), b + Vector((0, .0022, 0)), d), AU)]; e += [(curl([b + d * .006, b + d * .013 + Vector((0, -.001, 0)) + d.cross(Vector((0, 1, 0))) * o * .5, b + d * .021 + Vector((0, -.003, 0)) + d.cross(Vector((0, 1, 0))) * o], [.0010, .0011, .0004], 5), COR) for o in (-.006, -.003, 0, .003, .006)]
    # the dust: a slope out of the mouth, a heap, and a thin apron round it
    mo = bend(0, .150, 0); ax = (bend(0, .151, 0) - bend(0, .149, 0)).normalized(); print('SAY mouth', [round(v, 3) for v in mo], [round(v, 2) for v in ax], flush=True)
    hx, hz = mo.x + .012, mo.z + .010; heap = lambda x, z: np.maximum(np.minimum(.074 * np.exp(-(((x - hx) / .046) ** 2 + ((z - hz) / .044) ** 2) ** .74), .066), .0085 * np.clip(1.12 - np.sqrt(((x - hx) / .078) ** 2 + ((z - hz) / .062) ** 2) - .13 * np.sin(np.arctan2(z - hz, x - hx) * 5 + 1) - .07 * np.sin(np.arctan2(z - hz, x - hx) * 11), 0, 1) ** .7) + .0016 * np.sin(x * 190 + z * 70) * np.sin(z * 160 - x * 50) - .0032
    c = Clay((hx - .125, FL - .012, hz - .110), (hx + .115, FL + .200, hz + .100), .0017); c.add(Clay.field((hx - .13, FL - .02, hz - .12), (hx + .12, FL + .10, hz + .11), lambda x, y, z: (y - FL - heap(x, z)) * .72), .001); a = mo - ax * .040 + Vector((0, -.004, 0)); c.add(Pa([tuple(a), tuple(mo - ax * .012 - Vector((0, .012, 0))), tuple(mo + ax * .012 - Vector((0, .026, 0))), (mo.x + .016 * ax.x, FL + .066, mo.z + .016 * ax.z), (hx, FL + .046, hz)], [.021, .026, .0190, .0150, .0230]), .010)
    c.rough(.012, .0013, 5, 3); c.cut(Clay.slab((hx, FL - .02, hz), (.3, .0202, .3), .001), .001); GD = K('golddust', 0xf4a62c); e.append((lump(c, 26000), GD)); hh = lambda x, z: float(heap(np.float64(x), np.float64(z)))
    # grains and small nuggets that rolled further
    for i in range(760):
        a = rng.uniform(0, math.tau); d = abs(rng.gauss(0, .52)) + (.12 if i % 3 else .62); x, z = hx + math.cos(a) * d * .080, hz + math.sin(a) * d * .066
        if x > hx + .100 or z > hz + .082 or z < -.12 or (x < mo.x - .004 and z < mo.z + .050): continue
        r = rng.uniform(.0011, .0024) * (1.9 if rng.random() < .07 else 1); e.append((box((x, FL + hh(x, z) + r * .55, z), (r * 1.7, r * 1.3, r * 1.5), rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)), K('gold', rng.choice((0xf4bc48, 0xffd66a, 0xe09a2a)))))
    # a little bronze scoop, stuck in the heap
    s = []; W, D_, L_ = .0215, .0200, .058; bowl = lambda u, v: (lambda a, k: Vector((math.sin(a) * W * k, -math.cos(a) * D_ * k, L_ * (u - .5) + .0)))((v - .5) * math.pi * 1.05, .80 + .20 * u); s.append((grid_shell(lambda u, v: bowl(u, v), 24, 24, .0016), BRZ)); s.append((tube([bowl(1, v) for v in np.linspace(0, 1, 26)], [.0014] * 26, 6), BRZ))
    s += [(tube([bowl(u, v) for u in np.linspace(0, 1, 14)], [.0014] * 14, 6), BRZ) for v in (0, 1)] + [(aim(lathe([(.0001, -.0016), (W * .80, -.0014), (W * .82, 0), (W * .80, .0014), (.0001, .0016)], 28), Vector((0, 0, -L_ / 2)), Vector((0, 0, 1))), BRZ)]
    s += [(curl([(0, .001, -L_ / 2), (0, .003, -L_ / 2 - .020), (0, .004, -L_ / 2 - .048), (0, .002, -L_ / 2 - .074)], [.0042, .0034, .0042, .0052], 12), BRZ), (ball((0, .001, -L_ / 2 - .080), .0076, (1, 1, 1), 3), BRZ)] + [(loop((0, .003, -L_ / 2 - h), .0046, .0011, (0, 0, 1), 24, 6), BRZ) for h in (.018, .022, .058, .062)]
    e += turned(s, .92, -2.05, 0, (hx + .034, FL + .036, hz - .010), .92)
    def paint(p, c_):
        if kind_of(c_) == 'leather': return mix(mix(c_, (.27, .14, .06), clamp((noise.noise(p * 15) + .02) * 1.8) * .55), (.86, .60, .20), clamp(1 - (p - mo).length / .050) * .45)
        return c_
    print('SAY heap', round(hx, 3), round(hz, 3), flush=True); stood('dust', e, paint, mid=(-.006, .000), tex=2048, fs=2.0)

# ---------------- the golden fleece ----------------
@kind('goldwool', round=.0006)
def _(g):
    """wool that is gold all the way through"""
    P = g.P; w = g.addv(P, g.scale(g.noise3(P, 60, 2), .012)); f1 = g.noise(g.mulv(w, (1, 1, 2.2)), 150, 4, .6, 1.2); f2 = g.noise(w, 380, 3); n = g.noise(P, 16, 4); st_ = g.ramp(g.abs(f1 - .5), .10, .0)
    c = g.scale(g.tint, .52 + .62 * n + (f2 - .5) * .5); c = g.mix(st_ * .40, c, g.lin(0xffe9a0)); c = g.mix(g.cav * .80, c, g.lin(0x74300a)); c = g.mix(g.edge * .60, c, g.lin(0xffedb0)); return c, .30 + (f2 - .4) * .35 + g.cav * .30, .92 - g.cav * .45, (f1 - .5) * .0022 + (f2 - .5) * .0009
def oak(base, tip, w, col, face=(0, 0, 1), curl_=.14):
    """an oak leaf: round lobes down both sides"""
    a, b, f = Vector(base), Vector(tip), Vector(face).normalized(); d = b - a; L_ = d.length; d = d.normalized(); s = f.cross(d).normalized(); f = d.cross(s)
    def top(u, v): e = v * 2 - 1; q = w * (math.sin(math.pi * min(1, u * .90 + .035) ** 1.25) ** .8) * (.76 + .30 * math.sin(u * 4.1 * math.tau - 1.2)); return a + d * L_ * (u + .05 * abs(e) * math.sin(u * 3.1)) + s * e * q + f * (curl_ * L_ * math.sin(u * 2.7) + abs(e) ** 1.4 * q * .30)
    return [(grid_shell(top, 40, 10, .0011), col), (tube([a - d * L_ * .16, a, a + d * L_ * .85 + f * curl_ * L_ * .72], [.0016, .0015, .0006], 6), mul(col, .7))]
@kind('goldhide', round=.0008)
def _(g):
    """the short hair of its face: gold too, but it does not shine like the wool"""
    P = g.P; f1 = g.noise(g.mulv(P, (1, 1, .22)), 420, 3, .6); f2 = g.noise(P, 60, 4); n = g.noise(P, 13, 4); c = g.scale(g.tint, .56 + .48 * n + (f1 - .5) * .75); c = g.mix(g.cav * .80, c, g.scale(g.tint, .16)); c = g.mix(g.edge * .35, c, g.scale(g.tint, 1.5)); return c, .42 + (f1 - .4) * .30, .50 - g.cav * .30, (f1 - .5) * .0009 + (f2 - .5) * .0010
def woolly(rng, c, probe, spots):
    """little spiral locks laid on the clay at (x, y, size)"""
    for x, y, r in spots:
        s = rng.choice((-1, 1)); a0 = rng.uniform(0, 6.28); sag = -.35; pts = []
        for t in np.linspace(0, 1, 15): a = a0 + s * t * 8.2; q = r * (1.02 - .86 * t); px, py = x + math.cos(a) * q, y + math.sin(a) * q * .95 + sag * r * (1 - t) * .3; pz = probe.snap((px, py, .010), (0, 0, 1), .080)[2]; pts.append((px, py, max(pz, probe.snap((x, y, .010), (0, 0, 1), .080)[2] - .010) + .0010 + .0058 * t))
        c.add(Pa(pts, [.0019 + .0026 * math.sin(math.pi * min(1, .18 + t * .72)) for t in np.linspace(0, 1, 15)], 2), .0010)
def ram(rng, curls):
    """the head: awake enough to look at you"""
    h = Clay((-.088, -.108, -.060), (.088, .078, .098), .00145); c0 = lambda d: Vector((d * .0268, .0010, .0318)); look_ = lambda d: Vector((d * .60, .02, .80)).normalized()
    h.add(E((0, .018, -.010), (.040, .042, .042)), .01).add(Pa([(0, .012, .008), (0, -.022, .034), (0, -.054, .048), (0, -.070, .0505)], [.0330, .0262, .0200, .0182], 6, (1, 1, 1.04)), .016).add(E((0, -.040, .016), (.0240, .034, .0240)), .016)
    h.add(Pa([(0, .032, .030), (0, .000, .0520), (0, -.034, .0665), (0, -.058, .0700)], [.0130, .0112, .0092, .0070]), .012)                                         # a strong straight nose
    h.add(E((0, -.0690, .0660), (.0138, .0092, .0078)), .006).add(E((0, -.0850, .0500), (.0136, .0074, .0150)), .007)                                               # nose pad and chin
    for d in (-1, 1):
        e_, l = c0(d), look_(d); h.cut(E(tuple(e_ + l * .0030), .0104), .004); ry = d * .64
        h.add(E(tuple(e_ + Vector((d * .0004, .0052, .0030))), (.0136, .0064, .0112), (0, ry, -d * .22)), .0030); h.add(Pa([tuple(e_ + Vector((-d * .0120, .0030, .0100))), tuple(e_ + Vector((-d * .0040, -.0068, .0108))), tuple(e_ + Vector((d * .0070, -.0072, .0050))), tuple(e_ + Vector((d * .0125, .0004, -.0020)))], [.0024, .0030, .0030, .0024], 6), .0028)
        h.add(Pa([tuple(e_ + Vector((-d * .0150, .0110, .0120))), tuple(e_ + Vector((-d * .0020, .0148, .0090))), tuple(e_ + Vector((d * .0110, .0090, -.0010)))], [.0050, .0062, .0050]), .007); h.push((d * .0215, -.030, .044), (.0085, .016, .012), -.0040); h.add(E((d * .0250, -.024, .020), (.0110, .018, .0140)), .010)
        h.cut(Pa([(d * .0040, -.0735, .0762), (d * .0088, -.0700, .0750), (d * .0118, -.0640, .0715), (d * .0112, -.0595, .0700)], [.0014, .0030, .0026, .0010], 6), .0016)
        h.line([(d * .0002, -.0790, .0700), (d * .0080, -.0805, .0660), (d * .0160, -.0770, .0560), (d * .0215, -.0680, .0420), (d * .0240, -.0600, .0340)], .0014, -.0052, 7)
        ear = [(d * .038, .006, -.008), (d * .060, -.008, .004), (d * .080, -.030, .010)]; h.add(Pa(ear, [.0095, .0125, .0040], 6, (1, 1, .55)), .006); h.cut(Pa([(d * .050, -.002, .009), (d * .064, -.012, .013), (d * .076, -.026, .014)], [.0030, .0062, .0016], 5, (1, 1, .7)), .003)
    h.line([(0, -.0660, .0800), (0, -.0730, .0780), (0, -.0790, .0730)], .0012, -.0036, 5); h.rough(.012, .0006, 4, 2); pr = Clay((-.088, -.108, -.060), (.088, .078, .098), .00145); pr.D = h.D.copy(); Q = []
    for i in range(4000):
        x, y = rng.uniform(-.034, .034), rng.uniform(.018, .068); r = rng.uniform(.0065, .0088)
        if (x / .036) ** 2 + ((y - .043) / .026) ** 2 > 1 or any((x - a) ** 2 + (y - b) ** 2 < ((r + s) * .80) ** 2 for a, b, s in Q): continue
        Q.append((x, y, r))
    curls(h, pr, Q); HD = [(lump(h, 26000), K('goldhide', 0xe8a036))]
    for d in (-1, 1):
        e_, l = c0(d), look_(d); HD.append((ball(e_, .0100, (1, 1, 1), 4), K('gem', 0xf08a12))); s = l.cross(Vector((0, 1, 0))).normalized(); u = s.cross(l); pup = [e_ + (l * math.cos(a) + s * math.sin(a)) * .00985 - u * .0012 for a in np.linspace(-.52, .52, 13)]; HD.append((tube(pup, [.0007] + [.0017] * 11 + [.0007], 7), K('glaze', 0x080402)))
    for d in (-1, 1):                                                                         # one and a half turns each, ridged, the tips come forward
        pts, rad = [], []; Ry = Euler((0, -d * .86, 0), 'XYZ').to_matrix(); lo_ = lambda t: (lambda f, R_: Ry @ Vector((d * .030 * t, math.sin(f) * R_, math.cos(f) * R_)))(.55 + t * 7.9, .058 * (1 - .66 * t ** .9)); o_ = Vector((d * .022, .036, .000)) - lo_(0)
        for t in np.linspace(0, 1, 130): pts.append(tuple(o_ + lo_(t))); rad.append(max(.0012, .0200 * (1 - t) ** .72 + .0012) * (1 + .070 * math.sin(t * 150) * (1 - t * .5)))
        HD.append((tube(pts, rad, 11), K('horn', 0xc09a62)))
    return HD
def ram_paint(p, c_):
    """p in the head's own space"""
    if kind_of(c_) != 'goldhide': return c_
    if p.y > .016 or abs(p.x) > .042: return mix(c_, (1.0, .72, .22), .6)                      # the woolly brow and the ears
    n = noise.noise(p * 70) * .004; nose = st(.0215 - (Vector((p.x * .92, (p.y + .0670) * 1.25, (p.z - .0755) * .9))).length + n, .0055, .0095); m = min((p - (Vector((d * .0268, .0010, .0318)) + Vector((d * .60, .02, .80)).normalized() * .0085)).length for d in (-1, 1)); lids = clamp((.0112 - m + n * .5) / .003)
    q = mix(c_, (.33, .15, .075), nose * .92); q = mix(q, (.20, .085, .03), lids * .85); return mix(q, (.12, .05, .02), clamp(1 - abs(p.y + .0795 - .35 * max(0, abs(p.x) - .008)) / .0016) * (1 if p.z > .040 else 0) * .9)
def fleece():
    rng = random.Random(15); GW = K('goldwool', 0xffc244); e = []
    # the oak branch it hangs on
    BR = [(-.200, .150, -.030), (-.130, .172, -.020), (-.050, .178, -.014), (.040, .184, -.014), (.120, .176, -.018), (.176, .196, -.026), (.206, .226, -.030)]; c = Clay((-.23, .10, -.075), (.24, .26, .030), .0020); c.add(Pa(BR, [.0190, .0170, .0165, .0160, .0140, .0110, .0085], 6), .004).add(Pa([(.120, .176, -.018), (.166, .164, -.004), (.202, .166, .006)], [.0100, .0072, .0050]), .008).add(Pa([(-.134, .172, -.020), (-.150, .204, -.016), (-.178, .226, -.010)], [.0105, .0070, .0048]), .008)
    for x, y, z, r in ((-.094, .184, -.006, .012), (.080, .188, -.005, .010), (-.168, .166, -.018, .012)): c.add(E((x, y, z), (r, r * .9, r)), .008); c.push((x, y + r * .3, z + r * .9), (r * .4, r * .4, r * .4), -.004)
    for i in range(11): a = i / 11 * math.tau; c.line([(x + .004 * math.sin(i * 7 + x * 40), y + math.cos(a + x * 3) * .0165, z + math.sin(a + x * 3) * .0165) for x, y, z in BR], .0020, -.0034, 5, False)
    c.rough(.014, .0022, 6, 3); e.append((lump(c, 9000), K('wood', 0x6e5038))); LF = (0x6c8a34, 0x86963a, 0x5a7a30, 0xa8963c)
    for b, t, w in (((-.176, .224, -.010), (-.232, .240, .012), .016), ((-.172, .222, -.008), (-.196, .268, .010), .016), ((-.160, .212, -.010), (-.146, .262, .008), .015), ((.200, .166, .006), (.246, .150, .026), .016), ((.196, .166, .006), (.222, .118, .026), .016), ((.180, .165, .002), (.186, .116, .024), .014), ((.206, .226, -.030), (.232, .268, -.010), .015), ((.200, .218, -.028), (.166, .258, -.006), .015), ((-.196, .152, -.026), (-.236, .118, -.004), .016)): e += oak(b, t, w, K('leaf', rng.choice(LF)), (0, .25, 1), rng.uniform(.06, .20))
    for x, y, z, l in ((-.188, .222, .004, .3), (.206, .152, .020, -.3), (.190, .150, .018, .2)):
        a = [(lathe([(.0001, -.0230), (.0016, -.0215), (.0046, -.0190), (.0072, -.0120), (.0076, -.0040), (.0070, .0020), (.0001, .0025)], 18), K('fruit', 0x9a6a2a)), (lathe([(.0001, .0085), (.0040, .0078), (.0086, .0030), (.0094, -.0020), (.0084, -.0036), (.0074, -.0020), (.0001, -.0010)], 20), K('wood', 0x7a5c38)), (tube([(0, .007, 0), (0, .018, 0)], [.0011, .0013], 6), K('wood', 0x5c4a2c))]; e += turned(a, .2, 0, l, (x, y - .012, z), 1.0)
    # the hide: over the branch, down the front, a shorter flap behind; folds first, then the wool
    wy, ww = [-.215, -.205, -.180, -.140, -.090, -.040, .010, .060, .110, .150, .190], [.030, .062, .098, .108, .098, .094, .104, .122, .126, .112, .100]; W = lambda y: np.interp(y, wy, ww); zf = lambda x, y: .016 + .010 * np.sin(x * 44 + y * 7) * np.clip((.13 - y) * 9, 0, 1) + .012 * np.clip((.05 - y) * 4, 0, 1) - .10 * x * x * 6
    c = Clay((-.180, -.255, -.085), (.180, .235, .085), .0021)
    c.add(Clay.field((-.17, -.24, -.05), (.17, .20, .08), lambda x, y, z: np.sqrt(np.maximum(np.abs(x) - W(y) - .008 * np.sin(y * 70 + np.sign(x)), 0) ** 2 + np.maximum(np.abs(z - zf(x, y)) - .004, 0) ** 2 + np.maximum(-.212 - y, 0) ** 2 + np.maximum(y - .180, 0) ** 2) - .012), .006)
    c.add(Pa([(-.100, .188, -.012), (0, .200, -.010), (.100, .194, -.012)], [.021, .024, .021]), .022); c.add(Clay.slab((0, .075, -.046), (.098, .110, .010), .008), .02)
    for d in (-1, 1): c.add(Pa([(d * .108, .085, .012), (d * .140, .030, .022), (d * .146, -.030, .030)], [.026, .022, .013], 5, (1, 1, .62)), .014); c.add(Pa([(d * .088, -.150, .028), (d * .112, -.200, .034), (d * .110, -.235, .036)], [.024, .019, .010], 5, (1, 1, .62)), .012)
    c.cut(Pa([(-.110, .172, -.020), (0, .180, -.014), (.110, .177, -.018)], [.0150] * 3), .003); c.rough(.030, .0040, 3, 2); P = []
    for i in range(16000):                                                                    # curls all over it, none on top of another
        x, y = rng.uniform(-.160, .160), rng.uniform(-.240, .215); r = rng.uniform(.0095, .0135)
        if any((x - a) ** 2 + (y - b) ** 2 < ((r + s) * .80) ** 2 for a, b, s in P): continue
        z = c.snap((x, y, .010), (0, 0, 1), .070)[2]
        if float(c.at(np.array([[x, y, z - .004]], np.float32))[0]) > -.0008: continue
        P.append((x, y, r))
    C0 = c.D.copy(); probe = Clay((-.180, -.255, -.085), (.180, .235, .085), .0021); probe.D = C0
    curls = lambda *a: woolly(rng, *a)
    curls(c, probe, P); print('SAY %d curls' % len(P), flush=True)
    for x, y in [(rng.uniform(-.095, .095), rng.uniform(-.02, .17)) for _ in range(60)]: c.push((x, y, -.060), (.008, .008, .006), .006)
    e.append((lump(c, 62000), GW))
    HD = ram(rng, curls)
    e += turned(HD, -.10, 0, 0, (0, .118, .060), 1.18)
    M_ = Euler((-.10, 0, 0), 'XYZ').to_matrix().transposed(); relic('fleece', e, lambda p, c_: ram_paint(M_ @ (p - Vector((0, .118, .060))) / 1.18, c_), fit=(.50, .485), tex=2048, fs=2.0)

# ---------------- the rotten jaw ----------------
def maggot(pts, r=.0036):
    p, _ = spline(pts, [0] * len(pts), 9); n = len(p); return [(tube(p, [max(.0006, r * math.sin(math.pi * min(1, .10 + i / (n - 1) * .84)) ** .55 * (1 + .13 * math.sin(i * 1.5))) for i in range(n)], 8), K('wax', 0xd6c89c)), (ball(p[-1], r * .42, (1, 1, 1), 2), K('glaze', 0x3a1a0a))]
def jaw():
    rng = random.Random(21); c = Clay((-.165, -.030, -.150), (.165, .225, .125), .0021); BO = K('bone', 0xbfa670)
    arch = lambda t, y, o=0.0: (lambda x, z: (x, y, z))(*(lambda q: (q[0], q[1]))((lambda a: (math.sin(a) * (.1000 + o) * (1 + .13 * (abs(a) / 1.5) ** 2), .088 + o - (1 - math.cos(a)) * (.158 + o * .4)))(t * 1.62)))
    ts = np.linspace(-1, 1, 25); c.add(Pa([arch(t, .0165 + .012 * abs(t) ** 3) for t in ts], [.0168] * 25, 2, (1, 1, 1)), .01).add(Pa([arch(t, .0360 + .008 * abs(t) ** 3, -.001) for t in ts], [.0140] * 25, 2), .022).add(Pa([arch(t, .0560 + .004 * abs(t) ** 3, -.003) for t in ts], [.0118] * 25, 2), .020)
    c.add(E((0, .0125, .0985), (.026, .0145, .0125)), .016)
    for d in (-1, 1):
        c.add(E((d * .0190, .0065, .0985), (.0125, .0095, .0100)), .012); c.push((d * .034, .034, .100), (.012, .016, .010), -.0030)
        c.add(Pa([(d * .1125, .026, -.070), (d * .1190, .030, -.108), (d * .1215, .085, -.116), (d * .1230, .150, -.122), (d * .1235, .182, -.126)], [.0200, .0230, .0190, .0135, .0100], 6, (.62, 1, 1)), .022); c.add(Pa([(d * .1100, .050, -.052), (d * .1135, .100, -.070), (d * .1150, .140, -.074), (d * .1155, .170, -.066)], [.0180, .0205, .0165, .0085], 6, (.52, 1, 1)), .024)
        c.add(E((d * .1180, .082, -.096), (.0098, .076, .047)), .020); c.add(E((d * .1215, .188, -.127), (.0235, .0110, .0115), (0, d * .25, 0)), .010); c.cut(E((d * .1190, .182, -.098), (.05, .0250, .0165)), .012)
        c.push((d * .1300, .050, -.100), (.010, .040, .026), -.0035); [c.line([(d * .1275, y, -.126), (d * .1300, y + .004, -.104), (d * .1250, y + .006, -.082)], .0030, .0022, 5) for y in (.018, .032, .046)]; c.cut(E((d * .0705, .0300, .0790), (.0042, .0036, .012), (0, d * .7, 0)), .003)
    # rot: bitten edges, holes, cracks
    for x, y, z, r in ((.1190, .010, -.040, .011), (-.0880, .001, .048, .009), (.1290, .120, -.142, .012), (-.1240, .070, -.138, .010), (.0420, -.002, .100, .007)): c.cut(E((x, y, z), (r, r * .8, r)), .004)
    for i in range(70): t = rng.uniform(-1, 1); q = arch(t, rng.uniform(.004, .046), .017); c.cut(E(q, (rng.uniform(.0012, .0034),) * 3), .0016)
    for pts in ([(-.030, .050, .110), (-.034, .032, .112), (-.026, .018, .114), (-.030, .002, .112)], [(.127, .150, -.110), (.131, .120, -.100), (.129, .096, -.112), (.131, .070, -.100)], [(-.127, .040, -.080), (-.122, .030, -.050), (-.118, .038, -.022)]): c.line([c.hug([p])[0] for p in pts], .0011, -.0050, 6)
    c.rough(.040, .0024, 5, 3); c.rough(.010, .0008, 8, 2)
    # where the teeth go, front to back: kind, width, height out of the gum
    ROW = [(3, .0165, .0215), (3, .0170, .0220), (2, .0185, .0250), (1, .0195, .0200), (1, .0200, .0190), (0, .0290, .0190), (0, .0280, .0175)]; GONE = {(1, 1), (-1, 3)}; STUMP = {(1, 4)}; GOLD = (-1, 2); seats = []
    for d in (-1, 1):
        s = .0008
        for i, (k_, w, h) in enumerate(ROW): seats.append((d, i, k_, w, h, d * (s + w / 2) / .1660)); s += w + .0008
    L_ = lambda t: t; g = Clay((-.150, .035, -.095), (.150, .100, .125), .0019)
    for d, i, k_, w, h, t in seats:                                                             # black gums, swollen round each tooth and slipping off the bone
        x, y, z = arch(t, .0665 + .004 * abs(t) ** 3, -.003); a = t * 1.62; hole = (d, i) in GONE
        g.add(E((x, y - .001, z), (w * .62, .0100, .0142), (0, a, 0)), .010); g.add(E((x + math.sin(a) * .0085, y - .0095, z + math.cos(a) * .0085), (w * .44, .0125 + .004 * math.sin(i * 5 + d), .0070), (0, a, 0)), .008)
        if hole: g.cut(E((x, y + .0085, z), (w * .34, .0120, .0065), (0, a, 0)), .004); c.cut(E((x, y + .001, z), (w * .30, .0120, .0055), (0, a, 0)), .003)
    for t, l in ((-.62, .018), (-.30, .014), (.12, .017), (.47, .022), (.74, .015), (-.86, .016)): x, y, z = arch(t, .058, .012); g.add(Pa([(x, y, z), (x * 1.01, y - l * .6, z + .0015), (x * 1.01, y - l, z)], [.0064, .0050, .0060]), .008)
    g.rough(.012, .0020, 3, 3); gum = K('flesh', 0x2a1a22); e = [(lump(c, 34000), BO), (lump(g, 17000), gum)]
    for d, i, k_, w, h, t in seats:
        if (d, i) in GONE: continue
        a = t * 1.62; x, y, z = arch(t, .0700 + .004 * abs(t) ** 3, -.003); lean = rng.uniform(-.14, .14); gold = (d, i) == GOLD; broke = (d, i) in STUMP; col = K('gold', 0xf2b83c) if gold else K('bone', rng.choice((0xcdb476, 0xbfa062, 0xd4c08a, 0xb49458)))
        if k_ == 3:                                                                             # an incisor: a chisel, wide and thin at the top
            wd = lambda u: w * (.40 + .10 * u ** .8); th_ = lambda u: .0062 * (1 - .62 * max(0, u) ** 1.3); hh = h * (.62 if broke else 1) * rng.uniform(.88, 1.04); wob = rng.uniform(0, 9)
            p = [(loft(lambda s_, b: (lambda u: (wd(u) * math.copysign(abs(math.sin(b)) ** .8, math.sin(b)) * (1 if u < .96 else .90), -.012 + (hh + .012) * u + (.0011 * math.sin(math.sin(b) * 5 + wob) if u > .9 else 0), th_(u) * math.copysign(abs(math.cos(b)) ** .8, math.cos(b)) + .0016 * math.sin(u * 3)))(1 - s_ * 1.0), 16, 36), col)]
            e += turned(p, .05, a, lean, (x, y, z))
        else:
            s_ = (w / (.74 if k_ == 0 else .52 if k_ == 1 else .42)); p = [(q[0], col) for q in tooth(k_, 1500, gold)]; e += turned(p, rng.uniform(-.06, .08), a, lean * .7, (x, y + h - .50 * s_ * (1.22 if k_ == 2 else 1) - (.0075 if broke else 0), z), s_)
    e += maggot([(-.036, .0755, .083), (-.047, .0800, .088), (-.056, .0755, .094), (-.060, .0640, .0955)]) + maggot([(.0290, .072, .083), (.0300, .0840, .087), (.0340, .0900, .095)], .0033) + maggot([(.103, .0480, .040), (.111, .0455, .026), (.1165, .0490, .012)], .0034) + maggot([(-.080, .0350, .0800), (-.088, .0290, .0700), (-.0985, .0330, .0600)], .0030)
    def paint(p, c_):
        k = kind_of(c_)
        if k == 'bone':
            n = noise.noise(p * 24) + .5 * noise.noise(p * 70); q = mix(c_, (.24, .15, .07), clamp((n + .05) * 1.5) * .72); q = mix(q, (.23, .27, .10), clamp((noise.noise(p * 15 + Vector((5, 1, 2))) + .02) * 2.4) * .50)
            v = noise.noise(p * 95 + Vector((1, 7, 3))) * .6 + noise.noise(p * 31) * .5; top = .070 < p.y < .105 and p.z > -.075; return mix(q, (.08, .05, .035), clamp((v - .12) * 4.5) * .85 if top else clamp((v - .24) * 2.2) * .55)
        if k == 'flesh': return mix(mix(c_, (.30, .07, .11), clamp((noise.noise(p * 42) - .02) * 2.2) * .55), (.16, .19, .08), clamp((noise.noise(p * 30 + Vector((3, 3, 3))) - .10) * 3) * .5)
        return c_
    m = Euler((0, .42, 0), 'XYZ').to_matrix().transposed(); stood('jaw', turned(e, 0, .42, 0, (0, 0, 0), 1.0), lambda p, c_: paint(m @ p, c_), tex=2048, fs=2.0)

# ---------------- iron pliers, and what they were for ----------------
def pliers():
    rng = random.Random(6); IR = K('iron', 0x8a7a70); e = []; PV = .072
    for d, z0 in ((1, .0062), (-1, -.0062)):                                                      # one arm each: handle on side d, beak on the other
        c = Clay((-.095, -.245, -.030), (.095, .205, .030), .00165)
        c.add(Pa([(d * .0360, -.215, 0), (d * .0560, -.165, 0), (d * .0520, -.095, 0), (d * .0330, -.015, z0 * .4), (d * .0130, .042, z0), (0, PV, z0)], [.0084, .0096, .0098, .0100, .0108, .0125], 7, (1, 1, .80)), .004)
        c.add(Pa([(0, PV, z0), (-d * .0190, .098, z0 * .9), (-d * .0385, .126, z0 * .4), (-d * .0420, .150, 0), (-d * .0330, .170, 0)], [.0125, .0118, .0098, .0086, .0070], 7, (1, 1, 1)), .006)
        c.add(E((-d * .0315, .160, 0), (.0062, .0190, .0165), (0, 0, d * .16)), .006); c.add(Clay.field((-.022, PV - .022, -.02), (.022, PV + .022, .02), lambda x, y, z: np.maximum(np.sqrt(x * x + (y - PV) ** 2) - .0188, np.abs(z - z0) - .0052)), .004)
        for i in range(5): c.line([(-d * .0262, .146 + i * .0060, -.018), (-d * .0258, .146 + i * .0060, 0), (-d * .0262, .146 + i * .0060, .018)], .0013, -.0022, 3, False)
        c.cut(Clay.field((-.03, PV - .03, -.03), (.03, PV + .03, .03), lambda x, y, z: np.maximum(np.sqrt(x * x + (y - PV) ** 2) - .0205, (-(z) if z0 > 0 else z) * 1.0 + .0004 - .0 * x) if False else np.maximum(np.sqrt(x * x + (y - PV) ** 2) - .0205, np.where(z0 > 0, z - .0004, -z - .0004))), .001)
        c.rough(.022, .0012, 4 + d, 3); c.rough(.006, .0004, 7, 2); e.append((lump(c, 15000), IR))
        # the grip: a strip of old hide wound round it, tied off
        gp, _ = spline([(d * .0400, -.206, 0), (d * .0560, -.165, 0), (d * .0535, -.110, 0), (d * .0440, -.055, 0)], [0] * 4, 30); G = [Vector(q) for q in gp]; N = 17 * 24; pts = []
        for i in range(N + 1): u = i / N * (len(G) - 1); j = min(int(u), len(G) - 2); q = G[j].lerp(G[j + 1], u - j); t = (G[j + 1] - G[j]).normalized(); s = Vector((t.y, -t.x, 0)); a = i / 24 * math.tau; R_ = .0118 + .0008 * math.sin(i * .37); pts.append(q + s * math.cos(a) * R_ + Vector((0, 0, 1)) * math.sin(a) * R_ * .88)
        e.append((tube(pts, [.0059] * len(pts), 6, .62), K('leather', 0x5a2e1a))); b = pts[-1]; e.append((curl([b, b + Vector((d * .008, .002, .008)), b + Vector((d * .013, -.012, .011)), b + Vector((d * .011, -.030, .010))], [.0042, .0036, .0032, .0012], 8, .5), K('leather', 0x5a2e1a)))
        e.append((ball((d * .0345, -.219, 0), .0118, (1, 1, .85), 4), IR) if d > 0 else (loop((d * .0300, -.229, 0), .0135, .0042, (0, 0, 1), 48, 10), IR))
    for z, f in ((.0118, 1), (-.0118, -1)):                                                       # the rivet, hammered over
        e.append((aim(lathe([(.0001, -.0010), (.0118, -.0008), (.0124, .0012), (.0104, .0036), (.0060, .0052), (.0001, .0056)], 24), Vector((0, PV, z)), Vector((0, 0, f))), K('blackiron', 0x7c7470)))
    e.append((box((0, PV, .0168), (.0150, .0022, .0020), .6), K('blackiron', 0x2a2624)))
    k = .094; T0 = Vector((0, .1830, 0)); e += [(g_, c_) for g_, c_ in turned(tooth(0, 15000), 0, .35, math.pi, T0, k)]                # crown down in the beak, roots in the air
    f = Clay((-.050, .135, -.045), (.050, .265, .045), .0016)                                                                          # a scrap of gum still on it
    for i in range(15): a = i / 15 * math.tau; r = .0238; f.add(E((math.sin(a) * r * 1.02, .1860 + .0035 * math.sin(i * 2.3), math.cos(a) * r * .92), (.0070, .0052 + .003 * math.sin(i * 4.1) ** 2, .0052)), .004)
    f.add(Pa([(.0215, .188, .012), (.0290, .196, .017), (.0300, .208, .016)], [.0050, .0036, .0010]), .004); f.add(Pa([(-.020, .188, .014), (-.0250, .177, .021), (-.0225, .164, .0245)], [.0048, .0036, .0022]), .004); f.rough(.008, .0016, 3); e.append((lump(f, 6000), K('flesh', 0xa8323a)))
    BL = K('liquid', 0x8a0808); run = lambda pts, r: [(curl(pts, r, 10, 1, 6), BL), (ball(Vector(pts[-1]) + Vector((0, -r[-1] * .6, 0)), r[-1] * 1.30, (1, 1.35, 1), 3), BL)]
    e += run([(-.0215, .184, .0215), (-.0225, .168, .0235), (-.0265, .150, .0190), (-.0330, .131, .0135)], [.0022, .0026, .0024, .0030]) + run([(.0140, .182, .0265), (.0150, .164, .0275), (.0140, .146, .0275)], [.0024, .0022, .0032]) + run([(.0300, .172, .0165), (.0372, .150, .0100), (.0420, .134, .0085), (.0370, .110, .0125)], [.0018, .0024, .0020, .0028]) + run([(-.004, .186, .0275), (-.005, .176, .0285), (-.004, .168, .0290)], [.0018, .0020, .0026])
    def paint(p, c_):
        k = kind_of(c_)
        if k == 'iron': return mix(mix(c_, (.42, .17, .06), clamp((noise.noise(p * 22) + .5 * noise.noise(p * 80) + .16) * 1.9) * .85), (.30, .02, .02), clamp((p.y - .118) / .03) * clamp((noise.noise(p * 40) + .22) * 2.4) * .75)
        if k == 'bone': q = clamp((p.y - .178) / .022); return mix(mix(c_, (.66, .46, .24), q * .4), (.46, .03, .03), clamp(q * (noise.noise(p * 36) + .5 * noise.noise(p * 90) + .46) * 1.8) * .92)
        return c_
    relic('pliers', e, paint, fit=(.50, .485), tex=2048, fs=2.0)

# ---------------- the tinder box ----------------
@kind('flint', round=.0012)
def _(g):
    """knapped flint: dark glass with ripples, chalk left on the outside. A light tint is chalk"""
    P = g.P; w = g.addv(P, g.scale(g.noise3(P, 9, 2), .05)); n = g.noise(P, 12, 5, .6); n2 = g.noise(P, 120, 4); rip = g.sin(g.vor(w, 11) * 58) * .5 + .5; r, _g, _b = g.sep(g.tint); ch = g.ramp(r + (g.noise(P, 40, 4) - .5) * .30, .40, .50)
    a = g.scale(g.lin(0x3a3e46), .55 + .9 * n); a = g.mix(g.ramp(n, .56, .70) * .5, a, g.lin(0x7a7c80)); a = g.mix(g.edge * .75, a, g.lin(0xa9b0b8)); b = g.scale(g.lin(0xd8cfb8), .62 + .5 * n2); c = g.mix(ch, a, b); c = g.mix(g.cav * .7, c, g.lin(0x0c0a08))
    return c, .16 + n2 * .12 + ch * .62, 0.0, rip * .00016 * (1 - ch) + (n2 - .5) * .0016 * ch + (n - .5) * .002
def tinder():
    rng = random.Random(31); FL = -.2165; TIN = K('blackiron', 0x86807a); e, hot = [], []; O = Vector((-.004, FL, .022)); R_ = .092; H = .058
    prof = [(.0001, .0050), (R_ - .006, .0050), (R_ - .0036, .0080), (R_ - .0036, H - .004), (R_ - .0020, H + .0012), (R_ + .0014, H + .0010), (R_ + .0020, H - .0040), (R_, H - .0070), (R_, H * .60), (R_ + .0022, H * .56), (R_ + .0022, H * .48), (R_, H * .44), (R_, .0060), (R_ + .0024, .0040), (R_ + .0016, .0004), (R_ - .004, 0), (.0001, 0)]; e.append((lathe(prof, 56, c=tuple(O)), TIN))
    for i in range(24): a = i / 24 * math.tau; e.append((ball(O + Vector((math.sin(a) * (R_ + .0022), H * .52, math.cos(a) * (R_ + .0022))), .0026, (1, 1, 1), 2), BRZ))
    e.append((tube([O + Vector((math.cos(.6) * R_ * 1.0, y, math.sin(.6) * R_ * 1.0)) for y in (.006, .053)], [.0022, .0022], 6), mul(TIN, .8)))                                   # its soldered seam
    # the lid stands behind it, a bronze ring to lift it by
    lid = [(lathe([(.0001, -.0016), (R_ - .002, -.0016), (R_ + .0046, -.0026), (R_ + .0056, -.0130), (R_ + .0072, -.0136), (R_ + .0076, -.0010), (R_ + .0044, .0024), (R_ - .008, .0030), (R_ - .011, .0060), (R_ - .016, .0062), (R_ - .020, .0032), (.030, .0040), (.027, .0066), (.022, .0066), (.019, .0042), (.0001, .0044)], 56), TIN)]
    for i in range(16):
        a = i / 16 * math.tau; d = Vector((math.sin(a), 0, math.cos(a))); s = Vector((math.cos(a), 0, -math.sin(a))); l = (.030 if i % 2 else .040); lid.append((curl([d * .032 + Vector((0, .0040, 0)), d * (.032 + l * .35) + s * .0032 + Vector((0, .0050, 0)), d * (.032 + l * .70) - s * .0034 + Vector((0, .0050, 0)), d * (.032 + l) + Vector((0, .0036, 0))], [.0034, .0040, .0026, .0008], 8, .7), BRZ))    # tongues of flame round the middle
    lid += [(loop((0, .0160, 0), .0100, .0021, (.3, 0, 1), 36, 9), BRZ), (ball((0, .0072, 0), .0042, (1, 1, 1), 3), BRZ)]; e += turned(lid, 1.24, .10, -.10, (.018, FL + .1010, -.0800), 1.0)
    # what burns: scorched linen, bark and straw. The middle is alight
    y0 = FL + H; c = Clay((-.105, FL + .004, -.080), (.100, y0 + .045, .125), .0021); c.add(E((O.x, FL + .034, O.z), (R_ - .008, .022, R_ - .008)), .006)
    for i in range(46): a = rng.uniform(0, 6.28); d = rng.uniform(0, .070); r = rng.uniform(.008, .016); c.add(E((O.x + math.sin(a) * d, FL + .048 + (1 - d / .075) * .014 + rng.uniform(-.004, .005), O.z + math.cos(a) * d), (r, r * .62, r * .9), (rng.uniform(-.4, .4), rng.uniform(0, 3), rng.uniform(-.4, .4))), .0025)
    c.rough(.012, .0038, 3, 3); c.rough(.0045, .0012, 9, 2); CH = K('dirt', 0x241c18); e.append((lump(c, 15000), CH)); up = lambda x, z, l=0.0: Vector(c.snap((x, y0, z), (0, 1, 0), .06, l)); GL = lambda k: Tint((1.0, .22 + .5 * k, .02 + .22 * k), 'glow')
    for i in range(90):
        a = rng.uniform(0, 6.28); d = rng.uniform(.004, .078); L_ = rng.uniform(.016, .040); b = rng.uniform(0, 6.28); x, z = O.x + math.sin(a) * d, O.z + math.cos(a) * d; p = up(x, z, -.001); q = Vector((math.cos(b) * L_, rng.uniform(.002, .022), math.sin(b) * L_)); w = p + q
        if math.hypot(w.x - O.x, w.z - O.z) > R_ - .008 and w.y < y0 + .003: w = p + Vector((0, .018, 0)) + (O - p) * .25
        m = p.lerp(w, .55) + Vector((0, .006, 0)); near = max(0, 1 - d / .055); e.append((curl([p, m, w], [.0010, .0011, .0007], 6), K('hair', rng.choice((0xb8904a, 0xd0aa60, 0x8a6430)) if rng.random() > near * .8 else 0x2a1c12)))
        if rng.random() < .30 + near * .5: v = (w - m).normalized(); hot.append((curl([w - v * .0070, w - v * .003, w + v * .0006], [.0009, .0013, .0008], 6), GL(rng.uniform(.3, 1))))
    for i in range(70): a = rng.uniform(0, 6.28); d = abs(rng.gauss(0, .024)); p = up(O.x + .006 + math.sin(a) * d, O.z + .006 + math.cos(a) * d, .0002); r = rng.uniform(.0014, .0040) * (1.2 - d * 9 if d < .05 else .7); hot.append((ball(p, r, (1.25, .55, 1), 2), GL(max(0, 1 - d / .045) * rng.uniform(.6, 1))))
    # the flint stands in it, the steel leans on it: this is where they meet
    f = Clay((-.050, -.055, -.040), (.050, .085, .040), .0016); f.add(E((0, .010, 0), (.0270, .0600, .0210)), .004)
    for i in range(17): a = rng.uniform(0, 6.28); el = rng.uniform(-.5, .75); n_ = np.array([math.cos(el) * math.cos(a), math.sin(el) * .8, math.cos(el) * math.sin(a)]); off = rng.uniform(.72, .90); R0 = off * math.sqrt((n_[0] * .0270) ** 2 + (n_[1] * .0600) ** 2 + (n_[2] * .0210) ** 2); cc = n_ * (R0 + .030) + np.array([0, .010, 0]); f.cut(E(tuple(cc), .030), .0009)
    f.rough(.02, .0010, 2, 2); FT = Vector((.030, FL + .098, .024)); fl = turned([(lump(f, 9000), K('flint', 0x20242a))], .10, .5, -.26, FT, 1.0); e += fl
    S = Vector((.0090, FL + .1360, .0400)); a = Vector((-.0720, FL + H + .0040, .0720)); d = (S - a).normalized(); a, b = a - d * .012, S + d * .018; L_ = (b - a).length; n_ = d.cross(Vector((.55, .10, .83))).normalized(); m = n_.cross(d).normalized(); up_ = n_ if n_.y > 0 else -n_
    path = [a + d * L_ * .16 + up_ * .0300, a + d * L_ * .23 + up_ * .0350, a + d * L_ * .22 + up_ * .0440, a + d * L_ * .08 + up_ * .0420, a - d * .004 + up_ * .0260, a - d * .002 + up_ * .0080, a + d * L_ * .12, a + d * L_ * .5 - up_ * .0010, a + d * L_ * .88, b + d * .002 + up_ * .0080, b + d * .004 + up_ * .0260, b - d * L_ * .08 + up_ * .0420, b - d * L_ * .22 + up_ * .0440, b - d * L_ * .23 + up_ * .0350, b - d * L_ * .16 + up_ * .0300]
    e.append((strap(path, m * .0130, .0066, 9, .25, 14), K('steel', 0x9aa0a8)))
    sp = []
    for i in range(34): v = Vector((rng.gauss(-.10, .62), rng.gauss(.70, .50), rng.gauss(.50, .5))).normalized(); r0 = abs(rng.gauss(0, .011)); L2 = rng.uniform(.006, .026) * (1 if i % 4 else 1.7); p = S + v * r0; q = p + v * L2 + Vector((0, -L2 * L2 * 5, 0)); sp += [(curl([p, p.lerp(q, .5) + Vector((0, .0008, 0)), q], [.0002, .0008, .0002], 5), Tint((1, .74, .28) if i % 3 else (1, .90, .60), 'glow'))] + ([(ball(q + v * rng.uniform(.002, .008), rng.uniform(.0006, .0011), (1, 1, 1), 1), Tint((1, .86, .50), 'glow'))] if i % 3 == 0 else [])
    sp.append((ball(S, .0052, (1, 1, 1), 3), Tint((1, .97, .82), 'glow')))
    def paint(p, c_):
        k = kind_of(c_)
        if k == 'flint': return Tint((.62, .60, .55), k) if (noise.noise(p * 20 + Vector((2, 9, 4))) > .10 and p.y < FL + .122) or p.y > FL + .152 else c_
        if k == 'blackiron': return mix(mix(c_, (.36, .18, .08), clamp((noise.noise(p * 26) + .5 * noise.noise(p * 85) - .02) * 2) * .55), (.03, .028, .026), clamp((p.y - FL - .036) / .024) * clamp((noise.noise(p * 14) + .35) * 1.6) * .6 if p.z > -.06 else 0)
        if k == 'dirt': d = (Vector((p.x, 0, p.z)) - Vector((O.x + .006, 0, O.z + .006))).length; return mix(mix(c_, (.34, .30, .27), clamp((noise.noise(p * 60) - .08) * 3) * .6), (.55, .10, .02), clamp(1 - d / .050) * clamp((noise.noise(p * 55) + .3) * 1.8) * .8)
        return c_
    print('SAY strike', [round(v, 3) for v in S], flush=True); stood('tinder', e + hot, paint, extra={'spark': sp}, mid=(0, .006), tex=2048, fs=2.0, glow=1.5)

# ---------------- Hephaestus' forge ----------------
def forge():
    from relics_ares import edged
    rng = random.Random(44); FL = -.2165; SH = .088; e, hot = [], []; T_ = FL + SH
    # an oak stump
    R0 = lambda a, y: .0815 + .0030 * np.sin(a * 3 + 1) + .0022 * np.sin(a * 5) + .016 * np.clip((FL + .030 - y) / .030, 0, 1) ** 2 * (.55 + .45 * np.sin(a * 5 + 2)); c = Clay((-.110, FL - .008, -.110), (.110, T_ + .010, .110), .0020)
    c.add(Clay.field((-.11, FL - .006, -.11), (.11, T_ + .008, .11), lambda x, y, z: (lambda a, r: np.maximum(np.maximum(r - R0(a, y) - .0034 * np.abs(np.sin(a * 21 + 1.6 * np.sin(y * 60 + a * 3))) ** .6 + .0024, y - T_), FL - y))(np.arctan2(x, z), np.sqrt(x * x + z * z))), .001); c.rough(.009, .0020, 3, 3); c.cut(Clay.slab((0, T_ + .0199, 0), (.2, .020, .2), .001), .001); c.cut(Clay.slab((0, FL - .0199, 0), (.2, .020, .2), .001), .001)
    e += [(lump(c, 12000), K('wood', 0x54402e)), (lathe([(.0001, T_ - .002), (.0720, T_ - .002), (.0745, T_ - .0004), (.0735, T_ + .0008), (.0001, T_ + .0010)], 48), K('wood', 0xb08a58))]
    rb = lambda a: .0860 + .0030 * math.sin(a * 3 + 1) + .0022 * math.sin(a * 5); n = 96; sec = [(-.0010, -.0085), (.0030, -.0080), (.0036, 0), (.0030, .0080), (-.0010, .0085)]; vs = [V(math.sin(j / n * math.tau) * (rb(j / n * math.tau) + o), FL + .0620 + h, math.cos(j / n * math.tau) * (rb(j / n * math.tau) + o)) for j in range(n) for o, h in sec]; m_ = len(sec); e.append(((vs, [(j * m_ + i, j * m_ + (i + 1) % m_, (j + 1) % n * m_ + (i + 1) % m_, (j + 1) % n * m_ + i) for j in range(n) for i in range(m_)]), FE))
    for i in range(12): a = i / 12 * math.tau + .13; e.append((ball((math.sin(a) * (rb(a) + .0034), FL + .062, math.cos(a) * (rb(a) + .0034)), .0040, (1, 1, 1), 3), BRZ))
    # the anvil
    y0 = T_ + .0008; Sl = Clay.slab; c = Clay((-.145, y0 - .006, -.045), (.125, y0 + .100, .045), .00165); c.add(Sl((0, y0 + .0095, 0), (.0620, .0095, .0330), .0035), .001).add(Sl((0, y0 + .0200, 0), (.0480, .0080, .0250), .004), .010).add(Sl((0, y0 + .0360, 0), (.0310, .0200, .0180), .004), .016).add(Sl((.004, y0 + .0660, 0), (.0600, .0165, .0245), .0022), .012).add(Sl((.0800, y0 + .0725, 0), (.0290, .0100, .0235), .0020), .006).add(Sl((-.0590, y0 + .0640, 0), (.0100, .0130, .0200), .003), .004)
    c.add(Pa([(-.0600, y0 + .0630, 0), (-.0850, y0 + .0660, 0), (-.1100, y0 + .0720, 0), (-.1340, y0 + .0790, 0)], [.0170, .0148, .0095, .0024], 7), .008); c.cut(E((0, y0 - .003, 0), (.0300, .0095, .06)), .004); [c.cut(E((x, y0 + .040, d * .0400), (.0240, .0240, .0165)), .006) for d in (-1, 1) for x in (0,)]
    c.cut(Sl((.0985, y0 + .080, -.0110), (.0050, .02, .0050), .0008), .0008); c.cut(E((.0790, y0 + .080, -.0155), (.0028, .03, .0028)), .0008); TOP = y0 + .0825
    for x, z, r in ((.060, .0245, .004), (.030, .0250, .003), (-.040, .0245, .005), (.108, .0235, .004), (.012, -.0250, .004)): c.cut(E((x, TOP + .001, z), (r * 1.6, r * .6, r)), .002)
    c.rough(.020, .0007, 4, 3); c.rough(.006, .0003, 8, 2); e.append((lump(c, 17000), FE)); e += [(box((d * .0460, y0 + .0215, .0262), (.0030, .0030, .0040)), FE) for d in (-1, 1)]
    # a leaf-bladed sword across it, straight from the fire
    out = [(.0085, -.105, 1), (.0100, -.085, 1), (.0088, -.045, 1), (.0100, .000, 1), (.0136, .040, 1), (.0142, .062, .95), (.0110, .092, .8), (.0048, .114, .5), (.0004, .122, .1)]; o = [q for q in spline(out, [0] * len(out), 6)[0]]; bl = edged(o, .0052); bl = bl if isinstance(bl[0], tuple) and isinstance(bl[0][0], list) is False else bl
    dv = Vector((-.80, .0, .60)); ce = Vector((-.012, TOP + .0050, .004)); lay = lambda g_: (lambda s: ([V(*(ce + dv * T(v).y + s * T(v).x + Vector((0, 1, 0)) * T(v).z)) for v in g_[0]], g_[1]))(Vector((.60, 0, .80)))
    HOT = Tint((.50, .50, .50), 'glow'); hot.append((lay(bl), HOT)); e.append((lay(box((0, -.128, 0), (.0090, .0480, .0050))), FE)); e.append((lay(box((0, -.106, 0), (.0150, .0060, .0070))), FE))
    # the hammer, stood on its head at the heel
    c = Clay((-.030, -.004, -.050), (.030, .040, .050), .0014); c.add(Sl((0, .0165, .0200), (.0165, .0165, .0150), .0042), .001).add(Sl((0, .0165, 0), (.0140, .0145, .0230), .004), .004).add(Clay.field((-.02, -.002, -.046), (.02, .036, -.012), lambda x, y, z: np.maximum(np.maximum(np.abs(x) - .0145, np.abs(y - .0165) - np.clip(.0030 + (z + .044) * .40, .0020, .0145)), np.maximum(-.044 - z, z + .010)) * .85), .003)
    c.cut(Sl((0, .0165, .0385), (.03, .03, .0045), .001), .001); c.rough(.008, .0004, 3, 2); hp = Vector((.0860, TOP - .0012, .0030)); e += turned([(lump(c, 5000), K('blackiron', 0x7a8088)), (tube(spline([(0, .010, 0), (0, .036, 0), (.0010, .080, .0010), (.0030, .140, .0010), (.0020, .195, 0), (.0010, .212, 0)], [0] * 6, 6)[0], [float(v) for v in spline([(0, 0, 0)] * 6, [.0080, .0086, .0072, .0092, .0104, .0078], 6)[1]], 12, .80), K('wood', 0xa8763e)), (box((0, .2120, 0), (.0004, .0004, .0004)), K('wood', 0xa8763e))] + [(loop((0, .0375 + i * .0034, 0), .0094, .0022, (0, 1, 0), 30, 8, .84), K('leather', 0x4a2614)) for i in range(4)], 0, -.55, -.05, hp, 1.0)
    # scale and cinders round the foot
    for i in range(36):
        a = rng.uniform(0, 6.28); d = rng.uniform(.096, .124); r = rng.uniform(.0016, .0040); x, z = math.sin(a) * d, math.cos(a) * d * .96; e.append((blob((x, FL + r * .5, z), r, i, .3, 1.6, 2, (1.2, .7, 1)), K('dirt', 0x2a2422)))
        if rng.random() < .38: hot.append((ball((x, FL + r * .75, z), r * .62, (1.2, .8, 1), 2), Tint((1, .30, .04), 'glow')))
    for x, z in ((.044, .046), (-.050, .040), (.020, .062), (-.062, -.012), (-.026, .058)): hot.append((ball((x, T_ + .0022, z), .0020, (1.3, .7, 1), 2), Tint((1, .34, .05), 'glow')))
    HEAT = [(0, (.10, .030, .026)), (.25, (.42, .045, .012)), (.50, (.92, .20, .022)), (.78, (1, .50, .08)), (1, (1, .84, .40))]
    def gp(P, N, C):
        s = (P - np.array(ce)) @ np.array(dv); w = np.abs((P - np.array(ce)) @ np.array((.60, 0, .80))); t = np.clip((s + .098) / .120, 0, 1) - np.clip((s - .070) / .05, 0, 1) * .16 - w / .014 * .10; on = np.abs(C[:, 0] - .5) < .02; n = np.array([noise.noise(Vector(p) * 60) for p in P.tolist()], np.float32); q = ramp3(np.clip(t + n * .12, 0, 1), HEAT) * (.80 + .28 * np.clip(N[:, 2:] * .5 + N[:, 1:2] * .6, -.4, 1)); return np.where(on[:, None], q, C)
    def paint(p, c_):
        k = kind_of(c_)
        if k == 'blackiron': return mix(mix(c_, (.80, .82, .86), clamp((p.y - TOP + .0030) / .002) * .75 if p.y < TOP + .001 else 0), (.34, .16, .07), clamp((noise.noise(p * 30) + .5 * noise.noise(p * 90) - .10) * 2.2) * .45)
        if k == 'wood' and abs(p.y - T_) < .002 and p.x ** 2 + p.z ** 2 < .0056: r = math.hypot(p.x - .008, p.z + .004) + .0035 * noise.noise(p * 22); return mix(mix(c_, (.24, .14, .07), (.5 + .5 * math.sin(r * 1050)) ** 2 * .62), (.05, .035, .025), clamp((noise.noise(p * 34 + Vector((2, 0, 5))) - .10) * 4) * .7)
        return c_
    print('SAY heat at', [round(v, 3) for v in ce + dv * .04], flush=True); stood('forge', e + hot, paint, mid=(-.004, .004), tex=2048, fs=2.0, glow=1.5, gpaint=gp)

def build(part): kit.OPT['jpg'] = (85, 80, 84); globals()[part]()          # these came last, and the whole game has to stay under 400 MB
