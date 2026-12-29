"""Runs PlaceableYardFurnished.lua in a stand-in game: buying, loading a save, a piece that fails, selling."""
import math, re, sys, xml.dom.minidom as md; from lupa import LuaRuntime
MOD = sys.argv[1]
def game(key, turn=0., saved=False, server=True, broken=(), choice=1, other=True, name='FS25_TheContractorsFurniture'):
    L = LuaRuntime(unpack_returned_tuples=True); g = L.globals(); e = [(i.getAttribute("filename"), i.getAttribute("translation"), float(i.getAttribute("turn"))) for i in md.parse(f"{MOD}/xml/{key}.xml").getElementsByTagName("item")]
    g.ITEMS = L.table_from([L.table_from(dict(filename=a, translation=b, turn=c)) for a, b, c in e]); g.TURN = turn; g.SAVED, g.SERVER, g.CHOICE, g.OTHER, g.NAME = saved, server, choice, other, name; g.BROKEN = L.table_from({b: True for b in broken})
    L.execute('''g_modIsLoaded={[NAME]=OTHER} g_modNameToDirectory={[NAME]="furn/"} PlaceableConfigurationItem={} Class=function(a,b) return setmetatable(a,{__index=b}) end
timers={} warnings={} loads=0 busy=0 most=0 Logging={warning=function(f,...) table.insert(warnings,string.format(f,...)) end}
Timer={createOneshot=function(ms,f) table.insert(timers,{ms,f}) end} Utils={getFilename=function(f,d) return d..f, true end} MathUtil={getYRotationFromDirection=function(x,z) return math.atan(x,z) end}
if math.atan(1,1)~=math.atan(1,1) or math.atan(1,-1)<2 then MathUtil.getYRotationFromDirection=function(x,z) return math.atan2(x,z) end end
local c,s=math.cos(TURN),math.sin(TURN) localToWorld=function(n,x,y,z) return 100+c*x+s*z,50+y,200-s*x+c*z end localDirectionToWorld=function(n,x,y,z) return c*x+s*z,y,-s*x+c*z end
getWorldTranslation=function(n) return n[1],n[2],n[3] end PlaceableLoadingState={OK=1,ERROR=2} XMLValueType={STRING=1,FLOAT=2,NODE_INDEX=3}
placeables={} g_currentMission={placeableSystem={placeables=placeables}} g_storeManager={getItemByXMLFilename=function(_,f) if BROKEN[f]~="none" then return {f=f,rotation=0} end end}
PlaceableLoadingData={new=function() local d={} for _,k in ipairs({"StoreItem","OwnerFarmId"}) do d["set"..k]=function(s,v) s[k]=v end end d.setPosition=function(s,x,y,z) s.p={x,y,z} end d.setRotation=function(s,x,y,z) s.r=y end
 d.load=function(s,cb,target,args) loads=loads+1 busy=busy+1 most=math.max(most,busy) table.insert(timers,{1,function() busy=busy-1 local p={rootNode=s.p,configFileName=s.StoreItem.f,r=s.r,farm=s.OwnerFarmId,getOwnerFarmId=function(q) return q.farm end}
  p.delete=function(q) q.isDeleted=true q.rootNode=nil for i,o in ipairs(placeables) do if o==q then table.remove(placeables,i) end end end
  p.finalizePlacement=function(q) table.insert(placeables,q) end cb(target,p,BROKEN[s.StoreItem.f] and 2 or 1,args) end}) end return d end}
SpecializationUtil={registerFunction=function(t,n,f) t[n]=f end,registerEventListener=function(t,n,c) t.ev=t.ev or {} t.ev[n]=c[n] end}''')
    L.execute(open(f"{MOD}/scripts/PlaceableYardFurnished.lua").read())
    L.execute('''office={isServer=SERVER,isLoadedFromSavegame=SAVED,rootNode={100,50,200},baseDirectory="yard/",configurations={yardFurniture=CHOICE},configFileName="office",getOwnerFarmId=function() return 3 end,
xmlFile={iterate=function(_,k,f) for i=1,#ITEMS do f(i,k.."("..(i-1)..")") end end,getValue=function(_,k) local i,a=k:match("%((%d+)%)#(%a+)$") if i==nil then return 2 end return ITEMS[i+1][a] end}}
PlaceableYardFurnished.registerFunctions(office) PlaceableYardFurnished.registerEventListeners(office)
PlaceableYardFurnished.registerXMLPaths({register=function() end},"placeable") table.insert(placeables,office)
function run() while #timers>0 do local t=table.remove(timers,1) t[2]() end end office.ev.onLoad(office) office.ev.onFinalizePlacement(office)''')
    return L, e
for key in ("headOffice", "stoneFarmhouse", "officeMedium", "officeSmall", "shedOfficeSmall", "shedOfficeLarge", "openOfficeMedium", "openOfficeLarge", "chillOut", "openChill", "shedBootRoom"):
    L, e = game(key, .7); L.execute("run()"); g = L.globals(); P = [p for p in g.placeables.values() if p.configFileName != "office"]; assert len(P) == len(e) and g.most == 1 and not len(g.warnings)
    for p, (f, t, r) in zip(P, e):
        x, y, z = map(float, t.split()); w = p.rootNode; assert p.configFileName == "furn/" + f and p.farm == 3 and abs(w[1] - (100 + math.cos(.7) * x + math.sin(.7) * z)) < 1e-6 and abs(w[3] - (200 - math.sin(.7) * x + math.cos(.7) * z)) < 1e-6
        assert abs((p.r - .7 - math.radians(r) + math.pi) % (2 * math.pi) - math.pi) < 1e-6, (f, p.r)
    L.execute("placeables[3].rootNode[1]=placeables[3].rootNode[1]+2 placeables[4].farm=1 office.ev.onSell(office) office.ev.onDelete(office) run()"); assert len(g.placeables) == 3, len(g.placeables)
for kw in (dict(saved=True), dict(server=False)): L, e = game("officeSmall", **kw); L.execute("run()"); assert L.globals().loads == 0
L, e = game("officeSmall", broken=("furn/xml/plant.xml",)); L.execute("run()"); n = sum(f == "xml/plant.xml" for f, *_ in e); assert len(L.globals().placeables) == 1 + len(e) - n and len(L.globals().warnings) == n
L, e = game("officeSmall"); L.execute("office.ev.onDelete(office) run()"); assert L.globals().loads == 0
for kw in (dict(choice=2), dict(other=False), dict(other=None)):
    L, e = game("officeSmall", **kw); L.execute("run() office.ev.onSell(office) run()"); assert L.globals().loads == 0 and len(L.globals().placeables) == 1, kw
L, e = game("officeSmall", name="FS25_TheContractorOffice"); L.execute("run()"); assert L.globals().loads == len(e)   # the Furniture mod under its old name
# bought with one layout, saved, loaded with another layout in the mod, then sold: nothing it came with may stay
SAVE = '''function newfile() local d={} local f={d=d} for _,k in ipairs({"String","Float","Bool"}) do f["set"..k]=function(_,key,v) assert(v~=nil,key) d[key]=v end f["get"..k]=function(_,key) return d[key] end end return f end'''
def places(p): return sorted((q.configFileName, round(q.rootNode[1], 2), round(q.rootNode[2], 2), round(q.rootNode[3], 2)) for q in p.values() if q.configFileName != "office")
for key in ("headOffice", "stoneFarmhouse", "chillOut"):
    L, e = game(key, .7); g = L.globals(); L.execute(SAVE + " run() file=newfile() PlaceableYardFurnished.saveToXMLFile(office,file,'k')"); first = places(g.placeables); assert len(first) == len(e)
    L.execute("""local new={} for i,q in ipairs(ITEMS) do new[i]={filename=q.filename,translation=i%2==0 and q.translation or "50 0 50",turn=0} end
    function again(f,other) office.ev.onDelete(office) office.isLoadedFromSavegame=true office.yardForShow=nil office.yardSavedPlaces=nil g_modIsLoaded[NAME]=other ITEMS=new office.ev.onLoad(office) PlaceableYardFurnished.loadFromXMLFile(office,f,"k") office.ev.onFinalizePlacement(office) timers={} end
    again(file,true) local copy=newfile() PlaceableYardFurnished.saveToXMLFile(office,copy,"k") for k,v in pairs(file.d) do assert(copy.d[k]==v,k) end for k in pairs(copy.d) do assert(file.d[k]~=nil,k) end
    again(file,false) assert(office.yardFurniture==nil) copy=newfile() PlaceableYardFurnished.saveToXMLFile(office,copy,"k") for k,v in pairs(file.d) do assert(copy.d[k]==v,k) end    -- the Furniture mod was off for a while
    again(copy,true)"""); assert places(g.placeables) == first
    L.execute("placeables[3].rootNode[1]=placeables[3].rootNode[1]+2 office.ev.onSell(office) office.ev.onDelete(office) run()"); assert len(places(g.placeables)) == 1, (key, places(g.placeables))   # only the one that was moved
    L, e = game(key); g = L.globals(); L.execute(SAVE + " run() PlaceableYardFurnished.loadFromXMLFile(office,newfile(),'k') office.ev.onSell(office) office.ev.onDelete(office) run()"); assert not places(g.placeables)   # a savegame from before the list was kept
    L, e = game(key); g = L.globals(); L.execute("for i=1,8 do local t=table.remove(timers,1) t[2]() end office.ev.onSell(office) office.ev.onDelete(office) run()"); assert not places(g.placeables) and g.loads < len(e)   # sold while the furniture is still arriving
L, e = game("chillOut", choice=2); L.execute(SAVE + " file=newfile() PlaceableYardFurnished.saveToXMLFile(office,file,'k') assert(next(file.d)==nil)")
print("yard furniture ok: nothing left behind after a new layout, bought furnished, bought empty, without the Furniture mod, loaded, sold")
