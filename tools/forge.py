# The anvil where two relics become one, its hammer, and the soul who walks in once Hades has lost his chair.
#   forge: an anvil on an oak stump, a brazier of coals beside it. It stands at the origin on y 0, we look at it from +z, the middle of its face is at (0, TOP, 0)
#   forge_hammer: the middle of its striking face is the origin, the head goes up, the handle comes towards us (+z). GRIP is the end of the handle
#   soul / soul_hood: a hooded shade, front at +z, feet hidden so that it can glide. The hood turns round (0, NECK, 0)
from kit import *
from shapes import *
from symbols import lump
from room import slab_at
from relics_more import GREEK, put, frame, around
from relics_more2 import rivet
from relics_cursed import coin
E, Pa, Sl, Fi = Clay.ell, Clay.path, Clay.slab, Clay.field
AU, OLD, BRZ, FE, ST = K('gold', 0xecae38), K('oldgold', 0xb98a34), K('bronze', 0xb47a38), K('blackiron', 0x646a74), K('steel', 0xa8b0bc)
TOP, GRIP, NECK = .800, (0, .075, .520), 1.50

def forge():
    rng = random.Random(5); e = [(slab_at((-.10, .022, 0), (1.34, .046, .74), seed=77, n=16, rnd=.014, rough=.006, chips=9, deep=.05), K('stone', 0x6c6258))]; g0 = .045; top = .505
    # the stump: a length of oak with its bark on, sawn flat, an iron tyre shrunk round it
    bark = lambda a, y: .232 * (1 + .055 * math.sin(a * 2 + .6) + .035 * math.sin(a * 5 + 2)) + .050 * (1 - (y - g0) / (top - g0)) ** 3 * (1 + .5 * math.sin(a * 4)) + .010 * abs(noise.noise(Vector((math.sin(a) * 11, math.cos(a) * 11, y * 3.2)))) * 2 - .011 * max(0, 1 - abs(noise.noise(Vector((math.sin(a) * 15 + 4, math.cos(a) * 15, y * 3.6)))) / .11) ** 1.5 - .004 * max(0, 1 - abs(noise.noise(Vector((math.sin(a) * 34, math.cos(a) * 34, y * 9)))) / .10)
    def log(t, a):
        if t < .80: y = g0 + (top - .006 - g0) * t / .80; r = bark(a, y)
        else: k = (t - .80) / .20; y = top + .0016 * math.sin(k * 60) * (1 - k) - .004 * max(0, 1 - k * 9); r = (bark(a, top) - .014 - .004 * (k > .0)) * max(.0005, 1 - k)
        return Vector((math.sin(a) * r, y, math.cos(a) * r * .94))
    e.append((loft(log, 130, 260), K('wood', 0x7a5230)))
    for y, h in ((.428, .034), (.135, .030)):
        ring = lambda a, o, y=y: Vector((math.sin(a) * (.232 * (1 + .055 * math.sin(a * 2 + .6) + .035 * math.sin(a * 5 + 2)) + .050 * (1 - (y - g0) / (top - g0)) ** 3 * (1 + .5 * math.sin(a * 4)) + .012 + o), y, 0)) + Vector((0, 0, math.cos(a) * .94 * (.232 * (1 + .055 * math.sin(a * 2 + .6) + .035 * math.sin(a * 5 + 2)) + .050 * (1 - (y - g0) / (top - g0)) ** 3 * (1 + .5 * math.sin(a * 4)) + .012 + o)))
        e.append((strap([ring(a, .002) for a in np.linspace(0, math.tau, 61)], (0, h, 0), .0070, 3, .3), FE)); e += [rivet(ring(a, .0065), Vector((math.sin(a), 0, math.cos(a))), .0085, FE) for a in np.arange(9) / 9 * math.tau + .25]
    # the anvil: feet, waist, body, a horn on the left and a heel with its two holes on the right
    y0, yt = top - .002, TOP - .016; lo, hi = (-.390, y0 - .006, -.150), (.262, yt + .030, .150); c = Clay(lo, hi, .0042); H = yt - y0
    wx = lambda y: np.interp(y, [y0, y0 + .030, y0 + .060, y0 + .115, y0 + .165, y0 + .205, yt], [.165, .160, .112, .090, .108, .150, .158]); wz = lambda y: np.interp(y, [y0, y0 + .030, y0 + .060, y0 + .115, y0 + .165, y0 + .205, yt], [.118, .113, .074, .056, .060, .064, .064])
    c.add(Fi(lo, hi, lambda x, y, z: np.maximum(np.maximum(np.maximum(np.abs(x - .004) - wx(y), np.abs(z) - wz(y)), y - yt), y0 - y) * .8), .002); c.soften(3)
    c.cut(Sl((0, y0 - .010, .130), (.062, .034, .060), .012), .012).cut(Sl((0, y0 - .010, -.130), (.062, .034, .060), .012), .012)                                                                          # hollows between the feet
    c.add(Sl((.168, yt - .026, 0), (.066, .026, .060), .004), .012); c.add(Sl((-.170, yt - .034, 0), (.032, .024, .052), .004), .010)                                                                            # the heel, and the step before the horn
    c.add(Pa([(-.150, yt - .050, 0), (-.215, yt - .044, 0), (-.285, yt - .028, 0), (-.345, yt - .012, 0), (-.374, yt - .004, 0)], [.056, .051, .037, .019, .006], 8, (1, .86, 1)), .016)
    c.add(E((.190, yt - .058, 0), (.060, .030, .046)), .030)
    for d in (-1, 1):                                                                                                                                                                                         # his name on both sides
        word = 'HFAISTOS'; s = .0200
        for i, ch in enumerate(word):
            if ch not in GREEK: continue
            ox = (i - (len(word) - 1) / 2) * s * 1.55
            for st_ in GREEK[ch]: pts = [c.snap(((ox + (x - .5) * s) * d, yt - .032 + (.5 - y) * s * 1.5, 0), (0, 0, d), .2) for x, y in st_]; c.line(pts, .0046, -.0085, 1 if len(pts) < 8 else 2, False)
    for i in range(34): a, yy = rng.uniform(-.14, .14), rng.uniform(y0 + .03, yt); d = rng.choice((-1, 1)); p = c.snap((a, yy, 0), (0, 0, d), .2); c.push(p, (rng.uniform(.006, .016),) * 3, -rng.uniform(.0005, .0014))
    c.rough(.05, .0009, 4, 4); c.cut(Sl((0, y0 - .05, 0), (.5, .05, .5), .001), .001); e.append((lump(c, 26000), FE))
    f = Clay((-.150, yt - .006, -.072), (.240, TOP + .006, .072), .0026); f.add(Sl((.045, (yt + TOP) / 2 - .002, 0), (.186, (TOP - yt) / 2 + .002, .0650), .0035), .001); f.cut(Sl((.186, TOP, .006), (.0110, .05, .0110), .001), .001); f.cut(Pa([(.214, TOP - .05, .030), (.214, TOP + .05, .030)], [.0062, .0062]), .001)
    for i in range(30): f.push((rng.uniform(-.13, .17), TOP, rng.uniform(-.058, .058)), (rng.uniform(.006, .018), .006, rng.uniform(.006, .018)), -rng.uniform(.0006, .0018))
    for i in range(9): s = rng.choice((-1, 1)); f.cut(E((rng.uniform(-.12, .20), TOP, s * .066), (rng.uniform(.004, .010), .004, .004)), .002)
    f.rough(.03, .0005, 3, 3); e.append((lump(f, 9000), ST))
    for a, x, z in ((.5, .150, .095), (-.5, -.150, .095), (.5, -.150, -.095), (-.5, .150, -.095)):                                                                                                                                                  # staples hold it down
        e.append((curl([(x + .018, y0 - .010, z + (.030 if z > 0 else -.030)), (x + .016, y0 + .036, z + (.022 if z > 0 else -.022)), (x, y0 + .040, z), (x - .014, y0 + .036, z * .9)], [.0075] * 4, 8, 1, 5), FE))
    # the brazier, on three bronze legs, full of coals
    B = Vector((-.545, 0, -.03)); yb = .545; bowl = [(.001, yb - .130), (.060, yb - .124), (.110, yb - .098), (.146, yb - .050), (.158, yb - .006), (.172, yb + .004), (.178, yb + .014), (.170, yb + .020), (.158, yb + .014), (.146, yb + .004), (.134, yb - .030), (.090, yb - .060), (.001, yb - .070)]
    e.append((vessel(bowl[::-1], BRZ, 70, 96)[0], BRZ)) if False else e.append(vessel(bowl[::-1], BRZ, 70, 96)); e += turned([around((0, yb - .030, 0), .1535, .0042, OLD, 90), around((0, yb - .064, 0), .1390, .0034, OLD, 90)], 0, 0, 0, tuple(B)); e[-3] = (turned([e[-3]], 0, 0, 0, tuple(B))[0])
    e += turned([rivet((math.sin(a) * .1490, yb - .047, math.cos(a) * .1490), (math.sin(a), -.2, math.cos(a)), .0062, AU) for a in np.arange(24) / 24 * math.tau], 0, 0, 0, tuple(B))
    for a in (.35, .35 + math.tau / 3, .35 - math.tau / 3):
        o = Vector((math.sin(a), 0, math.cos(a))); s = Vector((o.z, 0, -o.x)); at = lambda r, y: B + o * r + Vector((0, y, 0)); e.append((curl([at(.118, yb - .082), at(.158, yb - .110), at(.150, yb - .200), at(.118, yb - .310), at(.120, .140), at(.150, .088)], [.0190, .0230, .0165, .0120, .0125, .0170], 12, .85, 7), BRZ)); e.append((ball(at(.168, .070), .026, (1, .82, 1), 3), BRZ))
        for j in (-1, 0, 1): e.append((curl([at(.172, .082) + s * j * .012, at(.196, .078) + s * j * .0165, at(.206, .054) + s * j * .0185], [.0105, .0100, .0060], 8, 1, 5), BRZ)); e.append((curl([at(.204, .060) + s * j * .0185, at(.214, .054) + s * j * .0190, at(.216, .047) + s * j * .0190], [.0042, .0034, .0006], 6, 1, 4), OLD))       # a lion's foot
        e.append((put(ball((0, 0, 0), 1, sub=3), at(.176, yb - .112), s * .019, (0, .024, 0), o * .012), OLD))
    for i in range(3): a = .35 + (i + .5) * math.tau / 3; a2 = a + math.pi / 3; p, q = [B + Vector((math.sin(b) * .122, .215, math.cos(b) * .122)) for b in (.35 + i * math.tau / 3, .35 + (i + 1) * math.tau / 3)]; e.append((curl([p, (p + q) / 2 * 1.0 + (B - (p + q) / 2) * .35 * Vector((1, 0, 1)).length * 0 + Vector((0, .010, 0)), q], [.0062] * 3, 8), BRZ))
    HOT = Tint((1.0, .40, .07), 'glow'); hy = lambda r: yb - .008 + .026 * (1 - (r / .145) ** 2); hot = [(loft(lambda t, a: B + Vector((math.sin(a) * .140 * max(.002, t), hy(.140 * t) - .016 + .006 * noise.noise(Vector((math.sin(a) * t * 9, math.cos(a) * t * 9, 1))), math.cos(a) * .140 * max(.002, t))), 16, 48), HOT)]
    for i in range(88): a, r = i * 2.39996, .140 * math.sqrt((i + .5) / 88); q = rng.uniform(.013, .023); e.append((blob(tuple(B + Vector((math.sin(a) * r, hy(r) - .004 + rng.uniform(-.005, .006), math.cos(a) * r))), q, i, .34, 2.4, 2, (rng.uniform(.9, 1.4), rng.uniform(.6, .9), rng.uniform(.8, 1.2))), K('dirt', rng.choice((0x241a16, 0x2c201a, 0x1a1412))))) if i % 4 else hot.append((blob(tuple(B + Vector((math.sin(a) * r, hy(r) - .003, math.cos(a) * r))), q * .95, i, .30, 2.4, 2, (1.2, .8, 1)), HOT))
    for s in (-1, 1):                                                                                                                                                                                         # tongs left in the fire
        e.append((curl([B + Vector((-.030 + s * .006, yb + .010, .018)), B + Vector((-.075 + s * .010, yb + .040, .070)), B + Vector((-.110 - s * .004, yb + .062, .120)), B + Vector((-.158 - s * .016, yb + .078, .196)), B + Vector((-.205 - s * .022, yb + .084, .268))], [.0075, .0070, .0078, .0066, .0070], 9, .8, 6), FE))
    e.append(rivet(B + Vector((-.110, yb + .070, .120)), (0, 1, 0), .0095, ST))
    def paint(p, c_):
        k = kind_of(c_)
        if k == 'wood':
            if p.y > top - .009: r = math.hypot(p.x - .012, p.z / .94 + .018) + .006 * noise.noise(p * 9); ring_ = .5 + .5 * math.sin(r * 520); return mix(mix(K('wood', 0xb08350), (.36, .22, .11), ring_ * .45), (.13, .08, .05), clamp(noise.noise(p * 13) * .9 + (r > .205) * .5))
            return mix(c_, (.16, .11, .075), clamp(.5 + noise.noise(Vector((p.x * 9, p.y * 3, p.z * 9))) * .9))
        if k == 'glow': return mix(c_, (1.0, .74, .26), clamp(.35 + noise.noise(p * 22) * 1.3))
        if k == 'dirt' and p.y > .4: return mix(c_, (.62, .58, .55), clamp(noise.noise(p * 30) * 1.4 - .15) * .6)                                                                                                    # ash
        return c_
    print('SAY forge top %.3f' % TOP); make('forge', [(g, c_) for g, c_ in e] + hot, paint, tex=2048, fs=1.0, glow=1.5)

def hammer():
    """a smith's cross peen hammer, iron bound in bronze"""
    rng = random.Random(8); h = .165; c = Clay((-.052, -.006, -.052), (.052, h + .006, .052), .0016)
    c.add(Fi((-.05, -.006, -.05), (.05, h + .006, .05), lambda x, y, z: np.maximum(np.maximum(np.maximum(np.abs(x), np.abs(z)), (np.abs(x) + np.abs(z)) * .7071 * 1.02) - np.interp(y, [0, .006, .030, .046, .058, .096, .108, h], [.0300, .0345, .0345, .0270, .0290, .0290, .0265, .0265]), np.maximum(-y, y - h)) * .85), .001)
    c.cut(Fi((-.05, .10, -.05), (.05, h + .006, .05), lambda x, y, z: np.minimum((h + .004 - y) * .46 + .003 - z, (h + .004 - y) * .46 + .003 + z)), .002); c.soften(1)
    for i in range(22): a = rng.choice((0, 1, 2, 3)) * math.pi / 2; d = Vector((math.sin(a), 0, math.cos(a))); s = Vector((d.z, 0, -d.x)); p = c.snap(Vector((0, rng.uniform(.008, .12), 0)) + s * rng.uniform(-.018, .018), d, .08); c.push(p, (rng.uniform(.004, .009),) * 3, -rng.uniform(.0006, .0016))
    for i in range(12): a = rng.uniform(0, math.tau); c.cut(E((math.sin(a) * .0325, .000, math.cos(a) * .0325), (.0045, .003, .0045)), .002)
    c.rough(.024, .0007, 3, 3); e = [(lump(c, 15000), K('iron', 0x8a909a))]; y = .077
    for yy in (.0540, .1000): q = Clay((-.036, yy - .010, -.036), (.036, yy + .010, .036), .0014); q.add(Fi((-.036, yy - .01, -.036), (.036, yy + .01, .036), lambda x, yv, z: np.maximum(np.maximum(np.maximum(np.abs(x), np.abs(z)), (np.abs(x) + np.abs(z)) * .7071 * 1.02) - .0322, np.abs(yv - yy) - .0052) * .85), .001); q.soften(1); e.append((lump(q, 3000), BRZ))
    for s in (-1, 1):                                                                                                                                                                                         # a flame in bronze on each cheek
        fl = [(0, -.014), (.0085, -.008), (.0100, .000), (.0058, .0060), (.0050, .0015), (.0010, .0080), (.0022, .0165), (-.0050, .0085), (-.0060, .0020), (-.0092, .0060), (-.0098, -.004), (-.0070, -.0105)]; e.append((put(plate(fl, .0026, 0), (s * .0288, y, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0)), AU))
    gp = Vector(GRIP); path = [Vector((0, y, -.040)), Vector((0, y, .030)), Vector((0, y - .002, .150)), Vector((0, y - .001, .300)), Vector((0, y, .440)), gp + Vector((0, 0, .004))]; e.append((curl(path, [.0140, .0142, .0132, .0146, .0158, .0140], 18, 1.22, 9), K('wood', 0x7a4a24))); e.append((put(tube([(0, 0, 0), (0, 0, .007)], [.0125, .0105], 12), (0, y, -.046), (1, 0, 0), (0, 1, 0), (0, 0, 1)), ST))
    k = 0
    z = .335
    while z < .490: e.append((loop((0, y - .0006, z), .0178, .0052, (.10 * math.sin(k * 1.7), .14, 1), 30, 8), K('leather', (0x5a2a18, 0x6a3420, 0x4c2214)[k % 3]))); z += .0084; k += 1
    e += [(loop((0, y, q), .0172, .0040, (0, 0, 1), 36, 8), BRZ) for q in (.328, .498)]; e.append((ball((0, y, .519), .0190, (1, 1.15, .7), 4), BRZ))
    make('forge_hammer', e, None, tex=1024, fs=1.5)

# ---------------- a soul on its way in ----------------
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
WOOL = K('cloth', 0x6a6258)
def soul():
    lo, hi = (-.46, -.008, -.52), (.46, 1.56, .46); c = Clay(lo, hi, .0062); X, Y, Z = c.ax[0][:, None, None], c.ax[1][None, :, None], c.ax[2][None, None, :]; rng = random.Random(3)
    c.add(E((0, 1.17, -.005), (.178, .26, .118)), .02).add(Pa([(-.190, 1.352, -.012), (-.095, 1.398, -.022), (0, 1.420, -.026), (.095, 1.398, -.022), (.190, 1.352, -.012)], [.068, .070, .080, .070, .068], 6), .06)
    R = lambda y: np.interp(y, [0, .10, .30, .60, .90, 1.10, 1.25], [.345, .318, .282, .252, .226, .195, .15]); c.add(Fi(lo, (.46, 1.25, .46), lambda x, y, z: np.maximum(np.hypot(x, (z + .020 * sm(-y, -.5, 0)) / .80) - R(y), np.maximum(-y, y - 1.22)) * .8), .06)
    c.add(E((0, .0, -.20), (.300, .060, .26)), .07)                                                                                                                                                             # it trails on the floor behind
    for d in (-1, 1): c.add(Pa([(d * .212, 1.340, -.014), (d * .262, 1.190, -.012), (d * .276, 1.050, .030), (d * .205, 1.012, .135), (d * .080, 1.030, .196), (d * .012, 1.040, .206)], [.064, .066, .070, .074, .078, .074], 6, (1, 1.12, 1)), .045)           # arms folded, each hand up the other sleeve
    for d in (-1, 1): c.add(Pa([(d * .190, .985, .150), (d * .105, .930, .190), (d * .030, .900, .200)], [.040, .058, .040], 6, (.7, 1.6, .6)), .05)                                                                     # the cuffs hang
    n = cloud_noise(c.D.shape, .0062 / .20, 3, 2); a = np.arctan2(X, Z + .02); s = np.abs(np.sin(a * 6.5 + n * .75 + .5)) ** .7; s2 = np.sin(a * 21 + n * 1.6 + Y * 1); low = sm(-Y, -.98, -.50); c.D = c.D + low * (.034 * (.60 - s) + .0050 * s2)
    front = lambda pts, d=1: [c.snap((x, y, 0), (0, 0, d), .6) for x, y in pts]
    for k in range(7): u = k / 6; x0 = -.185 + .05 * u; c.line(front([(x0, 1.390 - .012 * k), (-.06 + .03 * u, 1.300 - .024 * k), (.080 + .03 * u, 1.190 - .022 * k), (.200, 1.110 - .014 * k)]), .0110 + .004 * rng.random(), (.0130 if k % 2 else -.0180), 6)           # the cloak is thrown over one shoulder
    for k in range(7): u = k / 6; c.line(front([(-.17 + .34 * u, 1.36 + .03 * math.sin(u * math.pi)), (-.15 + .30 * u, 1.15), (-.19 + .38 * u, .90), (-.22 + .44 * u, .62)], -1), .0150, (.0120 if k % 2 else -.0190), 6)
    for d in (-1, 1):
        for x0, y0, x1, y1, h in ((.285, 1.120, .215, 1.060, -.0130), (.290, 1.080, .225, 1.020, .0100), (.270, 1.030, .190, .965, -.0130), (.170, 1.085, .140, .945, -.0110), (.110, 1.100, .085, .955, .0090), (.060, 1.105, .045, .965, -.0110)): c.line([c.snap((d * (x0 + (x1 - x0) * u), y0 + (y1 - y0) * u, 0), (0, 0, 1), .6) for u in np.linspace(0, 1, 6)], .0120, h, 4)
    c.add(Pa([(math.sin(q) * .112, 1.446 + .030 * math.cos(q + math.pi) + .006 * math.sin(q * 5), -.018 + math.cos(q) * .104) for q in np.linspace(0, math.tau, 17)], [.036 + .005 * math.sin(k * 2.3) for k in range(17)], 3), .030)                                # a thick cowl the hood turns in
    c.add(Pa([(math.sin(q) * .134, 1.404 - .030 * math.cos(q) + .007 * math.sin(q * 4 + 1), -.012 + math.cos(q) * .124) for q in np.linspace(0, math.tau, 17)], [.030 + .005 * math.sin(k * 1.7) for k in range(17)], 3), .022); c.cut(E((0, 1.50, -.018), (.090, .060, .082)), .012)
    hemy = .016 + .030 * np.abs(np.sin(a * 9 + n * 2)) * (Z > -.1) * 1.0; c.cut(Fi(lo, (.46, .09, .46), lambda x, y, z: (y - (.006 + .020 * np.clip(np.sin(np.arctan2(x, z) * 17) * .6 + np.sin(np.arctan2(x, z) * 7 + 1) * .7 - .55, 0, 1) * (z > -.15))) * .7), .006)                                                     # worn ragged at the bottom
    c.rough(.045, .0022, 2, 4); c.D = np.maximum(c.D, .003 - Y).astype(np.float32)
    def paint(p, k):
        f = clamp(1 - p.y / .34); w = noise.noise(p * 7); q = mix(k, (.30, .27, .24), clamp(w * .8)); q = mix(q, (.20, .165, .135), f * .75); return q
    e = [(lump(c, 46000), WOOL)]
    X_, Y_, N_ = frame((-.45, .10, 1)); q = Vector(c.snap((-.112, 1.318, 0), (0, 0, 1), .5)) ; e += [(put(facing([(.001, .012), (.012, .012), (.017, .008), (.021, .011), (.026, .006), (.026, -.004), (.001, -.004)][::-1], 40), q, X_, Y_, N_), OLD), (put(ball((0, 0, 0), 1, sub=3), q + N_ * .011, X_ * .0085, Y_ * .0085, N_ * .005), K('gem', 0x7a1420))]           # the brooch
    make('soul', e, paint, tex=2048, fs=1.1)
def hood():
    lo, hi = (-.20, 1.42, -.24), (.20, 1.86, .24); c = Clay(lo, hi, .0034); X, Y, Z = c.ax[0][:, None, None], c.ax[1][None, :, None], c.ax[2][None, None, :]
    c.add(E((0, 1.628, -.028), (.126, .160, .146)), .01).add(E((0, 1.535, -.014), (.112, .090, .112)), .05).add(Pa([(0, 1.768, -.080), (0, 1.786, .0), (0, 1.762, .082), (0, 1.735, .130)], [.040, .046, .040, .026], 6), .06).add(E((0, 1.590, -.120), (.070, .090, .060)), .06)
    a = np.arctan2(X, Z + .03); c.D = c.D + .0045 * np.sin(a * 9 + Y * 16) * sm(-Z, -.10, .04) * sm(-Y, -1.72, -1.60)
    for d in (-1, 1):
        for k in range(5): u = k / 4; c.line([c.snap((d * .05, y, z), (d, 0, 0), .3) for y, z in ((1.772 - .012 * k, .070 - .040 * u), (1.700, .030 - .055 * u), (1.620, .010 - .050 * u), (1.540, .030 - .050 * u), (1.485, .050 - .05 * u))], .0095, .0080 if k % 2 else -.0120, 6)
    w = lambda y: np.interp(y, [1.44, 1.47, 1.52, 1.58, 1.64, 1.69, 1.725, 1.745, 1.76], [-.02, .030, .064, .080, .083, .072, .048, .020, -.02]); o = np.abs(X) - w(Y[0, :, 0])[None, :, None]; c.D = c.D - sm(Z, .0, .05) * .0090 * np.exp(-((o - .010) / .0095) ** 2)                # the opening has a rolled edge
    c.cut(Fi((lo[0], 1.44, -.02), (hi[0], 1.77, hi[2]), lambda x, y, z: np.maximum(np.abs(x) - w(y), -.004 - z) * .8), .004); c.cut(E((0, 1.612, -.006), (.099, .132, .112)), .010); c.rough(.03, .0011, 2, 3); e = [(lump(c, 22000), WOOL)]
    h = Clay((-.10, 1.46, -.11), (.10, 1.75, .13), .0026); h.add(E((0, 1.628, -.014), (.074, .098, .088)), .01).add(E((0, 1.560, .012), (.052, .062, .062)), .03).add(Pa([(0, 1.645, .070), (0, 1.612, .086), (0, 1.592, .094)], [.010, .012, .015], 5), .014).add(E((0, 1.520, .046), (.026, .020, .024)), .02).add(E((0, 1.557, .068), (.024, .012, .016)), .012).add(Pa([(0, 1.56, -.03), (0, 1.47, -.03)], [.050, .052]), .03)
    for d in (-1, 1): h.push((d * .032, 1.622, .080), (.022, .016, .025), -.014); h.add(Pa([(d * .010, 1.650, .074), (d * .036, 1.655, .068), (d * .058, 1.642, .046)], [.009, .010, .008], 5), .012); h.push((d * .045, 1.575, .050), (.022, .028, .03), -.008); h.add(E((d * .050, 1.600, .046), (.016, .012, .016)), .014)
    h.line([(x, 1.5585 - 3 * x * x, h.snap((x, 1.5585, 0), (0, 0, 1), .2)[2]) for x in np.linspace(-.021, .021, 7)], .0030, -.0055, 2); h.rough(.02, .0006, 3, 2); e.append((lump(h, 15000), K('deadskin', 0x6e6a62)))
    for d in (-1, 1): p = Vector(h.snap((d * .032, 1.624, 0), (0, 0, 1), .2)); X_, Y_, N_ = frame((d * .22, .06, 1)); e.append((put(coin(.0180, .0022), p + N_ * .0052, X_, N_, Y_ * -1), AU))                                                                                            # his fare, one on each eye
    make('soul_hood', e, lambda p, k: mix(k, (.10, .09, .085), clamp((.075 - p.z) * 14) * .8) if kind_of(k) == 'deadskin' else mix(k, (.30, .27, .24), clamp(noise.noise(p * 9) * .8)), tex=1024, fs=1.2)

def build(part): {'forge': forge, 'hammer': hammer, 'soul': soul, 'hood': hood}[part]()
