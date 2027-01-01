"""Looks for flicker: faces of two parts that lie in the same plane, look the same way and overlap. Argument: text models."""
import sys, numpy as np, xml.dom.minidom as md; from collections import defaultdict
def clip(P, Q):
    """Area shared by two triangles on a plane."""
    out = [tuple(p) for p in P]
    for i in range(3):
        a, b = Q[i], Q[(i + 1) % 3]; side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]); new = []
        for p, q in zip(out, out[1:] + out[:1]):
            u, v = side(p), side(q)
            if u >= 0: new.append(p)
            if (u >= 0) != (v >= 0): t = u / (u - v); new.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        out = new
        if len(out) < 3: return 0, None
    A = np.array(out); return abs(np.dot(A[:, 0], np.roll(A[:, 1], -1)) - np.dot(A[:, 1], np.roll(A[:, 0], -1))) / 2, A.mean(0)
def scan(path, gap=.00025, least=.0008):
    d = md.parse(path); SH = {}; T = []
    for s in d.getElementsByTagName("IndexedTriangleSet"): SH[s.getAttribute("shapeId")] = (np.array([[float(q) for q in v.getAttribute("p").split()] for v in s.getElementsByTagName("v")]), np.array([[int(q) for q in t.getAttribute("vi").split()] for t in s.getElementsByTagName("t")]))
    def walk(n, o):
        if n.nodeType != 1 or n.getAttribute("nonRenderable") or n.getAttribute("name").startswith("glow"): return
        o = o + np.array([float(v) for v in (n.getAttribute("translation") or "0 0 0").split()])
        if n.getAttribute("shapeId"): V, I = SH[n.getAttribute("shapeId")]; [T.append((n.getAttribute("name"), V[t] + o)) for t in I]
        for k in n.childNodes: walk(k, o)
    for k in d.getElementsByTagName("Scene")[0].childNodes: walk(k, np.zeros(3))
    B = defaultdict(list)
    for i, (n, P) in enumerate(T):
        c = np.cross(P[1] - P[0], P[2] - P[0]); l = np.linalg.norm(c)
        if l < 1e-7: continue
        c /= l; k = tuple(np.round(c, 2) + 0.); B[k].append((float(c @ P[0]), i, c))
    found = defaultdict(lambda: [0, None])
    for k, L in B.items():
        L.sort(key=lambda q: q[0]); c = L[0][2]; ax = int(np.abs(c).argmax()); u, v = [a for a in range(3) if a != ax]; D = np.array([q[0] for q in L]); Q2 = np.array([T[q[1]][1][:, [u, v]] for q in L]); lo, hi = Q2.min(1), Q2.max(1)
        for a in range(len(L)):
            e = np.searchsorted(D, D[a] + gap, "right")
            if e <= a + 1: continue
            J = np.arange(a + 1, e); J = J[((lo[J] < hi[a] - 1e-4) & (hi[J] > lo[a] + 1e-4)).all(1)]
            for b in J:
                na, nb = T[L[a][1]][0], T[L[b][1]][0]
                if na == nb and False: continue
                P, Q = Q2[a], Q2[b]
                f = lambda R: R if (R[1] - R[0])[0] * (R[2] - R[0])[1] - (R[1] - R[0])[1] * (R[2] - R[0])[0] > 0 else R[::-1]
                s, m = clip(f(P), f(Q)); s /= abs(c[ax])
                if s > least:
                    w = np.zeros(3); w[[u, v]] = m; w[ax] = (T[L[a][1]][1][0] @ c - c[u] * m[0] - c[v] * m[1]) / c[ax]; kk = (*sorted((na, nb)), *(c.round(1) + 0.), round(float(D[a]), 1)); found[kk][0] += s; found[kk][1] = w.round(2).tolist() if found[kk][1] is None or s > .01 else found[kk][1]
    return sorted(((round(s, 3), k[:2], k[2:5], w) for k, (s, w) in found.items()), key=lambda q: -q[0])
if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore")
    for p in sys.argv[1:]:
        F = scan(p); print(p, len(F), "places"); [print("  ", *q) for q in F[:40]]
