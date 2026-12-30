# Hades himself: face, eyes, teeth, hair, crown, armour, hands.
from kit import *
from hair import *
from bones import *

# ---------------- the face ----------------
EYE = [(-.099, .030, .150), (.099, .030, .150)]; EYE_R = .043

def face(vox=.002):
    """an old, furious king: heavy brow, hollow cheeks, broken nose, snarling mouth"""
    c = Clay((-.34, -.62, -.36), (.34, .42, .36), vox); E, Pa, Sl = Clay.ell, Clay.path, Clay.slab
    # skull and big masses
    c.add(E((0, .115, -.065), (.228, .24, .27)), .02).add(E((0, .13, .06), (.19, .15, .155)), .05).add(E((0, -.095, .078), (.142, .18, .146)), .05)
    c.add(E((0, -.15, .015), (.172, .21, .165)), .05).add(E((0, -.225, .105), (.124, .1, .132)), .05)
    for d in (-1, 1):
        c.add(Pa([(d * .192, -.03, -.05), (d * .176, -.2, -.015), (d * .132, -.302, .065), (d * .052, -.375, .158)], [.036, .04, .044, .046]), .05)       # jaw
        c.add(E((d * .118, -.1, .098), (.07, .1, .088)), .04)                                                                                        # cheek
        c.add(Pa([(d * .206, .0, -.05), (d * .198, -.014, .05), (d * .168, -.03, .124), (d * .118, -.056, .172)], [.016, .025, .033, .028]), .04)  # cheekbone
        c.add(Pa([(d * .01, .072, .226), (d * .05, .082, .234), (d * .115, .114, .214), (d * .182, .105, .135), (d * .21, .045, .055)], [.022, .03, .034, .027, .018]), .03)  # brow
        c.add(Pa([(d * .13, -.2, -.08), (d * .145, -.42, -.06), (d * .1, -.62, .02)], [.065, .058, .056]), .05)                                      # neck cords
    c.add(E((0, -.37, .182), (.062, .052, .045)), .035); c.push((0, -.378, .235), (.011, .03, .03), -.008)
    c.add(Pa([(0, -.18, -.1), (0, -.42, -.08), (0, -.64, -.04)], [.12, .112, .14]), .06); c.add(E((0, -.47, .045), (.028, .04, .03)), .04)
    # hollows
    for d in (-1, 1):
        c.push((d * .168, -.15, .125), (.04, .065, .07), -.026); c.push((d * .225, .115, .075), (.04, .07, .06), -.02); c.push((d * .11, -.305, .19), (.04, .035, .04), -.012)
        c.cut(E((d * .101, .026, .24), (.058, .03, .052), (0, 0, d * .3)), .026)                                                                      # eye socket
        c.cut(E((d * .04, .026, .248), (.02, .028, .03)), .022)
    # nose: long, broken once, wide angry nostrils
    c.add(Pa([(0, .04, .19), (0, -.04, .205), (0, -.118, .225)], [.026, .036, .046]), .03)
    c.add(Pa([(0, .07, .222), (.003, .028, .24), (.007, -.022, .268), (.002, -.07, .286), (0, -.108, .302)], [.021, .02, .025, .025, .028]), .022)
    c.add(E((0, -.12, .304), (.031, .027, .028)), .018); c.push((.006, -.012, .286), (.018, .022, .02), .005)
    for d in (-1, 1):
        c.add(E((d * .034, -.127, .266), (.021, .021, .036), (0, d * .35, 0)), .022); c.cut(E((d * .021, -.154, .278), (.0115, .015, .019), (.5, 0, d * .3)), .006)
        c.crease([(d * .032, -.094, .294), (d * .057, -.105, .27), (d * .068, -.136, .25)], .0040, .0052)
        c.line([(d * .014, .03, .25), (d * .034, .0, .238), (d * .048, -.045, .23)], .012, -.004)
    # snarling mouth, corners dragged down and back
    skin = Clay((-.13, -.3, 0), (.13, -.18, .3), .004); skin.D = skin.D * 0 + c.at(np.stack(np.meshgrid(*skin.ax, indexing='ij'), -1).reshape(-1, 3)).reshape(skin.D.shape)      # the face before the mouth is cut
    c.cut(E((0, -.243, .25), (.082, .0165, .05)), .01); c.cut(E((0, -.243, .185), (.078, .02, .06)), .006)
    for d in (-1, 1):
        lip = lambda pts: [skin.snap((d * a, b, .1), (0, 0, 1), .3, -.002) for a, b in pts]
        c.add(Pa(lip([(.1, -.262), (.082, -.236), (.046, -.214), (.014, -.2145), (0, -.219)]), [.005, .0085, .0098, .0092, .0085]), .012)
        c.add(Pa(lip([(.098, -.264), (.066, -.272), (0, -.274)]), [.005, .0095, .0115]), .012)
        c.line([(d * .008, -.17, .262), (d * .009, -.2, .256)], .005, .003); c.push((d * .106, -.264, .2), (.012, .014, .016), -.009)
    c.push((0, -.305, .235), (.05, .012, .03), -.01)
    # eyelids: a shell round each eyeball with a hard, narrow slit
    for d, e in zip((-1, 1), EYE):
        c.add(E(e, (EYE_R + .0108,) * 3), .012)
        q = Clay.field((e[0] - .06, e[1] - .035, e[2]), (e[0] + .06, e[1] + .035, e[2] + .08), lambda x, y, z, e=e, d=d: _slit(x - e[0], y - e[1], z - e[2], d))
        c.cut(q, .003); c.cut(E(e, (EYE_R + .001,) * 3), .001)
        X = lambda a, y, z=.0, e=e, d=d: (e[0] + d * a, e[1] + y, e[2] + .05 + z)
        on = lambda pts, lift=0: [c.snap(p, (0, 0, 1), .1, lift) for p in pts]
        c.crease(on([X(-.044, -.006), X(-.02, .02), X(.012, .029), X(.046, .012)]), .0032, .0048)                # upper lid fold
        c.line(on([X(-.044, -.016), X(-.015, -.031), X(.02, -.03), X(.046, -.01)]), .0042, -.0045)             # lower lid
        c.crease(on([X(-.05, -.022), X(-.022, -.049), X(.02, -.053), X(.058, -.034)]), .0040, .0058)              # bag
        c.crease(on([X(-.048, -.034), X(-.018, -.066), X(.026, -.074)]), .0032, .0032); c.crease(on([X(-.040, -.030), X(-.010, -.0585), X(.034, -.062)]), .0022, .0018); c.push(X(0, -.038, .0), (.036, .009, .02), .0055)
        for a, b, y0, y1 in ((.053, .080, .012, .028), (.056, .086, .003, .007), (.055, .084, -.007, -.014), (.050, .076, -.018, -.038)):          # crow's feet
            c.crease(on([X(a, y0), X((a + b) / 2, (y0 + y1) / 2 + .002), X(b, y1)]), .0028, .0021, wob=.0008)
    on = lambda pts, lift=0: [c.snap(p, (0, 0, 1), .16, lift) for p in pts]
    # frown, brow and cheek folds
    for d in (-1, 1):
        c.crease(on([(d * .013, .046, .2), (d * .018, .09, .2), (d * .012, .145, .2)]), .0040, .0078); c.crease(on([(d * .034, .094, .2), (d * .038, .128, .2), (d * .03, .158, .2)]), .0030, .0040)
        c.push((d * .034, .078, .245), (.022, .015, .02), .009)
        c.crease(on([(d * .050, -.094, .2), (d * .08, -.14, .2), (d * .106, -.19, .2), (d * .122, -.25, .2)], .001), .0060, .0120, .35); c.crease(on([(d * .078, -.112, .2), (d * .104, -.155, .2), (d * .126, -.21, .2)]), .0034, .0034, wob=.001)
        c.push((d * .102, -.115, .205), (.036, .034, .03), .012); c.crease(on([(d * .126, -.12, .15), (d * .148, -.18, .13), (d * .15, -.25, .1)]), .0044, .0058)
        c.crease(on([(d * .13, -.06, .15), (d * .16, -.1, .12), (d * .172, -.16, .1)]), .0036, .0036); c.crease(on([(d * .112, -.088, .16), (d * .134, -.13, .14), (d * .142, -.17, .12)]), .0024, .0022, wob=.001); c.crease(on([(d * .012, .045, .2), (0, .04, .2)]), .003, .0034)
        for k in range(3): c.crease(on([(d * .004, .036 - k * .012, .2), (d * .014, .034 - k * .013, .2), (d * .026, .024 - k * .015, .2)]), .0022, .0026)            # snarl creases on the nose
    for i, y in enumerate((.165, .190, .216, .24)):
        w = .145 - i * .012
        c.crease(on([(-w, y - .016 + .004 * i, .1), (-w * .55, y + .006, .1), (-.02, y - .008, .1), (w * .4, y + .004, .1), (w, y - .014, .1)]), .0038, .0062 - i * .0007, wob=.0012)
        c.crease(on([(-w * .72, y + .010, .1), (-w * .45, y + .0145, .1), (-w * .15, y + .008, .1)]), .0022, .0022, wob=.001); c.crease(on([(w * .16, y + .010, .1), (w * .5, y + .0135, .1), (w * .8, y + .004, .1)]), .0022, .0021, wob=.001)
    # an old wound through the brow, and swollen veins
    c.crease(on([(.142, .205, .1), (.126, .15, .1), (.119, .105, .1)]), .0042, .0062, .75, wob=.0014); c.crease(on([(.111, -.045, .1), (.099, -.085, .1), (.104, -.13, .1)]), .0040, .0055, .75, wob=.0014)
    for d in (-1, 1): c.line(on([(d * .142, .2, .1), (d * .118, -.09, .1)][:1] + [(d * .148, .17, .1), (d * .138, .145, .1)]), .003, .0)
    for d, seq in ((-1, [(.17, .19), (.178, .165), (.166, .145), (.176, .12)]), (-1, [(.178, .165), (.19, .155), (.196, .135)]), (1, [(.172, .2), (.182, .17), (.172, .15), (.184, .125)]), (-1, [(.03, .235), (.04, .205), (.032, .18), (.045, .155)])):
        c.line([c.snap((d * a, b, 0), (0, 0, 1), .3) for a, b in seq], .0036, .0042)
    # ears, mostly under the hair
    for d in (-1, 1):
        c.add(E((d * .24, .0, -.055), (.016, .058, .036), (0, d * .4, 0)), .012); c.push((d * .258, .005, -.05), (.012, .034, .02), -.012)
    c.rough(.055, .0022, 3); c.rough(.018, .0009, 5, 2)
    return c

def face_zones(P, N):
    """which way the skin folds on each part of the face, and where it is oily, flushed or unshaven"""
    x, y, z = P.T.astype(np.float64); ax = np.abs(x); st = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); band = lambda v, a, b, c, d: st(v, a, b) * (1 - st(v, c, d)); u = np.arctan2(ax, z + .04) * .21; front = st(z, .0, .06); R = []
    R.append((band(y, .125, .152, .25, .285) * (1 - st(ax, .150, .195)) * front, y - np.interp(ax / .145, [0, .55, 1, 1.5], [-.008, .006, -.014, -.045]), x, 1.0))                    # forehead: across
    R.append((band(y, .045, .07, .135, .158) * (1 - st(ax, .026, .044)) * front * 1.15, x * (1 + 3 * (y - .05)), y, .8))                                                                          # between the brows: up and down
    R.append((band(y, -.04, -.02, .035, .055) * (1 - st(ax, .026, .042)) * front, y + .5 * ax, x, .8))                                                                                             # bridge of the nose
    dx, dy = ax - .140, y - .034; r = np.hypot(dx, dy); a = np.arctan2(dy, dx); R.append((st(r, .006, .016) * (1 - st(r, .050, .095)) * (1 - st(np.abs(a), 1.15, 1.6)), a * .046, r, 1.0))          # crow's feet: a fan
    dx, dy = ax - .099, y - .030; r = np.hypot(dx, dy); R.append((band(-dy, .024, .036, .070, .092) * (1 - st(np.abs(dx), .046, .066)) * front, r, np.arctan2(dx, -dy) * .06, .75))                  # under the eyes: round them
    fold = np.interp(y, [-.32, -.25, -.19, -.14, -.094, -.05], [.122, .118, .097, .068, .040, .030]); R.append((band(y, -.36, -.31, -.10, -.045) * st(u - fold, -.018, .004) * (1 - st(ax, .205, .235)) * st(z, -.06, .02), u - fold, y, 1.0))        # cheeks: along the fold beside the nose
    R.append((band(y, -.62, -.56, -.44, -.36), y + .02 * np.cos(x * 14), x, .8))                                                                                                                   # neck: rings
    M = np.stack([q[0] for q in R], 1); i = M.argmax(1); k = np.arange(len(P)); m1 = M[k, i]; M[k, i] = 0; amp = m1 * np.clip((m1 - M.max(1)) / .75, 0, 1) * np.array([q[3] for q in R])[i]
    f = np.stack([q[1] for q in R], 1)[k, i]; g_ = np.stack([q[2] for q in R], 1)[k, i] + i * 1.37
    b = lambda cx, cy, cz, r: np.exp(-(((ax - cx) / r[0]) ** 2 + ((y - cy) / r[1]) ** 2 + ((z - cz) / r[2]) ** 2))
    oil = b(0, -.06, .28, (.05, .10, .08)) + b(0, .19, .2, (.09, .06, .1)) * .8 + b(.13, -.035, .16, (.05, .025, .07)) * .8 + b(0, .06, .25, (.06, .05, .06)) * .6
    red = b(0, -.12, .3, (.055, .045, .07)) + b(.125, -.075, .18, (.06, .045, .07)) * .8 + b(.1, .0, .2, (.06, .04, .06)) * .5 + b(.25, 0, -.05, (.04, .06, .06)) * .7
    line = np.interp(np.arctan2(ax, z), [0, .22, .42, .6, .85, 1.1, 1.35, 1.6], [-.262, -.255, -.235, -.190, -.145, -.085, -.030, -.005]); stub = (1 - st(y - line, -.03, .035)) * st(z, -.08, .0); lip = np.exp(-(((ax - .03) / .06) ** 2 + ((y + .19) / .03) ** 2)) * (z > .15)
    return {'Flow': np.stack([f, g_, amp], 1), 'Zone': np.clip(np.stack([oil, red, np.maximum(stub, lip * .9)], 1), 0, 1)}

def _slit(x, y, z, d):
    """almond eye opening, tilted down towards the nose"""
    x = x * d; a = np.clip((x + .046) / .094, 0, 1); arch = lambda p: np.clip(np.sin(np.pi * a ** p), 0, 1) ** .8; up = .0105 * arch(1.3) - .006 + a * .0165; lo = -.0125 * arch(1.0) - .0075 + a * .0125
    q = np.maximum(np.maximum(y - up, lo - y) * .9, np.maximum(-.046 - x, x - .048)); return np.where(q > 0, q * 5, q) + np.where(z < 0, .05, 0)

ASH, SOCKET, BLOOD, LIP = (.60, .605, .58), (.235, .185, .2), (.60, .40, .36), (.36, .25, .25)
def face_paint(P, N, base):
    x, y, z = P.T; C = np.tile(np.array(ASH, np.float32), (len(P), 1)); ax = np.abs(x)
    def blob(cx, cy, cz, r): return np.exp(-(((ax - cx) / r[0]) ** 2 + ((y - cy) / r[1]) ** 2 + ((z - cz) / r[2]) ** 2))
    def to(col, k): nonlocal C; k = np.clip(k, 0, 1)[:, None]; C = C * (1 - k) + np.array(col, np.float32) * k
    to((.66, .62, .50), blob(0, .2, .2, (.15, .07, .12)) * .45); to((.45, .48, .52), np.clip((-.16 - y) / .1, 0, 1) * .55)                                    # beard shadow
    to(BLOOD, blob(0, -.12, .3, (.05, .04, .06)) * .62 + blob(.12, -.07, .18, (.055, .04, .06)) * .42 + blob(.25, 0, -.05, (.04, .06, .06)) * .5)
    to(SOCKET, blob(.1, .028, .2, (.062, .04, .06)) * .92 + blob(.04, .04, .22, (.02, .03, .04)) * .55 + blob(.17, -.15, .1, (.045, .07, .07)) * .35)
    to((.42, .13, .12), blob(.1, .012, .2, (.045, .008, .05)) * .55)                              # raw lower lids
    to(LIP, blob(0, -.247, .235, (.1, .045, .05)) * .8); to((.05, .015, .015), (np.exp(-((y + .246) / .02) ** 2) * (ax < .09) * (z < .205) * (z > .05)))
    off = np.abs(x - np.interp(y, [-.13, -.085, -.045, .105, .15, .205], [.104, .099, .111, .119, .126, .142]) - .0016 * np.sin(y * 210)); run = np.clip((y + .14) / .012, 0, 1) * np.clip((.212 - y) / .012, 0, 1) * (z > 0) * np.maximum(np.clip((y - .085) / .012, 0, 1), np.clip((-.032 - y) / .012, 0, 1))
    to((.55, .30, .27), np.exp(-((off - .0062) / .0036) ** 2) * run * .55); to((.78, .62, .57), np.exp(-(off / .0040) ** 2) * run * .85)
    v = np.exp(-((ax - .176 - .008 * np.sin(y * 150)) / .005) ** 2) * (y > .11) * (y < .2); to((.33, .38, .43), v * .5)
    line = np.interp(np.arctan2(ax, z), [0, .3, .62, 1.0, 1.3, 1.55, 1.9, 2.4, 3.15], [.262, .258, .235, .165, .05, -.03, -.07, -.13, -.15]); to((.1, .1, .1), np.clip((y - line + .008) / .022, 0, 1) * .94)       # dark roots
    return C * (.95 + .05 * np.clip(N[:, 1:2], -1, 1))

# ---------------- hair, beard and brows ----------------
def torso(P):
    """rough shoulders in head space, so the hair lies on them"""
    p = np.asarray(P) * 1.18 + np.array([0, 1.93, 0]); e = lambda c, r: (np.linalg.norm((p - np.array(c)) / np.array(r), axis=-1) - 1) * min(r) / 1.18
    return np.minimum(e((0, 1.08, -.05), (.66, .56, .27)), np.minimum(e((-.6, 1.5, 0), (.28, .2, .25)), e((.6, 1.5, 0), (.28, .2, .25))))

def hair(c, me, seed=11):
    """returns card sets for (head hair, beard, brows)"""
    rng = np.random.default_rng(seed); V_, N_ = verts_np(me), normals_np(me); ax = np.abs(V_[:, 0]); ang = np.arctan2(ax, V_[:, 2] - .0)
    lo, hi = c.lo + .01, c.lo + (np.array(c.D.shape) - 1) * c.vox - .01
    def solid(P):
        P = np.asarray(P, np.float32); q = np.clip(P, lo, hi); return np.minimum(c.at(q) + np.linalg.norm(P - q, axis=-1), torso(P))
    out_of = lambda p: unit(p - np.stack([p[..., 0] * .1, np.clip(p[..., 1], -.5, .12) * .85, np.full_like(p[..., 0], -.06)], -1))
    def pick(mask, n):
        i = rng.choice(np.where(mask)[0], n, replace=False); return V_[i].astype(np.float64), N_[i].astype(np.float64)
    def shade_of(paths, deep, lo_=.32):
        t = np.linspace(0, 1, paths.shape[1])[None]; return np.clip(lo_ + (1 - lo_) * np.clip(t * 3.2, 0, 1), 0, 1) * np.asarray(deep)[:, None]
    # --- long hair, parted in the middle
    line = np.interp(ang, [0, .3, .62, 1.0, 1.3, 1.55, 1.9, 2.4, 3.15], [.262, .258, .235, .165, .05, -.03, -.07, -.13, -.15]); scalp = (V_[:, 1] > line) & (V_[:, 1] > -.16); inner = (V_[:, 1] > line + .05) | (V_[:, 2] < -.02); sets = []; parting = scalp & (ax < .03)
    edge = lambda y: np.interp(y, [-.8, -.55, -.35, -.2, -.05, .08, .2, .3], [.125, .15, .188, .2, .205, .196, .165, .05])          # keep the face clear
    def comb(P, t):
        s = np.where(P[:, 0] >= 0, 1., -1.)[:, None]; f = np.zeros_like(P); a = np.abs(P[:, 0]); f[:, 0] = s[:, 0] * (.7 * np.clip(1 - a / .2, 0, 1) - .5 * np.clip((a - .3) / .1, 0, 1)); f[:, 2] = np.where(P[:, 1] > .1, -.2, .14 * (P[:, 2] > -.14)); return f
    def clear(P, t):
        s = np.where(P[:, 0] >= 0, 1., -1.); front = np.clip((P[:, 2] - .0) / .06, 0, 1); need = edge(P[:, 1]); a = np.abs(P[:, 0]); P = P.copy(); need = need + wide * .42; P[:, 0] = s * np.where(a < need, a + (need - a) * front * min(1, t * 3.4), a); return P
    wide = 0
    def head_layer(n, width, lift, amp, var, deep, ln, tint):
        R, nn = pick(scalp & (inner | (width[1] < .03)), n); k = n // 7; R[:k], nn[:k] = pick(parting, k); s = np.where(R[:, 0] >= 0, 1., -1.)[:, None]; back = R[:, 2:3] < -.05
        d = nn * .55 + np.where(back, nn * .2 + np.array([0, -.5, -.2]), s * np.array([1., 0, 0]) + np.array([0, .12, -.35])); L_ = rng.uniform(*ln, n) + np.clip(R[:, 1], 0, .4) * 1.1
        nonlocal wide; wide = rng.uniform(*width, n); lf = rng.uniform(*lift, n); p = grow(R - nn * .004, d, L_, solid, 22, .8, .9, lf, comb, clear); g = p[rng.choice(n, max(8, n // 7), replace=False)]; p = clump(p, g, .55, True); o = out_of(p); p = waves(p, o, rng.uniform(.6, 1.2, n) * amp, 2.3, 3); p = np.stack([clear(p[:, i], i / 21) for i in range(22)], 1); o = out_of(p)
        grey = np.clip(np.exp(-((np.abs(R[:, 0]) - .15) / .05) ** 2) * (R[:, 2] > .02) * .8 + (rng.random(n) < .05) * .4, 0, 1)[:, None] * np.clip((.05 - wide) / .025, .12, 1)[:, None]; col = (np.array([.33, .335, .33]) * rng.uniform(.6, 1.4, (n, 1))) * (1 - grey) + np.array([.68, .68, .65]) * rng.uniform(.7, 1.1, (n, 1)) * grey
        sets.append(cards(p, o, wide, col * tint, shade_of(p, rng.uniform(*deep, n)), rng.choice(var, n), twist=rng.uniform(-.45, .45, n), sdf=solid))
    head_layer(460, (.055, .08), (.006, .016), .008, [0, 0, 1], (.5, .7), (.72, .95), .8)
    head_layer(520, (.04, .065), (.016, .036), .014, [0, 1, 1], (.75, 1.), (.75, 1.05), 1.0)
    head_layer(330, (.02, .042), (.034, .056), .02, [1, 2, 2], (.95, 1.2), (.7, 1.1), 1.1); head_layer(420, (.012, .024), (.004, .03), .012, [1, 2, 2], (.7, 1.05), (.75, 1.05), 1.0)
    head_layer(120, (.012, .024), (.045, .075), .03, [2, 3, 3], (1., 1.3), (.6, 1.0), 1.25); long_ = join(sets); sets = []
    # --- beard: fills the jaw, falls to the chest, two tails tied with rings
    bl = np.interp(ang, [0, .22, .42, .6, .85, 1.1, 1.35, 1.6], [-.296, -.288, -.262, -.215, -.17, -.105, -.045, -.02]); jaw = (V_[:, 1] < bl) & (V_[:, 1] > -.41) & (ang < 1.62) & (N_[:, 1] > -.93) & (V_[:, 2] > -.03)
    def beard(n, width, lift, amp, var, deep, ln, tint):
        R, nn = pick(jaw, n); a = np.abs(R[:, 0]); mid = np.exp(-(a / .1) ** 2); d = nn * .8 + np.array([0, -.75, .12]); L_ = (.2 + .33 * mid) * rng.uniform(*ln, n)
        pull = lambda P, t: np.stack([-P[:, 0] * 1.1 * t, np.zeros(len(P)), .22 * (1 - t) * np.ones(len(P))], 1)
        p = grow(R - nn * .004, d, L_, solid, 16, .4, .8, rng.uniform(*lift, n), pull); g = p[rng.choice(n, max(8, n // 8), replace=False)]; p = clump(p, g, .6)
        for sx in (-1, 1):                                                                                             # tied tails
            m = (np.abs(R[:, 0] - sx * .098) < .034) & (R[:, 1] < -.27); ring_ = np.array(RINGS[0 if sx < 0 else 1]); t = np.linspace(0, 1, 16)[None, :, None]
            tail = ring_ + np.array([0, -1, .06]) * ((t - .5) * .34); k = np.clip(t / .5, 0, 1) ** 1.2; spread = np.where(t < .5, 1 - k * .82, np.interp(t, [.5, .7, 1], [.18, .34, .04])); q = R[:, None] * (1 - k) + tail * k; q = q + (R[:, None] - np.array([sx * .098, -.33, .17])) * (spread * k) * .55; p = np.where(m[:, None, None], q, p)
        o = unit(p - np.stack([p[..., 0] * .35, p[..., 1], np.full_like(p[..., 0], -.02)], -1)); p = waves(p, o, rng.uniform(.6, 1.2, n) * amp, 2.0, 8, 12); w = rng.uniform(*width, n); grey = ((rng.random((n, 1)) < .16) * .7 + np.exp(-((a[:, None] - .05) / .018) ** 2) * .45) * np.clip((.046 - w[:, None]) / .024, .1, 1)
        col = np.array([.31, .31, .30]) * rng.uniform(.65, 1.5, (n, 1)) * (1 - grey) + np.array([.68, .67, .63]) * grey * rng.uniform(.6, 1.1, (n, 1)); sets.append(cards(p, o, w, col * tint, shade_of(p, rng.uniform(*deep, n), .4), rng.choice(var, n), twist=rng.uniform(-.5, .5, n), tip=.5, sdf=solid))
    beard(340, (.04, .06), (.004, .014), .006, [0, 0, 1], (.5, .72), (.75, .95), .85); beard(420, (.028, .05), (.012, .034), .012, [0, 1, 1], (.78, 1.), (.8, 1.1), 1.0); beard(200, (.012, .028), (.03, .055), .018, [2, 2, 3], (.95, 1.25), (.7, 1.15), 1.2)
    # moustache: sweeps out from under the nose and hangs past the mouth
    n = 210; s = np.where(np.arange(n) % 2, 1., -1.); a = rng.uniform(.004, .082, n); b = rng.uniform(0, 1, n); y0 = -.168 - b * .034 - a * .22; R = np.array([c.snap((s[i] * a[i], y0[i], 0), (0, 0, 1), .32, -.002) for i in range(n)], np.float64); L_ = rng.uniform(.17, .27, n) * (1 - a * 1.5)
    f = lambda P, t: np.stack([np.sign(P[:, 0]) * np.interp(np.abs(P[:, 0]), [0, .09, .13], [.55, .25, -.05]), np.zeros(n), np.interp(np.abs(P[:, 0]), [0, .1], [.12, -.12])], 1)
    p = grow(R, np.stack([s * .8, np.full(n, -.25), np.full(n, .5)], 1), L_, lambda P: solid(P), 14, .3, .85, rng.uniform(.006, .026, n), f); o = unit(p - np.array([0, -.2, .05])); p = waves(p, o, .006, 1.6, 21, 14)
    grey = (rng.random((n, 1)) < .22) * .7; col = np.array([.32, .32, .31]) * rng.uniform(.65, 1.5, (n, 1)) * (1 - grey) + np.array([.68, .67, .63]) * grey; sets.append(cards(p, o, rng.uniform(.018, .038, n), col, shade_of(p, rng.uniform(.7, 1.1, n), .5), rng.choice([0, 1, 1, 2], n), twist=rng.uniform(-.4, .4, n), tip=.55)); chin = join(sets); sets = []
    # --- brows: short, thick, swept up at the ends
    n = 150; s = np.where(np.arange(n) % 2, 1., -1.); u = rng.random(n); bx = .03 + u * .152; by = np.interp(bx, [.03, .06, .115, .15, .185], [.083, .092, .122, .124, .1]) + rng.uniform(-.011, .013, n); R = np.array([c.snap((s[i] * bx[i], by[i], 0), (0, 0, 1), .32, -.001) for i in range(n)], np.float64)
    nn = gradient(solid, R); d = nn * .55 + np.stack([s * (.35 + u * .6), .75 - u * .55, np.zeros(n)], 1); p = grow(R, d, rng.uniform(.035, .062, n) * (1.15 - abs(u - .45) * .5), solid, 7, .1, .9, rng.uniform(.003, .01, n)); col = np.array([.3, .3, .29]) * rng.uniform(.7, 1.6, (n, 1)); col[rng.random(n) < .2] = .46
    o = np.repeat(nn[:, None], 7, 1); brow = cards(p, o, rng.uniform(.012, .022, n), col, shade_of(p, np.ones(n), .7), rng.choice([1, 2, 2], n), twist=rng.uniform(-.5, .5, n), tip=.6)
    return long_, chin, brow
RINGS = ((-.108, -.475, .2), (.108, -.475, .2))

# ---------------- eyes, teeth, beard rings, crown ----------------
def eyes():
    parts = []
    for d, e in zip((-1, 1), EYE):
        parts.append((ball(e, EYE_R, sub=4), K('eye', 0xb8a878)))
        g = Vector((-d * .10, -.06, 1)).normalized(); a = g.cross(Vector((0, 1, 0))).normalized(); b = a.cross(g); vs, fs, R_, M_ = [], [], 40, 168            # burning iris with a slit pupil
        for i in range(R_ + 1):
            for k in range(M_):
                q = i / R_ * .50; p = Vector(e) + (g * math.cos(q) + (a * math.cos(k / M_ * math.tau) + b * math.sin(k / M_ * math.tau)) * math.sin(q)) * (EYE_R * 1.012); vs.append(V(*p))
        for i in range(R_):
            for k in range(M_):
                fs.append((i * M_ + k, i * M_ + (k + 1) % M_, (i + 1) * M_ + (k + 1) % M_, (i + 1) * M_ + k))
        parts.append(((vs, fs), Tint((d, 0, 0), 'glow')))
    def paint(p, c):
        if kind_of(c) != 'glow':
            d = 1 if p.x > 0 else -1; q = p - Vector(EYE[(d + 1) // 2]); return mix(c, (.48, .16, .11), clamp(abs(q.x) / EYE_R - .42) * .8)
        d = c[0]; q = p - Vector(EYE[(int(d) + 1) // 2]); g = Vector((-d * .10, -.06, 1)).normalized(); a = g.cross(Vector((0, 1, 0))).normalized(); b = a.cross(g); x, y = q.dot(a) / EYE_R, q.dot(b) / EYE_R; r = math.hypot(x, y); t = math.atan2(y, x)
        w = .070 * math.sqrt(max(0, 1 - (y / .425) ** 2)); hole = clamp((abs(x) - w) / .016)                                       # slit pupil with a clean edge
        fib = .5 + .5 * noise.noise(Vector((math.cos(t) * 13, math.sin(t) * 13, r * 2.2))); fin = .5 + .5 * noise.noise(Vector((math.cos(t) * 38, math.sin(t) * 38, r * 5))); u = clamp(r / .43)
        c = mix(mix((1.0, .80, .22), (.86, .93, .14), clamp(u * 1.9)), (.36, .72, .06), clamp((u - .50) * 2.0)); c = mul(c, .50 + .42 * fib + .34 * fin); near = math.exp(-((abs(x) - w) / .035) ** 2); c = mix(c, (1.0, .72, .18), near * .55)
        c = mix(c, (.05, .10, .0), clamp((r - .385) / .075)); return mix((.012, .014, .0), c, hole)
    make('head_eyes', parts, paint, tex=512, glow=1.0)

def teeth():
    parts, arc = [], lambda x: .211 - (x / .1) ** 2 * .05
    for up in (1, -1):
        y0 = -.2435 + up * .024; parts.append((curl([(x, y0 + up * .003, arc(x) - .004) for x in (-.09, -.045, 0, .045, .09)], [.007, .009, .0095, .009, .007], 8), K('flesh', 0x6a3234)))
        xs = [-.074, -.057, -.040, -.024, -.008, .008, .024, .040, .057, .074] if up > 0 else [-.066, -.049, -.032, -.0155, 0, .0155, .032, .049, .066]
        for i, x in enumerate(xs):
            fang = abs(abs(x) - (.040 if up > 0 else .049)) < .002; ln = (.037 if fang else .024 + .003 * math.sin(i * 5.1)) * (1 if up > 0 else .92); r = .0088 if not fang else .0092; z = arc(x) + .001 * math.sin(i * 3.7); lean = .003 * math.sin(i * 7.3)
            path = [(x, y0 + up * .002, z - .002), (x + lean * .3, y0 - up * ln * .4, z + .002), (x + lean * .7, y0 - up * ln * .8, z + .0015), (x + lean, y0 - up * ln, z)]
            parts.append((curl(path, [r * .8, r, r * (.62 if fang else .86), r * (.1 if fang else .42)], 7, .72, 3), K('bone', (0xcdb688, 0xbfa572, 0xd6c49c, 0xa88c5c)[i % 4])))
    make('head_teeth', parts, lambda p, c: mix(c, (.3, .18, .1), clamp((abs(p.y + .2435) - .012) / .012) * .6) if kind_of(c) == 'bone' else c, tex=512)

def rings():
    parts = []
    for c in RINGS:
        g = [(lathe([(.027, -.022), (.034, -.022), (.036, -.018), (.033, -.013), (.0345, 0), (.033, .013), (.036, .018), (.034, .022), (.027, .022)], 32), K('gold', 0xc8963a))]; vs, fs = g[0][0]; g = [((vs, fs[:-2]), g[0][1])]
        for k in range(12): a = k / 12 * math.tau; g.append((ball((math.cos(a) * .034, 0, math.sin(a) * .034), .0058, sub=2), K('gold', 0xe0b450)))
        parts += turned(g, .12, 0, 0, c)
    make('head_gold', parts, tex=512)

CROWN = dict(rx=.276, rz=.312, zc=-.052, y=.245)
def crown_parts():
    """black iron, hammered and sharp, with old gold trim and green stones"""
    iron, trim, parts, q = K('blackiron', 0x34343a), K('oldgold', 0xb88c3c), [], CROWN
    at = lambda f, y, o=0.0: (math.sin(f) * (q['rx'] + o), y + .012 * math.cos(f), q['zc'] + math.cos(f) * (q['rz'] + o)); n = 128; vs, fs = [], []
    prof = [(-.006, -.036), (.004, -.036), (.0075, -.028), (.004, -.02), (.007, 0), (.004, .02), (.0075, .028), (.004, .036), (-.006, .036)]; m = len(prof)
    for k in range(n):
        for o, y in prof: vs.append(V(*at(k / n * math.tau, q['y'] + y, o)))
    for k in range(n):
        for j in range(m): a, b = k * m + j, ((k + 1) % n) * m + j; fs.append((a, b, ((k + 1) % n) * m + (j + 1) % m, k * m + (j + 1) % m))
    parts.append(((vs, fs), iron))
    for y in (-.036, .036): parts.append((tube([at(k / 96 * math.tau, q['y'] + y, .004) for k in range(97)], [.0062] * 97, 8), trim))
    spikes = [(0, .30, .052)] + [(d * a, h, w) for d in (-1, 1) for a, h, w in ((.42, .19, .034), (.80, .255, .044), (1.2, .18, .034), (1.6, .235, .042), (2.05, .17, .034), (2.5, .22, .042))] + [(math.pi, .19, .036)]
    for i, (f, h, w) in enumerate(spikes):
        S_, O_ = Vector((math.cos(f), 0, -math.sin(f))), Vector((math.sin(f), 0, math.cos(f))); base = Vector(at(f, q['y'] + .03)); lean = .012 * math.sin(i * 2.3)
        def fn(t, a, S_=S_, O_=O_, base=base, h=h, w=w, lean=lean):
            k = max(.004, (1 - t) ** .75 * (1 - .28 * math.sin(math.pi * min(1, t * 1.7)))); ca, sa = math.cos(a), math.sin(a); r = 1 / (abs(ca) ** 1.25 + abs(sa) ** 1.25) ** .8
            return base + Vector((0, t * h, 0)) + S_ * (ca * r * w * k + lean * t * t * 3) + O_ * (sa * r * .017 * k + .034 * math.sin(t * 2.5) - .012 * t)
        parts.append((loft(fn, 22, 20), iron))
        if h > .2:
            for sx in (-1, 1):                                                                                              # thorns
                t0 = .3; p0 = Vector(fn(t0, 0 if sx > 0 else math.pi)); parts.append((curl([tuple(p0 - S_ * sx * .012), tuple(p0 + S_ * sx * .016 + Vector((0, .016, 0))), tuple(p0 + S_ * sx * .024 + Vector((0, .05, 0)))], [.011, .007, .0006], 7), iron))
        ridge = [tuple(Vector(fn(t, math.pi / 2)) + O_ * .001) for t in (0, .12, .24, .36, .48)]; parts.append((curl(ridge, [.0045, .004, .0032, .0024, .001], 6), trim))
    glow = []
    for f, r in [(0, .034), (.42, .017), (-.42, .017), (.8, .023), (-.8, .023), (1.2, .017), (-1.2, .017)]:
        O_, S_ = Vector((math.sin(f), 0, math.cos(f))), Vector((math.cos(f), 0, -math.sin(f))); c = Vector(at(f, q['y'] + (.006 if f == 0 else 0), .006)); U_ = Vector((0, 1, 0)); tall = 1.35 if f == 0 else 1.0
        parts.append((tube([tuple(c + (S_ * math.cos(a / 32 * math.tau) + U_ * math.sin(a / 32 * math.tau) * tall) * r * 1.12) for a in range(33)], [r * .2] * 33, 8), trim))
        for k in range(4): a = (k + .5) / 4 * math.tau; d = S_ * math.cos(a) + U_ * math.sin(a) * tall; parts.append((curl([tuple(c + d * r * 1.25), tuple(c + d * r * 1.05 + O_ * r * .5), tuple(c + d * r * .72 + O_ * r * .66)], [r * .16, r * .14, r * .07], 6), trim))
        glow += cut_gem(c, O_, U_, r, tall)
        if f: parts += [(ball(tuple(Vector(at(f + .21 * (1 if f > 0 else -1), q['y'], .007))), .0085, sub=2), trim)]
    parts.append((ball(at(.21, q['y'], .007), .0085, sub=2), trim)); parts.append((ball(at(-.21, q['y'], .007), .0085, sub=2), trim))
    return parts, glow
def crown(): parts, glow = crown_parts(); make('head_crown', parts + glow, tex=2048, glow=1.0)

def cut_gem(c, out, up, r, tall=1.0, col=(.16, 1.0, .55)):
    """a faceted stone lit from inside, every facet its own shade"""
    side = up.cross(out).normalized(); rng = random.Random(str(tuple(c))); P = lambda a, k, h: tuple(c + side * math.cos(a) * r * k + up * math.sin(a) * r * k * tall + out * r * h); res = []
    def tri(pts, b): b = clamp(b, .06, 1.6); w = clamp(b - .9) * .9; res.append((([V(*p) for p in pts], [tuple(range(len(pts)))]), Tint((min(1, col[0] * b + w), min(1, col[1] * b), min(1, col[2] * b + w * .5)), 'glow')))
    for k in range(8):
        a, b, m = k / 8 * math.tau, (k + 1) / 8 * math.tau, (k + .5) / 8 * math.tau; L_ = .34 + .3 * math.sin(m + .8) ; j = lambda: rng.uniform(-.16, .2)
        tri([P(a, 1, .05), P(b, 1, .05), P(m, .78, .42)], L_ * .8 + j()); tri([P(a, 1, .05), P(m, .78, .42), P(m - math.pi / 8, .55, .6)], L_ + j()); tri([P(m, .78, .42), P(b, 1, .05), P(b, .55, .6)], L_ * 1.1 + j()); tri([P(m, .78, .42), P(b, .55, .6), P(a, .55, .6)], L_ * 1.35 + j()); tri([P(a, .55, .6), P(b, .55, .6), tuple(c + out * r * .63)], 1.0 + .5 * rng.random())
    return res

# ---------------- shoulders: robe, armour, fur ----------------
def shell(fn, nu, nv, thick):
    """a plate with real thickness from fn(u, v)"""
    P = [[Vector(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; vs, fs, W_ = [], [], nv + 1
    def nrm(i, j): a = P[min(i + 1, nu)][j] - P[max(i - 1, 0)][j]; b = P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]; return a.cross(b).normalized()
    for s_ in (0, 1):
        for i in range(nu + 1):
            for j in range(nv + 1): vs.append(V(*(P[i][j] - nrm(i, j) * thick * s_)))
    o = (nu + 1) * W_
    for i in range(nu):
        for j in range(nv): a, b, c, d = i * W_ + j, i * W_ + j + 1, (i + 1) * W_ + j + 1, (i + 1) * W_ + j; fs += [(a, b, c, d), (a + o, d + o, c + o, b + o)]
    rim = [i * W_ for i in range(nu)] + [nu * W_ + j for j in range(nv)] + [i * W_ + nv for i in range(nu, 0, -1)] + [j for j in range(nv, 0, -1)]
    for k in range(len(rim)): a, b = rim[k], rim[(k + 1) % len(rim)]; fs.append((a, b, b + o, a + o))
    return vs, fs

def pauldron(d):
    iron, trim, parts = K('blackiron', 0x3a3a42), K('oldgold', 0xb88c3c), []; c = Vector((d * .60, 1.45, -.03))          # d mirrors the plates, so their outside flips too
    def pt(al, be, off=0.0):
        """al: neck to arm, be: back to front"""
        k = math.cos(be) ** .7; return tuple(c + Vector((d * math.cos(al) * (.275 + off) * k, math.sin(al) * (.235 + off) * k, math.sin(be) * (.26 + off))))
    R_ = math.radians; plates = [(152, 66, .034, .042), (84, 30, .018, .034), (46, 2, .004, .026), (16, -24, -.008, .016)]
    for i, (a0, a1, o0, o1) in enumerate(plates):
        lip = lambda v: .014 * clamp((v - .82) / .18) ** 2; wave = lambda u, i=i: 5 * math.sin(u * math.pi) ** 2 if i else 0
        fn = lambda u, v, a0=a0, a1=a1, o0=o0, o1=o1: pt(R_(a0 + (a1 - a0) * v - wave(u) * v), R_(-78 + 165 * u), o0 + (o1 - o0) * v + lip(v)); parts.append((shell(fn, 44, 18, .012 * d), iron))
        end = 34 if i == 0 else 48                                                               # the skull hides the front end of the top plate's trim
        parts.append((tube([fn(u / 48, 1.0) for u in range(end + 1)], [.0078] * (end + 1), 8), trim)); parts.append((tube([fn(u / 48, .84) for u in range(end + 1)], [.0034] * (end + 1), 6), trim))
        for u in ((.06, .94) if i else (.05, .28, .72, .95)): parts.append((ball(fn(u, .72), .0105, sub=2), trim))
    for u in (.12, .3, .5, .7, .88): parts.append((ball(pt(R_(140), R_(-78 + 165 * u), .036), .011, sub=2), trim))
    # horns bursting through the top plate
    for al, be, ln, r, back in ((112, 26, .33, .042, .0), (86, -8, .30, .038, -.04), (58, 24, .25, .034, .02), (30, -2, .17, .026, 0)):
        p = Vector(pt(R_(al), R_(be), .02)); n = (p - c).normalized(); n.z *= .5; up = Vector((d * .16, 1, back)); parts.append((curl([tuple(p - n * .02), tuple(p + n * ln * .3 + up * ln * .05), tuple(p + n * ln * .52 + up * ln * .32), tuple(p + n * ln * .56 + up * ln * .72), tuple(p + n * ln * .46 + up * ln * 1.02)], [r, r * .9, r * .68, r * .38, r * .03], 10, 1.0, 5), K('horn', 0x64523c)))
        parts.append((tube([tuple(p + n * .012 + (n.cross(Vector((0, 0, 1))).normalized() * math.cos(a / 20 * math.tau) + n.cross(n.cross(Vector((0, 0, 1)))).normalized() * math.sin(a / 20 * math.tau)) * r * 1.1) for a in range(21)], [.0085] * 21, 7), trim))
    p = Vector(pt(R_(70), R_(58), .055)); return parts + turned(skull(5200), -.1, d * .14, -d * .06, tuple(p + Vector((0, -.045, .012))), .225)

def armour():
    parts, trim, iron = [], K('oldgold', 0xc0943e), K('blackiron', 0x3a3a42)
    for d in (-1, 1):
        parts += pauldron(d); c = Vector((d * .315, 1.43, .235)); ax = (.25, d * .3, 0)
        disc = facing([(.001, .03), (.03, .03), (.05, .022), (.058, .03), (.066, .022), (.07, .008), (.07, -.012), (.001, -.012)], 40); g = [(disc, trim)] + [(ball((math.cos(k / 14 * math.tau) * .061, math.sin(k / 14 * math.tau) * .061, .027), .0062, sub=2), trim) for k in range(14)] + cut_gem(Vector((0, 0, .031)), Vector((0, 0, 1)), Vector((0, 1, 0)), .034)
        parts += turned(g, -.15, d * .25, 0, tuple(c))
    for row, (y0, sag, z, r) in enumerate(((1.385, .16, .255, .019), (1.40, .27, .262, .015))):                                    # two chains between the brooches
        n = 24 if row == 0 else 34
        for k in range(n):
            u = (k + .5) / n * 2 - 1; q = lambda u: Vector((u * .30, y0 - sag * (1 - u * u), z + .03 * (1 - u * u))); p, t = q(u), (q(u + .02) - q(u - .02)).normalized(); w = Vector((0, 0, 1)) if k % 2 else t.cross(Vector((0, 0, 1))).normalized(); w = (w + (t.cross(Vector((0, 0, 1))) if k % 2 else Vector((0, 0, 1))) * .35).normalized()
            parts.append((tube([tuple(p + t * math.cos(a / 16 * math.tau) * r * 1.35 + w * math.sin(a / 16 * math.tau) * r * .8) for a in range(17)], [r * .27] * 17, 7), trim))
    make('chest_armor', parts, tex=2048, fs=1.0)

HEM = Vector((.62, .72, -.18)).normalized()                                                    # the cloak hangs from his left shoulder
def hem(x, y, z): return x * HEM.x + (y - 1.2) * HEM.y + z * HEM.z + .035 * np.sin(x * 7 + 1) * .4
def robe(vox=.004):
    c = Clay((-.86, .86, -.32), (.86, 1.76, .32), vox); E = Clay.ell
    body = lambda k: [E((0, 1.0, -.06), (.62 + k, .6 + k, .235 + k)), E((-.46, 1.4, -.04), (.3 + k, .21 + k, .2 + k)), E((.46, 1.4, -.04), (.3 + k, .21 + k, .2 + k)), E((0, 1.55, -.07), (.17 + k, .13 + k, .12 + k))]
    for q in body(0): c.add(q, .08)
    rng = random.Random(5); on = lambda pts: [c.snap((a, b, 0), (0, 0, 1), .4) for a, b in pts]
    for d in (-1, 1):                                                                          # tunic folds fall from the brooches
        for k in range(17):
            u = k / 16; x0, y0 = d * (.315 + (u - .5) * .07), 1.42 - .02 * u; x1 = d * (.62 - u * .66); c.line(on([(x0, y0), (x0 * .72 + x1 * .28 + d * .01 * rng.uniform(-1, 1), 1.27), (x0 * .3 + x1 * .7, 1.08), (x1, .87)]), .011 + .010 * rng.random(), (.017 if k % 2 else -.02) * rng.uniform(.6, 1.2), 5, False)
    lay = Clay(c.lo, (.86, 1.76, .32), vox); lay.D = lay.D * 0 + .2
    for q in body(.026): lay.add(q, .08)
    for k in range(15):                                                                        # cloak folds run along the hem
        o = .04 + k * .052 + rng.uniform(-.012, .012); pts = []
        for x in np.linspace(-.7, .74, 8): pts.append((x, 1.2 + (o + .02 * math.sin(x * 5 + k) - x * HEM.x) / HEM.y))
        pts = [(a, b) for a, b in pts if .87 < b < 1.62]
        if len(pts) > 2: lay.line([lay.snap((a, b, 0), (0, 0, 1), .4) for a, b in pts], .013 + .009 * rng.random(), (.016 if k % 2 else -.019) * rng.uniform(.7, 1.2), 5, False)
    X, Y, Z = lay.ax[0][:, None, None], lay.ax[1][None, :, None], lay.ax[2][None, None, :]; h = hem(X, Y, Z); edge = .008 * np.exp(-((h - .006) / .006) ** 2); L_ = np.maximum(lay.D - edge, -h * .95); k = .004; q = np.clip(.5 + .5 * (c.D - L_) / k, 0, 1); c.D = c.D + (L_ - c.D) * q - k * q * (1 - q)
    c.rough(.05, .0025, 2); return c
def robe_paint(P, N, base):
    x, y, z = P.T; h = hem(x, y, z); C = np.where((h > -.002)[:, None], np.array([[.27, .085, .10]]), np.array([[.19, .185, .23]])).astype(np.float32); a = (x * HEM.y - y * HEM.x + z * .4) / .052; b = (h - .012) / .05
    u = a - np.floor(a); key = np.zeros(len(P), bool); w = .11
    for x0, y0, x1, y1 in ((0, 0, 1, w), (0, 0, w, 1), (0, 1 - w, .78, 1), (.78 - w, .34, .78, 1), (.36, .34, .78, .34 + w), (.36, .34, .36 + w, .7), (1 - w, 0, 1, w)): key |= (u >= x0) & (u <= x1) & (b * 1.0 >= y0) & (b <= y1)
    line = ((b > -.17) & (b < -.08)) | ((b > 1.08) & (b < 1.17)); C[(key | line) & (h > 0)] = (.78, .58, .24); return C

def fur(seed=6):
    """a black pelt round his neck, under the plates"""
    rng = np.random.default_rng(seed); sets = []; e = lambda P, c, r: (np.linalg.norm((P - np.array(c)) / np.array(r), axis=-1) - 1) * min(r)
    body = lambda P: np.minimum(np.minimum(e(P, (0, 1.0, -.06), (.64, .62, .25)), e(P, (0, 1.55, -.07), (.19, .15, .14))), np.minimum(e(P, (-.46, 1.4, -.04), (.32, .23, .22)), e(P, (.46, 1.4, -.04), (.32, .23, .22))))
    for n, w, ln, lf, var, dp in ((900, (.05, .08), (.10, .15), .008, [0, 0, 1], (.42, .65)), (1000, (.03, .055), (.12, .19), .022, [0, 1, 1], (.75, 1.)), (420, (.014, .03), (.14, .23), .04, [1, 2, 2], (.95, 1.3))):
        s = np.where(np.arange(n) % 2, 1., -1.); u = rng.random(n) ** .8; v = rng.uniform(-1, 1, n); R = np.stack([s * (.07 + u * .45), 1.58 - u * .13 + (1 - np.abs(v)) * .03, .03 + v * .2 + (1 - u) * .04], 1)
        for _ in range(14): R = R - gradient(body, R) * body(R)[:, None] * .9
        g = gradient(body, R); d = g * .5 + np.stack([s * (.25 + .35 * u), np.full(n, -.55), .5 + .3 * v], 1); p = grow(R, d, rng.uniform(*ln, n), body, 9, .45, .85, lf * rng.uniform(.6, 1.3, n)); q = p[rng.choice(n, n // 9, replace=False)]; p = clump(p, q, .55); o = np.repeat(g[:, None], 9, 1); p = waves(p, o, .006, 1.2, 4, 16)
        col = np.array([.235, .215, .2]) * rng.uniform(.55, 1.5, (n, 1)); col[rng.random(n) < .1] = (.42, .39, .35); t = np.linspace(0, 1, 9)[None]; sets.append(cards(p, o, rng.uniform(*w, n), col, np.clip(.35 + t * 1.1, 0, 1.15) * rng.uniform(*dp, (n, 1)), rng.choice(var, n), twist=rng.uniform(-.6, .6, n), tip=.6))
    return join(sets)

# ---------------- his hand ----------------
def finger(c, J, N, r, thumb=False):
    """one bony finger. J: knuckle, two joints, tip. N: towards the palm side at each"""
    J, N = [Vector(j) for j in J], [Vector(n).normalized() for n in N]; pts, rad = [], []; sw = (1.1, .94, .84, .66)
    for i in range(3): pts += [J[i], J[i].lerp(J[i + 1], .32), J[i].lerp(J[i + 1], .68)]; rad += [r * sw[i], r * (.86, .79, .72)[i], r * (.83, .77, .7)[i]]
    c.add(Clay.path([tuple(p) for p in pts + [J[3]]], rad + [r * sw[3]], 3), .01)
    for i in range(3):
        a, b = J[i], J[i + 1]; f = (b - a).normalized(); n = (N[i] + N[i + 1]).normalized(); L_ = (b - a).length; side = f.cross(n).normalized(); a0 = .22 if i else .3
        c.add(Clay.path([tuple(a + f * L_ * a0 + n * r * .3), tuple(a + f * L_ * .55 + n * r * .42), tuple(a + f * L_ * .84 + n * r * .26)], [r * .5, r * (.6 - i * .03), r * .5], 3), .016)       # soft pads
        if i:
            j, m = J[i], (N[i] + (N[i - 1] + N[i + 1]) * .25).normalized(); c.add(Clay.ell(tuple(j - m * r * .42), (r * .72,) * 3), .01)                                                     # knuckle bone
            for o in ((-.002, .006) if i == 1 else (0,)): c.line([c.snap(tuple(j + f * o + side * k * r * .85 + m * r * .2), tuple(m), .07) for k in (-1, -.4, .4, 1)], .0034, -.0045)
            for o in (-.0125, -.005, .003, .011): c.line([c.snap(tuple(j + f * o + side * k * r * .7 - m * r * .2), tuple(-m), .07) for k in (-1, 0, 1)], .0028, -.0032)
        else: c.add(Clay.ell(tuple(J[0] - N[0] * r * .55), (r * .95, r * .8, r * .95)), .014)
def talon(J, N, r, ln=.085):
    J, N = [Vector(j) for j in J], [Vector(n).normalized() for n in N]; f = (J[3] - J[2]).normalized(); n = N[3]; t = J[3]; a = r * .7
    return curl([tuple(t - f * r * 1.0 - n * r * .30), tuple(t + f * r * .2 - n * r * .22), tuple(t + f * ln * .55 - n * r * .05), tuple(t + f * ln + n * ln * .22)], [a * .86, a * .92, a * .6, a * .04], 9, .8, 5)

# rest pose: open, palm up (y), fingers towards us (z). (knuckle x, y, z, turn, lengths, thickness)
DIGITS = [(-.100, .0, .235, -.13, (.125, .092, .074), .0315), (-.034, -.006, .252, -.045, (.142, .108, .078), .033), (.032, -.006, .245, .04, (.133, .1, .076), .0315), (.092, .002, .216, .15, (.106, .078, .066), .0275), (-.088, .004, .085, -.82, (.118, .098, .07), .037)]
def digit_joints(q):
    x, y, z, yaw, L_, r = q; d = Vector((math.sin(yaw), 0, math.cos(yaw))); J = [Vector((x, y, z))]
    for l in L_: J.append(J[-1] + d * l)
    return J
SKIN_C = (.640, .632, .612)                                                             # the same as SKIN in king.py
def hand_paint_of(joints, palm):
    def paint(P, N, base):
        C = np.tile(np.array(SKIN_C, np.float32), (len(P), 1))
        def to(col, k): nonlocal C; k = np.clip(k, 0, 1)[:, None]; C = C * (1 - k) + np.array(col, np.float32) * k
        for J in joints:
            for i, (r, a) in enumerate(((.045, .3), (.034, .4), (.028, .4), (.03, .75))): to((.38, .36, .40) if i < 3 else (.07, .065, .07), np.exp(-(np.linalg.norm(P - np.array(J[i]), axis=1) / r) ** 2) * a)
        to((.46, .44, .47), np.exp(-(np.linalg.norm(P - np.array(palm), axis=1) / .09) ** 2) * .35)
        q = P @ np.array([[9., 3, 0], [2, 9, 4], [0, 4, 7]]).T; to((.36, .4, .43), (np.abs(np.sin(q[:, 0] + np.sin(q[:, 1] * 1.7) * 1.2) * np.cos(q[:, 2] * .8 + q[:, 0] * .3)) < .045) * .06); return C
    return paint
def hand_zones_of(joints, cracks=()):
    """skin folds ring the finger joints, knuckles are flushed"""
    def zones(P, N):
        P = P.astype(np.float64); n = len(P); best = np.full(n, 9.0); along = np.zeros(n); amp = np.zeros(n); red = np.zeros(n)
        for J in joints:
            J = np.array([tuple(j) for j in J]); L_ = np.linalg.norm(np.diff(J, axis=0), axis=1); far = np.concatenate([[0], np.cumsum(L_)])
            for i in range(3):
                a, ba = J[i], J[i + 1] - J[i]; t = np.clip(((P - a) @ ba) / (ba @ ba), 0, 1); d = np.linalg.norm(P - a - t[:, None] * ba, axis=1); near = d < best; q = far[i] + t * L_[i]
                w = .14 + sum(np.exp(-((q - far[k]) / .013) ** 2) * h for k, h in ((0, .6), (1, .9), (2, .8))); along = np.where(near, q, along); amp = np.where(near, w * (1 - np.clip((d - .042) / .02, 0, 1)), amp); best = np.where(near, d, best); red = np.maximum(red, np.exp(-(np.linalg.norm(P - J[i], axis=1) / .03) ** 2) * .8)
        return {'Flow': np.stack([along, P[:, 0] + P[:, 1] * .7, np.clip(amp, 0, 1)], 1), 'Zone': np.stack([np.full(n, .10), red, np.zeros(n)], 1), 'Crack': fractures(P.astype(np.float32), N, cracks, 3)}
    return zones
# cracks over the back of his hand, his palm and along the fingers: (start, way, length, half width, heat)
ARM_CRACKS = [((0, -.08, -.30), (.10, 0, 1), .54, .0062, 1), ((-.06, -.07, -.14), (-.22, 0, 1), .40, .0055, .9), ((.06, -.07, -.10), (.28, 0, 1), .36, .0055, .85), ((.0, .07, -.28), (-.12, 0, 1), .50, .0055, .9), ((.05, .05, .02), (.35, 0, 1), .26, .0045, .7)] + [((x, -.05, z), (math.sin(a), 0, math.cos(a)), .17, .0042, .6) for x, _, z, a, _, _ in DIGITS]
GRIP_CRACKS = [((-.40, -.28, -.74), (1, 0, .8), .50, .0066, 1), ((-.24, -.30, -.56), (1, .15, .3), .40, .0060, .95), ((-.10, -.30, -.42), (-.8, .6, .4), .30, .0055, .8), ((.02, -.30, -.42), (1, .35, .2), .34, .0055, .8)]
def arm_clay(vox=.003):
    c = Clay((-.31, -.17, -.62), (.24, .16, .66), vox); E, Pa = Clay.ell, Clay.path
    c.add(Pa([(0, -.005, -.75), (0, -.005, -.5), (.004, -.004, -.25), (0, -.004, -.06), (-.002, -.004, .03)], [.092, .098, .091, .072, .074], 4, (1, .8, 1)), .02)
    c.add(Clay.slab((-.002, -.008, .13), (.108, .036, .125), .034), .045); c.add(E((-.072, .02, .085), (.045, .034, .08), (0, -.35, 0)), .03); c.add(E((.074, .012, .09), (.036, .032, .1)), .03); c.push((.005, .045, .13), (.045, .025, .06), -.011)
    n = [(0, 1, 0)] * 4; js = [digit_joints(q) for q in DIGITS]
    for J, q in zip(js, DIGITS): finger(c, J, n if q[3] > -.5 else [(.25, 1, .1)] * 4, q[5])
    up = lambda pts: [c.snap((x, 0, z), (0, 1, 0), .15) for x, z in pts]; dn = lambda pts: [c.snap((x, 0, z), (0, -1, 0), .15) for x, z in pts]
    c.line(up([(-.115, .165), (-.06, .16), (-.032, .105), (-.036, .03)]), .0042, -.0065); c.line(up([(-.112, .178), (-.03, .165), (.06, .12), (.095, .1)]), .0038, -.0055); c.line(up([(.115, .175), (.05, .185), (-.02, .2), (-.055, .222)]), .0038, -.0055)      # palm lines
    c.line(up([(.02, .05), (.01, .12), (.0, .18)]), .003, -.003)
    for z in (.004, -.012): c.line(up([(-.07, z), (0, z + .008), (.07, z)]), .0036, -.0048)
    for x, x1 in ((-.018, -.022), (.012, .02)): c.line(up([(x * .4, .02), (x, -.1), (x1, -.24)]), .0085, .0068, 4)                       # wrist tendons
    for J in js[:4]: c.line(dn([(J[0].x * .35, .02), (J[0].x * .75, .12), (J[0].x, J[0].z - .01)]), .0075, .0085, 4)
    for q in ([(-.05, -.02), (-.056, -.09), (-.04, -.16), (-.055, -.25), (-.035, -.36)], [(-.04, -.16), (-.012, -.21), (-.004, -.3)], [(.045, -.03), (.052, -.12), (.034, -.2), (.05, -.3)]): c.line(up(q), .0058, .0058, 5)
    for q in ([(.06, .17), (.045, .1), (.062, .04), (.05, -.04), (.06, -.14)], [(-.03, .16), (-.012, .1), (.045, .1)], [(-.05, .06), (-.03, -.02), (-.045, -.12)]): c.line(dn(q), .0055, .0055, 5)
    c.rough(.05, .0016, 3); c.rough(.016, .0007, 5, 2); return c, js

def skin_weights(P):
    """which finger bones move each point: (joint numbers, weights)"""
    best = np.full(len(P), 9e9); J_ = np.zeros((len(P), 4), np.uint16); W_ = np.zeros((len(P), 4), np.float32); W_[:, 0] = 1; st = lambda s, a: np.clip((s - a + .021) / .042, 0, 1) ** 2 * (3 - 2 * np.clip((s - a + .021) / .042, 0, 1))
    for i, q in enumerate(DIGITS):
        J = digit_joints(q); a = np.array(J[0]); d = np.array((J[3] - J[0]).normalized()); s = (P - a) @ d; off = np.linalg.norm(P - a - np.outer(np.clip(s, 0, None), d), axis=1); ok = (off < best) & (s > -.022) & (off < q[5] * 2.4); best = np.where(ok, off, best); l1, l2 = q[4][0], q[4][0] + q[4][1]
        w = np.stack([1 - st(s, 0), st(s, 0) - st(s, l1), st(s, l1) - st(s, l2), st(s, l2)], 1); b = 1 + i * 3; J_[ok] = (0, b, b + 1, b + 2); W_[ok] = w[ok]
    h = np.clip((P[:, 2] + .085) / .115, 0, 1); h = h * h * (3 - 2 * h); own = J_[:, 1] > 0; J_[own, 0] = 16; J_[~own, 1] = 16; W_[~own, 0] = 1 - h[~own]; W_[~own, 1] = h[~own]      # bone 16 is the wrist, 0 the forearm
    return J_, W_ / W_.sum(1, keepdims=True)

# his sleeve is part of the cloak: king.py
GRIP_C = Vector((-.01, -.17, -.23))
def grip_joints():
    out = []
    for n in range(4): y = -.085 - n * .06; out.append(([(-.07, -.33 - n * .016, -.45), (-.25 - n * .006, y - .065, -.46), (-.345 + n * .008, y, -.37), (-.27 + n * .012, y + .018, -.25)], .031 - n * .0016))
    out.append(([(.03, -.35, -.45), (.21, -.29, -.46), (.325, -.17, -.38), (.265, -.095, -.26)], .038)); return out
def grip_clay(vox=.003):
    c = Clay((-.86, -.56, -1.2), (.42, .02, -.18), vox); E, Pa = Clay.ell, Clay.path; c.add(Pa([(-.95, -.35, -1.4), (-.6, -.36, -1), (-.3, -.37, -.66), (-.14, -.37, -.52)], [.115, .1, .07, .068], 4, (1, .85, 1)), .02)
    c.add(E((-.05, -.375, -.46), (.13, .066, .085), (0, .3, 0)), .05)
    for J, r in grip_joints():
        nn = [GRIP_C - Vector(j) for j in J]; nn[0] = Vector((0, .3, 1)); finger(c, J, nn, r); a, b = Vector((-.2, -.36, -.58)), Vector(J[0]); c.add(Pa([tuple(a), tuple(a.lerp(b, .55) + Vector((0, -.004, -.012))), tuple(b)], [r * .7, r * .62, r * .9], 4), .018)
    vein = lambda pts, w=.0055, h=.0055: c.line([c.snap(p, (0, .55, 1) if p[0] > -.25 else (0, 1, .3), .14) for p in pts], w, h, 5)
    vein([(-.34, -.37, -.7), (-.27, -.36, -.63), (-.22, -.37, -.6), (-.15, -.35, -.53), (-.12, -.36, -.49)]); vein([(-.22, -.37, -.6), (-.17, -.39, -.55), (-.1, -.41, -.5)]); vein([(-.6, -.36, -1), (-.48, -.37, -.86), (-.4, -.35, -.77), (-.34, -.37, -.7)])
    c.rough(.05, .0016, 3); c.rough(.016, .0007, 5, 2); return c

def vambrace(a, b, r0, r1, flat=.85, bare=9.):
    """a spiked iron forearm guard running from a (wrist) to b (elbow)"""
    iron, trim = K('blackiron', 0x3a3a42), K('oldgold', 0xb88c3c); a, b = Vector(a), Vector(b); d = b - a; L_ = d.length; R_ = lambda y: r0 + (r1 - r0) * y; parts = []
    prof = [(R_(0) + .001, .0), (R_(0) + .02, -.008), (R_(0) + .016, .012)] + [(R_(t) + .010 + .004 * math.sin(t * 9), t * L_) for t in np.linspace(.08, .92, 14)] + [(R_(1) + .018, L_ - .012), (R_(1) + .024, L_ + .008), (R_(1) + .001, L_)]; vs, fs = lathe(prof, 48); parts.append(((vs, fs[:-2]), iron))
    for t, w in ((0, .009), (.13, .004), (.5, .0055), (.87, .004), (1, .0095)): rr = R_(t) + (.018 if t in (0, 1) else .0125); parts.append((tube([(math.cos(k / 64 * math.tau) * rr, t * L_, math.sin(k / 64 * math.tau) * rr) for k in range(65)], [w] * 65, 8), trim))
    for row, t in enumerate((.3, .7)):
        for k in range(9):
            q = (k + row * .5) / 9 * math.tau
            if math.sin(q) > bare: continue                                              # no thorns on the side that lies on the stone
            rr = R_(t) + .012; c = Vector((math.cos(q), 0, math.sin(q))); p = c * rr + Vector((0, t * L_, 0)); parts.append((lathe([(.0145, -.004), (.0145, .004), (.010, .009), (.001, .009)], 14), trim) if False else (ball(tuple(p), .0125, (1, .6, 1), sub=2), trim)); parts.append((curl([tuple(p), tuple(p + c * .022 + Vector((0, .006, 0))), tuple(p + c * .05 + Vector((0, .022, 0)))], [.0088, .0058, .0004], 7), iron))
    y = d.normalized(); x = y.cross(Vector((0, 1, 0))).normalized(); z = x.cross(y); M_ = lambda v: a + x * v.x + y * v.y + z * v.z * flat; return [(([V(*M_(T(v))) for v in g[0]], g[1]), c) for g, c in parts]
def sleeve(a, b, r0, r1):
    a, b = Vector(a), Vector(b); d = b - a; y = d.normalized(); x = y.cross(Vector((0, 1, 0))).normalized(); z = x.cross(y); L_ = d.length; vs, fs, n, rows = [], [], 120, 40
    def P(t, k, o): q = k / n * math.tau; f = .5 + .5 * math.sin(q * 9 + 2 * math.sin(q * 2) + t * 1.5); r = r0 + (r1 - r0) * t ** .7 + .03 * (f - .5) * (1 - t * .35) + .018 * math.exp(-t * 30) - o; return a + y * (t * L_ + .03 * math.sin(q * 3) * (1 - t)) + x * math.cos(q) * r + z * math.sin(q) * r
    prof = [(t, 0) for t in list(np.linspace(0, .12, 20)) + list(np.linspace(.15, 1, rows - 20))] + [(t, .012) for t in np.linspace(1, 0, rows)]
    for t, o in prof: vs += [V(*P(float(t), k, o)) for k in range(n)]
    m = len(prof); fs = [(i * n + k, i * n + (k + 1) % n, ((i + 1) % m) * n + (k + 1) % n, ((i + 1) % m) * n + k) for i in range(m) for k in range(n)]
    col = lambda i: K('cloth', (.8, .6, .9)) if 3 <= i < 6 or 14 <= i < 17 else K('cloth', 0x2c2a34)
    return [((vs, fs[i * n:(i + 1) * n]), col(i)) for i in range(m)], a, y
def sleeve_paint(a, y):
    def f(p, c):
        if kind_of(c) != 'cloth': return c
        return (.78, .58, .24) if c[2] > .5 else c
    return f

# ---------------- final models ----------------
def uv_head(P, lv):
    """face-heavy round map; the seam runs down the back of the head"""
    p = P[lv] - np.array([0, -.03, -.02]); th = np.arctan2(p[:, 0], p[:, 2]); u = .5 + (th + .6 * np.sin(th)) / math.tau; t = u.reshape(-1, 3); w = (t.max(1) - t.min(1)) > .5; t[w] = np.where(t[w] < .5, t[w] + 1, t[w]); ph = np.arctan2(p[:, 1], np.hypot(p[:, 0], p[:, 2])); return np.stack([t.ravel(), .5 + ph / 2.9], 1)
def uv_front(P, lv):
    q = P[lv]; t = q.reshape(-1, 3, 3); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2]; back = np.repeat(n < 0, 3); a = (q[:, 0] + .87) / 1.74; return np.stack([np.where(back, .765 + a * .23, .005 + a * .75), (q[:, 1] - .85) / .93], 1)

def build(part):
    if part not in PARTS: raise SystemExit('the first Hades: king.py makes that part now')
    q = 1 if OPT['tex'] >= 1 else 1.7                                      # drafts use coarser clay
    if part == 'head':
        c = face(.0018 * q); me = c.mesh(); write_hair('head_hair', join(list(hair(c, me)))); make_clay('head_skin', me, thin(me.copy(), 60000), 'skin', face_paint, tex=3072, fs=1.5, cage=.0022, uv=uv_head, zones=face_zones)
    if part == 'eyes': eyes(); teeth()
    if part == 'crown': rings(); crown()
    if part == 'armor': armour()
    if part == 'robe':
        write_hair('chest_fur', fur()); c = robe(.0032 * q); me = c.mesh(); make_clay('chest_robe', me, thin(me.copy(), 26000), 'cloth', robe_paint, tex=2048, cage=.012, uv=uv_front)
    if part == 'arm':
        c, js = arm_clay(.0024 * q); me = c.mesh(); make_clay('arm_skin', me, thin(me.copy(), 22000), 'deadskin', hand_paint_of(js, (0, .04, .13)), tex=2048, fs=1.6, cage=.006, attach=skin_weights, zones=hand_zones_of(js, ARM_CRACKS))
        make('arm_gear', [(talon(J, [(0, 1, 0)] * 4, d[5]), K('horn', 0x2c2824)) for J, d in zip(js, DIGITS)] + vambrace((0, 0, -.16), (0, 0, -.52), .090, .120, bare=.15), tex=2048, attach=skin_weights)
    if part == 'grip':
        c = grip_clay(.0024 * q); J = grip_joints(); me = c.mesh(); make_clay('grip_skin', me, thin(me.copy(), 24000), 'deadskin', hand_paint_of([j for j, r in J], (-.05, -.33, -.42)), tex=2048, fs=1.9, cage=.006, zones=hand_zones_of([j for j, r in J], GRIP_CRACKS + [(tuple(j[0]), tuple(j[1] - j[0] if isinstance(j[0], Vector) else Vector(j[1]) - Vector(j[0])), .30, .0045, .7) for j, r in J]))
        g, a, y = sleeve((-.60, -.36, -1.0), (-1.25, -.35, -1.75), .13, .2); make('grip_gear', [(talon(j, [GRIP_C - Vector(k) for k in j], r), K('horn', 0x2c2824)) for j, r in J] + vambrace((-.34, -.366, -.70), (-.62, -.36, -1.02), .078, .112) + g, sleeve_paint(a, y), tex=2048)
PARTS = ('arm', 'grip')                                                                 # his head, body and crown are made in king.py now
