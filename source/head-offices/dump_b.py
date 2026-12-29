import sys, os, pickle, traceback; sys.argv=["x"]; sys.path[:0]=["/home/user/w/be","/home/user/w/bd"]; os.chdir("/home/user/w/award"); sys.path.insert(0,".")
from rooms import *
import look, fitlib; fitlib.reg(globals(), look)
out={}
for k in ["poolTable","cueStand","dartBoard","floorTv","sideTable","radioBase"]:
    try:
        o=fitlib.FIT[k](); out[k]=o; lo,hi=fitlib.box_of(o); print(k,len(o),sum(len(q["i"])//3 for q in o),"size",(hi-lo).round(2),"min",lo.round(2))
    except Exception as e: print("FAIL",k,repr(e)); traceback.print_exc(limit=-2)
d=pickle.load(open("/tmp/furn.pkl","rb")); d.update(out); pickle.dump(d,open("/tmp/furn.pkl","wb"))
