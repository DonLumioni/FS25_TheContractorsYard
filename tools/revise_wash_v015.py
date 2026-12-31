"""Targeted AWB-120 / MWC-250 demolition-picking fix on the exact v0.3.14.0 ZIP.
Uses each facility's own physical geometry for non-physical picking, matching existing Yard pickCollision settings.
Also explicitly enables collision and uses the 0x1034 building group on the physical bodies. No water or rendering changes.
"""
import sys, hashlib, copy, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
src,dst=map(Path,sys.argv[1:])
assert src.resolve()!=dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest()=='90e0e2180b220448d1b1b3962bc7ca7a9d952a7b2bd319db75f1298a9d8085f1'
files={'i3d/agriculturalWashBay.i3d':19,'i3d/mwc250.i3d':2}
def patch(data,count):
    r=ET.fromstring(data); scene=r.find('Scene'); root=scene[0]
    group=next(x for x in root if x.get('name')=='collision')
    original_nodes=list(group)
    physical=[n for n in original_nodes if n.tag=='Shape' and n.get('static')=='true' and n.get('collisionFilterGroup')=='0x1024']
    assert len(physical)==count
    assert not any(n.get('collisionFilterGroup')=='0x2000' for n in root.iter())
    nextid=max(int(n.get('nodeId')) for n in scene.iter() if n.get('nodeId'))+1
    for i,n in enumerate(physical,1):
        # Explicit static collision and full building group (includes 0x10).
        n.set('collision','true')
        n.set('collisionFilterGroup','0x1034')
        pick=copy.deepcopy(n)
        pick.set('nodeId',str(nextid+i-1)); pick.set('name',f'pickCollision_{i:02d}_{n.get("name")}')
        pick.set('collisionFilterGroup','0x2000')
        pick.set('collisionFilterMask','0x0')
        pick.set('density','0.0001')
        assert pick.get('static')=='true' and pick.get('nonRenderable')=='true'
        group.append(pick)
    assert list(group)[:len(original_nodes)]==original_nodes
    return ET.tostring(r,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(src) as a:
    assert a.testzip() is None
    mod=a.read('modDesc.xml')
    assert mod.count(b'<version>0.3.14.0</version>')==1
    changed={'modDesc.xml':mod.replace(b'<version>0.3.14.0</version>',b'<version>0.3.15.0</version>')}
    for n,count in files.items():changed[n]=patch(a.read(n),count)
    with zipfile.ZipFile(dst,'w') as b:
        for info in a.infolist():
            b.writestr(copy.copy(info),changed.get(info.filename,a.read(info.filename)))
    with zipfile.ZipFile(dst) as b:
        assert b.testzip() is None
        assert a.namelist()==b.namelist()
        assert {n for n in a.namelist() if a.read(n)!=b.read(n)}==set(changed)
        assert len(ET.fromstring(b.read('modDesc.xml')).find('storeItems'))==20
        for n,count in files.items():
            old,new=map(ET.fromstring,(a.read(n),b.read(n)))
            os=old.find('Scene')[0]; ns=new.find('Scene')[0]
            og=next(x for x in os if x.get('name')=='collision')
            ng=next(x for x in ns if x.get('name')=='collision')
            added=list(ng)[len(og):]
            ids=[int(x.get('nodeId')) for x in new.find('Scene').iter() if x.get('nodeId')];assert len(ids)==len(set(ids))
            assert len(added)==count
            for p,source,body in zip(added,og,list(ng)[:len(og)]):
                assert p.get('shapeId')==source.get('shapeId') and p.get('collisionFilterMask')=='0x0' and p.get('collisionFilterGroup')=='0x2000'
                assert p.get('nonRenderable')=='true' and p.get('static')=='true'
                assert p.get('collision')=='true' and body.get('collision')=='true' and body.get('collisionFilterGroup')=='0x1034'
                assert body.get('collisionFilterMask')==source.get('collisionFilterMask')
                # Normalize only intended physical attributes before whole-tree comparison.
                body.attrib.pop('collision'); body.set('collisionFilterGroup',source.get('collisionFilterGroup'))
                ng.remove(p)
            assert ET.tostring(old)==ET.tostring(new)
            xmlname='xml/'+Path(n).stem+'.xml'
            px=ET.fromstring(b.read(xmlname))
            assert px.findtext('base/canBeDeleted')=='true'
            assert px.findtext('storeData/canBeSold')=='true'
            for m in px.find('i3dMappings'):
                path=m.get('node').split('>')[1]; on,nn=os,ns
                for i in path.split('|') if path else []:on,nn=on[int(i)],nn[int(i)]
                assert on.get('nodeId')==nn.get('nodeId')
            print(n, count,'pick colliders; physical collision explicitly enabled; original geometry, node IDs and XML mappings preserved')
print('PASS: CRC, exactly 3 changed files, 20 store entries, 21 physical colliders corrected, 21 nonphysical pick colliders, sale flags, all other files unchanged')
print('SHA256:',hashlib.sha256(dst.read_bytes()).hexdigest())
