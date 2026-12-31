"""The lift and the crane at work: a small scene with parents, a turned building and loads that fall, hang and stand."""
src = open("/tmp/y40/test_lua40.py").read(); exec(src[:src.index("# ---------- the shelf ----------")])
L = fresh(); L.execute(r'''
unpack = unpack or table.unpack; math.clamp = math.clamp or function(v, a, b) return math.max(a, math.min(b, v)) end
N = {}; local function new(parent, x, y, z, r) N[#N+1] = {p = parent, x = x or 0, y = y or 0, z = z or 0, r = r or 0, s = {1,1,1}, kids = {}, vis = true}; if parent then table.insert(N[parent].kids, #N) end; return #N end; mk = new
local function turn(r, x, y, z) return x*math.cos(r)+z*math.sin(r), y, -x*math.sin(r)+z*math.cos(r) end
function localToWorld(n, x, y, z) n = N[n]; x, y, z = turn(n.r, x, y, z); x, y, z = x+n.x, y+n.y, z+n.z; if n.p then return localToWorld(n.p, x, y, z) end; return x, y, z end
function localDirectionToWorld(n, x, y, z) n = N[n]; x, y, z = turn(n.r, x, y, z); if n.p then return localDirectionToWorld(n.p, x, y, z) end; return x, y, z end
function worldDirectionToLocal(n, x, y, z) n = N[n]; if n.p then x, y, z = worldDirectionToLocal(n.p, x, y, z) end; return turn(-n.r, x, y, z) end
function worldToLocal(n, x, y, z) n = N[n]; if n.p then x, y, z = worldToLocal(n.p, x, y, z) end; return turn(-n.r, x-n.x, y-n.y, z-n.z) end
function getWorldTranslation(n) return localToWorld(n, 0, 0, 0) end; function getWorldRotation(n) return 0, N[n].r, 0 end
function getTranslation(n) return N[n].x, N[n].y, N[n].z end; function setTranslation(n, x, y, z) assert(x == x and y == y and z == z); N[n].x, N[n].y, N[n].z = x, y, z end
function setRotation(n, x) N[n].rx = x end; function setScale(n, x, y, z) N[n].s = {x, y, z} end; function setVisibility(n, v) N[n].vis = v end; function getChildAt(n, i) return N[n].kids[i+1] end; function getNumOfChildren(n) return #N[n].kids end
function setDirection(n, x, y, z) N[n].dir = {x, y, z} end; function entityExists(n) return N[n] ~= nil and not N[n].gone end; function calcDistanceFrom(a, b) local x,y,z = getWorldTranslation(a); local u,v,w = getWorldTranslation(b); return MathUtil.vector3Length(x-u,y-v,z-w) end
CollisionFlag = {VEHICLE = 0x10000, DYNAMIC_OBJECT = 0x20000}; RigidBodyType = {KINEMATIC = 2, DYNAMIC = 3}; function getRigidBodyType(n) return N[n].body end
function bitAND(a, b) return a == b and b or 0 end; InputAction = setmetatable({}, {__index = function(_, k) return k end}); GS_PRIO_VERY_HIGH = 1
things = {}; function thing(x, y, z, w, h, l, mass, more) local n = mk(nil, x, y, z); N[n].body = 3; local o = {size = {width = w, height = h, length = l}, components = {{node = n}}, mass = mass, n = n, woke = 0, listeners = {}, vy = 0, vx = 0, vz = 0}
 o.wakeUp = function(s) s.woke = s.woke + 1 end; o.addDeleteListener = function(s, t, f) s.listeners[t] = f end; o.removeDeleteListener = function(s, t) s.listeners[t] = nil end; for k, v in pairs(more or {}) do o[k] = v end; things[#things+1] = o; return o end
function getMass(n) for _, o in ipairs(things) do if o.n == n then return o.mass end end end; function getCenterOfMass(n) for _, o in ipairs(things) do if o.n == n then return .1, o.size.height * .4, .2 end end end
g_currentMission.getNodeObject = function(_, n) for _, o in ipairs(things) do if o.n == n then return o end end end; g_currentMission.accessHandler = {canFarmAccess = function(_, f, o) return not o.foreign end}
local function inside(o, x, z, r) local a, b, c = getWorldTranslation(o.n); return math.abs(x-a) < o.size.width/2 + r and math.abs(z-c) < o.size.length/2 + r, b, b + o.size.height end
function raycastAll(x, y, z, dx, dy, dz, d, cb, t, mask) for _, o in ipairs(things) do local hit, lo, hi = inside(o, x, z, 0); if not o.gone and hit and hi <= y and hi >= y - d then if t[cb](t, o.n, x, hi, z, y - hi) == false then return end end end end
function overlapBox(x, y, z, rx, ry, rz, ex, ey, ez, cb, t) for _, o in ipairs(things) do local hit, lo, hi = inside(o, x, z, math.min(ex, ez)); if hit and lo < y + ey and hi > y - ey then t[cb](t, o.n) end end end
JointConstructor = {new = function() return setmetatable({}, {__index = function(t, k) if #k == 1 or k:sub(-1) == "_" then return nil end; return function(s, ...) rawset(s, k .. "_", {...}) end end}) end}
joints = {}; function finalize(j) end
local jc = JointConstructor.new; JointConstructor.new = function() local j = jc(); rawset(j, "finalize", function(s) joints[#joints+1] = s; local a = s.setJointWorldPositions_; s.A = {worldToLocal(s.setActors_[1], a[1], a[2], a[3])}; s.B = {worldToLocal(s.setActors_[2], a[4], a[5], a[6])}; s.k = s.setTranslationLimitSpring_[1]; s.c = s.setTranslationLimitSpring_[2]; return #joints end); return j end
function removeJoint(i) assert(joints[i], "no joint"); joints[i] = false end
deckHeight = function() return -1 end
function physics(dt) local s = dt/1000/4; for st = 1, 4 do for _, o in ipairs(things) do if not o.gone then local n = N[o.n]; local fx, fy, fz = 0, -9.81*o.mass, 0
 for _, j in ipairs(joints) do if j and j.setActors_[2] == o.n then local a,b,c = localToWorld(j.setActors_[1], unpack(j.A)); local u,v,w = localToWorld(o.n, unpack(j.B)); local P = j.P or {a, b, c}; if st == 1 or not j.V then rawset(j, 'V', {(a-P[1])/s/4, (b-P[2])/s/4, (c-P[3])/s/4}); rawset(j, 'P', {a, b, c}) end; local V = j.V; fx = fx + (a-u)*j.k - (o.vx-V[1])*j.c; fy = fy + (b-v)*j.k - (o.vy-V[2])*j.c; fz = fz + (c-w)*j.k - (o.vz-V[3])*j.c end end
 o.vx, o.vy, o.vz = o.vx+fx/o.mass*s, o.vy+fy/o.mass*s, o.vz+fz/o.mass*s; n.x, n.y, n.z = n.x+o.vx*s, n.y+o.vy*s, n.z+o.vz*s; local g = math.max(0, deckHeight(n.x, n.z) <= n.y + .06 and deckHeight(n.x, n.z) or 0); if n.y <= g then n.y = g; o.vy = 0; o.vx = 0; o.vz = 0 end end end end end
g_server = {broadcastEvent = function(_, e) sent = e end}; g_localPlayer.rootNode = mk(nil, 0, 0, 0); g_currentMission.playerSystem.players = {g_localPlayer}; me = N[g_localPlayer.rootNode]
g_cameraManager = {getActiveCamera = function() return cam end}; cam = mk(nil, 0, 0, 0)
events = {}; g_inputBinding = {registerActionEvent = function(_, a, t, f, up, down, always) assert(f, a); events[a] = {t, f}; return true, a end, setActionEventTextPriority = function() end, setActionEventTextVisibility = function() end, setActionEventText = function(_, id, t) hint = t end, removeActionEventsByTarget = function() events = {} end}
function press(a, v) events[a][2](events[a][1], a, v or 1) end
function building(class, vals, root) local p = {rootNode = root, isClient = true, isServer = true, components = {}, active = 0, farm = 1}; p.getOwnerFarmId = function() return p.farm end; p.getNextDirtyFlag = function() return 1 end; p.raiseDirtyFlags = function() p.dirty = true end; p.raiseActive = function() p.active = p.active + 1 end
 p.xmlFile = {getValue = function(_, k, d, arr) k = k:gsub("^placeable%.", ""); local v = vals[k]; if v == nil then return d end; return v end}; for k, f in pairs(class) do if type(f) == "function" then p[k] = p[k] or f end end; return p end
function run(p, class, ms) for _ = 1, ms / 20 do p.active = 0; class.onUpdate(p, 20); physics(20); if p.active == 0 and #things == 0 then break end end end
function near(a, b, e) assert(math.abs(a-b) < (e or .02), a .. " is not " .. b) end
''')
for n in ("PlaceableYardLift", "PlaceableYardCrane"): L.execute(open(H + n + ".lua").read())
L.execute(r'''
for _, C in ipairs({PlaceableYardLift, PlaceableYardCrane}) do local t = {f = {}, e = {}}; C.registerXMLPaths({register = function() end}, "p"); C.registerSavegameXMLPaths({register = function() end}, "p"); C.registerFunctions(t); C.registerEventListeners(t) end
-- ---------- the lift ----------
root = mk(nil, 100, 10, 50, 1.1); deck = mk(root, -3, .03, .6); ramp = mk(deck, 0, .16, 3); trig = mk(root, -.8, 1, 3.7)
Lf = PlaceableYardLift; lp = building(Lf, {["yardLift#deckNode"] = deck, ["yardLift#rampNode"] = ramp, ["yardLift#playerTriggerNode"] = trig, ["yardLift#size"] = {3.24, 6}, ["yardLift#maxHeight"] = 1.9, ["yardLift#headroom"] = 4.56}, root); Lf.onLoad(lp)
function at(r, x, y, z) return localToWorld(r, x, y, z) end; local x, y, z = at(root, 5, 0, 5); me.x, me.y, me.z = x, y, z
lp:yardLiftTriggerCallback(1, g_localPlayer.rootNode, true); a = next(acts); assert(a:getIsActivatable() and a.activateText == "Raise the lift")
gy = 10; deckHeight = function(px, pz) local u, v, w = worldToLocal(root, px, 0, pz); if math.abs(u+3) < 1.7 and math.abs(w-.6) < 3.1 then return 10 + N[deck].y + .16 end; return 10 end
x, y, z = at(root, -3, .19, .6); tr = thing(x, y, z, 2.5, 3.0, 4.6, 7); a:run(); assert(lp.yardLift.direction == 1); a:getIsActivatable(); assert(a.activateText == "Stop the lift")
run(lp, Lf, 4000); near(lp.yardLift.height, .64); near(N[tr.n].y, 10.19 + lp.yardLift.height, .03); assert(tr.woke > 5); a:run(); assert(lp.yardLift.direction == 0); a:getIsActivatable(); assert(a.activateText == "Lower the lift")
lp.yardLift.lastDirection = -1; a:run(); run(lp, Lf, 12000); near(lp.yardLift.height, 1.56); assert(notes[#notes] == PlaceableYardLift.TEXT.HEADROOM); near(N[ramp].rx, -math.pi/4)
x, y, z = at(root, -3, .03, 1); me.x, me.y, me.z = x, y, z; a:getIsActivatable(); assert(a.activateText == "Lower the lift"); a:run(); run(lp, Lf, 1000); near(lp.yardLift.height, 1.56); assert(notes[#notes] == PlaceableYardLift.TEXT.PEOPLE)
lp.yardLift.lastDirection = 1; me.y = me.y + 1.75; a:run(); run(lp, Lf, 1000); assert(lp.yardLift.height < 1.45); lp:setYardLiftDirection(0)                       -- someone riding on it is all right
x, y, z = at(root, 5, 0, 5); me.x, me.y, me.z = x, y, z; x, y, z = at(root, -3, .03, 1); low = thing(x, y, z, 1, .5, 1, .3); lp.yardLift.lastDirection = 1; a:run(); run(lp, Lf, 400); assert(notes[#notes] == PlaceableYardLift.TEXT.THINGS); N[low.n].x = -500
lp.yardLift.lastDirection = 1; saved = {}; Lf.saveToXMLFile(lp, {setFloat = function(_, k, v) saved[k] = v end}, "s"); near(saved["s#height"], lp.yardLift.height); Lf.loadFromXMLFile(lp, {getFloat = function(_, k) return saved[k] end}, "s")
a:run(); run(lp, Lf, 12000); near(lp.yardLift.height, 0); assert(lp.yardLift.direction == 0); near(N[tr.n].y, 10.19); near(N[ramp].rx, 0); lp.farm = 2; assert(not a:getIsActivatable()); lp.farm = 1
ev = YardLiftEvent.new(lp); YardLiftEvent.run(ev, {player = {farmId = 2}, getIsServer = function() return false end}); assert(lp.yardLift.direction == 0); ev:run({player = {farmId = 1}, getIsServer = function() return false end}); assert(lp.yardLift.direction == 1)
Lf.onUpgradeChanged(lp, false); assert(lp.yardLift.height == 0 and not a:getIsActivatable()); Lf.onDelete(lp); acts = {}; things = {}
-- ---------- the crane ----------
Cr = PlaceableYardCrane; deckHeight = function() return 10 end
function crane() local br = mk(root, -11.5, 4.8, -6.25); local tl = mk(br, 5.7, 0, 0); local ro = mk(tl, 0, -.2, 0); local hk = mk(tl, 0, -.6, 0); local bd = mk(hk, 0, 0, 0); N[bd].body = 2; local ch = mk(hk, 0, -.18, 0); for i = 1, 4 do mk(ch) end; local tg = mk(root, -11.2, 1, 3)
 local p = building(Cr, {["yardCrane#bridgeNode"] = br, ["yardCrane#trolleyNode"] = tl, ["yardCrane#ropeNode"] = ro, ["yardCrane#hookNode"] = hk, ["yardCrane#bodyNode"] = bd, ["yardCrane#chainsNode"] = ch, ["yardCrane#playerTriggerNode"] = tg, ["yardCrane#rangeX"] = {-10.85, -.75}, ["yardCrane#rangeZ"] = {-6.25, 6.25}, ["yardCrane#rangeDrop"] = {.6, 4.45}, ["yardCrane#limit"] = 10}, root); Cr.onLoad(p); p.hk, p.ch, p.ro = hk, ch, ro; return p end
cp = crane(); C = cp.yardCrane; x, y, z = at(root, -8, 0, 5); me.x, me.y, me.z = x, y, z; N[cam].r = 1.1          -- looking to the back of the building
cp:yardCraneTriggerCallback(1, g_localPlayer.rootNode, true); a = C.activatable; assert(acts[a] and a:getIsActivatable()); a:run(); assert(acts[C.remote] and C.user == true and not a:getIsActivatable() and C.remote:getIsActivatable() and C.remote:getDistance() < 0); C.remote:registerCustomInput("p")
hx, hy, hz = worldToLocal(root, getWorldTranslation(cp.hk)); near(hx, -5.8); near(hy, 4.2); near(hz, -6.25)
press("YARD_CRANE_HOOK"); assert(notes[#notes] == PlaceableYardCrane.TEXT.NOTHING)
press("YARD_CRANE_FORWARD", -1); run(cp, Cr, 5000); press("YARD_CRANE_FORWARD", 0); run(cp, Cr, 2000); hx, hy, hz = worldToLocal(root, getWorldTranslation(cp.hk)); assert(hz > -4 and hz < -3, hz); near(hx, -5.8); was = hz      -- towards the player = to the front
press("YARD_CRANE_SIDE", 1); run(cp, Cr, 2000); press("YARD_CRANE_SIDE", 0); run(cp, Cr, 2000); hx = worldToLocal(root, getWorldTranslation(cp.hk)); assert(hx > -5, hx); stood = hx; run(cp, Cr, 1000); near((worldToLocal(root, getWorldTranslation(cp.hk))), stood, .001)
-- a tractor nearly under the hook
x, y, z = at(root, stood - .3, 0, was + .4); t7 = thing(x, y, z, 2.5, 2.9, 4.6, 7); N[t7.n].r = .4; t7.foreign = true; press("YARD_CRANE_HOOK"); assert(notes[#notes] == PlaceableYardCrane.TEXT.NOTYOURS); t7.foreign = nil; t7.mass = 12; press("YARD_CRANE_HOOK"); assert(notes[#notes] == PlaceableYardCrane.TEXT.HEAVY); t7.mass = 7
t7.getIsControlled = function() return true end; press("YARD_CRANE_HOOK"); assert(notes[#notes] == PlaceableYardCrane.TEXT.OCCUPIED); t7.getIsControlled = nil; press("YARD_CRANE_HOOK"); run(cp, Cr, 3000); assert(notes[#notes] == PlaceableYardCrane.TEXT.HOOKED and C.joint and N[cp.ch].vis)
mx, my, mz = localToWorld(t7.n, .1, 2.9*.4, .2); hx, hy, hz = getWorldTranslation(cp.hk); near(mx, hx); near(mz, hz)
for i = 0, 3 do assert(N[getChildAt(cp.ch, i)].s[3] < 3 and N[getChildAt(cp.ch, i)].dir[2] < 0) end
press("YARD_CRANE_HOIST", 1); run(cp, Cr, 5000); press("YARD_CRANE_HOIST", 0); near(C.place[3], .6); near(N[t7.n].y, 10 + 0 - .04, .05)            -- the hook was at its top already: nothing to gain
cp2 = nil; press("YARD_CRANE_HOOK"); assert(notes[#notes] == PlaceableYardCrane.TEXT.UNHOOKED and not C.joint and not N[cp.ch].vis and next(t7.listeners) == nil)
-- a pallet: down, hook, up, across, refuse in the air, down, release
N[t7.n].x = -900; x, y, z = at(root, stood, 0, was); pal = thing(x, y, z, 1.2, 1, 1.2, 1); press("YARD_CRANE_HOIST", -1); run(cp, Cr, 6500); press("YARD_CRANE_HOIST", 0); run(cp, Cr, 1500); assert(C.place[3] > 2.2, C.place[3]); near(-N[cp.ro].s[2], -(C.place[3] - .2))
press("YARD_CRANE_HOOK"); run(cp, Cr, 2000); assert(C.joint, notes[#notes]); d0 = C.place[3]; press("YARD_CRANE_HOIST", 1); run(cp, Cr, 4000); press("YARD_CRANE_HOIST", 0); run(cp, Cr, 1500); up = N[pal.n].y - 10; near(up, d0 - C.place[3] - .04, .02); assert(up > .8, up)
press("YARD_CRANE_HOOK"); assert(notes[#notes] == PlaceableYardCrane.TEXT.SETDOWN and C.joint); u0 = C.place[2]; press("YARD_CRANE_FORWARD", -1); run(cp, Cr, 4000); press("YARD_CRANE_FORWARD", 0); run(cp, Cr, 2000); mx, my, mz = localToWorld(pal.n, .1, .4, .2); hx, hy, hz = getWorldTranslation(cp.hk); near(mx, hx, .03); near(mz, hz, .03); assert(C.place[2] > u0 + 1.5)
sv = {}; Cr.saveToXMLFile(cp, {setValue = function(_, k, a1, a2, a3) sv[k] = {a1, a2, a3} end, setBool = function(_, k, v) sv[k] = v end}, "s"); assert(sv["s#isLoaded"] == true)
press("YARD_CRANE_HOIST", -1); run(cp, Cr, 8000); near(N[pal.n].y, 10); low = C.place[3]; run(cp, Cr, 2000); near(C.place[3], low, .001); press("YARD_CRANE_HOIST", 0); press("YARD_CRANE_HOOK"); assert(notes[#notes] == PlaceableYardCrane.TEXT.UNHOOKED); run(cp, Cr, 500); near(N[pal.n].y, 10)
-- deleted while it hangs; reload with something on the hook; somebody else; the crane taken away; the player gone
press("YARD_CRANE_HOOK"); run(cp, Cr, 1500); assert(C.joint); jn = C.joint; PlaceableYardCrane.onYardCraneLoadDeleted(cp, pal); assert(not C.joint and joints[jn] == false and not C.load); N[pal.n].x = -900
q = crane(); Cr.loadFromXMLFile(q, {getValue = function(_, k) return sv[k] end, getBool = function(_, k) return sv[k] end}, "s"); assert(q.yardCrane.takeAgain); near(q.yardCrane.place[2], sv["s#place"][2]); hx, hy, hz = getWorldTranslation(q.hk); again = thing(hx, hy - 1.5, hz, 1.2, 1, 1.2, 1); run(q, Cr, 3000); assert(q.yardCrane.joint and N[again.n].y > 10.5, N[again.n].y); Cr.onDelete(q); assert(#acts == 0)
other = {player = {farmId = 1}, getIsServer = function() return false end, sendEvent = function(_, e) answer = e end}; YardCraneEvent.new(cp, 0):run(other); assert(PlaceableYardCrane.NOTICES[answer.kind] == "INUSE" and C.user == true)
C.remote:onPutBack(); assert(C.user == nil and not acts[C.remote]); YardCraneEvent.new(cp, 0):run(other); assert(C.user == other); YardCraneEvent.new(cp, 2, 1, 0, 0):run(other); run(cp, Cr, 1000); s1 = C.place[1]; run(cp, Cr, 3500); s2 = C.place[1]; assert(s2 > s1); run(cp, Cr, 1000); near(C.place[1], s2, .001); run(cp, Cr, 3000); assert(C.user == nil)
a:run(); x, y, z = at(root, 60, 0, 60); me.x, me.z = x, z; run(cp, Cr, 100); assert(C.user == nil and not C.remote.isHeld)
Cr.onUpgradeChanged(cp, false); assert(not a:getIsActivatable()); Cr.onDelete(cp)
''')
# what the server writes is what the others read
L.execute(r'''
Q = {}; streamWriteFloat32 = function(_, v) Q[#Q+1] = v end; streamWriteUIntN = streamWriteFloat32; streamWriteBool = function(_, v) Q[#Q+1] = v; return v end; streamReadFloat32 = function() return table.remove(Q, 1) end; streamReadUIntN = streamReadFloat32; streamReadBool = streamReadFloat32
NetworkUtil = {writeNodeObject = function(_, o) Q[#Q+1] = o end, readNodeObject = function() return table.remove(Q, 1) end}; S = {getIsServer = function() return true end}; K = {getIsServer = function() return false end}
g_currentMission.getFarmId = function() return 1 end; one, two = crane(), crane(); two.isServer = false; hx, hy, hz = getWorldTranslation(one.hk); w = thing(hx, hy - 1.6, hz, 1.2, 1, 1.2, 1); N[w.n].y = 10; one.yardCrane.place = {-4, 2, 1.5}
one.yardCrane.load = {object = w, node = w.n, x = 0, y = 1, z = 0, width = .3, length = .4}; Cr.onWriteUpdateStream(one, 1, K, 1); Cr.onReadUpdateStream(two, 1, 0, S); assert(#Q == 0); assert(two.yardCrane.load.node == w.n); Cr.onUpdate(two, 20); for _ = 1, 100 do Cr.onUpdate(two, 20) end; near(two.yardCrane.shown[2], 2, .01); assert(N[two.ch].vis and two.active > 0)
Cr.onWriteStream(one, 1, K); Cr.onReadStream(two, 1, S); assert(#Q == 0); e = YardCraneEvent.new(one, 2, 1, -1, .5); e:writeStream(1); e2 = YardCraneEvent.emptyNew(); PlaceableYardCrane.command, keep = function(p, u, k, x, z, y) got = {p, k, x, z, y} end, PlaceableYardCrane.command; e2:readStream(1, {player = {farmId = 1}, getIsServer = function() return false end}); assert(#Q == 0 and got[1] == one and got[4] == -1 and got[5] == .5)
l1, l2 = building(Lf, {["yardLift#deckNode"] = deck, ["yardLift#size"] = {3, 6}}, root), building(Lf, {["yardLift#deckNode"] = deck, ["yardLift#size"] = {3, 6}}, root); Lf.onLoad(l1); Lf.onLoad(l2); l2.isServer = false; l1.yardLift.height = 1.2; l1.yardLift.direction = -1; Lf.onWriteUpdateStream(l1, 1, K, 1); Lf.onReadUpdateStream(l2, 1, 0, S); assert(#Q == 0 and l2.yardLift.height == 1.2 and l2.yardLift.direction == -1); for _ = 1, 100 do Lf.onUpdate(l2, 20) end; near(l2.yardLift.shownHeight, 1.2)
Lf.onWriteStream(l1, 1, K); Lf.onReadStream(l2, 1, S); assert(#Q == 0)
''')
print("lift and crane: all right")
