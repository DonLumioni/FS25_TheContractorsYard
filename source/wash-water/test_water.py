# test_water.py <Yard zip>: runs PlaceableYardWater.lua with stand-ins for the engine and real 3D sums.
import sys, zipfile, numpy as np, xml.etree.ElementTree as E
from lupa import LuaRuntime
z = zipfile.ZipFile(sys.argv[1]); X = E.fromstring(z.read("xml/agriculturalWashBay.xml"))
L = LuaRuntime(unpack_returned_tuples=True); G = L.globals()
class N:
    def __init__(s, name="", R=None, t=(0,0,0), k=1., sph=None):
        s.name, s.R, s.t, s.k, s.sph = name, np.eye(3) if R is None else R, np.array(t, float), np.full(3, float(k)), sph
        s.kids, s.up, s.vis, s.gone = [], None, True, False
    def add(s, c):
        if c.up: c.up.kids.remove(c)
        c.up = s; s.kids.append(c); return c
    def M(s):
        m = np.eye(4); m[:3,:3] = s.R * s.k; m[:3,3] = s.t; return s.up.M() @ m if s.up else m
nodes = {}
def h(n):
    if n is None: return None
    nodes[id(n)] = n; return id(n)
g = lambda i: nodes[i]
def rot(a, b, c):
    ca,sa,cb,sb,cc,sc = np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(c),np.sin(c)
    return np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]]) @ np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]]) @ np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])
def setdir(i, x, y, zz, ux, uy, uz):
    f = np.array([x,y,zz], float); f /= np.linalg.norm(f); u = np.array([ux,uy,uz], float); r = np.cross(u, f); r /= np.linalg.norm(r); g(i).R = np.stack([r, np.cross(f, r), f], 1); g(i).k = np.ones(3)
def l2l(a, b, x, y, zz): return tuple((np.linalg.inv(g(b).M()) @ g(a).M() @ np.array([x,y,zz,1.]))[:3])
def d2l(a, b, x, y, zz):
    w = (np.linalg.inv(g(b).M()) @ g(a).M())[:3,:3] @ np.array([x,y,zz], float); return tuple(w / np.linalg.norm(w))
def clone(i, *a): n = g(i); return h(N(n.name, n.R.copy(), n.t.copy(), 1, n.sph))
def delete(i): n = g(i); n.gone = True; n.up and n.up.kids.remove(n)
BROKEN = False; LOADED = []
def lance(name, *a):
    if BROKEN == "missing": return 0, None
    root = N("file"); c = root.add(N("hds9184M")); gr = c.add(N("graphics", rot(.3,.8,-.4), (.1,.2,.3)))
    m = gr.add(N("lance", rot(-.7,.2,1), (0,.4,.1)))
    ray = N("raycast", rot(.2,-1.1,.6), (.2,1,.1)); W = lambda n: n.M()[:3,:3]
    # the jet: 4 m long, with its zero point anywhere, lying along the way the lance sprays
    c.add(N("handNode")); c.add(N("l")); c.add(N("h")); 
    if BROKEN != "short": c.add(ray); c.add(N("fp"))
    ax = lambda want: np.linalg.inv(W(m)) @ W(ray) @ want
    jet = m.add(N("effectMesh", ax(rot(0,0,.5)), (.3,.1,0), 1, ((.02,.01,1.7), 2.))); m.add(N("dustEmitShape", ax(np.eye(3)), (0,0,1), 1, ((.1,0,0), .05)))
    LOADED.append(name); return h(root), 7
RAY_IN_JET = rot(0,0,.5).T @ np.array([0,0,1.])
G.numbersOf = None
for k, f in dict(createTransformGroup=lambda n: h(N(n)), link=lambda a,b: (g(a).add(g(b)), None)[1], setTranslation=lambda i,x,y,zz: setattr(g(i),"t",np.array([x,y,zz],float)), setDirection=setdir, setScale=lambda i,x,y,zz: setattr(g(i),"k",np.array([x,y,zz],float)), getScale=lambda i: tuple(g(i).k), getShapeBoundingSphere=lambda i: (*g(i).sph[0], g(i).sph[1], True), localDirectionToLocal=d2l, localToLocal=l2l, clone=clone, delete=delete, setVisibility=lambda i,v: setattr(g(i),"vis",v), getNumOfChildren=lambda i: len(g(i).kids), getChildAt=lambda i,j: h(g(i).kids[int(j)]), getParent=lambda i: h(g(i).up), getHasClassId=lambda i,c: g(i).sph is not None, _lance=lance).items(): G[k] = f
E_ = {}
def find(path):
    import re
    path, _, at = path.partition("#"); n = [X]
    for p in path.split(".")[1:]:
        m = re.match(r"(\w+)(?:\((\d+)\))?$", p); c = [q for q in n[0] if q.tag == m[1]]
        if len(c) <= int(m[2] or 0): return None
        n = [c[int(m[2] or 0)]]
    return n[0].get(at) if at else n[0]
bay = N("bay", rot(0,1.2,0), (100,5,-40)); spray = bay.add(N("spray")); [spray.add(N(f"p{i}")) for i in range(8)]; origin = bay.add(N("origin"))
def val(key, d=None, *a):
    v = find(key)
    if v is None: return d
    if key.endswith(("#origin","#spray","#dryLamp","#activeLamp")): return {"origin": h(origin), "spray": h(spray)}.get(key.split("#")[1])
    if v in ("true","false"): return v == "true"
    if "nozzle" in key and "reach" not in key: return v
    try: return float(v)
    except ValueError: return v
G._val, G._has, G._count = val, lambda k: find(k) is not None, lambda k: len([1 for i in range(99) if find(f"{k}({i})") is not None])
L.execute('''g_effectManager={log={}}; ClassIds={SHAPE=1}; FillType={WATER=9}; Utils={getFilename=function(f) return f end}; messages={}
Logging={warning=function(f,...) messages[#messages+1]=string.format(f,...) end,info=function(f,...) messages[#messages+1]=string.format(f,...) end,xmlError=error}
g_i3DManager={loadSharedI3DFile=function(_,...) return _lance(...) end,releaseSharedI3DFile=function(_,id) released=id end}
effects={}; function g_effectManager:loadEffect(x,k,comps) assert(x:getValue(k..".effectNode(0)#effectNode")=="0>"); local e={kind=k:match("%a+$"),node=comps[1].node,on=false}; effects[#effects+1]=e; return {e} end
function g_effectManager:setEffectTypeInfo(e,f) assert(f==9) end; starts,stops=0,0
function g_effectManager:startEffects(l) starts=starts+1; for _,e in ipairs(l) do e.on=true end end; function g_effectManager:stopEffects(l) stops=stops+1; for _,e in ipairs(l) do e.on=false end end; function g_effectManager:deleteEffects(l) for _,e in ipairs(l) do e.gone=true end end
xml={getValue=function(_,...) return _val(...) end,hasProperty=function(_,k) return _has(k) end,iterate=function(_,k,f) for i=0,_count(k)-1 do f(i+1,k.."("..i..")") end end}
g_currentMission={time=0}; function new() effects={};messages={};starts,stops,released=0,0,nil
 return {isClient=true,isServer=false,xmlFile=xml,getNextDirtyFlag=function() return 1 end,raiseActive=function() end,baseDirectory=""} end''')
L.execute(z.read("scripts/PlaceableYardWater.lua").decode())
def state(p, s): L.execute("local p,s=... ; streamReadUIntN=function() return s end; streamReadFloat32=function() return 5 end; PlaceableYardWater.onReadStream(p,1,{getIsServer=function() return true end})", p, s)
W = G.PlaceableYardWater
p = G.new(); W.onLoad(p); W.onFinalizePlacement(p); ef = list(G.effects.values()); print(list(G.messages.values()))
jets = [e for e in ef if e.kind == "jet"]; mists = [e for e in ef if e.kind == "mist"]; assert (len(jets), len(mists)) == (57, 19)
inv = np.linalg.inv(bay.M()); noz = X.findall(".//nozzle"); F = lambda s: np.array([float(v) for v in s.split()])
for e, q in zip(jets, noz):
    n = g(e.node); m = inv @ n.M(); d = m[:3,:3] @ RAY_IN_JET; d /= np.linalg.norm(d); mid = (m @ np.array([*n.sph[0], 1]))[:3]; r = float(q.get("reach"))
    assert np.allclose(d, F(q.get("direction")), atol=1e-6), (d, q.attrib); assert np.allclose(mid - d*r/2, F(q.get("position")), atol=1e-6); assert abs(n.sph[1]*2*n.k[0] - r) < 1e-6; assert not n.vis
for e, q in zip(mists, [q for q in noz if q.get("mist")]):
    n = g(e.node); m = inv @ n.M(); assert np.allclose((m @ np.array([*n.sph[0],1]))[:3], F(q.get("position")), atol=1e-6) and np.allclose(m[:3,2], F(q.get("direction")), atol=1e-6)
state(p, 1); state(p, 1); assert G.starts == 1 and all(e.on for e in ef) and not spray.vis and not any(k.vis for k in spray.kids if k.name[0] == "p"); W.onUpdate(p, 50)
state(p, 2); state(p, 0); assert G.stops == 1 and not any(e.on for e in ef); W.onDelete(p); assert G.released == 7 and all(e.gone for e in ef)
for how in ("missing", "short"):
    BROKEN = how; p = G.new(); W.onLoad(p); W.onFinalizePlacement(p); assert len(list(G.effects.values())) == 0; state(p, 1); assert spray.vis and G.starts == 0 and sum(k.vis for k in spray.kids) == 1; f0 = [k.vis for k in spray.kids]; W.onUpdate(p, 50); assert f0 != [k.vis for k in spray.kids]; state(p, 0); assert not spray.vis; W.onDelete(p); print(how, list(G.messages.values()))
print("all good")
