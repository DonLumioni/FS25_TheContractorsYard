"""Detailed pictures of the first release: python3 detail.py modern|farm office|workshop|warehouse view:out[:size] ... ; views front rear in in2 top. top cuts the building open."""
import sys, os; sys.path.insert(0, "/tmp/yd"); import kit; from kit import *; import pickle
ST, WHO = sys.argv[1:3]; MOD = ST == "modern"; JOBS = [j.split(":") for j in sys.argv[3:]]; SPP = int(os.environ.get("SPP", 24)); TOP = any(j[0] == "top" for j in JOBS); CUT = (2.35 if WHO == "office" else 2.75) if TOP else 99
src = open("/tmp/yd/yard.py").read(); head = src[src.index("def bays("):src.index("BL, INFO")] if "def bays(" in src and src.index("def bays(") < src.index("BL, INFO") else src[src.index("def bays("):src.index("def building(")]; exec(head)
exec("\n".join(l for l in src.splitlines() if l.startswith(("apron =", "M_ =", 'MATS["wet', 'MATS["deck"]'))))
if TOP:                                                              # cut everything off above the line
    _poly = B.poly
    def poly(s, m, pts, uv=None):
        y = [s.out(p)[2] for p in pts]
        if min(y) >= CUT - .01: return
        k = len(s.M.setdefault(m, Mesh()).v); _poly(s, m, pts, uv); q = s.M[m]; q.v[k:] = [(x_, y_, min(z_, CUT)) for x_, y_, z_ in q.v[k:]]
    B.poly = poly
b = B(WHO); LAB = []
def lab(t, x, y, z): LAB.append((t, x, y, z))
# ---------- materials for the insides ----------
MATS.update(card=mat("card", (168, 128, 84), .9, fade=.25), rackb=mat("rackb", (40, 74, 118), .5, fade=.2, rust=.15), racko=mat("racko", (200, 92, 32), .5, fade=.2, rust=.12), slab=mat("slab", (132, 130, 124), .55, fade=.4, bump=3), oil=mat("oil", (84, 79, 72), .45, fade=.5), wood=mat("wood", tex=T_ + "larch.png", nrm=T_ + "larchN.png", rough=.75, tint=((134, 104, 72), .3), fade=.25), floorw=mat("floorw", tex=T_ + "planks.png", rough=.5, fade=.3), flag=mat("flag", tex=T_ + "ashlar.png", rough=.75, tint=((122, 119, 112), .62), fade=.3), wallw=mat("wallw", (206, 202, 190), .9, fade=.12, splash=.25), steelg=mat("steelg", (96, 100, 102), .45, .5, fade=.25, rust=.15), toolred=mat("toolred", (150, 30, 26), .4, fade=.15), seedh=mat("seedh", (170, 128, 70), 1, bump=30), ferth=mat("ferth", (216, 212, 198), 1, bump=30), limeh=mat("limeh", (226, 224, 214), 1, bump=8), line=mat("line", (206, 168, 44), .7, fade=.4), galvo=mat("galvo", (140, 142, 138), .6, .45, fade=.35, streak=.6, rust=.5, splash=.3), blk=mat("blk", (30, 31, 33), .5), scr=mat("scr", (54, 92, 74), emit=1.4), paper=mat("paper", (226, 224, 214), .8), mesh=mat("mesh", (74, 80, 82), .5, .4), rope=mat("rope", (174, 150, 104), .9), fire=mat("fire", (255, 130, 40), emit=6))
def signb(n, x, y, z, w, turn=0):
    """A printed board: x, y, z is its middle, turn 0 looks to the front."""
    if "s_" + n not in MATS: MATS["s_" + n] = mat("s_" + n, tex=f"/tmp/yd/sign/{n}.png", rough=.6, fade=.15, streak=.25)
    h = w * 192 / 1024
    with b.at(x, y, z, turn): b.box("frame", (-w / 2 - .03, -h / 2 - .03, -.03), (w / 2 + .03, h / 2 + .03, 0)); b.poly("s_" + n, [(-w / 2, -h / 2, .004), (w / 2, -h / 2, .004), (w / 2, h / 2, .004), (-w / 2, h / 2, .004)], [(0, 0), (1, 0), (1, 1), (0, 1)])
FU = pickle.load(open("/tmp/furn.pkl", "rb")); FM = {}
def furn(k, x, z, t=0, y=.03):
    for o in FU[k]:
        s = o["solid"]; key = (o["tex"], tuple(s[0]), s[1], s[2], o.get("alpha"))
        if key not in FM: FM[key] = MATS["glass"] if o.get("alpha") else mat("f", s[0], s[2], s[1], tex=f"/home/user/w/award/tex/{o['tex']}.png" if o["tex"] else None, fade=0)
        P = np.array(o["p"]).reshape(-1, 3); U = np.array(o["u"], "f").reshape(-1, 2); I = np.array(o["i"]).reshape(-1, 3); U = U * [1, -1] + [0, 1] if str(o["tex"]).startswith("s_") else U
        with b.at(x, y, z, t): V = [b.out(tuple(p)) for p in P]
        V = [(p[0], p[1], min(p[2], CUT)) for p in V]; me = bpy.data.meshes.new(k); me.from_pydata(V, [], I.tolist()); u = me.uv_layers.new(); u.data.foreach_set("uv", U[I.ravel()].astype("f").ravel()); me.materials.append(FM[key]); me.polygons.foreach_set("use_smooth", [True] * len(I)); N_ = np.array(o["n"]).reshape(-1, 3); c, s_ = math.cos(math.radians(t)), math.sin(math.radians(t)); me.normals_split_custom_set_from_vertices([(n[0] * c + n[2] * s_, n[0] * s_ - n[2] * c, n[1]) for n in N_]); b.col.objects.link(bpy.data.objects.new(k, me))
def pickup(b, x, z, t, m, y=0):
    with b.at(x, y, z, t):
        [wheel(b, g * .78, .39, q, .39, .26, "chrome", lug=False) for g in (-1, 1) for q in (-1.55, 1.6)]; ex = lambda m_, pts, h: b.prism(m_, [(-h, p[1], p[0]) for p in pts], (2 * h, 0, 0))
        ex("dark", [(-2.5, .36), (2.5, .36), (2.5, .6), (-2.5, .6)], .84); ex(m, [(-2.55, .58), (2.5, .58), (2.62, .85), (2.52, 1.08), (1.15, 1.18), (-2.55, 1.18)], .9); cab = [(-.75, 1.18), (1.2, 1.18), (.5, 1.78), (-.6, 1.8)]; ex("dark", cab, .74); ex(m, [(-.66, 1.78), (.53, 1.76), (.4, 1.86), (-.55, 1.88)], .74)
        [ex(m, [(q, 1.18), (q + .1, 1.18), (q + .1 + d, 1.8), (q + d, 1.8)], .75) for q, d in ((-.78, .14), (.2, 0))]; ex("dark", [(-2.45, 1.181), (-.85, 1.181), (-.85, 1.19), (-2.45, 1.19)], .78); [b.box("lamp", (g * .72 - .14, .85, 2.53), (g * .72 + .14, 1.0, 2.6)) for g in (-1, 1)]; [b.box("red", (g * .82 - .07, .8, -2.57), (g * .82 + .07, 1.1, -2.54)) for g in (-1, 1)]; b.box("dark", (-.45, .72, 2.55), (.45, 1.0, 2.61)); b.box("pale", (-.26, .62, 2.6), (.26, .72, 2.63))
        for q in (-1.55, 1.6): arc = [(q + .5 * math.cos(math.radians(d)), .39 + .5 * math.sin(math.radians(d))) for d in range(10, 171, 20)]; ex("dark", arc, .915)

R_ = b.r
# ---------- things for the insides ----------
def rack(x, z, n, turn=0, lev=3, load="mix", h=1.6, d=1.0, w=2.7):
    """Pallet racking of n bays, looking to the front."""
    with b.at(x, 0, z, turn):
        for i in range(n + 1): [b.box("rackb", (i * w - .05, .02, g - .05), (i * w + .05, h * (lev - 1) + 1.1, g + .05)) for g in (-d / 2, d / 2)]; [b.beam("rackb", (i * w, y, -d / 2), (i * w, y + .6, d / 2), .035) for y in np.arange(.2, h * (lev - 1) + .4, .9)]; b.box("yellow", (i * w - .08, .02, d / 2 + .02), (i * w + .08, .5, d / 2 + .08))
        for i in range(n):
            for l in range(lev):
                y = l * h + .03
                if l: [b.box("racko", (i * w + .05, y - .12, g - .03), ((i + 1) * w - .05, y, g + .03)) for g in (-d / 2, d / 2)]
                for q in (.72, 1.98):
                    k = load if load != "mix" else R_.choice(("bags", "big", "card", "drums", "bags", "ibc", None)); X = i * w + q
                    if l == lev - 1 and k in ("ibc", "drums"): k = "card"
                    if k is None: continue
                    if k == "ibc": ibc(b, X, 0) if not l else None; continue
                    pallet(b, X, y, 0)
                    if k == "bags": bags(X, y + .13, 0)
                    elif k == "big": bigbag(b, X, y + .13, 0)
                    elif k == "drums": [drum(b, X + g * .3, r * .3 * .75, m, y + .13) for g, r, m in ((-1, -.6, "blue"), (1, -.6, "blue"), (-1, .7, "green"), (1, .7, "blue"))]
                    else: boxes(X, y + .13, 0)
def bags(x, y, z, n=5, m=None):
    m = m or R_.choice(("bag", "straw", "pale"))
    for j in range(n):
        for i in (-1, 1): b.prism(m, [(x + i * .3 + a * .27, y + j * .15 + c, z - .42) for a, c in ((-1, .03), (-.8, 0), (.8, 0), (1, .03), (1, .1), (.8, .145), (-.8, .145), (-1, .1))], (R_.uniform(-.02, .02), 0, .84))
def boxes(x, y, z, s=1):
    for i in (-1, 0, 1):
        for k in (-1, 1):
            h = R_.choice((.3, .45, .6, .75)) * s; b.box("card", (x + i * .37 * s - .17 * s, y, z + k * .22 * s - .2 * s), (x + i * .37 * s + .17 * s, y + h, z + k * .22 * s + .2 * s)); b.box("paper", (x + i * .37 * s - .03, y + h, z + k * .22 * s - .2 * s), (x + i * .37 * s + .03, y + h + .003, z + k * .22 * s + .2 * s))
def shelf(x, z, w=1.8, turn=0, m="steelg", lev=5, kind="parts"):
    """Small shelving with ADS sort of stock: part boxes, oil cans, filters, batteries."""
    with b.at(x, .03, z, turn):
        [b.box(m, (g - .025, 0, k - .025), (g + .025, 2.1, k + .025)) for g in (-w / 2, w / 2) for k in (-.22, .22)]
        for l in range(lev):
            y = .12 + l * .45; b.box(m, (-w / 2, y - .03, -.24), (w / 2, y, .24)); X = -w / 2 + .08
            while X < w / 2 - .3:
                k = R_.choice(("box", "box", "can", "filter", "battery", "gap")) if kind == "parts" else R_.choice(("box", "can", "gap")); t = R_.uniform(.2, .38)
                if k == "box": h = R_.uniform(.14, .34); b.box("card", (X, y, -.17), (X + t, y + h, .19)); b.box("paper", (X + .05, y + h * .3, .19), (X + t * .6, y + h * .7, .193))
                elif k == "can": q = R_.choice(("blue", "red", "yellow", "dark")); [b.box(q, (X + j * .17, y, -.02), (X + j * .17 + .14, y + .25, .18)) or b.cyl("dark", (X + j * .17 + .1, y + .25, .08), (X + j * .17 + .1, y + .29, .08), .025, 8) for j in (0, 1)]; t = .34
                elif k == "filter": [b.cyl(R_.choice(("pale", "red", "dark")), (X + .07 + j * .14, y, .08), (X + .07 + j * .14, y + .2, .08), .055, 12) for j in (0, 1)]; t = .28
                elif k == "battery": b.box("blk", (X, y, -.08), (X + .28, y + .19, .12)); [b.cyl("red" if j else "steelg", (X + .06 + j * .16, y + .19, .02), (X + .06 + j * .16, y + .215, .02), .015, 8) for j in (0, 1)]; t = .3
                X += t + R_.uniform(.02, .1)
def bench(x, z, w=3, turn=0, wood="wood", vice=True):
    with b.at(x, .03, z, turn):
        b.box(wood, (-w / 2, .84, -.36), (w / 2, .92, .36)); [b.box("steelg" if MOD else "oak", (g - .05, 0, k - .05), (g + .05, .84, k + .05)) for g in np.linspace(-w / 2 + .1, w / 2 - .1, 3) for k in (-.28, .28)]; b.box(wood, (-w / 2 + .1, .2, -.3), (w / 2 - .1, .24, .3))
        if vice: b.box("blue", (w / 2 - .6, .92, .05), (w / 2 - .4, 1.0, .3)); b.box("steelg", (w / 2 - .58, 1.0, .1), (w / 2 - .42, 1.12, .18)); b.box("steelg", (w / 2 - .58, 1.0, .24), (w / 2 - .42, 1.12, .32)); b.cyl("steelg", (w / 2 - .5, .98, .3), (w / 2 - .5, .98, .5), .015, 8)
        for i in range(int(w * 2.2)): X = R_.uniform(-w / 2 + .1, w / 2 - .8); k = R_.choice(("can", "box", "rag", "tool")); (b.box(R_.choice(("red", "blue", "dark")), (X, .92, -.2), (X + .12, 1.1, -.08)) if k == "can" else b.box("card", (X, .92, -.25), (X + .26, 1.08, -.02)) if k == "box" else b.beam("steelg", (X, .935, .1), (X + .3, .935, .2), .025) if k == "tool" else b.box("red", (X, .92, .1), (X + .2, .935, .25)))
        [boxes(X, .24, 0, .6) for X in np.arange(-w / 2 + .6, w / 2 - .3, 1.0)]
def toolwall(x, y, z, w=3, turn=0):
    with b.at(x, y, z, turn):
        b.box("wood" if not MOD else "steelg", (-w / 2, 0, -.03), (w / 2, 1.1, 0)); X = -w / 2 + .15; i = 0
        while X < w / 2 - .1:
            for y0 in (.62, .1):
                l = R_.uniform(.2, .4); k = R_.choice(("spanner", "hammer", "driver", "saw"))
                if k == "spanner": b.beam("chrome", (X, y0, .02), (X, y0 + l, .02), .025, .012); [b.cyl("chrome", (X, y0 + q, .012), (X, y0 + q, .028), .03, 10) for q in (0, l)]
                elif k == "hammer": b.beam("oak", (X, y0, .02), (X, y0 + l, .02), .025); b.box("iron", (X - .06, y0 + l - .02, .0), (X + .06, y0 + l + .03, .045))
                elif k == "driver": b.cyl(R_.choice(("red", "yellow")), (X, y0 + l * .6, .02), (X, y0 + l, .02), .018, 8); b.cyl("chrome", (X, y0, .02), (X, y0 + l * .6, .02), .006, 6)
                else: b.prism("chrome", [(X - .04, y0, .012), (X + .04, y0, .012), (X + .06, y0 + l, .012), (X - .06, y0 + l, .012)], (0, 0, .004)); b.box("oak", (X - .06, y0 + l, .005), (X + .06, y0 + l + .1, .03))
            X += .17
def chest(x, z, turn=0, m="toolred"):
    with b.at(x, .03, z, turn): b.box(m, (-.4, .12, -.25), (.4, 1.0, .25)); [b.box("chrome", (-.36, .2 + i * .13, .25), (.36, .3 + i * .13, .262)) for i in range(6)]; [b.cyl("rubber", (g, .06, k - .02), (g, .06, k + .02), .06, 10) for g in (-.33, .33) for k in (-.18, .18)]; b.box("blk", (-.38, 1.0, -.23), (.38, 1.015, .23))
def compressor(x, z, turn=0):
    with b.at(x, .03, z, turn): b.cyl("blue", (-.6, .45, 0), (.6, .45, 0), .27, 18); b.box("blk", (-.35, .72, -.15), (.0, .98, .15)); b.box("steelg", (.1, .72, -.13), (.45, 1.1, .13)); b.cyl("blk", (.5, .9, 0), (.55, .9, 0), .2, 16); [b.box("blk", (g - .03, 0, -.2), (g + .03, .25, .2)) for g in (-.45, .45)]
def lift(x, z):
    for g in (-1, 1): b.box("yellow", (x + g * 1.75 - .16, .02, z - .2), (x + g * 1.75 + .16, 3.6, z + .2)); b.box("yellow", (x + g * 1.75 - .35, .02, z - .4), (x + g * 1.75 + .35, .06, z + .4)); [b.beam("blk", (x + g * 1.6, .25, z), (x + g * .6, .25, z + k * 1.0), .12) for k in (-1, 1)]
    b.box("yellow", (x - 1.9, 3.6, z - .12), (x + 1.9, 3.75, z + .12))
def crane(x0, x1, z, y): b.box("yellow", (x0, y, z - .1), (x1, y + .3, z + .1)); X = x0 * .45 + x1 * .55; b.box("red", (X - .25, y - .25, z - .18), (X + .25, y, z + .18)); b.cyl("steelg", (X, y - 1.6, z), (X, y - .2, z), .012, 6); b.cyl("iron", (X, y - 1.75, z), (X, y - 1.6, z), .05, 10)
def highbay(x, y, z, p=130): b.cyl("steelg", (x, y, z), (x, y + .25, z), .24, 16, .1); b.cyl("lamp", (x, y - .01, z), (x, y, z), .2, 16); b.cyl("blk", (x, y + .25, z), (x, y + .7, z), .008, 6); b.light(x, y - .15, z, p, (1, .92, .8))
def purlins(L, W, prof, m="steelg", n=5):
    for q, r in zip(prof, prof[1:]):
        for t in np.linspace(.08, .95, n): z, y = q[0] + (r[0] - q[0]) * t, q[1] + (r[1] - q[1]) * t; y -= .17 if m == "oak" else 0; b.box(m, (-L / 2 + .15, y - .1, z - .04), (L / 2 - .15, y + .02, z + .04))
def cage(x0, x1, z, h=2.3, gap=None, turn=0, at=(0, 0)):
    """Mesh partition along x."""
    with b.at(at[0], .03, at[1], turn):
        seg = [(x0, x1)] if not gap else [(x0, gap[0]), (gap[1], x1)]
        for a, c in seg:
            for v in np.linspace(a, c, max(2, round((c - a) / 1.5) + 1)): b.box("mesh", (v - .03, 0, z - .03), (v + .03, h, z + .03))
            for y in (.08, h / 2, h): b.box("mesh", (a, y - .025, z - .02), (c, y + .025, z + .02))
            for v in np.arange(a, c, .1): b.box("mesh", (v - .004, .08, z - .004), (v + .004, h, z + .004))
            for y in np.arange(.1, h, .1): b.box("mesh", (a, y - .004, z - .004), (c, y + .004, z + .004))
def counter(x, z, w, turn=0):
    """The storekeeper's counter; customers stand on the front side."""
    top_, side = ("steelg", "anth") if MOD else ("wood", "wood")
    with b.at(x, .03, z, turn):
        b.box("wood", (-w / 2, 1.0, -.38), (w / 2, 1.07, .38)); b.box("larch" if MOD else "boards", (-w / 2 + .05, 0, .2), (w / 2 - .05, 1.0, .25)); [b.box("steelg" if MOD else "oak", (g - .03, 0, -.33), (g + .03, 1.0, .25)) for g in (-w / 2 + .08, 0, w / 2 - .08)]; b.box("wood", (-w / 2 + .1, .45, -.33), (w / 2 - .1, .48, .18))
        b.box("blk", (-.32, 1.07, -.2), (.0, 1.085, .02)); b.box("blk", (-.18, 1.085, .0), (-.12, 1.25, .04)); b.box("blk", (-.45, 1.2, .0), (.15, 1.56, .035)); b.box("scr", (-.43, 1.22, -.004), (.13, 1.54, .0)); b.box("blk", (-.4, 1.075, -.33), (.05, 1.095, -.2)); b.box("paper", (.35, 1.07, -.1), (.57, 1.09, .2)); b.box("oak", (.7, 1.07, -.1), (.92, 1.085, .2)); b.box("paper", (.715, 1.085, -.08), (.905, 1.09, .16)); b.cyl("white", (-w / 2 + .3, 1.07, .1), (-w / 2 + .3, 1.17, .1), .04, 12); boxes(w / 2 - .45, 1.07, 0, .35)
def pinboard(x, y, z, turn=0):
    with b.at(x, y, z, turn): b.box("oak", (-.7, -.45, -.03), (.7, .45, 0)); b.box("straw", (-.66, -.41, 0), (.66, .41, .004)); [b.box("paper" if i % 3 else "yellow", (X := -.55 + (i % 4) * .3, (Y := -.32 + (i // 4) * .36), .005), (X + .2, Y + .28, .008)) for i in range(8)]
def silo(x, z, h=7.5, r=1.25, m="galvo", name=None, turn=180, legs=2.3):
    """A hopper-bottomed bin on legs with ladder, fill pipe and outlet."""
    b.cyl(m, (x, legs, z), (x, h - .9, z), r, 32); b.cyl(m, (x, h - .9, z), (x, h - .15, z), r + .04, 32, .3); b.cyl(m, (x, h - .15, z), (x, h, z), .32, 16); b.cyl(m, (x, legs - 1.25, z), (x, legs, z), .2, 32, r)
    [b.cyl(m, (x, y, z), (x, y + .05, z), r + .03, 32) for y in np.arange(legs, h - .8, .85)]; b.cyl("blk", (x, legs - 1.5, z), (x, legs - 1.2, z), .22, 14); b.box("red", (x - .3, legs - 1.42, z - .05), (x + .3, legs - 1.34, z + .05))
    for a in range(4): t = math.pi / 4 + a * math.pi / 2; p = (x + (r + .03) * math.cos(t), z + (r + .03) * math.sin(t)); b.box("galv", (p[0] - .07, 0, p[1] - .07), (p[0] + .07, h - 1.4, p[1] + .07)); b.box("concrete", (p[0] - .22, 0, p[1] - .22), (p[0] + .22, .12, p[1] + .22)); t2 = t + math.pi / 2; q = (x + (r + .03) * math.cos(t2), z + (r + .03) * math.sin(t2)); b.beam("galv", (p[0], .3, p[1]), (q[0], legs - .1, q[1]), .05); b.beam("galv", (q[0], .3, q[1]), (p[0], legs - .1, p[1]), .05)
    with b.at(x, 0, z, turn):
        zz = r + .12; [b.cyl("galv", (.62 + g, .4, zz * .86), (.62 + g, h - .5, zz * .86), .022, 8) for g in (-.2, .2)]; [b.cyl("galv", (.42, y, zz * .86), (.82, y, zz * .86), .014, 6) for y in np.arange(.5, h - .5, .3)]; b.cyl("galv", (-.6, 1.0, zz * .92), (-.6, h - .6, zz * .92), .055, 10); b.beam("galv", (-.6, h - .6, zz * .92), (-.2, h - .1, .3), .1); b.cyl("yellow", (-.6, .92, zz * .92), (-.6, 1.05, zz * .92), .08, 12)
    if name: signb(name, x, (legs + h) / 2, z + math.cos(math.radians(turn)) * (r + .08), 1.5, turn)
def tankv(x, z, h=3.6, r=1.1, m="green", name=None, turn=180):
    b.cyl(m, (x, .2, z), (x, h, z), r, 32); b.cyl(m, (x, h, z), (x, h + .35, z), r, 32, .25); b.cyl("blk", (x, h + .35, z), (x, h + .45, z), .25, 16); [b.cyl(m, (x, y, z), (x, y + .06, z), r + .025, 32) for y in np.arange(.5, h, .6)]
    with b.at(x, 0, z, turn): b.cyl("blk", (0, .45, r - .05), (0, .45, r + .35), .06, 12); b.box("red", (-.12, .5, r + .15), (.12, .54, r + .2)); b.cyl("steelg", (.4, .3, r + .04), (.4, h + .2, r + .04), .04, 8); b.box("pale", (-.52, .9, r + .02), (-.44, h - .3, r + .05)); b.box("blue", (-.515, .9, r + .05), (-.445, 1.8 + R_.uniform(0, 1), r + .055))
    if name: signb(name, x, h * .62, z + math.cos(math.radians(turn)) * (r + .06), 1.45, turn)
def bund(x0, x1, z0, z1, h=.8):
    m, t = ("brick", .22) if MOD else ("sand", .35); [b.box(m, *q) for q in (((x0, 0, z0), (x1, h, z0 + t)), ((x0, 0, z1 - t), (x1, h, z1)), ((x0, 0, z0), (x0 + t, h, z1)), ((x1 - t, 0, z0), (x1, h, z1)))]; c = "concrete" if MOD else "ashlar"; [b.box(c, *q) for q in (((x0 - .04, h, z0 - .04), (x1 + .04, h + .07, z0 + t + .04)), ((x0 - .04, h, z1 - t - .04), (x1 + .04, h + .07, z1 + .04)), ((x0 - .04, h, z0), (x0 + t + .04, h + .07, z1)), ((x1 - t - .04, h, z0), (x1 + .04, h + .07, z1)))]; b.box("concrete", (x0, -.1, z0), (x1, .15, z1))
def pump(x, z, turn=180):
    with b.at(x, 0, z, turn): b.box("blue", (-.45, .1, -.25), (.45, .16, .25)); b.cyl("blue", (-.35, .38, 0), (.15, .38, 0), .16, 16); b.cyl("steelg", (.15, .38, 0), (.4, .38, 0), .2, 16); b.cyl("steelg", (.3, .5, 0), (.3, 1.0, 0), .05, 10); h = [(.3, 1.0, 0), (.7, .9, .4), (.9, .1, .9), (.3, .05, 1.4), (-.7, .05, 1.2), (-.9, .05, .7)]; [b.beam("blk", p, q, .08) for p, q in zip(h, h[1:])]
def heap(x0, x1, z0, z1, h, m, back=1):
    """Loose product against a back wall."""
    n, k = 14, 10; X, Z = np.linspace(x0, x1, n), np.linspace(z0, z1, k); H = lambda i, j: max(0, h * (1 - ((j / (k - 1)) if back < 0 else 1 - j / (k - 1)) ** 1.6) * (1 + .05 * math.sin(i * .8 + j * .5) - .25 * (2 * i / (n - 1) - 1) ** 2))
    for i in range(n - 1):
        for j in range(k - 1): b.poly(m, [(X[i], .03 + H(i, j), Z[j]), (X[i + 1], .03 + H(i + 1, j), Z[j]), (X[i + 1], .03 + H(i + 1, j + 1), Z[j + 1]), (X[i], .03 + H(i, j + 1), Z[j + 1])])
def stains(n, x0, x1, z0, z1):
    for _ in range(n): x, z, r = R_.uniform(x0, x1), R_.uniform(z0, z1), R_.uniform(.08, .28); b.poly("oil", [(x + r * (1 + .3 * math.sin(3 * t + x)) * math.cos(t), .0335, z + r * .8 * (1 + .3 * math.cos(2 * t + z)) * math.sin(t)) for t in np.linspace(0, 6.1, 18)])
def linebox(x0, x1, z0, z1, m="line"): [b.box(m, *q) for q in (((x0, .03, z0), (x0 + .08, .034, z1)), ((x1 - .08, .03, z0), (x1, .034, z1)), ((x0, .03, z0), (x1, .034, z0 + .08)))]
def part(x0, x1, z0, z1, h=2.6, m="wallw"): b.box(m, (x0, .03, z0), (x1, h, z1))
def strip(x, y, z, w=1.4, turn=0, p=60):
    with b.at(x, y, z, turn): b.box("white", (-w / 2, 0, -.07), (w / 2, .06, .07)); b.box("lamp", (-w / 2 + .03, -.02, -.05), (w / 2 - .03, 0, .05))
    b.light(x, y - .15, z, p, (1, .92, .8))
def outsidebits(x, y, z, side=1): b.box("steelg", (x - .25, y, z), (x + .25, y + .7, z + side * .16)); b.cyl("steelg", (x, 0.1, z + side * .06), (x, y, z + side * .06), .025, 8); b.cyl("steelg", (x + .15, y + .7, z + side * .06), (x + .15, y + 1.7, z + side * .06), .02, 8)
def weeds(x0, x1, z, n): [weed(b, (R_.uniform(x0, x1), 0, z + R_.uniform(-.1, .25)), .8) for _ in range(n)]
exec(open("/tmp/yd/firstset.py").read())
# ---------- the ground, sky and pictures: as the whole yard, with this building only ----------
b.make(); BL = {WHO: b}; ALL = False; need = {WHO}; tail = src[src.index("# ------------------------------------------------ land"):]; tail = tail.replace("R.use_persistent_data = True", "R.use_persistent_data = True; exec(PICTURES); sys.exit()").replace("S.cycles.max_bounces = 5", "S.cycles.max_bounces = 7")
PICTURES = '''
from bpy_extras.object_utils import world_to_camera_view as w2c; import json
HOUR = {}
for j in JOBS:
    n, out = j[0], j[1]; R.resolution_x, R.resolution_y = map(int, (j[2] if len(j) > 2 else "960x600").split("x")); c = CAM[n]; co.location = (c[0], -c[2], c[1]); T = Vector((c[3], -c[5], c[4])); co.rotation_euler = (T - co.location).to_track_quat("-Z", "Y").to_euler(); cd.angle = math.radians(c[6]); cd.clip_start = .05
    S.view_settings.exposure = c[7] if len(c) > 7 else .3; so.rotation_euler = (math.radians(30 if n == "top" else 52), 0, math.radians(c[8] if len(c) > 8 else (-34 if c[2] > 0 else 146)))
    bpy.context.view_layer.update(); json.dump([(t, *(lambda q: (q.x, 1 - q.y))(w2c(S, co, Vector((x, -z, y))))) for t, x, y, z in LAB], open(out + ".json", "w"))
    R.filepath = out; bpy.ops.render.render(write_still=True); print("done", n, flush=True)
'''
exec(tail)
