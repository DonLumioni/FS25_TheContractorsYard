import sys; sys.argv=["t","headOffice","/tmp/B35","/home/user/w21/furn","/tmp/ho/headOffice_text.i3d","/tmp/furn.pkl"]; sys.path.insert(0,"/tmp/ho"); import test_headoffices as t, math, numpy as np
t.R=[(i,k) for i in range(-5,6) for k in range(-5,6) if math.hypot(i,k)*t.G<=.36]
W0=t.NZ
import collections
t.NZ_start=None
src=open("/tmp/ho/test_headoffices.py").read(); w=src[src.index("def walk("):src.index('if __name__')].replace("q = deque([(NX // 2, NZ - 3, 0.)])","q = deque([(int((-2.6-X0)/G), int((5.0-Z0)/G), .01)])"); exec(w,t.__dict__)
s=t.walk(t.OPENED+[(a,b) for k,a,b in t.F]); a=np.array(sorted(s)); x=t.xs[a[:,0].astype(int)]; z=t.zs[a[:,1].astype(int)]; y=a[:,2]
print("real width 0.72: lookout m2", ((abs(y-3.22)<.05)&(z>3.6)).sum()*t.G**2, "on the stairs", ((y>.3)&(y<3.1)).sum(), "off the stairs in the air", ((y>1)&(y<3.1)&(np.hypot(x+4.74,z-2.45)>1.2)).sum(), "roof or outside", ((y>3.4)|((y>3.1)&((z>8.3)|(x>0)|(x<-6)))).sum())
m=(y>.3); print("highest", y[m].max()); i=np.argmax(np.where(m&(y<3.3),y,0)); px,pz=x[i],z[i]; print("at",px,pz,"angle",math.degrees(math.atan2(pz-2.45,px+4.74)),"radius",math.hypot(pz-2.45,px+4.74))
W=t.spans(t.OPENED+[(a,b) for k,a,b in t.F]); stand={k:[yy for j,(_,yy) in enumerate(mm) if (mm[j+1][0] if j+1<len(mm) else 99)-yy>=1.8] for k,mm in W.items()}
I,K=int(a[i,0]),int(a[i,1]); Y=a[i,2]
for da,db in ((1,0),(-1,0),(0,1),(0,-1)):
    for y2 in stand[I+da,K+db]:
        if abs(y2-Y)<=.4: print("next",da,db,y2,[(round(float(t.xs[I+da+p]),2),round(float(t.zs[K+db+q]),2),round(float(l),2),round(float(h),2)) for p,q in t.R for l,h in W[I+da+p,K+db+q] if l<y2+1.75 and h>y2+.42])
print("full width into the canteen m2", ((x<-6.2)&(z>.2)&(y<.1)).sum()*t.G**2)
