# test_foam.py <folder of the Yard>: runs the signs, the gauge and the foam of both wash bays with real 3D sums, in place of the game.
import sys, os, re, numpy as np
T = sys.argv[1]; sys.argv[1] = T; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_water.py")).read(); exec(src[:src.index("E_ = {}")])
def start(key):
    global X, bay, K, L, G
    X = E.fromstring(open(f"{T}/xml/{key}.xml", "rb").read()); bay = N("bay", rot(0, 1.2, 0), (100, 5, -40)); import xml.dom.minidom as md
    K = {}; d = E.parse(f"{T}/i3d/{key}.i3d") if False else None; txt = open(TEXT[key]).read(); txt = txt[txt.index("<Scene>"):]; tree = E.fromstring(txt[:txt.index("</Scene>") + 8]); top = list(tree)[0]
    def build(e, up): n = up.add(N(e.get("name"), None, [float(v) for v in e.get("translation", "0 0 0").split()], 1, ((0, 0, 0), .1))); n.vis = e.get("visibility") != "false"; [build(c, n) for c in e]; return n
    for e in top: build(e, bay)
    ids = {m.get("id"): m.get("node") for m in X.findall("i3dMappings/i3dMapping")}
    def at(p):
        n = bay
        for q in [v for v in p[2:].split("|") if v]: n = n.kids[int(q)]
        return n
    for k, p in ids.items(): K[k] = at(p); assert k in ("itemRoot", "signInk", K[k].name), (k, K[k].name)
TEXT = dict(agriculturalWashBay=sys.argv[2], foamWashBay=sys.argv[3]); WORLD = N("world"); NODES = ("origin", "spray", "dryLamp", "activeLamp", "needle", "signOpen", "signClose", "signOn", "signOff", "doorTrigger", "valveTrigger", "stream", "floor")
def find(path):
    path, _, a = path.partition("#"); n = [X]
    for p in path.split(".")[1:]:
        m = re.match(r"(\w+)(?:\((\d+)\))?$", p); c = [q for q in n[0] if q.tag == m[1]]
        if len(c) <= int(m[2] or 0): return None
        n = [c[int(m[2] or 0)]]
    return n[0].get(a) if a else n[0]
def val(key, d=None, *a):
    v = find(key); f = key.split("#")[1]
    if v is None: return d
    if f in NODES: return h(K[v])
    if v in ("true", "false"): return v == "true"
    if f in ("position", "direction", "valve", "door", "kind", "filename"): return v
    try: return float(v)
    except ValueError: return v
def world(i): m = g(i).M(); return tuple(m[:3, 3])
def setw(i, R=None, t=None):
    n = g(i); assert n.up is WORLD
    if t is not None: n.t = np.array(t, float)
    if R is not None: n.R = R
CAR = None; HULL = [np.array([-1.2, .3, -2.4]), np.array([1.2, 2.9, 2.4])]
def RAY(x, y, zz, dx, dy, dz, far, name, me, mask):
    inv = np.linalg.inv(CAR.M()); a = (inv @ np.array([x, y, zz, 1.]))[:3]; d = inv[:3, :3] @ np.array([dx, dy, dz]); t0, t1, ax = 0, far, None
    for k in range(3):
        if abs(d[k]) < 1e-9:
            if not HULL[0][k] < a[k] < HULL[1][k]: return
        else:
            u, v = sorted(((HULL[0][k] - a[k]) / d[k], (HULL[1][k] - a[k]) / d[k]))
            if u > t0: t0, ax = u, k
            t1 = min(t1, v)
    if t0 < t1 and ax is not None:
        nr = np.zeros(3); nr[ax] = -np.sign(d[ax]); w = CAR.M()[:3, :3] @ nr; p = np.array([x, y, zz]) + np.array([dx, dy, dz]) * t0; me[name](me, h(CAR), *p, t0, *w)
G._lance = lance
for k, f in dict(getNumOfChildren=lambda i: len(g(i).kids), getChildAt=lambda i, k: h(g(i).kids[int(k)]), getParent=lambda i: h(g(i).up), getTranslation=lambda i: tuple(g(i).t), getWorldTranslation=world, localToWorld=lambda i, x, y, q: tuple((g(i).M() @ np.array([x, y, q, 1.]))[:3]), worldToLocal=lambda i, x, y, q: tuple((np.linalg.inv(g(i).M()) @ np.array([x, y, q, 1.]))[:3]), localDirectionToWorld=lambda i, x, y, q: tuple(g(i).M()[:3, :3] @ np.array([x, y, q])), worldDirectionToLocal=lambda i, x, y, q: tuple(np.linalg.inv(g(i).M()[:3, :3]) @ np.array([x, y, q])), setVisibility=lambda i, v: setattr(g(i), "vis", bool(v)), entityExists=lambda i: i in nodes and not g(i).gone, getRootNode=lambda: h(WORLD), setWorldTranslation=lambda i, *t: setw(i, t=t), _worldR=lambda i: h(g(i)), setWorldRotation=lambda i, j, *a: setw(i, R=g(int(j)).M()[:3, :3]), getWorldRotation=lambda i: i, raycastClosest=lambda *a: RAY(*a), delete=delete, _val=val, _has=lambda k: find(k) is not None, _count=lambda k: len([1 for i in range(99) if find(f"{k}({i})") is not None])).items(): G[k] = f
def clone(i, *a):
    def copy(n): c = N(n.name, n.R.copy(), n.t.copy(), 1, n.sph); c.k = n.k.copy(); [c.add(copy(q)) for q in n.kids]; return c
    return h(copy(g(i)))
G.clone = clone
L.execute(r'''
ClassIds={SHAPE=1}; FillType={WATER=9}; CollisionFlag={VEHICLE=77}; Utils={getFilename=function(f) return f end}; math.atan2=math.atan2 or math.atan; getHasClassId=function() return true end; unpack=unpack or table.unpack
Logging={warning=error,info=function() end,xmlError=error}; g_time=0; bit32=bit32 or {band=function(a,b) return a end}; AudioGroup={ENVIRONMENT=1}; sounds={}
g_soundManager={loadSampleFromXML=function(_,x,k,n) return n end,playSample=function(_,n) assert(not sounds[n]); sounds[n]=true end,stopSample=function(_,n) assert(sounds[n]); sounds[n]=nil end,stopSamples=function() sounds={} end,deleteSamples=function() end}
xml={getValue=function(_,...) return _val(...) end,hasProperty=function(_,k) return _has(k) end,iterate=function(_,k,f) for i=0,_count(k)-1 do f(i+1,k.."("..i..")") end end}
ups={}; g_currentMission={time=0,vehicleSystem={vehicles={}},addUpdateable=function(_,u) ups[u]=true end,removeUpdateable=function(_,u) ups[u]=nil end,getNodeObject=function(_,n) return n==carNode and car or nil end}
g_i3DManager={loadSharedI3DFile=function(_,...) return _lance(...) end,releaseSharedI3DFile=function() end}; g_effectManager={}; Logging.warning=function(f,...) error(f) end; allEffects={}
function g_effectManager:loadEffect(x,k,comps) local e={kind=k:match("%a+$"),node=comps[1].node,on=false}; allEffects[#allEffects+1]=e; return {e} end; function g_effectManager:setEffectTypeInfo(e,f) assert(f==9) end
function g_effectManager:startEffects(l) for _,e in ipairs(l) do e.on=true end end; function g_effectManager:stopEffects(l) for _,e in ipairs(l) do e.on=false end end; function g_effectManager:deleteEffects(l) for _,e in ipairs(l) do e.gone=true end end
function foamEffects(p) local t={}; for _,l in ipairs({p.yardWater.foam.water,p.yardWater.foam.mists}) do for _,e in ipairs(l) do t[#t+1]=e end end; assert(#t==0); return t end; function waterEffects(p) assert(#p.yardWater.water>57); return p.yardWater.water end
function new() door={animation={time=0}}; valve={animation={time=0}}; local p={yardWaterRaycastCallback=PlaceableYardWater.yardWaterRaycastCallback,isClient=true,isServer=true,xmlFile=xml,baseDirectory="",getNextDirtyFlag=function() return 1 end,raiseActive=function() end,raiseDirtyFlags=function() end,getOwnerFarmId=function() return 1 end,getAnimatedObjectBySaveId=function(_,i) return ({washPumpDoor=door,washWaterValve=valve})[i] end}
 PlaceableYardWater.onLoad(p); PlaceableYardWater.onFinalizePlacement(p); return p end
function tick(p,ms) g_currentMission.time=g_currentMission.time+ms; PlaceableYardWater.onUpdate(p,ms); for u in pairs(ups) do u:update(ms) end end
function vehicle(n,cam) carNode=n; car={rootNode=n,dirt=1,getOwnerFarmId=function() return 1 end,getDirtAmount=function(s) return s.dirt end,addDirtAmount=function(s,d) s.dirt=math.max(0,math.min(1,s.dirt+d)) end,spec_enterable={cameras={{isInside=true,cameraNode=cam}}}}; g_currentMission.vehicleSystem.vehicles={car}; return car end
function rows(p) local t={}; PlaceableYardWater.updateInfo(p,function() end,t); return t[#t].text end
''')
for f in ("YardWashShow", "PlaceableYardWater"): L.execute(open(f"{T}/scripts/{f}.lua").read())
PAINT = {}
def setpaint(i, name, a, b, c, d, shared): assert name == "scratches_dirt_snow_wetness" and shared is False; PAINT[i] = (a, b, c, d)
G.getHasShaderParameter, G.getShaderParameter, G.setShaderParameter = lambda i, n: i in PAINT, lambda i, n: PAINT[i], setpaint
def room(v):
    """Parts of a cab round the eyes at (0, 2.1, .3): which must stay clean, and which only for the driver."""
    global CLEAN, DOOR, OUT
    CLEAN, DOOR, OUT = [], [], []
    for where, name, t, r, up in ((0, "Kocnice", (.2, .75, .9), .12, "pedalBrake"), (0, "GasPedal", (.3, .8, 1.), .1, "x"), (0, "lever", (-.2, 1.5, .8), .15, "x"), (0, "Sic", (0, 1.2, -.2), .6, "x"), (0, "interiorVis", (0, 1.6, 0), 1.5, "x"), (0, "bar", (.8, 1.5, .5), .6, "x"), (0, "marked", (0, 3, 3), .3, "x"), (0, "wheel", (9, 9, 9), .2, "steeringWheelBase"),
                                  (1, "door", (.9, 1.6, .4), .98, "x"), (2, "mirror", (1.4, 2.1, 1.), .25, "Interior"), (2, "fender", (1.1, 1.2, -1.2), .8, "x"), (2, "roof", (0, 3.1, 0), 1., "x"), (2, "step", (1., .3, .6), .3, "x"), (2, "front fender", (1., 1.3, 2.3), .6, "x"), (2, "axisFrontSteeringLeftHydraulic", (.6, .6, 2.4), .3, "x")):
        n = h(CAR.add(N(up, None, (0, .2, 0))).add(N(name, None, np.array(t) - (0, .2, 0), 1, ((0, 0, 0), r)))); PAINT[n] = (0., .5, 0., 0.); (CLEAN, DOOR, OUT)[where].append((name, n))
    v.cabParts = L.table_from({n: name != "marked" for q in (CLEAN, DOOR, OUT) for name, n in q})
def look(v, inside): L.execute("local v,i=...; v.getActiveCamera=function() return {isInside=i,cameraNode=v.spec_enterable.cameras[1].cameraNode} end; g_localPlayer.getCurrentVehicle=function() return i~=nil and v or nil end", v, inside)
G.getName = lambda i: g(i).name; L.globals().ClassIds.SHAPE = 1
def paint(v): a, b, w = (h(CAR.add(N(q, None, t, 1, ((0, 0, 0), r)))) for q, t, r in (("bonnet", (0, 1.6, 2.4), .9), ("cab", (0, 2., 0), 1.7), ("tyre", (1, .8, 0), .8))); PAINT.update({a: (.1, .6, 0., .3), b: (0., .6, .2, 0.)}); room(v); v.spec_washable = L.eval("function(a,b,w,c) return {washableNodes={{nodes={[a]=true},mudNodes={[w]=true}},{nodes={[b]=true}},{nodes=c}}} end")(a, b, w, v.cabParts); return a, b
you = WORLD.add(N("you")); eye = you.add(N("eye", None, (0, 1.7, 0))); L.execute("g_localPlayer={rootNode=...,getIsInVehicle=function() return inCar end}", h(you)); L.execute("local e=...; g_cameraManager={getActiveCamera=function() return e end}", h(eye))
def stand(x, zz): you.t = (bay.M() @ np.array([x, .0, zz, 1]))[:3]
FOAM = float(re.search(r"name=\"foamOrigin\" translation=\"0 0 ([0-9.]+)", open(sys.argv[3]).read())[1]); SIGNS = dict(signOpen="open", signClose="close", signOn="on", signOff="off"); seen = lambda: {s: round(float(K[n].k[0]), 2) for n, s in SIGNS.items() if K[n].vis}
def bar(): R = K["gaugeNeedle"].R; return (-np.degrees(np.arctan2(R[1, 0], R[0, 0])) % 360) / 22.5
def run(p, s, ms=50): [G.tick(p, ms) for _ in range(int(s * 1000 / ms))]
for key in TEXT:
    start(key); CAR = WORLD.add(N("car", None, (0, 0, 900))); cam = CAR.add(N("cam", None, (0, 2.1, .3))); L.globals().car = None; v = G.vehicle(h(CAR), h(cam)); A, B = paint(v); p = G.new()
    stand(5.7, 30); run(p, 1); assert seen() == {} and abs(bar()) < .01
    stand(5.7, 9); run(p, 1); assert seen() == {"open": .62}, seen(); stand(5.6, 1.6); run(p, 1); assert list(seen()) == ["open"] and seen()["open"] > .9
    f = K["signOpen"].M()[:3, 2]; w = eye.M()[:3, 3] - K["signOpen"].M()[:3, 3]; assert f @ w / np.linalg.norm(w) / np.linalg.norm(f) > .9999, "turned to the eyes"
    G.door.animation.time = .5; run(p, 1); assert seen() == {}; G.door.animation.time = 1; stand(6.2, 1.5); run(p, 1); q = seen(); assert set(q) == {"close", "on"} and q["on"] > .9 and q["close"] == .62, q
    stand(4.7, 1.5); run(p, 1); q = seen(); assert q["close"] > .9 and q["on"] == .62; stand(6.2, 1.5); assert abs(bar()) < .01; rise = []
    for i in range(57): G.valve.animation.time = i / 56; run(p, .05); rise.append(bar())
    assert all(b >= a - 1e-6 for a, b in zip(rise, rise[1:])) and 2 < rise[28] < 5; run(p, 3); assert abs(bar() - 8) < .01; q = seen(); assert set(q) == {"close", "off"} and q["off"] > .9; G.inCar = True; run(p, 1); assert seen() == {}; G.inCar = False
    print(key, "- pressure while the valve turns:", [round(float(b), 1) for b in rise[::8]], "then", round(float(bar()), 1), "bar")
    place = lambda zz: (setattr(CAR, "R", bay.R.copy()), setattr(CAR, "t", (bay.M() @ np.array([0, .1, zz, 1]))[:3]))
    if key == "foamWashBay":
        white = lambda: PAINT[A][2]; coats = lambda: len(list(G.YardFoam.coats)); rolls = lambda: [(n, r) for n in bay.kids if n.name == "nozzle" for r in n.kids if r.name == "yardFoamSpray"]; air = lambda: sum(q.vis for _, r in rolls() for k in r.kids for q in k.kids)
        for zz in np.linspace(9.5, FOAM, 40): place(zz); run(p, .05)
        run(p, 2); n0 = white(); assert v.dirt == 1 and .2 < n0 < 1 and air() > 20 and G.rows(p) == "Foam" and G.sounds.foam and G.sounds.pump and not G.sounds.water and 6.9 < bar() < 7.5, (v.dirt, n0, air(), bar()); run(p, 6); n1 = white(); assert abs(n1 - 1.2) < 1e-9 and PAINT[A][:2] == (.1, .6) and PAINT[A][3] == .3 and abs(PAINT[B][2] - 1.2) < 1e-9 and K["foamFloor"].vis
        if len(sys.argv) > 5: q_ = [float(v) for v in sys.argv[5].split(',')]; you.t = (bay.M() @ np.array([q_[0], q_[1] - 1.7, q_[2], 1]))[:3]; run(p, .5)      # seen from here, for a picture
        W_ = lambda q: [(nm, round(PAINT[n][2], 2)) for nm, n in q]; assert all(x == 0 for _, x in W_(CLEAN)), W_(CLEAN); assert all(x == 1.2 for _, x in W_(OUT) + W_(DOOR)), (W_(OUT), W_(DOOR))
        look(v, True); G.g_cameraManager.getActiveCamera = L.eval('function(e) return function() return e end end')(h(cam)); run(p, 1.2); Q_ = [(ib_ @ k.M() @ np.array([0, 0, z_, 1]))[:3] for ib_ in [np.linalg.inv(cam.M())] for _, r in rolls() for k in r.kids if any(q_.vis for q_ in k.kids) for z_ in np.linspace(.3, 1, 15)]; assert len(Q_) > 300; c_ = G.PlaceableYardWater.CAB; in_ = [q_ for q_ in Q_ if abs(q_[0]) < c_.side - .02 and -c_.down + .02 < q_[1] < c_.up - .02 and -c_.back + .02 < q_[2] < c_.front - .02]; assert not in_, in_[:3]; print('  from the seat: no spray in the cab'); G.g_cameraManager.getActiveCamera = L.eval('function(e) return function() return e end end')(h(eye)); assert all(x == 0 for _, x in W_(CLEAN) + W_(DOOR)) and all(x == 1.2 for _, x in W_(OUT)) and white() > 1.19, (W_(DOOR), W_(OUT)); look(v, False); run(p, .2); assert all(x == 1.2 for _, x in W_(DOOR)); look(v, None); run(p, .2); assert all(x == 1.2 for _, x in W_(DOOR)) and all(x == 0 for _, x in W_(CLEAN)); print("  clean for everybody:", *[nm for nm, _ in CLEAN], "- clean from the seat:", *[nm for nm, _ in DOOR], "- foam:", *[nm for nm, _ in OUT])
        # the spray: on every nozzle, from its tip, along it, flat to the eye, never in the vehicle
        ib = np.linalg.inv(bay.M()); nz = [q for q in X.findall("yardWater/foam/nozzle")]; assert len(rolls()) == len(nz) == 28, len(rolls()); ends = []; wides = []; deep = []
        for (n, r), q in zip(rolls(), nz):
            F = lambda s: np.array([float(v) for v in s.split()]); m = ib @ n.M(); assert np.allclose(m[:3, 3], F(q.get("position")) + [0, 0, FOAM], atol=1e-6) and np.allclose(m[:3, 2], F(q.get("direction")), atol=1e-6); assert len(r.kids) == 5; c = (np.linalg.inv(r.M()) @ np.array([*eye.M()[:3, 3], 1]))[:3]; assert abs(c[0]) < 1e-6 and c[1] > 0, "flat to the eye"
            for k in r.kids:
                on = [q_ for q_ in k.kids if q_.vis]; assert len(on) <= 1
                if on:
                    assert k.k[2] <= float(q.get("reach")) + 1e-6; ends.append(on[0].name[-1]); wides.append(k.k[0] * .7); tip = (np.linalg.inv(CAR.M()) @ k.M() @ np.array([0, 0, 1, 1]))[:3]; deep.append(float(np.minimum(tip - HULL[0], HULL[1] - tip).min()))
        assert max(deep) < .03, max(deep)
        print("  lengths of spray", len(ends), "thick to thin", [ends.count(x) for x in "1234"], "deepest in the vehicle", round(max(deep), 2), "sizes", round(min(wides), 2), "to", round(max(wides), 2)); assert all(e.on for e in L.globals().foamEffects(p).values()); assert not any(e.on for e in L.globals().waterEffects(p).values())
        if len(sys.argv) > 4: import json; json.dump([(q.name, (np.linalg.inv(bay.M()) @ q.M()).tolist()) for _, r in rolls() for k in r.kids for q in k.kids if q.vis], open(sys.argv[4], 'w'))
        for zz in np.linspace(FOAM, 1.4, 30): place(zz); run(p, .05)
        run(p, 1); assert white() == n1 and air() == 0 and v.dirt == 1
        for zz in np.linspace(1.4, -3.9, 30): place(zz); run(p, .05)
        run(p, 1); assert G.rows(p) == "Rinse" and G.sounds.water and not G.sounds.foam; run(p, 5); assert v.dirt == 0, v.dirt
        for zz in np.linspace(-3.9, -12, 40): place(zz); run(p, .05)
        left = white(); run(p, 40); assert all(PAINT[n][2] == 0 for q in (CLEAN, DOOR, OUT) for _, n in q); assert white() == 0 and PAINT[B] == (0., .6, .2, 0.) and coats() == 0 and not K["foamFloor"].vis and not G.sounds.pump; print("  white after 2 s", round(n0, 2), "after 8 s", round(n1, 2), "straight after the rinse", round(left, 2), "- dirt", v.dirt)
        # water alone is slower; foam nobody rinses dries and goes; a vehicle that is sold is forgotten; the bay is sold: clean paint
        v.dirt = 1; G.PlaceableYardWater.onUpdate(p, 50); place(-3.9); p.yardWater.foam.coats[v] = None; run(p, 6); assert .6 < v.dirt < .7, v.dirt; place(FOAM); run(p, 3); assert white() > .3; place(40); run(p, 200, 100); assert white() > .3; run(p, 65, 100); assert white() == 0 and coats() == 0
        place(FOAM); run(p, 2); v.isDeleted = True; run(p, .2); assert coats() == 0
        v.isDeleted = None; PAINT[A] = (.1, .6, 0., .3); PAINT[B] = (0., .6, .2, 0.); run(p, 2); assert white() > .2; G.valve.animation.time = 0; run(p, 2.5); assert air() == 0 and bar() < .1 and p.yardWater.foam.state == 2; G.PlaceableYardWater.onDelete(p); assert white() == 0 and coats() == 0 and not rolls() and all(e.gone for e in G.allEffects.values())
    else:
        place(0); run(p, 7); assert v.dirt == 0 and G.rows(p) == "Washing" and not G.sounds.foam; place(40); run(p, 1); G.PlaceableYardWater.onDelete(p)
    assert sum(1 for _ in G.ups) == 0
    for n in ("signClose", "signOn"): pass
print("foam, signs and gauge: all good")
