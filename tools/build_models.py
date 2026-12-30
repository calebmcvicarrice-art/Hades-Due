# Builds every sculpted prop for Hades' Due and writes ../models.js (a base64 GLB).
# Run:  blender --background --factory-startup --python tools/build_models.py
# All coordinates below are written in three.js space (x right, y up, z towards the viewer).
import bpy, bmesh, math, random, os, base64, tempfile
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

random.seed(7)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def V(x, y, z): return Vector((x, -z, y))          # three -> blender
def T(v): return Vector((v.x, v.z, -v.y))          # blender -> three
def hexc(h): return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)
def mix(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
def mul(a, k): return tuple(c * k for c in a)

# ---------------- primitives (return (verts, faces) in blender space) ----------------
def tube(pts, radii, n=8, flat=1.0, caps=True):
    """smooth tube through pts (three space) with a radius per point"""
    P = [V(*p) for p in pts]
    if n >= 6: n *= 2                  # 4 and 5 sided shapes are meant to be angular
    verts, faces, rings = [], [], []
    up = Vector((0, 1, 0))          # so that "flat" squashes depth (or height, for tubes pointing at us)
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        a = d.cross(up if abs(d.dot(up)) < .95 else Vector((0, 0, 1))).normalized()
        if rings and a.dot(rings[-1]) < 0: a = -a
        rings.append(a)
        b = d.cross(a).normalized()
        for k in range(n):
            t = k / n * math.tau
            verts.append(p + (a * math.cos(t) + b * math.sin(t) * flat) * radii[i])
    for i in range(len(P) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    if caps:
        faces.append(tuple(range(n))[::-1])
        faces.append(tuple(range((len(P) - 1) * n, len(P) * n)))
    return verts, faces

def spline(pts, radii, steps=4):
    """catmull-rom through control points, radii interpolated"""
    out, rad = [], []
    q = [Vector(p) for p in pts]
    for i in range(len(q) - 1):
        a, b, c, d = q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, len(q) - 1)]
        for s in range(steps):
            t = s / steps
            out.append(tuple(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)))
            rad.append(radii[i] + (radii[i + 1] - radii[i]) * t)
    out.append(tuple(q[-1])); rad.append(radii[-1])
    return out, rad

def curl(pts, radii, n=6, flat=1.0, steps=4):
    p, r = spline(pts, radii, steps * 2)
    return tube(p, r, n, flat)

def ball(c, r, s=(1, 1, 1), sub=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=min(4, sub + 1), radius=1)
    c = Vector(c)
    verts = [V(*(c + Vector((v.co.x * r * s[0], v.co.y * r * s[1], v.co.z * r * s[2])))) for v in bm.verts]
    bm.verts.index_update()
    faces = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return verts, faces

def box(c, s, rz=0, ry=0, rx=0):
    from mathutils import Euler
    m = Euler((rx, ry, rz), 'XYZ').to_matrix()
    c = Vector(c)
    vs = [V(*(c + m @ Vector((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2)))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return vs, fs

def cone(a, b, r, n=6):
    return tube([a, b], [r, 0.0015], n)

def lathe(profile, n=20, flute=0.0, flutes=16, c=(0, 0, 0)):
    """profile: list of (radius, y)"""
    n = min(96, n * 2)
    verts, faces = [], []
    for i, (r, y) in enumerate(profile):
        for k in range(n):
            t = k / n * math.tau
            rr = r * (1 - flute * abs(math.sin(t * flutes / 2)) ** .6) if flute else r
            verts.append(V(c[0] + math.cos(t) * rr, c[1] + y, c[2] + math.sin(t) * rr))
    for i in range(len(profile) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            faces.append((a, a + n, b + n, b))
    faces.append(tuple(range(n)))
    faces.append(tuple(range((len(profile) - 1) * n, len(profile) * n))[::-1])
    return verts, faces

def plate(outline, depth, z):
    """flat polygon (x,y) extruded along z"""
    n = len(outline)
    vs = [V(x, y, z) for x, y in outline] + [V(x, y, z + depth) for x, y in outline]
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    fs += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return vs, fs

# ---------------- assembling ----------------
def mesh_from(name, parts):
    verts, faces, cols = [], [], []
    for (vs, fs), col in parts:
        off = len(verts)
        verts += vs
        faces += [tuple(i + off for i in f) for f in fs]
        cols += [col] * len(vs)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    return me, cols

def evaluate(me, kind, **kw):
    ob = bpy.data.objects.new('tmp', me)
    scene.collection.objects.link(ob)
    m = ob.modifiers.new('m', kind)
    for k, v in kw.items(): setattr(m, k, v)
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    return out

def fix_normals(me):
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()

def sculpt(parts, voxel, tris, deform=None, rough=0.0, relax=0):
    """fuse overlapping parts into one organic skin, deform it, then reduce to low poly facets"""
    me, _ = mesh_from('s', [(p, (1, 1, 1)) for p in parts])
    fix_normals(me)
    me = evaluate(me, 'REMESH', mode='VOXEL', voxel_size=voxel * .7)
    if relax: me = evaluate(me, 'SMOOTH', factor=.5, iterations=relax)     # melt the joins between parts
    tris = int(tris * 2.6)
    me.update()
    normals = [v.normal.copy() for v in me.vertices]
    for v, n in zip(me.vertices, normals):
        p = T(v.co)
        if rough: v.co += n * noise.noise(p * 23) * rough
        if deform:
            q = deform(p)
            v.co += V(*q) - V(*p)
    me.update()
    have = len(me.polygons) * 2
    if have > tris:
        me = evaluate(me, 'DECIMATE', ratio=tris / have)
    me.update()
    return [v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]

def make(name, parts, paint=None, ao=True, reach=.12, dark=.72):
    """parts: list of (geometry, colour). Bakes ambient occlusion and grime into vertex colours."""
    me, cols = mesh_from(name, parts)
    fix_normals(me)
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    dirs = []
    for i in range(32):
        z = 1 - 2 * (i + .5) / 32
        r = math.sqrt(1 - z * z); a = i * 2.39996
        dirs.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))
    final = []
    for v, c in zip(me.vertices, cols):
        p = T(v.co)
        if paint: c = paint(p, c)
        k = 1.0
        if ao:
            hit = tot = 0
            o = v.co + v.normal * .006
            for d in dirs:
                w = d.dot(v.normal)
                if w <= .1: continue
                tot += w
                loc, _, _, dist = tree.ray_cast(o, d, reach)
                if loc is not None: hit += w * (1 - dist / reach)
            if tot: k = 1 - dark * min(1, hit / tot * 1.5)
        g = 1 + noise.noise(p * 17) * .16 + noise.noise(p * 61) * .08
        final.append((c[0] * k * g, c[1] * k * g, c[2] * k * g))
    attr = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            c = final[me.loops[li].vertex_index]
            attr.data[li].color = (max(0, min(1, c[0])), max(0, min(1, c[1])), max(0, min(1, c[2])), 1)
    me.color_attributes.active_color = attr
    me.set_sharp_from_angle(angle=math.radians(48))      # round surfaces, crisp edges
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob

def gauss(p, c, r):
    d = (p - Vector(c)).length
    return math.exp(-(d / r) ** 2)

# palette
SKIN, SKIN_D = hexc(0x8a9c90), hexc(0x3e4c46)
HAIR, HAIR_T = hexc(0x1b2427), hexc(0x3f6a66)
IRON, IRON_H = hexc(0x3a332d), hexc(0x7a6a52)
BONE = hexc(0xd9cfae)
GOLD = hexc(0xc8982e)
BRONZE = hexc(0xa47730)
CLOTH = hexc(0x1c1a24)
BLACK = (0.004, 0.006, 0.005)
STONE = hexc(0x6e625c)
CLAY, INK = hexc(0xc4672f), hexc(0x191210)

# =============================== HADES HEAD ===============================
def face_deform(p):
    q = Vector(p)
    f = max(0, min(1, (p.z - .02) / .1))             # front of the face only
    if f:
        for d in (-1, 1):
            q.z -= .085 * gauss(p, (d * .105, .068, .17), .052) * f      # eye sockets
            q.z -= .042 * gauss(p, (d * .14, -.095, .13), .058) * f      # hollow cheeks
            q.x -= d * .03 * gauss(p, (d * .19, -.13, .08), .07)         # pinched jaw
            q.z += .022 * gauss(p, (d * .19, -.015, .15), .04) * f       # cheekbones
            q.y -= .020 * gauss(p, (d * .045, .13, .19), .045)           # scowl
        q.z -= .06 * math.exp(-((p.x / .09) ** 2) - ((p.y + .19) / .032) ** 2) * f   # open mouth
        q.z -= .014 * math.exp(-((p.x / .012) ** 2) - ((p.y - .17) / .05) ** 2) * f  # frown line
        for h in (.205, .235):
            q.z -= .007 * math.exp(-((p.x / .15) ** 2) - ((p.y - h) / .007) ** 2) * f
    return q

head_parts = [
    ball((0, .06, -.02), .25, (.95, 1.05, .72)),
    ball((0, -.04, .02), .2, (.98, 1.1, .7)),
    tube([(0, -.08, .02), (0, -.2, .05), (0, -.31, .07)], [.16, .12, .06], 12, .75),
    tube([(0, .12, -.05), (0, -.42, -.07)], [.14, .15], 10, .8),                      # neck
    curl([(0, .1, .14), (0, .045, .185), (0, -.02, .235), (0, -.06, .22)], [.03, .032, .042, .02], 8),
    ball((0, -.062, .195), .028),
    curl([(-.2, -.105, .135), (-.09, -.135, .175), (0, -.14, .19), (.09, -.135, .175), (.2, -.105, .135)], [.012, .022, .02, .022, .012], 8),
    curl([(-.13, -.235, .11), (0, -.245, .165), (.13, -.235, .11)], [.015, .028, .015], 8),
]
for d in (-1, 1):
    head_parts += [
        curl([(d * .02, .128, .19), (d * .09, .148, .195), (d * .17, .185, .155), (d * .24, .17, .07)], [.034, .042, .03, .016], 8),  # brow
        ball((d * .05, -.058, .18), .022),                                                     # nostril
        curl([(d * .215, .05, .09), (d * .17, -.012, .165), (d * .095, -.02, .165)], [.028, .026, .014], 8),   # cheekbone
        curl([(d * .24, .03, -.02), (d * .29, .06, -.04), (d * .34, .14, -.07)], [.045, .03, .004], 8, .4),   # pointed ear
    ]

def face_paint(p, c):
    if p.z > .06:
        for d in (-1, 1):
            c = mix(c, BLACK, min(1, 1.6 * gauss(p, (d * .105, .066, .14), .052)))
            c = mix(c, SKIN_D, .8 * gauss(p, (d * .14, -.095, .11), .05))
        c = mix(c, BLACK, min(1, 1.5 * math.exp(-((p.x / .085) ** 4) - ((p.y + .19) / .03) ** 4)))
    c = mix(c, SKIN_D, max(0, min(1, (-p.y - .28) * 6)))
    vein = abs(noise.noise(Vector((p.x * 14, p.y * 9, p.z * 14))))
    if vein < .045 and p.y > -.02: c = mix(c, hexc(0x39b884), .35)
    return c

skin_geo = sculpt(head_parts, .011, 5200, face_deform, .0035)
make('head_skin', [(skin_geo, SKIN)], face_paint, reach=.09)

# teeth
teeth = []
for k in range(9):
    x = -.074 + k * .0185
    z = .172 - (x / .09) ** 2 * .025
    long = k in (2, 6)
    teeth.append((cone((x, -.158, z), (x * 1.02, -.158 - (.062 if long else .028 + random.random() * .01), z + .004), .0095, 5), BONE))
    if k < 8:
        x2 = x + .009
        teeth.append((cone((x2, -.224, z - .004), (x2, -.224 + (.045 if k in (1, 6) else .022), z), .0085, 5), mul(BONE, .85)))
make('head_teeth', teeth, reach=.05, dark=.5)

# hair, brows, moustache and beard as curved tapering locks
def hair_paint(p, c):
    s = noise.noise(Vector((p.x * 70, p.y * 6, p.z * 70)))
    return mix(c, HAIR_T, max(0, s) * .9 + max(0, p.z - .12) * 1.2)

locks = []
def lock(pts, r, n=6, flat=.95):
    pts = [(x + random.uniform(-.008, .008), y + random.uniform(-.008, .008), z) for x, y, z in pts]
    radii = [r] + [r * (1 - (i / (len(pts) - 1)) ** 1.6 * .97) for i in range(1, len(pts))]
    shade = (.55, 1.0, 1.55)[len(locks) % 3]
    locks.append((curl(pts, radii, n, max(flat, .9), 5), mul(HAIR, shade)))

for d in (-1, 1):
    # eyebrows flaring up
    for i in range(5):
        x = .035 + i * .033
        lock([(d * x, .15 + i * .008, .215 - i * .008), (d * (x + .05), .175 + i * .012, .2 - i * .01), (d * (x + .1), .22 + i * .012, .14 - i * .012)], .017)
    # moustache sweeping down and out
    lock([(d * .02, -.11, .22), (d * .1, -.14, .215), (d * .165, -.24, .17), (d * .19, -.37, .17), (d * .235, -.43, .15)], .034, 7)
    lock([(d * .03, -.125, .21), (d * .09, -.17, .2), (d * .12, -.27, .18), (d * .11, -.36, .2)], .022)
    # sideburns and jaw beard
    for i in range(5):
        x, y = .2 - i * .036, -.14 - i * .036
        lock([(d * x, y, .1 + i * .006), (d * (x + .045), y - .13, .14), (d * (x - .005), y - .25, .13), (d * (x + .02), y - .33 - i * .012, .15)], .036, 6)
    # long hair falling behind
    for i in range(6):
        x = .11 + i * .037
        lock([(d * x * .7, .28 - i * .012, .0), (d * (x + .1), .18 - i * .02, .03), (d * (x + .08), -.08 - i * .016, -.0), (d * (x + .17), -.3 - random.random() * .1, .02), (d * (x + .13), -.42 - random.random() * .1, .0)], .048 - i * .002, 7)
    # locks across the temples
    lock([(d * .05, .29, .09), (d * .2, .25, .13), (d * .27, .08, .08), (d * .3, -.1, .1), (d * .26, -.22, .12)], .033, 6)
# chin beard, braided ends with gold rings
for i, x in enumerate((-.1, -.05, 0, .05, .1)):
    length = .17 + (.16 - abs(x)) * .8
    lock([(x * .7, -.265, .14), (x * 1.2, -.36, .19), (x * .9, -.28 - length * .6, .17), (x * 1.5, -.28 - length * .85, .19), (x * 1.2, -.28 - length, .17)], .046, 7)
for k in range(5):
    lock([(-.012 + k * .006, -.238, .172), (random.uniform(-.03, .03), -.3, .2), (random.uniform(-.04, .04), -.4, .2)], .02)
make('head_hair', locks, hair_paint, reach=.07, dark=.6)

# ---- crownless hair: squashed flat where the crown sat. game.js shows it only while you own the Stolen Crown
state_ = random.getstate(); random.seed(31)
def scalp(x, z, lift): return (x, .06 + .2625 * math.sqrt(max(.0, 1 - (x / .2375) ** 2 - ((z + .02) / .18) ** 2)) + lift, z)
top_hair = []
def strand(pts, rad, shade): top_hair.append((curl(pts, rad, 8, 1, 6), mul(HAIR, shade)))
for d in (-1, 1):
    for i in range(8):                                                       # parted in the middle, combed down over the ears
        z = .098 - i * .034; r = .036 + .004 * (i in (1, 2, 3)); j = random.uniform(-.008, .008)
        strand([(d * (-.012 + j), scalp(0, z, .004)[1], z), scalp(d * .055, z, .021 + j), scalp(d * .13, z * .96, .024), (d * .212, .185 - i * .008, z * .9 + .012), (d * .268, .075 - i * .012, z * .7 + .012), (d * (.262 + j), -.05 - i * .02, z * .5 + .01)],
               [.013, r, r * 1.06, r, r * .8, .002], (.6, 1.0, 1.5)[i % 3])
    strand([(d * .012, .275, .085), (d * .035, .262, .135), (d * .085, .222, .172), (d * .12, .15, .186), (d * .135, .1, .184)], [.012, .02, .017, .01, .001], 1.3)      # fallen over his forehead
    for x, y, z, u in ((.03, .31, .03, .075), (.085, .29, .0, .06), (.05, .3, -.06, .07)):                                # bits still sticking up
        strand([(d * x, y, z), (d * (x + .012), y + u * .6, z + .008), (d * (x + .04), y + u, z + .02), (d * (x + .068), y + u * .9, z + .022)], [.017, .013, .008, .001], 1.2)
strand([(.004, .285, .08), (-.012, .285, .135), (-.03, .235, .176), (-.02, .175, .2), (-.036, .135, .212)], [.012, .018, .014, .009, .001], 1.5)
make('head_tophair', top_hair, hair_paint, reach=.07, dark=.6)
random.setstate(state_)

gold = []
for x, y in ((-.075, -.43), (0, -.47), (.075, -.43)):
    gold.append((lathe([(.032, -.02), (.042, -.012), (.042, .012), (.032, .02)], 10, c=(x, y, .175)), GOLD))
make('head_gold', gold, reach=.04, dark=.4)

# crown of jagged black iron
crown = []
def arc(t, y, rx=.262, rz=.205, z0=-.015): return (math.sin(t) * rx, y, z0 + math.cos(t) * rz)
N = 48
for i in range(N):
    a, b = -math.pi + i / N * math.tau, -math.pi + (i + 1) / N * math.tau
    front = math.cos((a + b) / 2)
    dip = -.025 * math.exp(-((a + b) / .5) ** 2)
    mx, my, mz = arc((a + b) / 2, .252 + dip)
    crown.append((box((mx, my, mz), (.04, .075, .022), ry=math.atan2(math.sin((a + b) / 2) / .262, math.cos((a + b) / 2) / .205)), IRON))
for edge in (.212, .292):
    crown.append((curl([arc(-math.pi + i / 24 * math.tau, edge - .025 * math.exp(-((-math.pi + i / 24 * math.tau) / .25) ** 2)) for i in range(25)], [.011] * 25, 6, 1, 2), IRON_H))
for t, h in ((0, .3), (.42, .17), (-.42, .17), (.82, .25), (-.82, .25), (1.22, .12), (-1.22, .12), (1.65, .18), (-1.65, .18), (2.2, .12), (-2.2, .12), (2.8, .14), (-2.8, .14)):
    x, y, z = arc(t, .28)
    crown.append((curl([(x, y, z), (x * 1.08, y + h * .5, z + .01), (x * 1.07, y + h * .8, z), (x * 1.16, y + h, z - .015)], [.032, .022, .012, .001], 4, .55), IRON))
for t in (.21, -.21, .62, -.62):
    x, y, z = arc(t, .292)
    crown.append((cone((x, y, z), (x * 1.04, y + .085, z + .006), .016, 4), IRON_H))
make('head_crown', crown, reach=.06, dark=.55)
gems = [(ball(arc(t, .252 - (.025 if not t else 0), .278, .222), r, (1, 1.35, .7), 1), hexc(0x52ff9c)) for t, r in ((0, .032), (.5, .019), (-.5, .019))]
make('head_gems', gems, ao=False)

# =============================== CHEST ===============================
def cloth_paint(p, c):
    c = mix(c, hexc(0x3a3550), max(0, math.sin(p.x * 34 + noise.noise(p * 5) * 3)) * .45)
    if p.y < 1.12: c = mix(c, (0.01, .03, .02), (1.12 - p.y) * 5)
    return c

def folds(p):
    q = Vector(p)
    if p.y < 1.42:
        w = math.sin(p.x * 34 + noise.noise(p * 5) * 3) * .022 * min(1, (1.42 - p.y) * 4)
        q.z += w
    return q

robe = [
    tube([(0, 1.56, -.03), (0, 1.42, -.01), (0, 1.2, 0), (0, .92, 0)], [.2, .46, .56, .68], 20, .34),
    curl([(-.3, 1.5, .0), (-.55, 1.43, .0), (-.7, 1.2, -.02), (-.74, .95, -.02)], [.14, .17, .13, .11], 10, .7),
    curl([(.3, 1.5, .0), (.55, 1.43, .0), (.7, 1.2, -.02), (.74, .95, -.02)], [.14, .17, .13, .11], 10, .7),
    # draped folds sweeping from his right shoulder
    curl([(.4, 1.52, .13), (.14, 1.34, .2), (-.14, 1.2, .2), (-.4, 1.02, .17)], [.04, .055, .06, .05], 8, .6),
    curl([(.48, 1.44, .12), (.24, 1.22, .19), (-.02, 1.08, .19), (-.2, .93, .18)], [.035, .048, .05, .04], 8, .6),
]
make('chest_robe', [(sculpt(robe, .018, 3400, folds, .004), CLOTH)], cloth_paint, reach=.14)

def dome(c, rx, ry, rz, tilt, cut=-.15, n=24, m=8):
    """open armour plate: the top of an ellipsoid, tipped by tilt; also returns its rim"""
    verts, faces = [], []
    low = math.asin(cut)
    def at(x, y, z): return (c[0] + x * math.cos(tilt) - y * math.sin(tilt), c[1] + x * math.sin(tilt) + y * math.cos(tilt), c[2] + z)
    for j in range(m + 1):
        ph = low + (math.pi / 2 - low) * j / m
        for k in range(n):
            th = k / n * math.tau
            verts.append(V(*at(math.cos(ph) * math.cos(th) * rx, math.sin(ph) * ry, math.cos(ph) * math.sin(th) * rz)))
    for j in range(m):
        for k in range(n):
            a, b = j * n + k, j * n + (k + 1) % n
            faces.append((a, a + n, b + n, b))
    rim = [at(math.cos(k / n * math.tau) * math.cos(low) * rx, cut * ry, math.sin(k / n * math.tau) * math.cos(low) * rz) for k in range(n + 1)]
    return (verts, faces), rim

PLATE, TRIM = hexc(0x55505c), hexc(0xc69a44)
def skull_at(x, y, z, k):
    out = [(ball((x, y, z), .07 * k, (1, .95, .7)), BONE), (ball((x, y - .062 * k, z + .012 * k), .04 * k, (1, .85, .7), 2), BONE)]
    for d in (-1, 1): out.append((ball((x + d * .028 * k, y - .004 * k, z + .048 * k), .021 * k, (1, .95, .4), 2), BLACK))
    out.append((cone((x, y - .02 * k, z + .055 * k), (x, y - .045 * k, z + .052 * k), .011 * k, 3), BLACK))
    for i in range(4): out.append((box((x + (i - 1.5) * .014 * k, y - .088 * k, z + .042 * k), (.01 * k, .024 * k, .012 * k)), mul(BONE, .9)))
    return out

armor = []
for d in (-1, 1):
    # three overlapping lames stepping down the arm
    for i, (rx, ry, x, y, tilt) in enumerate(((.17, .1, .71, 1.27, .75), (.2, .125, .63, 1.36, .55), (.24, .17, .52, 1.45, .32))):
        geo, rim = dome((d * x, y, .02 + i * .022), rx, ry, .2, -d * tilt)
        armor.append((geo, mul(PLATE, .8 + i * .14)))
        armor.append((tube(rim, [.014] * len(rim), 6), TRIM))
    armor += skull_at(d * .52, 1.515, .25, 1.15)
    for x, y, h, lean, z in ((.46, 1.59, .28, .06, .02), (.6, 1.55, .23, .13, .04), (.73, 1.46, .17, .17, .06)):
        armor.append((curl([(d * x, y - .03, z), (d * (x + lean * .25), y + h * .5, z + .02), (d * (x + lean), y + h, z - .01)], [.045, .026, .001], 8), mul(BONE, .85)))
    # collar chain and brooch
    geo, rim = dome((d * .24, 1.43, .2), .075, .075, .03, 0, -.9)
    armor.append((geo, TRIM))
    armor.append((ball((d * .24, 1.43, .232), .032, (1, 1, .5), 2), hexc(0x25c878)))
    armor.append((curl([(d * .24, 1.43, .2), (d * .17, 1.54, .15), (d * .1, 1.6, .02)], [.016] * 3, 8), TRIM))
for i in range(13):
    t = i / 12 - .5
    armor.append((ball((t * .42, 1.42 - (1 - (2 * t) ** 2) * .12, .235), .019, (1, 1, .6), 2), TRIM))
armor += skull_at(0, 1.275, .245, .95)
make('chest_armor', armor, reach=.1, dark=.75)

# high flared collar standing behind his head, silhouetted against the fire
spikes = [(.2, 1.5), (.34, 1.66), (.6, 2.04), (.46, 1.72), (.64, 1.76), (.5, 1.58), (.56, 1.46), (.2, 1.3)]
cape = []
for d in (-1, 1):
    outline = [(d * x, y) for x, y in ([(0, 1.3), (0, 1.56)] + spikes)]
    cape.append((plate(outline, .03, -.14), hexc(0x35101a)))
    edge = [(x, y, -.1) for x, y in outline[1:-1]]
    for a, b in zip(edge, edge[1:]):
        cape.append((tube([a, b], [.014, .014], 6), mul(TRIM, .75)))
    for x, y in ((.6, 2.04), (.64, 1.76), (.34, 1.66)):
        cape.append((curl([(d * .12, 1.45, -.1), (d * x * .6, (y + 1.45) / 2, -.095), (d * x * .97, y - .02, -.1)], [.026, .018, .006], 6), hexc(0x14060a)))
make('chest_cape', cape, reach=.08, dark=.5)
# =============================== PAYMENT HAND ===============================
def hand_paint(p, c):
    vein = abs(noise.noise(Vector((p.x * 19, p.y * 19, p.z * 8))))
    if vein < .04: c = mix(c, hexc(0x3fbf8a), .3)
    return mix(c, SKIN_D, max(0, noise.noise(p * 11)) * .5)

# one finger segment: unit length along +z, unit width, knuckle at the origin
def phalanx(name):
    geo = sculpt([ball((0, 0, 0), .56, (1, .9, .42 / .56 * .7)),
                  tube([(0, 0, 0), (0, -.02, .22), (0, 0, .55), (0, -.02, .85), (0, 0, 1)], [.5, .34, .29, .36, .42], 10, .85)], .045, 260)
    make(name, [(geo, SKIN)], None, reach=.3, dark=.45)
phalanx('phalanx')

palm = [ball((0, 0, -.1), .075, (1, .45, .9)), ball((.07, -.012, -.04), .045, (1, .7, 1.4)), ball((-.07, -.008, -.06), .038, (1, .7, 1.6))]
for x in (-.102, -.035, .035, .1):
    palm.append(curl([(x * .45, .0, -.14), (x * .75, .02, -.02), (x, .004, .1)], [.032, .022, .034], 8))
palm.append(curl([(.05, -.01, -.1), (.12, -.035, -.04)], [.04, .032], 8))
make('palm', [(sculpt(palm, .008, 1100, None, .002), SKIN)], hand_paint, reach=.08)

arm = [curl([(0, 0, .03), (0, 0, -.12), (0, -.01, -.4), (0, -.02, -.8), (0, -.01, -1.25), (0, 0, -1.8)], [.064, .058, .09, .135, .12, .17], 12, .82),
       ball((.045, 0, -.13), .032), ball((-.02, .01, -.9), .1, (1, 1, 2.4))]
for d in (-1, 1):
    arm.append(curl([(d * .03, .045, -.08), (d * .06, .07, -.5), (d * .02, .12, -.95)], [.012, .022, .02], 6))
make('forearm', [(sculpt(arm, .011, 1800, None, .003), SKIN)], hand_paint, reach=.1)

def bracer(c, axis, r, length):
    c, a = Vector(c), Vector(axis).normalized()
    def at(t): return tuple(c + a * t)
    out = [(tube([at(-length / 2), at(length / 2)], [r, r * 1.08], 20, 1, False), IRON)]
    for t, rr in ((-length / 2, r), (length / 2, r * 1.08)):
        side = a.cross(Vector((0, 1, 0))).normalized(); up = side.cross(a)
        ring_ = [tuple(c + a * t + (side * math.cos(k / 20 * math.tau) + up * math.sin(k / 20 * math.tau)) * rr) for k in range(21)]
        out.append((tube(ring_, [.014] * 21, 6), GOLD))
    side = a.cross(Vector((0, 1, 0))).normalized(); up = side.cross(a)
    for k in range(8):
        o = side * math.cos(k / 8 * math.tau) + up * math.sin(k / 8 * math.tau)
        out.append((ball(tuple(c + o * r * 1.06), .017, sub=1), IRON_H))
    return out

make('bracer', bracer((0, -.004, -.33), (0, 0, 1), .11, .24), reach=.06, dark=.6)
# claw: unit length along +z
make('claw', [(curl([(0, 0, 0), (0, .01, .4), (0, -.06, .75), (0, -.22, 1)], [.2, .14, .08, .004], 8, .7), hexc(0x231c18))], ao=False)

# =============================== CHOKING GRIP (camera space) ===============================
grip, claws = [], []
def finger(pts, r0, r1, claw=True):
    P = [Vector(p) for p in pts]; n = len(P) - 1
    for k in range(n):
        ra, rb = r0 + (r1 - r0) * k / n, r0 + (r1 - r0) * (k + 1) / n
        a, b = P[k], P[k + 1]
        grip.append(tube([tuple(a), tuple(a.lerp(b, .5)), tuple(b)], [ra * .92, min(ra, rb) * .72, rb * .92], 10))
        grip.append(ball(tuple(a), ra * 1.02, sub=2))
    grip.append(ball(tuple(P[n]), r1, sub=2))
    if claw:
        d = (P[n] - P[n - 1]).normalized()
        claws.append((curl([tuple(P[n]), tuple(P[n] + d * .05), tuple(P[n] + d * .1 + Vector((0, -.022, 0)))], [r1 * .8, r1 * .5, .001], 7), hexc(0x231c18)))

grip.append(curl([(-1.3, -.34, -1.75), (-.6, -.36, -1), (-.3, -.37, -.66), (-.14, -.37, -.52)], [.14, .098, .05, .055], 14, .85))
grip.append(ball((-.05, -.37, -.45), .085, (1.3, .65, .6)))
for n in range(4):
    y, r = -.085 - n * .06, .025 - n * .0015
    finger([(-.07, -.33 - n * .016, -.45), (-.25 - n * .006, y - .065, -.46), (-.345 + n * .008, y, -.37), (-.27 + n * .012, y + .018, -.25)], r * 1.15, r * .7)
    grip.append(curl([(-.2, -.37, -.58), (-.11, -.335 - n * .022, -.47), (-.07, -.33 - n * .016, -.45)], [.02, .016, .022], 6))
finger([(.03, -.35, -.45), (.21, -.29, -.46), (.325, -.17, -.38), (.265, -.095, -.26)], .036, .022)
make('grip_skin', [(sculpt(grip, .0062, 4200, None, .0016), SKIN)], hand_paint, reach=.07)
make('grip_iron', claws + bracer((-.48, -.362, -.875), (.66, -.01, .75), .093, .17), reach=.05, dark=.5)

# =============================== PILLAR ===============================
STONE_L = hexc(0xa08e80)
def stone_paint(p, c):
    c = mix(c, hexc(0x5a5048), max(0, noise.noise(p * 8)) * .8)
    if p.y < .35: c = mix(c, hexc(0x35432c), max(0, noise.noise(p * 14)) * (.35 - p.y) * 5)
    return c

col = [(box((0, .045, 0), (.66, .09, .66)), STONE), (box((0, .115, 0), (.56, .06, .56)), STONE_L),
       (lathe([(.25, .14), (.27, .17), (.25, .2), (.215, .22), (.23, .245), (.21, .27)], 32), STONE_L),
       (lathe([(.205, .27), (.21, .45), (.2, .72), (.18, .99)], 64, .13, 16), STONE_L),
       (lathe([(.185, .99), (.2, 1.01), (.19, 1.03), (.21, 1.05), (.28, 1.11), (.29, 1.125)], 32), STONE_L),
       (box((0, 1.17, 0), (.6, .1, .6)), STONE_L)]
# meander band round the capital
def meander(face_z, rot):
    out = []
    u = .011
    for i in range(6):
        x0 = -.27 + i * .09
        for ax, ay, w, h in ((0, 0, 1, 5), (0, 4, 7, 1), (6, 1, 1, 4), (2, 1, 5, 1), (2, 2, 1, 1), (0, 0, 3, 1)):
            cx, cy = x0 + (ax + w / 2) * u, 1.142 + (ay + h / 2) * u
            pos = (cx * math.cos(rot) + face_z * math.sin(rot), cy, -cx * math.sin(rot) + face_z * math.cos(rot))
            out.append((box(pos, (w * u, h * u, .008), ry=rot), GOLD))
    return out
for r in (0, math.pi / 2, -math.pi / 2):
    col += meander(.302, r)
make('pillar', col, stone_paint, reach=.14, dark=.7)

# =============================== EMBLEMS ===============================
GODS = [0xffbe1a, 0xa845e0, 0xfff6dd, 0x8fe0a0, 0xd4231c, 0x2a6cff, 0xffe21f, 0x2fe0c8]
g0, g1, g2, g3, g4, g5, g6, g7 = [hexc(x) for x in GODS]

def emblem(i, parts): make('emblem%d' % i, parts, reach=.05, dark=.6)

# Hermes: winged staff with two snakes
e = [(tube([(0, -.17, 0), (0, .17, 0)], [.016, .016], 8), BRONZE), (ball((0, .19, 0), .032, sub=2), g0)]
for d in (-1, 1):
    for k in range(5):
        e.append((curl([(d * .02, .13 - k * .014, -.004 * k), (d * (.09 - k * .006), .175 - k * .03, 0), (d * (.19 - k * .022), .2 - k * .042, 0)], [.018, .022, .003], 6, .4), g0))
    snake = [(d * math.sin(t / 16 * math.pi * 3) * .055, -.13 + t / 16 * .22, d * math.cos(t / 16 * math.pi * 3) * .03) for t in range(17)]
    e.append((tube(snake, [.006 + .008 * min(1, t / 6) for t in range(17)], 7), mul(g0, .7)))
    e.append((ball((d * .035, .1, .01), .02, (1.3, .9, 1), 2), mul(g0, .7)))
emblem(0, e)

# Dionysus: grapes, leaf and vine
e = []
for row, n in enumerate((4, 4, 3, 2, 1)):
    for k in range(n):
        e.append((ball(((k - (n - 1) / 2) * .058 + random.uniform(-.006, .006), .07 - row * .047, random.uniform(-.015, .025) + (.02 if (k + row) % 2 else 0)), .037, sub=2), mul(g1, random.uniform(.75, 1.1))))
e.append((plate([(.0, .1), (-.07, .09), (-.15, .15), (-.1, .16), (-.12, .22), (-.05, .19), (-.02, .24), (.02, .17)], .012, -.01), hexc(0x4f8a30)))
e.append((curl([(0, .08, 0), (.02, .16, 0), (.08, .19, 0), (.14, .16, .01), (.13, .11, .01), (.09, .12, .01)], [.014, .012, .01, .008, .006, .003], 6), hexc(0x6a4a22)))
emblem(1, e)

# Athena: owl
e = [(ball((0, -.03, 0), .1, (1, 1.2, .8), 3), g2), (ball((0, .085, .01), .092, (1.15, .85, .8), 3), g2)]
for d in (-1, 1):
    e.append((ball((d * .045, .095, .078), .042, (1, 1, .4), 2), hexc(0xb89a60)))
    e.append((ball((d * .045, .095, .095), .022, (1, 1, .5), 2), hexc(0xffb020)))
    e.append((ball((d * .045, .095, .108), .009, sub=1), BLACK))
    e.append((curl([(d * .05, .14, .02), (d * .1, .2, .02)], [.028, .001], 5, .5), mul(g2, .75)))
    e.append((curl([(d * .085, .02, .02), (d * .12, -.06, .03), (d * .07, -.16, .0)], [.03, .04, .004], 6, .45), mul(g2, .65)))
    e.append((box((d * .04, -.155, .05), (.035, .03, .07)), GOLD))
e.append((cone((0, .085, .08), (0, .04, .115), .018, 4), GOLD))
for row in range(3):
    for k in range(3 - row % 2):
        e.append((ball(((k - (2 - row % 2) / 2) * .045, -.02 - row * .038, .082 - row * .006), .02, (1, .9, .35), 1), mul(g2, .72)))
e.append((tube([(-.14, -.175, 0), (.14, -.175, 0)], [.016, .016], 8), hexc(0x6a4a22)))
emblem(2, e)

# Artemis: stag antlers cradling a crescent
e = [(ball((0, -.1, 0), .045, (.9, 1.2, .8), 2), BONE)]
for d in (-1, 1):
    e.append((curl([(d * .02, -.07, 0), (d * .09, -.01, 0), (d * .15, .07, 0), (d * .14, .17, .01), (d * .1, .22, .01)], [.022, .018, .015, .011, .002], 7), g3))
    for a, b in (((.085, -.012), (.17, -.005)), ((.14, .055), (.08, .13)), ((.152, .11), (.21, .17))):
        e.append((curl([(d * a[0], a[1], 0), (d * (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .01, .01), (d * b[0], b[1], .01)], [.012, .009, .001], 6), g3))
cres = [(math.sin(t) * .075, .03 - math.cos(t) * .075, .01) for t in [-2.2 + i * 4.4 / 18 for i in range(19)]]
e.append((tube(cres, [.002 + .022 * math.sin(i / 18 * math.pi) for i in range(19)], 8, .5), hexc(0xe8f4ff)))
emblem(3, e)

# Ares: round shield over crossed spears
def disc(r, y0, prof, col):
    vs, fs = lathe(prof, 24)
    out = [V(p.x, y0 + p.y * 0 + 0, 0) for p in []]
    moved = []
    for v in vs:
        t = T(v); moved.append(V(t.x, t.z + y0, t.y))
    return ((moved, [f[::-1] for f in fs]), col)
e = [disc(0, 0, [(.135, -.012), (.14, .012), (.12, .02)], BRONZE), disc(0, 0, [(.118, .012), (.09, .04), (.05, .052)], g4),
     disc(0, 0, [(.04, .045), (.025, .075), (.006, .085)], BRONZE)]
for k in range(10):
    e.append((ball((math.cos(k / 10 * math.tau) * .128, math.sin(k / 10 * math.tau) * .128, .02), .011, sub=1), GOLD))
for d in (-1, 1):
    e.append((tube([(-d * .17, -.18, -.03), (d * .15, .16, -.03)], [.011, .011], 6), hexc(0x6a4a22)))
    e.append((curl([(d * .14, .15, -.03), (d * .175, .187, -.03), (d * .215, .23, -.03)], [.012, .032, .001], 6, .4), IRON_H))
emblem(4, e)

# Poseidon: trident with waves
e = [(tube([(0, -.19, 0), (0, .06, 0)], [.018, .018], 8), g5),
     (curl([(-.11, .2, 0), (-.105, .09, 0), (-.05, .05, 0), (0, .045, 0), (.05, .05, 0), (.105, .09, 0), (.11, .2, 0)], [.014, .016, .019, .022, .019, .016, .014], 8), g5),
     (tube([(0, .05, 0), (0, .2, 0)], [.018, .014], 8), g5)]
for x in (-.11, 0, .11):
    e.append((curl([(x, .18, 0), (x, .215, 0), (x, .275, 0)], [.012, .034, .001], 6, .45), mix(g5, (1, 1, 1), .25)))
for k in range(3):
    y = -.09 - k * .045
    e.append((curl([(-.13, y, .02), (-.065, y + .028, .02), (0, y, .02), (.065, y + .028, .02), (.13, y, .02)], [.002, .012, .012, .012, .002], 6), mul(g5, .65)))
emblem(5, e)

# Zeus: heavy thunderbolt with sparks
bolt = [(.03, .24), (-.1, .0), (-.015, .01), (-.075, -.22), (.11, .055), (.02, .045), (.105, .24)]
e = [(plate(bolt, .05, -.025), g6)]
for x, y in ((-.15, .13), (.15, -.07), (-.13, -.12), (.16, .14)):
    e.append((ball((x, y, 0), .022, (.5, 1.6, .5), 1), mix(g6, (1, 1, 1), .5)))
    e.append((ball((x, y, 0), .022, (1.6, .5, .5), 1), mix(g6, (1, 1, 1), .5)))
emblem(6, e)

# Hades: skull with a black candle
skull = sculpt([ball((0, -.04, 0), .09, (1, .95, .9)), ball((0, -.105, .025), .055, (1, .9, .85))], .007, 700,
               lambda p: p - Vector((0, 0, .05 * gauss(p, (-.038, -.045, .09), .03) + .05 * gauss(p, (.038, -.045, .09), .03) + .025 * gauss(p, (0, -.08, .09), .014))))
def skull_paint(p, c):
    for d in (-1, 1): c = mix(c, BLACK, min(1, 1.7 * gauss(p, (d * .038, -.045, .05), .03)))
    return mix(c, BLACK, min(1, 1.6 * gauss(p, (0, -.082, .068), .014)))
make('emblem7', [(skull, BONE)] + [(box((-.032 + k * .016, -.135, .07), (.011, .026, .012)), BONE) for k in range(5)] +
     [(tube([(0, .03, 0), (0, .15, 0)], [.028, .026], 10), hexc(0x14181a)), (curl([(0, .145, 0), (0, .19, .0), (.012, .245, 0)], [.02, .022, .001], 8), g7),
      (ball((-.03, .045, .02), .016, (1, 1.8, 1), 1), hexc(0x14181a))], skull_paint, reach=.05, dark=.6)

# cursed: cracked dark orb bristling with thorns
e = [(sculpt([ball((0, 0, 0), .095)], .012, 320, None, .012), hexc(0x35501c))]
for k in range(14):
    z = 1 - 2 * (k + .5) / 14; r = math.sqrt(1 - z * z); a = k * 2.39996
    d = Vector((math.cos(a) * r, z, math.sin(a) * r))
    e.append((cone(tuple(d * .07), tuple(d * .18), .024, 5), hexc(0x1a2410)))
    e.append((ball(tuple(d * .1), .014, sub=1), hexc(0x9aff3a)))
emblem(8, e)

# sigil: faceted gem in a ring
e = [(ball((0, 0, 0), .095, (.85, 1.2, .85), 1), hexc(0xe8bc4a))]
e.append((tube([(math.cos(k / 24 * math.tau) * .15, math.sin(k / 24 * math.tau) * .15, 0) for k in range(25)], [.012] * 25, 6), hexc(0xfff0a0)))
for k in range(8):
    a = k / 8 * math.tau
    e.append((cone((math.cos(a) * .155, math.sin(a) * .155, 0), (math.cos(a) * .2, math.sin(a) * .2, 0), .014, 4), GOLD))
emblem(9, e)

# =============================== HERMES RELICS (one model each) ===============================
LEATHER, LEATHER_D = hexc(0x9a5a2a), hexc(0x4e2a12)
HG, HGD, FEATHER = hexc(0xffc22a), hexc(0xb47c10), hexc(0xfff6dc)
def relic(name, parts, reach=.05): make('relic_' + name, parts, reach=reach, dark=.55)

def wing(x, y, z, d, k=1.0, n=4):
    out = []
    for i in range(n):
        out.append((curl([(x, y - i * .016 * k, z), (x + d * (.055 - i * .004) * k, y + (.055 - i * .03) * k, z), (x + d * (.135 - i * .018) * k, y + (.115 - i * .048) * k, z - .004)],
                         [.012 * k, (.022 - i * .001) * k, .002], 8, .4), FEATHER if i % 2 == 0 else mul(FEATHER, .82)))
    return out

# a real Greek sandal: foot-shaped sole, flat leather straps, heel cup, ankle ties, wings at the ankle
def ribbon(path, across, thick=.007, steps=5):
    """flat strap along path; 'across' is the direction and width of the leather"""
    pts, _ = spline(path, [1] * len(path), steps)
    w = Vector(across) / 2
    P = [Vector(p) for p in pts]
    verts, faces = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = d.cross(w).normalized() * (thick / 2)
        verts += [V(*(p + w + n)), V(*(p - w + n)), V(*(p - w - n)), V(*(p + w - n))]
    for i in range(len(P) - 1):
        a, b = i * 4, (i + 1) * 4
        faces += [(a + k, a + (k + 1) % 4, b + (k + 1) % 4, b + k) for k in range(4)]
    last = (len(P) - 1) * 4
    faces += [(0, 3, 2, 1), (last, last + 1, last + 2, last + 3)]
    return verts, faces

def slab_y(outline, y, h):
    """flat polygon in (x, z), h thick"""
    n = len(outline)
    verts = [V(x, y, z) for x, z in outline] + [V(x, y + h, z) for x, z in outline]
    faces = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return verts, faces

def tipped(parts, rx, ry):
    from mathutils import Euler
    m = Euler((rx, ry, 0), 'XYZ').to_matrix()
    return [(([V(*(m @ T(v))) for v in vs], fs), col) for (vs, fs), col in parts]

half = [(-.165, .0), (-.155, .038), (-.12, .058), (-.06, .052), (0, .047), (.06, .064), (.11, .07), (.15, .058), (.178, .034), (.188, .002)]
sole = half + [(x, -z * .82) for x, z in half[::-1][1:-1]]
e = [(slab_y(sole, -.105, .02), LEATHER_D), (slab_y([(x * .96, z * .93) for x, z in sole], -.085, .011), mul(LEATHER, 1.2))]
top = -.076
def over(x, hw, h, wide, col=LEATHER):
    path = [(x, top, hw), (x, top + h * .72, hw * .78), (x, top + h, 0), (x, top + h * .72, -hw * .66), (x, top, -hw * .82)]
    e.append((ribbon(path, (wide, 0, 0)), col))
    e.append((ball((x, top + h + .004, 0), .009, (1, .6, 1), 2), HG))
over(.12, .066, .048, .022)
over(.045, .056, .072, .024)
e.append((ribbon([(.155, top, 0), (.12, top + .05, 0), (.045, top + .076, 0), (-.035, top + .11, .0)], (0, 0, .013)), LEATHER))   # toe thong
# heel cup and the straps that climb from it
heel = [(-.07, top + .032, .056), (-.125, top + .032, .06), (-.162, top + .032, 0), (-.125, top + .032, -.052), (-.07, top + .032, -.046)]
e.append((ribbon(heel, (0, .066, 0), .01), mul(LEATHER, .9)))
for z in (.052, -.043):
    e.append((ribbon([(-.02, top, z), (-.055, top + .07, z * .95), (-.085, top + .115, z * .9)], (.02, 0, 0)), LEATHER))
def band(y, rx, rz, tall, col):
    ring_ = [(-.085 + math.cos(k / 8 * math.tau) * rx, y, math.sin(k / 8 * math.tau) * rz) for k in range(10)]
    e.append((ribbon(ring_, (0, tall, 0), .008, 4), col))
band(top + .122, .056, .05, .03, LEATHER)
band(top + .168, .05, .045, .016, LEATHER)
band(top + .142, .059, .053, .008, HG)
e.append((ball((-.085, top + .123, .06), .017, (1, 1, .5), 2), HG))
e += wing(-.095, top + .125, .066, -1, 1.35, 5) + wing(-.085, top + .125, -.056, -1, 1.1, 4)
relic('sandal', tipped(e, .42, -.4))
# messenger's satchel
body = sculpt([box((0, -.045, 0), (.25, .17, .085)), tube([(-.105, -.115, 0), (.105, -.115, 0)], [.043, .043], 12)], .007, 900, None, .0015)
flap = [(-.135, .048), (.135, .048), (.13, -.03), (.08, -.062), (0, -.075), (-.08, -.062), (-.13, -.03)]
e = [(body, LEATHER), (plate(flap, .022, .038), mul(LEATHER, 1.25))]
for a, b in zip(flap[1:], flap[2:] + flap[:1]):
    e.append((tube([(a[0] * .93, a[1] * .93, .063), (b[0] * .93, b[1] * .93, .063)], [.0045, .0045], 5), hexc(0xf0d090)))
e.append((curl([(-.12, .035, 0), (-.13, .14, 0), (0, .2, 0), (.13, .14, 0), (.12, .035, 0)], [.02, .016, .016, .016, .02], 8, .5), LEATHER_D))
e.append((ball((0, -.04, .068), .026, (1, 1, .5), 2), HG))
for d in (-1, 1): e += wing(d * .018, -.04, .07, d, .62, 3)
e.append((box((.035, .068, .02), (.085, .06, .012), rz=-.25), hexc(0xf4e8c8)))
e.append((ball((.042, .075, .03), .013, (1, 1, .4), 2), hexc(0xc02a1a)))
relic('bag', e)

# caduceus: two snakes facing each other on a winged staff
e = [(tube([(0, -.21, 0), (0, .19, 0)], [.014, .014], 10), HGD), (ball((0, .215, 0), .03, sub=3), HG), (ball((0, -.215, 0), .02, sub=2), HG)]
for d in (-1, 1):
    path = [(d * math.sin(t / 30 * math.pi * 3) * (.062 - .018 * t / 30), -.17 + t / 30 * .27, d * math.cos(t / 30 * math.pi * 3) * .034) for t in range(31)]
    path += [(d * -.0 + d * x, y, .02) for x, y in ((-.022, .115), (-.05, .135), (-.062, .158), (-.048, .172))]
    snake = hexc(0x35a060) if d < 0 else hexc(0x2a8a80)
    e.append((tube(path, [.003 + .013 * min(1, t / 10) for t in range(len(path))], 9), snake))
    hx, hy = path[-1][0], path[-1][1]
    e += [(ball((hx + d * .012, hy, .02), .024, (1.35, .85, .9), 2), snake), (ball((hx + d * .016, hy + .008, .04), .006, sub=1), hexc(0xffe040)),
          (tube([(hx + d * .038, hy - .004, .02), (hx + d * .062, hy - .012, .02)], [.0035, .0035], 5), hexc(0xe03020))]
    e += wing(d * .018, .165, -.012, d, 1.35, 5)
relic('cad', e)

# thief's glove, built like a hand: metacarpals, three jointed segments a finger (two for the thumb),
# knuckles, fingers cleanly separated (no webbing), pinching a stolen tooth
LEA, SEAM = hexc(0x5c3d2a), hexc(0x9a7450)
J = {  # joint positions, knuckle first, fingertip last
    # fingers held together: each sits a few mm clear of its neighbour, so they touch by eye but never fuse
    'index':  [(.0415, .0, .0), (.0415, .047, .008), (.070, .063, .018), (.094, .050, .028)],
    'middle': [(.010, .008, .0), (.010, .057, .002), (.010, .089, .001), (.010, .114, -.002)],
    'ring':   [(-.021, .002, .0), (-.0198, .047, .002), (-.0175, .077, .001), (-.0145, .100, -.002)],
    'pinky':  [(-.050, -.013, .0), (-.0482, .022, .0), (-.0457, .044, -.001), (-.0426, .063, -.003)],
    'thumb':  [(.028, -.082, .006), (.070, -.047, .014), (.092, -.010, .025), (.098, .021, .032)]}
R_ = {'index': (.0128, .0112, .0102, .0088), 'middle': (.0132, .0116, .0105, .009), 'ring': (.0124, .0108, .0098, .0085),
      'pinky': (.0108, .0095, .0086, .0075), 'thumb': (.02, .0148, .013, .0102)}

parts = [curl([(0, -.145, 0), (0, -.124, 0), (-.003, -.1, 0), (0, -.07, -.001), (0, -.035, -.004), (0, -.01, -.005)], [.040, .0385, .0345, .028, .015, .004], 14, .7),
         # outer edge of the palm: straight down from the little finger, then rounding into the wrist
         curl([(-.050, -.013, 0), (-.0495, -.042, 0), (-.0468, -.067, 0), (-.0345, -.087, 0), (-.018, -.1, 0)], [.0125, .0150, .0172, .0168, .015], 12, .85),
         ball((.022, -.062, .004), .025, (1, 1.25, .56)), ball((-.026, -.05, 0), .021, (.9, 1.5, .52))]      # thumb and heel pads
for name, pts in J.items():
    rr = [r * 1.12 for r in R_[name]]
    if name != 'thumb':
        k = pts[0]
        parts.append(curl([(k[0] * .4, -.118, -.004), (k[0] * .55, -.085, -.001), (k[0] * .8, (k[1] - .095) / 2, 0), k], [.008, .0145, .0155, rr[0]], 10, .8))
    for i in range(3):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        parts.append(tube([tuple(a), tuple(a.lerp(b, .5)), tuple(b)], [rr[i] * .97, (rr[i] + rr[i + 1]) * .485, rr[i + 1] * .99], 12))
        parts.append(ball(tuple(a), rr[i] * 1.01, sub=3))                                   # knuckle / joint
    parts.append(ball(pts[3], rr[3], sub=3))
# the web of the thumb: a soft saddle of leather joining thumb and index finger, like a real hand
def mid_(n, i, t): return Vector(J[n][i]).lerp(Vector(J[n][i + 1]), t)
edge = [mid_('index', 0, .36), Vector((.056, -.012, .011)), mid_('thumb', 1, .36)]
web = [mid_('index', 0, -.1), edge[0], edge[1], edge[2], Vector(J['thumb'][1]), Vector((.032, -.078, .006)), Vector((.022, -.03, .002))]
parts.append(plate([(p.x, p.y) for p in web], .015, -.002))
parts.append(curl([(p.x, p.y, .0055) for p in edge], [.0085, .0072, .0085], 10))
# three raised lines of stitching, part of the leather itself
SEAMS = [((x * .55, -.085), (x * 1.06, -.012)) for x in (-.022, .002, .027)]
def seam_dist(p):
    best = 1.0
    for a, b in SEAMS:
        ax, ay, dx, dy = a[0], a[1], b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((p.x - ax) * dx + (p.y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(p.x - ax - dx * t, p.y - ay - dy * t))
    return best
def stitch(p):
    q = Vector(p)
    if p.z > .006: q.z += .0009 * max(0, 1 - seam_dist(p) / .005) ** .5 if seam_dist(p) < .005 else 0
    return q
hand = sculpt(parts, .0016, 7000, stitch, relax=22)
def islands(geo, y):
    """separate pieces of a skin above height y"""
    vs, fs = geo
    up_ = [T(v).y > y for v in vs]
    root = list(range(len(vs)))
    def find(i):
        while root[i] != i: root[i] = root[root[i]]; i = root[i]
        return i
    for f in fs:
        k = [i for i in f if up_[i]]
        for i in k[1:]: root[find(i)] = find(k[0])
    return len({find(i) for i in range(len(vs)) if up_[i]})
for y, want in ((.026, 5), (.035, 4), (.045, 4)):      # the thumb tip is the fifth
    assert islands(hand, y) == want, f'glove fingers are joined: {islands(hand, y)} pieces above {y}'
print('GLOVE fingers separate')

def glove_paint(p, c):
    if p.z > .006: c = mix(c, SEAM, .75 * max(0, 1 - seam_dist(p) / .0036))
    for name, pts in J.items():
        for i in (1, 2):
            a, j, b = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[i + 1])
            d = p - j
            along_ = d.dot((b - a).normalized())
            if d.length < R_[name][i] * 1.35 and abs(along_) < .004: c = mul(c, .66 + .34 * abs(along_) / .004)           # creases at the joints
    return c
e = [(hand, LEA)]
e.append((lathe([(.046, -.19), (.052, -.185), (.037, -.128), (.033, -.122)], 20), mul(LEA, .8)))
for y, r in ((-.186, .052), (-.128, .0375)):
    e.append((tube([(math.cos(k / 24 * math.tau) * r, y, math.sin(k / 24 * math.tau) * r) for k in range(25)], [.0048] * 25, 8), HG))
tx, ty, tz = .104, .034, .037
tooth = sculpt([ball((tx + d * .007, ty + .006, tz), .0125, (1, .9, .9)) for d in (-1, 1)] + [ball((tx, ty, tz), .014, (1.15, .85, .9))], .0022, 500)
e.append((tooth, BONE))
for d in (-1, 1):
    e.append((curl([(tx + d * .008, ty - .006, tz), (tx + d * .014, ty - .022, tz + .002), (tx + d * .008, ty - .034, tz + .003)], [.0068, .0045, .0008], 8), mul(BONE, .92)))
make('relic_thief', [(([v * 1.35 for v in vs], fs), col) for (vs, fs), col in e], lambda p, c: glove_paint(p / 1.35, c) if c == LEA else c, reach=.05, dark=.6)
# quick feet: a pair of winged ankle straps
def feather_wing(x, y, d):
    """a proper little wing: curved leading edge with two layers of rounded feathers"""
    def at(u, v, z=0): return (x + d * u, y + v, z)
    out = []
    for layer, (n, reach_, z, col) in enumerate(((7, 1.0, -.004, FEATHER), (6, .6, .008, mul(FEATHER, .86)))):
        for i in range(n):
            t = i / (n - 1)
            root = at(.012 + .055 * t, .012 + .075 * t ** .8, z)
            tip = at(.012 + .055 * t + (.075 + .055 * t) * reach_, .012 + .075 * t ** .8 + (-.055 + .1 * t) * reach_, z)
            mid = tuple((root[k] + tip[k]) / 2 + (0, .009, 0)[k] for k in range(3))
            out.append((curl([root, mid, tip], [.0085, .0135 * (1 - .25 * layer), .0035], 10, .3, 5), col if i % 2 else mul(col, .93)))
    out.append((curl([at(0, 0, .012), at(.025, .05, .014), at(.065, .095, .012), at(.125, .125, .004)], [.015, .013, .01, .004], 10, .7), HG))
    return out

e = []
for d in (-1, 1):
    cx, cy = d * .062, -.035 - d * .012
    def hoop(y, r, k=32): return [(cx + math.cos(i / k * math.tau) * r, cy + y - math.sin(i / k * math.tau) * r * .32, math.sin(i / k * math.tau) * r * .85) for i in range(k + 1)]
    e.append((ribbon(hoop(0, .045, 12), (0, .042, 0), .009, 5), LEATHER))
    for y in (-.022, .022):
        e.append((tube(hoop(y, .047), [.0045] * 33, 8), HG))
    bx = cx - d * .006
    by = cy - .045 * .32
    bz = .045 * .85 + .006
    buckle = [(-.016, -.017), (.016, -.017), (.016, .017), (-.016, .017), (-.016, -.017)]
    for a, b in zip(buckle, buckle[1:]):
        e.append((tube([(bx + a[0], by + a[1], bz), (bx + b[0], by + b[1], bz)], [.0048, .0048], 8), HG))
    e.append((tube([(bx - .014, by, bz + .002), (bx + .012, by, bz + .002)], [.0032, .0032], 6), HG))
    e.append((ribbon([(bx + d * .004, by - .012, bz - .003), (bx - d * .006, by - .05, bz + .004), (bx - d * .012, by - .072, bz)], (.019, 0, 0), .006), LEATHER))
    e += feather_wing(cx + d * .046, cy + .002, d)
relic('feet', [(([v * .7 for v in vs], fs), col) for (vs, fs), col in e])
# =============================== DIONYSUS RELICS ===============================
VINE, VINE_D = hexc(0x8a5a30), hexc(0x4e2e16)
LEAF, LEAF_D = hexc(0x5cae32), hexc(0x35701c)
GRAPE, GRAPE_L = hexc(0x7e1fb8), hexc(0xc45cf0)
WINE = hexc(0x8a0c34)

def bunch(x, y, z, r, rows=(3, 4, 3, 2, 1)):
    out = []
    for j, n in enumerate(rows):
        for i in range(n):
            col = mix(GRAPE, GRAPE_L, random.random() * .8)
            out.append((ball((x + (i - (n - 1) / 2) * r * 1.6, y - j * r * 1.35, z + (r * .7 if (i + j) % 2 else 0)), r, sub=2), col))
    return out

def leaf(x, y, z, k, ang, col=LEAF):
    shape = [(0, 0), (-.35, .1), (-.75, .05), (-.55, .35), (-.8, .65), (-.35, .62), (0, 1.0), (.35, .62), (.8, .65), (.55, .35), (.75, .05), (.35, .1)]
    c, s = math.cos(ang), math.sin(ang)
    pts = [(x + (u * c - v * s) * k, y + (u * s + v * c) * k) for u, v in shape]
    out = [(plate(pts, .008, z), col)]
    for u, v in ((0, .9), (-.6, .55), (.6, .55)):
        out.append((tube([(x, y, z + .011), (x + (u * c - v * s) * k, y + (u * s + v * c) * k, z + .011)], [.0045, .0012], 5), mul(col, 1.35)))
    return out

# ripe vine: a twisted stock heavy with fruit
e = []
for d, col in ((1, VINE), (-1, VINE_D)):
    path = [(-.02 + d * math.sin(i / 12 * math.pi * 2.4) * .024, -.2 + i / 12 * .34, d * math.cos(i / 12 * math.pi * 2.4) * .024) for i in range(13)]
    e.append((curl(path, [.03 - .017 * i / 12 for i in range(13)], 8, 1, 3), col))
for d, y in ((-1, .11), (1, .14), (1, .01)):
    e.append((curl([(-.02, y - .03, 0), (d * .08, y + .03, .01), (d * .17, y + .01, .01)], [.015, .011, .007], 8), VINE))
    e.append((curl([(d * .17, y + .01, .01), (d * .215, y - .01, .02), (d * .2, y - .055, .02), (d * .17, y - .03, .02), (d * .19, y - .02, .02)], [.006, .005, .004, .003, .0015], 6), LEAF_D))
e += bunch(-.115, .08, .035, .026) + bunch(.11, .115, .03, .024, (3, 3, 2, 1)) + bunch(.075, -.02, .045, .022, (3, 2, 2, 1))
e += leaf(-.1, .12, .015, .1, .5) + leaf(.09, .14, .0, .11, -.55) + leaf(-.03, .14, -.015, .1, .05, LEAF_D) + leaf(.14, .02, .01, .075, -1.7, LEAF_D) + leaf(-.04, -.13, .025, .075, 2.0)
e.append((lathe([(.085, -.225), (.095, -.215), (.06, -.19), (.04, -.18)], 14), hexc(0x6a5040)))
relic('vine', e)

# wine cup: a wide two-handled kylix, brimming over
bowl = [(.001, -.02), (.05, -.015), (.12, .015), (.165, .06), (.18, .1), (.168, .102), (.152, .07), (.11, .045), (.001, .035)]
cup = [(lathe(bowl, 32), CLAY), (lathe([(.168, .097), (.188, .1), (.182, .114), (.166, .108)], 32), INK),
       (lathe([(.152, .05), (.168, .064), (.172, .075), (.158, .066)], 32), INK),
       (lathe([(.03, -.02), (.022, -.06), (.02, -.11), (.045, -.135), (.095, -.15), (.092, -.165), (.001, -.165)], 24), CLAY),
       (lathe([(.094, -.152), (.103, -.158), (.093, -.168)], 24), INK),
       (lathe([(.001, .094), (.08, .1), (.166, .103), (.12, .11), (.001, .118)], 32), hexc(0xd01050))]
for d in (-1, 1):
    cup.append((curl([(d * .165, .07, 0), (d * .235, .085, 0), (d * .25, .125, 0), (d * .2, .135, 0), (d * .172, .1, 0)], [.014, .013, .013, .012, .012], 10), INK))
for a, drop in ((-.55, .11), (.05, .17), (.7, .08)):
    x, z = math.sin(a), math.cos(a)
    cup.append((curl([(x * .15, .1, z * .15), (x * .187, .108, z * .187), (x * .186, .06, z * .186), (x * .17, .11 - drop, z * .17)], [.014, .013, .009, .006], 8), WINE))
    cup.append((ball((x * .17, .1 - drop, z * .17), .013, (1, 1.3, 1), 2), WINE))
e = tipped(cup, .42, 0)
relic('wine', e)

# drunk reels: a jug knocked over, pouring a slot reel out with the wine
jug = [(.001, -.17), (.065, -.165), (.07, -.145), (.05, -.135), (.11, -.075), (.125, -.01), (.105, .055), (.055, .095), (.042, .14), (.05, .165), (.072, .178), (.06, .183), (.036, .16)]
j = [(lathe(jug, 28), CLAY), (lathe([(.117, -.06), (.128, -.05), (.129, -.035), (.12, -.025)], 28), INK), (lathe([(.121, .005), (.119, .02), (.11, .03)], 28), INK),
     (curl([(.04, .15, 0), (.12, .17, 0), (.165, .09, 0), (.11, .02, 0)], [.018, .018, .018, .018], 10), INK)]
ang = .98
def lean(v): return Vector((v.x * math.cos(ang) - v.y * math.sin(ang), v.x * math.sin(ang) + v.y * math.cos(ang), v.z))
e = [(([V(*(lean(T(v)) + Vector((.055, .045, 0)))) for v in vs], fs), col) for (vs, fs), col in j]
e.append((curl([(-.08, .14, 0), (-.155, .12, .02), (-.17, .02, .03), (-.15, -.09, .04)], [.028, .024, .018, .012], 10, .6), WINE))
e.append((ball((-.12, -.17, .03), .07, (1.7, .14, 1), 3), WINE))
def drum(cx, cy, cz, r, half_w, tilt):
    out = []
    c, s = math.cos(tilt), math.sin(tilt)
    def at(u, a, rr):
        x, y, z = u, math.sin(a) * rr, math.cos(a) * rr
        return (cx + x * c - y * s, cy + x * s + y * c, cz + z)
    n = 8
    for k in range(n):
        a0, a1 = k / n * math.tau, (k + 1) / n * math.tau
        quad = [at(-half_w, a0, r), at(half_w, a0, r), at(half_w, a1, r), at(-half_w, a1, r)]
        out.append((([V(*p) for p in quad], [(0, 1, 2, 3)]), BONE if k % 2 else mul(BONE, .85)))
        mid = (a0 + a1) / 2
        out.append((ball(at(0, mid, r * .96), r * .24, sub=2), (GRAPE_L, HG, hexc(0xd8281c), GRAPE_L)[k % 4]))
    for u in (-half_w, half_w):
        out.append((tube([at(u, k / 24 * math.tau, r * 1.02) for k in range(25)], [.0095] * 25, 8), HG))
        out.append((tube([at(u, 0, 0), at(u * 1.3, 0, 0)], [.02, .016], 10), HG))
        for k in range(4):
            out.append((tube([at(u, 0, 0), at(u, k / 4 * math.tau, r)], [.006, .006], 6), HG))
    return out
e += drum(-.085, -.085, .09, .07, .06, -.35)
relic('drunk', e)

# grape crown: a wreath of vine leaves with little clusters
def on_ring(a, r=.155):
    return Vector((math.cos(a) * r, math.sin(a) * r * .66, -math.sin(a) * r * .72))
e = []
for d, col in ((1, VINE), (-1, VINE_D)):
    path = [tuple(on_ring(k / 40 * math.tau, .155 + d * .008 * math.sin(k / 40 * math.tau * 7))) for k in range(41)]
    e.append((tube(path, [.013] * 41, 8), col))
for k in range(18):
    a = k / 18 * math.tau
    p = on_ring(a, .158)
    e += leaf(p.x, p.y, p.z + .012 * (k % 2), .07 if k % 2 else .062, a + (.5 if k % 2 else -2.6), LEAF if k % 2 else LEAF_D)
for a in (-math.pi / 2, -math.pi / 2 - .95, -math.pi / 2 + .95, .15, math.pi - .15):
    p = on_ring(a)
    e += bunch(p.x, p.y + .018, p.z + .03, .019 if a < -1 else .016, (3, 2, 1))
relic('gcrown', e)

# last call: a bronze hand bell with grapes for a clapper
BELL = hexc(0xc08a2c)
e = [(lathe([(.001, .085), (.05, .08), (.082, .055), (.095, .0), (.108, -.055), (.135, -.095), (.152, -.11), (.146, -.122), (.128, -.11), (.095, -.07), (.075, .0), (.001, .03)], 32), BELL)]
for y, r in ((.05, .086), (-.06, .112), (-.11, .152)):
    e.append((tube([(math.cos(k / 32 * math.tau) * r, y, math.sin(k / 32 * math.tau) * r) for k in range(33)], [.0085] * 33, 8), HG))
e.append((lathe([(.035, .08), (.028, .1), (.02, .115), (.03, .15), (.034, .175), (.022, .19), (.03, .2)], 16), VINE_D))
e.append((ball((0, .222, 0), .028, sub=3), HG))
e.append((tube([(0, .02, .02), (0, -.12, .04)], [.008, .008], 8), IRON_H))
e += bunch(0, -.152, .055, .028, (3, 2, 1)) + leaf(.022, -.132, .085, .05, -.9)
for d in (-1, 1):
    for r0 in (.19, .225):
        arc_ = [(d * math.cos(a) * r0, -.04 + math.sin(a) * r0, 0) for a in (-.45, -.22, 0, .22, .45)]
        e.append((tube(arc_, [.001, .006, .007, .006, .001], 6), HG))
relic('last', [(([v * .86 + V(0, .075, 0) for v in vs], fs), col) for (vs, fs), col in tipped(e, -.08, 0)])

# =============================== ATHENA RELICS ===============================
CREAM, BARRED, WOOD = hexc(0xf4ead2), hexc(0x8a6a44), hexc(0x8a5a2e)

# owl feather: one long barred feather standing in a bronze holder
def vane(side):
    pts = [(-.02, -.1)]
    for i in range(1, 12):
        t = i / 11
        x, y = -.02 + .085 * t ** 1.5, -.1 + .33 * t
        w = .085 * math.sin(math.pi * min(1, t * .93 + .07)) ** .7 * (.86 if i % 3 == 0 else 1)
        pts.append((x + side * w, y + .018))
    pts.append((.066, .235))
    pts += [(-.02 + .085 * (i / 11) ** 1.5, -.1 + .33 * i / 11) for i in range(10, 0, -1)]
    return plate(pts, .008, -.004)
def barred(p, c):
    if c == CREAM and math.sin((p.y * 1.0 - abs(p.x) * .55) * 135) > .35: return BARRED
    return c
def fine_vane(side):
    vs, fs = vane(side)
    me, _ = mesh_from('v', [((vs, fs), (1, 1, 1))])
    fix_normals(me)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(3): bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True)
    bm.to_mesh(me); bm.free(); me.update()
    return [v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
e = [(fine_vane(1), CREAM), (fine_vane(-1), CREAM),
     (curl([(-.035, -.19, 0), (-.022, -.1, .008), (.0, .03, .008), (.035, .14, .008), (.066, .235, .004)], [.012, .01, .007, .005, .002], 8), hexc(0xd8c090)),
     (lathe([(.03, -.14), (.038, -.15), (.03, -.2), (.055, -.215), (.075, -.23), (.001, -.235)], 18, c=(-.035, 0, 0)), BRONZE),
     (lathe([(.034, -.162), (.042, -.152), (.034, -.142)], 18, c=(-.035, 0, 0)), HG)]
make('relic_feather', e, barred, reach=.04, dark=.45)

# owl eyes: a bronze owl mask with great golden eyes
mask = sculpt([ball((-.075, .02, 0), .105, (1, 1, .45)), ball((.075, .02, 0), .105, (1, 1, .45)), ball((0, -.055, 0), .075, (1.1, 1, .5))], .006, 1100)
e = [(mask, hexc(0x9a6a28))]
for d in (-1, 1):
    e.append((tube([(d * .075 + math.cos(k / 28 * math.tau) * .074, .02 + math.sin(k / 28 * math.tau) * .074, .044) for k in range(29)], [.014] * 29, 8), HG))
    e.append((ball((d * .075, .02, .036), .064, (1, 1, .45), 4), hexc(0xffc414)))
    e.append((ball((d * .072, .02, .064), .03, (1, 1, .4), 3), (.015, .01, .008)))
    e.append((ball((d * .06, .034, .078), .0085, sub=2), (1, 1, 1)))
    e.append((curl([(d * .012, .075, .055), (d * .075, .125, .055), (d * .15, .135, .035), (d * .2, .2, .01)], [.012, .026, .02, .002], 8, .6), BRONZE))
    for k in range(3):
        e.append((curl([(d * (.15 - k * .012), -.01 - k * .032, .015), (d * (.195 - k * .02), -.04 - k * .036, .02), (d * (.2 - k * .03), -.085 - k * .034, .005)], [.02, .017, .002], 7, .5), mul(BRONZE, .85)))
e.append((curl([(0, .015, .05), (0, -.03, .09), (0, -.075, .075), (0, -.095, .05)], [.02, .028, .014, .002], 8), HGD))
relic('eyes', e)

# aegis: Athena's shield with the Gorgon's face and its snakes
def facing(prof, n=40):
    vs, fs = lathe(prof, n)
    return [V(T(v).x, T(v).z, T(v).y) for v in vs], [f[::-1] for f in fs]
e = [(facing([(.001, -.03), (.16, -.022), (.205, .0), (.2, .022), (.182, .02)]), BRONZE),
     (facing([(.182, .018), (.15, .036), (.1, .05), (.001, .058)]), hexc(0x7a5a2a))]
for r, z, th in ((.194, .022, .012), (.112, .052, .0065)):
    e.append((tube([(math.cos(k / 48 * math.tau) * r, math.sin(k / 48 * math.tau) * r, z) for k in range(49)], [th] * 49, 8), HG))
for k in range(16):
    a = k / 16 * math.tau
    e.append((ball((math.cos(a) * .163, math.sin(a) * .163, .034), .011, sub=2), HG))
SNAKE = hexc(0x3f9a62)
for k in range(9):
    a = math.radians(-35 + k * 250 / 8)
    path = []
    for i in range(9):
        t = i / 8
        r = .055 + .082 * t
        w = a + math.sin(t * math.pi * 2) * .17
        path.append((math.cos(w) * r, math.sin(w) * r, .07 - .016 * t))
    col = SNAKE if k % 2 else mul(SNAKE, 1.35)
    e.append((tube(path, [.012 - .004 * i / 8 for i in range(9)], 7), col))
    e.append((ball(path[-1], .018, (1.15, 1, .9), 2), col))
    e.append((ball((path[-1][0], path[-1][1], path[-1][2] + .013), .0038, sub=1), hexc(0xffd030)))
face = sculpt([ball((0, -.005, .062), .062, (.95, 1.08, .5)), ball((0, -.045, .066), .04, (1.1, .9, .5))], .004, 700)
FACE = hexc(0xd9b266)
e.append((face, FACE))
for d in (-1, 1):
    e.append((ball((d * .025, .012, .092), .0155, (1.2, .75, .5), 2), (.02, .01, .008)))
    e.append((ball((d * .025, .012, .1), .0068, sub=2), hexc(0xff3020)))
    e.append((curl([(d * .006, .026, .097), (d * .027, .04, .098), (d * .05, .036, .086)], [.008, .0085, .004], 7), mul(FACE, .7)))
e.append((curl([(0, .012, .095), (0, -.014, .106)], [.007, .011], 8), FACE))
e.append((ball((0, -.047, .09), .022, (1.35, .75, .4), 2), (.03, .008, .008)))
for x in (-.018, -.006, .006, .018):
    e.append((cone((x, -.035, .1), (x, -.049 if abs(x) > .01 else -.044, .102), .0046, 4), BONE))
e.append((curl([(0, -.052, .098), (0, -.07, .102), (.004, -.088, .092)], [.009, .01, .004], 8, .5), hexc(0xc02838)))
relic('aegis', e)

# loom: an upright weaving frame with a V pattern coming through
e = []
for d in (-1, 1):
    e.append((tube([(d * .15, -.19, 0), (d * .15, .19, 0)], [.018, .018], 10), WOOD))
    e.append((ball((d * .15, .2, 0), .026, sub=2), HG))
    e.append((box((d * .15, -.2, .0), (.06, .025, .13)), mul(WOOD, .75)))
for y in (.165, -.155):
    e.append((tube([(-.175, y, 0), (.175, y, 0)], [.016, .016], 10), mul(WOOD, 1.2)))
for i in range(15):
    x = -.119 + i * .017
    e.append((tube([(x, -.155, .004), (x, .165, .004)], [.0026, .0026], 5), CREAM))
DEEP, V_COL = hexc(0x2c4a78), hexc(0xfff2c8)
for j in range(11):
    for i in range(14):
        x, y = -.1105 + i * .017, -.14 + j * .017
        if j > 8 and (i + j) % 3 == 0: continue
        band = abs((y + .12) - abs(x) * .95) < .019 or abs((y + .065) - abs(x) * .95) < .019
        e.append((box((x, y, .012), (.0178, .0178, .012)), V_COL if band else mul(DEEP, .85 + .3 * ((i + j) % 2))))
e.append((tube([(-.14, .058, .026), (.06, .042, .026)], [.006, .006], 6), WOOD))
e.append((ball((.07, .041, .026), .02, (1.9, .65, .6), 2), hexc(0xc04a2a)))
for x in (-.08, 0, .08):
    e.append((tube([(x, -.155, .01), (x, -.178, .012)], [.0025, .0025], 5), CREAM))
    e.append((lathe([(.006, -.174), (.02, -.19), (.022, -.208), (.012, -.218)], 12, c=(x, 0, .012)), CLAY))
relic('loom', e)

# war plan: a battle map with its markers and a dagger stuck through it
PARCH, INKL = hexc(0xe6cc94), hexc(0x5a3418)
def on_map(x, y, lift=0): return (x, y, lift)
e = [(box((0, 0, -.006), (.36, .25, .012)), PARCH)]
for d in (-1, 1):
    e.append((tube([(d * .19, -.14, .012), (d * .19, .14, .012)], [.028, .028], 14), mul(PARCH, .88)))
    for y in (-.155, .155):
        e.append((tube([(d * .19, y - .012, .012), (d * .19, y + .012, .012)], [.012, .012], 10), VINE_D))
for path in ([(-.15, .07), (-.1, .09), (-.07, .05), (-.02, .075), (.04, .06), (.08, .095), (.15, .08)], [(-.15, -.06), (-.09, -.04), (-.05, -.09), (.02, -.075), (.07, -.1), (.15, -.085)]):
    e.append((curl([on_map(x, y, .002) for x, y in path], [.0042] * len(path), 6), INKL))
for x in (-.11, -.07, -.03, .01):
    e.append((box(on_map(x, -.012, .002), (.022, .007, .004)), hexc(0xc02a20)))
for a in (-1, 1):
    e.append((tube([on_map(.028, -.012, .003), on_map(.004, -.012 + a * .022, .003)], [.0045, .0045], 6), hexc(0xc02a20)))
for x, y, col in ((-.12, .035, 0x2a58c8), (-.085, .02, 0x2a58c8), (.085, .03, 0xc02a20), (.115, -.03, 0xc02a20), (.06, -.045, 0xc02a20)):
    e.append((lathe([(.022, .0), (.02, .008), (.007, .03), (.013, .042), (.001, .052)], 12, c=(0, 0, 0)), hexc(col)))
    vs, fs = e[-1][0]
    e[-1] = (([V(T(v).x + x, T(v).z + y, T(v).y + .002) for v in vs], [f[::-1] for f in fs]), hexc(col))
e += [(curl([(.052, .012, .004), (.078, .05, .06)], [.003, .0125], 4, .35), hexc(0xc8ccd4)),
      (curl([(.062, .064, .058), (.096, .042, .064)], [.009, .009], 8), HG),
      (curl([(.078, .053, .062), (.094, .078, .1)], [.01, .009], 8), VINE_D),
      (ball((.097, .083, .108), .015, sub=2), HG)]
relic('warplan', tipped(e, -.55, .0))
# =============================== ARTEMIS RELICS ===============================
SILVER, SILVER_D = hexc(0xc6d0de), hexc(0x66728a)
MINT, MINT_D = hexc(0x6fe090), hexc(0x2f8a50)
MOON_C, MOON_D = hexc(0xf2f4ea), hexc(0x9aa6b8)

def place(parts, rz=0, off=(0, 0, 0), k=1.0):
    """turn parts around the viewing axis, scale and move them"""
    c, s, o = math.cos(rz) * k, math.sin(rz) * k, Vector(off)
    def go(v):
        p = T(v)
        return V(*(Vector((p.x * c - p.y * s, p.x * s + p.y * c, p.z * k)) + o))
    return [(([go(v) for v in vs], fs), col) for (vs, fs), col in parts]

def spun(geo, a):
    """turn one shape around its own upright axis"""
    vs, fs = geo
    c, s = math.cos(a), math.sin(a)
    out = []
    for v in vs:
        p = T(v)
        out.append(V(p.x * c + p.z * s, p.y, -p.x * s + p.z * c))
    return out, fs

def fletching(y0, y1, w, col, turn=0.0):
    """three feather vanes round a shaft, nock at y1"""
    out = []
    h = y1 - y0
    shape = [(.002, y0), (w * .55, y0 + h * .16), (w * .95, y0 + h * .42), (w, y0 + h * .8), (w * .8, y1), (.002, y1 - h * .1)]
    edge_, _ = spline([(x, y, 0) for x, y in shape], [1] * len(shape), 6)
    shape = [(max(.002, x), y) for x, y, _ in edge_]
    for i in range(3):
        out.append((spun(plate(shape, .0035, -.00175), turn + i / 3 * math.tau), col if i else mul(col, .8)))
    return out

def crescent(r, thick, open_=.9, n=56, turn=0.0, z=0.0, flat=.6):
    """tapering moon horn, open at the top"""
    pts, rad = [], []
    for i in range(n + 1):
        t = i / n
        a = math.pi / 2 + open_ + t * (math.tau - 2 * open_) + turn
        pts.append((math.cos(a) * r, math.sin(a) * r, z))
        rad.append(max(.0012, thick * math.sin(math.pi * t) ** .75))
    return tube(pts, rad, 12, flat)

# silver quiver: engraved silver case, crescent badge, green-feathered arrows
q = [(lathe([(.001, -.2), (.034, -.198), (.05, -.186), (.054, -.165), (.057, -.1), (.063, .06), (.066, .085), (.072, .098), (.07, .108), (.06, .106), (.057, .09), (.05, .06), (.001, .055)], 32), SILVER)]
for y, r in ((-.168, .055), (-.118, .0572), (.048, .0635), (.1, .071)):
    q.append((tube([(math.cos(k / 40 * math.tau) * r, y, math.sin(k / 40 * math.tau) * r) for k in range(41)], [.006] * 41, 8), HG))
for lane in range(6):                                          # engraved laurel climbing the case
    a0 = lane / 6 * math.tau + .52
    for k in range(5):
        y = -.095 + k * .028
        r = .0572 + (y + .1) * .036
        for d in (-1, 1):
            a = a0 + d * .13
            q.append((ball((math.sin(a) * r, y + .008, math.cos(a) * r), .0085, (.62, 1.35, .62), 1), SILVER_D))
q.append((ball((0, -.03, .058), .036, (1, 1, .3), 3), hexc(0x24603c)))
q += place([(crescent(.021, .0085), MOON_C)], .5, (0, -.031, .071))
q.append((tube([(math.cos(k / 32 * math.tau) * .036, -.03 + math.sin(k / 32 * math.tau) * .036, .06) for k in range(33)], [.0045] * 33, 8), HG))
for i, (x, z, lean_, top) in enumerate(((-.03, .012, .2, .195), (.004, .026, .02, .215), (.034, .008, -.17, .2), (-.012, -.024, .09, .228), (.02, -.026, -.08, .222))):
    a = [(tube([(0, -.05, 0), (0, top - .07, 0)], [.0055, .0055], 8), WOOD), (ball((0, top - .068, 0), .0075, sub=2), HG)]
    a += fletching(top - .15, top - .075, .025, MINT if i % 2 == 0 else CREAM, i * .7)
    q += place(a, lean_, (x, .07, z))
q.append((ribbon([(-.05, .094, -.035), (-.078, .07, -.045), (-.088, -.02, -.05), (-.088, -.12, -.045), (-.06, -.205, -.02), (.0, -.232, .02), (.045, -.205, .03), (.05, -.172, .02)], (.004, .003, .017), .006, 10), LEATHER))
for x, y, z in ((-.06, .094, -.032), (.052, -.168, .02)):
    q.append((ball((x, y, z), .011, sub=2), HG))
relic('quiver', place(q, -.2, (.012, 0, 0)))

# moon arrow: silver shaft with a crescent moon for a head, flying diagonally
m = [(tube([(0, -.225, 0), (0, .13, 0)], [.0085, .0085], 12), SILVER)]
wrap = [(math.cos(k * .55) * .0105, -.075 + k * .0024, math.sin(k * .55) * .0105) for k in range(60)]
m.append((tube(wrap, [.0028] * 60, 5), HG))
m += fletching(-.215, -.105, .046, MINT, .3)
m.append((ball((0, -.228, 0), .013, (1, .8, 1), 2), HG))
m.append((lathe([(.009, .07), (.016, .078), (.013, .092), (.019, .104), (.009, .118)], 16), HG))
m.append((crescent(.075, .026, .62), MOON_C)); m[-1] = place([m[-1]], 0, (0, .185, 0))[0]
m.append((curl([(0, .12, 0), (0, .19, 0), (0, .225, 0), (0, .29, 0)], [.011, .016, .015, .0008], 10, .45), SILVER))
for d in (-1, 1):
    m.append((ball((d * .072, .165, .012), .007, sub=2), MINT))
relic('moonarrow', place(m, -.72, (-.02, -.022, 0)))

# hunter's mark: a bronze medallion, a leaping deer over a target, on a leather cord
e = [(facing([(.001, -.018), (.11, -.016), (.128, -.004), (.13, .008), (.116, .014), (.001, .012)], 48), BRONZE)]
for r, col, th in ((.104, hexc(0x9c2416), .0095), (.074, CREAM, .0085), (.044, hexc(0x9c2416), .008)):
    e.append((tube([(math.cos(k / 48 * math.tau) * r, math.sin(k / 48 * math.tau) * r, .0125) for k in range(49)], [th] * 49, 10, 1), col))
e.append((tube([(math.cos(k / 48 * math.tau) * .125, math.sin(k / 48 * math.tau) * .125, .008) for k in range(49)], [.0095] * 49, 10), HG))
deer = sculpt([ball((-.018, .0, .026), .027, (1.25, .85, .55)), ball((.018, .006, .026), .025, (1.15, .9, .55)), ball((.0, .002, .026), .022, (1.4, .8, .55)),
               curl([(.03, .012, .027), (.05, .034, .028), (.058, .052, .028)], [.0175, .0115, .0095], 10, .8),
               curl([(.054, .054, .029), (.07, .053, .029), (.088, .043, .029)], [.0118, .0098, .0052], 10, .8),
               curl([(.034, -.004, .028), (.062, -.012, .03), (.076, -.034, .029)], [.0105, .0066, .0042], 8),
               curl([(.028, -.008, .024), (.052, -.026, .025), (.055, -.05, .025)], [.01, .0062, .004], 8),
               curl([(-.034, .0, .028), (-.056, -.018, .03), (-.09, -.022, .029)], [.0135, .0072, .0042], 8),
               curl([(-.032, -.006, .024), (-.048, -.03, .025), (-.078, -.042, .025)], [.0125, .0068, .004], 8),
               curl([(-.046, .012, .028), (-.06, .024, .028)], [.009, .0025], 8),
               curl([(.054, .06, .026), (.043, .07, .025)], [.006, .0015], 8)], .0024, 1500, relax=3)
e.append((deer, HG))
for d, z in ((0, .031), (-.011, .025)):                                                                       # swept-back antlers
    e.append((curl([(.058 + d, .06, z), (.05 + d, .078, z), (.034 + d, .092, z), (.024 + d, .108, z)], [.0046, .004, .0034, .001], 7), HG))
    e.append((curl([(.05 + d, .078, z), (.055 + d, .093, z), (.052 + d, .105, z)], [.0036, .0028, .0008], 7), HG))
    e.append((curl([(.036 + d, .091, z), (.024 + d, .092, z), (.013 + d, .098, z)], [.0032, .0024, .0008], 7), HG))
e.append((ball((.069, .056, .037), .0026, sub=1), BLACK))
e.append((tube([(math.cos(k / 20 * math.tau) * .016, .146 + math.sin(k / 20 * math.tau) * .016, .0) for k in range(21)], [.0055] * 21, 8), HG))
for d in (-1, 1):
    e.append((curl([(0, .152, .004), (d * .03, .178, .004), (d * .06, .215, 0), (d * .045, .252, -.004), (0, .262, -.006)], [.0065] * 5, 8), LEATHER))
    e.append((ball((d * .036, .184, .004), .0115, (1, .9, 1), 2), MINT))
    x = d * .05
    e.append((curl([(x, -.115, .002), (x * 1.08, -.142, .004), (x * 1.05, -.16, .004)], [.0036] * 3, 6), LEATHER))
    e.append((ball((x * 1.06, -.158, .004), .0095, sub=2), MINT))
    e.append((curl([(x * 1.05, -.165, .004), (x * 1.12, -.19, .006), (x * 1.0, -.226, .004)], [.004, .0135, .001], 10, .28), CREAM))
e.append((curl([(0, -.125, .002), (0, -.15, .004), (0, -.165, .004)], [.0036] * 3, 6), LEATHER))
e.append((plate([(0, -.232), (.015, -.186), (.0055, -.176), (.0045, -.162), (-.0045, -.162), (-.0055, -.176), (-.015, -.186)], .007, 0), SILVER))
relic('mark', place(e, 0, (0, -.012, 0)))

# stag antlers: a trophy skull with a full spread of antlers and the moon caught between them
def stag(p):
    p = Vector(p)
    for d in (-1, 1):
        p.z -= .026 * gauss(p, (d * .034, -.035, .062), .017)          # eye sockets
        p.x -= d * .008 * gauss(p, (d * .036, -.09, .05), .02)        # pinched muzzle
        p.z -= .014 * gauss(p, (d * .009, -.142, .078), .009)          # nostrils
    p.z += .006 * gauss(p, (0, -.085, .075), .02)
    return p
sk = sculpt([ball((0, -.012, .022), .046, (1, .95, .85)), ball((-.024, -.034, .034), .026), ball((.024, -.034, .034), .026),
             curl([(0, -.02, .032), (0, -.075, .046), (0, -.125, .055), (0, -.155, .056)], [.043, .031, .0235, .0165], 14, .8),
             curl([(-.032, -.06, .026), (-.02, -.11, .036), (-.01, -.148, .044)], [.014, .011, .007], 10), curl([(.032, -.06, .026), (.02, -.11, .036), (.01, -.148, .044)], [.014, .011, .007], 10),
             curl([(-.02, .012, .022), (-.034, .034, .02)], [.017, .015], 10), curl([(.02, .012, .022), (.034, .034, .02)], [.017, .015], 10)], .0032, 1700, stag, relax=3)
def stag_paint(p, c):
    if c == BONE:
        k = max(gauss(p, (d * .034, -.035, .046), .0165) for d in (-1, 1))
        k = max(k, max(gauss(p, (d * .009, -.142, .066), .0085) for d in (-1, 1)))
        return mix(c, (.03, .02, .015), min(1, k * 1.5))
    if c == ANTL: return mix(ANTL, CREAM, max(0, min(1, (abs(p.x) - .06) / .14 + (p.y - .1) * 2.4)) * .75)
    return c
ANTL = hexc(0x7e5a34)
board = [(0, -.215), (.05, -.18), (.085, -.12), (.1, -.05), (.094, .02), (.06, .055), (0, .066), (-.06, .055), (-.094, .02), (-.1, -.05), (-.085, -.12), (-.05, -.18)]
rim, _ = spline([(x, y, 0) for x, y in board + board[:1]], [1] * 13, 6)
e = [(plate([(x, y) for x, y, _ in rim[:-1]], .022, -.034), WOOD), (tube([(x, y, -.014) for x, y, _ in rim], [.0075] * len(rim), 8), HG), (sk, BONE)]
for d in (-1, 1):
    beam = [(d * .034, .03, .02), (d * .066, .07, .008), (d * .122, .105, .004), (d * .158, .16, .012), (d * .15, .222, .022), (d * .118, .268, .03)]
    e.append((curl(beam, [.0165, .0145, .013, .0115, .0085, .0015], 12), ANTL))
    e.append((ball((d * .036, .034, .02), .0205, (1, .5, 1), 3), ANTL))                                      # burr
    for root_, mid, tip_, r in (((.05, .054, .013), (.052, .078, .045), (.046, .112, .062), .0105), ((.098, .092, .005), (.09, .128, .012), (.086, .166, .022), .0105),
                                ((.143, .128, .007), (.182, .15, .012), (.203, .19, .022), .0098), ((.158, .175, .014), (.186, .21, .02), (.192, .25, .028), .0085), ((.15, .215, .021), (.128, .226, .024), (.102, .222, .03), .0068)):
        e.append((curl([tuple((d * p[0], p[1], p[2])) for p in (root_, mid, tip_)], [r, r * .8, .0012], 10), ANTL))
e.append((ball((0, .083, .006), .043, (1, 1, .8), 4), MOON_C))
for x, y, r in ((-.014, .095, .012), (.016, .075, .0095), (.004, .107, .007), (-.01, .067, .0065)):
    e.append((ball((x, y, .0345), r, (1, 1, .4), 2), MOON_D))
make('relic_antlers', place(e, 0, (0, -.03, 0), .98), stag_paint, reach=.05, dark=.6)

# full moon: a cratered moon cradled in a silver crescent
random.seed(12)
CRATERS = [(Vector((.42, .5, .76)), .3), (Vector((-.5, .18, .85)), .36), (Vector((.12, -.5, .86)), .27), (Vector((-.2, .72, .66)), .2), (Vector((.72, -.12, .68)), .24), (Vector((-.62, -.42, .66)), .22), (Vector((.1, .12, .99)), .17)]
CRATERS += [(Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))), random.uniform(.09, .2)) for _ in range(34)]
CRATERS = [(c.normalized(), r) for c, r in CRATERS]
MC, MR = Vector((0, .045, 0)), .126
def dent(n):
    """height of the ground in direction n: bowls with a raised lip"""
    h = noise.noise(n * 2.6) * .012
    for c, r in CRATERS:
        d = (n - c).length / r
        if d < 1.5: h += r * (.05 * math.exp(-((d - 1) / .24) ** 2) - .1 * max(0, 1 - d * d) ** 1.5)
    return h
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
bm.verts.index_update()
moon = ([V(*(MC + T(v.co) * MR * (1 + dent(T(v.co).normalized())))) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]); bm.free()
def moon_paint(p, c):
    if c != MOON_C: return c
    n = (p - MC).normalized()
    sea = max(0, min(1, (noise.noise(n * 1.7 + Vector((3, 1, 5))) + .05) * 3.2))
    k = 1 + max(-.5, min(.14, dent(n) * 13))
    return mul(mix(MOON_C, MOON_D, sea * .7), k)
e = [(moon, MOON_C)]
e += place([(crescent(.158, .021, .86, 48, flat=1.15), SILVER)], .32, (0, .045, 0))
for t in (-1.9, -1.2, -.55):                                                                                  # studs on the crescent
    e.append((ball((math.cos(t + .32) * .158, .045 + math.sin(t + .32) * .158, .0225), .0075, sub=2), MINT))
e.append((lathe([(.012, -.128), (.02, -.14), (.013, -.152), (.013, -.17), (.024, -.18), (.05, -.192), (.075, -.202), (.08, -.215), (.001, -.216)], 32), SILVER))
e.append((tube([(math.cos(k / 40 * math.tau) * .078, -.207, math.sin(k / 40 * math.tau) * .078) for k in range(41)], [.0055] * 41, 8), HG))
make('relic_fullmoon', e, moon_paint, reach=.04, dark=.35)

# =============================== ARES RELICS ===============================
CREST, CREST_D, BLOOD = hexc(0xd0201a), hexc(0x7c0c10), hexc(0x9a0a0c)
WARB, STEEL = hexc(0xb8782c), hexc(0x9aa4b2)

def loft(fn, rows, n=64):
    """closed skin from fn(t, a): t runs top to bottom, a goes round from the front"""
    vs = [V(*fn(i / rows, k / n * math.tau)) for i in range(rows + 1) for k in range(n)]
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(rows) for k in range(n)]
    fs += [tuple(range(n))[::-1], tuple(range(rows * n, (rows + 1) * n))]
    return vs, fs

def carve(geo, cutters):
    """cut solid shapes out of a solid shape"""
    me, _ = mesh_from('c', [(geo, (1, 1, 1))]); fix_normals(me)
    for g in cutters:
        cm, _ = mesh_from('k', [(g, (1, 1, 1))]); fix_normals(cm)
        ob = bpy.data.objects.new('k', cm); scene.collection.objects.link(ob)
        me = evaluate(me, 'BOOLEAN', object=ob, operation='DIFFERENCE', solver='EXACT')
        bpy.data.objects.remove(ob)
    return [v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]

# ---- a Corinthian helmet, used for War Helm and hung on the trophy ----
HX, HZ, HT = .1, .124, .135
def helm_at(t, a, inner=0.0):
    f, b, sd = max(0, math.cos(a)), max(0, -math.cos(a)), abs(math.sin(a))
    low = -.13 - .05 * f ** 1.5 - .012 * b + .026 * sd ** 5              # cheeks reach down, sides arch up
    if t < .45:
        q = (.03 + .97 * t / .45) * math.pi / 2
        y, r = (HT - inner) * math.cos(q), math.sin(q)
    else:
        s_ = (t - .45) / .55
        y = s_ * low * (1.25 if inner else 1)
        r = 1 - .05 * math.sin(math.pi * s_) - .03 * f * s_ + .2 * b * s_ ** 3 + .05 * sd * s_ ** 4
    p = Vector((math.sin(a) * (HX - inner) * r, y, math.cos(a) * (HZ - inner) * r + (.012 * f ** 14 * min(1, t * 2) if not inner else 0)))
    return p
def helm_z(x, y):
    """front surface of the helmet above point (x, y)"""
    best = min(((helm_at(t / 60, a / 40 * 1.5) - Vector((abs(x), y, 0))) for t in range(4, 61) for a in range(41)), key=lambda d: d.x * d.x + d.y * d.y)
    return best.z
half = [(.0125, .008), (.034, .027), (.064, .024), (.084, .004), (.062, -.015), (.037, -.022), (.0235, -.042), (.0165, -.08), (.021, -.13)]
def visor():
    """eyes and mouth slit, leaving the nose guard"""
    a, _ = spline([(x, y, 0) for x, y in half], [1] * len(half), 4)
    right = [(x, y) for x, y, _ in a] + [(.026, -.26)]
    return right + [(-x, y) for x, y in right[::-1]] + [(-.012, -.032), (0, -.062), (.012, -.032)]
def helmet(col, trim, crest, crest_d, tail=True, dents=(), k=1.0, rz=0, off=(0, 0, 0), ry=0):
    def dent_(p):
        q = Vector(p)
        for c, r, d in dents: q -= (Vector(p) - Vector((0, p.y * .4, 0))).normalized() * d * gauss(p, c, r)
        return q
    shell = sculpt([loft(helm_at, 44)], .0034, 2600, dent_, relax=2)
    hole = visor()
    shell = carve(shell, [plate(hole, .3, .03), loft(lambda t, a: helm_at(t, a, .013), 40, 48)])
    seen = BVHTree.FromPolygons(*shell).ray_cast(V(.05, .005, .5), V(0, 0, -1))[0]
    assert seen is None or T(seen).z < 0, 'helmet eyes are not open'
    out = [(shell, col), (loft(lambda t, a: helm_at(t * .8, a, .0165) * .985, 24, 32), (.012, .008, .008))]      # nothing but shadow inside
    edge_ = [(x, y) for x, y in hole if y > -.135]
    pts = [(x, y, helm_z(x, y) - .0005) for x, y in edge_]
    cutat = next(i for i in range(1, len(pts)) if pts[i][0] < 0 and pts[i - 1][0] > 0)                       # open between the cheek guards
    loop = pts[cutat:] + pts[:cutat]
    out.append((tube(loop, [.0042] * len(loop), 8), trim))
    brow = [(x, .047 - abs(x) * .16 + .012 * math.cos(x * 30), 0) for x in [i / 16 * .17 - .085 for i in range(17)]]
    out.append((tube([(x, y, helm_z(x, y) + .001) for x, y, _ in brow], [.0055] * 17, 8), trim))
    rimp = [helm_at(1, a / 56 * math.tau) for a in range(3, 54)]
    out.append((tube([tuple(p) for p in rimp], [.0058] * len(rimp), 8), trim))
    def ridge(phi, up_):
        """a point up_ above the middle line, phi from the brow over the top and down the neck"""
        if phi <= math.pi / 2: n_ = Vector((0, math.cos(phi), -math.sin(phi))); p = Vector((0, HT * n_.y, HZ * n_.z))
        else: n_ = Vector((0, 0, -1)); p = Vector((0, -(phi - math.pi / 2) * .12, -HZ))
        return p + n_ * up_
    end = 2.25 if tail else 1.75
    out.append((tube([tuple(ridge(-.62 + i / 30 * (end + .62), .012)) for i in range(31)], [.0125] * 31, 10), trim))
    m = 64
    for i in range(m):
        phi = -.62 + i / (m - 1) * (end + .62)
        long_ = .062 + .022 * math.sin(min(1, (phi + .62) / 1.6) * math.pi / 2) + (.02 if phi > 1.6 else 0)
        for side in (-1, 1):
            a_, b_, c_ = ridge(phi, .014), ridge(phi + .05, .014 + long_ * .6), ridge(phi + .15, .014 + long_ + random.uniform(-.004, .004))
            if phi > 1.6: b_.y -= .012; c_.y -= .045
            out.append((curl([(side * .0055, a_.y, a_.z), (side * .0085, b_.y, b_.z), (side * .006, c_.y, c_.z)], [.0082, .0098, .0022], 5, 1, 2), mix(crest_d, crest, .35 + .65 * ((i * 7 + side) % 5) / 4)))
    return place(tipped(out, 0, ry), rz, off, k)

# war helm: dented bronze with a tall red horsehair crest
random.seed(5)
e = helmet(WARB, HG, CREST, CREST_D, True, (((.075, .07, .07), .03, .007), ((-.085, -.05, .06), .026, .006), ((.04, .11, .06), .02, .005)))
for x0, y0, x1, y1 in ((.03, .1, .062, .068), (.045, .104, .07, .08), (-.07, -.03, -.052, -.075)):                             # sword scars
    e.append((tube([(x0 + (x1 - x0) * i / 6, y0 + (y1 - y0) * i / 6, helm_z(x0 + (x1 - x0) * i / 6, y0 + (y1 - y0) * i / 6) + .0002) for i in range(7)], [.0004, .0018, .0024, .0026, .0024, .0018, .0004], 6), hexc(0x4e2f10)))
relic('warhelm', place(tipped(e, .04, .62), 0, (0, -.01, 0), 1.0))

# bloody grip: a snapped sword, its leather wrap soaked through
def bloody(p, c):
    if c in (LEATHER, STEEL, HG):
        k = noise.noise(p * 19 + Vector((4, 2, 9))) + noise.noise(p * 47) * .4
        soak = {LEATHER: .34, STEEL: .02 + max(0, .1 - p.y) * 1.5, HG: -.12}[c]
        return mix(c, BLOOD, max(0, min(.95, (k + soak) * 4)))
    return c
g = [(ball((0, -.169, 0), .038, (1, .92, .85), 4), HG), (lathe([(.0245, -.144), (.0265, -.138), (.0235, -.131), (.018, -.13)], 24), HG),
     (ball((0, -.169, .032), .013, (1, 1, .6), 3), CREST), (lathe([(.0165, -.14), (.021, -.11), (.023, -.075), (.021, -.04), (.0175, -.015)], 20), LEATHER_D)]
turns = 9
wrap = [(math.cos(i / 16 * math.tau) * .0215, -.133 + i / (16 * turns) * .112, math.sin(i / 16 * math.tau) * .0215) for i in range(16 * turns + 1)]
g.append((tube(wrap, [.0074] * len(wrap), 8), LEATHER))
g.append((sculpt([curl([(-.092, .022, 0), (-.05, .002, 0), (0, -.006, 0), (.05, .002, 0), (.092, .022, 0)], [.0105, .013, .0185, .013, .0105], 14, .85), ball((-.096, .026, 0), .0165), ball((.096, .026, 0), .0165)], .003, 700, relax=3), HG))
g.append((tube([(0, .004, 0), (0, .03, 0), (0, .075, 0), (0, .108, 0)], [.041, .037, .0345, .033], 4, .3), STEEL))
for x0, w, x1, top in ((-.019, .0145, -.0265, .165), (.0, .0165, .004, .137), (.019, .0145, .0275, .212)):                              # jagged break
    g.append((tube([(x0, .098, 0), ((x0 + x1) / 2, .098 + (top - .098) * .45, 0), (x1, top, 0)], [w, w * .72, .0006], 4, .5), STEEL))
for x, y, z, l in ((-.052, -.006, .012, .05), (.026, -.01, .016, .032), (.074, .004, .01, .068), (-.018, -.012, .017, .024)):                  # drips off the guard
    g.append((sculpt([curl([(x, y + .012, z * .7), (x, y - l * .3, z), (x, y - l, z)], [.0085, .0042, .0036], 10), ball((x, y - l, z), .0066, (1, 1.35, 1))], .0016, 160, relax=3), BLOOD))
make('relic_grip', place(g, -.38, (-.008, .0, 0), 1.12), lambda p, c: bloody(p, c), reach=.04, dark=.55)

# spear: a bronze war spear driven into cracked stone, a torn ribbon at its neck
s = [(tube([(0, -.2, 0), (0, .06, 0)], [.0115, .0115], 14), WOOD)]
s.append((lathe([(.0125, .035), (.0165, .042), (.0145, .054), (.0185, .066), (.0135, .082), (.011, .1)], 18), HG))
outline = [(0, .086, .010), (.0, .11, .017), (0, .135, .0385), (0, .16, .043), (0, .2, .034), (0, .24, .0185), (0, .272, .0012)]
bl_, _ = spline([(r, y, 0) for _, y, r in outline], [1] * len(outline), 8)
s.append((tube([(0, y, 0) for _, y, _ in bl_], [max(.0008, r) for r, _, _ in bl_], 4, .5), hexc(0xd08a34)))
s.append((curl([(0, .078, 0), (0, .115, 0), (0, .15, 0)], [.0165, .0185, .009], 12), HG))
for y in (-.06, -.045, -.03, -.015, .0):
    s.append((tube([(math.cos(k / 16 * math.tau) * .0125, y + k / 16 * .012, math.sin(k / 16 * math.tau) * .0125) for k in range(17)], [.0048] * 17, 8), LEATHER_D))
def torn(path, w, tip):
    """a flapping strip of cloth ending in ragged points"""
    p_, _ = spline(path, [1] * len(path), 8)
    vs, fs = ribbon(path, (0, w, 0), .0042, 8)
    out = [(vs, fs)]
    end_, dir_ = Vector(p_[-1]), (Vector(p_[-1]) - Vector(p_[-3])).normalized()
    for j, l in enumerate(tip):
        y0, y1 = -w / 2 + j * w / len(tip), -w / 2 + (j + 1) * w / len(tip)
        out.append(plate([(end_.x - dir_.x * .004, end_.y + y0), (end_.x + dir_.x * l, end_.y + (y0 + y1) / 2 - .004), (end_.x - dir_.x * .004, end_.y + y1)][::1 if dir_.x > 0 else -1], .004, end_.z - .002))
    return out
for geo in torn([(.008, .034, .014), (.05, .046, .03), (.09, .026, .018), (.13, .036, .004), (.165, .018, .014)], .034, (.03, .014, .036)): s.append((geo, CREST))
for geo in torn([(.006, .024, .015), (.036, .004, .034), (.066, -.022, .026), (.1, -.03, .008), (.122, -.052, .012)], .029, (.016, .034, .012)): s.append((geo, CREST_D))
s.append((sculpt([ball((0, .027, 0), .0185, (1, .85, 1)), ball((.009, .024, .014), .012, (1.1, .9, .9))], .0024, 420, relax=3), CREST))
def rocky(p):
    n_ = noise.noise(Vector(p) * 16) * .012
    c_ = max(0, 1 - abs(p.x * .5 + p.z * .2 + .012 * math.sin(p.y * 90)) / .0045) * .009 * (1 if p.z > 0 else 0)                # crack from the spear
    return Vector(p) + Vector((p.x, 0, p.z)).normalized() * (n_ - c_)
s.append((sculpt([ball((0, -.205, 0), .07, (1.15, .55, 1)), ball((-.045, -.212, .02), .04, (1.1, .6, 1)), ball((.05, -.21, -.01), .042, (1, .7, 1))], .0036, 1500, rocky, relax=2), STONE_A := hexc(0x8a7c70)))
relic('spear', place(s, 0, (-.012, .012, 0), .93))

DRUM_TURN = -.34             # game.js lays the streak number on the skin at this same angle
# war drum: hide stretched over a studded barrel, two bone beaters crossed behind it
def drum_paint(p, c):
    if c == CREAM and p.z > .06:
        r = math.hypot(p.x, p.y)
        k = noise.noise(p * 14) * .5 + noise.noise(p * 40) * .25
        c = mix(hexc(0xecd8a8), hexc(0xb08a58), max(0, min(1, .2 + k + max(0, r - .095) * 10)))
    return c
d_ = [(facing([(.001, -.09), (.118, -.09), (.138, -.045), (.143, 0), (.138, .05), (.128, .078)], 48), hexc(0x8c2418)),
      (facing([(.129, .066), (.1375, .07), (.1375, .084), (.13, .0915), (.122, .0935), (.112, .095), (.1, .0958), (.085, .0962), (.07, .0964), (.055, .0966), (.04, .0968), (.025, .0969), (.012, .097), (.001, .097)], 48), CREAM),
      (facing([(.1015, .094), (.1025, .0966), (.111, .0962), (.1125, .0935)], 48), CREST_D)]
for z, r, th, col in ((.066, .137, .0075, HG), (-.078, .1245, .0085, HG), (-.012, .143, .0055, HG)):
    d_.append((tube([(math.cos(k / 56 * math.tau) * r, math.sin(k / 56 * math.tau) * r, z) for k in range(57)], [th] * 57, 8), col))
for k in range(22):
    a = k / 22 * math.tau
    d_.append((ball((math.cos(a) * .1385, math.sin(a) * .1385, .079), .0082, sub=2), HG))
lace = []
for k in range(29):
    a = k / 28 * math.tau
    lace.append((math.cos(a) * (.147 if k % 2 else .134), math.sin(a) * (.147 if k % 2 else .134), .056 if k % 2 else -.066))
rope = []
for a_, b_ in zip(lace, lace[1:]):
    for j in range(6):
        t = j / 6
        x, y, z = (a_[i] + (b_[i] - a_[i]) * t for i in range(3))
        r = .1455 + .003 * math.cos(z * 20); h = math.hypot(x, y)
        rope.append((x / h * r, y / h * r, z))
d_.append((tube(rope, [.0042] * len(rope), 6), CREAM_D := hexc(0xd8c49a)))
for sd in (-1, 1):                                                                                                               # beaters
    a0, a1 = Vector((sd * -.05, -.06, -.12 - sd * .012)), Vector((sd * .15, .2, -.12 - sd * .012))
    way = (a1 - a0).normalized(); across = Vector((-way.y, way.x, 0))
    d_.append((sculpt([tube([tuple(a0), tuple(a0.lerp(a1, .5)), tuple(a1)], [.0145, .0105, .0145], 12), *[ball(tuple(q + across * j * .0135 + way * o), .0185) for q, o in ((a0, -.006), (a1, .006)) for j in (-1, 1)]], .003, 700, relax=4), BONE))
    grip_ = [tuple(a0.lerp(a1, .7 + i / 60 * .13) + across * math.cos(i * .8) * .0135 + Vector((0, 0, math.sin(i * .8) * .0135))) for i in range(61)]
    d_.append((tube(grip_, [.0045] * 61, 6), CREST_D))
for sd in (-1, 1):                                                                                                               # wedge blocks cut to the drum
    arc_ = [(math.sin(a / 40) * .1465 * sd, -math.cos(a / 40) * .1465) for a in range(14, 37, 2)]
    d_.append((plate(arc_ + [(sd * .135, -.19), (sd * .045, -.19)], .11, -.055), WOOD))
d_.append((box((0, -.185, 0), (.3, .02, .15)), mul(WOOD, .8)))
make('relic_drum', tipped(d_, 0, DRUM_TURN), drum_paint, reach=.05, dark=.55)

# trophy rack: a battlefield tropaion, a post hung with a beaten enemy's arms
random.seed(9)
t_ = [(curl([(.004, -.2, 0), (-.003, -.08, 0), (.003, .04, 0), (0, .15, 0)], [.02, .017, .016, .013], 14), WOOD),
      (curl([(-.165, .062, .002), (-.08, .056, .0), (0, .062, 0), (.08, .057, 0), (.165, .064, .002)], [.0125, .014, .0145, .014, .0125], 14), mul(WOOD, 1.15))]
for a in range(12):                                                                                                              # lashing where the bars cross
    d = 1 if a % 2 else -1
    o = (a // 2 - 2.5) * .0052
    t_.append((tube([(-.019 + o, .06 - d * .019 + o * d, .0175), (.019 + o, .06 + d * .019 + o * d, .0175)], [.0032, .0032], 6), CREAM_D))
t_ += helmet(STEEL, hexc(0xd0d8e4), hexc(0x3a62c0), hexc(0x1a2c66), False, (((.06, .08, .08), .034, .007),), .56, 0, (.0, .158, .008), .5)
SH = hexc(0x28489a)
sh = [(facing([(.001, -.012), (.07, -.008), (.083, .0), (.082, .008), (.074, .01), (.05, .02), (.001, .027)], 40), SH),
      (tube([(math.cos(k / 44 * math.tau) * .079, math.sin(k / 44 * math.tau) * .079, .0065) for k in range(45)], [.0075] * 45, 8), STEEL), (ball((0, 0, .026), .0165, (1, 1, .65), 3), STEEL)]
for k in range(8):
    a = k / 8 * math.tau
    sh.append((curl([(math.cos(a) * .02, math.sin(a) * .02, .0265), (math.cos(a) * .042, math.sin(a) * .042, .0235), (math.cos(a) * .062, math.sin(a) * .062, .0165)], [.0058, .0042, .0006], 8, .5), STEEL))
sh.append((tube([(.02, .058, .0215), (.036, .034, .0245), (.06, .012, .0195)], [.0008, .0034, .0008], 6), BLACK))                          # gash
sh += [(tube([(-.03, -.026, .02), (-.062, -.062, .085)], [.0036, .0036], 8), WOOD)]                                                         # a spent arrow
for i in range(3):
    c_, n_ = Vector((-.055, -.054, .071)), Vector((math.cos(i * 2.09), math.sin(i * 2.09), .3)) * .011
    sh.append((tube([tuple(c_), tuple(c_ + n_ + Vector((-.004, -.004, .008))), tuple(c_ + Vector((-.008, -.009, .017)))], [.0012, .0045, .0012], 6, .3), CREST))
t_ += place(sh, .15, (0, -.045, .03))
for sd in (-1, 1):                                                                                                               # captured swords hanging from the bar
    w = [(tube([(0, -.055, 0), (0, -.13, 0), (0, -.19, 0), (0, -.226, 0)], [.0145, .0165, .0125, .0008], 4, .32), STEEL),
         (curl([(-.032, -.046, 0), (0, -.052, 0), (.032, -.046, 0)], [.0062, .0078, .0062], 10), HG), (tube([(0, -.05, 0), (0, -.012, 0)], [.0078, .0078], 10), LEATHER_D), (ball((0, -.006, 0), .0115, sub=3), HG)]
    t_ += place(w, sd * .1, (sd * .137, .036, .012), .96)
    t_.append((tube([(sd * .137 + math.cos(k / 20 * math.tau) * .009, .054 + math.sin(k / 20 * math.tau) * .024, math.cos(k / 20 * math.tau) * .012) for k in range(21)], [.0036] * 21, 6), LEATHER))
t_.append((sculpt([ball((0, -.212, 0), .058, (1.5, .42, 1.1)), ball((-.05, -.214, .012), .032, (1.1, .6, 1)), ball((.055, -.212, .006), .034, (1.1, .62, 1))], .0036, 900, lambda p: Vector(p) + Vector((0, 1, 0)) * noise.noise(Vector(p) * 22) * .008, relax=2), STONE_A))
relic('trophy', place(t_, 0, (0, .006, 0), .96))

# =============================== POSEIDON RELICS ===============================
SEA_D, SEA, SEA_L, FOAM = hexc(0x0c2f78), hexc(0x1f74cc), hexc(0x4cc8e0), hexc(0xf2fbff)
CORAL, CORAL_D, ROCK_S = hexc(0xf0604c), hexc(0xb03440), hexc(0x6c7480)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))

#@shell
# sea shell: a spiral conch with a flared pink mouth, sitting in coral
random.seed(3)
CX, CY = .0, .0
whorl, wrad = [], []
for i in range(6 * 22 + 1):                                             # logarithmic spiral, tip at the top
    th = i / 22 * math.tau
    g_ = math.exp(.0815 * (th - 6 * math.tau))
    whorl.append((math.cos(th + 1.2) * .062 * g_, .2 - .215 * g_, math.sin(th + 1.2) * .062 * g_))
    wrad.append(max(.0025, .078 * g_))
parts_ = [tube(whorl, wrad, 14), ball(whorl[-1], wrad[-1]), ball((.012, -.055, .022), .062, (1.05, 1.6, .85)), curl([(.006, .0, .004), (.006, -.05, .006), (.008, -.1, .008), (.014, -.155, .012), (.024, -.2, .02)], [.012, .062, .052, .029, .013], 16)]
for i in range(3 * 22 + 6, 6 * 22, 4):                                 # knobs on the shoulder of each turn
    c_, r_ = Vector(whorl[i]), wrad[i]
    o_ = Vector((c_.x, 0, c_.z)).normalized()
    parts_.append(cone(tuple(c_ + o_ * r_ * .6 + Vector((0, r_ * .45, 0))), tuple(c_ + o_ * r_ * 1.16 + Vector((0, r_ * .72, 0))), r_ * .46, 10))
MOUTH = Vector((.028, -.055, .074))
lip = [(MOUTH.x + math.cos(a / 28 * math.tau) * .048 * (1.25 if math.cos(a / 28 * math.tau) > 0 else 1), MOUTH.y + math.sin(a / 28 * math.tau) * .098 - .004, MOUTH.z - .012 - .02 * math.cos(a / 28 * math.tau) * (1 if math.cos(a / 28 * math.tau) > 0 else .2)) for a in range(29)]
parts_.append(tube(lip, [.0165] * 29, 12))
conch = sculpt(parts_, .0036, 3200, relax=6)
conch = carve(conch, [ball(tuple(MOUTH + Vector((.004, -.004, .012))), .042, (1, 2.1, 1.4), 4)])
def conch_paint(p, c):
    if c != CREAM: return c
    q = p - MOUTH
    k = math.sqrt((q.x / .056) ** 2 + (q.y / .104) ** 2 + (q.z / .064) ** 2)
    pink = clamp((1.12 - k) * 7) if p.z > .015 else 0
    a = math.atan2(p.z, p.x)
    st = noise.noise(Vector((a * 1.3, p.y * 26, 1))) + .35 * math.sin(p.y * 95 + a)
    base = mix(hexc(0xf8e2bc), hexc(0xc8743c), clamp(st * 1.5 + .15))
    return mix(base, mix(hexc(0xff9c9c), hexc(0xe0486c), clamp(1 - k)), pink)
e = place([(conch, CREAM)], -.42, (.012, .012, .0), .98)
e.append((sculpt([ball((0, -.205, 0), .07, (1.7, .42, 1)), ball((-.075, -.2, .02), .035), ball((.08, -.205, .01), .036)], .0036, 900, lambda p: Vector(p) + Vector((0, noise.noise(Vector(p) * 24) * .008, 0)), relax=2), ROCK_S))
def branch(p, way, r, n):
    """a coral fork that keeps splitting"""
    q = p + way
    out = [curl([tuple(p), tuple(p.lerp(q, .5) + Vector((way.y, -way.x, 0)) * .12), tuple(q)], [r, r * .88, r * .78], 8), ball(tuple(q), r * .92, sub=2)]
    if n:
        for s_ in (-1, 1):
            a_ = s_ * random.uniform(.4, .65)
            w_ = Vector((way.x * math.cos(a_) - way.y * math.sin(a_), way.x * math.sin(a_) + way.y * math.cos(a_), way.z + random.uniform(-.01, .01))) * random.uniform(.68, .82)
            out += branch(q, w_, r * .78, n - 1)
    return out
for x, z, w_, r_, col in ((-.105, .0, (-.022, .062, 0), .0115, CORAL), (.118, -.01, (.016, .058, 0), .011, CORAL), (-.06, .05, (-.012, .03, .006), .008, CORAL_D), (.085, .048, (.008, .028, .006), .008, CORAL_D)):
    e.append((sculpt(branch(Vector((x, -.2, z)), Vector(w_), r_, 3 if r_ > .01 else 1), .0026, 900, relax=2), col))
def shell_paint(p, c):
    if c != CREAM: return c
    k = Vector(((p.x - .012) / .98, (p.y - .012) / .98, p.z / .98))
    co, si = math.cos(.42), math.sin(.42)
    return conch_paint(Vector((k.x * co - k.y * si, k.x * si + k.y * co, k.z)), c)
make('relic_shell', e, shell_paint, reach=.05, dark=.55)

#@tide
# tide: a wave caught as it breaks
random.seed(8)
prof = [(-.2, -.205), (-.205, -.15), (-.175, -.06), (-.125, .03), (-.055, .11), (.03, .162), (.115, .165), (.172, .122), (.187, .066), (.168, .05), (.14, .088), (.09, .1), (.04, .07), (.012, .015), (.014, -.05), (.05, -.105), (.115, -.135), (.19, -.142), (.21, -.17), (.2, -.205)]
pr_, _ = spline([(x, y, 0) for x, y in prof], [1] * len(prof), 5)
def swell(p):
    p = Vector(p)
    up_ = clamp((p.y + .1) / .25)
    p.x += -abs(p.z) * .35 * up_ + math.sin(p.z * 40 + 1) * .006 * up_                       # crest bows forward in the middle
    p.y -= p.z * p.z * 4.5 * up_
    p += Vector((.6, .8, 0)) * noise.noise(Vector(p) * 15) * .006
    return p
wave = sculpt([plate([(x, y) for x, y, _ in pr_], .17, -.085)], .0036, 4200, swell, relax=12)
def wave_paint(p, c):
    if c != SEA: return c
    flow = math.atan2(p.y + .02, p.x - .06)                                                   # streaks follow the curl
    dist = math.hypot(p.x - .06, p.y + .02)
    st = math.sin(dist * 210 + noise.noise(Vector((flow * 2, dist * 9, p.z * 12))) * 5)
    k = clamp((p.y + .2) / .36)
    col = mix(SEA_D, SEA, clamp(k * 1.8)) if k < .55 else mix(SEA, SEA_L, clamp((k - .55) * 2.4))
    col = mix(col, FOAM, .55 * clamp((st - .72) * 5) * clamp(k * 2))
    return mix(col, FOAM, clamp((p.y - .125 + noise.noise(p * 30) * .03) * 26))
e = [(wave, SEA)]
back_, front_ = prof[1:8], [prof[i] for i in (16, 15, 14, 13, 12, 11, 10, 9)]
def along(path_, t):
    q_, _ = spline([(x, y, 0) for x, y in path_], [1] * len(path_), 8)
    k = t * (len(q_) - 1); i = min(int(k), len(q_) - 2)
    return Vector(q_[i]).lerp(Vector(q_[i + 1]), k - i)
for u, t0, t1, w_, col in ((.12, .1, .9, .0042, SEA_L), (.27, .02, .97, .0058, FOAM), (.43, .16, .93, .0042, SEA_L), (.58, .05, .98, .0056, FOAM), (.73, .22, .95, .004, SEA_L), (.87, .1, .97, .005, FOAM)):
    for z in (-.0855, .0855):
        pts_ = []
        for i in range(25):
            t = t0 + (t1 - t0) * i / 24
            q = along(back_, t).lerp(along(front_, t), u)
            pts_.append(tuple(swell(Vector((q.x, q.y, z)))))
        e.append((tube(pts_, [w_ * math.sin(math.pi * (.04 + .92 * i / 24)) ** .7 for i in range(25)], 8, .6), col))
foam = []
for i in range(190):                                                                           # froth rolling along the lip
    z = random.uniform(-.082, .082)
    q = along(back_, random.uniform(.6, .985) if i % 3 else random.uniform(.8, 1))
    q = swell(Vector((q.x, q.y, z)))
    foam.append(ball((q.x, q.y - .001, q.z), random.uniform(.0062, .0118), (1.25, .8, 1.1), 1))
for i in range(11):                                                                            # claws of spray on the tip
    z = -.075 + i * .015
    q = swell(Vector((.18, .07, z)))
    l_ = random.uniform(.022, .04)
    foam += [ball(tuple(q), .0135, sub=2), curl([tuple(q), (q.x + .004, q.y - l_ * .55, q.z), (q.x - .012, q.y - l_, q.z + random.uniform(-.004, .004))], [.0105, .0068, .0012], 8)]
e.append((sculpt(foam, .0028, 3000, relax=3), FOAM))
wash = []
for i in range(150):
    x = random.uniform(.045, .212)
    wash.append(ball((x, -.119 - .16 * max(0, x - .05) - (.02 if x > .19 else 0), random.uniform(-.084, .084)), random.uniform(.007, .0135), (1.2, .75, 1.2), 1))
e.append((sculpt(wash, .0032, 1500, relax=3), FOAM))
make('relic_tide', place(e, 0, (0, .012, 0)), lambda p, c: wave_paint(p - Vector((0, .012, 0)), c), reach=.05, dark=.45)

#@whirl
# whirlpool: a spinning funnel of water dragging a little ship down
random.seed(4)
outer = [(.02, -.215), (.034, -.18), (.04, -.12), (.056, -.055), (.09, .01), (.14, .052), (.182, .074), (.19, .086)]
inner = [(.178, .088), (.142, .074), (.1, .036), (.064, -.022), (.036, -.09), (.012, -.14), (.002, -.15)]
fun_, _ = spline([(r, y, 0) for r, y in outer + inner], [1] * 15, 6)
def twist(p):
    p = Vector(p)
    a, r = math.atan2(p.z, p.x), math.hypot(p.x, p.z)
    k = 1 + .085 * math.sin(3 * a - math.log(max(r, .012)) * 5.5) * clamp(r / .03)
    return Vector((p.x * k, p.y + .0125 * math.sin(3 * a - math.log(max(r, .012)) * 5.5) * clamp((r - .06) * 14), p.z * k))
funnel = sculpt([lathe([(max(.001, r), y) for r, y, _ in fun_], 40)], .0036, 7000, twist, relax=3)
TILT = .52
def on_wall(a, r, lift=.004):
    """a point on the inside of the funnel"""
    q = sorted(inner, key=lambda v: v[0])
    for (r0, y0), (r1, y1) in zip(q, q[1:]):
        if r <= r1: y = y0 + (y1 - y0) * (r - r0) / (r1 - r0); break
    else: y = q[-1][1]
    return Vector((math.cos(a) * r, y + lift, math.sin(a) * r))
def whirl_paint(p, c):
    if c != SEA: return c
    r, a = math.hypot(p.x, p.z), math.atan2(p.z, p.x)
    st = math.sin(3 * a - math.log(max(r, .012)) * 5.5) + .5 * math.sin(7 * a - math.log(max(r, .012)) * 12 + noise.noise(p * 12) * 3)
    col = mix(SEA_D, SEA, clamp(.35 + r * 4))
    band = math.sin(3 * a - math.log(max(r, .012)) * 5.5)
    col = mix(col, SEA_L, clamp(band * .9 + .1))
    return mix(col, FOAM, clamp((band - .62 + noise.noise(p * 34) * .35) * 4.5) * .92)
e = [(funnel, SEA)]
rimf = []
for i in range(230):
    a = random.uniform(0, math.tau); r = random.gauss(.181, .0065)
    if math.sin(3 * a - math.log(.18) * 5.5) + noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 3))) * 1.2 > -.35:
        q = twist(Vector((math.cos(a) * r, .0855, math.sin(a) * r))); rimf.append(ball(tuple(q), random.uniform(.0055, .0105), (1.2, .8, 1.2), 1))
e.append((sculpt(rimf, .003, 2000, relax=3), FOAM))
hull = []
for i in range(11):                                                                           # a tiny trireme
    t = i / 10; w_ = .0165 * math.sin(math.pi * clamp(t * .9 + .06)) ** .6
    hull.append(((t - .5) * .098, .012 * (abs(t - .5) * 2) ** 3, 0, w_))
ship = [(tube([(x, y, z) for x, y, z, _ in hull], [w_ for *_, w_ in hull], 10, 1), WOOD), (curl([(.046, .008, 0), (.062, .024, 0), (.056, .042, 0)], [.0075, .005, .002], 8), HG),
        (curl([(-.047, .01, 0), (-.06, .032, 0), (-.046, .044, 0)], [.0075, .005, .002], 8), HG), (tube([(0, .005, 0), (0, .086, 0)], [.0034, .0026], 8), WOOD), (tube([(-.032, .078, 0), (.032, .078, 0)], [.0026, .0026], 6), WOOD)]
for i in range(6):
    x0, x1 = -.031 + i * .0104, -.031 + (i + 1) * .0104
    ship.append((curl([((x0 + x1) / 2, .077, .002), ((x0 + x1) / 2, .053, .0125), ((x0 + x1) / 2 * .92, .026, .003)], [.0056, .0062, .0056], 8, .5), CREST if i % 2 else CREAM))
def aboard(parts, a, r):
    c_ = on_wall(a, r, .012)
    from mathutils import Euler
    m_ = Euler((-.35, -a + math.pi / 2 + .25, .42), 'XYZ').to_matrix()
    return [(([V(*(m_ @ T(v) + c_)) for v in vs], fs), col) for (vs, fs), col in parts]
e += aboard(ship, -2.05, .112)
def untilt(p):
    q = Vector((p.x, p.y - .012, p.z)); c_, s_ = math.cos(-TILT), math.sin(-TILT)
    return Vector((q.x, q.y * c_ - q.z * s_, q.y * s_ + q.z * c_))
e = tipped(e, TILT, 0)
FX = Vector((0, -.215 * math.cos(TILT), -.215 * math.sin(TILT)))                              # where the funnel touches down
pool = sculpt([ball((x, FX.y - .004, FX.z + .03 + z), r, (1.25, .2, 1.05)) for x, z, r in ((0, 0, .09), (-.06, .012, .066), (.065, .006, .064), (.01, .03, .07))], .0034, 900, lambda p: Vector(p) + Vector((0, .0045 * math.sin(math.hypot(p.x, p.z - FX.z) * 130) + noise.noise(Vector(p) * 26) * .004, 0)), relax=3)
e.append((pool, SEA_M := mix(SEA_D, SEA, .7)))
froth = [ball((math.cos(a) * r, FX.y + .003, FX.z + .012 + math.sin(a) * r), random.uniform(.006, .012), (1.2, .75, 1.2), 1) for a, r in [(random.uniform(0, math.tau), random.gauss(.054, .008)) for _ in range(90)]]
e.append((sculpt(froth, .003, 1100, relax=3), FOAM))
make('relic_whirl', place(e, 0, (0, .012, 0)), lambda p, c: whirl_paint(untilt(p), c), reach=.05, dark=.5)

#@pearl
# pearl: an oyster holding a pearl. The pearl itself is added by game.js so that it can grow
random.seed(6)
def valve(depth, thick, edge):
    """one half of the shell as a thick ribbed bowl, hinge at the back, open side up"""
    def rim_r(a): return .152 * (1 + .05 * math.sin(a) + edge * 1.7 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, depth * 40))))
    def f(t, a, inner_):
        r = rim_r(a) * t * (.94 if inner_ else 1)
        lay = 0 if inner_ else (.0045 * abs(math.sin(t * 13 + noise.noise(Vector((math.cos(a), math.sin(a), t)) * 2) * 2)) + .0028 * math.sin(13 * a) * t)
        return Vector((math.cos(a) * r * 1.06, -depth * (1 - t ** 2.2) + (thick if inner_ else -lay) + .009 * math.sin(5 * a + 1) * t ** 5 * edge * 14, math.sin(a) * r * .92))
    n, m = 96, 22
    def skin(ts):
        vs = [V(*f(t, k / n * math.tau, i_)) for t, i_ in ts for k in range(n)]
        fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(ts) - 1) for k in range(n)]
        return vs, fs + [tuple(range(n))[::-1], tuple(range((len(ts) - 1) * n, len(ts) * n))]
    whole = skin([(max(.02, i / m), False) for i in range(m + 1)] + [(i / m, True) for i in range(m, 0, -1)])
    lining = skin([(i / m * .985 + .003, True) for i in range(0, m)])
    lining = ([v + V(0, .0012, 0) for v in lining[0]], lining[1][:-1])
    return whole, lining
OYS, NACRE = hexc(0x7c7a86), hexc(0xf0dce6)
low, low_in = valve(.075, .014, .035)
top_, top_in = valve(.055, .012, .035)
def oyster_paint(p, c):
    if c == OYS: return mix(hexc(0x4c4a58), hexc(0xb0a694), clamp(.5 + noise.noise(p * 22) * .8 + noise.noise(p * 70) * .3))
    if c == NACRE:
        k = noise.noise(p * 9)
        return mix(mix(hexc(0xf6e8f0), hexc(0xb8d4ec), clamp(k * 1.4 + .3)), hexc(0xf2b4d0), clamp(-k * 1.6))
    return c
from mathutils import Euler
def hinge(geo, rx, off):
    vs, fs = geo; m_ = Euler((rx, 0, 0), 'XYZ').to_matrix()
    return [V(*(m_ @ T(v) + Vector(off))) for v in vs], fs
e = []
LOW_T, LOW_O = .22, (0, -.085, .03)
for geo, col in ((low, OYS), (low_in, NACRE)): e.append((hinge(geo, LOW_T, LOW_O), col))
for geo, col in ((top_, OYS), (top_in, NACRE)): e.append((hinge(geo, 1.42, (0, .038, -.118)), col))
frill = []
for i in range(73):                                                                          # soft frilled flesh round the pearl
    a = i / 72 * math.tau
    r = .092 + .006 * math.sin(a * 11)
    q = Euler((LOW_T, 0, 0), 'XYZ').to_matrix() @ Vector((math.cos(a) * r * 1.06, -.019 + .006 * math.sin(a * 11 + 1), math.sin(a) * r * .9)) + Vector(LOW_O)
    frill.append(tuple(q))
e.append((tube(frill, [.0125] * 73, 10), hexc(0xd88a9c)))
e.append((sculpt([ball((0, -.112, .034), .046, (1.3, .42, 1)), ball((-.03, -.108, .018), .028, (1.2, .6, 1)), ball((.034, -.108, .022), .028, (1.2, .6, 1))], .0034, 700, relax=4), hexc(0xe8a8b0)))
e.append((sculpt([ball((-.028, -.08, -.106), .024), ball((.028, -.08, -.106), .024), ball((0, -.078, -.108), .025)], .0034, 400, relax=3), hexc(0x4c4a58)))
e.append((sculpt([ball((0, -.195, .02), .09, (1.6, .34, 1.1)), ball((-.085, -.19, .03), .045, (1.2, .55, 1)), ball((.09, -.19, .02), .048, (1.2, .55, 1)), ball((0, -.172, .02), .085, (1.15, .42, 1))], .0036, 900, lambda p: Vector(p) + Vector((0, noise.noise(Vector(p) * 26) * .007, 0)), relax=2), hexc(0xc8b48a)))
make('relic_pearl', e, oyster_paint, reach=.05, dark=.5)

#@kraken
# kraken arm: a suckered tentacle that has hold of a slot reel
KR, KR_L, SUCK = hexc(0x14707c), hexc(0x4fc0b4), hexc(0xf4c0a4)
RR, RW = .082, .098
rv_, rf_ = lathe([(.001, -RW), (RR, -RW), (RR, -.05), (RR, 0), (RR, .05), (RR, RW), (.001, RW)], 40)
e = [(([V(T(v).y, T(v).x, T(v).z) for v in rv_], [f[::-1] for f in rf_]), CREAM)]
for x in (-RW, RW):
    e.append((tube([(x, math.cos(k / 48 * math.tau) * RR, math.sin(k / 48 * math.tau) * RR) for k in range(49)], [.011] * 49, 10), HG))
    e.append((tube([(x, 0, 0), (x * 1.3, 0, 0)], [.024, .017], 14), HG))
    for k in range(5): e.append((tube([(x * 1.02, 0, 0), (x * 1.02, math.cos(k / 5 * math.tau) * RR, math.sin(k / 5 * math.tau) * RR)], [.009, .008], 8), HG))
for k in range(8):                                                                           # lines between the symbols
    a = (k + .5) / 8 * math.tau
    e.append((tube([(-RW, math.cos(a) * RR, math.sin(a) * RR), (RW, math.cos(a) * RR, math.sin(a) * RR)], [.0036, .0036], 6), hexc(0x9a7a50)))
def stamp(parts, a, x, k=1.0):
    """lay a flat symbol on the reel at angle a"""
    c_, s_ = math.cos(a), math.sin(a)
    def go(v):
        p = T(v) * k; r = RR + p.z
        b = a - p.y / RR
        return V(p.x + x, math.cos(b) * r, math.sin(b) * r)
    return [(([go(v) for v in vs], fs), col) for (vs, fs), col in parts]
bolt = [(plate([(-.006, .026), (.012, .026), (.003, .006), (.014, .006), (-.01, -.028), (-.002, -.004), (-.014, -.004)], .006, -.001), hexc(0xffd21c))]
grapes_ = [(ball((x, y, .002), .0075, sub=2), hexc(0x9a30d8)) for x, y in ((-.012, .01), (0, .012), (.012, .01), (-.006, -.001), (.006, -.001), (0, -.012))]
fork_ = [(tube([(0, -.026, .002), (0, .024, .002)], [.0034, .0034], 6), SEA), (curl([(-.012, .022, .002), (-.012, .004, .002), (0, -.002, .002), (.012, .004, .002), (.012, .022, .002)], [.0032] * 5, 6), SEA)]
for a, x, g_ in ((math.pi / 2, -.004, bolt), (math.pi / 2 - .785, -.002, grapes_), (math.pi / 2 + .785, .0, fork_), (math.pi / 2 - 1.57, .0, fork_)):
    e += stamp(g_, a, x, 1.12)
path = [(-.158, -.215, .03, .05), (-.16, -.15, .046, .046), (-.142, -.085, .06, .042)]
for i in range(19):                                                                           # once and a bit round the reel
    t = i / 18
    a = 2.3 - 2.3 * 0 + (-1) * t * (math.tau * 1.18)
    r_ = .038 - .013 * t
    path.append((-.092 + .175 * t, math.cos(a) * (RR + r_ * .86), math.sin(a) * (RR + r_ * .86), r_))
lx, ly, lz, _ = path[-1]
path += [(.125, .135, .05, .0215), (.155, .19, .04, .0185), (.19, .222, .035, .0155), (.218, .205, .035, .0125), (.217, .172, .036, .0098), (.193, .163, .037, .0072), (.184, .181, .038, .004)]
pp, rr_ = spline([p[:3] for p in path], [p[3] for p in path], 6)
e.append((tube(pp, rr_, 14), KR))
cum = 0; last = Vector(pp[0]); step_ = 0; sgn = 1
for i in range(2, len(pp) - 4):
    p, r_ = Vector(pp[i]), rr_[i]
    cum += (p - last).length; last = p
    if cum < step_: continue
    step_ = cum + r_ * .92; sgn = -sgn
    way = (Vector(pp[i + 1]) - Vector(pp[i - 1])).normalized()
    coil = 0 < p.x + .15 and p.y < .13 and -.1 < p.x < .09
    face = Vector((0, 0, 1)) if not coil else Vector((-1 if p.x > 0 else -1, 0, 0))              # suckers face us, or run along the coil's near edge
    side_ = way.cross(face)
    if side_.length < .2: continue
    face = side_.cross(way).normalized(); side_.normalize()
    if coil: face = (face * .8 + Vector((0, p.y, p.z)).normalized() * .6).normalized()
    n_ = (face + side_ * sgn * .42).normalized()
    s_ = r_ * .4
    a_, b_ = p + n_ * r_ * .86, p + n_ * (r_ * 1.0 + s_ * .28)
    e.append((tube([tuple(a_), tuple(b_)], [s_, s_ * .92], 10), SUCK))
    e.append((tube([tuple(a_), tuple(b_ + n_ * .0008)], [s_ * .5, s_ * .5], 8), hexc(0xa04c48)))
e.append((sculpt([ball((-.15, -.212, .03), .075, (1.15, .24, 1.05)), ball((-.08, -.212, .02), .06, (1.5, .26, 1)), ball((0, -.216, .0), .07, (1.7, .2, 1)), ball((.09, -.214, .01), .05, (1.4, .24, 1))], .0036, 900, lambda p: Vector(p) + Vector((0, noise.noise(Vector(p) * 28) * .008, 0)), relax=2), SEA))
splash = [ball((-.158 + math.cos(a) * r, -.199, .03 + math.sin(a) * r), random.uniform(.006, .0115), (1.2, .8, 1.2), 1) for a, r in [(random.uniform(0, math.tau), random.gauss(.056, .006)) for _ in range(90)]]
e.append((sculpt(splash, .003, 900, relax=3), FOAM))
for x in (-.062, .07):                                                                      # rocks the reel is dropped on
    e.append((sculpt([ball((x, -.15, -.012), .05, (.8, 1.25, 1)), ball((x * 1.2, -.19, .0), .045, (1.1, .8, 1.1))], .0036, 600, lambda p: Vector(p) + Vector((1, 0, 1)) * noise.noise(Vector(p) * 24) * .008, relax=1), ROCK_S))
def kraken_paint(p, c):
    if c == KR: return mix(mix(KR, hexc(0x0a3c50), clamp(noise.noise(p * 26) * 2)), KR_L, clamp(noise.noise(p * 41 + Vector((5, 1, 2))) * 2.6 - .5))
    if c == SEA: return mix(SEA_D, SEA_L, clamp(.45 + noise.noise(p * 24) * .9))
    return c
make('relic_kraken', place(e, 0, (-.012, .0, 0), .97), kraken_paint, reach=.05, dark=.55)

# =============================== ZEUS RELICS ===============================
ZAP, ZAP_C, ZAP_B = hexc(0xffc814), hexc(0xfff8b8), hexc(0x7cc4ff)
STORM, STORM_D, STORM_L = hexc(0x4a4a68), hexc(0x201e34), hexc(0x9496b4)

def bolt(path, w, depth=.011, bevel=.006):
    """a solid lightning bolt: sharp zigzag, bevelled edges, pale hot core. w is the half width at each corner"""
    q = [Vector(p) for p in path]; mit = []
    for i, p in enumerate(q):
        d1 = (q[max(i, 1)] - q[max(i, 1) - 1]).normalized(); d2 = (q[min(i + 1, len(q) - 1)] - q[min(i, len(q) - 2)]).normalized()
        n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
        mit.append((n1 + n2) / max(.55, 1 + n1.dot(n2)))
    def solid(section):
        vs, k = [], 0
        for i, p in enumerate(q):
            sec = section(max(.0008, w[i])); k = len(sec)
            for side_, z in sec: o_ = p + mit[i] * side_; vs.append(V(o_.x, o_.y, z))
        fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(q) - 1) for j in range(k)]
        return vs, fs + [tuple(range(k))[::-1], tuple(range((len(q) - 1) * k, len(q) * k))]
    def outer(h): t = max(.0004, h - bevel); m = depth * min(1, h / .006 + .25); return [(-h, -m * .3), (-t, -m), (t, -m), (h, -m * .3), (h, m * .3), (t, m), (-t, m), (-h, m * .3)]
    def inner(h): t = max(.0003, h - bevel * 1.5); m = depth * min(1, h / .006 + .25) + .0015; return [(-t, -m), (t, -m), (t, m), (-t, m)]
    return [(solid(outer), ZAP), (solid(inner), ZAP_C)]

def jolt(a, b, r, jag=.016, forks=0, col=ZAP_C, bow=(0, 0, 0)):
    """a thin crooked spark from a to b"""
    a, b = Vector(a), Vector(b); n = max(4, int((b - a).length / .02)); pts = []
    for i in range(n + 1):
        t = i / n
        p = a.lerp(b, t) + Vector(bow) * 4 * t * (1 - t)
        if 0 < i < n: p += Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-.5, .5))) * jag
        pts.append(p)
    out = [(tube([tuple(p) for p in pts], [r * (.5 + .5 * math.sin(math.pi * (.15 + .7 * i / n))) for i in range(n + 1)], 6), col)]
    for _ in range(forks):
        p = random.choice(pts[1:-1]); way = Vector((random.uniform(-1, 1), random.uniform(-.2, 1), random.uniform(-.2, .5))).normalized()
        q = p + way * random.uniform(.02, .035)
        out.append((tube([tuple(p), tuple(p.lerp(q, .5) + Vector((way.y, -way.x, 0)) * .007), tuple(q)], [r * .7, r * .5, .0006], 6), col))
    return out

def cloud(puffs, tris, relax=4): return sculpt([ball(c, r, (1.12, .92, 1), 2) for c, r in puffs], .0042, tris, relax=relax)
def cloud_col(p, y0, y1):
    k = clamp((p.y - y0) / (y1 - y0) + noise.noise(p * 20) * .35)
    return mix(STORM_D, STORM, k * 2) if k < .5 else mix(STORM, STORM_L, k * 2 - 1)
def turned(parts, rx=0, ry=0, rz=0, off=(0, 0, 0)):
    from mathutils import Euler
    m = Euler((rx, ry, rz), 'XYZ').to_matrix(); o = Vector(off)
    return [(([V(*(m @ T(v) + o)) for v in vs], fs), col) for (vs, fs), col in parts]

#@jar
# storm jar: a cracked clay jar that can't hold the storm inside it
random.seed(11)
prof_ = [(.001, -.217), (.056, -.217), (.062, -.206), (.056, -.194), (.078, -.165), (.112, -.11), (.13, -.05), (.126, .0), (.1, .038), (.074, .056), (.068, .07), (.074, .082), (.09, .09), (.092, .1), (.082, .106), (.001, .104)]
pr2, _ = spline([(r, y, 0) for r, y in prof_], [1] * len(prof_), 5)
def jar_r(y):
    for (r0, y0, _), (r1, y1, _) in zip(pr2, pr2[1:]):
        if y0 <= y < y1 and r0 > .04: return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    return .09
body_ = lathe([(max(.001, r), y) for r, y, _ in pr2], 40)
body_ = carve(body_, [ball((.056, .112, .066), .026, (1.1, 1, 1), 1), ball((-.085, .11, .02), .017, sub=1), ball((.034, .118, .08), .017, sub=1)])
def stormjar_paint(p, c):
    if c == STORM: return mix(cloud_col(p, .08, .22), ZAP, .55 * clamp(1 - (p - Vector((.03, .12, .06))).length / .06))
    if c != CLAY: return c
    y, a = p.y, math.atan2(p.x, p.z)
    if y > .058 or y < -.185: return INK
    if .03 < y < .04 or -.09 < y < -.084: return INK
    return INK if y < -.1 and not -.118 < y < -.111 else c
def on_jar(a, y, lift=0.0):
    r, sl = jar_r(y), (jar_r(y + .003) - jar_r(y - .003)) / .006          # lift goes straight out of the clay
    k = lift / math.hypot(1, sl); r += k; y -= sl * k
    return (math.sin(a) * r, y, math.cos(a) * r)
e = [(body_, CLAY)]
zz = [on_jar(k / 32 * math.tau, .02 if k % 2 else -.004, -.0012) for k in range(33)]                 # zigzag drawn round the shoulder
e.append((tube(zz, [.0036] * 33, 6), INK))
cracks = [([(.62, .09), (.5, .062), (.6, .04), (.34, .012), (.5, -.018), (.18, -.052), (.3, -.08), (.05, -.118), (.12, -.15)], 1.0), ([(.34, .012), (.1, .02), (.0, .002), (-.2, .014)], .6), ([(.18, -.052), (-.08, -.05), (-.2, -.075), (-.42, -.068)], .65), ([(.5, -.018), (.74, -.034), (.8, -.06), (1.0, -.07)], .6)]
for line_, k in cracks:                                                                # light leaking through the cracks
    dense = []
    for (a0, y0), (a1, y1) in zip(line_, line_[1:]):
        for s_ in range(6): dense.append((a0 + (a1 - a0) * s_ / 6, y0 + (y1 - y0) * s_ / 6))
    dense.append(line_[-1])
    taper = [k * (1 - .75 * i / (len(dense) - 1)) for i in range(len(dense))]
    e.append((tube([on_jar(a, y, -.0045) for a, y in dense], [.0125 * t for t in taper], 8), INK))
    e.append((tube([on_jar(a, y, .0015) for a, y in dense], [.0074 * t for t in taper], 8), ZAP_C if k == 1 else ZAP))
for d in (-1, 1):
    e.append((curl([(d * .07, .066, 0), (d * .118, .084, 0), (d * .152, .052, 0), (d * .148, .006, 0), (d * .118, -.012, 0)], [.0125, .0135, .013, .013, .016], 12), INK))
puffs = [((0, .118, 0), .062), ((-.052, .15, .008), .046), ((.055, .148, 0), .048), ((-.092, .172, -.004), .035), ((.1, .168, -.008), .034), ((.004, .182, -.006), .055), ((-.04, .2, .012), .036), ((.05, .2, .008), .036),
         ((-.02, .152, .044), .036), ((.032, .158, .04), .033), ((-.07, .138, .034), .027), ((.074, .138, .03), .026), ((-.128, .166, 0), .021), ((.134, .16, -.004), .021)]
e.append((cloud(puffs, 2400), STORM))
e += place(bolt([(.0, .0), (.034, -.03), (.014, -.044), (.05, -.082), (.036, -.094), (.066, -.142)], [.004, .017, .014, .013, .011, .0], .009, .0045), .16, (.074, .16, .062))
e += place(bolt([(.0, .0), (.024, .034), (.008, .042), (.036, .092)], [.004, .013, .011, .0], .008, .004), -.2, (.05, .196, .02))
e += place(bolt([(.0, .0), (-.036, .012), (-.026, .028), (-.082, .05)], [.004, .013, .011, .0], .008, .004), .1, (-.1, .175, .012))
make('relic_jar', e, stormjar_paint, reach=.05, dark=.5)

#@thunder
# thunderclap: two bronze cymbals crashing together on a thundercloud
random.seed(5)
cprof = [(.001, .05), (.016, .048), (.03, .04), (.038, .026), (.044, .018)] + [(.044 + .082 * i / 26, .018 - .02 * (i / 26) ** 1.15 + .0011 * math.sin(i * 1.55)) for i in range(1, 27)]
cprof += [(.1285, -.004), (.126, -.0075)] + [(.044 + .08 * i / 8, .011 - .02 * (i / 8) ** 1.15) for i in range(8, -1, -1)] + [(.034, .018), (.026, .032), (.014, .04), (.001, .042)]
CYM, CYM_L = hexc(0xc88a28), hexc(0xffd878)
def cymbal(side):
    """side -1 is the left one; the dome points outwards"""
    p_ = [(lathe(cprof, 48), CYM), (tube([(math.cos(k / 64 * math.tau) * .1275, -.0045, math.sin(k / 64 * math.tau) * .1275) for k in range(65)], [.0062] * 65, 8), HG)]
    p_ += [(lathe([(.001, .056), (.014, .055), (.018, .049), (.014, .046), (.001, .046)], 14), LEATHER_D)]
    p_ += [(ribbon([(0, .05, -.012), (0, .078, -.03), (0, .098, -.012), (0, .098, .014), (0, .078, .03), (0, .05, .012)], (.02, 0, 0), .0065), LEATHER)]
    return turned(p_, 0, 0, -side * (math.pi / 2 + .27))
e = turned(turned(cymbal(-1), off=(-.052, 0, 0)) + turned(cymbal(1), off=(.052, 0, 0)), .06, .62, 0, (0, .03, 0))
def cym_paint(p, c):
    if c == STORM: return cloud_col(p, -.2, -.07)
    if c == CYM: return mix(c, CYM_L, clamp(.35 + noise.noise(p * 13) * 1.2))
    return c
puffs = [((0, -.165, 0), .058), ((-.075, -.17, .01), .05), ((.075, -.17, .005), .05), ((-.13, -.182, 0), .036), ((.13, -.182, 0), .036), ((-.04, -.155, .055), .042), ((.045, -.16, .055), .042), ((-.095, -.185, .045), .032), ((.1, -.185, .042), .032),
         ((-.06, -.125, -.01), .038), ((.06, -.128, -.01), .038), ((0, -.13, .02), .04), ((0, -.165, -.05), .05), ((-.08, -.175, -.045), .038), ((.08, -.175, -.045), .038)]
puffs = [((c[0], c[1] + (.03 if c[1] > -.18 else .012), c[2]), r) for c, r in puffs]
e.append((sculpt([ball(c, r, (1.12, .92, 1), 2) for c, r in puffs] + [ball((x, -.19, z), .04, (1.25, .8, 1.1), 2) for x in (-.09, -.03, .03, .09) for z in (-.03, .035)], .0042, 2400, lambda p: Vector((p.x, max(p.y, -.216), p.z)), relax=4), STORM))
e += place(bolt([(.0, -.09), (.018, -.02), (-.014, .012), (.024, .078), (-.008, .1), (.03, .19)], [.006, .017, .0165, .0155, .014, .0], .0085, .005), 0, (-.012, .066, .012))
for a, l_, w_ in ((1.02, .1, .0105), (2.2, .1, .0105), (.42, .07, .008), (2.75, .072, .008)):                    # sparks thrown out by the clash
    e += place(bolt([(.0, .0), (l_ * .36, .013), (l_ * .4, -.007), (l_, .004)], [.003, w_, w_ * .9, .0], .006, .003), a, (0, .08, .03))
for y0, y1 in ((.02, .06), (.07, .12), (-.02, .0)):
    e += jolt((-.055, y0, .02), (.055, y1, .02), .0036, .012, 1, ZAP_B)
make('relic_thunder', e, cym_paint, reach=.05, dark=.5)

#@chain
# chain lightning: a heavy chain snapped in two, the current still jumping the gap
random.seed(21)
CH, CH_L, HOT = hexc(0x59606c), hexc(0xa8b4c4), hexc(0xff8a20)
def link(a, b, roll, r=.0118, w=.0265, gap=None):
    """one oval link holding on at a and b; gap opens it at the b end"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); L_ = (b - a).length / 2 + r; c = (a + b) / 2
    s1 = d.cross(Vector((0, 0, 1))).normalized(); s2 = d.cross(s1); side = s1 * math.cos(roll) + s2 * math.sin(roll)
    lo, hi = (0, math.tau) if gap is None else (gap, math.tau - gap * .55)
    pts = []
    for k in range(45):
        t = lo + (hi - lo) * k / 44
        pts.append(c + d * (math.cos(t) * w * .95 + (L_ - w * .95) * clamp(math.cos(t) * 3, -1, 1)) + side * math.sin(t) * w)
    pts = [tuple(p) for p in pts]
    out = [(tube(pts, [r] * 45, 10), CH)]
    if gap is not None: out += [(ball(pts[0], r * 1.04, sub=2), HOT), (ball(pts[-1], r * 1.04, sub=2), HOT)]
    return out
e = [(sculpt([box((0, -.196, 0), (.4, .03, .12)), ball((-.13, -.19, .01), .055, (1.2, .45, 1.1)), ball((.13, -.19, .0), .055, (1.2, .45, 1.1)), ball((.02, -.192, .02), .06, (1.4, .36, 1.05)), ball((-.05, -.19, -.02), .05, (1.3, .4, 1))], .0042, 1300,
             lambda p: Vector((p.x, max(-.216, p.y + noise.noise(Vector(p) * 21) * .012), p.z)), relax=2), STONE_L if 'STONE_L' in globals() else hexc(0x8c8278))]
for d in (-1, 1):                                                                      # bronze posts
    e.append((lathe([(.041, -.2), (.041, -.172), (.034, -.164), (.027, -.15), (.0235, .1), (.03, .112), (.036, .12), (.036, .134), (.028, .142), (.012, .15), (.001, .151)], 28, c=(d * .155, 0, -.012)), BRONZE))
    for y, r in ((-.168, .038), (-.12, .0275), (.06, .0265)): e.append((tube([(d * .158 + math.cos(k / 32 * math.tau) * r, y, -.012 + math.sin(k / 32 * math.tau) * r) for k in range(33)], [.0062] * 33, 8), HG))
    e.append((ball((d * .158, .164, -.012), .0215, sub=3), HG))
    e.append((tube([(d * .158, .092, .0), (d * .158, .092, .024)], [.0125, .0125], 12), HGD))
    e.append((tube([(d * .158 + math.sin(k / 24 * math.tau) * .021, .076 + math.cos(k / 24 * math.tau) * .021, .03) for k in range(25)], [.0068] * 25, 8), HGD))
L_J = [(-.156, .052, .03), (-.142, -.002, .034), (-.108, -.046, .036), (-.055, -.052, .036)]
R_J = [(.156, .052, .03), (.146, -.004, .034), (.115, -.052, .036), (.064, -.03, .036)]
for Js, s_ in ((L_J, 1), (R_J, -1)):
    for i in range(3): e += link(Js[i], Js[i + 1], (.75 if i % 2 else -.7) * s_, gap=.62 if i == 2 else None)
e += [(tube([(-.012 + math.cos(t) * .034, -.166 + math.sin(t * 2) * .003, .044 + math.sin(t) * .024) for t in [.5 + k / 36 * 5.2 for k in range(37)]], [.0115] * 37, 10), CH)]      # the link that gave way
A_, B_ = Vector((-.04, -.038, .042)), Vector((.05, -.016, .042))
strike = [(.052, .245), (-.022, .13), (.036, .138), (-.03, .03), (.03, .04), (-.018, -.05), (.018, -.044), (-.012, -.155)]
e += [(([v + V(0, 0, .044) for v in vs], fs), c) for (vs, fs), c in bolt(strike, [.0, .0185, .0185, .0175, .0165, .0135, .012, .0], .0095, .005)]
e += jolt(A_, B_, .0046, .014, 2, ZAP_B) + jolt(A_, B_, .0036, .012, 1, ZAP_C, (0, .022, .006))
e += jolt((-.158, .176, .0), (-.012, .125, .042), .0044, .012, 3, ZAP_B, (0, .03, 0)) + jolt((.158, .176, .0), (.02, .135, .042), .0044, .012, 3, ZAP_B, (0, .036, 0))
for Js in (L_J, R_J):                                                                  # current crawling over the links
    for a, b in zip(Js, Js[1:]): e += jolt(Vector(a) + Vector((0, .004, .024)), Vector(b) + Vector((0, .004, .024)), .0034, .011, 1, ZAP_C)
def chain_paint(p, c):
    if c == CH: return mix(mix(CH, CH_L, clamp(noise.noise(p * 40) * 1.5)), hexc(0x7a4a30), clamp(noise.noise(p * 26 + Vector((4, 4, 4))) * 1.8 - .25))
    return c
make('relic_chain', e, chain_paint, reach=.05, dark=.5)

#@eagle
# eagle: Zeus's golden eagle landing on a bolt
random.seed(9)
EG, EG_D, EG_L = hexc(0xc47c1c), hexc(0x6e3c10), hexc(0xffd05a)
def plume(root, ang, l_, w_, z=0.0, lean_=0.0, col=EG, sag=.0):
    """one flat rounded feather: (geometry, colour) with a raised quill"""
    r = Vector(root); way = Vector((math.cos(ang), math.sin(ang), lean_)); nrm = Vector((-math.sin(ang), math.cos(ang), 0))
    pts = [r + way * l_ * t + nrm * sag * l_ * 4 * t * (1 - t) + Vector((0, 0, z)) for t in (0, .25, .55, .82, .95, 1)]
    out = [(curl([tuple(p) for p in pts], [w_ * k for k in (.42, .82, 1, .86, .5, .12)], 6, .2, 1), col)]
    out.append((curl([tuple(p + Vector((0, 0, w_ * .19))) for p in pts[:5]], [w_ * .13, w_ * .12, w_ * .1, w_ * .07, w_ * .03], 4, 1, 1), EG_L))
    return out
e = []
for d in (-1, 1):
    def fl(root, deg, l_, w_, z, col, sag=0.0):
        a = math.radians(deg)
        return plume((d * root[0], root[1], root[2]), a if d > 0 else math.pi - a, l_, w_, z, -.06, col, sag * d)
    for i in range(8):                                                                 # long flight feathers fan out from the wrist
        t = i / 7
        e += fl((.112 - .012 * t, .118 - .036 * t, -.03), 82 - 96 * t, .142 - .03 * abs(t - .35), .0158, -.0016 * i, mix(EG_D, EG, .25 + .4 * (i % 2)), .06)
    for i in range(6):                                                                 # shorter ones along the forearm
        t = i / 5
        e += fl((.098 - .062 * t, .078 - .03 * t, -.028), -22 - 46 * t, .118 - .024 * t, .0165, -.0016 * i, mix(EG_D, EG, .3 + .4 * (i % 2)), .05)
    for i in range(7):                                                                 # two layers of coverts
        t = i / 6
        e += fl((.112 - .072 * t, .122 - .058 * t, -.018), 74 - 128 * t, .078 - .01 * t, .0145, 0, mix(EG, EG_L, .1 + .2 * (i % 2)), .05)
    for i in range(6):
        t = i / 5
        e += fl((.108 - .07 * t, .124 - .06 * t, -.009), 66 - 118 * t, .046, .0125, 0, mix(EG, EG_L, .55 + .2 * (i % 2)), .05)
    e.append((curl([(d * .026, .038, -.004), (d * .062, .092, -.006), (d * .104, .13, -.008), (d * .124, .148, -.012), (d * .13, .162, -.018)], [.024, .021, .0175, .0125, .004], 12, .75), EG_L))
torso = sculpt([curl([(0, -.095, -.03), (0, -.055, -.014), (0, -.005, .004), (0, .045, .008), (0, .09, .004), (-.004, .118, .01)], [.022, .045, .056, .05, .034, .028], 16), ball((-.008, .132, .016), .0305, (1.1, .95, 1)),
                ball((-.034, .0, .002), .034, (1, 1.4, 1)), ball((.034, .0, .002), .034, (1, 1.4, 1))] +
               [curl([(d * .026, -.045, .012), (d * .034, -.085, .024), (d * .037, -.122, .026)], [.036, .03, .0145], 14) for d in (-1, 1)], .0034, 3000, relax=5)
e.append((torso, EG))
def torso_r(y): return .056 * math.sqrt(max(.05, 1 - ((y + .002) / .125) ** 2))
for row in range(9):                                                                   # overlapping breast feathers
    y = -.052 + row * .0175; r = torso_r(y) + .001
    for k in range(-3, 4):
        a = (k + .5 * (row % 2)) * .4
        if abs(a) > 1.25: continue
        x_, z_ = math.sin(a) * r * 1.02, math.cos(a) * r * .98 + .004
        e.append((ball((x_, y, z_ - .002), .0112, (.85, 1.35, .42), 1), mix(EG, EG_L, .25 + .5 * random.random())))
for k in range(9):                                                                     # ruff on the back of the neck
    a = k / 8 * 2.6 - .5
    e += plume((.014 * math.cos(a) + .004, .108 + .006 * math.sin(k), .012 + .01 * math.sin(a * 2)), -.9 - .14 * k, .032, .0075, 0, .1, EG_L)
hx, hy, hz = -.008, .135, .018                                                         # head turned to our left
e.append((curl([(hx - .024, hy + .004, hz + .004), (hx - .042, hy + .005, hz + .006), (hx - .056, hy - .004, hz + .006), (hx - .059, hy - .021, hz + .006)], [.0145, .0125, .0085, .0012], 12), HG))
e.append((curl([(hx - .024, hy - .007, hz + .005), (hx - .037, hy - .01, hz + .006), (hx - .047, hy - .013, hz + .006)], [.0085, .0065, .002], 10), HGD))
e.append((ball((hx - .012, hy + .008, hz + .0265), .0072, sub=2), (.02, .012, .008)))
e.append((ball((hx - .0135, hy + .0105, hz + .0325), .002, sub=1), (1, 1, 1)))
e.append((curl([(hx - .028, hy + .012, hz + .022), (hx - .012, hy + .0185, hz + .0275), (hx + .006, hy + .017, hz + .025)], [.003, .0058, .002], 8), EG_D))
for i in range(7):                                                                     # tail fan
    t = i / 6 * 2 - 1
    e += plume((t * .012, -.075, -.038), -math.pi / 2 + t * .42, .108 - .012 * abs(t), .0155, -.002 * abs(t), -.05, mix(EG_D, EG, .3 + .4 * (i % 2)))
by = -.152
for d in (-1, 1):                                                                      # shanks, toes and claws closed round the bolt
    c_ = Vector((d * .037, by, .026))
    e.append((curl([(d * .037, -.112, .026), (d * .037, by + .02, .026)], [.0095, .0105], 10), HG))
    for k in (-1, 0, 1):
        path_ = [(c_.x + k * .006, by + .022, .024), (c_.x + k * .014, by + .019, .042), (c_.x + k * .0165, by, .0505), (c_.x + k * .0165, by - .016, .044)]
        e.append((curl(path_, [.0078, .0074, .0066, .005], 10), HG))
        e.append((curl([path_[-1], (path_[-1][0], by - .024, .038), (path_[-1][0], by - .029, .026)], [.0052, .0036, .0006], 8), INK))
    e.append((curl([(c_.x, by + .021, .022), (c_.x, by + .012, .004), (c_.x, by - .012, .004)], [.0075, .0068, .003], 10), HG))
e += [(([v + V(0, 0, .026) for v in vs], fs), c) for (vs, fs), c in bolt([(-.196, by - .028), (-.112, by + .004), (-.118, by - .018), (0, by + .004), (.112, by - .004), (.108, by + .02), (.196, by + .036)], [.0, .0145, .0145, .0165, .0145, .0145, .0], .0125, .006)]
e.append((sculpt([ball((0, -.192, .012), .062, (1.35, .42, 1)), ball((-.055, -.2, .02), .045, (1.2, .45, 1)), ball((.06, -.198, .01), .045, (1.2, .48, 1)), ball((.0, -.178, .02), .04, (1.4, .45, 1))], .004, 900,
                 lambda p: Vector((p.x, max(-.216, p.y + noise.noise(Vector(p) * 24) * .012), p.z)), relax=1), hexc(0x8c8278)))
def eagle_paint(p, c):
    if c == EG: return mix(EG, EG_L, clamp((p.y - .085) * 22 + noise.noise(p * 30) * .5))
    return c
make('relic_eagle', e, eagle_paint, reach=.04, dark=.5)

#@wrath
# king's wrath: Zeus's fist closed round a thunderbolt
random.seed(2)
ZS, ZS_R, ZS_D = hexc(0xd99a6c), hexc(0xc06a4c), hexc(0x8a5236)
GY = .055                                                                              # height of the grip
FX_ = {'index': (.0575, .0198, 1.0), 'middle': (.0185, .0205, 1.05), 'ring': (-.0205, .0195, 1.0), 'pinky': (-.0565, .0172, .87)}
def knuckles(n):
    x, r, k = FX_[n]
    return [Vector(p) for p in ((x * .94, GY + .012, -.046), (x, GY + .056 * k, .008), (x, GY + .014 * k, .052 * k), (x * .97, GY - .03 * k, .037))], r
e = []
for n in FX_:                                                                          # every finger is its own piece, so none can fuse
    J_, r = knuckles(n)
    f_ = [ball(tuple(J_[0]), r * 1.12)]
    for i in range(3):
        a, b = J_[i], J_[i + 1]; ra, rb = r * (1.06, 1.0, .95)[i], r * (1.0, .95, .84)[i]
        f_ += [tube([tuple(a), tuple(a.lerp(b, .5)), tuple(b)], [ra, (ra + rb) * .485, rb], 14), ball(tuple(b), rb * 1.03)]
    e.append((sculpt(f_, .0026, 700, relax=5), ZS))
palm_ = [curl([(0, GY + .012, -.046), (0, GY - .045, -.036), (0, GY - .105, -.026)], [.028, .034, .036], 14)]
for n in FX_:
    x, r, _ = FX_[n]
    palm_.append(curl([(x * .94, GY + .012, -.046), (x * .82, GY - .05, -.036), (x * .55, GY - .118, -.022), (x * .4, GY - .16, -.018)], [r * 1.12, r * 1.3, r * 1.25, r * .9], 14))
palm_ += [ball((.04, GY - .078, .002), .032, (.95, 1.3, .95)), ball((-.044, GY - .068, -.004), .029, (.85, 1.55, .95)), ball((0, GY - .084, -.004), .027, (1.2, 1.3, .8)), curl([(0, GY - .07, -.022), (0, GY - .108, -.018), (0, GY - .145, -.016), (0, GY - .2, -.016)], [.012, .038, .0375, .042], 18)]
palm_ += [ball((d * .021, GY - .098, -.012), .026, (1, 1.2, .9)) for d in (-1, 1)]
TH = [Vector((.045, GY - .098, .002)), Vector((.08, GY - .056, .03)), Vector((.066, GY - .021, .07)), Vector((.016, GY - .01, .0795))]
tr = (.028, .0235, .0212, .0182)
f_ = []
for i in range(3):
    a, b = TH[i], TH[i + 1]
    f_ += [tube([tuple(a), tuple(a.lerp(b, .5)), tuple(b)], [tr[i], (tr[i] + tr[i + 1]) * .485, tr[i + 1]], 14), ball(tuple(b), tr[i + 1] * 1.03)]
e.append((sculpt(palm_ + f_, .003, 3400, relax=12), ZS))
e.append((ball((.0135, GY - .002, .0915), .0105, (1.15, .8, .5), 3), hexc(0xf4d0b0)))                               # thumbnail
def fist_paint(p, c):
    if c != ZS: return c
    k = 0
    for n in FX_:
        J_, r = knuckles(n)
        for j in J_[1:3]: k = max(k, 1 - (p - j).length / (r * 1.35))
    k = max(k, 1 - (p - TH[2]).length / .026)
    c = mix(ZS, ZS_R, clamp(k * 1.1))
    return mix(c, ZS_D, clamp(noise.noise(p * 19) * .5))
cuff = [(.046, -.217), (.056, -.215), (.059, -.206), (.054, -.198), (.052, -.16), (.05, -.128), (.054, -.12), (.056, -.112), (.051, -.105), (.044, -.108)]
e.append((lathe(cuff, 40, c=(0, 0, -.016)), HG))
for y, r in ((-.19, .0545), (-.132, .0515)): e.append((tube([(math.cos(k / 48 * math.tau) * r, y, -.016 + math.sin(k / 48 * math.tau) * r) for k in range(49)], [.0042] * 49, 8), HGD))
e += [(([v + V(0, 0, .038) for v in vs], fs), hexc(0x2a4ab0) if c == ZAP else hexc(0x6ea0ff)) for (vs, fs), c in bolt([(.009, -.138), (-.009, -.158), (.008, -.163), (-.008, -.186)], [.004, .0085, .0085, .0], .0045, .0025)]
shaft = bolt([(-.19, GY - .066), (-.142, GY + .004), (-.128, GY - .03), (-.078, GY + .0), (.082, GY + .0), (.124, GY + .034), (.14, GY - .002), (.19, GY + .076)], [.0, .0235, .0235, .0205, .0205, .0235, .0235, .0], .019, .0085)
e += [(([v + V(0, 0, .003) for v in vs], fs), c) for (vs, fs), c in shaft]
e += jolt((-.1, GY + .004, .024), (-.03, GY + .06, .031), .0036, .009, 1, ZAP_B, (0, .02, .01)) + jolt((.1, GY + .01, .024), (.03, GY + .064, .032), .0036, .009, 2, ZAP_B, (0, .022, .01))
k_ = 1.12
make('relic_wrath', place(e, 0, (0, -.217 + .217 * k_, 0), k_), lambda p, c: fist_paint(Vector((p.x / k_, (p.y + .217 - .217 * k_) / k_, p.z / k_)), c), reach=.045, dark=.6)

# =============================== HADES RELICS ===============================
# parts named relic_<id>_glow are drawn unlit by game.js, on top of relic_<id>
SOUL, SOUL_L, SOUL_D = hexc(0x2fe0c8), hexc(0xdcfff4), hexc(0x0f7a70)
DIRON, DIRON_L, RUST = hexc(0x565c66), hexc(0x98a2ae), hexc(0x7a4a30)
def iron_paint(p, c):
    if c != DIRON: return c
    return mix(mix(DIRON, DIRON_L, clamp(noise.noise(p * 38) * 1.4)), RUST, clamp(noise.noise(p * 24 + Vector((3, 7, 1))) * 1.7 - .3))
def ring(c, r, th, tilt=0.0, n=48, col=DIRON):
    """level hoop round an upright axis"""
    return (tube([(c[0] + math.cos(k / n * math.tau) * r, c[1] + math.sin(k / n * math.tau) * r * math.sin(tilt), c[2] + math.sin(k / n * math.tau) * r * math.cos(tilt)) for k in range(n + 1)], [th] * (n + 1), 8), col)

#@candle
# black candle: three black candles melting over a skull
random.seed(13)
SK = Vector((0, -.078, -.012)); SR = Vector((.092, .086, .1))
raw = [ball(tuple(SK), 1, tuple(SR), 4), ball((0, -.098, .05), .05, (1.35, .8, .8))]
for d in (-1, 1):
    raw += [curl([(d * .012, -.082, .085), (d * .038, -.075, .083), (d * .066, -.092, .062)], [.013, .0145, .011], 12),        # brow
            curl([(d * .024, -.137, .083), (d * .05, -.13, .074), (d * .068, -.12, .044), (d * .077, -.108, .006)], [.0125, .0135, .0095, .007], 12),     # cheekbone
            curl([(d * .069, -.115, -.004), (d * .06, -.164, .012), (d * .038, -.196, .044), (0, -.204, .066)], [.013, .0145, .0138, .0155], 12)]     # jaw
raw += [ball((0, -.1, .076), .021, (1, 1.4, .9)), ball((0, -.152, .06), .037, (1.02, .8, .86)), ball((0, -.17, .02), .045, (1.1, .7, 1))]
skull_ = sculpt(raw, .0034, 4200, relax=11)
skull_ = carve(skull_, [ball((d * .036, -.104, .096), .0245, (1.06, .95, 1.25), 3) for d in (-1, 1)] + [ball((d * .0075, -.1315, .094), .0118, (.82, 1.15, 2.2), 3) for d in (-1, 1)] + [ball((0, -.1185, .094), .0098, (.85, 1.5, 2.2), 3)])
e = [(skull_, BONE)]
for row, y0, w_, n_ in ((0, -.1775, .034, 8), (1, -.1945, .031, 8)):                         # two rows of teeth
    for i in range(n_):
        a = (i - (n_ - 1) / 2) * .235
        x, z = math.sin(a) * w_ * 1.12, .058 + math.cos(a) * w_ * 1.06
        e.append((ball((x, y0, z), .0068, (.84, 1.38, .7), 2), mul(hexc(0xf0e6c4), .96 if i % 2 else 1.04)))
WAX, WAX_L = hexc(0x2c2834), hexc(0x5c5468)
def dome_y(x, z): return SK.y + SR.y * math.sqrt(max(.05, 1 - ((x - SK.x) / SR.x) ** 2 - ((z - SK.z) / SR.z) ** 2))
flames = []
wax = []
for x, z, r, top_ in ((.004, .0, .0265, .148), (-.053, .012, .0215, .082), (.054, .006, .0215, .056)):
    b_ = dome_y(x, z) - .012
    wax += [curl([(x, b_, z), (x * 1.01, b_ + .01, z), (x, (b_ + top_) / 2, z), (x, top_ - .006, z)], [r * 1.5, r * 1.16, r * .98, r * .94], 16)]
    wax += [tube([(x + math.cos(k / 24 * math.tau) * r * .8, top_ - .005 + .0035 * math.sin(k * 1.3), z + math.sin(k / 24 * math.tau) * r * .8) for k in range(25)], [.0062] * 25, 8)]
    for k in range(7):                                                                 # runs of wax down each candle
        a = k / 7 * math.tau + x * 20; l_ = random.uniform(.25, .95) * (top_ - b_)
        p0 = Vector((x + math.cos(a) * r * .9, top_ - .004, z + math.sin(a) * r * .9)); p1 = Vector((x + math.cos(a) * r * 1.02, top_ - l_, z + math.sin(a) * r * 1.02))
        wax += [curl([tuple(p0), tuple(p0.lerp(p1, .5) + Vector((math.cos(a), 0, math.sin(a))) * .002), tuple(p1)], [.0052, .0046, .0068], 8), ball(tuple(p1), .0074, (1, 1.3, 1), 2)]
    flames.append((x, top_, z, r))
for a, reach_, w_ in ((1.45, 1.2, .012), (1.86, .92, .0105), (1.08, .98, .011), (.62, 1.36, .0115), (2.52, 1.42, .0125), (.1, 1.25, .012), (3.1, 1.2, .012), (-1.2, 1.2, .013), (4.4, 1.3, .013), (2.2, .72, .01), (.85, .7, .01)):     # and over the skull
    pts_ = []
    for i in range(12):
        t = .1 + (reach_ - .1) * i / 11
        pts_.append(tuple(SK + Vector((math.cos(a) * math.sin(t) * SR.x, math.cos(t) * SR.y, math.sin(a) * math.sin(t) * SR.z)) * 1.012))
    wax += [tube(pts_, [w_ * (1.3 - .5 * i / 11) for i in range(12)], 10), ball(pts_[-1], w_ * 1.02, (1, 1.25, .9), 2)]
wax.append(ball((0, SK.y + SR.y * .84, SK.z), .062, (1.12, .3, 1), 3))
e.append((sculpt(wax, .0027, 5600, relax=3), WAX))
for x, y, z, r in flames: e.append((curl([(x, y - .006, z), (x + .001, y + .008, z), (x + .003, y + .016, z)], [.0024, .0022, .0018], 8), INK))
def candle_paint(p, c):
    if c == WAX: return mix(WAX, WAX_L, clamp(noise.noise(p * 30) * .9 + (p.y + .02) * 3.2))
    if c == BONE:
        eye_ = min(math.sqrt(((p.x - d * .036) / 1.06) ** 2 + ((p.y + .104) / .95) ** 2 + ((p.z - .096) / 1.25) ** 2) for d in (-1, 1)) / .0245
        nose_ = min(math.sqrt(((p.x - d * .0075) / .82) ** 2 + ((p.y + .1315) / 1.15) ** 2 + ((p.z - .094) / 2.2) ** 2) for d in (-1, 1)) / .0118
        top_ = math.sqrt((p.x / .85) ** 2 + ((p.y + .1185) / 1.5) ** 2 + ((p.z - .094) / 2.2) ** 2) / .0098
        hole = clamp((1.12 - min(eye_, nose_, top_)) * 9)
        return mix(mix(mix(BONE, hexc(0x8a7850), clamp(noise.noise(p * 16) * 1.1)), hexc(0x4a3c28), clamp((-.17 - p.y) * 12)), hexc(0x2a1e16), hole * .85)
    return c
make('relic_candle', e, candle_paint, reach=.05, dark=.6)
g_ = []
for x, y, z, r in flames:
    s_ = r / .0265
    g_.append((curl([(x, y + .008, z), (x + .001, y + .02 * s_, z), (x - .002, y + .042 * s_, z), (x + .005, y + .068 * s_, z), (x + .001, y + .092 * s_, z)], [.004, .0145 * s_, .0135 * s_, .0065 * s_, .0006], 14), SOUL))
    g_.append((curl([(x, y + .011, z + .008 * s_), (x, y + .022 * s_, z + .0098 * s_), (x - .001, y + .038 * s_, z + .0092 * s_), (x + .002, y + .054 * s_, z + .005 * s_)], [.003, .0085 * s_, .007 * s_, .0008], 10), SOUL_L))
for d in (-1, 1): g_.append((ball((d * .036, -.104, .077), .0088, (1, 1, .6), 2), SOUL))
make('relic_candle_glow', g_, lambda p, c: mix(c, SOUL_D, clamp(noise.noise(p * 50) * .5)) if c == SOUL else c, ao=False)

#@collar
# cerberus collar: three spiked collars on one chain, one for each head. Each has a light that game.js turns on
random.seed(17)
SPOT_ = [((-.099, -.098, .012), .22, -.1), ((.0, .04, -.018), 0, .06), ((.099, -.098, .012), -.22, .12)]
def dog_collar():
    vb, fb = lathe([(.066, -.021), (.0705, -.0235), (.076, -.0205), (.0775, 0), (.076, .0205), (.0705, .0235), (.066, .021), (.0645, 0), (.066, -.0205)], 40)
    p_ = [((vb, fb[:-2]), hexc(0x5a2c1c))]                                                  # leather band, open in the middle
    for y in (-.0205, .0205): p_.append(ring((0, y, 0), .0748, .0046))
    for k in range(12):
        a = k / 12 * math.tau + math.tau / 24 + math.pi / 2
        if abs(math.sin(a) - 1) < .06: continue
        o_ = Vector((math.cos(a), 0, math.sin(a)))
        p_ += [(tube([tuple(o_ * .0745), tuple(o_ * .0825)], [.0132, .0118], 12), DIRON), (tube([tuple(o_ * .081), tuple(o_ * .092), tuple(o_ * .114)], [.0098, .0066, .0008], 12), DIRON_L)]
        for y in (-.012, .012):
            b = a + math.tau / 24
            p_.append((ball((math.cos(b) * .077, y, math.sin(b) * .077), .0036, sub=1), HG))
    p_ += [(tube([(0, 0, .074), (0, 0, .083)], [.0195, .0185], 18), HG), (ball((0, 0, .083), .0128, (1, 1, .55), 3), hexc(0x123a38))]
    return p_
e = []; lit = []
for (c, rz, ry), k in zip(SPOT_, range(3)):
    e += turned(dog_collar(), .8, ry, rz, c)
    lamp = [ring((0, 0, 0), .0632, .0052, n=48, col=SOUL), (ball((0, 0, .085), .0136, (1, 1, .6), 3), SOUL), (ball((-.003, .004, .0905), .0052, (1, 1, .5), 2), SOUL_L)]
    lit.append(turned(lamp, .8, ry, rz, c))
C1, C2, C3 = [Vector(s_[0]) for s_ in SPOT_]
def chain_run(js, w=.0142, r=.0052):
    out = []
    for i in range(len(js) - 1): out += link(js[i], js[i + 1], .75 if i % 2 else -.75, r=r, w=w)
    return out
def sag(a, b, drop, n, fwd=0.0):
    a, b = Vector(a), Vector(b); return [tuple(a.lerp(b, i / n) + Vector((0, -drop * 4 * (i / n) * (1 - i / n), fwd * 4 * (i / n) * (1 - i / n)))) for i in range(n + 1)]
e += chain_run(sag(C1 + Vector((.052, .02, .046)), C3 + Vector((-.052, .02, .046)), .058, 5, .028))
e += chain_run(sag(C2 + Vector((-.05, -.042, .042)), C1 + Vector((.006, .046, .01)), -.008, 3, .02)) + chain_run(sag(C2 + Vector((.05, -.042, .042)), C3 + Vector((-.006, .046, .01)), -.008, 3, .02))
e.append((sculpt([ball((0, -.205, .0), .085, (1.7, .2, 1)), ball((-.1, -.2, .01), .06, (1.35, .34, 1.15)), ball((.1, -.2, .01), .06, (1.35, .34, 1.15)), ball((.0, -.195, .03), .055, (1.4, .36, 1)), ball((0, -.165, -.045), .06, (1.7, 1.05, .6))], .0042, 1200,
                 lambda p: Vector((p.x, max(-.216, p.y + noise.noise(Vector(p) * 24) * .012), p.z)), relax=2), hexc(0x6c665e)))
def collar_paint(p, c): return mix(c, hexc(0x2c140c), clamp(noise.noise(p * 34) * .9)) if c == hexc(0x5a2c1c) else iron_paint(p, c)
make('relic_collar', e, collar_paint, reach=.05, dark=.55)
for k in range(3): make('relic_collar_lit%d' % (k + 1), lit[k], ao=False)

#@charon
# charon's coin: a dead hand holding up the ferryman's silver
random.seed(23)
OLD, OLD_D, VERD = hexc(0xc2c8ce), hexc(0x6a727c), hexc(0x4a9080)
CO = Vector((0, .085, 0)); CR = .092
coin_ = [(facing([(.001, -.0085), (CR - .006, -.0085), (CR - .001, -.006), (CR, 0), (CR - .001, .006), (CR - .006, .0092), (CR - .0125, .0092), (CR - .015, .0062), (.001, .0062)], 48), OLD)]
for k in range(44):
    a = k / 44 * math.tau; coin_.append((ball((math.cos(a) * (CR - .0195), math.sin(a) * (CR - .0195), .0064), .0029, sub=1), OLD))
Z_ = .0045
boat = [(-.056, -.004), (-.064, .016), (-.058, .018), (-.045, -.001), (-.02, -.009), (.02, -.009), (.045, -.001), (.058, .018), (.064, .016), (.056, -.004), (.036, -.0215), (.0, -.026), (-.036, -.0215)]
coin_ += [(plate(boat, .0062, Z_), OLD), (curl([(-.049, -.003, Z_ + .006), (-.02, -.0125, Z_ + .0065), (.02, -.0125, Z_ + .0065), (.049, -.003, Z_ + .006)], [.0022] * 4, 8), OLD_D)]
robe_ = [(-.004, -.011), (-.021, -.0095), (-.015, .014), (-.0165, .024), (-.0115, .037), (-.002, .0435), (.0075, .0365), (.0105, .025), (.0135, .014), (.0175, -.0095)]
rb, _ = spline([(x, y, 0) for x, y in robe_ + robe_[:1]], [1] * 11, 4)
coin_ += [(sculpt([plate([(x, y) for x, y, _ in rb[:-1]], .0085, Z_ - .001), ball((-.002, .029, Z_ + .005), .0125, (1, 1.1, .55), 3), ball((-.002, .005, Z_ + .004), .015, (1, 1.2, .5), 3)], .0016, 900, relax=4), OLD)]
coin_ += [(ball((-.0015, .0275, Z_ + .0098), .0078, (.95, 1.15, .5), 3), OLD_D)]
coin_ += [(curl([(-.007, .013, Z_ + .008), (.012, .016, Z_ + .0085), (.028, .012, Z_ + .007)], [.0042, .0036, .003], 10), OLD), (tube([(.021, .05, Z_ + .0055), (.034, -.034, Z_ + .0055)], [.0022, .0022], 8), OLD), (ball((.0355, -.041, Z_ + .004), .0068, (.7, 1.5, .5), 2), OLD)]
for row, (y, w_) in enumerate(((-.0345, .056), (-.0465, .046), (-.0575, .03))):                       # the river
    n_ = 24; coin_.append((tube([(-w_ + 2 * w_ * i / n_, y + .0032 * math.sin(i * 1.25 + row * 1.5), Z_ + .003) for i in range(n_ + 1)], [.0025 * math.sin(math.pi * (.06 + .88 * i / n_)) ** .5 for i in range(n_ + 1)], 8), OLD))
for sx, sy in ((-.036, .044), (.042, .036), (-.049, .03)): coin_.append((ball((sx, sy, Z_ + .002), .0028, sub=1), OLD))
e = [(([v + V(*CO) for v in vs], fs), c) for (vs, fs), c in coin_]
def bone(a, b, r, tip=False):
    """one finger bone: knobbly ends, narrow waist"""
    a, b = Vector(a), Vector(b)
    out = [curl([tuple(a.lerp(b, t)) for t in (.02, .16, .5, .84, .98)], [r * .98, r * .78, r * .62, r * .7, r * (.42 if tip else .86)], 12)]
    out += [ball(tuple(a), r * 1.04, sub=2), ball(tuple(b), r * (.55 if tip else .92), sub=2)]
    return sculpt(out, .0022, 330, relax=3)
FING = [[(.018, -.082, -.034), (.047, .0, -.036), (.087, .056, -.04), (.1105, .108, -.018), (.083, .116, .0205)], [(.007, -.08, -.037), (.017, .012, -.041), (.025, .1, -.047), (.029, .187, -.021), (.025, .167, .0225)],
        [(-.006, -.081, -.036), (-.015, .01, -.041), (-.03, .094, -.047), (-.04, .18, -.02), (-.034, .1575, .022)], [(-.018, -.084, -.033), (-.044, -.006, -.036), (-.082, .046, -.04), (-.1085, .092, -.018), (-.084, .1035, .0205)],
        [(.024, -.094, -.022), (.063, -.05, .008), (.066, -.004, .031), (.04, .037, .0245)]]
for f_ in FING:
    for i in range(len(f_) - 1): e.append((bone(f_[i], f_[i + 1], (.0098, .0094, .0086, .0074)[i if len(f_) == 5 else i], i == len(f_) - 2), BONE))
e.append((sculpt([ball((x, y, z), r) for x, y, z, r in ((-.018, -.093, -.031, .0115), (-.005, -.09, -.034, .0115), (.008, -.09, -.034, .0115), (.02, -.094, -.029, .0115), (-.012, -.106, -.03, .0115), (.002, -.105, -.033, .012), (.014, -.107, -.029, .0115))], .0022, 900, relax=2), BONE))
for d, r in ((-1, .0118), (1, .0142)): e.append((sculpt([curl([(d * .024, -.208, -.012), (d * .022, -.18, -.018), (d * .013, -.12, -.03)], [r * .85, r * .74, r * 1.08], 14), ball((d * .013, -.118, -.03), r * 1.12)], .0026, 500, relax=3), BONE))
e.append((sculpt([ball((0, -.206, -.005), .075, (1.5, .24, 1.1)), ball((-.06, -.2, .01), .045, (1.2, .42, 1.1)), ball((.062, -.203, .005), .045, (1.2, .4, 1.1)), ball((0, -.193, -.008), .05, (1.2, .55, 1))] + [ball((math.cos(a) * .05, -.186, -.01 + math.sin(a) * .036), .011) for a in (.3, 1.2, 2.2, 3.3, 4.5, 5.4)], .0038, 1300,
                 lambda p: Vector((p.x, max(-.216, p.y + noise.noise(Vector(p) * 30) * .013), p.z)), relax=1), hexc(0x4e4238)))
def coin_paint(p, c):
    if c in (OLD, OLD_D): return mix(mix(c, OLD_D, clamp(noise.noise(p * 22) * .9 + (.0068 - p.z) * 60)), VERD, clamp(noise.noise(p * 17 + Vector((8, 2, 5))) * 1.9 - .45))
    if c == BONE: return mix(BONE, hexc(0x8a7850), clamp(noise.noise(p * 26) * 1.2 + (-.12 - p.y) * 6))
    return c
make('relic_charon', e, coin_paint, reach=.045, dark=.6)
make('relic_charon_glow', [(ball((CO.x - .0015 + d * .0029, CO.y + .0288, Z_ + .0135), .0017, sub=1), SOUL) for d in (-1, 1)], ao=False)

#@scrown
# stolen crown: the very crown off Hades' head, on a cushion
KC = .63
DARKC = hexc(0x3e4350)
def fit(parts): return turned([(([v * KC for v in vs], fs), c) for (vs, fs), c in parts], .13, .1, -.05, (0, -.262, .012))
def crown_at(t, y, out=0.0):
    return Vector((math.sin(t) * (.262 + out), y - .025 * math.exp(-(t / .25) ** 2) * (1 if y < .3 else .4), -.015 + math.cos(t) * (.205 + out)))
def hoop_(prof_, n=144):
    """a closed band with the given (out, height) section, following the crown"""
    m = len(prof_); vs = [V(*crown_at(-math.pi + k / n * math.tau, y, o)) for k in range(n) for o, y in prof_]
    return vs, [(k * m + j, k * m + (j + 1) % m, (k + 1) % n * m + (j + 1) % m, (k + 1) % n * m + j) for k in range(n) for j in range(m)]
cr_ = [(hoop_([(-.011, .216), (.007, .216), (.012, .222), (.009, .252), (.012, .284), (.007, .29), (-.011, .29)]), DARKC)]
for y in (.213, .291): cr_.append((hoop_([(math.cos(j / 10 * math.tau) * .0125, y + math.sin(j / 10 * math.tau) * .0105) for j in range(10)]), DIRON))
def crown_spike(t, h, w, col):
    side = Vector((math.cos(t), 0, -math.sin(t))); vs = []; n = 18
    out_ = Vector((math.sin(t), 0, math.cos(t)))
    for i in range(n + 1):
        u = i / n; c = crown_at(t, .262 + (h + .018) * u) + out_ * (.03 * math.sin(u * math.pi * 1.6) * .5 + .034 * u * u) + side * (.014 * math.sin(u * 5) * h / .2) * u
        k = max(.0012, w * (1 - u) ** .8 * (1 + .25 * math.sin(u * 5)))
        vs += [V(*(c + side * k)), V(*(c + out_ * k * .42)), V(*(c - side * k)), V(*(c - out_ * k * .42))]
    return (vs, [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j) for i in range(n) for j in range(4)] + [(3, 2, 1, 0), tuple(range(n * 4, n * 4 + 4))]), col
for t, h in ((0, .3), (.42, .17), (-.42, .17), (.82, .25), (-.82, .25), (1.22, .12), (-1.22, .12), (1.65, .18), (-1.65, .18), (2.2, .12), (-2.2, .12), (2.8, .14), (-2.8, .14)): cr_.append(crown_spike(t, h, .036 if t else .042, DARKC))
for t in (.21, -.21, .62, -.62, 1.02, -1.02): cr_.append(crown_spike(t, .085, .016, DIRON))
for t in (.25, -.25, .78, -.78, 1.05, -1.05, 1.35, -1.35): cr_.append((ball(tuple(crown_at(t, .252, .01)), .0075, sub=2), DIRON))
for t, r in ((0, .032), (.5, .019), (-.5, .019)):                                       # claws holding the gems
    c_ = crown_at(t, .252, .012); sd_ = Vector((math.cos(t), 0, -math.sin(t)))
    cr_.append((tube([tuple(c_ + sd_ * math.cos(k / 28 * math.tau) * r * 1.08 + Vector((0, math.sin(k / 28 * math.tau) * r * 1.42, 0))) for k in range(29)], [.006] * 29, 8), HG))
e = fit(cr_)
def pillow(t, a):
    sq = (abs(math.cos(a)) ** 3.4 + abs(math.sin(a)) ** 3.4) ** (-1 / 3.4)                    # soft square seen from above
    h = math.cos(t * math.pi); r = max(.004, math.sin(t * math.pi) ** .62)
    corner = abs(math.sin(2 * a)) ** 6
    y = h * .049 * (1 - .45 * corner * r) - .163 + (.013 * math.sin(a * 9) * r * (1 - r) * 2.4)
    if h > 0: y -= .02 * math.exp(-(r / .75) ** 4)                                         # pressed down by the weight
    return (math.sin(a) * r * sq * .176, y, math.cos(a) * r * sq * .124)
e.append((loft(pillow, 40, 72), hexc(0x7c2458)))
seam_ = [pillow(.5, k / 96 * math.tau) for k in range(97)]
e.append((tube(seam_, [.0052] * 97, 8), HG))
for a in (.955, -.955, math.pi - .955, math.pi + .955):
    c_ = Vector(max((pillow(.5, a + j * .02) for j in range(-12, 13)), key=lambda q: abs(q[0]) + abs(q[2])))
    o_ = Vector((c_.x, 0, c_.z)).normalized()
    e += [(ball(tuple(c_ + o_ * .006), .0115, sub=3), HG)] + [(curl([tuple(c_ + o_ * .01), tuple(c_ + o_ * .02 + Vector((j * .0042, -.014, 0))), tuple(c_ + o_ * .02 + Vector((j * .0062, -.04, 0)))], [.0036, .0044, .0036], 8), HG if j % 2 else HGD) for j in (-2, -1, 0, 1, 2)]
e = [(([V(T(v).x, max(-.216, T(v).y), T(v).z) for v in vs], fs), c) for (vs, fs), c in e]
make('relic_scrown', e, lambda p, c: mix(c, hexc(0x4a1038), clamp(noise.noise(p * 15) * .7)) if c == hexc(0x7c2458) else mix(DARKC, DIRON, clamp((p.y - .02) * 4 + noise.noise(p * 30) * .7)) if c == DARKC else iron_paint(p, c), reach=.05, dark=.55)
make('relic_scrown_glow', fit([(ball(tuple(crown_at(t, .252, .014)), r, (1, 1.35, .7), 3), hexc(0x52ff9c)) for t, r in ((0, .032), (.5, .019), (-.5, .019))]), ao=False)

#@lantern
# soul lantern: four souls, one for each spin you can carry
random.seed(29)
e = [(lathe([(.001, -.216), (.108, -.216), (.112, -.208), (.106, -.198), (.094, -.192), (.09, -.18), (.096, -.172), (.092, -.164), (.001, -.164)], 40), DIRON),
     (lathe([(.001, .054), (.092, .054), (.1, .06), (.116, .062), (.118, .069), (.104, .079), (.076, .098), (.05, .126), (.036, .146), (.036, .156), (.043, .16), (.036, .167), (.018, .172), (.001, .174)], 40), DIRON)]
for y, r, th in ((-.168, .0945, .0052), (.056, .0955, .0052), (.0655, .118, .0045)): e.append(ring((0, y, 0), r, th))
for k in range(6):                                                                     # bowed bars, with a claw where each meets the roof
    a = k / 6 * math.tau; c_, s_ = math.cos(a), math.sin(a)
    e.append((curl([(c_ * .09, -.168, s_ * .09), (c_ * .104, -.115, s_ * .104), (c_ * .107, -.055, s_ * .107), (c_ * .103, .005, s_ * .103), (c_ * .092, .058, s_ * .092)], [.0062, .0066, .0068, .0066, .0062], 10), DIRON))
    e.append((ball((c_ * .1075, -.055, s_ * .1075), .0105, (1, .8, 1), 2), HGD))
    e.append((curl([(c_ * .11, .069, s_ * .11), (c_ * .13, .079, s_ * .13), (c_ * .139, .102, s_ * .139)], [.0088, .0066, .0008], 10), DIRON))
e.append(ring((0, -.055, 0), .1045, .0042))
e += [(tube([(math.sin(t) * .03, .2 - math.cos(t) * .03, 0) for t in [k / 32 * math.tau for k in range(33)]], [.0062] * 33, 10), DIRON), (ball((0, .173, 0), .0105, sub=2), HGD)]
sk_ = sculpt([ball((0, .1, .083), .0195, (1, .95, .8)), ball((0, .086, .09), .0125, (1, .85, .8))], .0018, 700, relax=2)       # a little skull on the roof
e.append((carve(sk_, [ball((d * .0072, .098, .1), .0056, (1, 1, 1.4), 2) for d in (-1, 1)] + [ball((0, .0895, .102), .0028, (.9, 1.2, 1.6), 1)]), BONE))
make('relic_lantern', e, iron_paint, reach=.045, dark=.5)
g_ = []
HOLE = hexc(0x063430)
for k in range(4):                                                                     # each soul trails round the others
    a0 = k / 4 * math.tau + .5; top_ = (.012, -.04, -.008, -.066)[k]
    hd = (.044, .046, .043, .046)[k]
    pts_, rad_ = [], []
    for i in range(27):
        t = i / 26
        a = a0 - 3.7 * (1 - t); r = .012 + (hd - .012) * t ** .8
        pts_.append((math.cos(a) * r, -.155 + (top_ + .155) * t ** 1.15, math.sin(a) * r)); rad_.append(.002 + .0168 * t ** 1.25)
    h_ = Vector(pts_[-1]); g_.append((tube(pts_, rad_, 12), SOUL)); g_.append((ball(tuple(h_ + Vector((0, .004, 0))), .0198, (1, 1.12, 1), 3), SOUL))
    out_ = Vector((h_.x * .45, 0, max(.35, h_.z * 20) * .06)).normalized(); sd = out_.cross(Vector((0, 1, 0))).normalized()                                # faces look out at us
    for d in (-1, 1): g_.append((ball(tuple(h_ + out_ * .0172 + sd * d * .0072 + Vector((0, .0085, 0))), .0039, (1, 1.45, 1), 2), HOLE))
    g_.append((ball(tuple(h_ + out_ * .0178 + Vector((0, -.0042, 0))), .0044, (1, 1.65, 1), 2), HOLE))
g_.append((ball((0, -.158, 0), .062, (1, .16, 1), 3), SOUL_D))
def soul_paint(p, c):
    if c != SOUL: return c
    return mix(mix(SOUL_D, SOUL, clamp((p.y + .15) * 9)), SOUL_L, clamp((p.y + .075) * 5 + noise.noise(p * 30) * .5) * .75)
make('relic_lantern_glow', g_, soul_paint, reach=.04, dark=.35)

# =============================== TIP JAR (black-figure amphora of teeth) ===============================
amph = [(.001, 0), (.1, .005), (.11, .03), (.07, .06), (.09, .09), (.17, .17), (.225, .28), (.235, .36), (.215, .43), (.15, .5), (.1, .54), (.095, .6), (.11, .63), (.15, .65), (.145, .675), (.11, .665)]
fine = []
for (r0, y0), (r1, y1) in zip(amph, amph[1:]):
    for s in range(5): fine.append((r0 + (r1 - r0) * s / 5, y0 + (y1 - y0) * s / 5))
fine.append(amph[-1])

def jar_paint(p, c):
    y = p.y - .74; a = math.atan2(p.x, p.z)
    if y < .1 or y > .5: return INK
    if .1 <= y < .13 or .43 < y <= .45: return INK
    if .13 <= y < .175:
        u = (a * 7) % 1; v = (y - .13) / .045
        return INK if (u < .2 or (v > .75 and u < .8) or (v < .25 and u > .35) or (.6 < u < .8 and v > .25)) else c
    if .2 < y < .41:                       # rays and dots
        u = ((a * 3.2) % 1) - .5; v = (y - .2) / .21
        if abs(u) < .34 * (1 - v): return INK
        if u * u * 6 + (v - .82) ** 2 * 9 < .14: return INK
    return c

jar = [(lathe(fine, 48, c=(0, .74, 0)), CLAY)]
for d in (-1, 1):
    jar.append((curl([(d * .09, 1.33, 0), (d * .19, 1.35, 0), (d * .235, 1.25, 0), (d * .19, 1.15, 0)], [.022, .025, .025, .022], 10), INK))
make('jar', jar, jar_paint, reach=.08, dark=.55)
make('jar_stand', [(box((0, .045, 0), (.56, .09, .56)), STONE),
                   (lathe([(.24, .09), (.23, .13), (.17, .17), (.15, .6), (.17, .68), (.23, .71), (.23, .755)], 16), STONE_L)], stone_paint, reach=.14)
lid = [(lathe([(.155, 0), (.16, .025), (.11, .05), (.03, .065), (.025, .09), (.045, .11), (.02, .125)], 24, c=(0, 1.4, 0)), INK)]
make('jar_lid', lid, reach=.05, dark=.4)
tth = []
for i in range(16):
    a, r = random.random() * math.tau, random.random() * .085
    x, z = math.cos(a) * r, math.sin(a) * r
    d = Vector((random.uniform(-.5, .5), 1, random.uniform(-.5, .5))).normalized()
    b = Vector((x, 1.39 + random.random() * .025, z))
    tth.append((curl([tuple(b), tuple(b + d * .035), tuple(b + d * .075 + Vector((.012, 0, 0)))], [.022, .016, .001], 6), BONE))
make('jar_teeth', tth, reach=.05, dark=.5)

# =============================== TORCH and machine trim ===============================
torch = [(tube([(0, -.4, -.02), (0, .0, 0), (0, .2, 0)], [.022, .034, .045], 10), hexc(0x5a3518)),
         (lathe([(.04, .17), (.07, .21), (.125, .3), (.14, .33), (.11, .325)], 12, .12, 12), BRONZE),
         (box((0, -.15, -.09), (.13, .24, .05)), IRON)]
for y in (-.34, -.12, .04, .15):
    torch.append((lathe([(.045, y - .018), (.052, y), (.045, y + .018)], 10), BRONZE))
torch.append((curl([(0, -.15, -.09), (0, -.17, -.02), (0, -.08, .0)], [.018] * 3, 6), IRON))
make('torch', torch, reach=.08)

# lion paw foot
paw = [ball((0, .09, -.02), .15, (1, .75, 1)), curl([(0, .32, -.1), (0, .2, -.02), (0, .09, .02)], [.1, .12, .13], 10)]
for x in (-.1, -.033, .033, .1):
    paw.append(ball((x, .048, .12 - abs(x) * .3), .047, (.85, .9, 1.35)))
pg = sculpt(paw, .009, 1100)
pc = [(curl([(x, .04, .17 - abs(x) * .3), (x, .035, .21 - abs(x) * .3), (x, .002, .232 - abs(x) * .3)], [.017, .012, .001], 6), GOLD) for x in (-.1, -.033, .033, .1)]
make('paw', [(pg, BRONZE)] + pc, reach=.08)

# machine crest: horned gorgoneion
crest = sculpt([ball((0, 0, 0), .13, (1, 1.05, .55)), ball((0, -.09, .02), .07, (1, .9, .7)),
                curl([(-.11, .045, .06), (0, .03, .085), (.11, .045, .06)], [.02, .032, .02], 8),
                curl([(0, .04, .08), (0, -.035, .11)], [.02, .03], 8)], .008, 1400,
               lambda p: p - Vector((0, 0, .05 * gauss(p, (-.05, .0, .08), .033) + .05 * gauss(p, (.05, .0, .08), .033) + .05 * math.exp(-((p.x / .05) ** 2) - ((p.y + .08) / .018) ** 2) * (p.z > .02))))
cr = [(crest, BRONZE)]
for d in (-1, 1):
    cr.append((curl([(d * .08, .08, 0), (d * .2, .13, 0), (d * .24, .24, 0), (d * .18, .3, .01)], [.045, .035, .018, .002], 8), GOLD))
    for k in range(4):
        cr.append((curl([(d * .11, .03 - k * .045, -.01), (d * (.19 - k * .012), .03 - k * .055, .01), (d * (.21 - k * .02), -.02 - k * .058, .02), (d * (.175 - k * .02), -.035 - k * .055, .03)], [.024, .019, .013, .004], 6), mul(BRONZE, .8)))
for k in range(5):
    cr.append((cone((-.032 + k * .016, -.062, .078), (-.032 + k * .016, -.092, .08), .008, 4), BONE))
def crest_paint(p, c):
    for d in (-1, 1): c = mix(c, BLACK, min(1, 1.5 * gauss(p, (d * .05, 0, .05), .03)))
    c = mix(c, BLACK, min(1, 1.3 * math.exp(-((p.x / .045) ** 4) - ((p.y + .078) / .018) ** 4) * (p.z > 0)))
    return mix(c, hexc(0x3c786a), max(0, noise.noise(p * 26)) * .9) if c[0] > .3 else c
make('crest', cr, crest_paint, reach=.07)

# =============================== THE CELL ===============================
ROCK = hexc(0x776a60)
def jitter(geo, k):
    vs, fs = geo
    return [v + Vector((random.uniform(-k, k), random.uniform(-k, k), random.uniform(-k, k))) for v in vs], fs
def block(c, size, rz=0, ry=0, k=.012):
    return jitter(box(c, size, rz=rz, ry=ry), k)

# drum column standing against the wall
colm = [(block((0, .1, 0), (.82, .2, .7)), ROCK), (block((0, .28, 0), (.66, .16, .58)), mul(ROCK, 1.15))]
y = .36
for i in range(6):
    h = .57
    colm.append((jitter(lathe([(.24, y), (.265, y + .03), (.255, y + h - .03), (.23, y + h - .008)], 28, .1, 14, c=(random.uniform(-.012, .012), 0, 0)), .004), mul(ROCK, random.uniform(.85, 1.2))))
    y += h
colm += [(lathe([(.25, y), (.34, y + .14)], 28), mul(ROCK, 1.15)), (block((0, y + .23, 0), (.78, .18, .66)), ROCK), (block((0, y + .5, 0), (.6, .4, .5)), mul(ROCK, .8))]
make('wallcolumn', colm, stone_paint, reach=.16)

def skull_prop(x, y, z, k, turn=0):
    c, s = math.cos(turn), math.sin(turn)
    def at(a, b, d): return (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k)
    out = [(ball(at(0, .075, 0), .085 * k, (1, .92, 1)), BONE), (ball(at(0, .025, .045), .05 * k, (1, .8, 1), 2), mul(BONE, .9))]
    for d in (-1, 1): out.append((ball(at(d * .034, .072, .075), .025 * k, (1, 1, .6), 2), BLACK))
    out.append((ball(at(0, .042, .092), .012 * k, sub=1), BLACK))
    return out
def long_bone(a, b, r):
    return [(tube([a, b], [r, r], 7), mul(BONE, .82)), (ball(a, r * 1.9, sub=2), mul(BONE, .82)), (ball(b, r * 1.9, sub=2), mul(BONE, .82))]

pile = []
for i in range(16):
    a, r = random.random() * math.tau, random.random() * .4
    x, z = math.cos(a) * r, math.sin(a) * r * .55
    t = random.random() * math.pi
    L2 = random.uniform(.1, .19)
    y = .025 + max(0, .16 - r * .4) * random.random()
    pile += long_bone((x - math.cos(t) * L2, y, z - math.sin(t) * L2 * .6), (x + math.cos(t) * L2, y + random.uniform(-.015, .08), z + math.sin(t) * L2 * .6), .017)
pile += skull_prop(-.14, .1, .04, 1.15, .5) + skull_prop(.17, .02, .14, 1.0, -.4) + skull_prop(.03, .17, -.04, 1.05, .1) + skull_prop(-.36, 0, .15, .9, .9)
make('bones', pile, reach=.1, dark=.75)

# one whole amphora and one smashed one
def pot(x, k, tilt_shards=False):
    prof = [(r * k, y * k) for r, y in amph]
    out = [(lathe(prof, 24, c=(x, 0, 0)), mul(CLAY, .8))]
    for y0, y1 in ((.1, .13), (.43, .46)):
        out.append((lathe([(.232 * k if y0 > .3 else .112 * k, y0 * k), (.236 * k if y0 > .3 else .13 * k, y1 * k)], 24, c=(x, 0, 0)), INK))
    out.append((lathe([(.214 * k, .24 * k), (.238 * k, .32 * k), (.239 * k, .37 * k), (.23 * k, .4 * k)], 24, c=(x, 0, 0)), INK))
    return out
pots = pot(0, .95)
broken = [(.001, 0), (.1, .005), (.11, .03), (.07, .06), (.09, .09), (.17, .17), (.2, .23)]
pots.append((jitter(lathe(broken, 18, c=(.45, 0, .12)), .012), mul(CLAY, .7)))
for i in range(9):
    x, z = .45 + random.uniform(-.28, .34), .18 + random.uniform(-.1, .24)
    tri = [(x + random.uniform(-.08, .08), random.uniform(-.0, .02)) for _ in range(3)]
    pots.append(([V(x - .06, .008, z), V(x + .05, .012 + random.random() * .03, z - .03), V(x + .01, .02, z + .06), V(x, .035, z)], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)]) and (([V(x - .07, .006, z), V(x + .05, .012, z - .04), V(x + .01, .02, z + .06), V(x, .045, z)], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)]), mul(CLAY, random.uniform(.55, .9))))
make('pots', pots, reach=.1, dark=.7)

# stone arch round his window (window-local coordinates)
arch = []
for i in range(9):
    a = math.radians(26 + i * 16)
    r = 1.22
    arch.append((block((math.cos(a) * r, 1.99 + math.sin(a) * r * .72, .2), (.33, .26, .42), rz=a - math.pi / 2), mul(ROCK, random.uniform(.8, 1.15))))
for d in (-1, 1):
    y = .98
    for i in range(5):
        h = .34
        w = .3 if i % 2 else .38
        arch.append((block((d * (.99 + w / 2), y + h / 2, .19), (w, h - .03, .4)), mul(ROCK, random.uniform(.8, 1.15))))
        y += h
    arch += skull_prop(d * .7, 1.11, .44, .9, -d * .35)
    arch += long_bone((d * .45, 1.135, .47), (d * .25, 1.135, .42), .016)
arch.append((block((0, .94, .28), (2.6, .2, .56), k=.02), mul(ROCK, .95)))
arch += skull_prop(0, 2.76, .38, 2.2)
for d in (-1, 1):
    arch.append((curl([(d * .12, 2.96, .42), (d * .3, 3.05, .42), (d * .38, 3.22, .4)], [.05, .032, .003], 8), IRON_H))
make('arch', arch, stone_paint, reach=.16)

beam = [(block((0, 0, 0), (.3, .28, 8.8), k=.008), hexc(0x3c2616))]
for z in (-3.6, -1.2, 1.2, 3.6):
    beam.append((box((0, 0, z), (.34, .32, .1)), IRON))
    for d in (-1, 1): beam.append((ball((d * .175, 0, z), .025, sub=1), IRON_H))
make('beam', beam, reach=.1)

# shackle hanging on a chain
ringpts = [(math.cos(k / 20 * math.tau) * .085, math.sin(k / 20 * math.tau) * .085 - .08, 0) for k in range(21)]
make('shackle', [(tube(ringpts, [.022] * 21, 8), IRON_H), (ball((0, 0, 0), .035, sub=2), IRON)], reach=.06)

# odd stones jutting out of the walls
stones = []
for i in range(5):
    stones.append((block((random.uniform(-.12, .12) + (i % 2) * .2, i * .09 if i < 2 else random.uniform(-.2, .3), 0), (random.uniform(.2, .42), random.uniform(.13, .2), random.uniform(.06, .12)), k=.02), mul(ROCK, random.uniform(.75, 1.1))))
make('stones', stones, stone_paint, reach=.1)
# =============================== export ===============================
tmp = os.path.join(tempfile.gettempdir(), 'hades_models.glb')
bpy.ops.export_scene.gltf(filepath=tmp, export_format='GLB', export_vertex_color='ACTIVE',
                          export_all_vertex_colors=False, export_materials='NONE', export_normals=True,
                          export_texcoords=False, export_yup=True, export_animations=False)
data = open(tmp, 'rb').read()
with open(os.path.join(ROOT, 'models.js'), 'w') as f:
    f.write('// generated by tools/build_models.py - do not edit\nwindow.MODELS_GLB="%s";\n' % base64.b64encode(data).decode())
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in scene.objects)
print('BUILT', len(scene.objects), 'meshes', tris, 'tris', len(data) // 1024, 'KB')
