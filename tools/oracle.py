# The Oracle: a veiled woman in a weeping theatre mask on a bronze tripod, her table, the three shards she lays out, and a knucklebone.
# She stands at the origin with her front at +z and the floor at y 0. The table is in front of her. game.js puts the shards on its slope (REST).
from kit import *
from shapes import *
from room import slab_at, pottery, meander, cloud_noise
from machine import cut_plate, rrect, moulding, keys, leafy, scroll, GOLD, OLD, BRZ
from symbols import lump

E, Pa = Clay.ell, Clay.path
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
SLOPE = ((.92, .762), (.52, 1.012))                                                             # the slope of the table as (z, y), foot and top

# ---------------- cloth ----------------
OPEN_Y, OPEN_W = (.80, .95, 1.08, 1.18, 1.28, 1.36, 1.41, 1.47, 1.54, 1.59, 1.625, 1.65), (.165, .136, .116, .099, .083, .083, .094, .107, .103, .083, .050, -.03)
half = lambda y: np.interp(y, OPEN_Y, OPEN_W)                                                   # how far the veil stands open
hem = lambda x, z: .846 + .012 * np.sin(np.arctan2(x, z + .04) * 5 + .8)                            # it ends just above the seat
# Her build, from real proportions: the neck is a bit over a quarter as wide as the shoulders and leans forward from a base that is higher at the back,
# two muscles run from behind the ears to the pit of the throat, the collarbones sweep from there to the shoulders, the elbows sit half way down the torso.
ARM, ARM_R = ((.176, 1.180, -.052), (.206, 1.062, -.046), (.224, .950, -.018), (.192, .930, .120), (.146, .926, .212)), (.054, .050, .046, .040, .036)      # shoulder, upper arm, elbow, forearm, wrist
def neckline(x, z): return np.where(z > -.045, 1.214 + 3.4 * x * x, 1.238)                         # where the robe ends and her skin starts
def torso(c):
    c.add(E((0, 1.10, -.045), (.146, .185, .108)), .03).add(E((0, .95, -.035), (.128, .17, .102)), .06).add(E((0, 1.085, .012), (.116, .085, .066)), .07)      # rib cage, waist, chest
    c.add(Pa([(0, 1.200, -.058), (0, 1.262, -.045), (0, 1.33, -.032), (0, 1.46, -.026)], [.067, .0560, .0500, .0520], 6), .018).add(E((0, 1.50, -.03), (.096, .130, .110)), .02)      # neck and skull
    for d in (-1, 1):
        c.add(Pa([(d * x, y, z) for x, y, z in ARM], ARM_R, 6), .035)
        c.add(Pa([(d * .024, 1.400, -.066), (d * .030, 1.310, -.074), (d * .062, 1.240, -.074), (d * .108, 1.215, -.066), (d * .156, 1.206, -.058)], [.022, .024, .029, .032, .034], 6), .030)      # trapezius
        c.add(Pa([(d * .013, 1.232, .020), (d * .060, 1.237, .017), (d * .110, 1.241, -.008), (d * .166, 1.230, -.040)], [.0095, .0075, .0075, .0090], 6), .014)      # collarbone
        c.add(Pa([(d * .048, 1.415, -.034), (d * .037, 1.335, -.003), (d * .022, 1.270, .011), (d * .012, 1.234, .021)], [.0125, .0115, .0095, .0072], 6), .013)      # from behind the ear to the pit of the throat
    c.push((0, 1.238, .030), (.013, .016, .022), -.0085); return c
def figure(vox=.0046):
    lo, hi = (-.47, -.008, -.44), (.47, 1.70, .50); c = Clay(lo, hi, vox); X, Y, Z = c.ax[0][:, None, None], c.ax[1][None, :, None], c.ax[2][None, None, :]
    torso(c).add(E((0, .81, .08), (.250, .100, .25)), .07).add(E((0, .40, .04), (.275, .48, .26)), .06).add(E((0, .0, .06), (.33, .075, .34)), .07)
    for d in (-1, 1): c.add(Pa([(d * .10, .845, .0), (d * .125, .835, .26), (d * .135, .50, .29), (d * .145, .05, .305)], [.085, .080, .090, .110]), .06)
    n = cloud_noise(c.D.shape, vox / .20, 3, 2); a = np.arctan2(X, Z - .03); s = np.abs(np.sin(a * 7.5 + n * 1.5 + .7)) ** .75; s2 = np.sin(a * 23 + n * 3.4 + Y * 2); low = sm(-Y, -.78, -.42); c.D = c.D + low * (.026 * (.62 - s) + .0045 * s2)      # the skirt falls in deep folds
    front = lambda pts: [c.snap((x, y, .0), (0, 0, 1), .4) for x, y in pts]; rng = random.Random(8)
    c.D = c.D - .0055 * sm(neckline(X, Z) - Y, -.0035, .0035) * sm(Y, 1.02, 1.12); c.line(front([(x, 1.211 + 3.4 * x * x, 0) [:2] for x in np.linspace(-.125, .125, 13)]), .0060, .0068, 4, False)      # the robe lies on her skin with a rolled edge
    for k in range(6): w, y0 = .150 - .007 * k, 1.236 - .016 * k; c.line(front([(-w, y0), (-w * .62, y0 - .046 - .009 * k), (0, y0 - .064 - .013 * k), (w * .62, y0 - .046 - .009 * k), (w, y0)]), .0085 + .003 * rng.random(), (.0105 if k % 2 else -.0150), 6)
    for k, x in enumerate((-.112, -.078, -.047, -.016, .017, .046, .077, .111)): c.line(front([(x * (.74 + .26 * u), 1.045 + .20 * abs(x) - u * (.125 + .20 * abs(x))) for u in np.linspace(0, 1, 7)]), .0080 + .002 * rng.random(), (.0065 if k % 2 else -.0095), 4)      # and falls straight from her chest to her lap
    # the veil: a second skin over head, shoulders and arms, open at the front
    v = Clay(lo, hi, vox); k = .020; arm = lambda d, g: Pa([(d * x, y, z) for x, y, z in ARM], [q + g for q in ARM_R], 6)
    v.add(E((0, 1.507, -.032), (.124 + .022, .160 + .022, .128 + .022)), .02).add(E((0, 1.36, -.066), (.114, .20, .120)), .06).add(Pa([(-.176, 1.180, -.052), (-.095, 1.209, -.062), (0, 1.222, -.064), (.095, 1.209, -.062), (.176, 1.180, -.052)], [.054 + k, .046 + k, .054 + k, .046 + k, .054 + k], 6), .085).add(E((0, 1.06, -.055), (.160 + k, .23, .125 + k)), .04).add(E((0, .95, -.050), (.150 + k, .20, .122 + k)), .05).add(E((0, 1.09, .014), (.125 + k, .095 + k, .072 + k)), .05).add(E((0, .83, .02), (.270, .130, .235)), .06)
    for d in (-1, 1): v.add(arm(d, k), .045)
    a = np.arctan2(X, Z + .05); s = np.sin(a * 6.5 + n * .5 + .35) ** 2; s2 = np.sin(a * 21 + n * 1.2); drop = sm(-Y, -1.20, -.88) * (1 - sm(Z, .02, .09)); v.D = (v.D + drop * (.015 * (.5 - s) + .0020 * s2)).astype(np.float32); rng = random.Random(21)
    for d in (-1, 1):                                                                         # long folds: from the crown past the neck, over the shoulder and down the arm
        for i in range(7):
            u = i / 6; g = rng.uniform(-.004, .004); knots = [(.112 + .026 * u, 1.50 - .02 * u), (.104 + .046 * u, 1.37 - .02 * u), (.112 + .078 * u, 1.250 - .030 * u), (.126 + .088 * u, 1.10), (.134 + .086 * u, 1.015)]; way, _ = spline([(d * (x + g), y, 0) for x, y in knots], [1] * 5, 4); pts = [(p[0], p[1]) for p in way]
            v.line([v.snap((x, y, -.03), (0, 0, 1), .45) for x, y in pts], .0085 + .004 * rng.random(), (.0080 if i % 2 else -.0135) * rng.uniform(.8, 1.1), 2)
    for d in (-1, 1):                                                                         # the sleeve creases across the bend of the elbow and droops at the wrist
        for x0, y0, x1, y1, h in ((.214, .985, .168, .945, -.0085), (.226, .950, .184, .918, .0060), (.206, .915, .160, .902, -.0070)): v.line([v.snap((d * (x0 + (x1 - x0) * u), y0 + (y1 - y0) * u - .010 * math.sin(u * math.pi), .0), (0, 0, 1), .45) for u in np.linspace(0, 1, 6)], .0110, h, 4)
    v.soften(1); e = np.abs(X) - half(Y[0, :, 0])[None, :, None] - .004 * np.sin(Y * 31); ahead = sm(Z, -.02, .03); v.D = v.D - ahead * .0075 * np.exp(-((e - .009) / .008) ** 2); o = np.maximum(e, -(Z - .005)); h = hem(X, Z); v.D = v.D - .006 * np.exp(-((Y - h - .008) / .008) ** 2)
    under = np.maximum(-o, h - Y); c.D = np.maximum(c.D, np.where(under < .004, v.D + .009, -9)).astype(np.float32)                      # nothing she wears underneath can push through the veil
    skin = Clay(lo, hi, vox); skin.D = v.D.copy(); v.D = np.maximum(v.D, under).astype(np.float32); v.soften(1); full = Clay(lo, hi, vox); full.D = v.D.copy()
    room = np.maximum(skin.D + .0125, 1.222 + 1.3 * np.maximum(np.abs(X) - .080, 0) - Y); v.D = np.maximum(v.D, -room).astype(np.float32)      # the hood is a thin shell: open air round her neck and head
    k = .003; q = np.clip(.5 + .5 * (c.D - v.D) / k, 0, 1); c.D = c.D + (v.D - c.D) * q - k * q * (1 - q); c.rough(.045, .0014, 2); c.D = np.maximum(c.D, .003 - Y).astype(np.float32); return c, v, full, skin
SKIN = (.780, .575, .415)                                                                        # warm olive, a Greek woman who has seen some sun
def bare(P, v): return sm(P[:, 1] - neckline(P[:, 0], P[:, 2]), -.0005, .0055) * (v.at(P) >= .0045)                # 1 where her skin shows
@kind('dressed', round=.002)
def _(g):
    """cloth, and plain smooth skin where the Skin map says so"""
    x, y, z = g.sep(g.G); P = g.P; n1 = g.noise(P, 7, 5); wv = g.noise(P, 130, 2); sk, _a, _b = g.sep(g.attr('Skin').outputs['Vector'])
    weave = g.sin(x * 900) * g.sin((y + z * .6) * 900) * .5 + .5; c = g.scale(g.tint, .60 + .6 * n1 + .12 * weave); c = g.mix(g.cav * .75, c, g.scale(g.tint, .1)); c = g.mix(g.edge * .35, c, g.scale(g.tint, 1.7))
    n2 = g.noise(P, 34, 4, .6); pore = g.ramp(g.vor(P, 420), .36, .10); s = g.scale(g.tint, .84 + .20 * n1 + .16 * n2); s = g.mix(g.cav * .60, s, g.mulv(g.tint, (.50, .27, .21)))
    return g.mix(sk, c, s), (1 - sk) * .93 + sk * .52, 0.0, (weave * .0005 + (wv - .5) * .0008 + (g.noise(P, 12, 3) - .5) * .004) * (1 - sk) - pore * sk * .00016
def dye(v, skin):
    def f(P, N, b):
        x, y, z = P.T; on = v.at(P) < .0045; C = np.tile(np.array([[.245, .095, .195]], np.float32), (len(P), 1)); C *= (1 - .35 * np.clip(1 - y / .5, 0, 1))[:, None]; q = ((y > 1.20) & ~on); C[q] *= (1 + .55 * sm(y[q], 1.20, 1.30))[:, None]; sk = bare(P, v)[:, None]; C = C * (1 - sk) + np.array([SKIN], np.float32) * (1 - .22 * sm(y, 1.29, 1.37))[:, None] * sk; C[(y > 1.405) & ~on] = (.035, .028, .036)
        C[on] = (.80, .735, .60); e, h = np.abs(x) - half(y) - .004 * np.sin(y * 31), y - hem(x, z); s = np.where((z > 0) & (e < .034), e, h); t = np.where((z > 0) & (e < .034), y, np.arctan2(x, z + .04) * .30)
        u = (t / .030) % 1; w = (s - .010) / .017; key = ((w > 0) & (w < 1)) & ((u < .16) | ((w > .82) & (u < .80)) | ((u > .64) & (u < .80) & (w > .30)) | ((w > .30) & (w < .48) & (u > .34) & (u < .80)) | (w < .16)); C[on & ((s < .006) | key | ((s > .030) & (s < .034)))] = (.70, .42, .10); lin = on & (skin.at(P) < -.0065) & (y > 1.20); deep = sm(-z, -.005, .085)[:, None]; C[lin] = (np.array([[.30, .235, .165]], np.float32) * (1 - .86 * deep))[lin]; q = ~on & (y > 1.225); C[q] *= (1 - .72 * sm(-z, .035, .095))[q][:, None]; return C
    return f

# ---------------- the mask ----------------
MK, MO, MT = .335, Vector((0, 1.476, .040)), .05
FY = (333, 337, 345, 358, 375, 400, 450, 500, 560, 600, 700, 760, 800, 840, 900, 1000, 1100, 1170, 1210, 1240, 1258, 1268, 1272); FW = (0, .070, .108, .142, .168, .196, .232, .256, .277, .286, .298, .305, .306, .296, .272, .240, .203, .166, .134, .104, .078, .050, .020)      # half width of the face at each height
def mask(vox=.0030):
    """tragedy, as the Greek actors wore her: brows wrung up in the middle, hollow drooping eyes, a howling mouth. Points are thousandths of her height, (515, 800) is the middle"""
    c = Clay((-.345, -.51, -.09), (.345, .51, .46), vox); X, Y, Z = c.ax[0][:, None, None], c.ax[1][None, :, None], c.ax[2][None, None, :]; Q = lambda px, py, z=0.0, d=1: (d * (px - 515) / 1000, (800 - py) / 1000, z)
    on = lambda pts, d=1, l=0.0: [c.snap(Q(x, y, .1, d), (0, 0, 1), .42, l) for x, y in pts]; w = np.interp(800 - c.ax[1] * 1000, FY, FW, left=0, right=0); w = np.convolve(np.pad(w, 4, mode='edge'), np.ones(9) / 9, 'valid')[None, :, None]; w = np.maximum(w, 1e-3); dep = .265 * np.sqrt(np.clip(w / .305, 0, 1)); c.D = ((np.sqrt((X / w) ** 2 + (Z / dep) ** 2) - 1) * np.minimum(w, dep)).astype(np.float32); c.D = np.maximum(c.D, np.maximum(Y - .4600, -.4655 - Y)).astype(np.float32); c.soften(2)
    c.push((0, .20, .25), (.16, .11, .10), .022); c.push((0, -.24, .25), (.15, .15, .10), .030)                             # a heavy brow and a muzzle that the mouth sits on
    for d in (-1, 1):
        c.push(Q(748, 905, .16, d), (.055, .10, .09), -.030); c.push(Q(655, 850, .22, d), (.06, .05, .08), -.012)                  # hollow cheeks
        c.add(Pa(on([(600, 800), (672, 822), (742, 812), (790, 770)], d, -.012), [.020, .036, .040, .026], 6), .05)                  # the sagging bag of the cheek
        c.add(Pa(on([(575, 552), (625, 540), (690, 565), (745, 622), (792, 690)], d, -.010), [.022, .034, .036, .032, .016], 6), .045)              # flesh of the brow, hanging over the outer corner
    c.add(Pa([Q(515, 560, .262), Q(515, 660, .286), Q(515, 760, .314), Q(515, 824, .328)], [.027, .032, .045, .054], 6), .05); c.add(E(Q(515, 842, .325), (.060, .038, .048)), .03)
    for d in (-1, 1): c.add(E(Q(580, 851, .278, d), (.038, .034, .056), (0, d * .30, d * .22)), .034); c.crease(on([(560, 806), (572, 838), (570, 862)], d), .008, .006, .3)
    # the mouth: a thick rolled lip all the way round a dark hole, corners dragged down
    lipc = [(515, 957), (430, 961), (372, 985), (338, 1036), (334, 1092), (356, 1132), (400, 1131), (448, 1106), (515, 1096)]; up_ = lambda p: 515 + (515 - p) * .95; hole = [(515, 981), (436, 984), (390, 1002), (364, 1042), (359, 1086), (371, 1106), (396, 1103), (446, 1079), (515, 1070)]
    lr = [.024, .023, .021, .020, .021, .022, .024, .027, .028]; loop_ = [on([(up_(x), y)], d, .002)[0] for d, L_ in ((1, lipc), (-1, lipc[-2:0:-1])) for x, y in L_]; c.add(Pa(loop_ + loop_[:1], lr + lr[-2:0:-1] + lr[:1], 7), .022)                       # one closed roll, so there is no seam in the middle
    def poly(pts):
        """flat distance to a closed outline, below zero inside"""
        q, _ = spline([(a, b, 0) for a, b, _z in pts] + [(pts[0][0], pts[0][1], 0)], [0] * (len(pts) + 1), 5); q = [Vector(p) for p in q]
        def f(x, y, z):
            best, ins = np.full(np.broadcast_shapes(x.shape, y.shape), 9., np.float32), None; ins = np.zeros(best.shape, bool)
            for a, b in zip(q, q[1:]):
                e = b - a
                if e.length < 1e-6: continue
                t = np.clip(((x - a.x) * e.x + (y - a.y) * e.y) / e.length_squared, 0, 1); best = np.minimum(best, np.hypot(x - a.x - t * e.x, y - a.y - t * e.y)); ins ^= ((a.y > y) != (b.y > y)) & (x < (b.x - a.x) * (y - a.y) / (b.y - a.y + 1e-12) + a.x)
            return np.where(ins, -best, best)
        return f, q
    mouth = [Q(up_(x), y, 0, 1) for x, y in hole] + [Q(up_(x), y, 0, -1) for x, y in hole[-2:0:-1]]; pf, _ = poly(mouth); c.cut(Clay.field(Q(330, 1125, .13), Q(700, 965, .46), lambda x, y, z: np.maximum(pf(x, y, z) + np.clip(.26 - z, 0, 1) * .10, .135 - z)), .010)
    # eyes: tall by the nose, dragged down at the outer corner, nothing behind them
    eye = [(566, 664), (569, 626), (592, 592), (626, 584), (654, 598), (680, 636), (712, 670), (752, 700), (742, 730), (712, 752), (668, 758), (618, 742), (584, 710)]; EY = []
    for d in (-1, 1):
        rim = [Q(x, y, 0, d) for x, y in eye]; f, _ = poly(rim); EY.append(f); c.line(on([(588, 583), (628, 572), (664, 590), (694, 630), (730, 664), (774, 692)], d), .013, .020, 6); c.line(on([(572, 716), (612, 756), (668, 772), (724, 762), (768, 728)], d), .013, .021, 6)
        c.cut(Clay.field(Q(556 if d > 0 else 764, 768, .07, d), Q(764 if d > 0 else 556, 574, .46, d), lambda x, y, z, f=f: np.maximum(f(x, y, z), .085 - z)), .007)
    # folds, deep enough to hold the shadow
    for d in (-1, 1):
        for pts, w_, dp, bk in (([(515, 459), (552, 452), (612, 434), (668, 442), (712, 470), (752, 520)], .0125, .036, .45), ([(515, 531), (556, 518), (612, 489), (664, 492), (708, 520), (748, 566), (776, 612)], .0150, .050, .45), ([(588, 768), (630, 795), (690, 806), (744, 792), (786, 752)], .0085, .020, .4), ([(600, 838), (650, 864), (706, 876), (762, 856), (800, 812)], .0130, .034, .35), ([(604, 884), (650, 916), (694, 962), (722, 1022), (720, 1086)], .0150, .048, .45), ([(560, 902), (610, 922), (650, 946)], .0110, .018, .3), ([(536, 566), (552, 610), (550, 660)], .0110, .014, .2)): c.crease(on(pts, d), w_, dp, bk, 7)
        c.crease(on([(515, 1136), (580, 1142), (640, 1160), (690, 1156)], d), .0150, .036, .3); c.crease(on([(745, 960), (738, 1030), (712, 1100), (668, 1170)], d), .010, .010, .4)
    c.crease(on([(462, 459), (515, 462), (568, 459)]), .0120, .016, .3); c.crease(on([(462, 527), (515, 533), (568, 527)]), .0150, .022, .3)
    c.push(Q(515, 1206, .20), (.085, .040, .07), .024); c.push(Q(515, 1214, .23), (.012, .030, .05), -.010)
    for d in (-1, 1): c.cut(Pa([Q(541, 879, .330, d), Q(562, 876, .322, d), Q(590, 867, .296, d)], [.0095, .0150, .0095], 5), .005); c.push(Q(560, 880, .33, d), (.02, .012, .03), -.006)
    c.rough(.16, .0045, 3, 3); c.rough(.028, .0011, 7, 3); c.D = np.maximum(c.D, -.040 - Z).astype(np.float32); return c, pf, EY
def pigment(c, pf, EY):
    """old white paint: ivory where it stands proud, soot rubbed into every fold, black inside the holes"""
    soft = Clay(c.lo, c.lo + (np.array(c.D.shape) - 1) * c.vox, c.vox); soft.D = c.D.copy()
    def f(P, N, b):
        q = np.stack([(P[:, 0] - MO.x), (P[:, 1] - MO.y), (P[:, 2] - MO.z)], 1) / MK; k, s = math.cos(-MT), math.sin(-MT); q = np.stack([q[:, 0], q[:, 1] * k - q[:, 2] * s, q[:, 1] * s + q[:, 2] * k], 1).astype(np.float32); n = np.stack([N[:, 0], N[:, 1] * k - N[:, 2] * s, N[:, 1] * s + N[:, 2] * k], 1); x, y, z = q.T
        cav = sum(np.clip((r * .93 - c.at(q + n * r)) / (r * g), 0, 1) * u for r, g, u in ((.012, .75, .45), (.030, .85, .55), (.060, 1.2, .30))); cav = np.clip(cav, 0, 1); top = np.clip((c.at(q - n * .035) + .0255) / .012, 0, 1) * (1 - cav); r = np.random.default_rng(4)
        st = np.array([noise.noise(Vector((p[0] * 9, p[1] * 34, p[2] * 9))) for p in q[::1]], np.float32) if len(q) < 90000 else np.interp(np.arange(len(q)), np.arange(0, len(q), 3), [noise.noise(Vector((p[0] * 9, p[1] * 34, p[2] * 9))) for p in q[::3]]).astype(np.float32)
        base = np.array([.735, .745, .715], np.float32); C = np.tile(base, (len(q), 1)) * (1 + .13 * st)[:, None]; mixc = lambda C, col, a: C * (1 - a[:, None]) + np.array(col, np.float32) * a[:, None]; C = mixc(C, (.80, .76, .665), top * .55); C = mixc(C, (.60, .59, .64), np.clip(st, 0, 1) * .45); C = mixc(C, (.60, .585, .57), sm(np.abs(x), .20, .31) * .5); C = mixc(C, (.120, .108, .118), np.clip(cav * 1.28, 0, 1) ** .85 * .95)
        px, py = x[:, None], y[:, None]; inn = np.minimum(EY[0](px, py, 0)[:, 0], EY[1](px, py, 0)[:, 0]); C = mixc(C, (.004, .003, .005), np.where((z > .05) & (n[:, 2] < .995), sm(-inn, -.0025, .0015) * sm(-n[:, 2], -.80, -.45), 0)); C = mixc(C, (.004, .003, .005), np.where(z > .05, sm(-inn, .006, .010), 0)); nos = np.minimum.reduce([np.hypot(np.abs(x) - a, (y - b) * 1.25) - r_ for a, b, r_ in ((.030, -.079, .010), (.047, -.076, .014), (.070, -.068, .009))]); C = mixc(C, (.012, .009, .011), sm(-nos, -.004, .004) * sm(-n[:, 1], .15, .55) * (z > .2)); m = pf(px, py, 0)[:, 0]; deep = np.where(z > .10, sm(-m, .001, .010), 0); C = mixc(C, (.030, .024, .028), deep * (1 - .45 * sm(y, -.292, -.255) * 0)); return C
    return f
def face():
    c, pf, EY = mask(); me = c.mesh(); M = Matrix.Translation(V(*MO)) @ Matrix.Rotation(MT, 4, 'X') @ Matrix.Scale(MK, 4); me.transform(M); me.update(); make_clay('oracle_mask', me, thin(me.copy(), 30000), 'plaster', pigment(c, pf, EY), tex=2048, fs=2.4, cage=.0035)
@kind('plaster', round=.001)
def _(g):
    P = g.P; n1 = g.noise(P, 8, 5); n2 = g.noise(P, 70, 5, .6); br = g.noise(g.mulv(P, (26, 26, 120)), 1, 4, .6); chip = g.ramp(g.noise(P, 17, 7, .72) + g.edge * .22, .69, .73); crack = g.ramp(g.vor(g.addv(P, g.scale(g.noise3(P, 12), .05)), 9, 'DISTANCE_TO_EDGE'), .012, .002) * g.ramp(g.noise(P, 7, 2), .54, .64)
    c = g.scale(g.tint, .80 + .30 * n1 + (n2 - .5) * .22 + (br - .5) * .30); c = g.mix(chip * .55, c, g.mulv(g.tint, (.62, .50, .40))); c = g.mix(crack * .75, c, g.lin(0x15100f)); c = g.mix(g.cav * .30, c, g.lin(0x0c0a0c)); return c, .56 + n2 * .2 + chip * .2, 0.0, (br - .5) * .0011 + (n2 - .5) * .0008 - chip * .0010 - crack * .0014

def gear():
    """what she wears and sits on: wreath, the lights in her eyes, tripod"""
    _, _, v, _ = figure(.0070); GO, p = K('gold', 0xe6ac3c), []
    p += [(ball(MO + Vector((d * .136 * MK, .112 * MK, .106 * MK)), .0058, (1, 1, .5), 3), Tint((.62, .36, 1.0), 'glow')) for d in (-1, 1)]
    rng = random.Random(3); O_ = Vector((0, 1.50, -.03))                                      # laurel lies on the veil and meets over the brow
    ring_ = lambda t: Vector(v.snap(tuple(O_ + Vector((0, .160 - .066 * abs(t), 0))), (math.sin(t * 2.75), 0, math.cos(t * 2.75)), .30, .002))
    for d in (-1, 1):
        p.append((curl([ring_(d * t) for t in np.linspace(.02, .98, 14)], [.0032] * 14, 8), GOLD))
        for i in range(13):
            t = .97 - i * .073; a, b = ring_(d * t), ring_(d * max(.0, t - .10)); f = (a - O_); f.y = 0; f = f.normalized(); w = Vector((0, 1, 0))
            for s in (-1, 1): p += leaf(a + f * .002, a + (b - a).normalized() * .036 + w * s * .017 + f * (.010 + .003 * rng.random()), .0085, GO, 0, tuple(f + w * s * .15), .10, .0016, 14, 8, stalk=.05)
        p += [(ball(ring_(d * t) + (ring_(d * t) - O_).normalized() * .006, .0052, sub=2), K('gem', 0x8a2ad0)) for t in (.10, .33, .56)]
    p += [(ball(ring_(0) + Vector((0, 0, .006)), .0105, (1, 1.25, .7), 3), K('gem', 0x8a2ad0)), (loop(ring_(0) + Vector((0, 0, .005)), .0112, .0022, (0, 0, 1), 32, 8, 1.25), GO)]
    # tripod: three legs on lion's feet, two rings
    for a in (-1.12, 1.12, math.pi):
        s, k = math.sin(a), math.cos(a); at = lambda r, y: (s * r, y, k * r); p.append((curl([at(.300, .80), at(.325, .62), at(.335, .40), at(.352, .20), at(.385, .075), at(.392, .040)], [.0165, .0145, .0145, .0155, .0185, .0200], 12, 1, 7), BRZ))
        p += [(ball(at(.402, .026), .034, (1, .75, 1), 3), BRZ)] + [(ball((s * .432 + k * e * .020, .020, k * .432 - s * e * .020), .0155, (1, .95, 1.1), 3), BRZ) for e in (-1, 0, 1)] + [(curl([(s * .440 + k * e * .020, .024, k * .440 - s * e * .020), (s * .455 + k * e * .021, .018, k * .455 - s * e * .021), (s * .460 + k * e * .021, .004, k * .460 - s * e * .021)], [.0062, .0050, .0008], 8), K('bone', 0xd8c8a0)) for e in (-1, 0, 1)]
        for y, r in ((.62, .325), (.40, .335), (.20, .352)): p.append((lathe([(.0165, -.012), (.0225, -.008), (.0240, 0), (.0225, .008), (.0165, .012)], 16, c=at(r, y)), GOLD))
        p += turned(leafy((0, 0, 0), .10, OLD, 5, 1.5), 0, a, 0, at(.315, .79))
    p += [(loop((0, .795, 0), .302, .0150, (0, 1, 0), 96, 12), BRZ), (loop((0, .400, 0), .335, .0085, (0, 1, 0), 96, 10), BRZ), (loop((0, .200, 0), .352, .0085, (0, 1, 0), 96, 10), BRZ)]
    make('oracle_gear', p, tex=2048, fs=1.2, glow=1.4)
def oracle():
    c, v, _, skin = figure(); me = c.mesh(); make_clay('oracle', me, thin(me.copy(), 60000), 'dressed', dye(v, skin), tex=2048, fs=1.9, cage=.007, zones=lambda P, N: {'Skin': np.stack([bare(P, v)] * 3, 1)})

# ---------------- her table ----------------
def table():
    ma, st, bk, p = K('marble', 0xb9ac96), K('stone', 0x766c60), K('blackmarble', 0x1b181f), []
    p += [(slab_at((0, .036, .70), (1.40, .072, .54), seed=61, n=16, rnd=.014, rough=.006, chips=8, deep=.045), st), (slab_at((0, .706, .71), (1.44, .070, .54), seed=62, n=18, rnd=.011, rough=.003, chips=7, deep=.030), ma)]
    for d in (-1, 1):
        p += [(slab_at((d * .47, .37, .70), (.17, .610, .36), seed=64 + d, n=13, rnd=.012, rough=.004, chips=5, deep=.03), ma), (slab_at((d * .47, .100, .70), (.225, .060, .42), seed=70 + d, n=10, rnd=.012, rough=.003, chips=3, deep=.02), ma), (slab_at((d * .47, .645, .70), (.225, .055, .42), seed=74 + d, n=10, rnd=.012, rough=.003, chips=3, deep=.02), ma)]
        p += leafy((d * .47, .335, .880), .150, OLD, 7, 1.9); p += scroll((d * .47 + .034, .255, .880), .040, 1.6, .0085, OLD, 1) + scroll((d * .47 - .034, .255, .880), .040, 1.6, .0085, OLD, -1)
    p += keys(-.684, .684, .686, .040, .977, .008, 25, GOLD)
    prof = [(-.93, .738), (-.93, .754), (-.918, .7633), (-.522, 1.0107), (-.500, 1.012), (-.490, 1.000), (-.490, .738)]; p += turned([(cut_plate(prof[::1], [], -.64, .64, .006, 3), bk)], 0, math.pi / 2, 0)                    # one long slope for the shards to lie on
    (z0, y0), (z1, y1) = SLOPE; n = Vector((0, z0 - z1, y1 - y0)).normalized(); up = Vector((0, y1 - y0, z1 - z0)).normalized(); q = lambda x, s, l: tuple(Vector((x, y0, z0)) + up * s + n * l)
    p.append((tube([q(x, .030, .006) for x in np.linspace(-.622, .622, 40)], [.0105] * 40, 12), GOLD)); p += [(ball(q(d * .630, .030, .006), .0165, sub=3), GOLD) for d in (-1, 1)]
    for d in (-1, 1): p += [(tube([q(d * .618, s, .002) for s in np.linspace(.045, .455, 16)], [.0055] * 16, 10), OLD), (ball(q(d * .618, .458, .003), .0095, sub=2), GOLD)]
    p.append((tube([q(x, .458, .002) for x in np.linspace(-.612, .612, 40)], [.0055] * 40, 10), OLD))
    make('oracle_table', p, tex=2048, fs=1.0)

# ---------------- shards ----------------
CORNERS = (((-.128, .104), (-.030, .128), (.070, .112), (.136, .068), (.118, -.050), (.050, -.118), (-.066, -.128), (-.134, -.040)),
           ((-.126, .120), (.128, .120), (.140, .020), (.092, -.084), (.010, -.130), (-.090, -.100), (-.140, -.012)),
           ((-.100, .106), (.020, .132), (.112, .088), (.140, -.020), (.116, -.116), (-.010, -.122), (-.124, -.110), (-.138, .020)))
def bow(x, y): return -(x * x) / .62 - (y * y) / 1.3                                              # how the pot curved. The game bends its painting the same way
def shard(i):
    """a piece of a painted pot. The painting itself (what it gives you) is put on by the game"""
    W_ = 768; m = np.zeros((W_, W_), np.float32); r = lambda a, b, v=1.0: m.__setitem__(slice(int(a * W_), int(b * W_)), v); U = np.arange(W_) / W_
    if i == 0: r(.0, .075); meander(m, .095, .175, 9); r(.190, .202); r(.840, .852); r(.875, 1)
    elif i == 1: r(.0, .160); r(.178, .190); r(.815, .827); r(.850, 1)
    else:
        r(0, .10); r(.120, .132); r(.800, .812); r(.965, 1)
        for k in range(13): q = np.arange(int(.822 * W_), int(.955 * W_)); t = (q - q[0]) / len(q); x = np.abs(U * 13 - k - .5); m[q[0]:q[-1] + 1] = np.maximum(m[q[0]:q[-1] + 1], (x[None] < .44 * t[:, None]))
    base = 'sherd_paint%d' % i; pottery(base, m, planar=(-.15, -.15, .30, .30), ruin=.45); paint_, name = KINDS[base][0], 'sherd%d' % i
    def f(g):                                                                                   # raw clay on the broken edges and the back
        c, ro, M, h = paint_(g); c2, r2, _m, h2 = KINDS['clay'][0](g); ny = g.sep(g.new('ShaderNodeNewGeometry').outputs['Normal'])[1]; q = g.ramp(-ny, .62, .84); return g.mix(q, c2, c), r2 + (ro - r2) * q, 0.0, h2 + (h - h2) * q
    KINDS[name] = (f, {'round': .0015}); vox = .00155; c = Clay((-.165, -.155, -.075), (.165, .155, .030), vox); X, Y = c.ax[0][:, None], c.ax[1][None, :]; Q = [Vector(q) for q in CORNERS[i]]; d = np.full((len(c.ax[0]), len(c.ax[1])), 9., np.float32); inside = np.zeros(d.shape, bool)
    for a, b in zip(Q, Q[1:] + Q[:1]):
        e = b - a; t = np.clip(((X - a.x) * e.x + (Y - a.y) * e.y) / e.length_squared, 0, 1); d = np.minimum(d, np.hypot(X - a.x - t * e.x, Y - a.y - t * e.y)); inside ^= ((a.y > Y) != (b.y > Y)) & (X < (b.x - a.x) * (Y - a.y) / (b.y - a.y + 1e-12) + a.x)
    d = np.where(inside, -d, d)[:, :, None]; n1, n2 = cloud_noise(c.D.shape, vox / .045, 5 + i, 2), cloud_noise(c.D.shape, vox / .010, 9 + i, 3); XX, YY, ZZ = c.ax[0][:, None, None], c.ax[1][None, :, None], c.ax[2][None, None, :]; keep = np.ones_like(YY) if i != 1 else 1 - sm(YY, .095, .110)
    t = .0125; zf = bow(XX, YY); shell = np.abs(ZZ - zf + t / 2) - t / 2; D = np.maximum(shell, d + (n1 * .0062 + n2 * .0022) * keep + (ZZ - zf) * -.25 * keep)
    if i == 1: lip = np.hypot((YY - .1165) / 1.0, (ZZ - bow(XX, .1165) + .003) / 1.0) - .0125; lip = np.maximum(lip, np.abs(XX) - .1265 + n1 * .005 + n2 * .002); k = .010; q = np.clip(.5 + .5 * (D - lip) / k, 0, 1); D = D + (lip - D) * q - k * q * (1 - q)
    c.D = D.astype(np.float32); c.rough(.012, .00045, 4, 2); me = c.mesh(); make_clay('shard%d' % i, me, thin(me.copy(), 9000), name, lambda P, N, b: np.tile(np.array([[.66, .34, .165]], np.float32), (len(P), 1)), tex=1024, fs=2.2, cage=.003)

# ---------------- a knucklebone: what Greeks threw before dice ----------------
def knuckle(tris=9000):
    c = Clay((-.80, -1.10, -.66), (.80, 1.10, .66), .020); c.add(Pa([(0, .50, 0), (0, 0, .02), (0, -.55, .0)], [.40, .33, .38], 6, (1.10, 1, .86)), .10)
    for d in (-1, 1): c.add(Pa([(d * .33, .52, -.33), (d * .36, .74, .0), (d * .33, .50, .34)], [.22, .25, .22], 6), .10); c.add(Pa([(d * .30, -.60, -.26), (d * .32, -.74, .02), (d * .29, -.58, .28)], [.20, .21, .20], 6), .12); c.cut(E((d * .80, -.02, .02), (.36, .42, .46)), .12); c.add(E((d * .46, .22, -.20), (.14, .20, .16)), .10)
    c.cut(Pa([(0, .62, -.75), (0, 1.03, -.10), (0, .72, .72)], [.17, .20, .17], 6), .12); c.cut(Pa([(0, -.80, -.62), (0, -1.04, 0), (0, -.80, .62)], [.10, .12, .10], 6), .10); c.cut(E((0, -.02, .62), (.26, .36, .28)), .12); c.cut(E((.05, .05, -.60), (.20, .30, .26)), .12)
    c.rough(.30, .030, 3, 3); c.rough(.08, .008, 5, 2); return [(lump(c, tris), K('bone', 0xe0d0a6))]
def bone(): make('knuckle', turned(knuckle(5200), 0, 0, 0, (0, 0, 0), .030), tex=512, fs=2.6)

def build(part): {'oracle': oracle, 'gear': gear, 'face': face, 'table': table, 'bone': bone, 'shard0': lambda: shard(0), 'shard1': lambda: shard(1), 'shard2': lambda: shard(2)}[part]()
