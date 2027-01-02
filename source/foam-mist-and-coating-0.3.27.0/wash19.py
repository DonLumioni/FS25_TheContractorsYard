"""Wash bay 0.3.19.0: one building with its own pump. Arguments: wash bay and pump as text models (what wash.py writes), the new text model.
Out go the kerbs, the loose pipes and the bolts that hung in the air. In come concrete walls along both sides (3 ft high), the MWC-250 on one plinth with the
control cabinet, a flanged pipe between the two, a pipe over the wall into the middle riser, and proper flanges on all six risers. Metres; x across, y up, z along the drive."""
import re, sys, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
BAY, PUMP, OUT = sys.argv[1:4]; text = open(BAY, encoding="utf-8").read(); pump = open(PUMP, encoding="utf-8").read(); pi = np.pi
WALL = (3.505, 3.705, .92); DX = .28; PX, PY, PZ = 5.725, .05, .1; PLINTH = (3.74, 6.66, -.60, .18, -.56, .76)          # wall: from, to, top; cabinet moved out by DX; pump put at P
SET = r'<IndexedTriangleSet name="(\w+)" shapeId="%s".*?</IndexedTriangleSet>'
def read(t, i):
    m = re.search(SET % i, t, re.S); a = np.array([[float(q) for q in g] for g in re.findall(r'<v p="(\S+) (\S+) (\S+)" n="(\S+) (\S+) (\S+)" t0="(\S+) (\S+)"', m[0])]); return m[1], a, np.array([[int(q) for q in g] for g in re.findall(r'<t vi="(\d+) (\d+) (\d+)"', m[0])])
def write(name, i, V, T):
    r = np.linalg.norm(V[:, :3], axis=1).max(); f = lambda v: f"{v:.5f}"
    return f'<IndexedTriangleSet name="{name}" shapeId="{i}" bvCenter="0 0 0" bvRadius="{r:.5f}">\n<Vertices count="{len(V)}" normal="true" uv0="true">\n' + "\n".join(f'<v p="{f(v[0])} {f(v[1])} {f(v[2])}" n="{f(v[3])} {f(v[4])} {f(v[5])}" t0="{f(v[6])} {f(v[7])}"/>' for v in V) + f'\n</Vertices>\n<Triangles count="{len(T)}">\n' + "\n".join(f'<t vi="{a} {b} {c}"/>' for a, b, c in T) + f'\n</Triangles>\n<Subsets count="1">\n<Subset firstVertex="0" numVertices="{len(V)}" firstIndex="0" numIndices="{3 * len(T)}"/>\n</Subsets>\n</IndexedTriangleSet>'
def pieces(V, T):
    """Which connected piece each triangle belongs to."""
    K, k = np.unique(V[:, :3].round(4), axis=0, return_inverse=True); G = k.ravel()[T]; r, c = np.r_[G[:, 0], G[:, 1]], np.r_[G[:, 1], G[:, 2]]; n, l = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(len(K),) * 2), directed=False); l = l[G[:, 0]]; return [np.where(l == q)[0] for q in np.unique(l)]
NEW = {}
def add(m, V, T): q = NEW.setdefault(m, [[], [], 0]); q[0].append(np.asarray(V, float)); q[1].append(np.asarray(T, int) + q[2]); q[2] += len(V)

# ---------- making new parts ----------
def face(m, pts, k=.65, off=(0, 0)):
    """A flat side with its picture laid on straight, k pictures a metre."""
    p = np.array(pts, float); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); a = np.abs(n).argmax(); u, v = {0: (2, 1), 1: (2, 0), 2: (0, 1)}[a]
    add(m, [(*q, *n, q[u] * k + off[0], q[v] * k + off[1]) for q in p], [(0, i, i + 1) for i in range(1, len(p) - 1)])
def prism(m, prof, z0, z1, off=(0, 0), mirror=1):
    """An outline in x and y (turning left seen from +z), drawn out from z0 to z1."""
    P = [(x * mirror, y) for x, y in prof][::mirror]; face(m, [(x, y, z1) for x, y in P], off=off); face(m, [(x, y, z0) for x, y in P[::-1]], off=off)
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): face(m, [(a, b, z1), (a, b, z0), (c, d, z0), (c, d, z1)], off=off)
def box(m, x0, x1, y0, y1, z0, z1): prism(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
def frame(d): d = np.asarray(d, float) / np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); return d, u, np.cross(d, u)
def spin(m, at, way, prof, n=24, smooth=False):
    """Turned on a lathe: prof is a list of (distance along way, radius)."""
    d, u, v = frame(way); at = np.asarray(at, float); A = np.linspace(0, 2 * pi, n + 1); s = 0
    for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
        L = np.hypot(h1 - h0, r1 - r0)
        if L < 1e-7: continue
        nh, nr = (r0 - r1) / L, (h1 - h0) / L; V = []
        for h, r, w in ((h0, r0, s), (h1, r1, s + L)): V += [(*(at + d * h + (u * np.cos(a) + v * np.sin(a)) * r), *(d * nh + (u * np.cos(a) + v * np.sin(a)) * nr), a / (2 * pi), w * 2.2) for a in A]
        V = np.array(V); T = []
        for i in range(n): j = n + 1 + i; T += [(i, i + 1, j + 1), (i, j + 1, j)]
        T = [t for t in T if np.linalg.norm(np.cross(V[t[1], :3] - V[t[0], :3], V[t[2], :3] - V[t[0], :3])) > 1e-10]; use = np.unique(T); to = np.zeros(len(V), int); to[use] = range(len(use)); add(m, V[use], to[np.array(T)]); s += L
def disc(m, at, way, h, r, n=28, c=.003): spin(m, at, way, [(0, 0), (0, r - c), (c, r), (h - c, r), (h, r - c), (h, 0)], n)
def bolt(at, way, r=.0115, h=.014, turn=0):
    """A washer and a hexagon head, standing on the point given."""
    disc("steelDark", at, way, .004, r * 1.55, 16, .001); d, u, v = frame(way); at = np.asarray(at, float) + d * .0035; A = [turn + i * pi / 3 for i in range(6)]; q = [at + (u * np.cos(a) + v * np.sin(a)) * r for a in A]; t = [p + d * h for p in q]
    face("zinc", t); [face("zinc", [q[i], q[(i + 1) % 6], t[(i + 1) % 6], t[i]]) for i in range(6)]
def ring(at, way, R, n=6, turn=0, **k): d, u, v = frame(way); [bolt(np.asarray(at, float) + (u * np.cos(a) + v * np.sin(a)) * R, way, **k) for a in (turn + 2 * pi * i / n for i in range(n))]
def joint(at, way, r, R=None, n=6, t=.018):
    """Two flanges with a gasket between them and bolts through both; at is the middle."""
    R = R or r + .05; d = np.asarray(way, float) / np.linalg.norm(way); at = np.asarray(at, float)
    for s in (-1, 1): disc("steelDark", at + d * s * .002, d * s, t, R); ring(at + d * s * (.002 + t), d * s, (r + R) / 2 + .003, n, pi / n); spin("steel", at + d * s * (.002 + t), d * s, [(0, r + .012), (.012, r + .006), (.022, r - .001)], 24)
    spin("rubber", at - d * .0025, d, [(0, R - .006), (.005, R - .006)], 28)
def pipe(m, pts, r, bend, n=24):
    """A pipe along the points, with round bends."""
    P = [np.array(p, float) for p in pts]; C = [P[0]]; D = []
    for a, b, c in zip(P, P[1:], P[2:]):
        u, w = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b); o = b - u * bend + w * bend
        C += [o - w * bend * np.cos(t) + u * bend * np.sin(t) for t in np.linspace(0, pi / 2, 9)]
    C.append(P[-1]); C = np.array(C); E = np.diff(C, axis=0); E /= np.linalg.norm(E, axis=1)[:, None]; D = np.r_[E[:1], E[:-1] + E[1:], E[-1:]]; D /= np.linalg.norm(D, axis=1)[:, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; nrm = np.cross(P[1] - P[0], P[2] - P[1]) if len(P) > 2 else frame(D[0])[1]; nrm /= np.linalg.norm(nrm); V = []; A = np.linspace(0, 2 * pi, n + 1)
    for c, d, l in zip(C, D, s): w = np.cross(d, nrm); V += [(*(c + (nrm * np.cos(a) + w * np.sin(a)) * r), *(nrm * np.cos(a) + w * np.sin(a)), a / (2 * pi), l * 2.2) for a in A]
    add(m, V, [t for k in range(len(C) - 1) for i in range(n) for a in (k * (n + 1) + i,) for t in ((a, a + 1, a + n + 2), (a, a + n + 2, a + n + 1))])

# ---------- what goes, and what moves with the cabinet ----------
IDS = dict(steelDark=4, zinc=5, concreteEdge=6, steel=7, brass=8, rubber=9, greenDark=10, green=11, warning=12, nameplate=13, lensDark=14, ink=15, activeLamp=16, dryLamp=17); MODEL = {}; count = dict(bolts=0, pipes=0, moved=0)
for key, i in IDS.items():
    name, V, T = read(text, i); keep = []
    for t in pieces(V, T):
        u = np.unique(T[t]); p = V[u, :3]; a, b = p.min(0), p.max(0); x0, x1 = sorted((abs(a[0]), abs(b[0])))
        if key == "concreteEdge": continue                                              # both kerbs and the cabinet's own plinth
        if key == "zinc" and len(t) == 20 and x0 > 3.0 and x1 < 3.3 and any(l < a[1] and b[1] < h for l, h in ((.30, .33), (2.74, 2.77), (4.67, 4.83))): count["bolts"] += 1; continue
        if key == "steel" and (abs(x1 - 3.628) < .002 or abs(x1 - 3.992) < .002): count["pipes"] += 1; continue
        if a[0] > 3.58 and b[0] < 3.66 and a[1] > 1.2 and key in ("steelDark", "zinc"): count["pipes"] += 1; continue
        if a[0] > 3.6: V[u, 0] += DX; count["moved"] += 1
        keep.append(t)
    MODEL[key] = (name, V, T[np.concatenate(keep)] if keep else None)
print(count)
for i in range(2, 14):                                                                  # the pump, without its plinth
    name, V, T = read(pump, i); key = "ink" if name.startswith("ink") else name.split("_")[1]; V[:, :3] += (PX, PY, PZ); add(key, V, T)

# ---------- the walls: five cast lengths a side, edges taken off, a dark joint between them ----------
x0, x1, top = WALL; Z = 5.985; c = .025; E = np.linspace(-Z, Z, 6); R = np.random.default_rng(4)
for s in (1, -1):
    for a, b in zip(E, E[1:]):
        g0, g1 = a + (.006 if a > -Z else 0), b - (.006 if b < Z else 0); prism("concrete", [(x0, -.5), (x1, -.5), (x1, top - c), (x1 - c, top), (x0 + c, top), (x0, top - c)], g0, g1, tuple(R.random(2)), s)
    for a in E[1:-1]: prism("rubber", [(x0 + .012, -.45), (x1 - .012, -.45), (x1 - .012, top - .014), (x0 + .012, top - .014)], a - .0065, a + .0065, mirror=s)
    prism("rubber", [(3.47, .0305), (x0 + .001, .0305), (x0 + .001, .052)], -Z, Z, mirror=s)                # sealed where floor and wall meet
# ---------- one plinth for the cabinet and the pump ----------
a, b, y0, y1, z0, z1 = PLINTH; prism("concrete", [(a, y0), (b, y0), (b, y1 - .02), (b - .02, y1), (a + .02, y1), (a, y1 - .02)], z0, z1)
# ---------- the risers: a foot on each base plate, and two flanged joints ----------
for s in (1, -1):
    for z in (-1.5, 0, 1.5):
        q = lambda y: (s * 3.105, y, z); spin("steelDark", q(.1195), (0, 1, 0), [(0, .085), (.018, .085), (.021, .082), (.021, .0575), (.06, .0575), (.066, .05), (.066, .046)], 28); [joint(q(y), (0, 1, 0), .047, .096) for y in (.285, 2.68)]
# ---------- cabinet to bay: out of its side, up, over the wall, into the middle riser ----------
r = .045; H = 1.1; side = 3.67 + DX; z = 0; xr = side - .125
disc("steelDark", (side + .001, .70, z), (-1, 0, 0), .016, .095); ring((side - .015, .70, z), (-1, 0, 0), .0715, 6, 0); spin("steel", (side - .015, .70, z), (-1, 0, 0), [(0, r + .014), (.012, r + .006), (.02, r - .001)])
pipe("steel", [(side, .70, z), (xr, .70, z), (xr, H, z), (3.105, H, z)], r, .09); joint((3.40, H, z), (1, 0, 0), r, .092)
spin("steelDark", (3.105, H - .085, z), (0, 1, 0), [(0, .047), (0, .058), (.004, .062), (.166, .062), (.17, .058), (.17, .047)], 28); spin("steelDark", (3.12, H, z), (1, 0, 0), [(0, .0575), (.115, .0575), (.12, .053), (.12, .044)], 28)
for s in (-1, 1): spin("steelDark", (3.105, H, z), (0, 0, s), [(.02, .0545), (.10, .0545), (.104, .05), (.104, .041)], 28)
m = (x0 + x1) / 2; disc_y = top - .0005; box("steelDark", m - .05, m + .05, disc_y, top + .012, -.10, .10); [bolt((m, top + .0115, z_), (0, 1, 0), turn=.3) for z_ in (-.078, .078)]; box("steelDark", m - .018, m + .018, top + .01, H - r + .004, -.03, .03); spin("steelDark", (m - .02, H, z), (1, 0, 0), [(0, r - .001), (0, r + .007), (.04, r + .007), (.04, r - .001)], 28)
# ---------- pump to cabinet: one straight flanged pipe with a rubber joint in the middle ----------
a, b, y, z = 4.21 + DX, PX - .735, .62, .1; r = .055; m = (a + b) / 2; pipe("steel", [(a, y, z), (m - .05, y, z)], r, 0); pipe("steel", [(m + .05, y, z), (b, y, z)], r, 0)
for x, s in ((a - .001, 1), (b + .001, -1)): disc("steelDark", (x, y, z), (s, 0, 0), .018, .11); ring((x + s * .017, y, z), (s, 0, 0), .084, 8, pi / 8); spin("steel", (x + s * .017, y, z), (s, 0, 0), [(0, r + .014), (.014, r + .007), (.024, r - .001)])
for s in (-1, 1): disc("steelDark", (m + s * .04, y, z), (s, 0, 0), .018, .11); ring((m + s * .058, y, z), (s, 0, 0), .084, 8, pi / 8); spin("steel", (m + s * .058, y, z), (s, 0, 0), [(0, r + .014), (.014, r + .007), (.024, r - .001)])
t = np.linspace(-1, 1, 11); spin("rubber", (m, y, z), (1, 0, 0), [(.0405 * q, .068 + .024 * np.cos(q * pi / 2)) for q in t], 28)
box("steelDark", m - .11, m - .09, .179, y - r + .003, z - .03, z + .03); box("steelDark", m - .15, m - .05, .179, .192, z - .06, z + .06); [bolt((m - .1 + u, .1915, z + v), (0, 1, 0), r=.008, h=.01) for u in (-.032, .032) for v in (-.042, .042)]

# ---------- write it ----------
def put(i, s):
    global text; text, n = re.subn(SET % i, lambda _: s, text, count=1, flags=re.S); assert n == 1, i
extra = []; nid = 300; COL = ' static="true" collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff" nonRenderable="true" castsShadows="false" receiveShadows="false"'; PICK = COL.replace("0x1024", "0x2000").replace("0xfffffbff", "0x0") + ' density="0.0001"'
def tidy(V, T): u = np.unique(T); to = np.zeros(len(V), int); to[u] = range(len(u)); return V[u], to[T]
for key, i in IDS.items():
    name, V, T = MODEL[key]; q = NEW.pop(key, None)
    if key == "concreteEdge": name = "body_concrete"; q = NEW.pop("concrete")          # the kerbs' place in the model, now the lighter concrete
    Vs, Ts, n = ([V], [T], len(V)) if T is not None else ([], [], 0)
    if q: Vs += q[0]; Ts += [t + n for t in q[1]]
    put(i, write(name, i, *tidy(np.concatenate(Vs), np.concatenate(Ts))))
text = text.replace('name="body_concreteEdge" shapeId="6" materialIds="3"', 'name="body_concrete" shapeId="6" materialIds="1"'); assert 'name="body_concrete" shapeId="6" materialIds="1"' in text
def solid(x0, x1, y0, y1, z0, z1): keep = NEW.pop("solid", None); box("solid", x0, x1, y0, y1, z0, z1); q = NEW.pop("solid"); return np.concatenate(q[0]), np.concatenate(q[1])
put(40, write("sideWall", 40, *solid(-x1, -x0, -.5, top, -Z, Z))); put(41, write("sideWall", 41, *solid(x0, x1, -.5, top, -Z, Z))); text = text.replace('name="splashKerb"', 'name="sideWall"')
put(51, write("plinth", 51, *solid(*PLINTH))); put(52, write("pumpHousing", 52, *solid(3.67 + DX, 4.21 + DX, .18, 1.096, -.32, .52)))
new = [("mainsHousing", solid(PX - .735, PX + .235, .17, 1.366, PZ - .42, PZ + .42)), ("mainsPipe", solid(PX + .46, PX + .66, .18, 1.24, PZ, PZ + .2)), ("joiningPipe", solid(4.21 + DX, PX - .735, .5, .74, 0, .2))]; shapes, nodes = "", ""
for k, (n, q) in enumerate(new): shapes += write(n, 60 + k, *q) + "\n"; nodes += "".join(f'<Shape nodeId="{nid + 2 * k + j}" name="{m_}" shapeId="{60 + k}" materialIds="6"{a_}/>\n' for j, (m_, a_) in enumerate(((n, COL), ("pickCollision", PICK))))
body = ""
for k, (key, mat) in enumerate((("red", 16), ("gauge", 24))): q = NEW.pop(key); shapes += write("body_" + key, 70 + k, np.concatenate(q[0]), np.concatenate(q[1])) + "\n"; body += f'<Shape nodeId="{nid + 20 + k}" name="body_{key}" shapeId="{70 + k}" materialIds="{mat}" castsShadows="true" receiveShadows="true"/>\n'
assert not NEW, list(NEW); text = text.replace("</Shapes>", shapes + "</Shapes>")
def into(group, s):
    global text; i = text.index("<Scene"); a = re.search(rf'<TransformGroup [^>]*name="{group}"[^>]*>', text[i:]); e = text.index("</TransformGroup>", i + a.end()); text = text[:e] + s + text[e:]
into("body", body); into("collision", nodes)
def move(n, v):
    global text; text, k = re.subn(rf'(name="{n}" translation=")[^"]+', rf'\g<1>{v}', text); assert k == 1, n
move("pumpSound", "5.4 0.8 0.1"); X0, X1, Z1 = -4.35, 6.9, 6.1
for n, v in dict(testStart=f"{X0} 0 {-Z1}", testEnd=f"{X1 - X0:g} 6.15 {2 * Z1}", levelStart=f"{X0} 0 {-Z1}", levelWidth=f"{X1} 0 {-Z1}", levelHeight=f"{X0} 0 {Z1}", updateStart=f"{X0} 0 {-Z1}", updateEnd=f"{X1} 0 {Z1}", clearStart=f"{X0} 0 {-Z1}", clearWidth=f"{X1} 0 {-Z1}", clearHeight=f"{X0} 0 {Z1}").items(): move(n, v)
open(OUT, "w", encoding="utf-8", newline="").write(text)
