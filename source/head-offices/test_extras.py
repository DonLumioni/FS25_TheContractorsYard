"""Runs the map, prompt and for-show scripts in a stand-in game. Argument: the Yard folder."""
import sys, re, xml.dom.minidom as md; from lupa import LuaRuntime
Y = sys.argv[1]; src = lambda n: open(f"{Y}/scripts/{n}.lua").read()
L = LuaRuntime(unpack_returned_tuples=True); ex = L.execute
ex('''g_currentModDirectory="yard/" Utils={getFilename=function(f,d) return d..f end} made=0 gone=0
MapHotspot={CATEGORY_OTHER=9,new=function(mt) return setmetatable({},mt) end,setColor=function(s,...) s.color={...} end,setOwnerFarmId=function(s,f) s.farm=f end,delete=function(s) gone=gone+1 end}
Class=function(a,b) if b then setmetatable(a,{__index=b}) end return {__index=a} end getNormalizedScreenValues=function(a,b) return a/1920,b/1080 end Overlay={new=function(f,x,y,w,h) return {f=f} end}
hot={} active={} added=nil events={} SpecializationUtil={registerEventListener=function(t,n,c) events[n]=c[n] end,registerFunction=function(t,n,f) t[n]=f end}
g_currentMission={addMapHotspot=function(_,h) hot[h]=true end,removeMapHotspot=function(_,h) hot[h]=nil end,activatableObjectsSystem={removeActivatable=function(_,a) active[a]=nil end},placeableSystem={placeables={}}}
XMLValueType={INT=4,STRING=1,FLOAT=2,BOOL=3} MathUtil={vector3Length=function(a,b,c) return math.sqrt(a*a+b*b+c*c) end,getYRotationFromDirection=function() return 0 end}
localToWorld=function(n,x,y,z) return n[1]+x,n[2]+y,n[3]+z end localDirectionToWorld=function(n,x,y,z) return x,y,z end getWorldTranslation=function(n) return n[1],n[2],n[3] end''')
ex(src("PlaceableYardMap")); ex('''b={rootNode={10,1,20},getName=function() return "Modern head office" end,getOwnerFarmId=function() return 2 end} PlaceableYardMap.registerEventListeners({})
events.onPostFinalizePlacement(b) events.onPostFinalizePlacement(b) local n=0 for h in pairs(hot) do n=n+1 assert(h.farm==2 and h:getName()=="Modern head office" and select(2,h:getWorldPosition())==20 and h.icon.f=="yard/images/mapBuilding.dds" and h:getCategory()==9) end assert(n==1)
events.onOwnerChanged(b) events.onDelete(b) assert(next(hot)==nil and gone==1) events.onDelete(b) g_dedicatedServer={} events.onPostFinalizePlacement(b) assert(next(hot)==nil) g_dedicatedServer=nil''')
ex(src("PlaceableYardPrompts")); ex("PlaceableYardPrompts.registerEventListeners({})")
for k in ("chillOut", "headOffice", "stoneFarmhouse"):
    d = md.parse(f"{Y}/xml/{k}.xml"); e = d.getElementsByTagName("yardPrompts")[0]; groups = [q for q in d.getElementsByTagName("group") if q.getAttribute("triggerNode")]; assert len(groups) == len(e.getAttribute("lights").split("|")), k
    L.globals().A = L.table_from({a: e.getAttribute(a) for a in ("lights", "door", "switch") if e.hasAttribute(a)}); L.globals().N = len(groups)
    ex('''p={rootNode={10,1,20},spec_lights={groups={},activatable={}},spec_animatedObjects={animatedObjects={{activatable={}}}},xmlFile={getValue=function(_,k) return A[k:match("#(%a+)")] end}} for i=1,N do p.spec_lights.groups[i]={name="shed"} end
    events.onLoad(p) for i=1,N do assert(p.spec_lights.groups[i].name~="shed") end local a=p.spec_animatedObjects.animatedObjects[1].activatable if A.door then assert(math.abs(a:getDistance(10,2,25)-1)<1e-6 and p.spec_lights.activatable.getDistance) else assert(a.getDistance==nil) end''')
# wardrobes for show, with pieces that arrive late, and one that was moved away
ex('''timers={} Timer={createOneshot=function(ms,f) table.insert(timers,f) end} getParent=function(n) return n.parent end vis={} setVisibility=function(n,v) vis[n]=v end removed=0 removeTrigger=function(t) removed=removed+1 end PlaceableConfigurationItem={}''')
ex(src("PlaceableYardFurnished"))
ex('''function piece(f,x,farm) local r={x,0,0} local link={parent=r} local w={activatable={},wardrobeTrigger={}} active[w.activatable]=true local p={rootNode=r,configFileName=f,getOwnerFarmId=function() return farm or 1 end,spec_wardrobe=w,spec_triggerMarkers={triggerMarkers={{node={parent=link}}}},link=link} table.insert(g_currentMission.placeableSystem.placeables,p) return p end
b={rootNode={0,0,0},getOwnerFarmId=function() return 1 end,yardFurniture={{filename="l",x=1,y=0,z=0,turn=0,forShow=true},{filename="l",x=3,y=0,z=0,turn=0},{filename="c",x=5,y=0,z=0,turn=0,forShow=true}}} b.getOfficeFurniture=PlaceableYardFurnished.getOfficeFurniture
PlaceableYardFurnished.watchForShow(b,150) function tick() local t=timers timers={} for _,f in ipairs(t) do f() end end tick() assert(removed==0 and #timers==1)
one,keep,other=piece("l",1),piece("l",3),piece("l",1,2) tick() assert(removed==1 and one.spec_wardrobe.wardrobeTrigger==nil and vis[one.link]==false and active[one.spec_wardrobe.activatable]==nil and active[keep.spec_wardrobe.activatable] and other.spec_wardrobe.wardrobeTrigger)
piece("c",9) tick() assert(removed==1 and #timers==1) two=piece("c",5) tick() assert(removed==2 and #timers==0)
n=0 b.yardForShow=nil b.yardFurniture={{filename="zz",x=1,y=0,z=0,turn=0,forShow=true}} PlaceableYardFurnished.watchForShow(b,150) while #timers>0 do n=n+1 tick() end assert(n==150)
PlaceableYardFurnished.watchForShow({},150) assert(#timers==0)
-- upstairs TV: silent for a player on the floor below, as ever on its own floor
tv=piece("t",40) tv.rootNode[2]=3 tv.officeTv={switch={getPlayerDistance=function() return 1.2 end}} g_localPlayer={rootNode={40,.9,1}}
b.yardForShow=nil b.yardStoreys=2 b.yardFurniture={{filename="t",x=40,y=3,z=0,turn=0}} PlaceableYardFurnished.watchForShow(b,150) tick() local w=tv.officeTv.switch assert(#timers==0 and w:getPlayerDistance()==math.huge and tv.spec_wardrobe.wardrobeTrigger)
g_localPlayer.rootNode[2]=0 assert(w:getPlayerDistance()==math.huge) g_localPlayer.rootNode[2]=3 assert(w:getPlayerDistance()==1.2) g_localPlayer.rootNode[2]=3.9 assert(w:getPlayerDistance()==1.2)''')
# staff upstairs, with The Contractor's own functions (second argument: its folder): silent on the floor below, as ever on their own floor and in other houses
T = sys.argv[2]; cut = lambda f, n: re.search(r"^function " + re.escape(n) + r"\(.*?^end$", open(f"{T}/src/{f}").read(), re.S | re.M).group(0)
ex("""MathUtil.vector2Length=function(a,b) return math.sqrt(a*a+b*b) end getTC=function() return {} end isShown=function() return true end TCYardTalk={TALK_DISTANCE=2.5} TCYardFarmers={figures={}} TCFarmerYardSpots={isYardSpot=function() return false end}
TCYardTalkWorld={} TCStandingSpotActivatable={ACTIVATE_DISTANCE=2} PlaceableTCStandingSpot={isSpot=function(p) return p.sofa end,getStandPose=function(p) return p.rootNode[1],p.rootNode[2],p.rootNode[3] end} TCIdleStaff={figures={},isFarmStaff=function() return true end} g_currentMission.getFarmId=function() return 1 end""")
ex(cut("util/TCYardTalkWorld.lua", "TCYardTalkWorld.findNearest")); ex(cut("util/TCStandingSpotActivatable.lua", "TCStandingSpotActivatable.getOwnSpotNear"))
ex("""FS25_TheContractor={TCYardTalkWorld=TCYardTalkWorld,TCStandingSpotActivatable=TCStandingSpotActivatable,TCIdleStaff=TCIdleStaff}
up=piece("s",60) up.rootNode[2]=3 up.sofa=true down=piece("s",62) down.sofa=true far=piece("s",80) far.rootNode[2]=3 far.sofa=true
local function sit(p,x) return {person=p,spot={x=x or p.rootNode[1],z=0,placeable=p}} end TCIdleStaff.figures={a=sit(up),b=sit(down),c=sit(far),d=sit(setmetatable({},{__index=up}),60.6)}
who=function(x) local t,d=TCYardTalkWorld.findNearest(x,0) return t and t.personId,d end seat=function(x) return TCStandingSpotActivatable.getOwnSpotNear(x,0) end
g_localPlayer={rootNode={60,0,0}} assert(who(60)=="a" and seat(60)==up)            -- the fault of 0.3.3.0
local all,system=TCIdleStaff.figures,g_currentMission.placeableSystem
b.yardForShow=nil b.yardStoreys=2 b.yardFurniture={{filename="s",x=60,y=3,z=0,turn=0},{filename="s",x=62,y=0,z=0,turn=0}} PlaceableYardFurnished.watchForShow(b,150) tick() PlaceableYardFurnished.keepStaffToFloor()
assert(who(60)=="b" and select(2,who(60))==2 and seat(60)==down and who(59)==nil and seat(59)==nil and who(80)=="c" and seat(80)==far)
g_localPlayer.rootNode[2]=3 assert(who(60)=="a" and who(60.7)=="d" and seat(60)==up and who(62)=="d" and seat(63.5)==nil)
assert(TCIdleStaff.figures==all and g_currentMission.placeableSystem==system) FS25_TheContractor=nil PlaceableYardFurnished.keepStaffToFloor()""")
m = open(f"{Y}/modDesc.xml").read(); md.parseString(m); import glob, os
shown = [os.path.basename(p)[:-4] for p in glob.glob(f"{Y}/xml/*.xml") if "<showInStore>true<" in open(p).read()]; assert sorted(shown) == ["chillOut", "headOffice", "stoneFarmhouse"], shown
for f in re.findall(r'filename="(scripts/[^"]+)"', m): assert os.path.exists(f"{Y}/{f}"), f
w = [e for e in md.parse(f"{Y}/xml/headOffice.xml").getElementsByTagName("item") if re.search("lockers|coatStand", e.getAttribute("filename"))]; assert len(w) == 5 and sum(e.getAttribute("forShow") == "true" for e in w) == 4
w = [e for e in md.parse(f"{Y}/xml/stoneFarmhouse.xml").getElementsByTagName("item") if re.search("lockers|coatStand", e.getAttribute("filename"))]; assert len(w) == 2 and sum(e.getAttribute("forShow") == "true" for e in w) == 1
print("extras ok: map icon, light names, prompts, wardrobes for show, shop list", shown)
