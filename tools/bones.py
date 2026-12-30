# Bones: a properly sculpted skull that every pile, helmet and relic can reuse.
from kit import *
_SK = {}
def skull(tris=5000, jaw=True, open_=0.0, col=0xcbb98f):
    """parts for a human skull about 1 unit tall, facing us, centred on the face"""
    key = (tris, jaw, open_)
    if key not in _SK:
        E, Pa = Clay.ell, Clay.path; c = Clay((-.42, -.72, -.62), (.42, .62, .56), .0085)
        c.add(E((0, .19, -.09), (.315, .325, .42)), .03).add(E((0, .2, .1), (.262, .23, .225)), .08).add(E((0, -.1, .17), (.17, .26, .17)), .07).add(E((0, -.29, .215), (.135, .1, .135)), .05)
        for d in (-1, 1):
            c.add(Pa([(d * .3, -.045, -.06), (d * .292, -.07, .1), (d * .245, -.09, .22), (d * .15, -.13, .295)], [.026, .03, .044, .05]), .03)
            c.add(Pa([(d * .015, .035, .325), (d * .1, .062, .33), (d * .19, .05, .275), (d * .255, -.02, .18)], [.028, .036, .036, .026]), .03)
            c.push((d * .285, .06, .13), (.05, .11, .1), -.045); c.cut(E((d * .122, -.035, .33), (.088, .074, .15), (0, 0, -d * .22)), .018); c.cut(E((d * .12, -.03, .2), (.07, .06, .08)), .02)
            c.cut(E((d * .022, -.2, .33), (.034, .05, .11), (0, 0, d * .3)), .01); c.cut(E((0, -.145, .34), (.026, .055, .1)), .012); c.push((d * .17, -.24, .24), (.05, .06, .06), -.03); c.push((d * .11, .235, .33), (.07, .05, .06), .012)
            c.add(E((d * .29, -.16, -.1), (.04, .06, .045)), .03); c.add(E((d * .12, -.2, .2), (.075, .13, .11)), .05)
        c.push((0, .04, .35), (.03, .04, .05), -.012); c.line([(0, .5, .1), (.012, .52, -.1), (-.01, .47, -.3)], .008, -.008)
        c.line([(-.24, .33, .12), (-.1, .42, .16), (.02, .45, .17), (.13, .41, .15), (.25, .33, .1)], .007, -.009); c.line([(.1, .43, .18), (.14, .32, .27), (.09, .24, .33), (.13, .16, .34)], .0065, -.011)
        c.rough(.13, .006, 2); c.rough(.045, .0022, 4, 2); top = c.mesh(); parts = [(geo_of(thin(top, int(tris * (.7 if jaw else 1)))), 0)]
        if jaw:
            c = Clay((-.42, -.8, -.4), (.42, .1, .5), .0085)
            for d in (-1, 1): c.add(Pa([(d * .285, -.08, -.08), (d * .262, -.3, -.05), (d * .225, -.44, .03), (d * .13, -.525, .19), (0, -.55, .275)], [.034, .05, .056, .054, .056]), .03); c.add(E((d * .262, -.27, -.03), (.026, .2, .1)), .03); c.add(E((d * .19, -.45, .12), (.045, .07, .13), (0, d * .75, 0)), .03); c.add(Pa([(d * .2, -.4, .05), (d * .115, -.455, .21), (0, -.47, .27)], [.03, .036, .04]), .03)
            c.add(E((0, -.57, .29), (.06, .04, .035)), .03); c.rough(.1, .005, 6); m = c.mesh(); g = geo_of(thin(m, int(tris * .3))); parts += turned([(g, 0)], open_ * .5, 0, 0, (0, -open_ * .08, open_ * .02))
        arc = lambda x: .335 - (x / .13) ** 2 * .085
        for up in ((1, -1) if jaw else (1,)):
            row = []
            for k in range(10):
                x = (k - 4.5) * .0262 * (1 if up > 0 else .93); z = arc(x) - (.012 if up < 0 else 0); y = -.365 if up > 0 else -.45; ln = .062 + .008 * math.sin(k * 4.1 + up); r = .0135 + .0018 * math.sin(k * 2.7)
                row.append((curl([(x * .97, y + up * .02, z - .012), (x, y - up * ln * .3, z), (x * 1.01, y - up * ln * .9, z - .002)], [r * .8, r * 1.04, r * .72], 7, .8, 3), 1))
            parts += row if up > 0 else turned(row, open_ * .5, 0, 0, (0, -open_ * .08, open_ * .02))
        _SK[key] = parts
    a = K('bone', col); b = K('bone', mix(hexc(col), (.86, .78, .6), .45)); return [(g, b if t else a) for g, t in _SK[key]]

_TH = {}
def tooth(sort=0, tris=420, gold=False):
    """a pulled tooth about 1 unit tall, crown up. 0 molar, 1 premolar, 2 fang"""
    if sort not in _TH:
        E, Pa = Clay.ell, Clay.path; c = Clay((-.55, -.70, -.5), (.55, .62, .5), .030)
        if sort == 0:
            c.add(E((0, .20, 0), (.36, .25, .31)), .05)
            for x in (-1, 1):
                for z in (-1, 1): c.add(E((x * .175, .35, z * .145), (.155, .13, .145)), .06)
                c.add(Pa([(x * .17, .04, 0), (x * .235, -.24, .01), (x * .15, -.58, .03)], [.175, .115, .035], 4, (1, 1, 1.25)), .06)
            c.line([(-.3, .47, 0), (0, .42, .01), (.3, .47, 0)], .035, -.05); c.line([(.01, .47, -.26), (0, .42, 0), (-.01, .47, .26)], .035, -.05); c.push((0, -.12, 0), (.09, .10, .3), -.05)
        elif sort == 1: c.add(E((0, .20, 0), (.25, .25, .29)), .05).add(E((0, .36, .13), (.16, .14, .12)), .06).add(E((0, .34, -.13), (.15, .12, .12)), .06).add(Pa([(0, .04, 0), (.01, -.25, 0), (.05, -.60, .01)], [.19, .135, .035], 4, (1, 1, 1.2)), .06); c.line([(-.2, .44, 0), (0, .40, 0), (.2, .44, 0)], .035, -.05)
        else: c.add(Pa([(0, .0, 0), (0, .20, .02), (.02, .44, .02), (.045, .60, .0)], [.19, .205, .13, .025], 5), .05).add(Pa([(0, .04, 0), (-.02, -.28, 0), (-.05, -.64, -.03)], [.18, .14, .03]), .06)
        for a in np.linspace(0, math.tau, 13)[:-1]: c.push((math.sin(a) * .27, .0, math.cos(a) * .25), (.10, .045, .10), -.016)       # pinched at the gum
        c.rough(.25, .012, 3); _TH[sort] = geo_of(thin(c.mesh(), tris))
    vs, fs = _TH[sort]
    if gold: return [((vs, fs), K('gold', 0xe8b040))]
    top = [f for f in fs if sum(T(vs[i]).y for i in f) / len(f) > -.02]; low = [f for f in fs if sum(T(vs[i]).y for i in f) / len(f) <= -.02]; out = []
    for part, col in ((top, 0xefe2c2), (low, 0xb08a54)):                                             # clean crown, stained roots
        used = sorted({i for f in part for i in f}); at = {i: k for k, i in enumerate(used)}; out.append((([vs[i] for i in used], [tuple(at[i] for i in f) for f in part]), K('bone', col)))
    return out
