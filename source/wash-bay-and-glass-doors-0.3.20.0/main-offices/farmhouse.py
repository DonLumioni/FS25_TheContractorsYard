"""Adds the stone farmhouse office to a finished Contractors Yard folder.
Arguments: that folder (changed in place), the Furniture mod's folder (for the oak picture and the prices)."""
import io, math, os, re, sys
YARD, FURNITURE = (os.path.abspath(p) + "/" for p in sys.argv[1:3]); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy, shapes
from PIL import Image
g = shapes.load(); P = {k: g[k] for k in "TH HW DX DOOR ARCHES STAIR FURN UPFURN HEARTH CAN M GAMEDOORS LIGHTS PICS".split()}
KEY, VERSION, PRICE = "stoneFarmhouse", "0.3.5.0", 110000
j = lambda v: " ".join(f"{x:.4f}".rstrip("0").rstrip(".") if abs(x) > 5e-5 else "0" for x in v); lin = lambda c: " ".join(f"{(v / 255) ** 2.2:.4f}" for v in c)

# ---------- what everything is made of ----------
LOOK = {"sand": "sand", "smooth": "ashlar", "ashlar": "ashlar", "flags": "ashlar", "slate": "slate", "oak": "beam", "beam": "beam", "iron": "iron", "galv": "iron", "plaster": "plaster", "liner": "plaster", "floor": "floor", "timber": "larch", "concrete": None}
PAL = {"plaster": ((232, 229, 221), 0, .9), "white": ((240, 239, 234), 0, .5), "frame": ((38, 41, 44), .3, .4), "roofing": ((62, 62, 62), .2, .6), "iron": ((30, 30, 31), .5, .6), "green": ((44, 72, 54), 0, .5), "tile": ((150, 154, 152), 0, .55), "lamp": ((255, 244, 224), 0, .4), "rooflight": ((214, 226, 230), 0, .15), "pot": ((168, 92, 60), 0, .8), "gilt": ((222, 176, 84), 1, .25), "brass": ((176, 138, 72), .8, .35)}
TEX = {"sand": ("images/art/farmStone.dds", "images/art/farmStone_normal.dds", .08), "ashlar": ("images/art/farmAshlar.dds", None, .10), "slate": ("images/art/farmSlate.dds", "images/art/farmSlate_normal.dds", .12), "beam": ("images/art/farmOak.dds", None, .30),
       "floor": ("images/art/officePlanks.dds", None, .45), "larch": ("images/colour/yardWalls_3.dds", "images/colour/yardWalls_3_normal.dds", .2), "glass": ("images/art/cabGlass.dds", None, .9)}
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
    if look == "beam":                           # the grain runs along the timber
        e = [np.subtract(b, a) for a, b in zip(pts, pts[1:] + pts[:1])]; e = max(e, key=np.linalg.norm); u = e / np.linalg.norm(e); v = np.cross(n, u); uv = [(np.dot(p, u) / 1.4, np.dot(p, v) / 1.4) for p in pts]
    q = parts.setdefault(look, Part()); q.face(pts, uv, n)
    if both: q.face([tuple(np.subtract(p, n * .001)) for p in pts[::-1]], uv[::-1], -n)      # a thin sheet: its other side, a millimetre behind
M, LAMPS = {}, []
for mesh in {id(q): q for q in P["M"].values()}.values():
    name = P["CAN"][id(mesh)]; F = [([(mesh.v[i][0], mesh.v[i][2], -mesh.v[i][1]) for i in f], [mesh.uv[i] for i in f], d) for f, d in zip(mesh.f, mesh.d)]
    for pts, uv, both in F: put_face(M, name, pts, uv, both)
    if name == "lamp": LAMPS = [(p, normal(p)) for p, _, _ in F if normal(p) is not None]
for o in bpy.data.objects:                       # chimney pots
    for f in o.data.polygons:
        W = [o.matrix_world @ o.data.vertices[i].co if o.matrix_world.translation.length else o.data.vertices[i].co + o.location for i in f.vertices]; pts = [(w[0], w[2], -w[1]) for w in W]
        put_face(M, "pot", pts, [(0, 0)] * len(pts), False)
x, y, w, h = -4.26, 2.785, 1.90, .29; zb = P["HW"] + .031     # a gilt line round the name board
for a, b, c, d in ((-w / 2 + .02, w / 2 - .02, h / 2 - .028, h / 2 - .02), (-w / 2 + .02, w / 2 - .02, -h / 2 + .02, -h / 2 + .028), (-w / 2 + .02, -w / 2 + .028, -h / 2 + .028, h / 2 - .028), (w / 2 - .028, w / 2 - .02, -h / 2 + .028, h / 2 - .028)):
    put_face(M, "gilt", [(x + a, y + c, zb), (x + b, y + c, zb), (x + b, y + d, zb), (x + a, y + d, zb)], [(0, 0)] * 4, False)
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
for sx, sy, sz, turn in ((-5.44, 1.20, 3.70, "z"), (-2.94, 1.20, 2.64, "x"), (-9.14, 4.20, 2.00, "x")):       # light switches: hall, main office, games room
    for r, a, q in ((.045, .010, "white"), (.02, .016, "plaster")):
        lo, hi = ((sx - r, sy - r * 1.5, sz - a), (sx + r, sy + r * 1.5, sz)) if turn == "z" else ((sx, sy - r * 1.5, sz - r), (sx + a, sy + r * 1.5, sz + r)); cuboid(M.setdefault(q, Part()), lo, hi)

for x0, x1, z, y in ((-9.14, -3.24, 3.70, 5.0), (-2.94, 4.24, 3.20, 3.1)):      # plaster from the top of the walls up to the rafters
    for s in (-1, 1): cuboid(M["plaster"], (x0, y, s * z), (x1, y + .26 if y > 4 else y + .25, s * (z + .02)))

# ---------- what the player walks into ----------
SOLID, WEDGES = [], []                           # boxes, and pieces with sloping sides: (outline, axis, from, to)
def wall(al, c0, c1, a, b, y0, y1, doors=()):
    at = lambda p, q, u, v: SOLID.append(((p, u, c0), (q, v, c1)) if al == "x" else ((c0, u, p), (c1, v, q))); x = a
    for s, e, head in sorted(doors) + [(b, b, 0)]:
        if s - x > .001: at(x, s, y0, y1)
        if e > s: at(s, e, head, y1)
        x = e
E0, E1, X1 = -9.44, -2.94, 9.20; TAN = math.tan(math.radians(35)); d = P["DOOR"]
wall("x", 3.70, 4.00, E0, E1, -.3, 5.1, [(*d, 2.15)]); wall("x", -4.00, -3.70, E0, E1, -.3, 5.1, [(-5.0, -3.94, 2.15)]); wall("z", E0, E0 + .3, -3.7, 3.7, -.3, 5.1); wall("z", E1 - .3, E1, -3.7, 3.7, -.3, 5.1, [(1.4, 2.46, 2.15)])
wall("x", 3.20, 3.50, E1, X1, -.3, 3.2); wall("x", -3.50, -3.20, E1, X1, -.3, 3.2); wall("z", X1 - .3, X1, -3.2, 3.2, -.3, 3.2)
for al, m, a, b, _, ds in g["INHOUSE"]: wall(al, m - .06, m + .06, a, b, 0, 2.70, [(*q, 2.16) for q in ds])
for al, m, a, b, _, ds in g["INEXT"]: wall(al, m - .06, m + .06, a, b, 0, 3.15, [(*q, 2.16) for q in ds]); WEDGES.append(([(-3.2, 3.15), (3.2, 3.15), (0, 5.4)], "x", m - .06, m + .06))
SOLID += [((E0 + .3, -.3, -3.7), (E1 - .3, .010, 3.7)), ((E1, -.3, -3.2), (X1 - .3, .010, 3.2)), ((d[0], -.3, 3.7), (d[1], .010, 4.0)), ((-5.0, -.3, -4.0), (-3.94, .010, -3.7)), ((E1 - .3, -.3, 1.4), (E1, .010, 2.46)), ((g["DX"] - .85, -.3, 4.0), (g["DX"] + .85, .010, 4.9)), ((-5.3, -.3, -4.9), (-3.64, .010, -4.0)), ((4.36, 3.0, -3.2), (8.90, 3.1, 3.2))]
S_ = P["STAIR"]; z0, z1 = .72, 1.70; a, b = E0 + .3, E1 - .3; run = (S_["x0"] - S_["x1"]) / (S_["n"] - 1)
FIRST = [((a, 2.70, -3.7), (b, 3.0, z0)), ((a, 2.70, z1), (b, 3.0, 3.7)), ((a, 2.70, z0), (S_["x1"], 3.0, z1)), ((S_["x0"] + .03, 2.70, z0), (b, 3.0, z1))]; SOLID += FIRST
rail = S_["x0"] + .06; RAILS = [((S_["x1"], 3.0, .67), (rail, 3.94, .73)), ((S_["x1"], 3.0, 1.69), (rail, 3.94, 1.75)), ((rail - .03, 3.0, .67), (rail + .03, 3.94, 1.75))]; SOLID += RAILS
foot = S_["x0"] + run; WEDGES.append(([(foot, .005), (foot, -.2), (S_["x1"], -.2), (S_["x1"], 3.0)], "z", .76, 1.66))                              # the stairs, as a slope over the noses of the steps
WEDGES.append(([(S_["x0"], .1), (S_["x0"], 1.12), (-6.97, 2.95), (-6.97, 2.0)], "z", 1.60, 1.66))                                            # the banister
H = P["HEARTH"]; hx, wx, hf, op, hd = H["x"], H["wall"], H["half"], H["open"], H["head"]
SOLID += [((wx, 0, -hf), (hx, 5, -op)), ((wx, 0, op), (hx, 5, hf)), ((wx, hd, -op), (hx, 5, op))]
for x0, x1, half, eaves, o in ((E0 - .1, E1 + .1, 4.0, 5.0, .28), (E1, X1 + .12, 3.5, 3.1, .16)):                                               # roofs and gables
    r = eaves + half * TAN; e = half + o; ye = eaves - o * TAN
    for s in (-1, 1): WEDGES.append(([(0, r), (0, r + .2), (s * e, ye + .2), (s * e, ye)], "x", x0, x1))
    for g0, g1 in (((E0, E0 + .3), (E1 - .3, E1)) if x0 < -9 else ((X1 - .3, X1),)): WEDGES.append(([(-half, eaves), (half, eaves), (0, r)], "x", g0, g1))
SOLID += [((c - .42, 7, -.42), (c + .42, 9.0, .42)) for c in (E1 - .47, E0 + .47)] + [((g["DX"] - .92, 2.42, 4.0), (g["DX"] + .92, 2.75, 4.85))]
def solids(boxes, wedges=()):
    q = Part(); [cuboid(q, *b) for b in boxes]
    for line, ax, c0, c1 in wedges:
        at = (lambda p, c: (p[0], p[1], c)) if ax == "z" else (lambda p, c: (c, p[1], p[0])); mid = np.mean([at(p, c) for p in line for c in (c0, c1)], 0)
        for pts in [[at(p, c0) for p in line], [at(p, c1) for p in line]] + [[at(p, c0), at(p, c1), at(r_, c1), at(r_, c0)] for p, r_ in zip(line, line[1:] + line[:1])]:
            n = normal(pts); out = n @ (np.mean(pts, 0) - mid) > 0; q.face(pts if out else pts[::-1], [(0, 0)] * len(pts), n if out else -n)
    return q

# ---------- lamps: 1 downstairs, 2 extension, 3 games room, 4 outside, by the clock ----------
def lampgroup(lo, hi):
    x, y, z = (lo + hi) / 2
    return 5 if y < 2.8 and x < -7.06 and z > 1.74 and z < 3.8 else 4 if z > 4 or z < -4 or (x > E1 and z > 3.5) else 3 if y > 3.2 else 1 if x < E1 else 2
SPOTS = {1: [(-5.0, 2.55, 2.4), (-7.5, 2.55, -1.6), (-4.4, 2.55, -1.7)], 2: [(-1.2, 2.75, -1.8), (.2, 2.75, 1.7), (2.8, 2.75, -.3), (6.6, 2.85, 1.5), (6.6, 2.85, -1.7)], 3: [(-6.2, 4.68, -1.45), (-5.6, 4.86, 2.5)], 4: [(g["DX"], 2.36, 4.75), (1.955, 2.0, 3.85), (6.655, 2.0, 3.85), (-3.45, 2.3, -4.5)], 5: [(-8.1, 2.55, 2.5)]}
ROOMS = {5: (-9.2, -7.06, 1.74, 3.8)}; LOWSPOTS = {1: [(-5.0, 2.55, 2.4), (-7.0, 2.55, -1.6)], 2: [(.6, 2.75, 0), (6.6, 2.85, 0)], 3: [(-6.0, 4.7, .2)], 4: [(g["DX"], 2.36, 4.75)], 5: [(-8.1, 2.55, 2.5)]}
REACH = {1: 6, 2: 8, 3: 4.5, 4: 6, 5: 5}; CLIP = {1: 35, 2: 40, 3: 35, 4: 70, 5: 35}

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
body += add("collision", hidden("collision", solids(SOLID, WEDGES), 'static="true" collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff"'))
SOLID.append(((X1 - .3, -.2, 3.2), (X1 + .03, 3.1, 3.53)))
low = [q for q in SOLID if min(q[0][1], q[1][1]) < 2.0]      # neither roof nor first floor, so that things inside can be picked from above
body += add("pickCollision", hidden("pickCollision", solids(low), 'static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001"'))
body += add("tipCollision", hidden("tipCollision", solids([((E0, 0, -4), (E1, 1.6, 4)), ((E1, 0, -3.5), (X1, 1.6, 3.5))]), 'static="true" collisionFilterGroup="0x8" collisionFilterMask="0x1"'))
for name, (o, leaf, box, angle) in DOORS.items(): body += add(name, group(name, seen(leaf, name + "_") + hidden(name + "Collision", solids([box]), 'kinematic="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000"'), o))
TRIG = {}
for name, (o, _, (lo, hi), _) in DOORS.items():
    lo, hi = np.add(o, lo), np.add(o, hi); r = np.full(3, .15); r[2 if hi[0] - lo[0] > hi[2] - lo[2] else 0] = 1.1 if name in ("toiletDoor", "bootRoomDoor") else 1.8; TRIG[name + "Trigger"] = ((lo[0] - r[0], 0, lo[2] - r[2]), (hi[0] + r[0], 2.2, hi[2] + r[2]), ((lo[0] + hi[0]) / 2, 1, (lo[2] + hi[2]) / 2))
TRIG["hallLights"] = ((-5.75, 0, 3.1), (-5.1, 2.2, 3.7), (-5.44, 1, 3.7)); TRIG["officeLights"] = ((-2.94, 0, 2.35), (-1.9, 2.2, 3.2), (-2.94, 1, 2.64)); TRIG["gamesLights"] = ((-9.14, 3.0, .9), (-7.9, 5.2, 2.9), (-9.14, 4, 2.0))
# the game offers the door or switch whose trigger part stands nearest to the player: so each part stands at its own door or switch
for name, (lo, hi, o) in TRIG.items(): body += add(name, hidden(name, solids([(np.subtract(lo, o), np.subtract(hi, o))]), 'static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="0x100000"', o))
AREAS = {"level": (E0 - .9, -4.9, X1 + .9, 6.2), "clear": (E0 - .9, -4.9, X1 + .9, 6.2), "indoorHouse": (E0 + .3, -3.7, E1, 3.7), "indoorOffice": (E1, -3.2, X1 - .3, 3.2)}
for n, (x0, y0, x1, y1) in AREAS.items(): body += add(n + "Start", group(n + "Start", group(n + "Width", t=(x1 - x0, 0, 0)) + group(n + "Height", t=(0, 0, y1 - y0)), (x0, 0, y0)))
BOXES = {"testHouse": ((E0 - .1, 0, -4.1), (6.7, 7.5, 9.0)), "testOffice": ((E1 + .2, 0, -3.6), (X1 - E1 - .1, 5.0, 7.2)), "update": ((E0 - 1, 0, -5), (X1 - E0 + 2, 0, 11.2))}
for n, (o, s) in BOXES.items(): body += add(n + "Start", group(n + "Start", group(n + "End", t=s), o))
LIGHT = {}; lights = ""
for low_, table in ((0, SPOTS), (1, LOWSPOTS)):
    for k, L in table.items():
        for p in L:
            n = ("lowLight" if low_ else "light") + str(sum(q.startswith("low") == bool(low_) for q in LIGHT) + 1); LIGHT[n] = k
            lights += f'<Light name="{n}" nodeId="{node()}" translation="{j(p)}" rotation="-90 0 0" clipDistance="{CLIP[k]}" type="spot" color="1 0.92 0.8" emitDiffuse="true" emitSpecular="true" castShadowMap="false" range="{REACH[k] + 1.5 * low_}" coneAngle="{140 + 10 * low_}" dropOff="3"/>\n'
body += add("lights", group("lights", lights)); GLOW = {}; glows = ""
for low_ in (0, 1):                              # what shines while the lamps are on: a skin just outside each bulb, once for each of the game's two sets of lights
    for k in SPOTS:
        q = Part(); [q.face([tuple(np.add(p_, n_ * .003)) for p_ in pts], [(.5, .5)] * len(pts), n_) for pts, n_ in LAMPS if lampgroup(np.min(pts, 0), np.max(pts, 0)) == k]; n = f"glow{'Low' if low_ else ''}{k}"; GLOW[n] = k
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
T = HERE + "/tex/" if os.path.isdir(HERE + "/tex") else "/tmp/ho/tex/"
for a, b in (("sand", "farmStone"), ("sandN", "farmStone_normal"), ("ashlar", "farmAshlar"), ("slate", "farmSlate"), ("slateN", "farmSlate_normal")): save_dds(Image.open(T + a + ".png"), f"images/art/{b}.dds")
o = np.asarray(Image.open(FURNITURE + "images/oak.dds").convert("RGB"), float); save_dds(Image.fromarray((o * (np.array((118, 84, 54)) / o.mean((0, 1)))).clip(0, 255).astype("uint8")), "images/art/farmOak.dds")
icon = f"{HERE}/icon_{KEY}.png"; (Image.open(icon).convert("RGBA") if os.path.exists(icon) else Image.new("RGBA", (512, 512))).save(YARD + f"images/{KEY}.dds", pixel_format="DXT5")

# ---------- the settings ----------
at = lambda n: f"0>{top.index(n)}"; ids = [("itemRoot", "0>"), ("signGold", f'{at("visual")}|{VIS.index("gilt")}')] + [(n, at(n)) for n in top if n not in ("visual", "collision", "pickCollision", "tipCollision", "lights", "glows")]
for n in AREAS: ids += [(n + "Width", at(n + "Start") + "|0"), (n + "Height", at(n + "Start") + "|1")]
ids += [(n + "End", at(n + "Start") + "|0") for n in BOXES] + [(n, at("lights") + f"|{i}") for i, n in enumerate(LIGHT)] + [(n, at("glows") + f"|{i}") for i, n in enumerate(GLOW)]
area = lambda n: f'startNode="{n}Start" widthNode="{n}Width" heightNode="{n}Height"'; lamp = lambda low_: "".join(f'                <light node="{n}" groupIndex="{k}"/>\n' for n, k in [*LIGHT.items(), *GLOW.items()] if k not in ROOMS and n.startswith(("lowLight", "glowLow")) == low_)
moves = "".join(f'        <animatedObject saveId="farm{n[0].upper() + n[1:]}">\n            <animation duration="1.2"><part node="{n}"><keyFrame time="0" rotation="0 0 0"/><keyFrame time="1.2" rotation="0 {q[3]} 0"/></part></animation>\n            <controls triggerNode="{n}Trigger" posAction="ACTIVATE_HANDTOOL" posText="action_openGate" negText="action_closeGate"/>\n        </animatedObject>\n' for n, q in DOORS.items())

pieces = [(k, x, .010 + (h[0] if h else 0), z, t) for k, x, z, t, *h in g["FURN"]]; price = lambda k: int(re.search(r"<price>(\d+)", open(f"{FURNITURE}xml/{k}.xml", encoding="utf-8").read())[1]); inside = -(-sum(price(q[0]) for q in pieces) // 500) * 500
SHOW = ' forShow="true"'      # the lockers are the only wardrobe in the boot room
items = "".join(f'        <item filename="xml/{k}.xml" translation="{j((x, y, z))}" turn="{t}"{SHOW if k == "coatStand" else ""}/>\n' for k, x, y, z, t in pieces)
bx, by, bz = P["PICS"][1][1:4]; faces = "".join(f'        <face shape="{a}" show="{b}" translation="{j((bx, by, bz))}" rotation="0 0 0" scale="0.5 0.5 1"/>\n' for a, b in (("generic", "generic"), ("logo", "player")))
AUTOXML = "    <yardAutoLights>\n" + "".join(f'        <room from="{j((x0, -.2, z0))}" to="{j((x1, 2.6, z1))}">' + "".join(f'<{"low" if n.startswith(("lowLight", "glowLow")) else "high"} node="{n}"/>' for n, i in [*LIGHT.items(), *GLOW.items()] if i == k) + "</room>\n" for k, (x0, x1, z0, z1) in ROOMS.items()) + "    </yardAutoLights>\n"
settings = f"""<?xml version="1.0" encoding="utf-8"?>
<placeable type="yardFurnished">
    <storeData>
        <name>Stone farmhouse office</name>
        <functions><function>An old two-storey farmhouse, 18.6 x 8 m, with an arched extension: main office with a fireplace, manager's office, kitchen, boot room, toilet, and a games room up the stairs. Customise: with its furniture or empty.</function></functions>
        <image>images/{KEY}.dds</image>
        <price>{PRICE}</price>
        <dailyUpkeep>18</dailyUpkeep>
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
    <base>
        <filename>i3d/{KEY}.i3d</filename>
        <canBeDeleted>true</canBeDeleted>
    </base>
    <placement useRandomYRotation="false" useManualYRotation="true">
        <testAreas><testArea startNode="testHouseStart" endNode="testHouseEnd"/><testArea startNode="testOfficeStart" endNode="testOfficeEnd"/></testAreas>
    </placement>
    <clearAreas><clearArea {area("clear")}/></clearAreas>
    <leveling requireLeveling="true" maxSmoothDistance="5" maxSlope="75" maxEdgeAngle="30">
        <levelAreas><levelArea {area("level")} groundType="concrete"/></levelAreas>
    </leveling>
    <indoorAreas><indoorArea {area("indoorHouse")}/><indoorArea {area("indoorOffice")}/></indoorAreas>
    <tipOcclusionUpdateAreas><tipOcclusionUpdateArea startNode="updateStart" endNode="updateEnd"/></tipOcclusionUpdateAreas>
    <ai><updateAreas><updateArea startNode="updateStart" endNode="updateEnd"/></updateAreas></ai>
    <lights>
        <group triggerNode="hallLights"/>
        <group triggerNode="officeLights"/>
        <group triggerNode="gamesLights"/>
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
    <yardPrompts lights="downstairs lights|office lights|games room lights"/>
{AUTOXML}    <yardLogo root="itemRoot">
{faces}    </yardLogo>
    <yardAward root="itemRoot" translation="-4.26 2.785 {j((zb + .001,))}" rotation="0 0 0">
        <line text="{{firm}}" height="0.010" size="0.1500" width="1.72" materialNode="signGold"/>
    </yardAward>
    <yardFurniture storeys="2">
{items}    </yardFurniture>
    <i3dMappings>
{"".join(f'        <i3dMapping id="{a}" node="{b}"/>' + chr(10) for a, b in ids)}    </i3dMappings>
</placeable>
"""
open(YARD + f"xml/{KEY}.xml", "w", encoding="utf-8", newline="\n").write(settings)
m = open(YARD + "modDesc.xml", encoding="utf-8").read(); line = f'        <storeItem xmlFilename="xml/{KEY}.xml"/>\n'
if line not in m: m = m.replace("    <storeItems>\n", "    <storeItems>\n" + line)
m = re.sub(r"<version>.*?</version>", f"<version>{VERSION}</version>", m, count=1).replace("offices, a chill-out building", "a stone farmhouse office, offices, a chill-out building", 1) if "stone farmhouse office" not in m else m
open(YARD + "modDesc.xml", "w", encoding="utf-8", newline="\n").write(m)
print(KEY, "triangles", sum(len(q.T) for q in M.values()) + sum(len(q.T) for d_ in DOORS.values() for q in d_[1].values()), "| solid", len(SOLID), "+", len(WEDGES), "| doors", len(DOORS), "| lights", len(LIGHT), "| pieces", len(pieces), "| empty", PRICE, "furnished", PRICE + inside, "| lamps", len(LAMPS), "| parts", VIS)
