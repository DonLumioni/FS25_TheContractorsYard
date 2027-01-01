"""Do the names in a building's settings point at the right parts? Arguments: Yard folder, buildings."""
import sys,xml.dom.minidom as md
for key in sys.argv[2:]:
    d=md.parse(f"{sys.argv[1]}/i3d/{key}.i3d"); x=md.parse(f"{sys.argv[1]}/xml/{key}.xml"); bad=0
    k=lambda n:[c for c in n.childNodes if c.nodeType==1]; r=k(d.getElementsByTagName("Scene")[0])[0]
    for e in x.getElementsByTagName("i3dMapping"):
        n=r
        try:
            for q in filter(None,e.getAttribute("node")[2:].split("|")): n=k(n)[int(q)]
            n=n.getAttribute("name")
        except IndexError: n="nothing"
        if n!=e.getAttribute("id"): print("  ",key,e.getAttribute("id"),"->",n)
