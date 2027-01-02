"""Wash bay 0.3.21.0. Arguments: the text model wash19.py writes, the new text model, the folder of the mod (for the new pictures).
The pump's cabinet is hollow now, with a door to open and the pump, its pressure vessel and the water valve inside; the two name plates and the gauge carry the made-up maker's name."""
import os, re, subprocess, sys, tempfile; from PIL import Image, ImageDraw, ImageFont
IN, OUT, MOD = sys.argv[1:4]; kit = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wash19.py"), encoding="utf-8").read(); kit = kit[:kit.index("# ---------- what goes")].replace("BAY, PUMP, OUT = sys.argv[1:4]", "BAY = PUMP = sys.argv[1]; OUT = sys.argv[2]"); exec(kit)
P = np.array((PX, PY, PZ)); HINGE = P + (-.721, 0, .47); STEM = P + (.04, .80, 0); WAS = P + (.56, .65, 0)          # the valve: where it is now, where its parts were outside
IDS = dict(steelDark=4, zinc=5, steel=7, brass=8, rubber=9, greenDark=10, green=11, warning=12, nameplate=13, red=70, gauge=71); BODY, DOOR, WHEEL = {}, {}, {}; seen = dict(door=0, wheel=0, gone=0)
def give(D, m, V, T): q = D.setdefault(m, [[], [], 0]); q[0].append(np.asarray(V, float)); q[1].append(np.asarray(T, int) + q[2]); q[2] += len(V)
def tidy(V, T): u = np.unique(T); to = np.zeros(len(V), int); to[u] = range(len(u)); return V[u], to[T]
for key, i in IDS.items():
    name, V, T = read(text, i)
    for t in pieces(V, T):
        v, f = tidy(V, T[t]); a, b = v[:, :3].min(0) - P, v[:, :3].max(0) - P; pump = a[0] > -.77
        if pump and key == "greenDark" and b[1] - a[1] > 1.1: seen["gone"] += 1; continue                          # the solid cabinet
        if pump and b[0] < .24 and a[2] > .41 and not (key == "zinc" and a[1] > 1.3): give(DOOR, key, np.c_[v[:, :3] - HINGE, v[:, 3:]], f); seen["door"] += 1; continue      # all that sits on the door (not the strip along the roof)
        if pump and a[0] > .43 and .5 < a[1] and b[1] < .78 and b[0] < .69:                                          # hand wheel and stem go inside; the brass body stays and has a twin inside
            if key == "brass" and len(t) == 92: give(BODY, key, v, f); give(BODY, key, np.c_[v[:, :3] + STEM - WAS, v[:, 3:]], f); continue
            if a[2] > .09 and key in ("red", "zinc", "brass", "steelDark") and not (key in ("zinc", "steelDark") and b[2] < .2): give(WHEEL, key, np.c_[v[:, :3] - WAS, v[:, 3:]], f); seen["wheel"] += 1; continue
        give(BODY, key, v, f)
print(seen); NEW = BODY
def b_(m, x0, x1, y0, y1, z0, z1): box(m, *(np.array((x0, x1, y0, y1, z0, z1)) + np.repeat(P, 2)))
q = lambda *p: P + p
# ---------- the cabinet: five sheets and a frame the door shuts on ----------
X0, X1, Y0, Y1, Z0, Z1 = -.735, .235, .12, 1.28, -.42, .42; t = .018
b_("greenDark", X0, X1, Y0, Y1, Z0, Z0 + t); b_("greenDark", X0, X0 + t, Y0, Y1, Z0 + t, Z1); b_("greenDark", X1 - t, X1, Y0, Y1, Z0 + t, Z1); b_("greenDark", X0 + t, X1 - t, Y0, Y0 + .03, Z0 + t, Z1); b_("greenDark", X0 + t, X1 - t, Y1 - .012, Y1, Z0 + t, Z1)
f = .042
for a in ((X0 + t, X0 + t + f, Y0 + .03, Y1 - .012), (X1 - t - f, X1 - t, Y0 + .03, Y1 - .012), (X0 + t + f, X1 - t - f, Y0 + .03, Y0 + .03 + f), (X0 + t + f, X1 - t - f, Y1 - .012 - f, Y1 - .012)): b_("greenDark", *a, Z1 - .02, Z1)
g = .012; o = (X0 + t + f, X1 - t - f, Y0 + .03 + f, Y1 - .012 - f)
for a in ((o[0] - g, o[0], o[2] - g, o[3] + g), (o[1], o[1] + g, o[2] - g, o[3] + g), (o[0], o[1], o[2] - g, o[2]), (o[0], o[1], o[3], o[3] + g)): b_("rubber", *a, Z1 - .001, Z1 + .006)      # seal round the opening, pressed a little by the door
# ---------- inside: from the supply down through the valve into the pump, up into the vessel, out to the bay ----------
r = .045; yp = .40; z = .1; xs = STEM[0] - PX; spin("steelDark", q(X1 - t + .001, 1.13, z), (-1, 0, 0), [(0, 0), (0, .095), (.014, .095), (.014, .05)], 28); ring(q(X1 - t - .013, 1.13, z), (-1, 0, 0), .076, 6)
pipe("steel", [q(X1 - t, 1.13, z), q(xs, 1.13, z), q(xs, .872, z)], r, .09); pipe("steel", [q(xs, .728, z), q(xs, yp, z), q(-.06, yp, z)], r, .09)
for y in (.893, .707): joint(q(xs, y, z), (0, 1, 0), r, .083)
spin("greenDark", q(-.03, yp, z), (-1, 0, 0), [(-.03, .055), (-.02, .062), (0, .062), (.004, .118), (.012, .126), (.088, .126), (.098, .116), (.10, .05)], 36); ring(q(-.0345, yp, z), (1, 0, 0), .098, 8, pi / 8, r=.008)                      # the pump
spin("green", q(-.128, yp, z), (-1, 0, 0), [(0, .06), (.01, .106), (.02, .11), (.225, .11), (.235, .104), (.235, .114), (.27, .108), (.285, .085), (.285, 0)], 36)                                                          # its motor
for a in np.linspace(.2, 2 * pi + .2, 21)[:-1]:
    c, s = np.cos(a), np.sin(a)
    if s < .86: m = [q(-x, yp + c_ * s + e * c, z + c_ * c - e * s) for x in (.158, .345) for c_, e in ((.108, -.003), (.124, -.003), (.124, .003), (.108, .003))]; face("green", [m[1], m[2], m[6], m[5]]); face("green", [m[0], m[1], m[5], m[4]][::-1]) if 0 else None; [face("green", w) for w in ([m[5], m[6], m[7], m[4]], [m[2], m[1], m[0], m[3]], [m[2], m[3], m[7], m[6]], [m[0], m[1], m[5], m[4]])]      # cooling ribs
b_("steelDark", -.32, -.16, yp + .10, yp + .175, z - .05, z + .05); b_("greenDark", -.325, -.155, yp + .175, yp + .183, z - .055, z + .055); spin("rubber", q(-.24, yp + .135, z + .05), (0, 0, 1), [(0, .014), (.012, .014), (.014, .008), (.014, 0)], 14)
b_("steelDark", -.40, -.03, .15, .168, z - .13, z + .13)
for x in (-.36, -.17): b_("steelDark", x, x + .05, .168, yp - .095, z - .07, z + .07); [bolt(q(x + .025, .1675, z + s * .1), (0, 1, 0), r=.009, h=.011) for s in (-1, 1)]
xv, zv = -.575, 0.; spin("steel", q(xv, .15, zv), (0, 1, 0), [(0, 0), (0, .085), (.012, .085), (.012, .06), (.05, .06)], 28); spin("cream", q(xv, .19, zv), (0, 1, 0), [(0, .05), (.02, .09), (.055, .112), (.62, .112), (.66, .095), (.685, .055), (.695, 0)], 36); spin("steelDark", q(xv, .535, zv), (0, 1, 0), [(-.014, .1115), (-.014, .1155), (.014, .1155), (.014, .1115)], 36)      # the pressure vessel
spin("steelDark", q(xv, .88, zv), (0, 1, 0), [(0, .02), (.03, .02), (.034, .014), (.034, 0)], 16)
xd = -.085; r2 = .028; pipe("steel", [q(xd, yp + .11, z), q(xd, .74, z), q(xv + .09, .74, z)], r2, .07); joint(q(xd, .585, z), (0, 1, 0), r2, .062); joint(q(-.30, .74, z), (1, 0, 0), r2, .062)
pipe("steel", [q(xv + .02, .74, z), q(xv + .10, .74, z)], r2 + .012, 0, 20)
spin("steelDark", q(X0 + t - .001, .57, 0), (1, 0, 0), [(0, 0), (0, .095), (.014, .095), (.014, .05)], 28); pipe("steel", [q(X0 + t, .57, 0), q(xv - .10, .57, 0)], .055, 0)
pipe("rubber", [q(-.24, yp + .12, z - .05), q(-.24, yp + .12, -.37), q(-.24, .98, -.37)], .009, .05, 10); b_("steelDark", -.33, -.15, .98, 1.18, -.402, -.33); b_("green", -.322, -.158, .99, 1.17, -.331, -.326); spin("red", q(-.24, 1.05, -.326), (0, 0, 1), [(0, .02), (.012, .018), (.012, 0)], 16)      # cable and switch box
NEW.setdefault("red", NEW.get("red", [[], [], 0]))
# ---------- pictures: the maker's name on both plates and on the gauge ----------
B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"; R_ = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
def dds(im, name):
    with tempfile.NamedTemporaryFile(suffix=".png") as w: im.convert("RGB").save(w.name); subprocess.run(["convert", w.name, "-define", "dds:compression=dxt1", "-define", "dds:mipmaps=9", "-define", "dds:cluster-fit=true", f"DDS:{MOD}/images/yardWater/{name}.dds"], check=True)
def plate(name, size, small):
    im = Image.open(f"{MOD}/images/yardWater/nameplate.dds").convert("RGB").resize((1024, 256), Image.LANCZOS); d = ImageDraw.Draw(im); ink = (24, 46, 36)
    w = lambda s, n, font: ImageFont.truetype(font, n)
    f1 = w(0, size, B); d.text((512, 84), "SLUICEWELL", ink, f1, anchor="mm"); d.text((512, 198), small, (40, 48, 44), w(0, 54, R_), anchor="mm"); dds(im, name)
plate("plateBay", 118, "Torrent 600 wash bay"); plate("platePump", 118, "P-250 booster pump")
im = Image.open(f"{MOD}/images/yardWater/gauge.dds").convert("RGB"); d = ImageDraw.Draw(im); d.rectangle((215, 368, 297, 396), fill=im.getpixel((256, 410))); d.text((256, 383), "SLUICEWELL", (60, 64, 58), ImageFont.truetype(B, 19), anchor="mm"); dds(im, "gaugeSluicewell")
# ---------- write it ----------
def put(i, s):
    global text; text, n = re.subn(SET % i, lambda _: s, text, count=1, flags=re.S); assert n == 1, i
j = lambda D, m: tidy(np.concatenate(D[m][0]), np.concatenate(D[m][1])); cream = NEW.pop("cream"); names = {"red": "body_red", "gauge": "body_gauge"}
door_plate = DOOR.pop("nameplate"); assert door_plate[2] and len(DOOR["green"][0]) == 9
for key, i in IDS.items(): put(i, write("body_" + key, i, *j(NEW, key))) if key in NEW else None
left = set(IDS) - set(NEW); print("only on the door or wheel now:", left)
for key in left: text = re.sub(SET % IDS[key], "", text, flags=re.S); text, n = re.subn(rf'\s*<Shape nodeId="\d+" name="body_{key}"[^>]*>', "", text); assert n == 1
text = text.replace("../images/yardWater/nameplate.dds", "../images/yardWater/plateBay.dds").replace("../images/yardWater/gauge.dds", "../images/yardWater/gaugeSluicewell.dds").replace("  </Files>", '    <File fileId="28" filename="../images/yardWater/platePump.dds" />\n  </Files>').replace("  </Materials>", '    <Material name="platePump" materialId="27" diffuseColor="1.00000 1.00000 1.00000 1.00000" specularColor="0.06 1 0">\n      <Texture fileId="28" />\n    </Material>\n  </Materials>')
# the two dots of ink gave the letters that the game drew their colour; the letters are in the pictures now, so the dots are hidden (kept, so that every part keeps its place)
MAT = dict(steelDark=6, zinc=20, steel=5, brass=14, rubber=15, greenDark=12, green=11, warning=22, platePump=27, red=16, cream=13); shapes = ""; sid = 80; nid = 340; VIS = ' castsShadows="true" receiveShadows="true"'
def node(name, V, T, mat, extra=VIS, at=None):
    global shapes, sid, nid; shapes += write(name, sid, V, T) + "\n"; s = f'<Shape nodeId="{nid}" name="{name}"{"" if at is None else chr(32) + "translation=" + chr(34) + " ".join(f"{v:.5f}" for v in at) + chr(34)} shapeId="{sid}" materialIds="{mat}"{extra}/>\n'; sid += 1; nid += 1; return s
def group(name, at, inner): global nid; nid += 1; return f'<TransformGroup nodeId="{nid - 1}" name="{name}" translation="{" ".join(f"{v:.5f}" for v in at)}">\n{inner}</TransformGroup>\n'
DOOR["platePump"] = door_plate; HID = ' nonRenderable="true" castsShadows="false" receiveShadows="false"'
def cube(x0, x1, y0, y1, z0, z1): NEW.pop("solid", None); box("solid", x0, x1, y0, y1, z0, z1); w = NEW.pop("solid"); return np.concatenate(w[0]), np.concatenate(w[1])
inner = "".join(node("pumpDoor_" + k, *j(DOOR, k), MAT[k]) for k in DOOR) + node("pumpDoorCollision", *cube(.003, .939, .138, 1.262, -.05, .0), 6, ' kinematic="true" collisionFilterGroup="0x100000" collisionFilterMask="0x100000"' + HID); tail = group("pumpDoor", HINGE, inner)
tail += group("waterValve", STEM, "".join(node("waterValve_" + k, *j(WHEEL, k), MAT[k]) for k in WHEEL))
TR = ' static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="0x100000"' + HID
# the game offers the prompt whose trigger is nearest: left of the middle the door, right of it the valve
tail += node("pumpDoorTrigger", *cube(-.75, 1.55, -1, 1.2, -.35, 1.0), 6, TR, q(-.90, .9, .75)); tail += node("waterValveTrigger", *cube(-.62, .55, -1, 1.2, -.35, .75), 6, TR, q(.20, .9, .75))
text = text.replace("</Shapes>", shapes + "</Shapes>"); i = text.rindex("</TransformGroup>"); text = text[:i] + tail + text[i:]
def into(grp, s):
    global text; i = text.index("<Scene"); a = re.search(rf'<TransformGroup [^>]*name="{grp}"[^>]*>', text[i:]); e = text.index("</TransformGroup>", i + a.end()); text = text[:e] + s + text[e:]
into("body", node("body_cream", *tidy(np.concatenate(cream[0]), np.concatenate(cream[1])), 13)) if 0 else None
text = text.replace("</Shapes>", write("body_cream", 79, *tidy(np.concatenate(cream[0]), np.concatenate(cream[1]))) + "\n</Shapes>"); into("body", f'<Shape nodeId="339" name="body_cream" shapeId="79" materialIds="13"{VIS}/>\n')
text = re.sub(r'( name="testStart" translation="[^"]+") ?/>\s*(<TransformGroup [^>]*name="testEnd"[^>]*/>)', r'\1>\n\2\n</TransformGroup>', text)          # testEnd belongs inside testStart
assert text.count('name="ink" visibility="true"') == 1; text = text.replace('name="ink" visibility="true"', 'name="ink" visibility="false"')
open(OUT, "w", encoding="utf-8", newline="").write(text)
