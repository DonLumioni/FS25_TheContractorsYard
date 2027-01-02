"""Puts a frosted pane over the glass of every toilet window. Argument: an unpacked Contractors Yard folder (changed in place).
Nothing else in the models is touched: one shape and one material are added at the end of each building's visible parts."""
import sys, os, re, io, subprocess, struct, numpy as np
from PIL import Image
Y = os.path.abspath(sys.argv[1]) + "/"; T = "/tmp/fr/"; sys.path.insert(0, "/mnt/project-files/equipment-0.0.25.0-test/sources")
import shapes as S, sh
ROOMS = {"headOffice": [(-6.05, -3, -6.1, -1.62), (-3, .05, -6.1, -1.62)], "stoneFarmhouse": [(-9.5, -7.06, 1.74, 4.1)], "satelliteModern": [(3.96, 6.1, -3.6, -.04)], "satelliteStoneLarge": [(3.06, 6.1, -3.1, -.44)]}
def entries(p): return open(p, "rb").read()[:4], S.load(p)
def box(lo, hi):
    v, t = [], []
    for ax in range(3):
        u, w = [k for k in range(3) if k != ax]
        for s in (0, 1):
            n = [0, 0, 0]; n[ax] = 2 * s - 1; q = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)): c = [0, 0, 0]; c[ax] = (lo, hi)[s][ax]; c[u] = (lo, hi)[a][u]; c[w] = (lo, hi)[b][w]; q.append(c)
            if np.dot(np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])), n) < 0: q = q[::-1]
            k = len(v); v += [(c, n, (c[u] / .5, c[w] / .5)) for c in q]; t += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    return v, t
def texture():
    "Milky, not solid: about a third of the daylight comes through, and the fine grain breaks up what is behind."
    r = np.random.default_rng(5); n = 256; fine = (r.random((n, n)) - .5); a = sum(np.asarray(Image.fromarray((r.random((k, k)) * 255).astype("uint8")).resize((n, n), Image.BICUBIC), float) * w for k, w in ((128, .5), (64, .3), (12, .2))) / 255 - .5
    im = Image.fromarray((np.array((222, 230, 229)) * (1 + .07 * a)[:, :, None]).clip(0, 255).astype("uint8")); im.putalpha(Image.fromarray((255 * (.64 + .30 * fine + .25 * a)).clip(0, 255).astype("uint8"))); L = []; k = n
    while k >= 1: q = io.BytesIO(); im.resize((max(k, 4),) * 2, Image.LANCZOS).save(q, "DDS", pixel_format="DXT5"); L.append(q.getvalue()); k //= 2
    h = bytearray(L[0][:128]); g = lambda o: int.from_bytes(h[o:o + 4], "little")
    for o, v in ((8, g(8) | 0x20000), (28, len(L)), (108, g(108) | 0x400008)): h[o:o + 4] = v.to_bytes(4, "little")
    open(Y + "images/art/frostedGlass.dds", "wb").write(bytes(h) + b"".join(l[128:] for l in L))
def daylight(name, panes, node):
    "A soft light from each pane into the room, only by day. Under the pane's own shape, so no other part's place in the tree changes."
    out = ""
    for i, (lo, hi) in enumerate(panes):
        ax = int(np.argmin(np.subtract(hi, lo))); m = (np.add(lo, hi) / 2); x0, x1, z0, z1 = next(r for r in ROOMS[name] if r[0] <= m[0] <= r[1] and r[2] <= m[2] <= r[3]); d = (x0 + x1) / 2 - m[0] if ax == 0 else (z0 + z1) / 2 - m[2]
        s = 1 if d > 0 else -1; m[ax] += s * .10; yaw = {(0, 1): -90, (0, -1): 90, (2, 1): 180, (2, -1): 0}[ax, s]
        out += f'          <TransformGroup name="daylight{i + 1}" translation="{m[0]:.3f} {m[1]:.3f} {m[2]:.3f}" rotation="0 {yaw} 0" nodeId="{node + 2 * i}" minuteOfDayStart="450" minuteOfDayEnd="1080">\n            <Light name="daylightSpot{i + 1}" rotation="-15 0 0" clipDistance="25" nodeId="{node + 2 * i + 1}" type="spot" color="0.62 0.72 0.8" emitDiffuse="true" emitSpecular="false" range="4.5" coneAngle="150" dropOff="2"/>\n          </TransformGroup>\n'
    return out
if __name__ == "__main__":
    texture()
    for name, rooms in ((n, r) for n, r in ROOMS.items() if n in (sys.argv[2:] or ROOMS)):      # name the buildings to do, or none for all
        p = Y + f"i3d/{name}.i3d"; x = open(p, encoding="iso-8859-1").read(); assert "frostedGlass" not in x, "already done"
        sid = int(re.search(r'<TransformGroup name="visual".*?<Shape name="glass" shapeId="(\d+)"', x, re.S)[1]); head, es = entries(p + ".shapes")
        g = next(q for q in (sh.full(b) for _, b in es) if q.id == sid); c = sh.comps(g); V, TT, n, panes = [], [], 0, []
        for k in np.unique(c):
            P = g.P[g.idx[c == k].ravel()]; lo, hi = P.min(0), P.max(0); m = (lo + hi) / 2
            if not any(a <= m[0] <= b and q <= m[2] <= r for a, b, q, r in rooms) or np.sort(hi - lo)[0] > .05 or m[1] > 2.7: continue      # not the room upstairs
            ax = int(np.argmin(hi - lo)); edge = abs(m[ax]); lo, hi = lo.astype(float), hi.astype(float); print(name, "pane", lo.round(3), hi.round(3)); lo[ax] -= .006; hi[ax] += .006
            panes.append((lo.copy(), hi.copy())); v, t = box(lo, hi); TT += [tuple(i + len(V) for i in q) for q in t]; V += v; n += 1
        assert n == len(rooms), (name, n)
        J = lambda t: " ".join(f"{q:.5f}" for q in t); tmp = f"frost_{name}"
        open(T + f"i3d/{tmp}.i3d", "w").write(f'<?xml version="1.0" encoding="utf-8"?>\n<i3D name="{tmp}" version="1.6">\n<Files></Files>\n<Materials><Material name="m" materialId="1" diffuseColor="1 1 1 1"/></Materials>\n<Shapes>\n<IndexedTriangleSet name="frostedGlass" shapeId="1" bvCenter="0 0 0" bvRadius="20"><Vertices count="{len(V)}" normal="true" uv0="true">' + "".join(f'<v p="{J(a)}" n="{J(b)}" t0="{J(d)}"/>' for a, b, d in V) + f'</Vertices><Triangles count="{len(TT)}">' + "".join(f'<t vi="{a} {b} {d}"/>' for a, b, d in TT) + f'</Triangles><Subsets count="1"><Subset firstVertex="0" numVertices="{len(V)}" firstIndex="0" numIndices="{3 * len(TT)}"/></Subsets></IndexedTriangleSet>\n</Shapes>\n<Scene><Shape name="frostedGlass" nodeId="1" shapeId="1" materialIds="1"/></Scene>\n</i3D>\n')
        print(subprocess.run(["bash", "/mnt/project-files/tools/convert_here.sh", T, tmp], capture_output=True, text=True).stdout.strip())
        _, e2 = entries(T + f"i3d/{tmp}.i3d.shapes"); new = sh.full(e2[0][1]); nid = max(sh.parse(b).id for _, b in es) + 1
        b, _ = sh.subset(new, "frostedGlass", nid, np.ones(len(new.idx), bool)); sh.save(p + ".shapes", head, es + [(e2[0][0], b)])
        fid, mid, node = (max(map(int, re.findall(k + r'="(\d+)"', x))) + 1 for k in ("fileId", "materialId", "nodeId"))
        x = x.replace("  </Files>", f'    <File fileId="{fid}" filename="../images/art/frostedGlass.dds"/>\n  </Files>', 1)
        x = x.replace("  </Materials>", f'    <Material name="frostedGlassMat" materialId="{mid}" specularColor="0.35 1 0" alphaBlending="true">\n      <Texture fileId="{fid}"/>\n    </Material>\n  </Materials>', 1)
        i = x.index('<TransformGroup name="visual"'); i = x.index("      </TransformGroup>", i); x = x[:i] + f'        <Shape name="frostedGlass" shapeId="{nid}" nodeId="{node}" castsShadows="false" receiveShadows="true" materialIds="{mid}">\n' + daylight(name, panes, node + 1) + "        </Shape>\n" + x[i:]
        open(p, "w", encoding="iso-8859-1").write(x)
