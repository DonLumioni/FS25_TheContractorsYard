"""Builds the head office in Blender from plan.py and renders one view. Settings come as key=value."""
import bpy, sys, math, pickle, numpy as np, os; sys.path.insert(0, "/tmp/ho"); from plan import *
A = dict(a.split("=", 1) for a in sys.argv[1:]); VIEW = A["view"]; OUT = A["out"]; G = lambda k, d: type(d)(A.get(k, d))
CUT = G("cut", 99.0); ROOF = G("roof", 1); FURNISH = G("furn", 0); NIGHT = G("night", 0); OPEN = G("open", 0); SHUT = G("shut", 0.0); CLAD = A.get("clad", "green"); BASE = A.get("base", "brick"); TIMBER = A.get("timber", "larch"); CE = G("ceil", 1)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
TAN = math.tan(math.radians(PITCH)); PTAN = math.tan(math.radians(PORCH["pitch"])); RIDGE = EAVES + W * TAN
top = lambda z: EAVES + (W - abs(z)) * TAN                   # underside of the roof
lin = lambda c: tuple(((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1,)
CLADS = dict(green=(38, 62, 48), anthracite=(52, 57, 61), galv=(168, 173, 176))
def mat(name, c=(200, 200, 200), rough=.6, metal=0, tex=None, nrm=None, scale=1, alpha=1, emit=0, bump=0, nstr=1):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; K = m.node_tree.links.new; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(c); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if tex:
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex, check_existing=True); K(t.outputs["Color"], b.inputs["Base Color"])
        if alpha == "tex": K(t.outputs["Alpha"], b.inputs["Alpha"])
        if emit: K(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    elif emit: b.inputs["Emission Color"].default_value = lin(c); b.inputs["Emission Strength"].default_value = emit
    if nrm:
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(nrm, check_existing=True); t.image.colorspace_settings.name = "Non-Color"; n = N.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value = nstr; K(t.outputs["Color"], n.inputs["Color"]); K(n.outputs["Normal"], b.inputs["Normal"])
    if bump:
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = bump; t.inputs["Detail"].default_value = 8; g = N.new("ShaderNodeTexCoord"); K(g.outputs["Object"], t.inputs["Vector"]); r = N.new("ShaderNodeMixRGB"); r.blend_type = "MULTIPLY"; r.inputs[0].default_value = .75; r.inputs[1].default_value = lin(c); q = N.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value = .45; q.inputs["To Max"].default_value = 1.45; K(t.outputs[0], q.inputs[0]); K(q.outputs[0], r.inputs[2]); K(r.outputs[0], b.inputs["Base Color"])
        u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .4; K(t.outputs[0], u.inputs["Height"]); K(u.outputs["Normal"], b.inputs["Normal"])
    return m
def glassmat():
    m = bpy.data.materials.new("glass"); m.use_nodes = True; N = m.node_tree.nodes; K = m.node_tree.links.new; N.clear(); o = N.new("ShaderNodeOutputMaterial"); t = N.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (.90, .95, .94, 1); g = N.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = .02; lw = N.new("ShaderNodeLayerWeight"); f = N.new("ShaderNodeMapRange"); pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 4; K(lw.outputs[1], pw.inputs[0]); K(pw.outputs[0], f.inputs[0]); f.inputs["To Min"].default_value = .05; f.inputs["To Max"].default_value = .7; x = N.new("ShaderNodeMixShader"); K(f.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(g.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); return m
T_ = "/tmp/ho/tex/"
MATS = dict(clad=mat("clad", CLADS[CLAD], .45), roofing=mat("roofing", (62, 62, 62), .6), oak=mat("oak", (150, 112, 74), .5), galv=mat("galv", (176, 180, 182), .38, .85, bump=14), frame=mat("frame", (38, 41, 44), .4), base=mat("base", tex=T_ + BASE + ".png", nrm=T_ + BASE + "N.png", rough=.85), timber=mat("timber", tex=T_ + TIMBER + ".png", nrm=T_ + TIMBER + "N.png", rough=.65),
    plaster=mat("plaster", (232, 229, 221), .9), white=mat("white", (240, 239, 234), .5), liner=mat("liner", (222, 224, 222), .6), floor=mat("floor", tex=T_ + "planks.png", rough=.4), concrete=mat("concrete", (158, 155, 148), .9, bump=3), glass=glassmat(), sign=mat("sign", (30, 33, 36), .5), steeldoor=mat("steeldoor", CLADS[CLAD], .4), cutface=mat("cutface", (60, 62, 64), .9),
    lamp=mat("lamp", (255, 244, 224), emit=9 if NIGHT else 1.2), tile=mat("tile", (150, 154, 152), .55), rooflight=mat("rooflight", (225, 236, 238), .3, emit=0 if NIGHT else 1.6))
class Mesh:
    def __init__(s): s.v, s.f, s.uv = [], [], []
    def poly(s, pts, uv=None):
        k = len(s.v); s.v += [(p[0], -p[2], p[1]) for p in pts]; s.f.append(tuple(range(k, k + len(pts))))
        if uv is None:
            n = np.abs(np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))); a = int(n.argmax()); uv = [(p[2], p[1]) if a == 0 else (p[0], p[2]) if a == 1 else (p[0], p[1]) for p in pts]
        s.uv += [tuple(q) for q in uv]
    def make(s, name, m, smooth=False):
        if not s.f: return
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); u = me.uv_layers.new(); u.data.foreach_set("uv", np.array(s.uv, "f").ravel()); me.materials.append(m); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o
M = {k: Mesh() for k in MATS}
def box(m, lo, hi, cut=True):
    lo, hi = list(map(float, np.minimum(lo, hi))), list(map(float, np.maximum(lo, hi)))
    capped = False
    if cut:
        if lo[1] >= CUT: return
        capped = hi[1] > CUT; hi[1] = min(hi[1], CUT)
    if min(np.subtract(hi, lo)) < .0008: return
    x0, y0, z0 = lo; x1, y1, z1 = hi; q = M[m]
    q.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]); q.poly([(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)]); q.poly([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)]); q.poly([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)])
    (M["cutface"] if capped and m in ("base", "clad", "plaster", "timber", "white", "frame", "liner") else q).poly([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)]); q.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])
class Wall:
    def __init__(s, along, mid, out): s.x, s.c, s.o = along == "x", mid, out
    def at(s, a, y, d): d = s.c + s.o * d; return (a, y, d) if s.x else (d, y, a)
    def box(s, m, a0, a1, y0, y1, d0, d1): box(m, s.at(a0, y0, d0), s.at(a1, y1, d1))
def sheet(w, a0, a1, y0, y1f, m="clad"):
    """Box profile cladding: 0.2 m ribs, 30 mm deep, standing proud of the wall."""
    P, D0, D1 = .2, TH / 2 - .02, TH / 2 + .012; pts = []
    n0, n1 = math.floor(a0 / P), math.ceil(a1 / P)
    for i in range(n0, n1 + 1): pts += [(i * P, D0), (i * P + .115, D0), (i * P + .135, D1), (i * P + .18, D1)]
    def dat(a): 
        for (p, d), (q, e) in zip(pts, pts[1:]):
            if p <= a <= q: return d + (e - d) * (a - p) / (q - p or 1)
        return D0
    if a1 - a0 < .002: return
    br = sorted({a0, a1, *[p for p, _ in pts if a0 < p < a1], *([0.0] if a0 < 0 < a1 else [])})
    for p, q in zip(br, br[1:]):
        yp, yq = min(y1f(p), CUT), min(y1f(q), CUT)
        if max(yp, yq) <= y0: continue
        M[m].poly([w.at(p, y0, dat(p)), w.at(q, y0, dat(q)), w.at(q, yq, dat(q)), w.at(p, yp, dat(p))])
DRIP = .85
def outer(side):
    w = dict(front=Wall("x", W - TH / 2, 1), back=Wall("x", -W + TH / 2, -1), left=Wall("z", -L + TH / 2, -1), right=Wall("z", L - TH / 2, 1))[side]; h = L if w.x else W; gable = not w.x; r = h - TH; holes = sorted(OUTSIDE[side]); lim = lambda v: max(-r, min(r, v)); t2 = TH / 2
    ytop = (lambda a: top(a)) if gable else (lambda a: EAVES)
    def piece(a, b, y0, y1, full=False):
        if b - a < .004: return
        entrance = side == "front" and a >= -6.001 and b <= .001
        if y0 < DRIP: w.box("base" if not entrance else "timber", a, b, y0 - .2 if y0 < .02 else y0, min(y1, DRIP), -t2 + .03, t2)
        if y1 > DRIP:
            if entrance: w.box("timber", a, b, max(y0, DRIP), y1, -t2 + .03, t2)
            else: sheet(w, a, b, max(y0, DRIP), ytop if full else (lambda q: y1)); w.box("liner", a, b, max(y0, DRIP), min(y1, EAVES), -t2 + .03, t2 - .03)
        w.box("plaster", lim(a), lim(b), max(y0, 0), min(y1, EAVES), -t2, -t2 + .03)
    x = -h
    cuts = [-6.0, 0.0] if side == "front" else []
    def run(a, b):
        for c in [q for q in cuts if a < q < b]: piece(a, c, 0, EAVES, True); a = c
        piece(a, b, 0, EAVES, True)
    for s, e, sill, head, kind in holes + [(h, h, 0, 0, None)]:
        run(x, s)
        if kind:
            if sill: piece(s, e, 0, sill)
            piece(s, e, head, EAVES, True)
            for y0, y1 in ((head, head + .05),): w.box("frame", s - .05, e + .05, y0, y1, t2 - .03, t2 + .03)
            for c0, c1 in ((s - .05, s), (e, e + .05)): w.box("frame", c0, c1, sill, head, t2 - .03, t2 + .03)
            f = "frame"
            if kind == "win":
                n = max(1, round((e - s) / 1.2)); st = (e - s) / n; w.box(f, s - .08, e + .08, sill - .05, sill, t2 - .06, t2 + .07); w.box("white", s - .04, e + .04, sill - .03, sill + .012, -t2 - .05, t2 - .10)
                for i in range(n + 1): c = min(max(s + i * st, s + .03), e - .03); w.box(f, c - .03, c + .03, sill, head, -.01, .07)
                for a0, a1 in ((sill, sill + .06), (head - .06, head)): w.box(f, s, e, a0, a1, -.008, .068)
                w.box("glass", s + .03, e - .03, sill + .05, head - .05, .02, .032)
                for c0, c1 in ((s, s + .012), (e - .012, e)): w.box("plaster", c0, c1, sill, head, -t2, -.01)
                w.box("plaster", s, e, head - .012, head, -t2, -.01)
            else:
                for c0, c1 in ((s, s + .06), (e - .06, e)): w.box(f, c0, c1, 0, head, -.05, .08)
                w.box(f, s, e, head - .06, head, -.05, .08)
        x = e
    if not gable: [w.box("frame", a, b, DRIP - .02, DRIP + .025, t2 - .02, t2 + .03) for a, b in ((-L, .45), (1.61, L))] if side == "back" else [w.box("frame", a, b, DRIP - .02, DRIP + .025, t2 - .02, t2 + .03) for a, b in ((-L, -10.85), (-7.15, -6), (0, 1.15), (4.85, 7.15), (10.85, L))]
    else: [w.box("frame", a, b, DRIP - .02, DRIP + .025, t2 - .02, t2 + .03) for a, b in (((-W, -3.58), (-2.42, 1.15), (4.85, W)) if side == "left" else ((-W, -4.85), (-1.15, 1.15), (4.85, W)))]
    if gable and CUT > 9:                                   # inside lining of the gable
        d = -t2; M["liner"].poly([w.at(-r, EAVES, d), w.at(r, EAVES, d), w.at(0, top(0), d)])
def leaf(w, hinge, free, h, kind, ang):
    """A door leaf on its hinge, opened by ang degrees."""
    k = {n: (len(q.v)) for n, q in M.items()}; a, b = sorted((hinge, free)); y0 = FLOOR + .008; f = "frame" if kind != "white" else "white"
    if kind == "glass":
        for c0, c1 in ((a, a + .07), (b - .07, b)): w.box(f, c0, c1, y0, h, -.022, .022)
        for q0, q1 in ((y0, .20), (h - .07, h)): w.box(f, a + .07, b - .07, q0, q1, -.02, .02)
        w.box("glass", a + .06, b - .06, .19, h - .06, -.006, .006)
        c = free + (.12 if free < hinge else -.12)
        for s in (-1, 1): w.box("galv", c - .014, c + .014, .80, 1.45, s * .06, s * .082)
    else:
        w.box("steeldoor" if kind == "steel" else "oak", a, b, y0, h, -.022, .022); c = free + (.07 if free < hinge else -.07)
        for s in (-1, 1): w.box("galv", min(c, c + (.12 if free < hinge else -.12)), max(c, c + (.12 if free < hinge else -.12)), 1.03, 1.055, s * .05, s * .07); w.box("galv", c - .012, c + .012, 1.03, 1.055, s * .02, s * .06)
        if kind == "steel": w.box("glass", (a + b) / 2 - .15, (a + b) / 2 + .15, 1.35, 1.95, -.024, .024)
    if ang:
        o = w.at(hinge, 0, 0); an = math.radians(ang); c, s = math.cos(an), math.sin(an)
        for n, q in M.items():
            for i in range(k[n], len(q.v)): x, y, z = q.v[i]; x -= o[0]; y += o[2]; q.v[i] = (x * c - y * s + o[0], x * s + y * c - o[2], z)
def openings():
    F = Wall("x", W - TH / 2, 1); g = 88 if OPEN else 0
    leaf(F, -4.04, -3.004, 2.33, "glass", g); leaf(F, -1.96, -2.996, 2.33, "glass", -g)
    leaf(Wall("x", -W + TH / 2, -1), .563, 1.497, 2.33, "steel", 0); leaf(Wall("z", -L + TH / 2, -1), -3.467, -2.533, 2.33, "steel", 0)
POCKET, DEEP = {}, 1.02                                      # doors that slide into the wall: (along, where, start of the opening): which way; how far the hollow goes
def inner():
    for al, m, a, b, kind, doors in INSIDE:
        w = Wall(al, m, 1); t = PT / 2; full = CUT > 9 and ((al == "z" and m in ((-3, 3, 4.30) if "SMALL" in globals() else (0, -6, 6))) or (al == "x" and m == 0 and a == -5.94)); x = a
        def solid(p, q, y0=0, y1=CEIL):
            if q - p < .005: return
            w.box("plaster", p, q, y0, y1, -t, t)
            if y0 == 0: [w.box("white", p, q, 0, .12, s * t, s * (t + .014)) for s in (-1, 1)]
        def run(p, q):
            """A stud wall from p to q, hollow where a door slides in."""
            for s, e in sorted(doors):
                k = POCKET.get((al, m, s))
                if k is None: continue
                u, v = (s - DEEP, s) if k < 0 else (e, e + DEEP)
                if u < p - .001 or v > q + .001: continue
                solid(p, u); solid(u, v, 2.16)
                for d in (-1, 1): w.box("plaster", u, v, 0, 2.16, d * .034, d * t); w.box("white", u, v, 0, .12, d * t, d * (t + .014))
                p = v
            solid(p, q)
        for s, e in sorted(doors) + [(b, b)]:
            if kind == "solid": run(x, s)
            elif s - x > .02:
                n = max(1, round((s - x) / 1.2)); st = (s - x) / n; w.box("frame", x, s, 0, .09, -.037, .037); w.box("frame", x, s, 2.55, 2.61, -.041, .041); solid(x, s, 2.61)
                for i in range(n + 1): c = min(max(x + i * st, x + .025), s - .025); w.box("frame", c - .025, c + .025, 0, 2.6, -.04, .04)
                w.box("glass", x, s, .08, 2.56, -.006, .006)
            if e > s:
                if kind == "solid": solid(s, e, 2.16)
                else: solid(s, e, 2.61); w.box("glass", s, e, 2.17, 2.56, -.006, .006); w.box("frame", s, e, 2.12, 2.18, -.04, .04); w.box("frame", s, e, 2.55, 2.61, -.041, .041)
                fr = "white" if kind == "solid" and (m == -1.66 or "SMALL" in globals() or A.get("style")) else "frame"
                way = POCKET.get((al, m, s)) if kind == "solid" else None
                for side, c0, c1 in ((-1, s - .05, s + .03), (1, e - .03, e + .05)):
                    for d0, d1 in (((-t - .016, -.036), (.036, t + .016)) if side == way else ((-t - .016, t + .016),)): w.box(fr, c0, c1, 0, 2.13, d0, d1)      # the side it slides into has a slot
                if kind == "solid": w.box(fr, s - .05, e + .05, 2.13, 2.21, -t - .018, t + .018)
                if way: slideleaf(w, s, e, way)
                else: leaf(w, s + .033, e - .033, 2.125, "glass" if kind == "glass" else "timber", (-86 if ("SMALL" in globals() and m in (-5.96, -7.03, .7, -5.68)) or (al == "x" and m == -1.66) or (al == "z" and m == -6 and s < 0) else 86) if OPEN else 0)
            x = e
        if full:                                             # up to the roof beside the open rooms
            t_ = t - .001
            if al == "z":
                p = [w.at(a, CEIL, 0), w.at(b, CEIL, 0)]; qs = sorted({a, b, *([0.0] if a < 0 < b else [])})
                for s_ in (-t_, t_): M["plaster"].poly([w.at(qs[0], CEIL, s_), w.at(qs[-1], CEIL, s_), *[w.at(q, top(q), s_) for q in reversed(qs)]])
            else: w.box("plaster", a, b, CEIL, top(0), -t_, t_)
def floors():
    box("concrete", (-L - .02, -.3, -W - .02), (L + .02, -.004, W + .02))
    for n, x0, x1, z0, z1, o in ROOMS:
        tile = n in ("Boot and changing room", "Toilet", "Staff canteen", "Store"); box("tile" if tile else "floor", (x0 - .06, -.02, z0 - .06), (x1 + .06, FLOOR, z1 + .06))
        if not o and CUT > 9 and CE: box("white", (x0 - .06, CEIL, z0 - .06), (x1 + .06, CEIL + .02, z1 + .06))
    box("frame", (-4.1, -.02, ZI - .1), (-1.9, FLOOR + .003, W + .03)); box("tile", (-12, 0, 0), (-11.9999, 0, 0))
def slab(m, pts, t):                                         # a flat thick plate
    n = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0])); n = n / np.linalg.norm(n) * t; q = [tuple(np.add(p, n)) for p in pts]; M[m].poly(pts); M[m].poly(q[::-1])
    for i in range(4): j = (i + 1) % 4; M[m].poly([pts[i], pts[j], q[j], q[i]])
OV, EO = .35, .30
RL = [(1.2, 2.2), (3.8, 4.8)]
def roof():
    P, D = .333, .035; zc = W + OV
    lo = lambda z: top(z) + .16                              # outside face of the roof
    pr = PORCH; ph = pr["half"]; ptop = lambda x: EAVES + (ph - abs(x - pr["x"])) * PTAN + .16
    br = sorted({-L - EO, L + EO, *[round(i * P + o, 4) for i in range(-38, 39) for o in (0, .19, .215, .305) if -L - EO < i * P + o < L + EO], *[v for q in RL for v in q]})
    def rib(x): u = x - math.floor(x / P + 1e-6) * P; return 0 if u <= .19 else D * min(1, (u - .19) / .025) if u < .305 else D * max(0, 1 - (u - .305) / .028)
    for s in (-1, 1):
        for a, b in zip(br, br[1:]):
            c = (a + b) / 2; stops = [(0, zc)]
            if any(p < c < q for p, q in RL): stops = [(0, 1.6), (4.4, zc)]; M["rooflight"].poly([(a, lo(1.6) + rib(a), s * 1.6), (b, lo(1.6) + rib(b), s * 1.6), (b, lo(4.4) + rib(b), s * 4.4), (a, lo(4.4) + rib(a), s * 4.4)])
            for z0, z1 in stops: M["roofing"].poly([(a, lo(z0) + rib(a), s * z0), (b, lo(z0) + rib(b), s * z0), (b, lo(z1) + rib(b), s * z1), (a, lo(z1) + rib(a), s * z1)])
        # white lining underneath, with the rooflights left open
        xs = [-L - EO + .02, RL[0][0], RL[0][1], RL[1][0], RL[1][1], L + EO - .02]
        for i in range(5):
            for z0, z1 in ([(0, 1.6), (4.4, zc)] if i in (1, 3) else [(0, zc)]): M["liner"].poly([(xs[i], top(z0) + .06, s * z0), (xs[i + 1], top(z0) + .06, s * z0), (xs[i + 1], top(z1) + .06, s * z1), (xs[i], top(z1) + .06, s * z1)])
        for x in (-L - EO, L + EO): slab("frame", [(x - .02, lo(0) + .05, 0), (x - .02, lo(zc) + .05, s * zc), (x - .02, lo(zc) - .2, s * zc), (x - .02, lo(0) - .2, 0)], .04)
        g = lo(zc); z = s * (zc + .06); seg = [(-L - EO, L + EO)] if s < 0 else [(-L - EO, -6.35), (.35, L + EO)]
        for a, b in seg:
            box("frame", (a, g - .22, s * (zc - .02)), (b, g + .0, s * zc)); n = 8
            for i in range(n): a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; M["galv"].poly([(a, g - .06 - .075 * math.sin(a0), z - .075 * math.cos(a0)), (b, g - .06 - .075 * math.sin(a0), z - .075 * math.cos(a0)), (b, g - .06 - .075 * math.sin(a1), z - .075 * math.cos(a1)), (a, g - .06 - .075 * math.sin(a1), z - .075 * math.cos(a1))])
        for x in ((-L + .12, L - .12, 0) if s < 0 else (-L + .12, L - .12, -6.12, .12)):
            box("galv", (x - .04, 0, s * (W + .03)), (x + .04, g - .2, s * (W + .11))); box("galv", (x - .04, g - .24, s * (W + .03)), (x + .04, g - .12, s * (zc + .08)))
    box("roofing", (-L - EO - .02, lo(0) - .02, -.16), (L + EO + .02, lo(0) + .06, .16))
    for x in (0, 6.0):                                        # the frames that show in the open rooms
        for s in (-1, 1): slab("galv", [(x - .1, top(0), 0), (x + .1, top(0), 0), (x + .1, top(ZI), s * ZI), (x - .1, top(ZI), s * ZI)] if s > 0 else [(x + .1, top(0), 0), (x - .1, top(0), 0), (x - .1, top(ZI), -ZI), (x + .1, top(ZI), -ZI)], .22)
    for x0, x1, zs in ((.06, 5.94, (-4.5, -3, -1.5, 0, 1.5, 3, 4.5)), (-5.94, -.06, (1.5, 3, 4.5))):
        for z in zs: box("galv", (x0, top(z) - .10, z - .03), (x1, top(z) + .05, z + .03))
    # the porch: a gable on two pairs of galvanised posts
    z0, z1 = W, W + pr["deep"]; cx = pr["x"]; pz = z1 + .30; back = lambda x: max(0, W - (ptop(x) - .16 - EAVES) / TAN) - .1
    for s in (-1, 1):
        for i in range(10):
            pass
        wv = sorted({0, ph + .35, *[round(i * .333 + o, 3) for i in range(11) for o in (0,) if i * .333 < ph + .35]})
        e = ph + .35; X = lambda u: cx + s * u; Y = lambda u: EAVES + (ph - u) * PTAN + .16
        zb = [z for z in np.arange(1.0, pz, .333)] + [pz]
        def rz(z): u = z - math.floor(z / P) * P; return 0 if u <= .19 else D
        bz = sorted({pz, *[round(i * P + o, 4) for i in range(2, 28) for o in (0, .19, .215, .305) if i * P + o < pz]})
        for a, b in zip(bz, bz[1:]):
            # from the ridge down, stopping where the main roof is higher
            um = lambda z: e if z >= W + OV else max(0, min(e, ph - ((W - z) * TAN) / PTAN)) if z < W else e
            ua, ub = um(a), um(b); r = lambda z: (lambda u: 0 if u <= .19 else D * min(1, (u - .19) / .025) if u < .305 else D * max(0, 1 - (u - .305) / .028))(z - math.floor(z / P + 1e-6) * P)
            if ua > .01 or ub > .01: M["roofing"].poly([(X(0), Y(0) + r(a), a), (X(0), Y(0) + r(b), b), (X(ub), Y(ub) + r(b), b), (X(ua), Y(ua) + r(a), a)])
        M["timber"].poly([(X(0), Y(0) - .12, W), (X(e), Y(e) - .12, W), (X(e), Y(e) - .12, pz), (X(0), Y(0) - .12, pz)], [(W, 0), (W, e), (pz, e), (pz, 0)])
        slab("frame", [(X(0), Y(0) + .06, pz), (X(e), Y(e) + .06, pz), (X(e), Y(e) - .2, pz), (X(0), Y(0) - .2, pz)], .04 * s * -1)
        box("frame", (X(e) - .02, Y(e) - .2, W + OV), (X(e) + .02, Y(e) + .02, pz)); 
        n = 8
        for i in range(n): a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; c = X(e) + s * .06; M["galv"].poly([(c - .07 * math.cos(a0), Y(e) - .06 - .07 * math.sin(a0), W + .3), (c - .07 * math.cos(a0), Y(e) - .06 - .07 * math.sin(a0), pz), (c - .07 * math.cos(a1), Y(e) - .06 - .07 * math.sin(a1), pz), (c - .07 * math.cos(a1), Y(e) - .06 - .07 * math.sin(a1), W + .3)])
        # posts: H sections
        x = cx + s * (ph - .1); z = z1 - .1
        for d in (-.09, .09): box("galv", (x - .1, 0, z + d - .008), (x + .1, 2.86, z + d + .008))
        box("galv", (x - .006, 0, z - .085), (x + .006, 2.86, z + .085)); box("concrete", (x - .2, 0, z - .2), (x + .2, .12, z + .2))
        box("galv", (x - .1, 2.86, W), (x + .1, 3.06, z1)); 
    box("roofing", (cx - .16, EAVES + ph * PTAN + .13, 1.2), (cx + .16, EAVES + ph * PTAN + .24, pz + .02))
    box("galv", (cx - ph, 2.86, z1 - .2), (cx + ph, 3.06, z1)); y0 = 3.06; zf = z1 - .02
    M["timber"].poly([(cx - ph, y0, zf), (cx + ph, y0, zf), (cx + ph, EAVES + .06, zf), (cx, EAVES + ph * PTAN + .06, zf), (cx - ph, EAVES + .06, zf)]); M["timber"].poly([(cx + ph, y0, zf - .1), (cx - ph, y0, zf - .1), (cx - ph, EAVES + .06, zf - .1), (cx, EAVES + ph * PTAN + .06, zf - .1), (cx + ph, EAVES + .06, zf - .1)])
    for s in (-1, 1): box("timber", (cx + s * ph - .02, 3.06, W), (cx + s * ph + .02, EAVES + .1, z1 - .02))
    # the sign and the badge
    box("sign", (cx - 2.5, 3.08, zf), (cx + 2.5, 3.63, zf + .05)); pic("name", cx, 3.355, zf + .053, 4.9, .5425); pic("badge", cx, 4.06, zf + .035, .74, .74, True)
    # shutter box over the doors
    box("galv", (-4.95, 2.46, W), (-1.05, 2.78, W + .30))
    for x in (-4.93, -1.13): box("galv", (x, 0, W), (x + .06, 2.46, W + .09))
    if SHUT:
        y = 2.46
        while y > 2.46 - SHUT * 2.44: M["galv"].poly([(-4.88, y - .075, W + .05), (-1.12, y - .075, W + .05), (-1.12, y - .04, W + .075), (-4.88, y - .04, W + .075)]); M["galv"].poly([(-4.88, y - .04, W + .075), (-1.12, y - .04, W + .075), (-1.12, y, W + .05), (-4.88, y, W + .05)]); y -= .075
PICS = []
def pic(name, x, y, z, w, h, alpha=False): PICS.append((name, x, y, z, w, h, alpha))
def outside():
    box("concrete", (-6.4, -.25, W), (.4, .0, W + 4.0)); 
    box("concrete", (-L - 1.2, -.25, -W - 1.2), (L + 1.2, -.012, W + 1.2))
def lamps():
    P = [(x, 5.0) for x in ()]
    for x, z in [(-10.3, 4), (-10.3, 1.7), (-7.4, 4), (-7.4, 1.7), (-10.3, -3.9), (-10.3, -1.6), (-7.4, -3.9), (-7.4, -1.6), (-3, -.85), (-4.5, -3.5), (-1.5, -3.5), (7.5, 4), (7.5, 1.7), (10.3, 4), (10.3, 1.7), (7.5, -4), (7.5, -1.7), (10.3, -4), (10.3, -1.7)]:
        if CUT > 9 and CE: box("lamp", (x - .30, CEIL - .02, z - .30), (x + .30, CEIL - .002, z + .30))
        light(x, CEIL - .1, z, 16)
    for x, z in [(1.6, -3.6), (4.4, -3.6), (1.6, 0), (4.4, 0), (1.6, 3.6), (4.4, 3.6), (-4.4, 3), (-1.6, 3)]:
        if CUT > 9: box("frame", (x - .07, 3.12, z - .75), (x + .07, 3.17, z + .75)); box("lamp", (x - .055, 3.112, z - .73), (x + .055, 3.122, z + .73)); [box("frame", (x - .006, 3.17, z + d), (x + .006, top(z + d) + .05, z + d + .012)) for d in (-.6, .6)]
        light(x, 3.05, z, 26)
    if CUT > 9:
        light(-3, 3.0, W + 1.2, 30); box("lamp", (-3.6, EAVES - .55, W + 1.1), (-2.4, EAVES - .53, W + 1.25)) if 0 else None
        for x, y, z, n in [(-9, 2.75, W + .1, 1), (3, 2.75, W + .1, 1), (9, 2.75, W + .1, 1), (-9, 2.75, -W - .1, -1), (1.03, 2.75, -W - .1, -1), (9, 2.75, -W - .1, -1)]: box("frame", (x - .16, y, z - .1), (x + .16, y + .1, z + .1)); box("lamp", (x - .13, y - .006, z - .08), (x + .13, y, z + .08)); light(x, y - .1, z + n * .2, 14)
        box("frame", (-L - .2, 2.7, -3.16), (-L, 2.8, -2.84)); box("lamp", (-L - .18, 2.694, -3.13), (-L - .03, 2.7, -2.87)); light(-L - .3, 2.6, -3, 14)
LIGHTS = []
def light(x, y, z, p): LIGHTS.append((x, y, z, p))
if A.get("style") in ("old", "small", "farm", "house"): exec(open("/tmp/ho/%s.py" % A["style"]).read())
for s in OUTSIDE: outer(s)
if A.get("style") not in ("old", "small", "farm", "house"): [box("frame", (sx * (L - .13), -.2, sz * (W + .035)), (sx * (L + .035), min(EAVES + .1, 99), sz * (W - .13))) for sx in (-1, 1) for sz in (-1, 1)]
openings(); inner(); floors(); outside(); lamps()
if ROOF: roof()
for k, q in M.items(): q.make(k, MATS[k])
if "roofing" in bpy.data.objects: pass
for name, x, y, z, w, h, al in PICS:
    q = Mesh(); q.poly([(x - w / 2, y - h / 2, z), (x + w / 2, y - h / 2, z), (x + w / 2, y + h / 2, z), (x - w / 2, y + h / 2, z)], [(0, 0), (1, 0), (1, 1), (0, 1)]); q.make(name, mat(name, tex=T_ + name + ".png", alpha="tex" if al else 1, emit=.9 if NIGHT else 0, rough=.5))
# ---------- the furniture of the Office mod ----------
if FURNISH:
    F = pickle.load(open("/tmp/furn.pkl", "rb")); ML = {}; ME = {}
    def fm(o):
        s = o["solid"]; key = (o["tex"], tuple(s[0]), s[1], s[2], o.get("alpha"))
        if key not in ML: ML[key] = glassmat() if o.get("alpha") else mat("f", s[0], s[2], s[1], tex=f"/home/user/w/award/tex/{o['tex']}.png" if o["tex"] else None)
        return ML[key]
    for k, x, z, t, *h in FURN:
        if k not in ME:
            ME[k] = []
            for o in F[k]:
                P = np.array(o["p"]).reshape(-1, 3); U = np.array(o["u"], "f").reshape(-1, 2); I = np.array(o["i"]).reshape(-1, 3); me = bpy.data.meshes.new(k); me.from_pydata([(p[0], -p[2], p[1]) for p in P], [], I.tolist()); u = me.uv_layers.new(); u.data.foreach_set("uv", ((U * [1, -1] + [0, 1]) if str(o["tex"]).startswith("s_") else U)[I.ravel()].astype("f").ravel()); me.materials.append(fm(o)); NR = np.array(o["n"]).reshape(-1, 3); me.polygons.foreach_set("use_smooth", [True] * len(I)); me.normals_split_custom_set_from_vertices([(n[0], -n[2], n[1]) for n in NR]); ME[k].append(me)
        for me in ME[k]: o = bpy.data.objects.new(k, me); o.location = (x, -z, FLOOR + (h[0] if h else 0)); o.rotation_euler = (0, 0, math.radians(t)); S.collection.objects.link(o)
# ---------- land ----------
def plane(name, x0, x1, z0, z1, y, m): q = Mesh(); q.poly([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]); q.make(name, m)
plane("grass", -400, 400, -400, 400, -.06, mat("grass", (92, 112, 62), 1, bump=.9)); plane("yard", -26, 26, -20, 30, -.035, mat("yard", (140, 132, 118), 1, bump=5))
if CUT > 9 and VIEW != "in":
    rs = np.random.default_rng(4); hm = mat("hedge", (58, 82, 40), 1, bump=5); tm = mat("trunk", (82, 68, 54), 1)
    def blob(x, z, y, r, sy=1):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r, location=(x, -z, y)); o = bpy.context.object; o.scale = (1, 1, sy); v = np.array([p.co for p in o.data.vertices]); d = 1 + .13 * np.sin(v @ rs.normal(size=3) * 9 / r + rs.uniform(0, 6)) + .10 * np.sin(v @ rs.normal(size=3) * 17 / r) + rs.normal(0, .035, len(v)); v *= d[:, None]; o.data.vertices.foreach_set("co", v.ravel()); o.data.materials.append(hm)
    for sgn in (-1, 1):
        for x in np.arange(-60, 61, 2.0): blob(x + rs.uniform(-.4, .4), sgn * 34 + rs.uniform(-.3, .3), .8, 1.55, .95) if (sgn < 0 or abs(x) > 14) else None
    for x, z in [(-34, -40), (-20, -44), (-3, -47), (16, -42), (31, -39), (45, -46), (-52, -38), (-36, 44), (34, 46), (-48, 12), (50, 6)]:
        h = rs.uniform(3.2, 4.4); bpy.ops.mesh.primitive_cylinder_add(radius=.28, depth=h, location=(x, -z, h / 2)); bpy.context.object.data.materials.append(tm)
        for _ in range(7): blob(x + rs.normal(0, 1.7), z + rs.normal(0, 1.7), h + rs.uniform(.3, 3.4), rs.uniform(1.5, 2.4))
# ---------- light, camera ----------
wd = bpy.data.worlds.new("w"); S.world = wd; wd.use_nodes = True; N = wd.node_tree.nodes; K = wd.node_tree.links.new; bg = N["Background"]
if NIGHT:
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); r = N.new("ShaderNodeValToRGB"); K(tc.outputs["Generated"], sp.inputs[0]); K(sp.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (.30, .17, .10, 1); e[0].position = .0; e[1].color = (.016, .03, .075, 1); e[1].position = .42; n = e.new(.10); n.color = (.13, .12, .17, 1); K(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .55
else:
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); r = N.new("ShaderNodeValToRGB"); K(tc.outputs["Generated"], sp.inputs[0]); K(sp.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (.72, .80, .86, 1); e[0].position = 0; e[1].color = (.17, .34, .62, 1); e[1].position = .6; K(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    sd = bpy.data.lights.new("sun", "SUN"); sd.energy = 4.2; sd.angle = .012; sd.color = (1, .93, .82); so = bpy.data.objects.new("sun", sd); so.rotation_euler = (math.radians(G("sunh", 48.0)), 0, math.radians(G("sunaz", -38.0))); S.collection.objects.link(so)
if 1:
    for x, y, z, p in LIGHTS:
        if CUT < 9: continue
        ld = bpy.data.lights.new("l", "POINT"); ld.energy = p * (1.5 if NIGHT else .55); ld.color = (1, .86, .68); ld.shadow_soft_size = .12; lo_ = bpy.data.objects.new("l", ld); lo_.location = (x, -z, y); S.collection.objects.link(lo_)
c = [float(v) for v in A["cam"].split(",")]; cd = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cd); S.collection.objects.link(co); S.camera = co
from mathutils import Vector
p, q = Vector((c[0], -c[2], c[1])), Vector((c[3], -c[5], c[4])); co.location = p; co.rotation_euler = (q - p).to_track_quat("-Z", "Y").to_euler(); cd.angle = math.radians(c[6]); cd.clip_end = 900
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = G("spp", 64); S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 12; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03
S.render.resolution_x, S.render.resolution_y = (int(v) for v in A.get("size", "1600x900").split("x")); S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = G("exp", 0.0); S.render.filepath = OUT; S.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
