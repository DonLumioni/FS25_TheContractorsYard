# new worn surfaces, all made here
r = np.random.default_rng(4); Y = lambda p: np.asarray(Image.open(YARD + p + ".dds").convert("RGB"), float)
def cloud(n, *sizes, seed=0, wide=1):
    """Soft blotches that repeat without a seam, about 0 with spread 1."""
    q = np.random.default_rng(seed); out = np.zeros((n, n))
    for s in sizes: a = q.random((s, max(1, s // wide))); a = np.pad(a, 2, mode="wrap"); im = np.asarray(Image.fromarray((a * 255).astype("uint8")).resize((int(n * a.shape[1] / max(1, s // wide)), int(n * a.shape[0] / s)), Image.BICUBIC), float); o0, o1 = (im.shape[0] - n) // 2, (im.shape[1] - n) // 2; out += im[o0:o0 + n, o1:o1 + n] / 255 - .5
    return (out - out.mean()) / out.std()
img = lambda c, k: Image.fromarray((np.array(c, float) * k[..., None] if np.ndim(k) == 2 else k).clip(0, 255).astype("uint8")); fine = lambda n: r.normal(0, 1, (n, n))
stain = np.clip(cloud(1024, 5, 11, 23, seed=1) - 1.1, 0, 1)
save_dds(img((132, 130, 124), 1 + .05 * cloud(1024, 4, 9, 30, 80, seed=2) + .03 * fine(1024) - .28 * stain), A + "yardFloor.dds")
save_dds(img((156, 159, 154), 1 + .025 * cloud(1024, 3, 7, seed=3) + .012 * fine(1024) - .07 * np.clip(cloud(1024, 64, seed=4, wide=1), 0, 2) * .3), A + "yardLiner.dds")
save_dds(img((142, 146, 146), 1 + .06 * cloud(512, 40, 90, seed=5) + .06 * cloud(512, 4, 9, seed=6) + .02 * fine(512)), A + "yardGalvanised.dds")
k = np.clip(cloud(512, 5, 12, 40, 90, seed=7) * .4 + .5, 0, 1)[..., None]; save_dds(img(None, np.array((118, 74, 50)) * k + np.array((130, 122, 112)) * (1 - k) + 5 * fine(512)[..., None]), A + "yardRust.dds")
save_dds(img((255, 126, 40), 1 + .35 * cloud(128, 6, 14, seed=8)), A + "yardFire.dds")
w = Y(C + "yardWalls_3"); w = np.asarray(Image.fromarray(w.astype("uint8")).resize((1024, 1024), Image.LANCZOS), float); l = w.mean(2, keepdims=True) / w.mean()
save_dds(img(None, np.array((44, 70, 56)) * (.35 + .65 * l)), A + "yardPlanks.dds"); save_dds(img(None, np.array((122, 106, 88)) * (.2 + .8 * l)), A + "yardBoards.dds"); save_dds(img(None, np.array((56, 52, 47)) * (.4 + .6 * l)), A + "yardTar.dds")
# stone flags: rows of slabs of different lengths, 4 m across
n = 1024; c = np.zeros((n, n, 3)); h = np.ones((n, n)); y = 0; base = 1 + .05 * cloud(n, 8, 24, 70, seed=9) + .03 * fine(n)
for d in (118, 142, 128, 110, 150, 124, 134, 118):
    xs = [int(r.integers(0, 90))]
    while xs[-1] < n - 260 + xs[0]: xs.append(xs[-1] + int(r.integers(130, 250)))
    xs.append(xs[0] + n)
    for a, e in zip(xs, xs[1:]): col = np.array((128, 121, 110)) * r.uniform(.84, 1.12) + r.normal(0, 3, 3); i = np.arange(a, e) % n; c[y:y + d][:, i] = col; h[y:y + d][:, i[:5]] = 0; h[y:y + d][:, i[-4:]] = .3
    h[y:y + 5] = 0; y += d
from PIL import ImageFilter
hs = np.asarray(Image.fromarray((h * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(2.2)), float) / 255; save_dds(img(None, c * base[..., None] * (.55 + .45 * hs)[..., None]), A + "yardFlags.dds")
hh = hs * 6 + .5 * cloud(n, 40, 100, seed=10); nx, ny = (np.roll(hh, 1, 1) - np.roll(hh, -1, 1)) / 2, (np.roll(hh, -1, 0) - np.roll(hh, 1, 0)) / 2; v = np.stack([nx, ny, np.full_like(nx, 1.6)], 2); v /= np.linalg.norm(v, axis=2, keepdims=True); save_dds(Image.fromarray(((v * .5 + .5) * 255).astype("uint8")), A + "yardFlags_normal.dds")
