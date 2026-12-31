# Bakes one or more parts:  blender --background --factory-startup --python tools/bake.py -- hades:head room:walls ...
# add --draft for quick low quality versions, --small for three quarter pictures (relics that only ever stand on a shelf), --out <folder> to write somewhere else
import sys, os, time, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
args = sys.argv[sys.argv.index('--') + 1:]
if '--draft' in args: args.remove('--draft'); kit.OPT.update(tex=.5, spp=.4)
if '--small' in args: args.remove('--small'); kit.OPT.update(tex=.75, jpg=(89, 84, 87))
if '--out' in args: i = args.index('--out'); kit.OUT = args[i + 1]; del args[i:i + 2]
for a in args:
    m, part = a.split(':'); t = time.time(); mod = importlib.import_module(m); mod.build(part); print('MODEL %s finished in %.0fs' % (a, time.time() - t), flush=True)
# the game reads this list to know what to load
OLD = ('bars',)                                                                          # taken out of his window, the file stays in case they come back
names = sorted(f[:-3] for f in os.listdir(kit.OUT) if f.endswith('.js') and f != 'index.js' and f[:-3] not in OLD); p = os.path.join(kit.OUT, 'index.js'); q = p + '.%d' % os.getpid()
with open(q, 'w') as f: f.write('// written by tools/bake.py\nwindow.MODEL_LIST=%s;\n' % names)
os.replace(q, p); print('ALLOK', flush=True)
