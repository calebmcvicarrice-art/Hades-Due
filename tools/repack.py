# Turns models written as plain glb files into the squeezed format. blender --background --factory-startup --python tools/repack.py -- <from folder> <to folder>
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import *
src, dst = sys.argv[-2:]; kit.OUT = dst; a = b = 0
for f in sorted(os.listdir(src)):
    s = open(os.path.join(src, f)).read(); m = re.match(r'MODEL\("(\w+)","([^"]+)"\);', s) if (re := __import__('re')) else None
    if not m: continue
    u = base64.b64decode(m.group(2)); n = struct.unpack('<I', u[12:16])[0]; js = json.loads(u[20:20 + n]); raw = u[28 + n:]; cut = lambda i: (lambda v: raw[v['byteOffset']:v['byteOffset'] + v['byteLength']])(js['bufferViews'][i])
    acc = lambda i: (lambda q: np.frombuffer(cut(q['bufferView']), {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[q['componentType']]).reshape(q['count'], -1))(js['accessors'][i]); prims = []; plain = False
    for nd in js['nodes']: pr = js['meshes'][nd['mesh']]['primitives'][0]; mt = js['materials'][pr['material']]['name']; d = {k: acc(i) for k, i in pr['attributes'].items()}; d['idx'] = acc(pr['indices']).ravel(); prims.append((nd['name'], d, mt == 'glow')); plain |= mt == 'hair'
    size = write_model(m.group(1), prims, [cut(i['bufferView']) for i in js.get('images', [])], plain); a += len(s); b += os.path.getsize(os.path.join(dst, f)); print('SAY %-18s %6.2f -> %5.2f MB, pictures %.2f' % (m.group(1), len(s) / 1048576, os.path.getsize(os.path.join(dst, f)) / 1048576, sum(len(cut(i['bufferView'])) for i in js.get('images', [])) / 786432), flush=True)
print('SAY all %.1f -> %.1f MB' % (a / 1048576, b / 1048576))
