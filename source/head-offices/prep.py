import sys, os; from PIL import Image, ImageDraw, ImageFont, ImageEnhance
M="/tmp/off/images/"
for n,p in dict(brick="colour/officeWalls_1.dds",brickN="colour/officeWalls_1_normal.dds",larch="colour/officeWalls_3.dds",larchN="colour/officeWalls_3_normal.dds",buff="colour/officeWalls_2.dds",buffN="colour/officeWalls_2_normal.dds",black="colour/officeWalls_4.dds",blackN="colour/officeWalls_4_normal.dds",stone="colour/officeWalls_7.dds",stoneN="colour/officeWalls_7_normal.dds",planks="art/officePlanks.dds").items(): Image.open(M+p).convert("RGB").save(f"tex/{n}.png")
b=Image.open(M+"art/companyBadgeRound.dds").convert("RGBA"); print(b.size,b.getextrema())
b.save("tex/badge.png")
im=Image.new("RGB",(2800,310),(30,33,36)); d=ImageDraw.Draw(im); F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; d.text((1400,150),"YOUR COMPANY NAME",font=ImageFont.truetype(F,170),fill=(240,240,236),anchor="mm"); im.save("tex/name.png")
b.resize((600,600)).save("/tmp/ho/out/b.png")
