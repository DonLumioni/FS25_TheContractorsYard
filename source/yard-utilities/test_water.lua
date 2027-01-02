dofile(arg[1] or "../scripts/PlaceableYardWater.lua")
local W=PlaceableYardWater
local n=0
local function check(ok,label) assert(ok,label);n=n+1 end
local function near(a,b) return math.abs(a-b)<1e-6 end
local src=W.newSource(250,0)
check(near(W.take(src,10,250),250/240),"flow quarter second")
check(W.take(src,10,250)==0,"no double spending")
check(near(W.take(src,100,100000),250/60),"no accrued unlimited burst")
check(W.take(src,-4,100100)==0,"negative draw rejected")
local b,l,f=W.draw(.5,120,500);check(b==0 and near(l,.5) and near(f,.5),"partial dry")
b,l,f=W.draw(0,120,500);check(l==0 and b==0 and f==0,"dry")
b,l,f=W.draw(20,120,1000);check(b==18 and l==2 and f==1,"normal")
check(W.inZone(3,5.5,-2,3,2,5.5),"boundary")
check(not W.inZone(3.1,1,0,3,2,5.5),"side exclusion")
check(not W.inZone(1,6,0,3,2,5.5),"height exclusion")
check(not W.inZone(1,0,2.1,3,2,5.5),"length exclusion")
local a={farmId=1,x=25,z=0,radius=25};local foreign={farmId=2,x=0,z=0,radius=25};local closer={farmId=1,x=4,z=0,radius=25}
check(W.findSource({a,foreign},1,0,0)==a,"exact radius and owner")
check(W.findSource({a,foreign,closer},1,0,0)==closer,"nearest")
check(W.findSource({a,foreign},1,-.01,0)==nil,"outside radius and foreign")
-- Mock the GIANTS server lifecycle and the world transform/vehicle interfaces.
local nodes={};local visuals={};local charged=0
g_currentMission={time=0,vehicleSystem={vehicles={}},addMoney=function(_,amount,farm,kind) assert(farm==1 and kind==1);charged=charged-amount end}
MoneyType={PURCHASE_WATER=1}
function getWorldTranslation(node) return table.unpack(nodes[node]) end
function worldToLocal(node,x,y,z) local p=nodes[node];return x-p[1],y-p[2],z-p[3] end
function setVisibility(node,state) visuals[node]=state end
local function make(kind,farm,node,x)
    nodes[node]={x,0,0}
    local values={kind=kind,origin=node,activeLamp=node+100,dryLamp=node+200,spray=node+300}
    local p={isServer=true,isClient=true,farm=farm,xmlFile={getValue=function(_,key,default)
        return values[key:match("#(.+)$")] or default
    end},getNextDirtyFlag=function()return 1 end,getOwnerFarmId=function(self)return self.farm end,
    raiseActive=function()end,raiseDirtyFlags=function()end}
    W.onLoad(p,nil);W.onFinalizePlacement(p,nil);return p
end
local source=make("mains",1,1,20)
local wash=make("wash",1,2,0)
local wash2=make("wash",1,3,5)
local foreignWash=make("wash",2,4,8)
local function machine(node,farm,x,z)
    nodes[node]={x,.5,z}
    return {rootNode=node,farm=farm,dirt=1,getOwnerFarmId=function(self)return self.farm end,
        getDirtAmount=function(self)return self.dirt end,
        addDirtAmount=function(self,d)self.dirt=math.max(0,self.dirt+d) end}
end
local tractor=machine(10,1,0,0);local trailer=machine(11,1,0,1.4)
local out=machine(12,1,0,4);local other=machine(13,2,0,0)
g_currentMission.vehicleSystem.vehicles={tractor,trailer,out,other}
for i=1,8 do g_currentMission.time=i*250;W.onUpdate(wash,250);W.onUpdate(wash2,250);W.onUpdate(foreignWash,250) end
check(near(source.yardWater.meter,250/30),"shared source max rate")
check(near(charged,source.yardWater.meter*2.5/1000),"water billed exactly")
check(tractor.dirt<1 and trailer.dirt<1,"tractor and trailer washed")
check(out.dirt==1 and other.dirt==1,"out-of-zone and foreign untouched")
check(wash.yardWater.state==W.STATE.WASHING and visuals[302],"spray triggers")
check(wash2.yardWater.buffer>0,"second consumer gets share")
check(foreignWash.yardWater.buffer==0,"other farm cannot fill")
W.onDelete(source);wash.yardWater.buffer=0;local dirt=tractor.dirt
g_currentMission.time=2250;W.onUpdate(wash,250)
check(wash.yardWater.state==W.STATE.DRY and visuals[202] and not visuals[302] and tractor.dirt==dirt,"dry pump locks out")
nodes[10][3]=6;nodes[11][3]=6;g_currentMission.time=2500;W.onUpdate(wash,250)
check(wash.yardWater.state==W.STATE.IDLE,"exit stops")
local saved={};local xml={setValue=function(_,k,v)saved[k]=v end,getValue=function(_,k,d)return saved[k] or d end}
wash.yardWater.buffer=625;W.saveToXMLFile(wash,xml,"yardWater",{})
wash.yardWater.buffer=0;W.loadFromXMLFile(wash,xml,"yardWater")
check(wash.yardWater.buffer==625,"save and reload")
W.onOwnerChanged(wash);check(wash.yardWater.buffer==0,"ownership change resets buffer")
print(n.." water checks passed")
