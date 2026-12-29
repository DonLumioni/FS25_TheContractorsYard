"""Sandstone walling, dressed stone and stone slates for the traditional head office."""
import numpy as np; from PIL import Image
def noise(r, w, h, N, M): 
    a = r.random((h, w)); a = np.pad(a, 2, mode="wrap"); return np.asarray(Image.fromarray((a * 255).astype("uint8")).resize((N, M), Image.BICUBIC, box=(2, 2, w + 2, h + 2)), "f") / 255 - .5
im = lambda a: Image.fromarray(a.clip(0, 255).astype("uint8"))
def bumps(h, k): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return im((n * .5 + .5) * 255)
SAND = [(196, 156, 108), (184, 140, 94), (206, 170, 122), (172, 128, 92), (190, 150, 112), (200, 146, 100), (166, 136, 106), (210, 178, 134)]
def walling(seed, N=2048):                               # 2.4 m square of coursed rubble
    r = np.random.default_rng(seed); y, x = np.mgrid[0:N, 0:N].astype("f"); wx, wy = (x + noise(r, 40, 40, N, N) * 22) % N, (y + noise(r, 40, 40, N, N) * 18) % N; out = np.zeros((N, N, 3), "f"); H = np.zeros((N, N), "f"); E = np.zeros((N, N), "f")
    c = r.uniform(.6, 1.3, 13); ys = np.r_[0, np.cumsum(c / c.sum() * N)]
    for i in range(13):
        k = int(r.integers(6, 9)); w = r.uniform(.5, 1.6, k); xs = np.r_[0, np.cumsum(w / w.sum() * N)]; qx = (wx + r.uniform(0, N)) % N; row = (wy >= ys[i]) & (wy < ys[i + 1])
        for a, b in zip(xs, xs[1:]):
            m = row & (qx >= a) & (qx < b); d = np.minimum(np.minimum(qx[m] - a, b - qx[m]), np.minimum(wy[m] - ys[i], ys[i + 1] - wy[m])); out[m] = np.array(SAND[r.integers(8)], "f") * r.uniform(.84, 1.10); E[m] = d; H[m] = r.uniform(-1, 1)
    f = np.clip((E - 5) / 11, 0, 1); f = f * f * (3 - 2 * f); s = noise(r, 120, 120, N, N) * .5 + noise(r, 480, 480, N, N) * .45 + noise(r, 30, 30, N, N) * .5; out *= (1 + .36 * s)[:, :, None]; mo = np.array((196, 178, 146), "f") * (1 + .16 * noise(r, 600, 600, N, N))[:, :, None]; f3 = f[:, :, None]
    return im(mo * (1 - f3) + out * f3), bumps(f * (7 + 1.5 * H) + s * 4 * f, .5)
def slates(seed, N=2048, rows=20):                       # one whole slope, courses getting smaller towards the ridge (top of the picture)
    r = np.random.default_rng(seed); out = np.zeros((N, N, 3), "f"); H = np.zeros((N, N), "f"); C = [(128, 112, 90), (112, 100, 84), (142, 124, 98), (104, 96, 86), (134, 108, 82), (120, 112, 98)]
    h = np.linspace(.62, 1.4, rows); ys = np.r_[0, np.cumsum(h / h.sum() * N)].round().astype(int)
    for i in range(rows):
        x = -r.uniform(0, 100)
        while x < N: w = r.uniform(70, 170) * h[i]; a, b = int(max(x, 0)), int(min(x + w, N)); q = r.uniform(.78, 1.16); out[ys[i]:ys[i + 1], a:b] = np.array(C[r.integers(6)], "f") * q; H[ys[i]:ys[i + 1], a:b] = r.uniform(0, 3); out[ys[i]:ys[i + 1], a:a + 5] *= .35; H[ys[i]:ys[i + 1], a:a + 5] = -5; x += w
    s = noise(r, 200, 200, N, N) * .4 + noise(r, 40, 40, N, N) * .5; out *= (1 + .4 * s)[:, :, None]; moss = np.clip((noise(r, 18, 18, N, N) + noise(r, 70, 70, N, N) * .8 - .28) * 5, 0, .55)[:, :, None]; out = out * (1 - moss) + np.array((104, 108, 58), "f") * moss
    np.save("tex/rows.npy", ys / N); return im(out), bumps(H + s * 3, .5)
for n, (a, b) in dict(sand=walling(3), slate=slates(5)).items(): a.save(f"tex/{n}.png"); b.save(f"tex/{n}N.png")
r = np.random.default_rng(9); a = np.array((206, 172, 124), "f") * (1 + .16 * noise(r, 300, 300, 1024, 1024) + .14 * noise(r, 9, 9, 1024, 1024) + .10 * noise(r, 60, 14, 1024, 1024))[:, :, None]; im(a).save("tex/ashlar.png")
from PIL import ImageDraw, ImageFont
q = Image.new("RGB", (2400, 336), (28, 58, 42)); d = ImageDraw.Draw(q); d.rectangle((24, 24, 2376, 312), outline=(214, 180, 104), width=8); d.text((1200, 164), "YOUR COMPANY NAME", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 158), fill=(232, 206, 140), anchor="mm"); q.save("tex/nameold.png")
