"""Takes the approved drawing (scene.py and house.py, made for Blender) and hands over its shapes for the game.
Gives: PARTS name -> list of (points, uv, both sides?), DOORS name -> dict(o, parts, box, angle), LAMPBOX."""
import sys, re, math, grand; HO = "/tmp/ho/"
def load_modern():
    """The modern head office: the same drawing without a style."""
    sys.argv = ["scene.py", "view=out", "out=x", "open=1", "cam=0,0,0,0,0,0,50"]; s = open(HO + "scene.py").read(); s = grand.patch(s); s = s[:s.index("for k, q in M.items(): q.make(k, MATS[k])")]
    for a, b in (*COMMON, ("ytop = (lambda a: top(a)) if gable", "ytop = (lambda a: top(a) + .08) if gable"), ("w.at(r, EAVES, d), w.at(0, top(0), d)]", "w.at(r, EAVES, d), w.at(r, top(r) + .07, d), w.at(0, top(0) + .07, d), w.at(-r, top(r) + .07, d)]"),
                 ('w.box("plaster", a, b, CEIL, top(0), -t_, t_)', 'w.box("plaster", a, b, CEIL, top(0) + .05, -t_, t_)'), ("for y0, y1 in ((head, head + .05),):", "for y0, y1 in ((head - .003, head + .05),):"), ("for c0, c1 in ((s - .05, s), (e, e + .05)): w.box(\"frame\", c0, c1, sill, head, t2", "for c0, c1 in ((s - .05, s + .003), (e - .003, e + .05)): w.box(\"frame\", c0, c1, sill, head, t2"), ("for s in OUTSIDE: outer(s)", "exec(EXTRA, globals())\nfor s in OUTSIDE: outer(s)")): assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
    g = {"__name__": "x", "BOXED": [0], "EXTRA": MODERN, "GAMEDOORS": {}}; exec(compile(s, "scene", "exec"), g); return g
COMMON = (("s.v, s.f, s.uv = [], [], []", "s.v, s.f, s.uv, s.d = [], [], [], []"), ("s.f.append(tuple(range(k, k + len(pts))))", "s.f.append(tuple(range(k, k + len(pts)))); s.d.append(not BOXED[0])"),
          ("*[w.at(q, top(q), s_) for q in reversed(qs)]", "*[w.at(q, top(q) + .05, s_) for q in reversed(qs)]"), ("class Wall:\n", "box_ = box\ndef box(*a, **k):\n    BOXED[0] = 1; box_(*a, **k); BOXED[0] = 0\nclass Wall:\n"))
def load():
    sys.argv = ["scene.py", "view=out", "out=x", "style=house", "open=1", "cam=0,0,0,0,0,0,50"]
    h = open(HO + "house.py").read()
    h, n = re.subn(r'; F\.box\("white", DX - \.19.*?\(1\.445, 1\.65\)\]', "", h); assert n == 1    # the front door's little window moves with the door
    for a, b in (('w.at(0, top(0), -t2)])', 'w.at(r, top(r) + .07, -t2), w.at(0, top(0) + .07, -t2), w.at(-r, top(r) + .07, -t2)])'), ('lambda a: top(a) + .02); x = -h', 'lambda a: top(a) + .06); x = -h'), ('(x - .04, 2.36, W + dp - .28)', '(x - .04, 2.28, W + dp - .16)'), ('box("white", (x - g, 0, z0), (x, y - .03, z1))', 'box("white", (x - g, 0, z0), (x, y - .03, z1 - .003))'), ('box("plaster", (q["x0"] + .0, 2.70, z0)', 'box("plaster", (q["x0"] - .003, 2.697, z0)'), ('box("floor", (OLD[1] - TH, -.02, 1.4), (OLD[1], FLOOR, 2.46))', 'box("floor", (OLD[1] - TH, -.02, 1.4), (OLD[1], FLOOR + .003, 2.46))')): assert h.count(a) == 1, a; h = h.replace(a, b)      # faces in one plane would flicker
    s = open(HO + "scene.py").read(); s = s[:s.index("for k, q in M.items(): q.make(k, MATS[k])")]
    def one(a, b):
        nonlocal s; assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
    one("s.v, s.f, s.uv = [], [], []", "s.v, s.f, s.uv, s.d = [], [], [], []"); one("s.f.append(tuple(range(k, k + len(pts))))", "s.f.append(tuple(range(k, k + len(pts)))); s.d.append(not BOXED[0])")
    one("*[w.at(q, top(q), s_) for q in reversed(qs)]", "*[w.at(q, top(q) + .05, s_) for q in reversed(qs)]")      # no gap under the roof
    one("class Wall:\n", "box_ = box\nSTEP = [0]\ndef box(m, lo, hi, *a, **k):\n    STEP[0] = (STEP[0] * 7 + 3) % 11; e = .0003 + STEP[0] * .0003; lo, hi = np.minimum(lo, hi) - e, np.maximum(lo, hi) + e      # no two faces in exactly the same place: that would flicker\n    BOXED[0] = 1; box_(m, lo, hi, *a, **k); BOXED[0] = 0\nclass Wall:\n")
    one('exec(open("/tmp/ho/%s.py" % A["style"]).read())', "exec(HOUSE, globals())"); one("for s in OUTSIDE: outer(s)", "exec(EXTRA, globals())\nfor s in OUTSIDE: outer(s)")
    g = {"__name__": "x", "BOXED": [0], "HOUSE": h, "EXTRA": EXTRA, "GAMEDOORS": {}}; exec(compile(s, "scene", "exec"), g); return g
EXTRA = r'''
CAN = {id(q): n for n, q in M.items()}
def taken(name, w, hinge, a, b, h, ang, draw):
    k = {id(q): (len(q.v), len(q.f)) for q in M.values()}; draw(); o = w.at(hinge, 0, 0); parts = {}
    for q in {id(q): q for q in M.values()}.values():
        v, f = k[id(q)]
        for F_, D_ in zip(q.f[f:], q.d[f:]): parts.setdefault(CAN[id(q)], []).append(([(q.v[i][0] - o[0], q.v[i][2], -q.v[i][1] - o[2]) for i in F_], [q.uv[i] for i in F_], D_))
        del q.v[v:], q.uv[v:], q.f[f:], q.d[f:]
    lo, hi = w.at(a, .03, -.03), w.at(b, h, .03); GAMEDOORS[name] = dict(o=o, parts=parts, box=([min(p, q) - r for p, q, r in zip(lo, hi, o)], [max(p, q) - r for p, q, r in zip(lo, hi, o)]), angle=ang)
leaf_ = leaf
def leaf(w, hinge, free, h, kind, ang):
    key = {(True, .7): "bootRoom", (False, -7.03): "toilet", (False, -5.68): "kitchenBoot", (False, 4.30): "manager"}.get((w.x, w.c), "mainOffice")
    ang = abs(ang) if key == "bootRoom" else ang                      # into the boot room: open, it would stand before the stairs
    a, b = sorted((hinge, free)); taken(key + "Door", w, hinge, a, b, h, ang, (lambda: glazed(w, hinge, free, h)) if key != "toilet" else (lambda: leaf_(w, hinge, free, h, kind, 0)))
def glazed(w, hinge, free, h):
    """An oak door with six panes of clear glass."""
    a, b = sorted((hinge, free)); y0 = FLOOR + .008; c = (a + b) / 2; t = .022
    for p, q in ((a, a + .105), (b - .105, b)): w.box("oak", p, q, y0, h, -t, t)
    for p, q in ((y0, .27), (h - .115, h)): w.box("oak", a + .105, b - .105, p, q, -t, t)
    w.box("oak", c - .0125, c + .0125, .27, h - .115, -.016, .016)
    for i in (1, 2): y = .27 + (h - .385) * i / 3; w.box("oak", a + .105, b - .105, y - .0125, y + .0125, -.0155, .0155)
    w.box("glass", a + .1, b - .1, .265, h - .11, -.003, .003); k = free + (.055 if free < hinge else -.055)
    for s in (-1, 1): w.box("iron", k - .022, k + .022, .93, 1.13, s * t, s * (t + .008)); w.box("iron", k - .008, k + .008, 1.04, 1.056, s * (t + .008), s * (t + .045)); w.box("iron", min(k - .008, k + (.11 if free < hinge else -.11)), max(k + .008, k + (.11 if free < hinge else -.11)), 1.04, 1.056, s * (t + .032), s * (t + .047))
def plankdoor(w, a, b, h, m="oakb"):
    """Planks with iron straps, hung on the right as seen in x, so that it opens against the wall and not over the toilet door."""
    a, b = a + .024, b - .024; front = w.c > 0
    def draw():
        n = 6; st = (b - a) / n
        for i in range(n): w.box(m, a + i * st + .003, a + (i + 1) * st - .003, FLOOR + .01, h, -.02, .025)
        w.box(m, a, b, FLOOR + .012, h - .002, -.012, .017)
        for y in (.45, h - .4): w.box("iron", b - (b - a) * .8, b - .02, y, y + .05, .025, .034); w.box(m, a + .05, b - .05, y - .04, y + .09, -.038, -.02)
        for d0, d1 in ((.025, .034), (-.029, -.02)): w.box("iron", a + .07, a + .13, .96, 1.20, d0, d1)
        for d0, d1, e0, e1 in ((.034, .066, .066, .082), (-.061, -.029, -.077, -.061)): w.box("iron", a + .09, a + .11, 1.09, 1.11, d0, d1); w.box("iron", a + .09, a + .22, 1.09, 1.11, e0, e1)
        if front:
            c = (a + b) / 2
            for d0, d1, e0, e1 in ((.02, .05, .049, .056), (-.045, -.015, -.051, -.044)): w.box("white", c - .19, c + .19, 1.42, 1.86, d0, d1); [w.box("frame", c + x, c + x + .155, y, y + .185, e0, e1) for x in (-.165, .01) for y in (1.445, 1.65)]
    taken("frontDoor" if front else "yardDoor", w, b, a, b, h, -88 if front else 88, draw)
def outside(): box("flags", (DX - .85, -.2, HW), (DX + .85, .010, HW + .9)); box("flags", (-5.3, -.2, -HW - .9), (-3.64, .010, -HW)); box("ashlar", (-5.0, -.02, -HW - .03), (-3.94, FLOOR + .003, -3.68))
'''
MODERN = EXTRA[:EXTRA.index('leaf_ = leaf')] + r'''
leaf_ = leaf
# hinge side and way of opening: rooms off the passage open inwards, so that no two open doors meet
KNOWN = {(True, 5.85, -4.04): ("frontLeft", 88), (True, 5.85, -1.96): ("frontRight", -88), (True, -5.85, .563): ("yardDoor", -88), (False, -11.85, -3.467): ("bootYardDoor", 88),
 (False, -6, -1.327): ("bootDoor", -86), (False, -6, .533): ("canteenDoor", 86), (True, 0, -7.817): ("canteenBootDoor", -86), (True, 0, -2.067): ("passageDoor", -86), (True, -1.66, -4.947): ("toiletOneDoor", 86), (True, -1.66, -2.807): ("toiletTwoDoor", 86),
 (False, 0, -1.327): ("operationsBackDoor", 86), (False, 0, .633): ("operationsDoor", 86), (False, 6, -1.627): ("managerDoor", 86), (False, 6, .633): ("boardroomDoor", 86)}
def leaf(w, hinge, free, h, kind, ang):
    name, ang = KNOWN[w.x, w.c, round(hinge, 3)]; a, b = sorted((hinge, free)); taken(name, w, hinge, a, b, h, ang, lambda: leaf_(w, hinge, free, h, kind if kind in ("glass", "steel") or name.startswith("toilet") else "glass", 0))      # glass doors throughout, but not at the toilets
POCKET.update({("z", -6, -1.36): -1, ("z", -6, .50): 1, ("x", 0, -7.85): -1, ("x", 0, -2.10): -1, ("z", 0, -1.36): -1, ("x", -1.66, -4.98): 1, ("x", -1.66, -2.84): 1})      # every door in a stud wall; those in the glass walls and outside keep their hinges
def slideleaf(w, s, e, way):
    """A door that slides into the wall, with pulls let into it. Open, 5 cm of it still show."""
    name = KNOWN[w.x, w.c, round(s + .033, 3)][0]; a, b = (s, e - .033) if way < 0 else (s + .033, e); h = 2.125; y0 = FLOOR + .008; c = b - .035 if way < 0 else a + .035; far = e - .033 - s - .05
    def draw():
        if name.startswith("toilet"): w.box("oak", a, b, y0, h, -.022, .022)
        else:
            for c0, c1 in ((a, a + .07), (b - .07, b)): w.box("frame", c0, c1, y0, h, -.022, .022)
            for q0, q1 in ((y0, .20), (h - .07, h)): w.box("frame", a + .07, b - .07, q0, q1, -.02, .02)
            w.box("glass", a + .06, b - .06, .19, h - .06, -.006, .006)
        for d in (-1, 1): w.box("galv", c - .019, c + .019, .86, 1.26, d * .021, d * .0245); w.box("sign", c - .011, c + .011, .875, 1.245, d * .0242, d * .0252)
    taken(name, w, a, a, b, h, tuple(float(v) for v in np.subtract(w.at(a + way * far, 0, 0), w.at(a, 0, 0))), draw)
def outside(): box("concrete", (GX0 - .2, -.25, W), (GX1 + .2, .010, W + 3.3)); box("concrete", (.3, -.25, -W - 1.1), (1.8, .010, -W)); box("concrete", (-L - 1.1, -.25, -3.8), (-L, .010, -2.2)); box("concrete", (.5, -.02, -W), (1.56, FLOOR + .003, -ZI)); box("concrete", (-L, -.02, -3.53), (-XI, FLOOR + .003, -2.47))
'''
