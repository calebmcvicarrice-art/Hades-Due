# Makes the light copy for phones: smaller pictures, fewer triangles, same game. The full models are only read.
# blender --background --factory-startup --python tools/phone.py -- 0/4 --out <folder>      parts 0/4 to 3/4 can run side by side, about 3 minutes.
# blender --background --factory-startup --python tools/phone.py -- code --out <folder>     copies the code and the sounds, a few seconds
# add names after the part to only make those
import bpy, os, sys, re, json, gzip, base64, shutil, struct, tempfile, numpy as np
from mathutils import kdtree
import OpenImageIO as oiio
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); args = sys.argv[sys.argv.index('--') + 1:]; i = args.index('--out'); OUT = args[i + 1]; del args[i:i + 2]
sys.path.insert(0, HERE); import kit; kit.OUT = os.path.join(OUT, 'models'); os.makedirs(kit.OUT, exist_ok=True); TMP = tempfile.mkdtemp()
first = args.pop(0); part, parts = map(int, first.split('/')) if first != 'code' else (999, 1000); SRC = os.path.join(ROOT, 'models'); names = args or [f[:-3] for f in sorted(os.listdir(SRC)) if f.endswith('.js') and f not in ('index.js', 'hair_tex.js', 'bars.js')]

# pictures: (colour, shine, bumps) in pixels across. Memory on the graphics card is what a phone runs out of first
BIG = {'wall': (2048, 512, 1024), 'floor': (1024, 512, 1024), 'arch': (1024, 512, 1024), 'head_skin': (1024, 512, 1024), 'machine_trim': (1024, 512, 1024), 'machine_body': (1024, 512, 1024), 'column': (1024, 512, 512), 'chest_skin': (1024, 512, 1024), 'chest_robe': (1024, 512, 512), 'head_crown': (1024, 512, 512), 'machine_jaw': (1024, 512, 512), 'machine_spine': (1024, 512, 512), 'pillar': (1024, 512, 512), 'storage': (1024, 512, 512), 'lectern': (1024, 512, 512), 'lectern_paper': (1024, 256, 256), 'jar_stand': (1024, 512, 512), 'arm_skin': (1024, 512, 512), 'arm_gear': (512, 256, 512), 'bars': (1024, 512, 512), 'door': (1024, 256, 512), 'grip_skin': (1024, 256, 512), 'stele': (1024, 512, 512), 'oracle': (1024, 512, 512), 'oracle_gear': (1024, 512, 512), 'oracle_mask': (1024, 512, 512), 'oracle_table': (1024, 512, 512), 'forge': (1024, 512, 1024), 'soul': (1024, 512, 512)}
def sizes(name, w): return BIG.get(name) or ((768, 384, 512) if name.startswith('relic_') and w > 1024 else (512, 256, 512) if w > 512 else (256, 256, 256))
# triangles: share kept, and the most one shape may have
def budget(name, n): keep, top = {'head_skin': (.5, 30000), 'head_hair': (.55, 125000), 'chest_skin': (.5, 16000), 'chest_robe': (.45, 26000), 'coin': (.45, 400), 'grip_gear': (1, 60000), 'arm_gear': (.6, 18000), 'machine_trim': (.3, 42000), 'oracle_gear': (.22, 32000), 'forge': (.22, 34000)}.get(name, (.28, 26000)); return min(max(n * keep, min(n, 1800)), top)

def ints(u, o, n, c, b): a = u[o:o + n * c * b].reshape(b, c, n).astype(np.int64); return sum(a[k] << 8 * k for k in range(b))
def decode(u, base, h):
    n, x = h['n'], h['x']; o = base + h['off']; v = ints(u, o + h['ix'][0], x, 1, h['ix'][1])[0]; top = np.concatenate([[0], np.cumsum(v == 0)[:-1]]); d = {'idx': (top - v).astype(np.int64)}
    for k, long in (('position', 'POSITION'), ('normal', 'NORMAL'), ('uv', 'TEXCOORD_0'), ('color', 'COLOR_0'), ('skinIndex', 'JOINTS_0'), ('skinWeight', 'WEIGHTS_0')):
        a = h.get(k)
        if not a: continue
        q = ints(u, o + a['at'], n, a['c'], a['b']); t = np.cumsum((q >> 1) ^ -(q & 1), axis=1).T
        if 'oct' in a:
            xy = t / a['oct'] * 2 - 1; z = 1 - np.abs(xy).sum(1); low = z < 0; s = np.where(xy < 0, -1, 1); f = np.where(low[:, None], (1 - np.abs(xy[:, ::-1])) * s, xy); r = np.concatenate([f, z[:, None]], 1); d[long] = r / np.linalg.norm(r, axis=1, keepdims=True)
        else: d[long] = t * a.get('k', 1) + np.array(a.get('lo', [0] * a['c']))
    return d
def lighter(d, want):
    """fewer triangles. Bumps, colours and bones are looked up on the full shape afterwards, so shading stays put"""
    P, idx = d['POSITION'], d['idx']; tris = len(idx) // 3
    if tris <= want * 1.05: return d
    size = float((P.max(0) - P.min(0)).max()); key = np.round(P / size * 60000).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[idx].reshape(-1, 3); ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F = F[ok]; V = P[first] / size
    me = bpy.data.meshes.new('m'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, len(F) * 3, 3, dtype=np.int32)); uv = 'TEXCOORD_0' in d
    if uv: me.uv_layers.new(name='UVMap').data.foreach_set('uv', d['TEXCOORD_0'][idx.reshape(-1, 3)[ok].ravel()].astype(np.float32).ravel())
    me.update(); lo = kit.evaluate(me, 'DECIMATE', ratio=want / len(F), use_collapse_triangulate=True); lo.calc_loop_triangles(); m = len(lo.loop_triangles)
    vi = np.empty(m * 3, np.int32); lo.loop_triangles.foreach_get('vertices', vi); li = np.empty(m * 3, np.int32); lo.loop_triangles.foreach_get('loops', li); Q = np.empty(len(lo.vertices) * 3, np.float32); lo.vertices.foreach_get('co', Q); Q = Q.reshape(-1, 3).astype(np.float64)
    tree = kdtree.KDTree(len(V))
    for k, p in enumerate(V): tree.insert(p, k)
    tree.balance(); near = np.array([tree.find(p)[1] for p in Q]); a, b, c = (Q[vi[k::3]] for k in range(3)); fn = np.cross(b - a, c - a); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); fn = np.repeat(fn, 3, 0)
    o = np.argsort(inv, kind='stable'); start = np.searchsorted(inv[o], np.arange(len(V))); count = np.bincount(inv, minlength=len(V)); g = near[vi]; N = d['NORMAL']; best = np.full(len(vi), -9.0); pick = o[start[g]]
    for k in range(min(12, int(count.max()))): cand = o[np.minimum(start[g] + k, len(o) - 1)]; s = np.where(k < count[g], (N[cand] * fn).sum(1), -9); w = s > best; pick = np.where(w, cand, pick); best = np.where(w, s, best)
    U = np.zeros((len(vi), 2))
    if uv: q = np.empty(len(lo.loops) * 2, np.float32); lo.uv_layers[0].data.foreach_get('uv', q); U = q.reshape(-1, 2)[li].astype(np.float64)
    n = N[pick]; _, f2, i2 = np.unique(np.concatenate([vi[:, None], np.round(n * 100).astype(np.int64), np.round(U * 16000).astype(np.int64)], 1), axis=0, return_index=True, return_inverse=True); e = {'idx': i2.ravel().astype(np.uint32), 'POSITION': Q[vi[f2]] * size, 'NORMAL': n[f2]}
    if uv: e['TEXCOORD_0'] = U[f2]
    for k in ('COLOR_0', 'JOINTS_0', 'WEIGHTS_0'):
        if k in d: e[k] = d[k][first[near[vi[f2]]]]
    bpy.data.meshes.remove(me); return e
def picture(raw, w, q):
    a, b = os.path.join(TMP, 'a.jpg'), os.path.join(TMP, 'b.jpg'); open(a, 'wb').write(raw); im = oiio.ImageBuf(a); s = im.spec()
    if s.width > w: im = oiio.ImageBufAlgo.resize(im, 'lanczos3', 0, oiio.ROI(0, w, 0, max(1, s.height * w // s.width), 0, 1, 0, s.nchannels))
    o = oiio.ImageSpec(im.spec().width, im.spec().height, 3, 'uint8'); o.attribute('Compression', 'jpeg:%d' % q); f = oiio.ImageOutput.create(b); f.open(b, o); f.write_image(im.get_pixels('uint8')[..., :3]); f.close(); return open(b, 'rb').read()

was = now = t0 = t1 = card = 0
for name in names[part::parts]:
    text = open(os.path.join(SRC, name + '.js')).read(); m = re.match(r'MODEL\("([^"]+)","([^"]*)",\[(.*)\]\);\s*$', text, re.S); u = np.frombuffer(gzip.decompress(base64.b64decode(m.group(2))), np.uint8); hl = struct.unpack('<I', u[:4].tobytes())[0]; prims = []; x0 = x1 = 0
    for h in json.loads(u[4:4 + hl].tobytes()):
        d = decode(u, 4 + hl, h); n = len(d['idx']) // 3; e = lighter(d, budget(name, n)); x0 += n; x1 += len(e['idx']) // 3; prims.append((h['name'], e, h['kind']))
    pics = [base64.b64decode(p) for p in re.findall(r'"([^"]*)"', m.group(3))]
    if pics: w0 = oiio.ImageBuf; open(os.path.join(TMP, 'w.jpg'), 'wb').write(pics[0]); w = w0(os.path.join(TMP, 'w.jpg')).spec().width; pics = [picture(p, s, q) for p, s, q in zip(pics, sizes(name, w), (82, 76, 80))]
    head, body = [], bytearray()
    for node, d, kind in prims: info, b = kit.pack_mesh(d); info.update(name=node, kind=kind, off=len(body)); head.append(info); body += b
    j = json.dumps(head, separators=(',', ':')).encode(); gz = gzip.compress(struct.pack('<I', len(j)) + j + bytes(body), 9, mtime=0); e = lambda b: base64.b64encode(b).decode(); path = os.path.join(kit.OUT, name + '.js')
    with open(path + '.part', 'w') as f: f.write('MODEL("%s","%s",[%s]);\n' % (name, e(gz), ','.join('"%s"' % e(b) for b in pics)))
    os.replace(path + '.part', path); size = os.path.getsize(path); was += len(text); now += size; t0 += x0; t1 += x1; print('SAY %-16s %7d -> %6d triangles, %5.1f -> %4.2f MB' % (name, x0, x1, len(text) / 1048576, size / 1048576), flush=True)
if first == 'code':
    for f in ('logic.js', 'font.js', 'ui.js', 'sprites.js', 'relics.js', 'render.js', 'phone.js', 'sound.js', 'boot.js', 'game.js'): shutil.copy2(os.path.join(ROOT, f), OUT)
    for f in ('index.js', 'hair_tex.js'): shutil.copy2(os.path.join(SRC, f), kit.OUT)
    os.makedirs(os.path.join(OUT, 'fonts'), exist_ok=True); shutil.copy2(os.path.join(ROOT, 'fonts', 'OFL.txt'), os.path.join(OUT, 'fonts'))
    shutil.copytree(os.path.join(ROOT, 'sounds'), os.path.join(OUT, 'sounds'), dirs_exist_ok=True); s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read(); mark = '<title>Elysium or Bust</title>'; assert mark in s
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(s.replace(mark, mark + '\n<meta name="claude:search" content="Elysium or Bust: a 3D roguelike slot machine game set in a torch-lit Greek underworld cell. You pull a lever, win coins, buy relics from the gods and pay Hades before your spins run out. Dark and gold, played sideways on a phone, similar to CloverPit. Play money only.">\n<script>window.PHONE=true</script>'))
print('SAY part %d: %.1f -> %.1f MB, %d -> %d triangles' % (part, was / 1048576, now / 1048576, t0, t1)); print('ALLOK', flush=True)
