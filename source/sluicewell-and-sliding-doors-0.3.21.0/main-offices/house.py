# The traditional head office: same floor plan, sandstone walls, stone-slate roof. Run inside scene.py.
exec(open("/tmp/ho/plan_house.py").read()); TAN = math.tan(math.radians(PITCH)); RIDGE = EAVES + W * TAN; top = lambda z: EAVES + (W - abs(z)) * TAN
WINDOWS = (-1.73, .67, 3.07); WHALF, WZ = .41, (1.25, 2.20)      # roof windows over the main office: each fills two bays between the rafters, and the rafter in the middle is cut
def globe(x, y, z, r, half=False, n=14, k=7):
    """A round lamp of glass; half: a dome under the ceiling."""
    T = [(math.pi / 2 if half else .42) + (math.pi - (math.pi / 2 if half else .42)) * i / k for i in range(k + 1)]; f = lambda t, a: (x + r * math.sin(t) * math.cos(a * 2 * math.pi / n), y + r * math.cos(t) * (.62 if half else 1), z + r * math.sin(t) * math.sin(a * 2 * math.pi / n)); BOXED[0] = 1
    for i in range(k):
        for a in range(n): P = [f(T[i], a), f(T[i], a + 1), f(T[i + 1], a + 1), f(T[i + 1], a)]; M["lamp"].poly(P if i < k - 1 else P[:3])
    BOXED[0] = 0
def ring(m, x, z, y0, y1, r0, r1, n=14):
    """A turned piece, closed all round."""
    f = lambda a, r, y: (x + r * math.cos(a * 2 * math.pi / n), y, z + r * math.sin(a * 2 * math.pi / n)); BOXED[0] = 1
    for a in range(n): M[m].poly([f(a, r0, y0), f(a, r1, y1), f(a + 1, r1, y1), f(a + 1, r0, y0)])
    M[m].poly([f(a, r0, y0) for a in range(n)]); M[m].poly([f(a, r1, y1) for a in range(n)][::-1]); BOXED[0] = 0
SMALL = 1; OX = sum(OLD) / 2; OL = (OLD[1] - OLD[0]) / 2; PASS = 1; CX = DX
P2 = {}
shift = lambda D, o: {k: [(a - o, b - o, *c) for a, b, *c in v] if k in ("front", "back") else v for k, v in D.items()}
for n, m in dict(sand=mat("sand", tex=T_ + "sand.png", nrm=T_ + "sandN.png", rough=.9, nstr=1.2), ashlar=mat("ashlar", tex=T_ + "ashlar.png", rough=.85), slate=mat("slate", tex=T_ + "slate.png", nrm=T_ + "slateN.png", rough=.9), oakb=mat("oakb", tex="/tmp/ho/tex/planks.png", rough=.6), iron=mat("iron", (30, 30, 31), .5, .6), beam=mat("beam", (118, 84, 54), .7, bump=6), green=mat("green", (44, 72, 54), .5), flags=mat("flags", tex=T_ + "ashlar.png", rough=.6), pot=mat("pot", (168, 92, 60), .8), brass=mat("brass", (176, 138, 72), .35, .8)).items(): MATS[n] = m; M[n] = Mesh()
MATS["concrete"] = mat("cobble", (150, 136, 112), .95, bump=4); MATS["liner"] = MATS["plaster"]; MATS["galv"] = MATS["iron"]
MATS["oak"] = MATS["beam"]; MATS["smooth"] = mat("smooth", tex=T_ + "ashlar.png", rough=.8); M["smooth"] = Mesh()
Sg = lambda a, b, c, hd: (a, b, .12, hd, "arch")
UV = lambda pts, w: [((p[0] if w.x else p[2]) / 2.4, p[1] / 2.4) for p in pts]
def stone(w, a0, a1, y0, y1f, y0f=None, out=None):
    """A piece of the outside face, with its thickness at openings."""
    if a1 - a0 < .003: return
    d = TH / 2 if out is None else out; lo = y0f or (lambda a: y0); br = sorted({a0, a1, *([0.0] if a0 < 0 < a1 else [])})
    for p, q in zip(br, br[1:]):
        P = [w.at(p, min(lo(p), CUT), d), w.at(q, min(lo(q), CUT), d), w.at(q, min(y1f(q), CUT), d), w.at(p, min(y1f(p), CUT), d)]
        if max(P[2][1], P[3][1]) - min(P[0][1], P[1][1]) > .002: M["sand"].poly(P, UV(P, w))
def outer(side):
    w = dict(front=Wall("x", W - TH / 2, 1), back=Wall("x", -W + TH / 2, -1), left=Wall("z", -L + TH / 2, -1), right=Wall("z", L - TH / 2, 1))[side]; h = L if w.x else W; t2 = TH / 2; r = h - TH; lim = lambda v: max(-r, min(r, v)); ytop = (lambda a: EAVES + .1) if w.x else (lambda a: top(a) + .02); x = -h
    def back(a, b, y0, y1):
        w.box("plaster", lim(a), lim(b), max(y0, 0), min(y1, EAVES), -t2, -t2 + .03)
        if CUT < 9: w.box("sand", a, b, max(y0, 0), min(y1, CUT), -t2 + .03, t2 - .002)
    for s, e, sill, head, kind in sorted(OUTSIDE[side]) + [(h, h, 0, 0, None)]:
        if PASS == 1: stone(w, x, s, -.2, ytop); back(x, s, 0, EAVES)
        if kind:
            cy = (lambda a: head) ; A_ = "ashlar"; o = .025
            if sill > 0 and PASS == 1: stone(w, s, e, -.2, lambda a: sill); back(s, e, 0, sill)
            if kind == "arch":
                hw, c, rise = (e - s) / 2, (s + e) / 2, .50; R_ = (hw * hw + rise * rise) / (2 * rise); arc = lambda a: head - R_ + math.sqrt(max(R_ * R_ - (a - c) ** 2, 0)); n = 13; qs = [s + (e - s) * i / n for i in range(n + 1)]
                for a, b in zip(qs, qs[1:]):
                    stone(w, a, b, 0, ytop, arc); y = (arc(a) + arc(b)) / 2
                    M["ashlar"].poly([w.at(a, min(arc(a), CUT), t2), w.at(b, min(arc(b), CUT), t2), w.at(b, min(arc(b), CUT), -t2), w.at(a, min(arc(a), CUT), -t2)])
                    if CUT > 9:                          # the arch stones, with a gap between each
                        ca, cb = [math.atan2(q - c, arc(q) - (head - R_)) for q in (a + .008, b - .008)]; f = lambda an, rr: w.at(c + rr * math.sin(an), head - R_ + rr * math.cos(an), t2 + o); P = [f(ca, R_), f(cb, R_), f(cb, R_ + .27), f(ca, R_ + .27)]; M["ashlar"].poly(P)
                        for i in range(4): p, q = P[i], P[(i + 1) % 4]; k = lambda v: tuple(np.add(v, np.subtract(w.at(0, 0, t2 - .01), w.at(0, 0, t2 + o)))); M["ashlar"].poly([p, k(p), k(q), q])
                [M['plaster'].poly([w.at(a, min(arc(a), CUT), -t2 - .001), w.at(b, min(arc(b), CUT), -t2 - .001), w.at(b, min(head + .01, CUT), -t2 - .001), w.at(a, min(head + .01, CUT), -t2 - .001)]) for a, b in zip(qs, qs[1:])]
                back(s, e, head, EAVES); spring = head - rise
                fr = "beam"; dd = (-.02, .06)
                for i in range(4): q = s + .035 + (e - s - .07) * i / 3; w.box(fr, q - .035, q + .035, sill, arc(min(max(q, s + .04), e - .04)), *dd)
                w.box(fr, s, e, sill, sill + .09, *dd); w.box(fr, s, e, spring - .04, spring + .03, *dd); w.box("ashlar", s - .05, e + .05, sill - .1, sill, t2 - .15, t2 + .06)
                for a, b in zip(qs, qs[1:]): M["glass"].poly([w.at(a, sill, .02), w.at(b, sill, .02), w.at(b, min(arc(b), CUT), .02), w.at(a, min(arc(a), CUT), .02)]); M["beam"].poly([w.at(a, min(arc(a) - .07, CUT), .06), w.at(b, min(arc(b) - .07, CUT), .06), w.at(b, min(arc(b), CUT), .06), w.at(a, min(arc(a), CUT), .06)])
            else:
                up = [u for u in UPS.get(side, ()) if abs(u[0] - s) < .01] if PASS == 1 else []
                if up: stone(w, s, e, head, lambda a: up[0][2]); back(s, e, head, up[0][2])
                else: stone(w, s, e, head, ytop); back(s, e, head, EAVES)
            for j, (a, b) in enumerate(((s - .16, s), (e, e + .16))) if kind != "entry" else ():    # dressed jambs, long and short
                y = max(sill, 0); i = 0; hh = head if kind != "arch" else head - .5
                while y < hh - .01: z = min(y + .30, hh); g = .10 if i % 2 else 0; w.box("ashlar", a - (g if j == 0 else 0), b + (g if j else 0), y + .006, z, t2 - .01, t2 + o); y = z; i += 1
                w.box("ashlar", s if j == 0 else e - .02, s + .02 if j == 0 else e, sill, hh, -t2 + .03, t2)
            if kind in ("small", "plank"): w.box("ashlar", s - .26, e + .26, head, head + .26, t2 - .01, t2 + o); w.box("ashlar", s, e, head - .02, head, -t2, t2)
            if kind == "small":
                w.box("ashlar", s - .2, e + .2, sill - .12, sill, t2 - .12, t2 + .07); w.box("beam", s, e, sill - .03, sill + .012, -t2 - .04, t2 - .12); n = max(2, round((e - s) / .4))
                for c0, c1 in ((s, s + .055), (e - .055, e)): w.box("white", c0, c1, sill, head, -.01, .05)
                for i in range(1, n): c = s + (e - s) * i / n; w.box("white", c - .011, c + .011, sill, head, -.004, .036)
                m = (sill + head) / 2
                for y0, y1 in ((sill, sill + .07), (m - .025, m + .025), (head - .055, head)): w.box("white", s, e, y0, y1, -.008, .048)
                for y in ((sill + .07 + m) / 2, (m + head) / 2) if head - sill > 1 else (): w.box("white", s, e, y - .011, y + .011, -.004, .036)
                w.box("glass", s, e, sill, head, .015, .025)
            if kind == "entry":
                f = Wall("x", W - TH / 2, 1); f.box("beam", s, s + .06, 0, 2.40, -.05, .06); f.box("beam", e - .06, e, 0, 2.40, -.05, .06); f.box("beam", s, e, 2.34, 2.40, -.05, .06)
        x = e
    if PASS == 1 and side in ("left", "right") and CUT > 9:            # slits for air, and the owl hole
        M["liner"].poly([w.at(-r, EAVES, -t2), w.at(r, EAVES, -t2), w.at(0, top(0), -t2)])
        for a in (): w.box("ashlar", a - .15, a + .15, 3.75, 4.85, t2 - .01, t2 + .02); w.box("iron", a - .05, a + .05, 3.85, 4.75, t2, t2 + .024)
        n = 20
        for i in range(0): a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = lambda an, rr, d: w.at(rr * math.sin(an), 5.32 + rr * math.cos(an), d); M["ashlar"].poly([q(a0, .17, t2 + .02), q(a1, .17, t2 + .02), q(a1, .34, t2 + .02), q(a0, .34, t2 + .02)]); 0 and M["iron"].poly([w.at(0, 5.32, t2 + .012), q(a0, .17, t2 + .012), q(a1, .17, t2 + .012)])
def quoins():
    for sx in (-1, 1):
        for sz in (-1, 1):
            y, i = 0, 0
            while y < EAVES + .05: z = min(y + .33, EAVES + .1); a, b = (.42, .26) if i % 2 else (.26, .42); box("ashlar", (sx * (L + .025), y + .006, sz * (W + .025)), (sx * (L - a), z, sz * (W - b))); y = z; i += 1
def plankdoor(w, a, b, h, m="oakb"):
    n = max(5, round((b - a) / .17)); st = (b - a) / n
    for i in range(n): w.box(m, a + i * st + .004, a + (i + 1) * st - .004, FLOOR + .01, h, -.02, .025)
    for y in (.45, h - .4): w.box("iron", a + .02, a + (b - a) * .8, y, y + .05, .025, .034)
    w.box("iron", b - .16, b - .11, 1.0, 1.16, .025, .06)
def openings():
    MATS["oakb"] = MATS["beam"]; F = Wall("x", W - TH / 2, 1); a, b = DOOR; plankdoor(F, a, b, 2.13, "green")
    F.box("white", (a + b) / 2 - .19, (a + b) / 2 + .19, 1.42, 1.86, .02, .05); [F.box("frame", (a + b) / 2 + x, (a + b) / 2 + x + .155, y, y + .185, .045, .056) for x in (-.165, .01) for y in (1.445, 1.65)]
    plankdoor(Wall("x", -W + TH / 2, -1), -5.0, -3.94, 2.13, "green")
    w = Wall("z", OLD[1] - TH / 2, 1); leaf(w, 1.42, 2.44, 2.13, "timber", 86 if OPEN else 0)
inner_ = inner
def inner():
    global INSIDE, CEIL
    k, c = M["frame"], CEIL; M["frame"] = M["beam"]; INSIDE = INHOUSE; CEIL = HCEIL; inner_(); INSIDE = INEXT; CEIL = c; inner_(); M["frame"] = k
def slope(m, x0, x1, zr, yr, ze, ye, s, rows, u=1 / 4.0):
    """One slope of stone slates in steps, from the ridge down. s: +1 to the front, -1 to the back."""
    for i in range(len(rows) - 1):
        f0, f1 = rows[i], rows[i + 1]; z0, z1 = zr + (ze - zr) * f0, zr + (ze - zr) * f1; y0, y1 = yr + (ye - yr) * f0, yr + (ye - yr) * f1; M[m].poly([(x0, y0 + .005, s * z0), (x1, y0 + .005, s * z0), (x1, y1 + .035, s * z1), (x0, y1 + .035, s * z1)], [(x0 * u, 1 - f0), (x1 * u, 1 - f0), (x1 * u, 1 - f1), (x0 * u, 1 - f1)])
        M[m].poly([(x0, y1 + .035, s * z1), (x1, y1 + .035, s * z1), (x1, y1, s * z1), (x0, y1, s * z1)], [(x0 * u, 1 - f1 + .004), (x1 * u, 1 - f1 + .004), (x1 * u, 1 - f1), (x0 * u, 1 - f1)])
def roof_old():
    rows = np.load("/tmp/ho/tex/rows.npy"); ov = .28; zc = W + ov; e = L + .10; ly = lambda z: top(z) + .16
    for s in (-1, 1):
        slope("slate", -e, e, 0, ly(0), zc, ly(zc), s, rows); M["liner"].poly([(-e, top(0) + .06, 0), (e, top(0) + .06, 0), (e, top(zc) + .06, s * zc), (-e, top(zc) + .06, s * zc)])
        for x in (-e, e): M["ashlar"].poly([(x, ly(0) + .03, 0), (x, ly(zc) + .03, s * zc), (x, ly(zc) - .1, s * zc), (x, ly(0) - .1, 0)])
        g = ly(zc); z = s * (zc + .06)
        for a, b in [(-e, e)]:
            for i in range(8): a0, a1 = math.pi * i / 8, math.pi * (i + 1) / 8; q = lambda an: (g - .05 - .07 * math.sin(an), z - .07 * math.cos(an)); M["iron"].poly([(a, *q(a0)), (b, *q(a0)), (b, *q(a1)), (a, *q(a1))])
        for x in (-L + .5, L - .28): box("iron", (x - .035, 0, s * (W + .04)), (x + .035, g - .1, s * (W + .11))); box("iron", (x - .035, g - .2, s * (W + .04)), (x + .035, g - .1, s * (zc + .06)))
        for i in range(40):                                # ridge stones
            a = -e + i * 2 * e / 40; M["ashlar"].poly([(a + .006, ly(0) + .09, 0), (a + 2 * e / 40 - .006, ly(0) + .09, 0), (a + 2 * e / 40 - .006, ly(.24) + .06, s * .24), (a + .006, ly(.24) + .06, s * .24)])
    for x0 in ():                                  # small rooflights over the operations office
        for s in (-1,): q = lambda z, d: (ly(z) + d); M["rooflight"].poly([(x0 + .06, q(1.3, .06), s * 1.3), (x0 + .84, q(1.3, .06), s * 1.3), (x0 + .84, q(2.3, .06), s * 2.3), (x0 + .06, q(2.3, .06), s * 2.3)]); [slab("iron", [(xa, q(za, .075), s * za), (xb, q(za, .075), s * za), (xb, q(zb, .075), s * zb), (xa, q(zb, .075), s * zb)], .03) for xa, xb, za, zb in ((x0, x0 + .9, 1.24, 1.32), (x0, x0 + .9, 2.28, 2.36), (x0, x0 + .07, 1.24, 2.36), (x0 + .83, x0 + .9, 1.24, 2.36), (x0 + .435, x0 + .465, 1.24, 2.36))]; M["rooflight"].poly([(x0 + .06, top(1.3) + .055, s * 1.3), (x0 + .84, top(1.3) + .055, s * 1.3), (x0 + .84, top(2.3) + .055, s * 2.3), (x0 + .06, top(2.3) + .055, s * 2.3)])
def chimneys():
    for c in (OLD[1] - .47, OLD[0] + .47):
        for s in (-1, 1): stone(Wall("x", 0, s), c - .42, c + .42, top(.42), lambda a: RIDGE + 1.05, out=.42); stone(Wall("z", c, s), -.42, .42, top(.42), lambda a: RIDGE + 1.05, out=.42)
        box("ashlar", (c - .49, RIDGE + 1.05, -.49), (c + .49, RIDGE + 1.19, .49))
        for x in (c - .2, c + .2): bpy.ops.mesh.primitive_cylinder_add(radius=.12, depth=.45, location=(x, 0, RIDGE + 1.38)); bpy.context.object.data.materials.append(MATS["pot"])
def beams():
    """Oak trusses, purlins and rafters over the main office, in the extension."""
    x0, x1 = -2.94, 4.24
    for x in (-.55, 1.85):
        box("beam", (x - .1, 3.02, -ZI), (x + .1, 3.24, ZI)); box("beam", (x - .1, 3.24, -.1), (x + .1, RIDGE - .12, .1))
        for s in (-1, 1): slab("beam", [(x - .09, top(0) - .02, 0), (x + .09, top(0) - .02, 0), (x + .09, top(ZI) - .02, s * ZI), (x - .09, top(ZI) - .02, s * ZI)][::s], .2); slab("beam", [(x - .06, 3.6, s * .1), (x + .06, 3.6, s * .1), (x + .06, top(1.8) - .18, s * 1.8), (x - .06, top(1.8) - .18, s * 1.8)][::s], .14)
    for z in (-2.3, -1.15, 0, 1.15, 2.3): box("beam", (x0, top(z) - .14, z - .07), (x1, top(z) + .03, z + .07))
    for i in range(15):
        x = x0 + .25 + i * .48
        for za, zb in ((0, WZ[0] - .01), (WZ[1] + .01, ZI)) if any(abs(x - c) < .05 for c in WINDOWS) else ((0, ZI),):
            for s in (-1, 1): slab("beam", [(x - .035, top(za) + .02, s * za), (x + .035, top(za) + .02, s * za), (x + .035, top(zb) + .02, s * zb), (x - .035, top(zb) + .02, s * zb)][::s], .07)
def upstairs():
    """The stairs, the first floor with its opening and rail, and the roof beams over it."""
    q = STAIR; n, t = q["n"], q["top"]; g = (q["x0"] - q["x1"]) / (n - 1); a, b = OLD[0] + TH, OLD[1] - TH; z0, z1 = .76, 1.66; rail = lambda x: (q["x0"] - x) / g * t / n
    for i in range(n - 1):
        x, y = q["x0"] - i * g, (i + 1) * t / n; box("white", (x - g, 0, z0), (x, y - .03, z1)); box("oak", (x - g, y - .03, z0), (x + .025, y, z1 + .02))
    for i in range(0, n - 1):
        x = q["x0"] - (i + .5) * g; y = (i + 1) * t / n
        if x > -6.95 and CUT > 2: box("beam", (x - .015, y, z1 - .05), (x + .015, y + .86, z1 - .02))
    if CUT > 9: slab("beam", [(q["x0"] + .02, 1.02, z1 - .07), (q["x0"] + .02, 1.02, z1), (-6.97, 1.02 + rail(-6.97), z1), (-6.97, 1.02 + rail(-6.97), z1 - .07)], .06); box("beam", (q["x0"] - .02, 0, z1 - .08), (q["x0"] + .07, 1.12, z1 + .01))
    if CUT < 3.1: return
    for x0, x1, v0, v1 in ((a, b, -3.7, z0 - .04), (a, b, z1 + .04, 3.7), (a, q["x1"], z0 - .04, z1 + .04), (q["x0"] + .03, b, z0 - .04, z1 + .04)): box("floor", (x0, 2.95, v0), (x1, t, v1))
    for v in (z0 - .04, z1): box("plaster", (q["x1"], 2.70, v), (q["x0"] + .03, 2.95, v + .04))
    box("plaster", (q["x0"] + .0, 2.70, z0), (q["x0"] + .03, 2.95, z1))
    def bar(p, r_):
        (x0, v0), (x1, v1) = p, r_; d = max(abs(x1 - x0), abs(v1 - v0)); k = round(d / .12)
        for i in range(k + 1): x, v = x0 + (x1 - x0) * i / k, v0 + (v1 - v0) * i / k; w = .035 if i in (0, k) else .013; box("beam", (x - w, t, v - w), (x + w, t + (1.0 if i in (0, k) else .9), v + w))
        box("beam", (min(x0, x1) - .03, t + .88, min(v0, v1) - .03), (max(x0, x1) + .03, t + .94, max(v0, v1) + .03))
    x_ = q["x0"] + .06; bar((q["x1"], z0 - .06), (x_, z0 - .06)); bar((q["x1"], z1 + .06), (x_, z1 + .06)); bar((x_, z0 - .06), (x_, z1 + .06))
    if CUT > 9:
        tp = lambda z: HEAVES + (HW - abs(z)) * TAN
        for x in (-7.66, -6.19, -4.72):
            box("beam", (x - .08, 5.95, -(HW - 1.36)), (x + .08, 6.13, HW - 1.36))
            for s in (-1, 1): slab("beam", [(x - .08, tp(0) - .02, 0), (x + .08, tp(0) - .02, 0), (x + .08, tp(3.7) - .02, s * 3.7), (x - .08, tp(3.7) - .02, s * 3.7)][::s], .17)
        for z in (-1.9, 0, 1.9): box("beam", (a, tp(z) - .12, z - .06), (b, tp(z) + .03, z + .06))
        for i in range(12):
            x = a + .28 + i * .48
            for s in (-1, 1): slab("beam", [(x - .035, tp(0) + .02, 0), (x + .035, tp(0) + .02, 0), (x + .035, tp(3.7) + .02, s * 3.7), (x - .035, tp(3.7) + .02, s * 3.7)][::s], .06)
        for x, z, y in ((-6.75, -1.45, 4.72), (-5.65, -1.45, 4.72), (-5.6, 2.5, 4.9)):
            n_ = 14
            for i in range(n_): a0, a1 = 2 * math.pi * i / n_, 2 * math.pi * (i + 1) / n_; M["green"].poly([(x + .05 * math.cos(a0), y + .2, z + .05 * math.sin(a0)), (x + .05 * math.cos(a1), y + .2, z + .05 * math.sin(a1)), (x + .24 * math.cos(a1), y, z + .24 * math.sin(a1)), (x + .24 * math.cos(a0), y, z + .24 * math.sin(a0))])
            globe(x, y + .035, z, .055); ring("brass", x, z, y + .07, y + .15, .03, .026); box("iron", (x - .006, y + .2, z - .006), (x + .006, tp(z), z + .006)); light(x, y - .06, z, 30)
def canopy():
    # a small slate canopy on oak brackets over the front door
    cx = sum(DOOR) / 2; hf, dp, ye, pt = .92, .85, 2.42, .70; tp = ye + hf * pt
    for s in (-1, 1):
        n = 5
        for i in range(n):
            u0, u1 = hf * i / n, hf * (i + 1) / n; y0, y1 = tp - u0 * pt, tp - u1 * pt; f0, f1 = 1 - i / 13, 1 - (i + 1) / 13; P = [(cx + s * u0, y0 + .005, W), (cx + s * u0, y0 + .005, W + dp), (cx + s * u1, y1 + .03, W + dp), (cx + s * u1, y1 + .03, W)]; M["slate"].poly(P, [(0, f0), (.25, f0), (.25, f1), (0, f1)]); M["slate"].poly([P[3], P[2], (P[2][0], y1, W + dp), (P[2][0], y1, W)], [(0, f1), (.25, f1), (.25, f1 - .005), (0, f1 - .005)])
        slab("beam", [(cx, tp - .01, W + dp - .05), (cx + s * hf, ye - .01, W + dp - .05), (cx + s * hf, ye - .13, W + dp - .05), (cx, tp - .13, W + dp - .05)], .05); M["beam"].poly([(cx, tp - .012, W), (cx + s * hf, ye - .012, W), (cx + s * hf, ye - .012, W + dp), (cx, tp - .012, W + dp)])
        x = cx + s * .74; box("beam", (x - .045, 1.62, W), (x + .045, 2.44, W + .09)); box("beam", (x - .045, 2.36, W), (x + .045, 2.46, W + dp - .04)); slab("beam", [(x - .04, 1.72, W + .06), (x - .04, 1.84, W + .06), (x - .04, 2.40, W + dp - .16), (x - .04, 2.36, W + dp - .28)], .08)
    box("ashlar", (cx - .07, tp - .02, W), (cx + .07, tp + .05, W + dp)); box("ashlar", (cx - .8, -.05, W), (cx + .8, .10, W + .42)) if 0 else None
    # the painted name board and the badge on the wall
    box("beam", (-5.21, 2.64, W), (-3.31, 2.93, W + .03)); pic("nameold", -4.26, 2.785, W + .034, 1.85, .259); pic("badge", DX - 1.95, 2.82, W + .03, .5, .5, True)
def outside():
    e = EXT["x1"]; box("concrete", (OLD[0] - 1.1, -.25, -HW - 1.1), (OLD[1] + .3, -.012, HW + 1.1)); box("concrete", (DX - 1.0, -.25, HW + 1.1), (DX + 1.0, -.012, HW + 3.2)); box("flags", (DX - .85, -.2, HW), (DX + .85, .006, HW + .9)); box("tile", (OLD[1] + .3, -.25, -W - .9), (e + 1.0, -.011, W + 1.7))
def hearth():
    x, r, hf, op, hd = HEARTH["x"], HEARTH["wall"], HEARTH["half"], HEARTH["open"], HEARTH["head"]; w = Wall("z", x, 1)
    for a, b in ((-hf, -op), (op, hf)): stone(w, a, b, 0, lambda a: top(a), out=0); box("cutface", (x - .006, 0, a + .006), (r, CUT - .003, b - .006)) if CUT < 9 else None
    stone(w, -op, op, hd, lambda a: top(a), out=0)
    for s in (-1, 1): stone(Wall("x", 0, s), r, x, 0, lambda a: top(hf), out=hf); M["sand"].poly([(x, 0, s * op), (r, 0, s * op), (r, min(CUT, hd), s * op), (x, min(CUT, hd), s * op)], [(0, 0), (.3, 0), (.3, .73), (0, .73)])
    box("beam", (x + .10, hd, -hf - .06), (x - .2, hd + .26, hf + .06)); box("ashlar", (x + .5, 0, -hf), (r, FLOOR + .012, hf))
def floors():
    box("concrete", (OLD[0], -.3, -HW), (OLD[1], -.004, HW)); box("concrete", (OLD[1], -.3, -W), (EXT["x1"], -.004, W))
    for n, x0, x1, z0, z1, o in ROOMS:
        c = HCEIL if x1 < OLD[1] else CEIL; box("floor" if "ffice" in n else "tile", (x0 - .06, -.02, z0 - .06), (x1 + .06, FLOOR, z1 + .06))
        if not o and CUT > 9 and CE:
            for u0, u1, v0, v1 in (((x0, x1, 1.72, z1), (STAIR["x0"], x1, z0, 1.72)) if n == "Hall" else ((x0, x1, z0, z1),)): box("white", (u0 - .06 * (n != "Hall"), c, v0 - .06 * (v0 != 1.72)), (u1 + .06, c + .02, v1 + .06 * (v1 != 1.72)))
    upstairs()
    box("ashlar", (DOOR[0], -.02, 3.68), (DOOR[1], FLOOR + .003, HW + .03)); box("floor", (OLD[1] - TH, -.02, 1.4), (OLD[1], FLOOR, 2.46)); hearth()
def lantern(x, y, z, dx=0, dz=0):
    box("iron", (x - .1, y + .26, z - .1), (x + .1, y + .31, z + .1)); box("iron", (x - .09, y - .02, z - .09), (x + .09, y + .01, z + .09)); box("lamp", (x - .05, y + .02, z - .05), (x + .05, y + .2, z + .05)); [box("iron", (x + a - .008, y, z + b - .008), (x + a + .008, y + .27, z + b + .008)) for a in (-.08, .08) for b in (-.08, .08)]; box("iron", (min(x, x - dx) - .012, y + .31, min(z, z - dz) - .012), (max(x, x - dx) + .012, y + .335, max(z, z - dz) + .012)); light(x + dx * .5, y + .1, z + dz * .5, 16)
def lamps():
    for x, z, CEIL in [(-7.6, -.6, 2.7), (-7.6, -2.6, 2.7), (-4.4, -.8, 2.7), (-4.4, -2.6, 2.7), (-5.9, 2.2, 2.7), (-4.2, 2.2, 2.7), (-8.1, 2.2, 2.7), (5.6, -1.8, 3.0), (7.7, -1.8, 3.0), (5.6, .2, 3.0), (7.7, .2, 3.0), (5.6, 2.1, 3.0), (7.7, 2.1, 3.0)]:
        if CUT > 9: ring("brass", x, z, CEIL - .03, CEIL - .002, .135, .135, 18); globe(x, CEIL - .03, z, .12, True, 18, 5)
        light(x, CEIL - .25, z, 16)
    for x, z in [(-1.6, -1.9), (1.25, -1.9), (.35, 2.1), (-1.6, 1.9), (3.2, .1), (1.0, .1)]:
        if CUT > 9:
            n = 14
            for i in range(n): a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; M["green"].poly([(x + .05 * math.cos(a0), 3.0, z + .05 * math.sin(a0)), (x + .05 * math.cos(a1), 3.0, z + .05 * math.sin(a1)), (x + .24 * math.cos(a1), 2.80, z + .24 * math.sin(a1)), (x + .24 * math.cos(a0), 2.80, z + .24 * math.sin(a0))])
            globe(x, 2.835, z, .055); ring("brass", x, z, 2.87, 2.95, .03, .026); box("iron", (x - .006, 3.0, z - .006), (x + .006, top(z), z + .006))
        light(x, 2.74, z, 28)
    if CUT > 9:
        for x in (DX - 1.02, DX + 1.02): lantern(x, 1.85, HW + .28, 0, .28)
        lantern(-3.45, 2.3, -HW - .28, 0, -.28)
        for a, b in zip([OLD[1] + .1] + ARCHES, ARCHES + [EXT["x1"] - .1]):
            x = (a + b) / 2 if a > -2.5 and b < 9 else None
            if x is None: continue
            z = W; box("frame", (x - .05, 1.75, z), (x + .05, 2.05, z + .10)); box("lamp", (x - .035, 2.05, z + .02), (x + .035, 2.053, z + .085)); box("lamp", (x - .035, 1.747, z + .02), (x + .035, 1.75, z + .085)); light(x, 1.6, z + .16, 7); light(x, 2.2, z + .16, 5)
        if FURNISH: light(-1.9, .5, 0, 14)

def ext():
    """The modern extension: larch boards, slim dark frames, a dark standing-seam roof. Set back and lower than the farmhouse."""
    X0, X1, D, E = EXT["x0"], EXT["x1"], EXT["W"], EXT["eaves"]; t2 = TH / 2; tE = lambda z: E + (D - abs(z)) * TAN
    for side in ("back", "right"):
        w = dict(front=Wall("x", D - t2, 1), back=Wall("x", -D + t2, -1), right=Wall("z", X1 - t2, 1))[side]; a0, a1 = (X0, X1) if w.x else (-D + TH - .03, D - TH + .03); i0, i1 = (X0, X1 - TH) if w.x else (-D + TH, D - TH); c = lambda v: max(i0, min(i1, v)); x = a0
        def wall(a, b, y0, y1):
            if b - a < .004 or y1 - y0 < .004: return
            if y0 < .10: w.box("frame", a, b, -.2, .10, -t2 + .03, t2 - .03)
            w.box("timber", a, b, max(y0, .10), y1, -t2 + .03, t2); w.box("plaster", c(a), c(b), max(y0, 0), y1, -t2, -t2 + .03)
        for s, e, sill, head in sorted(EXTWIN[side]) + [(a1, a1, 0, 0)]:
            wall(x, s, 0, E)
            if e > s:
                wall(s, e, 0, sill); wall(s, e, head, E); n = max(1, round((e - s) / .95))
                for i in range(n + 1): q = min(max(s + (e - s) * i / n, s + .03), e - .03); w.box("frame", q - .03, q + .03, sill, head, .0, .09)
                for y0, y1 in ((sill, sill + .06), (head - .06, head)): w.box("frame", s, e, y0, y1, .001, .089)
                w.box("glass", s, e, sill, head, .03, .042)
                for p, q in ((s - .05, s), (e, e + .05)): w.box("frame", p, q, sill - .05, head + .05, t2 - .05, t2 + .05)
                for p, q in ((sill - .05, sill), (head, head + .05)): w.box("frame", s, e, p, q, t2 - .05, t2 + .05)
                for p, q in ((s, s + .012), (e - .012, e)): w.box("plaster", p, q, sill, head, -t2, -.005)
                w.box("plaster", s, e, head - .012, head, -t2, -.005)
            x = e
        if side == "right" and CUT > 9: M["timber"].poly([w.at(-D, E, t2), w.at(D, E, t2), w.at(0, tE(0), t2)])
    if ROOF:
        ov = .16; zc = D + ov; lo = lambda z: tE(z) + .14; xr = X1 + .12
        for s in (-1, 1):
            cuts = [X0] + [v for c in WINDOWS for v in (c - WHALF, c + WHALF)] + [xr]; BOXED[0] = 1
            for i, (p, q) in enumerate(zip(cuts, cuts[1:])):
                for za, zb in ((0, zc),) if i % 2 == 0 else ((0, WZ[0]), (WZ[1], zc)):
                    R_ = [(p, lo(za), s * za), (q, lo(za), s * za), (q, lo(zb), s * zb), (p, lo(zb), s * zb)]; M["roofing"].poly(R_[::-1] if s > 0 else R_); R_ = [(a, y - .09, z) for a, y, z in R_]; M["liner"].poly(R_ if s > 0 else R_[::-1])      # the upper side outside, the lower side in the room
            BOXED[0] = 0
            for c in WINDOWS:                            # an opening right through the roof, lined in white, with a dark frame and clear glass on top
                a, b_ = c - WHALF, c + WHALF; (z0, z1) = WZ; P = lambda x, z, h: (x, tE(z) + h, s * z); H = .22; BOXED[0] = 1
                for L_, want in (([P(a, z0, .05), P(a, z1, .05), P(a, z1, H), P(a, z0, H)], (1, 0, 0)), ([P(b_, z0, .05), P(b_, z1, .05), P(b_, z1, H), P(b_, z0, H)], (-1, 0, 0)), ([P(a, z0, .05), P(b_, z0, .05), P(b_, z0, H), P(a, z0, H)], (0, 0, s)), ([P(a, z1, .05), P(b_, z1, .05), P(b_, z1, H), P(a, z1, H)], (0, 0, -s))):
                    n_ = np.cross(np.subtract(L_[1], L_[0]), np.subtract(L_[2], L_[0])); M["white"].poly(L_ if n_ @ np.array(want, float) > 0 else L_[::-1])
                def bar(m, x0, x1, za, zb, h0, h1):       # a bar lying on the slope
                    Q = [[P(x0, za, h), P(x1, za, h), P(x1, zb, h), P(x0, zb, h)] for h in (h0, h1)]; mid = np.mean(Q, (0, 1))
                    for F_ in [Q[0], Q[1]] + [[Q[0][i], Q[0][(i + 1) % 4], Q[1][(i + 1) % 4], Q[1][i]] for i in range(4)]:
                        n_ = np.cross(np.subtract(F_[1], F_[0]), np.subtract(F_[2], F_[0])); M[m].poly(F_ if n_ @ (np.mean(F_, 0) - mid) > 0 else F_[::-1])
                o, i_ = .075, .035
                for x0, x1, za, zb in ((a - o, a + .012, z0 - o, z1 + o), (b_ - .012, b_ + o, z0 - o, z1 + o), (a + .012, b_ - .012, z0 - o, z0 + .012), (a + .012, b_ - .012, z1 - .012, z1 + o)): bar("frame", x0, x1, za, zb, .125, .235)
                for x0, x1, za, zb in ((a + .0125, a + .012 + i_, z0 + .0125, z1 - .0125), (b_ - .012 - i_, b_ - .0125, z0 + .0125, z1 - .0125), (a + .012 + i_, b_ - .012 - i_, z0 + .0125, z0 + .012 + i_), (a + .012 + i_, b_ - .012 - i_, z1 - .012 - i_, z1 - .0125)): bar("white", x0, x1, za, zb, .165, .215)
                BOXED[0] = 0; M["glass"].poly([P(a + .03, z0 + .03, .195), P(b_ - .03, z0 + .03, .195), P(b_ - .03, z1 - .03, .195), P(a + .03, z1 - .03, .195)])
            n = 26
            for i in range(n + 1): x = X0 + .02 + (xr - X0 - .04) * i / n; [slab("roofing", [(x - .014, lo(za) + .035, s * za), (x + .014, lo(za) + .035, s * za), (x + .014, lo(zb) + .035, s * zb), (x - .014, lo(zb) + .035, s * zb)], .04 * s) for za, zb in (((0, WZ[0] - .076), (WZ[1] + .076, zc)) if any(abs(x - c) < WHALF + .09 for c in WINDOWS) else ((0, zc),))]
            slab("frame", [(xr - .03, lo(0) + .02, 0), (xr - .03, lo(zc) + .02, s * zc), (xr - .03, tE(zc) - .04, s * zc), (xr - .03, tE(0) - .04, 0)], .05); box("frame", (X0, lo(zc) - .16, s * (zc - .02)), (xr, lo(zc) + .0, s * (zc + .09)))
            box("frame", (X1 - .22, 0, s * (D + .01)), (X1 - .14, lo(zc) - .1, s * (D + .09)))
        box("roofing", (X0, lo(0) - .02, -.12), (xr, lo(0) + .05, .12))
        y, i = -.2, 0                                     # the end of the arched front wall, closed with dressed stone
        box("ashlar", (X1 - .25, -.2, D - .262), (X1 + .012, E + .07, D - .02))
        while y < E + .06: y1 = min(y + .33, E + .07); box("ashlar", (X1 - (.42 if i % 2 else .28), y + .004, D - .268), (X1 + .03, y1 - .004, D + .03)); y = y1; i += 1
        for x0 in ():
            for s in (-1, 1):
                for za, zb, y, m, g in ((1.0, 2.1, lo, "iron", .06), (1.07, 2.03, lo, "rooflight", .075), (1.0, 2.1, lambda z: tE(z), "rooflight", .035)): e_ = .07 if m == "rooflight" else 0; M[m].poly([(x0 + e_, y(za) + g, s * za), (x0 + .9 - e_, y(za) + g, s * za), (x0 + .9 - e_, y(zb) + g, s * zb), (x0 + e_, y(zb) + g, s * zb)])
outer_, quoins_ = outer, quoins
def quoins(): pass
def moved(k, dx):
    for n, q in M.items():
        for i in range(k[n], len(q.v)): x, y, z = q.v[i]; q.v[i] = (x + dx, y, z)
count = lambda: {n: len(q.v) for n, q in M.items()}
def arcade():
    """The front of the extension: smooth cut stone with a row of glazed arches in slim dark frames."""
    global L, W, EAVES, OUTSIDE
    k = count(); keep = L, OUTSIDE, M["sand"], M["ashlar"], M["beam"]; cx = (EXT["x0"] + EXT["x1"]) / 2; L = (EXT["x1"] - EXT["x0"]) / 2; OUTSIDE = {"front": [(c - AH - cx, c + AH - cx, .12, 2.50, "arch") for c in ARCHES]}
    M["sand"], M["beam"] = M["smooth"], M["frame"]; outer_("front"); L, OUTSIDE, M["sand"], M["ashlar"], M["beam"] = keep; moved(k, cx)
def outer(side):
    """The farmhouse first, built around its own middle and moved into place; then everything after it uses the extension's sizes."""
    global L, W, EAVES, RIDGE, OUTSIDE, UPS, PASS, top, ZI, XI
    if side != "front": return
    k = count(); full = OUTSIDE; L, W, EAVES = OL, HW, HEAVES; RIDGE = EAVES + W * TAN; top = lambda z: HEAVES + (HW - abs(z)) * TAN
    UPS = shift(UPPER, OX); OUTSIDE = shift(full, OX)
    for d in ("front", "back", "left", "right"): outer_(d)
    if CUT > 3.1:
        PASS = 2; OUTSIDE = {a: [(*u, "small") for u in v] for a, v in UPS.items()}
        for d in ("front", "back", "left"): outer_(d)
        PASS = 1
    UPS = {}; quoins_(); roof_old() if ROOF else None; moved(k, OX); OUTSIDE = full
    if ROOF: chimneys(); canopy()
    F = Wall("x", W - TH / 2, 1)
    if CUT > 9: [Wall("x", s * (HW - TH / 2), s).box("plaster", a, b, 4.36, 4.62, -.12, -.10) for s, q in ((1, UPPER["front"]), (-1, UPPER["back"])) for a, b, *_ in q]
    a, b = DOOR; plankdoor(F, a, b, 2.13, "green"); F.box("white", DX - .19, DX + .19, 1.42, 1.86, .02, .05); [F.box("frame", DX + x, DX + x + .155, y, y + .185, .045, .056) for x in (-.165, .01) for y in (1.445, 1.65)]
    plankdoor(Wall("x", -W + TH / 2, -1), -5.0, -3.94, 2.13, "green"); leaf(Wall("z", OLD[1] - TH / 2, 1), 1.42, 2.44, 2.13, "timber", 86 if OPEN else 0)
    W, EAVES, L = EXT["W"], EXT["eaves"], EXT["x1"]; ZI = W - TH; XI = L - TH; RIDGE = EAVES + W * TAN; top = lambda z: EAVES + (W - abs(z)) * TAN
    arcade(); ext()
def openings(): MATS["oakb"] = MATS["beam"]
def roof(): beams()
if CUT > 3.1: FURN = FURN + [(*f, 2.99) for f in UPFURN]
