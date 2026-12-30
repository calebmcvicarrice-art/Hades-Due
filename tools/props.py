# Things you tap: the slab that shows every winning line, and the padlock on your next relic slot.
from kit import *
from shapes import *
from room import slab_at
from machine import cut_plate, rrect, moulding, keys, leafy, GOLD, OLD, BRZ, IRONC

# the six kinds of line as cells of a 5 x 4 board, row 0 on top
BOARDS = [[(x, 1) for x in range(5)], [(2, y) for y in range(4)], [(x, 3 - x) for x in range(4)],
          [(1, 1), (2, 1), (1, 2), (2, 2)], [(0, 0), (1, 1), (2, 2), (3, 1), (4, 0)], [(x, y) for x in range(5) for y in range(4)]]

def stele():
    """a marble slab under a small temple roof; gold tiles set into it. Stands on the floor, front at +z"""
    ma, st, dk, p = K('marble', 0xcabda6), K('stone', 0x7a7064), K('blackmarble', 0x17141b), []
    p += [(slab_at((0, .048, 0), (.80, .096, .34), seed=51, n=14, rnd=.012, rough=.005, chips=7, deep=.04), st), (slab_at((0, .125, 0), (.70, .062, .255), seed=52, n=12, rnd=.009, rough=.003, chips=4, deep=.02), ma)]
    p += keys(-.315, .315, .106, .036, .124, .007, 11, OLD)
    p.append((slab_at((0, .495, -.018), (.61, .70, .096), seed=53, n=17, rnd=.009, rough=.0035, chips=6, deep=.022), ma))
    pitch, half, holes = .0445, .0178, []; p.append((cut_plate(rrect(-.262, .182, .262, .822, .008, 3), [], .026, .0365, .002, 1), dk))
    for k, lit in enumerate(BOARDS):
        cx, cy = (-.1295, .1295)[k % 2], .712 - (k // 2) * .211
        for y in range(4):
            for x in range(5):
                a, b = cx + (x - 2) * pitch, cy + (1.5 - y) * pitch; holes.append(rrect(a - half, b - half, a + half, b + half, .0045, 3)[::-1])
                if (x, y) in lit: g, e = half - .0017, half - .0066; p += [(cut_plate(rrect(a - g, b - g, a + g, b + g, .0042, 3), [rrect(a - e, b - e, a + e, b + e, .0024, 3)[::-1]], .034, .0585, .0024, 2), GOLD), (cut_plate(rrect(a - e - .001, b - e - .001, a + e + .001, b + e + .001, .0024, 3), [], .034, .0545, .0030, 2), Tint((1.0, .70, .20), 'glow'))]
        w, h = 2.5 * pitch + .0035, 2 * pitch + .0035; p.append((moulding(dense_(rrect(cx - w, cy - h, cx + w, cy + h, .004, 3)), [(-.001, .046), (-.001, .0545), (.0022, .0570), (.0052, .0545), (.0052, .046)]), OLD))
    p.append((cut_plate(rrect(-.274, .170, .274, .834, .010, 3), holes, .030, .0525, .0024, 2), ma))
    p.append((moulding(rrect(-.274, .170, .274, .834, .010, 3), [(-.002, .024), (-.002, .056), (.004, .062), (.011, .058), (.016, .048), (.016, .024)]), ma))
    # the roof: cornice, dentils, gable, and gilt leaves on its corners
    p.append((slab_at((0, .862, -.010), (.70, .034, .170), seed=54, n=13, rnd=.007, rough=.002, chips=5, deep=.016), ma)); p += [(box((-.315 + i * .035, .8375, .062), (.018, .016, .018)), ma) for i in range(19)]
    tri = lambda k, y0, y1: [(-k, y0), (k, y0), (k * .985, y0 + .012), (0, y1), (-k * .985, y0 + .012)]; p += [(cut_plate(tri(.345, .876, 1.022), [tri(.245, .892, .992)[::-1]], -.070, .066, .005, 2), ma), (cut_plate(tri(.262, .886, .998), [], -.055, .042, .003, 1), ma)]
    p += leafy((0, .900, .046), .078, GOLD, 7, 2.3); p += leafy((0, 1.012, .020), .070, GOLD, 5, 1.7); p += leafy((-.322, .892, .030), .052, GOLD, 5, 1.7, .30) + leafy((.322, .892, .030), .052, GOLD, 5, 1.7, -.30)
    for sx in (-1, 1): p += [(ball((sx * .300, y, .031), .0095, (1, 1, .6), 2), BRZ) for y in (.200, .500, .800)]
    make('stele', p, lambda q, c: mix(c, (.33, .36, .24), clamp((.34 - q.y) * 1.5 + noise.noise(q * 8) * .35, 0, .5)) if kind_of(c) == 'marble' else c, tex=2048, fs=1.15)
def dense_(path): return path

FLOOR = -.2165
def lock():
    """a bronze padlock chained to an empty stand. Its foot is where a relic's foot would be"""
    ma, p = K('blackmarble', 0x1f1b22), []
    p.append((lathe([(.001, FLOOR), (.128, FLOOR), (.134, FLOOR + .005), (.134, FLOOR + .016), (.126, FLOOR + .022), (.119, FLOOR + .027), (.119, FLOOR + .036), (.112, FLOOR + .042), (.001, FLOOR + .042)], 64), ma)); p.append((tube([(math.cos(k / 64 * math.tau) * .1235, FLOOR + .0265, math.sin(k / 64 * math.tau) * .1235) for k in range(65)], [.0036] * 65, 8), GOLD))
    y0 = FLOOR + .046; H = lambda t: (math.sin(t), math.cos(t)); shield = []                      # the body: shoulders wide, foot round
    for k in range(72): a = k / 72 * math.tau; s, c = H(a); r = .0765 * (1 + .060 * math.cos(2 * a) * -1 + .045 * math.cos(3 * a + math.pi)); shield.append((s * r * 1.08, y0 + .078 + c * r))
    shield = shield[::-1]; inner = [(x * .80, y0 + .078 + (y - y0 - .078) * .80) for x, y in shield]
    p += [(cut_plate(shield, [], -.031, .031, .010, 5), BRZ), (cut_plate(inner, [], .024, .0375, .0045, 3), OLD)]; p.append((moulding(shield, [(-.014, .024), (-.014, .034), (-.009, .0385), (-.003, .036), (-.001, .028)]), GOLD))
    p += [(ball((x * .905, y0 + .078 + (y - y0 - .078) * .905, .0375), .0044, sub=2), GOLD) for x, y in shield[::6]]
    # keyhole on a raised rosette, black inside
    c = Vector((0, y0 + .080, 0)); hole = [(math.cos(a) * .0098, c.y + .010 + math.sin(a) * .0098) for a in np.linspace(-math.radians(62), math.radians(242), 26)] + [(-.0088, c.y - .026), (.0088, c.y - .026)]
    ros = [(math.sin(k / 80 * math.tau) * (.0335 + .0042 * math.cos(k / 80 * math.tau * 8)), c.y - .002 + math.cos(k / 80 * math.tau) * (.0375 + .0042 * math.cos(k / 80 * math.tau * 8))) for k in range(80)][::-1]
    p += [(cut_plate(ros, [hole[::-1]], .034, .0445, .0028, 3), GOLD), (box((0, c.y - .004, .0372), (.030, .054, .0016)), K('glaze', 0x050404))]
    # shackle, with the chain running through it and round the stand
    top = y0 + .134; bow = [(-.041, top - .020, 0), (-.041, top + .030, 0)] + [(math.cos(a) * .041, top + .046 + math.sin(a) * .041, 0) for a in np.linspace(math.pi, 0, 13)] + [(.041, top + .030, 0), (.041, top - .020, 0)]
    p.append((curl(bow, [.0112] * len(bow), 16), K('steel', 0x9aa0a6))); p += [(lathe([(.012, -.010), (.0185, -.009), (.0195, 0), (.0170, .008), (.012, .009)], 24, c=(x, top + .002, 0)), GOLD) for x in (-.041, .041)]
    f = FLOOR + .054; way = [(math.sin(a) * .1165, f + .003 * math.sin(a * 5), math.cos(a) * .1165) for a in np.linspace(.62, math.tau - .62, 26)]; up = [(-.090, f + .012, .070), (-.106, f + .055, .040), (-.098, f + .105, .012), (-.066, f + .150, .002), (-.034, top + .078, .0), (0, top + .064, .0), (.034, top + .078, .0), (.066, f + .150, .002), (.098, f + .105, .012), (.106, f + .055, .040), (.090, f + .012, .070)]
    p += chain(way, .0148, .0040, IRONC) + chain(up, .0148, .0040, IRONC)
    make('slot_lock', p, tex=1024, fs=1.8)

def build(part): {'stele': stele, 'lock': lock}[part]()
