# Renders the eight reel symbols and the two black-figure wall paintings, and writes ../sprites.js.
# Run:  blender --background --factory-startup --python tools/build_sprites.py
import os, math, random, base64, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'build_models.py')).read().split('# =============================== HADES HEAD')[0])

def thick(outline, depth=.14):
    return plate(outline, depth, -depth / 2)

def icon_boot():
    c, d, w = hexc(0xffb514), hexc(0xb86a08), hexc(0xfff1c4)
    p = [(curl([(-.04, .36, 0), (-.05, .1, 0), (-.04, -.14, 0), (.02, -.24, 0)], [.15, .12, .125, .15], 14, .8), c),
         (curl([(-.04, -.24, 0), (.14, -.27, 0), (.34, -.29, 0), (.42, -.27, 0)], [.15, .12, .09, .05], 14, .8), c),
         (curl([(-.17, -.37, 0), (.05, -.39, 0), (.28, -.39, 0), (.44, -.33, 0)], [.045, .048, .045, .025], 10), d),
         (tube([(-.21, .36, 0), (.13, .36, 0)], [.05, .05], 10), d),
         (tube([(-.17, .1, .09), (.07, .08, .09)], [.028, .028], 8), d),
         (tube([(-.17, -.08, .1), (.08, -.1, .1)], [.028, .028], 8), d)]
    for k in range(4):
        p.append((curl([(-.1, .08 - k * .055, .14), (-.27 - k * .0, .2 - k * .085, .14), (-.47 + k * .05, .4 - k * .12, .12)], [.04, .062 - k * .006, .008], 10, .5), w))
    return p

def icon_grapes():
    p = []
    random.seed(3)
    for row, n in enumerate((4, 4, 3, 2, 1)):
        for k in range(n):
            col = mix(hexc(0x8a22c8), hexc(0xd66cff), random.random() * .7)
            p.append((ball(((k - (n - 1) / 2) * .17, .14 - row * .14, (.07 if (k + row) % 2 else 0)), .108, sub=4), col))
    p.append((thick([(-.02, .24), (-.2, .24), (-.42, .4), (-.28, .42), (-.33, .5), (-.14, .46), (-.04, .5), (.06, .36)], .08), hexc(0x55a832)))
    p.append((curl([(0, .2, 0), (.02, .36, 0), (.14, .45, 0), (.32, .4, 0), (.3, .29, 0), (.22, .32, 0)], [.04, .035, .03, .024, .018, .008], 8), hexc(0x7a4f22)))
    return p

def icon_owl():
    c, d, g = hexc(0xf4ead2), hexc(0xb09870), hexc(0xffb312)
    p = [(ball((0, -.1, 0), .28, (1, 1.12, .7), 4), c), (ball((0, .17, .04), .26, (1.22, .9, .75), 4), c)]
    for s in (-1, 1):
        p += [(ball((s * .13, .17, .21), .135, (1, 1, .4), 4), d), (ball((s * .13, .17, .255), .09, (1, 1, .45), 3), g),
              (ball((s * .13, .17, .3), .042, sub=3), (.01, .008, .005)), (ball((s * .11, .2, .34), .014, sub=2), (1, 1, 1)),
              (curl([(s * .13, .34, .05), (s * .25, .41, .05), (s * .34, .5, .03)], [.075, .045, .003], 8, .5), d),
              (curl([(s * .25, .03, .08), (s * .33, -.16, .1), (s * .2, -.38, .03)], [.075, .1, .01], 10, .5), d)]
        for t in (-.05, 0, .05):
            p.append((curl([(s * .11 + t, -.38, .1), (s * .11 + t * 1.3, -.45, .17)], [.024, .012], 6), hexc(0xd8901c)))
    p.append((cone((0, .15, .26), (0, .02, .34), .05, 6), hexc(0xd8901c)))
    for row in range(3):
        for k in range(3 - row % 2):
            p.append((ball(((k - (2 - row % 2) / 2) * .12, -.08 - row * .09, .21 - row * .012), .05, (1, .75, .3), 2), d))
    return p

def icon_bow():
    c, d, w = hexc(0x4fe07e), hexc(0x1f8a50), hexc(0xeafff0)
    def rot(x, y, z=0):
        a = math.radians(38)
        return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
    p = [(curl([rot(-.12, .52), rot(.02, .44), rot(.2, .3), rot(.2, .12), rot(.12, 0), rot(.2, -.12), rot(.2, -.3), rot(.02, -.44), rot(-.12, -.52)],
                [.022, .045, .068, .06, .04, .06, .068, .045, .022], 10), c),
         (tube([rot(-.11, .5), rot(-.3, 0), rot(-.11, -.5)], [.012, .012, .012], 6), w),
         (tube([rot(-.34, 0, .06), rot(.34, 0, .06)], [.03, .03], 10), hexc(0xb07a3a)),
         (curl([rot(.3, 0, .06), rot(.4, 0, .06), rot(.56, 0, .06)], [.03, .1, .002], 8, .35), w),
         (tube([rot(.08, -.05, .06), rot(.14, .05, .06)], [.05, .05], 8), d)]
    for s in (-1, 1):
        for k in (0, .07):
            p.append((curl([rot(-.24 - k, 0, .06), rot(-.33 - k, s * .08, .06), rot(-.42 - k, s * .1, .06)], [.014, .035, .004], 6, .4), c))
    return p

def icon_helmet():
    br, brd, red = hexc(0xd59a3c), hexc(0x80551a), hexc(0xff2b1a)
    crest = []
    for k in range(15):
        t = math.radians(-12 + k * 204 / 14)
        a = (math.cos(t) * .25, .12 + math.sin(t) * .25, -.06)
        b = (math.cos(t) * .47, .12 + math.sin(t) * .42, -.06)
        crest.append((curl([a, tuple((a[i] + b[i]) / 2 for i in range(3)), b], [.045, .058, .03], 8, .6), red if k % 2 else mix(red, (0, 0, 0), .25)))
    p = crest + [(ball((0, .05, 0), .28, (1, 1.05, .85), 4), br),
         (thick([(-.28, .06), (-.27, -.26), (-.2, -.42), (-.055, -.4), (-.05, -.08), (-.08, .0), (-.24, .04)], .22), br),
         (thick([(.28, .06), (.27, -.26), (.2, -.42), (.055, -.4), (.05, -.08), (.08, .0), (.24, .04)], .22), br),
         (curl([(0, .34, .18), (0, .14, .25), (0, -.14, .26)], [.035, .045, .026], 10), brd),
         (thick([(-.23, .05), (-.055, .01), (-.055, -.34), (-.16, -.2), (-.2, -.08)], .06), (.02, .008, .004)),
         (thick([(.23, .05), (.055, .01), (.055, -.34), (.16, -.2), (.2, -.08)], .06), (.02, .008, .004)),
         (curl([(-.26, .09, .14), (-.12, .1, .24), (0, .06, .27), (.12, .1, .24), (.26, .09, .14)], [.025, .032, .02, .032, .025], 8), brd)]
    p += [(thick([(-.25, -.02), (-.04, -.04), (-.05, -.09), (-.22, -.09)], .04), (.02, .008, .004))] if False else []
    return p

def icon_trident():
    c, l, d = hexc(0x2f74ff), hexc(0x9cc6ff), hexc(0x123a9a)
    p = [(tube([(0, -.5, 0), (0, .14, 0)], [.055, .055], 12), c),
         (curl([(-.3, .4, 0), (-.29, .16, 0), (-.15, .05, 0), (0, .03, 0), (.15, .05, 0), (.29, .16, 0), (.3, .4, 0)], [.042, .048, .055, .07, .055, .048, .042], 10), c),
         (tube([(0, .08, 0), (0, .38, 0)], [.055, .045], 10), c),
         (ball((0, -.5, 0), .085, sub=3), d), (tube([(-.09, -.04, 0), (.09, -.04, 0)], [.045, .045], 10), d)]
    for x in (-.3, 0, .3):
        p.append((curl([(x, .33, 0), (x, .42, 0), (x, .56, 0)], [.04, .11, .002], 8, .45), l))
    for y in (-.2, -.28, -.36):
        p.append((tube([(-.062, y - .03, .02), (.062, y + .03, .02)], [.022, .022], 6), d))
    return p

def icon_bolt():
    o = [(.1, .54), (-.34, -.02), (-.06, -.01), (-.2, -.54), (.36, .1), (.08, .09), (.33, .54)]
    big = [(x * 1.13 - .004, y * 1.07) for x, y in o]
    p = [(plate(big, .1, -.11), hexc(0x2a8cff)), (plate(o, .14, -.02), hexc(0xfff23a))]
    p.append((plate([(.14, .47), (-.19, .05), (-.04, .06), (.2, .47)], .02, .12), hexc(0xffffd8)))
    for x, y in ((-.37, .3), (.39, -.22), (-.38, -.3)):
        p += [(ball((x, y, 0), .07, (.3, 1.3, .3), 2), hexc(0xbfe4ff)), (ball((x, y, 0), .07, (1.3, .3, .3), 2), hexc(0xbfe4ff))]
    return p

def icon_fork():
    c, l, d = hexc(0x25e8c4), hexc(0xc4fff0), hexc(0x0c6a60)
    p = [(tube([(0, -.52, 0), (0, .0, 0)], [.05, .05], 12), d),
         (curl([(-.24, .36, 0), (-.25, .14, 0), (-.13, .02, 0), (0, 0, 0), (.13, .02, 0), (.25, .14, 0), (.24, .36, 0)], [.05, .058, .064, .08, .064, .058, .05], 10), c)]
    for s in (-1, 1):
        p.append((curl([(s * .24, .3, 0), (s * .25, .44, 0), (s * .19, .57, 0)], [.055, .085, .002], 8, .5), l))
        p.append((curl([(s * .27, .16, 0), (s * .4, .2, 0), (s * .43, .31, 0)], [.038, .026, .002], 8), c))
    p += [(ball((0, .06, .08), .14, (1, .95, .8), 4), hexc(0xe8f4e4)), (ball((0, -.05, .11), .08, (1, .8, .8), 3), hexc(0xe8f4e4))]
    for s in (-1, 1): p.append((ball((s * .055, .06, .19), .042, (1, 1.1, .5), 3), (0, .05, .04)))
    for k in range(4): p.append((box((-.042 + k * .028, -.095, .17), (.017, .045, .03)), hexc(0xe8f4e4)))
    p.append((ball((0, -.5, 0), .07, sub=3), c))
    return p

# ---------------- black-figure paintings ----------------
SLIP, CUT, RED = (.075, .045, .032), (.86, .5, .25), (.5, .12, .07)

def limb_(pts, radii, col=SLIP, z=0, n=12):
    return (curl([(x, y, z) for x, y in pts], radii, n, .25), col)
def line(pts, r=.008, col=CUT, z=.3):
    return (curl([(x, y, z) for x, y in pts], [r] * len(pts), 5), col)
def disc(x, y, r, col=SLIP, z=0):
    return (plate([(x + math.cos(k / 40 * math.tau) * r, y + math.sin(k / 40 * math.tau) * r) for k in range(40)], .02, z), col)
def flat(pts, col=SLIP, z=0):
    return (plate(pts, .02, z), col)
def ring_(x, y, r, w=.008, z=.3):
    return line([(x + math.cos(k / 24 * math.tau) * r, y + math.sin(k / 24 * math.tau) * r) for k in range(25)], w, CUT, z)

def art_hoplite():
    p = [limb_([(-.04, -.1), (-.2, -.34), (-.22, -.56), (-.32, -.8)], [.11, .055, .06, .028]),   # back leg
         limb_([(.04, -.1), (.22, -.3), (.2, -.58), (.22, -.82)], [.11, .06, .058, .028]),         # front leg
         flat([(-.36, -.8), (-.26, -.79), (-.2, -.86), (-.38, -.86)]), flat([(.18, -.8), (.27, -.8), (.38, -.86), (.17, -.86)]),
         limb_([(0, -.14), (0, .06), (.01, .28), (.02, .36)], [.12, .09, .15, .07]),
         flat([(-.14, -.04), (.13, -.04), (.2, -.28), (-.2, -.28)], SLIP, .02),
         limb_([(.02, .36), (.03, .48)], [.05, .05]), disc(.05, .55, .1),
         flat([(.1, .6), (.19, .5), (.17, .42), (.08, .45)]),
         limb_([(-.14, .5), (-.14, .68), (.0, .8), (.2, .74), (.28, .6)], [.02, .07, .085, .055, .008]),    # crest
         limb_([(.06, .66), (.06, .72)], [.025, .035]),
         limb_([(-.08, .3), (-.3, .28), (-.34, .5)], [.07, .045, .032]), disc(-.34, .52, .04),
         (tube([(-.58, .72, 0), (.34, .2, 0)], [.016, .016], 8), SLIP),                              # spear
         flat([(-.56, .71), (-.66, .8), (-.7, .72), (-.6, .66)]),
         disc(.2, .09, .29, SLIP, .08),
         ring_(.2, .09, .245), ring_(.2, .09, .13, .006),
         (plate([(.2 + math.cos(k / 16 * math.tau) * (.11 if k % 2 == 0 else .045), .09 + math.sin(k / 16 * math.tau) * (.11 if k % 2 == 0 else .045)) for k in range(16)], .02, .2), CUT),
         line([(-.1, .6), (-.02, .73), (.12, .73), (.22, .65)]), line([(-.11, .55), (-.07, .68)]), line([(0, .58), (.1, .58), (.16, .52)]),
         disc(.1, .545, .018, CUT, .3), disc(.104, .545, .007, SLIP, .34),
         line([(-.13, -.06), (.13, -.06)], .012), line([(-.13, -.1), (.13, -.1)]),
         line([(-.19, -.3), (.19, -.3)], .012)]
    for x in (-.1, -.05, 0, .05, .1):
        p.append(line([(x, -.12), (x * 1.6, -.26)]))
    p += [line([(-.23, -.55), (-.2, -.44), (-.17, -.36)]), line([(.16, -.56), (.2, -.42), (.23, -.33)]),
          line([(-.31, -.7), (-.24, -.72)]), line([(.19, -.72), (.26, -.72)])]
    return p

def art_cerberus():
    p = [limb_([(-.34, -.22), (-.14, -.24), (.14, -.16), (.24, -.04)], [.17, .15, .2, .15]),
         disc(-.34, -.26, .17), disc(.2, -.14, .18)]
    for x, bend, z in ((-.46, -.1, 0), (-.26, .06, .03), (.14, -.02, .05), (.34, .06, 0)):
        p.append(limb_([(x, -.24), (x + bend, -.52), (x - .01, -.68), (x + .03, -.82)], [.095, .045, .032, .028], SLIP, z))
        p.append(flat([(x - .02, -.79), (x + .1, -.82), (x + .12, -.87), (x - .03, -.87)], SLIP, z))
    # snake-headed tail
    p.append(limb_([(-.46, -.18), (-.66, -.06), (-.62, .16), (-.48, .2), (-.52, .34), (-.66, .36)], [.05, .045, .036, .03, .028, .03]))
    p += [flat([(-.62, .41), (-.76, .42), (-.7, .36), (-.78, .3), (-.63, .31)]), disc(-.66, .375, .011, CUT, .3)]
    for base, head, ang in (((.14, -.02), (.0, .34), 2.5), ((.2, .0), (.34, .52), 1.2), ((.26, -.06), (.56, .14), .15)):
        hx, hy = head
        d = (math.cos(ang), math.sin(ang)); n = (-d[1], d[0])
        if n[1] < 0: n = (-n[0], -n[1])
        def at(a, b): return (hx + d[0] * a + n[0] * b, hy + d[1] * a + n[1] * b)
        p.append(limb_([base, ((base[0] + hx) / 2 - .01, (base[1] + hy) / 2 + .02), head], [.14, .09, .085], SLIP, .02))
        p += [disc(hx, hy, .095, SLIP, .04),
              flat([at(.02, .085), at(.23, .045), at(.24, .005), at(.04, .0)], SLIP, .05),       # upper jaw
              flat([at(.02, -.05), at(.18, -.12), at(.16, -.145), at(-.03, -.09)], SLIP, .05),   # lower jaw
              flat([at(-.06, .05), at(-.09, .2), at(.02, .09)], SLIP, .05),                      # ear
              disc(*at(.045, .042), .02, CUT, .3), disc(*at(.05, .042), .008, SLIP, .34),
              line([at(.06, .0), at(.21, .01)], .006), line([at(-.02, -.06), at(.14, -.115)], .006),
              line([at(-.09, .08), at(-.11, -.02), at(-.07, -.09)], .014, RED)]
        for k in range(3):
            p.append((plate([at(.09 + k * .045, .005), at(.11 + k * .045, .005), at(.1 + k * .045, -.028)], .02, .28), CUT))
            p.append((plate([at(.07 + k * .035, -.068), at(.09 + k * .035, -.08), at(.085 + k * .035, -.045)], .02, .28), CUT))
    p += [line([(-.44, -.16), (-.38, -.12), (-.28, -.14), (-.24, -.24)]), line([(.1, -.06), (.06, -.14), (.09, -.26), (.18, -.3)])]
    for k in range(4):
        p.append(line([(-.1 + k * .05, -.14 - k * .004), (-.13 + k * .05, -.24)], .006))
    return p

# ---------------- rendering ----------------
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = False
scene.render.film_transparent = True
scene.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new('w'); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (.55, .5, .46, 1)
bg.inputs['Strength'].default_value = .55

def material(lit):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    att = nt.nodes.new('ShaderNodeAttribute'); att.attribute_name = 'col'
    if lit:
        sh = nt.nodes.new('ShaderNodeBsdfPrincipled')
        sh.inputs['Roughness'].default_value = .38
        nt.links.new(att.outputs['Color'], sh.inputs['Base Color'])
    else:
        sh = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(att.outputs['Color'], sh.inputs['Color'])
    nt.links.new(sh.outputs[0], out.inputs['Surface'])
    return m
LIT, UNLIT = material(True), material(False)

def lin(c): return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c)

cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'
co = bpy.data.objects.new('c', cam); scene.collection.objects.link(co)
co.location = (0, -6, 0); co.rotation_euler = (math.pi / 2, 0, 0); scene.camera = co
for name, energy, rx, ry in (('key', 3.2, 45, -35), ('rim', 2.0, -55, 130)):
    s = bpy.data.lights.new(name, 'SUN'); s.energy = energy; s.angle = .3
    o = bpy.data.objects.new(name, s); scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(rx), math.radians(ry), 0)

def render(name, parts, w, h, size, lit, centre=(0, 0)):
    me, cols = mesh_from(name, parts)
    fix_normals(me)
    attr = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(cols):
        attr.data[i].color = (*lin(c), 1)
    me.materials.append(LIT if lit else UNLIT)
    if lit:
        for poly in me.polygons: poly.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(40))
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    scene.render.resolution_x, scene.render.resolution_y = w, h
    cam.ortho_scale = size
    co.location = (centre[0], -6, centre[1])
    path = os.path.join(tempfile.gettempdir(), 'hd_%s.png' % name)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob)
    return 'data:image/png;base64,' + base64.b64encode(open(path, 'rb').read()).decode()

out = {}
for i, f in enumerate((icon_boot, icon_grapes, icon_owl, icon_bow, icon_helmet, icon_trident, icon_bolt, icon_fork)):
    out['s%d' % i] = render('s%d' % i, f(), 160, 160, 1.14, True)
out['art0'] = render('art0', art_hoplite(), 288, 384, 1.82, False, (-.13, -.02))
out['art1'] = render('art1', art_cerberus(), 288, 384, 2.06, False, (-.04, -.12))
with open(os.path.join(ROOT, 'sprites.js'), 'w') as f:
    f.write('// generated by tools/build_sprites.py - do not edit\nwindow.SPRITES={%s};\n' % ','.join('%s:"%s"' % kv for kv in out.items()))
print('BUILT', len(out), 'sprites')
