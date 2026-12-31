"""The standing spot, and delivery to a building that takes every kind of order."""
import re; src = open("/tmp/y40/test_lua40.py").read(); exec(src[:src.index("# ---------- the shelf ----------")])
L = fresh(); L.execute('''vectorInt = 0
FS25_TheContractor = nil; stream = {}; streamWriteUInt16 = function(_, v) stream[#stream+1] = v end; streamWriteInt32 = streamWriteUInt16; streamReadUInt16 = function() return table.remove(stream, 1) end; streamReadInt32 = streamReadUInt16
file = {}; xf = {setInt = function(_, k, v) file[k] = v end, getInt = function(_, k) return file[k] end}''')
tc = open("/home/user/ozz-modding/fs25_thecontractor/src/placeables/PlaceableTCStandingSpot.lua").read(); nf = tc[tc.index("function PlaceableTCStandingSpot.newFilter"):]; nf = nf[:nf.index("\nend\n") + 5]
L.execute(open(H + "PlaceableYardStandingSpot.lua").read()); L.execute("PlaceableTCStandingSpot = {KEY = 'tcStandingSpotData'}\n" + nf + '''
S = PlaceableYardStandingSpot; t = {f={}, e={}}; S.registerXMLPaths({register=function() end}, "p"); S.registerSavegameXMLPaths({register=function() end}, "p"); S.registerEventListeners(t)
function new(v) local p = Placeable(node(0,0,0), 1, {["yardStandingSpot#node"] = v}); for k, f in pairs(S) do if type(f) == "function" then p[k] = p[k] or f end end; p:onLoad(); return p end
a = new(5); a:onFinalizePlacement(); assert(a.tcStandingSpotData == nil); a:saveToXMLFile(xf, "k"); assert(next(file) == nil)
xf:setInt("k.staff(0)#id", 7); xf:setInt("k.staff(1)#id", 9)
z = new(5); z:onFinalizePlacement(); z:loadFromXMLFile(xf, "k"); file = {}; z:saveToXMLFile(xf, "k"); assert(file["k.staff(1)#id"] == 9, "kept without The Contractor")
FS25_TheContractor = {PlaceableTCStandingSpot = PlaceableTCStandingSpot}
for order = 1, 2 do local b = new(5); if order == 1 then b:loadFromXMLFile(xf, "k"); b:onFinalizePlacement() else b:onFinalizePlacement(); b:loadFromXMLFile(xf, "k") end
 local d = b.tcStandingSpotData; assert(d.standNode == 5 and #d.filter.staffIds == 2 and d.filter.staffSet[9]); d.filter = PlaceableTCStandingSpot.newFilter({3}); local old = file; file = {}; b:saveToXMLFile(xf, "k"); assert(file["k.staff(0)#id"] == 3 and file["k.staff(1)#id"] == nil); file = old
 b:onWriteStream(1); local c = new(5); c:onFinalizePlacement(); c:onReadStream(1); assert(c.tcStandingSpotData.filter.staffIds[1] == 3 and #stream == 0) end
n = new(nil); n:onFinalizePlacement(); assert(n.tcStandingSpotData == nil)'''); print("standing spot: ok")
part = src[src.index("# ---------- delivery ----------"):]; part = part[:part.index("assert(order(\"t\") == \"shop\")")]; exec(part + "''')")
L.execute('''w = building(3, 200, "all"); m = building(3, 300, "machines"); q = building(3, 400, "pallets"); types.tt = "combineDrivable"
w:setYardDelivery(true); assert(order("t", 3) == 200 and order("p", 3) == 200); m:setYardDelivery(true); assert(not w.yardDelivery.isOn and order("t", 3) == 300 and order("p", 3) == "shop")
q:setYardDelivery(true); assert(m.yardDelivery.isOn and order("p", 3) == 400); w:setYardDelivery(true); assert(not m.yardDelivery.isOn and not q.yardDelivery.isOn and order("p", 3) == 200)'''); print("delivery of every kind: ok")
