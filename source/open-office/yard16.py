"""Yard 0.3.16.0: the open office with its control centre section in the furnished modern head office. python3 yard16.py <unpacked 0.3.15.0>"""
import sys,re
D=sys.argv[1]+'/'
p=D+'modDesc.xml';s=open(p,encoding='utf-8',newline='').read();assert s.count('<version>0.3.15.0<')==1;open(p,'w',encoding='utf-8',newline='').write(s.replace('<version>0.3.15.0<','<version>0.3.16.0<'))
p=D+'xml/headOffice.xml';s=open(p,encoding='utf-8',newline='').read();nl='\r\n' if '\r\n' in s else '\n'
item=lambda k,x,z,t:f'        <item filename="xml/{k}.xml" translation="{x} 0.01 {z}" turn="{t}"/>'+nl
# all of the operations office, x 0 to 5.95
rows=re.findall(r' *<item filename="xml/\w+\.xml" translation="[\d.]+ 0\.01 [^"]+" turn="[^"]+"/>\r?\n',s);old=[r for r in rows if float(re.search(r'translation="(\S+)',r).group(1))<=5.95];assert len(old)==13,len(old)
first=s.index(old[0])
for r in old: assert s.count(r)==1;s=s.replace(r,'')
NEW=[('controlWallPanel',.06,-3.59,90),('controlScreenLarge',.06,-3.59,90),('controlScreenHarvest',.06,-5.23,90),('controlScreenCare',.06,-1.95,90),('controlCarpet',2.24,-3.57,0),
 ('controlDesk',2.35,-3.55,90),('officeChair',3.30,-2.95,-97),('officeChair',3.28,-4.2,-84),
 ('computerDesk',1.62,3.05,0),('officeChair',1.62,4.02,176),('financeDesk',4.72,3.05,0),('officeChair',4.72,4.0,-172),
 ('printer',5.6,-5.2,-90),('waterCooler',5.7,-4.3,-90),('plant',5.5,-2.35,0),('plant',.45,5.3,0),('plant',5.5,5.3,0)]
s=s[:first]+''.join(item(*n) for n in NEW)+s[first:]
a='name="Furnished" price="21500"';assert s.count(a)==1;s=s.replace(a,'name="Furnished" price="23000"')
open(p,'w',encoding='utf-8',newline='').write(s)
