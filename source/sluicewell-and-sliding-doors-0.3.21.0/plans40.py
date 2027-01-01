"""What stands in each building. A plan is drawn with the kit of the mock-ups; FURN are pieces from the Furniture mod (name, x, z, turn[, height])."""
COMMON = r'''
def terminal(x, y, z, turn=0):
    """A screen on the wall where a prompt is."""
    with b.at(x, y, z, turn): b.box("anth", (-.3, -.2, .0), (.3, .24, .07)); b.box("scr", (-.265, -.165, .07), (.265, .205, .073)); b.box("blk", (-.3, -.33, .02), (.3, -.30, .2)); b.box("steelg", (-.2, -.30, .06), (.2, -.285, .17))
def outlamp(x, z=None):
    GROUP_ = GROUP; group(3); lampw(b, x, HL, F + .03) if MOD else lantern(b, x, HL, F); LIGHTS.append(((x, HL - .1, F + .22), 3)); group(GROUP_)
def forge(x, z):
    """Against the wall on the left."""
    solid(b.box, "sand", (x, .03, z - .9), (x + 1.0, .9, z + .9)); b.box("iron", (x + .1, .9, z - .7), (x + .9, 1.0, z + .7)); b.box("fire", (x + .3, 1.0, z - .3), (x + .7, 1.06, z + .3)); b.cyl("iron", (x + .3, 1.0, z), (x + .3, 8.8 + (0.2 if x > -11 else 0), z), .13); b.prism("iron", [(x, 1.9, z - .8), (x + 1.0, 1.9, z - .8), (x + 1.0, 1.9, z + .8), (x, 1.9, z + .8)], (0, .1, 0)); [b.beam("iron", (x + .02, 1.95, z + g * .75), (x + .02, 2.9, z + g * .2), .04) for g in (-1, 1)]; b.light(x + .8, 1.5, z)
def anvil(x, z):
    solid(b.cyl, "oak", (x, .03, z), (x, .6, z), .26, 14); b.prism("iron", [(x - .15, .6, z - .2), (x + .15, .6, z - .2), (x + .2, .85, z - .35), (x + .2, .92, z - .35), (x - .2, .92, z - .35), (x - .2, .85, z - .35)], (0, 0, .5))
def beamcrane(x0, x1, z, y): crane(x0, x1, z, y); b.box("steelg", (x0 - .02, y + .3, z - .05), (x0 + .1, y + .9, z + .05)); b.box("steelg", (x1 - .1, y + .3, z - .05), (x1 + .02, y + .9, z + .05))
def auger(x, z, turn, reach=4.2, y=4.6, r=1.0):
    """A filling pipe from the foot of a bin, outwards to a spout that a trailer can stand under."""
    with b.at(x, 0, z, turn):
        b.box("steelg", (-.28, .35, -.28), (.28, .85, .45)); b.cyl("galv", (0, .6, .2), (0, y, reach), .11, 14); b.cyl("blk", (0, y - .02, reach), (0, y - .7, reach), .15, 14); b.box("blue", (-.16, .2, -.62), (.16, .5, -.28)); q = reach * .62
        [b.beam("galv", (g * .45, 0, q), (g * .08, .5 + (y - .6) * .62, q), .06) for g in (-1, 1)]; b.box("galv", (-.3, 1.2, q - .03), (.3, 1.26, q + .03))
    s = b.out((x, 0, z)); u = math.radians(turn); px, pz = x + math.sin(u) * reach * .62, z + math.cos(u) * reach * .62; SOLID.append(((px - .5, 0, pz - .5), (px + .5, 2.6, pz + .5)))
def heap(x0, x1, z0, z1, h, m, back=1):
    """Loose product against a back wall: triangles facing up only."""
    n, k = 14, 10; X, Z = np.linspace(x0, x1, n), np.linspace(z0, z1, k); H = lambda i, j: max(0, h * (1 - (1 - j / (k - 1)) ** 1.6) * (1 + .05 * math.sin(i * .8 + j * .5) - .25 * (2 * i / (n - 1) - 1) ** 2)); V = lambda i, j: (X[i], .03 + H(i, j), Z[j]); b.solid = True
    for i in range(n - 1):
        for j in range(k - 1): b.poly(m, [V(i, j), V(i, j + 1), V(i + 1, j + 1)]); b.poly(m, [V(i, j), V(i + 1, j + 1), V(i + 1, j)])
    b.solid = False
def grid(x0, x1, z0, z1):
    """Steel bars over a pit: tip seed, fertiliser and lime here."""
    b.box("dark", (x0 + .1, .0, z0 + .1), (x1 - .1, .02, z1 - .1)); [b.box("steelg", *q) for q in (((x0, 0, z0), (x1, .12, z0 + .12)), ((x0, 0, z1 - .12), (x1, .12, z1)), ((x0, 0, z0), (x0 + .12, .12, z1)), ((x1 - .12, 0, z0), (x1, .12, z1)))]; [b.box("steelg", (x, .05, z0 + .1), (x + .025, .11, z1 - .1)) for x in np.arange(x0 + .2, x1 - .1, .14)]; [b.box("steelg", (x0 + .1, .04, z), (x1 - .1, .09, z + .03)) for z in np.linspace(z0 + .6, z1 - .6, 3)]
    [b.box("yellow", (a - .06, 0, c - .06), (a + .06, .9, c + .06)) for a in (x0 - .1, x1 + .1) for c in (z0 if NEAR else z1,)]
NEAR = False; FILLS = "SEEDS FERTILIZER LIME LIQUIDFERTILIZER HERBICIDE SILAGE_ADDITIVE MINERAL_FEED"
def crate(x, z):
    """What stands there while ADS is installing: a crate on a pallet with cones round it."""
    b.box("wood", (x - .6, .03, z - .5), (x + .6, .16, z + .5)); b.box("card", (x - .52, .16, z - .42), (x + .52, .95, z + .42)); b.box("wood", (x - .54, .5, z - .44), (x + .54, .58, z + .44)); b.box("wood", (x - .3, .16, z - .435), (x - .2, .96, z + .435)); b.box("wood", (x + .2, .16, z - .435), (x + .3, .96, z + .435))
    for u, v in ((-.95, -.4), (.95, -.4), (-.95, .7), (.95, .7)): b.box("red", (x + u - .16, .03, z + v - .16), (x + u + .16, .06, z + v + .16)); b.cyl("red", (x + u, .06, z + v), (x + u, .5, z + v), .12, 12, .03); b.cyl("pale", (x + u, .22, z + v), (x + u, .32, z + v), .094, 12, .073)
def machines(x, z):
    """A lathe, a milling machine and a pillar drill along the back wall, 3.9 m."""
    S = lambda *q: solid(b.box, *q); y = .03
    S("blue", (x, y, z - .35), (x + .55, .78, z + .35)); S("blue", (x + 1.45, y, z - .35), (x + 1.95, .78, z + .35)); b.box("dark", (x + .55, y, z - .3), (x + 1.45, .3, z + .25)); S("steelg", (x, .78, z - .3), (x + 1.95, .95, z + .3)); S("blue", (x, .95, z - .3), (x + .55, 1.35, z + .28)); b.box("dark", (x + .08, 1.05, z + .28), (x + .47, 1.27, z + .29)); b.cyl("chrome", (x + .55, 1.13, z), (x + .68, 1.13, z), .15, 20); b.cyl("steelg", (x + .68, 1.13, z), (x + 1.5, 1.13, z), .035, 12); b.box("blue", (x + 1.5, .95, z - .14), (x + 1.8, 1.25, z + .14)); b.cyl("chrome", (x + 1.8, 1.13, z), (x + 1.86, 1.13, z), .1, 14); b.box("steelg", (x + .95, .95, z - .28), (x + 1.2, 1.06, z + .33)); b.box("iron", (x + 1.02, 1.06, z + .06), (x + 1.13, 1.17, z + .2)); b.box("pale", (x, .95, z - .36), (x + 1.95, 1.65, z - .33))
    q = x + 2.65; S("blue", (q - .3, y, z - .35), (q + .3, 1.0, z + .1)); S("blue", (q - .2, 1.0, z - .35), (q + .2, 1.85, z - .05)); b.box("blue", (q - .17, 1.55, z - .05), (q + .17, 1.9, z + .35)); b.cyl("chrome", (q, 1.2, z + .2), (q, 1.55, z + .2), .05, 14, .09); S("steelg", (q - .5, .95, z - .02), (q + .5, 1.04, z + .38)); b.box("iron", (q - .12, 1.04, z + .08), (q + .12, 1.14, z + .3)); b.box("dark", (q + .22, 1.35, z - .1), (q + .45, 1.75, z + .02))
    q = x + 3.6; b.box("iron", (q - .22, y, z - .25), (q + .22, .1, z + .3)); b.cyl("steelg", (q, .1, z - .1), (q, 1.8, z - .1), .045, 14); b.box("blue", (q - .15, 1.45, z - .3), (q + .15, 1.8, z + .3)); b.cyl("chrome", (q, 1.2, z + .2), (q, 1.45, z + .2), .025, 10); b.cyl("steelg", (q, .92, z + .15), (q, .96, z + .15), .2, 20); b.box("steelg", (q - .04, .88, z - .1), (q + .04, .92, z + .15)); [b.beam("chrome", (q + .15, 1.55, z + .15), (q + .33, 1.55 + u, z + .15 + v), .018) for u, v in ((.12, .05), (-.12, .05), (0, -.12))]; SOLID.append(((q - .22, y, z - .3), (q + .22, 1.8, z + .3)))
def welder(x, z):
    """Welding table, a welding set, gas and an extraction arm, with a red curtain on the right. About 3.3 m wide, back to the wall."""
    S = lambda *q: solid(b.box, *q); S("steelg", (x, .03, z - .3), (x + 1.4, .1, z + .4)) if 0 else None; b.box("iron", (x, .84, z - .4), (x + 1.5, .9, z + .4)); [b.box("iron", (x + u - .04, .03, z + v - .04), (x + u + .04, .84, z + v + .04)) for u in (.08, 1.42) for v in (-.32, .32)]; SOLID.append(((x, .03, z - .4), (x + 1.5, .9, z + .4))); b.box("steelg", (x + .2, .9, z - .1), (x + .8, .98, z - .02)); b.box("steelg", (x + .45, .9, z - .02), (x + .53, 1.2, z + .06)); b.box("blue", (x + 1.1, .9, z + .05), (x + 1.3, 1.02, z + .3))
    b.cyl("pale", (x + .3, 1.5, z - .42), (x + .3, 2.5, z - .42), .08, 14); b.beam("pale", (x + .3, 2.45, z - .4), (x + .6, 1.95, z + .0), .11); b.cyl("dark", (x + .6, 1.95, z), (x + .68, 1.75, z + .05), .07, 16, .2)
    q = x + 2.0; S("red", (q - .24, .2, z - .4), (q + .24, .95, z + .35)); b.box("dark", (q - .2, .7, z + .35), (q + .2, .9, z + .36)); b.box("scr", (q - .14, .76, z + .36), (q + .02, .86, z + .365)); [b.cyl("rubber", (q + u, .12, z + v), (q + u * 1.25, .12, z + v), .11, 14) for u in (-.2, .2) for v in (-.28, .24)]; b.cyl("rubber", (q, .98, z + .02), (q, 1.03, z + .02), .16, 18)
    [b.cyl(m, (q + .5 + i * .27, .03, z - .3), (q + .5 + i * .27, 1.35, z - .3), .11, 16) or b.cyl("steelg", (q + .5 + i * .27, 1.35, z - .3), (q + .5 + i * .27, 1.5, z - .3), .1, 16, .03) for i, m in enumerate(("green", "dark"))]; SOLID.append(((q + .38, .03, z - .42), (q + .9, 1.5, z - .18))); b.beam("steelg", (q + .35, .9, z - .18), (q + .95, .9, z - .18), .025)
    q = x + 3.2; [b.box("steelg", (q - .02, .03, w - .02), (q + .02, 2.0, w + .02)) for w in (z - .4, z + 1.0)]; b.box("steelg", (q - .02, 1.96, z - .4), (q + .02, 2.0, z + 1.0)); [b.box("red", (q - .008, .25, z - .37 + i * .17), (q + .008 + .01 * (i % 2), 1.95, z - .37 + i * .17 + .16)) for i in range(8)]; SOLID.append(((q - .03, .03, z - .4), (q + .03, 2.0, z + 1.0)))
def diagbench(x, z):
    """Test bench with two screens, a rack of instruments and a stand for injectors, 3.8 m."""
    S = lambda *q: solid(b.box, *q); S("anth", (x, .03, z - .38), (x + .5, .84, z + .34)); S("anth", (x + 1.7, .03, z - .38), (x + 2.2, .84, z + .34)); S("steelg", (x, .84, z - .4), (x + 2.2, .9, z + .4)); b.box("anth", (x, .9, z - .4), (x + 2.2, 1.95, z - .36)); [b.box("steelg", (x + .03, .18 + i * .22, z + .34), (x + .47, .36 + i * .22, z + .355)) for i in range(3)]
    for u in (.55, 1.3): b.box("blk", (x + u - .33, 1.22, z - .33), (x + u + .33, 1.62, z - .29)); b.box("scr", (x + u - .3, 1.25, z - .29), (x + u + .3, 1.59, z - .286)); b.box("blk", (x + u - .03, .9, z - .34), (x + u + .03, 1.25, z - .3))
    b.box("blk", (x + .35, .9, z + .05), (x + .8, .925, z + .22)); b.box("yellow", (x + 1.15, .9, z - .05), (x + 1.45, 1.0, z + .2)); b.box("scr", (x + 1.19, 1.0, z), (x + 1.41, 1.004, z + .14)); b.beam("rubber", (x + 1.45, .93, z + .1), (x + 1.95, .92, z + .25), .02); b.box("chrome", (x + 1.75, .9, z - .3), (x + 2.1, 1.15, z + .05)); [b.cyl("pale", (x + 1.84 + i * .16, 1.03, z + .05), (x + 1.84 + i * .16, 1.03, z + .06), .06, 16) for i in range(2)]
    q = x + 2.75; S("anth", (q - .35, .03, z - .38), (q + .35, 1.95, z + .3)); [b.box("dark" if i % 2 else "steelg", (q - .31, .2 + i * .28, z + .3), (q + .31, .44 + i * .28, z + .312)) for i in range(6)]; b.box("scr", (q - .2, 1.36, z + .312), (q + .05, 1.52, z + .315)); [b.cyl("red" if i % 2 else "green", (q - .2 + i * .12, .98, z + .31), (q - .2 + i * .12, .98, z + .335), .025, 10) for i in range(4)]
    q = x + 3.45; S("blue", (q - .3, .03, z - .35), (q + .3, .95, z + .3)); b.box("steelg", (q - .3, .95, z - .35), (q + .3, 1.75, z - .28)); b.box("steelg", (q - .3, 1.55, z - .28), (q + .3, 1.7, z + .02)); [b.cyl("glass", (q - .2 + i * .13, 1.05, z - .1), (q - .2 + i * .13, 1.45, z - .1), .035, 12) for i in range(4)]; [b.cyl("chrome", (q - .2 + i * .13, 1.45, z - .1), (q - .2 + i * .13, 1.55, z - .1), .02, 8) for i in range(4)]
def booth(x0, x1, z0, z1, h, way, side=1, name=True):
    """Spray booth: pale panels, windows, bright light strips, filters at the back, open to the building's own door in front. way: the walk-in gap (from, to) in the wall on this side."""
    t = .1; W = lambda *q: solid(b.box, "pale", *q); wins = [(z0 + (z1 - z0) * u, z0 + (z1 - z0) * u + 1.5) for u in (.14, .4)]
    for x, s in ((x0, -1), (x1 - t, 1)):
        cuts = [(a, c, 1.15, 2.35, 1) for a, c in wins] + ([(*way, 0, 2.15, 0)] if s == side else []); z = z0
        for a, c, y0, y1, w in sorted(cuts):
            W((x, .03, z), (x + t, h, a)); W((x, y1, a), (x + t, h, c)); z = c
            if w: W((x, .03, a), (x + t, y0, c)); b.box("glass", (x + .04, y0, a), (x + .06, y1, c)); SOLID.append(((x, y0, a), (x + t, y1, c))); [b.box("frame", (x - .02, y, a - .05), (x + t + .02, y + .05, c + .05)) for y in (y0 - .03, y1 - .02)]; [b.box("frame", (x - .02, y0, q - .025), (x + t + .02, y1, q + .025)) for q in (a, c)]
            else: b.box("frame", (x - .02, .03, a - .05), (x + t + .02, y1, a)); b.box("frame", (x - .02, .03, c), (x + t + .02, y1, c + .05)); b.box("frame", (x - .02, y1, a - .05), (x + t + .02, y1 + .06, c + .05)); [b.box("glass", (x + .05, .1, a + i * (c - a) / 5 + .01), (x + .056 + .01 * (i % 2), y1, a + (i + 1) * (c - a) / 5 - .01)) for i in range(5)]
        W((x, .03, z), (x + t, h, z1)); [b.box("steelg", (x - .015, .03, q - .03), (x + t + .015, h, q + .03)) for q in (z0 + .03, z1 - .03)]; f = x + t if s < 0 else x; e = .05 if s < 0 else -.05
        [b.box("lamp", (min(f, f + e), 2.75, z0 + .5 + i * 2.4), (max(f, f + e), 2.95, z0 + 2.5 + i * 2.4)) for i in range(int((z1 - z0 - .4) / 2.4))]
    W((x0 + t, .03, z0), (x1 - t, h, z0 + t)); W((x0, h, z0), (x1, h + .15, z1)); b.box("dark", (x0 + .5, .5, z0 + t), (x1 - .5, 3.6, z0 + t + .04)); n = 5; w = (x1 - x0 - 1.1) / n; [b.box("wallw", (x0 + .55 + i * w + .03, .55 + k * 1.0 + .03, z0 + t + .04), (x0 + .55 + (i + 1) * w - .03, 1.5 + k * 1.0, z0 + t + .06)) for i in range(n) for k in range(3)]
    for q in (x0 + 1.1, x1 - 1.45): [b.box("lamp", (q, h - .05, z0 + .6 + i * 2.4), (q + .35, h, z0 + 2.5 + i * 2.4)) for i in range(int((z1 - z0 - .4) / 2.4))]
    m = (x0 + x1) / 2; [b.box("dark", (q, .03, z0 + .6), (q + .5, .034, z1 - .8)) or [b.box("steelg", (q, .034, z), (q + .5, .042, z + .05)) for z in np.arange(z0 + .65, z1 - .85, .2)] for q in (m - 1.6, m + 1.1)]
    b.cyl("galv", (m, h + .15, z0 + .8), (m, h + .55, z0 + .8), .35, 20); b.box("steelg", (m - .7, h + .15, z0 + 1.6), (m + .7, h + .75, z0 + 2.8)); b.cyl("galv", (m, h + .4, z0 + .8), (m, h + .4, z0 + 1.65), .25, 16)
    X = x1 if side > 0 else x0; z = way[0] - .45; b.box("anth", (X - .02, 1.2, z - .2), (X + side * .1, 1.75, z + .2)) if side > 0 else b.box("anth", (X - .1, 1.2, z - .2), (X + .02, 1.75, z + .2)); b.box("scr", (min(X + side * .1, X + side * .104), 1.45, z - .15), (max(X + side * .1, X + side * .104), 1.7, z + .15)); b.box("red", (min(X + side * .1, X + side * .12), 1.28, z - .04), (max(X + side * .1, X + side * .12), 1.36, z + .04))
    signb("booth", X + side * .03, 2.75, (z0 + z1) / 2, 2.4, 90 * side); [b.light(m, h - .25, z0 + (z1 - z0) * u, 200) for u in (.25, .7)]
def runway(x0, x1, z, y, posts):
    """Overhead crane on its own posts."""
    beamcrane(x0, x1, z, y); [solid(b.box, "yellow", (x - .1, .03, z - .1), (x + .1, y, z + .1)) for x in posts]; [b.box("steelg", (x - .22, .03, z - .22), (x + .22, .05, z + .22)) for x in posts]
def barrier(x0, z0, x1, z1):
    """Orange barriers, about 1 m high, from one corner to the other along a wall or across the room."""
    L_ = math.hypot(x1 - x0, z1 - z0); X_ = abs(x1 - x0) > abs(z1 - z0); n = max(1, round(L_ / 1.6)); s = L_ / n; x0, x1 = sorted((x0, x1)); z0, z1 = sorted((z0, z1))
    for i in range(n):
        B_ = lambda m, a, c, y0, y1, t: b.box(m, (x0 + a, y0, z0 - t), (x0 + c, y1, z0 + t)) if X_ else b.box(m, (x0 - t, y0, z0 + a), (x0 + t, y1, z0 + c)); a, c = i * s + .02, (i + 1) * s - .02
        [B_("orange", q, q + .06, .09, 1.02, .025) for q in (a, c - .06)]; B_("orange", a + .06, c - .06, .78, 1.0, .02); B_("orange", a + .06, c - .06, .2, .32, .02); [B_("orange", q - .015, q + .015, .32, .78, .012) for q in np.linspace(a + .06, c - .06, 6)[1:-1]]
        B_("white", a + .1, c - .1, .83, .95, .023); k = max(3, int((c - a - .2) / .16)); w_ = (c - a - .2) / k; [B_("red", a + .1 + q * w_, a + .1 + (q + 1) * w_, .83, .95, .024) for q in range(0, k, 2)]
        [B_("rubber", q - .11, q + .11, .03, .09, .16) for q in (a + .12, c - .12)]
    SOLID.append(((x0, .03, z0 - .04), (x1, 1.02, z0 + .04)) if X_ else ((x0 - .04, .03, z0), (x0 + .04, 1.02, z1)))
def fenced(walls="back", m=.12, dx=(0, 0), front=None):
    """Barriers round a space on every side that has no wall."""
    def f(x0, x1, z0, z1, cx, cz):
        x0, x1, z0, z1 = min(x0 - m, cx - 1.2), max(x1 + m, cx + 1.2), min(z0 - m, cz - 1.0), max(z1 + m, cz + 1.0); x0 += dx[0]; x1 += dx[1]; z1 = front if front is not None else z1; w = walls.split()
        if "back" in w: z0 = -W_ / 2 + .33
        if "front" in w: z1 = W_ / 2 - .33
        if "left" in w: x0 = LEFT
        [barrier(*q) for k, q in dict(back=(x0, z0, x1, z0), front=(x0, z1, x1, z1), left=(x0, z0, x0, z1), right=(x1, z0, x1, z1)).items() if k not in w]
    return f
def painted(x0, x1, z0, z1, *_, grow=(0, 0, 0, 0)):
    """An orange outline on the floor with hatched corners: machines drive over it."""
    x0, x1, z0, z1 = x0 - grow[0], x1 + grow[1], z0 - grow[2], z1 + grow[3]; Y = .0375; [b.box("orange", (a, .03, c), (e, Y, f)) for a, e, c, f in ((x0, x1, z0, z0 + .1), (x0, x1, z1 - .1, z1), (x0, x0 + .1, z0, z1), (x1 - .1, x1, z0, z1))]
    for X, Z, i, k in ((x0, z0, 1, 1), (x1, z0, -1, 1), (x0, z1, 1, -1), (x1, z1, -1, -1)):
        for q in (.35, .65, .95): b.prism("orange", [(X + i * q, .03, Z), (X + i * (q + .1), .03, Z), (X, .03, Z + k * (q + .1)), (X, .03, Z + k * q)], (0, Y - .031, 0))
W_ = 15; LEFT = -12
HARD = ("0x1024", "0xfffffbff"); CARRY = ("0x2", "0x30000")          # everything; machines only
def lift4(x, z0, z1, hw=2.2, h=2.6):
    """Drive-on lift with four posts: the deck goes up, the ramps at its front turn up as wheel stops. The gap between the rails carries small machines, not people."""
    Y, T, IN, OUT_, R = .03, .19, .42, 1.62, 1.15
    for g_ in (-1, 1):
        for z in (z0 + .3, z1 - .3): solid(b.box, "blue", (x + g_ * hw - .1, Y, z - .1), (x + g_ * hw + .1, h, z + .1)); b.box("steelg", (x + g_ * hw - .22, Y, z - .22), (x + g_ * hw + .22, Y + .02, z + .22)); b.box("blk", (x + g_ * hw - .102, .5, z - .03), (x + g_ * hw + .102, h - .2, z + .03))
    X = x + hw; Z = z1 - .3; b.box("frame", (X - .1, 1.05, Z + .1), (X + .1, 1.5, Z + .2)); b.cyl("green", (X, 1.38, Z + .2), (X, 1.38, Z + .215), .03, 12); b.cyl("red", (X, 1.22, Z + .2), (X, 1.22, Z + .22), .04, 12)
    def deck():
        for g_ in (-1, 1):
            a, c = sorted((x + g_ * IN, x + g_ * OUT_)); b.box("steelg", (a, Y + .02, z0), (c, T, z1)); [b.box("yellow", (q, T, z0), (q + .05, T + .006, z1)) for q in (a, c - .05)]; b.box("yellow", (a, T, z0), (c, T + .14, z0 + .1))
            [b.box("blk", (a + .08, T, z - .02), (c - .08, T + .004, z + .02)) for z in np.arange(z0 + .5, z1 - .1, .5)]
            for z in (z0 + .3, z1 - .3): b.box("yellow", (x + g_ * hw - .14, Y + .03, z - .14), (x + g_ * hw + .14, .62, z + .14))
        for z in (z0 + .3, z1 - .3): b.box("blue", (x - hw, Y + .03, z - .09), (x + hw, T - .02, z + .09))
    L4 = [((x + a, Y + .02, z0), (x + c, T, z1), *HARD) for a, c in ((-OUT_, -IN), (IN, OUT_))] + [((x + a, T, z0), (x + c, T + .14, z0 + .1), *HARD) for a, c in ((-OUT_, -IN), (IN, OUT_))] + [((x - IN, Y + .02, z0), (x + IN, T, z1), *CARRY)]
    moving("liftDeck", None, (x, Y, (z0 + z1) / 2), deck, L4); LINE = [(z1, T), (z1, T - .06), (z1 + R, Y + .002), (z1 + R, Y + .012)]
    def ramp():
        for g_ in (-1, 1): a, c = sorted((x + g_ * IN, x + g_ * OUT_)); b.prism("steelg", [(a, y, z) for z, y in LINE], (c - a, 0, 0))
    moving("liftRamp", "liftDeck", (x, T, z1), ramp, [(LINE, (x - OUT_, x - IN), *HARD), (LINE, (x + IN, x + OUT_), *HARD), (LINE, (x - IN, x + IN), *CARRY)])
    ZONES["lift"] = (X, z1 + .15); LIFTDATA.update(size=(2 * OUT_, z1 - z0), maxHeight=1.9)
def crane4(x0, x1, za, zb, Y, deep=.35, posts=(), walls=(), box=None, tons=5):
    """Overhead crane: rails along the building at x0 and x1, a bridge on them, a trolley under the bridge and a hook."""
    for x in (x0, x1): solid(b.box, "yellow", (x - .08, Y - .25, za), (x + .08, Y, zb))
    for x, z in posts: solid(b.box, "yellow", (x - .08, .03, z - .08), (x + .08, Y - .25, z + .08)); b.box("steelg", (x - .2, .03, z - .2), (x + .2, .05, z + .2))
    for x, w, z in walls: b.box("steelg", (min(x, w), Y - .45, z - .06), (max(x, w), Y - .25, z + .06))
    X, Z, s = box; b.box("yellow", (min(X, X + s * .09), 1.15, Z - .09), (max(X, X + s * .09), 1.55, Z + .09)); b.box("blk", (min(X + s * .09, X + s * .1), 1.2, Z - .05), (max(X + s * .09, X + s * .1), 1.5, Z + .05)); b.cyl("red", (X + s * .1, 1.45, Z), (X + s * .125, 1.45, Z), .025, 10)
    zh, xh = za + .7, (x0 + x1) / 2
    def bridge():
        b.box("yellow", (x0 + .1, Y + .04, zh - .11), (x1 - .1, Y + .04 + deep, zh + .11)); [b.box("yellow", (x0 + .1, y, zh - .17), (x1 - .1, y + .02, zh + .17)) for y in (Y + .04, Y + .02 + deep)]
        for x in (x0, x1): b.box("yellow", (x - .11, Y + .05, zh - .6), (x + .11, Y + .27, zh + .6)); [b.cyl("iron", (x - .05, Y + .07, zh + q), (x + .05, Y + .07, zh + q), .07, 12) for q in (-.45, .45)]
    moving("craneBridge", None, (x0, Y, zh), bridge)
    def trolley(): b.box("red", (xh - .32, Y - .2, zh - .2), (xh + .32, Y + .02, zh + .2)); b.cyl("steelg", (xh - .34, Y - .09, zh), (xh + .34, Y - .09, zh), .085, 14); b.box("blk", (xh + .32, Y - .18, zh - .12), (xh + .5, Y - .02, zh + .12))
    moving("craneTrolley", "craneBridge", (xh, Y, zh), trolley); ST = .2; H = .6
    moving("craneRope", "craneTrolley", (xh, Y - ST, zh), lambda: [b.cyl("iron", (xh + q, Y - ST - 1, zh), (xh + q, Y - ST, zh), .012, 6) for q in (-.05, .05)])
    def hook():
        b.box("yellow", (xh - .1, Y - H + .02, zh - .06), (xh + .1, Y - H + .3, zh + .06)); b.cyl("iron", (xh, Y - H - .04, zh), (xh, Y - H + .04, zh), .025, 8)
        P_ = [(xh + .075 * math.sin(t), Y - H - .115 + .075 * math.cos(t), zh) for t in np.linspace(0, 4.4, 9)]; [b.beam("iron", p, q, .032) for p, q in zip(P_, P_[1:])]
    moving("craneHook", "craneTrolley", (xh, Y - H, zh), hook); moving("craneBody", "craneHook", (xh, Y - H, zh), lambda: None, [((xh - .05, Y - H - .05, zh - .05), (xh + .05, Y - H + .05, zh + .05), "0x2", "0x0")])
    moving("craneChains", "craneHook", (xh, Y - H - .18, zh), lambda: None)
    for i in range(1, 5): moving(f"craneChain{i}", "craneChains", (xh, Y - H - .18, zh), lambda: b.beam("iron", (xh, Y - H - .18, zh), (xh, Y - H - .18, zh + 1), .022))
    ZONES["crane"] = (X + s * .5, Z); CRANEDATA.update(rangeX=(x0 + .65, x1 - .65), rangeZ=(za + .7, zb - .7), rangeDrop=(H, Y - .35), limit=tons); LIFTDATA["headroom"] = round(Y - .19 - .05, 2)
ZONES = {}; LIFTDATA = {}; CRANEDATA = {}
def pitwalls(steps=8):
    """The inspection pit under the hole in the floor: steps at the back, lights in the walls, a tool shelf and yellow edges."""
    c, a, e, w = PIT; D = -1.7; run = 2.4; t = .15; BC = lambda p, q: (b.box("concrete", p, q), SOLID.append((p, q)))
    [BC(p, q) for p, q in (((c - w - t, D - t, a - t), (c - w, -.3, e + t)), ((c + w, D - t, a - t), (c + w + t, -.3, e + t)), ((c - w, D - t, e), (c + w, -.3, e + t)), ((c - w, D - t, a - t), (c + w, -.3, a)), ((c - w, D - t, a), (c + w, D, e)))]
    for i in range(steps): y = .03 - (i + 1) * (.03 - D) / (steps + 1); z = a + i * run / steps; b.box("concrete", (c - w, D, z), (c + w, y, z + run / steps)); b.box("yellow", (c - w, y, z + run / steps - .05), (c + w, y + .006, z + run / steps))
    WEDGES.append(([(a, D), (a + run, D), (a, .03 - .1)], "x", c - w, c + w)); [b.box("yellow", *q) for q in (((c - w - .1, .03, a), (c - w, .045, e)), ((c + w, .03, a), (c + w + .1, .045, e)), ((c - w - .1, .03, e), (c + w + .1, .045, e + .1)))]
    for s in (-1, 1): X = c + s * w; [b.box("lamp", (min(X, X - s * .03), -.55, z), (max(X, X - s * .03), -.45, z + 1.2)) for z in np.arange(a + run + .3, e - 1.3, 1.9)]
    b.box("dark", (c - .12, D, a + run + .1), (c + .12, D + .006, e - .1)); b.box("steelg", (c + w - .14, -.95, e - 2.2), (c + w, -.92, e - .4)); [b.box(m, (c + w - .12, -.92, e - 2.0 + i * .4), (c + w - .03, -.75, e - 1.85 + i * .4)) for i, m in enumerate(("red", "blue", "dark", "red"))]; [b.light(c, -.2, z) for z in (a + run + .9, e - 1.0)]
def yardbase(x0, x1, z0, z1): b.box("concrete", (x0, -.3, z0), (x1, .012, z1))
'''
P = {}
P["workshopModern"] = dict(modern=True, name="Modern workshop", price=145000, upkeep=30, size=(24, 15, 7.5), about="A three-bay engineers' workshop, 24 x 15 m, with an office. The workshop area covers all three bays: repair, repaint and customise your own machines there, or sell them. New machines can be delivered to it for 2.5% of their price.", plan=r'''
F, HL = 7.5, 5.4
p = gableprof(15, 5.6, 12.5); shed(b, 24, 15, p, dict(front=[(-11.2, -6.5, 0, 4.8, "shutter", 0), (-5.3, -.6, 0, 4.8, "shutter", 0), (.6, 5.3, 0, 4.8, "shutter", 0), (8.0, 9.0, 0, 2.15, "door"), (9.6, 11.2, 1.2, 2.3, "win", 1)], back=[(-6, -2, 2.6, 3.8, "win", 1), (2, 6, 2.6, 3.8, "win", 1)], left=[(-4, 0, 1.6, 2.8, "win", 1)], right=[(-1, 3, 1.2, 2.3, "win", 1)]), floor="slab", **M_); roof(b, 24, p, lights=((-9.3, -8), (-2.6, -1.3), (4, 5.3))); purlins(24, 15, p)
b.cyl("galv", (9, 5.6, -2), (9, 9.2, -2), .2); b.cyl("galv", (9, 9.2, -2), (9, 9.4, -2), .34, 16, .05); [outlamp(x) for x in (-8.85, -2.95, 2.95)]; HL = 2.6; outlamp(8.5); signb("workshop", 9.4, 4.2, F + .06, 3.9); outsidebits(7.4, 1.2, F + .03)
[linebox(x0, x1, -4.6, 7.2) for x0, x1 in ((-11.2, -6.5), (-5.3, -.6), (.6, 5.3))]; lift(-2.95, .2); beamcrane(-11.7, 6.9, -3.0, 4.9)
bench(-9.0, -6.75, 4.6); toolwall(-9.0, 1.25, -7.14, 4.6); chest(-5.9, -6.8); chest(-5.0, -6.8, 0, "blue"); bench(-1.6, -6.75, 3.4); toolwall(-1.6, 1.25, -7.14, 3.4); compressor(1.4, -6.7)
part(7.5, 7.62, .1, 7.2, 1.0, "brick"); b.box("frame", (7.5, 1.0, .1), (7.62, 1.06, 7.2)); b.box("glass", (7.55, 1.06, .2), (7.57, 2.6, 7.2)); SOLID.append(((7.5, 1, .1), (7.62, 3, 7.2))); [b.box("frame", (7.5, 1.0, z - .04), (7.62, 2.65, z + .04)) for z in (.2, 2.5, 4.9, 7.15)]; b.box("wallw", (7.5, 2.6, .1), (7.62, 3.0, 7.2)); b.box("wallw", (7.5, 2.15, -1.28), (7.62, 3.0, .1)); part(7.5, 11.75, -1.4, -1.28, 3.0); solid(b.box, "liner", (7.5, 3.0, -1.4), (11.75, 3.08, 7.25))
group(2); strip(9.6, 2.95, 3, 1.6, 90, 60); signb("parts", 9.8, 2.5, -7.12, 2.4); group(1); [highbay(x, 5.2, z, 260) for x in (-8.6, -2.2, 4.2) for z in (-3.6, 3.4)]; highbay(9.7, 4.6, -4.4)
terminal(7.49, 1.45, 1.4, -90); terminal(7.49, 1.45, 3.8, -90)
FURN = [("computerDesk", 10.9, 3.6, -90), ("officeChair", 9.9, 3.6, 90), ("keyCabinet", 9.6, -1.26, 0), ("bookcase", 8.4, -1.0, 0), ("coffeeStation", 11.2, -.5, -90), ("extinguisher", 6.4, 7.1, 180, 1.0), ("adsShelf", 4.4, -6.71, 0), ("adsShelf", 7.42, -6.71, 0), ("adsShelf", 10.12, -6.71, 0)]
ZONES = dict(workshop=(7.3, 1.4), sales=(7.3, 3.8), delivery=(-6.0, 6.6)); BAYS = (-11.4, -5.8, 5.6, 7.3); DELIVERY = (-11.2, 5.3); SWITCHES = [("the workshop", 7.62 - .2, .9 - 2.6), ("the office", 7.62, .55)]; ROOMS = [(7.6, -1.4, 11.8, 7.2)]
''')
P["workshopStone"] = dict(modern=False, name="Stone workshop and forge", price=118000, upkeep=24, size=(22, 11, 5.5), about="A two-bay workshop in an old stone barn, 22 x 11 m, with a forge and a parts corner. The workshop area covers both bays: repair, repaint and customise your own machines there, or sell them. New machines can be delivered to it for 2.5% of their price.", plan=r'''
F, HL = 5.5, 2.7; b.framex = [-6.4, 0, 6.2]
p = gableprof(11, 5.0, 38); shed(b, 22, 11, p, dict(front=[(-5.0, -1.0, 0, 4.4, "arch"), (1.0, 5.0, 0, 4.4, "arch"), (7.6, 8.7, 0, 2.15, "door"), (-10, -8.9, 1.5, 2.7, "win", 1)], back=[(-8.4, -7.2, 1.5, 2.7, "win", 1), (-1.6, -.4, 1.5, 2.7, "win", 1), (4, 5.2, 1.5, 2.7, "win", 1)], left=[(-.6, .6, 4.9, 6.2, "win", 1), (-3, -2, 1.4, 2.5, "win", 1)], right=[(-.6, .6, 4.9, 6.2, "win", 1), (1.6, 2.7, 1.2, 2.4, "win", 1)]), **{**F_, "floor": "flag"}); roof(b, 22, p, "slate", sag=.16, gut="iron", gable=.12, trim="ashlar"); purlins(22, 11, p, "oak", 5); [outlamp(x) for x in (-7.2, 0, 6.6)]; signb("workshop", 7.9, 4.05, F + .08, 2.8)
forge(-10.5, -1.0); anvil(-8.2, -.6); beamcrane(-2.0, 6.0, -1.0, 4.4); bench(-5.2, -4.55, 4.0, 0, "wood"); toolwall(-4.4, 1.35, -4.96, 2.2); bench(1.7, -4.55, 3.6, 0, "wood"); toolwall(2.1, 1.35, -4.96, 2.6); chest(-2.6, -4.6); compressor(4.7, -4.5); solid(b.box, "oak", (-9.2, .03, -4.9), (-7.4, .75, -4.0))
solid(b.box, "boards", (7.0, .03, -5), (7.12, 1.1, 1.4)); b.box("oak", (6.96, 1.1, -5), (7.16, 1.18, 1.4)); [solid(b.box, "oak", (6.96, .03, z - .08), (7.16, 2.7, z + .08)) for z in (-1.8, 1.4)]; b.box("oak", (6.96, 2.6, -5), (7.16, 2.8, 1.45)); signb("parts", 8.9, 2.55, -4.94, 2.0)
group(1); [highbay(x, 4.3, 0, 200) for x in (-6.6, -2, 4)]; group(2); highbay(9, 3.0, -1.5); group(1)
terminal(6.95, 1.55, .9, -90) if 0 else None; solid(b.box, "oak", (6.93, .03, 2.0), (7.13, 1.9, 2.8)); terminal(6.92, 1.45, 2.4, -90); solid(b.box, "oak", (6.93, .03, 4.2), (7.13, 1.9, 5.0)); terminal(6.92, 1.45, 4.6, -90)
FURN = [("adsShelfOak", 8.75, -4.52, 0), ("adsShelfOak", 10.02, -2.6, -90), ("computerDesk", 10.0, .5, -90), ("officeChair", 9.0, .5, 90), ("keyCabinet", 9.95, 4.99, 180), ("coatStand", 10.1, 2.4, -90), ("extinguisher", 6.4, 4.9, 180, 1.0), ("firstAid", 10.49, 3.4, -90)]
ZONES = dict(workshop=(6.7, 2.4), sales=(6.7, 4.6), delivery=(0, 4.6)); BAYS = (-5.6, -4.0, 5.8, 5.0); DELIVERY = (-5.0, 5.0); SWITCHES = [("the workshop", 6.4, 3.6), ("the parts corner", 9.15, 4.95)]; ROOMS = []
''')
P["warehouseModern"] = dict(modern=True, name="Modern supplies warehouse", price=185000, upkeep=36, size=(24, 18, 9), about="A supplies warehouse, 24 x 18 m, with a storekeeper's desk. Racking for pallets and big bags of seed, fertiliser, lime and spray, shelves for the supplies of Advanced Damage System, and bins and tanks behind it to fill your machines from.", plan=r'''
F, HL = 9, 2.6; f = 9; p = gableprof(18, 6.2, 12.5)
shed(b, 24, 18, p, dict(front=[(-11.0, -6.5, 0, 5.0, "shutter", 0), (-5.3, -.6, 0, 5.0, "shutter", 0), (6.4, 7.5, 0, 2.2, "door"), (8.2, 11, .95, 2.3, "win", 1)], back=[(-4.6, -.6, 0, 4.6, "shutter", 0)], left=[], right=[(-1.5, 1.5, .95, 2.3, "win", 1)]), floor="slab", **M_); roof(b, 24, p, lights=((-8, -6.7), (-.6, .7), (6.7, 8))); purlins(24, 18, p)
b.prism("anth", [(-11.6, 5.75, 9), (.2, 5.75, 9), (.2, 5.35, 12.2), (-11.6, 5.35, 12.2)], (0, .1, 0)); [b.box("galv", (x - .08, 0, 11.8), (x + .08, 5.4, 11.96)) or solid(b.box, "yellow", (x - .11, 0, 11.77), (x + .11, 1, 11.99)) for x in (-11.4, -5.9, 0)]; b.beam("galv", (-11.6, 5.35, 11.9), (.2, 5.35, 11.9), .18); SOLID.extend([((x - .08, 0, 11.8), (x + .08, 5.4, 11.96)) for x in (-11.4, -5.9, 0)]); SOLID.append(((-11.6, 5.35, 9), (.2, 5.8, 12.2)))
signb("stores", 8.6, 4.4, 9.06, 4.6); outlamp(5.5); outlamp(9.5); outsidebits(11.6, 1.2, 9.03); group(3); [strip(x, 5.3, 10.5, 1.6, 0, 40) for x in (-8.7, -3)]; lampw(b, -1.5, 5.2, -9.03, -1); LIGHTS.append(((-1.5, 5.0, -9.3), 3))
racking(-11.05, 6.6, 5, 90); racking(-7.25, 3.4, 4, 90); racking(-5.95, 3.4, 4, 90); racking(1.35, -8.05, 1, 0)
part(4.3, 4.42, 2.6, 8.7, 1.05, "larch"); counter(4.35, 5.6, 4.6, -90); part(4.3, 12, 2.5, 2.62, 3.0); part(4.3, 4.42, 8.0, 8.7, 3.0); part(4.3, 4.42, 2.6, 3.1, 3.0); b.box("anth", (4.26, 2.7, 2.6), (4.46, 3.0, 8.7)); signb("counter", 4.24, 2.85, 5.6, 2.4, -90); solid(b.box, "liner", (4.4, 3.0, 2.5), (11.75, 3.08, 8.75))
group(2); [strip(x, 2.95, 5.5, 1.4, 90, 45) for x in (6.4, 9.6)]; highbay(8.2, 4.6, -3.5); pinboard(11.68, 1.7, 6.2, -90); cage(4.5, 11.7, 1.9, 2.6, (5.2, 6.6)); cage(0, 10.3, 0, 2.6, None, 90, (4.4, 1.9)); signb("parts", 8.6, 2.85, 1.95, 3.0)
group(1); linebox(-5.2, -.6, .5, 8.6); [highbay(x, 5.4, z) for x in (-9.1, -.5) for z in (-4.5, 4.5)]; terminal(4.28, 1.5, 2.86, -90); terminal(4.28, 1.5, 8.35, -90)
yardbase(-12.5, 12.5, -17.8, -9); [silo(x, -12.0, 8.2, 1.3, "galvo", n) for x, n in ((-10.4, "seed"), (-7.2, "fert"), (-4.0, "lime"))]; [auger(x, -12.0, 180, 4.4) for x in (-10.4, -7.2, -4.0)]; bund(2.6, 9.2, -13.0, -9.6); [tankv(x, -11.3, 3.9, 1.15, m, n) for x, m, n in ((4.35, "green", "liquid"), (7.45, "pale", "herb"))]; pump(10.6, -12.0, 180); grid(-1.2, 1.6, -14.4, -11.6)
FURN = [("computerDesk", 9.6, 7.9, 180), ("officeChair", 9.6, 7.0, 0), ("keyCabinet", 6.6, 2.64, 0), ("printer", 11.3, 4.4, -90), ("wasteBin", 7.7, 8.4, 0), ("extinguisher", 3.6, 8.58, 180, 1.0), ("adsShelf", 7.48, -8.2, 0), ("adsShelf", 10.2, -8.2, 0), ("adsShelf", 7.48, -3.2, 0), ("adsShelf", 10.2, -3.2, 0)]
ZONES = dict(storage=(3.9, 2.86), delivery=(3.9, 8.2)); SWITCHES = [("the stores", 1.6, 8.66), ("the desk and the parts", 7.85, 8.66)]; DELIVERY = (-11.0, -.6); AWAY = 6.5; BRINGS = "pallets"; STAND = (5.15, 5.6, -90)
STORE = dict(trigger=(-5.1, -.7, .6, 8.6), spawn=(1.4, 10.4, 11.6, 13.4), capacity=80, fills=FILLS); GRID = (-1.2, 1.6, -14.4, -11.6); BINS = [("SEEDS", 25000), ("FERTILIZER", 40000), ("LIME", 40000), ("LIQUIDFERTILIZER", 15000), ("HERBICIDE", 15000)]
LOADS = [("SEEDS FERTILIZER LIME", (-11.4, -3.0, -17.6, -15.2), (-7.2, 3.9, -16.4), 400), ("LIQUIDFERTILIZER HERBICIDE", (2.6, 9.4, -17.6, -14.0), (6.0, 1.2, -14.0), 200)]
GROUND = (-13, -19, 13, 15.5); TESTS = {"testRear": ((-12, 0, -17.6), (22.5, 5, 8))}
''')
P["warehouseStone"] = dict(modern=False, name="Old supplies barn", price=139000, upkeep=28, size=(33, 16, 5), about="A supplies store in an old stone barn, 20 x 10 m, with a storekeeper's counter and an oil store at the side. Oak racking for pallets and big bags of seed, fertiliser, lime and spray, a shelf for the supplies of Advanced Damage System, and old bins, a lime bay and tanks behind it to fill your machines from.", plan=r'''
F, HL = 5, 2.7
p = gableprof(10, 4.6, 38); f = 5; shed(b, 20, 10, p, dict(front=[(-2.2, 2.2, 0, 4.3, "arch"), (-7.6, -6.5, 1.6, 2.7, "win", 1), (6.5, 7.6, 1.2, 2.4, "win", 1)], back=[(-1.1, 1.1, 0, 2.9, "barn", (0, 0))], left=[(-.6, .6, 4.6, 5.8, "win", 1)], right=[(-.6, .6, 4.6, 5.8, "win", 1)]), **{**F_, "floor": "flag"}); roof(b, 20, p, "slate", sag=.09, gut="iron", gable=.12, trim="ashlar"); purlins(20, 10, p, "oak", 5)
signb("stores", -4.7, 3.35, 5.08, 2.4); [outlamp(x) for x in (-3.4, 3.4)]
with b.at(13, 0, -.5): q = [(-4.5, 3.6), (4.5, 2.6)]; shed(b, 6, 9, q, dict(front=[(-2.4, 2.4, 0, 2.3, "barn", (0, 0))], back=[], right=[]), wall="tar", base="sand", bh=.8, corner="oak", trim="oak", th=.25, frames=False, inner="boards"); roof(b, 6, q, "tin", gut="iron", trim="oak", gable=.05); [drum(b, -2.2 + i * .65, -1.6, m) for i, m in enumerate(("blue", "green", "red"))]
counter(4.4, 1.0, 4.2, -90); part(4.05, 4.2, -4.4, -3.4, 2.5, "boards"); part(4.05, 4.2, 3.37, 4.45, 2.5, "boards"); b.box("oak", (4.0, 2.5, -4.45), (4.3, 2.75, 4.45)); [solid(b.box, "oak", (4.03, .03, z - .12), (4.27, 2.5, z + .12)) for z in (-3.3, -1.25, 3.25)]; signb("counter", 4.0, 2.62, 1.0, 1.2, -90); signb("parts", 6.7, 2.55, -4.44, 2.2); pinboard(9.42, 1.75, 3.6, -90)
racking(-9.4, -3.85, 2, 0, lev=2, h=1.85, wood=True, last=1.5); racking(-8.85, 4.3, 2, 90, lev=2, h=1.85, wood=True, last=1.5)
group(1); [highbay(x, 3.9, 0, 170) for x in (-6.6, 0)]; group(2); highbay(6.8, 3.9, 0, 170); group(1); terminal(4.03, 1.5, 3.9, -90); terminal(4.03, 1.5, -3.9, -90)
yardbase(-15.5, 11.5, -14.2, -5); [silo(x, -8.6, 7.0, 1.2, "galvo", n) for x, n in ((-8.2, "seed"), (-5.2, "fert"))]; [auger(x, -8.6, 180, 3.8, 4.4) for x in (-8.2, -5.2)]
[solid(b.box, "sand", *q) for q in (((-15.0, 0, -10.6), (-14.65, 1.9, -5.2)), ((-10.8, 0, -10.6), (-10.45, 1.9, -5.2)), ((-15, 0, -5.4), (-10.45, 1.9, -5.05)))]; [b.box("ashlar", *q) for q in (((-15.05, 1.9, -10.65), (-14.6, 2.0, -5.0)), ((-10.85, 1.9, -10.65), (-10.4, 2.0, -5.0)))]; heap(-14.6, -10.8, -9.6, -5.4, 1.7, "limeh", 1); SOLID.append(((-14.6, 0, -9.4), (-10.8, 1.2, -5.4)))
with b.at(-12.73, 0, -7.9): q = [(-3.0, 3.1), (3.0, 3.7)]; [b.box("oak", (x - .1, 1.9 if z < 0 else 2.0, z - .1), (x + .1, 3.2 if z < 0 else 3.6, z + .1)) for x in (-2.1, 2.1) for z in (-2.4, 2.5)]; roof(b, 4.6, q, "tin", gut="iron", trim="oak", drop=False, gable=.15)
signb("lime", -12.7, 2.85, -10.98, 1.3, 180); bund(3.2, 9.4, -9.4, -6.0); [tankv(x, -7.7, 3.0, 1.1, m, n) for x, m, n in ((4.85, "green", "liquid"), (7.75, "pale", "herb"))]; pump(10.6, -7.7, 180); grid(-1.7, 1.1, -12.2, -9.4)
FURN = [("adsShelfOak", 5.75, -4.02, 0), ("adsShelfOak", 9.02, -1.9, -90), ("adsShelfOak", 13.0, -4.27, 0), ("computerDesk", 7.0, 3.9, 180), ("officeChair", 7.0, 3.0, 0), ("keyCabinet", 9.42, 2.2, -90), ("extinguisher", 2.75, 4.4, 180, 1.0)]
ZONES = dict(storage=(3.6, 3.9), delivery=(3.6, -3.9)); SWITCHES = [("the stores", 3.05, 4.45), ("the counter and the parts", 8.3, 4.45)]; DELIVERY = (-6.0, 6.0); BRINGS = "pallets"; STAND = (5.2, 1.0, -90); ROOMS = []
STORE = dict(trigger=(-3.4, 2.2, -2.6, 4.2), spawn=(-9.5, -3.0, 6.6, 8.4), capacity=36, fills=FILLS); GRID = (-1.7, 1.1, -12.2, -9.4); BINS = [("SEEDS", 15000), ("FERTILIZER", 20000), ("LIME", 25000), ("LIQUIDFERTILIZER", 9000), ("HERBICIDE", 9000)]
LOADS = [("SEEDS FERTILIZER LIME", (-14.8, -4.0, -14.0, -11.2), (-6.7, 3.7, -12.4), 300), ("LIQUIDFERTILIZER HERBICIDE", (3.2, 9.6, -14.0, -10.4), (6.3, 1.2, -10.4), 150)]
GROUND = (-16, -15.5, 16.8, 11); TESTS = {"testRear": ((-1.5, 0, -10.5), (27, 5, 9.5)), "testSide": ((13, 0, -.5), (6, 4, 9))}
''')
P["comboModern"] = dict(modern=True, name="Modern workshop and stores", price=225000, upkeep=48, size=(36, 15, 7.5), about="Workshop and supplies under one roof, 30 x 15 m: two workshop bays, an office with the supplies desk, shelves for the supplies of Advanced Damage System, racking for pallets and big bags, and bins and tanks along the side. New machines, pallets and bags can be delivered to it for 2.5% of their price.", plan=r'''
F, HL = 7.5, 5.4; f = 7.5; p = gableprof(15, 5.8, 12.5)
shed(b, 30, 15, p, dict(front=[(-14.3, -9.6, 0, 4.8, "shutter", 0), (-8.4, -3.7, 0, 4.8, "shutter", 0), (-2.4, -1.3, 0, 2.15, "door"), (-.6, 2.4, .95, 2.3, "win", 1), (3.7, 8.3, 0, 4.8, "shutter", 0), (10, 13.6, 1.2, 2.4, "win", 1)], back=[(-13, -10, 2.8, 3.9, "win", 1), (-7.6, -4.6, 2.8, 3.9, "win", 1)], left=[(-3, 2, 1.8, 3.0, "win", 1)], right=[]), floor="slab", **M_); roof(b, 30, p, lights=((-12.6, -11.3), (-6.7, -5.4), (5.4, 6.7), (11.3, 12.6))); purlins(30, 15, p)
signb("workshop", -.1, 4.25, F + .06, 3.6); signb("stores", 11.8, 4.1, F + .06, 3.4); [outlamp(x) for x in (-11.95, -6.05, 6)]; HL = 2.6; outlamp(-1.85); outlamp(11.8); outsidebits(3.1, 1.2, F + .03)
[linebox(x0, x1, -4.4, 7.2) for x0, x1 in ((-14.3, -9.6), (-8.4, -3.7))]; lift(-6.05, .2); beamcrane(-14.7, -3.1, -3.0, 5.0); bench(-12.4, -6.75, 4.2); toolwall(-12.4, 1.3, -7.14, 4.2); chest(-9.5, -6.8); chest(-8.6, -6.8, 0, "blue"); bench(-5.9, -6.75, 3.2); toolwall(-5.9, 1.3, -7.14, 3.2)
part(-3.0, -2.88, 1.6, 2.8, 3.0); part(-3.0, -2.88, 2.8, 7.2, 1.0, "brick"); b.box("frame", (-3.0, 1.0, 2.8), (-2.88, 1.06, 7.2)); b.box("glass", (-2.95, 1.06, 2.8), (-2.93, 2.6, 7.2)); SOLID.append(((-3.0, 1, 2.8), (-2.88, 3, 7.2))); [b.box("frame", (-3.0, 1.0, z - .04), (-2.88, 2.65, z + .04)) for z in (2.8, 5.0, 7.15)]; b.box("wallw", (-3.0, 2.6, 2.8), (-2.88, 3.0, 7.2))
part(-3.0, -2.75, 1.5, 1.62, 3.0); part(-1.55, 3.0, 1.5, 1.62, 3.0); b.box("wallw", (-2.75, 2.15, 1.5), (-1.55, 3.0, 1.62)); part(2.88, 3.0, 6.3, 7.2, 3.0); part(2.88, 3.0, 1.6, 2.4, 3.0); b.box("anth", (2.84, 2.7, 2.4), (3.04, 3.0, 6.3)); solid(b.box, "liner", (-3.0, 3.0, 1.5), (3.0, 3.08, 7.25)); counter(2.95, 4.35, 3.6, 90); signb("counter", 3.06, 2.85, 4.35, 2.2, 90)
[cage(-7.2, 1.5, 0, 2.6, (-1.0, .6), -90, (x, 0)) for x in (-3.0, 3.0)]; signb("parts", -3.04, 2.85, -3.0, 2.4, -90); signb("parts", 3.04, 2.85, -3.0, 2.4, 90)
racking(14.1, 6.6, 5, 90); racking(4.6, -6.55, 3, 0); linebox(3.7, 8.3, .8, 7.2)
group(1); [highbay(x, 5.3, z, 270) for x in (-11.95, -6.05) for z in (-3.6, 3.4)]; group(2); strip(0, 2.95, 4.4, 1.6, 0, 60); strip(0, 3.0, -4.2, 1.6, 0, 60); strip(0, 3.0, -.6, 1.6, 0, 60); group(2.5); [highbay(x, 5.3, z, 270) for x in (6, 11.4) for z in (-3.6, 3.4)]
terminal(-3.01, 1.45, 2.2, -90); [solid(b.box, "wallw", (-3.0, .03, z0), (-2.88, 1.9, z1)) for z0, z1 in ()]; terminal(-3.01, 1.6, 4.0, -90); b.box("frame", (-3.0, 1.0, 3.4), (-2.96, 1.9, 4.6)); terminal(3.01, 1.45, 2.0, 90); terminal(3.01, 1.45, 6.75, 90)
yardbase(15, 22.6, -8.6, 7.6); SIDE = [(z, n) for z, n in ((-6.4, "seed"), (-3.3, "fert"), (-.2, "lime"))]; [silo(17.0, z, 8.0, 1.25, "galvo", n, 90) for z, n in SIDE]; [auger(17.0, z, 90, 4.0) for z, n in SIDE]; bund(15.5, 18.5, 1.6, 7.2); [(tankv(17.0, z, 3.7, 1.1, m, None, 90), signb(n, 17.0 + 1.17, 2.4, z, 1.45, 90)) for z, m, n in ((3.05, "green", "liquid"), (5.75, "pale", "herb"))]
FURN = [("computerDesk", -2.0, 4.6, 90), ("officeChair", -1.1, 4.6, -90), ("keyCabinet", -.4, 1.66, 0), ("bookcase", 1.2, 1.9, 0), ("coffeeStation", .9, 6.9, 180), ("extinguisher", -3.35, 7.1, 180, 1.0), ("adsShelf", -1.4, -6.71, 0), ("adsShelf", 1.4, -6.71, 0), ("adsShelf", .1, -3.6, 0), ("adsShelf", 1.4, 1.0, 180)]
ZONES = dict(workshop=(-3.35, 2.2), sales=(-3.35, 4.0), storage=(3.45, 2.0), delivery=(3.45, 6.75)); BAYS = (-14.5, -5.8, -3.4, 7.3); DELIVERY = (-14.3, 8.3); BRINGS = "all"; STAND = (2.15, 4.35, 90)
SWITCHES = [("the workshop", -9.0, 7.16), ("the office and the parts", -1.0, 7.16), ("the stores", 9.0, 7.16)]; ROOMS = []
STORE = dict(trigger=(3.9, 8.2, .9, 7.1), spawn=(9.4, 14.4, 9.6, 11.4), capacity=60, fills=FILLS); GRID = (18.9, 21.7, 7.9, 10.7); BINS = [("SEEDS", 20000), ("FERTILIZER", 30000), ("LIME", 30000), ("LIQUIDFERTILIZER", 12000), ("HERBICIDE", 12000)]
yardbase(18.5, 22.6, 7.6, 11.2); grid(18.9, 21.7, 7.9, 10.7)
LOADS = [("SEEDS FERTILIZER LIME", (19.6, 22.8, -7.8, 1.2), (21.0, 3.9, -3.3), 400), ("LIQUIDFERTILIZER HERBICIDE", (18.8, 22.8, 1.8, 7.2), (18.8, 1.2, 4.4), 200)]
GROUND = (-16, -8.8, 23.5, 14); TESTS = {"testSide": ((18.8, 0, 1.0), (7.6, 5, 19))}
''')
P["comboStone"] = dict(modern=False, name="Old workshop and stores", price=179000, upkeep=38, size=(36, 11, 5.5), about="Workshop and supplies in one long stone barn, 30 x 11 m: two workshop bays with a forge, a supplies desk, oak shelves for the supplies of Advanced Damage System, racking for pallets and big bags, and bins and tanks along the side. New machines, pallets and bags can be delivered to it for 2.5% of their price.", plan=r'''
F, HL = 5.5, 2.7; p = gableprof(11, 4.8, 38); f = 5.5; b.framex = [-12.1, -6.5, -.45, 5.45, 11.4]
shed(b, 30, 11, p, dict(front=[(-11.4, -7.4, 0, 4.4, "arch"), (-5.6, -1.6, 0, 4.4, "arch"), (.4, 1.5, 0, 2.15, "door"), (2.7, 3.8, 1.2, 2.4, "win", 1), (6.6, 10.6, 0, 4.4, "arch"), (12.2, 13.3, 1.3, 2.5, "win", 1)], back=[(-10.6, -9.4, 1.5, 2.7, "win", 1), (-4.8, -3.6, 1.5, 2.7, "win", 1)], left=[(-.6, .6, 4.7, 6.0, "win", 1), (2, 3, 1.4, 2.5, "win", 1)], right=[(-.6, .6, 4.7, 6.0, "win", 1)]), **{**F_, "floor": "flag"}); roof(b, 30, p, "slate", sag=.16, gut="iron", gable=.12, trim="ashlar"); purlins(30, 11, p, "oak", 5)
[outlamp(x) for x in (-12.6, -6.5, 0, 5.4, 11.5)]; signb("workshop", 1.6, 3.55, F + .08, 2.6); signb("stores", 12.75, 3.45, F + .08, 2.0)
forge(-14.5, -2.2); anvil(-12.2, -1.8); beamcrane(-6.4, -.6, -1.0, 4.3); bench(-8.6, -4.55, 3.6, 0, "wood"); toolwall(-8.0, 1.35, -4.96, 2.2); bench(-3.6, -4.55, 3.4, 0, "wood"); toolwall(-2.4, 1.35, -4.96, 1.8); chest(-6.2, -4.6); solid(b.box, "oak", (-12.8, .03, -4.9), (-11.4, .75, -4.0))
for x in (-.3, 5.3): b.box("oak", (x - .1, 2.6, -5), (x + .1, 2.8, 5)); [solid(b.box, "oak", (x - .1, .03, z - .08), (x + .1, 2.7, z + .08)) for z in (-1.6, -.2, 1.2, 4.6)]; part(x - .05, x + .05, -5, -1.6, 1.3, "boards"); b.box("oak", (x - .08, 1.3, -5), (x + .08, 1.38, -1.6))
part(-.35, -.25, 1.2, 5, 1.1, "boards"); b.box("oak", (-.38, 1.1, 1.2), (-.22, 1.18, 5)); counter(5.3, 2.9, 3.0, 90); signb("counter", 5.42, 2.72, 2.9, 1.4, 90); signb("parts", 5.42, 2.72, -3.3, 1.5, 90); signb("parts", -.42, 2.72, -3.3, 1.5, -90); part(1.4, 5.25, -.25, -.15, 2.6, "boards"); b.box("oak", (-.3, 2.6, -.3), (5.3, 2.8, -.1))
[solid(b.box, "oak", (-.37, .03, z - .4), (-.17, 1.9, z + .4)) or terminal(-.38, 1.45, z, -90) for z in (1.8, 4.1)]; [solid(b.box, "oak", (5.2, .03, z - .3), (5.4, 1.9, z + .3)) or terminal(5.41, 1.45, z, 90) for z in (-2.2, 4.95)]
racking(5.95, -4.5, 2, 0, lev=2, h=1.85, wood=True, last=1.5); racking(14.0, 4.8, 3, 90, lev=2, h=1.85, wood=True, last=1.5)
group(1); [highbay(x, 4.1, 0, 210) for x in (-10, -4)]; group(2); [highbay(2.5, 3.0, z, 120) for z in (2.4, -2.4)]; group(2.5); [highbay(x, 4.1, 0, 210) for x in (8, 12.4)]
yardbase(15, 22.2, -6.8, 6.2); yardbase(18, 22.2, 6.2, 9.9); SIDE = ((-5.2, "seed"), (-2.6, "fert"), (0, "lime")); [silo(16.75, z, 7.0, 1.15, "galvo", n, 90, 2.2) for z, n in SIDE]; [auger(16.75, z, 90, 3.6, 4.4) for z, n in SIDE]; bund(15.5, 18.0, 1.4, 5.9); [(tankv(16.75, z, 3.0, .92, m, None, 90), signb(n, 16.75 + .99, 2.0, z, 1.3, 90)) for z, m, n in ((2.7, "green", "liquid"), (4.65, "pale", "herb"))]; grid(18.5, 21.3, 6.6, 9.4)
FURN = [("computerDesk", .5, 2.3, 90), ("officeChair", 1.4, 2.3, -90), ("keyCabinet", 2.6, -.12, 0), ("bookcase", 4.2, .15, 0), ("adsShelfOak", 1.15, -4.52, 0), ("adsShelfOak", 3.85, -4.52, 0), ("adsShelfOak", 3.6, -.75, 180), ("extinguisher", -1.2, 4.9, 180, 1.0)]
ZONES = dict(workshop=(-.75, 1.8), sales=(-.75, 4.1), storage=(5.8, 4.95), delivery=(5.8, -2.2)); BAYS = (-11.9, -4.0, -.8, 5.0); DELIVERY = (-11.4, 10.6); BRINGS = "all"; STAND = (4.5, 2.9, 90)
SWITCHES = [("the workshop", -7.0, 4.95), ("the desk and the parts", 1.85, 4.95), ("the stores", 6.2, 4.95)]; ROOMS = []
STORE = dict(trigger=(6.3, 11.2, -2.8, 4.9), spawn=(11.4, 15.6, 7.2, 9.0), capacity=36, fills=FILLS); GRID = (18.5, 21.3, 6.6, 9.4); BINS = [("SEEDS", 14000), ("FERTILIZER", 18000), ("LIME", 18000), ("LIQUIDFERTILIZER", 8000), ("HERBICIDE", 8000)]
LOADS = [("SEEDS FERTILIZER LIME", (19.0, 22.4, -6.6, 1.2), (20.35, 3.7, -2.6), 300), ("LIQUIDFERTILIZER HERBICIDE", (18.2, 22.4, 1.6, 6.0), (18.2, 1.2, 3.7), 150)]
GROUND = (-16, -7, 23, 11.5); TESTS = {"testSide": ((18.6, 0, 1.5), (7.2, 5, 16.6))}
''')
# ---------- the workshops again, with the equipment of Advanced Damage System and a bay for the spray booth ----------
ADSTEXT = " What you buy for your own workshop in Advanced Damage System appears in it: lift, crane, machine tools, welding station, diagnostic bench, parts store and spray booth."
P["workshopModern"] = dict(modern=True, name="Modern workshop", price=145000, upkeep=30, size=(24, 15, 7.5), about="An engineers' workshop, 24 x 15 m: a bay with an inspection pit, a second bay, a third for a spray booth, and an office. Repair, repaint and customise your own machines there, or sell them, and have new ones delivered to it for 2.5% of their price." + ADSTEXT, plan=r'''
W_ = 15; LEFT = -11.67; F, HL = 7.5, 5.4; PIT = (-8.85, -3.6, 4.6, .5)
p = gableprof(15, 5.6, 12.5); shed(b, 24, 15, p, dict(front=[(-11.2, -6.5, 0, 4.8, "shutter", 0), (-5.3, -.6, 0, 4.8, "shutter", 0), (.6, 5.3, 0, 4.8, "shutter", 0), (8.0, 9.0, 0, 2.15, "door"), (9.6, 11.2, 1.2, 2.3, "win", 1)], back=[(-6, -2, 2.6, 3.8, "win", 1), (2, 6, 2.6, 3.8, "win", 1)], left=[(-4, 0, 1.6, 2.8, "win", 1)], right=[(-1, 3, 1.2, 2.3, "win", 1)]), floor="slab", **M_); roof(b, 24, p, lights=((-9.3, -8), (-2.6, -1.3), (4, 5.3))); purlins(24, 15, p)
b.cyl("galv", (9, 5.6, -2), (9, 9.2, -2), .2); b.cyl("galv", (9, 9.2, -2), (9, 9.4, -2), .34, 16, .05); [outlamp(x) for x in (-8.85, -2.95, 2.95)]; HL = 2.6; outlamp(8.5); signb("workshop", 9.4, 4.2, F + .06, 3.9); outsidebits(7.4, 1.2, F + .03)
[linebox(x0, x1, -4.4, 7.2) for x0, x1 in ((-11.2, -6.5), (-5.3, -.6), (.6, 5.3))]; group(1); pitwalls()
bench(-5.55, -6.75, 2.3); toolwall(-5.55, 1.25, -7.14, 2.3); chest(-7.2, -6.8, 0, "blue"); compressor(5.7, -6.7)
upgrade("upLift", lambda: lift4(-2.95, -2.4, 3.6), (-2.95, 1.0), lambda *q: painted(*q, grow=(.1, .1, .25, 1.45))); upgrade("upCrane", lambda: crane4(-11.5, -.1, -6.95, 6.95, 4.8, posts=((-.1, .3),), walls=[(-11.5, -11.7, z) for z in (-6.6, -4.6, .6, 3.6, 6.6)], box=(-11.7, 3.0, 1), tons=10), (-5.9, -3.2)); upgrade("upMachiningShop", lambda: machines(-11.6, -6.7), (-9.6, -6.4), fenced("back left")); upgrade("upWeldingStation", lambda: welder(-4.0, -6.65), (-2.4, -6.3), fenced()); upgrade("upDiagnosticBench", lambda: diagbench(.2, -6.7), (2.1, -6.4), fenced(dx=(.12, 0)))
upgrade("upPaintBooth", lambda: booth(.15, 5.75, -3.6, 7.0, 4.85, (4.6, 5.6)), (2.95, 0), painted)
def store():
    cage(-7.15, -1.95, 0, 2.6, (-3.6, -2.5), -90, (7.45, 0)); cage(7.45, 11.7, -1.95, 2.6); [shelf(x, -3.0, 1.9, 180) for x in (9.6,)]; shelf(8.4, -4.9, 1.7, 90); signb("parts", 7.41, 2.85, -4.6, 2.4, -90)
upgrade("upPartsStorage", store, (8.9, -4.4), painted)
part(7.5, 7.62, .1, 7.2, 1.0, "brick"); b.box("frame", (7.5, 1.0, .1), (7.62, 1.06, 7.2)); b.box("glass", (7.55, 1.06, .2), (7.57, 2.6, 7.2)); SOLID.append(((7.5, 1, .1), (7.62, 3, 7.2))); [b.box("frame", (7.5, 1.0, z - .04), (7.62, 2.65, z + .04)) for z in (.2, 2.5, 4.9, 7.15)]; b.box("wallw", (7.5, 2.6, .1), (7.62, 3.0, 7.2)); b.box("wallw", (7.5, 2.15, -1.28), (7.62, 3.0, .1)); part(7.5, 11.75, -1.4, -1.28, 3.0); solid(b.box, "liner", (7.5, 3.0, -1.4), (11.75, 3.08, 7.25))
group(2); strip(9.6, 2.95, 3, 1.6, 90, 60); group(1); [highbay(x, 5.75, z, 260) for x in (-8.6, -2.95) for z in (-3.6, 3.4)]; highbay(6.6, 5.2, 3.0); highbay(9.7, 4.6, -4.4); highbay(3.0, 5.3, -5.3)
terminal(7.49, 1.45, 1.4, -90); terminal(7.49, 1.45, 3.4, -90)
FURN = [("computerDesk", 10.9, 3.6, -90), ("officeChair", 9.9, 3.6, 90), ("keyCabinet", 9.6, -1.26, 0), ("bookcase", 8.4, -1.0, 0), ("coffeeStation", 11.2, -.5, -90), ("extinguisher", 6.4, 7.1, 180, 1.0), ("adsShelf", 9.3, -6.71, 0), ("adsShelf", 11.2, -4.6, -90)]
ZONES.update(workshop=(7.3, 1.4), sales=(7.3, 3.4), delivery=(-6.0, 6.6)); BAYS = (-11.4, -5.8, 5.6, 7.3); DELIVERY = (-11.2, 5.3); SWITCHES = [("the workshop", 7.62 - .2, .9 - 2.6), ("the office", 7.62, .55)]; ROOMS = [(7.6, -1.4, 11.8, 7.2)]
''')
P["workshopStone"] = dict(modern=False, name="Stone workshop and forge", price=134000, upkeep=28, size=(27.5, 11, 5.5), about="A workshop in an old stone barn, 27.5 x 11 m, with a forge, two bays, a third for a spray booth, and a desk. Repair, repaint and customise your own machines there, or sell them, and have new ones delivered to it for 2.5% of their price." + ADSTEXT, plan=r'''
W_ = 10.66; LEFT = -13.24; F, HL = 5.5, 2.7; b.framex = [-9.0, -3.6, 2.1, 8.3]
p = gableprof(11, 5.0, 38); shed(b, 27.5, 11, p, dict(front=[(-12.2, -11.1, 1.5, 2.7, "win", 1), (-8.4, -4.4, 0, 4.4, "arch"), (-2.8, 1.2, 0, 4.4, "arch"), (3.0, 7.0, 0, 4.4, "arch"), (9.6, 10.7, 0, 2.15, "door")], back=[(-11.6, -10.4, 1.5, 2.7, "win", 1), (6.0, 7.2, 1.5, 2.7, "win", 1)], left=[(-.6, .6, 4.9, 6.2, "win", 1), (2.6, 3.7, 1.4, 2.5, "win", 1)], right=[(-.6, .6, 4.9, 6.2, "win", 1), (1.5, 2.6, 1.2, 2.4, "win", 1)]), **{**F_, "floor": "flag"}); roof(b, 27.5, p, "slate", sag=.16, gut="iron", gable=.12, trim="ashlar"); purlins(27.5, 11, p, "oak", 5); [outlamp(x) for x in (-10.0, -3.6, 2.1, 8.6)]; signb("workshop", 10.6, 4.05, F + .08, 2.8)
forge(-13.25, -2.2); anvil(-11.0, -1.8); solid(b.box, "oak", (-12.9, .03, -4.9), (-11.1, .75, -4.0)); bench(-3.25, -4.55, 2.8, 0, "wood"); toolwall(-3.2, 1.35, -4.96, 2.4); compressor(4.4, -4.5)
upgrade("upLift", lambda: lift4(-.8, -2.4, 3.0, 2.15), (-.8, 1.2), lambda *q: painted(*q, grow=(.1, .1, .25, 1.45))); upgrade("upCrane", lambda: crane4(-9.0, 2.1, -4.74, 4.74, 4.4, .3, box=(2.0, 5.05, -1), tons=6.5), (-3.6, -1.8)); upgrade("upMachiningShop", lambda: machines(-8.7, -4.55), (-6.8, -4.2), fenced());
def weld2():
    with b.at(-12.8, 0, 4.5, 90): welder(0, 0)
def weldsolid():
    n = len(SOLID); weld2(); q = [((p0[2] - 12.8, p0[1], 4.5 - p1[0]), (p1[2] - 12.8, p1[1], 4.5 - p0[0])) if i in LOCAL else (p0, p1) for i, (p0, p1) in enumerate(SOLID[n:])]; SOLID[n:] = q
LOCAL = (0, 2, 3); upgrade("upWeldingStation", weldsolid, (-11.8, 3.0), fenced("front left")); upgrade("upDiagnosticBench", lambda: diagbench(-1.77, -4.5), (1.0, -4.1), fenced(dx=(.1, 0))); upgrade("upPaintBooth", lambda: booth(2.5, 7.5, -3.1, 5.0, 4.35, (-2.2, -1.2)), (5.0, 1), painted)
def store():
    cage(-4.7, -1.2, 0, 2.5, (-2.6, -1.5), -90, (8.3, 0)); cage(8.3, 13.2, -1.2, 2.5); shelf(9.8, -1.6, 1.9, 180, "wood"); signb("parts", 8.26, 2.75, -3.4, 2.0, -90)
upgrade("upPartsStorage", store, (10.4, -2.8), painted)
solid(b.box, "boards", (8.6, .03, .1), (8.72, 1.1, 3.0)); b.box("oak", (8.56, 1.1, .1), (8.76, 1.18, 3.0)); [solid(b.box, "oak", (8.56, .03, z - .4), (8.76, 1.9, z + .4)) or terminal(8.77, 1.45, z, 90) for z in (.6, 2.5)]
group(1); highbay(-10.8, 4.3, 0, 200); [highbay(x, 5.6, 0, 240) for x in (-6.4, -.8)]; highbay(5.0, 4.75, -1.0, 160); group(2); highbay(10.9, 3.4, 0)
FURN = [("adsShelfOak", 9.9, -4.52, 0), ("adsShelfOak", 12.75, -2.9, -90), ("computerDesk", 12.75, 1.6, -90), ("officeChair", 11.75, 1.6, 90), ("keyCabinet", 12.5, 4.99, 180), ("coatStand", 12.85, 3.6, -90), ("extinguisher", 8.9, 4.9, 180, 1.0), ("firstAid", 13.24, .1, -90)]
ZONES.update(workshop=(9.0, .6), sales=(9.0, 2.5), delivery=(-3.6, 4.5)); BAYS = (-8.9, -4.0, 7.4, 5.0); DELIVERY = (-8.4, 7.0); SWITCHES = [("the workshop", -9.4, 4.95), ("the desk and the parts", 11.15, 4.95)]; ROOMS = []
''')
P["comboModern"] = dict(modern=True, name="Modern workshop and stores", price=239000, upkeep=52, size=(44, 15, 7.5), about="Workshop and supplies under one roof, 38 x 15 m: a bay with an inspection pit, a second bay, a third for a spray booth, an office with the supplies desk, racking for pallets and big bags, and bins and tanks along the side. New machines, pallets and bags can be delivered to it for 2.5% of their price." + ADSTEXT, plan=r'''
W_ = 15; LEFT = -18.67; F, HL = 7.5, 5.4; f = 7.5; PIT = (-15.95, -3.6, 4.6, .5); b.framex = [-13.0, -7.2, -1.2, 7.05, 13.15]; p = gableprof(15, 5.8, 12.5)
shed(b, 38, 15, p, dict(front=[(-18.3, -13.6, 0, 4.8, "shutter", 0), (-12.4, -7.7, 0, 4.8, "shutter", 0), (-6.7, -2.0, 0, 4.8, "shutter", 0), (1.6, 2.7, 0, 2.15, "door"), (3.4, 6.4, .95, 2.3, "win", 1), (7.7, 12.3, 0, 4.8, "shutter", 0), (14, 17.6, 1.2, 2.4, "win", 1)], back=[(-17, -14, 2.8, 3.9, "win", 1), (-11.6, -8.6, 2.8, 3.9, "win", 1)], left=[(-3, 2, 1.8, 3.0, "win", 1)], right=[]), floor="slab", **M_); roof(b, 38, p, lights=((-16.6, -15.3), (-10.7, -9.4), (-5, -3.7), (9.4, 10.7), (15.3, 16.6))); purlins(38, 15, p)
signb("workshop", 3.9, 4.25, F + .06, 3.6); signb("stores", 15.8, 4.1, F + .06, 3.4); [outlamp(x) for x in (-15.95, -10.05, -4.35, 10)]; HL = 2.6; outlamp(2.15); outlamp(15.8); outsidebits(6.9, 1.2, F + .03)
[linebox(x0, x1, -4.4, 7.2) for x0, x1 in ((-18.3, -13.6), (-12.4, -7.7), (-6.7, -2.0))]; group(1); pitwalls(); bench(-12.4, -6.75, 2.3); toolwall(-12.4, 1.3, -7.14, 2.3); chest(-14.1, -6.8, 0, "blue"); compressor(-1.3, -6.7)
upgrade("upLift", lambda: lift4(-10.05, -2.4, 3.6), (-10.05, 1.0), lambda *q: painted(*q, grow=(.1, .1, .25, 1.45))); upgrade("upCrane", lambda: crane4(-18.5, -7.3, -6.95, 6.95, 4.8, posts=((-7.3, .3),), walls=[(-18.5, -18.7, z) for z in (-6.6, -4.6, 2.6, 4.6, 6.6)], box=(-18.7, 3.6, 1), tons=10), (-13, -3.2)); upgrade("upMachiningShop", lambda: machines(-18.6, -6.7), (-16.6, -6.4), fenced("back left")); upgrade("upWeldingStation", lambda: welder(-10.9, -6.65), (-9.3, -6.3), fenced()); upgrade("upDiagnosticBench", lambda: diagbench(-6.6, -6.7), (-4.7, -6.4), fenced()); upgrade("upPaintBooth", lambda: booth(-7.1, -1.55, -3.6, 7.0, 4.85, (4.6, 5.6)), (-4.35, 0), painted)
def store():
    [cage(-6.9, 1.5, 0, 2.6, (-1.0, .6), -90, (x, 0)) for x in (1.0, 7.0)]; signb("parts", .96, 2.85, -3.0, 2.4, -90); signb("parts", 7.04, 2.85, -3.0, 2.4, 90); shelf(2.7, 1.2, 1.9, 180); shelf(2.7, -3.0, 1.9)
upgrade("upPartsStorage", store, (4, -1.2), painted)
part(1.0, 1.12, 1.6, 2.8, 3.0); part(1.0, 1.12, 2.8, 7.2, 1.0, "brick"); b.box("frame", (1.0, 1.0, 2.8), (1.12, 1.06, 7.2)); b.box("glass", (1.05, 1.06, 2.8), (1.07, 2.6, 7.2)); SOLID.append(((1.0, 1, 2.8), (1.12, 3, 7.2))); [b.box("frame", (1.0, 1.0, z - .04), (1.12, 2.65, z + .04)) for z in (2.8, 5.0, 7.15)]; b.box("wallw", (1.0, 2.6, 2.8), (1.12, 3.0, 7.2))
part(1.0, 1.25, 1.5, 1.62, 3.0); part(2.45, 7.0, 1.5, 1.62, 3.0); b.box("wallw", (1.25, 2.15, 1.5), (2.45, 3.0, 1.62)); part(6.88, 7.0, 6.3, 7.2, 3.0); part(6.88, 7.0, 1.6, 2.4, 3.0); b.box("anth", (6.84, 2.7, 2.4), (7.04, 3.0, 6.3)); solid(b.box, "liner", (1.0, 3.0, 1.5), (7.0, 3.08, 7.25)); counter(6.95, 4.35, 3.6, 90); signb("counter", 7.06, 2.85, 4.35, 2.2, 90)
racking(18.1, 6.6, 5, 90); racking(8.6, -6.55, 3, 0); linebox(7.7, 12.3, .8, 7.2)
group(1); [highbay(x, 5.85, z, 270) for x in (-15.95, -10.05) for z in (-3.6, 3.4)]; highbay(-.3, 5.3, 3.0); highbay(-4.4, 5.4, -5.3); group(2); strip(4, 2.95, 4.4, 1.6, 0, 60); strip(4, 3.0, -4.2, 1.6, 0, 60); strip(4, 3.0, -.6, 1.6, 0, 60); group(2.5); [highbay(x, 5.3, z, 270) for x in (10, 15.4) for z in (-3.6, 3.4)]
terminal(.99, 1.45, 2.2, -90); terminal(.99, 1.6, 4.0, -90); b.box("frame", (1.0, 1.0, 3.4), (1.04, 1.9, 4.6)); terminal(7.01, 1.45, 2.0, 90); terminal(7.01, 1.45, 6.75, 90)
yardbase(19, 26.6, -8.6, 7.6); SIDE = ((-6.4, "seed"), (-3.3, "fert"), (-.2, "lime")); [silo(21.0, z, 8.0, 1.25, "galvo", n, 90) for z, n in SIDE]; [auger(21.0, z, 90, 4.0) for z, n in SIDE]; bund(19.5, 22.5, 1.6, 7.2); [(tankv(21.0, z, 3.7, 1.1, m, None, 90), signb(n, 21.0 + 1.17, 2.4, z, 1.45, 90)) for z, m, n in ((3.05, "green", "liquid"), (5.75, "pale", "herb"))]; yardbase(22.5, 26.6, 7.6, 11.2); grid(22.9, 25.7, 7.9, 10.7)
FURN = [("computerDesk", 2.0, 4.6, 90), ("officeChair", 2.9, 4.6, -90), ("keyCabinet", 3.6, 1.66, 0), ("bookcase", 5.2, 1.9, 0), ("coffeeStation", 4.9, 6.9, 180), ("extinguisher", .65, 7.1, 180, 1.0), ("adsShelf", 2.6, -6.71, 0), ("adsShelf", 5.4, -6.71, 0), ("adsShelf", 5.4, -3.6, 0), ("adsShelf", 5.4, 1.0, 180)]
ZONES.update(workshop=(.65, 2.2), sales=(.65, 4.0), storage=(7.45, 2.0), delivery=(7.45, 6.75)); BAYS = (-18.5, -5.8, -1.7, 7.3); DELIVERY = (-18.3, 12.3); BRINGS = "all"; STAND = (6.15, 4.35, 90)
SWITCHES = [("the workshop", -13.0, 7.16), ("the office and the parts", 3.0, 7.16), ("the stores", 13.0, 7.16)]; ROOMS = []
STORE = dict(trigger=(7.9, 12.2, .9, 7.1), spawn=(13.4, 18.4, 9.6, 11.4), capacity=60, fills=FILLS); GRID = (22.9, 25.7, 7.9, 10.7); BINS = [("SEEDS", 20000), ("FERTILIZER", 30000), ("LIME", 30000), ("LIQUIDFERTILIZER", 12000), ("HERBICIDE", 12000)]
LOADS = [("SEEDS FERTILIZER LIME", (23.6, 26.8, -7.8, 1.2), (25.0, 3.9, -3.3), 400), ("LIQUIDFERTILIZER HERBICIDE", (22.8, 26.8, 1.8, 7.2), (22.8, 1.2, 4.4), 200)]
GROUND = (-20, -8.8, 27.5, 14); TESTS = {"testSide": ((22.8, 0, 1.0), (7.6, 5, 19))}
''')
P["comboStone"] = dict(modern=False, name="Old workshop and stores", price=193000, upkeep=42, size=(43, 11, 5.5), about="Workshop and supplies in one long stone barn, 37 x 11 m: a forge, two bays, a third for a spray booth, a supplies desk, racking for pallets and big bags, and bins and tanks along the side. New machines, pallets and bags can be delivered to it for 2.5% of their price." + ADSTEXT, plan=r'''
W_ = 10.66; LEFT = -17.99; F, HL = 5.5, 2.7; p = gableprof(11, 4.8, 38); f = 5.5; b.framex = [-15.6, -10.0, -4.2, 2.1, 8.95, 14.9]
shed(b, 37, 11, p, dict(front=[(-14.9, -10.9, 0, 4.4, "arch"), (-9.1, -5.1, 0, 4.4, "arch"), (-3.3, .7, 0, 4.4, "arch"), (3.9, 5.0, 0, 2.15, "door"), (6.2, 7.3, 1.2, 2.4, "win", 1), (10.1, 14.1, 0, 4.4, "arch"), (15.7, 16.8, 1.3, 2.5, "win", 1)], back=[(-17.4, -16.3, 1.5, 2.7, "win", 1), (.3, 1.5, 1.5, 2.7, "win", 1)], left=[(-.6, .6, 4.7, 6.0, "win", 1), (2, 3, 1.4, 2.5, "win", 1)], right=[(-.6, .6, 4.7, 6.0, "win", 1)]), **{**F_, "floor": "flag"}); roof(b, 37, p, "slate", sag=.16, gut="iron", gable=.12, trim="ashlar"); purlins(37, 11, p, "oak", 5)
[outlamp(x) for x in (-16.1, -10.0, -4.2, 3.4, 8.9, 15.0)]; signb("workshop", 5.1, 3.55, F + .08, 2.6); signb("stores", 16.25, 3.45, F + .08, 2.0)
forge(-18.0, -2.2); anvil(-15.7, -1.8) if 0 else anvil(-16.0, -2.0); solid(b.box, "oak", (-17.7, .03, -4.9), (-16.0, .75, -4.0)); bench(-9.6, -4.55, 2.8, 0, "wood"); toolwall(-9.6, 1.35, -4.96, 2.4); chest(-7.6, -4.6)
upgrade("upLift", lambda: lift4(-7.1, -2.4, 3.0, 2.15), (-7.1, 1.2), lambda *q: painted(*q, grow=(.1, .1, .25, 1.45))); upgrade("upCrane", lambda: crane4(-15.6, -4.2, -4.74, 4.74, 4.25, .3, box=(-4.3, 5.05, -1), tons=6.5), (-10, -1.8)); upgrade("upMachiningShop", lambda: machines(-15.35, -4.55), (-13.3, -4.2), fenced()); upgrade("upDiagnosticBench", lambda: diagbench(-3.9, -4.5), (-2.0, -4.1), fenced()); upgrade("upPaintBooth", lambda: booth(-3.8, 1.2, -3.1, 5.0, 4.35, (-2.2, -1.2)), (-1.3, 1), painted)
def weldsolid():
    n = len(SOLID)
    with b.at(-17.55, 0, 4.5, 90): welder(0, 0)
    SOLID[n:] = [((p0[2] - 17.55, p0[1], 4.5 - p1[0]), (p1[2] - 17.55, p1[1], 4.5 - p0[0])) if i in (0, 2, 3) else (p0, p1) for i, (p0, p1) in enumerate(SOLID[n:])]
upgrade("upWeldingStation", weldsolid, (-16.4, 3.0), fenced("front left"))
for x in (3.2, 8.8): b.box("oak", (x - .1, 2.6, -5), (x + .1, 2.8, 5)); [solid(b.box, "oak", (x - .1, .03, z - .08), (x + .1, 2.7, z + .08)) for z in (-1.6, -.2, 1.2, 4.6)]
def store():
    [[solid(b.box, "boards", (x - .05, .03, u), (x + .05, 1.3, v)) for u, v in ((-5, -2.5), (-1.9, -1.68)) + (((-2.5, -1.9),) if x < 5 else ())] and None or b.box("oak", (x - .08, 1.3, -5), (x + .08, 1.38, -1.6)) or None for x in (3.2, 8.8)]; signb("parts", 8.92, 2.72, -3.3, 1.5, 90); signb("parts", 3.08, 2.72, -3.3, 1.5, -90)
upgrade("upPartsStorage", store, (6, -2.6), painted)
part(3.15, 3.25, 1.2, 5, 1.1, "boards"); b.box("oak", (3.12, 1.1, 1.2), (3.28, 1.18, 5)); counter(8.8, 2.9, 3.0, 90); signb("counter", 8.92, 2.72, 2.9, 1.4, 90); part(4.9, 8.75, -.25, -.15, 2.6, "boards"); b.box("oak", (3.2, 2.6, -.3), (8.8, 2.8, -.1))
[solid(b.box, "oak", (3.13, .03, z - .4), (3.33, 1.9, z + .4)) or terminal(3.12, 1.45, z, -90) for z in (1.8, 4.1)]; solid(b.box, "oak", (8.7, .03, 4.65), (8.9, 1.9, 5.0)); terminal(8.91, 1.45, 4.85, 90); solid(b.box, "oak", (8.7, .03, -2.5), (8.9, 1.9, -1.9)); terminal(8.91, 1.45, -2.2, 90)
racking(9.45, -4.5, 2, 0, lev=2, h=1.85, wood=True, last=1.5); racking(17.5, 4.8, 3, 90, lev=2, h=1.85, wood=True, last=1.5)
group(1); [highbay(x, 5.4, 0, 250) for x in (-13.4, -7.1)]; highbay(2.2, 4.1, -.5, 160); group(2); [highbay(6.0, 3.0, z, 120) for z in (2.4, -2.4)]; group(2.5); [highbay(x, 4.1, 0, 210) for x in (11.5, 15.9)]
yardbase(18.5, 25.7, -6.8, 6.2); yardbase(21.5, 25.7, 6.2, 9.9); SIDE = ((-5.2, "seed"), (-2.6, "fert"), (0, "lime")); [silo(20.25, z, 7.0, 1.15, "galvo", n, 90, 2.2) for z, n in SIDE]; [auger(20.25, z, 90, 3.6, 4.4) for z, n in SIDE]; bund(19.0, 21.5, 1.4, 5.9); [(tankv(20.25, z, 3.0, .92, m, None, 90), signb(n, 20.25 + .99, 2.0, z, 1.3, 90)) for z, m, n in ((2.7, "green", "liquid"), (4.65, "pale", "herb"))]; grid(22.0, 24.8, 6.6, 9.4)
FURN = [("computerDesk", 4.0, 2.3, 90), ("officeChair", 4.9, 2.3, -90), ("keyCabinet", 6.1, -.12, 0), ("bookcase", 7.7, .15, 0), ("adsShelfOak", 4.65, -4.52, 0), ("adsShelfOak", 7.35, -4.52, 0), ("adsShelfOak", 7.1, -.75, 180), ("extinguisher", 1.7, 4.9, 180, 1.0)]
ZONES.update(workshop=(2.75, 1.8), sales=(2.75, 4.1), storage=(9.3, 4.85), delivery=(9.3, -2.2)); BAYS = (-15.4, -4.0, 1.1, 5.0); DELIVERY = (-14.9, 14.1); BRINGS = "all"; STAND = (8.0, 2.9, 90)
SWITCHES = [("the workshop", -10.5, 4.95), ("the desk and the parts", 5.35, 4.95), ("the stores", 9.7, 4.95)]; ROOMS = []
STORE = dict(trigger=(9.8, 14.7, -2.8, 4.9), spawn=(14.9, 19.1, 7.2, 9.0), capacity=36, fills=FILLS); GRID = (22.0, 24.8, 6.6, 9.4); BINS = [("SEEDS", 14000), ("FERTILIZER", 18000), ("LIME", 18000), ("LIQUIDFERTILIZER", 8000), ("HERBICIDE", 8000)]
LOADS = [("SEEDS FERTILIZER LIME", (22.5, 25.9, -6.6, 1.2), (23.85, 3.7, -2.6), 300), ("LIQUIDFERTILIZER HERBICIDE", (21.7, 25.9, 1.6, 6.0), (21.7, 1.2, 3.7), 150)]
GROUND = (-19.5, -7, 26.5, 11.5); TESTS = {"testSide": ((22.1, 0, 1.5), (7.2, 5, 16.6))}
''')
# the warehouses: the cage of the parts store comes with the upgrade in ADS
q = P["warehouseModern"]["plan"]; a = 'cage(4.5, 11.7, 1.9, 2.6, (5.2, 6.6)); cage(0, 10.3, 0, 2.6, None, 90, (4.4, 1.9)); signb("parts", 8.6, 2.85, 1.95, 3.0)'; assert a in q
P["warehouseModern"]["plan"] = q.replace(a, 'upgrade("upPartsStorage", lambda: [cage(4.5, 11.7, 1.9, 2.6, (5.2, 6.6)), cage(0, 10.3, 0, 2.6, None, 90, (4.4, 1.9)), signb("parts", 8.6, 2.85, 1.95, 3.0), shelf(6.6, .9, 1.9, 180) if 0 else shelf(9.6, 1.4, 1.9, 180)], (7.5, -.6), painted)')
q = P["warehouseStone"]["plan"]; a = 'signb("parts", 6.7, 2.55, -4.44, 2.2)'; assert a in q
P["warehouseStone"]["plan"] = q.replace(a, 'upgrade("upPartsStorage", lambda: [signb("parts", 4.0, 2.62, -2.3, 1.6, -90), solid(b.box, "boards", (4.35, .03, -1.3), (7.2, 1.3, -1.2)), b.box("oak", (4.35, 1.3, -1.33), (7.2, 1.38, -1.17)), shelf(5.7, -.95, 1.7, 0, "wood")], (6.3, -2.3), painted)')

# ---------- the satellite office, both styles ----------
OFFICE = r'''
def innerdoor(n, x0, x1, z0, z1, into, m="oak", trim="oak", h=2.05, top=2.62):
    """A swinging door in an inner wall along z, hinged at its front end (z1); into: 1 opens to the right, -1 to the left."""
    x = (x0 + x1) / 2; b.box("wallw", (x0, h + .04, z0), (x1, top, z1)); SOLID.append(((x0, h + .04, z0), (x1, top, z1)))
    for a, c, y0, y1 in ((z0 - .05, z0 + .03, .03, h + .09), (z1 - .03, z1 + .05, .03, h + .09), (z0 + .03, z1 - .03, h, h + .09)): b.box("frame" if MOD and n != "Toilet" else trim, (x0 - .015, y0, a), (x1 + .015, y1, c))
    o = z1 - .06; e = z0 + .04; t = .022
    def leaf():
        b.box(m, (x - t, .045, e), (x + t, h - .015, o + .02))
        for g in (-1, 1): [b.box(m, *[(min(p, q), y0, a), (max(p, q), y1, c)]) for p, q in ((x + g * t, x + g * (t + .012)),) for a, c, y0, y1 in ((e, e + .1, .045, h - .015), (o - .08, o + .02, .045, h - .015), (e + .1, o - .08, .045, .22), (e + .1, o - .08, .95, 1.07), (e + .1, o - .08, h - .14, h - .015))]; p, q = sorted((x + g * (t + .012), x + g * (t + .06))); b.box("chrome" if MOD else "iron", (p, 1.0, e + .04), (q, 1.02, e + .15))
    def glazed():
        """Oak with six clear panes in the stone offices, one large pane in a dark frame in the modern ones."""
        lo, hi, z0_, z1_ = .045, h - .015, e, o + .02; B = lambda m_, p, q, y0, y1, d: b.box(m_, (x - d, y0, p), (x + d, y1, q)); w_, r0, r1 = (.07, .2, hi - .07) if MOD else (.1, .27, hi - .115)
        fr = "frame" if MOD else m; B(fr, z0_, z0_ + w_, lo, hi, t); B(fr, z1_ - w_, z1_, lo, hi, t); B(fr, z0_ + w_, z1_ - w_, lo, r0, t - .001); B(fr, z0_ + w_, z1_ - w_, r1, hi, t - .001); B("glass", z0_ + w_ - .01, z1_ - w_ + .01, r0 - .01, r1 + .01, .004)
        if not MOD:
            c = (z0_ + z1_) / 2; B(fr, c - .0125, c + .0125, r0, r1, .016); [B(fr, z0_ + w_, z1_ - w_, r0 + (r1 - r0) * i / 3 - .0125, r0 + (r1 - r0) * i / 3 + .0125, .0155) for i in (1, 2)]
        for g in (-1, 1):
            box = lambda m_, d0, d1, y0, y1, p, q: b.box(m_, (min(x + g * d0, x + g * d1), y0, p), (max(x + g * d0, x + g * d1), y1, q))
            if MOD: box("galv", .05, .072, .8, 1.45, z0_ + .1, z0_ + .128); [box("galv", t, .055, y, y + .02, z0_ + .035, z0_ + .128) for y in (.9, 1.33)]
            else: k = z0_ + .055; box("iron", t, t + .008, .93, 1.13, k - .022, k + .022); box("iron", t + .008, t + .045, 1.04, 1.056, k - .008, k + .008); box("iron", t + .032, t + .047, 1.04, 1.056, k - .008, k + .11)
    taken("door" + n, (x, 0, o), leaf if n == "Toilet" else glazed, ((x - t, .05, e), (x + t, h - .02, o)), ("rotation", -88 * into))
def wallz(x0, x1, z0, z1, gaps, h):
    """An inner wall along z with gaps for doors."""
    a = z0
    for p, q in sorted(gaps) + [(z1, z1)]:
        if p - a > .01: part(x0, x1, a, p, h)
        a = q
def logoface(x, y, z, s): return '    <yardLogo root="itemRoot">\n' + "".join(f'        <face shape="{a}" show="{c}" translation="{x} {y} {z}" rotation="0 0 0" scale="{s} {s} 1"/>\n' for a, c in (("generic", "generic"), ("logo", "player"))) + '    </yardLogo>\n'
def ceilinglamp(x, y, z): b.cyl("white", (x, y - .03, z), (x, y, z), .13, 16); b.cyl("lamp", (x, y - .07, z), (x, y - .03, z), .11, 16, .12); b.light(x, y - .15, z)
'''

# ---------- 0.3.18.0: better bulbs, wheelie bins, a wood stack and flowers ----------
OFFICE += r'''
import random as _random
def bulb(x, y, z, r=.05):
    "A round glass bulb hanging from a brass cap; y is its middle."
    b.cyl("cap", (x, y + r * .8, z), (x, y + r * 1.9, z), r * .46, 10); n, k = 12, 7; T = [math.pi * (.13 + .87 * i / k) for i in range(k + 1)]
    b.solid = True
    for i in range(k):
        for a in range(n):
            f = lambda t, q: (x + r * math.sin(t) * math.cos(q * 2 * math.pi / n), y + r * math.cos(t) * (1.12 if t < 1.5 else 1), z + r * math.sin(t) * math.sin(q * 2 * math.pi / n)); P = [f(T[i], a), f(T[i], a + 1), f(T[i + 1], a + 1), f(T[i + 1], a)]; b.poly("lamp", P if i < k - 1 else P[:3])
    b.solid = False
def pendant(x, z, top=2.8, y=2.28, m="iron"):
    "An enamelled shade on a flex with the bulb showing under it."
    b.cyl("iron", (x, y + .14, z), (x, top, z), .008, 6); b.cyl(m, (x, y, z), (x, y + .11, z), .19, 24, .07); b.cyl(m, (x, y + .11, z), (x, y + .17, z), .07, 16, .03); bulb(x, y - .015, z, .055); b.light(x, y - .12, z)
def wheelie(x, z, m="binGreen", t=0):
    "A 240 litre wheelie bin, its front to +z."
    def ring(y, w, d0, d1): return [(-w, y, -d0), (w, y, -d0), (w, y, d1), (-w, y, d1)]
    def skin(m_, A_, C):
        b.solid = True; [b.poly(m_, [A_[(i + 1) % 4], A_[i], C[i], C[(i + 1) % 4]]) for i in range(4)]; b.poly(m_, C[::-1]); b.poly(m_, A_); b.solid = False
    with b.at(x, 0, z, t):
        skin(m, ring(.07, .215, .20, .21), ring(.93, .275, .30, .30)); b.box(m, (-.295, .90, -.325), (.295, .955, .325))
        for u in (-.13, 0, .13): b.prism(m, [(u - .012, .16, .215), (u + .012, .16, .215), (u + .012, .84, .292), (u - .012, .84, .292)], (0, 0, .012))
        side = [(-.345, .96), (.345, .955), (.36, .985), (.30, 1.01), (.08, 1.055), (-.12, 1.06), (-.30, 1.02), (-.345, 1.0)]; b.prism("binLid", [(-.305, y, d) for d, y in side], (.61, 0, 0)); b.prism("binLid", [(-.2, y + .012, d * .82) for d, y in side[2:7]] + [(-.2, .99, -.24), (-.2, .99, .28)], (.4, 0, 0))
        b.cyl("binLid", (-.23, .985, -.365), (.23, .985, -.365), .016, 8); [b.box(m, (u - .02, .93, -.385), (u + .02, 1.0, -.30)) for u in (-.24, .24)]; b.box("binLid", (-.10, .965, .335), (.10, .985, .385))
        b.cyl("tyre", (-.285, .105, -.235), (-.225, .105, -.235), .105, 18); b.cyl("tyre", (.225, .105, -.235), (.285, .105, -.235), .105, 18); [b.cyl("galv", (g * .286, .105, -.235), (g * .292, .105, -.235), .045, 12) for g in (-1, 1)]; b.cyl("galv", (-.23, .105, -.235), (.23, .105, -.235), .014, 6); b.box(m, (-.2, 0, .12), (.2, .08, .20))
def woodstack(x0, x1, z0, z1, h):
    "Split firewood against the wall between two posts, under a few boards: round logs, halves and quarters, no two alike."
    R = _random.Random(18); mid = (z0 + z1) / 2; b.box("dark", (x0 + .05, .1, z0 + .06), (x1 - .05, h - .07, mid + .03))
    for z in (z0 + .1, z1 - .12): b.box("oak", (x0 - .02, 0, z - .045), (x1 + .02, .09, z + .045))
    for x in (x0 - .03, x1 + .03): [b.box("oak", (x - .035, 0, z - .035), (x + .035, h + .12 - (z > mid) * .05, z + .035)) for z in (z0 + .08, z1 - .09)]
    y, row = .09, 0
    def log(cx, cy, r, kind, a):
        n = 11; L0, L1 = z0 + R.uniform(0, .05), z1 + R.uniform(-.045, .035); dx, dy = R.uniform(-.012, .012), R.uniform(-.008, .008); wob = [1 + R.uniform(-.07, .07) for _ in range(n)]
        arc = {0: 2 * math.pi, 1: math.pi, 2: math.pi / 2}[kind]; o = {0: (0, 0), 1: (-.42 * r * math.cos(a + arc / 2), -.42 * r * math.sin(a + arc / 2)), 2: (-.62 * r * math.cos(a + arc / 2), -.62 * r * math.sin(a + arc / 2))}[kind]; m_ = n if kind == 0 else 7 if kind == 1 else 5
        E = [(r * wob[i] * math.cos(a + arc * i / (m_ if kind == 0 else m_ - 1)), r * wob[i] * math.sin(a + arc * i / (m_ if kind == 0 else m_ - 1))) for i in range(m_)] + ([(0, 0)] if kind == 2 else []); P = lambda q, z: (cx + o[0] + q[0] + (dx if z > mid else 0), cy + o[1] + q[1] + (dy if z > mid else 0), z); k = .46 / (r * 1.08)
        b.solid = True; b.poly("logEnd", [P(q, L1) for q in E], [(.5 + q[0] * k, .5 + q[1] * k) for q in E]); u = 0
        for i in range(len(E)):
            q, w = E[i], E[(i + 1) % len(E)]; d = math.dist(q, w); flat = kind and i >= m_ - 1; b.poly("splitWood" if flat else "bark", [P(q, L1), P(q, L0), P(w, L0), P(w, L1)], [(v_ * 1.6, t_ * 1.6) for v_, t_ in ((0, u), (L1 - L0, u), (L1 - L0, u + d), (0, u + d))]); u += d
        b.solid = False
    while y < h - .13:
        H = R.uniform(.125, .155); x = x0 + .01 + (row % 2) * .05
        while x < x1 - .07:
            r = R.uniform(.058, .082); kind = R.choice((0, 0, 1, 2, 2, 1)); r2 = r * (1, 1.22, 1.5)[kind]; w = 2 * r * (1, 1.05, 1.02)[kind]
            if x + w > x1 + .02: break
            log(x + w / 2, y + H / 2 + R.uniform(-.008, .012), r2, kind, R.uniform(0, 6.28) if kind != 1 else R.choice((0, 3.14)) + R.uniform(-.35, .35)); x += w * .97
        y += H * .93; row += 1
    for i in range(3): b.prism("boards", [(x0 - .12, h + .1 - i * .035, z0 - .0 + i * .19), (x0 - .12, h + .1 - i * .035 - .04, z0 + .22 + i * .19), (x0 - .12, h + .125 - i * .035 - .04, z0 + .22 + i * .19), (x0 - .12, h + .125 - i * .035, z0 + i * .19)], (x1 - x0 + .24, 0, 0))
def flowers(x, z, half=.95, deep=.24, y=.52):
    "Plants in a trough: soil, tufts of leaves and blossoms on stems, trailing over the front."
    R = _random.Random(7); b.box("soil", (x - half - .07, y - .2, z - deep - .03), (x + half + .07, y, z + deep + .03)); [b.cyl("soil", (x + R.uniform(-half, half), y - .03, z + R.uniform(-deep, deep)), (x + R.uniform(-half, half), y + .025, z), .05, 6, .02) for _ in range(0)]
    def leaf(p, a, l, w, up, m):
        c, s_ = math.cos(a), math.sin(a); q = lambda f, g, h: (p[0] + c * f - s_ * g, p[1] + h, p[2] + s_ * f + c * g); [b.poly(m, [q(0, 0, 0), q(l * .5, g * w, up * .8), q(l, 0, up)][::g]) for g in (1, -1)]
    def blossom(p, r, m, tilt):
        a0 = R.uniform(0, 6.28); T = [a0 + i * math.pi / 5 for i in range(10)]; f = lambda t, rr, h: (p[0] + rr * math.cos(t), p[1] + h + rr * math.sin(t) * tilt * -.0, p[2] + rr * math.sin(t))
        for i in range(5): b.poly(m, [p, f(T[2 * i] - .1, r * .75, .008), f(T[2 * i] + .31, r, .012), f(T[2 * i] + .72, r * .75, .008)])
        b.cyl("sunny" if m != "sunny" else "soil", (p[0], p[1] + .002, p[2]), (p[0], p[1] + .010, p[2]), r * .24, 7, r * .14)
    n = round(half * 2 / .145)
    for row in range(3):
        for i in range(n):
            p = (x - half + (i + .5 + (row % 2) * .35) * 2 * half / (n + .5) + R.uniform(-.02, .02), y, z + (-deep * .7, 0, deep * .75)[row] + R.uniform(-.02, .02)); tall = (.34, .24, .15)[row] * R.uniform(.85, 1.15); m = ("violet", "pink", "cream", "sunny", "pink")[(i * 2 + row) % 5] if row < 2 else ("cream", "pink", "violet")[i % 3]
            for k in range(13): leaf((p[0], p[1] + R.uniform(0, tall * .55), p[2]), R.uniform(0, 6.28), R.uniform(.07, .13), R.uniform(.012, .026), R.uniform(.02, .10), "leaf" if k % 3 else "leafd")
            for k in range((3, 4, 5)[row]):
                a, d = R.uniform(0, 6.28), R.uniform(.015, .075); t_ = tall * R.uniform(.75, 1.05); q = (p[0] + d * math.cos(a), p[1] + t_, p[2] + d * math.sin(a) + (.03 if row == 2 else 0)); b.beam("leafd", (p[0], p[1], p[2]), q, .006); blossom(q, R.uniform(.026, .038), m, 0)
            if row == 2 and i % 2 == 0:                     # trails over the rim
                for k in range(7): leaf((p[0] + R.uniform(-.05, .05), y + .09 - k * .045, z + deep + .115 + R.uniform(0, .02)), R.uniform(0, 3.14), .07, .02, -.03, "leaf")
'''
P["satelliteModern"] = dict(modern=True, name="Modern satellite office", price=62000, upkeep=12, size=(12, 7, 3.5), about="A small site office, 12 x 7 m, for a second yard or a far corner of the farm: an office with two desks and a sitting area, a kitchen, a locker room and a toilet. Customise: with its furniture or empty, and the colours of the cladding and the base of the walls.", plan=OFFICE + r'''
F, HL = 3.5, 2.6; p = gableprof(7, 3.1, 12.5); shed(b, 12, 7, p, dict(front=[(-5, -2.6, .85, 2.3, "win", 1), (-.9, .2, 0, 2.3, "door"), (1.05, 2.02, .85, 2.3, "win", 1), (2.72, 5.2, .85, 2.3, "win", 1)], back=[(-4.6, -2.2, .85, 2.3, "win", 1), (4.4, 5.0, 1.5, 2.3, "win", 1)], left=[(-1.2, 1.2, .85, 2.3, "win", 1)], right=[(.6, 2.4, .85, 2.3, "win", 1)]), bh=.85, frames=False, **{**M_, "floor": "floorw", "inner": "wallw"}); roof(b, 12, p)
[b.box("wallw", *q) for q in (((-5.72, .03, 3.18), (-.95, .85, 3.21)), ((.25, .03, 3.18), (5.72, .85, 3.21)), ((-5.72, .03, -3.21), (5.72, .85, -3.18)), ((-5.71, .03, -3.2), (-5.68, .85, 3.2)), ((5.68, .03, -3.2), (5.71, .85, 3.2)))]
solid(b.box, "larch", (-1.7, 2.45, 3.5), (1.0, 2.88, 5.0)); b.box("frame", (-1.76, 2.88, 3.5), (1.06, 2.96, 5.06)); [solid(b.box, "galv", (x - .05, 0, 4.85), (x + .05, 2.45, 4.95)) for x in (-1.6, .9)]; b.box("concrete", (-2, -.1, 3.5), (1.3, .034, 5.2)); signb("office", -.12, 2.665, 5.04, 1.75); b.box("anth", (-1.55, 2.49, 5.0), (-1.19, 2.85, 5.02)); LOGO = (-1.37, 2.67, 5.026, .33); MORE = logoface(*LOGO)
b.box("concrete", (-6.01, -.31, -3.51), (6.01, .012, 3.51)); [outlamp(x) for x in (-3.8, 3.96)]; group(3); strip(-.35, 2.43, 4.2, .9); solid(outsidebits, -5.4, 1.2, 3.53, only=("steelg",)); solid(b.box, "pale", (4.1, .3, -3.95), (4.9, .95, -3.5)); b.box("dark", (4.18, .38, -3.955), (4.62, .87, -3.95))
def seat(): b.box("wood", (2.2, .42, 4.0), (3.8, .48, 4.45)); [b.box("wood", (x, .0, 4.0), (x + .08, .42, 4.4)) for x in (2.3, 3.6)]
solid(seat); solid(wheelie, 5.25, 3.95, "binGreen"); solid(wheelie, 5.95, 3.95, "binGrey")
wallz(2.3, 2.42, -3.2, 3.2, [(1.9, 2.8), (-1.4, -.5)], 2.62); part(2.42, 5.7, -.1, .02, 2.62); wallz(3.9, 4.02, -3.2, -.1, [(-1.3, -.5)], 2.62); innerdoor("Kitchen", 2.3, 2.42, 1.9, 2.8, 1); innerdoor("Lockers", 2.3, 2.42, -1.4, -.5, 1); innerdoor("Toilet", 3.9, 4.02, -1.3, -.5, 1)
solid(b.box, "white", (-5.7, 2.62, -3.2), (5.7, 2.66, 3.2)); group(1); [strip(x, 2.6, z, 1.3) for x, z in ((-3.8, -1.2), (-.6, -1.2), (-3.8, 1.5), (0, 1.5))]; group(2); strip(4.1, 2.6, 1.6, 1.3); group(2.5); strip(3.1, 2.6, -1.6, .9); group(2.6); strip(4.9, 2.6, -1.6, .9)
AUTO = [(2.5, 2.36, 3.96, -3.3, -.04, 2.7), (2.6, 3.96, 5.8, -3.3, -.04, 2.7)]; FORSHOW = ("coatStand",)
FURN = [("financeDesk", -4.0, -2.65, 0), ("officeChair", -4.0, -1.75, 180), ("computerDesk", -.9, -2.65, 0), ("officeChair", -.9, -1.75, 180), ("jobBoard", 1.15, -3.17, 0), ("sofaTwo", -5.1, .9, 90), ("coffeeTable", -3.9, .9, 90), ("plant", -5.2, 2.7, 0), ("wallTv", 2.29, .6, -90), ("printer", 1.95, .6, -90), ("coatStand", -5.3, -.7, 90), ("waterCooler", 2.05, -2.85, -90), ("wasteBin", -2.45, -2.5, 0), ("wallClock", -1.75, 3.17, 180), ("extinguisher", 1.3, 3.05, 180), ("diningTable", 4.35, 2.2, 0), ("diningChair", 4.0, 1.65, 0), ("diningChair", 4.7, 1.65, 0), ("diningChair", 4.0, 2.78, 180), ("diningChair", 4.7, 2.78, 180), ("kitchenDrawers", 2.9, .4, 0), ("butlerSink", 3.85, .4, 0), ("fridgeCream", 5.3, .42, 0), ("firstAid", 4.6, .03, 0), ("toiletPan", 5.0, -2.8, 0), ("washbasin", 5.4, -1.3, -90), ("lockers", 3.1, -2.9, 0)]
SWITCHES = [("office lights", .72, 3.2), ("kitchen lights", 2.42, 1.3)]; GROUND = (-7, -4.8, 7, 6.2)
''')
P["satelliteStone"] = dict(modern=False, name="Stone satellite office", price=44000, upkeep=9, size=(10, 6, 3), about="A small site office in an old stone cottage, 10 x 6 m, for a second yard or a far corner of the farm: an office with two desks, a kitchen, a locker room and a toilet under oak beams and a slate roof. Customise: with its furniture or empty.", plan=OFFICE + r'''
F, HL = 3, 1.8; p = gableprof(6, 2.9, 38); shed(b, 10, 6, p, dict(front=[(-3.9, -2.7, .9, 2.1, "win", 1), (-.55, .55, 0, 2.15, "door"), (2.7, 3.9, .9, 2.1, "win", 1)], back=[(-3.2, -2.0, .9, 2.1, "win", 1)], left=[(-.6, .6, .9, 2.1, "win", 1)], right=[]), frames=False, **{**F_, "floor": "flag"}); roof(b, 10, p, "slate", sag=.05, gut="iron", gable=.12, trim="ashlar"); chimney(b, 4.5, 3.5, 6.6)
[b.box("wallw", *q) for q in (((4.46, .03, -2.5), (4.5, 2.8, 2.5)), ((-4.5, .03, -2.5), (-3.2, 2.8, -2.47)), ((-2.0, .03, -2.5), (4.5, 2.8, -2.47)), ((-3.2, .03, -2.5), (-2.0, .9, -2.47)), ((-3.2, 2.1, -2.5), (-2.0, 2.8, -2.47)))]
b.prism("slate", [(-1, 2.55, 4.0), (1, 2.55, 4.0), (1, 2.95, 3.0), (-1, 2.95, 3.0)], (0, .06, 0)); [b.beam("oak", (g * .8, 1.9, 3.0), (g * .8, 2.5, 3.8), .1) for g in (-1, 1)]; [outlamp(x) for x in (-1.1, 1.1)]; signb("office", -1.75, 2.5, 3.06, 1.2); b.box("iron", (1.58, 1.33, 3.0), (2.12, 1.87, 3.05)); LOGO = (1.85, 1.6, 3.056, .48); MORE = logoface(*LOGO); solid(logs, b, -3.3, 3.7, 0, 3); solid(trough, b, 3.4, 3.8, 0, "ashlar")
wallz(1.5, 1.62, -2.5, 2.5, [(.5, 1.35), (-1.6, -.76)], 2.8); part(1.62, 4.5, -.7, -.58, 2.8); wallz(3.2, 3.32, -2.5, -.7, [(-1.5, -.76)], 2.8); innerdoor("Kitchen", 1.5, 1.62, .5, 1.35, 1, top=2.8); innerdoor("Lockers", 1.5, 1.62, -1.6, -.76, 1, top=2.8); innerdoor("Toilet", 3.2, 3.32, -1.5, -.76, 1, top=2.8)
[b.box("oak", (-4.5, 2.6, z - .1), (4.5, 2.82, z + .1)) for z in (-1.9, -.64, .65, 1.9)]; solid(b.box, "wallw", (-4.5, 2.8, -2.5), (4.5, 2.84, 2.5))
def pendant(x, z): b.cyl("iron", (x, 2.35, z), (x, 2.8, z), .01, 6); b.cyl("iron", (x, 2.25, z), (x, 2.38, z), .17, 16, .05); b.cyl("lamp", (x, 2.22, z), (x, 2.26, z), .06, 10); b.light(x, 2.15, z)
group(1); [pendant(*q) for q in ((-2.8, 0), (.2, 0))]; group(2); pendant(3.0, .9); group(2.5); ceilinglamp(2.4, 2.8, -1.4); ceilinglamp(3.9, 2.8, -1.4)
FURN = [("computerDesk", -2.7, -1.98, 0), ("officeChair", -2.7, -1.08, 180), ("jobBoard", -.65, -2.45, 0), ("bookcase", .72, -2.24, 0), ("sofaTwo", -1.7, 1.97, 180), ("financeDesk", -4.05, .82, 90), ("officeChair", -3.2, .82, -90), ("meetingChair", -.7, -2.1, 20), ("rug", -.95, -.05, 0), ("coffeeTable", -1.65, .85, 0), ("coatStand", -4.15, -.85, 90), ("plant", -4.1, 2.2, 0), ("wallClock", 1.49, -.12, -90), ("extinguisher", .85, 2.38, 180), ("diningTable", 3.1, 2.0, 0), ("diningChair", 2.85, 1.45, 0), ("diningChair", 3.4, 1.45, 0), ("butlerSink", 2.3, -.24, 0), ("rangeCooker", 3.35, -.2, 0), ("kitchenDresser", 4.18, 1.02, -90), ("lockers", 2.33, -2.2, 0), ("toiletPan", 3.6, -2.11, 0), ("washbasin", 4.18, -1.9, -90)]
SWITCHES = [("the office", 1.2, 2.5), ("the kitchen", 1.62, 1.9), ("the lockers and the toilet", 1.5, -2.05)]; GROUND = (-6, -4.3, 6, 5.4)
''')

# ---------- 0.3.18.0: the stone satellite office again, two metres longer, with room to walk into every room ----------
P["satelliteStoneLarge"] = dict(modern=False, name="Stone satellite office", price=48000, upkeep=10, size=(12, 6, 3), about="A small site office in an old stone cottage, 12 x 6 m, for a second yard or a far corner of the farm: an office with two desks, a kitchen, a cloak room and a toilet under oak beams and a slate roof. Lights in the cloak room and the toilet come on by themselves. Customise: with its furniture or empty.", plan=OFFICE + r'''
F, HL = 3, 1.8; p = gableprof(6, 2.9, 38); shed(b, 12, 6, p, dict(front=[(-4.9, -3.7, .9, 2.1, "win", 1), (-1.55, -.45, 0, 2.15, "door"), (2.4, 3.6, .9, 2.1, "win", 1)], back=[(-4.2, -3.0, .9, 2.1, "win", 1), (4.0, 4.6, 1.4, 2.1, "win", 1)], left=[(-.6, .6, .9, 2.1, "win", 1)], right=[(.1, 1.1, .9, 2.1, "win", 1)]), frames=False, **{**F_, "floor": "flag"}); roof(b, 12, p, "slate", sag=.05, gut="iron", gable=.12, trim="ashlar"); chimney(b, 5.5, 3.5, 6.6)
[b.box("wallw", *q) for q in (((5.46, .03, -2.5), (5.5, 2.8, .1)), ((5.46, .03, 1.1), (5.5, 2.8, 2.5)), ((5.46, .03, .1), (5.5, .9, 1.1)), ((5.46, 2.1, .1), (5.5, 2.8, 1.1)), ((-5.5, .03, -2.5), (-4.2, 2.8, -2.47)), ((-3.0, .03, -2.5), (4.0, 2.8, -2.47)), ((-4.2, .03, -2.5), (-3.0, .9, -2.47)), ((-4.2, 2.1, -2.5), (-3.0, 2.8, -2.47)), ((4.6, .03, -2.5), (5.5, 2.8, -2.47)), ((4.0, .03, -2.5), (4.6, 1.4, -2.47)), ((4.0, 2.1, -2.5), (4.6, 2.8, -2.47)))]
b.prism("slate", [(-2, 2.55, 4.0), (0, 2.55, 4.0), (0, 2.95, 3.0), (-2, 2.95, 3.0)], (0, .06, 0)); [b.beam("oak", (g * .8 - 1, 1.9, 3.0), (g * .8 - 1, 2.5, 3.8), .1) for g in (-1, 1)]; [outlamp(x) for x in (-2.1, .1)]; signb("office", -2.75, 2.5, 3.06, 1.2); b.box("iron", (.58, 1.33, 3.0), (1.12, 1.87, 3.05)); LOGO = (.85, 1.6, 3.056, .48); MORE = logoface(*LOGO); solid(woodstack, -5.2, -3.4, 3.03, 3.5, .78); solid(trough, b, 3.0, 3.4, 0, "ashlar"); flowers(3.0, 3.4)
wallz(.5, .62, -2.5, 2.5, [(.65, 1.6), (-1.55, -.6)], 2.8); part(.62, 5.5, -.5, -.38, 2.8); wallz(3.0, 3.12, -2.5, -.5, [(-1.55, -.6)], 2.8); innerdoor("Kitchen", .5, .62, .65, 1.6, 1, top=2.8); innerdoor("Lockers", .5, .62, -1.55, -.6, 1, top=2.8); innerdoor("Toilet", 3.0, 3.12, -1.55, -.6, 1, top=2.8)
[b.box("oak", (-5.5, 2.6, z - .1), (5.5, 2.82, z + .1)) for z in (-1.9, -.7, .65, 1.9)]; solid(b.box, "wallw", (-5.5, 2.8, -2.5), (5.5, 2.84, 2.5))
group(1); [pendant(*q) for q in ((-3.8, 0), (-.8, 0))]; group(2); [pendant(*q) for q in ((2.1, 1.1), (4.2, 1.1))]; group(2.5); ceilinglamp(1.8, 2.8, -1.25); group(2.6); ceilinglamp(4.3, 2.8, -1.25)
AUTO = [(2.5, .56, 3.06, -2.6, -.44, 2.8), (2.6, 3.06, 5.6, -2.6, -.44, 2.8)]; FORSHOW = ("coatStand",)
FURN = [("computerDesk", -3.7, -1.98, 0), ("officeChair", -3.7, -1.08, 180), ("jobBoard", -1.65, -2.45, 0), ("bookcase", -.28, -2.24, 0), ("sofaTwo", -2.7, 1.97, 180), ("financeDesk", -5.05, .62, 90), ("officeChair", -4.2, .62, -90), ("meetingChair", -1.7, -2.1, 20), ("rug", -1.95, -.05, 0), ("coffeeTable", -2.65, .85, 0), ("coatStand", -5.15, -.85, 90), ("plant", -5.05, 2.1, 0), ("wallClock", .49, -.12, -90), ("extinguisher", -.15, 2.38, 180), ("diningTable", 3.0, 2.0, 0), ("diningChair", 2.7, 1.45, 0), ("diningChair", 3.3, 1.45, 0), ("fridgeCream", 1.2, .0, 0), ("butlerSink", 2.25, -.04, 0), ("rangeCooker", 3.35, .0, 0), ("kitchenDrawers", 4.45, -.02, 0), ("kitchenDresser", 5.18, 1.78, -90), ("lockers", 1.8, -2.2, 0), ("toiletPan", 4.3, -2.11, 0), ("washbasin", 5.18, -1.3, -90)]
SWITCHES = [("office lights", .2, 2.5), ("kitchen lights", .62, 2.05)]; GROUND = (-7, -4.3, 7, 5.4)
''')
