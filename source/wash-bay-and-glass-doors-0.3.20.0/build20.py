"""Yard 0.3.20.0: 0.3.19.0 (sha 4129591a...) with only the version number raised."""
import zipfile,hashlib,sys,os
src,dst=sys.argv[1:3]
assert hashlib.sha256(open(src,'rb').read()).hexdigest().startswith('4129591a1d17')
a=zipfile.ZipFile(src); os.makedirs(os.path.dirname(dst),exist_ok=True)
with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as b:
    for i in a.infolist():
        d=a.read(i)
        if i.filename=='modDesc.xml':
            assert d.count(b'<version>0.3.19.0</version>')==1
            d=d.replace(b'<version>0.3.19.0</version>',b'<version>0.3.20.0</version>')
        b.writestr(i,d)
