# A left hand made the proper way: modelled open and relaxed, given finger bones, then posed with them.
# Centimetres in three space: fingers along +y, palm towards +z, thumb at -x, the wrist crease at y 0.
from kit import *

E, Pa = Clay.ell, Clay.path
unit = lambda v: Vector(v).normalized()
# knuckle, direction, then bone lengths: near, middle and end segment (the end one up to the skin), and how thick the finger is against the middle one
FING = {'index': ((-2.65, 9.15, -.22), (-.055, 1, .02), (4.05, 2.35, 2.05), .97), 'middle': ((-.62, 9.40, -.38), (-.012, 1, .015), (4.45, 2.70, 2.15), 1.0),
        'ring': ((1.36, 8.75, -.30), (.040, 1, .02), (4.15, 2.60, 2.15), .955), 'pinky': ((3.10, 7.72, -.05), (.105, 1, .03), (3.30, 1.95, 1.95), .84)}
THUMB = ((-1.95, 1.75, .45), (-.64, .70, .36), (4.45, 3.15, 2.75))                                       # the ball joint at the wrist, direction, lengths
PADN = unit(Vector((.62, .10, .74)))                                                                 # where the thumb's pad looks at rest: across the palm
ORDER = ('index', 'middle', 'ring', 'pinky')

class Limb:
    """one finger as a stack of measured cross sections: flat backed, padded underneath, narrow at the joints"""
    def __init__(s, o, d, n, joints, knots, tip, back=1.6, p=2.35):
        s.o, s.d = Vector(o), unit(d); n = Vector(n); s.n = (n - s.d * n.dot(s.d)).normalized(); s.l = s.d.cross(s.n).normalized(); s.j, s.L, s.back, s.p = joints, tip, back, p
        k = np.array(knots, np.float32); s.S = np.linspace(-back - 1, tip + .5, 700, dtype=np.float32); w = np.hanning(61); w /= w.sum(); s.k = [np.convolve(np.pad(np.interp(s.S, k[:, 0], k[:, i]), 30, mode='edge'), w, 'valid').astype(np.float32) for i in (1, 2, 3)]      # half width, depth under, depth over
        s.cap = min(.95, (tip - joints[-1]) * .46)
    def local(s, x, y, z): x, y, z = x - s.o.x, y - s.o.y, z - s.o.z; return [x * a.x + y * a.y + z * a.z for a in (s.d, s.l, s.n)]
    def at(s, t, side=0.0, up=0.0):
        """a point on the skin: t along the finger, side and up as a direction round it"""
        a, bu, bo = (float(np.interp(t, s.S, q)) for q in s.k); c = max(0, t - (s.L - s.cap)) / s.cap; m = math.hypot(side, up) or 1; u, v = side / m, up / m; b = bu if v > 0 else bo; k = max(0, 1 - c ** s.p) ** (1 / s.p) / max(1e-6, (abs(u / a) ** s.p + abs(v / b) ** s.p) ** (1 / s.p)); return s.o + s.d * t + s.l * u * k + s.n * v * k
    def shape(s):
        ends = [s.o + s.d * t for t in (-s.back - 1, s.L)]; lo = [min(e[i] for e in ends) - 1.5 for i in range(3)]; hi = [max(e[i] for e in ends) + 1.5 for i in range(3)]; p = s.p
        def f(x, y, z):
            t, u, v = s.local(x, y, z); a, bu, bo = (np.interp(t, s.S, q) for q in s.k); b = np.where(v > 0, bu, bo); c = np.maximum(0, t - (s.L - s.cap)) / s.cap; e = np.maximum(0, -t - s.back) / .9
            return (((np.abs(u) / a) ** p + (np.abs(v) / b) ** p + c ** p + e ** 2) ** (1 / p) - 1) * (a + .5 * (bu + bo)) * .5
        return Clay.field(lo, hi, f)

def limbs():
    out = {}
    for n, (o, d, (P, M, D), k) in FING.items():
        q = lambda t, a, u, v: (t, a * k * .955, u * k * .97, v * k * .97)
        out[n] = Limb(o, d, (0, 0, 1), (0, P, P + M), [q(-1.6, .92, .95, .74), q(0, 1.00, 1.02, .98), q(P * .30, .98, 1.06, .80), q(P * .58, .925, 1.00, .755), q(P * .86, .915, .84, .82), q(P, .955, .80, .90), q(P + M * .22, .90, .86, .80), q(P + M * .52, .845, .90, .715), q(P + M * .86, .83, .74, .72), q(P + M, .845, .71, .735), q(P + M + D * .28, .81, .80, .64), q(P + M + D * .55, .79, .82, .575), q(P + M + D, .74, .74, .52)], P + M + D)
    o, d, (A, P, D) = THUMB; out['thumb'] = Limb(o, d, PADN, (0, A, A + P), [(-1, 1.0, 1.0, 1.0), (A * .55, 1.10, 1.10, .98), (A, 1.05, .99, 1.00), (A + P * .45, .87, .90, .76), (A + P * .85, .90, .82, .81), (A + P, .95, .80, .86), (A + P + D * .30, .92, .89, .71), (A + P + D * .58, .87, .88, .61), (A + P + D, .76, .74, .50)], A + P + D, 0.2); return out

def rest(vox=.058):
    """the open hand"""
    H = limbs(); c = Clay((-10.2, -5.6, -2.7), (5.2, 19.4, 6.6), vox); c.D[:] = 9.; X, Y, Z = c.ax[0][:, None, None], c.ax[1][None, :, None], c.ax[2][None, None, :]; add = lambda s, k: c.add(s, k)
    add(Pa([(.05, -6.4, -.15), (.05, -3.4, -.15), (.08, -1.4, -.15), (.12, .4, -.15), (.2, 1.8, -.12)], [2.10, 2.05, 2.05, 2.20, 2.2], 6, (1.10, 1, .78)), .6)                              # wrist
    base = {'index': (-1.35, 1.6, -.15), 'middle': (-.25, 1.5, -.25), 'ring': (.75, 1.5, -.20), 'pinky': (1.65, 1.5, -.05)}
    for n in ORDER: k = FING[n][3]; add(Pa([base[n], tuple(Vector(base[n]).lerp(Vector(FING[n][0]), .5) + Vector((0, 0, -.12))), FING[n][0]], [1.18 * k, 1.12 * k, 1.05 * k], 6), .9)
    add(E((.55, 4.6, .05), (3.1, 4.4, 1.05)), 1.0)
    add(Pa([(2.15, 1.3, .30), (2.75, 3.4, .42), (3.05, 5.6, .30)], [1.15, 1.28, 1.05], 6), 1.0)                                                          # the little finger's side pad, rounder than the thumb's
    T = H['thumb']; add(Pa([(-1.30, 1.0, .55), tuple(T.o + T.d * 1.7 + Vector((.35, .1, .25))), tuple(T.o + T.d * 3.4 + Vector((.18, .05, .12))), tuple(T.o + T.d * 4.4)], [1.28, 1.50, 1.24, 1.05], 6), 1.1)      # the ball of the thumb
    add(Pa([(-2.75, 7.6, -.30), (-3.10, 6.2, .15), tuple(T.o + T.d * 4.0 + Vector((.35, .35, -.10)))], [.80, .74, .74], 6), 1.0); add(E((-2.35, 5.4, -.55), (.95, 2.2, .75), (0, 0, .22)), .9)                  # the fold between thumb and index, and the muscle behind it
    for a, b in zip(ORDER, ORDER[1:]):                                                                          # skin between the fingers: a rounded saddle, well past the knuckles
        A, B = H[a], H[b]; p, q = A.o + A.d * A.j[1] * .30, B.o + B.d * B.j[1] * .30; m = (p + q) / 2; add(E(m + Vector((0, -.42, .12)), (.62, .78, .74)), .55); c.push((p + q) / 2 + Vector((0, -1.0, 1.1)), (.55, .8, .5), .13)
    c.push((.35, 5.3, 1.25), (1.35, 1.9, .9), -.30); c.push((-.2, 2.4, 1.5), (.5, 1.4, .8), -.10)                       # the hollow of the palm, and the dip between its two pads
    for n in ('thumb',) + ORDER:
        L = H[n]; lo, hi, f = L.shape(); sl, x, y, z = c._cut(np.array(lo) - .3, np.array(hi) + .3); d = f(x, y, z).astype(np.float32); D = c.D[sl]; t, _, _ = L.local(x, y, z); P1 = L.j[1]; far = 1 - np.clip((t - P1 * (.18 if n != 'thumb' else .72)) / (P1 * (.30 if n != 'thumb' else .4)), 0, 1); k = .06 + (.62 if n != 'thumb' else 1.1) * far * far * (3 - 2 * far); h = np.clip(.5 + .5 * (D - d) / k, 0, 1); c.D[sl] = D + (d - D) * h - k * h * (1 - h)
    c.D = np.maximum(c.D, -3.9 - Y).astype(np.float32); c.soften(2)
    for pts, w, d in (([(-2.7, 7.9, 1), (-1.6, 7.3, 1), (-.55, 5.6, 1), (-.35, 4.0, 1), (-.45, 2.7, 1.3)], .15, .09), ([(-2.4, 7.7, 1), (-.8, 7.2, 1), (1.2, 6.2, 1), (3.2, 4.8, 1.3)], .16, .05), ([(-.9, 8.5, 1), (.7, 7.6, 1), (2.4, 6.9, 1), (4.1, 6.4, .8)], .16, .06), ([(-2.3, .15, 1.6), (0, -.1, 1.6), (2.3, .15, 1.5)], .12, .11), ([(-2.1, -.55, 1.6), (0, -.75, 1.6), (2.1, -.55, 1.5)], .11, .08)): c.crease(pts, w, d, .4, 7)
    return c, H

# ---------------- bones ----------------
def rot(a, t): a = np.array(a, float) / np.linalg.norm(a); K_ = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K_ + (1 - math.cos(t)) * K_ @ K_
def about(o, R): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.array(o) - R @ np.array(o); return M
def bones(H):
    """name: (parent, head, tail, bend axis, sideways axis, twist axis). Every joint of a finger bends round the same axis, so it curls in one plane"""
    B = {'hand': (None, Vector((0, 0, 0)), Vector((0, 4, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)))}
    for n in ('ring', 'pinky'): B['palm.' + n] = ('hand', Vector((.75 if n == 'ring' else 1.65, 1.5, -.1)), H[n].o.copy(), H[n].l, H[n].n, H[n].d)
    for n, L in H.items():
        for i in range(3): B['%s.%d' % (n, i + 1)] = (('%s.%d' % (n, i)) if i else ('palm.' + n if n in ('ring', 'pinky') else 'hand'), L.o + L.d * L.j[i] - L.n * .06, L.o + L.d * (L.j[i + 1] if i < 2 else L.L) - L.n * .06, L.l, L.n, L.d)
    B['arm'] = ('hand', Vector((0, 0, 0)), Vector((0, -4, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))); return B
def stand(B, A):
    """rest to posed matrix of every bone. A: name: (bend, sideways, twist) in degrees"""
    M = {}
    for n, (p, h, t, l, s, d) in B.items(): q = A.get(n, (0, 0, 0)); b, a, w = (0, 0, 0) if isinstance(q, np.ndarray) else np.radians(q); m = about(h, q if isinstance(q, np.ndarray) else rot(s, a) @ rot(l, b) @ rot(d, w)); M[n] = m if p is None else M[p] @ m
    return M
def solve(H, goal, start, steps=60):
    """finds the joint angles that put the joints where they are in a photo, inside what a real hand can do. goal: (bone, end 0..1, x, y, z, how sure in cm sideways, in depth)"""
    B = bones(H); names = [(n, k) for n in start for k in range(3) if start[n][k] is not None]; v0 = np.array([start[n][k][0] for n, k in names], float); sg = np.array([start[n][k][1] for n, k in names], float); lim = np.array([start[n][k][2] for n, k in names], float)
    rad = {n: [.93 * FING[n][3], .86 * FING[n][3], .78 * FING[n][3]] for n in ORDER}; rad['thumb'] = [1.1, .95, .88]; near = [((a, i), (b, j)) for a, b in (('index', 'middle'), ('middle', 'ring'), ('ring', 'pinky'), ('thumb', 'middle'), ('thumb', 'ring'), ('thumb', 'index')) for i in range(3) for j in range(3) if not (i == 0 and j == 0) and not (a == 'thumb' and i == 0)]
    def split(v): A = {n: [0, 0, 0] for n in start}; [A[n].__setitem__(k, x) for (n, k), x in zip(names, v)]; return A
    def place_(v):
        M = stand(B, split(v[:-4])); k, t = v[-4], v[-3:]; go = lambda n, p: (M[n] @ np.array([*p, 1]))[:3] * k + t; return M, go
    def seg(p, q, a, b):
        u, w, r = q - p, b - a, p - a; A_, C, Bq, D_, F_ = u @ u, w @ w, u @ w, u @ r, w @ r; de = A_ * C - Bq * Bq; s = np.clip((Bq * F_ - C * D_) / de, 0, 1) if de > 1e-9 else 0; t = np.clip((Bq * s + F_) / C, 0, 1); s = np.clip((Bq * t - D_) / A_, 0, 1); return np.linalg.norm(p + u * s - a - w * t)
    def cost(v):
        _, go = place_(v); r = []
        for n, e, x, y, z, a, b in goal: p = go(n, B[n][1].lerp(B[n][2], e)); r += [(p[0] - x) / a, (p[1] - y) / a, (p[2] - z) / b]
        r += list((v[:-4] - v0) / sg); r += list(np.maximum(0, lim[:, 0] - v[:-4]) / 1.5) + list(np.maximum(0, v[:-4] - lim[:, 1]) / 1.5); r.append((v[-4] - 1) / .05); E_ = {(f, i): (go('%s.%d' % (f, i + 1), B['%s.%d' % (f, i + 1)][1]), go('%s.%d' % (f, i + 1), B['%s.%d' % (f, i + 1)][2] - (H[f].d * rad[f][2] if i == 2 else Vector((0, 0, 0))))) for f in H for i in range(3)}
        for (a, i), (b, j) in near: r.append(max(0, (rad[a][i] + rad[b][j]) * v[-4] + .02 - seg(*E_[a, i], *E_[b, j])) / .06)
        return np.array(r)
    v = np.concatenate([v0, [1, 0, 0, 0]]); lam, r = 1.0, cost(v)
    for _ in range(steps):
        h = np.array([.05] * len(v0) + [.001] * 4); J = np.stack([(cost(v + np.eye(len(v))[i] * h[i]) - r) / h[i] for i in range(len(v))], 1); G = J.T @ J
        for _ in range(8):
            st = np.linalg.solve(G + lam * np.diag(np.diag(G) + 1e-9), -J.T @ r); r2 = cost(v + st)
            if r2 @ r2 < r @ r: v, r, lam = v + st, r2, lam * .4; break
            lam *= 3
        else: break
    M, go = place_(v); miss = [(n, e, round(float(math.hypot(*(go(n, B[n][1].lerp(B[n][2], e))[:2] - np.array([x, y])))), 2)) for n, e, x, y, *_ in goal]; return split(v[:-4]), float(v[-4]), v[-3:], miss

def weights(P, H):
    """how much each bone pulls each point: smooth across a joint, and never a neighbour's finger"""
    names = list(bones(H)); W = np.zeros((len(P), len(names)), np.float32); ix = {n: i for i, n in enumerate(names)}; sm = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1)); info = {}; base = {'index': (-1.35, 1.6, -.15), 'middle': (-.25, 1.5, -.25), 'ring': (.75, 1.5, -.20), 'pinky': (1.65, 1.5, -.05)}
    def away(a, b): a, b = np.array(a, np.float32), np.array(b, np.float32); d = b - a; t = np.clip((P - a) @ d / (d @ d), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1)
    for n, L in H.items():
        t = (P - np.array(L.o)) @ np.array(L.d); dist = away(L.o, L.o + L.d * (L.L - .5)) - (.9 if n != 'thumb' else 1.05)
        if n != 'thumb': dist = np.minimum(dist, away(base[n], L.o) - .95)
        info[n] = (t, dist)
    ds = np.stack([info[n][1] for n in H], 1); who = ds.argmin(1); t_ = np.stack([info[n][0] / H[n].j[1] for n in H], 1)[np.arange(len(P)), who]; th = list(H).index('thumb'); soft = np.where(who == th, .10 + .45 * (1 - sm((t_ - .55) / .5)), .07 + .50 * (1 - sm((t_ - .10) / .34))); q = np.exp(-(ds - ds.min(1)[:, None]) / soft[:, None]); q /= q.sum(1)[:, None]
    for i, (n, L) in enumerate(H.items()):
        t = info[n][0]; r = .9 if n != 'thumb' else 1.0; wd = (1.0, .74 * r, .66 * r) if n != 'thumb' else (1.2, .95, .75); S_ = [sm((t - j) / (2 * w) + .5) for j, w in zip(L.j, wd)]; own = [S_[0] - S_[1] * S_[0], S_[0] * S_[1] - S_[0] * S_[1] * S_[2], S_[0] * S_[1] * S_[2]]
        for k in range(3): W[:, ix['%s.%d' % (n, k + 1)]] += q[:, i] * own[k]
        left = q[:, i] * (1 - sum(own))
        if n in ('ring', 'pinky'): m = sm((P[:, 1] - 1.5) / 4.5); W[:, ix['palm.' + n]] += left * m; W[:, ix['hand']] += left * (1 - m)
        else: W[:, ix['hand']] += left
    a = (1 - sm((P[:, 1] + 1.5) / 2.3)) * W[:, ix['hand']]; W[:, ix['arm']] += a; W[:, ix['hand']] -= a; return names, W / W.sum(1)[:, None]

def rig(me, H, A, name='hand'):
    """a real armature with vertex groups on the mesh, posed. Gives back the mesh object and the armature"""
    B = bones(H); P = verts_np(me); names, W = weights(P, H); ob = link_ob(name, me); ad = bpy.data.armatures.new(name + '_rig'); ar = link_ob(name + '_rig', ad); bpy.context.view_layer.objects.active = ar; bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, h, t, l, s, d) in B.items(): b = ad.edit_bones.new(n); b.head, b.tail = V(*h), V(*t); b.align_roll(V(*s)); b.parent = ad.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='POSE'); M = stand(B, A); C = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    for n in B: ar.pose.bones[n].matrix = Matrix((C @ M[n] @ C.T).tolist()) @ ad.bones[n].matrix_local; bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode='OBJECT')
    for i, n in enumerate(names):
        g = ob.vertex_groups.new(name=n); w = W[:, i]; q = np.round(w * 250).astype(int)
        for k in np.unique(q[q > 0]): g.add(np.where(q == k)[0].tolist(), k / 250, 'REPLACE')
    m = ob.modifiers.new('bones', 'ARMATURE'); m.object = ar; m.use_deform_preserve_volume = True; s = ob.modifiers.new('keep shape', 'CORRECTIVE_SMOOTH'); s.factor, s.iterations, s.smooth_type = .5, 14, 'LENGTH_WEIGHTED'; bpy.context.view_layer.update(); return ob, ar
def aim_arm(A, way):
    """turns the forearm so that it points along way (in the finished picture), whatever the hand is doing"""
    M = stand(bones(limbs()), A)['hand'][:3, :3]; a, b = np.array([0, -1., 0]), M.T @ (np.array(way, float) / np.linalg.norm(way)); x = np.cross(a, b); A['arm'] = rot(x, math.acos(float(np.clip(a @ b, -1, 1)))) if np.linalg.norm(x) > 1e-6 else np.eye(3); print('SAY wrist bent %.0f degrees' % math.degrees(math.acos(float(np.clip(a @ b, -1, 1)))), flush=True); return A
def creases(P, N, D, H, A):
    """what bending does to the skin: P rest points, N posed normals, D posed points. Folds inside every bend, a fan of creases beside it, tight skin over the knuckle"""
    out = np.zeros(len(P), np.float32); g = lambda x, w: np.exp(-(x / w) ** 2)
    for n, L in H.items():
        x, y, z = P.T; t, u, v = L.local(x, y, z); a, bu, bo = (np.interp(t, L.S, q) for q in L.k); near = (np.sqrt((u / a) ** 2 + (v / np.where(v > 0, bu, bo)) ** 2) < 1.28).astype(np.float32); under, over, side = np.clip(v / bu, 0, 1) ** .7, np.clip(-v / bo, 0, 1) ** .8, np.clip(np.abs(u) / a, 0, 1) ** 2
        for i in (1, 2):
            b = max(0, math.sin(math.radians(min(90, max(0, A['%s.%d' % (n, i + 1)][0]))))); q = t - L.j[i]; k = .8 + .3 * (n == 'thumb'); out += near * under * (-.055 * (.35 + b) * (g(q - .02, .075) + .6 * g(q - .34, .06) + .6 * g(q + .32, .06)) + .022 * (.3 + b) * (g(q - .18, .08) + g(q + .16, .08))) * k
            out += near * over * -.016 * (g(q + .20, .045) + g(q, .05) + g(q - .20, .045)) * (1.1 - .6 * b); f = np.arctan2(v - bu * .75, q); r = np.hypot(v - bu * .75, q); out += near * side * b * .024 * np.cos(f * 8.5 + i) * g(r - .75, .45)
        if n != 'thumb': b = max(0, math.sin(math.radians(min(90, max(0, A[n + '.1'][0]))))); q = t - L.j[1] * .44; out += near * under * -.045 * (g(q, .08) + .5 * g(q + .30, .07)) * (t > 0)
    y = P[:, 1]; out += .040 * np.sin(y * 11.5 + np.sin(P[:, 0] * 1.3) * 1.2 + (P[:, 2] > 0) * .9) * g(y + .55, .75); return D + N * out[:, None]
def posed(ob): dg = bpy.context.evaluated_depsgraph_get(); return bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)

# ---------------- the pinch: joints measured off a photo of a hand holding a pill (33 pixels to the centimetre) ----------------
ph = lambda x, y: ((x - 560) / 33, (800 - y) / 33)
PINCH = [('hand', 0, *ph(548, 806), -.1, .30, .8), ('index.1', 0, *ph(772, 598), -1.0, .7, .8), ('index.2', 0, *ph(824, 506), 1.8, .22, .8), ('index.3', 0, *ph(808, 449), 3.0, .12, .6), ('index.3', .74, *ph(778, 408), 3.3, .09, .4), ('middle.1', 0, *ph(806, 636), -.8, .7, .8), ('middle.2', 0, *ph(817, 546), 3.3, .22, .8), ('middle.3', 0, *ph(745, 565), 4.3, .22, .8), ('middle.3', .74, *ph(689, 590), 3.9, .2, .7),
         ('ring.1', 0, *ph(818, 688), -.5, .7, .8), ('ring.2', 0, *ph(823, 606), 3.5, .22, .8), ('ring.3', 0, *ph(756, 620), 4.3, .22, .8), ('ring.3', .74, *ph(700, 643), 3.7, .2, .7), ('pinky.1', 0, *ph(804, 744), -.1, .7, .8), ('pinky.2', 0, *ph(808, 660), 3.1, .25, .8), ('pinky.3', 0, *ph(760, 672), 3.8, .25, .8), ('pinky.3', .72, *ph(716, 689), 3.2, .22, .7),
         ('thumb.2', 0, *ph(628, 590), 2.1, .22, .8), ('thumb.3', 0, *ph(682, 507), 2.9, .10, .6), ('thumb.3', .74, *ph(684, 416), 3.3, .08, .4)]
START = {'hand': ((-10, 40, (-80, 80)), (-48, 40, (-120, 40)), (-15, 40, (-80, 80))), 'palm.ring': ((4, 2, (0, 8)), None, None), 'palm.pinky': ((9, 3, (0, 16)), None, None)}
for n_, f_ in (('index', (55, 45, 25)), ('middle', (72, 95, 40)), ('ring', (76, 95, 40)), ('pinky', (76, 90, 38))): START[n_ + '.1'] = ((f_[0], 25, (-10, 92)), (0, 7, (-18, 18)), (0, 4, (-12, 12))); START[n_ + '.2'] = ((f_[1], 25, (0, 112)), None, None); START[n_ + '.3'] = ((f_[2], 14, (0, 78)), None, None)
START.update({'thumb.1': ((5, 25, (-35, 50)), (0, 30, (-55, 55)), (0, 25, (-50, 50))), 'thumb.2': ((8, 15, (-15, 55)), None, None), 'thumb.3': ((-16, 12, (-34, 75)), None, None)})

def build(part):
    """hand:blend saves the hand with its bones, posed, as tools/hand.blend: open it, go to Pose Mode and turn the bones for any other pose"""
    c, H = rest(.085); me = thin(c.mesh(), 60000); A, k, t, miss = solve(H, PINCH, START); aim_arm(A, (-.6, -.8, 0)); ob, ar = rig(me, H, A); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); ar.show_in_front = True; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'tools', 'hand.blend'), compress=True); print('SAY saved hand.blend', len(me.polygons), 'faces', flush=True)
