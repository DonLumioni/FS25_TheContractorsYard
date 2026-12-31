"""Drawing kit for the yard mock-ups: worn materials, walls with openings, roofs, clutter. y is up, +z is the front of a building."""
import bpy, math, random, re, numpy as np, xml.dom.minidom as md
from mathutils import Vector
T_ = "/tmp/ho/tex/"
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
lin = lambda c: tuple(((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1,)
MUD = (104, 84, 60)
def mat(name, c=(200, 200, 200), rough=.6, metal=0, tex=None, nrm=None, fade=.25, streak=0, splash=0, moss=0, rust=0, tint=None, glass=False, emit=0, nstr=1.0, bump=0, sh=1.3):
    """Paint or picture, then wear on top: fading, streaks from the rain, mud thrown up from the ground, moss, rust."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; K = m.node_tree.links.new; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    def tx(p, data=False):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p, check_existing=True)
        if data: t.image.colorspace_settings.name = "Non-Color"
        return t.outputs[0]
    if tex: col = tx(tex)
    else: r = N.new("ShaderNodeRGB"); r.outputs[0].default_value = lin(c); col = r.outputs[0]
    def mix(fac, a, col2, kind="MIX"):
        x = N.new("ShaderNodeMixRGB"); x.blend_type = kind; x.use_clamp = False
        if isinstance(fac, float): x.inputs[0].default_value = fac
        else: K(fac, x.inputs[0])
        K(a, x.inputs[1]); (K(col2, x.inputs[2]) if not isinstance(col2, tuple) else setattr(x.inputs[2], "default_value", col2)); return x.outputs[0]
    g = N.new("ShaderNodeNewGeometry"); pos = g.outputs["Position"]
    def noise(sc, det=5, ro=.6):
        v = N.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; v.inputs[1].default_value = sc; K(pos, v.inputs[0]); t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 1; t.inputs["Detail"].default_value = det; t.inputs["Roughness"].default_value = ro; K(v.outputs[0], t.inputs["Vector"]); return t.outputs[0]
    def rng(a, lo, hi, t0=0., t1=1.):
        r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; K(a, r.inputs[0]); [setattr(r.inputs[i + 1], "default_value", v) for i, v in enumerate((lo, hi, t0, t1))]; return r.outputs[0]
    def mul(a, c_):
        x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY"; K(a, x.inputs[0]); (K(c_, x.inputs[1]) if not isinstance(c_, float) else setattr(x.inputs[1], "default_value", c_)); return x.outputs[0]
    if tint: col = mix(tint[1], col, lin(tint[0]))
    if fade: f = noise((.35, .35, .5), 6); col = mix(1.0, col, rng(f, .3, .72, 1 - fade, 1 + fade), "MULTIPLY")
    if moss: col = mix(mul(mul(rng(noise((.8, .8, .8), 9, .72), .50, .66), rng(noise((.12, .12, .2), 3), .38, .62)), float(moss)), col, lin((104, 112, 58)))
    if streak: col = mix(mul(rng(noise((3.2, 3.2, .16), 5, .7), .5, .74), float(streak)), col, lin((58, 56, 44)))
    if rust: rf = mul(rng(noise((1.6, 1.6, .5), 9, .75), .52 - .14 * rust, .66 - .08 * rust), float(min(1, rust * 1.4))); col = mix(rf, col, mix(rng(noise((7, 7, 7)), .35, .65), mix(0.0, col, lin((118, 62, 36))), lin((84, 48, 34))))
    if splash:
        s = N.new("ShaderNodeSeparateXYZ"); K(pos, s.inputs[0]); a = N.new("ShaderNodeMath"); a.operation = "ADD"; K(s.outputs[2], a.inputs[0]); K(rng(noise((1.7, 1.7, 2.2), 8, .7), .3, .7, -.55, .55), a.inputs[1]); col = mix(mul(rng(a.outputs[0], sh, -.1), float(splash)), col, lin(MUD))
    K(col, b.inputs["Base Color"])
    if nrm: n = N.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value = nstr; K(tx(nrm, True), n.inputs["Color"]); K(n.outputs[0], b.inputs["Normal"])
    if bump: u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .5; u.inputs["Distance"].default_value = .05; K(noise((bump,) * 3, 8, .7), u.inputs["Height"]); K(u.outputs[0], b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value = lin(c); b.inputs["Emission Strength"].default_value = emit
    if glass:
        o = N["Material Output"]; t = N.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (.62, .68, .66, 1); g_ = N.new("ShaderNodeBsdfGlossy"); g_.inputs["Roughness"].default_value = .06; g_.inputs[0].default_value = (.8, .85, .9, 1); x = N.new("ShaderNodeMixShader"); fr = N.new("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.9; K(fr.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(g_.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0])
    return m
def pic(n): return dict(tex=T_ + n + ".png", nrm=T_ + n + "N.png")
MATS = dict(
    brick=mat("brick", rough=.9, **pic("brick"), fade=.25, streak=.35, splash=.75, moss=.25), sand=mat("sand", rough=.95, **pic("sand"), nstr=1.3, fade=.3, streak=.45, splash=.6, moss=.35), ashlar=mat("ashlar", tex=T_ + "ashlar.png", rough=.9, fade=.25, streak=.4, splash=.5, moss=.3),
    green=mat("green", (40, 68, 51), .55, fade=.32, streak=.5, splash=.8, rust=.12), anth=mat("anth", (56, 60, 63), .55, fade=.3, streak=.4, splash=.6), galv=mat("galv", (158, 162, 162), .5, .6, fade=.3, streak=.35, splash=.5, rust=.3), roofing=mat("roofing", (66, 68, 69), .7, fade=.35, moss=.65, streak=.3), tin=mat("tin", (120, 104, 92), .9, 0, fade=.3, rust=.8, streak=.45, moss=.2), slate=mat("slate", rough=.92, tex=T_ + "slate.png", nrm=T_ + "slateN.png", fade=.3, moss=.7),
    rooflight=mat("rooflight", (178, 186, 172), .5, fade=.3, moss=.7, streak=.4), larch=mat("larch", rough=.85, **pic("larch"), tint=((120, 104, 86), .45), fade=.3, streak=.4, splash=.5), boards=mat("boards", rough=.9, **pic("larch"), tint=((112, 102, 90), .62), fade=.4, streak=.55, splash=.6, moss=.2), tar=mat("tar", rough=.85, **pic("black"), tint=((92, 86, 78), .30), fade=.4, streak=.35, splash=.6),
    oak=mat("oak", (126, 96, 68), .85, fade=.45, streak=.5, splash=.5, bump=9), planks=mat("planks", tex=T_ + "larch.png", rough=.8, tint=((40, 70, 54), .86), fade=.35, streak=.4, splash=.7), white=mat("white", (214, 210, 198), .6, fade=.15, streak=.3, splash=.3), plaster=mat("plaster", (196, 190, 176), .9, fade=.2, splash=.3), liner=mat("liner", (150, 154, 150), .8, fade=.2, streak=.3, splash=.5), frame=mat("frame", (40, 43, 46), .5, fade=.2, splash=.4), concrete=mat("concrete", (146, 141, 130), .92, fade=.35, moss=.3, splash=.35, sh=.4, bump=5), dark=mat("dark", (26, 26, 27), .8, splash=.4), iron=mat("iron", (34, 34, 35), .6, .4, rust=.25), rubber=mat("rubber", (30, 30, 30), .9, splash=.55, sh=1.6), glass=mat("glass", glass=True), lamp=mat("lamp", (255, 240, 214), emit=2.5),
    red=mat("red", (136, 40, 32), .5, fade=.25, splash=.6, rust=.25), yellow=mat("yellow", (206, 158, 34), .55, fade=.2, splash=.4, rust=.2), blue=mat("blue", (44, 78, 116), .5, fade=.25, splash=.6, rust=.2), straw=mat("straw", (164, 138, 88), 1, fade=.5, streak=.4, bump=22), pale=mat("pale", (216, 218, 210), .5, fade=.2, splash=.5, streak=.3), pallet=mat("pallet", (156, 126, 88), .95, fade=.45, streak=.3), weed=mat("weed", (92, 108, 48), 1, fade=.5), screen=mat("screen", (170, 40, 26), emit=1.2), bag=mat("bag", (222, 218, 204), .8, fade=.15, splash=.5, bump=8), chrome=mat("chrome", (170, 172, 172), .35, .9), pot=mat("pot", (160, 88, 58), .9, fade=.3, streak=.4), net=mat("net", (58, 96, 62), .7), whitep=mat("whitep", (214, 212, 202), .8, fade=.35, splash=.5))
VERT = {"boards", "tar", "planks"}      # boards that run up the wall
class Mesh:
    def __init__(s): s.v, s.f, s.uv = [], [], []
class B:
    """One building with its own place: x, z and a turn (the front looks along +z before turning)."""
    def __init__(s, name, x=0, z=0, turn=0):
        s.n, s.M, s.tf = name, {}, []; s.place(x, z, turn); s.col = bpy.data.collections.new(name); S.collection.children.link(s.col); s.r = random.Random(name)
    def place(s, x, z, turn): s.x, s.z, s.a = x, z, math.radians(turn)
    def out(s, p):
        for f in reversed(s.tf): p = f(p)
        c, q = math.cos(s.a), math.sin(s.a); return (p[0] * c + p[2] * q + s.x, -(-p[0] * q + p[2] * c + s.z), p[1])
    def poly(s, m, pts, uv=None):
        q = s.M.setdefault(m, Mesh()); k = len(q.v); q.v += [s.out(p) for p in pts]; q.f.append(tuple(range(k, k + len(pts))))
        if uv is None:
            n = np.zeros(3); P = np.array(pts, float)
            for i in range(1, len(pts) - 1): n += np.cross(P[i] - P[0], P[i + 1] - P[0])
            a = int(np.abs(n).argmax()); uv = [(p[2], p[1]) if a == 0 else (p[0], p[2]) if a == 1 else (p[0], p[1]) for p in pts]
            if m in VERT and a != 1: uv = [(v, u) for u, v in uv]
        k_ = 1 / 3.0 if m in ("sand",) else 1 / 1.4 if m == "ashlar" else 1.0
        q.uv += [(u * k_, v * k_) for u, v in uv]
    def prism(s, m, pts, vec):
        e = [tuple(np.add(p, vec)) for p in pts]; s.poly(m, pts); s.poly(m, e[::-1]); n = len(pts)
        for i in range(n): j = (i + 1) % n; s.poly(m, [pts[i], pts[j], e[j], e[i]])
    def box(s, m, lo, hi):
        lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
        if min(hi - lo) < .0008: return
        s.k = (getattr(s, "k", 0) * 7 + 3) % 11; e = .0004 + s.k * .0003; lo, hi = lo - e, hi + e          # no two faces in exactly the same place
        x0, y0, z0 = map(float, lo); x1, y1, z1 = map(float, hi)
        for p in ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]): s.poly(m, p)
    def beam(s, m, a, b, w=.2, h=None):
        """A square bar from a to b."""
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, (0, 1, 0)) if abs(d[1]) < .95 else np.array((1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); u, v = u * w / 2, v * (h or w) / 2
        s.prism(m, [tuple(a + i * u + j * v) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], b - a)
    def cyl(s, m, a, b, r, n=16, r2=None):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, (0, 1, 0)) if abs(d[1]) < .9 else np.array((1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); r2 = r if r2 is None else r2
        A_ = [tuple(a + r * (math.cos(t) * u + math.sin(t) * v)) for t in np.arange(n) * 2 * math.pi / n]; C = [tuple(b + r2 * (math.cos(t) * u + math.sin(t) * v)) for t in np.arange(n) * 2 * math.pi / n]
        s.poly(m, A_); s.poly(m, C[::-1]); [s.poly(m, [A_[i], A_[(i + 1) % n], C[(i + 1) % n], C[i]]) for i in range(n)]
    def at(s, x, y, z, turn=0, scale=1):
        """Everything drawn inside 'with' sits at this place."""
        c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn)); f = lambda p: ((p[0] * c + p[2] * q) * scale + x, p[1] * scale + y, (-p[0] * q + p[2] * c) * scale + z)
        class W:
            def __enter__(_): s.tf.append(f)
            def __exit__(_, *a): s.tf.pop()
        return W()
    def make(s):
        for m, q in s.M.items():
            me = bpy.data.meshes.new(s.n + m); me.from_pydata(q.v, [], q.f); u = me.uv_layers.new(); u.data.foreach_set("uv", np.array(q.uv, "f").ravel()); me.materials.append(MATS[m]); o = bpy.data.objects.new(s.n + m, me); s.col.objects.link(o)
    def light(s, x, y, z, p=60, col=(1, .84, .62)):
        l = bpy.data.lights.new("l", "POINT"); l.energy = p; l.color = col; l.shadow_soft_size = .2; o = bpy.data.objects.new("l", l); o.location = s.out((x, y, z)); s.col.objects.link(o)
class Wall:
    """a runs along the wall, d is the distance outwards from the outside face."""
    def __init__(w, b, side, L, W):
        w.b, w.side = b, side; w.x = side in ("front", "back"); w.o = 1 if side in ("front", "right") else -1; w.c = (W if w.x else L) / 2 * w.o; w.h = (L if w.x else W) / 2 - .012
    def at(w, a, y, d): d = w.c + w.o * d; return (a, y, d) if w.x else (d, y, a)
    def box(w, m, a0, a1, y0, y1, d0, d1): w.b.box(m, w.at(a0, y0, d0), w.at(a1, y1, d1))
    def prism(w, m, pts, d0, d1): w.b.prism(m, [w.at(a, y, d0) for a, y in pts], np.subtract(w.at(0, 0, d1), w.at(0, 0, d0)))
def shed(b, L, W, prof, walls, wall, base=None, bh=1.2, th=.3, post="galv", corner=None, floor="concrete", trim="frame", stonework=False, frames=True, inner="liner"):
    """prof: (z, y) points of the underside of the roof, back to front. walls: side -> openings (from, to, sill, head, kind, extra) or None for no wall."""
    zs = [p[0] for p in prof]; ys = [p[1] for p in prof]; top = lambda z: float(np.interp(z, zs, ys))
    b.top, b.L, b.W = top, L, W; b.box(floor, (-L / 2, -.3, -W / 2), (L / 2, .03, W / 2))
    for side, holes in walls.items():
        if holes is None: continue
        w = Wall(b, side, L, W); ends = -w.h, w.h; tp = (lambda a, c=w.c: top(c - w.o * .05)) if w.x else top; brk = [] if w.x else zs
        holes = sorted(holes, key=lambda q: q[0])
        def skin(m, p, q, y0, y1f, d0, d1):
            g = [p, *[z for z in brk if p < z < q], q]; pts = [(p, y0), (q, y0)] + [(a, y1f(a)) for a in reversed(g)]
            if min(y1f(p), y1f(q)) <= y0 + .002 and len(g) == 2: return
            w.prism(m, pts, d0, d1)
        def ribs(m, p, q, y0, y1f):
            P, D0, D1 = .25, .0, .035; br = [p, q] + [z for z in brk if p < z < q]
            for i in range(math.floor(p / P), math.ceil(q / P) + 1): br += [v for v in (i * P, i * P + .14, i * P + .165, i * P + .225) if p < v < q]
            br = sorted(set(round(v, 4) for v in br)); dat = lambda a: float(np.interp((a / P - math.floor(a / P + 1e-6)) * P, (0, .14, .165, .225, .25), (D0, D0, D1, D1, D0)))
            for u, v in zip(br, br[1:]): b.poly(m, [w.at(u, y0, dat(u)), w.at(v, y0, dat(v)), w.at(v, y1f(v), dat(v)), w.at(u, y1f(u), dat(u))])
        def piece(p, q, y0, y1f, pillar=False):
            if q - p < .01: return
            if pillar and q - p < .75:
                c = (p + q) / 2
                if post == "oak":
                    w.box("oak", c - .14, c + .14, .35, min(y1f(c), 99), -.29, -.01); w.box("ashlar", c - .22, c + .22, 0, .36, -.37, .07)
                    for g in (-1, 1): b.beam("oak", w.at(c, y1f(c) - 1.0, -.15), w.at(c + g * .85, y1f(c) - .1, -.15), .16)
                elif post == "stone": w.box("sand", p, q, 0, y1f(c), -th, 0)
                else:
                    for d in (-.27, -.03): w.box("galv", c - .12, c + .12, .0, y1f(c), d - .012, d + .012)
                    w.box("galv", c - .008, c + .008, .0, y1f(c), -.27, -.03); w.box("yellow", c - .15, c + .15, .0, 1.1, -.30, .01)
                return
            if base and y0 < bh: skin(base, p, q, y0, lambda a: min(bh, y1f(a)), -th, .0)
            y = max(y0, bh) if base else y0
            if wall in ("green", "anth", "galv", "tin"): skin(inner, p, q, y, y1f, -th, -.03) if min(y1f(p), y1f(q)) > y or not w.x else None; ribs(wall, p, q, y, y1f) if max(y1f(p), y1f(q)) > y else None
            else: skin(wall, p, q, y, y1f, -th, -.005)
        x = ends[0]
        if holes and all(h[4] == "open" for h in holes): head = max(h[3] for h in holes)
        for i_, h in enumerate(holes + [(ends[1], ends[1], 0, 0, None)]):
            nx = holes[i_ + 1][0] if i_ + 1 < len(holes) else ends[1]; s_, e, sill, hd, kind = h[:5]; ex = h[5] if len(h) > 5 else 0; prev_open = x == ends[0] or lastopen
            piece(x, s_, 0, tp, pillar=(kind == "open" or (kind is None and holes and holes[-1][4] == "open")) and (s_ - x) < .75)
            if kind == "open" and s_ - x < .75 or (kind is None and holes and holes[-1][4] == "open" and s_ - x < .75): pass
            lastopen = kind == "open"
            if kind:
                if sill: piece(s_, e, 0, lambda a: sill)
                if kind == "open": piece(s_ - (s_ - x if x == ends[0] and s_ - x < .75 else (s_ - x) / 2 - .001 if s_ - x < .75 else 0), e + (nx - e if nx == ends[1] and nx - e < .75 else (nx - e) / 2 - .001 if nx - e < .75 else 0), hd, tp) if post != "oak" else w.box("oak", s_ - .4, e + .4, hd, hd + .28, -.29, -.01)
                elif kind != "arch": piece(s_, e, hd, tp)
                opening(b, w, s_, e, sill, hd, kind, ex, th, tp, stonework, wall, base)
            x = e
        if base and not stonework:
            seg = []; x = ends[0]
            for h in holes + [(ends[1], ends[1], 0, 0, None)]:
                if h[2] < bh: seg.append((x, h[0])); x = h[1]
            for p, q in seg: w.box(trim, p, q, bh - .02, bh + .04, -.01, .05) if q - p > .75 else None
        if corner:
            for g in ends:
                if stonework:
                    y = 0; i = 0
                    while y < tp(g) - .1: l = .62 if (i + (not w.x)) % 2 else .34; y2 = min(y + .3, tp(g) - .02); w.box("ashlar", g, g - math.copysign(l, g), y + .008, y2 - .008, -.1, .035); y += .3; i += 1
                else: w.box(corner, g + math.copysign(.045, g), g - math.copysign(.16, g), 0, tp(g), -.05, .05)
        # weeds at the foot of the wall
        for _ in range(int(w.h * 2 * 1.6)):
            a = b.r.uniform(*ends)
            if any(h[0] - .2 < a < h[1] + .2 and h[2] == 0 for h in holes): continue
            weed(b, w.at(a, 0, b.r.uniform(.05, .3)))
    if frames:                                                     # steel or oak frames inside
        for i in range(max(1, round(L / 8))): b.light(-L / 2 + (i + .5) * L / max(1, round(L / 8)), min(top(0), 6) - .7, 0, 170)
        n = max(1, round(L / 6)); m = "oak" if stonework or post == "oak" else "galv"; s_ = .28 if m == "oak" else .22
        for x in getattr(b, "framex", None) or [-L / 2 + i * L / n for i in range(1, n)]:
            for p, q in zip(prof, prof[1:]): b.beam(m, (x, p[1] - .16, p[0] * .985), (x, q[1] - .16, q[0] * .985), s_ * .6, s_)
            for z in (zs[0] + th + .12, zs[-1] - th - .12):
                if (walls.get("front") if z > 0 else walls.get("back")) is not None: b.box(m, (x - .09, 0, z - .13), (x + .09, top(z), z + .13))
            if m == "oak": b.beam(m, (x, ys[0], zs[0] + th), (x, ys[-1], zs[-1] - th), .22)
def weed(b, p, k=1):
    r = b.r
    for _ in range(6):
        a = r.uniform(0, 6.28); h = r.uniform(.12, .42) * k; l = r.uniform(.03, .16); q = (p[0] + r.gauss(0, .06), p[1], p[2] + r.gauss(0, .06)); c, s_ = math.cos(a), math.sin(a); b.poly("weed", [(q[0] - s_ * .02, q[1], q[2] + c * .02), (q[0] + s_ * .02, q[1], q[2] - c * .02), (q[0] + c * l, q[1] + h, q[2] + s_ * l)])
def leafs(b, w, s_, e, y0, h, m, ang, kind="barn"):
    """Pair of doors hung at the sides, opened by ang."""
    for hinge, free, g in ((s_, (s_ + e) / 2 - .01, 1), (e, (s_ + e) / 2 + .01, -1)):
        o = w.at(hinge, 0, .02); hh = ang if isinstance(ang, (int, float)) else ang[0 if g > 0 else 1]; t = math.radians(hh) * g; L_ = abs(free - hinge)
        def P(u, y, d): a = hinge + g * (u * math.cos(t) - 0) ; dd = .02 + u * abs(math.sin(t)); n = (-g * math.sin(t) * 1, math.cos(t)); return w.at(hinge + g * u * math.cos(t) - g * d * abs(math.sin(t)) * (1 if True else 0), y, .02 + u * abs(math.sin(t)) + d * math.cos(t))
        def bx(m_, u0, u1, y0_, y1_, d0, d1): b.prism(m_, [P(u0, y0_, d0), P(u1, y0_, d0), P(u1, y1_, d0), P(u0, y1_, d0)], np.subtract(P(u0, y0_, d1), P(u0, y0_, d0)))
        n = max(3, round(L_ / .2))
        for i in range(n): bx(m, i * L_ / n + .006, (i + 1) * L_ / n - .006, y0 + b.r.uniform(.03, .09), h - .01, .0, .04)
        for y in (y0 + .35, (y0 + h) / 2, h - .35): bx("iron", .0, L_ * .8, y - .035, y + .035, .04, .052); bx("oak", .05, L_ - .03, y - .08, y + .08, -.045, .0)
def opening(b, w, s_, e, sill, hd, kind, ex, th, tp, stonework, wall, base):
    c = (s_ + e) / 2
    if kind == "open": return
    if stonework and kind != "arch":
        y = sill; i = 0
        while y < hd - .02:
            for g, a in ((-1, s_), (1, e)): l = .36 if i % 2 else .2; w.box("ashlar", a, a + g * l, y + .006, min(y + .3, hd) - .006, -.1, .03)
            y += .3; i += 1
        w.box("ashlar" if not ex == "oak" else "oak", s_ - .3, e + .3, hd, hd + .3, -th, .04)
        if sill: w.box("ashlar", s_ - .2, e + .2, sill - .16, sill, -.2, .09)
    elif not stonework:
        for p, q, y0, y1 in ((s_ - .07, s_, sill, hd + .07), (e, e + .07, sill, hd + .07), (s_, e, hd, hd + .07)): w.box("frame", p, q, y0, y1, -.1, .055)
        if sill: w.box("frame", s_ - .1, e + .1, sill - .05, sill, -.1, .1)
    if kind == "shutter":
        op = ex or 0; w.box("galv", s_ - .1, e + .1, hd - .02, hd + .5, .03, .45); [w.box("galv", a - .06, a + .06, 0, hd, -.02, .1) for a in (s_ + .04, e - .04)]
        y = hd; low = sill + (hd - sill) * op; f = .11
        while y > low + .001: y2 = max(low, y - f); w.b.poly("shut", [w.at(s_, y2, .02), w.at(e, y2, .02), w.at(e, (y + y2) / 2, .055), w.at(s_, (y + y2) / 2, .055)]); w.b.poly("shut", [w.at(s_, (y + y2) / 2, .055), w.at(e, (y + y2) / 2, .055), w.at(e, y, .02), w.at(s_, y, .02)]); y = y2
        w.box("yellow", s_, e, low, low + .1, .0, .07)
        for a in (s_ - .32, e + .32): b.cyl("yellow", w.at(a, 0, .55), w.at(a, 1.1, .55), .09) if not sill else None
    elif kind == "dock":
        opening(b, w, s_, e, sill, hd, "shutter", ex, th, tp, False, wall, base); [w.box("rubber", a - .18, a + .18, sill - .75, sill - .1, 0, .22) for a in (s_ + .1, e - .1)]; w.box("galv", s_, e, sill - .12, sill, -.2, .3); [w.box("dark", a - .28, a + .28, sill, hd + .3, .02, .3) for a in (s_ - .3, e + .3)]; w.box("dark", s_ - .58, e + .58, hd + .05, hd + .6, .02, .46)
    elif kind == "door":
        m = "planks" if stonework else "steel"; w.box(m, s_ + .04, e - .04, .06, hd - .03, -.12, -.07); w.box("ashlar" if stonework else "concrete", s_ - .3, e + .3, -.1, .06, -.1, .9); w.box("iron", e - .22, e - .10, 1.02, 1.05, -.07, -.02)
        if stonework:
            for y in (.45, 1.65): w.box("iron", s_ + .05, e - .35, y, y + .05, -.07, -.058)
            for i in range(1, 6): a = s_ + (e - s_) * i / 6; w.box("dark", a - .006, a + .006, .08, hd - .05, -.0705, -.068)
        else: w.box("glass", c - .15, c + .15, 1.3, 1.9, -.068, -.062); w.box("dark", c - .15, c + .15, 1.3, 1.9, -.0699, -.066)
    elif kind == "win":
        d = -.16 if stonework else -.08; f = "white" if stonework else "frame"; n = max(1, round((e - s_) / (1.1 if not stonework else 1.0)))
        for i in range(n + 1): a = min(max(s_ + i * (e - s_) / n, s_ + .035), e - .035); w.box(f, a - .035, a + .035, sill, hd, d - .03, d + .03)
        for y in (sill + .035, hd - .035) + (((sill + hd) / 2,) if stonework else ()): w.box(f, s_, e, y - .035, y + .035, d - .03, d + .032)
        if stonework:
            for i in range(n * 3): a = s_ + (i + .5) * (e - s_) / n / 3 + (e - s_) / n / 6; w.box(f, a - .01, a + .01, sill, hd, d - .012, d + .014)
            for y in (sill * .75 + hd * .25, sill * .25 + hd * .75): w.box(f, s_, e, y - .01, y + .01, d - .012, d + .014)
        w.box("glass", s_ + .03, e - .03, sill + .03, hd - .03, d - .005, d + .005); w.box("plaster", s_ - .02, e + .02, sill, hd, -1.3, -1.28) if not ex else None
        if not ex: w.box("dark", s_ - .4, e + .4, sill - .3, sill + .05, -1.28, -.5)
    elif kind in ("barn", "arch"):
        if kind == "arch":
            r = (e - s_) / 2; sp = hd - r * .55; n = 12; arc = [(c - r * math.cos(math.pi * i / n), sp + .55 * r * math.sin(math.pi * i / n)) for i in range(n + 1)]; t0 = tp(c)
            for (a0, y0), (a1, y1) in zip(arc, arc[1:]): w.prism(wall, [(a0, y0), (a1, y1), (a1, tp(a1)), (a0, tp(a0))], -th, -.005)
            for i, ((a0, y0), (a1, y1)) in enumerate(zip(arc, arc[1:])):
                k = .36 if i % 2 else .46; o = lambda a, y: (c + (a - c) * (1 + k / r), sp + (y - sp) * (1 + k / (.55 * r))); w.prism("ashlar", [(a0, y0), (a1, y1), o(a1, y1), o(a0, y0)], -th - .012, .035)
            y = 0; i = 0
            while y < sp - .02:
                for g, a in ((-1, s_), (1, e)): l = .5 if i % 2 else .3; w.box("ashlar", a, a + g * l, y + .006, min(y + .32, sp) - .006, -th - .012, .03)
                y += .32; i += 1
            if ex is None: return
            hd = sp + .1
            if ex == 0 or ex == (0, 0): w.prism("planks", [(s_, sp)] + [p for p in arc] + [(e, sp)], -.1, -.05)
        leafs(b, w, s_, e, .02, hd, "planks" if stonework or wall in VERT else "steel", ex or 0)
    elif kind == "slide":                                              # a big sheeted door on a rail
        W_ = e - s_; off = ex * W_; w.box("galv", s_ - .3, e + max(.3, off + .1), hd + .05, hd + .2, .03, .22); m = "planks" if stonework or wall in VERT else "shut"; n = int(W_ / .22)
        for i in range(n): a = s_ + off + i * W_ / n; w.box(m, a + .006, a + W_ / n - .006, .08 + b.r.uniform(0, .05), hd + .06, .06, .1)
        for y in (.5, hd / 2, hd - .3): w.box("galv" if m == "shut" else "oak", s_ + off, e + off, y - .06, y + .06, .1, .125)
def roof(b, L, prof, kind="roofing", eave=.4, gable=.3, lights=(), sag=.0, gut="galv", drop=True, lift=.1, trim="frame"):
    """Covers every slope of the profile. kind: roofing or tin (ribbed), slate (laid in courses)."""
    n = len(prof); P = [(z, y + lift) for z, y in prof]
    def ext(p, q, d): k = d / math.hypot(p[0] - q[0], p[1] - q[1]); return (p[0] + (p[0] - q[0]) * k, p[1] + (p[1] - q[1]) * k)
    Q = [ext(P[0], P[1], eave)] + P[1:-1] + [ext(P[-1], P[-2], eave)]; x0, x1 = -L / 2 - gable, L / 2 + gable; sg = lambda x, t: -sag * math.sin(math.pi * (x - x0) / (x1 - x0)) * (1 + .35 * math.sin(x * 1.3)) * (.35 + .65 * t); hi = max(range(n), key=lambda i: Q[i][1])
    for i in range(n - 1):
        a, c = Q[i], Q[i + 1]; ln = math.hypot(c[0] - a[0], c[1] - a[1]); nz, ny = -(c[1] - a[1]) / ln, (c[0] - a[0]) / ln
        if kind == "slate":
            lo, up = (a, c) if a[1] < c[1] else (c, a); rows = max(1, round(ln / .28)); xs = np.linspace(x0, x1, 13)
            for r in range(rows):
                t0, t1 = r / rows, (r + 1) / rows; p = lambda t, k, x: (x, lo[1] + (up[1] - lo[1]) * t + ny * k + sg(x, t), lo[0] + (up[0] - lo[0]) * t + nz * k)
                for u, v in zip(xs, xs[1:]):
                    b.poly("slate", [p(t0, .055, u), p(t0, .055, v), p(t1, .03, v), p(t1, .03, u)], [(u / 4 + i * .3, t0 * ln / 4), (v / 4 + i * .3, t0 * ln / 4), (v / 4 + i * .3, t1 * ln / 4), (u / 4 + i * .3, t1 * ln / 4)]); b.poly("dark", [p(t0, .02, u), p(t0, .02, v), p(t0, .054, v), p(t0, .054, u)])
            [b.poly("oak", [(u, a[1] - .03 + sg(u, a[1] >= c[1]), a[0]), (v, a[1] - .03 + sg(v, a[1] >= c[1]), a[0]), (v, c[1] - .03 + sg(v, c[1] > a[1]), c[0]), (u, c[1] - .03 + sg(u, c[1] > a[1]), c[0])]) for u, v in zip(xs, xs[1:])]
        else:
            pit, D = (.333, .04) if kind != "tin" else (.15, .03); br = {x0, x1, *[v for q in lights for v in q]}
            for k in range(math.floor(x0 / pit), math.ceil(x1 / pit) + 1): br |= {k * pit + o * pit for o in ((0, .57, .65, .92) if kind != "tin" else (0, .25, .5, .75))}
            br = sorted(round(v, 4) for v in br if x0 <= v <= x1); h = (lambda x: D * float(np.interp(x / pit - math.floor(x / pit + 1e-6), (0, .57, .65, .92, 1), (0, 0, 1, 1, 0)))) if kind != "tin" else (lambda x: D / 2 * (1 + math.cos(2 * math.pi * x / pit)))
            for u, v in zip(br, br[1:]):
                lit = any(p <= (u + v) / 2 <= q for p, q in lights) and ln > 2; st = [(0, 1, kind)] if not lit else [(0, .22, kind), (.22, .78, "rooflight"), (.78, 1, kind)]
                for t0, t1, m in st: g = lambda x, t: (x, a[1] + (c[1] - a[1]) * t + ny * h(x) + sg(x, t if a[1] < c[1] else 1 - t), a[0] + (c[0] - a[0]) * t + nz * h(x)); b.poly(m, [g(u, t0), g(v, t0), g(v, t1), g(u, t1)])
            xs = np.linspace(x0 + .02, x1 - .02, 25); sl = lambda x, up: sg(x, 1 if up else 0) - .05
            if not lights: [b.poly("liner" if kind != "tin" else "tin", [(u, a[1] + sl(u, a[1] >= c[1]), a[0]), (v, a[1] + sl(v, a[1] >= c[1]), a[0]), (v, c[1] + sl(v, c[1] > a[1]), c[0]), (u, c[1] + sl(u, c[1] > a[1]), c[0])]) for u, v in zip(xs, xs[1:])]
        for x in (x0, x1): b.prism(trim, [(x - .025, a[1] + .06, a[0]), (x - .025, c[1] + .06, c[0]), (x - .025, c[1] - .2, c[0]), (x - .025, a[1] - .2, a[0])], (.05, 0, 0))
    if 0 < hi < n - 1: xs = np.linspace(x0, x1, 13); [b.prism("ashlar" if kind == "slate" else kind, [(u, Q[hi][1] + sg(u, 1) + .02, Q[hi][0] - .17), (u, Q[hi][1] + sg(u, 1) + .13, Q[hi][0]), (u, Q[hi][1] + sg(u, 1) + .02, Q[hi][0] + .17)], (v - u - .015 * (kind == "slate"), sg(v, 1) - sg(u, 1), 0)) for u, v in zip(xs, xs[1:])]
    if gut:
        for q, o in ((Q[0], -1), (Q[-1], 1)):
            if q[1] > min(Q[0][1], Q[-1][1]) + .5: continue
            z = q[0] + o * .06; b.cyl(gut, (x0, q[1] - .03, z), (x1, q[1] - .03, z), .075, 10)
            if drop:
                for x in (-L / 2 + .25, L / 2 - .25): b.cyl(gut, (x, 0.1, prof[0 if o < 0 else -1][0] + o * .1), (x, q[1] - .35, prof[0 if o < 0 else -1][0] + o * .1), .05, 8); b.beam(gut, (x, q[1] - .36, prof[0 if o < 0 else -1][0] + o * .1), (x, q[1] - .05, z), .08)
def gableprof(W, eaves, pitch): return [(-W / 2, eaves), (0, eaves + W / 2 * math.tan(math.radians(pitch))), (W / 2, eaves)]
def lampw(b, x, y, z, o=1):
    b.box("frame", (x - .2, y, z), (x + .2, y + .1, z + o * .28)); b.box("lamp", (x - .17, y - .012, z + o * .04), (x + .17, y, z + o * .25))
def lantern(b, x, y, z): b.box("iron", (x - .09, y - .02, z), (x + .09, y, z + .2)); b.box("lamp", (x - .06, y, z + .04), (x + .06, y + .2, z + .16)); b.box("iron", (x - .1, y + .2, z), (x + .1, y + .24, z + .2))
def chimney(b, x, y0, y1, z=0, pots=2): b.box("sand", (x - .4, y0, z - .55), (x + .4, y1, z + .55)); b.box("ashlar", (x - .5, y1, z - .65), (x + .5, y1 + .15, z + .65)); [b.cyl("pot", (x, y1 + .15, z + d), (x, y1 + .75, z + d), .14, 12, .11) for d in ((-.28, .28) if pots == 2 else (0,))]
# ---------- things lying about ----------
def pallet(b, x, y, z, t=0):
    with b.at(x, y, z, t): [b.box("pallet", (-.6, 0, d - .05), (.6, .1, d + .05)) for d in (-.45, 0, .45)]; [b.box("pallet", (-.6 + i * .2, .1, -.5), (-.6 + i * .2 + .15, .125, .5)) for i in range(6)]
def pallets(b, x, z, n, t=0): [pallet(b, x + b.r.uniform(-.05, .05), i * .125, z + b.r.uniform(-.05, .05), t + b.r.uniform(-4, 4)) for i in range(n)]
def ibc(b, x, z, t=0, m="pale"):
    with b.at(x, 0, z, t):
        pallet(b, 0, 0, 0); b.box(m, (-.54, .14, -.46), (.54, 1.12, .46)); b.cyl("dark", (0, 1.12, 0), (0, 1.18, 0), .12, 12); b.cyl("red", (0, .22, .46), (0, .22, .56), .05, 8)
        for y in (.2, .45, .7, .95, 1.14): [b.beam("galv", p, q, .025) for p, q in (((-.57, y, .49), (.57, y, .49)), ((-.57, y, -.49), (.57, y, -.49)), ((-.57, y, -.49), (-.57, y, .49)), ((.57, y, -.49), (.57, y, .49)))]
        for i in range(6): [b.beam("galv", (-.57 + i * .228, .14, d), (-.57 + i * .228, 1.15, d), .022) for d in (-.49, .49)]
        for i in range(1, 5): [b.beam("galv", (d, .14, -.49 + i * .196), (d, 1.15, -.49 + i * .196), .022) for d in (-.57, .57)]
def drum(b, x, z, m="blue", y=0): b.cyl(m, (x, y, z), (x, y + .88, z), .29, 18); [b.cyl(m, (x, y + v, z), (x, y + v + .03, z), .305, 18) for v in (.28, .58, .85)]
def wheel(b, x, y, z, r, w, rim="yellow", ax=(1, 0, 0), lug=True):
    ax = np.array(ax, float); c = np.array((x, y, z)); b.cyl("rubber", c - ax * w / 2, c + ax * w / 2, r * .97, 28); [b.cyl(rim, c + ax * g * (w / 2 - .01), c + ax * g * (w / 2 + .012), r * .56, 20) for g in (-1, 1)]; [b.cyl("dark", c + ax * g * w / 2, c + ax * g * (w / 2 + .05), r * .16, 10) for g in (-1, 1)]
    if lug:
        u = np.cross(ax, (0, 1, 0)); n = 22
        for i in range(n):
            t = 2 * math.pi * i / n
            for g in (-1, 1): t2 = t + g * .07; d = u * math.cos(t2) + np.array((0, 1, 0)) * math.sin(t2); b.beam("rubber", c + d * r * .985 + ax * g * .02, c + d * r * .985 + ax * g * w * .49 + (u * -math.sin(t2) + np.array((0, 1, 0)) * math.cos(t2)) * .1, .05, .06)
def tyres(b, x, z, n, r=.55):
    for i in range(n): dx, dz = b.r.uniform(-.06, .06), b.r.uniform(-.06, .06); b.cyl("rubber", (x + dx, i * .26, z + dz), (x + dx, i * .26 + .25, z + dz), r, 20); b.cyl("dark", (x + dx, i * .26 + .2, z + dz), (x + dx, i * .26 + .252, z + dz), r * .58, 16)
def bale(b, x, y, z, t=0, m="straw"):
    with b.at(x, y, z, t): b.cyl(m, (-.6, .62, 0), (.6, .62, 0), .62, 24)
def bigbag(b, x, y, z, m="bag"): b.prism(m, [(x - .42, y, z - .42), (x + .42, y, z - .42), (x + .42, y, z + .42), (x - .42, y, z + .42)], (0, .2, 0)); b.box(m, (x - .48, y + .15, z - .48), (x + .48, y + .85, z + .48)); b.box(m, (x - .4, y + .85, z - .4), (x + .4, y + .95, z + .4)); [b.beam(m, (x + i * .38, y + .9, z + j * .38), (x + i * .1, y + 1.2, z + j * .1), .05, .02) for i in (-1, 1) for j in (-1, 1)]
def trough(b, x, z, t=0, m="galv"):
    with b.at(x, 0, z, t): [b.box(m, *q) for q in (((-1.1, 0, -.35), (1.1, .12, .35)), ((-1.1, 0, -.35), (1.1, .6, -.27)), ((-1.1, 0, .27), (1.1, .6, .35)), ((-1.1, 0, -.35), (-1.02, .6, .35)), ((1.02, 0, -.35), (1.1, .6, .35)))]; b.box("dark", (-1.02, .3, -.27), (1.02, .5, .27))
def logs(b, x, z, t=0, n=5):
    with b.at(x, 0, z, t): [b.cyl("oak", (-1.4 + b.r.uniform(-.2, .2), .16 + j * .27, (i + j * .5) * .32), (1.4 + b.r.uniform(-.2, .2), .16 + j * .27, (i + j * .5) * .32), .155, 10) for j in range(n) for i in range(n - j)]
def fence(b, pts, m="oak", h=1.2):
    for p, q in zip(pts, pts[1:]):
        L_ = math.dist(p, q); n = max(1, round(L_ / 2.4))
        for i in range(n + 1): x, z = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n; b.box(m, (x - .06, 0, z - .06), (x + .06, h + .1, z + .06))
        for y in (.4, .75, 1.1): b.beam(m, (p[0], y, p[1]), (q[0], y, q[1]), .04, .1)
def gate(b, x0, x1, z, m="galv", t=0):
    with b.at(x0, 0, z, t):
        w = x1 - x0; [b.cyl(m, (0, y, 0), (w, y, 0), .022, 8) for y in (.2, .38, .56, .76, .98, 1.2)]; [b.cyl(m, (x, .2, 0), (x, 1.2, 0), .024, 8) for x in (0, w / 2, w)]; b.beam(m, (0, .2, 0), (w / 2, 1.2, 0), .03); b.beam(m, (w, .2, 0), (w / 2, 1.2, 0), .03)
def tractor(b, x, z, t=0, m="red", y=0):
    """A plain tractor without a make."""
    with b.at(x, y, z, t):
        for g in (-1, 1): wheel(b, g * .88, .88, -.95, .88, .52, "pale"); wheel(b, g * .82, .62, 1.55, .62, .42, "pale")
        ex = lambda m_, pts, h: b.prism(m_, [(-h, p[1], p[0]) for p in pts], (2 * h, 0, 0))
        ex("dark", [(-1.3, .6), (2.1, .65), (2.1, 1.0), (-1.3, 1.1)], .27); ex(m, [(.35, 1.02), (2.2, 1.0), (2.36, 1.2), (2.3, 1.52), (1.9, 1.68), (.35, 1.82)], .36); ex("dark", [(2.2, 1.04), (2.37, 1.2), (2.325, 1.45), (2.2, 1.45)], .3); [b.box("lamp", (g * .24 - .07, 1.28, 2.33), (g * .24 + .07, 1.4, 2.36)) for g in (-1, 1)]
        [b.box("dark", (g * .361, 1.15, .7 + i * .2), (g * .366, 1.55, .82 + i * .2)) for g in (-1, 1) for i in range(5)]
        ex("dark", [(-1.15, 1.05), (.38, 1.05), (.38, 1.3), (-1.15, 1.5)], .62); cab = [(-1.2, 1.45), (.36, 1.3), (.16, 2.62), (-1.05, 2.62)]
        for g in (-1, 1): b.poly("glass", [(g * .68, p[1], p[0]) for p in cab]); [b.beam("dark", (g * .68, p[1], p[0]), (g * .68, q[1], q[0]), .07) for p, q in zip(cab, cab[1:] + cab[:1])]; b.beam("dark", (g * .68, 1.4, -.45), (g * .68, 2.62, -.45), .06)
        for p, q in ((cab[1], cab[2]), (cab[3], cab[0])): b.poly("glass", [(-.68, p[1], p[0]), (.68, p[1], p[0]), (.68, q[1], q[0]), (-.68, q[1], q[0])])
        ex(m, [(-1.25, 2.62), (.36, 2.62), (.26, 2.8), (-1.1, 2.8)], .76); b.box("dark", (-.25, 1.45, -.75), (.25, 1.6, -.25)); b.box("dark", (-.25, 1.6, -.8), (.25, 2.15, -.68)); b.cyl("dark", (0, 1.7, -.05), (0, 1.75, -.03), .2, 14)
        for g in (-1, 1):
            arc = [(-.95 + 1.0 * math.cos(math.radians(d)), .88 + 1.0 * math.sin(math.radians(d))) for d in range(25, 171, 18)]; [b.prism(m, [(g * .62, p[1], p[0]), (g * 1.16, p[1], p[0]), (g * 1.16, q[1], q[0]), (g * .62, q[1], q[0])], (0, .035, 0)) for p, q in zip(arc, arc[1:])]
            arc = [(1.55 + .74 * math.cos(math.radians(d)), .62 + .74 * math.sin(math.radians(d))) for d in range(40, 150, 18)]; [b.prism("dark", [(g * .62, p[1], p[0]), (g * 1.04, p[1], p[0]), (g * 1.04, q[1], q[0]), (g * .62, q[1], q[0])], (0, .03, 0)) for p, q in zip(arc, arc[1:])]
        b.cyl("chrome", (.44, 1.5, .5), (.44, 2.75, .5), .05, 10); [b.beam("dark", (g * .4, .5, -1.5), (g * .45, .6, -2.1), .08) for g in (-1, 1)]
def trailer(b, x, z, t=0, m="green"):
    with b.at(x, 0, z, t):
        for g in (-1, 1): wheel(b, g * .95, .55, -.7, .55, .4, "pale", lug=False); wheel(b, g * .95, .55, -1.9, .55, .4, "pale", lug=False)
        b.box("dark", (-.45, .75, -3), (.45, .98, 2.6)); b.beam("dark", (0, .85, 2.5), (0, .6, 4.0), .16); b.box("dark", (-.05, 0, 3.4), (.05, .7, 3.5)); p = [(-1.15, 1.0), (1.15, 1.0), (1.25, 2.6), (-1.25, 2.6)]
        for i in (1, 3): q = (i + 1) % 4; b.prism(m, [(p[i][0], p[i][1], -3), (p[q][0], p[q][1], -3), (p[q][0], p[q][1], 2.7), (p[i][0], p[i][1], 2.7)], (.05 * (1 if i == 1 else -1), 0, 0))
        b.box(m, (-1.15, .98, -3), (1.15, 1.04, 2.7)); [b.prism(m, [(a, y, e) for a, y in p], (0, 0, .05)) for e in (-3, 2.65)]
        for i in range(8): [b.beam(m, (g * 1.2, 1.0, -2.95 + i * .8), (g * 1.31, 2.6, -2.95 + i * .8), .08) for g in (-1, 1)]
        [b.beam(m, (g * 1.29, 2.6, -3), (g * 1.29, 2.6, 2.7), .1) for g in (-1, 1)]; [b.box("red", (g * .9 - .1, .8, -3.05), (g * .9 + .1, .92, -3)) for g in (-1, 1)]
def cultivator(b, x, z, t=0, m="blue", w=3.0):
    with b.at(x, 0, z, t):
        for d in (-.8, 0, .8): b.beam(m, (-w / 2, .85, d), (w / 2, .85, d), .12); [b.beam("iron", (-w / 2 + .2 + i * .5 + (.25 if d == 0 else 0), .85, d), (-w / 2 + .2 + i * .5 + (.25 if d == 0 else 0), .02, d - .2), .05, .08) for i in range(int(w / .5) - (d == 0))]
        for g in (-.6, .6): b.beam(m, (g, .85, -.9), (g, .85, .9), .12); b.beam(m, (g, .85, .8), (g * .5, 1.5, 1.0), .1)
        for i in range(14): a = i * math.pi / 7; b.beam("iron", (-w / 2, .3 + .27 * math.sin(a), -1.4 + .27 * math.cos(a)), (w / 2, .3 + .27 * math.sin(a), -1.4 + .27 * math.cos(a)), .03)
        [b.beam(m, (g * w / 2 * .9, .85, -.8), (g * w / 2 * .9, .3, -1.4), .08) for g in (-1, 1)]
def gasbottles(b, x, z): [b.cyl(m, (x + i * .3, 0, z), (x + i * .3, 1.35, z), .11, 12) or b.cyl(m, (x + i * .3, 1.35, z), (x + i * .3, 1.5, z), .11, 12, .04) for i, m in enumerate(("red", "dark", "dark"))]; b.beam("iron", (x - .2, .9, z - .14), (x + .8, .9, z - .14), .04)
def skip(b, x, z, t=0, m="yellow"):
    with b.at(x, 0, z, t):
        o = [(-1.8, 1.25), (-1.0, .08), (1.0, .08), (1.8, 1.25)]
        for p, q in zip(o, o[1:]): b.prism(m, [(p[0], p[1], -.85), (q[0], q[1], -.85), (q[0], q[1], .85), (p[0], p[1], .85)], (0, .04, 0))
        [b.prism(m, [(p[0], p[1], g) for p in o], (0, 0, .04)) for g in (-.87, .83)]; [b.beam(m, (-1.8, 1.25, g), (1.8, 1.25, g), .09) for g in (-.87, .87)]; b.box("oak", (-.9, .6, -.5), (.8, 1.35, -.35)); b.beam("galv", (-.6, .5, .3), (1.1, 1.7, .1), .1)
def bin_(b, x, z, m="net", t=0):
    with b.at(x, 0, z, t): b.prism(m, [(-.27, .08, -.27), (.27, .08, -.27), (.27, .08, .27), (-.27, .08, .27)], (0, .85, 0)); b.box(m, (-.31, .93, -.33), (.31, 1.0, .33)); b.cyl("rubber", (-.27, .1, -.3), (.27, .1, -.3), .1, 10)
def cone(b, x, z): b.box("dark", (x - .18, 0, z - .18), (x + .18, .03, z + .18)); b.cyl("red", (x, .03, z), (x, .5, z), .13, 12, .03); b.cyl("whitep", (x, .25, z), (x, .35, z), .092, 12, .07)
def imported(b, key, Y="/tmp/y3/"):
    """A finished building of the mod, from its game files."""
    d = md.parse(f"/tmp/fh/{key}_text.i3d"); F = {e.getAttribute("fileId"): Y + e.getAttribute("filename")[3:] for e in d.getElementsByTagName("File")}; mm = {}; SH = {}
    for e in d.getElementsByTagName("Material"):
        n = e.getAttribute("name"); c = [255 * float(v) ** (1 / 2.2) for v in (e.getAttribute("diffuseColor") or "1 1 1 1").split()][:3]; s = [float(v) for v in e.getAttribute("specularColor").split()]; q = lambda t: next((F[k.getAttribute("fileId")] for k in e.getElementsByTagName(t)), None)
        mm[e.getAttribute("materialId")] = MATS["glass"] if n == "glassMat" else mat(n, c, 1 - s[0], s[2], q("Texture"), q("Normalmap"), fade=.15, streak=.2, splash=.3)
    for e in d.getElementsByTagName("IndexedTriangleSet"): V = e.getElementsByTagName("v"); SH[e.getAttribute("shapeId")] = ([tuple(float(x) for x in v.getAttribute("p").split()) for v in V], np.array([[float(x) for x in (v.getAttribute("t0") or "0 0").split()] for v in V]), np.array([[int(x) for x in t.getAttribute("vi").split()] for t in e.getElementsByTagName("t")]))
    def walk(n, o):
        t = [float(v) for v in (n.getAttribute("translation") or "0 0 0").split()]; o = (o[0] + t[0], o[1] + t[1], o[2] + t[2]); name = n.getAttribute("name")
        if n.tagName == "Shape" and not n.getAttribute("nonRenderable") and not name.startswith("glow") and name != "collision":
            V, U, T = SH[n.getAttribute("shapeId")]; me = bpy.data.meshes.new(name); me.from_pydata([b.out((p[0] + o[0], p[1] + o[1], p[2] + o[2])) for p in V], [], T.tolist()); u = me.uv_layers.new(); u.data.foreach_set("uv", U[T.ravel()].astype("f").ravel()); me.materials.append(mm[n.getAttribute("materialIds")]); b.col.objects.link(bpy.data.objects.new(name, me))
        for k in n.childNodes:
            if k.nodeType == 1: walk(k, o)
    walk([c for c in d.getElementsByTagName("Scene")[0].childNodes if c.nodeType == 1][0], (0, 0, 0))
MATS["shut"] = mat("shut", (74, 80, 82), .5, .2, fade=.25, streak=.35, splash=.7, rust=.15); MATS["steel"] = mat("steel", (46, 74, 57), .5, fade=.2, streak=.3, splash=.7)
