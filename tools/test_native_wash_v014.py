"""Offline Lua 5.4 mock lifecycle checks, no GIANTS runtime available."""
import ctypes as C, zipfile, sys
lib=C.CDLL('liblua5.4.so.0')
lib.luaL_newstate.restype=C.c_void_p
lib.luaL_openlibs.argtypes=[C.c_void_p]
lib.luaL_loadstring.argtypes=[C.c_void_p,C.c_char_p]; lib.luaL_loadstring.restype=C.c_int
lib.lua_pcallk.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_longlong,C.c_void_p];lib.lua_pcallk.restype=C.c_int
lib.lua_tolstring.argtypes=[C.c_void_p,C.c_int,C.c_void_p];lib.lua_tolstring.restype=C.c_char_p
lib.lua_close.argtypes=[C.c_void_p]
z=zipfile.ZipFile(sys.argv[1])
script=z.read('scripts/PlaceableYardWater.lua').decode()
mock=r'''
local count, deletes, starts, stops, rates, maxs = 0,0,0,0,{},{}
local template={shape=1}
local available=true
g_particleSystemManager={getParticleSystem=function(_,name) assert(name=="WASHER_WATER"); if available then return template end end}
getGeometry=function(node) return node+100 end
getNumOfChildren=function(node) assert(node==100);return 18 end
getChildAt=function(node,i) return 200+i end
setNumOfParticlesToEmitPerMs=function(geometry,rate) assert(geometry~=101);rates[geometry]=rate end
setMaxNumOfParticles=function(geometry,max) assert(geometry~=101);maxs[geometry]=max end
setVisibility=function() end
ParticleUtil={}
ParticleUtil.copyParticleSystem=function(_,_,source,emitter)
 assert(source==template and emitter>=200 and emitter<=217)
 count=count+1
 return {shape=1000+count,emitterShape=emitter}
end
ParticleUtil.setEmittingState=function(ps,on) assert(ps~=template);if on then starts=starts+1 else stops=stops+1 end;ps.on=on end
ParticleUtil.deleteParticleSystem=function(ps) assert(ps~=template);deletes=deletes+1 end
for _,name in ipairs({"setParticleSystemSpeed","setParticleSystemSpeedRandom","setParticleSystemNormalSpeed","setParticleSystemTangentSpeed","setParticleLifespan","setEmitCountScale","setParticleSystemSpriteScaleX","setParticleSystemSpriteScaleY","setParticleSystemVelocityScale"}) do
 ParticleUtil[name]=function(ps,v) assert(ps~=template and type(v)=="number") end
end
ParticleUtil.getParticleSystemSpriteScaleX=function() return 0.2 end
ParticleUtil.getParticleSystemSpriteScaleY=function() return 0.2 end
local s={spray=100,kind="wash",state=W.STATE.IDLE,ready=true}
local p={yardWater=s,isClient=true,raiseActive=function() end}
applyVisuals(p); assert(count==0)
s.state=W.STATE.WASHING;applyVisuals(p)
assert(count==18 and starts==18 and s.nativeEmitting)
for i=1,18 do assert(rates[1100+i]>0 and maxs[1100+i]<=160) end
applyVisuals(p);assert(count==18 and starts==18)
s.state=W.STATE.DRY;applyVisuals(p);assert(not s.nativeEmitting and stops==36)
s.state=W.STATE.WASHING;applyVisuals(p);assert(count==18 and starts==36)
W.onDelete(p);assert(deletes==18 and not s.nativeParticles)
local server={yardWater={kind="wash",state=W.STATE.WASHING,ready=true,spray=100},isClient=false}
applyVisuals(server);assert(count==18)
available=false
local q={yardWater={kind="wash",state=W.STATE.WASHING,ready=true,spray=100},isClient=true,raiseActive=function() end}
applyVisuals(q);assert(count==18 and q.yardWater.nativeWarned)
available=true;updateVisuals(q,q.yardWater,2000);assert(count==36 and q.yardWater.nativeEmitting)
W.onDelete(q);assert(deletes==36)
local originalCopy=ParticleUtil.copyParticleSystem
ParticleUtil.copyParticleSystem=function(a,b,c,d)
 if count==39 then error("simulated clone error") end
 return originalCopy(a,b,c,d)
end
local f={yardWater={kind="wash",state=W.STATE.WASHING,ready=true,spray=100},isClient=true,raiseActive=function() end}
applyVisuals(f);assert(f.yardWater.nativeFailed and f.yardWater.nativeParticles==nil and deletes==39)
updateVisuals(f,f.yardWater,2000);assert(count==39)
local buffer,delivered,share=W.draw(1,120,1000);assert(buffer==0 and delivered==1 and share==0.5)
print("PASS: Lua compilation, idle/wash/dry/restart, cleanup, dedicated server skip, template retry, partial failure cleanup, water draw")
'''
L=lib.luaL_newstate();lib.luaL_openlibs(L)
rc=lib.luaL_loadstring(L,(script+'\n'+mock).encode())
if rc==0:rc=lib.lua_pcallk(L,0,0,0,0,None)
if rc:raise RuntimeError(lib.lua_tolstring(L,-1,None).decode())
lib.lua_close(L)
