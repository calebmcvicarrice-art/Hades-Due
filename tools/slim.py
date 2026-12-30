# Saves the pictures inside finished models again at a lighter JPEG quality (colour 92, shine 90, bumps 91), without baking anything.
# blender --background --factory-startup --python tools/slim.py -- all        or: -- arch machine_trim [--out <folder>] [--check]
import bpy, base64, os, re, sys, tempfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'models'); OUT = SRC; args = sys.argv[sys.argv.index('--') + 1:]
CHECK = '--check' in args; args = [a for a in args if a != '--check']; QUALITY = (92, 90, 91); TMP = tempfile.mkdtemp()
if '--out' in args: i = args.index('--out'); OUT = args[i + 1]; del args[i:i + 2]
names = [f[:-3] for f in sorted(os.listdir(SRC)) if f.endswith('.js') and f not in ('index.js', 'hair_tex.js')] if args == ['all'] else args

def pixels(path):
    im = bpy.data.images.load(path); im.colorspace_settings.name = 'Non-Color'; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); return im, a

before = after = 0
for name in names:
    src = os.path.join(SRC, name + '.js'); text = open(src).read(); m = re.match(r'MODEL\("([^"]+)","([^"]*)",\[(.*)\]\);\s*$', text, re.S)
    if not m: print('SKIP', name); continue
    pics = re.findall(r'"([^"]*)"', m.group(3)); out = []
    for k, p in enumerate(pics):
        raw = base64.b64decode(p); a, b = os.path.join(TMP, 'a%d.jpg' % k), os.path.join(TMP, 'b%d.jpg' % k); open(a, 'wb').write(raw); im, px = pixels(a); w, h = im.size
        new = bpy.data.images.new('n', w, h, alpha=False); new.colorspace_settings.name = 'Non-Color'; new.pixels.foreach_set(px); new.file_format = 'JPEG'; new.save(filepath=b, quality=QUALITY[k % 3]); small = open(b, 'rb').read()
        if CHECK: im2, px2 = pixels(b); d = (px2 - px).reshape(-1, 4)[:, :3] * 255; print('SAY %s picture %d: %d -> %d KB, average change %.2f of 255, worst 1%% %.1f' % (name, k, len(raw) // 1024, len(small) // 1024, np.abs(d).mean(), np.percentile(np.abs(d), 99)), flush=True); bpy.data.images.remove(im2)
        out.append(p if len(small) > len(raw) * .92 else base64.b64encode(small).decode()); bpy.data.images.remove(im); bpy.data.images.remove(new)
    new_text = 'MODEL("%s","%s",[%s]);\n' % (m.group(1), m.group(2), ','.join('"%s"' % q for q in out)); dst = os.path.join(OUT, name + '.js')
    with open(dst + '.part', 'w') as f: f.write(new_text)
    os.replace(dst + '.part', dst); before += len(text); after += len(new_text)
print('SAY total %.1f -> %.1f MB' % (before / 1048576, after / 1048576), flush=True); print('ALLOK', flush=True)
