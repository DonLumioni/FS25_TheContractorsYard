"""Runs PlaceableYardColour.lua in a stand-in game: every choice of every building takes a picture that is there. Argument: Yard folder."""
import glob, os, re, sys, xml.dom.minidom as md; from lupa import LuaRuntime
Y = sys.argv[1]; n = 0
for p in sorted(glob.glob(Y + "/xml/*.xml")):
    d = md.parse(p); F = d.getElementsByTagName("face"); F = [f for f in F if f.hasAttribute("kind")]
    for f in F:
        kind = f.getAttribute("kind"); count = len(d.getElementsByTagName(kind + "Configuration")); assert count, (p, kind)
        for i in range(1, count + 1):
            L = LuaRuntime(); g = L.globals(); g.A = L.table_from({k: f.getAttribute(k) or None for k in ("node", "kind", "pictures")}); g.BUMPS = f.getAttribute("hasNormal") == "true"; g.INDEX = i
            L.execute('''types={} asked={} g_placeableConfigurationManager={addConfigurationType=function(_,n) types[n]=true end} XMLValueType={} Utils={getFilename=function(f,b) return b..f end}
string.split=function(s,sep) local t={} for w in s:gmatch("%S+") do table.insert(t,w) end return t end getMaterial=function() return 1 end setMaterial=function() end
setMaterialDiffuseMapFromFile=function(m,f) table.insert(asked,f) return m end setMaterialNormalMapFromFile=setMaterialDiffuseMapFromFile''')
            L.execute(open(Y + "/scripts/PlaceableYardColour.lua").read()); L.execute('''PlaceableYardColour.initSpecialization() assert(types[A.kind], A.kind)
PlaceableYardColour.onLoad({isClient=true,baseDirectory="",configurations={[A.kind]=INDEX},xmlFile={iterate=function(_,k,f) f(1,k) end,getValue=function(_,k,default) k=k:match("#(.+)$") if k=="hasNormal" then return BUMPS end return A[k] end}})''')
            asked = list(g.asked.values()); assert len(asked) == 1 + g.BUMPS and all(os.path.exists(f"{Y}/{q}") for q in asked), (p, asked); n += 1
print("colours ok:", n, "choices tried")
