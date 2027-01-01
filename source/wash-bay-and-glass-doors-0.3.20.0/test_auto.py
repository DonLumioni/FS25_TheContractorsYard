"""Runs the real PlaceableYardAutoLights.lua with a pretend game. Argument: the Yard folder. For every building with such rooms: walks a player in and out, tries both light settings, a second player, deleting."""
import sys, re, glob, math, lupa.lua51 as L_, xml.dom.minidom as md
Y = sys.argv[1]; bad = 0
def ok(c, t):
    global bad
    if not c: bad += 1; print("  WRONG:", t)
for f in sorted(glob.glob(Y + "/xml/*.xml")):
    x = md.parse(f); rooms = x.getElementsByTagName("room")
    if not rooms: continue
    ids = {e.getAttribute("id") for e in x.getElementsByTagName("i3dMapping")}; lit = {e.getAttribute("node") for e in x.getElementsByTagName("lights")[0].getElementsByTagName("light")}
    for r in rooms:
        for c in r.childNodes:
            if c.nodeType == 1: ok(c.getAttribute("node") in ids, c.getAttribute("node") + " has no place"); ok(c.getAttribute("node") not in lit, c.getAttribute("node") + " also hangs on a switch")
        ok({c.tagName for c in r.childNodes if c.nodeType == 1} == {"low", "high"}, "both settings")
    L = L_.LuaRuntime(); G = L.globals()
    R = [dict(a=r.getAttribute("from"), b=r.getAttribute("to"), low=[c.getAttribute("node") for c in r.getElementsByTagName("low")], high=[c.getAttribute("node") for c in r.getElementsByTagName("high")]) for r in rooms]
    val = {}
    for i, r in enumerate(R):
        k = f"placeable.yardAutoLights.room({i})"; val[k + "#from"], val[k + "#to"] = r["a"], r["b"]
        for p in ("low", "high"):
            for j, n in enumerate(r[p]): val[f"{k}.{p}({j})#node"] = n
    G.val = L.table_from(val)
    L.execute(r'''XMLValueType={STRING=1,NODE_INDEX=2}; SpecializationUtil={registerEventListener=function() end}; Logging={xmlWarning=function(...) error("warning") end}
      vis={}; function setVisibility(n,v) vis[n]=v end; function entityExists(n) return n~=0 end
      pos={}; function getWorldTranslation(n) return unpack(pos[n]) end
      local c,s=math.cos(.7),math.sin(.7); function worldToLocal(_,x,y,z) x,y,z=x-50,y-10,z-70 return x*c-z*s,y,x*s+z*c end
      function toWorld(x,y,z) return x*c+z*s+50,y+10,-x*s+z*c+70 end
      ups={}; g_currentMission={playerSystem={players={}},addUpdateable=function(_,u) ups[u]=true end,removeUpdateable=function(_,u) ups[u]=nil end}
      high=true
      b={isClient=true,rootNode=1,getUseHighProfile=function() return high end,xmlFile={getValue=function(_,k) return val[k] end,iterate=function(_,p,f) local i=0 while true do local k=p.."("..i..")" if val[k.."#from"]==nil and val[k.."#node"]==nil then break end f(i,k) i=i+1 end end}}
      function go(ms) for i=1,math.ceil(ms/16) do for u in pairs(ups) do u:update(16) end end end''')
    L.execute(open(Y + "/scripts/PlaceableYardAutoLights.lua").read()); L.execute("PlaceableYardAutoLights.onLoad(b)"); on = lambda n: bool(G.vis[n]); alln = [n for r in R for p in ("low", "high") for n in r[p]]
    ok(not any(map(on, alln)), "dark at first"); L.execute("PlaceableYardAutoLights.onFinalizePlacement(b); pl={rootNode=7}; g_localPlayer=pl; g_currentMission.playerSystem.players={pl,{rootNode=8}}; pos[7]={0,0,0}; pos[8]={0,0,0}; go(500)"); ok(not any(map(on, alln)), "dark with nobody near")
    at = lambda who, x, y, z: L.execute(f"pos[{who}]={{toWorld({x},{y},{z})}}")
    for i, r in enumerate(R):
        a, c = ([float(v) for v in r[k].split()] for k in "ab"); m = [(p + q) / 2 for p, q in zip(a, c)]; m[1] = .9
        at(7, *m); L.execute("go(200)"); ok(all(map(on, r["high"])) and not any(map(on, r["low"])), "on when somebody is in"); ok(not any(on(n) for k, q in enumerate(R) if k != i for p in ("low", "high") for n in q[p]), "only this room")
        L.execute("high=false; go(200)"); ok(all(map(on, r["low"])) and not any(map(on, r["high"])), "low setting"); L.execute("high=true; go(200)")
        at(8, *m); at(7, m[0], .9, 30); L.execute("go(3000)"); ok(all(map(on, r["high"])), "on for the second player"); at(8, m[0], .9, 30); L.execute("go(800)"); ok(all(map(on, r["high"])), "stays a moment"); L.execute("go(1200)"); ok(not any(map(on, alln)), "off again")
        at(7, m[0], 3.9, m[2]); L.execute("go(300)"); ok(not any(map(on, alln)), "dark for somebody upstairs"); at(7, m[0], .9, 30)
    L.execute("PlaceableYardAutoLights.onDelete(b); n=0; for _ in pairs(ups) do n=n+1 end"); ok(G.n == 0, "stops when sold"); print(f.split("/")[-1], len(R), "rooms tried")
print("all good" if not bad else f"{bad} wrong"); sys.exit(bool(bad))
