# Shared toolkit for every model script: shapes, sculpting, materials, texture baking, export. Run through tools/bake.py.
# All coordinates are three.js space (x right, y up, z towards the viewer) unless a name says otherwise.
import bpy, bmesh, math, random, os, sys, time, json, struct, base64, tempfile, gzip
import numpy as np
from mathutils import Quaternion, Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'models')
TMP = tempfile.mkdtemp(prefix='hades_bake_')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
OPT = {'tex': 1.0, 'want': None, 'spp': 1.0, 'jpg': (92, 90, 91)}          # set by bake.py
BUILT = []

def V(x, y, z): return Vector((x, -z, y))          # three -> blender
def T(v): return Vector((v.x, v.z, -v.y))          # blender -> three

# ---------------- colours that remember what they are made of ----------------
class Tint(tuple):
    """an (r, g, b) colour with a material kind: gold, bone, leather..."""
    def __new__(cls, rgb, kind=None):
        t = super().__new__(cls, rgb); t.kind = kind; return t
def hexc(h, kind=None): return Tint(((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255), kind)
def K(kind, h): return hexc(h, kind) if isinstance(h, int) else Tint(h, kind)
def kind_of(c): return getattr(c, 'kind', None)
def mix(a, b, k): return Tint((a[i] + (b[i] - a[i]) * k for i in range(3)), kind_of(a))
def mul(a, k): return Tint((c * k for c in a), kind_of(a))
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def wanted(name): return OPT['want'] is None or name in OPT['want']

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
    bmesh.ops.create_icosphere(bm, subdivisions=min(5, sub + 1), radius=1)
    c = Vector(c)
    verts = [V(*(c + Vector((v.co.x * r * s[0], v.co.y * r * s[1], v.co.z * r * s[2])))) for v in bm.verts]
    bm.verts.index_update()
    faces = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return verts, faces

def box(c, s, rz=0, ry=0, rx=0):
    m = Euler((rx, ry, rz), 'XYZ').to_matrix()
    c = Vector(c)
    vs = [V(*(c + m @ Vector((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2)))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return vs, fs

def cone(a, b, r, n=6):
    return tube([a, b], [r, 0.0015], n)

def lathe(profile, n=20, flute=0.0, flutes=16, c=(0, 0, 0)):
    """profile: list of (radius, y)"""
    n = min(128, n * 2)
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

def loft(fn, rows, n=64):
    """closed skin from fn(t, a): t runs top to bottom, a goes round from the front"""
    vs = [V(*fn(i / rows, k / n * math.tau)) for i in range(rows + 1) for k in range(n)]
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(rows) for k in range(n)]
    fs += [tuple(range(n))[::-1], tuple(range(rows * n, (rows + 1) * n))]
    return vs, fs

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

def facing(prof, n=40):
    """lathe whose axis points at us"""
    vs, fs = lathe(prof, n)
    return [V(T(v).x, T(v).z, T(v).y) for v in vs], [f[::-1] for f in fs]

def hoop(c, r, th, n=48, rx=None, tilt=0.0, sides=8):
    """a round ring lying flat round an upright axis (tilt leans it towards us)"""
    rx = r if rx is None else rx
    ct, st = math.cos(tilt), math.sin(tilt)
    return tube([(c[0] + math.cos(k / n * math.tau) * rx, c[1] + math.sin(k / n * math.tau) * r * st, c[2] + math.sin(k / n * math.tau) * r * ct) for k in range(n + 1)], [th] * (n + 1), sides)

def tipped(parts, rx, ry):
    m = Euler((rx, ry, 0), 'XYZ').to_matrix()
    return [(([V(*(m @ T(v))) for v in vs], fs), col) for (vs, fs), col in parts]

def turned(parts, rx=0, ry=0, rz=0, off=(0, 0, 0), k=1.0):
    m = Euler((rx, ry, rz), 'XYZ').to_matrix(); o = Vector(off)
    return [(([V(*(m @ T(v) * k + o)) for v in vs], fs), col) for (vs, fs), col in parts]

def place(parts, rz=0, off=(0, 0, 0), k=1.0):
    """turn parts around the viewing axis, scale and move them"""
    c, s, o = math.cos(rz) * k, math.sin(rz) * k, Vector(off)
    def go(v):
        p = T(v)
        return V(*(Vector((p.x * c - p.y * s, p.x * s + p.y * c, p.z * k)) + o))
    return [(([go(v) for v in vs], fs), col) for (vs, fs), col in parts]

def spun(geo, a):
    """turn one shape around its own upright axis"""
    vs, fs = geo; c, s = math.cos(a), math.sin(a); out = []
    for v in vs:
        p = T(v); out.append(V(p.x * c + p.z * s, p.y, -p.x * s + p.z * c))
    return out, fs

# ---------------- mesh helpers ----------------
def link_ob(name, me):
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); return ob

def mesh_from(name, parts):
    verts, faces, cols = [], [], []
    for (vs, fs), col in parts:
        off = len(verts); verts += vs
        faces += [tuple(i + off for i in f) for f in fs]
        cols += [col] * len(vs)
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    return me, cols

def evaluate(me, kind, **kw):
    ob = link_ob('tmp', me)
    m = ob.modifiers.new('m', kind)
    for k, v in kw.items(): setattr(m, k, v)
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    bpy.data.objects.remove(ob)
    return out

def fix_normals(me):
    drawn = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', drawn); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update(); face_out(me, drawn.reshape(-1, 3))
AS_DRAWN = set()                        # models whose open sheets already face the right way
def face_out(me, drawn, reach=.2):
    """the game only draws the front of a surface. An open sheet (a petal, one cut of a gem, the lining of a shell) has no inside, so turn it towards the side with more room, or leave it the way it was drawn if both sides are free"""
    n = len(me.polygons); nl = len(me.loops); le = np.empty(nl, np.int32); me.loops.foreach_get('edge_index', le); lt = np.empty(n, np.int32); me.polygons.foreach_get('loop_total', lt); alone = np.bincount(le, minlength=len(me.edges)) == 1
    if not alone.any(): return 0
    lab = pieces(me, np.ones(n, bool)); lp = np.repeat(np.arange(n), lt); loose = np.unique(lab[lp[alone[le]]]); order = np.argsort(lab, kind='stable'); at = np.searchsorted(lab[order], loose); end = np.searchsorted(lab[order], loose, side='right')
    rng = random.Random(5); fs = [tuple(q.vertices) for q in me.polygons]; bvh = BVHTree.FromPolygons([v.co for v in me.vertices], fs); area = np.empty(n, np.float32); me.polygons.foreach_get('area', area); turned_ = 0
    for a, b in zip(at, end):
        sheet = order[a:b]; w = area[sheet]
        if w.sum() < 1e-12: continue
        room = [0, 0]; some = [] if me.name in AS_DRAWN else rng.choices(sheet.tolist(), w.tolist(), k=60) if len(sheet) > 12 else sheet.tolist() * (1 + 12 // len(sheet))
        for f in some:
            f = me.polygons[f]; c, q = f.center.copy(), f.normal.copy()
            for k, s in enumerate((1, -1)):
                for _ in range(6):
                    d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() + q * (s * 1.02)
                    h = bvh.ray_cast(c + q * (s * 2e-4), d.normalized(), reach)[3] if d.length > 1e-3 else None; room[k] += 1 if h is None else h / reach * .5
        even = abs(room[1] - room[0]) <= max(room) * .08 + .5
        if (sum(area[f] * float(np.dot(drawn[f], me.polygons[f].normal)) for f in sheet.tolist()) < 0) if even else room[1] > room[0]:
            turned_ += 1
            for f in sheet.tolist(): me.polygons[f].flip()
    me.update()
    if turned_: print('SAY %s: turned %d of %d open sheets round' % (me.name, turned_, len(loose)), flush=True)
    return turned_

def geo_of(me): return [v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]

def sculpt(parts, voxel, tris, deform=None, rough=0.0, relax=0):
    """fuse overlapping parts into one organic skin, deform it, then reduce it"""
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
            q = deform(p); v.co += V(*q) - V(*p)
    me.update()
    have = len(me.polygons) * 2
    if have > tris: me = evaluate(me, 'DECIMATE', ratio=tris / have)
    me.update()
    return geo_of(me)

def carve(geo, cutters):
    """cut solid shapes out of a solid shape"""
    me, _ = mesh_from('c', [(geo, (1, 1, 1))]); fix_normals(me)
    for g in cutters:
        cm, _ = mesh_from('k', [(g, (1, 1, 1))]); fix_normals(cm)
        ob = link_ob('k', cm)
        me = evaluate(me, 'BOOLEAN', object=ob, operation='DIFFERENCE', solver='EXACT')
        bpy.data.objects.remove(ob)
    return geo_of(me)

def gauss(p, c, r):
    d = (p - Vector(c)).length
    return math.exp(-(d / r) ** 2)

# ---------------- digital clay: signed distance sculpting on a voxel grid ----------------
class Clay:
    """add and carve soft shapes, press creases, then turn the lump into a mesh"""
    def __init__(s, lo, hi, vox):
        s.lo, s.vox = np.array(lo, np.float32), vox
        n = [int(math.ceil((b - a) / vox)) + 1 for a, b in zip(lo, hi)]
        s.ax = [s.lo[i] + np.arange(n[i], dtype=np.float32) * vox for i in range(3)]
        s.D = np.full(n, .2, np.float32)
    def _cut(s, lo, hi):
        sl = []
        for i in range(3):
            a = int(max(0, math.floor((lo[i] - s.lo[i]) / s.vox))); b = int(min(len(s.ax[i]), math.ceil((hi[i] - s.lo[i]) / s.vox) + 1))
            if b <= a: return None
            sl.append(slice(a, b))
        x, y, z = (s.ax[i][sl[i]] for i in range(3))
        return tuple(sl), x[:, None, None], y[None, :, None], z[None, None, :]
    # --- shapes, each gives (box, distance function)
    @staticmethod
    def ell(c, r, rot=None):
        c = np.array(c, np.float32); r = np.array(r if hasattr(r, '__len__') else (r, r, r), np.float32); R = float(max(r))
        M = None if rot is None else np.array(Euler(rot, 'XYZ').to_matrix().transposed(), np.float32)
        def f(x, y, z):
            x, y, z = x - c[0], y - c[1], z - c[2]
            if M is not None: x, y, z = (M[i][0] * x + M[i][1] * y + M[i][2] * z for i in range(3))
            k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + 1e-6
            k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2) + 1e-6
            return k0 * (k0 - 1) / k1
        return c - R, c + R, f
    @staticmethod
    def path(pts, radii, steps=4, squash=None):
        """a limb: a smooth line with a radius at each point. squash=(sx, sy, sz) flattens it around its own line"""
        p, r = spline(pts, radii, steps) if steps > 1 else (pts, radii)
        p = np.array(p, np.float32); r = np.array(r, np.float32); m = float(r.max())
        q = np.array(squash or (1, 1, 1), np.float32)
        def f(x, y, z):
            best = None
            for i in range(len(p) - 1):
                a, ba = p[i], p[i + 1] - p[i]; L = float((ba * ba).sum()) + 1e-12
                h = np.clip(((x - a[0]) * ba[0] + (y - a[1]) * ba[1] + (z - a[2]) * ba[2]) / L, 0, 1)
                d = np.sqrt(((x - a[0] - h * ba[0]) / q[0]) ** 2 + ((y - a[1] - h * ba[1]) / q[1]) ** 2 + ((z - a[2] - h * ba[2]) / q[2]) ** 2) - (r[i] + (r[i + 1] - r[i]) * h)
                best = d if best is None else np.minimum(best, d)
            return best * float(q.min())
        return p.min(0) - m, p.max(0) + m, f
    @staticmethod
    def slab(c, half, rnd=.01, rot=None):
        c = np.array(c, np.float32); h = np.array(half, np.float32) - rnd; R = float(np.linalg.norm(half))
        M = None if rot is None else np.array(Euler(rot, 'XYZ').to_matrix().transposed(), np.float32)
        def f(x, y, z):
            x, y, z = x - c[0], y - c[1], z - c[2]
            if M is not None: x, y, z = (M[i][0] * x + M[i][1] * y + M[i][2] * z for i in range(3))
            a, b, d = np.abs(x) - h[0], np.abs(y) - h[1], np.abs(z) - h[2]
            return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2 + np.maximum(d, 0) ** 2) + np.minimum(np.maximum(a, np.maximum(b, d)), 0) - rnd
        return c - R, c + R, f
    @staticmethod
    def field(lo, hi, f): return np.array(lo, np.float32), np.array(hi, np.float32), f
    # --- brushes
    def add(s, shape, k=.01):
        lo, hi, f = shape; c = s._cut(lo - k * 1.5 - s.vox * 4, hi + k * 1.5 + s.vox * 4)
        if c is None: return s
        sl, x, y, z = c; d = f(x, y, z).astype(np.float32); D = s.D[sl]
        h = np.clip(.5 + .5 * (D - d) / k, 0, 1); s.D[sl] = D + (d - D) * h - k * h * (1 - h); return s
    def cut(s, shape, k=.006):
        lo, hi, f = shape; c = s._cut(lo - k * 1.5 - s.vox * 4, hi + k * 1.5 + s.vox * 4)
        if c is None: return s
        sl, x, y, z = c; d = -f(x, y, z).astype(np.float32); D = s.D[sl]
        h = np.clip(.5 + .5 * (d - D) / k, 0, 1); s.D[sl] = D + (d - D) * h + k * h * (1 - h); return s
    def push(s, c, r, amt, rot=None):
        """swell (amt > 0) or dent (amt < 0) a soft spot"""
        c = np.array(c, np.float32); r = np.array(r if hasattr(r, '__len__') else (r, r, r), np.float32); R = float(max(r)) * 2.4
        M = None if rot is None else np.array(Euler(rot, 'XYZ').to_matrix().transposed(), np.float32)
        q = s._cut(c - R, c + R)
        if q is None: return s
        sl, x, y, z = q; x, y, z = x - c[0], y - c[1], z - c[2]
        if M is not None: x, y, z = (M[i][0] * x + M[i][1] * y + M[i][2] * z for i in range(3))
        s.D[sl] -= amt * np.exp(-((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)); return s
    def line(s, pts, width, amt, steps=4, taper=True):
        """draw a crease (amt < 0) or a raised vein (amt > 0) along a curve"""
        p, _ = spline(pts, [1] * len(pts), steps); p = np.array(p, np.float32); m = width * 3
        c = s._cut(p.min(0) - m, p.max(0) + m)
        if c is None: return s
        sl, x, y, z = c; best = None; along = None; N = len(p) - 1
        for i in range(N):
            a, ba = p[i], p[i + 1] - p[i]; L = float((ba * ba).sum()) + 1e-12
            h = np.clip(((x - a[0]) * ba[0] + (y - a[1]) * ba[1] + (z - a[2]) * ba[2]) / L, 0, 1)
            d = (x - a[0] - h * ba[0]) ** 2 + (y - a[1] - h * ba[1]) ** 2 + (z - a[2] - h * ba[2]) ** 2
            if best is None: best, along = d, (i + h) / N
            else: near = d < best; along = np.where(near, (i + h) / N, along); best = np.where(near, d, best)
        w = np.sin(np.pi * np.clip(along, .02, .98)) ** .6 if taper else 1.0
        s.D[sl] -= amt * w * np.exp(-best / width ** 2); return s
    def hug(s, p):
        """lay a curve onto the surface"""
        p = np.array(p, np.float32); e = s.vox * 1.5; lo, hi = s.lo + e * 2, s.lo + (np.array(s.D.shape) - 1) * s.vox - e * 2
        for _ in range(6):
            g = np.stack([s.at(p + np.eye(3, dtype=np.float32)[a] * e) - s.at(p - np.eye(3, dtype=np.float32)[a] * e) for a in range(3)], 1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; p = np.clip(p - g * np.clip(s.at(p), -.02, .02)[:, None] * .8, lo, hi).astype(np.float32)
        return p
    def crease(s, pts, width, depth, bank=.4, steps=7, wob=.0):
        """a skin fold: a sharp valley with a swollen bank on each side"""
        p, _ = spline(pts, [1] * len(pts), steps); p = np.array(p, np.float32); m = width * 5
        if wob: k = np.arange(len(p)); p[:, 1] += wob * np.sin(k * 1.3 + p[0, 0] * 90 + p[0, 1] * 70) * np.sin(np.pi * k / max(1, len(p) - 1)); p[:, 0] += wob * .6 * np.sin(k * .9 + p[0, 1] * 120) * np.sin(np.pi * k / max(1, len(p) - 1))
        p = s.hug(p); c = s._cut(p.min(0) - m, p.max(0) + m)
        if c is None: return s
        sl, x, y, z = c; best = None; along = None; N = len(p) - 1
        for i in range(N):
            a, ba = p[i], p[i + 1] - p[i]; L = float((ba * ba).sum()) + 1e-12; h = np.clip(((x - a[0]) * ba[0] + (y - a[1]) * ba[1] + (z - a[2]) * ba[2]) / L, 0, 1); d = (x - a[0] - h * ba[0]) ** 2 + (y - a[1] - h * ba[1]) ** 2 + (z - a[2] - h * ba[2]) ** 2
            if best is None: best, along = d, (i + h) / N
            else: near = d < best; along = np.where(near, (i + h) / N, along); best = np.where(near, d, best)
        w = np.sin(np.pi * np.clip(along, .02, .98)) ** .7; r = np.sqrt(best) / width
        s.D[sl] += depth * w * (np.exp(-r * 1.25) - bank * np.exp(-((r - 1.9) / 1.05) ** 2)); return s
    def rough(s, size, amt, seed=1, octaves=3):
        """uneven surface: soft noise with lumps of the given size"""
        s.D -= amt * cloud_noise(s.D.shape, s.vox / size, seed, octaves); return s
    def soften(s, n=1):
        for _ in range(n):
            for a in range(3): s.D[tuple(slice(1, -1) if i == a else slice(None) for i in range(3))] = (.25 * np.roll(s.D, 1, a) + .5 * s.D + .25 * np.roll(s.D, -1, a))[tuple(slice(1, -1) if i == a else slice(None) for i in range(3))]
        return s
    def at(s, P):
        """clay thickness at points (N, 3): below zero is inside"""
        q = (np.asarray(P, np.float32) - s.lo) / s.vox; n = np.array(s.D.shape)
        i = np.clip(np.floor(q).astype(int), 0, n - 2); f = np.clip(q - i, 0, 1); out = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): out = out + s.D[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
        return out
    def snap(s, p, d=(0, 0, 1), far=.3, lift=0.0):
        """slide a point along d until it lies on the surface"""
        p, d = np.array(p, np.float32), np.array(d, np.float32); d /= np.linalg.norm(d)
        t = np.linspace(-far, far, 400, dtype=np.float32); v = s.at(p + d * t[:, None]); inside = np.where(v < 0)[0]
        return tuple(p + d * ((t[inside[-1]] if len(inside) else 0) + lift))
    def mesh(s):
        import openvdb
        w = s.vox * 3
        g = openvdb.FloatGrid(w); g.copyFromArray(np.clip(s.D, -w, w), tolerance=1e-7)
        g.transform = openvdb.createLinearTransform(voxelSize=s.vox)
        pts, tris, quads = g.convertToPolygons(0.0, 0.0)
        pts = np.asarray(pts, np.float32) + s.lo
        me = bpy.data.meshes.new('clay')
        b = np.stack([pts[:, 0], -pts[:, 2], pts[:, 1]], 1)
        me.from_pydata(b.tolist(), [], np.asarray(quads).tolist() + np.asarray(tris).tolist()); me.update(); fix_normals(me)
        return me

def cloud_noise(shape, freq, seed=1, octaves=3):
    """soft 3d noise, about -1 to 1, on a whole grid"""
    rng = np.random.default_rng(seed); out = np.zeros(shape, np.float32); a = 1.0; tot = 0
    for o in range(octaves):
        n = [max(2, int(math.ceil(k * freq)) + 3) for k in shape]
        g = rng.uniform(-1, 1, n).astype(np.float32)
        for ax in range(3):
            q = np.arange(shape[ax], dtype=np.float32) * freq; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f)
            i = np.clip(i, 0, n[ax] - 2); sh = [1, 1, 1]; sh[ax] = -1
            g = np.take(g, i, ax) * (1 - f).reshape(sh) + np.take(g, i + 1, ax) * f.reshape(sh)
        out += g * a; tot += a; a *= .5; freq *= 2
    return out / tot * 1.6

def thin(me, tris):
    """fewer triangles, same shape"""
    have = sum(len(p.vertices) - 2 for p in me.polygons)
    return evaluate(me, 'DECIMATE', ratio=tris / have) if have > tris else me

def fractures(P, N, roots, seed=1, step=.006):
    """cracks that run over a surface like lightning. roots: (start, way, length, half width, heat). Gives every point (distance in crack widths, heat, 0)"""
    from mathutils import kdtree
    rng = random.Random(seed); skin = kdtree.KDTree(len(P[::12])); [skin.insert(p, i * 12) for i, p in enumerate(P[::12].tolist())]; skin.balance(); dots = []
    def run(p, way, L_, w, heat, deep):
        d, s, last = way.normalized(), 0.0, None; home = d.copy(); turn = 0.0
        while s < L_:
            co, i, _ = skin.find(p); n = Vector(N[i].tolist()); p = p - n * (p - co).dot(n); u = s / L_; now = (p.copy(), w * ((1 - u) ** .6 + .10), heat * (1 - u ** 1.6))
            if last: dots.extend((last[0].lerp(now[0], k / 5), last[1] + (now[1] - last[1]) * k / 5, last[2] + (now[2] - last[2]) * k / 5) for k in range(5))
            last = now
            if deep < 3 and .06 < u < .9 and rng.random() < .10: a = rng.choice((-1, 1)) * rng.uniform(.55, 1.05); run(p.copy(), Quaternion(n, a) @ d, (L_ - s) * rng.uniform(.35, .70), w * (1 - u) ** .5 * .66, heat * (1 - u) * .95, deep + 1)
            turn = rng.gauss(0, .07) + (rng.choice((-1, 1)) * rng.uniform(.45, 1.0) if rng.random() < .20 else 0); d = Quaternion(n, turn) @ (d + home * .10);      # skin splits straight, then kinks
            d = (d - n * d.dot(n)).normalized(); p = p + d * step; s += step
    for a, way, L_, w, heat in roots: run(Vector(a), Vector(way), L_, w, heat, 0)
    tree = kdtree.KDTree(len(dots)); [tree.insert(q[0], i) for i, q in enumerate(dots)]; tree.balance(); out = np.zeros((len(P), 3), np.float32); out[:, 0] = 9; cell = .05; D = np.array([tuple(q[0]) for q in dots]); key = lambda K_: (K_ @ np.array([1, 1000, 1000000])).astype(np.int64); G_ = np.floor(D / cell).astype(np.int64)
    busy = np.unique(np.concatenate([key(G_ + np.array((x, y, z))) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)])); pick = np.where(np.isin(key(np.floor(P / cell).astype(np.int64)), busy))[0]
    for i, p in zip(pick.tolist(), P[pick].tolist()): _, k, d = tree.find(p); out[i, 0] = min(9, d / dots[k][1]); out[i, 1] = dots[k][2]
    print('SAY cracks', len(dots), 'dots, near', len(pick), 'of', len(P), flush=True); return out
def verts_np(me):
    a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3)
    return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)                    # three space
def normals_np(me):
    a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('normal', a); a = a.reshape(-1, 3)
    return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)

# ---------------- procedural materials, one per kind ----------------
class S:
    """a number inside a material, so formulas can be written as formulas"""
    def __init__(s, g, k): s.g, s.k = g, k
    def __add__(s, o): return s.g.m('ADD', s, o)
    __radd__ = __add__
    def __sub__(s, o): return s.g.m('SUBTRACT', s, o)
    def __rsub__(s, o): return s.g.m('SUBTRACT', o, s)
    def __mul__(s, o): return s.g.m('MULTIPLY', s, o)
    __rmul__ = __mul__
    def __truediv__(s, o): return s.g.m('DIVIDE', s, o)
    def __neg__(s): return s.g.m('MULTIPLY', s, -1.0)
    def __pow__(s, o): return s.g.m('POWER', s, o)

class NG:
    def __init__(s, name):
        s.mat = bpy.data.materials.new(name); s.mat.use_nodes = True; s.t = s.mat.node_tree; s.t.nodes.clear(); s.cache = {}
    def new(s, typ, **props):
        n = s.t.nodes.new(typ)
        for k, v in props.items(): setattr(n, k, v)
        return n
    def put(s, sock, v):
        if isinstance(v, S): s.t.links.new(v.k, sock)
        elif isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif hasattr(v, '__len__') and len(v) == 3 and sock.type == 'RGBA': sock.default_value = (*v, 1)
        else: sock.default_value = v
    def m(s, op, a, b=None, c=None, sat=False):
        n = s.new('ShaderNodeMath', operation=op, use_clamp=sat)
        for i, v in enumerate((a, b, c)):
            if v is not None: s.put(n.inputs[i], v)
        return S(s, n.outputs[0])
    def sat(s, a): return s.m('ADD', a, 0.0, sat=True)
    def lo(s, a, b): return s.m('MINIMUM', a, b)
    def hi(s, a, b): return s.m('MAXIMUM', a, b)
    def abs(s, a): return s.m('ABSOLUTE', a)
    def sin(s, a): return s.m('SINE', a)
    def ramp(s, x, a, b, lo=0.0, hi=1.0, smooth=True):
        n = s.new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR', clamp=True)
        for nm, v in zip(('Value', 'From Min', 'From Max', 'To Min', 'To Max'), (x, a, b, lo, hi)): s.put(n.inputs[nm], v)
        return S(s, n.outputs[0])
    def vm(s, op, a, b=None, scale=None):
        n = s.new('ShaderNodeVectorMath', operation=op); s.put(n.inputs[0], a)
        if b is not None: s.put(n.inputs[1], b)
        if scale is not None: s.put(n.inputs['Scale'], scale)
        return n
    def mulv(s, a, b): return s.vm('MULTIPLY', a, b).outputs[0]
    def addv(s, a, b): return s.vm('ADD', a, b).outputs[0]
    def scale(s, a, k): return s.vm('SCALE', a, scale=k).outputs[0]
    def sep(s, v):
        n = s.new('ShaderNodeSeparateXYZ'); s.put(n.inputs[0], v); return [S(s, o) for o in n.outputs]
    def comb(s, x, y, z):
        n = s.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)): s.put(n.inputs[i], v)
        return n.outputs[0]
    def noise(s, v, scale, detail=4.0, rough=.55, dist=0.0):
        n = s.new('ShaderNodeTexNoise'); s.put(n.inputs['Vector'], v)
        for k, x in (('Scale', scale), ('Detail', detail), ('Roughness', rough), ('Distortion', dist)): s.put(n.inputs[k], x)
        return S(s, n.outputs[0])
    def noise3(s, v, scale, detail=2.0):
        n = s.new('ShaderNodeTexNoise'); s.put(n.inputs['Vector'], v); s.put(n.inputs['Scale'], scale); s.put(n.inputs['Detail'], detail)
        return s.addv(n.outputs[1], (-.5, -.5, -.5))
    def vor(s, v, scale, feature='F1', rand=1.0, out=0):
        n = s.new('ShaderNodeTexVoronoi', feature=feature); s.put(n.inputs['Vector'], v); s.put(n.inputs['Scale'], scale); s.put(n.inputs['Randomness'], rand)
        return S(s, n.outputs[out]) if out == 0 else n.outputs[out]
    def mix(s, f, a, b):
        n = s.new('ShaderNodeMix', data_type='RGBA', clamp_factor=True); s.put(n.inputs[0], f)
        for i, v in ((6, a), (7, b)): s.put(n.inputs[i], v)
        return n.outputs[2]
    def lin(s, h):
        """hex colour, linear light"""
        c = h if isinstance(h, tuple) else hexc(h); return tuple(x ** 2.2 for x in c)
    def attr(s, name):
        if name not in s.cache: s.cache[name] = s.new('ShaderNodeAttribute', attribute_name=name)
        return s.cache[name]
    def once(s, key, f):
        if key not in s.cache: s.cache[key] = f()
        return s.cache[key]
    # things every recipe needs
    @property
    def tint(s): return s.once('tint', lambda: s._gamma(s.attr('Tint').outputs['Color']))
    def _gamma(s, c):
        n = s.new('ShaderNodeGamma'); s.put(n.inputs[0], c); n.inputs[1].default_value = 2.2; return n.outputs[0]
    @property
    def P(s): return s.once('P', lambda: s.addv(s.mulv(s.new('ShaderNodeTexCoord').outputs['Object'], (s.fs, s.fs, s.fs)), s.scale((3.7, 9.1, 5.3), s.part)))
    @property
    def G(s): return s.once('G', lambda: s.addv(s.mulv(s.attr('Grain').outputs['Vector'], (s.fs, s.fs, s.fs)), s.scale((31.7, 0, 0), s.part)))
    @property
    def part(s): return s.once('part', lambda: s.sep(s.attr('Part').outputs['Vector'])[0])
    @property
    def along(s): return s.once('along', lambda: s.sep(s.attr('Part').outputs['Vector'])[1])
    def ao(s, d, n=8):
        def f():
            q = s.new('ShaderNodeAmbientOcclusion', samples=n, only_local=True); q.inputs['Distance'].default_value = d / s.fs; return S(s, q.outputs['AO'])
        return s.once('ao%g' % d, f)
    @property
    def cav(s): return s.once('cav', lambda: s.ramp(s.ao(.045), .82, .38))                 # 1 in the crevices
    @property
    def bev(s):
        def f():
            q = s.new('ShaderNodeBevel', samples=8); q.inputs['Radius'].default_value = s.round / s.fs; return q.outputs[0]
        return s.once('bev', f)
    @property
    def edge(s):                                                                             # 1 on worn corners
        def f():
            q = s.new('ShaderNodeBevel', samples=8); q.inputs['Radius'].default_value = .009 / s.fs
            d = S(s, s.vm('DOT_PRODUCT', q.outputs[0], s.new('ShaderNodeNewGeometry').outputs['Normal']).outputs['Value'])
            return s.ramp(1 - d, .015, .16) * s.ramp(s.ao(.045), .55, .85)
        return s.once('edge', f)
    def scratches(s, v, dens=1.0):
        """a few thin straight scratches in several directions"""
        tot = None
        for i, (rx, ry) in enumerate(((.3, .5), (1.4, -.4), (-.8, 1.9))):
            n = s.new('ShaderNodeVectorRotate', rotation_type='EULER_XYZ'); s.put(n.inputs['Vector'], v); n.inputs['Rotation'].default_value = (rx, ry, i * 1.1)
            a = s.noise(s.mulv(n.outputs[0], (7, 190, 190)), 1.0, 1.0); b = s.ramp(s.noise(n.outputs[0], 13, 1), .5, .62)
            k = s.ramp(s.abs(a - .5), .012 * dens, .002) * b; tot = k if tot is None else s.hi(tot, k)
        return tot

KINDS = {}
def kind(*names, **opts):
    def deco(f):
        for n in names: KINDS[n] = (f, opts)
        return f
    return deco

def _metal(g, rough=.28, dirt=0x1c1208, dirty=.9, patina=0, patcol=(0x3f7f68, 0x74b094), rust=0, dents=1.0, scr=1.0, wear=1.5, pits=0.0, metal=1.0):
    P = g.P; n1 = g.noise(P, 7, 3); n2 = g.noise(P, 48, 5, .62); n3 = g.noise(P, 210, 3)
    s = g.scratches(P, scr); c = g.scale(g.tint, .72 + .5 * n1 + (n2 - .5) * .35)
    c = g.mix(g.edge * .75, c, g.scale(g.tint, wear)); c = g.mix(s * .35 * scr, c, g.scale(g.tint, wear * .95))
    r = rough + (n2 - .5) * .34 + (n1 - .5) * .2 + s * .12 - g.edge * .08; M = metal
    h = (g.noise(P, 16, 2) - .5) * (.0042 * dents) + (n2 - .5) * .0011 + (n3 - .5) * .00022 - s * .00035
    d = g.sat((g.cav * 1.25 + (n2 - .56) * 1.1 + (n1 - .6) * .5) * dirty)
    c = g.mix(d * .88, c, g.lin(dirt)); r = r + d * .5; M = M - d * .75
    if pits:
        q = g.ramp(g.vor(P, 95), .28, .05) * g.ramp(n1, .4, .62) * pits; c = g.mix(q * .7, c, g.lin(dirt)); h = h - q * .0012; r = r + q * .3
    if patina:
        q = g.ramp(g.noise(P, 9, 8, .68) + g.cav * .5 - g.edge * .4, .62 - .16 * patina, .78 - .16 * patina)
        c = g.mix(q, c, g.mix(n2, g.lin(patcol[0]), g.lin(patcol[1]))); M = M * (1 - q); r = r + q * .55; h = h + q * (n3 - .3) * .0014
    if rust:
        q = g.ramp(g.noise(P, 8, 9, .7) + g.cav * .3 - g.edge * .25, .66 - .2 * rust, .78 - .2 * rust)
        c = g.mix(q, c, g.mix(g.noise(P, 70, 4), g.lin(0x35160a), g.lin(0x9a4a1c))); M = M * (1 - q); r = r + q * .5; h = h + q * (g.noise(P, 130, 4) - .35) * .0028
    return c, r, M, h

@kind('gold', round=.004)
def _(g): return _metal(g, .24, 0x2a1604, .8, wear=1.3)
@kind('oldgold', round=.004)
def _(g): return _metal(g, .34, 0x1a0e04, 1.1, dents=1.4, wear=1.45)
@kind('bronze', round=.004)
def _(g): return _metal(g, .34, 0x1c1006, 1.0, patina=.55, wear=1.6)
@kind('verdigris', round=.004)
def _(g): return _metal(g, .4, 0x14140c, 1.0, patina=1.25, wear=1.6)
@kind('iron', round=.004)
def _(g): return _metal(g, .44, 0x0c0a08, 1.0, rust=.7, pits=1.0, dents=1.5, wear=2.3)
@kind('blackiron', round=.004)
def _(g): return _metal(g, .36, 0x070707, 1.0, rust=.25, pits=.8, dents=1.6, wear=3.2)
@kind('steel', round=.0035)
def _(g): return _metal(g, .24, 0x14100c, .9, rust=.22, scr=1.4, wear=1.25)
@kind('silver', round=.0035)
def _(g): return _metal(g, .22, 0x0e1014, 1.15, scr=1.2, wear=1.2)

@kind('bone', round=.003)
def _(g):
    P = g.P; n1 = g.noise(P, 9, 5); n2 = g.noise(P, 55, 5, .6); w = g.addv(P, g.scale(g.noise3(P, 14), .035))
    crack = g.ramp(g.vor(w, 15, 'DISTANCE_TO_EDGE'), .02, .003) * g.ramp(g.noise(P, 8, 2), .52, .64)
    pore = g.ramp(g.vor(P, 150), .3, .08) * g.ramp(n1, .45, .6)
    c = g.scale(g.tint, .74 + .5 * n1); c = g.mix(g.ramp(n2 + (n1 - .5), .45, .85) * .5, c, g.mulv(g.tint, (.78, .58, .36)))
    c = g.mix(g.cav * .85, c, g.lin(0x2a180a)); c = g.mix(crack * .8, c, g.lin(0x1c1008)); c = g.mix(pore * .45, c, g.lin(0x3a2614)); c = g.mix(g.edge * .4, c, g.scale(g.tint, 1.25))
    return c, .46 + n2 * .26 + g.cav * .25, 0.0, (g.noise(P, 24, 3) - .5) * .0028 + (n2 - .5) * .0009 - crack * .0016 - pore * .0008

def _rock(g, amp=1.0, cracks=1.0, lichen=0.0, grainy=1.0):
    P = g.P; n1 = g.noise(P, 5, 6, .6); n2 = g.noise(P, 34, 8, .66); n3 = g.noise(P, 190, 3); w = g.addv(P, g.scale(g.noise3(P, 9), .06))
    crack = g.ramp(g.vor(w, 7, 'DISTANCE_TO_EDGE'), .022, .004) * g.ramp(g.noise(P, 5, 2), .5, .6) * cracks; n4 = g.noise(P, 85, 5, .6); x, y, z = g.sep(w); tool = g.sin((x * .7 + y * .5 + z * .6) * 330 + n1 * 26) * g.ramp(g.noise(P, 6, 3), .48, .64)
    pit = g.ramp(g.vor(P, 62), .3, .1) * g.ramp(n1, .44, .56)
    c = g.scale(g.tint, .42 + .75 * n1 + (n2 - .5) * 1.1 + (n4 - .5) * .7 + tool * .05); c = g.mix(g.ramp(n3, .62, .72) * .35 * grainy, c, g.scale(g.tint, 1.7)); c = g.mix(g.ramp(n3, .38, .3) * .45 * grainy, c, g.scale(g.tint, .35))
    c = g.mix(g.edge * .6, c, g.scale(g.tint, 1.55)); c = g.mix(g.cav * .8, c, g.lin(0x0c0907)); c = g.mix(crack * .85, c, g.lin(0x080605)); c = g.mix(pit * .5, c, g.lin(0x100c09))
    if lichen:
        q = g.ramp(g.noise(P, 6, 8, .7) + (g.noise(P, 60, 3) - .5) * .5, .62, .74) * lichen; c = g.mix(q * .8, c, g.mix(n2, g.lin(0x26301a), g.lin(0x55662e)))
    return c, .86 + (n2 - .5) * .2, 0.0, ((g.noise(P, 13, 8, .62) - .5) * .017 + (n2 - .5) * .0078 + (n4 - .5) * .0030 + (n3 - .5) * .0010 + tool * .0006 - crack * .005 - pit * .0032) * amp
@kind('stone', round=.006)
def _(g): return _rock(g)
@kind('moon', round=.001)
def _(g):
    P = g.P; n1 = g.noise(P, 26, 6, .6); n2 = g.noise(P, 170, 5, .6); c = g.scale(g.tint, .50 + .52 * n1 + (n2 - .5) * .42); h = (n1 - .5) * .0014 + (n2 - .5) * .0010
    for s, deep, off in ((44, .0030, 0.0), (96, .0017, 3.1), (215, .0008, 7.7)):                 # craters in three sizes: a bowl with a raised rim
        v = g.addv(P, (off, off * .7, off * 1.3)); r1, r2, _r = g.sep(g.vor(v, s, out=1)); q = g.vor(v, s) * ((.13 + .20 * r1) ** -1.0); on = g.ramp(r2, .30, .36); bowl = g.ramp(q, 1.0, .35) * on; rim = g.ramp(g.abs(q - 1.08), .30, .0) * on
        c = g.mix(bowl * .42, c, g.scale(g.tint, .30)); c = g.mix(rim * .40, c, g.scale(g.tint, 1.25)); h = h + (rim * .38 - bowl) * deep
    c = g.mix(g.cav * .55, c, g.scale(g.tint, .16)); c = g.mix(g.edge * .35, c, g.scale(g.tint, 1.4)); return c, .90, 0.0, h
@kind('mossy', round=.006)
def _(g): return _rock(g, lichen=1.0)
@kind('dirt', round=.004)
def _(g): return _rock(g, 1.4, 0, 0, 1.4)
@kind('marble', round=.004)
def _(g):
    P = g.P; w = g.addv(P, g.scale(g.noise3(P, 4.5, 5), .30)); n1 = g.noise(P, 5, 6); n2 = g.noise(P, 60, 6, .65); cl = g.ramp(g.noise(w, 3.2, 7, .6), .40, .72)
    v1 = g.ramp(g.abs(g.noise(w, 4.6, 7, .62) - .5), .013, .001) * g.ramp(g.noise(P, 4, 2), .42, .58); v2 = g.ramp(g.abs(g.noise(g.addv(w, (4.1, 7.2, 1.7)), 10.5, 7, .62) - .5), .016, .002) * g.ramp(n1, .46, .62)
    c = g.scale(g.tint, .80 + .28 * n1); c = g.mix(cl * .30, c, g.mulv(g.tint, (.66, .68, .72))); c = g.mix(v2 * .45, c, g.scale(g.tint, .40)); c = g.mix(v1 * .75, c, g.mulv(g.tint, (.34, .30, .27))); c = g.mix(g.ramp(n2, .58, .74) * .28, c, g.mulv(g.tint, (.66, .56, .42)))
    c = g.mix(g.cav * .85, c, g.lin(0x1a1410)); c = g.mix(g.edge * .5, c, g.scale(g.tint, 1.3)); return c, .34 + (n2 - .4) * .35 + g.cav * .35 - cl * .05, 0.0, (g.noise(P, 20, 6) - .5) * .0032 + (n2 - .5) * .0011 - v1 * .0007

@kind('wood', round=.003)
def _(g):
    x, y, z = g.sep(g.G); G = g.G; warp = g.noise(g.mulv(G, (5, 24, 24)), 1, 2)
    fib = g.noise(g.mulv(G, (7, 210, 210)), 1, 4, .6); ringv = g.sin(g.vm('LENGTH', g.comb(0.0, y, z)).outputs['Value'] and S(g, g.vm('LENGTH', g.comb(0.0, y, z)).outputs['Value']) * 520 + warp * 16) * .5 + .5
    split = g.ramp(g.abs(g.noise(g.mulv(G, (4, 95, 95)), 1, 2) - .5), .016, .002)
    c = g.scale(g.tint, .42 + .75 * fib + .3 * ringv); c = g.mix(split * .8, c, g.scale(g.tint, .12)); c = g.mix(g.cav * .75, c, g.lin(0x100804)); c = g.mix(g.edge * .5, c, g.scale(g.tint, 1.7))
    return c, .62 + (fib - .5) * .3, 0.0, (fib - .5) * .0016 + ringv * .0005 - split * .0018 + (g.noise(g.P, 20, 2) - .5) * .002

@kind('leather', round=.0025)
def _(g):
    P = g.P; n1 = g.noise(P, 9, 4); n2 = g.noise(P, 60, 4); cell = g.vor(g.addv(P, g.scale(g.noise3(P, 60), .006)), 215, 'DISTANCE_TO_EDGE'); wear = g.ramp(g.noise(P, 14, 4, .6), .52, .70)
    peb = g.ramp(cell, .0, .24); fold = g.noise(g.mulv(g.G, (46, 12, 12)), 1, 3, .5, .6); crease = g.ramp(g.abs(fold - .5), .03, .004) * g.ramp(n1, .42, .6)
    c = g.scale(g.tint, .66 + .46 * n1 + .22 * n2); c = g.mix((1 - peb) * .34, c, g.scale(g.tint, .52)); c = g.mix(wear * .30, c, g.scale(g.tint, 1.35)); c = g.mix(crease * .24, c, g.scale(g.tint, .42)); c = g.mix(g.cav * .8, c, g.lin(0x120803)); c = g.mix(g.edge * .8, c, g.scale(g.tint, 1.8))
    return c, .46 + n2 * .22 + crease * .15 - wear * .10, 0.0, peb * .00045 + (fold - .5) * .0022 - crease * .0006 + (g.noise(P, 26, 2) - .5) * .002

@kind('cloth', round=.002)
def _(g):
    x, y, z = g.sep(g.G); P = g.P; n1 = g.noise(P, 7, 5); wv = g.noise(P, 130, 2)
    a = g.sin(x * 900) ; b = g.sin((y + z * .6) * 900); weave = a * b * .5 + .5
    c = g.scale(g.tint, .55 + .6 * n1 + .22 * weave); c = g.mix(g.cav * .75, c, g.scale(g.tint, .1)); c = g.mix(g.edge * .35, c, g.scale(g.tint, 1.7))
    return c, .93, 0.0, weave * .0007 + (wv - .5) * .0008 + (g.noise(P, 12, 3) - .5) * .004
@kind('velvet', round=.002)
def _(g):
    P = g.P; n1 = g.noise(P, 8, 4); n2 = g.noise(g.mulv(P, (60, 60, 60)), 1, 3); c = g.scale(g.tint, .5 + .7 * n1 + .25 * n2); c = g.mix(g.cav * .85, c, g.scale(g.tint, .08)); c = g.mix(g.edge * .5, c, g.scale(g.tint, 2.2))
    return c, .88, 0.0, (n2 - .5) * .0012 + (g.noise(P, 14, 3) - .5) * .005

@kind('hair', round=.001)
def _(g):
    G = g.G; a = g.noise(g.mulv(G, (3.2, 330, 330)), 1, 3, .6); b = g.noise(g.mulv(G, (2.2, 95, 95)), 1, 2)
    st = a * .6 + b * .4; c = g.scale(g.tint, .25 + 1.35 * g.ramp(st, .28, .74)); c = g.mix(g.cav * .8, c, g.scale(g.tint, .08)); c = g.mix(g.ramp(g.along, .55, 1.0) * .3, c, g.scale(g.tint, 1.6))
    return c, .36 + (1 - st) * .4, 0.0, (a - .5) * .0032 + (b - .5) * .0062

@kind('feather', round=.001)
def _(g):
    x, y, z = g.sep(g.G); ay = g.abs(y); s = x - ay * 1.15; barb = g.sin(s * 1500) * .5 + .5
    split = g.ramp(g.abs(g.noise(g.comb(s * 30, g.part * 17, y * 3), 1, 1) - .5), .012, .002) * g.ramp(ay, .003, .010)
    soft = g.noise(g.comb(s * 90, y * 8, g.part * 5), 1, 3); q = g.ramp(ay, .0016, .0006)
    c = g.scale(g.tint, .74 + .30 * soft + .12 * barb); c = g.mix(g.ramp(g.along, .6, 1) * .22, c, g.scale(g.tint, .62)); c = g.mix(split * .6, c, g.scale(g.tint, .36)); c = g.mix(q * .6, c, g.scale(g.tint, 1.3)); c = g.mix(g.cav * .72, c, g.mulv(g.tint, (.20, .18, .19)))
    return c, .62, 0.0, barb * .0005 - split * .0016 + q * .0011 + (soft - .5) * .0012

@kind('goldfeather', round=.001)
def _(g):
    x, y, z = g.sep(g.G); ay = g.abs(y); s = x - ay * 1.15; barb = g.sin(s * 1100) * .5 + .5; q = g.ramp(ay, .0016, .0006); n = g.noise(g.P, 40, 4)
    split = g.ramp(g.abs(g.noise(g.comb(s * 34, g.part * 17, y * 3), 1, 1) - .5), .022, .004) * g.ramp(ay, .002, .007)
    c = g.scale(g.tint, .7 + .3 * barb + (n - .5) * .4); c = g.mix(split * .85, c, g.lin(0x1c0e02)); c = g.mix(g.cav * .85, c, g.lin(0x1c0e02)); c = g.mix(g.edge * .6, c, g.scale(g.tint, 1.4))
    return c, .3 + n * .2 + g.cav * .3, 1.0 - g.cav * .6, barb * .0008 - split * .0018 + q * .0012

@kind('horn', round=.002)
def _(g):
    x, y, z = g.sep(g.G); n = g.noise(g.P, 30, 4); fib = g.noise(g.mulv(g.G, (5, 160, 160)), 1, 3); rg = g.sin(x * 330 + n * 7) * .5 + .5
    c = g.scale(g.tint, .5 + .55 * fib + .25 * rg); c = g.mix(g.ramp(g.along, .45, 1) * .7, c, g.scale(g.tint, .2)); c = g.mix(g.cav * .8, c, g.lin(0x0a0604)); c = g.mix(g.edge * .4, c, g.scale(g.tint, 1.6))
    return c, .3 + fib * .3, 0.0, rg * .0009 + (fib - .5) * .0012 + (n - .5) * .001

@kind('clay', round=.003)
def _(g):
    P = g.P; x, y, z = g.sep(P); n1 = g.noise(P, 9, 5); n2 = g.noise(P, 85, 4); wheel = g.sin(z * 620 + n1 * 5) * .5 + .5; pit = g.ramp(g.vor(P, 90), .22, .08) * g.ramp(n1, .5, .62)
    c = g.scale(g.tint, .66 + .5 * n1 + (n2 - .5) * .35); c = g.mix(pit * .7, c, g.scale(g.tint, .3)); c = g.mix(g.cav * .75, c, g.lin(0x160a05)); c = g.mix(g.edge * .55, c, g.scale(g.tint, 1.5))
    return c, .62 + n2 * .2, 0.0, wheel * .0004 + (n2 - .5) * .0009 - pit * .0016 + (g.noise(P, 18, 2) - .5) * .002
@kind('glaze', round=.003)
def _(g):
    P = g.P; x, y, z = g.sep(P); n1 = g.noise(P, 10, 5); n2 = g.noise(P, 70, 4); chip = g.ramp(g.noise(P, 26, 6, .7) + g.edge * .3, .7, .74); wheel = g.sin(z * 620 + n1 * 5) * .5 + .5
    c = g.scale(g.tint, .7 + .6 * n1); c = g.mix(chip * .85, c, g.lin(0x7a3a1a)); c = g.mix(g.cav * .5, c, g.lin(0x050302)); c = g.mix(g.edge * .35, c, g.scale(g.tint, 2.4))
    return c, .2 + n2 * .2 + chip * .45, 0.0, wheel * .0003 + (n2 - .5) * .0004 - chip * .0008 + (g.noise(P, 18, 2) - .5) * .002

@kind('paper', round=.001)
def _(g):
    P = g.P; n1 = g.noise(P, 6, 6, .6); n2 = g.noise(P, 90, 5); fib = g.noise(g.mulv(g.G, (30, 260, 260)), 1, 2); c = g.scale(g.tint, .7 + .45 * n1 + (fib - .5) * .25)
    c = g.mix(g.ramp(g.noise(P, 9, 6, .7), .58, .75) * .55, c, g.mulv(g.tint, (.62, .42, .22))); c = g.mix(g.edge * .6, c, g.mulv(g.tint, (.45, .28, .14))); c = g.mix(g.cav * .6, c, g.lin(0x1a0f06))
    return c, .86, 0.0, (fib - .5) * .0009 + (n2 - .5) * .0007 + (g.noise(P, 14, 3) - .5) * .004
@kind('rope', round=.001)
def _(g):
    x, y, z = g.sep(g.G); a = g.m('ARCTAN2', y, z); tw = g.sin(x * 420 + a * 3) * .5 + .5; fib = g.noise(g.comb(x * 40 + a * .3, a * 20 - x * 60, 0.0), 1, 3)
    c = g.scale(g.tint, .45 + .5 * tw + .4 * fib); c = g.mix(g.cav * .7, c, g.scale(g.tint, .1)); return c, .88, 0.0, tw * .0034 + (fib - .5) * .0012
@kind('leaf', round=.001)
def _(g):
    x, y, z = g.sep(g.G); ay = g.abs(y); v = g.ramp(g.abs(g.sin((x - ay * .9) * 210)), .16, .02); mid = g.ramp(ay, .0025, .0008); n = g.noise(g.P, 26, 5); n2 = g.noise(g.P, 120, 3)
    c = g.scale(g.tint, .55 + .7 * n + (n2 - .5) * .3); c = g.mix(g.hi(v * .45, mid * .8), c, g.scale(g.tint, 1.8)); c = g.mix(g.ramp(n, .62, .75) * .5, c, g.mulv(g.tint, (1.5, .9, .4))); c = g.mix(g.cav * .7, c, g.scale(g.tint, .1))
    return c, .42 + n * .25, 0.0, v * -.0008 + mid * .0014 + (n - .5) * .003 + (n2 - .5) * .0004
@kind('fruit', round=.001)
def _(g):
    P = g.P; n = g.noise(P, 24, 5); bloom = g.ramp(g.noise(P, 40, 6, .7), .42, .68); c = g.scale(g.tint, .55 + .7 * n); c = g.mix(bloom * .3, c, g.lin(0xb8a8d0)); c = g.mix(g.cav * .7, c, g.scale(g.tint, .08))
    return c, .16 + bloom * .32, 0.0, (n - .5) * .0008
SNAKES = {'snakeskin': None}                                                              # every kind of snake skin, and the colour of its patches
def _snake(g, dyed, patch=None):
    """real snake skin (tools/textures/SOURCES.txt), in its own orange and red or dyed in the colour of the part. Round a body it is laid on twice, mirrored, so there is no seam and the pattern
    matches left and right; its rows follow the thickness of the body. A head gets it from above and from the sides. patch: the colour of the ringed patches when dyed, a darker tint if left out"""
    x, y, z = g.sep(g.G); w = g.sep(g.attr('Part').outputs['Vector'])[2]; round_ = g.ramp(w, .5, 1.0, smooth=False)
    def tex(name, uv, raw):
        i = bpy.data.images.load(os.path.join(ROOT, 'tools', 'textures', name), check_existing=True); i.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'; t = g.new('ShaderNodeTexImage', image=i, extension='REPEAT', interpolation='Cubic'); g.put(t.inputs[0], uv); return t.outputs[0]
    a = g.abs(g.m('ARCTAN2', y, z)) * (.25 / math.pi); body = g.comb(a + .13, (w - 10.0) * .5, 0.0); k = g.m('DIVIDE', .125 / g.fs, g.hi(g.m('MULTIPLY', w, -1.0), .0005))
    top, side = g.comb(g.abs(y) * k + .13, x * k, 0.0), g.comb(g.abs(z) * k + .13, x * k, 0.0); up = g.ramp(g.abs(z) * 1.5 - g.abs(y), -.004 * g.fs, .004 * g.fs)
    def skin(name, raw): return g.mix(round_, g.mix(up, tex(name, side, raw), tex(name, top, raw)), tex(name, body, raw))
    r, gr, _b = g.sep(skin('snakeskin_color.jpg', True)); h = g.ramp(g.sep(skin('snakeskin_height.png', True))[0], .5014, .5076, smooth=False); ro = g.sep(skin('snakeskin_rough.jpg', True))[0]; n = g.noise(g.P, 22, 4)
    blot = g.ramp(g.m('DIVIDE', gr, g.hi(r, .05)), .52, .40) * g.ramp(r, .30, .45); rim = g.ramp(r, .46, .26)                                                       # the dark patches and the black line round them
    if not dyed:
        c = g.scale(g.mulv(skin('snakeskin_color.jpg', False), g.tint), .95 + .5 * n); c = g.mix(g.ramp(h, .30, .02) * .55, c, g.scale(c, .28)); c = g.mix(g.cav * .6, c, g.scale(c, .15)); return c, .16 + ro * .50, 0.0, h * .0030
    ring = g.ramp(r, .52, .34); c = g.scale(g.tint, g.ramp(r, .40, .92, .50, 1.75, False) * (.8 + .4 * n)); p = g.scale(g.lin(patch), g.ramp(r, .40, .80, .55, 1.45, False)) if patch else g.scale(g.mulv(g.tint, (.26, .34, .28)), g.ramp(r, .40, .80, .55, 1.45, False)); c = g.mix(blot * .95, c, p)
    c = g.mix(ring * .92, c, g.scale(g.tint, .035)); c = g.mix(g.ramp(h, .30, .02) * .55, c, g.scale(c, .25)); c = g.mix(g.cav * .6, c, g.scale(c, .15))
    return c, .16 + ro * .50, 0.0, h * .0030
for _k, _p in (('scales', None), ('scales_leopard', 0x8e2f14), ('scales_olive', 0x2a2410)): SNAKES[_k] = _p; KINDS[_k] = (lambda g, p=_p: _snake(g, True, p), {'round': .001})
@kind('snakeskin', round=.001)
def _(g): return _snake(g, False)
@kind('belly', round=.001)
def _(g):
    """the broad smooth plates under a snake"""
    n, n2 = g.noise(g.P, 16, 4), g.noise(g.P, 90, 3); c = g.scale(g.tint, .72 + .5 * n); c = g.mix(g.cav * .8, c, g.scale(g.tint, .14)); return c, .30 + n2 * .16, 0.0, (n2 - .5) * .0006
def _skin(g, vn=1.0, cp=1.0, sp_=1.0, flush=(1.16, .66, .56), fold=(.56, .36, .30), deep=(.26, .13, .10)):
    """old skin. Two optional maps steer it: Flow (across the folds, along them, how strong) and Zone (oily, flushed, stubbly)"""
    P = g.P; n1 = g.noise(P, 7, 5); n2 = g.noise(P, 40, 5, .6); n0 = g.noise(P, 3.2, 3); fx, gy, am = g.sep(g.attr('Flow').outputs['Vector']); oil, red, stub = g.sep(g.attr('Zone').outputs['Vector'])
    wob = (g.noise(P, 26, 2) - .5) * .007; fx = fx + wob
    sag = g.noise(g.comb(fx * 46, gy * 9, 3.0), 1, 1.5); some = g.ramp(g.noise(P, 13, 2), .42, .62); big = g.ramp(g.abs(g.noise(g.comb(fx * 82, gy * 13, 0.0), 1, 1.2) - .5), .055, .0) * (some * .8 + .2); fine = g.ramp(g.abs(g.noise(g.comb(fx * 300, gy * 58, 7.0), 1, 1.5) - .5), .10, .0) * (1 - some * .6); wr = g.sat(am * (big + fine * .22))
    pw = g.addv(P, g.scale(g.noise3(P, 40), .010)); pore = g.ramp(g.vor(P, 400), .36, .10); pit = g.ramp(g.vor(P, 120), .22, .04) * g.ramp(n1, .5, .62); net = g.ramp(g.vor(pw, 250, 'DISTANCE_TO_EDGE'), .09, .01)
    # broken capillaries, veins under the skin, age spots
    cw = g.addv(P, g.scale(g.noise3(P, 24, 4), .055)); cap = g.ramp(g.vor(cw, 46, 'DISTANCE_TO_EDGE'), .055, .008) * g.ramp(g.noise(P, 15, 2), .46, .62) * g.sat(red * 1.3 + .10) * cp
    vw = g.addv(P, g.scale(g.noise3(P, 7, 3), .16)); vein = g.ramp(g.vor(vw, 8.5, 'DISTANCE_TO_EDGE'), .085, .012) * g.ramp(g.noise(P, 5.5, 2), .44, .60) * vn
    sw = g.addv(P, g.scale(g.noise3(P, 60, 3), .014)); sp = g.new('ShaderNodeTexVoronoi', feature='F1'); g.put(sp.inputs['Vector'], sw); g.put(sp.inputs['Scale'], 24.0); size_ = g.sep(sp.outputs['Color'])[0]; spot = g.ramp(S(g, sp.outputs['Distance']), g.ramp(size_, .60, 1.0, 0.0, .42), g.ramp(size_, .60, 1.0, 0.0, .20)) * g.ramp(size_, .62, .70) * sp_
    hair_ = g.ramp(g.vor(P, 330), .30, .16) * g.sat(stub)
    c = g.scale(g.tint, .78 + .36 * n1 + (n2 - .5) * .34); c = g.mix(g.ramp(n0, .38, .64), g.mulv(c, (1.06, 1.0, .84)), g.mulv(c, (.87, .93, 1.0)))
    c = g.mix(g.ramp(n2 + n1 - .5, .42, .74) * (.26 + red * .4), c, g.mulv(g.tint, flush)); c = g.mix(vein * .42, c, g.mulv(g.tint, (.56, .68, .80))); c = g.mix(cap * .62, c, g.mulv(g.tint, (1.02, .34, .30))); c = g.mix(spot * .38, c, g.mulv(g.tint, (.62, .44, .31)))
    c = g.mix(stub * .34, c, g.mulv(g.tint, (.60, .66, .72))); c = g.mix(hair_ * .72, c, g.mulv(g.tint, (.16, .17, .19))); c = g.mix(pore * .16 + pit * .3, c, g.scale(g.tint, .48)); c = g.mix(net * .08, c, g.scale(g.tint, .55))
    c = g.mix(wr * .40, c, g.mulv(g.tint, fold)); c = g.mix(g.cav * .8, c, g.mulv(g.tint, deep))
    r = .53 + (n2 - .5) * .26 - oil * .19 + pore * .10 + wr * .14 + g.cav * .2 + stub * .06
    h = (g.noise(P, 22, 3) - .5) * .0020 + (n2 - .5) * .0010 + am * (sag - .5) * .0030 - am * (big * .0017 + fine * .00034) - pore * .00042 - pit * .0009 - net * .00022 + vein * .0010 + hair_ * .0003
    return c, r, 0.0, h
@kind('skin', round=.002)
def _(g): return _skin(g)
@kind('godskin', round=.002)
def _(g): return _skin(g, .10, .25, .22)                                              # a god does not get age spots
@kind('deadskin', round=.002)
def _(g):
    """ash grey skin that has split open. The Crack map comes from fractures(): how far off the nearest crack is, in crack widths, and how hot it burns. game.js makes the green in them glow"""
    c, r, M, h = _skin(g, 1.5, .10, .55, (.80, .78, .88), (.46, .44, .48), (.12, .11, .13)); q, heat, _ = g.sep(g.attr('Crack').outputs['Vector']); P = g.P
    q = q + (g.noise(P, 130, 3) - .5) * .7 + (g.noise(P, 45, 2) - .5) * .8; char = g.ramp(q, 6.5, 1.0); gap = g.ramp(q, 1.45, .95); core = g.ramp(q, .62, .10) * g.ramp(heat, .22, .60); lip = g.ramp(g.abs(q - 1.95), .65, .0)
    ash = g.ramp(g.noise(P, 60, 5, .65), .52, .70); c = g.mix(ash * .30, c, g.scale(g.tint, 1.18)); c = g.mix(char * char * .85, c, g.mulv(c, (.16, .165, .18))); c = g.mix(gap, c, (.004, .005, .004)); c = g.mix(core, c, (.03, .95, .26))
    return c, r + ash * .12 + char * .12, 0.0, h - gap * .0042 + lip * .0008
@kind('pelt', round=.002)
def _(g):
    """short, coarse fur that lies back from the nose"""
    P = g.P; n = g.noise(P, 6, 4); n2 = g.noise(P, 34, 4); w = g.addv(P, g.scale(g.noise3(P, 9, 2), .05)); s1 = g.noise(g.mulv(w, (150, 150, 20)), 1, 3, .6); s2 = g.noise(g.mulv(w, (320, 320, 34)), 1, 2); hair_ = s1 * .65 + s2 * .35
    c = g.scale(g.tint, .30 + 1.30 * hair_ + (n - .5) * .5); c = g.mix(g.ramp(n2, .60, .74) * .35, c, g.scale(g.tint, .35)); c = g.mix(g.edge * .35, c, g.scale(g.tint, 1.8)); c = g.mix(g.cav * .85, c, g.scale(g.tint, .10)); return c, .56 + (1 - hair_) * .22, 0.0, (hair_ - .5) * .0060 + (n2 - .5) * .0040
@kind('wax', round=.002)
def _(g):
    P = g.P; n = g.noise(P, 12, 4); n2 = g.noise(P, 60, 3); c = g.scale(g.tint, .7 + .6 * n); c = g.mix(g.cav * .7, c, g.scale(g.tint, .18)); c = g.mix(g.edge * .6, c, g.scale(g.tint, 1.9)); return c, .26 + n2 * .22, 0.0, (n - .5) * .004 + (n2 - .5) * .0007
@kind('gem', round=.001)
def _(g):
    P = g.P; n = g.noise(P, 26, 4, .5, .8); c = g.scale(g.tint, .4 + 1.0 * n); c = g.mix(g.ramp(n, .56, .7) * .5, c, g.scale(g.tint, 2.0)); return c, .06 + (g.noise(P, 60, 3) - .4) * .12, 0.0, (g.noise(P, 30, 2) - .5) * .0008
@kind('water', round=.002)
def _(g):
    P = g.P; n = g.noise(P, 14, 5, .55, .7); c = g.scale(g.tint, .6 + .75 * n); c = g.mix(g.cav * .5, c, g.scale(g.tint, .25)); return c, .08 + g.noise(P, 40, 3) * .1, 0.0, (n - .5) * .006 + (g.noise(P, 55, 3, .5, .5) - .5) * .0014
@kind('foam', round=.001)
def _(g):
    P = g.P; b = g.ramp(g.vor(P, 105), .0, .55); b2 = g.ramp(g.vor(P, 230), .0, .5); n = g.noise(P, 16, 4); c = g.scale(g.tint, .62 + .4 * n + .15 * b); c = g.mix(g.cav * .6, c, g.mulv(g.tint, (.3, .5, .62))); return c, .55, 0.0, (1 - b) * .003 + (1 - b2) * .001
@kind('cloud', round=.004)
def _(g):
    P = g.P; n = g.noise(P, 20, 8, .66); n2 = g.noise(P, 90, 4); c = g.scale(g.tint, .35 + 1.0 * n + (n2 - .5) * .4); c = g.mix(g.cav * .7, c, g.scale(g.tint, .16)); return c, .95, 0.0, (n - .5) * .013 + (n2 - .5) * .0022
@kind('coral', round=.001)
def _(g):
    P = g.P; d = g.ramp(g.vor(P, 135), .42, .12); n = g.noise(P, 18, 4); c = g.scale(g.tint, .65 + .55 * n); c = g.mix(d * .6, c, g.scale(g.tint, .4)); c = g.mix(g.edge * .6, c, g.scale(g.tint, 1.7)); c = g.mix(g.cav * .7, c, g.scale(g.tint, .12)); return c, .72, 0.0, (n - .5) * .003 - d * .0016
@kind('nacre', round=.002)
def _(g):
    P = g.P; n = g.noise(P, 9, 4, .5, 1.2); n2 = g.noise(P, 60, 3); c = g.mix(g.ramp(n, .35, .5), g.mulv(g.tint, (1.1, .82, .95)), g.mulv(g.tint, (.8, 1.05, 1.08))); c = g.mix(g.ramp(n, .55, .7), c, g.mulv(g.tint, (1.08, 1.02, .82))); c = g.mix(g.cav * .14, c, g.lin(0x6a5060)); return c, .16 + n2 * .14, 0.0, (g.sin(n * 60) * .5 + .5) * .0004 + (n - .5) * .003
@kind('shell', round=.002)
def _(g):
    P = g.P; n = g.noise(P, 12, 5); n2 = g.noise(P, 70, 5); c = g.scale(g.tint, .68 + .5 * n + (n2 - .5) * .3); c = g.mix(g.cav * .8, c, g.lin(0x2a1810)); c = g.mix(g.edge * .5, c, g.scale(g.tint, 1.35)); return c, .34 + n2 * .28, 0.0, (g.noise(P, 34, 6) - .5) * .003 + (n2 - .5) * .0009
@kind('flesh', round=.002)
def _(g):
    P = g.P; n = g.noise(P, 16, 4); v = g.ramp(g.abs(g.noise(g.addv(P, g.scale(g.noise3(P, 12), .05)), 20, 2) - .5), .03, .004); c = g.scale(g.tint, .65 + .6 * n); c = g.mix(v * .4, c, g.mulv(g.tint, (.8, .3, .4))); c = g.mix(g.cav * .75, c, g.scale(g.tint, .12)); return c, .22 + n * .15, 0.0, (n - .5) * .004 + v * .0008
@kind('tongue', round=.002)
def _(g):
    P = g.P; n = g.noise(P, 9, 4); n2 = g.noise(P, 38, 4); pap = g.ramp(g.vor(P, 150), .46, .08); bud = g.ramp(g.vor(g.addv(P, (3.1, 1.7, 2.2)), 40), .16, .05) * g.ramp(n2, .50, .60); wet = g.ramp(g.noise(P, 20, 4, .6), .42, .60)
    c = g.scale(g.tint, .58 + .60 * n + (n2 - .5) * .4); c = g.mix(pap * .32, c, g.mulv(g.tint, (1.30, 1.42, 1.40))); c = g.mix(bud * .55, c, g.mulv(g.tint, (1.30, .62, .62))); c = g.mix(g.cav * .75, c, g.mulv(g.tint, (.22, .10, .12)))
    return c, .42 + pap * .12 - wet * .24, 0.0, pap * .0007 + bud * .0008 + (n - .5) * .0050 + (n2 - .5) * .0007
@kind('eye', round=.001)
def _(g):
    P = g.P; w = g.addv(P, g.scale(g.noise3(P, 34), .016)); v = g.ramp(g.abs(g.noise(w, 58, 3) - .5), .022, .003) * g.ramp(g.noise(P, 30, 2), .5, .62); c = g.scale(g.tint, .8 + .35 * g.noise(P, 40, 3)); return g.mix(v * .55, c, g.mulv(g.tint, (.80, .20, .14))), .07, 0.0, (g.noise(P, 60, 2) - .5) * .0006
@kind('paint', round=.003)
def _(g):
    P = g.P; n = g.noise(P, 10, 5); n2 = g.noise(P, 60, 5); chip = g.ramp(g.noise(P, 20, 7, .7) + g.edge * .35, .7, .74); c = g.scale(g.tint, .72 + .5 * n); c = g.mix(chip * .8, c, g.scale(g.tint, .25)); c = g.mix(g.cav * .75, c, g.lin(0x0c0806)); return c, .4 + n2 * .25 + chip * .3, 0.0, (n2 - .5) * .0008 - chip * .0011

def material(k, fs=1.0):
    name = 'k_%s_%g' % (k, fs); m = bpy.data.materials.get(name)
    if m: return m, MAT[name]
    fn, opt = KINDS[k]; g = NG(name); g.fs = fs; g.round = opt.get('round', .003)
    c, r, M, h = fn(g)
    e1 = g.new('ShaderNodeEmission'); g.put(e1.inputs[0], c)
    e2 = g.new('ShaderNodeEmission'); g.put(e2.inputs[0], g.comb(g.ramp(g.ao(.16, 16), .0, 1.0, .12, 1.0, False), g.m('ADD', r, 0.0, sat=True), g.m('ADD', M, 0.0, sat=True)))
    b = g.new('ShaderNodeBump'); g.put(b.inputs['Strength'], 1.0); g.put(b.inputs['Distance'], 1.0 / fs); g.put(b.inputs['Height'], h); g.put(b.inputs['Normal'], g.bev)
    e3 = g.new('ShaderNodeBsdfDiffuse'); g.put(e3.inputs['Normal'], b.outputs[0])
    e4 = g.new('ShaderNodeBsdfPrincipled'); g.put(e4.inputs['Base Color'], c); g.put(e4.inputs['Roughness'], g.sat(r)); g.put(e4.inputs['Metallic'], g.sat(g.m('ADD', M, 0.0))); g.put(e4.inputs['Normal'], b.outputs[0])   # only for preview renders
    out = g.new('ShaderNodeOutputMaterial'); tgt = g.new('ShaderNodeTexImage', name='target'); g.mat.node_tree.nodes.active = tgt
    MAT[name] = (g.t, out, (e1, e2, e3, e4), tgt); return g.mat, MAT[name]
MAT = {}

# ---------------- unwrapping ----------------
def tube_shape(vs, fs):
    """rings and sides, if this part is a tube, lathe or loft"""
    f = fs[0]
    if len(f) != 4 or f[0] != 0: return None
    n = f[3] if f[1] == 1 else f[1] if f[3] == 1 else 0
    if n < 3 or len(vs) % n or len(vs) // n < 2 or len(fs) < (len(vs) // n - 1) * n: return None
    if f[1] == 1 and f[2] != 1 + n or f[3] == 1 and f[2] != 1 + n: return None
    return len(vs) // n, n

def grain(vs, fs):
    """straightened coordinates (along, across, depth) and 0..1 along, so textures can follow a shape"""
    P = np.array([tuple(T(v)) for v in vs], np.float32); t = tube_shape(vs, fs)
    if t:
        R, n = t; Q = P.reshape(R, n, 3); c = Q.mean(1); step = np.linalg.norm(np.diff(c, axis=0), axis=1); rad = np.linalg.norm(Q - c[:, None], axis=2)
        prof = np.sqrt(step ** 2 + np.diff(rad.mean(1)) ** 2); s = np.concatenate([[0], np.cumsum(prof)]); a = np.arange(n) / n * math.tau
        out = np.stack([np.repeat(s, n), (rad * np.cos(a)).ravel(), (rad * np.sin(a)).ravel()], 1); u = np.repeat(s / max(s[-1], 1e-6), n)
        return out.astype(np.float32), u.astype(np.float32)
    c = P - P.mean(0); w, v = np.linalg.eigh(c.T @ c / len(c)); out = c @ v[:, ::-1]; x = out[:, 0]
    return out.astype(np.float32), ((x - x.min()) / max(np.ptp(x), 1e-6)).astype(np.float32)

def girth(vs, fs):
    """for skins that wrap: 10 + how many times its own waist you are along this tube, or minus the half width of anything that is not a tube"""
    P = np.array([tuple(T(v)) for v in vs], np.float32); t = tube_shape(vs, fs)
    if t:
        R, n = t; Q = P.reshape(R, n, 3); c = Q.mean(1); r = np.maximum(np.linalg.norm(Q - c[:, None], axis=2).mean(1), .15 * np.linalg.norm(Q - c[:, None], axis=2).max()); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1) / (math.tau * (r[1:] + r[:-1]) / 2))]); return np.repeat(10 + s, n).astype(np.float32)
    c = P - P.mean(0); w, v = np.linalg.eigh(c.T @ c / len(c)); return np.full(len(P), -math.sqrt(max(w[1], 1e-9)), np.float32)

def select_only(ob):
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob

def used(me):
    """share of the picture that is really covered"""
    me.calc_loop_triangles(); n = len(me.loop_triangles); tl = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', u); t = u.reshape(-1, 2)[tl].reshape(n, 3, 2); a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    return float(np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum()) / 2
def level(me):
    """bring every piece of the layout to the same scale (metres), so no scrap can hog the picture"""
    n, nl = len(me.polygons), len(me.loops); g = lambda c, k, t, w=1: (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(len(c) * w, t))
    ls, lt = g(me.polygons, 'loop_start', np.int32), g(me.polygons, 'loop_total', np.int32); le, lv = g(me.loops, 'edge_index', np.int32), g(me.loops, 'vertex_index', np.int32); u = g(me.uv_layers[0].data, 'uv', np.float32, 2).reshape(-1, 2).astype(np.float64)
    lp = np.repeat(np.arange(n), lt); nx = np.arange(nl) + 1; nx[ls + lt - 1] = ls; o = np.argsort(le, kind='stable'); m = le[o][1:] == le[o][:-1]; i, j = o[1:][m], o[:-1][m]
    q = (lv[i] == lv[nx[j]])[:, None]; tol = max(1e-7, float(np.ptp(u, axis=0).max()) * 4e-7); hit = (np.abs(u[i] - np.where(q, u[nx[j]], u[j])).max(1) < tol) & (np.abs(u[nx[i]] - np.where(q, u[j], u[nx[j]])).max(1) < tol); a, b = lp[i[hit]], lp[j[hit]]; lab = np.arange(n)
    while True:                                                                              # faces that hang together in the picture are one piece
        x = np.minimum(lab[a], lab[b]); new = lab.copy(); np.minimum.at(new, a, x); np.minimum.at(new, b, x); new = new[new]
        if (new == lab).all(): break
        lab = new
    r = np.unique(lab, return_inverse=True)[1].ravel(); k = int(r.max()) + 1; rl = r[lp]; w = u - u[ls][lp]; flat = np.abs(np.bincount(lp, w[:, 0] * w[nx, 1] - w[nx, 0] * w[:, 1], n)) / 2; P = verts_np(me)[lv]
    def size(X): lo, hi = np.full((k, X.shape[1]), 1e9), np.full((k, X.shape[1]), -1e9); np.minimum.at(lo, rl, X); np.maximum.at(hi, rl, X); return np.linalg.norm(hi - lo, axis=1), (lo + hi) / 2
    (d3, _), (d2, c) = size(P), size(u); s = np.minimum(np.sqrt(np.bincount(r, g(me.polygons, 'area', np.float32), k) / np.maximum(np.bincount(r, flat, k), 1e-24)), 1.35 * d3 / np.maximum(d2, 1e-12)); t = np.arange(k); at = np.stack([t * .6180339887 % 1, t * .7548776662 % 1], 1)
    me.uv_layers[0].data.foreach_set('uv', ((u - c[rl]) * s[rl][:, None] + at[rl]).astype(np.float32).ravel()); me.update(); return k
def snug(me, margin):
    """pack the pieces; with thousands of feathers the gaps must not eat the picture, so tighten them when needed"""
    for turn in range(4):
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=margin, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
        if used(me) > .36 or turn == 3: return margin
        margin *= .5
def unwrap(ob, parts, margin):
    """tubes unroll into neat strips, everything else is cut into flat pieces"""
    me = ob.data; uvl = me.uv_layers.new(name='UVMap'); nl = len(me.loops)
    lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv); UV = np.zeros((nl, 2), np.float32)
    ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ls); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt)
    rest = np.ones(len(me.polygons), bool); vo = fo = 0; LMAX = .3 * max(.4, max(ob.dimensions))
    for (vs, fs), _ in parts:
        t = tube_shape(vs, fs)
        if t:
            R, n = t; q = (R - 1) * n; P = np.array([tuple(v) for v in vs], np.float32).reshape(R, n, 3); ring = np.linalg.norm(P - np.roll(P, 1, 1), axis=2).sum(1)
            mid = P.mean(1); prof = np.sqrt(np.linalg.norm(np.diff(mid, axis=0), axis=1) ** 2 + (np.diff(np.linalg.norm(P - mid[:, None], axis=2).mean(1))) ** 2); s = np.concatenate([[0], np.cumsum(prof)]).astype(np.float32)
            chunk = np.floor(s[:-1] / LMAX).astype(int); w = max(float(ring.mean()), float(ring.max()) * .6)
            idx = ls[fo:fo + q][:, None] + np.arange(4); vi = lv[idx] - vo; r = vi // n; k = vi % n; kq = np.tile(np.arange(n), R - 1)[:, None]
            k = np.where((kq == n - 1) & (k == 0), n, k); ch = np.repeat(chunk, n)[:, None]
            UV[idx, 0] = s[r] + ch * 50 + fo * 1e-3; UV[idx, 1] = k / n * w + ch * 7; rest[fo:fo + q] = False
        vo += len(vs); fo += len(fs)
    uvl.data.foreach_set('uv', UV.ravel()); me.update(); select_only(ob)
    me.polygons.foreach_set('select', rest)
    sc = scene.tool_settings; bpy.ops.object.mode_set(mode='EDIT'); sc.mesh_select_mode = (False, False, True)
    bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', rest); bpy.ops.object.mode_set(mode='EDIT')
    if rest.any(): bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=.0, area_weight=.3, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT'); level(me); best = snug(me, margin)
    if rest.any(): untangle(ob, best); best = snug(me, margin) if used(me) < .34 else best
    print('SAY %s: %d pieces, %d%% of the picture used, gaps at 1/%d' % (ob.name, level(me.copy()), used(me) * 100, round(margin / best)), flush=True)

def overlapped(me, res=512):
    """faces that lie on top of another face in the texture (separating axis test on every close pair)"""
    me.calc_loop_triangles(); n = len(me.loop_triangles); tl = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tp = np.empty(n, np.int32); me.loop_triangles.foreach_get('polygon_index', tp); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', u)
    X = u.reshape(-1, 2)[tl].reshape(n, 3, 2); lo, hi = X.min(1), X.max(1); base = lo.min(0); span = float((hi.max(0) - base).max()); eps = span * 1.2e-4
    while True:
        a = ((lo - base) / span * res).astype(np.int64); w = ((hi - base) / span * res).astype(np.int64) - a + 1; cnt = w[:, 0] * w[:, 1]
        if cnt.sum() < 3e6 or res < 40: break
        res //= 2
    i = np.repeat(np.arange(n), cnt); k = np.arange(len(i)) - np.repeat(np.cumsum(cnt) - cnt, cnt); key = (a[i, 1] + k // w[i, 0]) * 4096 + a[i, 0] + k % w[i, 0]; o = np.argsort(key, kind='stable'); key, i = key[o], i[o]; pairs = []
    for d in range(1, 64):
        m = key[d:] == key[:-d]
        if not m.any(): break
        pairs.append(np.unique(i[:-d][m] * n + i[d:][m]))
    out = np.zeros(len(me.polygons), bool)
    if not pairs: return out
    pairs = np.unique(np.concatenate(pairs))
    for c in range(0, len(pairs), 400000):
        i, j = np.divmod(pairs[c:c + 400000], n); q = tp[i] != tp[j]; i, j = i[q], j[q]; A, B = X[i], X[j]; hit = np.ones(len(i), bool)
        for P in (A, B):
            for e in range(3):
                d = P[:, (e + 1) % 3] - P[:, e]; m = np.stack([-d[:, 1], d[:, 0]], 1); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-12); pa, pb = (A * m[:, None]).sum(2), (B * m[:, None]).sum(2); hit &= np.maximum(pb.min(1) - pa.max(1), pa.min(1) - pb.max(1)) < -eps
        out[tp[i[hit]]] = True; out[tp[j[hit]]] = True
    return out

def links(me, sel):
    """pairs of chosen faces that share an edge"""
    n = len(me.polygons); lt = np.empty(n, np.int32); me.polygons.foreach_get('loop_total', lt); le = np.empty(len(me.loops), np.int32); me.loops.foreach_get('edge_index', le); lp = np.repeat(np.arange(n), lt); k = sel[lp]; e, f = le[k], lp[k]; o = np.argsort(e, kind='stable'); e, f = e[o], f[o]
    m = e[1:] == e[:-1]; return f[1:][m], f[:-1][m]
def pieces(me, sel):
    """number the connected groups among the chosen faces"""
    a, b = links(me, sel); lab = np.arange(len(me.polygons))
    while True:
        q = np.minimum(lab[a], lab[b]); new = lab.copy(); np.minimum.at(new, a, q); np.minimum.at(new, b, q); new = new[new]
        if (new == lab).all(): return lab
        lab = new

def untangle(ob, margin, hand=False):
    """an overhanging brow and the eyelid under it must not share texture: give each its own piece, then pack.
    hand: the layout was made by a formula, so faces that point away from it are unwrapped afresh first"""
    me = ob.data; n = len(me.polygons); nl = len(me.loops); lt = np.empty(n, np.int32); me.polygons.foreach_get('loop_total', lt); lp = np.repeat(np.arange(n), lt); select_only(ob); ts = scene.tool_settings
    def get(): a = np.empty(nl * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', a); return a.reshape(-1, 2)          # fetched afresh each time: edit mode moves it
    def put(a): me.uv_layers[0].data.foreach_set('uv', a.astype(np.float32).ravel()); me.update()
    def afresh(sel, angle):
        me.polygons.foreach_set('select', sel); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=.0, area_weight=.3, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); u = get(); u[sel[lp]] += (7, 0); put(u)
    def pack(m):
        level(me); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=not hand, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=m, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    if hand:                                                                                 # triangles only
        t = get().reshape(-1, 3, 2); a = np.cross(np.append(t[:, 1] - t[:, 0], np.zeros((n, 1)), 1), np.append(t[:, 2] - t[:, 0], np.zeros((n, 1)), 1))[:, 2] / 2; area = np.empty(n, np.float32); me.polygons.foreach_get('area', area); a *= np.sign(a.sum()); k = a / np.maximum(area, 1e-12); bad = k < .10 * np.median(k); a, b = links(me, np.ones(n, bool))
        for _ in range(6): c = np.bincount(a, bad[b], n) + np.bincount(b, bad[a], n); bad = np.where(c >= 2, True, np.where(c <= 1, False, bad)) if _ else bad | (c >= 2)           # whole patches, no scraps
        if bad.any(): afresh(bad, 58)
        pack(margin)
    first = 0
    for turn in range(4):
        s = overlapped(me); c = int(s.sum()); first = first or c
        if not c: break
        if turn: afresh(s, (58, 40, 25)[turn - 1])
        lab = pieces(me, s); ids, r = np.unique(lab[s], return_inverse=True); k = np.zeros(n, np.float32); k[s] = 20 + 3 * r.ravel(); u = get(); u[:, 0] += k[lp]; put(u); pack(margin)
    if first: print('SAY %s: %d overlapping faces, %d left' % (ob.name, first, int(overlapped(me).sum()) if turn == 3 else 0), flush=True)

# ---------------- baking and export ----------------
def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences
    for t in ('CUDA', 'OPTIX'):        # OptiX compiles for many minutes on older cards
        try:
            p.compute_device_type = t; p.get_devices(); on = [d for d in p.devices if d.type == t]
            if on:
                for d in p.devices: d.use = d.type == t
                scene.cycles.device = 'GPU'; return t
        except Exception: pass
    scene.cycles.device = 'CPU'; return 'CPU'
scene.render.engine = 'CYCLES'; DEVICE = gpu()

def bake_maps(ob, mats, size, high=None, cage=.01):
    """colour, occlusion + roughness + metal, and bumps, each baked to an image"""
    out = []
    scene.render.bake.margin = max(4, size // 128); scene.render.bake.use_selected_to_active = high is not None
    scene.render.bake.cage_extrusion = cage; scene.render.bake.max_ray_distance = cage * 2.4
    for i, (nm, typ, spp) in enumerate((('color', 'EMIT', 6), ('orm', 'EMIT', 8), ('normal', 'NORMAL', 5))):
        img = bpy.data.images.new(nm, size, size, alpha=False); img.colorspace_settings.name = 'sRGB' if nm == 'color' else 'Non-Color'
        img.generated_color = ((.5, .5, 1, 1) if nm == 'normal' else (0, 0, 0, 1))
        for m, (t, o, ends, tgt) in mats:
            tgt.image = img; t.nodes.active = tgt; t.links.new(ends[i].outputs[0], o.inputs[0])
        if high is not None:
            for m in ob.data.materials: m.node_tree.nodes['target'].image = img; m.node_tree.nodes.active = m.node_tree.nodes['target']
        scene.cycles.samples = max(1, int(spp * OPT['spp'])); select_only(ob)
        if high is not None: high.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type=typ)
        path = os.path.join(TMP, '%s_%d.jpg' % (nm, len(BUILT))); img.file_format = 'JPEG'; img.save(filepath=path, quality=OPT['jpg'][i])
        out.append(open(path, 'rb').read()); bpy.data.images.remove(img)
    return out

def arrays(me, uv=True, col=None):
    """indexed vertex arrays for export, split where normals or texture coordinates differ"""
    me.calc_loop_triangles(); nl = len(me.loops)
    lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv); N = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3)
    U = np.zeros((nl, 2), np.float32)
    if uv: a = np.empty(nl * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', a); U = a.reshape(-1, 2)
    key = np.concatenate([lv[:, None], np.round(N * 200).astype(np.int32), np.round(U * 20000).astype(np.int32)], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri)
    P = verts_np(me)[lv[first]]; n = N[first]; n = np.stack([n[:, 0], n[:, 2], -n[:, 1]], 1); u = U[first].copy(); u[:, 1] = 1 - u[:, 1]
    d = {'POSITION': P, 'NORMAL': n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6), 'idx': inv[tri].astype(np.uint32)}
    if uv: d['TEXCOORD_0'] = u
    if col is not None: d['COLOR_0'] = np.asarray(col, np.float32)[lv[first]]
    return d

def pack_ints(a):
    """whole numbers (n, c) as small steps from row to row, low bytes and high bytes kept apart so they squeeze well"""
    d = np.diff(a.astype(np.int64), axis=0, prepend=0); z = np.where(d >= 0, 2 * d, -2 * d - 1); n = max(1, (int(z.max()).bit_length() + 7) // 8); return np.stack([(z.T >> 8 * p) & 255 for p in range(n)]).astype(np.uint8).tobytes(), n
def pack_mesh(d):
    """one mesh as (description, bytes): positions to 1/65535 of its size, normals to a twentieth of a degree, nothing visible is lost"""
    idx = d['idx'].astype(np.int64); u, first = np.unique(idx, return_index=True); order = u[np.argsort(first)]; new = np.empty(int(idx.max()) + 1, np.int64); new[order] = np.arange(len(order)); idx = new[idx]; body, info = bytearray(), {'n': len(order), 'x': len(idx)}
    top = np.maximum.accumulate(np.concatenate([[-1], idx]))[:-1]; b, k = (lambda z: (np.stack([(z >> 8 * p) & 255 for p in range(4)]), 4))(top + 1 - idx); k = max(1, (int((top + 1 - idx).max()).bit_length() + 7) // 8); info['ix'] = [0, k]; body += b[:k].astype(np.uint8).tobytes()
    for key, short in (('POSITION', 'position'), ('NORMAL', 'normal'), ('TEXCOORD_0', 'uv'), ('COLOR_0', 'color'), ('JOINTS_0', 'skinIndex'), ('WEIGHTS_0', 'skinWeight')):
        if key not in d: continue
        a = np.asarray(d[key], np.float64)[order]
        if key == 'NORMAL':
            a = a / np.maximum(np.abs(a).sum(1, keepdims=True), 1e-9); xy = a[:, :2]; low = a[:, 2:] < 0; s = np.where(xy >= 0, 1, -1); q = np.round((np.where(low, (1 - np.abs(xy[:, ::-1])) * s, xy) + 1) / 2 * 4094).astype(np.int64); more = {'oct': 4094}
        elif key == 'JOINTS_0': q = a.astype(np.int64); more = {}
        else: lo, hi = a.min(0), a.max(0); r = float(max((hi - lo).max(), 1e-9)); m = 65535 if key != 'TEXCOORD_0' or r <= 3 else 1 << 22; q = np.round((a - lo) / r * m).astype(np.int64); more = {'lo': [float(x) for x in lo], 'k': r / m}
        b, k = pack_ints(q); info[short] = dict(at=len(body), c=q.shape[1], b=k, **more); body += b
    return info, bytes(body)
def write_model(name, prims, images, plain=False):
    """models/<name>.js: squeezed meshes and their pictures. prims are (node name, arrays, unlit)"""
    head, body = [], bytearray()
    for node, d, unlit in prims: info, b = pack_mesh(d); info.update(name=node, kind='glow' if unlit else 'hair' if plain else 'skin', off=len(body)); head.append(info); body += b
    j = json.dumps(head, separators=(',', ':')).encode(); gz = gzip.compress(struct.pack('<I', len(j)) + j + bytes(body), 9, mtime=0); os.makedirs(OUT, exist_ok=True); path = os.path.join(OUT, name + '.js'); e = lambda b: base64.b64encode(b).decode()
    with open(path + '.part', 'w') as f: f.write('MODEL("%s","%s",[%s]);\n' % (name, e(gz), ','.join('"%s"' % e(b) for b in images)))
    os.replace(path + '.part', path); return len(gz) + sum(len(b) for b in images)

def bones_on(prims, attach):
    """attach(points) -> (joint numbers, weights) for models that bend"""
    if attach:
        for _, d, _ in prims: d['JOINTS_0'], d['WEIGHTS_0'] = attach(d['POSITION'])

def paint_mesh(me, base, paint, npaint=None):
    """per vertex colour: base colour of each part, then the model's own paint"""
    if npaint is not None: C = np.asarray(npaint(verts_np(me), normals_np(me), base), np.float32)
    elif paint is not None:
        kinds = base['cols']; w = base['which']; C = np.empty((len(me.vertices), 3), np.float32)
        for i, v in enumerate(me.vertices): C[i] = paint(T(v.co), kinds[w[i]])
    else: C = base['rgb']
    a = me.attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.clip(C, 0, 4), np.ones((len(C), 1), np.float32)], 1).astype(np.float32).ravel()); return C

def finish_mesh(me, angle=48):
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(angle)); me.update()

def make(name, parts, paint=None, ao=True, reach=.12, dark=.72, kind='stone', tex=1024, fs=1.0, glow=1.0, angle=48, fine=True, npaint=None, attach=None, gpaint=None):
    """parts: list of (geometry, colour). Colours with a kind get that material; kind 'glow' is drawn unlit. gpaint(points, normals, colours) shades the glowing parts"""
    if not wanted(name): return
    t0 = time.time(); prims, images = [], []
    lit = [p for p in parts if kind_of(p[1]) != 'glow' and ao]; hot = [p for p in parts if not (kind_of(p[1]) != 'glow' and ao)]
    if hot:
        me, cols = mesh_from(name + '_g', hot); fix_normals(me); finish_mesh(me, angle)
        C = np.array([(paint(T(v.co), c) if paint else c)[:3] for v, c in zip(me.vertices, cols)], np.float32)
        if gpaint: C = np.asarray(gpaint(verts_np(me), normals_np(me), C), np.float32)
        prims.append((name + ('__glow' if lit else ''), arrays(me, False, np.clip(C, 0, 1) ** 2.2 * glow), True)); bpy.data.meshes.remove(me)
    if lit:
        me, cols = mesh_from(name, lit); fix_normals(me); ob = link_ob(name, me); bpy.context.view_layer.update()
        ks, slot = [], []
        for (vs, fs_), c in lit:
            k = kind_of(c) or kind
            if k not in KINDS: raise KeyError('unknown material %s in %s' % (k, name))
            if k not in ks: ks.append(k)
            slot += [ks.index(k)] * len(fs_)
        mats = [material(k, fs) for k in ks]
        for m, _ in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', np.array(slot, np.int32))
        G, U, W, R, Z = [], [], [], [], []; rng = random.Random(name)
        for i, ((vs, fs_), c) in enumerate(lit):
            g, u = grain(vs, fs_); G.append(g); U.append(u); Z.append(girth(vs, fs_) if (kind_of(c) or kind) in SNAKES else np.zeros(len(vs), np.float32)); W += [i] * len(vs); R += [rng.random()] * len(vs)
        G, U, R = np.concatenate(G), np.concatenate(U), np.array(R, np.float32)
        a = me.attributes.new('Grain', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', G.ravel())
        a = me.attributes.new('Part', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.stack([R, U, np.concatenate(Z)], 1).ravel())
        a = me.attributes.new('Which', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.array(W, np.float32))
        size = max(256, int(tex * OPT['tex'])); unwrap(ob, lit, 5 / size)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); finish_mesh(me, angle); t1 = time.time()
        # paint and bake on a finer copy with the same texture layout
        lev = 0 if not fine or len(me.vertices) > 70000 else 1 if len(me.vertices) > 9000 else 2
        hi = evaluate(me.copy(), 'SUBSURF', subdivision_type='SIMPLE', levels=lev, render_levels=lev) if lev else me.copy()
        finish_mesh(hi, angle); w = np.empty(len(hi.vertices), np.float32); hi.attributes['Which'].data.foreach_get('value', w); w = np.round(w).astype(int)
        pc = [c for _, c in lit]; paint_mesh(hi, {'cols': pc, 'which': w, 'rgb': np.array([c[:3] for c in pc], np.float32)[w]}, paint, npaint)
        hob = link_ob(name + '_bake', hi); ob.hide_render = True; t2 = time.time(); images = bake_maps(hob, mats, size)
        prims.insert(0, (name, arrays(me), False)); bpy.data.objects.remove(hob); bpy.data.objects.remove(ob)
    bones_on(prims, attach); n = write_model(name, prims, images); tris = sum(len(d['idx']) // 3 for _, d, _ in prims); BUILT.append(name)
    print('MODEL %s %d tris %d KB %.1fs' % (name, tris, n // 1024, time.time() - t0) + (' (unwrap %.1f paint %.1f bake %.1f)' % (t1 - t0, t2 - t1, time.time() - t2) if lit else ''), flush=True)

def make_clay(name, high, low, kindname, npaint, tex=2048, fs=1.0, cage=.008, uv=None, extra=(), attach=None, zones=None):
    """bake a very fine sculpted mesh onto a light one. uv(P) may give a hand made layout, zones(P, N) extra 3-number maps for the material"""
    if not wanted(name): return
    t0 = time.time(); m, info = material(kindname, fs); high.materials.clear(); high.materials.append(m)
    P = verts_np(high); n = len(P)
    for nm, arr in [('Grain', P), ('Part', np.zeros((n, 3), np.float32))] + (list(zones(P, normals_np(high)).items()) if zones else []):
        a = high.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', arr.astype(np.float32).ravel())
    paint_mesh(high, {}, None, npaint); high.polygons.foreach_set('use_smooth', np.ones(len(high.polygons), bool))
    ob = link_ob(name, low); hob = link_ob(name + '_hi', high); low.materials.clear(); tm = bpy.data.materials.new('t_' + name); tm.use_nodes = True
    tm.node_tree.nodes.new('ShaderNodeTexImage').name = 'target'; low.materials.append(tm)
    bm = bmesh.new(); bm.from_mesh(low); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(low); bm.free(); size = max(256, int(tex * OPT['tex']))
    low.polygons.foreach_set('use_smooth', np.ones(len(low.polygons), bool)); low.update()
    if uv is None: bpy.context.view_layer.update(); unwrap(ob, [(geo_of(low), None)], 6 / size)
    else:
        l = low.uv_layers.new(name='UVMap'); lv = np.empty(len(low.loops), np.int32); low.loops.foreach_get('vertex_index', lv); l.data.foreach_set('uv', uv(verts_np(low), lv).astype(np.float32).ravel()); bpy.context.view_layer.update(); untangle(ob, 6 / size, True)
    t1 = time.time(); images = bake_maps(ob, [(m, info)], size, hob, cage)
    prims = [(name, arrays(low), False)] + list(extra); bones_on(prims, attach); k = write_model(name, prims, images); BUILT.append(name)
    print('MODEL %s %d tris %d KB %.1fs (bake %.1f)' % (name, sum(len(d['idx']) // 3 for _, d, _ in prims), k // 1024, time.time() - t0, time.time() - t1), flush=True)
    bpy.data.objects.remove(hob); bpy.data.objects.remove(ob)
