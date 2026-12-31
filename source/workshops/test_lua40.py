"""Runs the shelf, delivery and selling scripts in a small stand-in for the game. Needs lupa."""
import lupa, re, xml.dom.minidom as md; H = "/tmp/y40/"
def fresh(): 
    L = lupa.LuaRuntime(unpack_returned_tuples=True); L.execute(r'''
math.atan2 = math.atan2 or function(y, x) return math.atan(y, x) end
function Class(t, p) t.__index = t; if p then setmetatable(t, {__index = p}) end; return t end
Event = {new = function(mt) return setmetatable({}, mt) end}; function InitEventClass() end
XMLValueType = setmetatable({}, {__index = function(_, k) return k end}); log = {}; notes = {}
Logging = {warning = function(...) log[#log+1] = string.format(...) end}
SpecializationUtil = {registerFunction = function(t, n, f) assert(f, n); t.f[n] = f end, registerEventListener = function(t, n, c) assert(c[n], n); t.e[#t.e+1] = n end, registerOverwrittenFunction = function(t, n, f) assert(f, n) end}
FSBaseMission = {INGAME_NOTIFICATION_OK = 1, INGAME_NOTIFICATION_INFO = 2}
MathUtil = {vector3Length = function(x,y,z) return math.sqrt(x*x+y*y+z*z) end, getYRotationFromDirection = function(x, z) return math.atan2(x, z) end}
nodes = {}; function node(x,y,z,r) nodes[#nodes+1] = {x=x,y=y,z=z,r=r or 0}; return #nodes end
function getWorldTranslation(n) n = nodes[n]; return n.x, n.y, n.z end
function getWorldRotation(n) return 0, nodes[n].r, 0 end
function localDirectionToWorld(n, x, y, z) local r = nodes[n].r; return x*math.cos(r)+z*math.sin(r), y, -x*math.sin(r)+z*math.cos(r) end
function worldDirectionToLocal(n, x, y, z) local r = -nodes[n].r; return x*math.cos(r)+z*math.sin(r), y, -x*math.sin(r)+z*math.cos(r) end
function localToWorld(n, x, y, z) local a, b, c = localDirectionToWorld(n, x, y, z); return a+nodes[n].x, b+nodes[n].y, c+nodes[n].z end
function worldToLocal(n, x, y, z) return worldDirectionToLocal(n, x-nodes[n].x, y-nodes[n].y, z-nodes[n].z) end
function setLinearVelocity() end; setAngularVelocity = setLinearVelocity; function addTrigger() end; removeTrigger = addTrigger
g_localPlayer = {rootNode = 0, getIsInVehicle = function() return false end}
money = 0; acts = {}
g_currentMission = {vehicleSystem = {vehicles = {}}, getFarmId = function() return 1 end, addIngameNotification = function(_, k, t) notes[#notes+1] = t end, activatableObjectsSystem = {addActivatable = function(_, a) acts[a] = true end, removeActivatable = function(_, a) if a then acts[a] = nil end end}, addMoney = function(_, m) money = money + m end, playerSystem = {getPlayerByConnection = function(_, c) return c.player end}, economyManager = {getBuyPrice = function() return 1000 end}}
g_server = {broadcastEvent = function(_, e) sent = e end}
function Placeable(root, farm, values, lists) local p = {rootNode = root, isClient = true, components = {}, getOwnerFarmId = function() return farm end}
 p.xmlFile = {getValue = function(_, k, d) local v = values[k:gsub("placeable%.", "")]; if v == nil then return d end; return v end, iterate = function(_, k, f) for i = 1, lists or 0 do f(i, k .. "(" .. (i-1) .. ")") end end}; return p end
''' ); return L
def run(L, name): L.execute(open(H + name + ".lua").read()); L.execute(f't = {{f={{}}, e={{}}}}; schema = {{register = function() end}}; {name}.registerXMLPaths(schema, "p"); if {name}.registerFunctions then {name}.registerFunctions(t) end; {name}.registerEventListeners(t); if {name}.registerSavegameXMLPaths then {name}.registerSavegameXMLPaths(schema, "p") end; function make(p) for k, f in pairs(t.f) do p[k] = f end; {name}.onLoad(p); {name}.onFinalizePlacement(p); return p end')
# ---------- the shelf ----------
L = fresh(); run(L, "PlaceableOfficeShelf"); x = md.parse(H + "furn/xml/adsShelf.xml").getElementsByTagName("officeShelf")[0]; B = x.getElementsByTagName("board")
L.execute("vals = {}; " + "".join(f'vals["officeShelf.board({i})#y"] = {b.getAttribute("y")}; vals["officeShelf.board({i})#height"] = {b.getAttribute("height")}; ' for i, b in enumerate(B)) + f'vals["officeShelf#width"] = {x.getAttribute("width")}; vals["officeShelf#depth"] = {x.getAttribute("depth")}; nb = {len(B)}')
L.execute(r'''
vals["officeShelf#triggerNode"] = node(100, 11, 50); s = make(Placeable(node(100, 10, 50, 1.1), 1, vals, nb)); vals["officeShelf#triggerNode"] = node(110, 11, 50); s2 = make(Placeable(node(107, 10, 50, 0.3), 1, vals, nb))
function thing(kind, w, l, h, x, z, farm, extra) local v = {typeName = "FS25_AdvancedDamageSystem." .. kind, configFileName = "x", size = {width = w, length = l, height = h}, components = {{node = 1}}, isAddedToPhysics = true, farm = farm or 1}
 v.rootNode = node(x, 10, z); v.components[1].node = v.rootNode; v.getOwnerFarmId = function(s_) return s_.farm end; v.removeFromPhysics = function(s_) s_.isAddedToPhysics = false end; v.addToPhysics = function(s_) s_.isAddedToPhysics = true end; v.raiseActive = function() end
 v.setAbsolutePosition = function(s_, x_, y_, z_, a, r, b) assert(not s_.isAddedToPhysics); nodes[s_.rootNode] = {x=x_, y=y_, z=z_, r=r}; s_.moves = (s_.moves or 0) + 1 end; for k, q in pairs(extra or {}) do v[k] = q end; table.insert(g_currentMission.vehicleSystem.vehicles, v); return v end
V = {}; for i = 1, 6 do V[#V+1] = thing("adsCanister", .35, .25, .5, 98+i*.4, 54) end; for i = 1, 5 do V[#V+1] = thing("adsSparePartsBox", .45, .3, .35, 97+i*.5, 53) end; V[#V+1] = thing("adsSparePartsBox", .8, .5, .6, 95, 52); V[#V+1] = thing("adsConsumablePack", 1.2, .8, .7, 96, 56); V[#V+1] = thing("adsConsumablePack", 1.2, .8, .75, 96, 57)
far = thing("adsCanister", .35, .25, .5, 130, 50); theirs = thing("adsCanister", .35, .25, .5, 101, 53, 2); held = thing("adsCanister", .35, .25, .5, 101, 53, 1, {dynamicMountObject = {}}); big = thing("adsBarrelPallet", 1.7, 1.3, 1.1, 103, 55); tractor = thing("tractor", 2, 4, 3, 99, 58)
notes = {}; s.officeShelf.activatable:run(); first = notes[1]
s.officeShelf.activatable:run(); second = notes[2]; s2.officeShelf.activatable:run(); third = notes[3]
''')
g = L.globals(); print("shelf:", g.first, "|", g.second, "|", g.third); assert g.first == "14 put on the shelf, no room for 1" and g.second == "0 put on the shelf, no room for 1" and g.third == "0 put on the shelf, no room for 1"
boxes = L.eval('''(function() local o = {}; for _, v in ipairs(V) do local x, y, z = worldToLocal(s.rootNode, getWorldTranslation(v.rootNode)); local r = nodes[v.rootNode].r - 1.1; local c, q = math.abs(math.cos(r)), math.abs(math.sin(r)); o[#o+1] = {x, y, z, v.size.width*c+v.size.length*q, v.size.width*q+v.size.length*c, v.size.height, v.moves} end; return o end)()'''); Q = [list(b.values()) for b in boxes.values()]; W, D = float(x.getAttribute("width")), float(x.getAttribute("depth")); bs = [(float(b.getAttribute("y")), float(b.getAttribute("height"))) for b in B]
for i, a in enumerate(Q):
    assert a[6] == 1 and abs(a[0]) + a[3] / 2 <= W / 2 + 1e-6 and abs(a[2]) + a[4] / 2 <= D / 2 + 1e-6, a; assert any(abs(a[1] - y - .01) < 1e-6 and a[5] <= h for y, h in bs), a
    for b in Q[i + 1:]: assert abs(a[1] - b[1]) > .3 or abs(a[0] - b[0]) >= (a[3] + b[3]) / 2 or abs(a[2] - b[2]) >= (a[4] + b[4]) / 2 - 1e-9, (a, b)
assert not any(L.eval(f"{n}.moves") for n in ("far", "theirs", "held", "big", "tractor"))
L.execute('''q = thing("adsCanister", .35, .25, .5, 101, 53); replies = {}; con = {player = {farmId = 2}, getIsServer = function() return false end, sendEvent = function(_, e) replies[#replies+1] = e end}; OfficeShelfEvent.new(s):run(con); assert(#replies == 0 and not q.moves); con.player.farmId = 1; OfficeShelfEvent.new(s):run(con); assert(replies[1].moved == 1 and replies[1].left == 1 and q.moves == 1)
q = thing("adsCanister", .35, .25, .5, 101, 53); FS25_AdvancedDamageSystem = {ADS_Inventory = {LOCATION = {GROUND = 1, HANDS = 2}, getLocationInfo = function(v) return {location = v == q and 2 or 1} end}, ADS_Canisters = {isParked = function() return false end}}; s:storeOnOfficeShelf(); assert(not q.moves); PlaceableOfficeShelf.onDelete(s); assert(not PlaceableOfficeShelf.shelves[s])''')
# ---------- delivery ----------
L = fresh(); L.execute(r'''BuyVehicleData = {buy = function(d, places, used, a) went = places; arg = a; return "ok" end}; Utils = {overwrittenFunction = function(old, new) return function(s_, ...) return new(s_, old, ...) end end}; MoneyType = {SHOP_VEHICLE_BUY = 1}; types = {}
XMLFile = {load = function(_, f) return {getString = function() return types[f] end, hasProperty = function() return f == "several" end, delete = function() end} end}
StoreItemUtil = {getSizeValues = function() return {width = 3, length = 5, height = 3} end}; VehicleLoadingData = {MIN_SPAWN_PLACE_WIDTH = 2, MIN_SPAWN_PLACE_LENGTH = 2, MIN_SPAWN_PLACE_HEIGHT = 2, SPAWN_WIDTH_OFFSET = 1}; room = true; PlacementUtil = {getPlace = function() if room then return 1, 2, 3 end end}''')
run(L, "PlaceableYardDelivery"); L.execute(r'''
function building(farm, x, kind) return make(Placeable(node(x, 0, 0), farm, {["yardDelivery#playerTriggerNode"] = node(x, 0, 0), ["yardDelivery#placeNode"] = node(x, 0, 9), ["yardDelivery#width"] = 16, ["yardDelivery#kind"] = kind})) end
a, b, c, w = building(1, 0, "machines"), building(1, 50, "machines"), building(2, 90, "machines"), building(1, 70, "pallets")
types.t = "combineDrivable"; types.p = "pallet"; types.f = "attachablePalletFork"; types.ads = "adsCanister"; shop = {}
function order(f, farm, price, free) money = 0; local r = BuyVehicleData.buy({storeItem = {xmlFilename = f, rotation = 0}, ownerFarmId = farm or 1, price = price or 100000, isFreeOfCharge = free}, shop, {}, "cb"); assert(r == "ok" and arg == "cb"); return went == shop and "shop" or went[1].startX, money end
assert(order("t") == "shop"); a.yardDelivery.activatable:getIsActivatable(); print(a.yardDelivery.activatable.activateText); a.yardDelivery.activatable:run(); local x, m = order("t"); assert(x == 0 and m == -2500)
b.yardDelivery.activatable:run(); assert(not a.yardDelivery.isOn); assert(order("f") == 50); assert(order("p") == "shop"); assert(order("t", 2) == "shop"); w:setYardDelivery(true); assert(b.yardDelivery.isOn); for _, k in ipairs({"p", "several", "ads"}) do local x, m = order(k, 1, 400); assert(x == 70 and m == -10, k) end
local x, m = order("t", 1, 5000, true); assert(x == 50 and m == 0); local x, m = order("t", 1, 0); assert(m == -25 or m == -2500); room = false; local x, m = order("t"); assert(x == "shop" and m == 0); room = true
store = {}; f = {setBool = function(_, k, v) store[k] = v end, getBool = function(_, k) return store[k] end}; PlaceableYardDelivery.saveToXMLFile(b, f, "k"); b.yardDelivery.isOn = false; PlaceableYardDelivery.loadFromXMLFile(b, f, "k"); assert(b.yardDelivery.isOn)
con = {player = {farmId = 2}, getIsServer = function() return false end}; YardDeliveryEvent.new(b, false):run(con); assert(b.yardDelivery.isOn); con.player.farmId = 1; YardDeliveryEvent.new(b, false):run(con); assert(not b.yardDelivery.isOn); b:setYardDelivery(true); PlaceableYardDelivery.onDelete(b); assert(order("t") == "shop")'''); print("delivery ok")
