"""Wash bay and water connection: the test area's end becomes a part of its start, as the game wants it, and both models
are written as text for GIANTS' converter. Arguments: the pristine Yard folder, the new Yard folder (changed in place)."""
import re, sys
OLD, NEW = sys.argv[1:3]
for key in ("agriculturalWashBay", "mwc250"):
    t = open(f"{OLD}/i3d/{key}.i3d", encoding="utf-8").read(); g = lambda n: re.search(rf'[ \t]*<TransformGroup nodeId="(\d+)" name="{n}" translation="([^"]+)" ?/>\r?\n?', t); a, b = g("testStart"), g("testEnd")
    if not (a and b): raise SystemExit('no test area in ' + key)
    if 1:
        p, q = ([float(v) for v in m[2].split()] for m in (a, b)); d = " ".join(f"{v - u:g}" for u, v in zip(p, q))
        t = t.replace(b[0], "").replace(a[0], f'<TransformGroup nodeId="{a[1]}" name="testStart" translation="{a[2]}">\n<TransformGroup nodeId="{b[1]}" name="testEnd" translation="{d}"/>\n</TransformGroup>\n'); open(f"{NEW}/i3d/{key}.i3d", "w", encoding="utf-8", newline="").write(t)
    x = open(f"{NEW}/xml/{key}.xml", encoding="utf-8").read(); n = {m[1]: int(m[2]) for m in re.finditer(r'id="(\w+)" node="0(?:&gt;|>)(\d+)"', x)}; s, e = n["testStart"], n.get("testEnd")
    if "testEnd" in n:
        x = re.sub(r'(id="testEnd" node="0(?:&gt;|>))\d+"', rf'\g<1>{s}|0"', x)
        for k, v in n.items():
            if v > e: x = re.sub(rf'(id="{k}" node="0(?:&gt;|>)){v}"', rf'\g<1>{v - 1}"', x)
    if key[0] == "a": x = re.sub(r'reach="(?:1\.6|2\.7)"', 'reach="3.2"', x); x = re.sub(r'reach="(?:2|3\.4)"', 'reach="4.4"', x)
    x = x if x.endswith("\n") else x + "\n"; open(f"{NEW}/xml/{key}.xml", "w", encoding="utf-8", newline="").write(x)
