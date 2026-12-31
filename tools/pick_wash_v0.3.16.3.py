# pick.py <Yard 0.3.16.2 zip> <new zip>
# The build menu can only select (and sell) a building through its "pick" parts, group 0x2000. The wash bay
# and the MWC-250 had none. They get one for each solid part, in the same shape and place. The new nodes go
# inside the "collision" group, so no node index in the XML files moves. Other files are copied unchanged.
import re, sys, zipfile
src, dst = sys.argv[1:3]
def pick(text):
    group = re.search(r'( *<TransformGroup nodeId="\d+" name="collision">\r?\n)(.*?)( *</TransformGroup>)', text, re.S)
    nodes = re.findall(r'[ \t]*<Shape [^\n]*\n', group[2]); assert nodes and "".join(nodes) == group[2]
    last = max(int(n) for n in re.findall(r'nodeId="(\d+)"', text)); new = ""
    for i, line in enumerate(nodes, 1):
        line, n = re.subn('collisionFilterGroup="0x1024" collisionFilterMask="0xfffffbff"', 'collisionFilterGroup="0x2000" collisionFilterMask="0x0" density="0.0001"', line); assert n == 1
        new += re.sub(r'name="(\w+)"', r'name="pickCollision"', re.sub(r'nodeId="\d+"', f'nodeId="{last + i}"', line))
    return text[:group.end(2)] + new + text[group.end(2):]
with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as b:
    for e in a.infolist():
        d = a.read(e)
        if e.filename in ("i3d/agriculturalWashBay.i3d", "i3d/mwc250.i3d"): d = pick(d.decode()).encode()
        if e.filename == "modDesc.xml": assert d.count(b"0.3.16.2") == 1; d = d.replace(b"0.3.16.2", b"0.3.16.3")
        b.writestr(e, d)
