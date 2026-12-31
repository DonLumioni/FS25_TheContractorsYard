"""Yard 0.3.15.0: the Control Centre wall screen in place of the job board in both furnished head offices. python3 yard15.py <unpacked 0.3.14.0>"""
import sys
for p,a,b in (('modDesc.xml','<version>0.3.14.0<','<version>0.3.15.0<'),
 ('xml/headOffice.xml','<item filename="xml/jobBoard.xml" translation="0.06 0.01 -3.6" turn="90"/>','<item filename="xml/controlScreenLarge.xml" translation="0.06 0.01 -4.25" turn="90"/>'),
 ('xml/stoneFarmhouse.xml','<item filename="xml/jobBoard.xml" translation="4.24 0.01 0.2" turn="-90"/>','<item filename="xml/controlScreen.xml" translation="4.24 0.01 -0.12" turn="-90"/>')):
    p=sys.argv[1]+'/'+p;s=open(p,encoding='utf-8',newline='').read();assert s.count(a)==1,p;open(p,'w',encoding='utf-8',newline='').write(s.replace(a,b))
