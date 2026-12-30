# Hair and fur made of strand cards: a shared strand texture, and strips that carry it.
import kit
from kit import *

COLS = 4            # clumps in the texture: full, medium, wispy, a few loose strands

def strand_texture(W=1024, H=2048, seed=4):
    """returns (rgba, normal) float images, root at the top, tips at the bottom"""
    rng = np.random.default_rng(seed); W2 = W * 2; Z = np.full((H, W2), -1, np.float32); L = np.zeros((H, W2), np.float32); NX = np.zeros((H, W2), np.float32); cw = W2 // COLS
    for col, (n, conv, wid) in enumerate(((74, .35, 7.5), (46, .5, 7), (22, .55, 6), (9, .4, 5))):
        for s in range(n):
            x0 = rng.uniform(-.44, .44) * cw; ln = rng.uniform(.62, 1.0) if col < 3 else rng.uniform(.75, 1.0); zs = rng.random(); w = wid * rng.uniform(.6, 1.15); lum = rng.uniform(.5, 1.0) * (.5 + .5 * zs)
            y = np.arange(int(H * rng.uniform(0, .035)), int(H * ln)); t = y / H; a, f, ph = rng.uniform(2, 9), rng.uniform(.8, 2.2), rng.uniform(0, 6.3)
            xc = (col + .5) * cw + x0 * (1 - conv * t ** 1.5) + a * np.sin(f * t * 6.3 + ph) * np.minimum(t * 4, 1) + rng.uniform(-14, 14) * t * t
            hw = w * (1 - .9 * (t / ln) ** 2.5) * np.minimum(.25 + (y - y[0]) / H * 14, 1)
            for o in range(-int(w) - 2, int(w) + 3):
                px = np.floor(xc).astype(int) + o; d = (px + .5 - xc) / np.maximum(hw, .3); ok = (np.abs(d) < 1) & (px >= col * cw + 2) & (px < (col + 1) * cw - 2); r, p, q = y[ok], px[ok], d[ok]
                z = zs + .06 * np.sqrt(1 - q * q); m = z > Z[r, p]; r, p, q = r[m], p[m], q[m]; Z[r, p] = z[m]; NX[r, p] = q; L[r, p] = lum * (.72 + .28 * np.sqrt(1 - q * q))
    A = (Z >= 0).astype(np.float32); f2 = lambda a: a.reshape(H, W, 2).mean(2); al = f2(A); lum = f2(L * A) / np.maximum(al, 1e-3); nx = f2(NX * A) / np.maximum(al, 1e-3)
    lum = np.where(al > .02, lum, .5); nx = np.where(al > .02, nx, 0) * .85; nz = np.sqrt(np.maximum(0, 1 - nx * nx))
    return np.stack([lum, lum, lum, al], 2), np.stack([nx * .5 + .5, np.full_like(nx, .5), nz * .5 + .5], 2)

def save_png(a, path, alpha):
    """a: (h, w, 3 or 4) with row 0 at the top"""
    h, w = a.shape[:2]; px = np.ones((h, w, 4), np.float32); px[..., :a.shape[2]] = a; i = bpy.data.images.new('x', w, h, alpha=alpha); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'
    i.pixels.foreach_set(px[::-1].ravel()); i.file_format = 'PNG'; i.filepath_raw = path; i.save(); bpy.data.images.remove(i)

def write_texture():
    """models/hair_tex.js: the texture every hair and fur model shares"""
    a, n = strand_texture(); pa, pn = os.path.join(TMP, 'hair.png'), os.path.join(TMP, 'hair_n.png'); save_png(a, pa, True); save_png(n, pn, False)
    os.makedirs(kit.OUT, exist_ok=True); b = lambda p: 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
    with open(os.path.join(kit.OUT, 'hair_tex.js'), 'w') as f: f.write('MODEL.hair={map:"%s",normal:"%s"};\n' % (b(pa), b(pn)))
    print('MODEL hair_tex %d KB' % ((os.path.getsize(pa) + os.path.getsize(pn)) // 1024), flush=True); return pa, pn

def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def gradient(sdf, P, e=.004):
    return unit(np.stack([sdf(P + np.array(d) * e) - sdf(P - np.array(d) * e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1))

def grow(roots, dirs, length, sdf, steps=18, gravity=.35, stiff=.8, lift=.02, field=None, keep=None):
    """let strands grow from roots: they fall, and slide along whatever sdf says is solid.
    field(P, t) gives an extra pull, keep(P, t) may move points afterwards"""
    N = len(roots); P = roots.copy(); D = unit(dirs); out = [P.copy()]; st = (np.asarray(length) / (steps - 1)).reshape(-1, 1); lift = np.broadcast_to(np.asarray(lift, np.float64), (N,))
    for i in range(1, steps):
        t = i / (steps - 1); a = D * stiff + np.array([0, -gravity, 0]) * (1 + t)
        if field is not None: a = a + field(P, t)
        D = unit(a); Q = P + D * st
        for _ in range(3):
            d = sdf(Q); need = lift * min(1, t * 5) + .002; push = np.maximum(need - d, 0)[:, None]
            if push.max() <= 0: break
            Q = Q + gradient(sdf, Q) * push
        if keep is not None: Q = keep(Q, t)
        D = unit(Q - P); P = P + D * st; out.append(P.copy())
    return np.stack(out, 1)

def waves(paths, out, amp, freq, seed=1, scale=9.0, start=.12):
    """neighbouring strands wave together, more towards the tips"""
    N, M, _ = paths.shape; T = unit(np.gradient(paths, axis=1)); side = unit(np.cross(T, out)); t = np.linspace(0, 1, M)[None, :]; r = paths[:, 0]
    ph = np.array([noise.noise(Vector(tuple(float(a) * scale for a in q)) + Vector((seed, 0, 0))) for q in r]) * 6; ph2 = np.array([noise.noise(Vector(tuple(float(a) * scale for a in q)) + Vector((0, seed, 5))) for q in r]) * 6
    k = np.clip((t - start) / .35, 0, 1) * np.asarray(amp).reshape(-1, 1)
    return paths + side * (np.sin(t * freq * 6.28 + ph[:, None]) * k)[..., None] + out * (np.sin(t * freq * 5.1 + ph2[:, None]) * k * .6)[..., None]

def clump(paths, guides, amount, parted=False):
    """pull strands towards the nearest guide as they get longer: gives locks"""
    d = ((paths[:, 0][:, None] - guides[:, 0][None]) ** 2).sum(-1); m = paths.shape[1] // 2
    if parted: d = d + 9 * (np.sign(paths[:, m, 0])[:, None] != np.sign(guides[:, m, 0])[None])          # never across the parting, that would pull a lock through the face
    g = guides[d.argmin(1)]; t = np.linspace(0, 1, paths.shape[1])[None, :, None]; k = amount * t ** 1.1
    return paths * (1 - k) + (g + (paths[:, :1] - g[:, :1]) * (1 - t * .75)) * k

def cards(paths, out, width, col, shade, variant, across=2, bulge=.2, twist=None, tip=.35, soft=.75, sdf=None):
    """strips along the paths. out: which way is outside, shade: (N, M) baked light"""
    N, M, _ = paths.shape; T = unit(np.gradient(paths, axis=1)); S_ = unit(np.cross(T, out)); O = unit(np.cross(S_, T))
    if twist is not None: a = np.asarray(twist).reshape(-1, 1, 1); S_, O = S_ * np.cos(a) + O * np.sin(a), O * np.cos(a) - S_ * np.sin(a)
    t = np.linspace(0, 1, M)[None, :]; w = np.asarray(width).reshape(-1, 1) * (.5 + .5 * np.sin(np.minimum(t * 2.6, 1) * math.pi / 2)) * (1 - tip * t ** 3); k = across + 1; q = np.linspace(-1, 1, k)
    P = paths[:, :, None] + S_[:, :, None] * (q[None, None, :] * w[..., None] * .5)[..., None] + O[:, :, None] * ((1 - q ** 2)[None, None, :] * w[..., None] * bulge)[..., None]
    if sdf is not None:                                                                         # wide locks wrap round the head instead of slicing into it
        g = np.minimum(1, t * 7)[..., None]; gap = (.0025 + .0065 * ((np.arange(N) * .618) % 1))[:, None, None] * g - .005 * (1 - g); Q = P.reshape(-1, 3).astype(np.float64); gap = np.broadcast_to(gap, (N, M, k)).ravel()
        for _ in range(4):
            miss = gap - sdf(Q); m = miss > 1e-4
            if not m.any(): break
            Q[m] += gradient(sdf, Q[m]) * miss[m][:, None]
        P = Q.reshape(N, M, k, 3)
    n = unit(out[:, :, None] * soft + O[:, :, None] * (1 - soft) + S_[:, :, None] * (q * .45)[None, None, :, None]); U = np.empty((N, M, k, 2), np.float32)
    U[..., 0] = (np.asarray(variant).reshape(-1, 1, 1) + .5 + q[None, None, :] * .485) / COLS; U[..., 1] = t[..., None] * .985 + .005
    C = np.broadcast_to((np.asarray(col)[:, None, None] * np.asarray(shade)[:, :, None, None]), (N, M, k, 3)); i = np.arange(N * M * k).reshape(N, M, k); a, b, c, d = i[:, :-1, :-1], i[:, 1:, :-1], i[:, 1:, 1:], i[:, :-1, 1:]
    f = np.stack([a, d, c, a, c, b], -1).reshape(N, -1, 3); fn = np.cross(P.reshape(-1, 3)[f[:, 0, 1]] - P.reshape(-1, 3)[f[:, 0, 0]], P.reshape(-1, 3)[f[:, 0, 2]] - P.reshape(-1, 3)[f[:, 0, 0]]); flip = (fn * O[:, 0]).sum(1) < 0; f[flip] = f[flip][..., ::-1]
    return {'POSITION': P.reshape(-1, 3).astype(np.float32), 'NORMAL': n.reshape(-1, 3).astype(np.float32), 'TEXCOORD_0': U.reshape(-1, 2), 'COLOR_0': np.clip(C, 0, 1).reshape(-1, 3).astype(np.float32) ** 2.2, 'idx': f.reshape(-1).astype(np.uint32)}

def join(parts):
    """several card sets as one mesh"""
    o = 0; idx = []
    for p in parts: idx.append(p['idx'] + o); o += len(p['POSITION'])
    r = {k: np.concatenate([p[k] for p in parts]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'COLOR_0')}; r['idx'] = np.concatenate(idx).astype(np.uint32); return r

def write_hair(name, d):
    if not wanted(name): return
    n = write_model(name, [(name, d, False)], [], plain=True); BUILT.append(name); print('MODEL %s %d tris %d KB' % (name, len(d['idx']) // 3, n // 1024), flush=True)

def preview_hair(d, png, name='hair'):
    """the same cards as a Blender object, for test pictures"""
    me = bpy.data.meshes.new(name); p = d['POSITION']; me.from_pydata(np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1).tolist(), [], d['idx'].reshape(-1, 3).tolist()); me.update(); u = d['TEXCOORD_0'][d['idx']].copy(); u[:, 1] = 1 - u[:, 1]
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', u.ravel()); a = me.attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([d['COLOR_0'], np.ones((len(p), 1), np.float32)], 1).ravel())
    n = d['NORMAL']; me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.normals_split_custom_set_from_vertices(np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1).tolist())
    m = bpy.data.materials.new('hair'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(png, check_existing=True); i.image.colorspace_settings.name = 'Non-Color'
    x = t.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; q = t.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'Tint'; t.links.new(i.outputs[0], x.inputs[0]); t.links.new(q.outputs[0], x.inputs[1]); t.links.new(x.outputs[0], b.inputs['Base Color']); t.links.new(i.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .38
    me.materials.append(m); return link_ob(name, me)

def build(part): write_texture()
