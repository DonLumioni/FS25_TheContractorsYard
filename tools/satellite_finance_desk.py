# finance.py <Yard zip> <old version> <new version> <new zip>: the modern satellite office's left desk becomes the finance desk
import sys,copy,zipfile
src,old,new,out=sys.argv[1:]
swap={'xml/satelliteModern.xml':[('xml/computerDesk.xml" translation="-4 0.031 -2.65"','xml/financeDesk.xml" translation="-4 0.031 -2.65"')],
      'modDesc.xml':[(f'<version>{old}</version>',f'<version>{new}</version>')]}
a=zipfile.ZipFile(src)
with zipfile.ZipFile(out,'w') as z:
    for i in a.infolist():
        d=a.read(i)
        for x,y in swap.get(i.filename,[]):
            assert d.count(x.encode())==1,x; d=d.replace(x.encode(),y.encode())
        z.writestr(copy.copy(i),d,compress_type=i.compress_type)
a=zipfile.ZipFile(src);b=zipfile.ZipFile(out)
assert b.testzip() is None and a.namelist()==b.namelist()
print(new,'changed:',[n for n in a.namelist() if a.read(n)!=b.read(n)])
