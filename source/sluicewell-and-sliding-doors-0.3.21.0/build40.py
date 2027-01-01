"""Builds a workshop or warehouse of the Yard for the game. Arguments: which (see plans40.py), the Yard's folder (changed in place), the Furniture mod's folder."""
import io, math, os, re, sys
KEY = sys.argv[1]; YARD, FURNITURE = (os.path.abspath(p) + "/" for p in sys.argv[2:4]); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); VERSION = os.environ.get("YVER", "0.4.0.0")
import numpy as np, draw40; from PIL import Image
ns = {}; exec(open(HERE + "/plans40.py").read(), ns); PLAN = ns["P"][KEY]; MODERN = PLAN["modern"]; L, W, F = PLAN["size"]; g = draw40.load(KEY, MODERN, ns["COMMON"] + PLAN["plan"]); b = g["b"]; get = lambda k, d=None: g.get(k, d)
j = lambda v: " ".join(f"{x:.4f}".rstrip("0").rstrip(".") if abs(x) > 5e-5 else "0" for x in v); lin = lambda c: " ".join(f"{(v / 255) ** 2.2:.4f}" for v in c)

# ---------- what everything is made of ----------
SRC = open(draw40.SRC + "/kit.py").read() + open(draw40.SRC + "/detail.py").read()
PAL = {k: ((int(r_), int(g_), int(b_)), min(.9, float(me or 0) * 1.4), float(ro)) for k, r_, g_, b_, ro, me in re.findall(r'(\w+)=mat\("\w+", \((\d+), (\d+), (\d+)\), ([\d.]+)(?:, ([\d.]+))?', SRC)}
PAL.update(orange=((236, 98, 18), 0, .45), lamp=((255, 244, 224), 0, .4), scr=((38, 66, 54), 0, .3), rooflight=((196, 208, 206), 0, .35), shut=((118, 124, 126), .6, .5), steel=((40, 68, 51), 0, .5))
C = "images/colour/"; A = "images/art/"
# picture, bumps, shine, metres one picture covers
TEX = {"green": (C + "yardCladding_1", None, .4, 1), "brick": (C + "yardWalls_1", C + "yardWalls_1_normal", .08, 1), "sand": (A + "farmStone", A + "farmStone_normal", .06, 1), "ashlar": (A + "farmAshlar", None, .06, 1), "slate": (A + "farmSlate", A + "farmSlate_normal", .12, 1), "oak": (A + "farmOak", None, .15, 1.4),
       "wood": (C + "yardWalls_3", C + "yardWalls_3_normal", .2, 1), "planks": (A + "yardPlanks", C + "yardWalls_3_normal", .12, 1), "boards": (A + "yardBoards", C + "yardWalls_3_normal", .08, 1), "tar": (A + "yardTar", C + "yardWalls_3_normal", .08, 1), "larch": (A + "yardBoards", C + "yardWalls_3_normal", .08, 1),
       "slab": (A + "yardFloor", None, .3, 4), "concrete": (A + "yardFloor", None, .12, 4), "flag": (A + "yardFlags", A + "yardFlags_normal", .16, 4), "floorw": (A + "officePlanks", None, .25, 2), "liner": (A + "yardLiner", None, .15, 4), "wallw": (A + "yardLiner", None, .15, 4), "plaster": (A + "yardLiner", None, .1, 4), "white": (A + "yardLiner", None, .2, 4), "galvo": (A + "yardGalvanised", None, .45, 3), "galv": (A + "yardGalvanised", None, .5, 3), "tin": (A + "yardRust", None, .1, 3), "glass": (A + "cabGlass", None, .9, 1), "fire": (A + "yardFire", None, .1, 1)}
PAL.update(leaf=((70, 104, 42), 0, .7), leafd=((48, 78, 34), 0, .75), soil=((52, 38, 27), 0, .95), pink=((206, 72, 122), 0, .7), violet=((112, 74, 168), 0, .7), cream=((240, 232, 206), 0, .7), sunny=((236, 182, 44), 0, .7), cap=((176, 138, 72), .8, .35), binGreen=((44, 82, 50), 0, .55), binGrey=((62, 65, 68), 0, .55), binLid=((30, 32, 33), 0, .5), tyre=((22, 22, 23), 0, .85))
TEX.update(bark=(A + "yardBark", A + "yardBark_normal", .05, 1), logEnd=(A + "yardLogEnd", None, .06, 1), splitWood=(A + "yardSplit", None, .08, 1))
CHOICES = [("yardCladding", "Cladding", "green", ["yardCladding_1", "yardCladding_2", "yardCladding_3"], False, [("Green", (38, 62, 48)), ("Anthracite", (52, 57, 61)), ("Galvanised grey", (168, 173, 176))]),
           ("yardBase", "Base of the walls", "brick", ["yardWalls_1", "yardWalls_2", "yardWalls_7"], True, [("Red brick", (150, 74, 52)), ("Buff brick", (196, 164, 116)), ("Natural stone", (164, 154, 134))])] if MODERN else []
SIGNS = {}
def look(m):
    if m == "steel" and MODERN: return "green"
    if m.startswith("s_"): TEX[m] = (A + "yard" + m[2:].capitalize() + "Sign", None, .15, 1); SIGNS[m] = TEX[m][0]
    elif m not in TEX and m not in PAL: raise SystemExit("no look for " + m)
    return m

# ---------- the shapes ----------
class Part:
    def __init__(s): s.V, s.T = [], []
    def face(s, pts, uv, n):
        k = len(s.V); s.V += [(tuple(map(float, p)), tuple(n), tuple(map(float, t))) for p, t in zip(pts, uv)]; s.T += [(k + a, k + c, k + d) for a, c, d in cut(pts, n)]
def cut(pts, n):
    """Triangles of a flat outline, hollow ones too."""
    P = [np.array(p, float) for p in pts]; I = list(range(len(P))); out = []; turn = lambda a, c, d: np.cross(P[c] - P[a], P[d] - P[a]) @ n
    if all(turn(0, i, i + 1) > 0 for i in range(1, len(P) - 1)): return [(0, i, i + 1) for i in range(1, len(P) - 1)]
    while len(I) > 3:
        for q in range(len(I)):
            a, c, d = I[q - 1], I[q], I[(q + 1) % len(I)]
            if turn(a, c, d) > 1e-10 and not any(turn(a, c, e) > -1e-10 and turn(c, d, e) > -1e-10 and turn(d, a, e) > -1e-10 for e in I if e not in (a, c, d)): out.append((a, c, d)); I.pop(q); break
        else:
            q = min(range(len(I)), key=lambda q: abs(turn(I[q - 1], I[q], I[(q + 1) % len(I)]))); I.pop(q)       # points in one line
    if len(I) == 3 and turn(*I) > 1e-10: out.append(tuple(I))
    return out
def normal(pts):
    P = np.array(pts, float); n = np.zeros(3)
    for i in range(1, len(P) - 1): n += np.cross(P[i] - P[0], P[i + 1] - P[0])
    d = np.linalg.norm(n); return n / d if d > 1e-9 else None
def tidy(q):
    """No points without a triangle."""
    use = sorted({i for t in q.T for i in t}); to = {a: i for i, a in enumerate(use)}; q.V = [q.V[i] for i in use]; q.T = [tuple(to[i] for i in t) for t in q.T]; return q
GRAIN = {"oak"}; FLAT = {"slab", "concrete", "liner", "wallw", "plaster", "white", "galvo", "galv", "tin", "flag"}
def put_face(parts, m, pts, uv, both):
    m = look(m); n = normal(pts)
    if n is None: return
    k = TEX[m][3] if m in TEX else 1
    if m in GRAIN: e = max((np.subtract(c, a) for a, c in zip(pts, pts[1:] + pts[:1])), key=np.linalg.norm); u = e / np.linalg.norm(e); v = np.cross(n, u); uv = [(np.dot(p, u) / k, np.dot(p, v) / k) for p in pts]
    elif m in FLAT: uv = [(a / k, c / k) for a, c in uv]
    q = parts.setdefault(m, Part()); q.face(pts, uv, n)
    if both: q.face([tuple(np.subtract(p, n * .001)) for p in pts[::-1]], uv[::-1], -n)
real = lambda v: (v[0], v[2], -v[1]); M, LAMPFACES = {}, []
for m, q in b.M.items():
    for f, d in zip(q.f, q.d):
        pts = [real(q.v[i]) for i in f]; put_face(M, m, pts, [q.uv[i] for i in f], d)
        if m == "lamp" and normal(pts) is not None: LAMPFACES.append((pts, normal(pts)))
DOORS = {}
for name, d in g["DOORS"].items():
    parts = {}; [put_face(parts, m, pts, uv, both) for m, Q in d["parts"].items() for pts, uv, both in Q]; DOORS[name] = dict(d, parts=parts)
def cuboid(part, lo, hi):
    a, c = np.minimum(lo, hi), np.maximum(lo, hi)
    for ax in range(3):
        u, v = [k for k in range(3) if k != ax]
        for s in (0, 1):
            pts = []
            for p, q in ((0, 0), (1, 0), (1, 1), (0, 1)): e = [0, 0, 0]; e[ax] = (a, c)[s][ax]; e[u] = (a, c)[p][u]; e[v] = (a, c)[q][v]; pts.append(tuple(e))
            n = np.zeros(3); n[ax] = 2 * s - 1; part.face(pts if normal(pts) @ n > 0 else pts[::-1], [(.1, .1)] * 4, n)
SOLID, WEDGES = [(np.minimum(a, c), np.maximum(a, c)) for a, c in g["SOLID"]], g["WEDGES"]; SWITCHES = get("SWITCHES", [])
for _, x, z in SWITCHES: [cuboid(M.setdefault(m, Part()), (x - r_, 1.2 - r_ * 1.5, z - r_), (x + r_, 1.2 + r_ * 1.5, z + r_)) for m, r_ in (("paper", .045),)]
def solids(boxes, wedges=()):
    q = Part(); [cuboid(q, *k) for k in boxes]
    for line, ax, c0, c1 in wedges:
        at = (lambda p, c: (p[0], p[1], c)) if ax == "z" else (lambda p, c: (c, p[1], p[0])); mid = np.mean([at(p, c) for p in line for c in (c0, c1)], 0)
        for pts in [[at(p, c0) for p in line], [at(p, c1) for p in line]] + [[at(p, c0), at(p, c1), at(r_, c1), at(r_, c0)] for p, r_ in zip(line, line[1:] + line[:1])]:
            n = normal(pts); out = n @ (np.mean(pts, 0) - mid) > 0; q.face(pts if out else pts[::-1], [(0, 0)] * len(pts), n if out else -n)
    return tidy(q)

# ---------- lamps: the inside groups each have a switch, the last group goes by the clock ----------
SPOTS = {}
for p, k in g["LIGHTS"]:
    if not any(math.dist(p, q) < .8 for q in SPOTS.setdefault(k, [])): SPOTS[k].append(tuple(map(float, p)))
AUTO = {q[0]: q[1:] for q in get("AUTO", [])}; order = sorted(k for k in SPOTS if k not in AUTO); OUT = len(order); INGROUPS = OUT - 1; order += sorted(AUTO); ROOMS = {i: AUTO[k] for i, k in enumerate(order, 1) if k in AUTO}      # rooms whose light comes on by itself stand after the outside lamps
SPOTS = {i: SPOTS[k] for i, k in enumerate(order, 1)}; assert len(SWITCHES) == INGROUPS, (len(SWITCHES), SPOTS)
LOWSPOTS = {k: v[::max(1, math.ceil(len(v) / 2))] for k, v in SPOTS.items()}; REACH = {k: 8 if k == OUT else max(q[1] for q in v) * 1.5 + 3 for k, v in SPOTS.items()}
def lampgroup(p): return min(((math.dist(p, q), k) for k, v in SPOTS.items() for q in v))[1]

# ---------- the model file ----------
files, mat, nid, sid, shapesxml, top = [], {}, 1, 0, [], []
def f(p):
    if p not in files: files.append(p)
    return files.index(p) + 1
UPS = {}; PITQ = g["PIT"]
for name, q_ in g["UPS"].items(): parts = {}; [put_face(parts, m, pts, uv, both) for m, Q in q_["parts"].items() for pts, uv, both in Q]; UPS[name] = dict(q_, parts=parts)
MOVERS = []
for name, q_ in UPS.items():
    for m_ in q_.get("movers", []): parts = {}; [put_face(parts, m, pts, uv, both) for m, Q in m_["parts"].items() for pts, uv, both in Q]; MOVERS.append(dict(m_, parts=parts, up=name))
used = sorted(set(M) | {n for q in DOORS.values() for n in q["parts"]} | {n for q in [*UPS.values(), *MOVERS] for n in q["parts"]}, key=lambda n: (n == "glass", n)); mats = '<Material name="hiddenMat" materialId="1" diffuseColor="0.0005 0.0005 0.0005 1" specularColor="0.1 1 0"/>\n'
for i, n in enumerate(used, 2):
    mat[n] = i; head = f'<Material name="{n}Mat" materialId="{i}"'
    if n in TEX: t, nm, sp, _ = TEX[n]; t = f("../" + t + ".dds"); mats += head + (' alphaBlending="true"' if n == "glass" else ' emissiveColor="1 1 1 1"' if n == "fire" else "") + f' specularColor="{sp} 1 0"><Texture fileId="{t}"/>' + (f'<Emissivemap fileId="{t}"/>' if n == "fire" else "") + (f'<Normalmap fileId="{f("../" + nm + ".dds")}"/>' if nm else "") + "</Material>\n"
    else: c, me, ro = PAL[n]; mats += head + f' diffuseColor="{lin(c)} 1" specularColor="{max(.05, 1 - ro):.2f} 1 {me:.2f}"/>\n'
mat["glow"] = len(mat) + 2; i = f("../images/art/lampGlow.dds"); mats += f'<Material name="glowMat" materialId="{mat["glow"]}" emissiveColor="1 1 1 1" specularColor="0.05 1 0"><Texture fileId="{i}"/><Emissivemap fileId="{i}"/></Material>\n'
def shape(name, q, tex=False):
    global sid
    tidy(q); sid += 1; J = lambda t: " ".join(f"{x:.5f}" for x in t); r = max(sum(c * c for c in v[0]) ** .5 for v in q.V)
    v = "".join(f'<v p="{J(p)}" n="{J(n)}"' + (f' t0="{J(u)}"' if tex else "") + "/>" for p, n, u in q.V); t = "".join(f'<t vi="{a} {c} {d}"/>' for a, c, d in q.T)
    shapesxml.append(f'<IndexedTriangleSet name="{name}" shapeId="{sid}" bvCenter="0 0 0" bvRadius="{r:.3f}"><Vertices count="{len(q.V)}" normal="true"{" uv0=" + chr(34) + "true" + chr(34) if tex else ""}>{v}</Vertices><Triangles count="{len(q.T)}">{t}</Triangles><Subsets count="1"><Subset firstVertex="0" numVertices="{len(q.V)}" firstIndex="0" numIndices="{3 * len(q.T)}"/></Subsets></IndexedTriangleSet>\n'); return sid
def node(): global nid; nid += 1; return nid
HIDE = 'nonRenderable="true" castsShadows="false" receiveShadows="false" materialIds="1"'
def seen(parts, pre=""): return "".join(f'<Shape name="{pre}{n}" nodeId="{node()}" shapeId="{shape(pre + n, parts[n], n in TEX)}" materialIds="{mat[n]}" castsShadows="{"false" if n == "glass" else "true"}" receiveShadows="true"/>\n' for n in used if n in parts)
def add(name, text): top.append(name); return text
def group(name, inner="", t=None, more=""): return f'<TransformGroup name="{name}" nodeId="{node()}"' + (f' translation="{j(t)}"' if t is not None else "") + more + f">\n{inner}</TransformGroup>\n"
def hidden(name, q, how, t=None): return f'<Shape name="{name}" nodeId="{node()}"' + (f' translation="{j(t)}"' if t is not None else "") + f' shapeId="{shape(name, q)}" {how} {HIDE}/>\n'
body = add("visual", group("visual", seen(M), more=' clipDistance="400"')); VIS = [n for n in used if n in M]
body += add("collision", hidden("collision", solids(SOLID, WEDGES), 'static="true" collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff"'))
body += add("pickCollision", hidden("pickCollision", solids([q for q in SOLID if q[0][1] < 2.0]), 'static="true" collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001"'))
body += add("tipCollision", hidden("tipCollision", solids([((-L / 2, 0, -W / 2), (L / 2, 1.6, W / 2))]), 'static="true" collisionFilterGroup="0x8" collisionFilterMask="0x1"'))
for name, d in DOORS.items(): body += add(name, group(name, seen(d["parts"], name + "_") + (hidden(name + "Collision", solids([d["box"]]), 'kinematic="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000"' if name.startswith("door") else 'kinematic="true" collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff"') if d["box"] else ""), d["o"]))
for name, q in UPS.items():
    lit = q["parts"].pop("lamp", None); inner = seen(q["parts"], name + "_") + (f'<Shape name="{name}_glow" nodeId="{node()}" shapeId="{shape(name + "_glow", lit, True)}" materialIds="{mat["glow"]}" castsShadows="false" receiveShadows="false"/>\n' if lit else "")
    inner += "".join(f'<Light name="{name}Light{i}" nodeId="{node()}" translation="{j(p)}" rotation="-90 0 0" clipDistance="40" type="spot" color="1 0.97 0.92" emitDiffuse="true" emitSpecular="true" castShadowMap="false" range="7" coneAngle="140" dropOff="4"/>\n' for i, p in enumerate(q["lights"], 1))
    body += add(name, group(name, inner))
    if q["solid"]: body += add(name + "Collision", hidden(name + "Collision", solids(q["solid"]), 'static="true" collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff"'))
PATHS, MOVES = {}, {}
def mover(m_, path):
    """One moving part of the equipment with the parts that ride on it."""
    PATHS[m_["name"]] = path; inner = seen(m_["parts"], m_["name"] + "_"); i = sum(n in m_["parts"] for n in used); o = m_["o"]
    for k, (a_, c_, grp, msk) in enumerate(m_["solids"], 1):
        if isinstance(a_, list): sh = solids((), [([(z - o[2], y - o[1]) for z, y in a_], "x", c_[0] - o[0], c_[1] - o[0])])
        else: sh = solids([(np.subtract(a_, o), np.subtract(c_, o))])
        inner += hidden(f'{m_["name"]}Solid{k}', sh, f'kinematic="true" collisionFilterGroup="{grp}" collisionFilterMask="{msk}"'); PATHS[f'{m_["name"]}Solid{k}'] = f"{path}|{i}"; i += 1
    for q in MOVERS:
        if q["parent"] == m_["name"]: inner += mover(q, f"{path}|{i}"); i += 1
    return group(m_["name"], inner, o - next((q["o"] for q in MOVERS if q["name"] == m_["parent"]), np.zeros(3)))
for m_ in MOVERS:
    if not m_["parent"]: MOVES[m_["up"]] = m_["name"]; top.append(m_["name"]); body += mover(m_, f"0>{len(top) - 1}")
if PITQ: c, a_, e_, w_ = PITQ; body += add("pitCover", hidden("pitCover", solids([((c - w_, -.12, a_), (c + w_, .028, e_))]), 'static="true" collisionFilterGroup="0x2" collisionFilterMask="0x30000"'))      # carries machines over the pit; people walk through it
UNITS = {}                                       # doors that move together: both leaves, or a curtain and its bar
for n in DOORS: UNITS.setdefault(re.sub("(Left|Right|Bar)$", "", n), []).append(n)
PLAYER, VEHICLE = "0x100000", "0x10000"; TRIG = {}
for u, names in UNITS.items():
    q = np.array([np.add(DOORS[n]["o"], c) for n in names if DOORS[n]["box"] for c in DOORS[n]["box"]]); lo, hi = q.min(0), q.max(0); ax = 0 if hi[0] - lo[0] > hi[2] - lo[2] else 2; r_ = np.full(3, .3); r_[2 - ax] = 1.7 if u.startswith("door") else 2.6; TRIG[u + "Trigger"] = ((lo[0] - r_[0], 0, lo[2] - r_[2]), (hi[0] + r_[0], 2.2, hi[2] + r_[2]), ((lo[0] + hi[0]) / 2, 1, (lo[2] + hi[2]) / 2), PLAYER)
for i, (_, x, z) in enumerate(SWITCHES, 1): TRIG[f"lights{i}"] = ((x - 1, 0, z - 1), (x + 1, 2.2, z + 1), (x, 1, z), PLAYER)
ZONES = get("ZONES", {}); BAYS = get("BAYS"); ICONS = [k + "Icon" for k in ("lift", "crane") if k in ZONES]
for k in ICONS: body += add(k, group(k, t=(ZONES[k[:-4]][0], .03, ZONES[k[:-4]][1])))
for n, (x, z) in ZONES.items(): TRIG[n + "Player"] = ((x - 1.1, 0, z - 1.1), (x + 1.1, 2.2, z + 1.1), (x, 1, z), PLAYER)
if BAYS:
    for n in ("workshopArea", "salesArea"): TRIG[n] = ((BAYS[0], 0, BAYS[1]), (BAYS[2], 4.5, BAYS[3]), ((BAYS[0] + BAYS[2]) / 2, 0, (BAYS[1] + BAYS[3]) / 2), VEHICLE)
STORE, LOADS, GRID, STAND = get("STORE"), get("LOADS", []), get("GRID"), get("STAND"); FILL = "0x40000000"
def zone(n, x0, x1, z0, z1, h, who, y=0): TRIG[n] = ((x0, y, z0), (x1, h, z1), ((x0 + x1) / 2, y, (z0 + z1) / 2), who)
if STORE: zone("storageArea", *STORE["trigger"], 3, VEHICLE)
if GRID: zone("palletArea", *GRID, 2.6, "0x110000", .1)
for i, q in enumerate(LOADS, 1): zone(f"load{i}Area", *q[1], 5.5, FILL)
# the game offers the door or switch whose trigger part stands nearest to the player: so each part stands at its own door or switch
for name, (lo, hi, o, who) in TRIG.items(): body += add(name, hidden(name, solids([(np.subtract(lo, o), np.subtract(hi, o))]), f'static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="{who}"', o))
x0, z0, x1, z1 = get("GROUND", (-L / 2 - 1, -W / 2 - 1, L / 2 + 1, W / 2 + 5)); AREAS = {"level": (x0, z0, x1, z1), "clear": (x0, z0, x1, z1), "indoor": (-L / 2 + .3, -W / 2 + .3, L / 2 - .3, W / 2 - .3)}
for n, (a0, c0, a1, c1) in AREAS.items(): body += add(n + "Start", group(n + "Start", group(n + "Width", t=(a1 - a0, 0, 0)) + group(n + "Height", t=(0, 0, c1 - c0)), (a0, 0, c0)))
LEVELS = ["level"]; NOT_AREAS = []
if PITQ:                  # the ground is taken down under the pit and stays level all round it, out of sight below the floor
    R, S = 1.15, 2.4; LX = (c - w_ - S, c + w_ + S); LZ = (a_ - S, e_ + S); LX = (max(LX[0], -L / 2 + .15), LX[1]); LZ = (max(LZ[0], -W / 2 + .15), min(LZ[1], W / 2 - .15))
    Q = dict(levelA=(x0, z0, LX[0], z1, 0), levelB=(LX[1], z0, x1, z1, 0), levelC=(LX[0], z0, LX[1], LZ[0], 0), levelD=(LX[0], LZ[1], LX[1], z1, 0), levelPit=(c - w_ - R, a_ - R, c + w_ + R, e_ + R, -2.0), pitFill=(LX[0], LZ[0], LX[1], LZ[1], 0)); LEVELS = list(Q)[:5]
    for n, (a0, c0, a1, c1, y) in Q.items(): AREAS[n] = (a0, c0, a1, c1); body += add(n + "Start", group(n + "Start", group(n + "Width", t=(a1 - a0, 0, 0)) + group(n + "Height", t=(0, 0, c1 - c0)), (a0, y, c0)))
BOXES = {"testHouse": ((-L / 2 - .1, 0, -W / 2 - .1), (L + .2, 5, W + .2)), "update": ((x0, 0, z0), (x1 - x0, 0, z1 - z0)), **get("TESTS", {})}
for n, (o, s) in BOXES.items(): body += add(n + "Start", group(n + "Start", group(n + "End", t=s), o))
DEL = get("DELIVERY")
if DEL: body += add("deliveryPlace", group("deliveryPlace", t=(DEL[0], 0, F + get("AWAY", 6.5))))
BOARDS = g["BOARDS"] if STORE else []; EXTRA = []        # places on the racking, the bins and the spot behind the desk
for i, (o, t, w, dp, *_) in enumerate(BOARDS, 1): body += add(f"board{i}Start", group(f"board{i}Start", group(f"board{i}End", t=(w, 0, dp)), o, f' rotation="0 {t:g} 0"')); EXTRA += [(f"board{i}Start", ""), (f"board{i}End", f"board{i}Start")]
if STORE: q = STORE["spawn"]; body += add("takeStart", group("takeStart", group("takeEnd", t=(q[2] - q[0], 0, q[3] - q[1])), (q[0], .05, q[1]))); EXTRA += [("takeEnd", "takeStart")]
if GRID: q = ((GRID[0] + .2, 0, GRID[2] + .2), (GRID[1] - .2, .16, GRID[3] - .2)); body += add("tipGrid", hidden("tipGrid", solids([q]), f'static="true" collisionFilterGroup="{FILL}" collisionFilterMask="0x0"'))
for i, q in enumerate(LOADS, 1): body += add(f"spout{i}", group(f"spout{i}", t=q[2]))
BINS = get("BINS", [])
if BINS: body += add("bins", group("bins", "".join(group(f"bin{t}") for t, _ in BINS)))
if STAND: body += add("standHere", group("standHere", t=(STAND[0], .03, STAND[1]), more=f' rotation="0 {STAND[2]:g} 0"'))
LIGHT = {}; lights = ""
for low_, table in ((0, SPOTS), (1, LOWSPOTS)):
    for k, v in table.items():
        for p in v: n = ("lowLight" if low_ else "light") + str(sum(q.startswith("low") == bool(low_) for q in LIGHT) + 1); LIGHT[n] = k; lights += f'<Light name="{n}" nodeId="{node()}" translation="{j(p)}" rotation="-90 0 0" clipDistance="{70 if k == OUT else 45}" type="spot" color="1 0.92 0.8" emitDiffuse="true" emitSpecular="true" castShadowMap="false" range="{REACH[k] + 1.5 * low_:.1f}" coneAngle="{140 + 10 * low_}" dropOff="3"/>\n'
body += add("lights", group("lights", lights)); GLOW = {}; glows = ""
for low_ in (0, 1):
    for k in SPOTS:
        q = Part(); [q.face([tuple(np.add(p, n * .003)) for p in pts], [(.5, .5)] * len(pts), n) for pts, n in LAMPFACES if lampgroup(np.mean(pts, 0)) == k]
        if q.V: n = f"glow{'Low' if low_ else ''}{k}"; GLOW[n] = k; glows += f'<Shape name="{n}" nodeId="{node()}" shapeId="{shape(n, q, True)}" materialIds="{mat["glow"]}" castsShadows="false" receiveShadows="false"/>\n'
body += add("glows", group("glows", glows))
txt = f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{KEY}" version="1.6">\n<Files>\n' + "".join(f'<File fileId="{i}" filename="{p}"/>\n' for i, p in enumerate(files, 1)) + f'</Files>\n<Materials>\n{mats}</Materials>\n<Shapes>\n{"".join(shapesxml)}</Shapes>\n<Scene>\n<TransformGroup name="{KEY}" nodeId="1">\n{body}</TransformGroup>\n</Scene>\n</i3D>\n'
for p in (YARD + f"i3d/{KEY}.i3d", f"/tmp/fh/{KEY}_text.i3d"): open(p, "w", encoding="utf-8", newline="").write(txt)
if os.path.exists(YARD + f"i3d/{KEY}.i3d.shapes"): os.remove(YARD + f"i3d/{KEY}.i3d.shapes")

# ---------- pictures ----------
def save_dds(im, p):
    """DXT1 with all its smaller sizes."""
    im = im.convert("RGB"); levels = []; w, h_ = im.size
    while max(w, h_) >= 1: q = io.BytesIO(); im.resize((max(w, 4), max(h_, 4)), Image.LANCZOS).save(q, "DDS", pixel_format="DXT1"); levels.append(q.getvalue()); w, h_ = w // 2, h_ // 2
    h = bytearray(levels[0][:128]); rd = lambda o: int.from_bytes(h[o:o + 4], "little")
    for o, v in ((8, rd(8) | 0x20000), (28, len(levels)), (108, rd(108) | 0x400008)): h[o:o + 4] = v.to_bytes(4, "little")
    open(YARD + p, "wb").write(bytes(h) + b"".join(l[128:] for l in levels))
if not os.path.exists(YARD + A + "yardFire.dds"): exec(open(HERE + "/pictures40.py").read())
for m, p in SIGNS.items(): save_dds(Image.open(f"{draw40.SRC}/sign/{m[2:]}.png").convert("RGB").resize((1024, 256), Image.LANCZOS), p + ".dds")
icon = f"{HERE}/icon_{KEY}.png"; (Image.open(icon).convert("RGBA") if os.path.exists(icon) else Image.new("RGBA", (512, 512))).save(YARD + f"images/{KEY}.dds", pixel_format="DXT5")

# ---------- the settings ----------
at = lambda n: f"0>{top.index(n)}"; ids = [("itemRoot", "0>")] + [(n, at(n)) for n in top if n not in ("visual", "collision", "pickCollision", "tipCollision", "lights", "glows", "pitCover")]
for n in AREAS: ids += [(n + "Width", at(n + "Start") + "|0"), (n + "Height", at(n + "Start") + "|1")]
FACES = {}
for k, _, m, *_ in CHOICES:
    if m in VIS: ids.append((m, f'{at("visual")}|{VIS.index(m)}')); FACES.setdefault(k, []).append(m)
    for n, d in DOORS.items():
        if m in d["parts"]: ids.append((f"{n}_{m}", f'{at(n)}|{sorted(d["parts"], key=used.index).index(m)}')); FACES.setdefault(k, []).append(f"{n}_{m}")
ids += [(n + "End", at(n + "Start") + "|0") for n in BOXES] + [(n, at("lights") + f"|{i}") for i, n in enumerate(LIGHT)] + [(n, at("glows") + f"|{i}") for i, n in enumerate(GLOW)]
WANTED = ("liftRamp", "craneTrolley", "craneRope", "craneHook", "craneBodySolid1", "craneChains"); ids += [(n, PATHS[n]) for n in WANTED if n in PATHS]; ids += [(n, at(p) + "|0") for n, p in EXTRA if p]; ids = [q for q in ids if q[0] != "bins"] + [(f"bin{t}", at("bins") + f"|{i}") for i, (t, _) in enumerate(BINS)]
area = lambda n: f'startNode="{n}Start" widthNode="{n}Width" heightNode="{n}Height"'; lamp = lambda low_: "".join(f'                <light node="{n}" groupIndex="{k}"/>\n' for n, k in [*LIGHT.items(), *GLOW.items()] if k not in ROOMS and n.startswith(("lowLight", "glowLow")) == low_)
def keys(n):
    kind, v = DOORS[n]["moves"]; o = np.array(DOORS[n]["o"]); T = 1.2 if n.startswith("door") else 3 if n.startswith("shutter") else 2
    p, q, kind = ("0 0 0", f"0 {v} 0", kind) if kind == "rotation" else ("1 1 1", j(v), kind) if kind == "scale" else (j(o), j(o + v), kind)
    return T, f'<part node="{n}"><keyFrame time="0" {kind}="{p}"/><keyFrame time="{T}" {kind}="{q}"/></part>'
moves = "".join(f'        <animatedObject saveId="{u}">\n            <animation duration="{keys(v[0])[0]}">' + "".join(keys(n)[1] for n in v) + f'</animation>\n            <controls triggerNode="{u}Trigger" posAction="ACTIVATE_HANDTOOL" posText="action_openGate" negText="action_closeGate"/>\n        </animatedObject>\n' for u, v in UNITS.items())
choices = "".join(f'    <{k}Configurations title="{title}">\n' + "".join(f'        <{k}Configuration name="{n}" color="{lin(c)}" saveId="{k}{i}"' + (' isDefault="true"' if i == 1 else "") + "/>\n" for i, (n, c) in enumerate(Q, 1)) + f"    </{k}Configurations>\n" for k, title, _, _, _, Q in CHOICES)
if CHOICES: choices += "    <yardColour>\n" + "".join(f'        <face node="{n}" kind="{k}" hasNormal="{str(bumps).lower()}" pictures="{" ".join(pics)}"/>\n' for k, _, _, pics, bumps, _ in CHOICES for n in FACES[k]) + "    </yardColour>\n"
pieces = [(k, x, .031 + (h[0] if h else 0), z, t) for k, x, z, t, *h in get("FURN", [])]; price = lambda k: int(re.search(r"<price>(\d+)", open(f"{FURNITURE}xml/{k}.xml", encoding="utf-8").read())[1]); inside = -(-sum(price(q[0]) for q in pieces) // 500) * 500
items = "".join(f'        <item filename="xml/{k}.xml" translation="{j((x, y, z))}" turn="{t}"{' forShow="true"' if k in get("FORSHOW", ()) else ""}/>\n' for k, x, y, z, t in pieces); more, KIND = "", "yardFurnished"
if BAYS: KIND = "yardWorkshop"; more += f'''    <workshop><sellingPoint playerTriggerNode="workshopPlayer" sellTriggerNode="workshopArea" ownWorkshop="true"/></workshop>
    <yardWorkshop><sellingPoint playerTriggerNode="salesPlayer" sellTriggerNode="salesArea"/></yardWorkshop>
'''
if DEL: more += f'    <yardDelivery playerTriggerNode="deliveryPlayer" placeNode="deliveryPlace" width="{DEL[1] - DEL[0]:g}" kind="{get("BRINGS", "machines")}"/>\n'
if BINS:
    names = " ".join(t for t, _ in BINS); more += f'''    <silo>
        <unloadingStation storageRadius="2" hideFromPricesMenu="true">
            <unloadTrigger exactFillRootNode="tipGrid"/>
            <unloadTrigger class="PalletUnloadTrigger" triggerNode="palletArea" autoUnload="false"/>
        </unloadingStation>
        <loadingStation storageRadius="2" stationName="{PLAN["name"]}">
''' + "".join(f'            <loadTrigger node="spout{i}" triggerNode="load{i}Area" dischargeNode="spout{i}" fillTypes="{q[0]}" fillLitersPerSecond="{q[3]}"/>\n' for i, q in enumerate(LOADS, 1)) + "        </loadingStation>\n        <storages>\n" + "".join(f'            <storage node="bin{t}" fillTypes="{t}" capacity="{c_}"/>\n' for t, c_ in BINS) + "        </storages>\n    </silo>\n"
if STORE:
    more += f'''    <objectStorage fillTypes="{STORE["fills"]}" supportsBales="false" capacity="{STORE["capacity"]}">
        <playerTrigger node="storagePlayer"/>
        <objectTrigger node="storageArea"/>
        <spawnAreas><spawnArea startNode="takeStart" endNode="takeEnd" maxHeight="1.8"/></spawnAreas>
        <storageAreas>
''' + "".join(f'            <storageArea startNode="board{i}Start" endNode="board{i}End" maxHeight="{q[4]:g}"/>\n' for i, q in enumerate(BOARDS, 1)) + "        </storageAreas>\n    </objectStorage>\n"
if STAND: more += '    <yardStandingSpot node="standHere"/>\n'
if BINS: KIND = "yardSupplies" if not BAYS else "yardWorkshopSupplies"
more += get("MORE", ""); KIND = get("KIND", KIND); tests = "".join(f'<testArea startNode="{n}Start" endNode="{n}End"/>' for n in BOXES if n != "update")
LEVELAREAS = "".join(f'<levelArea {area(n)} groundType="concrete"/>' for n in LEVELS)
if UPS or PITQ:
    more += "    <yardUpgrades>\n"; SPACE = lambda n: (f' space="{n}Space"' + (f' spaceCollision="{n}SpaceCollision"' if UPS[n + "Space"]["solid"] else "")) if n + "Space" in UPS else ""; ICON = lambda k: f' icon="{k}Icon"' if k + "Icon" in ICONS else ""
    for n, q in UPS.items():
        if n.endswith(("Coming", "Space")): continue
        P = np.array(q["solid"], float); P = np.sort(P, 1); lo, hi = P[:, 0].min(0), P[:, 1].max(0); lo[1] = max(lo[1], .4); k_ = n[2].lower() + n[3:]; room = f' middle="{j((lo + hi) / 2)}" size="{j(hi - lo)}"' if k_ in ("lift", "paintBooth") else ""
        more += f'        <upgrade id="{k_}" node="{n}" collision="{n}Collision" coming="{n}Coming"{SPACE(n)}{ICON(k_)}{' moving="' + MOVES[n] + '"' if n in MOVES else ''}{room}/>\n'
    if PITQ: more += f'        <pit {area("pitFill")}/>\n'
    more += "    </yardUpgrades>\n"
LD, CD = get("LIFTDATA"), get("CRANEDATA"); pair = lambda v: " ".join(f"{q:g}" for q in np.round(v, 3))
if CD: more += f'    <yardCrane bridgeNode="craneBridge" trolleyNode="craneTrolley" ropeNode="craneRope" hookNode="craneHook" bodyNode="craneBodySolid1" chainsNode="craneChains" playerTriggerNode="cranePlayer" rangeX="{pair(CD["rangeX"])}" rangeZ="{pair(CD["rangeZ"])}" rangeDrop="{pair(CD["rangeDrop"])}" limit="{CD["limit"]:g}"/>\n'
if LD: more += f'    <yardLift deckNode="liftDeck" rampNode="liftRamp" playerTriggerNode="liftPlayer" size="{pair(LD["size"])}" maxHeight="{LD["maxHeight"]:g}" headroom="{LD["headroom"]:g}"/>\n'
AUTOXML = "" if not ROOMS else "    <yardAutoLights>\n" + "".join(f'        <room from="{j((x0, -.2, z0))}" to="{j((x1, h_, z1))}">' + "".join(f'<{"low" if n.startswith(("lowLight", "glowLow")) else "high"} node="{n}"/>' for n, i in [*LIGHT.items(), *GLOW.items()] if i == k) + "</room>\n" for k, (x0, x1, z0, z1, h_) in ROOMS.items()) + "    </yardAutoLights>\n"
settings = f"""<?xml version="1.0" encoding="utf-8"?>
<placeable type="{KIND}">
    <storeData>
        <name>{PLAN["name"]}</name>
        <functions><function>{PLAN["about"]}</function></functions>
        <image>images/{KEY}.dds</image>
        <price>{PLAN["price"]}</price>
        <dailyUpkeep>{PLAN["upkeep"]}</dailyUpkeep>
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
        <testAreas>{tests}</testAreas>
    </placement>
    <clearAreas><clearArea {area("clear")}/></clearAreas>
    <leveling requireLeveling="true" maxSmoothDistance="5" maxSlope="75" maxEdgeAngle="30">
        <levelAreas>{LEVELAREAS}</levelAreas>
    </leveling>
    <indoorAreas><indoorArea {area("indoor")}/></indoorAreas>
    <tipOcclusionUpdateAreas><tipOcclusionUpdateArea startNode="updateStart" endNode="updateEnd"/></tipOcclusionUpdateAreas>
    <ai><updateAreas><updateArea startNode="updateStart" endNode="updateEnd"/></updateAreas></ai>
    <lights>
{"".join(f'        <group triggerNode="lights{i}"/>' + chr(10) for i in range(1, INGROUPS + 1))}        <group activateTime="18:00" deactivateTime="07:00"/>
        <realLights>
            <low>
{lamp(True)}            </low>
            <high>
{lamp(False)}            </high>
        </realLights>
    </lights>
    <animatedObjects>
{moves}    </animatedObjects>
    <yardPrompts lights="{"|".join(q[0] for q in SWITCHES)}"/>
{AUTOXML}{more}    <yardFurniture>
{items}    </yardFurniture>
    <i3dMappings>
{"".join(f'        <i3dMapping id="{a}" node="{c}"/>' + chr(10) for a, c in ids)}    </i3dMappings>
</placeable>
"""
open(YARD + f"xml/{KEY}.xml", "w", encoding="utf-8", newline="\n").write(settings)
m = open(YARD + "modDesc.xml", encoding="utf-8").read(); line = f'        <storeItem xmlFilename="xml/{KEY}.xml"/>\n'
if line not in m: m = m.replace('        <storeItem xmlFilename="xml/officeBuilding.xml"/>\n', line + '        <storeItem xmlFilename="xml/officeBuilding.xml"/>\n')
m = re.sub(r"<version>.*?</version>", f"<version>{VERSION}</version>", m, count=1); open(YARD + "modDesc.xml", "w", encoding="utf-8", newline="\n").write(m)
print(KEY, "triangles", sum(len(q.T) for q in M.values()) + sum(len(q.T) for d_ in DOORS.values() for q in d_["parts"].values()), "solid", len(SOLID), "doors", list(UNITS), "lights", {k: len(v) for k, v in SPOTS.items()}, "pieces", len(pieces), "furnished", PLAN["price"] + inside)
