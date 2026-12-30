# Artemis' relics: silver quiver, moon arrow, hunter's mark, stag antlers, full moon.
import kit
from kit import *
from shapes import *
from symbols import lump, hoopish

AG, AG2, AU, LEA, DARK = K('silver', 0xdfe6ee), K('silver', 0x97a4b8), K('gold', 0xf0b23a), K('leather', 0x8a5228), K('leather', 0x432512)
MINT, MOSS, CREAM, SHAFT = K('feather', 0x63d089), K('feather', 0x2f8a50), K('feather', 0xf6f0dc), K('wood', 0xb8834a)
circ = lambda c, r, th, col, n=64, s=8: (tube([(c[0] + math.cos(k / n * math.tau) * r, c[1], c[2] + math.sin(k / n * math.tau) * r) for k in range(n + 1)], [th] * (n + 1), s), col)

def crescent(r, thick, open_=.9, n=64, turn=0.0, z=0.0, flat=.6):
    """tapering moon horn, open at the top"""
    pts, rad = [], []
    for i in range(n + 1): t = i / n; a = math.pi / 2 + open_ + t * (math.tau - 2 * open_) + turn; pts.append((math.cos(a) * r, math.sin(a) * r, z)); rad.append(max(.0010, thick * math.sin(math.pi * t) ** .75))
    return tube(pts, rad, 14, flat)
def rim(r, thick, open_, th, side, n=90, lift=0.0):
    """a wire along the outer (1) or inner (-1) edge of that crescent, meeting it at the tips"""
    pts = []
    for i in range(n + 1): t = i / n; a = math.pi / 2 + open_ + t * (math.tau - 2 * open_); q = r + side * (thick * math.sin(math.pi * t) ** .75 + lift * math.sin(math.pi * t) ** .3); pts.append((math.cos(a) * q, math.sin(a) * q, 0))
    return tube(pts, [th * (.35 + .65 * math.sin(math.pi * i / n) ** .35) for i in range(n + 1)], 10)
def fletch(y0, y1, w, cols, turn=0.0):
    """three real feather vanes round a shaft, nock at y1"""
    out = []; h = y1 - y0
    for i in range(3):
        a = turn + i / 3 * math.tau; d = Vector((math.sin(a), 0, math.cos(a))); f = Vector((math.cos(a), 0, -math.sin(a)))
        def top(u, v, d=d, f=f): x = w * v * min(1, u / .5) ** .6 * (1 if u < .82 else 1 - ((u - .82) / .18) ** 2 * .55); return Vector((0, y0 + h * (u + .10 * v * (1 - u)), 0)) + d * (.0025 + x) + f * .0014 * math.sin(u * 11 + v * 5) * v
        out.append((grid_shell(top, 26, 8, .0013), cols[i % len(cols)]))
    return out
def arrow_tail(top, x, z, lean, cols, turn, rng):
    p = [(tube([(0, -.20, 0), (0, top - .060, 0)], [.0048, .0046], 10), SHAFT)]; p += [(tube([(0, top - .064, 0), (0, top - .050, 0)], [.0058, .0060], 10), AU), (curl([(0, top - .050, -.0035), (0, top - .040, -.0040)], [.0024, .0018], 6), AU), (curl([(0, top - .050, .0035), (0, top - .040, .0040)], [.0024, .0018], 6), AU)]
    p += [(tube([(math.cos(a) * .0052, y + a * .0006, math.sin(a) * .0052) for a in np.linspace(0, math.tau * 3, 40)], [.0011] * 40, 5), K('rope', 0xd23a2a)) for y in (top - .166, top - .078)]; p += fletch(top - .158, top - .072, .0225, cols, turn); return turned(p, z * -2.2, 0, lean, (x, .0, z))

def quiver():
    rng = random.Random(3); prof = [(.001, .040), (.052, .042), (.0575, .070), (.0600, .100), (.0640, .108), (.0700, .108), (.0725, .102), (.0700, .094), (.0665, .088), (.0635, .060), (.0580, -.090), (.0560, -.150), (.0570, -.168), (.0550, -.180), (.0500, -.192), (.0360, -.204), (.0200, -.212), (.0160, -.219), (.0190, -.226), (.0130, -.233), (.001, -.236)]; q = [vessel(prof, AG, 100, 120)]; R_ = lambda y: float(np.interp(y, [-.15, -.09, .06, .088], [.0560, .0580, .0635, .0665]))
    q += [circ((0, y, 0), R_(y) + .0006, t, AU) for y, t in ((-.154, .0040), (-.118, .0036), (-.111, .0022), (.050, .0036), (.057, .0022))] + [circ((0, .105, 0), .0690, .0052, AU), circ((0, -.1785, 0), .0545, .0038, AU)]; q.append((lathe([(.001, .058), (.058, .058), (.058, .050), (.001, .050)][::-1], 40), K('velvet', 0x14301e)))
    for lane in range(8):                                                                         # raised laurel climbs the case
        a0 = lane / 8 * math.tau + math.pi / 8
        if abs((a0 + math.pi) % math.tau - math.pi) < .5: ys = (-.092, -.074)
        else: ys = [-.098 + k * .0215 for k in range(7)]
        on = lambda a, y, o=.0: Vector((math.sin(a) * (R_(y) + o), y, math.cos(a) * (R_(y) + o))); q.append((tube([on(a0, y, .0006) for y in np.linspace(-.105, ys[-1] + .014, 12)], [.0015] * 12, 6), AG2))
        for y in ys:
            for d in (-1, 1): q += leaf(on(a0, y, .0010), on(a0 + d * .26, y + .0165, .0032), .0058, AG2, 0, tuple(on(a0 + d * .13, 0, 0)), .10, .0016, 8, 5, stalk=0)
    q += [(ball((0, -.022, .0600), .0370, (1, 1, .28), 4), K('gem', 0x1f8a52)), (hoopish((0, -.022, .0615), .0375, .0048), AU), (hoopish((0, -.022, .0605), .0440, .0020), AU)]; q += [(ball((math.cos(a) * .0410, -.022 + math.sin(a) * .0410, .0615), .0026, sub=2), AU) for a in np.arange(20) / 20 * math.tau]; q += place([(crescent(.0205, .0084, .82, 48), K('nacre', 0xf6f4ea))], .5, (0, -.0225, .0705)); q.append((ball((.004, -.018, .0705), .0030, (1, 1, .7), 2), AU))
    for i, (x, z, ln, top) in enumerate(((-.030, .014, .17, .222), (.002, .028, .02, .240), (.032, .010, -.15, .226), (-.014, -.024, .07, .250), (.018, -.026, -.07, .244), (-.038, -.012, .24, .206), (.040, -.014, -.22, .208))): q += arrow_tail(top, x, z, ln, ((MINT, CREAM, MINT), (CREAM, MOSS, CREAM), (MOSS, MINT, MINT))[i % 3], i * .8, rng)
    sp = [(-.058, .086, -.030), (-.092, .062, -.052), (-.106, -.020, -.060), (-.102, -.110, -.052), (-.066, -.176, -.026), (-.046, -.166, -.018)]; q.append((strap(sp, [(.002, .006, .022)] * 6, .0060, 8), LEA)); q += [(ball(p_, .0070, sub=3), AU) for p_ in ((-.060, .086, -.026), (-.052, -.168, -.012))]; q += turned(buckle((0, 0, 0), .026, .030, .0030, AU, (0, 0, 1), (0, 1, 0)), 0, .25, 0, (-.1085, -.040, -.0600))
    for k in range(3): x = -.055 + .004 * k; q += [(curl([(-.052, -.150, .024), (-.064 - k * .010, -.178 - k * .006, .034 + k * .004), (-.066 - k * .014, -.206 - k * .008, .036 + k * .005)], [.0012] * 3, 5), LEA), (ball((-.066 - k * .014, -.206 - k * .008, .036 + k * .005), .0052, sub=2), K('gem', (0x1f9a5c, 0xe8f2ea, 0x2fb878)[k]))] + quill((-.066 - k * .014, -.209 - k * .008, .036 + k * .005), (-.072 - k * .018, -.252 - k * .008, .040 + k * .006), .0085, (MINT, CREAM, MOSS)[k], .06, (0, 0, 1), .05, .0010, nu=14, nv=6)
    relic('quiver', place(q, -.20), tex=1536)

def moonarrow():
    m = [(tube([(0, -.230, 0), (0, .128, 0)], [.0076, .0076], 16), AG)]; m += [(tube([(math.cos(a) * .0080, -.060 + a * .0024, math.sin(a) * .0080) for a in np.linspace(s, s + 40, 260)], [.0016] * 260, 5), AU2_) for s, AU2_ in ((0, AU), (math.pi, AG2))]
    m += fletch(-.222, -.112, .0400, (MINT, CREAM, MOSS), .35) + [(tube([(math.cos(a) * .0088, y + a * .0010, math.sin(a) * .0088) for a in np.linspace(0, 19, 90)], [.0014] * 90, 5), K('rope', 0xe8f0e4)) for y in (-.236, -.112)]; m += [(lathe([(.001, -.252), (.0080, -.251), (.0115, -.245), (.0115, -.238), (.0085, -.232), (.0076, -.228)][::-1], 20), AU), (ball((0, -.258, 0), .0085, (1, .9, 1), 3), K('gem', 0x2fc070))]
    m += [(vessel([(.001, .150), (.0095, .148), (.0120, .140), (.0100, .132), (.0150, .124), (.0205, .114), (.0190, .104), (.0130, .096), (.0165, .088), (.0140, .080), (.0095, .074), (.001, .072)], AU, 50, 40)), (ball((0, .112, .0190), .0060, (1, 1, .6), 3), K('gem', 0x2fc070)), (ball((0, .112, -.0190), .0060, (1, 1, .6), 3), K('gem', 0x2fc070))]; c = (0, .208, 0); R0 = .080
    # the head: a moonstone crescent set in silver, with a blade through the middle
    m += place([(crescent(R0, .0270, .60, 90, flat=.62), K('nacre', 0xf4f2e6))], 0, c); m += place([(rim(R0, .0270, .60, .0048, 1, lift=.0014), AG), (rim(R0, .0270, .60, .0040, -1, lift=.0010), AG)], 0, c)
    for d in (-1, 1): a = math.pi / 2 + d * .605; p = Vector((math.cos(a) * R0, c[1] + math.sin(a) * R0, 0)); m += [(ball(p, .0056, sub=3), AG)]; a = math.pi / 2 + d * 1.9; p = Vector((math.cos(a) * R0, c[1] + math.sin(a) * R0, .0145)); m += [(ball(p, .0062, (1, 1, .6), 3), K('gem', 0x2fc070)), (hoopish(tuple(p), .0072, .0016), AG)]; a = math.pi / 2 + d * 2.55; p = Vector((math.cos(a) * R0, c[1] + math.sin(a) * R0, .0170)); m += [(ball(p, .0040, (1, 1, .6), 3), AG)]
    o = [(0, .142), (.0150, .165), (.0195, .195), (.0135, .235), (.0, .318)]; q, _ = spline([(x, y, 0) for x, y in o], [0] * 5, 8); n = len(q); vs, fs = [], []
    for x, y, _ in q: x = max(.0004, x); vs += [V(-x, y, 0), V(-x * .30, y, .0052), V(0, y, .0068), V(x * .30, y, .0052), V(x, y, 0), V(x * .30, y, -.0052), V(0, y, -.0068), V(-x * .30, y, -.0052)]
    fs = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(n - 1) for j in range(8)] + [tuple(range(8))[::-1], tuple(range(n * 8 - 8, n * 8))]; m.append(((vs, fs), AG))
    for s in (-1, 1): m.append((strap([(0, .088, .015), (s * .024, .070, .026), (s * .020, .036, .020), (s * .036, .000, .028), (s * .028, -.034, .022)], [(.013, .006, 0), (.013, .006, 0), (.014, .0, .004), (.014, .004, 0), (.015, -.004, 0)], .0022, 8), K('velvet', 0x1d6a42)))
    m.append((ball((0, .089, .0165), .0080, (1.3, .8, .7), 3), K('velvet', 0x1d6a42))); relic('moonarrow', place(m, -.62))

def mark():
    E, Pa = Clay.ell, Clay.path; ang = [k / 96 * math.tau for k in range(97)]; e = [(facing([(.001, -.018), (.108, -.016), (.126, -.006), (.131, .004), (.128, .013), (.119, .016), (.113, .011), (.001, .009)], 64), K('bronze', 0xb87a34))]
    for r, col, th in ((.0990, K('paint', 0xa82418), .0125), (.0715, K('paint', 0xf2ead2), .0125), (.0440, K('paint', 0xa82418), .0125)): e.append((tube([(math.cos(a) * r, math.sin(a) * r, .0085) for a in ang], [th] * 97, 12, 1.0), col)); e.append((tube([(math.cos(a) * (r + .0135), math.sin(a) * (r + .0135), .0125) for a in ang], [.0022] * 97, 8), AU))
    e += [(tube([(math.cos(a) * .1245, math.sin(a) * .1245, .0110) for a in ang], [.0074] * 97, 10), AU), (facing([(.001, .016), (.024, .015), (.032, .008), (.001, .006)], 40), K('paint', 0xf2ead2))]; e += [(ball((math.cos(a) * .1245, math.sin(a) * .1245, .0175), .0042, sub=2), AU) for a in np.arange(32) / 32 * math.tau]
    c = Clay((-.125, -.085, -.004), (.118, .130, .062), .0020); z0 = .030                         # a leaping stag, cast in relief
    c.add(E((-.026, .000, z0), (.0345, .0215, .0155), (0, 0, .10)), .008).add(E((.020, .008, z0 + .001), (.0310, .0235, .0165), (0, 0, .22)), .012).add(E((-.004, .002, z0), (.030, .0180, .0145)), .010)
    c.add(Pa([(.034, .016, z0), (.050, .036, z0 + .002), (.058, .058, z0 + .002)], [.0190, .0125, .0098], 6, (1, 1, .8)), .010).add(Pa([(.054, .060, z0 + .002), (.070, .0585, z0 + .003), (.086, .0480, z0 + .003), (.0925, .0435, z0 + .003)], [.0118, .0102, .0062, .0050], 6, (1, 1, .85)), .006)
    c.add(Pa([(.034, .000, z0 + .006), (.060, -.010, z0 + .008), (.080, -.004, z0 + .008), (.098, -.022, z0 + .006), (.103, -.028, z0 + .006)], [.0118, .0074, .0046, .0038, .0050], 6), .006).add(Pa([(.030, -.006, z0 - .004), (.052, -.024, z0 - .005), (.070, -.024, z0 - .005), (.082, -.046, z0 - .005), (.086, -.052, z0 - .005)], [.0110, .0070, .0044, .0036, .0048], 6), .006)
    c.add(Pa([(-.040, -.002, z0 + .005), (-.062, -.016, z0 + .007), (-.070, -.034, z0 + .007), (-.098, -.046, z0 + .006), (-.105, -.050, z0 + .005)], [.0170, .0110, .0056, .0040, .0050], 6), .006).add(Pa([(-.036, -.006, z0 - .004), (-.052, -.028, z0 - .005), (-.054, -.046, z0 - .005), (-.078, -.064, z0 - .005), (-.085, -.069, z0 - .005)], [.0160, .0100, .0052, .0038, .0048], 6), .006)
    c.add(Pa([(-.058, .010, z0), (-.070, .022, z0), (-.072, .030, z0)], [.0080, .0068, .0015], 5), .005).add(Pa([(.053, .068, z0 + .006), (.044, .077, z0 + .009), (.034, .079, z0 + .009)], [.0050, .0056, .0010], 5, (1, 1, .6)), .003); c.cut(E((.0905, .0430, z0 + .009), (.0018, .0018, .003)), .001)
    for pts in ([(.030, -.004, z0 + .02), (.020, .010, z0 + .02), (.018, .024, z0 + .02)], [(-.030, .018, z0 + .02), (-.022, .000, z0 + .02), (-.030, -.012, z0 + .02)], [(.044, .024, z0 + .02), (.038, .032, z0 + .02), (.026, .034, z0 + .02)]): c.line([c.snap(q, (0, 0, 1), .05, 0) for q in pts], .0030, -.0022)
    for d, zz in ((0, z0 + .007), (-.010, z0 - .004)):
        for pts, r in (([(.056, .068), (.050, .086), (.034, .100), (.020, .116), (.022, .128)], .0036), ([(.050, .084), (.058, .100), (.056, .114)], .0030), ([(.038, .097), (.024, .100), (.010, .108)], .0028), ([(.0245, .110), (.012, .118), (.004, .127)], .0026)): c.add(Pa([(x + d, y, zz) for x, y in pts], [r, r * .9, r * .75, r * .6, r * .25][:len(pts) - 1] + [r * .2], 5), .0025)
    e.append((lump(c, 14000), AU)); e.append((ball((.0660, .0610, z0 + .0115), .0021, sub=2), K('gem', 0x1f9a5c)))
    e.append((loop((0, .148, .0), .0165, .0050, (0, 0, 1), 32, 10), AU)); rng = random.Random(4)
    for d in (-1, 1):
        e += cord([(0, .156, .004), (d * .030, .182, .004), (d * .062, .216, 0), (d * .050, .252, -.004), (0, .264, -.006)], .0048, K('leather', 0x6a3c1c), 3); e += [(ball((d * .036, .187, .004), .0110, (1, .9, 1), 3), K('gem', 0x2fb06a)), (ball((d * .049, .200, .003), .0070, sub=3), AU), (ball((d * .023, .176, .004), .0070, sub=3), AU)]
        for j, (x, y, col) in enumerate(((.044, -.122, MINT), (.066, -.108, CREAM), (.026, -.129, MOSS))): x *= d; e += [(loop((x, y - .006, .002), .0060, .0016, (1, 0, 0), 18, 6), AU), (curl([(x, y - .010, .002), (x * 1.06, y - .030, .004), (x * 1.05, y - .046, .004)], [.0016] * 3, 6), LEA), (ball((x * 1.05, y - .044, .004), .0074, sub=3), K('gem', (0x2fb06a, 0xe6efe8, 0x1c7a48)[j])), (lathe([(.0030, -.004), (.0052, -.001), (.0052, .003), (.0030, .005)][::-1], 14, c=(x * 1.05, y - .054, .004)), AU)] + quill((x * 1.05, y - .054, .004), (x * 1.18, y - .122 + .006 * j, .010), .0135, col, d * .08, (0, 0, 1), .05, .0014, nu=18, nv=8)
    e += [(curl([(0, -.134, .002), (0, -.152, .004), (0, -.166, .004)], [.0018] * 3, 6), LEA), (ball((0, -.158, .004), .0085, sub=3), AU)]; o = [(0, -.250), (.0165, -.196), (.0062, -.184), (.0050, -.166), (-.0050, -.166), (-.0062, -.184), (-.0165, -.196)]; n = len(o); vs = [V(x, y, .004) for x, y in o] + [V(0, -.205, .0095), V(0, -.205, -.0015)]; e.append(((vs, [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]), AG)); relic('mark', e)

def antlers():
    E, Pa = Clay.ell, Clay.path; c = Clay((-.085, -.185, -.050), (.085, .070, .095), .0021)          # the skull of a great stag
    c.add(E((0, -.008, .006), (.046, .044, .040)), .01).add(E((0, .026, .000), (.038, .030, .034)), .014).add(Pa([(0, -.020, .026), (0, -.066, .038), (0, -.112, .044), (0, -.152, .040), (0, -.170, .032)], [.038, .029, .0215, .0165, .0110], 6, (1, 1, .82)), .014)
    for d in (-1, 1): c.add(Pa([(d * .042, -.004, .020), (d * .046, -.030, .028), (d * .034, -.056, .032), (d * .022, -.086, .034)], [.0140, .0130, .0110, .0080], 5), .008); c.add(Pa([(d * .020, .034, .010), (d * .030, .054, .004)], [.0185, .0165], 5), .008); c.add(Pa([(d * .020, -.130, .026), (d * .017, -.152, .024), (d * .010, -.172, .026)], [.0070, .0075, .0050], 5), .006)
    for d in (-1, 1): c.cut(E((d * .036, -.022, .040), (.0150, .0175, .0170), (0, d * .5, d * .2)), .005); c.cut(E((d * .024, -.052, .056), (.0035, .0120, .008), (0, 0, -d * .25)), .003); c.push((d * .030, -.080, .046), (.012, .022, .014), -.008)
    c.cut(Pa([(0, -.112, .066), (0, -.142, .062), (0, -.168, .046)], [.0050, .0105, .0085], 5, (1, 1, 1.2)), .004); c.add(Pa([(0, -.100, .058), (0, -.122, .062)], [.0060, .0030], 4), .004); c.line([(0, .040, .034), (.002, .012, .046), (-.001, -.020, .054), (.001, -.060, .056), (0, -.098, .058)], .0020, -.0024, 4, False); c.line([(-.036, .012, .034), (-.016, .004, .046), (0, .008, .048), (.016, .004, .046), (.036, .012, .034)], .0020, -.0022, 4, False)
    c.rough(.012, .0010, 3); IV = K('bone', 0xe0d0a8); e = [(lump(c, 14000), IV)]; HN = K('horn', 0x8a6238)
    def tine(pts, r0, r1, seed):
        q, rr = spline(pts, np.linspace(r0, r1, len(pts)).tolist(), 7); n = len(q); vs, fs = tube(q, rr, 14); out = []
        for i, v in enumerate(vs):                                                              # grooves and pearls along the beam
            k, j = divmod(i, 14); ctr = Vector(q[min(k, n - 1)]); p = T(v) - ctr; t = min(1, k / max(1, n - 1)); a = j / 14 * math.tau; f = 1 + (.10 * math.sin(a * 4 + seed + k * .09) + .16 * noise.noise(Vector((k * .5, j * .9, seed)))) * (1 - t) ** .7; out.append(V(*(ctr + p * f)))
        return out, fs
    for d in (-1, 1):
        beam = [(d * .030, .046, .004), (d * .056, .076, -.010), (d * .108, .112, -.016), (d * .152, .162, -.004), (d * .158, .224, .012), (d * .134, .272, .024)]; e.append((tine(beam, .0165, .0040, 1), HN)); ax = Vector((d * .7, .8, -.3)).normalized(); b0 = Vector((d * .033, .050, .002)); u = ax.cross(Vector((0, 0, 1))).normalized(); w = ax.cross(u)
        e += [(ball(b0 + (u * math.cos(a) + w * math.sin(a)) * .0175, .0062, (1, .9, 1), 2), HN) for a in np.arange(11) / 11 * math.tau]                                                                    # the burr
        for i, (pts, r) in enumerate((([(.042, .058, .000), (.052, .066, .034), (.050, .094, .064), (.046, .124, .074)], .0112), ([(.088, .098, -.014), (.086, .126, .012), (.080, .166, .030), (.078, .186, .032)], .0108), ([(.140, .142, -.010), (.176, .158, .006), (.204, .192, .020), (.208, .216, .024)], .0100), ([(.158, .198, .006), (.186, .218, .014), (.198, .250, .024), (.196, .270, .026)], .0086), ([(.152, .244, .018), (.130, .250, .030), (.106, .246, .040), (.094, .242, .042)], .0072))): e.append((tine([(d * x, y, z) for x, y, z in pts], r, .0010, i + 3), HN))
    def paint(p, c):
        if kind_of(c) == 'horn': return mix(c, (.93, .86, .70), clamp((abs(p.x) - .085) * 4.2 + (p.y - .13) * 3.4 + max(0, p.z - .03) * 9) * .85)
        if kind_of(c) == 'bone': return mix(c, (.10, .07, .05), .85 * max(gauss(p, (d * .036, -.022, .030), .0150) for d in (-1, 1)))
        return c
    out, _ = spline([(x, y, 0) for x, y in ((0, -.232), (.052, -.196), (.090, -.130), (.106, -.052), (.098, .024), (.058, .064), (0, .078), (-.058, .064), (-.098, .024), (-.106, -.052), (-.090, -.130), (-.052, -.196), (0, -.232))], [0] * 13, 6); out = [(a, b) for a, b, _ in out[:-1]]
    from machine import cut_plate, moulding
    e += [(cut_plate(out, [], -.062, -.036, .006), K('wood', 0x6a3f20)), (cut_plate([(a * .88, (b + .077) * .88 - .077) for a, b in out], [], -.040, -.030, .004), K('velvet', 0x1c5a38)), (tube([(a * .905, (b + .077) * .905 - .077, -.034) for a, b in out + out[:1]], [.0050] * (len(out) + 1), 8), AU)]; e += [(ball((a * .905, (b + .077) * .905 - .077, -.0275), .0040, sub=2), AU) for a, b in out[::3]]
    P_ = Vector((0, .150, -.006)); cr = [(Vector((rng_ * math.cos(t), rng_ * math.sin(t), math.sqrt(max(0, 1 - rng_ ** 2)))), r) for rng_, t, r in ((.35, 1.0, .30), (.55, 2.6, .26), (.62, 4.2, .24), (.20, 4.9, .18), (.70, .1, .20), (.78, 1.7, .16), (.45, 5.6, .15), (.75, 3.3, .14), (.05, 2.0, .13))]; vs, fs = ball((0, 0, 0), 1, sub=5); mv = []          # the moon caught between them
    for v in vs: n_ = T(v).normalized(); h = noise.noise(n_ * 2.6) * .012 + sum(r * (.07 * math.exp(-(((n_ - c_).length / r - 1) / .24) ** 2) - .13 * max(0, 1 - ((n_ - c_).length / r) ** 2) ** 1.5) for c_, r in cr if (n_ - c_).length < r * 1.5); mv.append(V(*(P_ + n_ * .050 * (1 + h))))
    e += [((mv, fs), K('moon', 0xeeead8)), (crescent(.0600, .0062, .66, 60, flat=1.0), AG)]; g = e.pop(); e += place([g], 0, tuple(P_)); e.append((curl([(0, .070, -.030), (0, .084, -.018), (0, .092, -.008)], [.0085, .0070, .0080], 10), AG)); relic('antlers', e, paint, tex=1536)

def fullmoon():
    rng = random.Random(12); CR = [(Vector(a), r) for a, r in (((.42, .5, .76), .3), ((-.5, .18, .85), .36), ((.12, -.5, .86), .27), ((-.2, .72, .66), .2), ((.72, -.12, .68), .24), ((-.62, -.42, .66), .22), ((.1, .12, .99), .17))]; CR += [(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))), rng.uniform(.05, .17)) for _ in range(110)]; CR = [(a.normalized(), r) for a, r in CR]; C, R0 = Vector((0, .045, 0)), .126
    ca, ra = np.array([a[:] for a, _ in CR]), np.array([r for _, r in CR])
    def height(n): d = np.linalg.norm(ca - np.array(n[:]), axis=1) / ra; k = d < 1.7; d, r = d[k], ra[k]; return noise.noise(n * 2.6) * .012 + noise.noise(n * 9) * .004 + noise.noise(n * 26) * .0016 + float((r * (.062 * np.exp(-((d - 1.04) / .15) ** 2) - .105 * np.clip((1 - d) / .42, 0, 1) ** 1.5 + .040 * np.exp(-(d / .15) ** 2) * (r > .19))).sum())
    vs, fs = ball((0, 0, 0), 1, sub=7); ns = [T(v).normalized() for v in vs]; hs = [height(n) for n in ns]; moon = ([V(*(C + n * R0 * (1 + h))) for n, h in zip(ns, hs)], fs); col = K('moon', 0xf4f0de); RAYS = [(CR[4][0], .15, 1.0), (CR[5][0], .13, .85), (CR[3][0], .11, .7)]
    def rays(n):                                                                                 # bright dust thrown out by the youngest craters
        k = 0
        for a, r, s in RAYS:
            t = n - a; d = t.length / r
            if d < 6.5: u = a.cross(Vector((0, 1, 0))).normalized(); w = a.cross(u); q = math.atan2(t.dot(w), t.dot(u)); k = max(k, s * (.75 * clamp((noise.noise(Vector((math.cos(q) * 3.4, math.sin(q) * 3.4, a.x * 9))) + .02) * 4.5) * clamp((6.5 - d) / 4.5) + .6 * clamp((2.1 - d) / 1.1)))
        return k
    def paint(p, c):
        if kind_of(c) != 'moon': return c
        n = (p - C).normalized(); sea = clamp((noise.noise(n * 1.55 + Vector((3, 1, 5))) + .35 * noise.noise(n * 5.5) + .02) * 5.0); h = (p - C).length / R0 - 1; return mul(mix(mix(c, (.36, .40, .49), sea * .80), (1, 1, .97), rays(n) * .62), 1 + max(-.45, min(.14, h * 10)))
    e = [(moon, col)]; e += place([(crescent(.1590, .0215, .86, 90, flat=1.10), AG)], .32, tuple(C)); e += place([(rim(.1590, .0215, .86, .0040, 1, lift=.0012), AU), (rim(.1590, .0215, .86, .0030, -1, lift=.0008), AU)], .32, tuple(C))
    for k, t in enumerate(np.linspace(-2.35, -.15, 9)): p = Vector((math.cos(t + .32) * .1590, .045 + math.sin(t + .32) * .1590, .0215 * abs(math.sin(math.pi * ((t + math.pi / 2 + 2.28) / 4.56))) ** .75 * 1.05)); e += [(ball(p, .0062 if k % 2 == 0 else .0036, (1, 1, .7), 3), K('gem', 0x2fc070) if k % 2 == 0 else AU)]
    for d in (-1, 1): a = math.pi / 2 + .32 + d * .86; e.append((ball((math.cos(a) * .1590, .045 + math.sin(a) * .1590, 0), .0068, sub=3), AU))
    e += [vessel([(.001, -.108), (.014, -.110), (.022, -.118), (.026, -.128), (.018, -.138), (.013, -.146), (.020, -.152), (.023, -.158), (.018, -.165), (.022, -.172), (.040, -.180), (.064, -.187), (.080, -.193), (.086, -.201), (.083, -.208), (.088, -.214), (.090, -.222), (.084, -.228), (.001, -.228)], AG, 90, 96), circ((0, -.1530, 0), .0215, .0030, AU, 48), circ((0, -.2125, 0), .0862, .0032, AU, 72)]
    for k in range(12): a = k / 12 * math.tau; on = lambda q, r, y: Vector((math.sin(q) * r, y, math.cos(q) * r)); e += leaf(on(a, .030, -.1755), on(a, .078, -.1905), .0105, AU, 0, (math.sin(a) * .4, 1, math.cos(a) * .4), .06, .0018, 9, 6, stalk=0)
    e += [(ball((0, -.1270, .0225), .0095, (1, 1, .6), 3), K('gem', 0x2fc070)), (hoopish((0, -.1270, .0230), .0105, .0024), AU)]; relic('fullmoon', e, paint, fit=None, tex=1536)

def build(part): {'quiver': quiver, 'moonarrow': moonarrow, 'mark': mark, 'antlers': antlers, 'fullmoon': fullmoon}[part]()
