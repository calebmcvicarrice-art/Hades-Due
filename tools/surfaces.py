# Walls and floor: carved height maps turned into colour, roughness and bump textures. All of them tile.
import kit
from kit import *

def fbm(h, w, lo, hi, beta=1.0, seed=0, sx=1.0, sy=1.0):
    """tileable noise from frequencies lo..hi (cycles over the picture height), about -1..1. sx, sy stretch it"""
    rng = np.random.default_rng(seed); fy = np.fft.fftfreq(h) * h * sy; fx = np.fft.rfftfreq(w) * h * sx; f = np.hypot(fy[:, None], fx[None]); a = np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1e-6) ** beta, 0)
    s = np.fft.rfft2(rng.standard_normal((h, w))) * a; n = np.fft.irfft2(s, (h, w)); return (n / (np.abs(n).std() * 1.0 + np.abs(n).mean() + 1e-9) * .62).astype(np.float32)
def blur(a, r):
    """round soft blur that wraps, r in pixels"""
    h, w = a.shape; fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]; return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (math.pi * r) ** 2 * (fx * fx + fy * fy)), (h, w)).astype(np.float32)
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rgb = lambda h: np.array(hexc(h)[:3], np.float32)

def cracks(h, w, n, seed, px, length=(.2, .5), wander=.35):
    """wandering cracks with side branches, returned as depth 0..1"""
    rng = random.Random(seed); D = np.zeros((h, w), np.float32); todo = [(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0, 6.3), rng.uniform(*length) * h, 1.0) for _ in range(n)]
    while todo:
        x, y, a, L_, k = todo.pop(); s = 0; bend = 0; a0 = a
        while s < L_:
            bend = bend * .9 + rng.gauss(0, wander) * .12 - (a - a0) * .012; a += bend + (rng.gauss(0, .5) if rng.random() < .05 else 0); x += math.cos(a) * 2; y += math.sin(a) * 2; s += 2; q = k * min(1, (L_ - s) / (L_ * .5)) * (.6 + .4 * rng.random()); r = max(1, int(px * q))
            for i in range(-r, r + 1):
                for j in range(-r, r + 1):
                    if i * i + j * j <= r * r: yy, xx = int(y + i) % h, int(x + j) % w; D[yy, xx] = max(D[yy, xx], q * (1 - math.hypot(i, j) / (r + 1)))
            if rng.random() < .012 and k > .45: todo.append((x, y, a + rng.choice((-1, 1)) * rng.uniform(.5, 1.2), L_ * rng.uniform(.2, .5), k * .7))
    return D

def layout(h, w, rows, widths, seed, merge=.0):
    """stone courses: returns block number, distance to its edge (px), and position inside the block"""
    rng = random.Random(seed); ys = [0]
    for r in rows: ys.append(ys[-1] + r)
    ys = [int(y / ys[-1] * h) for y in ys]; ID = np.zeros((h, w), np.int32); D = np.zeros((h, w), np.float32); U = np.zeros((h, w), np.float32); V_ = np.zeros((h, w), np.float32); n = 0
    WX = fbm(h, w, 3, 40, 1.1, seed + 50) * h * .0032; WY = fbm(h, w, 3, 40, 1.1, seed + 51) * h * .0032; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X = (X + WX) % w; Y = Y + WY
    for r in range(len(rows)):
        x = rng.uniform(0, widths[1]) * h; start = x; cuts = [x]
        while cuts[-1] - start < w - widths[0] * h * 1.4: cuts.append(cuts[-1] + rng.uniform(*widths) * h)
        cuts[-1] = start + w if cuts[-1] - start > w - widths[0] * h * .7 else cuts[-1]
        if cuts[-1] < start + w: cuts.append(start + w)
        y0, y1 = ys[r], ys[r + 1]; band = (Y >= y0) & (Y < y1) if 0 < r < len(rows) - 1 else ((Y >= y0) & (Y < y1)) | ((Y < y0) if r == 0 else (Y >= y1))
        for a, b in zip(cuts, cuts[1:]):
            lx = (X - a) % w; m = band & (lx < b - a); dx = np.minimum(lx, b - a - lx); dy = np.minimum(np.clip(Y - y0, 0, None), np.clip(y1 - Y, 0, None)); R_ = h * .016; q = np.where((dx < R_) & (dy < R_), R_ - np.hypot(R_ - dx, R_ - dy), np.minimum(dx, dy)); D[m] = q[m]; ID[m] = n; U[m] = (lx / (b - a))[m]; V_[m] = ((Y - y0) / (y1 - y0))[m]; n += 1
    return ID, D, U, V_, n

def finish(name, C, rough, H, size, metal=None, ao_r=(6, 24, 70)):
    """height (metres) and colour (sRGB) to the three textures, written as models/<name>.js"""
    h, w = H.shape; px = size / h; gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px); gy = (np.roll(H, 1, 0) - np.roll(H, -1, 0)) / (2 * px); n = np.stack([-gx, -gy, np.ones_like(H)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)
    A = np.ones_like(H)
    for r in ao_r: A *= np.clip(1 + (H - blur(H, r)) / (r * px) * 1.1, .25, 1.0)
    O = np.stack([np.clip(A, 0, 1), np.clip(rough, .05, 1), np.zeros_like(H) if metal is None else metal], 2); out = []
    for nm, a in (('c', np.clip(C, 0, 1)), ('o', O), ('n', n * .5 + .5)):
        i = bpy.data.images.new(nm, w, h, alpha=False); i.colorspace_settings.name = 'Non-Color'; p = np.ones((h, w, 4), np.float32); p[..., :3] = a; i.pixels.foreach_set(p[::-1].ravel()); i.file_format = 'JPEG'; q = os.path.join(TMP, name + nm + '.jpg'); i.save(filepath=q, quality=93); out.append(open(q, 'rb').read()); bpy.data.images.remove(i)
    P = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], np.float32); d = {'POSITION': P, 'NORMAL': np.tile(np.array([[0, 0, 1]], np.float32), (4, 1)), 'TEXCOORD_0': np.array([[0, 1], [1, 1], [1, 0], [0, 0]], np.float32), 'idx': np.array([0, 1, 2, 0, 2, 3], np.uint32)}
    if wanted(name): k = write_model(name, [(name, d, False)], out); BUILT.append(name); print('MODEL %s %dx%d %d KB' % (name, w, h, k // 1024), flush=True)

def stonework(h, w, size, rows, widths, seed, base, joint=.011, depth=.03, face=.007, tilt=.012, worn=0.0):
    """dressed blocks with mortar, chips, cracks and tool marks. returns height, colour, helpers"""
    px = size / h; ID, D, U, V_, n = layout(h, w, rows, widths, seed); rng = np.random.default_rng(seed); big, mid, fine, grit = fbm(h, w, 2, 30, 1.2, seed + 1), fbm(h, w, 14, 220, 1.0, seed + 2), fbm(h, w, 90, 900, .7, seed + 3), fbm(h, w, 300, 1100, .3, seed + 4)
    d = D * px; chip = st(fbm(h, w, 8, 160, .9, seed + 5), .35, 1.1) * .045; e = d - joint - chip * st(.09 - d, 0, .09); bev = st(e, 0, .022 + .016 * worn); off = rng.uniform(-1, 1, n)[ID] * .009; ta, tb = rng.uniform(-1, 1, n)[ID], rng.uniform(-1, 1, n)[ID]
    ang = rng.uniform(0, 3.14, n)[ID]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32) * px; tool = np.sin((X * np.cos(ang) + Y * np.sin(ang)) * 420 + mid * 5) * st(rng.random(n)[ID], .45, .8) * st(fine, -.5, .8)
    cr = cracks(h, w, int(w / h * 9), seed, 3.2); pit = st(fbm(h, w, 60, 400, .5, seed + 6), .95, 1.7); fce = off + ((U - .5) * ta + (V_ - .5) * tb) * tilt + mid * face * .55 + big * face * .5 + fine * .0011 + grit * .0004 + tool * .0009 - pit * .004 - cr * .011
    mortar = -depth + mid * .004 + fine * .003 + grit * .0012; H = mortar * (1 - bev) + fce * bev
    tint = rng.uniform(-1, 1, n)[ID][..., None]; hue = rng.uniform(-1, 1, n)[ID][..., None]; C = rgb(base) * (1 + tint * .17) * (1 + hue * np.array([.035, .0, -.05], np.float32)); C = C * (1 + (mid * .17 + big * .16 + fine * .13 + grit * .10)[..., None])
    C = C * (1 - .55 * st(-cr, -1, 0)[..., None] * 0 - .7 * cr[..., None]); C = C * (1 - .4 * pit[..., None]); C = C * bev[..., None] + rgb(base) * .42 * (1 + (fine * .3 + grit * .2)[..., None]) * (1 - bev[..., None])
    curv = np.clip((H - blur(H, 5)) / .0035, -1.5, 1.5); C = C * (1 + np.clip(curv, 0, 2) * .28 + np.clip(curv, -2, 0) * .22)[..., None]; return H, C, dict(d=d, bev=bev, big=big, mid=mid, fine=fine, grit=grit, X=X, Y=Y, cr=cr, ID=ID, n=n, U=U, V=V_)

def lay(C, col, k): k = np.clip(k, 0, 1)[..., None]; return C * (1 - k) + (col if isinstance(col, np.ndarray) else rgb(col)) * k

def wall():
    """8.8 x 4.4 m: soot towards the ceiling, damp and moss towards the floor"""
    q = 1 if OPT['tex'] >= 1 else 2; h, w = 2048 // q, 4096 // q; H, C, s = stonework(h, w, 4.4, [.36, .42, .40, .46, .38, .44, .42, .40, .46, .48], (.13, .25), 21, 0x6e645b); y = 1 - s['Y'] / 4.4
    streak = st(fbm(h, w, 3, 90, .7, 40, 1.0, .07), .3, 1.4); wet = st(.34 - y + s['big'] * .07, 0, .3); soot = st(y - .74 + s['big'] * .07, 0, .3); C = lay(C, 0x1b1712, streak * .62); C = lay(C, 0x2a241d, wet * .55); C = lay(C, 0x0e0b09, soot * .75)
    m = st(fbm(h, w, 5, 200, 1.0, 41) + (1 - s['bev']) * .9 + wet * 1.0 - 1.15, 0, .7); C = lay(C, rgb(0x33421c) * (1 + (s['fine'] * .4 + s['grit'] * .3)[..., None]), m * .85); H = H + m * (.004 + s['grit'] * .0016 + s['fine'] * .0015)
    salt = st(fbm(h, w, 4, 300, 1.0, 42) - .9 - soot * 2, 0, .8); C = lay(C, 0xb0a48e, salt * .35); r = .86 + s['fine'] * .06 - wet * .28 - streak * .16 + m * .15; finish('wall', C, r, H, 4.4)

def floor():
    """4.4 m of worn flagstones with dirt, old stains and standing water"""
    q = 1 if OPT['tex'] >= 1 else 2; h = w = 2048 // q; H, C, s = stonework(h, w, 4.4, [.9, 1.05, .8, 1.0], (.17, .29), 77, 0x5e564e, joint=.012, depth=.026, face=.006, tilt=.014, worn=1.0)
    dirt = st(fbm(h, w, 3, 160, 1.1, 60) + (1 - s['bev']) * 1.1 - .55, 0, .9); C = lay(C, rgb(0x2a2018) * (1 + (s['fine'] * .35 + s['grit'] * .3)[..., None]), dirt * .8); H = H + dirt * (.004 + s['grit'] * .0014)
    st_ = st(fbm(h, w, 2, 60, 1.3, 61) - 1.0, 0, .5); C = lay(C, 0x32100a, st_ * .55); low = blur(H, 40); water = st(-.0055 - low + s['big'] * -.002, 0, .003) * st(fbm(h, w, 2, 14, 1.2, 63), .1, .7); lvl = low + .001; H = H * (1 - water * .93) + lvl * water * .93
    C = C * (1 - .5 * water[..., None]); r = .8 + s['fine'] * .08 + dirt * .12 - water * .72 - st_ * .2 - st(s['bev'], .5, 1) * .1; finish('floor', C, r, H, 4.4)

def build(part): {'wall': wall, 'floor': floor}[part]()
