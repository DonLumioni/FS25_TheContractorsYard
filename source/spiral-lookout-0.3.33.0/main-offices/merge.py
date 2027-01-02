"""Takes the new model of a main office, and only the parts of its settings that belong to it (lamps, rooms with lights of their own, names of the switches, places of the parts).
The furniture, prices and everything else stay as they are. Arguments: building, folder the builder wrote to, Yard folder."""
import re, sys, shutil
K, A, B = sys.argv[1:4]; a, b = (open(f"{p}/xml/{K}.xml", encoding="utf-8").read() for p in (A, B))
cut = lambda s, t: re.search(rf"    <{t}[ >].*?</{t}>\n", s, re.S)[0]
for t in ("lights", "i3dMappings") + (("yardColour", "yardLogo", "yardAward") if K == "headOffice" else ()) + (("animatedObjects",) if K == "headOffice" else ()): b = b.replace(cut(b, t), cut(a, t))
p = re.search(r"    <yardPrompts [^\n]*\n", a)[0]; b = re.sub(r"    <yardPrompts [^\n]*\n(?:    <yardAutoLights>.*?</yardAutoLights>\n)?", lambda _: p + cut(a, "yardAutoLights"), b, flags=re.S)
open(f"{B}/xml/{K}.xml", "w", encoding="utf-8", newline="\n").write(b); shutil.copy(f"{A}/i3d/{K}.i3d", f"{B}/i3d/{K}.i3d")
if K == "headOffice":      # the line about the building, and the darker wall round the doors
    b = re.sub(r"<functions>.*?</functions>", lambda _: re.search(r"<functions>.*?</functions>", a)[0], b); open(f"{B}/xml/{K}.xml", "w", encoding="utf-8", newline="\n").write(b)
    for i in (1, 2, 3): shutil.copy(f"{A}/images/colour/yardEntrance_{i}.dds", f"{B}/images/colour/")
