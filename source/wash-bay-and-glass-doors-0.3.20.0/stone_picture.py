# stone_picture.py <out folder>: a natural squared-rubble wall, drawn from a height map, so that light, dirt and
# colour follow the same shapes. Repeats without a seam. Writes farmStone.png and farmStone_normal.png (2048).
import sys, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image
OUT = sys.argv[1]; N = 2048; R = np.random.default_rng(11)
def blur(a, s): return gaussian_filter(a, s, mode="wrap")
def noise(beta, seed, lo=1, hi=1024, sx=1., sy=1.):
    """Cloudy noise that repeats: beta is how much the coarse shapes outweigh the fine ones."""
    r = np.random.default_rng(seed); k = np.fft.fftfreq(N) * N; kx, ky = np.meshgrid(k, k); f = np.hypot(kx * sx, ky * sy); f[0, 0] = 1
    a = np.where((f >= lo) & (f <= hi), f ** (-beta / 2), 0); a[0, 0] = 0
    q = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * a).real; return q / q.std()
# ---------- the stones: squared blocks of many sizes on a fine grid, some through two or three courses ----------
G = 44; S = []; bands = [4, 3, 5, 3, 4, 2, 5, 4, 3, 5, 3, 3]; assert sum(bands) == G; y = 0
for h in bands:
    x0 = R.uniform(0, G); left = G; cuts = []
    while left > 0:
        w = max(2.4, h * R.uniform(1.0, 2.7)) if h > 2 else R.uniform(2.6, 6.5); w = min(w, 9.5)
        if left - w < max(2.6, h * .9): w = left
        cuts.append(w); left -= w
    if cuts[-1] > 10: w = cuts.pop(); cuts += [w * .55, w * .45]
    x = x0
    for w in cuts:
        if h >= 4 and R.random() < .30:                       # two flat ones, one on the other, sometimes with a joint
            t = h * R.uniform(.4, .6)
            for yy_, hh_ in ((y, t), (y + t, h - t)):
                if w > 5.5 and R.random() < .6: q = w * R.uniform(.38, .62); S += [(x, yy_, q, hh_), (x + q, yy_, w - q, hh_)]
                else: S.append((x, yy_, w, hh_))
        else: S.append((x, y, w, h))
        x += w
    y += h
c = N / G; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
wx, wy = noise(3.2, 1, 3, 40) * 6.5 + noise(3.0, 2, 40, 300) * 1.1, noise(3.2, 3, 3, 40) * 5.5 + noise(3.0, 4, 40, 300) * 1.1     # no edge is straight
px, py = xx + wx, yy + wy
depth = np.full((N, N), -99., np.float32); who = np.zeros((N, N), int); tilt = np.zeros((N, N), np.float32)
for i, (x, y, w, h) in enumerate(S):
    cx, cy, hw, hh = (x + w / 2) * c, (y + h / 2) * c, w * c / 2 - R.uniform(5, 8.5), h * c / 2 - R.uniform(5, 8.5); pad = 40
    X = np.arange(int(cx - w * c / 2 - pad), int(cx + w * c / 2 + pad)); Y = np.arange(int(cy - h * c / 2 - pad), int(cy + h * c / 2 + pad)); iy, ix = np.ix_(Y % N, X % N)
    u = (px[iy, ix] - cx + N / 2) % N - N / 2; v = (py[iy, ix] - cy + N / 2) % N - N / 2; a = np.radians(R.normal(0, 1.1)); u, v = u * np.cos(a) - v * np.sin(a), u * np.sin(a) + v * np.cos(a)
    u = u * (1 + R.normal(0, .035) * v / hh); v = v * (1 + R.normal(0, .05) * u / hw); r = R.uniform(7, 20); qx, qy = np.abs(u) - hw + r, np.abs(v) - hh + r
    d = -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r); new = d > depth[iy, ix]
    depth[iy, ix] = np.where(new, d, depth[iy, ix]); who[iy, ix] = np.where(new, i, who[iy, ix]); tilt[iy, ix] = np.where(new, R.normal(0, .10) * u / hw + R.normal(0, .12) * v / hh + R.uniform(-.14, .14), tilt[iy, ix])
pick = lambda f: np.array([f(i) for i in range(len(S))], np.float32)[who]
# ---------- height: rounded worn edges, a hand-dressed face, lime mortar set a little back ----------
face = np.clip(depth / pick(lambda i: R.uniform(9, 20)), 0, 1); face = np.sin(face * np.pi / 2)
rough = noise(2.5, 5, 10, 700); bed = noise(1.9, 6, 6, 500, 1., .16); pits = np.clip(noise(1.5, 7, 60, 700) - 1.75, 0, 2); chips = np.clip(noise(2.6, 8, 14, 160) - .9, 0, 1.5) * np.exp(-np.clip(depth, 0, 99) / 16)
stoneh = .44 + .42 * face + tilt * .55 * face + .050 * rough + .036 * bed * pick(lambda i: R.uniform(.2, 1.5)) - .10 * pits - .26 * chips
mort = .36 + .030 * noise(2.0, 9, 10, 300) + .020 * noise(.8, 10, 120, 1000) - .05 * np.clip(noise(2.8, 12, 4, 40), 0, 2)
inside = np.clip((depth + 1.5) / 4, 0, 1); H = mort * (1 - inside) + np.maximum(stoneh, mort - .05) * inside
# ---------- colour ----------
PAL = np.array([(178, 158, 126), (166, 146, 114), (190, 171, 139), (152, 134, 107), (171, 148, 110), (158, 146, 126), (139, 125, 104), (184, 160, 120), (163, 140, 108), (150, 142, 128), (173, 145, 108), (128, 113, 93)], float) / 255
k = R.choice(len(PAL), len(S), p=[.14, .13, .1, .1, .1, .1, .07, .08, .08, .05, .03, .02]); base = PAL[k] * R.normal(1, .045, (len(S), 1)) ; col = base[who]
cloud, mid, grain = noise(2.9, 20, 4, 120), noise(1.8, 21, 30, 500), noise(.5, 22, 250, 1024); strata = noise(2.0, 23, 8, 500, 1., .09)
v = 1 + .060 * cloud + .052 * mid + .050 * grain + .050 * strata * pick(lambda i: R.uniform(0, 1.5)); col = col * v[..., None]
iron = np.clip(noise(2.6, 24, 5, 90) - .55, 0, 1.6) * pick(lambda i: max(0, R.normal(.25, .4))); col = col * (1 + iron[..., None] * np.array([.01, -.07, -.17]))
grey = np.clip(noise(2.6, 25, 3, 200) - .15, 0, 1.5)[..., None] * .34; col = col * (1 - grey) + grey * (col.mean(-1, keepdims=True) * np.array([.90, .90, .86]))      # weathering
lich = np.clip((noise(2.2, 26, 20, 300) - 1.7) * 2.2, 0, 1)[..., None] * .5; col = col * (1 - lich) + lich * np.array([.70, .69, .60])
soot = np.clip(noise(2.4, 27, 12, 300) - 1.35, 0, 1)[..., None]; col = col * (1 - .42 * soot)
m = np.array([176, 164, 140]) / 255 * (1 + .05 * noise(2.4, 30, 4, 200) + .075 * noise(.3, 31, 200, 1024) + .04 * noise(1.2, 32, 60, 500))[..., None]; speck = np.clip(noise(.4, 33, 160, 700) - 1.9, 0, 1)[..., None]; m = m * (1 - .55 * speck)
col = m * (1 - inside[..., None]) + col * inside[..., None]
# ---------- shade that is always there: dirt in the joints, lighter worn tops, soft light from above ----------
hollow = np.clip(blur(H, 11) - H, 0, None) * 1.55 + np.clip(blur(H, 3.5) - H, 0, None) * 2.1; ridge = np.clip(H - blur(H, 7), 0, None)
gy = np.gradient(blur(H, 1.2), axis=0); light = np.clip(1 + gy * 3.2, .74, 1.16)
col = col * np.clip(1 - hollow, .42, 1)[..., None] * (1 + .32 * ridge)[..., None] * light[..., None]
col = np.clip(col, 0, 1) ; col = col / col.mean() * .52
Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(OUT + "/farmStone.png")
h = blur(H, 1.0) * 19; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)
Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8)).save(OUT + "/farmStone_normal.png"); np.save(OUT + "/height.npy", H.astype(np.float16))
