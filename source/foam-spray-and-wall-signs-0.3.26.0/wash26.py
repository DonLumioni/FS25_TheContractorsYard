"""Wash bays 0.3.26.0 (foam that sprays like the water, signs flat on the ends of the walls; the foam arch stands closer to the front, ENTRY and NO ENTRY signs on the longer bay). Arguments: the text model wash21.py writes, the text model of the bay with water, the text model of the longer bay with foam and water, the folder of the mod (for the new pictures).
Both: the gauge's needle turns by itself (0 bar when not turned), and four round signs, which the script shows, tell what can be done at the pump cabinet.
The longer bay is 20 m instead of 12 m, with two of the same arches: foam at the front (+z), water behind it."""
import os, re, subprocess, sys, tempfile; from PIL import Image, ImageDraw, ImageFont, ImageFilter
IN, OUT1, OUT2, MOD = sys.argv[1:5]; kit = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wash19.py"), encoding="utf-8").read(); kit = kit[:kit.index("# ---------- what goes")].replace("BAY, PUMP, OUT = sys.argv[1:4]", "BAY = PUMP = sys.argv[1]; OUT = sys.argv[2]"); exec(kit)
VIS = ' castsShadows="true" receiveShadows="true"'; FLAT = ' castsShadows="false" receiveShadows="false"'; HID = ' nonRenderable="true" castsShadows="false" receiveShadows="false"'; COL = ' static="true" collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff"' + HID; PICK = ' static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001"' + HID
def tidy(V, T): u = np.unique(T); to = np.zeros(len(V), int); to[u] = range(len(u)); return V[u], to[T]
def put(i, s):
    global text; text, n = re.subn(SET % i, lambda _: s, text, count=1, flags=re.S); assert n == 1, i
def take(m): q = NEW.pop(m); return np.concatenate(q[0]), np.concatenate(q[1])
def boxes(*b): NEW.pop("solid", None); [box("solid", *q) for q in b]; return take("solid")
# ---------- pictures ----------
B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"; GREEN, CREAM, GOLD, RED, BLUE = (22, 60, 46), (247, 236, 216), (222, 166, 94), (214, 62, 44), (64, 172, 226)
def dds(im, name, alpha=False):
    with tempfile.NamedTemporaryFile(suffix=".png") as w: im.convert("RGBA" if alpha else "RGB").save(w.name); subprocess.run(["convert", w.name, "-define", f"dds:compression={'dxt5' if alpha else 'dxt1'}", "-define", "dds:mipmaps=9", "-define", "dds:cluster-fit=true", f"DDS:{MOD}/images/yardWater/{name}.dds"], check=True)
S = 1024; C = 512; R_ = 410; pi2 = 2 * np.pi
def arrow(d, r, a0, a1, w, col, c=(C, 420)):      # a round arrow, angles in degrees clockwise from the top
    p = lambda a, q: (c[0] + q * np.sin(np.radians(a)), c[1] - q * np.cos(np.radians(a))); A = np.linspace(a0, a1, 50); d.polygon([p(a, r + w / 2) for a in A] + [p(a, r - w / 2) for a in A[::-1]], fill=col); s = np.sign(a1 - a0); d.polygon([p(a1, r + w * 1.35), p(a1 + s * 27, r), p(a1, r - w * 1.35)], fill=col)
def badge(kind, words, ring):
    im = Image.new("RGB", (S, S), GREEN); d = ImageDraw.Draw(im); d.ellipse((C - R_, 10, C + R_, 10 + 2 * R_), fill=GREEN); d.ellipse((C - R_ + 20, 30, C + R_ - 20, 2 * R_ - 10), outline=ring, width=34)
    if kind in ("open", "close"):
        d.rectangle((330, 220, 610, 610), outline=CREAM, width=30); d.rectangle((372, 262, 568, 568), fill=(12, 34, 26))
        if kind == "open": d.polygon([(330, 220), (210, 290), (210, 690), (330, 610)], fill=CREAM); d.ellipse((222, 470, 250, 498), fill=GREEN); d.polygon([(700, 360), (700, 400), (600, 400), (600, 440), (700, 440), (700, 480), (790, 420)], fill=GOLD)
        else: d.rectangle((330, 220, 610, 610), fill=CREAM); d.ellipse((540, 400, 580, 440), fill=GREEN); d.polygon([(720, 350), (720, 395), (820, 395), (820, 445), (720, 445), (720, 490), (640, 420)], fill=GOLD)
    else:
        c = (C, 420); q = lambda a, r: (c[0] + r * np.sin(a), c[1] - r * np.cos(a)); d.ellipse((c[0] - 185, c[1] - 185, c[0] + 185, c[1] + 185), outline=CREAM, width=42)
        for k in range(3): d.line([c, q(k * pi2 / 3, 165)], fill=CREAM, width=34)
        d.ellipse((c[0] - 100, c[1] - 100, c[0] + 100, c[1] + 100), fill=GREEN); col = BLUE if kind == "on" else CREAM; d.ellipse((c[0] - 52, c[1] - 22, c[0] + 52, c[1] + 82), fill=col); d.polygon([(c[0], c[1] - 88), (c[0] - 47, c[1] + 6), (c[0] + 47, c[1] + 6)], fill=col)
        if kind == "off": d.line([(c[0] - 72, c[1] + 76), (c[0] + 72, c[1] - 70)], fill=RED, width=24)
        arrow(d, 268, *((-58, 40) if kind == "on" else (58, -40)), 34, GOLD)
    d.rectangle((0, 840, S, S), fill=ring if kind in ("on", "off") else GOLD); d.text((C, 934), words, (20, 34, 28) if kind != "off" else CREAM, ImageFont.truetype(B, 132), anchor="mm"); return im
sheet = Image.new("RGB", (2 * S, 2 * S)); BADGES = dict(Open=("open", "OPEN", CREAM), Close=("close", "CLOSE", CREAM), On=("on", "TURN ON", BLUE), Off=("off", "TURN OFF", RED))
for k, a in enumerate(BADGES.values()): sheet.paste(badge(*a), (k % 2 * S, k // 2 * S))
dds(sheet.resize((1024, 1024), Image.LANCZOS), "pumpSigns")
def board(name, n, words, col):
    im = Image.new("RGB", (1024, 256), GREEN); d = ImageDraw.Draw(im); d.rectangle((10, 10, 1013, 245), outline=GOLD, width=8); d.ellipse((46, 44, 214, 212), fill=col); d.text((130, 126), n, (20, 34, 28), ImageFont.truetype(B, 132), anchor="mm"); d.text((610, 128), words, CREAM, ImageFont.truetype(B, 150), anchor="mm"); dds(im, name)
board("boardFoam", "1", "FOAM", CREAM); board("boardRinse", "2", "RINSE", BLUE)
def noise(h, w, cell, seed):
    g = np.random.default_rng(seed); o = np.zeros((h, w)); k = 1.
    for c in (cell, cell // 2, cell // 4, max(cell // 8, 2)):
        m = Image.fromarray((g.random((h // c + 3, w // c + 3)) * 255).astype(np.uint8)).resize((w + 2 * c, h + 2 * c), Image.BICUBIC); o += k * np.asarray(m, float)[c:c + h, c:c + w] / 255; k *= .55
    return (o - o.min()) / np.ptp(o)
def worn(im, seed, fixings, edge):
    """Years outside: faded paint, grime that ran down, chips with rust round them, rust from the bolts, green at the bottom. edge: how far each point is from the sheet's rim, in pixels."""
    a = np.asarray(im.convert("RGB"), float); h, w = a.shape[:2]; g = np.random.default_rng(seed); mix = lambda a, c, k: a * (1 - k[..., None]) + np.array(c, float) * k[..., None]; yy, xx = np.mgrid[:h, :w]
    big, mid, fine = noise(h, w, 256, seed), noise(h, w, 64, seed + 1), noise(h, w, 16, seed + 2)
    grey = a.mean(2, keepdims=True); a = a * .70 + grey * .16 + 255 * .10; a = mix(a, (205, 198, 184), .16 * big)                                        # sun
    col = np.asarray(Image.fromarray((g.random((6, w // 7)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255; a = mix(a, (92, 82, 66), np.clip((col - .55) * 1.2, 0, .30) * (.35 + .65 * mid))      # runs of dirt
    a = mix(a, (104, 94, 76), np.clip(.40 - edge / 90, 0, .40) * (.35 + .65 * mid)); a = mix(a, (80, 92, 52), np.clip((yy / h - .72) * 1.5, 0, .25) * np.clip(mid * 1.9 - .55, 0, 1))
    chip = mid * .55 + fine * .45 + np.clip(1 - edge / 46, 0, 1) * .20; rust = np.clip((chip - .755) * 16, 0, 1); bare = np.clip((chip - .82) * 22, 0, 1); a = mix(a, (124, 66, 34), rust * .88); a = mix(a, (78, 42, 26), bare * (.5 + .5 * fine))
    for x, y in fixings:                                                                                       # bolts that rust, and what ran down from them
        d_ = np.hypot(xx - x, yy - y); a = mix(a, (120, 62, 30), np.clip(1.25 - d_ / 34, 0, 1) * .85); L = 190 + 90 * g.random(); t = np.clip((yy - y) / L, 0, 1); a = mix(a, (132, 74, 40), np.where(yy > y, np.exp(-((xx - x - 5 * np.sin(yy / 41 + x)) / (9 + 9 * t)) ** 2) * (1 - t) * .42, 0)); a = mix(a, (96, 92, 86), (d_ < 15) * 1.); a = mix(a, (58, 50, 44), (np.abs(d_ - 15) < 2.5) * .9)
    o = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(o, "RGBA")
    for _ in range(11): x, y, t, l = g.random() * w, g.random() * h, g.normal(.3, .5), g.uniform(20, 150); d.line((x, y, x + l * np.cos(t), y + l * np.sin(t)), fill=(226, 222, 212, int(g.uniform(50, 130))), width=int(g.choice([1, 2, 3])))
    return o
def road(words, no):
    """A round road sign and the plate under it: a white bar on red, or a white arrow on blue."""
    im = Image.new("RGB", (1024, 1024), (205, 208, 206)); d = ImageDraw.Draw(im); col = (190, 24, 30) if no else (18, 84, 168); W_ = (244, 244, 240); d.ellipse((132, 2, 892, 762), fill=W_); d.ellipse((150, 20, 874, 744), fill=col)
    if no: d.rounded_rectangle((232, 322, 792, 442), 14, fill=W_)
    else: d.rectangle((462, 330, 562, 630), fill=W_); d.polygon([(512, 120), (732, 372), (292, 372)], fill=W_)
    d.rectangle((0, 784, 1024, 1024), fill=W_); d.rectangle((14, 798, 1009, 1009), outline=col, width=12); d.text((512, 906), words, col, ImageFont.truetype(B, 176 if no else 190), anchor="mm"); y_, x_ = np.mgrid[:1024, :1024]; rim = np.where(y_ < 773, 380 - np.hypot(x_ - 512, y_ - 382), np.minimum(np.minimum(x_, 1023 - x_), np.minimum(y_ - 784, 1023 - y_))).clip(0)
    return worn(im, 31 if no else 11, [(512, 62), (512, 700), (512, 812)] if not no else [(512, 74), (512, 690), (512, 812)], rim)
two = Image.new("RGB", (2048, 1024)); two.paste(road("ENTRY", False), (0, 0)); two.paste(road("NO ENTRY", True), (1024, 0)); dds(two.resize((1024, 512), Image.LANCZOS), "roadSigns")
im = Image.new("RGB", (1024, 256), (190, 24, 30)); d = ImageDraw.Draw(im); d.rectangle((10, 10, 1013, 245), outline=(244, 244, 240), width=8); d.ellipse((46, 44, 214, 212), fill=(244, 244, 240)); d.ellipse((58, 56, 202, 200), fill=(190, 24, 30)); d.rectangle((76, 114, 184, 142), fill=(244, 244, 240)); d.text((612, 128), "NO ENTRY", (244, 244, 240), ImageFont.truetype(B, 138), anchor="mm"); y_, x_ = np.mgrid[:256, :1024]; dds(worn(im, 52, [(26, 26), (998, 26), (26, 230), (998, 230)], np.minimum(np.minimum(x_, 1023 - x_), np.minimum(y_, 255 - y_))), "boardNoEntry")
im = Image.new("RGB", (512, 256), CREAM); d = ImageDraw.Draw(im); d.rectangle((0, 0, 512, 92), fill=GREEN); d.text((256, 47), "SLUICEWELL", CREAM, ImageFont.truetype(B, 62), anchor="mm"); d.text((256, 152), "WASH FOAM", GREEN, ImageFont.truetype(B, 62), anchor="mm"); d.text((256, 216), "concentrate   205 L", (60, 70, 64), ImageFont.truetype(B, 34), anchor="mm"); dds(im, "foamLabel")
rng = np.random.default_rng(7); n = 512; yy, xx = np.mgrid[:n, :n]; H = np.zeros((n, n))                        # foam: many round bubbles, lit a little from above
for _ in range(2600):
    cx, cy = rng.random(2) * n; r = rng.choice([5, 8, 12, 18, 26], p=[.4, .28, .18, .1, .04]); k = int(r) + 1; a = (np.arange(-k, k + 1) + int(cx)) % n; b = (np.arange(-k, k + 1) + int(cy)) % n; g = np.hypot(*np.meshgrid(np.arange(-k, k + 1), np.arange(-k, k + 1))) / r; h = np.sqrt(np.clip(1 - g ** 2, 0, None)) * r; w = H[np.ix_(b, a)]; H[np.ix_(b, a)] = np.where(g < 1, np.maximum(w * .8, h + w * .35), w)
gy, gx = np.roll(H, -1, 0) - np.roll(H, 1, 0), np.roll(H, -1, 1) - np.roll(H, 1, 1); L = np.clip(.90 - .018 * gy - .008 * gx, .66, 1); foam = np.stack([L * 250, L * 252, np.clip(L * 255 + 2, 0, 255)], 2).clip(0, 255).astype(np.uint8); dds(Image.fromarray(foam), "foam")
# the foam spray: left half a stream as seen from the side (v along it), soft at both ends and both sides; top right a soft round one, seen from the end
def spray(h, w, n, seed, end):
    g = np.random.default_rng(seed); y, x = np.mgrid[:h, :w]; A = np.zeros((h, w))
    for _ in range(n):
        cy = g.random() * h; cx = w / 2 + g.normal(0, .17) * w; ry = g.uniform(5, 26) * (2.2 if end else .8); rx = g.uniform(2.5, 8) * (1 if end else 2.2); y0, y1, x0, x1 = (int(max(0, q)) for q in (cy - 2 * ry, cy + 2 * ry, cx - 2 * rx, cx + 2 * rx))
        q = ((y[y0:y1, x0:x1] - cy) / ry) ** 2 + ((x[y0:y1, x0:x1] - cx) / rx) ** 2; A[y0:y1, x0:x1] += np.exp(-q * 1.4) * g.uniform(.10, .5)
    A = 1 - np.exp(-A); u = (x - w / 2 + .5) / (w / 2); v = (y - h / 2 + .5) / (h / 2)
    f = np.clip(1.08 - np.abs(u) ** 2.2, 0, 1) * np.clip((1 - np.abs(v)) / .32, 0, 1) if end else np.clip(1 - u ** 2 - v ** 2, 0, 1)
    return A * f
A = np.zeros((512, 512)); A[:, 4:252] = spray(512, 248, 620, 21, True) * .80; yy_, xx_ = np.mgrid[:248, :248]; A[4:252, 260:508] = spray(248, 248, 260, 22, False) * .42
dds(Image.fromarray(np.dstack([np.full((512, 512, 3), (246, 249, 252), np.uint8), (A * 255).clip(0, 255).astype(np.uint8)])), "foamSpray", True)
# ---------- materials ----------
text = text.replace("  </Files>", "".join(f'    <File fileId="{40 + k}" filename="../images/yardWater/{f}.dds" />\n' for k, f in enumerate(("pumpSigns", "boardFoam", "boardRinse", "foamLabel", "foam", "foamSpray", "roadSigns", "boardNoEntry"))) + "  </Files>")
tex = lambda n, i, f, more="", inner="": f'    <Material name="{n}" materialId="{i}" diffuseColor="1.00000 1.00000 1.00000 1.00000" specularColor="0.1 1 0"{more}>\n      <Texture fileId="{f}" />\n{inner}    </Material>\n'
text = text.replace("  </Materials>", tex("pumpSigns", 40, 40, ' emissiveColor="1 1 1 1"', '      <Emissivemap fileId="40" />\n') + tex("boardFoam", 41, 41) + tex("boardRinse", 42, 42) + tex("foamLabel", 43, 43) + tex("roadSigns", 47, 46) + tex("boardNoEntry", 48, 47) + tex("foam", 44, 44) + tex("foamSpray", 45, 45, ' emissiveColor="0.25 0.25 0.25 1" alphaBlending="true"') + '    <Material name="drumBlue" materialId="46" diffuseColor="0.02500 0.12000 0.36000 1.00000" specularColor="0.45 1 0" />\n  </Materials>')
MAT = dict(steelDark=6, zinc=20, steel=5, brass=14, rubber=15, greenDark=12, green=11, red=16, concrete=1, pumpSigns=40, boardFoam=41, boardRinse=42, foamLabel=43, foam=44, foamSpray=45, drumBlue=46, roadSigns=47, boardNoEntry=48, washConcrete=2, darkConcrete=4, grate=8); shapes, tail, sid, nid = "", "", 200, 500
at_ = lambda at: "" if at is None else f' translation="{" ".join(f"{v:.5f}" for v in at)}"'
def node(name, V, T, mat, extra=VIS, at=None, like=None):
    """A part; like: the number of a shape that is there already, drawn once more."""
    global shapes, sid, nid
    if like is None: shapes += write(name, sid, np.asarray(V, float), T) + "\n"; like = sid; sid += 1
    nid += 1; return f'<Shape nodeId="{nid}" name="{name}"{at_(at)} shapeId="{like}" materialIds="{mat}"{extra}/>\n'
def group(name, at, inner, more=""): global nid; nid += 1; return f'<TransformGroup nodeId="{nid}" name="{name}"{at_(at)}{more}>\n{inner}</TransformGroup>\n'
def finish(out): i = text.rindex("</TransformGroup>"); s = text[:i] + tail + text[i:]; open(out, "w", encoding="utf-8", newline="").write(s.replace("</Shapes>", shapes + "</Shapes>"))
# ---------- the needle ----------
PIV = np.array((6.285, .99, .4375)); name, V, T = read(text, 70); P_ = pieces(V, T); dot = [t for t in P_ if V[np.unique(T[t]), 0].max() < 6]; assert len(P_) == 2 and len(dot) == 1; put(70, write("body_red", 70, *tidy(V, T[dot[0]])))
W = lambda u, v, z: (u, v, z); L_, w0, w1 = .058, .0042, .0012; a = np.radians(225); ax, sd = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a))); pt = lambda l, s, z: (*(ax * l + sd * s), z)
for z0, z1 in ((.0035, .0052),):
    q = [pt(-.018, -w0, z1), pt(-.018, w0, z1), pt(L_, w1, z1), pt(L_, -w1, z1)][::-1]; face("red", q); lo = [(x, y, z0) for x, y, _ in q]; [face("red", [lo[i], lo[(i + 1) % 4], q[(i + 1) % 4], q[i]]) for i in range(4)]
tail += group("gaugeNeedle", PIV, node("gaugeNeedle_red", *take("red"), 16, FLAT)); disc("steelDark", (0, 0, .0052), (0, 0, 1), .003, .008, 20, .001); HUB = take("steelDark")
# ---------- the round signs: a disc and a plate with the words, a dark back ----------
def sign(k, r=.12):
    u0, v0 = k % 2 * .5, k // 2 * .5; uv = lambda x, y: (u0 + .5 * (512 + x / r * R_) / S, 1 - v0 - .5 * (10 + R_ - y / r * R_) / S); V, T = [], []
    def flat(pts, z):
        c = len(V); V.extend([(x, y, z, 0, 0, 1, *uv(x, y)) for x, y in pts]); T.extend([(c, c + i, c + i + 1) for i in range(1, len(pts) - 1)])
    def rounded(x0, x1, y0, y1, c): return [(cx + c * np.cos(t), cy + c * np.sin(t)) for cx, cy, a in ((x1 - c, y0 + c, -90), (x1 - c, y1 - c, 0), (x0 + c, y1 - c, 90), (x0 + c, y0 + c, 180)) for t in np.radians(np.linspace(a, a + 90, 7))]
    y = lambda p: (10 + R_ - p) / R_ * r; flat([(r * np.cos(t), r * np.sin(t)) for t in np.linspace(0, pi2, 49)[:-1]], 0); flat(rounded(-.136, .136, y(1020), y(848), .016), .006)
    for q, z in (([(r * 1.03 * np.cos(t), r * 1.03 * np.sin(t)) for t in np.linspace(0, pi2, 49)[:-1]], -.003), (rounded(-.141, .141, y(1020) - .004, y(848) + .004, .018), .003)): face("rubber", [(x, y_, z) for x, y_ in q]); face("rubber", [(x, y_, z - .001) for x, y_ in q[::-1]])
    return (np.array(V), np.array(T)), take("rubber")
P = np.array((PX, PY, PZ))
for k, (w, at) in enumerate(dict(Open=P + (.10, .84, .68), Close=P + (-.62, 1.0, 1.10), On=P + (.0, 1.10, .58), Off=P + (.0, 1.10, .58)).items()):
    f, b = sign(k); tail += group("sign" + w, at, node(f"sign{w}_face", *f, 40, FLAT) + node(f"sign{w}_back", *b, 15, FLAT), ' visibility="false"')
tail += node("gaugeHub", *HUB, 6, FLAT, PIV)
base, mark = (text, shapes, tail, sid, nid), None; finish(OUT1)
# ====================================================================== the longer bay ======================================================================
E = 10.; G = 3.9; GF = 6.7; names = ("steelDark", "zinc", "steel", "brass", "rubber"); ids = dict(steelDark=4, zinc=5, steel=7, brass=8, rubber=9); arch = {}; told = {}
for key, i in ids.items():
    name, V, T = read(text, i); stay, mine, gone = [], [], 0
    for t in pieces(V, T):
        u = np.unique(T[t]); p = V[u, :3]; a, b = p.min(0), p.max(0); mid = (a + b) / 2
        if b[2] - a[2] > 6 or (abs(mid[0]) < .3 and b[1] < .1): gone += 1; continue                         # edges of the drain and its bolts: made new below
        if key == "rubber" and (b[1] - a[1] > 1.3 and abs(mid[0]) > 3.4 and a[1] < 0): gone += 1; continue    # joints between the walls' lengths
        if key == "steel" and a[0] > 3.0 and b[0] > 3.9 and a[0] < 3.2: gone += 1; continue                    # the old pipe over the wall
        (mine if b[0] < 3.7 else stay).append(t)
    arch[key] = tidy(V, T[np.concatenate(mine)]); told[key] = (len(mine), len(stay), gone)
    NEW[key] = [[V], [T[np.concatenate(stay)]], len(V)] if stay else [[], [], 0]
print("arch, stays, made new:", told)
# floor, drain and walls
name, V, T = read(text, 1); mid = [t for t in pieces(V, T) if abs(V[np.unique(T[t]), 2].mean()) < 1]; assert len(mid) == 2; v, f = tidy(V, T[np.concatenate(mid)])
for k in range(-2, 3): add("washConcrete", v + np.array((0, 0, 4 * k, 0, 0, 0, .13 * k, .37 * k)), f)
name, V, T = read(text, 2); V = V.copy(); V[:, 2] *= E / 6; add("darkConcrete", V, T)
name, V, T = read(text, 3); Q = [(V[np.unique(T[t]), :3].mean(0)[2], t) for t in pieces(V, T)]; bars = [t for z, t in Q if abs(z / 2 - round(z / 2)) < .004 and np.ptp(V[np.unique(T[t]), 2]) > .035 and V[np.unique(T[t]), 1].min() > .03]; slat = min((q for q in Q if q[1] is not None and not any(q[1] is b for b in bars)), key=lambda q: abs(q[0] - 1)); v, f = tidy(V, T[slat[1]]); v[:, 2] -= slat[0]
for z in np.linspace(-E + .05, E - .05, 201): add("grate", v + np.array((0, 0, z, 0, 0, 0, 0, 0)), f)
v, f = tidy(V, T[bars[0]]); v[:, 2] -= v[:, 2].mean(); print("grate bars", len(bars))
for z in range(-8, 9, 2):
    add("grate", v + np.array((0, 0, z, 0, 0, 0, 0, 0)), f); [bolt((x, .059, z), (0, 1, 0)) for x in (-.21, .21)]
for s in (-1, 1): box("steelDark", *sorted((s * .24, s * .28)), .01, .06, -E, E)
x0, x1, top = WALL; Z = E - .015; c = .025; Zs = np.linspace(-Z, Z, 9); R = np.random.default_rng(4)
for s in (1, -1):
    for a, b in zip(Zs, Zs[1:]): prism("concrete", [(x0, -.5), (x1, -.5), (x1, top - c), (x1 - c, top), (x0 + c, top), (x0, top - c)], a + (.006 if a > -Z else 0), b - (.006 if b < Z else 0), tuple(R.random(2)), s)
    for a in Zs[1:-1]: prism("rubber", [(x0 + .012, -.45), (x1 - .012, -.45), (x1 - .012, top - .014), (x0 + .012, top - .014)], a - .0065, a + .0065, mirror=s)
    prism("rubber", [(3.47, .0305), (x0 + .001, .0305), (x0 + .001, .052)], -Z, Z, mirror=s)
a, b, y0, y1, z0, z1 = PLINTH; prism("concrete", [(a, y0), (b, y0), (b, y1 - .02), (b - .02, y1), (a + .02, y1), (a, y1 - .02)], z0, z1)
# a pipe along the outside of the wall from the cabinet to each arch, up and over into its middle riser
r = .045; H = 1.1; side = 3.67 + DX; xr = side - .125; yh = .70
pipe("steel", [(side, yh, 0), (xr, yh, 0)], r, 0); spin("steelDark", (xr, yh, -.085), (0, 0, 1), [(0, r), (0, r + .012), (.17, r + .012), (.17, r)], 28); spin("steelDark", (xr + .02, yh, 0), (1, 0, 0), [(0, r + .012), (.065, r + .012), (.065, r)], 28)
for s in (-1, 1):
    z = GF if s > 0 else -G; pipe("steel", [(xr, yh, s * .05), (xr, yh, s * 2.0)], r, 0); joint((xr, yh, s * 2.0), (0, 0, 1), r, .078); pipe("steel", [(xr, yh, s * 2.0), (xr, yh, z), (xr, .88, z)], r, .09); joint((xr, .90, z), (0, 1, 0), r, .078); pipe("steel", [(xr, .88, z), (xr, H, z), (3.105, H, z)], r, .09)
    for q in ((.62, 1.45, 2.75, 3.65, 4.55, 5.85) if s > 0 else (.62, 1.45, 2.75, 3.45)): y = yh; box("steelDark", x1 - .002, x1 + .012, y - .09, y + .09, s * q - .03, s * q + .03); box("steelDark", x1 + .01, xr - r + .004, y - .02, y + .02, s * q - .02, s * q + .02); spin("steelDark", (xr, y, s * q - .02), (0, 0, 1), [(0, r - .001), (0, r + .007), (.04, r + .007), (.04, r - .001)], 24); [bolt((x1 + .0115, y + u, s * q), (1, 0, 0), turn=.3) for u in (-.068, .068)]
# the drum of foam, on a small plinth of its own, with a pump that doses it into the pipe to the front arch
dx, dz, dy = 4.26, 5.2, .18; prism("concrete", [(3.74, -.6), (4.66, -.6), (4.66, dy - .02), (4.64, dy), (3.76, dy), (3.74, dy - .02)], dz - .5, dz + .5, (.3, .7))
spin("drumBlue", (dx, dy, dz), (0, 1, 0), [(0, 0), (0, .28), (.02, .29), (.27, .29), (.28, .298), (.30, .298), (.31, .29), (.57, .29), (.58, .298), (.60, .298), (.61, .29), (.86, .29), (.875, .297), (.89, .29), (.87, .275), (.865, .27), (.865, 0)], 44)
for q in (-.15, .15): disc("steelDark", (dx + q, dy + .864, dz), (0, 1, 0), .022, .035)
v = []; A_ = np.linspace(-.8, .8, 17)                                                                       # the label, round the drum, facing the front
for a in A_:
    for y, w in ((.33, 0), (.55, 1)): v.append((dx + .2915 * np.sin(a), dy + y, dz + .2915 * np.cos(a), np.sin(a), 0, np.cos(a), (a + .8) / 1.6, w))
add("foamLabel", v, [t for i in range(16) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))])
px = (dx - .15, dy + .87, dz); box("green", px[0] - .06, px[0] + .06, px[1] + .05, px[1] + .17, dz - .06, dz + .06); spin("steelDark", (px[0], px[1] + .01, dz), (0, 1, 0), [(0, .03), (.045, .03)], 16); spin("greenDark", (px[0], px[1] + .17, dz), (0, 1, 0), [(0, .05), (.09, .05), (.10, .04), (.10, 0)], 20); ty = px[1] + .11
pipe("rubber", [(px[0] - .055, ty, dz), (xr, ty, dz), (xr, yh + .07, dz)], .013, .06, 12); spin("brass", (xr, yh, dz - .05), (0, 0, 1), [(0, r), (0, r + .012), (.10, r + .012), (.10, r)], 24); spin("brass", (xr, yh + .045, dz), (0, 1, 0), [(0, .022), (.04, .022), (.04, .013)], 16)
# the four wall ends are a little thicker, with a small sign flat on each: where to drive in, and where not
EX0, EX1, EY, EZ = x0 - .025, 3.93, top + .04, E + .02
for s in (-1, 1):
    for way in (1, -1):
        prism("concrete", [(EX0, -.5), (EX1, -.5), (EX1, EY - c), (EX1 - c, EY), (EX0 + c, EY), (EX0, EY - c)], *sorted((way * (E - .38), way * EZ)), (.37 * s + .4, .21 * way + .3), s)
        x = s * (EX0 + EX1) / 2; r_, yc, k = .15, .60, 0 if way > 0 else .5; zf = way * (EZ + .006); u_ = lambda q: k + .5 * (.5 + way * (q - x) / r_ * 380 / 1024); v_ = lambda y: 1 - (382 - (y - yc) / r_ * 380) / 1024
        for pts in ([(x + way * r_ * np.cos(a), yc + r_ * np.sin(a)) for a in np.linspace(0, pi2, 41)[:-1]], [(x - way * r_ * 1.333, yc - r_ * 1.686), (x + way * r_ * 1.333, yc - r_ * 1.686), (x + way * r_ * 1.333, yc - r_ * 1.061), (x - way * r_ * 1.333, yc - r_ * 1.061)]):
            add("roadSigns", [(a, b, zf, 0, 0, way, u_(a), v_(b)) for a, b in pts], [(0, i, i + 1) for i in range(1, len(pts) - 1)])
            lo, hi = np.array(pts), np.roll(np.array(pts), -1, 0); [face("zinc", [(*a, zf), (*a, way * EZ - way * .002), (*b, way * EZ - way * .002), (*b, zf)]) for a, b in zip(lo, hi)]
# ---------- write the parts that stay where they are ----------
for key, i in dict(ids, washConcrete=1, darkConcrete=2, grate=3, concrete=6).items(): q = NEW.pop(key); put(i, write("body_" + key, i, *tidy(np.concatenate(q[0]), np.concatenate(q[1]))))
for key in ("green", "greenDark"):
    i = dict(green=11, greenDark=10)[key]; name, V, T = read(text, i); v, f = take(key); put(i, write(name, i, np.r_[V, v], np.r_[T, f + len(V)]))
extra = node("body_drumBlue", *take("drumBlue"), 46) + node("body_foamLabel", *take("foamLabel"), 43) + node("body_roadSigns", *take("roadSigns"), 47); assert not NEW, list(NEW)
def into(grp, s):
    global text; i = text.index("<Scene"); a = re.search(rf'<TransformGroup [^>]*name="{grp}"[^>]*>', text[i:]); e = text.index("</TransformGroup>", i + a.end()); text = text[:e] + s + text[e:]
into("body", extra)
# ---------- the two arches: one model, shown twice ----------
first = {k: sid + n for n, k in enumerate(arch)}; inner = "".join(node("arch_" + k, *arch[k], MAT[k]) for k in arch); again = "".join(node("arch_" + k, None, None, MAT[k], like=first[k]) for k in arch)
def signboard(key):
    w, h = (1.0, .25) if key == "boardNoEntry" else (1.5, .375); y = 5.72; z = 1.735; box("steelDark", -w / 2 - .01, w / 2 + .01, y - h / 2 - .01, y + h / 2 + .01, z, z + .02); [box("steelDark", x - .02, x + .02, y - .15, y + .15, z - .05, z) for x in (-w * .4, w * .4)]; b = take("steelDark"); q = [(-w / 2, y - h / 2, z + .021, 0, 0, 1, 0, 0), (w / 2, y - h / 2, z + .021, 0, 0, 1, 1, 0), (w / 2, y + h / 2, z + .021, 0, 0, 1, 1, 1), (-w / 2, y + h / 2, z + .021, 0, 0, 1, 0, 1)]
    return node(key + "_plate", *b, 6) + node(key, q, [(0, 1, 2), (0, 2, 3)], MAT[key])
tail += group("archFoam", (0, 0, GF), inner + signboard("boardFoam")); tail += group("archWater", (0, 0, -G), again + signboard("boardRinse") + group("boardBack", None, signboard("boardNoEntry"), ' rotation="0 180 0"'))
# ---------- what is solid ----------
more = ""
for n, i in enumerate(range(34, 40)): s = -1 if n < 3 else 1; a = -E + 20 / 3 * (n % 3); x = sorted((s * .27, s * 3.5)); put(i, write("slab", i, *boxes((*x, -.2, .03, a, a + 20 / 3))))
put(40, write("sideWall", 40, *boxes((-x1, -x0, -.5, top, -Z, Z)))); put(41, write("sideWall", 41, *boxes((x0, x1, -.5, top, -Z, Z))))
for i in range(42, 51):
    name, V, T = read(text, i); back = V.copy(); V[:, 2] += GF; back[:, 2] -= G; put(i, write(name, i, V, T)); more += node(name, back, T, 6, COL); more += node("pickCollision", None, None, 6, PICK, like=sid - 1)
for b in ((3.74, 4.66, -.6, .18, dz - .5, dz + .5), (dx - .28, dx + .28, .18, 1.22, dz - .28, dz + .28), (x1, xr + .06, .62, .80, -G - .05, GF + .05), *[(*sorted((s * EX0, s * EX1)), -.5, EY, *sorted((w * (E - .38), w * EZ))) for s in (-1, 1) for w in (1, -1)]): more += node("foamDrum", *boxes(b), 6, COL); more += node("pickCollision", None, None, 6, PICK, like=sid - 1)
into("collision", more)
# ---------- foam the script uses: a stream for the air, lumps for the vehicle, a blanket for the floor ----------
def lump(seed, n, spread, size, flat=.45, long=1.):
    """A heap of round bubbles on a surface, its back at z = 0."""
    g = np.random.default_rng(seed); V, T = [], []; U = np.linspace(0, pi2, 10)[:-1]
    for _ in range(n):
        a, d = g.random() * pi2, g.random() ** .7; cx, cy = np.cos(a) * d * spread, np.sin(a) * d * spread * long; r = size * g.uniform(.55, 1.1) * (1.15 - .5 * d); o = len(V); ou, ov = g.random(2)
        for e in (0, 30, 60):
            e = np.radians(e); V += [(cx + r * np.cos(e) * np.cos(t), cy + r * np.cos(e) * np.sin(t), r * np.sin(e) * flat * 1.6 - .004, *(lambda m: m / np.linalg.norm(m))(np.array((np.cos(e) * np.cos(t), np.cos(e) * np.sin(t), np.sin(e) * 1.3 + .05))), ou + (cx + r * np.cos(t) * np.cos(e)) * 3, ov + (cy + r * np.sin(t) * np.cos(e)) * 3) for t in U]
        V.append((cx, cy, r * flat * 1.6 - .004, 0, 0, 1, ou + cx * 3, ov + cy * 3))
        for q in range(2): T += [t for k in range(9) for t in ((o + q * 9 + k, o + q * 9 + (k + 1) % 9, o + q * 9 + 9 + (k + 1) % 9), (o + q * 9 + k, o + q * 9 + 9 + (k + 1) % 9, o + q * 9 + 9 + k))]
        T += [(o + 18 + k, o + 18 + (k + 1) % 9, o + 27) for k in range(9)]
    return np.array(V), np.array(T)
# one length of the spray, 1 m wide and 1 m long along z, that the script stretches and moves down the jet, always flat to the eye (y points to the camera)
prof = lambda z: .62 + .38 * z; sv, st = [], []
for w_ in (1, -1):
    for k in range(7): z = k / 6; sv += [(x * prof(z), 0, z, *((lambda m: m / np.linalg.norm(m))(np.array((x * .9, 1., -.9)))), .25 + x * .484, .008 + z * .984) for x in (-.5, 0, .5)]
    o = 21 * (w_ < 0); st += [t[::w_] for k in range(6) for c in (0, 1) for t in ((o + 3 * k + c, o + 3 * k + c + 3, o + 3 * k + c + 4), (o + 3 * k + c, o + 3 * k + c + 4, o + 3 * k + c + 1))]
for z in (.3, .62):
    for w_ in (1, -1): o = len(sv); q = .46 * prof(z); sv += [(a * q, b * q, z, 0, .8, .6 * w_, .75 + a * .24, .25 + b * .24) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; st += [t[::w_] for t in ((o, o + 1, o + 2), (o, o + 2, o + 3))]
ph = (1 + 5 ** .5) / 2; ICO = np.array([(a * s, b * ph * t, 0)[-r:] + (a * s, b * ph * t, 0)[:-r] if r else (a * s, b * ph * t, 0) for r in range(3) for a, b in ((1, 1),) for s in (1, -1) for t in (1, -1)], float); ICO /= np.linalg.norm(ICO[0]); d_ = np.linalg.norm(ICO[:, None] - ICO[None], axis=2); lo_ = d_[d_ > .1].min() * 1.01
IT = [(a, b, c) if np.cross(ICO[b] - ICO[a], ICO[c] - ICO[a]) @ ICO[a] > 0 else (a, c, b) for a in range(12) for b in range(a + 1, 12) for c in range(b + 1, 12) if max(d_[a, b], d_[a, c], d_[b, c]) < lo_]; assert len(IT) == 20
g = np.random.default_rng(9); fv, ft = [], []
for _ in range(44):                                                                                        # the flecks of foam in it: small, round, drawn out a little the way they fly
    z = g.uniform(.05, .95); a, d = g.random() * pi2, .44 * g.random() ** .6 * prof(z); r = g.uniform(.008, .024); o = len(fv); ou, ov = g.random(2)
    fv += [(d * np.cos(a) + p[0] * r, d * np.sin(a) + p[1] * r, z + p[2] * r * .5, *p, ou + p[0] * .03, ov + p[1] * .03) for p in ICO]; ft += [tuple(o + i for i in t) for t in IT]
lumps = "".join(node(f"foamLump{k + 1}", *lump(20 + k, *a), 44, ' castsShadows="false" receiveShadows="true"') for k, a in enumerate(((9, .11, .062), (12, .15, .07), (7, .08, .055), (10, .07, .05, .45, 2.4))))
tail += group("foamParts", (0, 0, 0), group("foamSpray", None, node("foamStream", sv, st, 45, FLAT) + node("foamFlecks", fv, ft, 44, FLAT)) + group("foamLumps", (0, 0, 0), lumps), ' visibility="false"')
g = np.random.default_rng(3); V, T, o = [], [], 0
for k in range(260):
    v, f = lump(100 + k, 4, .2, .13, .22); x, z = g.normal(0, 1.35), g.normal(0, 1.15); x = float(np.clip(x, -3.2, 3.2)); z = float(np.clip(z, -2.3, 2.3)); v = v[:, [0, 2, 1, 3, 5, 4, 6, 7]]; v[:, 2] *= -1; v[:, 5] *= -1; v[:, 0] += x; v[:, 2] += z; V.append(v); T.append(f + o); o += len(v)
tail += node("foamFloor", np.concatenate(V), np.concatenate(T), 44, ' visibility="false" castsShadows="false" receiveShadows="true"', (0, .03, GF)); nid += 2
tail += f'<TransformGroup nodeId="{nid - 1}" name="foamOrigin" translation="0 0 {GF}"/>\n<TransformGroup nodeId="{nid}" name="foamSound" translation="0 2.5 {GF}"/>\n'
# ---------- places ----------
def move(n, v):
    global text; text, k = re.subn(rf'(name="{n}"(?: translation="[^"]*")?)', lambda m: f'name="{n}" translation="{v}"', text, count=1); assert k == 1, n
X0, X1, Z1 = -4.35, 6.9, E + .1
for n_, v in dict(testStart=f"{X0} 0 {-Z1}", testEnd=f"{X1 - X0:g} 6.15 {2 * Z1}", levelStart=f"{X0} 0 {-Z1}", levelWidth=f"{X1} 0 {-Z1}", levelHeight=f"{X0} 0 {Z1}", updateStart=f"{X0} 0 {-Z1}", updateEnd=f"{X1} 0 {Z1}", clearStart=f"{X0} 0 {-Z1}", clearWidth=f"{X1} 0 {-Z1}", clearHeight=f"{X0} 0 {Z1}", origin=f"0 0.07 {-G}", spray=f"0 0 {-G}", spraySound=f"0 2.5 {-G}").items(): move(n_, v)
text = text.replace('<TransformGroup name="agriculturalWashBay"', '<TransformGroup name="foamWashBay"').replace('i3D name="agriculturalWashBay"', 'i3D name="foamWashBay"'); finish(OUT2)
