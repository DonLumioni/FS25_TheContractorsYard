"""Draws one of the Yard's workshops or warehouses for the game with the kit of the mock-ups, without the vehicles and loose things of the pictures.
load(key) gives the shapes by material, the moving parts, what is solid, the lamps and the measures."""
import sys, re, math, os; SRC = os.environ.get("YDRAW", "/tmp/yd"); sys.path.insert(0, SRC); import numpy as np
def closed(kit):
    """Every face remembers if it belongs to a closed body (its outside is known) or to a thin sheet that is seen from both sides."""
    B, Mesh = kit.B, kit.Mesh; init, poly = Mesh.__init__, B.poly
    def __init__(s): init(s); s.d = []
    def poly_(s, m, pts, uv=None): poly(s, m, pts, uv); s.M[m].d.append(not getattr(s, "solid", False))
    def nrm(P): n = np.zeros(3); [n.__iadd__(np.cross(np.subtract(a, P[0]), np.subtract(c, P[0]))) for a, c in zip(P[1:], P[2:])]; return n
    def prism(s, m, pts, vec):
        s.solid = True; pts = [tuple(p) for p in pts]; pts = pts if nrm(pts) @ np.array(vec, float) > 0 else pts[::-1]; e = [tuple(np.add(p, vec)) for p in pts]; s.poly(m, pts[::-1]); s.poly(m, e); n = len(pts)
        for i in range(n): k = (i + 1) % n; s.poly(m, [pts[i], pts[k], e[k], e[i]])
        s.solid = False
    box, cyl = B.box, B.cyl
    def box_(s, *a): s.solid = True; box(s, *a); s.solid = False
    def cyl_(s, m, a, b, r, n=16, r2=None):
        n = n if r > .3 else min(n, 14) if r > .1 else min(n, 8); s.solid = True; a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, (0, 1, 0)) if abs(d[1]) < .9 else np.array((1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); r2 = r if r2 is None else r2; T = np.arange(n) * 2 * math.pi / n
        A_, C = ([tuple(p + q * (math.cos(t) * u + math.sin(t) * v)) for t in T] for p, q in ((a, r), (b, r2))); s.poly(m, A_[::-1]); s.poly(m, C); [s.poly(m, [A_[i], A_[(i + 1) % n], C[(i + 1) % n], C[i]]) for i in range(n)]; s.solid = False
    Mesh.__init__, B.poly, B.prism, B.box, B.cyl = __init__, poly_, prism, box_, cyl_
def load(key, modern, plan):
    sys.argv = ["draw", "modern" if modern else "farm", "game", "x:x"]; s = open(f"{SRC}/detail.py").read(); s = s[:s.index('exec(open("/tmp/yd/firstset.py").read())')]
    g = {"__name__": "game"}; exec(compile(s, "detail", "exec"), g); b, kit = g["b"], g["kit"]; g.update(SOLID=[], WEDGES=[], DOORS={}, UPS={}, PIT=None, BOARDS=[], LIGHTS=[], GROUP=1); Mesh = kit.Mesh; closed(kit)
    nothing = lambda *a, **k: None; kit.weed = g["weed"] = nothing; b.light = lambda x, y, z, p=60, col=None: g["LIGHTS"].append(((x, y, z), g["GROUP"]))
    grow = lambda M0: [q.v[M0.get(m, 0):] for m, q in b.M.items() if len(q.v) > M0.get(m, 0)]; real = lambda v: (v[0], v[2], -v[1])
    def solid(f, *a, only=None, **k):
        """Draws and makes one solid box round it (only: these materials)."""
        n = {m: len(q.v) for m, q in b.M.items()}; f(*a, **k); P = np.array([real(v) for m, q in b.M.items() if (only is None or m in only) for v in q.v[n.get(m, 0):]]); g["SOLID"].append((tuple(P.min(0)), tuple(P.max(0)))); return P.min(0), P.max(0)
    def taken(name, origin, draw, box, moves):
        """What draw() draws becomes a part of its own, from origin on."""
        origin = real(b.out(origin)); box = box and tuple(real(b.out(p)) for p in box); M, b.M = b.M, {}; draw(); parts = {m: [([tuple(np.subtract(real(q.v[i]), origin)) for i in f], [q.uv[i] for i in f], d) for f, d in zip(q.f, q.d)] for m, q in b.M.items()}; b.M = M; g["DOORS"][name] = dict(o=tuple(map(float, origin)), parts=parts, box=box and tuple(tuple(np.subtract(p, origin)) for p in (np.minimum(*box), np.maximum(*box))), moves=moves)
    def upgrade(name, draw, crates=(0, 0), space=None):
        """What draw() draws is only there once ADS has it installed; crates: where its boxes stand until then."""
        def spare():                        # what marks its room until then: space says how
            P = np.array(g["UPS"][name]["solid"], float); P = np.sort(P, 1); lo, hi = P[:, 0].min(0), P[:, 1].max(0); space(lo[0], hi[0], lo[2], hi[2], *crates)
        for k, f in ((name, draw), (name + "Coming", lambda: g["crate"](*crates))) + (((name + "Space", spare),) if space else ()):
            M, b.M = b.M, {}; keep = {q: g[q] for q in ("SOLID", "LIGHTS", "WEDGES", "MOVERS")}; g.update(SOLID=[], LIGHTS=[], WEDGES=[], MOVERS=[]); f()
            g["UPS"][k] = dict(parts={m: [([tuple(real(q.v[i])) for i in f_], [q.uv[i] for i in f_], d) for f_, d in zip(q.f, q.d)] for m, q in b.M.items()}, solid=g["SOLID"], lights=[p for p, _ in g["LIGHTS"]], movers=g["MOVERS"]); g.update(keep); b.M = M
    g["upgrade"] = upgrade; g["MOVERS"] = []
    def moving(name, parent, origin, draw, solids=()):
        """What draw() draws moves as one part from origin on, together with parent. solids: (corner, corner or wedge line with x0 and x1, group, mask), as places in the building."""
        o = np.array(origin, float); M, b.M = b.M, {}; draw(); parts = {m: [([tuple(np.subtract(real(q.v[i]), o)) for i in f_], [q.uv[i] for i in f_], d) for f_, d in zip(q.f, q.d)] for m, q in b.M.items()}; b.M = M; g["MOVERS"].append(dict(name=name, parent=parent, o=o, parts=parts, solids=list(solids)))
    g["moving"] = moving
    count = {}
    def name(kind, w): k = kind + w.side.capitalize(); count[k] = count.get(k, 0) + 1; return f"{k}{count[k]}"
    opening_ = kit.opening; GAP = {}
    def opening(b, w, s_, e, sill, hd, kind, ex, th, tp, stonework, wall, base):
        at = w.at; c = (s_ + e) / 2
        if kind == "shutter":
            w.box("galv", s_ - .1, e + .1, hd - .02, hd + .5, .03, .45); [w.box("galv", a - .06, a + .06, 0, hd, -.02, .1) for a in (s_ + .04, e - .04)]; [solid(b.cyl, "yellow", at(a, 0, .55), at(a, 1.1, .55), .09) for a in (s_ - .32, e + .32)]
            n = name("shutter", w); H = hd - sill
            def curtain():
                y = hd; f = H / round(H / .11)
                for i in range(round(H / .11)):
                    y2, m = y - f, y - f / 2
                    for q in ([(s_, y2, .02), (e, y2, .02), (e, m, .055), (s_, m, .055)], [(s_, m, .055), (e, m, .055), (e, y, .02), (s_, y, .02)]): b.poly("shut", [at(*p) for p in q])
                    y = y2
            taken(n, at(c, hd, 0), curtain, None, ("scale", (1, .04, 1))); taken(n + "Bar", at(c, sill, 0), lambda: w.box("yellow", s_ + .1, e - .1, sill + .035, sill + .13, .0, .07), (at(s_ + .05, sill + .035, -.02), at(e - .05, hd, .09)), ("translation", (0, H - .16, 0)))
            return
        if kind == "door":
            n = name("door", w); m = "planks" if stonework else "steel"; w.box("ashlar" if stonework else "concrete", s_ - .3, e + .3, -.1, .04, -.1, .9); a, z = s_ + .02, e - .02
            for p, q in ((s_ - .001, s_ + .02), (e - .02, e + .001)): w.box("oak" if stonework else "frame", p, q, .03, hd, -.16, -.02)
            def leaf():
                w.box(m, a, z, .06, hd - .02, -.12, -.07); [w.box("iron", z - .22, z - .10, 1.02, 1.05, *d) for d in ((-.07, -.02), (-.17, -.12))]
                if stonework:
                    for y in (.45, 1.65): w.box("iron", a, z - .35, y, y + .05, -.07, -.058)
                    for i in range(1, 6): v = a + (z - a) * i / 6; w.box("dark", v - .006, v + .006, .08, hd - .05, -.0705, -.068)
                else: w.box("glass", c - .15, c + .15, 1.3, 1.9, -.0685, -.062); w.box("glass", c - .15, c + .15, 1.3, 1.9, -.128, -.1215)
            taken(n, at(a, 0, -.12), leaf, (at(a, .05, -.12), at(z, hd - .02, -.07)), ("rotation", 88 * (1 if w.o > 0 else -1))); return     # into the room
        if kind in ("arch", "barn"):
            opening_(b, w, s_, e, sill, hd, kind, None, th, tp, stonework, wall, base); r = (e - s_) / 2; sp = hd - r * .55 if kind == "arch" else hd; top = lambda a: hd - .03 if kind == "barn" else sp + .55 * r * math.sqrt(max(0, 1 - ((a - c) / r) ** 2)) - .03; n = name("barn", w)
            for g_, hinge, side in ((1, s_, "Left"), (-1, e, "Right")):
                def leaf(g_=g_, hinge=hinge):
                    L = r - .012; k = 9
                    for i in range(k):
                        p, q = sorted((hinge + g_ * (.012 + i * (L - .012) / k + .004), hinge + g_ * (.012 + (i + 1) * (L - .012) / k - .004))); y0 = .05 + (i * 7 % 4) * .012; w.prism("planks", [(p, y0), (q, y0), (q, top(q)), (p, top(p))], -.13, -.09)
                    for y in (.45, 1.75, sp - .25): p, q = sorted((hinge + g_ * .02, hinge + g_ * (L * .85))); w.box("iron", p, q, y - .035, y + .035, -.09, -.078); p, q = sorted((hinge + g_ * .06, hinge + g_ * (L - .05))); w.box("oak", p, q, y - .08, y + .08, -.175, -.13)
                p, q = sorted((hinge + g_ * .03, c)); taken(n + side, at(hinge, 0, -.09), leaf, (at(p, .05, -.17), at(q, sp, -.08)), ("rotation", (-1 if g_ > 0 else 1) * 96 * w.o))
            return
        opening_(b, w, s_, e, sill, hd, kind, ex, th, tp, stonework, wall, base)
    kit.opening = g["opening"] = opening; shed_ = kit.shed
    def shed(b, L, W, prof, walls, wall, base=None, bh=1.2, th=.3, frames=True, **k):
        L_ = list(g["LIGHTS"]); pit = g["PIT"]; B, whole = kit.B, kit.B.box
        def ring(y0, y1):                       # the floor round the pit
            c, a, e, w = pit; return [((-L / 2, y0, -W / 2), (c - w, y1, W / 2)), ((c + w, y0, -W / 2), (L / 2, y1, W / 2)), ((c - w, y0, -W / 2), (c + w, y1, a)), ((c - w, y0, e), (c + w, y1, W / 2))]
        def box(s, m, p, q, *a_):
            if pit and tuple(p) == (-L / 2, -.3, -W / 2) and tuple(q) == (L / 2, .03, W / 2): [whole(s, m, *r) for r in ring(-.3, .03)]
            else: whole(s, m, p, q, *a_)
        B.box = box; shed_(b, L, W, prof, walls, wall, base, bh, th, frames=frames, **k); B.box = whole; g["LIGHTS"][:] = L_; zs, ys = zip(*prof); E = min(ys); up = lambda z: float(np.interp(z, zs, ys)); g0, w0 = len(g["SOLID"]), len(g["WEDGES"]); G_ = g["SOLID"]; G_.extend(ring(-.3, .03) if pit else [((-L / 2, -.3, -W / 2), (L / 2, .03, W / 2))])
        for side, holes in walls.items():
            if holes is None: continue
            X = side in ("front", "back"); o = 1 if side in ("front", "right") else -1; h = (L if X else W) / 2; c = (W if X else L) / 2; d = sorted((o * c, o * (c - th))); x = -h; H = up(o * c) if X else E
            put = lambda p, q, y0, y1: G_.append(((p, y0, d[0]), (q, y1, d[1])) if X else ((d[0], y0, p), (d[1], y1, q))) if q - p > .001 and y1 - y0 > .001 else None
            for s_, e, sill, hd, kind, *_ in sorted(holes, key=lambda q: q[0]) + [(h, h, 0, 0, None)]:
                put(x, s_, -.3, H)
                if kind:
                    if kind == "win": put(s_, e, -.3, H)
                    else: put(s_, e, hd, H)
                x = e
            if not X: g["WEDGES"].append(([(zs[0], E - .02), (zs[-1], E - .02)] + [(z, y) for z, y in reversed(prof) if y > E + .01], "x", *d))
        for p, q in zip(prof, prof[1:]): g["WEDGES"].append(([p, q, (q[0], q[1] + .2), (p[0], p[1] + .2)], "x", -L / 2 - .3, L / 2 + .3))
        if frames:
            n = max(1, round(L / 6))
            for x in getattr(b, "framex", None) or [-L / 2 + i * L / n for i in range(1, n)]:
                for z in (zs[0] + th + .12, zs[-1] - th - .12): G_.append(((x - .09, 0, z - .13), (x + .09, up(z), z + .13)))
        ox, oy, oz = real(b.out((0, 0, 0)))
        if ox or oy or oz: G_[g0:] = [((p[0] + ox, p[1] + oy, p[2] + oz), (q[0] + ox, q[1] + oy, q[2] + oz)) for p, q in G_[g0:]]; g["WEDGES"][w0:] = [([(z + oz, y + oy) for z, y in line], ax, c0 + ox, c1 + ox) for line, ax, c0, c1 in g["WEDGES"][w0:]]
    kit.shed = g["shed"] = shed; part_ = g["part"]; g["part"] = lambda *a, **k: solid(part_, *a, **k)
    for q in ("bench", "chest", "compressor", "tankv", "pump", "counter"): g[q] = (lambda f: lambda *a, **k: solid(f, *a, **k))(g[q])
    def silo(x, z, h=7.5, r=1.25, m="galvo", name=None, turn=180, legs=2.3):
        silo_(x, z, h, r, m, None, turn, legs); G_ = g["SOLID"]; k = r * .8; G_ += [((x - r, legs, z - k), (x + r, h - .8, z + k)), ((x - k, legs, z - r), (x + k, h - .8, z + r)), ((x - .5, legs - 1.3, z - .5), (x + .5, legs, z + .5))]
        for a in range(4): t = math.pi / 4 + a * math.pi / 2; p, q = x + (r + .03) * math.cos(t), z + (r + .03) * math.sin(t); G_.append(((p - .1, 0, q - .1), (p + .1, legs + .1, q + .1)))
        if name: u = math.radians(turn); g["signb"](name, x + math.sin(u) * (r + .1), (legs + h) / 2, z + math.cos(u) * (r + .1), 1.5, turn)
    silo_ = g["silo"]; g["silo"] = silo
    def lift(x, z): lift_(x, z); g["SOLID"].extend(((x + q * 1.75 - .16, 0, z - .2), (x + q * 1.75 + .16, 3.6, z + .2)) for q in (-1, 1)); g["SOLID"].append(((x - 1.9, 3.6, z - .12), (x + 1.9, 3.75, z + .12)))
    lift_ = g["lift"]; g["lift"] = lift; bund_ = g["bund"]
    def bund(x0, x1, z0, z1, h=.8): bund_(x0, x1, z0, z1, h); t = .3; g["SOLID"].extend((((x0, 0, z0), (x1, h, z0 + t)), ((x0, 0, z1 - t), (x1, h, z1)), ((x0, 0, z0), (x0 + t, h, z1)), ((x1 - t, 0, z0), (x1, h, z1))))
    g["bund"] = bund; cage_ = g["cage"]
    def cage(x0, x1, z, h=2.3, gap=None, turn=0, at=(0, 0)):
        for p, q in [(x0, x1)] if not gap else [(x0, gap[0]), (gap[1], x1)]: solid(cage_, p, q, z, h, None, turn, at)
    g["cage"] = cage
    def racking(x, z, n, turn=0, lev=3, h=1.75, d=1.2, w=2.7, wood=False, last=1.6):
        """Empty racking of n bays for the game's own pallets: posts and decks are solid."""
        P, D = ("oak", "oak") if wood else ("rackb", "racko")
        with b.at(x, 0, z, turn):
            for i in range(n + 1):
                [solid(b.box, P, (i * w - .05, .02, q - .05), (i * w + .05, h * (lev - 1) + 1.1, q + .05)) for q in (-d / 2, d / 2)]
                if not wood: [b.beam(P, (i * w, y, -d / 2), (i * w, y + .6, d / 2), .035) for y in np.arange(.2, h * (lev - 1) + .4, .9)]; b.box("yellow", (i * w - .08, .02, d / 2 + .02), (i * w + .08, .5, d / 2 + .08))
            for i in range(n):
                for l in range(lev): g["BOARDS"].append((real(b.out((i * w + .1, l * h + .04, -d / 2 + .02))), turn, w - .2, d - .04, h - .2 if l < lev - 1 else last))
                for l in range(1, lev):
                    y = l * h + .03; [b.box(D, (i * w + .05, y - .12, q - .03), ((i + 1) * w - .05, y, q + .03)) for q in (-d / 2, d / 2)]; [b.box("wood", (i * w + .06 + k * .29, y - .03, -d / 2 + .03), (i * w + .06 + k * .29 + .2, y - .002, d / 2 - .03)) for k in range(9)]
                    q = [b.out(v) for v in ((i * w, 0, -d / 2), ((i + 1) * w, 0, d / 2))]; q = np.array([(v[0], v[2], -v[1]) for v in q]); a, c = q.min(0), q.max(0); g["SOLID"].append(((a[0], y - .12, a[2]), (c[0], y, c[2])))
    g["racking"] = racking; g["solid"] = solid; g["taken"] = taken; g["group"] = lambda n: g.__setitem__("GROUP", n)
    g["at_real"] = real; exec(compile(plan, key, "exec"), g); return g
