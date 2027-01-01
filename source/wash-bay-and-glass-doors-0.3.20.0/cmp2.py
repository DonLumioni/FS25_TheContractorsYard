import re,difflib
def sh(p):
    t=open(p,encoding='utf-8').read(); return {m[1]:m[0] for m in re.finditer(r'<IndexedTriangleSet name="(\w+)".*?</IndexedTriangleSet>',t,re.S)}, t
strip=lambda s:re.sub(r'shapeId="\d+"','',s)
names=lambda t:re.findall(r'<(?:Shape|TransformGroup)[^>]*? name="(\w+)"',t[t.index('<Scene'):])
for k,A,B in(('stoneFarmhouse','A_old','A_new'),('headOffice','A_old','A_new'),('satelliteModern','S_old_satelliteModern','S_new_satelliteModern'),('satelliteStoneLarge','S_old_satelliteStoneLarge','S_new_satelliteStoneLarge')):
    a,ta=sh(f'{A}/i3d/{k}.i3d'); b,tb=sh(f'{B}/i3d/{k}.i3d'); v=open(f'/tmp/v18/z/i3d/{k}.i3d',encoding='utf-8').read()
    print(k,'same parts as 0.3.18.0',names(ta)==names(v),'| changed',[n for n in a if n in b and strip(a[n])!=strip(b[n])],'| gone',[n for n in a if n not in b],'| new',[n for n in b if n not in a])
    x,y=(open(f'{q}/xml/{k}.xml').read().splitlines() for q in(A,B)); print('  xml old/new diff',[l for l in difflib.unified_diff(x,y,n=0,lineterm='')][:12])
    o=open(f'/tmp/v18/z/xml/{k}.xml').read(); c=lambda s:re.search(r'<i3dMappings>.*</i3dMappings>',s,re.S)[0].split(); print('  mappings same as shipped',c('\n'.join(y))==c(o))
