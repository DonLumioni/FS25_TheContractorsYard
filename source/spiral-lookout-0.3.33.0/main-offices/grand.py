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
    lim = lambda z, d=.05: max(3.0, min(e, GH - (top(z) + d - GE) / GT))      # where the main roof is higher, the tall one stops at it: nothing hangs into the rooms beside it
    zg = W - (GE - GO * GT - .04 - .16 - EAVES) / TAN + .06      # from here its eaves are clear of the main roof
    r = lambda z: (lambda u: 0 if u <= .19 else D * min(1, (u - .19) / .025) if u < .305 else D * max(0, 1 - (u - .305) / .028))(z - math.floor(z / P + 1e-6) * P)
    bz = sorted({ZB - .35, zf, *[round(i * P + o, 4) for i in range(-2, 30) for o in (0, .19, .215, .305) if ZB - .35 < i * P + o < zf]}); Y = lambda u: GE + (GH - u) * GT + .20
    for s in (-1, 1):
        X = lambda u: CX + s * u
        for a, b in zip(bz, bz[1:]): M["roofing"].poly([(X(0), Y(0) + r(a), a), (X(0), Y(0) + r(b), b), (X(lim(b)), Y(lim(b)) + r(b), b), (X(lim(a)), Y(lim(a)) + r(a), a)])
        sl = lambda z: lim(z, .25); zs = sorted({ZB, 0, zf, zg, *[W - (GE - q * GT - .25 - EAVES) / TAN for q in (-.3, 0, .2, .4, GO)]}); zs = [z for z in zs if ZB <= z <= zf]
        for a, b in zip(zs, zs[1:]): M["timber"].poly([(X(0), Y(0) - .2, a), (X(sl(a)), Y(sl(a)) - .2, a), (X(sl(b)), Y(sl(b)) - .2, b), (X(0), Y(0) - .2, b)], [(a, 0), (a, sl(a)), (b, sl(b)), (b, 0)])
        for z0, z1, d, v in ((zf - .02, zf + .03, .36, e + .03), (ZB - .38, ZB - .33, .28, 2.85)): prismz("frame", [(X(0), Y(0) + .07), (X(v), Y(v) + .07), (X(v), Y(v) - d), (X(0), Y(0) - d)], z0, z1)
        box("frame", (X(e) - .02, Y(e) - .24, zg), (X(e) + .02, Y(e) + .02, zf)); n = 8; c = X(e) + s * .08
        for i in range(n): a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; q = [(c - .07 * math.cos(a), Y(e) - .05 - .07 * math.sin(a)) for a in (a0, a1)]; M["galv"].poly([(*q[0], zg), (*q[0], zf), (*q[1], zf), (*q[1], zg)])
        box("plaster", (CX + s * 3.0, LEDGE0 + .05, W - .30), (CX + s * (GH + .004), EAVES, W - .27))      # the front wall beside the gable, as seen from the rooms there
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
        box("timber", (CX - 1.6, 5.94, z - .05), (CX + 1.6, 6.12, z + .05)); box("timber", (CX - .06, 6.12, z - .05), (CX + .06, gy(CX) - .2, z + .05))
def grandbase():
    # posts, the beam with the name, the ledge behind it
    for s in (-1, 1):
        x0, x1 = CX + s * GH, CX + s * (GH - .55); box("post", (x0, .87, ZF - .55), (x1, GE + .16, ZF)); box("base", (x0 + s * .05, 0, ZF - .6), (x1 - s * .05, .85, ZF + .05)); box("concrete", (x0 + s * .07, .85, ZF - .62), (x1 - s * .07, .92, ZF + .07))
    box("frame", (GX0 - .06, LEDGE0 - .006, ZF - .12), (GX1 + .06, LEDGE1, ZF + .08)); box("timber", (GX0 + .02, LEDGE0, W - .02), (GX1 - .02, LEDGE0 + .04, ZF - .1)); box("plaster", (GX0 + .29, LEDGE0 + .04, W - .29), (GX1 - .3, LEDGE0 + .2, W)); box("floor", (GX0 + .29, LEDGE0 + .2, W - .32), (GX1 - .29, LEDGE0 + .24, ZF - .12))
    if not STAIR: box("frame", (GX0 + .3, LEDGE0 - .02, W - .33), (GX1 - .3, LEDGE0 + .26, W - .30))
    if not STAIR: box("glass", (GX0 + .33, LEDGE0 + .26, W - .28), (GX1 - .33, LEDGE0 + 1.25, W - .268)); box("galv", (GX0 + .3, LEDGE0 + 1.25, W - .30), (GX1 - .3, LEDGE0 + 1.29, W - .25))      # inside: a glass rail along the ledge
    for q in (-1.9, 0, 1.9): box("lamp", (CX + q - .09, LEDGE0 - .012, W + 1.1), (CX + q + .09, LEDGE0 + .002, W + 1.28))
    pic("name", CX + .1, (LEDGE0 + LEDGE1) / 2, ZF + .083, 4.7, .52); pic("badge", CX - 2.72, (LEDGE0 + LEDGE1) / 2, ZF + .086, .5, .5, True)
    # the glass: a band over the beam, then the gable
    a, b, z0, z1 = GX0 + .55, GX1 - .55, ZF - .24, ZF - .12; TR = GE + .0; n = [a, CX - 1.38, CX, CX + 1.38, b]
    M["glass"].poly([(a, LEDGE1 - .02, ZF - .18), (b, LEDGE1 - .02, ZF - .18), (b, gy(b), ZF - .18), (CX, gy(CX), ZF - .18), (a, gy(a), ZF - .18)])
    for i, x in enumerate(n): t = .075 if x == CX else .05; x = min(max(x, a + .04), b - .04); prismz("frame", [(x - t, LEDGE1 - .02), (x + t, LEDGE1 - .02), (x + t, gy(x + t) - .02), *([(x, gy(x) - .02)] if t > .06 else []), (x - t, gy(x - t) - .02)], z0, z1)
    box("frame", (a, TR, z0 - .01), (b, TR + .12, z1 + .01)); box("frame", (a, LEDGE1 - .02, z0), (b, LEDGE1 + .07, z1))
    for s in (-1, 1): prismz("frame", [(CX, gy(CX) + .015), (CX + s * (GH - .02), gy(GX1) + .03), (CX + s * (GH - .02), gy(GX1) - .22), (CX, gy(CX) - .17)], z0 - .02, z1 + .05)
    if STAIR: lookout()
    F = Wall("x", W - TH / 2, 1); F.box("frame", -4.04, -1.96, 2.335, 2.42, -.04, .07); F.box("glass", -4.04, -1.96, 2.41, 2.79, .02, .032); F.box("frame", -3.035, -2.965, 2.42, 2.79, -.01, .07)
    for p, q in ((-4.77, -4.19), (-1.81, -1.23)): F.box("frame", p, q, 2.335, 2.42, -.008, .068)
STAIR = A.get("stair", "spiral"); FL = LEDGE0 + .24; ZP = 4.70; XS = -4.93; SX, SR, SN = -4.74, 1.15, 15; SZ = ZP - SR; SRISE = (FL - .01) / SN; SSTEP = 30.0; SA = 135.0; SB = SR / math.sin(math.radians(SA))      # the lookout: its floor, its edge over the reception, and the side of the stairwell
def prismx(m, pts, x0, x1):
    "A flat outline in z and y, given thickness along x."
    pts = pts if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) < 0 else pts[::-1]
    a = [(x1, y, z) for z, y in pts]; b = [(x0, y, z) for z, y in pts]; BOXED[0] = 1; M[m].poly(a); M[m].poly(b[::-1])
    for i in range(len(pts)): k = (i + 1) % len(pts); M[m].poly([b[i], b[k], a[k], a[i]])
    BOXED[0] = 0
def prismy(m, pts, y0, y1):
    "A flat outline in x and z, given thickness upwards."
    pts = pts if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) < 0 else pts[::-1]
    a = [(x, y1, z) for x, z in pts]; b = [(x, y0, z) for x, z in pts]; BOXED[0] = 1; M[m].poly(a); M[m].poly(b[::-1])
    for i in range(len(pts)): k = (i + 1) % len(pts); M[m].poly([b[i], b[k], a[k], a[i]])
    BOXED[0] = 0
def newel(x, z, y0, y1, m="oak"): box(m, (x - .05, y0, z - .05), (x + .05, y1, z + .05)); box(m, (x - .065, y1, z - .065), (x + .065, y1 + .03, z + .065))
def rail(p, q, kind):
    "A level rail between two points of the plan."
    al = 0 if abs(p[0] - q[0]) > abs(p[1] - q[1]) else 1; a, b = sorted((p[al], q[al])); c = p[1 - al]; B = lambda m, u0, u1, y0, y1, d: box(m, *(((u0, y0, c - d), (u1, y1, c + d)) if al == 0 else ((c - d, y0, u0), (c + d, y1, u1))))
    if kind == "oak":
        B("oak", a, b, FL + .95, FL + 1.0, .032); B("oak", a, b, FL + .06, FL + .10, .022); n = max(1, round((b - a) / .115))
        for i in range(1, n): u = a + (b - a) * i / n; B("oak", u - .014, u + .014, FL + .1, FL + .95, .014)
    else:
        B("frame", a, b, FL + .97, FL + 1.0, .022); n = max(1, math.ceil((b - a) / 1.3))
        for i in range(n + 1): u = min(max(a + (b - a) * i / n, a + .02), b - .02); B("frame", u - .02, u + .02, FL, FL + .97, .018)
        for i in range(n): B("glass", a + (b - a) * i / n + .03, a + (b - a) * (i + 1) / n - .03, FL + .07, FL + .94, .005)
def lookout():
    for a, b in ((-5.99, -5.938), (-.062, -.01)): box("plaster", (a, LEDGE0 + .07, .06), (b, 4.96, ZF - .56))      # one flat wall up to the timber roof on both sides, now that people see it from close by
    trad = STAIR == "trad"; x0, x1 = GX0 + .30, GX1 - .30; m = "oak" if trad else "frame"; xl = XS if trad else x0; zw = W - .32
    light(CX, 2.8, 5.3, 20)
    for a, b in ((xl, x1),): box("timber", (a, LEDGE0, ZP + .02), (b, LEDGE0 + .04, zw)); box("floor", (a, FL - .04, ZP), (b, FL, zw)); box(m, (a, LEDGE0 - .05, ZP - .04), (b, FL + .004, ZP + .03))
    for q in (-3.9, -2.4, -.9): box("lamp", (q - .09, LEDGE0 - .012, ZP + .45), (q + .09, LEDGE0 + .002, ZP + .63)); light(q, LEDGE0 - .12, ZP + .54, 10)
    light(CX, 5.0, 6.6, 16)
    if trad:
        n = 17; r = (FL - .01) / n; z0 = 1.75; g = (W - .30 - z0) / (n - 1); xa, xb = -5.94, -5.0; Y = lambda z: .01 + r * ((z - z0) / g + 1)      # the line over the noses
        for i in range(1, n): z = z0 + (i - 1) * g; y = .01 + i * r; box("oak", (xa, y - .035, z - .03), (xb - .03, y, z + g)); box("white", (xa, y - r, z - .004), (xb - .03, y - .035, z + .012))
        prismx("oak", [(z0 - .03, .01), (z0 - .03, Y(z0) + .03), (W - .30, Y(W - .30) + .03), (W - .30, Y(W - .30) - .30), (z0 + .36, .01)], xb - .03, xb + .012)      # the string
        prismx("white", [(z0 + .36, .01), (W - .30, Y(W - .30) - .30), (W - .30, .01)], xb - .022, xb); prismx("white", [(z0, Y(z0) + .02), (W - .30, Y(W - .30) + .02), (W - .30, Y(W - .30) + .14), (z0, Y(z0) + .14)], xa, xa + .015)
        for a in (2.7, 3.55, 4.4): box("oak", (xb, .01, a - .02), (xb + .006, max(.05, Y(a) - .30), a + .02))      # battens on the panel under the stairs
        zt = W - .30; xr = xb - .01; prismx("oak", [(z0 - .0, Y(z0) + .86), (zt, Y(zt) + .86), (zt, Y(zt) + .92), (z0 - .0, Y(z0) + .92)], xr - .032, xr + .032)
        k = round((zt - z0) / .115)
        for i in range(1, k): z = z0 + (zt - z0) * i / k; box("oak", (xr - .014, Y(z) + .02, z - .014), (xr + .014, Y(z) + .87, z + .014))
        newel(xr, z0 - .02, .01, 1.22); newel(XS, zt, FL - .2, FL + 1.06); newel(XS, ZP + .01, .01, FL + 1.06); newel(x1 - .06, ZP + .01, FL, FL + 1.06)
        rail((XS, ZP + .06), (XS, zt - .05), "oak"); rail((XS + .05, ZP + .01), (x1 - .11, ZP + .01), "oak")
        box("frame", (x0, LEDGE0 - .02, W - .33), (XS, FL + .004, W - .30))
    else:
        cx, cz, R, n, r, st = SX, SZ, SR, SN, SRISE, SSTEP; P_ = lambda a, q: (cx + q * math.cos(math.radians(a)), cz + q * math.sin(math.radians(a))); ang = lambda i: 90 - (n - i) * st
        prismy("frame", [P_(a, .055) for a in range(0, 360, 24)], .01, FL + 1.0); prismy("frame", [P_(a, .16) for a in range(0, 360, 24)], .01, .03)
        for i in range(1, n):
            a0, a1 = ang(i) - st / 2 - 2, ang(i) + st / 2 + 2; y = .01 + i * r; arc = [P_(a0 + (a1 - a0) * k / 4, R) for k in range(5)]; prismy("oak", [P_(a0, .05), *arc, P_(a1, .05)], y - .045, y); prismy("frame", [P_(a0 + 2, .05), P_(a0 + 2, R - .03), P_(a0 + 5, R - .03), P_(a0 + 12, .05)], y - .085, y - .045)
            for d in (-st / 3, 0, st / 3): p = P_(ang(i) + d, R - .03); box("frame", (p[0] - .010, y, p[1] - .010), (p[0] + .010, y + .90 + r * (d / st + .5), p[1] + .010))
        def railing(y0, y1, q0, q1, u0, u1, seg):
            for i in range(seg):
                c = []
                for u in (u0 + (u1 - u0) * i / seg, u0 + (u1 - u0) * (i + 1) / seg): a = 90 - (n - u) * st; y = .01 + (u + .5) * r; c.append([(*P_(a, q), y + h) for q, h in ((q0, y0), (q1, y0), (q1, y1), (q0, y1))])
                for k in range(4):
                    l = (k + 1) % 4; A_, B_, C_, D_ = (tuple(v[t] for t in (0, 2, 1)) for v in (c[0][k], c[0][l], c[1][l], c[1][k])); BOXED[0] = 1; M["frame"].poly([D_, C_, B_]); M["frame"].poly([D_, B_, A_]); BOXED[0] = 0
                if i in (0, seg - 1): k = 0 if i == 0 else 1; e = [(v[0], v[2], v[1]) for v in c[k]]; BOXED[0] = 1; M["frame"].poly(e if k else e[::-1]); BOXED[0] = 0
        railing(.90, .94, R - .055, R - .005, .5, n - .5, 4 * (n - 1))      # the hand rail winds up with the steps
        L_ = landing(); prismy("oak", L_, FL - .045, FL); prismy("frame", [P_(SA, .05), P_(SA, SB - .06), P_(SA - 3, SB - .06), P_(SA - 30, .06)], FL - .10, FL - .046)
        for q in (.10, SB / 2, SB - .07): p = P_(SA, q); box("frame", (p[0] - .015, FL - .1, p[1] - .015), (p[0] + .015, FL + .97, p[1] + .015))
        for m_, h0, h1, t in (("frame", .97, 1.0, .02), ("glass", .07, .94, .004)):
            u, v = P_(SA, .06), P_(SA, SB - .04); nx, nz = math.sin(math.radians(SA)) * t, -math.cos(math.radians(SA)) * t; prismy(m_, [(u[0] + nx, u[1] + nz), (v[0] + nx, v[1] + nz), (v[0] - nx, v[1] - nz), (u[0] - nx, u[1] - nz)], FL + h0, FL + h1)
        rail((L_[1][0] + .02, ZP), (x1, ZP), "steel")
def landing():
    "The flat piece between the top step and the floor upstairs, seen from above."
    c = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a))); q = SR / c(75)[1]; return [(SX, SZ), (SX + q * c(75)[0], ZP), (SX + SB * c(SA)[0], ZP)]
def spiralsolid():
    "What the player walks on and into: a slope over the noses of the steps, in short pieces, a thin wall at the hand rail, the landing and the pole. Each is (outline seen from above, lower heights, upper heights)."
    P_ = lambda a, q: (SX + q * math.cos(math.radians(a)), SZ + q * math.sin(math.radians(a))); out = []; d = SSTEP / 3; a0 = 75 - SN * SSTEP; top_ = lambda a: .01 + (a - a0) / SSTEP * SRISE
    for k in range(3 * SN):
        a, b = a0 + k * d, a0 + (k + 1) * d; y, z = top_(a), top_(b); out.append(([P_(a, .04), P_(a, SR - .02), P_(b, SR - .02), P_(b, .04)], [max(-.1, y - .16)] * 2 + [max(-.1, z - .16)] * 2, [y, y, z, z]))
        if k >= 3: out.append(([P_(a, SR - .05), P_(a, SR - .01), P_(b, SR - .01), P_(b, SR - .05)], [y - .16] * 2 + [z - .16] * 2, [y + .94] * 2 + [z + .94] * 2))
    L_ = landing(); out.append((L_, [FL - .1] * 3, [FL] * 3)); out.append(([P_(a, .06) for a in range(0, 360, 45)], [0] * 8, [FL + 1.0] * 8))
    u, v = P_(SA, .05), P_(SA, SB); out.append(([(u[0] + .014, u[1] + .014), (v[0] + .014, v[1] + .014), (v[0] - .014, v[1] - .014), (u[0] - .014, u[1] - .014)], [FL - .1] * 4, [FL + 1.0] * 4))
    return out
if STAIR:
    FURN[:] = [q for q in FURN if q not in (("sofaThree", -5.42, 3.55, 90), ("coffeeTable", -4.10, 3.55, 90), ("plant", -5.5, 5.3, 0))]
    FURN += [("sofaThree", -2.5, 6.25, 0, FL - .01), ("coffeeTable", -2.5, 7.58, 0, FL - .01), ("plant", -.62, 7.5, 0, FL - .01), ("plant", -.45, 5.15, 0, FL - .01)] + ([("sofaTwo", -4.42, 3.3, 90)] if STAIR == "trad" else [("plant", -5.55, 5.3, 0)])
'''
def patch(s):
    def one(a, b, n=1):
        nonlocal s; assert s.count(a) == n, (a[:80], s.count(a)); s = s.replace(a, b)
    # the front slope of the main roof stops where the tall gable stands
    one("for v in q]})\n    def rib", "for v in q], CX - 3.0, CX + 3.0})\n    def rib")
    one("            c = (a + b) / 2; stops = [(0, zc)]\n", "            c = (a + b) / 2; stops = [(0, zc)]\n            if s > 0 and CX - 3.0 < c < CX + 3.0: continue\n")
    one("xs = [-L - EO + .02, RL[0][0]", "xs = [-L - EO + .02, CX - 3.0, CX + 3.0, RL[0][0]"); one("for i in range(5):\n", "for i in range(7):\n            if s > 0 and i == 1: continue\n")
    one("if i in (1, 3) else", "if i in (3, 5) else")
    one('box("roofing", (-L - EO - .02, lo(0) - .02, -.16), (L + EO + .02, lo(0) + .06, .16))', '[box("roofing", (a, lo(0) - .02, -.16), (b, lo(0) + .06, .16)) for a, b in ((-L - EO - .02, CX - 2.9), (CX + 2.9, L + EO + .02))]')
    one(", (-5.94, -.06, (1.5, 3, 4.5))):", ",):")
    i, k = s.index("    # the porch: a gable on two pairs"), s.index("PICS = []\ndef pic"); s = s[:i] + "    grandroof()\n" + s[k:]
    one("for x in (0, 6.0):                                        # the frames that show in the open rooms\n        for s in (-1, 1): slab(\"galv\", [(x - .1, top(0), 0), (x + .1, top(0), 0), (x + .1, top(ZI), s * ZI), (x - .1, top(ZI), s * ZI)] if s > 0 else [(x + .1, top(0), 0), (x - .1, top(0), 0), (x - .1, top(ZI), -ZI), (x + .1, top(ZI), -ZI)], .22)",
        "for x in (0, 6.0):                                        # the frames that show in the open rooms; not on the reception's side, whose roof is the tall one\n        for s in (-1, 1): h = x - .1 if x else .03; slab(\"galv\", [(h, top(0), 0), (x + .1, top(0), 0), (x + .1, top(ZI), s * ZI), (h, top(ZI), s * ZI)] if s > 0 else [(x + .1, top(0), 0), (h, top(0), 0), (h, top(ZI), -ZI), (x + .1, top(ZI), -ZI)], .22)")
    one("(-4.4, 3), (-1.6, 3)]", "(-3.0, 1.9), (-1.3, 1.9)]")      # the hanging lamps clear of the stairs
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
