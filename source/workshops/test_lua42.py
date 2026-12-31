"""The equipment bought in ADS appearing in the building."""
src = open("/tmp/y40/test_lua40.py").read(); exec(src[:src.index("# ---------- the shelf ----------")])
L = fresh(); L.execute("RigidBodyType = {KINEMATIC = 2}"); [L.execute(open(H + f"PlaceableYard{k}.lua").read()) for k in ("Upgrades", "Lift", "Crane")]; L.execute('''
seenNodes, solid, blockers, checks = {}, {}, {}, 0; unpack = unpack or table.unpack
setVisibility = function(n, v) seenNodes[n] = v end; addToPhysics = function(n) assert(solid[n] ~= true, "twice in"); solid[n] = true end; removeFromPhysics = function(n) assert(solid[n], "twice out"); solid[n] = false end
addTimer = function(_, f) timerName = f; return 9 end; removeTimer = function(id) removed = id end; CollisionFlag = {VEHICLE = 1, DYNAMIC_OBJECT = 2}
overlapBox = function(x, y, z, rx, ry, rz, ex, ey, ez, cb, t) checks = checks + 1; for _, n in ipairs(blockers) do if not t[cb](t, n) then return end end end
g_currentMission.getNodeObject = function(_, n) return objects[n] end; g_currentMission.isMissionStarted = false
objects = {[50] = {size = {width = 3, length = 5}}, [51] = {size = {width = .4, length = .4}}}
U = PlaceableYardUpgrades; U.registerXMLPaths({register = function() end}, "p"); t = {f = {}, e = {}}; U.registerFunctions(t); U.registerEventListeners(t)
function new(farm) local r, vals = node(0, 0, 0), {}; local ids = {"lift", "paintBooth", "partsStorage"}
 for i, id in ipairs(ids) do local k = "yardUpgrades.upgrade(" .. (i - 1) .. ")"; vals[k .. "#id"] = id; vals[k .. "#node"] = i; vals[k .. "#collision"] = 10 + i; vals[k .. "#coming"] = 20 + i; solid[10 + i] = true; seenNodes[i] = true; if i < 3 then vals[k .. "#middle"] = {0, 1, 0}; vals[k .. "#size"] = {4, 2, 4} end end
 vals["yardUpgrades.pit#startNode"] = node(0, 5, 0); vals["yardUpgrades.pit#widthNode"] = node(3, 5, 0); vals["yardUpgrades.pit#heightNode"] = node(0, 5, 9)
 local p = Placeable(r, farm, vals, 3); p.isServer = true; for k, f in pairs(U) do if type(f) == "function" then p[k] = f end end; p:onLoad(); p:onFinalizePlacement(); return p end
function state() local s = ""; for i = 1, 3 do assert(seenNodes[i] == solid[10 + i]); s = s .. (seenNodes[i] and "I" or seenNodes[20 + i] and "C" or "-") end; return s end
''')
L.execute('''
p = new(1); assert(state() == "III", "no ADS: all there"); assert(timerName == "updateYardUpgrades"); p:onDelete(); assert(removed == 9)
rec = {[1] = {equipment = {paintBooth = true}, plan = {}}, [2] = {equipment = {}, plan = {}}}; manage = true
FS25_AdvancedDamageSystem = {ADS_OwnWorkshop = {getRecord = function(f) return rec[f] or {} end, hasEquipment = function(r, id) return not manage or (r.equipment ~= nil and r.equipment[id] == true) end}}
blockers = {50}; p = new(1); assert(state() == "III", state())      -- a booth from the save is up although a tractor is parked in it
g_currentMission.isMissionStarted = true; assert(p:updateYardUpgrades() == true); assert(state() == "-I-"); assert(checks == 0)
rec[1].plan = {{kind = "hire", target = "mechanic"}, {kind = "buy", target = "lift"}}; p:updateYardUpgrades(); assert(state() == "CI-", state())
rec[1].plan = {}; rec[1].equipment.lift = true; p:updateYardUpgrades(); assert(state() == "CI-"); blockers = {51}; p:updateYardUpgrades(); assert(state() == "II-", state())
rec[1].equipment.paintBooth = nil; p:updateYardUpgrades(); assert(state() == "I--"); rec[1].equipment.partsStorage = true; blockers = {50}; p:updateYardUpgrades(); assert(state() == "I-I")
p2 = new(2); assert(state() == "---"); manage = false; blockers = {}; p2:updateYardUpgrades(); assert(state() == "III"); p3 = new(0); assert(state() == "III")
g_terrainNode = 1; area = nil; TerrainDeformation = {new = function() return {addArea = function(_, ...) area = {...} end, setOutsideAreaConstraints = function() end, delete = function() gone = true end} end}
g_asyncTaskManager = {addTask = function(_, f) f() end}; g_terrainDeformationQueue = {queueJob = function(_, j, prev, cb, target) assert(prev == false); target[cb](target) end}; p.xmlFile = nil; p:onSell(); assert(area[2] == 5 and area[4] == 3 and area[9] == 9 and gone)'''); print("equipment from ADS: ok")
L.execute(r"""
 -- spaces and icons
 Utils = {getFilename = function(f) return f end}; reqs = {}; linked = {}; marks = {}; link = function(a, b) linked[b] = a end
 g_i3DManager = {loadSharedI3DFileAsync = function(_, f, a, b, cb, o, arg) assert(cb, "cb"); cb(o, 900, 0, arg); return 5 end, releaseSharedI3DFile = function(_, r) released = r end}
 g_currentMission.addTriggerMarker = function(_, n) marks[n] = true end; g_currentMission.removeTriggerMarker = function(_, n) marks[n] = nil end
 local base = Placeable; Placeable = function(r, f, vals, n) for i = 1, 3 do local k = "yardUpgrades.upgrade(" .. (i - 1) .. ")"; vals[k .. "#space"] = 30 + i; vals[k .. "#spaceCollision"] = 40 + i; solid[40 + i] = true end; vals["yardUpgrades.upgrade(0)#icon"] = 61; return base(r, f, vals, n) end
 function marked() local s = ""; for i = 1, 3 do assert((seenNodes[30 + i] == true) == (solid[40 + i] == true)); s = s .. (seenNodes[30 + i] and "x" or ".") end; return s end
 manage = true; blockers = {}; for i = 1, 3 do solid[10 + i] = nil end; rec[1] = {equipment = {paintBooth = true}, plan = {}}; g_currentMission.isMissionStarted = false; p = new(1); assert(marked() == "..."); assert(linked[900] == 61 and marks[900])
 g_currentMission.isMissionStarted = true; p:updateYardUpgrades(); assert(marked() == "x.x", marked()); assert(seenNodes[61] == false); rec[1].plan = {{kind = "buy", target = "lift"}}; p:updateYardUpgrades(); assert(marked() == "x.x" and seenNodes[21])
 rec[1].equipment.lift = true; p:updateYardUpgrades(); assert(marked() == "..x" and seenNodes[61] == true); g_currentMission.getFarmId = function() return 2 end; p:updateYardUpgrades(); assert(seenNodes[61] == false)
 p:onDelete(); assert(released == 5 and not marks[900])
""")
print("spaces and icons: ok")
