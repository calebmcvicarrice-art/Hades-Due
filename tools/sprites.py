# Renders the reel symbols and the black-figure paintings into ../sprites.js.
# blender --background --factory-startup --python tools/sprites.py -- [0 1 2 ... tentacle tooth luck mino deer doom dog] [--size 256] [--out folder]
# With names it only renders those symbols to PNG files in the folder; without, --pack collects them into sprites.js.
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import *
import symbols
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opt(name, d):
    if name in args: i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return d
SIZE, DIR = int(opt('--size', 256)), opt('--out', TMP); pack = '--pack' in args
FINE = {'leather': 1.1, 'feather': .55, 'wood': .5, 'rope': .5, 'hair': .5}          # small patterns for these, or they look like cracked mud
HUE = (0xffc850, 0xc878ff, 0xfff0d0, 0x7df0a0, 0xff7a50, 0x6aa8ff, 0xfff080, 0x50ffdc)

def stage():
    w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True; t = w.node_tree; b = t.nodes['Background']; g = t.nodes.new('ShaderNodeTexGradient'); c = t.nodes.new('ShaderNodeTexCoord'); m = t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value = (0, math.radians(90), 0); m.inputs['Location'].default_value = (.5, 0, 0); m.inputs['Scale'].default_value = (.5, .5, .5)
    r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.05, .045, .05, 1); r.color_ramp.elements[1].color = (1.0, .93, .82, 1); r.color_ramp.elements[0].position = .25; t.links.new(c.outputs['Generated'], m.inputs[0]); t.links.new(m.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = .55
def lamp(pos, size, power, col, at=(0, 0, 0)):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = [x ** 2.2 for x in hexc(col)] if isinstance(col, int) else col; o = link_ob('l', l); o.location = V(*pos); o.rotation_euler = (V(*at) - V(*pos)).to_track_quat('-Z', 'Y').to_euler(); return o

def tentacle():
    """the kraken's arm that reaches down over the reels: straight, suckers to the front, tip at the bottom"""
    from relics_poseidon import arm
    way = [(0, 2.62 - i * .19, 0, .335 - .0105 * i) for i in range(20)] + [(-.02, -1.20, 0, .125), (-.06, -1.42, .02, .100), (-.08, -1.64, .05, .078), (-.03, -1.86, .08, .058), (.07, -1.99, .10, .042), (.15, -1.94, .11, .030), (.15, -1.83, .11, .020), (.09, -1.81, .11, .010)]
    pp, rr = spline([q[:3] for q in way], [q[3] for q in way], 7); pp = [Vector(q) for q in pp]; return arm(pp, rr, [Vector((.30 * math.sin(i * .055), 0, 1)).normalized() for i in range(len(pp))], K('tentacle', 0x128694))
def molar():
    """the tooth that sticks in a reel symbol (Rotten Jaw): crown up, leaning, bloody at the root"""
    from bones import tooth
    return turned(tooth(0, 9000), .22, -.45, -.38)
def luck():
    """the knucklebone on the Oracle's luck shard"""
    from oracle import knuckle
    return turned(knuckle(20000), .30, -.55, -.42)
def mino():
    """the Minotaur who walks the board. In sprites.js he is s8, the tile after the eight symbols"""
    from beasts import minotaur
    return minotaur()
def doom():
    """the burning skull of a double or nothing. In sprites.js it is s9"""
    from beasts import doom
    return doom()
def dog():
    """Cerberus, who lies on a whole column: four tiles tall"""
    from beasts import dog
    return dog()
def hind():
    """the Golden Hind in full leap, she crosses the reels on a free spin"""
    from relics_more import deer
    return deer(True)
PICS = {'tentacle': tentacle, 'tooth': molar, 'luck': luck, 'mino': mino, 'deer': hind, 'doom': doom, 'dog': dog}
def mottle(P, N, base):
    C = base['rgb'].copy(); on = C[:, 0] < .2; q = np.array([noise.noise(Vector(p) * 2.3) + .5 * noise.noise(Vector(p) * 6.1) for p in P[on].tolist()], np.float32); k = np.clip(.10 + q * 1.4, 0, .8)[:, None]; C[on] = C[on] * (1 - k) + np.array([[.07, .15, .33]], np.float32) * k; return C
def draw(i):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    long = i == 'tentacle'; parts = PICS[i]() if i in PICS else symbols.ICONS[i](); hot = [p for p in parts if kind_of(p[1]) == 'glow']; lit = [p for p in parts if kind_of(p[1]) != 'glow']; me, cols = mesh_from('s', lit); fix_normals(me); ob = link_ob('s', me); ks, slot = [], []
    for (vs, fs), c in lit:
        k = kind_of(c) or 'stone'
        if k not in ks: ks.append(k)
        slot += [ks.index(k)] * len(fs)
    for k in ks:
        m, (t, out, ends, tgt) = material(k, .16 if long else FINE.get(k, .30)); t.links.new(ends[3].outputs[0], out.inputs[0]); me.materials.append(m)
    me.polygons.foreach_set('material_index', slot); finish_mesh(me, 40)
    paint_mesh(me, {'rgb': np.array([c[:3] for c in cols], np.float32)}, None, mottle if long else getattr(__import__('beasts'), {'mino': 'hide', 'dog': 'dog_fur', 'doom': 'doom_bone'}[i]) if i in ('mino', 'dog', 'doom') else None); gr, part = [], []
    for j, ((vs, fs), c) in enumerate(lit): a, u = grain(vs, fs); gr.append(a); part.append(np.stack([np.full(len(vs), (j * .618) % 1, np.float32), u, np.zeros(len(vs), np.float32)], 1))
    for nm, a in (('Grain', np.concatenate(gr)), ('Part', np.concatenate(part))): q = me.attributes.get(nm) or me.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); q.data.foreach_set('vector', a.astype(np.float32).ravel())
    for j, ((vs, fs), c) in enumerate(hot):
        m2, _ = mesh_from('g', [((vs, fs), c)]); fix_normals(m2); m2.polygons.foreach_set('use_smooth', np.ones(len(m2.polygons), bool)); link_ob('g', m2); q = bpy.data.materials.new('g'); q.use_nodes = True; q.node_tree.nodes.clear(); e = q.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*[x ** 2.2 for x in c], 1); e.inputs[1].default_value = 3.0; o = q.node_tree.nodes.new('ShaderNodeOutputMaterial'); q.node_tree.links.new(e.outputs[0], o.inputs[0]); m2.materials.append(q)
    stage()
    if long:
        for y in (-1.6, 0, 1.6): lamp((-1.7, y + 1.1, 2.4), 1.0, 70, 0xfff0dc, (0, y, 0)); lamp((1.8, y + .3, -1.0), .8, 110, 0x50ffe0, (0, y, 0)); lamp((-1.9, y, -1.0), .8, 60, 0x4a90ff, (0, y, 0))
    else: lamp((-1.6, 2.2, 2.6), 1.4, 125, 0xfff0dc); lamp((1.9, .4, 2.6), 2.0, 32, 0xdfe6ff); rim = {'mino': 0xff4a28, 'deer': 0xffd070, 'doom': 0xff5a20, 'dog': 0x40ff90}.get(i, 0xffb070) if i in PICS else HUE[i]; q = .42 if i == 'doom' else 1; lamp((2.0, 1.3, -1.4), .9, 110 * q, rim); lamp((-2.1, .2, -1.2), .9, 70 * q, rim)
    if i == 'doom':
        from skull import socket
        for d in (-1, 1): x, y, z = socket(d); l = bpy.data.lights.new('l', 'POINT'); l.energy = 1.5; l.color = (1, .16, .02); l.shadow_soft_size = .02; link_ob('l', l).location = V(x, y, z + .035)
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; P = np.array([tuple(T(v)) for (vs, fs), c in parts for v in vs]); lo, hi = P.min(0), P.max(0); cam.ortho_scale = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.05; co = link_ob('c', cam); co.location = V((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 6); co.rotation_euler = (math.pi / 2, 0, 0); scene.camera = co; r = scene.render; r.resolution_x = r.resolution_y = SIZE
    if long: cam.ortho_scale = 4.6; co.location = V(0, .28, 6); r.resolution_x, r.resolution_y = 224, 1288          # 280 pixels to a reel symbol
    if i == 'dog': cam.ortho_scale = 3.72; co.location = V(0, .10, 6); r.resolution_x, r.resolution_y = 256, 1024
    r.resolution_percentage = 100; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = os.path.join(DIR, 'tentacle.png' if long else i + '.png' if i in PICS else 'sym%d.png' % i)
    scene.cycles.samples = 96; scene.cycles.use_denoising = True; scene.cycles.max_bounces = 5; scene.view_settings.view_transform = 'Standard'; scene.view_settings.exposure = 0; bpy.ops.render.render(write_still=True); print('SAY symbol %s, %d triangles' % (i, sum(len(p.vertices) - 2 for p in me.polygons)), flush=True)

if pack:
    p = os.path.join(ROOT, 'sprites.js'); s = open(p).read(); n = 0
    for i in range(8):
        f = os.path.join(DIR, 'sym%d.png' % i)
        if os.path.exists(f): s, k = re.subn(r's%d:"data:image/png;base64,[^"]+"' % i, lambda m: 's%d:"data:image/png;base64,%s"' % (i, base64.b64encode(open(f, 'rb').read()).decode()), s); n += k
    for file, nm in (('tentacle', 'tentacle'), ('tooth', 'tooth'), ('luck', 'luck'), ('mino', 's8'), ('deer', 'deer'), ('doom', 's9'), ('dog', 'dog')):
        f = os.path.join(DIR, file + '.png')
        if os.path.exists(f): s = re.sub(r',%s:"[^"]*"' % nm, '', s); s = s[:s.rindex('}')] + ',%s:"data:image/png;base64,%s"' % (nm, base64.b64encode(open(f, 'rb').read()).decode()) + s[s.rindex('}'):]; n += 1
    open(p, 'w').write(s.replace('tools/build_sprites.py', 'tools/sprites.py')); print('SAY packed %d symbols, %d KB' % (n, len(s) // 1024))
else:
    for a in args: draw(int(a) if a.isdigit() else a)
