# test_sell.py <public 0.3.5.0> <0.3.16.1> <0.3.16.2>  (unpacked): sells offices with the real script
import sys,re,math,xml.etree.ElementTree as E
from lupa import LuaRuntime
pub,a,b=sys.argv[1:4]
STUB='''
Class=function(t,p) return setmetatable(t,{__index=p}) end
PlaceableConfigurationItem={} ; Logging={warning=function(...) error(string.format(...)) end}
Utils={getFilename=function(n,d) return d..n end}
g_modIsLoaded={FS25_TheContractorsFurniture=true}; g_modNameToDirectory={FS25_TheContractorsFurniture="F/"}
timers={}; Timer={createOneshot=function(_,f) table.insert(timers,f) end}
MathUtil={getYRotationFromDirection=function(x,z) return math.atan2 and math.atan2(x,z) or math.atan(x,z) end}
localToWorld=function(n,x,y,z) return n.x+x,n.y+y,n.z+z end
localDirectionToWorld=function(n,x,y,z) return x,y,z end
getWorldTranslation=function(n) return n.x,n.y,n.z end
world={}; g_currentMission={placeableSystem={placeables=world}}
function piece(f,x,y,z) local p={rootNode={x=x,y=y,z=z},configFileName="F/"..f,getOwnerFarmId=function() return 1 end}
 p.delete=function(s) s.isDeleted=true; for i,q in ipairs(world) do if q==s then table.remove(world,i) break end end end
 table.insert(world,p) end
function run(xmlItems,xmlEarlier,saved,choice)
 local S=PlaceableYardFurnished
 local b={isServer=true,isLoadedFromSavegame=true,rootNode={x=100,y=5,z=200},configurations={yardFurniture=choice},getOwnerFarmId=function() return 1 end,getOfficeFurniture=S.getOfficeFurniture}
 local lists={["placeable.yardFurniture.item"]=xmlItems,["placeable.yardFurniture.earlier.item"]=xmlEarlier}
 b.xmlFile={iterate=function(_,p,f) for i=1,#lists[p] do f(i,p.."|"..i) end end,
  getValue=function(_,k) local p,i,attr=string.match(k,"^(.-)|(%d+)#(%a+)$"); if p==nil then return nil end return lists[p][tonumber(i)][attr] end}
 S.onLoad(b); b.xmlFile=nil
 local sv={}; for i,v in ipairs(saved) do sv[i]=v end
 local file={getString=function(_,k) local i,at=string.match(k,"item%((%d+)%)#(%a+)"); local v=sv[tonumber(i)+1]; return v and v[at] end}
 file.getFloat=file.getString; file.getBool=file.getString
 S.loadFromXMLFile(b,file,"k")
 local out={}; local w={setString=function(_,k,v) out[k]=v end}; w.setFloat=w.setString; w.setBool=w.setString
 S.saveToXMLFile(b,w,"k"); local n=0; for k in pairs(out) do if string.find(k,"filename") then n=n+1 end end
 S.onSell(b); for _,f in ipairs(timers) do f() end; timers={}
 return #world,n
end'''
def lists(d,x):
    r=E.parse(f'{d}/xml/{x}.xml').getroot().find('yardFurniture')
    f=lambda q:[dict(i.attrib) for i in r.findall(q)]
    return f('item'),f('earlier/item')
bad=0
for name,mod in ('new',b),:
    for x in 'headOffice','stoneFarmhouse','chillOut','satelliteModern','satelliteStone','workshopStone':
        now,early=lists(mod,x)
        cases=[('new building, list saved',now,now,1)]
        if x in('headOffice','stoneFarmhouse','chillOut'):
            o=lists(pub,x)[0]; cases+=[('from public 0.3.5.0',o,[],1),('old layout, list saved',o,o,1),('empty building',[],[],2)]
        import os
        if os.path.exists(f'{a}/xml/{x}.xml'): o=lists(a,x)[0]; cases+=[('placed with the version before',o,o,1)]
        for label,there,saved,choice in cases:
            L=LuaRuntime(); L.execute(STUB); L.execute(open(f'{mod}/scripts/PlaceableYardFurnished.lua').read())
            T=lambda l:L.table_from([L.table_from({**i,'turn':float(i.get('turn',0)),'forShow':True if i.get('forShow')=='true' else None}) for i in l])
            for i in there:
                X,Y,Z=map(float,i['translation'].split()); L.globals().piece(i['filename'],100+X,5+Y,200+Z)
            left,n=L.globals().run(T(now),T(early),T(saved),choice)
            ok=left==0 and n==len(there); print(name,x,label,'pieces',len(there),'left behind',left,'saved list',n,'' if ok else '<-- WRONG')
            if not ok: bad+=1
print('all good' if not bad else f'{bad} bad'); sys.exit(bad>0)
