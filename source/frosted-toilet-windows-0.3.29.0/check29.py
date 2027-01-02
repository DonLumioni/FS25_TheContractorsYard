import sys; sys.argv=["x","/home/user/y29/"]; sys.path.insert(0,"/tmp/fr"); import frost,sh,re,numpy as np, xml.dom.minidom as D, subprocess
for n in frost.ROOMS:
    a=frost.S.load(f"/home/user/y28/i3d/{n}.i3d.shapes"); b=frost.S.load(f"/home/user/y29/i3d/{n}.i3d.shapes"); assert a==b[:-1] and len(b)==len(a)+1
    q=sh.full(b[-1][1]); x=open(f"/home/user/y29/i3d/{n}.i3d",encoding="iso-8859-1").read(); D.parseString(x.encode("iso-8859-1")); ids=re.findall(r'shapeId="(\d+)"',x); assert str(q.id) in ids
    nd=re.findall(r'nodeId="(\d+)"',x); assert len(nd)==len(set(nd)); print(n,"ok",q.name,q.id,len(q.idx),q.P.min(0).round(2),q.P.max(0).round(2),[k for k,_ in q.parts])
print(subprocess.run("diff -rq /home/user/y28 /home/user/y29",shell=True,capture_output=True,text=True).stdout)
