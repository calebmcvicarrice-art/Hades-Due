# The cursed relics: Midas' finger, Medusa's head, Pandora's box, Sisyphus' rock, Icarus' wing,
# Narcissus' mirror, Achilles' heel, Ariadne's thread, phoenix ash, the Fates' scissors.
# game.js moves some of their parts: relic_rock_ball rolls up ROCK_PATH, the mirror shows a relic at GLASS, the ash carries a flame.
import kit
from kit import *
from kit import _metal, _rock
from shapes import *
from symbols import lump, hoopish
from bones import skull
from machine import cut_plate, scroll, leafy, keys, rrect, moulding, dense
from relics_hades import phalanx, aim, femur, ramp3
from hades import finger

E, Pa = Clay.ell, Clay.path
AU, OLD, BRZ, FE, ST = K('gold', 0xecae38), K('oldgold', 0xc0903a), K('bronze', 0xc08038), K('blackiron', 0x6c727c), K('steel', 0xaab2bc)
st = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(clamp((v - a) / (b - a)))

FLOOR = -.2165
def stood(name, parts, paint=None, gpaint=None, extra=None, mid=None, **k):
    """a relic with its feet on the shelf however short it is, and its middle (or the point mid) over the middle of the shelf.
    A pillar in the shop is about .28 wide and deep: whatever rests on it has to end inside that"""
    P = np.concatenate([np.array([T(v)[:] for v in vs]) for (vs, fs), c in parts]); lo, hi = P.min(0), P.max(0); x, z = mid or ((lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2); o = Vector((-x, FLOOR - lo[1], -z)); move = lambda ps: turned(ps, 0, 0, 0, o); print('SAY %s moved %s size %s' % (name, tuple(round(q, 3) for q in o), tuple(np.round(hi - lo, 3))), flush=True)
    relic(name, move(parts), (lambda p, c: paint(p - o, c)) if paint else None, fit=None, extra={n: move(x) for n, x in (extra or {}).items()}, gpaint=(lambda P, N, C: gpaint(P - np.array(o), N, C)) if gpaint else None, **k)

def slim(parts, ratio):
    """small things seen from afar do with fewer triangles"""
    out = []
    for g, c in parts: me, _ = mesh_from('s', [(g, c)]); out.append((geo_of(thin(me, max(60, int(sum(len(p.vertices) - 2 for p in me.polygons) * ratio)))), c))
    return out

# ---------------- a king's finger, all gold but for the end where it came off ----------------
@kind('midas', round=.002)
def _(g):
    """flesh turning to gold. The tint says how far it has gone: yellow has turned, grey has not"""
    a, b = KINDS['skin'][0](g), _metal(g, .20, 0x2a1604, .75, wear=1.3, dents=.6); r, _g, bl = g.sep(g.tint); n = g.noise(g.P, 34, 6, .68); q = g.ramp((r - bl) + (n - .5) * .30, .17, .22); lip = g.ramp(g.abs((r - bl) + (n - .5) * .30 - .19), .05, .0)
    return g.mix(q, a[0], b[0]), a[1] * (1 - q) + b[1] * q, b[2] * q, a[3] * (1 - q) + b[3] * q + lip * .0008
def ring_on(c, at, f, w, o, prof, n=72, gap=.0012):
    """a ring that really fits: it follows the clay finger under it. prof: (outward, along)"""
    R = [max(math.dist(at + f * h, c.snap(tuple(at + f * h), tuple(w * math.sin(k / n * math.tau) + o * math.cos(k / n * math.tau)), .09, 0)) for h in (-.007, 0, .007)) for k in range(n)]; R = [sum(R[(k + q) % n] for q in range(-5, 6)) / 11 + gap for k in range(n)]; m = len(prof)
    vs = [V(*(at + f * h + (w * math.sin(k / n * math.tau) + o * math.cos(k / n * math.tau)) * (R[k] + u))) for k in range(n) for u, h in prof]; return (vs, [(k * m + i, k * m + (i + 1) % m, (k + 1) % n * m + (i + 1) % m, (k + 1) % n * m + i) for k in range(n) for i in range(m)]), R
def coin(r=.0215, t=.0021):
    p = [(.0001, -t), (r * .74, -t), (r * .79, -t * 1.45), (r * .95, -t * 1.45), (r, -t * .9), (r, t * .9), (r * .95, t * 1.45), (r * .79, t * 1.45), (r * .74, t), (.0001, t)]; return lathe(p, 22)
def midas():
    r = .0325; J = [Vector(q) for q in ((-.001, -.052, -.006), (.002, .118, .014), (.000, .198, -.016), (-.003, .250, -.072))]; N = [Vector(q) for q in ((0, 0, -1), (0, -.1, -1), (0, -.55, -.85), (0, -.85, -.5))]
    c = Clay((-.062, -.100, -.145), (.062, .310, .070), .00125); c.add(Pa([(0, -.12, -.008), (0, -.05, -.004), (0, .02, .002)], [r * 1.02, r * 1.00, r * 1.0], 4), .01); c.add(Pa([tuple(j) for j in J], [r * 1.0, r * .92, r * .80, r * .64], 6), .012); finger(c, J, N, r)
    d3 = (J[3] - J[2]).normalized(); m = Vector((0, 0, 1)); m = (m - d3 * m.dot(d3)).normalized(); s = d3.cross(m).normalized(); L3 = (J[3] - J[2]).length; c.add(E(tuple(J[2].lerp(J[3], .74) - m * r * .16), (r * .66, r * .60, r * .60)), .012)
    # a real nail: it lies on the finger, stops short of the tip and sits in a fold of skin
    def nail(u, v, lift=0.0):
        sh = math.sqrt(max(.004, 1 - (1 - clamp(u / .42)) ** 2)) * math.sqrt(1 - .80 * clamp((u - .72) / .30) ** 2); a = (v - .5) * 2 * .80 * sh; b_ = (v - .5) * 2 * sh; return Vector(c.snap(tuple(J[2] + d3 * L3 * (.36 + .74 * u) - m * r * .1), tuple(s * math.sin(a) + m * math.cos(a)), .06, lift * (1 + .8 * (1 - b_ * b_)) + .0022 * clamp((u - .74) / .28) ** 2))
    plate = [[nail(i / 30, j / 20, .0016) for j in range(21)] for i in range(31)]; edge = [nail(u, -.035) for u in (.97, .7, .45, .25, .10)] + [nail(.015, .28), nail(-.012, .5), nail(.015, .72)] + [nail(u, 1.035) for u in (.10, .25, .45, .7, .97)]
    c.line([tuple(q) for q in edge], .0034, .0030, 5); c.line([tuple(q) for q in [nail(u, .02) for u in (.95, .6, .3, .12)] + [nail(.03, .5)] + [nail(u, .98) for u in (.12, .3, .6, .95)]], .0014, -.0022, 5)
    jag = lambda x, z: -.008 + .009 * np.sin(np.arctan2(x, z) * 3 + .7) + .0060 * np.sin(np.arctan2(x, z) * 7 + 2) + .0035 * np.sin(np.arctan2(x, z) * 13)
    f = (J[1] - J[0]).normalized(); at = J[0].lerp(J[1], .635); o = Vector((.42, 0, .91)).normalized(); o = (o - f * o.dot(f)).normalized(); w = f.cross(o)
    band_, R = ring_on(c, at, f, w, o, [(-.004, -.0085), (.0016, -.0088), (.0032, -.0066), (.0019, -.0046), (.0034, 0), (.0019, .0046), (.0032, .0066), (.0016, .0088), (-.004, .0085)]); e = [(band_, OLD)]
    for h in (-.0125, .0125): c.push(tuple(at + f * h), (r * 1.25, .0045, r * 1.25), .0016)                              # flesh pinched either side of it
    c.rough(.030, .0009, 3); c.rough(.011, .0004, 5, 2); c.cut(Clay.field((-.07, -.13, -.07), (.07, .03, .07), lambda x, y, z: (y - jag(x, z)) * .8), .0022); c.cut(E((0, -.014, -.002), (r * .80, .013, r * .80)), .003)
    e += [(lump(c, 52000), K('midas', (.93, .67, .20))), (grid_shell(lambda u, v: plate[round(u * 30)][round(v * 20)], 30, 20, .0026), K('gold', 0xffd468))]
    c = Clay((-.045, -.053, -.045), (.045, .027, .045), .0013); c.add(E((0, -.002, -.002), (r * .90, .014, r * .90)), .004)                                                    # raw inside, and the bone
    for a in np.arange(11) / 11 * math.tau: k = .5 + .5 * math.sin(a * 3.7); c.add(E((math.sin(a) * r * .60, -.008 - .006 * k, math.cos(a) * r * .60 - .002), (.0085, .0080 + .004 * k, .0085)), .003)
    c.rough(.010, .0022, 4); e.append((lump(c, 7000), K('flesh', 0x7a1c1a))); e.append((curl([(0, .012, -.002), (.001, -.023, -.002), (.003, -.046, -.001)], [.0112, .0106, .0116], 14), K('bone', 0xe2d2a6)))
    p0 = at + o * (R[0] + .0022); e += [(aim(lathe([(.0001, -.004), (.0150, -.004), (.0162, 0), (.0150, .0046), (.0128, .0062), (.0118, .0052), (.0001, .0050)], 30), p0, o), AU), (aim(ball((0, .0058, 0), .0112, (1, .62, 1), 4), p0, o), K('gem', 0xb80c14))]
    for a in np.arange(8) / 8 * math.tau: q = p0 + (w * math.cos(a) + f * math.sin(a)) * .0124 + o * .0050; e.append((curl([q, q + o * .0040, q + o * .0066 - (w * math.cos(a) + f * math.sin(a)) * .0030], [.0020, .0017, .0010], 6), AU))
    for a, y0, l in ((.55, .034, .020), (-.35, .038, .030), (1.75, .036, .026), (-1.5, .036, .016)):                 # it runs down like wax
        g_ = lambda y, k: Vector((math.sin(a) * r * k, y, math.cos(a) * r * k + .002)); e.append((curl([g_(y0 + .020, .92), g_(y0 + .008, 1.00), g_(y0 - l * .45, 1.045), g_(y0 - l, 1.04)], [.0024, .0058, .0038, .0052], 10, 1, 6), AU)); e.append((ball(g_(y0 - l - .0008, 1.045), .0057, (1, 1.28, 1), 3), AU))
    e = turned(e, .06, MRY, -.05, MOFF, MK); rng = random.Random(9); hp = lambda x, z: -.2165 + .062 * max(0, 1 - (x / .124) ** 2 - (z / .100) ** 2) ** .8     # stood up in what it touched
    c = Clay((-.17, -.235, -.12), (.17, -.13, .12), .003); c.add(Clay.field((-.17, -.24, -.12), (.17, -.13, .12), lambda x, y, z: (y - (-.2215 + .058 * np.clip(1 - (x / .119) ** 2 - (z / .095) ** 2, 0, 1) ** .8)) * .7), .002); c.cut(Clay.slab((0, -.2415, 0), (.3, .025, .3), .002), .002); e.append((lump(c, 3000), K('oldgold', 0x6a4a18))); disc = coin()
    spots = [(math.sin(a) * t * .114, math.cos(a) * t * .094) for a, t in ((k * 2.39996, math.sqrt((k + .5) / 62)) for k in range(62))] + [(x, z) for x, z in ((-.108, .082), (.104, .088), (.036, .114), (-.044, .112))]
    for i, (x, z) in enumerate(spots):
        flat = i >= 62; x += rng.uniform(-.006, .006); z += rng.uniform(-.006, .006); y = hp(x, z); n = Vector((hp(x - .004, z) - hp(x + .004, z), .008, hp(x, z - .004) - hp(x, z + .004))).normalized()
        if (Vector((x, z)) - Vector((MOFF.x, MOFF.z))).length < .034: continue
        n = (n + Vector((rng.gauss(0, .17), 0, rng.gauss(0, .17)))).normalized() if not flat else Vector((0, 1, 0)); k = rng.uniform(.86, 1.05); y = max(y + .0035, -.2165 + .0031 * k + .0215 * k * math.sqrt(max(0, 1 - n.y ** 2))); e.append((aim(([v * k for v in disc[0]], disc[1]), Vector((x, y, z)), n), K('gold', rng.choice((0xecae38, 0xe2a030, 0xf4bc48))) if rng.random() < .75 else OLD))
    for x, z, a, b in ((-.080, .052, .9, .5), (.084, .044, -1.0, .35), (.030, .088, .15, 1.2)): e.append((aim(disc, Vector((x, hp(x, z) + .0165, z)), Vector((math.sin(a) * .9, .32, math.cos(a) * b + .25)).normalized()), AU))                                                      # a few stuck in on edge
    def paint(p, c_):
        if kind_of(c_) != 'midas': return c_
        p = MI @ (p - MOFF) / MK; a = math.atan2(p.x, p.z); y = p.y + .016 * noise.noise(Vector((math.sin(a) * 2.2, math.cos(a) * 2.2, p.y * 16))) + .008 * noise.noise(p * 95); k = st(y, .022, .042); dead = mix(Tint((.52, .50, .49)), (.40, .29, .32), clamp((.012 - p.y) / .022)); return Tint(tuple(mix(dead, (.93, .67, .20), k)), 'midas')
    stood('midas', e, paint, mid=(0, .008), tex=2048, fs=2.0)
MRY, MK, MOFF = -.80, 1.30, Vector((-.006, -.112, .0))
MI = Euler((.06, MRY, -.05), 'XYZ').to_matrix().transposed()

# ---------------- Medusa ----------------
@kind('petrified', round=.002)
def _(g):
    """skin that is going to stone. Greenish tint is still alive, grey is not"""
    a, b = KINDS['skin'][0](g), _rock(g, .55, .6, 0, .8); r, gr, bl = g.sep(g.tint); w = g.addv(g.P, g.scale(g.noise3(g.P, 16, 3), .030)); v = (gr - bl) + (g.noise(g.P, 18, 6, .66) - .5) * .11; q = g.ramp(v, .078, .052); crack = g.ramp(g.vor(w, 13, 'DISTANCE_TO_EDGE'), .030, .004) * g.ramp(v, .135, .075); fine = g.ramp(g.vor(w, 34, 'DISTANCE_TO_EDGE'), .05, .01) * g.ramp(v, .105, .07) * (1 - q)
    c = g.mix(q, a[0], b[0]); c = g.mix(crack * .92, c, g.lin(0x0a0806)); c = g.mix(fine * .5, c, g.lin(0x1c1a14)); return c, a[1] * (1 - q) + b[1] * q + crack * .2, 0.0, a[3] * (1 - q) + b[3] * q - crack * .0060 - fine * .0014
M_EYE = [(-.0945, .026, .146), (.0945, .026, .146)]; M_R = .0425
def _almond(x, y, z, d):
    x = x * d; a = np.clip((x + .043) / .091, 0, 1); arch = lambda p: np.clip(np.sin(np.pi * a ** p), 0, 1) ** .75; up = .0205 * arch(1.25) - .0055 + a * .0165; lo = -.0165 * arch(.95) - .0055 + a * .0110
    q = np.maximum(np.maximum(y - up, lo - y) * .9, np.maximum(-.043 - x, x - .048)); return np.where(q > 0, q * 5, q) + np.where(z < 0, .05, 0)
def medusa_face(vox=.0033):
    c = Clay((-.29, -.60, -.33), (.29, .39, .34), vox); on = lambda pts, l=0.0: [c.snap(q, (0, 0, 1), .30, l) for q in pts]
    c.add(E((0, .115, -.065), (.202, .222, .245)), .02).add(E((0, .125, .055), (.170, .145, .145)), .05).add(E((0, -.075, .085), (.128, .165, .132)), .05).add(E((0, -.165, .055), (.128, .165, .135)), .05).add(E((0, -.283, .140), (.050, .050, .066)), .05)
    for d in (-1, 1):
        c.add(Pa([(d * .166, -.03, -.04), (d * .150, -.165, .000), (d * .104, -.262, .070), (d * .040, -.318, .150)], [.030, .034, .034, .034]), .05)
        c.add(Pa([(d * .184, .010, -.03), (d * .174, -.014, .058), (d * .142, -.042, .120), (d * .094, -.070, .160)], [.013, .023, .032, .026]), .045).add(E((d * .090, -.130, .128), (.062, .084, .074)), .05)
        c.add(Pa([(d * .014, .062, .210), (d * .055, .070, .217), (d * .114, .102, .194), (d * .170, .096, .120)], [.012, .0155, .0165, .012]), .028)
        c.push((d * .152, -.150, .115), (.040, .060, .060), -.004); c.push((d * .198, .120, .060), (.040, .060, .060), -.012); c.cut(E((d * .0955, .025, .236), (.053, .034, .046), (0, 0, d * .22)), .026); c.cut(E((d * .037, .022, .242), (.017, .026, .028)), .020)
        c.add(Pa([(d * .120, -.16, -.07), (d * .105, -.36, -.03), (d * .040, -.56, .050)], [.040, .030, .028]), .035)                                                                # neck
    c.add(Pa([(0, -.16, -.065), (0, -.36, -.055), (0, -.66, -.035)], [.112, .097, .112]), .05); c.add(E((0, -.42, .030), (.024, .045, .026)), .035)
    c.add(Pa([(0, .040, .180), (0, -.050, .192), (0, -.108, .202)], [.018, .025, .031]), .03).add(Pa([(0, .082, .206), (0, .024, .224), (0, -.044, .249), (0, -.094, .266)], [.0145, .0125, .0140, .0165]), .020).add(E((0, -.106, .266), (.0190, .0170, .0195)), .012)
    for d in (-1, 1): c.add(E((d * .0235, -.114, .242), (.0145, .0145, .0260), (0, d * .30, 0)), .013); c.cut(E((d * .0135, -.1305, .252), (.0072, .0085, .0130), (.4, 0, d * .3)), .004); c.crease([(d * .024, -.094, .262), (d * .0405, -.102, .240), (d * .0465, -.124, .226)], .0032, .0036)
    skin = Clay((-.11, -.30, 0), (.11, -.14, .3), .004); skin.D = skin.D * 0 + c.at(np.stack(np.meshgrid(*skin.ax, indexing='ij'), -1).reshape(-1, 3)).reshape(skin.D.shape); c.cut(E((0, -.206, .238), (.0520, .0115, .050)), .008); c.cut(E((0, -.207, .180), (.050, .017, .060)), .006); c.lipz = skin       # a hiss
    for d in (-1, 1):
        lip = lambda pts: [skin.snap((d * a, b, .1), (0, 0, 1), .3, l) for a, b, l in pts]; c.add(Pa(lip([(.071, -.2090, -.004), (.054, -.1900, -.001), (.030, -.1765, .0015), (.0115, -.1735, .0025), (0, -.1785, .0015)]), [.0030, .0080, .0112, .0118, .0106]), .009); c.add(Pa(lip([(.070, -.2110, -.004), (.045, -.2320, .0), (.018, -.2390, .002), (0, -.2385, .0015)]), [.0032, .0112, .0152, .0148]), .009)
        c.line([(d * .0075, -.138, .262), (d * .0085, -.162, .252)], .0050, .0028); c.push((d * .078, -.212, .195), (.011, .013, .016), -.009); c.crease(on([(d * .043, -.110, .2), (d * .064, -.145, .2), (d * .084, -.190, .2)]), .0052, .0046, .5)
    c.push((0, -.262, .215), (.036, .011, .030), -.008)
    for d, e in zip((-1, 1), M_EYE):
        c.add(E(e, (M_R + .0098,) * 3), .010); c.cut(Clay.field((e[0] - .06, e[1] - .04, e[2]), (e[0] + .06, e[1] + .045, e[2] + .08), lambda x, y, z, e=e, d=d: _almond(x - e[0], y - e[1], z - e[2], d)), .0028); c.cut(E(e, (M_R + .001,) * 3), .001)
        X = lambda a, y, e=e, d=d: (e[0] + d * a, e[1] + y, e[2] + .05); c.crease(on([X(-.046, .000), X(-.022, .0265), X(.010, .0345), X(.050, .0245)]), .0032, .0050); c.line(on([X(-.043, -.012), X(-.014, -.0265), X(.020, -.0225), X(.047, -.002)]), .0036, -.0030); c.crease(on([X(-.044, -.022), X(-.014, -.0430), X(.026, -.0400)]), .0040, .0026)
    for d in (-1, 1): c.crease(on([(d * .012, .046, .2), (d * .0175, .078, .2), (d * .013, .112, .2)]), .0034, .0050); c.push((d * .034, .070, .238), (.020, .013, .020), .006); c.crease(on([(d * .006, .030, .2), (d * .020, .021, .2)]), .0024, .0022)
    c.rough(.055, .0014, 3); c.rough(.018, .0006, 5, 2); return c
def medusa():
    rng = random.Random(8); K_, OFF = .455, Vector((0, .044, 0)); c = medusa_face(); IVO = K('bone', 0xeee0b8)
    c.cut(Clay.field((-.29, -.62, -.33), (.29, -.40, .34), lambda x, y, z: (y + .485 + .030 * np.sin(x * 21 + 1) + .018 * np.sin(z * 34 + x * 40)) * .8), .006)
    SK = K('petrified', (.52, .60, .47)); e = [(lump(c, 48000), SK)]
    for d, (x, y, z) in zip((-1, 1), M_EYE):
        f = Vector((-d * .06, -.03, 1)).normalized(); o = Vector((x, y, z)); e += [(ball(o, M_R * .985, sub=4), K('eye', 0xd8dc9a)), (ball(o + f * M_R * .72, .0250, (1, 1, .56), 4), Tint((.42, .95, .10), 'glow')), (ball(o + f * M_R * .86, .0200, (.22, .92, .54), 3), K('glaze', 0x030402)), (ball(o + f * M_R * .98 + Vector((-.008, .010, .001)), .0032, sub=2), Tint((1, 1, .92), 'glow'))]
    lz = lambda x, y: c.lipz.snap((x, y, .1), (0, 0, 1), .3, 0)[2]
    for d in (-1, 1): z = lz(.030, -.195); e.append((curl([(d * .0290, -.188, z - .022), (d * .0300, -.206, z - .009), (d * .0295, -.232, z - .004)], [.0066, .0054, .0005], 9), IVO)); e.append((curl([(d * .0370, -.228, z - .024), (d * .0375, -.214, z - .015), (d * .0370, -.203, z - .012)], [.0052, .0040, .0005], 8), IVO))
    e += [(ball((x, -.1935, lz(x, -.195) - .021), .0082, (.72, 1.05, .55), 3), IVO) for x in (-.0180, -.0061, .0061, .0180)]; e.append((ball((0, -.214, .150), .040, (1, .45, 1), 3), K('flesh', 0x4a1420)))
    for d, (x, y, z) in zip((-1, 1), M_EYE):                                                                       # kohl round the eyes
        up = [(a_ * .091 - .043, .0205 * max(0, math.sin(math.pi * a_ ** 1.25)) ** .75 - .0035 + a_ * .0165) for a_ in (0, .12, .3, .5, .7, .88, 1.0)] + [(.066, .0245)]; e.append((curl([c.snap((x + d * u, y + v, z + .03), (0, 0, 1), .10, .0004) for u, v in up], [.0012, .0026, .0034, .0036, .0036, .0034, .0030, .0006], 7, 1, 4), K('glaze', 0x0c0a08)))
    GR = [hexc(h) for h in (0x4f9a34, 0x2f8a3a, 0x78a832, 0x2a7a40, 0x5f9030, 0x3c9440)]; head = lambda p: (p - Vector((0, .10, -.04)))
    import shapes; full = shapes.ball; shapes.ball = lambda c, r, s=(1, 1, 1), sub=3: full(c, r, s, 1)          # twenty-odd heads: small eyes need few triangles
    O_ = Vector((0, .10, -.035)); scalp = lambda a, th, l=0.0: Vector(c.snap(tuple(O_), (math.sin(a) * math.sin(th), math.cos(th), math.cos(a) * math.sin(th)), .42, l)); hair0 = lambda a: 1.12 + .42 * min(1, abs(a) / 1.3) ** 1.6 + .35 * clamp((abs(a) - 1.3) / .8)
    n = 21                                                                                                       # rows of thin ones lie over the scalp from the hairline to the crown
    for i in range(n):
        a = (i / (n - 1) - .5) * 5.2; t0 = hair0(a); pts = [scalp(a + .075 * math.sin(k * 1.35 + i * 2.1), t0 + (.10 - t0) * k / 9, .010 + .004 * math.sin(k * 1.9 + i)) for k in range(10)] + [Vector((math.sin(a) * .01, .30, -.05))]; col = GR[i * 5 % 6]; bite = i % 2 == 1 and abs(a) < 1.5
        e.append(coil(pts, [.0145 if bite else .004, .0175 if bite else .014, .0205, .0225, .0235, .0235, .023, .022, .020, .018, .014], mul(col, .86), 3, 8))
        if bite: f = (pts[0] - pts[1]).normalized(); u = (pts[0] - O_).normalized(); e += viper(pts[0], f + u * .42, u, .074, col, (1.0, .74, .10), (.10, .34)[i % 4 == 1], True, True)
    # the big ones: (where round the head, how far down it, heading from straight up, length, sway, waves, phase, towards us, thickness)
    S_ = [(.35, .42, .20, .285, .042, 1.05, .4, .30, .0250), (.75, .62, .58, .330, .046, 1.10, 2.9, .30, .0255), (1.02, .84, .98, .320, .044, 1.05, .2, .34, .0255), (1.22, 1.08, 1.36, .345, .046, 1.15, 3.0, .36, .0250), (1.36, 1.34, 1.74, .325, .044, 1.05, .1, .40, .0245), (1.46, 1.62, 2.10, .330, .042, 1.10, 3.1, .44, .0240), (1.55, 1.92, 2.50, .290, .036, 1.00, .3, .46, .0230),
          (2.60, .45, .36, .400, .040, 1.10, 3.3, .22, .0225), (2.10, .80, .80, .430, .044, 1.10, .5, .26, .0225), (1.95, 1.10, 1.18, .420, .042, 1.10, 3.2, .30, .0220), (1.90, 1.40, 1.56, .420, .042, 1.10, .3, .34, .0220)]
    for d in (-1, 1):
        for i, (a, th, psi, L_, A_, fr, ph, zf, r) in enumerate(S_):
            psi += rng.uniform(-.07, .07); L_ *= rng.uniform(.92, 1.06); ph += (d > 0) * 1.1; col = GR[(i * 2 + (d > 0)) % 6]; root = scalp(d * a, th, -.020); u = Vector((d * math.sin(psi), math.cos(psi), 0)); s_ = Vector((d * math.cos(psi), -math.sin(psi), 0)); path = []
            for t in np.linspace(0, 1, 13): k = min(1, t / .30) ** 1.4; path.append(root + u * L_ * t + s_ * A_ * k * math.sin(math.tau * fr * t + ph) + Vector((0, 0, zf * L_ * t ** 1.3 + .016 * k * math.sin(math.tau * fr * t + ph + 1.4))))
            f = (path[-1] - path[-2]).normalized(); e.append(coil(path, [r * (.96 + .16 * math.sin(math.pi * min(1, t * 1.2))) * (1 - .30 * clamp((t - .70) / .30)) for t in np.linspace(0, 1, 13)], col, 3, 12)); e += viper(path[-1], f + Vector((-d * .10, 0, .75)), (0, 1, .1), .122 if i < 7 else .106, col, (1.0, .74, .10), (.10, .46, .34)[(i + (d > 0)) % 3], True, i >= 7)
    shapes.ball = full; e = turned(e, .02, -.24, .035, OFF, K_)
    e.append(crag([(0, -.197, -.012, .086), (-.080, -.203, .010, .056), (.082, -.204, .006, .054), (.0, -.204, .054, .056), (-.022, -.178, -.034, .058), (.034, -.180, -.022, .056)], K('stone', 0x6e675c), 6, 14000, amp=.0125)); e += [(blob((x, -.2095, z), r, i, .24, 1.9, 3, (1.15, .8, 1)), K('stone', 0x7a7266)) for i, (x, z, r) in enumerate(((-.128, .045, .010), (.130, .040, .011), (.052, .098, .008), (-.060, .094, .007), (.150, .0, .007)))]
    IM = Euler((.02, -.24, .035), 'XYZ').to_matrix().transposed()
    def paint(p, c_):
        k = kind_of(c_)
        if k == 'scales': return mix(c_, (.10, .20, .05), clamp(noise.noise(p * 26) * 1.2) * .35)
        if k != 'petrified': return c_
        p = IM @ (p - OFF) / K_; ax, y, z = abs(p.x), p.y, p.z; G = lambda cx, cy, cz, a, b, d_: math.exp(-(((ax - cx) / a) ** 2 + ((y - cy) / b) ** 2 + ((z - cz) / d_) ** 2)); n = noise.noise(p * 9 + Vector((3, 1, 7))); c = Tint(c_, k)
        c = mix(c, (.60, .56, .44), clamp(G(0, -.10, .27, .05, .05, .06) * .5 + G(.11, -.06, .16, .05, .035, .06) * .55)); c = mix(c, (.14, .17, .13), clamp(G(.0945, .030, .19, .060, .038, .06) * .80 + G(.040, .03, .22, .02, .03, .04) * .35)); c = mix(c, (.34, .07, .10), clamp(G(0, -.181, .24, .060, .013, .05) * 1.3 + G(0, -.234, .23, .054, .015, .05) * 1.3) * .95); by = float(np.interp(ax, [.014, .055, .114, .170], [.066, .076, .108, .104])); c = mix(c, (.07, .10, .06), clamp(1.5 - abs(y - by) / .0055) * clamp((ax - .016) / .012) * clamp((.176 - ax) / .03) * (z > .05) * .85); c = mix(c, (.06, .03, .03), clamp(1.4 * (abs(y + .206) < .013) * (ax < .052) * (z < .212) * (z > .06)))
        c = mix(c, (.22, .30, .20), st(ax, .150, .205) * .35 + G(.150, -.150, .10, .05, .06, .06) * .40); sn = clamp((-.150 - y + p.x * .42 + n * .16 + .05 * noise.noise(p * 24)) / .085) if z > -.2 else 1.0; sn = max(sn, clamp((.030 - ((p - Vector((.150, .150, .13))).length - .055) + n * .05) / .045) * .9); return Tint(tuple(mix(c, (.47, .455, .42), sn)), k)
    relic('medusa', e, paint, fit=(.50, .50), tex=2048, fs=2.3, glow=1.7, gpaint=lambda P, N, C: np.where((C.sum(1) > 2.7)[:, None], C, np.array((.10, .55, .04)) + (np.array((.72, 1, .28)) - np.array((.10, .55, .04))) * (np.clip(N[:, 2:], 0, 1) ** 3)))

# ---------------- Pandora ----------------
VILE = Tint((.36, 1.0, .16), 'glow')
def pandora():
    rng = random.Random(6); EB, EB2, INK_ = K('wood', 0x4e2a1c), K('wood', 0x36190f), K('glaze', 0x0c0906); W, D, Y0, Y1 = .172, .112, -.176, -.010; e = []
    # the chest: panels, posts, mouldings
    for z, back in ((D - .010, 0), (-D, 1)): e.append((cut_plate([(-W, Y0), (W, Y0), (W, Y1), (-W, Y1)], [], z, z + .010, .002, 2), EB))
    for d in (-1, 1): e += turned([(cut_plate([(-D + .009, Y0), (D - .009, Y0), (D - .009, Y1), (-D + .009, Y1)], [], 0, .010, .002, 2), EB)], 0, d * math.pi / 2, 0, (d * (W - .010), 0, 0))
    e.append((box((0, Y0 + .005, 0), (W * 2 - .02, .012, D * 2 - .02)), EB2))
    ring_ = lambda prof, off=0.0: [(moulding(dense([(x, -z) for x, z in rrect(-W - off, -D - off, W + off, D + off, .008, 4)][::-1], .03), prof), None)]
    def band(y, prof, col): return [((([V(T(v).x, T(v).z + y, -T(v).y) for v in g[0]]), g[1]), col) for g, _ in ring_(prof)]
    e += band(Y0, [(-.012, -.010), (.010, -.010), (.0145, -.004), (.0145, .003), (.0080, .007), (.0050, .013), (.0012, .016), (-.012, .016)], AU) + band(Y1, [(-.012, -.016), (.0012, -.016), (.0050, -.011), (.0065, -.006), (.0105, -.003), (.0105, .003), (.0050, .006), (-.012, .006)], AU)
    for sx in (-1, 1):
        for sz in (-1, 1):
            e.append((tube([(sx * (W + .0005), y, sz * (D + .0005)) for y in np.linspace(Y0 + .008, Y1 - .008, 9)], [.0088] * 9, 10), OLD)); e += [(loop((sx * (W + .0005), y, sz * (D + .0005)), .0094, .0026, (0, 1, 0), 26, 7), AU) for y in (Y0 + .024, (Y0 + Y1) / 2, Y1 - .024)]
            e.append((vessel([(.001, .004), (.020, .004), (.0225, -.002), (.0190, -.008), (.0120, -.013), (.0100, -.018), (.0150, -.023), (.0210, -.028), (.0205, -.034), (.0140, -.0375), (.001, -.0380)], AU, 40, 40, None, (sx * (W - .012), Y0 - .0040, sz * (D - .012)))))
    # front: Greek keys, palmettes, scrolls and the lock
    e += keys(-W + .014, W - .014, Y1 - .0405, .0225, D - .001, .0042, 13, AU); e += [(tube([(x, y, D + .0012) for x in np.linspace(-W + .010, W - .010, 9)], [.0022] * 9, 7), OLD) for y in (Y1 - .045, Y0 + .022)]
    for d in (-1, 1):
        e += leafy((d * .098, Y0 + .040, D + .0010), .056, AU, 7, 2.5); e += scroll((d * .062, Y0 + .046, D + .0020), .0165, 1.8, .0036, AU, -d, 1.4) + scroll((d * .134, Y0 + .046, D + .0020), .0165, 1.8, .0036, AU, d, 1.4); e.append((curl([(d * .062, Y0 + .028, D + .002), (d * .098, Y0 + .034, D + .003), (d * .134, Y0 + .028, D + .002)], [.0028, .0034, .0028], 7), AU))
        side = lambda ps: turned(ps, 0, d * math.pi / 2, 0, (d * W, 0, 0)); e += side(keys(-D + .014, D - .014, Y1 - .0405, .0225, -.001, .0042, 8, AU) + leafy((0, Y0 + .034, .0010), .068, AU, 7, 2.6) + scroll((-.046, Y0 + .044, .0020), .0175, 1.8, .0036, AU, -1, 1.4) + scroll((.046, Y0 + .044, .0020), .0175, 1.8, .0036, AU, 1, 1.4))
    y0 = Y0 + .064; e += [(cut_plate([(math.cos(a) * .029 * (1 + .10 * math.cos(a * 8)), y0 + math.sin(a) * .029 * (1 + .10 * math.cos(a * 8))) for a in np.linspace(0, math.tau, 73)[:-1]], [], D, D + .0075, .0022, 2), AU), (hoopish((0, y0, D + .0075), .0185, .0024), OLD), (ball((0, y0 + .0035, D + .0070), .0048, (1, 1, .6), 3), INK_), (box((0, y0 - .0050, D + .0072), (.0042, .0130, .0042)), INK_)]; e += [(ball((math.cos(a) * .0240, y0 + math.sin(a) * .0240, D + .0076), .0019, sub=2), OLD) for a in np.arange(12) / 12 * math.tau]
    # the lid: a barrel on hinges, pushed up from inside
    H_ = .062; arc = lambda v, o=0.0: (math.cos(v * math.pi) * (D + .004 + o), math.sin(v * math.pi) ** .80 * (H_ + o)); LW = W + .004; lid = [(grid_shell(lambda u, v: Vector(((u - .5) * 2 * LW, arc(v)[1], arc(v)[0])), 40, 36, .0095), EB)]
    if LW:
        for d in (-1, 1):
            half = [(arc(v)[0], arc(v)[1]) for v in np.linspace(0, 1, 33)]; lid += turned([(cut_plate(half, [], 0, .010, .002, 2), EB)], 0, d * math.pi / 2, 0, (d * (LW - .010), 0, 0)); lid.append((tube([(d * LW, arc(v, .001)[1], arc(v, .001)[0]) for v in np.linspace(0, 1, 41)], [.0060] * 41, 9), AU)); lid += turned(leafy((0, .010, .0010), .046, AU, 5, 2.2), 0, d * math.pi / 2, 0, (d * LW, 0, 0))
        for x in (-.108, 0, .108): lid.append((strap([(x, arc(v, .003)[1], arc(v, .003)[0]) for v in np.linspace(.0, 1, 21)], (.030 if x else .036, 0, 0), .0060, 2, .15), OLD)); lid += [(ball((x + s * (.0105 if x else .0130), arc(v, .0062)[1], arc(v, .0062)[0]), .0030, sub=2), AU) for s in (-1, 1) for v in np.linspace(.06, .94, 13)]
        for x in (-.054, .054): lid += turned(leafy((0, -.030, .0010), .060, AU, 7, 2.6) , -.86, 0, 0, (x, arc(.30, .0015)[1], arc(.30, .0015)[0]))
        lid += [(tube([(x, .0, s * (D + .0045)) for x in np.linspace(-LW, LW, 13)], [.0062] * 13, 9), AU) for s in (1, -1)]; lid += [(strap([(0, .012, D + .0110), (0, -.006, D + .0125), (0, -.030, D + .0095)], (.022, 0, 0), .0050, 5), AU), (ball((0, -.028, D + .0125), .0062, (1, 1, .6), 3), K('gem', 0x2fae2a)), (hoopish((0, -.028, D + .0125), .0070, .0018), OLD)]
    TILT = -.56; hinge = Vector((0, Y1 + .008, -D - .003)); e += [(([V(*(Euler((TILT, 0, .035), 'XYZ').to_matrix() @ (T(v) - Vector((0, 0, -D - .004))) + hinge)) for v in vs], fs), c_) for (vs, fs), c_ in lid]; e += [(tube([(x + q, Y1 + .008, -D - .006) for q in (-.016, 0, .016)], [.0065] * 3, 9), AU) for x in (-.09, .09)]
    # something inside has hold of the rim
    BN = K('bone', 0x9aa27a)
    for x0, sg, n in ((-.098, 1, 4), (.112, -1, 3)):
        for i in range(n):
            x = x0 + sg * i * .0215; h = (0, .006, .008, .001)[i]; P = [(x - sg * .010, Y1 - .030, D - .062), (x - sg * .004, Y1 + .024 + h, D - .026), (x, Y1 + .018 + h * .6, D + .014), (x + sg * .002, Y1 - .022 + h, D + .0225)]
            for k in range(3): e += slim(phalanx(P[k], P[k + 1], (.0074, .0066, .0056)[k], False, BN), .34)
            f = (Vector(P[3]) - Vector(P[2])).normalized(); t = Vector(P[3]); e.append((curl([t - f * .004 + Vector((0, 0, .001)), t + f * .010 + Vector((0, 0, .0030)), t + f * .022 - Vector((0, 0, .0030))], [.0050, .0040, .0004], 7), K('horn', 0x2a2418)))
    # the glow: a boil of vapour and wisps creeping out
    vap = [(grid_shell(lambda u, v: Vector(((u - .5) * 2 * (W - .012), Y1 - .026 + .020 * noise.noise(Vector((u * 4.4, v * 3.2, 1))) + .006 * noise.noise(Vector((u * 10, v * 7, 4))), (.5 - v) * 2 * (D - .012))), 60, 40, .004), VILE)]
    for x, z, s, l in ((-.030, .050, 1, 1.0), (.030, .070, -1, .85), (.076, .030, 1, 1.15), (-.075, .020, -1, .9), (.0, .015, 1, 1.2)):
        P = [Vector((x, Y1 - .030, z)), Vector((x + s * .010, Y1 + .020 * l, z + .030)), Vector((x - s * .014, Y1 + .050 * l, z + .066)), Vector((x + s * .016, Y1 + .080 * l, z + .078)), Vector((x + s * .004, Y1 + .116 * l, z + .068)), Vector((x + s * .020, Y1 + .140 * l, z + .072))]; P = [Vector((p.x, p.y, min(p.z, D + .030))) for p in P]; vap.append((curl(P, [.012, .0105, .0090, .0072, .0046, .0006], 10, 1, 6), VILE))
        if l > .95: q = P[2]; vap += [(curl([q, q + Vector((-s * .022, .012, .008)), q + Vector((-s * .030, .034, .006)), q + Vector((-s * .018, .046, .008))], [.0070, .0052, .0034, .0005], 8, 1, 5), VILE)]
    def paint(p, c_):
        k = kind_of(c_)
        if k == 'glow': return c_
        g = math.exp(-(max(0, abs(p.y - Y1 - .035) - .035) / .035) ** 2) * st(-abs(p.x), -W - .01, -W + .03) * st(D + .012 - p.z, 0, .03) * st(p.z, -D - .01, -D + .03); return mix(c_, (.26, .62, .10), g * (.60 if k == 'wood' else .30))
    def gp(P, N, C): t = np.clip((P[:, 1] - Y1 + .03) / .15, 0, 1); f = np.abs(N[:, 2]); base = ramp3(t, ((0, (.62, 1, .30)), (.25, (.30, .92, .12)), (.7, (.12, .62, .10)), (1, (.05, .34, .08)))); k = (f ** 2.5 * (1 - t) ** .6 * .75)[:, None]; return base * (1 - k) + np.array((.90, 1, .66)) * k
    size = lambda ps: [(([V(T(v).x * BOX[0], T(v).y * BOX[1], T(v).z * BOX[0]) for v in vs], fs), c_) for (vs, fs), c_ in ps]; back_ = np.array((BOX[0], BOX[1], BOX[0]))
    stood('pandora', turned(size(e), 0, BOX[2], 0), lambda p, c_: paint(Vector(np.array(p) @ PM / back_), c_), extra={'glow': turned(size(vap), 0, BOX[2], 0)}, gpaint=lambda P, N, C: gp(P @ PM / back_, N @ PM, C), tex=2048, glow=1.25)
BOX = (.775, .90, -.36)                                               # width, height, turn
PM = np.array(Euler((0, BOX[2], 0), 'XYZ').to_matrix())            # rows times this turns a point back

# ---------------- Sisyphus ----------------
ROCK_PATH, ROCK_R = ((-.088, -.120, .042), (.080, .142, .004)), .060
def rock():
    a, b = np.array(ROCK_PATH[0]), np.array(ROCK_PATH[1]); c = Clay((-.172, -.236, -.122), (.176, .180, .140), .0017); d = (b - a) / np.linalg.norm(b - a); n_ = np.array((-d[1], d[0], 0)) / math.hypot(d[0], d[1]); foot, head = a - n_ * ROCK_R * .82, b - n_ * ROCK_R * .82
    tx = [-.18, -.150, foot[0] - .055, foot[0], head[0], head[0] + .022, .150, .18]; ty = [-.196, -.189, -.180, foot[1], head[1], head[1] + .020, head[1] + .032, head[1] + .010]; mid = lambda x: np.interp(x, [a[0], b[0]], [a[2], b[2]])
    def hill(x, y, z):                                                                       # layered rock, leaning a little, each layer weathered back differently
        lay_ = y - x * .20 + .006 * np.sin(z * 30 + x * 14); lay_ = lay_ + .0125 * np.sin(lay_ * 61 + 1) + .006 * np.sin(lay_ * 143); i_ = np.floor(lay_ / .031); st_ = np.abs((lay_ / .031) % 1 - .5) * 2; back = .0075 * np.sin(i_ * 2.7 + 1) ; w = np.interp(y, [-.22, -.12, .02, .12], [.098, .084, .068, .058]) + back + .0045 * (1 - st_ ** 5) + .006 * np.sin(x * 38 + y * 12); zz = z - mid(x) * .75 + .008
        return np.maximum(np.maximum((y - np.interp(x, tx, ty)) * .62, (np.abs(zz) - w) * .85), np.maximum(-.143 - x - .005 * np.sin(z * 60), x - (np.interp(y, [-.22, .05, .12], [.135, .134, .126]) + back + .0045 * (1 - st_ ** 5) + .006 * np.sin(z * 45 + y * 10))))
    c.add(Clay.field((-.172, -.236, -.122), (.176, .180, .140), hill), .006)
    for x, y, z, r, k in ((.146, -.10, .055, .030, .6), (.005, -.150, .112, .024, .5), (.100, -.030, .090, .026, .5), (.10, -.05, -.080, .045, .6), (.138, .055, -.035, .030, .7), (.060, -.105, .100, .022, .4)): c.cut(Clay.slab((x, y, z), (r, r * .7, r * .8), .005, (k * .4, k * 2.1 + x * 9, k * .5)), .007)
    c.rough(.040, .0042, 4, 5); c.rough(.012, .0013, 7, 2); c.cut(Pa([tuple(a - d * .004), tuple(b + d * .002)], [ROCK_R * 1.035] * 2, 1), .007)               # the groove it has worn
    for o in (-.030, .0, .026): c.line([c.snap(tuple(a + (b - a) * t - n_ * ROCK_R * .9 + np.array((0, 0, o + .004 * math.sin(t * 9 + o * 90)))), tuple(n_), .05, 0) for t in np.linspace(.03, .97, 9)], .0026, -.0030, 4)
    c.cut(Clay.slab((0, -.2665, 0), (.4, .0500, .4), .002), .002); HILL, SLAB = K('stone', 0x8f8068), K('stone', 0xb9ae9a); e = [(lump(c, 46000), HILL)]; top = lambda x, z: c.snap((x, .0, z), (0, 1, 0), .24, 0)
    # whoever pushed before
    e += turned(skull(3600, False, 0, 0xd2c096), -.20, -.55, .28, (.088, -.1885, .112), .050); e += femur((-.006, -.2085, .122), (.050, -.2075, .130), .0066)
    for i, (x, z, r) in enumerate(((-.118, .110, .0095), (-.096, .124, .0070), (-.132, .092, .0065), (-.050, .124, .0080), (.124, .106, .0075), (.132, .086, .0055), (.036, .110, .0060))): e.append((blob((x, max(-.2085, top(x, z)[1] + r * .4 if abs(z) < .10 else -.2085), z), r, i, .26, 1.9, 3, (1.15, .82, 1)), HILL))
    for i, (x, z) in enumerate(((-.138, .070), (.122, .022), (-.020, .092), (.108, -.040), (-.120, -.040))):                      # dead grass
        q = Vector(top(x, z)); rg = random.Random(i); e += [(curl([q - Vector((0, .003, 0)), q + Vector((dx * .35, h * .6, dz * .35)), q + Vector((dx, h, dz))], [.0012, .0010, .0002], 5), K('leaf', 0x8a7a3a)) for dx, dz, h in ((rg.uniform(-.016, .016), rg.uniform(-.012, .012), rg.uniform(.014, .034)) for _ in range(13))]
    c = Clay((-.083, -.083, -.083), (.083, .083, .083), .00125); c.add(E((0, 0, 0), (ROCK_R * .995, ROCK_R * .985, ROCK_R)), .002); rg = random.Random(3)
    for _ in range(26): u = Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 1))).normalized(); R = rg.uniform(.5, 1.0); c.cut(E(tuple(u * (ROCK_R + .150 * R - rg.uniform(.0018, .0050))), .150 * R), .003)                        # flat chips
    c.rough(.030, .0032, 5, 4); c.rough(.008, .0009, 8, 2)
    for s0 in range(5):
        u = Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 1))).normalized(); v = u.cross(Vector((rg.gauss(0, 1), 1, .3))).normalized(); w = u.cross(v); c.line([tuple(c.snap((0, 0, 0), tuple((u * math.cos(t) + v * math.sin(t) + w * .16 * math.sin(t * 6 + s0)).normalized()), .09, 0)) for t in np.linspace(0, 1.3 + .5 * (s0 % 2), 12)], .0018, -.0062, 3)
    for sx in (-1, 1):                                                                                          # two hands, worn into it over the years
        for f0, l0, wd in ((-.42, .30, .0052), (-.14, .36, .0056), (.12, .35, .0055), (.38, .28, .0048)): c.line([tuple(c.snap((0, 0, 0), tuple(Euler((-.10 - l0 * t, sx * .52 + f0 * (.55 + .5 * t), 0), 'XYZ').to_matrix() @ Vector((0, 0, 1))), .09, 0)) for t in np.linspace(.35, 1.25, 6)], wd, -.0030, 3)
        c.push(tuple(Euler((.02, sx * .52, 0), 'XYZ').to_matrix() @ Vector((0, 0, ROCK_R))), (.0150, .0120, .010), -.0034)
    A_, D_, LEN = Vector(a), Vector(d), float(np.linalg.norm(b - a))
    def paint(p, c_):                                                                                           # paler where it has been rolled, over and over
        if kind_of(c_) != 'stone' or p.length < 0: return c_
        t = (p - A_).dot(D_); r = (p - A_ - D_ * clamp(t, 0, LEN)).length; return mix(c_, (.80, .73, .60), clamp((ROCK_R * 1.13 - r) / .006) * .62 * (.75 + .5 * noise.noise(p * 40)))
    relic('rock', e, lambda p, c_: paint(p, c_) if tuple(c_)[:3] == tuple(HILL)[:3] else c_, fit=None, extra={'ball': [(lump(c, 22000), SLAB)]}, tex=1536)

# ---------------- Icarus ----------------
def plume(a, b, w, col, bend=.08, burn=0.0, seed=1, thick=.0024, nu=34, nv=10, cup=.24, face=(0, 0, 1)):
    """a flight feather. burn eats into the end of it"""
    a, b, f = Vector(a), Vector(b), Vector(face).normalized(); d = b - a; L_ = d.length; d = d.normalized(); s = f.cross(d).normalized(); f = d.cross(s); mid = lambda t: a + d * L_ * t + s * bend * L_ * 4 * t * (1 - t) + f * .03 * L_ * 4 * t * (1 - t); prof = lambda t: w * (min(1, (t / .20)) ** .7) * (1 if t < .62 else math.sqrt(max(0, 1 - ((t - .62) / .38) ** 2.4))) + w * .04; rg = random.Random(seed); gaps = [(sd, rg.uniform(.25, .95), rg.uniform(.10, .45), rg.uniform(.010, .020)) for sd in (-1, 1) for _ in range(2)]
    def top(u, v):
        e = v * 2 - 1; sd = 1 if e > 0 else -1; t = 1 - (1 - u) ** 1.35; end = 1 - burn * (.24 + .20 * noise.noise(Vector((e * 2.6, seed * 3.7, 1))) + .10 * noise.noise(Vector((e * 9, seed, 5)))); t *= end; W_ = prof(t) * (1.12 if sd > 0 else .84); cut = 1.0
        for g, at, dp, wd in gaps:
            if g == sd: cut -= dp * max(0, 1 - abs(t - at) / wd) * abs(e)
        q = mid(min(1, t + .045 * abs(e) * (1 - t))); return q + s * e * W_ * cut + f * (-abs(e) ** 1.5 * W_ * cup + .0008 * math.sin(t * 160 + sd * 2) + burn * .010 * abs(e) * max(0, t - .5) * math.sin(e * 5 + seed))
    k = 1 - burn * .20; return [(grid_shell(top, nu, nv, thick), col), (tube([mid(t * k) + f * thick * .35 for t in np.linspace(-.04, .95, 12)], [w * .085 * (1.2 - t) + .0005 for t in np.linspace(0, 1, 12)], 6), K('horn', 0xe4d4a8))]
def icarus():
    rng = random.Random(12); arm = [(-.150, -.215, 0), (-.168, -.100, 0), (-.150, .030, 0), (-.095, .135, 0), (-.010, .190, 0), (.055, .200, 0)]; q, _ = spline(arm, [0] * 6, 16); Q = [Vector(p) for p in q]; A = lambda t: Q[min(len(Q) - 1, int(t * (len(Q) - 1)))]; e = []; heat = Vector((.300, .270, 0)); HOT = lambda p: clamp(1.25 - (Vector((p.x, p.y, 0)) - heat).length / .235)
    for layer, (n, l0, l1, w, z) in enumerate(((17, .170, .335, .0275, .0), (16, .115, .195, .0245, .011), (15, .070, .112, .0205, .021), (15, .040, .062, .0165, .029))):
        for i in range(n):
            t = .06 + .93 * i / (n - 1); an = math.radians(-64 + 84 * t ** 1.15 + rng.uniform(-2, 2)); L_ = (l0 + (l1 - l0) * t ** .85) * rng.uniform(.95, 1.05); p = A(t) + Vector((0, 0, z + .0012 * (i % 2))); o = p + Vector((math.cos(an) * L_, math.sin(an) * L_, -.006 - z * .55)); burn = clamp((HOT(o) - .25) * 1.5) if layer < 3 else 0; c = K('feather', rng.choice((0xf6eed8, 0xefe3c6, 0xe9dcbc, 0xfaf4e4))); e += plume(p, o, w * rng.uniform(.94, 1.06), c, .055 * (1.2 - t), burn, i * 7 + layer * 31, .0022, 34 if layer == 0 else 24, 10)
    # his father's frame: two laths, lashings, a harness
    WD, LE, RP = K('wood', 0x9a6a38), K('leather', 0x6e3e1e), K('rope', 0xd8bd84); e.append((tube([tuple(p + Vector((-.010, 0, .026))) for p in Q[::3]], [.0088 - .0030 * k / len(Q[::3]) for k in range(len(Q[::3]))], 10), WD)); e.append((tube([tuple(p + Vector((-.004, .004, -.016))) for p in Q[::3]], [.0080 - .0025 * k / len(Q[::3]) for k in range(len(Q[::3]))], 10), WD))
    for k in range(5): t = .20 + .19 * k; p = A(t); an = math.radians(-64 + 84 * t ** 1.15); e.append((tube([p + Vector((0, 0, -.016)), p + Vector((math.cos(an) * .10, math.sin(an) * .10, -.018)), p + Vector((math.cos(an) * (.15 + .09 * t), math.sin(an) * (.15 + .09 * t), -.018))], [.0052, .0042, .0026], 8), WD))
    for t in (.10, .27, .45, .63, .80, .95):
        p = A(t); d = (A(min(1, t + .03)) - A(max(0, t - .03))).normalized(); u = Vector((-d.y, d.x, 0)); R1, R2 = .0165, .0300; turns = 5; e.append((tube([p + Vector((-.006, 0, .005)) + d * (s_ / (24 * turns) - .5) * .026 + u * math.cos(s_ / 24 * math.tau) * R1 + Vector((0, 0, math.sin(s_ / 24 * math.tau) * R2)) for s_ in range(24 * turns + 1)], [.0027] * (24 * turns + 1), 6), RP))
    e += [(strap([(-.166, -.150, .034), (-.200, -.165, .048), (-.222, -.200, .036), (-.212, -.240, .014), (-.176, -.252, -.004), (-.146, -.226, -.018)], [(0, .024, .004), (.010, .022, 0), (.022, .006, 0), (.018, -.014, 0), (.0, -.024, 0), (-.012, -.020, 0)], .0062, 8), LE), (strap([(-.172, -.086, .032), (-.206, -.080, .050), (-.238, -.108, .042), (-.240, -.150, .026), (-.214, -.176, .010)], [(0, .022, .004), (.008, .022, 0), (.022, .008, 0), (.022, -.006, 0), (.014, -.018, 0)], .0060, 8), LE)]; e += turned(buckle((0, 0, 0), .030, .030, .0032, BRZ), 0, -.5, .45, (-.224, -.186, .0445)) + turned(buckle((0, 0, 0), .028, .028, .0030, BRZ), 0, -.5, .3, (-.232, -.094, .0520))
    # the wax lets go
    c = Clay((-.215, -.245, -.012), (.125, .245, .072), .0021); up = [tuple(A(t) + Vector((.012, -.004, .026 + .004 * math.sin(t * 40)))) for t in np.linspace(.05, .99, 26)]; c.add(Pa(up, [.0125 + .0035 * math.sin(k * 2.3) for k in range(26)], 2, (1, 1, .85)), .006); ends = []
    for i in range(22):
        t = .07 + .92 * i / 21; p = A(t) + Vector((.016 + rng.uniform(-.004, .008), -.004, .030)); L_ = rng.uniform(.022, .060) * (1 + 1.3 * t); w = rng.uniform(.80, 1.25); g_ = lambda k, zz: tuple(p + Vector((.004 * math.sin(i + k * 3), -L_ * k, zz))); c.add(Pa([g_(0, 0), g_(.35, .005), g_(.75, .003), g_(1, .001)], [.0068 * w, .0052 * w, .0036 * w, .0054 * w], 4), .005); c.add(E(g_(1.03, .001), (.0060 * w, .0085 * w, .0060 * w)), .003)
    for i in range(14): t = rng.uniform(.1, .95); p = A(t) + Vector((rng.uniform(.0, .030), rng.uniform(-.012, .006), .030)); c.add(E(tuple(p), (rng.uniform(.007, .013), rng.uniform(.005, .009), .007)), .005)
    c.rough(.020, .0012, 3, 3); e.append((lump(c, 26000), K('wax', 0xe8bc58))); gl = []
    for i in range(44):                                                                                        # sparks still eating along the burnt edge
        a_ = rng.uniform(-2.9, -.9); r_ = rng.uniform(.085, .165); p = heat + Vector((math.cos(a_) * r_, math.sin(a_) * r_, 0)); gl.append((p, rng.uniform(.0010, .0022)))
    def paint(p, c_):
        k = kind_of(c_)
        if k in ('feather', 'horn'):
            h = HOT(p) + .16 * noise.noise(p * 34) + .07 * noise.noise(p * 110); c = mix(c_, (.62, .42, .20), clamp((h - .16) * 4) * .75); c = mix(c, (.20, .10, .05), clamp((h - .34) * 5)); c = mix(c, (.030, .024, .022), clamp((h - .50) * 5)); return mix(c, (.95, .30, .04), math.exp(-((h - .60) / .030) ** 2) * .9)
        if k == 'wood': return mix(c_, (.06, .04, .03), clamp((HOT(p) - .10) * 2.5))
        if k == 'wax': return mix(c_, (.62, .34, .10), clamp(noise.noise(p * 22) * 1.1) * .5)
        return c_
    relic('icarus', e, paint, fit=(.50, .50), tex=2048)

# ---------------- Narcissus ----------------
@kind('mirror', round=.0008)
def _(g):
    """old silvered glass: bright, a little foxed towards the edges"""
    n = g.noise(g.P, 9, 5); f = g.ramp(g.noise(g.P, 46, 6, .7) + (n - .5) * .9, .66, .80); c = g.mix(n * .35, g.tint, g.scale(g.tint, .70)); return g.mix(f * .55, c, g.lin(0x2a2018)), .045 + f * .35 + n * .03, 1.0 - f * .4, (n - .5) * .0002
GLASS = (0, .074, .0165)                                            # where game.js shows the relic it is copying
def daffodil(c, n_, r, seed=0, lean=0.0):
    """a narcissus: six white petals round a ruffled orange trumpet"""
    rng = random.Random(seed); c, n = Vector(c), Vector(n_).normalized(); u = n.cross(Vector((0, 1, 0)) if abs(n.y) < .9 else Vector((1, 0, 0))).normalized(); w = n.cross(u); out = []
    for i in range(6):
        a = i / 6 * math.tau + lean + rng.uniform(-.06, .06); q = u * math.cos(a) + w * math.sin(a); b = i % 2; out += leaf(c + q * r * .10 - n * .0012 * b, c + q * r * rng.uniform(.94, 1.06) + n * r * (.10 - .16 * b + rng.uniform(-.05, .05)), r * .36, K('leaf', (0xf8f4e6, 0xefe9d4)[b]), 0, n, .10, .0014, 18, 10, stalk=0)
    cup = lambda t, a: (math.sin(a) * r * (.10 + .19 * t ** .8) * (1 + .10 * t ** 3 * math.sin(a * 9)), r * (.02 + .34 * t) + r * .03 * t ** 3 * math.sin(a * 9 + 1), math.cos(a) * r * (.10 + .19 * t ** .8) * (1 + .10 * t ** 3 * math.sin(a * 9))); inn = lambda t, a: tuple(q * k for q, k in zip(cup(1 - t, a), (.84, 1.0, .84)))
    out.append((aim(loft(lambda t, a: cup(t * 2, a) if t <= .5 else inn(t * 2 - 1, a), 20, 54), c, n), K('leaf', 0xf09a1c))); out += [(aim(tube([(math.sin(a) * r * .05, r * .02, math.cos(a) * r * .05), (math.sin(a) * r * .08, r * .30, math.cos(a) * r * .08)], [r * .016, r * .022], 6), c, n), K('leaf', 0xf6d84a)) for a in np.arange(5) / 5 * math.tau]; return out
def mirror():
    rng = random.Random(5); GX, GY = 0, GLASS[1]; RG = .1085; e = [(turned([(facing([(.001, -.016), (.116, -.014), (.130, -.006), (.1345, .002), (.128, .010), (.119, .0125), (.112, .010), (.1105, .0030), (.001, .0030)], 96), BRZ)], 0, 0, 0, (GX, GY, 0))[0])]
    circ = lambda r, z, th, col, n=96, s=9: (tube([(GX + math.cos(a) * r, GY + math.sin(a) * r, z) for a in np.linspace(0, math.tau, n + 1)], [th] * (n + 1), s), col); e += [circ(.1110, .0115, .0036, AU), circ(.1335, .0035, .0040, AU), circ(.1200, .0120, .0016, OLD), circ(.1290, .0095, .0016, OLD), (facing([(.001, .0030), (RG + .002, .0030), (RG + .002, .0060), (.001, .0060)], 72), K('glaze', 0x050506))]; e[-1] = turned([e[-1]], 0, 0, 0, (GX, GY, 0))[0]
    e += [(ball((GX + math.cos(a) * .1245, GY + math.sin(a) * .1245, .0125), .0034, sub=2), AU) for a in np.arange(52) / 52 * math.tau]
    # the glass: shards round one blow, each lying a hair crooked so it catches its own light
    I = Vector((.034, .030)); n = 13; ang = [(k + rng.uniform(-.30, .30)) / n * math.tau for k in range(n)]; rim = []
    for a in ang: d = Vector((math.cos(a), math.sin(a))); b = I.dot(d); rim.append(-b + math.sqrt(b * b - I.length_squared + RG * RG))
    P = [[I + Vector((math.cos(a + w), math.sin(a + w))) * L_ * q for q, w in ((.0, 0), (rng.uniform(.13, .22), rng.uniform(-.10, .10)), (rng.uniform(.40, .62), rng.uniform(-.09, .09)))] + [I + Vector((math.cos(a), math.sin(a))) * L_] for a, L_ in zip(ang, rim)]; cracks = []; lost = (9, 2)
    for k in range(n):
        q, nx = P[k], P[(k + 1) % n]; a0, a1 = (math.atan2(v.y, v.x) for v in (q[3], nx[3])); a1 += math.tau * (a1 < a0); arc = [Vector((math.cos(a), math.sin(a))) * RG for a in np.linspace(a0, a1, 12)][1:-1]; join = rng.random() < .35 and k != lost[0]; cracks.append([I] + q[1:])
        for j, poly in enumerate(([q[0], q[1], nx[1]], [q[1], q[2], nx[2], nx[1]], [q[2], q[3]] + arc + [nx[3], nx[2]]) if not join else ([q[0], q[1], nx[1]], [q[1], q[2], q[3]] + arc + [nx[3], nx[2], nx[1]])):
            if (k, j) == lost: SH = poly; continue
            if j: cracks.append([poly[0], poly[-1]])
            m = sum(poly, Vector((0, 0))) / len(poly); tx, ty = rng.gauss(0, .020), rng.gauss(0, .020); ins = [v + (m - v).normalized() * .00075 for v in poly]; N = len(ins); z = lambda v: .0112 + (v.x - m.x) * tx + (v.y - m.y) * ty; e.append((([V(GX + v.x, GY + v.y, z(v)) for v in ins] + [V(GX + v.x, GY + v.y, .0065) for v in ins], [tuple(range(N)), tuple(range(N, 2 * N))[::-1]] + [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]), K('mirror', rng.choice((0xb8c4d0, 0xa8b6c6, 0xc6d0d8)))))
    for q in cracks: e.append((tube([(GX + v.x, GY + v.y, .0194) for v in q], [.00075] * len(q), 5), K('glaze', 0x08080a)))
    m = sum(SH, Vector((0, 0))) / len(SH); R3 = Euler((-1.545, .7, .0), 'XYZ').to_matrix(); base = Vector((.088, -.2142, .072)); N = len(SH); e.append((([V(*(R3 @ Vector((v.x - m.x, v.y - m.y, .0015 * s)) + base)) for s in (1, -1) for v in SH], [tuple(range(N)), tuple(range(N, 2 * N))[::-1]] + [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]), K('mirror', 0xc6d0d8)))      # the piece that fell out
    # handle and foot
    e += [(vessel([(.001, -.036), (.012, -.038), (.0185, -.046), (.0265, -.052), (.0285, -.060), (.0225, -.068), (.0150, -.072), (.0175, -.078), (.0175, -.083), (.0130, -.088), (.0125, -.110), (.0150, -.135), (.0150, -.150), (.0118, -.166), (.0165, -.171), (.0165, -.177), (.0110, -.181), (.0190, -.188), (.0420, -.198), (.0560, -.205), (.0600, -.211), (.0580, -.2165), (.001, -.2165)], BRZ, 90, 60), BRZ)[0]]; e += [(lathe([(r - .004, y - .0032), (r, y - .0022), (r + .0012, y), (r, y + .0022), (r - .004, y + .0032)], 44), AU) for r, y in ((.0290, -.0600), (.0188, -.0805), (.0178, -.1740), (.0600, -.2105))]
    for k in range(10): a = k / 10 * math.tau; e.append((tube([(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((.0128, -.092), (.0132, -.112), (.0152, -.135), (.0150, -.150), (.0124, -.163))], [.0014, .0024, .0028, .0026, .0014], 7), OLD))
    for d in (-1, 1): e += scroll((d * .050, -.050, .004), .0190, 1.9, .0046, AU, d, 1.5); e.append((curl([(d * .016, -.066, .003), (d * .040, -.074, .004), (d * .066, -.060, .004), (d * .092, -.028, .002)], [.0052, .0050, .0042, .0018], 8), AU))
    # narcissi have grown over it
    GRN, GR2 = K('leaf', 0x4f8a34), K('leaf', 0x6a9a3c); w_ = [(math.sin(t * 9.4) * .0200, -.205 + .135 * t, math.cos(t * 9.4) * .0200 + .002) for t in np.linspace(0, 1, 12)]; e.append((curl(w_ + [(-.040, -.045, .020), (-.075, -.022, .020), (-.108, .015, .018), (-.126, .060, .014), (-.128, .110, .012), (-.108, .156, .012)], [.0030] * 12 + [.0030, .0030, .0028, .0024, .0018, .0008], 8, 1, 6), GRN))
    for b, t, w, c_ in (((-.030, -.050, .018), (-.150, -.112, .040), .0110, GRN), ((-.050, -.036, .018), (-.186, -.040, .020), .0105, GR2), ((-.116, .030, .016), (-.196, .078, .022), .0095, GRN), ((-.126, .075, .012), (-.180, .150, .010), .0085, GR2), ((.012, -.150, .014), (.082, -.110, .030), .0085, GRN), ((-.010, -.180, .016), (-.090, -.196, .044), .0090, GR2), ((-.110, .150, .010), (-.078, .222, .008), .0075, GRN)): e += leaf(b, t, w, c_, 0, (0, .15, 1), .14, .0018, 26, 8)
    for i, (x, y, z, r, nx, ny) in enumerate(((-.082, -.018, .030, .047, -.25, -.10), (-.122, .046, .024, .040, -.45, .05), (-.036, -.056, .036, .038, .05, -.30), (-.120, .118, .018, .031, -.35, .30))): e += daffodil((x, y, z), (nx, ny, 1), r, i, i * .4); e.append((curl([(x * .96, y - .008, z - .014), (x, y, z - .006), (x + nx * .004, y, z + .001)], [.0028, .0030, .0052], 8), GRN))
    # ice-green bloom of age on the bronze
    def paint(p, c_): return mix(c_, (.26, .50, .40), clamp((noise.noise(p * 26 + Vector((2, 5, 1))) + .4 * noise.noise(p * 80) - .12) * 2.2) * .62) if kind_of(c_) == 'bronze' else c_
    relic('mirror', e, paint, fit=None, tex=2048)

# ---------------- Achilles ----------------
def heel():
    from relics_artemis import fletch
    from relics_ares import edged, smooth
    ys = np.linspace(-.22, .30, 261); sm = lambda v, Y=(-.22, -.11, -.06, 0, .06, .11, .16, .20, .25, .30): np.convolve(np.pad(np.interp(ys, Y, v), 12, 'edge'), np.ones(25) / 25, 'valid'); q = lambda v: (lambda y, v=sm(v): np.interp(y, ys, v)); TH = -.90
    RX, ZF, ZB = q((.041, .041, .048, .062, .073, .074, .069, .068, .066, .066)), q((.052, .046, .049, .056, .061, .062, .066, .075, .070, .066)), q((.046, .045, .054, .077, .093, .090, .074, .066, .064, .064)); GAP = .027
    c = Clay((-.095, -.145, -.115), (.095, .275, .105), .0019)
    def leg(g_): return lambda x, y, z: (np.hypot(x / (RX(y) + g_), z / (np.where(z > 0, ZF(y), ZB(y)) + g_)) - 1) * .058
    topy = lambda x, z: .196 + .050 * z / np.maximum(.02, np.hypot(x, z)); boty = lambda x, z: -.098 - .036 * np.clip(z / np.maximum(.02, np.hypot(x, z)), 0, 1) ** 2; o_, i_ = leg(0), leg(-.0088)
    c.add(Clay.field((-.095, -.145, -.115), (.095, .275, .105), lambda x, y, z: np.maximum(np.maximum(np.maximum(o_(x, y, z), -i_(x, y, z)), np.maximum(y - topy(x, z), boty(x, z) - y)), np.minimum(GAP - np.abs(x), -z))), .0008); at = lambda a, y, l=0.0: c.snap((0, y, 0), (math.sin(a), 0, math.cos(a)), .13, l)
    c.line([at(0, y) for y in np.linspace(-.115, .115, 12)], .0090, .0062)                                           # hammered like the leg it was made for
    gold = []; wire = lambda pts, r0: gold.append((curl(pts, [r0 * .35] + [r0] * (len(pts) - 2) + [r0 * .35], 9, 1, 3), AU))
    for d in (-1, 1):                                                                                              # scrolls and the lines of the muscle, in gold wire let into raised bronze
        a1 = [at(d * a, y) for a, y in ((.30, .118), (.58, .086), (.72, .030), (.62, -.030), (.40, -.088))]; a2 = [at(d * (1.55 + .60 * k * math.cos(f)), .050 + .060 * k * math.sin(f)) for f, k in ((f, 1 - f / 14.6) for f in np.linspace(.4, 12.6, 40))]; a3 = [at(d * a, y) for a, y in ((.86, -.046), (1.25, -.064), (1.70, -.064), (2.15, -.046))]; a4 = [at(d * a, y) for a, y in ((.40, .134), (.95, .142), (1.55, .136), (2.2, .124))]
        for pts, w_, r0 in ((a1, .0085, .0026), (a2, .0062, .0024), (a3, .0070, .0022), (a4, .0070, .0022)): c.line(pts, w_, .0030, 3); wire([tuple(Vector(p) + Vector((p[0], 0, p[2])).normalized() * .0022) for p in pts], r0)
    c.add(E(at(0, .180, -.005), (.034, .034, .014)), .010)
    for x0, y0, z0, r in ((.05, .10, .035, .018), (-.058, -.01, .02, .020), (.066, .02, -.04, .016)): c.push((x0, y0, z0), r, -.0018)
    for a0, y0, a1_, y1 in ((-.9, .115, -.45, .080), (-1.3, .0, -1.0, -.03), (.95, .085, 1.15, .10)): c.line([at(a0, y0), at((a0 + a1_) / 2, (y0 + y1) / 2 + .004), at(a1_, y1)], .0016, -.0016)
    sp = Vector(at(0, .180, .0005)); sn = Vector((0, .16, 1)).normalized(); SUN_ = [(aim(lathe([(.0001, -.004), (.0225, -.004), (.0240, -.0010), (.0225, .0018), (.0190, .0024), (.0178, .0012), (.0130, .0018), (.0080, .0052), (.0001, .0066)], 40), sp, sn), AU)] + [(aim(cone((math.sin(a) * .0215, .0004, math.cos(a) * .0215), (math.sin(a) * (.0325 if k % 2 else .0385), -.0030, math.cos(a) * (.0325 if k % 2 else .0385)), .0042, 8), sp, sn), AU if k % 2 else OLD) for k, a in enumerate(np.arange(16) / 16 * math.tau)]
    c.rough(.040, .0010, 3); e = [(lump(c, 40000), BRZ)] + gold + SUN_; back = lambda y, s, g_=0.0: (s * GAP, y, -(ZB(y) + g_) * math.sqrt(1 - (GAP / RX(y)) ** 2)); ell = lambda a, y: 1 / math.sqrt((math.sin(a) / RX(y)) ** 2 + (math.cos(a) / (ZF(y) if math.cos(a) > 0 else ZB(y))) ** 2); A0 = math.pi - .34
    def edge(a, fy): y = float(fy(math.sin(a), math.cos(a))); r = float(ell(a, y)) - .0028; return (math.sin(a) * r, y, math.cos(a) * r)
    tr = [edge(a, topy) for a in np.linspace(-A0, A0, 60)] + [back(y, 1, -.003) for y in np.linspace(.140, -.088, 26)] + [edge(a, boty) for a in np.linspace(A0, -A0, 60)] + [back(y, -1, -.003) for y in np.linspace(-.088, .140, 26)]; e.append((tube(tr + tr[:1], [.0056] * (len(tr) + 1), 9), AU))
    e.append((grid_shell(lambda u, v: (lambda a, y: Vector((math.sin(a), 0, math.cos(a))) * (float(ell(a, y)) - .0094) + Vector((0, y, 0)))((u - .5) * 2 * (A0 - .02), -.090 + v * .262), 50, 30, .0024), K('leather', 0x5a2c16)))
    for y0 in (.095, -.030):                                                                                        # straps across the open back
        r_ = lambda a, y, l: Vector((math.sin(a), 0, math.cos(a))) * (float(ell(a, y)) + l) + Vector((0, y, 0)); e.append((strap([r_(a, y0, .0040 if abs(a - math.pi) > .3 else .0065) for a in np.linspace(math.pi - 1.05, math.pi + 1.05, 15)], (0, .024, 0), .0052, 4), K('leather', 0x7a3e1e)))
        for s in (-1, 1): p = r_(math.pi + s * 1.0, y0, .0070); e.append((aim(ball((0, 0, 0), .0085, (1, .5, 1), 3), p, Vector((p.x, 0, p.z)).normalized()), AU))
        p = r_(math.pi - .62, y0, .0105); f = Vector((p.x, 0, p.z)).normalized(); e += buckle(p, .026, .034, .0028, AU, f.cross(Vector((0, 1, 0))), (0, 1, 0))
    # the guard for the heel. It was never thick enough
    CX, CZ = (lambda y: np.interp(y, (-.200, -.188, -.165, -.130, -.085), (.0300, .0425, .0480, .0462, .0505))), (lambda y: np.interp(y, (-.200, -.188, -.165, -.130, -.085), (.0420, .0600, .0690, .0590, .0560))); cup = Clay((-.062, -.215, -.085), (.062, -.055, .060), .0014); b_ = lambda g_: lambda x, y, z: (np.hypot(x / (CX(y) + g_), z / (np.where(z > 0, .070, CZ(y)) + g_)) - 1) * .050; cu, ci = b_(0), b_(-.0056); ctop = lambda z: -.100 - .40 * z; cfr = lambda y: .010 + 11.0 * (y + .152) ** 2
    cup.add(Clay.field((-.062, -.215, -.085), (.062, -.055, .060), lambda x, y, z: np.maximum(np.maximum(np.maximum(cu(x, y, z), -np.maximum(ci(x, y, z), -.1905 - y)), np.maximum(y - ctop(z), -.1975 - y)), z - cfr(y))), .0010); inv = Euler((0, TH, 0), 'XYZ').to_matrix().transposed(); D = Vector((-.84, -.26, -.30)).normalized(); C = Vector((.044, -.148, -.006)); Dl, Cl = inv @ D, inv @ C; out_, in_ = Vector(cup.snap(tuple(Cl), tuple(Dl), .12, 0)), Vector(cup.snap(tuple(Cl), tuple(-Dl), .12, 0)); cup.cut(Pa([tuple(in_ + Dl * .03), tuple(in_ - Dl * .03)], [.0100] * 2, 1), .001)
    for p, n_ in ((in_, 8),):
        f = Vector((p.x, 0, p.z)).normalized(); u = f.cross(Vector((0, 1, 0))).normalized()
        for k in range(n_): a = k / n_ * math.tau + .4; L_ = .026 + .016 * ((k * 5) % 3); cup.line([cup.snap(tuple(p - f * .03 + (u * math.cos(a + .22 * math.sin(t * 5 + k)) + Vector((0, 1, 0)) * math.sin(a + .22 * math.sin(t * 5 + k))) * (.007 + L_ * t)), tuple(f), .06, 0) for t in np.linspace(0, 1, 7)], .0016, -.0048, 3)
    cup.rough(.035, .0009, 5); e.append((lump(cup, 22000), BRZ)); rimz = [(1, z, None) for z in ()]; side = lambda s, y, z: (s * float(CX(y) - .0026) * math.sqrt(max(0, 1 - (z / (.070 if z > 0 else float(CZ(y)) - .0026)) ** 2)), y, z); fr = [side(1, y, float(cfr(y))) for y in np.linspace(-.195, -.1118, 12)]; zz = [float(cfr(-.1118)) - (float(cfr(-.1118)) + .0505) * t for t in np.linspace(0, 1, 18)][1:]; tp = [side(1, float(ctop(z)), z) for z in zz]
    path = fr + tp + [(-x, y, z) for x, y, z in (fr + tp)[::-1]]; e.append((tube(path, [.0040] * len(path), 9), AU))
    for s in (-1, 1): p = Vector((s * .0480, -.1110, -.004)); e += [(aim(lathe([(.0001, -.003), (.0150, -.003), (.0165, 0), (.0150, .0034), (.0115, .0044), (.0105, .0030), (.0001, .0030)], 34), p, Vector((s, 0, 0))), AU), (aim(ball((0, .0030, 0), .0080, (1, .6, 1), 3), p, Vector((s, 0, 0))), K('gem', 0xa81418))]
    e = turned(e, 0, TH, 0); O, IN = (inv.transposed() @ v for v in (out_, in_)); CL = K('liquid', 0x8a0808); O = IN; D = -D
    # torn bronze where it came out, and the arrow itself
    u = D.cross(Vector((0, 1, 0))).normalized(); w = D.cross(u)
    for k in range(8): a = k / 8 * math.tau + .2; q_ = u * math.cos(a) + w * math.sin(a); t_ = D.cross(q_); L_ = (.013, .008, .011, .007)[k % 4]; o0 = O - D * .0030; vs = [o0 + q_ * .0105 + t_ * .0046, o0 + q_ * .0105 - t_ * .0046, o0 + q_ * (.0125 + L_ * .45) + D * L_ * .85]; vs += [v + D * .0018 + q_ * .001 for v in vs[:2]] + [vs[2] + D * .0004]; e.append((([V(*v) for v in vs], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]), BRZ))
    ar = [(tube([(0, y, 0) for y in np.linspace(-.095, .238, 14)], [.0062] * 14, 12), K('wood', 0x6a3f20)), (edged(smooth([(.0058, -.086, 1), (.0060, -.095, 1), (.0225, -.086, .9), (.0215, -.100, 1), (.0150, -.122, .8), (.0070, -.142, .5), (.0004, -.158, .1)], 6), .0068), ST), (lathe([(.0060, -.098), (.0088, -.096), (.0092, -.088), (.0078, -.076), (.0062, -.072)][::-1], 20), K('steel', 0x8a929c))]; ar += fletch(.128, .226, .0290, (K('feather', 0xb81c18), K('feather', 0x1e1a1c), K('feather', 0xb81c18)), .5) + [(tube([(math.cos(a) * .0070, y + a * .0011, math.sin(a) * .0070) for a in np.linspace(0, 19, 90)], [.0014] * 90, 5), K('rope', 0xd8c69a)) for y in (.108, .224)] + [(ball((0, .244, 0), .0078, (1, .9, 1), 3), K('bone', 0xe8dcc0))]; D = -D; e += [(aim(g_, C, -D), c_) for g_, c_ in ar]
    f = Vector((O.x, 0, O.z)); drop = lambda p, l, r, k=0.0: [(curl([p, p + Vector((k * .3, -l * .35, .0024)), p + Vector((k * .8, -l * .8, .0020)), p + Vector((k, -l, .0014))], [r * .7, r * .85, r * .55, r * .95], 9, 1, 6), CL), (ball(p + Vector((k, -l - .0012, .0014)), r * 1.05, (1, 1.3, 1), 3), CL)]; fl = lambda x0, y: Vector(inv.transposed() @ Vector(cup.snap(tuple(inv @ Vector((x0, y, 0))), tuple((inv @ Vector((.45, 0, .9))).normalized()), .10, .0016)))
    for x0, y0, l, r in ((.040, -.152, .034, .0046), (.050, -.156, .022, .0038), (.032, -.158, .015, .0030)): ps = [fl(x0 + .002 * math.sin(k * 2), y0 - l * k / 4) for k in range(5)]; e += [(curl(ps, [r * .8, r, r * .7, r * .75, r], 9, 1, 5), CL), (ball(ps[-1], r * 1.2, (1, 1.3, 1), 3), CL)]
    pool = lambda t, a: (O.x - .002 + math.sin(a) * .036 * min(1, t * 1.03) * (1 + .22 * noise.noise(Vector((math.sin(a) * 1.6, math.cos(a) * 1.6, 3)))), -.1958 + .0030 * (1 - t ** 5), O.z + .030 + math.cos(a) * .023 * min(1, t * 1.03) * (1 + .22 * noise.noise(Vector((math.sin(a) * 1.6, math.cos(a) * 1.6, 3))))); e.append((loft(pool, 16, 60), CL))
    c = Clay((-.205, -.235, -.130), (.205, -.180, .130), .0024); c.add(E((.030, -.226, .004), (.128, .0300, .108)), .004); c.rough(.060, .0085, 3, 4); c.rough(.012, .0012, 6, 2); c.add(E((.020, -.206, .002), (.070, .0102, .062)), .012); c.cut(Clay.slab((0, -.2665, 0), (.4, .05, .4), .002), .002); e.append((lump(c, 12000), K('dirt', 0x8a7452))); e += [(blob((x, -.2110 if i > 3 else -.196, z), r, i, .24, 1.9, 3, (1.15, .8, 1)), K('stone', 0x8a7e6c)) for i, (x, z, r) in enumerate(((-.066, .036, .0085), (.108, .052, .0085), (-.030, .070, .0070), (.112, -.012, .0080), (-.076, .092, .0085), (.142, .088, .0090), (.058, .118, .0075)))]
    def paint(p, c_): return mix(mix(c_, (.24, .44, .36), clamp((noise.noise(p * 22 + Vector((7, 1, 3))) + .4 * noise.noise(p * 70) - .24) * 2.0) * .38), (.10, .06, .03), clamp((-.150 - p.y) / .05) * .35) if kind_of(c_) == 'bronze' else c_
    stood('heel', e, paint, mid=(.030, .004), tex=2048)

# ---------------- Ariadne ----------------
def thread():
    kit.AS_DRAWN.add('relic_thread'); rng = random.Random(21); R = .118; TOP = -.1905; C = Vector((0, TOP + .1150, 0)); e = [(ball(C, .1035, sub=4), K('cloth', 0x5a0c0e))]; RD = [K('rope', h) for h in (0xc81a1c, 0xb01418, 0xd82a22)]; HOT = Tint((1, .30, .10), 'glow')
    def wind(ax, r, be, rad, col, wob=0, ph=0, n=80):
        """one turn round the ball: a round strand without the side that nobody can see"""
        u = ax.cross(Vector((.3, 1, .2))).normalized(); w = ax.cross(u); P = []
        for a in np.linspace(0, math.tau, n, endpoint=False): b = be + wob * math.sin(a + ph); P.append((u * math.cos(a) + w * math.sin(a)) * math.cos(b) * r + ax * math.sin(b) * r)
        vs, m = [], 7
        for i, p in enumerate(P):
            up_ = p.normalized(); side = (P[(i + 1) % n] - P[i - 1]).normalized().cross(up_).normalized()
            for k in range(m): t = -1.8 + 3.6 * k / (m - 1); vs.append(V(*(C + p + (up_ * math.cos(t) + side * math.sin(t)) * rad)))
        L_ = n // 8; arcs = [([vs[(g * L_ + i) % n * m + k] for i in range(L_ + 1) for k in range(m)], [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(L_) for k in range(m - 1)]) for g in range(8)]; q = [arcs[0][0][k] for k in arcs[0][1][2]]   # in eight lengths, which lie flatter on the texture
        if (q[1] - q[0]).cross(q[2] - q[1]).dot(q[0] - V(*C)) < 0: arcs = [(v, [f[::-1] for f in fs]) for v, fs in arcs]
        e.extend((g, col) for g in arcs)
    axis = lambda: Vector((rng.gauss(0, 1), rng.gauss(0, .8), rng.gauss(0, 1))).normalized(); a0 = Vector((.35, .9, .25)).normalized()
    for j in range(27): wind(a0, .1050, (j - 13) * .1, .0060, RD[j % 3], .02, j, 64)                                   # a full layer, then bands laid over each other
    for b in range(8):
        ax = axis(); n = rng.choice((7, 8, 9)); mid = rng.uniform(-.34, .34); r = .1080 + .0024 * b; ph = rng.uniform(0, 6); wob = rng.uniform(-.05, .05); lit = rng.randrange(1, n - 1)
        for j in range(n): hot = b > 1 and j == lit; wind(ax, r + rng.uniform(-.0005, .0005) - (.0006 if hot else 0), mid + (j - (n - 1) / 2) * .0905, .0046 if hot else .0056, HOT if hot else RD[(b + (j % 4 == 0)) % 3], wob, ph + rng.uniform(-.12, .12))
    # the thread goes ahead of you
    S = lambda a, y: C + Vector((math.sin(a) * math.cos(y), math.sin(y), math.cos(a) * math.cos(y))) * (R + .011); up = [S(-.95, .70) - (S(-.95, .70) - C).normalized() * .020, S(-.45, .98), S(.15, 1.12)] + [Vector(q) + Vector((-.012, -.050, 0)) for q in ((.060, .108, .040), (.112, .142, .052), (.150, .190, .040), (.128, .232, .020), (.090, .222, .026), (.096, .190, .046), (.136, .186, .062), (.186, .214, .054), (.222, .262, .040))]; e.append((curl(up, [.0050, .0056, .0058, .0056, .0054, .0052, .0049, .0046, .0043, .0038, .0030, .0010], 9, 1, 7), HOT))
    K2 = .97; el = lambda a, r, y: Vector((math.sin(a) * r, y, math.cos(a) * r * K2)); down = [S(1.22, .34) - (S(1.22, .34) - C).normalized() * .026, S(1.30, -.20), S(1.32, -.62)] + [el(a, r, TOP + .0046) for a, r in ((1.36, .126), (1.05, .1300), (.75, .1300), (.45, .1300), (.15, .1300), (-.12, .1310), (-.24, .1385))] + [el(-.27, .1500, TOP + .0040), el(-.28, .1575, -.2050), el(-.31, .1640, -.2125)]; e.append((curl(down, [.0052] * 3 + [.0046] * 7 + [.0044, .0040, .0014], 9, 1, 7), HOT))
    # what it was for: a stone maze under it
    walls = ((.0620, (.30, -2.6), .018), (.0890, (-.75, 2.2), .020), (.1165, (.62, -2.4), .021), (.1445, (-.26, 2.8), .022)); spokes = ((-1.9, .062, .089), (1.95, .089, .1165), (-.42, .089, .1165), (.95, .062, .089), (-.62, .1165, .1445), (-2.7, .1165, .1445)); wrap_ = lambda a: (a + np.pi) % (2 * np.pi) - np.pi
    def maze(x, y, z):
        rr, a = np.hypot(x, z / K2), np.arctan2(x, z / K2); wl = 9.0
        for r0, gaps, gw in walls:
            q = np.abs(rr - r0) - .0050
            for g_ in gaps: q = np.maximum(q, gw * .62 - rr * np.abs(wrap_(a - g_)))
            wl = np.minimum(wl, q)
        for a0, r0, r1 in spokes: wl = np.minimum(wl, np.maximum(rr * np.abs(wrap_(a - a0)) - .0048, np.maximum(r0 - rr, rr - r1)))
        return np.minimum(np.maximum(rr - .1510, y - TOP) * .9, np.maximum(wl * .75, y - TOP - .0125))
    c = Clay((-.160, -.232, -.156), (.160, -.165, .156), .0016); c.add(Clay.field((-.160, -.232, -.156), (.160, -.165, .156), maze), .0012); c.cut(Clay.slab((0, -.2665, 0), (.4, .05, .4), .002), .002); rr = random.Random(3)
    for a, r, k in ((-.85, .152, .009), (1.35, .153, .011), (-1.45, .154, .010), (.42, .153, .007), (-2.4, .153, .012)): p = el(a, r, TOP - .001); c.cut(Clay.slab(tuple(p), (k, k * .7, k), .003, (a, a * 2, .5)), .003)
    for a0, r0, a1, r1 in ((-.50, .070, -.86, .151), (1.2, .080, 1.00, .151), (.18, .060, .36, .151)): c.line([c.snap(tuple(el(a0 + (a1 - a0) * t + .04 * math.sin(t * 11), r0 + (r1 - r0) * t, -.18)), (0, 1, 0), .03, 0) for t in np.linspace(0, 1, 9)], .0018, -.0065, 3)
    c.rough(.040, .0013, 4, 4); c.rough(.010, .0005, 6, 2); e.append((lump(c, 40000), K('stone', 0x9a8c74)))
    def paint(p, c_):
        k = kind_of(c_)
        if k != 'stone': return c_
        d = min((p - q).length for q in LAMP); return mix(c_, (.95, .22, .06), math.exp(-(d / .013) ** 1.5) * .55)
    LAMP = [Vector(q) for q in spline(down[3:], [0] * len(down[3:]), 6)[0]]
    stood('thread', e, paint, mid=(0, .004), tex=2048, glow=1.7, gpaint=lambda P, N, C_: np.array((.92, .10, .03)) * (1 - np.clip(N[:, 2:], 0, 1) ** 2) + np.array((1, .62, .30)) * np.clip(N[:, 2:], 0, 1) ** 2)

# ---------------- phoenix ----------------
def phoenix():
    rng = random.Random(14); prof = [(.001, -.128), (.090, -.120), (.140, -.092), (.160, -.066), (.1655, -.054), (.1720, -.050), (.1790, -.052), (.1815, -.060), (.1770, -.069), (.1690, -.078), (.1520, -.106), (.1120, -.135), (.0600, -.151), (.0380, -.157), (.0290, -.164), (.0350, -.170), (.0350, -.176), (.0290, -.181), (.0420, -.190), (.0700, -.199), (.0820, -.206), (.0840, -.212), (.0810, -.2165), (.001, -.2165)]; e = [vessel(prof, BRZ, 110, 110)]; RO = lambda t: (np.interp(t, (0, .25, .55, .8, 1), (.0600, .1120, .1520, .1690, .1770)), np.interp(t, (0, .25, .55, .8, 1), (-.151, -.135, -.106, -.078, -.069)))
    e += [(tube([(math.sin(a) * r, y, math.cos(a) * r) for a in np.linspace(0, math.tau, 121)], [k] * 121, 9), AU) for r, y, k in ((.1795, -.0590, .0044), (.0345, -.1730, .0040), (.0828, -.2110, .0038))]; e += [(ball((math.sin(a) * .1758, -.0505, math.cos(a) * .1758), .0042, sub=2), AU) for a in np.arange(48) / 48 * math.tau]
    for k in range(18):                                                                                            # tongues of fire beaten round the bowl
        for s, L_, w, col in ((0, .86, .0088, AU), (.5, .56, .0066, OLD)): a0 = (k + s) / 18 * math.tau; pts = []; [pts.append((math.sin(a0 + .070 * math.sin(t * 5.2)) * (RO(t * L_ + .06)[0] + .0010), RO(t * L_ + .06)[1] - .0010, math.cos(a0 + .070 * math.sin(t * 5.2)) * (RO(t * L_ + .06)[0] + .0010))) for t in np.linspace(0, 1, 7)]; e.append((curl(pts, [w * .55, w, w * .95, w * .75, w * .55, w * .32, .0006], 8, .55, 4), col))
    for d in (-1, 1):
        e += [(ball((d * .1790, -.0740, 0), .0115, (.8, 1, 1.1), 3), AU), (loop((d * .1905, -.0930, 0), .0215, .0042, (.35 * d, 0, 1), 40, 9), AU)]
        e += [(curl([(d * .1790, -.0740, s * .004), (d * .186, -.060, s * .020), (d * .180, -.050, s * .034), (d * .172, -.056, s * .044)], [.0060, .0054, .0040, .0008], 8), AU) for s in (-1, 1)]
    # hot ash: the glow lies under it and shows through the cracks
    H = lambda x, z: -.082 + .046 * np.exp(-((x + .01) ** 2 + z ** 2) / .0062) - .016 * np.clip(np.hypot(x, z) / .16, 0, 1) ** 2; c = Clay((-.166, -.130, -.166), (.166, -.010, .166), .0023); c.add(Clay.field((-.166, -.130, -.166), (.166, -.010, .166), lambda x, y, z: np.maximum((y - H(x, z)) * .8, np.hypot(x, z) - (.140 + (y + .092) * .72))), .003); c.rough(.050, .0060, 3, 5)
    lit = []
    for i in range(17):
        a, r = rng.uniform(0, math.tau), rng.uniform(.030, .125); p = []; h_ = rng.uniform(0, 6.3)
        for t in range(7): x, z = math.sin(a) * r, math.cos(a) * r; p.append(c.snap((x, -.08, z), (0, 1, 0), .07, 0)); h_ += rng.uniform(-.7, .7); x += math.sin(h_) * .0125; z += math.cos(h_) * .0125; a, r = math.atan2(x, z), min(.134, math.hypot(x, z))
        c.line(p, .0032, -.0110, 3); lit.append(p)
    c.rough(.012, .0014, 5, 3); e.append((lump(c, 26000), K('dirt', 0x8f8a86))); EM = Tint((1, .36, .06), 'glow'); e += [(curl([(x, y - .0052, z) for x, y, z in p], [.0010] + [.0036] * 5 + [.0010], 6, 1, 3), EM) for p in lit]
    for i in range(30):
        a, r = i * 2.39996, .134 * math.sqrt((i + 3) / 34); x, z = math.sin(a) * r, math.cos(a) * r; q = Vector(c.snap((x, -.08, z), (0, 1, 0), .07, 0)); k = rng.uniform(.0070, .0150); hot = i % 4 == 1; e.append((blob(q + Vector((0, k * .22, 0)), k * (.75 if hot else 1), i, .30, 2.0, 3, (1.15, .78, 1)), EM if hot else K('stone', rng.choice((0x1e1a18, 0x2a2422, 0x3a322e)))))
    # the feather it will come back from
    a, b = Vector((-.006, -.060, .012)), Vector((.086, .245, .004)); f = plume(a, b, .0400, K('feather', 0xf0a030), .120, .17, 11, .0024, 96, 26, .30); e += f; d = (b - a).normalized(); s_ = Vector((0, 0, 1)).cross(d).normalized(); L_ = (b - a).length
    for i in range(26): t = rng.uniform(.03, .20); sd = rng.choice((-1, 1)); p = a + d * L_ * t + s_ * .120 * L_ * 4 * t * (1 - t); e += tuft([p], [s_ * sd + d * rng.uniform(.3, 1.2) + Vector((0, 0, rng.uniform(-.6, .8)))], .034, .0022, hexc(0xf6b040), rng, (0, -.25, 0), 4, .35)
    e += plume((-.112, -.074, .058), (-.030, -.046, .108), .0125, K('feather', 0xe87a20), .10, .55, 9, .0018, 40, 12, .30)
    def paint(p, c_):
        k = kind_of(c_)
        if k in ('feather', 'horn') and p.y > -.045 and p.x > -.06:
            q = p - a; t = q.dot(d) / L_; e_ = abs(q.dot(s_) - .120 * L_ * 4 * t * (1 - t)) / .040; n = noise.noise(p * 40) * .10
            if k == 'horn': return mix((1, .86, .46), (.80, .22, .05), clamp(t * 1.1 - .15))
            c1 = mix((1, .82, .30), (.98, .46, .06), clamp((t + n) / .42)); c1 = mix(c1, (.74, .07, .03), clamp((t + n - .40) / .32)); c1 = mix(c1, (1, .72, .20), math.exp(-((t - .60) / .10) ** 2 - (e_ / .42) ** 2) * .95); c1 = mix(c1, (.18, .02, .10), math.exp(-((t - .60) / .052) ** 2 - (e_ / .22) ** 2) * .95); c1 = mix(c1, (1, .58, .10), clamp((e_ - .74) * 4) * .6); return Tint(tuple(mix(c1, (.05, .03, .03), clamp((t + n * .8 - .84) / .05))), 'feather')
        if k == 'feather': return mix((.95, .50, .10), (.06, .04, .04), clamp((p.x + .062 + noise.noise(p * 60) * .02) / .022))
        if k == 'dirt': return mix(mix(c_, (.16, .14, .13), clamp(noise.noise(p * 30) * 1.7) * .75), (.86, .30, .07), math.exp(-(min((p - Vector(q)).length for l in lit for q in l) / .0085) ** 2) * .85)
        return c_
    def gp(P, N, C_): n = np.array([noise.noise(Vector(p) * 60) for p in P]); k = np.clip(.45 + n * .9 + .35 * N[:, 1], 0, 1)[:, None]; return np.array((.85, .10, .02)) * (1 - k) + np.array((1, .66, .20)) * k
    relic('phoenix', e, paint, fit=None, tex=2048, glow=1.7, gpaint=gp)

# ---------------- the Fates ----------------
def shear(d, z, top=.098, low=-.132, w=.0500):
    """one blade of the shears: thick back, hollow face, bright bevel down to the edge. d=-1 left, 1 right"""
    n = 40; body, bev, vs, bs = [], [], [], []; back = lambda t: d * (.0100 + w * (1 - t ** 2.3) ** .72 * (.90 + .10 * math.cos(t * 3)) + .0003); edge_ = lambda t: d * (.0085 + .0014 * t)
    for i in range(n + 1):
        t = i / n; y = top + (low - top) * t; b, g = back(t), edge_(t); k = b + (g - b) * .66; h = .0050 * (1 - .55 * t); vs += [V(b, y, z - h * .8), V(b, y, z + h * .8), V(b + (k - b) * .12, y, z + h), V(b + (k - b) * .55, y, z + h * .72), V(k, y, z + h * .80), V(k, y, z - h * .80), V(b + (k - b) * .55, y, z - h * .72), V(b + (k - b) * .12, y, z - h)]; bs += [V(k, y, z + h * .79), V(g, y, z), V(k, y, z - h * .79)]
    f = lambda m, N: [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(N) for j in range(m)] + [tuple(range(m))[::-1], tuple(range(N * m, N * m + m))]; return [((vs, f(8, n)), FE), ((bs, f(3, n)), K('steel', 0xc4ccd4))]
def scissors():
    rng = random.Random(17); e = []; OPEN = .078; piv = Vector((0, .236, 0)); LIFE = Tint((1, .84, .42), 'glow')
    for d in (-1, 1):
        m = shear(d, .0042 * d); m += [(strap([(d * .0335, .088, .0042 * d), (d * .0340, .112, .0036 * d), (d * .0350, .134, .002 * d), (d * .0365, .152, 0)], [(.040, 0, 0), (.028, 0, 0), (.016, 0, .010), (.004, 0, .022)], .0092, 7, .15), FE)]
        bk = lambda t: .0100 + .0500 * (1 - t ** 2.3) ** .72 * (.90 + .10 * math.cos(t * 3)); my = lambda t: .098 - .230 * t; hz = lambda t: .0050 * (1 - .55 * t)
        for s in (-1, 1): m += [(ball((d * (bk(t) * .80 + .0018), my(t), .0042 * d + s * hz(t) * .86), .0036 - .0014 * t, (1, 1, .40), 2), AU) for t in (.13, .27, .41)]; m += [(tube([(d * (bk(t) * .94), my(t), .0042 * d + s * hz(t) * .98) for t in np.linspace(.05, .80, 22)], [.0011] * 22, 6), OLD)]
        for s_, (vs, fs), c_ in ((None, *q) for q in m): e += turned([(([V(*(T(v) - piv)) for v in vs], fs), c_)], 0, 0, d * OPEN, tuple(piv))
    j = [Vector((d * .0365, .152, 0)) for d in (-1, 1)]; rot = lambda v, d: Euler((0, 0, d * OPEN), 'XYZ').to_matrix() @ (v - piv) + piv; L0, R0 = rot(j[0], -1), rot(j[1], 1)
    bow = [L0 + Vector((-.001, -.004, 0)), Vector((-.0475, .176, 0)), Vector((-.0510, .202, 0)), Vector((-.0375, .234, 0)), Vector((0, .249, 0)), Vector((.0375, .234, 0)), Vector((.0510, .202, 0)), Vector((.0475, .176, 0)), R0 + Vector((.001, -.004, 0))]; e.append((strap(bow, [(0, 0, w) for w in (.022, .025, .029, .033, .035, .033, .029, .025, .022)], .0088, 8, .12), FE)); e += [(tube([p + Vector((0, 0, s * .0125)) + (p - Vector((0, .200, 0))).normalized() * .0050 for p in [Vector(v) for v in spline(bow, [0] * 9, 6)[0]][4:-4]], [.0012] * 41, 6), OLD) for s in (-1, 1)]
    for d in (-1, 1):                                                                                              # worn leather where the thumb goes
        for k in range(8): p = rot(Vector((d * (.0341 + .0022 * k / 7), .1130 + .0056 * k, .0026 * d)), d); t = rot(Vector((d * .001, 1, 0)), d) - rot(Vector((0, 0, 0)), d); t.normalize(); u = t.cross(Vector((0, 0, 1))).normalized(); e.append((tube([p + u * math.cos(a) * (.0158 - .0070 * k / 7) + Vector((0, 0, 1)) * math.sin(a) * (.0092 + .0036 * k / 7) + t * a * .0007 for a in np.linspace(0, math.tau, 25)], [.0031] * 25, 7), K('leather', 0x4a2414)))
    # stood in the spool it all comes from
    WD, TH = K('wood', 0x5a3a22), K('rope', 0xd8b874); FT = -.108; e += [(vessel([(.001, FT + .002), (.017, FT + .002), (.019, FT - .001), (.070, FT - .001), (.078, FT - .004), (.081, FT - .009), (.078, FT - .014), (.068, FT - .018), (.052, FT - .021), (.001, FT - .021)], WD, 80, 30)), (vessel([(.001, -.190), (.052, -.190), (.072, -.194), (.084, -.198), (.088, -.206), (.085, -.213), (.078, -.2165), (.001, -.2165)], WD, 80, 30))]; e += [(lathe([(r - .004, y - .0026), (r, y - .0018), (r + .0010, y), (r, y + .0018), (r - .004, y + .0026)], 60), OLD) for r, y in ((.0812, FT - .009), (.0882, -.2060))]; e.append((lathe([(.001, FT - .015), (.054, FT - .015), (.060, -.150), (.054, -.195), (.001, -.195)], 48), K('rope', 0x9a7a44)))
    turns, n = 15, 40; e.append((tube([(math.sin(a) * r, y, math.cos(a) * r) for a, y, r in ((i / n * math.tau, -.1905 + .0600 * i / (turns * n), .0555 + .0068 * math.sin(math.pi * i / (turns * n)) + .0009 * math.sin(i * .21)) for i in range(turns * n + 1))], [.0029] * (turns * n + 1), 5), TH)); e.append((tube([(math.sin(a) * r, y, math.cos(a) * r) for a, y, r in ((i / n * math.tau * -1, -.136 - .046 * i / (5 * n) + .004 * math.sin(i * .11), .0640 + .0020 * math.sin(i * .16)) for i in range(5 * n + 1))], [.0029] * (5 * n + 1), 5), K('rope', 0xe6cc8c)))
    # one life, measured, and cut
    a_ = [(-.056, -.152, .034), (-.078, -.140, .040), (-.116, -.100, .034), (-.126, -.040, .010), (-.096, .004, -.016), (-.050, .012, -.018), (-.009, .004, -.002)]; e.append((curl(a_, [.0036, .0038, .0038, .0037, .0036, .0034, .0028], 9, 1, 7), LIFE)); q = Vector(a_[-1]); e += [(curl([q, q + Vector((.006, dy * .5, dz * .4)), q + Vector((.012, dy, dz))], [.0014, .0010, .0002], 5), LIFE) for dy, dz in ((.007, .002), (.003, .006), (-.002, .003), (-.006, .005), (.001, -.004))]
    b_ = [(.010, -.002, .003), (.044, -.012, .022), (.082, -.060, .040), (.106, -.120, .052), (.110, -.178, .068), (.114, -.2090, .086), (.096, -.2125, .112), (.060, -.2125, .124), (.026, -.2125, .114), (.040, -.2125, .100)]; DEAD = K('rope', 0x6a6258); e.append((curl(b_, [.0028] + [.0035] * 7 + [.0030, .0010], 9, 1, 7), DEAD)); q = Vector(b_[0]); e += [(curl([q, q + Vector((-.005, dy * .5, dz * .4)), q + Vector((-.010, dy, dz))], [.0014, .0010, .0002], 5), DEAD) for dy, dz in ((.006, .002), (.002, .006), (-.004, .003), (-.007, .005))]
    def paint(p, c_):
        k = kind_of(c_)
        if k == 'blackiron': return mix(c_, (.36, .15, .06), clamp((noise.noise(p * 28 + Vector((4, 4, 1))) + .5 * noise.noise(p * 90) - .06) * 2.2) * .72)
        if k == 'steel': return mix(c_, (.30, .18, .12), clamp((noise.noise(p * 60) - .22) * 3) * .5)
        if k == 'rope' and p.x > .012 and p.y < .0: return mix(c_, (.62, .54, .38), clamp((.040 - p.x) / .03) * .8)
        return c_
    stood('scissors', e, paint, mid=(0, .010), tex=2048, glow=1.6, gpaint=lambda P, N, C_: np.array((.96, .58, .16)) * (1 - np.clip(N[:, 2:], 0, 1) ** 2) + np.array((1, .86, .46)) * np.clip(N[:, 2:], 0, 1) ** 2)

def build(part): globals()[part]()
