"""The tall glazed gable over the entrance of the modern head office (Stampy, 2 January 2027): changes scene.py when the modern office is drawn."""
PARTS = r'''
CX, GH = -3.0, 3.3; GX0, GX1 = CX - GH, CX + GH; GE, GP, GO = 4.62, 38, .55      # middle, half width, height of its eaves, pitch, overhang
GT = math.tan(math.radians(GP)); ZF = W + 2.4; ZB = -.12; LEDGE0, LEDGE1 = 2.98, 3.62
gy = lambda x: GE + (GH - abs(x - CX)) * GT                    # underside of the tall roof
def prismz(m, pts, z0, z1):
    "A flat outline in x and y, given thickness along z."
    pts = pts if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1]
    a = [(x, y, z1) for x, y in pts]; b = [(x, y, z0) for x, y in pts]; BOXED[0] = 1; M[m].poly(a); M[m].poly(b[::-1])
    for i in range(len(pts)): k = (i + 1) % len(pts); M[m].poly([b[i], b[k], a[k], a[i]])
    BOXED[0] = 0
def grandroof():
    zf = ZF + .62; D = .035; P = .333; e = GH + GO
    r = lambda z: (lambda u: 0 if u <= .19 else D * min(1, (u - .19) / .025) if u < .305 else D * max(0, 1 - (u - .305) / .028))(z - math.floor(z / P + 1e-6) * P)
    bz = sorted({ZB - .35, zf, *[round(i * P + o, 4) for i in range(-2, 30) for o in (0, .19, .215, .305) if ZB - .35 < i * P + o < zf]}); Y = lambda u: GE + (GH - u) * GT + .20
    for s in (-1, 1):
        X = lambda u: CX + s * u
        for a, b in zip(bz, bz[1:]): M["roofing"].poly([(X(0), Y(0) + r(a), a), (X(0), Y(0) + r(b), b), (X(e), Y(e) + r(b), b), (X(e), Y(e) + r(a), a)])
        M["timber"].poly([(X(0), Y(0) - .2, ZB), (X(e), Y(e) - .2, ZB), (X(e), Y(e) - .2, zf), (X(0), Y(0) - .2, zf)], [(ZB, 0), (ZB, e), (zf, e), (zf, 0)])
        for z0, z1, d in ((zf - .02, zf + .03, .36), (ZB - .38, ZB - .33, .28)): prismz("frame", [(X(0), Y(0) + .07), (X(e + .03), Y(e + .03) + .07), (X(e + .03), Y(e + .03) - d), (X(0), Y(0) - d)], z0, z1)
        box("frame", (X(e) - .02, Y(e) - .24, ZB - .35), (X(e) + .02, Y(e) + .02, zf)); n = 8; c = X(e) + s * .08
        for i in range(n): a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; q = [(c - .07 * math.cos(a), Y(e) - .05 - .07 * math.sin(a)) for a in (a0, a1)]; M["galv"].poly([(*q[0], ZB - .3), (*q[0], zf), (*q[1], zf), (*q[1], ZB - .3)])
        # cheeks: from the main roof up to the tall one, and beside the ledge in front; the lining inside
        x = CX + s * GH; x_ = x - s * .30
        for q, m, k in ((x, "clad", 1), (x_, "plaster", 0)):
            yt = gy(q) + .02; d = .14 if k else -.06; zt = W - (yt - d - EAVES) / TAN
            if zt > 0: M[m].poly([(q, yt, zt), (q, top(W) + d, W), (q, yt, W)])
            else: M[m].poly([(q, top(0) + d, 0), (q, top(W) + d, W), (q, yt, W), (q, yt, 0)])
            ze = ZF - (.54 if k else .05); M[m].poly([(q, LEDGE0, W), (q, LEDGE0, ze), (q, yt, ze), (q, yt, W)])
            if not k: M[m].poly([(q, LEDGE0, W - .32), (q, LEDGE0, W), (q, top(W) + d, W), (q, top(W - .32) + d, W - .32)])
        if 1:
            for i in range(12): z = .1 + i * .2 + W; box("clad", (x - s * .004, LEDGE0 + .003, z), (x + s * .025, GE + .1, z + .06)) if z < ZF - .62 else None
            for i in range(17): z = W - .1 - i * .2; box("clad", (x - s * .004, top(z) + .16, z), (x + s * .025, GE + .1, z + .06)) if z > ZB and top(z) + .2 < GE else None
        box("galv", (x + s * .05, 0, W + .05), (x + s * .13, GE - .2, W + .13)); 
    box("roofing", (CX - .17, Y(0) - .03, ZB - .36), (CX + .17, Y(0) + .09, zf + .02))
    # the end behind the ridge, and the same wall seen from the reception
    u_ = GH - (top(0) - .25 - GE) / GT; prismz("clad", [(CX - u_, top(0) - .2), (CX + u_, top(0) - .2), (CX, gy(CX) + .05)], ZB - .03, ZB); y_ = top(0) + .05; w_ = GH - (y_ - .03 - GE) / GT; M["plaster"].poly([(CX - w_, y_, PT / 2 - .001), (CX + w_, y_, PT / 2 - .001), (CX, gy(CX) + .03, PT / 2 - .001)])
    # timber frames
    for z in (1.5, 3.55, 5.6):
        for s in (-1, 1): prismz("timber", [(CX, gy(CX) - .02), (CX + s * 3.03, gy(CX + 3.03) - .02), (CX + s * 3.03, gy(CX + 3.03) - .25), (CX, gy(CX) - .25)], z - .06, z + .06)
        box("timber", (CX - 2.7, GE + .22, z - .05), (CX + 2.7, GE + .42, z + .05)); box("timber", (CX - .06, GE + .42, z - .05), (CX + .06, gy(CX) - .2, z + .05))
def grandbase():
    # posts, the beam with the name, the ledge behind it
    for s in (-1, 1):
        x0, x1 = CX + s * GH, CX + s * (GH - .55); box("post", (x0, .87, ZF - .55), (x1, GE + .16, ZF)); box("base", (x0 + s * .05, 0, ZF - .6), (x1 - s * .05, .85, ZF + .05)); box("concrete", (x0 + s * .07, .85, ZF - .62), (x1 - s * .07, .92, ZF + .07))
    box("frame", (GX0 - .06, LEDGE0 - .006, ZF - .12), (GX1 + .06, LEDGE1, ZF + .08)); box("timber", (GX0 + .02, LEDGE0, W - .02), (GX1 - .02, LEDGE0 + .04, ZF - .1)); box("plaster", (GX0 + .29, LEDGE0 + .04, W - .29), (GX1 - .3, LEDGE0 + .2, W)); box("floor", (GX0 + .29, LEDGE0 + .2, W - .32), (GX1 - .29, LEDGE0 + .24, ZF - .12)); box("frame", (GX0 + .3, LEDGE0 - .02, W - .33), (GX1 - .3, LEDGE0 + .26, W - .30))
    box("glass", (GX0 + .33, LEDGE0 + .26, W - .28), (GX1 - .33, LEDGE0 + 1.25, W - .268)); box("galv", (GX0 + .3, LEDGE0 + 1.25, W - .30), (GX1 - .3, LEDGE0 + 1.29, W - .25))      # inside: a glass rail along the ledge
    for q in (-1.9, 0, 1.9): box("lamp", (CX + q - .09, LEDGE0 - .012, W + 1.1), (CX + q + .09, LEDGE0 + .002, W + 1.28))
    pic("name", CX + .1, (LEDGE0 + LEDGE1) / 2, ZF + .083, 4.7, .52); pic("badge", CX - 2.72, (LEDGE0 + LEDGE1) / 2, ZF + .086, .5, .5, True)
    # the glass: a band over the beam, then the gable
    a, b, z0, z1 = GX0 + .55, GX1 - .55, ZF - .24, ZF - .12; TR = GE + .0; n = [a, CX - 1.38, CX, CX + 1.38, b]
    M["glass"].poly([(a, LEDGE1 - .02, ZF - .18), (b, LEDGE1 - .02, ZF - .18), (b, gy(b), ZF - .18), (CX, gy(CX), ZF - .18), (a, gy(a), ZF - .18)])
    for i, x in enumerate(n): t = .075 if x == CX else .05; x = min(max(x, a + .04), b - .04); prismz("frame", [(x - t, LEDGE1 - .02), (x + t, LEDGE1 - .02), (x + t, gy(x + t) - .02), *([(x, gy(x) - .02)] if t > .06 else []), (x - t, gy(x - t) - .02)], z0, z1)
    box("frame", (a, TR, z0 - .01), (b, TR + .12, z1 + .01)); box("frame", (a, LEDGE1 - .02, z0), (b, LEDGE1 + .07, z1))
    for s in (-1, 1): prismz("frame", [(CX, gy(CX) + .015), (CX + s * (GH - .02), gy(GX1) + .03), (CX + s * (GH - .02), gy(GX1) - .22), (CX, gy(CX) - .17)], z0 - .02, z1 + .05)
    F = Wall("x", W - TH / 2, 1); F.box("frame", -4.04, -1.96, 2.335, 2.42, -.04, .07); F.box("glass", -4.04, -1.96, 2.41, 2.79, .02, .032); F.box("frame", -3.035, -2.965, 2.42, 2.79, -.01, .07)
    for p, q in ((-4.77, -4.19), (-1.81, -1.23)): F.box("frame", p, q, 2.335, 2.42, -.008, .068)
'''
def patch(s):
    def one(a, b, n=1):
        nonlocal s; assert s.count(a) == n, (a[:80], s.count(a)); s = s.replace(a, b)
    # the front slope of the main roof stops where the tall gable stands
    one("for v in q]})\n    def rib", "for v in q], GX0, GX1})\n    def rib")
    one("            c = (a + b) / 2; stops = [(0, zc)]\n", "            c = (a + b) / 2; stops = [(0, zc)]\n            if s > 0 and GX0 < c < GX1: continue\n")
    one("xs = [-L - EO + .02, RL[0][0]", "xs = [-L - EO + .02, GX0, GX1, RL[0][0]"); one("for i in range(5):\n", "for i in range(7):\n            if s > 0 and i == 1: continue\n")
    one("if i in (1, 3) else", "if i in (3, 5) else")
    one('box("roofing", (-L - EO - .02, lo(0) - .02, -.16), (L + EO + .02, lo(0) + .06, .16))', '[box("roofing", (a, lo(0) - .02, -.16), (b, lo(0) + .06, .16)) for a, b in ((-L - EO - .02, GX0), (GX1, L + EO + .02))]')
    one(", (-5.94, -.06, (1.5, 3, 4.5))):", ",):")
    i, k = s.index("    # the porch: a gable on two pairs"), s.index("PICS = []\ndef pic"); s = s[:i] + "    grandroof()\n" + s[k:]
    # wall over the doors stops at the ledge, no shutter box, glass over the doors
    one("def outside():", PARTS + "\ndef outside():")
    one('(x + .006, top(z + d) + .05, z + d + .012)) for d in (-.6, .6)]', '(x + .006, (top(z + d) if x > 0 else gy(x)) + .05, z + d + .012)) for d in (-.6, .6)]')
    one("light(-3, 3.0, W + 1.2, 30)", "[light(CX + q, LEDGE0 - .12, W + 1.2, 16) for q in (-1.9, 0, 1.9)]")
    one("    ytop = (lambda a: top(a)) if gable else (lambda a: EAVES)", "    ytop = (lambda a: top(a)) if gable else (lambda a: LEDGE0 + .05 if side == 'front' and GX0 < a < GX1 else EAVES)")
    one('entrance = side == "front" and a >= -6.001 and b <= .001', 'entrance = side == "front" and a >= GX0 - .001 and b <= GX1 + .001')
    one('cuts = [-6.0, 0.0]', 'cuts = [GX0, GX1]')
    one('if entrance: w.box("timber", a, b, max(y0, DRIP), y1, -t2 + .03, t2)', 'if entrance: w.box("timber" if False else "recess", a, b, max(y0, DRIP), min(y1, LEDGE0 + .05), -t2 + .03, t2)')
    one('"base" if not entrance else "timber"', '"base" if not entrance else ("timber" if False else "recess")')
    one('w.box("plaster", lim(a), lim(b), max(y0, 0), min(y1, EAVES), -t2, -t2 + .03)', 'w.box("plaster", lim(a), lim(b), max(y0, 0), min(y1, LEDGE0 + .05 if entrance else EAVES), -t2, -t2 + .03)')
    one("(-7.15, -6), (0, 1.15)", "(-7.15, GX0), (GX1, 1.15)")
    one("M = {k: Mesh() for k in MATS}", 'MATS["recess"] = mat("recess", tuple(int(v * .62) for v in CLADS[CLAD]), .5); MATS["post"] = mat("post", (124, 126, 122), .8, bump=3)\nM = {k: Mesh() for k in MATS}')
    one("    roof()\n" if 0 else "if ROOF: roof()", "if ROOF: roof()\ngrandbase()")
    one('OUTSIDE[side]); lim', 'OUTSIDE[side]); lim')
    OUT_NEW = """OUTSIDE["front"] = [(a, b, c, 2.84 if b < 0 and a > -6 else d, k) for a, b, c, d, k in OUTSIDE["front"]]\n"""
    one("for s in OUTSIDE: outer(s)", OUT_NEW + "for s in OUTSIDE: outer(s)")
    return s
