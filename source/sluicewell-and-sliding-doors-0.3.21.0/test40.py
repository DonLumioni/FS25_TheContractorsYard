"""Checks a building of Yard 0.4.0.0 outside the game. Arguments: which, Yard folder (converted), Furniture folder.
Settings name the right parts; pictures and pieces exist; nothing stands in a wall or in something else; doors swing free; a player reaches every prompt, piece and room, and cannot get in with the doors shut; own prompt comes first at each door; machines fit through the big doors."""
import sys, re, math, os, pickle, numpy as np, xml.dom.minidom as md; from collections import deque
KEY, YARD, FURN = sys.argv[1:4]; bad = []; TXT = f"/tmp/fh/{KEY}_text.i3d"
kids = lambda n: [c for c in n.childNodes if c.nodeType == 1]; root = lambda q: kids(q.getElementsByTagName("Scene")[0])[0]; vec = lambda s: np.array([float(v) for v in (s or "0 0 0").split()])
tree = lambda n: (n.tagName, n.getAttribute("name"), tuple(vec(n.getAttribute("translation")).round(3)), [tree(k) for k in kids(n)])
text = open(f"{YARD}/xml/{KEY}.xml").read(); x = md.parseString(text); c = md.parse(f"{YARD}/i3d/{KEY}.i3d"); d = md.parse(TXT)
if tree(root(c)) != tree(root(d)): bad.append("converted parts differ")
if not os.path.exists(f"{YARD}/i3d/{KEY}.i3d.shapes") or os.path.getsize(f"{YARD}/i3d/{KEY}.i3d.shapes") < 3e5: bad.append("no shapes file")
bad += [("no file", f) for f in re.findall(r'filename="\.\./([^"]+)"', open(f"{YARD}/i3d/{KEY}.i3d", encoding="latin-1").read()) if not os.path.exists(f"{YARD}/{f}")]
ids = {}
for e in x.getElementsByTagName("i3dMapping"):
    n = root(c)
    for q in filter(None, e.getAttribute("node")[2:].split("|")): n = kids(n)[int(q)]
    i = e.getAttribute("id"); ids[i] = n
    if i != "itemRoot" and n.getAttribute("name") != i: bad.append(("wrong part", i, n.getAttribute("name")))
used = set(re.findall(r'(?:[nN]ode|root|collision|coming|moving|space|spaceCollision|icon)="(\w+)"', text)); bad += [("missing", q) for q in used - set(ids)] + [("unused", q) for q in set(ids) - used if q not in ("itemRoot", "levelStart", "levelWidth", "levelHeight")]
SH = {}
for s in d.getElementsByTagName("IndexedTriangleSet"): SH[s.getAttribute("name")] = (np.array([[float(q) for q in v.getAttribute("p").split()] for v in s.getElementsByTagName("v")]), np.array([[int(q) for q in t.getAttribute("vi").split()] for t in s.getElementsByTagName("t")]), np.array([[float(q) for q in v.getAttribute("n").split()] for v in s.getElementsByTagName("v")]))
for n, (V, T, N) in SH.items():
    if (np.einsum("ij,ij->i", np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), N[T[:, 0]]) < -1e-9).any(): bad.append(("inside out", n))
    if len(np.unique(T)) != len(V): bad.append(("loose points", n))
for p in re.findall(r'pictures="([^"]+)"', text): bad += [("no picture", q) for q in p.split() if not os.path.exists(f"{YARD}/images/colour/{q}.dds")]
S = pickle.load(open("/tmp/so/furn.pkl", "rb")); F = []; desc = open(f"{FURN}/modDesc.xml").read()
for e in x.getElementsByTagName("item"):
    k = os.path.basename(e.getAttribute("filename"))[:-4]; p = vec(e.getAttribute("translation")); t = math.radians(float(e.getAttribute("turn"))); q = np.concatenate([np.array(o["p"]).reshape(-1, 3) for o in S[k]]); q = np.stack([q[:, 0] * math.cos(t) + q[:, 2] * math.sin(t), q[:, 1], -q[:, 0] * math.sin(t) + q[:, 2] * math.cos(t)], 1) + p; F.append((k, q.min(0), q.max(0), p, t))
    if not os.path.exists(f"{FURN}/xml/{k}.xml") or f"xml/{k}.xml" not in desc: bad.append(("not in the Furniture mod", k))
V = SH["collision"][0]; cutat = next((i for i in range(0, len(V), 24) if len(V[i:i + 24]) < 24 or len(np.unique(V[i:i + 24].round(4), axis=0)) != 8 or any(len(np.unique(V[i:i + 24][:, a].round(4))) != 2 for a in range(3))), len(V)); B = V[:cutat].reshape(-1, 24, 3); lo, hi = B.min(1), B.max(1)
lo0, hi0 = lo, hi
for n in SH:                                       # the equipment from ADS, all of it installed
    if re.fullmatch(r"up\w+Collision", n) and n.endswith("SpaceCollision") == bool(os.environ.get("SPACE")): B = SH[n][0].reshape(-1, 24, 3); lo, hi = np.concatenate([lo, B.min(1)]), np.concatenate([hi, B.max(1)])
U = {n: [(l, h) for l, h in zip(SH[n][0].reshape(-1, 24, 3).min(1), SH[n][0].reshape(-1, 24, 3).max(1))] for n in SH if re.fullmatch(r"up\w+Collision", n) and n.endswith("SpaceCollision") == bool(os.environ.get("SPACE"))}
for n, Q in U.items():
    for m, R in U.items():
        if n < m and any((np.minimum(b, f) - np.maximum(a, e) > .02).all() for a, b in Q for e, f in R): bad.append(("equipment overlaps", n, m))
    for a, b in Q:
        for e, f in zip(lo0, hi0):
            if (np.minimum(b, f) - np.maximum(a, e) > .04).all() and f[1] > .1: bad.append(("equipment in something solid", n, a.round(2).tolist(), b.round(2).tolist(), e.round(2).tolist(), f.round(2).tolist()))
over = lambda a, b, e, f, g: bool((np.minimum(b, f) - np.maximum(a, e) > g).all())
for i, (n, a, b, *_) in enumerate(F):
    for l, h in zip(lo, hi):
        if over(a, b, l, h, .02): bad.append(("in something solid", n, np.round((a + b) / 2, 2).tolist(), np.round(l, 2).tolist(), np.round(h, 2).tolist()))
    for m, a2, b2, *_ in F[i + 1:]:
        if over(a, b, a2, b2, .02) and not ("Chair" in n + m and re.search("Desk|Table", n + m)): bad.append(("pieces overlap", n, m))
TURN = {n: float(a) for n, a in re.findall(r'<part node="(\w+)"><keyFrame [^>]*/><keyFrame [^>]*rotation="0 (-?\d+) 0"/></part>', text)}; LIFT = {n: vec(v) for n, v in re.findall(r'<part node="(\w+)"><keyFrame [^>]*/><keyFrame [^>]*translation="([^"]+)"/></part>', text)}; SHUT, OPEN = {}, []
for n in [*TURN, *LIFT]:
    o = vec(ids[n].getAttribute("translation")); q = SH[n + "Collision"][0]; l, h = q.min(0), q.max(0); SHUT[n] = (o + l, o + h)
    if n in LIFT: OPEN.append((LIFT[n] + l, LIFT[n] + h)); continue
    g = np.array([(u, y, w) for u in np.linspace(l[0], h[0], 16) for y in (l[1] + .02, 1., h[1]) for w in np.linspace(l[2], h[2], 16)]); far = np.hypot(g[:, 0], g[:, 2]) > .25
    for f in np.linspace(.08, 1, 14):
        r = math.radians(TURN[n] * f); p = np.stack([g[:, 0] * math.cos(r) + g[:, 2] * math.sin(r), g[:, 1], -g[:, 0] * math.sin(r) + g[:, 2] * math.cos(r)], 1) + o
        for who, a_, b_ in [(k, a, b) for k, a, b, *_ in F] + [("solid", l_, h_) for l_, h_ in zip(lo, hi)]:
            if (far & ((p > a_ + .015) & (p < b_ - .015)).all(1)).any(): bad.append(("door hits", n, who, round(float(f), 2), np.round(a_, 2).tolist(), np.round(b_, 2).tolist()))
    OPEN += [(q - .03, q + .03) for q in p]
place = lambda n: vec(ids[n].getAttribute("translation")); ZONE = {n: (SH[n][0].min(0) + place(n), SH[n][0].max(0) + place(n), place(n)) for n in re.findall(r'riggerNode="(\w+)"', text) if not n.endswith("Area")}
for e in x.getElementsByTagName("item"):          # the furniture's own prompts
    k = os.path.basename(e.getAttribute("filename"))[:-4]
    if k.startswith("adsShelf") or k == "keyCabinet": p, t = vec(e.getAttribute("translation")), math.radians(float(e.getAttribute("turn"))); ZONE[f"{k} {p[0]:g}"] = (p - 1.3, p + 1.3, p + .5 * np.array((math.sin(t), 0, math.cos(t))))
for u in {re.sub("(Left|Right|Bar)$", "", n) for n in SHUT}:
    q = np.array([v for n, v in SHUT.items() if re.sub("(Left|Right|Bar)$", "", n) == u]); l, h = q.min((0, 1)), q.max((0, 1)); ax = 2 if h[0] - l[0] > h[2] - l[2] else 0; m = (l + h) / 2; w = h[2 - ax] - l[2 - ax]
    if not u.startswith("door"): print(u, "opening", round(float(w), 2), "wide")
    for d_ in (-1.0, -.7, -.4, .4, .7, 1.0):
        p = m.copy(); p[1] = 1; p[ax] += d_; near = [(round(float(np.hypot(*(p - o)[[0, 2]])), 2), k) for k, (a, b, o) in ZONE.items() if ((p > a) & (p < b))[[0, 2]].all()]
        if near and min(near)[1].startswith("door") and abs(d_) > .8: continue      # past half way to the next door
        if not near or min(near)[1] != u + "Trigger": bad.append(("another prompt first at", u, d_, min(near, default=None)))
G = .1; X0, Z0 = lo[:, 0].min() - 3, lo[:, 2].min() - 3; NX, NZ = int((hi[:, 0].max() + 3 - X0) / G), int((hi[:, 2].max() + 4 - Z0) / G); xs, zs = X0 + G * np.arange(NX), Z0 + G * np.arange(NZ)
def walk(extra):
    W = np.zeros((NX, NZ), bool); R = .22
    for a, b in [*zip(lo, hi), *extra]:
        if b[1] > .42 and a[1] < 1.8: W[np.ix_((xs > a[0] - R) & (xs < b[0] + R), (zs > a[2] - R) & (zs < b[2] + R))] = True
    seen = np.zeros_like(W); q = deque([(1, NZ - 2)]); seen[1, NZ - 2] = True
    while q:
        i, k = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = i + a, k + b
            if 0 <= u < NX and 0 <= v < NZ and not W[u, v] and not seen[u, v]: seen[u, v] = True; q.append((u, v))
    return seen
L_, H_ = SH["tipCollision"][0].min(0), SH["tipCollision"][0].max(0); IN = np.outer((xs > L_[0] + .6) & (xs < H_[0] - .6), (zs > L_[2] + .6) & (zs < H_[2] - .6))
ROOMSIN = {"comboModern": [(-18.6, 18.6, -7.1, 7.1)], "comboStone": [(-18.1, 18.1, -5.0, 5.0)], "warehouseStone": [(-9.6, 9.6, -4.6, 4.6), (10.3, 15.7, -4.7, 3.7)]}.get(KEY)      # more than one building: only the insides count
if ROOMSIN: IN = np.any([np.outer((xs > a) & (xs < c), (zs > e) & (zs < f)) for a, c, e, f in ROOMSIN], 0)
s = walk(SHUT.values()) & IN
if s.any(): i, k = np.argwhere(s)[0]; bad.append(("way in with the doors shut", int(s.sum()), round(xs[i], 1), round(zs[k], 1)))
o = walk(OPEN + [(a, b) for _, a, b, *_ in F]); I, K = np.where(o); print(f"{(o & IN).sum() * G * G:.0f} m2 to walk on inside of {IN.sum() * G * G:.0f}")
for n, (a, b, p) in ZONE.items():
    if not ((xs[I] > a[0]) & (xs[I] < b[0]) & (zs[K] > a[2]) & (zs[K] < b[2])).any(): bad.append(("cannot reach prompt", n))
for n, a, b, *_ in F:
    w = np.hypot(np.maximum(np.maximum(a[0] - xs[I], xs[I] - b[0]), 0), np.maximum(np.maximum(a[2] - zs[K], zs[K] - b[2]), 0)).min()
    if w > .65: bad.append(("cannot reach", n, np.round((a + b) / 2, 1).tolist(), round(float(w), 2)))
for n, p in [(n, p) for n, (_, _, p) in ZONE.items() if n.endswith("Player") or n.startswith("lights")]:
    for m, (_, _, q) in ZONE.items():
        if m != n and np.hypot(*(p - q)[[0, 2]]) < .6: bad.append(("prompts too close", n, m))
print(KEY, len(F), "pieces", len(SHUT), "door parts", len(ZONE), "prompts", len(bad), "problems"); [print("  ", b) for b in bad[:30]]
