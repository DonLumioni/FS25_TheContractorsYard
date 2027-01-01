import io,numpy as np
from PIL import Image
def save_dds(im, p):
    im = im.convert("RGB"); levels = []; n = im.width
    while n >= 1: q = io.BytesIO(); im.resize((max(n, 4),) * 2, Image.LANCZOS).save(q, "DDS", pixel_format="DXT1"); levels.append(q.getvalue()); n //= 2
    h = bytearray(levels[0][:128]); get = lambda o: int.from_bytes(h[o:o + 4], "little")
    for o, v in ((8, get(8) | 0x20000), (28, len(levels)), (108, get(108) | 0x400008)): h[o:o + 4] = v.to_bytes(4, "little")
    open(p, "wb").write(bytes(h) + b"".join(l[128:] for l in levels))
for a,b in (("farmStone","farmStone"),("farmStone_normal","farmStone_normal")):
    o=Image.open(f"/tmp/w/yard/images/art/{b}.dds"); n=Image.open(f"/tmp/w/pics/{a}.png").convert("RGB"); print(b,o.size,np.asarray(o.convert("RGB")).mean((0,1)),n.size,np.asarray(n).mean((0,1)))
    save_dds(n,f"/tmp/w/new/images/art/{b}.dds")
    o.convert("RGB").resize((600,600)).save(f"/tmp/w/old_{b}.png"); n.resize((600,600)).save(f"/tmp/w/new_{b}.png")
import os; print(os.path.getsize("/tmp/w/yard/images/art/farmStone.dds"),os.path.getsize("/tmp/w/new/images/art/farmStone.dds"))
