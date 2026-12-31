# the shelves among the furniture shapes for pictures and tests
import pickle, re, numpy as np, xml.dom.minidom as md
F = pickle.load(open("/tmp/furn.pkl", "rb"))
for k in ("adsShelf", "adsShelfOak"):
    d = md.parse(f"/tmp/fh/{k}_text.i3d"); T = {t.getAttribute("shapeId"): t for t in d.getElementsByTagName("IndexedTriangleSet")}; M = {m.getAttribute("materialId"): m for m in d.getElementsByTagName("Material")}; out = []
    for s in d.getElementsByTagName("Shape"):
        if s.getAttribute("nonRenderable"): continue
        t = T[s.getAttribute("shapeId")]; m = M[s.getAttribute("materialIds")]; c = [float(v) for v in (m.getAttribute("diffuseColor") or ".45 .28 .14 1").split()][:3]; sp = [float(v) for v in m.getAttribute("specularColor").split()]
        out.append(dict(p=[float(v) for q in t.getElementsByTagName("v") for v in q.getAttribute("p").split()], u=[0, 0] * len(t.getElementsByTagName("v")), i=[int(v) for q in t.getElementsByTagName("t") for v in q.getAttribute("vi").split()], tex=None, solid=([255 * v ** (1 / 2.2) for v in c], sp[2], 1 - sp[0])))
    F[k] = out
pickle.dump(F, open("/tmp/y40/furn.pkl", "wb"))
