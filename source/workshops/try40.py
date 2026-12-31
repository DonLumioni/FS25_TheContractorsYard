import sys; sys.path.insert(0,'/tmp/y40'); import draw40, importlib
src=open('/tmp/y40/plans40.py').read(); ns={}; exec(src,ns); k=sys.argv[1]; p=ns['P'][k]
g=draw40.load(k,p['modern'],ns['COMMON']+p['plan'])
t=0
for m,q in sorted(g['b'].M.items()):
    n=sum(len(f)-2 for f in q.f); t+=n; print(m,n,end='; ')
print('\ntris',t,'doors',{n:(d['o'],d['moves']) for n,d in g['DOORS'].items()}); print('solid',len(g['SOLID']),'wedges',len(g['WEDGES']),'lights',len(g['LIGHTS']))
