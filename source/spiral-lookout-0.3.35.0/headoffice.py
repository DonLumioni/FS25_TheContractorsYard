"""Adds the modern head office to a finished Contractors Yard folder.
Arguments: that folder (changed in place), the Furniture mod's folder (for the oak picture and the prices)."""
import io, math, os, re, sys
YARD, FURNITURE = (os.path.abspath(p) + "/" for p in sys.argv[1:3]); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy, shapes
from PIL import Image
g = shapes.load_modern(); P = {k: g[k] for k in "W L TH EAVES FURN CAN M GAMEDOORS PICS".split()}
KEY, VERSION, PRICE = "headOffice", "0.3.5.0", 175000
j = lambda v: " ".join(f"{x:.4f}".rstrip("0").rstrip(".") if abs(x) > 5e-5 else "0" for x in v); lin = lambda c: " ".join(f"{(v / 255) ** 2.2:.4f}" for v in c)

# ---------- what everything is made of ----------
LOOK = {"rooflight": "glass", "oak": "door", "liner": "plaster", "steeldoor": "clad"}
PAL = {"plaster": ((232, 229, 221), 0, .9), "white": ((240, 239, 234), 0, .5), "frame": ((38, 41, 44), .3, .4), "roofing": ((62, 62, 62), .2, .6), "galv": ((176, 180, 182), .85, .38), "concrete": ((158, 155, 148), 0, .9), "tile": ((150, 154, 152), 0, .55), "lamp": ((255, 244, 224), 0, .4), "rooflight": ((225, 236, 238), 0, .3), "sign": ((30, 33, 36), 0, .5), "post": ((128, 130, 126), 0, .85)}
TEX = {"clad": ("images/colour/yardCladding_1.dds", None, .45), "base": ("images/colour/yardWalls_1.dds", "images/colour/yardWalls_1_normal.dds", .08), "timber": ("images/colour/yardWalls_3.dds", "images/colour/yardWalls_3_normal.dds", .2), "door": ("images/art/doorOak.dds", None, .40),
       "floor": ("images/art/officePlanks.dds", None, .45), "glass": ("images/art/cabGlass.dds", None, .9), "recess": ("images/colour/yardEntrance_1.dds", None, .4)}
# customise: name of the choice, title, pictures, and (name, colour) for each
CHOICES = [("yardCladding", "Cladding", ["yardCladding_1", "yardCladding_2", "yardCladding_3"], False, [("Green", (38, 62, 48)), ("Anthracite", (52, 57, 61)), ("Galvanised grey", (168, 173, 176))]),
           ("yardBase", "Base of the walls", ["yardWalls_1", "yardWalls_2", "yardWalls_7"], True, [("Red brick", (150, 74, 52)), ("Buff brick", (196, 164, 116)), ("Natural stone", (164, 154, 134))]),
           ("yardTimber", "Timber at the entrance", ["yardWalls_3", "yardWalls_4"], True, [("Larch", (190, 128, 74)), ("Black timber", (44, 43, 42))])]
class Part:
    def __init__(s): s.V, s.T = [], []
    def face(s, pts, uv, n):
        if len(pts) == 4 and any(np.dot(np.cross(np.subtract(pts[i], pts[0]), np.subtract(pts[i + 1], pts[0])), n) < 0 for i in (1, 2)): pts, uv = list(pts[1:]) + [pts[0]], list(uv[1:]) + [uv[0]]      # hollow: cut it the other way
        k = len(s.V); s.V += [(tuple(map(float, p)), tuple(n), tuple(map(float, t))) for p, t in zip(pts, uv)]; s.T += [(k, k + i, k + i + 1) for i in range(1, len(pts) - 1)]
def normal(pts):
    n = np.zeros(3)
    for a, b in zip(pts, pts[1:] + pts[:1]): n += np.cross(a, b)
    d = np.linalg.norm(n); return n / d if d > 1e-9 else None
def put_face(parts, look, pts, uv, both):
    look = LOOK.get(look, look); n = normal(pts)
    if look is None or n is None: return
    if look == "door":                           # the grain runs along the timber
        e = [np.subtract(b, a) for a, b in zip(pts, pts[1:] + pts[:1])]; e = max(e, key=np.linalg.norm); u = e / np.linalg.norm(e); v = np.cross(n, u); uv = [(np.dot(p, u) / 1.4, np.dot(p, v) / 1.4) for p in pts]
    q = parts.setdefault(look, Part()); q.face(pts, uv, n)
    if both: q.face([tuple(np.subtract(p, n * .001)) for p in pts[::-1]], uv[::-1], -n)      # a thin sheet: its other side, a millimetre behind
M, LAMPS = {}, []
for mesh in {id(q): q for q in P["M"].values()}.values():
    name = P["CAN"][id(mesh)]; F = [([(mesh.v[i][0], mesh.v[i][2], -mesh.v[i][1]) for i in f], [mesh.uv[i] for i in f], d) for f, d in zip(mesh.f, mesh.d)]
    for pts, uv, both in F: put_face(M, name, pts, uv, both)
    if name == "lamp": LAMPS = [(np.min(q, 0), np.max(q, 0)) for q in (np.concatenate([p for p, _, _ in F[i:i + 6]]) for i in range(0, len(F), 6))]
DOORS = {}
for name, d in P["GAMEDOORS"].items():
    parts = {}; [put_face(parts, k, pts, uv, both) for k, F in d["parts"].items() for pts, uv, both in F]; DOORS[name] = (d["o"], parts, d["box"], d["angle"])
def cuboid(part, lo, hi):
    a, b = np.minimum(lo, hi), np.maximum(lo, hi)
    for ax in range(3):
        u, v = [k for k in range(3) if k != ax]
        for s in (0, 1):
            pts = []
            for p, q in ((0, 0), (1, 0), (1, 1), (0, 1)): c = [0, 0, 0]; c[ax] = (a, b)[s][ax]; c[u] = (a, b)[p][u]; c[v] = (a, b)[q][v]; pts.append(tuple(c))
            n = np.zeros(3); n[ax] = 2 * s - 1; part.face(pts if normal(pts) @ n > 0 else pts[::-1], [(.1, .1)] * 4, n)
W, XI, ZI, TAN = P["W"], P["L"] - P["TH"], P["W"] - P["TH"], math.tan(math.radians(12.5)); under = lambda z: P["EAVES"] + (W - abs(z)) * TAN
for sx, sz, ax, out in ((-4.7, .06, "z", 1), (.06, -.12, "x", 1), (6.45, .06, "z", 1), (6.45, -.06, "z", -1), (-XI, -2.2, "x", 1)):      # light switches
    for r, a, q in ((.045, .010, "white"), (.02, .016, "plaster")): cuboid(M[q], *(((sx - r, 1.2 - r * 1.5, sz), (sx + r, 1.2 + r * 1.5, sz + out * a)) if ax == "z" else ((sx, 1.2 - r * 1.5, sz - r), (sx + out * a, 1.2 + r * 1.5, sz + r))))
for x0, x1, s in ((.06, 5.94, 1), (.06, 5.94, -1)): cuboid(M["plaster"], (x0, P["EAVES"] - .001, s * ZI), (x1, P["EAVES"] + .12, s * (ZI + .02)))      # from the top of the walls up to the roof
Q = {k: g[k] for k in "CX GH GX0 GX1 GE GT ZF ZB LEDGE0 LEDGE1 gy".split()}; CX, GH, GX0, GX1, GE, GT, ZF, ZB, LEDGE0, LEDGE1, gy = Q.values()      # the tall gable over the entrance

# ---------- what the player walks into ----------
SOLID, WEDGES = [], []                           # boxes, and pieces with sloping sides: (outline, axis, from, to)
def wall(al, c0, c1, a, b, y0, y1, doors=()):
    at = lambda p, q, u, v: SOLID.append(((p, u, c0), (q, v, c1)) if al == "x" else ((c0, u, p), (c1, v, q))); x = a
    for s, e, head in sorted(doors) + [(b, b, 0)]:
        if s - x > .001: at(x, s, y0, y1)
        if e > s: at(s, e, head, y1)
        x = e
L = P["L"]; E = P["EAVES"]
for side, q in g["OUTSIDE"].items():
    d = [(a, b, 2.42) for a, b, _, _, k in q if k in ("double", "steel")]
    if side == "front":
        for a, b in ((-L, GX0), (GX1, L)): wall("x", ZI, W, a, b, -.3, E)
        wall("x", ZI, W, GX0, GX1, -.3, LEDGE0, d)
        for a, b in ((GX0, CX - 2.94), (CX + 2.94, GX1)): wall("x", ZI, W, a, b, LEDGE0, E)
    elif side == "back": wall("x", *((ZI, W) if side == "front" else (-W, -ZI)), -L, L, -.3, E, d)
    else: wall("z", *((-L, -XI) if side == "left" else (XI, L)), -ZI, ZI, -.3, E, d)
for al, m, a, b, _, ds in g["INSIDE"]:
    full = al == "z" and m in (0, -6, 6); wall(al, m - .06, m + .06, a, b, 0, E if full else 3.0, [(*q, 2.16) for q in ds])
    if full: q0, q1 = max(a, -ZI), min(b, ZI); WEDGES.append(([(q0, E), (q1, E), (q1, under(q1)), *([(0, under(0))] if q0 < 0 < q1 else []), (q0, under(q0))], "x", m - .06, m + .06))
SOLID += [((-XI, -.3, -ZI), (XI, .010, ZI)), ((-4.1, -.3, ZI), (-1.9, .010, W)), ((.5, -.3, -W), (1.56, .010, -ZI)), ((-L, -.3, -3.53), (-XI, .010, -2.47)), ((GX0 - .2, -.3, W), (GX1 + .2, .010, W + 3.3)), ((.3, -.3, -W - 1.1), (1.8, .010, -W)), ((-L - 1.1, -.3, -3.8), (-L, .010, -2.2))]
SOLID += [((x0 - .06, 3.0, z0 - .06), (x1 + .06, 3.1, z1 + .06)) for _, x0, x1, z0, z1, o in g["ROOMS"] if not o]      # ceilings of the closed rooms
SOLID += [((-5.94, 3.0, -.06), (-.06, 4.8, .06))]
for s, l0, l1 in ((-1, -L - .3, L + .3), (1, -L - .3, CX - 3.0), (1, CX + 3.0, L + .3)): WEDGES.append(([(0, under(0) + .02), (0, under(0) + .2), (s * (W + .35), under(W + .35) + .2), (s * (W + .35), under(W + .35) + .02)], "x", l0, l1))
for x0, x1 in ((-L, -XI), (XI, L)): WEDGES.append(([(-W, E), (W, E), (0, under(0))], "x", x0, x1))
for s in (-1, 1):
    e = GH + .55; WEDGES.append(([(CX, gy(CX)), (CX, gy(CX) + .22), (CX + s * e, GE - .55 * GT + .22), (CX + s * e, GE - .55 * GT)], "z", ZB - .35, ZF + .62))      # its roof
    x = CX + s * GH; SOLID.append(((CX + s * 2.94, E - .05, 0), (CX + s * 3.06, GE + .02, W))); SOLID.append(((x - s * .30, LEDGE0, W), (x, GE + .02, ZF - .05)))      # its sides
    SOLID.append(((x, 0, ZF - .6), (x - s * .55, GE + .1, ZF + .05)))      # the posts
WEDGES += [([(CX - GH, GE - .1), (CX + GH, GE - .1), (CX + GH, GE), (CX, gy(CX)), (CX - GH, GE)], "z", z0, z1) for z0, z1 in ((ZB - .03, .06), (ZF - .24, ZF - .12))]      # the wall behind the ridge, and the glass
SOLID += [((GX0 - .06, LEDGE0, ZF - .12), (GX1 + .06, LEDGE1, ZF + .08)), ((GX0 + .3, LEDGE0, W - .33), (GX1 - .3, LEDGE0 + .24, ZF - .12)), ((GX0 + .5, LEDGE1, ZF - .24), (GX1 - .5, GE - .1, ZF - .12))]
FL, ZP, SX = g["FL"], g["ZP"], g["SX"]; SOLID += [((-5.94, LEDGE0 - .05, ZP - .04), (-.06, FL, W - .32)), ((g["landing"]()[1][0] + .02, FL, ZP - .02), (-.06, FL + 1.0, ZP + .02))]; WINDS = g["spiralsolid"]()      # the floor upstairs, its rail, and the spiral stairs
def solids(boxes, wedges=(), winds=()):
    q = Part(); [cuboid(q, *b) for b in boxes]
    for line, ax, c0, c1 in wedges:
        at = (lambda p, c: (p[0], p[1], c)) if ax == "z" else (lambda p, c: (c, p[1], p[0])); mid = np.mean([at(p, c) for p in line for c in (c0, c1)], 0)
        for pts in [[at(p, c0) for p in line], [at(p, c1) for p in line]] + [[at(p, c0), at(p, c1), at(r_, c1), at(r_, c0)] for p, r_ in zip(line, line[1:] + line[:1])]:
            n = normal(pts); out = n @ (np.mean(pts, 0) - mid) > 0; q.face(pts if out else pts[::-1], [(0, 0)] * len(pts), n if out else -n)
    for line, y0, y1 in winds:
        a, b = [[(p[0], y, p[1]) for p, y in zip(line, h)] for h in (y0, y1)]; mid = np.mean(a + b, 0); n_ = len(line)
        for pts in [a, b] + [[a[i], a[(i + 1) % n_], b[(i + 1) % n_], b[i]] for i in range(n_)]:
            for t in [(0, i, i + 1) for i in range(1, n_ - 1)] if len(pts) == n_ and pts in (a, b) else [(0, 1, 2), (0, 2, 3)]:
                v = [pts[i] for i in t]; n = normal(v); ref = np.array((0, -1 if pts is a else 1, 0)) if pts is a or pts is b else np.mean(pts, 0) - mid; q.face(v if n @ ref > 0 else v[::-1], [(0, 0)] * 3, n if n @ ref > 0 else -n)
    return q

# ---------- lamps: 1 reception and passage, 2 operations, 3 boardroom and manager, 4 canteen and boot room, 5 outside, by the clock ----------
ROOMS = {6: (-6.05, -3.0, -6, -1.62), 7: (-3.0, .05, -6, -1.62)}      # the two toilets: their light comes on by itself
def lampgroup(lo, hi):
    x, y, z = (lo + hi) / 2
    for k, (x0, x1, z0, z1) in ROOMS.items():
        if x0 < x < x1 and z0 < z < z1: return k
    return 5 if abs(z) > W or abs(x) > P["L"] else 1 if -6 < x < 0 else 2 if 0 < x < 6 else 3 if x > 6 else 4
SPOTS = {1: [(-3.0, 3.05, 1.9), (-1.3, 3.05, 1.9), (CX, 2.85, 4.7), (-3, 2.93, -.85)], 2: [(3, 3.05, -3.6), (3, 3.05, 0), (3, 3.05, 3.6)], 3: [(8.9, 2.93, 2.85), (8.9, 2.93, -2.85)], 4: [(-8.9, 2.93, 2.85), (-8.9, 2.93, -2.85)], 5: [(CX - 1.5, 2.93, W + 1.2), (CX + 1.5, 2.93, W + 1.2), (3, 2.7, W + .2), (9, 2.7, W + .2), (-9, 2.7, W + .2), (1.03, 2.7, -W - .2), (-L - .25, 2.62, -3)], 6: [(-4.5, 2.93, -3.6)], 7: [(-1.5, 2.93, -3.6)]}
LOWSPOTS = {1: [(-3, 3.05, 2.4), (-3, 2.93, -1.5)], 2: [(3, 3.05, 0)], 3: [(8.9, 2.93, 2.85), (8.9, 2.93, -2.85)], 4: [(-8.9, 2.93, 2.85), (-8.9, 2.93, -2.85)], 5: [(CX, 2.93, W + 1.2)], 6: [(-4.5, 2.93, -3.6)], 7: [(-1.5, 2.93, -3.6)]}
REACH = {1: 7, 2: 9, 3: 8, 4: 8, 5: 6, 6: 5.5, 7: 5.5}; CLIP = {1: 40, 2: 40, 3: 40, 4: 40, 5: 70, 6: 35, 7: 35}

# ---------- the model file ----------
files, mat, nid, sid, shapesxml, top = [], {}, 1, 0, "", []
def f(p):
    if p not in files: files.append(p)
    return files.index(p) + 1
used = sorted({n for n in M} | {n for q in DOORS.values() for n in q[1]}, key=lambda n: (n == "glass", n))
mats = '<Material name="hiddenMat" materialId="1" diffuseColor="0.0005 0.0005 0.0005 1" specularColor="0.1 1 0"/>\n'
for i, n in enumerate(used, 2):
    mat[n] = i; head = f'<Material name="{n}Mat" materialId="{i}"'
    if n in TEX: t, nm, sp = TEX[n]; mats += head + (' alphaBlending="true"' if n == "glass" else "") + f' specularColor="{sp} 1 0"><Texture fileId="{f("../" + t)}"/>' + (f'<Normalmap fileId="{f("../" + nm)}"/>' if nm else "") + "</Material>\n"
    else: c, me, ro = PAL[n]; mats += head + f' diffuseColor="{lin(c)} 1" specularColor="{1 - ro:.2f} 1 {me}"/>\n'
mat["glow"] = len(mat) + 2; i = f("../images/art/lampGlow.dds"); mats += f'<Material name="glowMat" materialId="{mat["glow"]}" emissiveColor="1 1 1 1" specularColor="0.05 1 0"><Texture fileId="{i}"/><Emissivemap fileId="{i}"/></Material>\n'
def shape(name, q, tex=False):
    global shapesxml, sid
    sid += 1; J = lambda t: " ".join(f"{x:.5f}" for x in t); r = max(sum(c * c for c in v[0]) ** .5 for v in q.V)
    v = "".join(f'<v p="{J(p)}" n="{J(n)}"' + (f' t0="{J(u)}"' if tex else "") + "/>" for p, n, u in q.V); t = "".join(f'<t vi="{a} {b} {c}"/>' for a, b, c in q.T)
    shapesxml += f'<IndexedTriangleSet name="{name}" shapeId="{sid}" bvCenter="0 0 0" bvRadius="{r:.3f}"><Vertices count="{len(q.V)}" normal="true"{" uv0=" + chr(34) + "true" + chr(34) if tex else ""}>{v}</Vertices><Triangles count="{len(q.T)}">{t}</Triangles><Subsets count="1"><Subset firstVertex="0" numVertices="{len(q.V)}" firstIndex="0" numIndices="{3 * len(q.T)}"/></Subsets></IndexedTriangleSet>\n'; return sid
def node(): global nid; nid += 1; return nid
HIDE = 'nonRenderable="true" castsShadows="false" receiveShadows="false" materialIds="1"'
def seen(parts, pre=""): return "".join(f'<Shape name="{pre}{n}" nodeId="{node()}" shapeId="{shape(pre + n, parts[n], n in TEX)}" materialIds="{mat[n]}" castsShadows="{"false" if n == "glass" else "true"}" receiveShadows="true"/>\n' for n in used if n in parts)
def add(name, text): top.append(name); return text
def group(name, inner="", t=None, more=""): return f'<TransformGroup name="{name}" nodeId="{node()}"' + (f' translation="{j(t)}"' if t else "") + more + f">\n{inner}</TransformGroup>\n"
def hidden(name, q, how, t=None): return f'<Shape name="{name}" nodeId="{node()}"' + (f' translation="{j(t)}"' if t else "") + f' shapeId="{shape(name, q)}" {how} {HIDE}/>\n'
body = add("visual", group("visual", seen(M), more=' clipDistance="400"')); VIS = [n for n in used if n in M]
body += add("collision", hidden("collision", solids(SOLID, WEDGES, WINDS), 'static="true" collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff"'))
low = [q for q in SOLID if min(q[0][1], q[1][1]) < 2.0]      # neither roof nor first floor, so that things inside can be picked from above
body += add("pickCollision", hidden("pickCollision", solids(low), 'static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001"'))
body += add("tipCollision", hidden("tipCollision", solids([((-L, 0, -W), (L, 1.6, W))]), 'static="true" collisionFilterGroup="0x8" collisionFilterMask="0x1"'))
for name, (o, leaf, box, angle) in DOORS.items(): body += add(name, group(name, seen(leaf, name + "_") + hidden(name + "Collision", solids([box]), 'kinematic="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000"'), o))
TRIG = {}
for name, (o, _, (lo, hi), _) in DOORS.items():
    if name.startswith("front"): continue
    lo, hi = np.add(o, lo), np.add(o, hi); r = np.full(3, .15); r[2 if hi[0] - lo[0] > hi[2] - lo[2] else 0] = 1.6; TRIG[name + "Trigger"] = ((lo[0] - r[0], 0, lo[2] - r[2]), (hi[0] + r[0], 2.2, hi[2] + r[2]), ((lo[0] + hi[0]) / 2, 1, (lo[2] + hi[2]) / 2))
TRIG["frontTrigger"] = ((-4.3, 0, W - 1.5), (-1.7, 2.2, W + 1.2), (-3, 1, W - .15)); TRIG["receptionLights"] = ((-5.0, 0, .06), (-4.1, 2.2, 1.0), (-4.7, 1, .06)); TRIG["operationsLights"] = ((.06, 0, -.4), (1.1, 2.2, .35), (.06, 1, -.12)); TRIG["roomsLights"] = ((6.15, 0, -.7), (7.1, 2.2, .7), (6.45, 1, 0)); TRIG["staffLights"] = ((-XI, 0, -2.4), (-10.7, 2.2, -1.6), (-XI, 1, -2.2))
# the game offers the door or switch whose trigger part stands nearest to the player: so each part stands at its own door or switch
for name, (lo, hi, o) in TRIG.items(): body += add(name, hidden(name, solids([(np.subtract(lo, o), np.subtract(hi, o))]), 'static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="0x100000"', o))
AREAS = {"level": (-L - 1.2, -W - 1.2, L + 1.2, W + 3.6), "clear": (-L - 1.2, -W - 1.2, L + 1.2, W + 3.6), "indoor": (-XI, -ZI, XI, ZI)}
for n, (x0, y0, x1, y1) in AREAS.items(): body += add(n + "Start", group(n + "Start", group(n + "Width", t=(x1 - x0, 0, 0)) + group(n + "Height", t=(0, 0, y1 - y0)), (x0, 0, y0)))
BOXES = {"testHouse": ((-L - .1, 0, -W - .1), (2 * L + .2, 5.2, 2 * W + .2)), "testPorch": ((GX0 - .5, 0, W + .2), (2 * GH + 1, 7.4, 2.9)), "update": ((-L - 2, 0, -W - 2), (2 * L + 4, 0, 2 * W + 6))}
for n, (o, s) in BOXES.items(): body += add(n + "Start", group(n + "Start", group(n + "End", t=s), o))
LIGHT = {}; lights = ""
for low_, table in ((0, SPOTS), (1, LOWSPOTS)):
    for k, L in table.items():
        for p in L:
            n = ("lowLight" if low_ else "light") + str(sum(q.startswith("low") == bool(low_) for q in LIGHT) + 1); LIGHT[n] = k
            lights += f'<Light name="{n}" nodeId="{node()}" translation="{j(p)}" rotation="-90 0 0" clipDistance="{CLIP[k]}" type="spot" color="1 0.92 0.8" emitDiffuse="true" emitSpecular="true" castShadowMap="false" range="{REACH[k] + 1.5 * low_}" coneAngle="{140 + 10 * low_}" dropOff="3"/>\n'
n = "light" + str(sum(not q.startswith("low") for q in LIGHT) + 1); LIGHT[n] = 1; lights += f'<Light name="{n}" nodeId="{node()}" translation="{j((-2.6, 3.3, 5.0))}" rotation="90 0 0" clipDistance="70" type="spot" color="1 0.92 0.8" emitDiffuse="true" emitSpecular="true" castShadowMap="false" range="6" coneAngle="150" dropOff="3"/>\n'      # shines up, so that the gable glows at night
body += add("lights", group("lights", lights)); GLOW = {}; glows = ""
for low_ in (0, 1):                              # what shines while the lamps are on: a skin just outside each bulb, once for each of the game's two sets of lights
    for k in SPOTS:
        q = Part(); [cuboid(q, lo - .002, hi + .002) for lo, hi in LAMPS if lampgroup(lo, hi) == k]; n = f"glow{'Low' if low_ else ''}{k}"; GLOW[n] = k
        glows += f'<Shape name="{n}" nodeId="{node()}" shapeId="{shape(n, q, True)}" materialIds="{mat["glow"]}" castsShadows="false" receiveShadows="false"/>\n'
body += add("glows", group("glows", glows))
os.makedirs(YARD + "i3d", exist_ok=True); txt = f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{KEY}" version="1.6">\n<Files>\n' + "".join(f'<File fileId="{i}" filename="{p}"/>\n' for i, p in enumerate(files, 1)) + f'</Files>\n<Materials>\n{mats}</Materials>\n<Shapes>\n{shapesxml}</Shapes>\n<Scene>\n<TransformGroup name="{KEY}" nodeId="1">\n{body}</TransformGroup>\n</Scene>\n</i3D>\n'
for p in (YARD + f"i3d/{KEY}.i3d", f"{HERE}/{KEY}_text.i3d"): open(p, "w", encoding="utf-8", newline="").write(txt)
if os.path.exists(YARD + f"i3d/{KEY}.i3d.shapes"): os.remove(YARD + f"i3d/{KEY}.i3d.shapes")

# ---------- pictures ----------
def save_dds(im, p):
    """DXT1 with mipmaps, upright."""
    im = im.convert("RGB"); levels = []; n = im.width
    while n >= 1: q = io.BytesIO(); im.resize((max(n, 4),) * 2, Image.LANCZOS).save(q, "DDS", pixel_format="DXT1"); levels.append(q.getvalue()); n //= 2
    h = bytearray(levels[0][:128]); get = lambda o: int.from_bytes(h[o:o + 4], "little")
    for o, v in ((8, get(8) | 0x20000), (28, len(levels)), (108, get(108) | 0x400008)): h[o:o + 4] = v.to_bytes(4, "little")
    open(YARD + p, "wb").write(bytes(h) + b"".join(l[128:] for l in levels))
r = np.random.default_rng(2)
for i, (_, c) in enumerate(CHOICES[0][4]):      # painted steel: one colour with the faintest weathering
    n = np.asarray(Image.fromarray((r.random((16, 16)) * 255).astype("uint8")).resize((256, 256), Image.BICUBIC), float) / 255 - .5; save_dds(Image.fromarray((np.array(c) * (1 + .06 * n)[:, :, None]).clip(0, 255).astype("uint8")), f"images/colour/yardCladding_{i + 1}.dds"); save_dds(Image.fromarray((np.array(c) * .62 * (1 + .06 * n)[:, :, None]).clip(0, 255).astype("uint8")), f"images/colour/yardEntrance_{i + 1}.dds")      # the wall round the doors: the same colour, darker
o = np.asarray(Image.open(FURNITURE + "images/oak.dds").convert("RGB"), float); save_dds(Image.fromarray((o * (np.array((150, 112, 74)) / o.mean((0, 1)))).clip(0, 255).astype("uint8")), "images/art/doorOak.dds")
icon = f"{HERE}/icon_{KEY}.png"; (Image.open(icon).convert("RGBA") if os.path.exists(icon) else Image.new("RGBA", (512, 512))).save(YARD + f"images/{KEY}.dds", pixel_format="DXT5")

# ---------- the settings ----------
at = lambda n: f"0>{top.index(n)}"; ids = [("itemRoot", "0>"), ("signWhite", f'{at("visual")}|{VIS.index("white")}')] + [(n, at(n)) for n in top if n not in ("visual", "collision", "pickCollision", "tipCollision", "lights", "glows")]
for n in AREAS: ids += [(n + "Width", at(n + "Start") + "|0"), (n + "Height", at(n + "Start") + "|1")]
ids += [(n, f'{at("visual")}|{VIS.index(n)}') for n in ("clad", "recess", "base", "timber")] + [(n + "Paint", f'{at(n)}|{sorted(DOORS[n][1], key=lambda q: (q == "glass", q)).index("clad")}') for n in DOORS if "clad" in DOORS[n][1]]
ids += [(n + "End", at(n + "Start") + "|0") for n in BOXES] + [(n, at("lights") + f"|{i}") for i, n in enumerate(LIGHT)] + [(n, at("glows") + f"|{i}") for i, n in enumerate(GLOW)]
area = lambda n: f'startNode="{n}Start" widthNode="{n}Width" heightNode="{n}Height"'; lamp = lambda low_: "".join(f'                <light node="{n}" groupIndex="{k}"/>\n' for n, k in [*LIGHT.items(), *GLOW.items()] if k not in ROOMS and n.startswith(("lowLight", "glowLow")) == low_)
PAIRS = {}; [PAIRS.setdefault("front" if n.startswith("front") else n, []).append(n) for n in DOORS]
moves = "".join(f'        <animatedObject saveId="head{k[0].upper() + k[1:]}">\n            <animation duration="1.2">' + "".join(f'<part node="{n}"><keyFrame time="0" translation="{j(DOORS[n][0])}"/><keyFrame time="1.2" translation="{j(np.add(DOORS[n][0], DOORS[n][3]))}"/></part>' if isinstance(DOORS[n][3], tuple) else f'<part node="{n}"><keyFrame time="0" rotation="0 0 0"/><keyFrame time="1.2" rotation="0 {DOORS[n][3]} 0"/></part>' for n in v) + f'</animation>\n            <controls triggerNode="{k}Trigger" posAction="ACTIVATE_HANDTOOL" posText="action_openGate" negText="action_closeGate"/>\n        </animatedObject>\n' for k, v in PAIRS.items())
choices = "".join(f'    <{k}Configurations title="{title}">\n' + "".join(f'        <{k}Configuration name="{n}" color="{lin(c)}" saveId="{k}{i}"' + (' isDefault="true"' if i == 1 else "") + "/>\n" for i, (n, c) in enumerate(C, 1)) + f"    </{k}Configurations>\n" for k, title, _, _, C in CHOICES)
surfaces = {"yardCladding": ["clad"] + [n + "Paint" for n in DOORS if "clad" in DOORS[n][1]], "yardBase": ["base"], "yardTimber": ["timber"]}
choices += "    <yardColour>\n" + "".join(f'        <face node="{n}" kind="{k}" hasNormal="{str(bumps).lower()}" pictures="{" ".join(pics)}"/>\n' for k, _, pics, bumps, _ in CHOICES for n in surfaces[k]) + '        <face node="recess" kind="yardCladding" hasNormal="false" pictures="yardEntrance_1 yardEntrance_2 yardEntrance_3"/>\n' + "    </yardColour>\n"

pieces = [(k, x, .010 + (h[0] if h else 0), z, t) for k, x, z, t, *h in g["FURN"]]; price = lambda k: int(re.search(r"<price>(\d+)", open(f"{FURNITURE}xml/{k}.xml", encoding="utf-8").read())[1]); inside = -(-sum(price(q[0]) for q in pieces) // 500) * 500
SHOW = ' forShow="true"'      # one wardrobe prompt in the boot room is enough
items = "".join(f'        <item filename="xml/{k}.xml" translation="{j((x, y, z))}" turn="{t}"{SHOW if k == "coatStand" or (k == "lockers" and x != -9.35) else ""}/>\n' for k, x, y, z, t in pieces)
bx, by, bz = P["PICS"][1][1:4]; faces = "".join(f'        <face shape="{a}" show="{b}" translation="{j((bx, by, bz))}" rotation="0 0 0" scale="0.5 0.5 1"/>\n' for a, b in (("generic", "generic"), ("logo", "player")))
AUTOXML = "    <yardAutoLights>\n" + "".join(f'        <room from="{j((x0, -.2, z0))}" to="{j((x1, 2.8, z1))}">' + "".join(f'<{"low" if n.startswith(("lowLight", "glowLow")) else "high"} node="{n}"/>' for n, i in [*LIGHT.items(), *GLOW.items()] if i == k) + "</room>\n" for k, (x0, x1, z0, z1) in ROOMS.items()) + "    </yardAutoLights>\n"
settings = f"""<?xml version="1.0" encoding="utf-8"?>
<placeable type="yardFurnished">
    <storeData>
        <name>Modern head office</name>
        <functions><function>A modern head office, 24 x 12 m, with a tall glazed entrance: reception open to the timber roof, with a spiral staircase to a lookout over the yard, operations office, boardroom, manager's office, staff canteen, boot room and two toilets. Customise: with its furniture or empty, and the colours of the cladding, base and entrance.</function></functions>
        <image>images/{KEY}.dds</image>
        <price>{PRICE}</price>
        <dailyUpkeep>28</dailyUpkeep>
        <lifetime>1000</lifetime>
        <rotation>0</rotation>
        <brand>NONE</brand>
        <species>PLACEABLE</species>
        <category>misc</category>
        <canBeSold>true</canBeSold>
        <showInStore>true</showInStore>
        <brush><type>placeable</type><category>buildings</category><tab>contractorsYard</tab></brush>
    </storeData>
    <yardFurnitureConfigurations title="Furniture">
        <yardFurnitureConfiguration name="Furnished" price="{inside}" saveId="yardFurnished" isDefault="true"/>
        <yardFurnitureConfiguration name="Empty" saveId="yardEmpty"/>
    </yardFurnitureConfigurations>
{choices}    <base>
        <filename>i3d/{KEY}.i3d</filename>
        <canBeDeleted>true</canBeDeleted>
    </base>
    <placement useRandomYRotation="false" useManualYRotation="true">
        <testAreas><testArea startNode="testHouseStart" endNode="testHouseEnd"/><testArea startNode="testPorchStart" endNode="testPorchEnd"/></testAreas>
    </placement>
    <clearAreas><clearArea {area("clear")}/></clearAreas>
    <leveling requireLeveling="true" maxSmoothDistance="5" maxSlope="75" maxEdgeAngle="30">
        <levelAreas><levelArea {area("level")} groundType="concrete"/></levelAreas>
    </leveling>
    <indoorAreas><indoorArea {area("indoor")}/></indoorAreas>
    <tipOcclusionUpdateAreas><tipOcclusionUpdateArea startNode="updateStart" endNode="updateEnd"/></tipOcclusionUpdateAreas>
    <ai><updateAreas><updateArea startNode="updateStart" endNode="updateEnd"/></updateAreas></ai>
    <lights>
        <group triggerNode="receptionLights"/>
        <group triggerNode="operationsLights"/>
        <group triggerNode="roomsLights"/>
        <group triggerNode="staffLights"/>
        <group activateTime="18:00" deactivateTime="07:00"/>
        <realLights>
            <low>
{lamp(True)}            </low>
            <high>
{lamp(False)}            </high>
        </realLights>
    </lights>
    <animatedObjects>
{moves}    </animatedObjects>
    <yardPrompts lights="reception lights|office lights|boardroom and manager's office lights|canteen and boot room lights"/>
{AUTOXML}    <yardLogo root="itemRoot">
{faces}    </yardLogo>
    <yardAward root="itemRoot" translation="{j((*P["PICS"][0][1:3], P["PICS"][0][3]))}" rotation="0 0 0">
        <line text="{{firm}}" height="0.018" size="0.3400" width="4.6" materialNode="signWhite"/>
    </yardAward>
    <yardFurniture>
{items}    </yardFurniture>
    <i3dMappings>
{"".join(f'        <i3dMapping id="{a}" node="{b}"/>' + chr(10) for a, b in ids)}    </i3dMappings>
</placeable>
"""
open(YARD + f"xml/{KEY}.xml", "w", encoding="utf-8", newline="\n").write(settings)
m = open(YARD + "modDesc.xml", encoding="utf-8").read(); line = f'        <storeItem xmlFilename="xml/{KEY}.xml"/>\n'
if line not in m: m = m.replace("    <storeItems>\n", "    <storeItems>\n" + line)
m = re.sub(r"<version>.*?</version>", f"<version>{VERSION}</version>", m, count=1)
if "a modern head office" not in m: m = m.replace("a stone farmhouse office,", "a modern head office, a stone farmhouse office,", 1)
open(YARD + "modDesc.xml", "w", encoding="utf-8", newline="\n").write(m)
print(KEY, "triangles", sum(len(q.T) for q in M.values()) + sum(len(q.T) for d_ in DOORS.values() for q in d_[1].values()), "| solid", len(SOLID), "+", len(WEDGES), "| doors", len(DOORS), "| lights", len(LIGHT), "| pieces", len(pieces), "| empty", PRICE, "furnished", PRICE + inside, "| lamps", len(LAMPS), "| parts", VIS)

# ---------- the colour script learns the new choices, and to take a choice's pictures by name ----------
p = YARD + "scripts/PlaceableYardColour.lua"; s = open(p, encoding="utf-8").read()
if "yardCladding" not in s:
    for a, b in (('{ { name = "yardWalls", title = "Outside walls" } }', '{\n    { name = "yardWalls", title = "Outside walls" },\n' + "".join(f'    {{ name = "{k}", title = "{title}" }},\n' for k, title, *_ in CHOICES) + "}"),
                 ('    schema:register(XMLValueType.BOOL, basePath .. ".yardColour.face(?)#hasNormal"', '    schema:register(XMLValueType.STRING, basePath .. ".yardColour.face(?)#pictures", "Names of the pictures in images/colour, one for each choice, if they are not called after the choice")\n    schema:register(XMLValueType.BOOL, basePath .. ".yardColour.face(?)#hasNormal"'),
                 ('            local filename = Utils.getFilename("images/colour/" .. kind .. "_" .. index .. ".dds", self.baseDirectory)', '            local picture = kind .. "_" .. index\n            local pictures = self.xmlFile:getValue(key .. "#pictures")\n            if pictures ~= nil then\n                picture = string.split(pictures, " ")[index] or picture\n            end\n            local filename = Utils.getFilename("images/colour/" .. picture .. ".dds", self.baseDirectory)'),
                 ('Utils.getFilename("images/colour/" .. kind .. "_" .. index .. "_normal.dds"', 'Utils.getFilename("images/colour/" .. picture .. "_normal.dds"')): assert s.count(a) == 1, a; s = s.replace(a, b)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
