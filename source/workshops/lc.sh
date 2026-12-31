cd /tmp/y40
C='{"liftDeck":[0,1.4,0],"liftRamp":[0,0,0,-45,1,1,1],"craneBridge":[0,0,7.2],"craneTrolley":[-3.2,0,0],"craneHook":[0,-1.7,0],"craneRope":[0,0,0,0,1,2.1,1]}'
M='tractor(b, -2.95, .9, 0, "red", 1.59); b.box("wood",(-9.6,1.0,.35),(-8.4,1.15,1.55)); b.box("green",(-9.55,1.15,.4),(-8.45,1.95,1.5)); [b.beam("iron",(-9.0,2.35,.95),(-9.0+q*.5,1.95,.95+w*.5),.022) for q in (-1,1) for w in (-1,1)]'
run(){ timeout 110 python3 /tmp/fh/look40.py yard key=$1 out=/tmp/y40/$2.png furn=1 open=1 lit=1 size=${S:-640x400} spp=${P:-6} power=${W:-120} sky=${K:-1} cam=$3 "pose=$4" "machine=$5" >/tmp/y40/$2.log 2>&1; }
run workshopModern lc1 "-10.9,2.6,6.6,-4,1.9,-1,78" "$C" "$M" & run workshopModern lc2 "-11.0,2.9,-5.4,-4,1.7,2,78" "$C" "$M" & run workshopStone lc3 "-8.4,2.4,4.6,0,2.2,-2,80" "{}" "" & wait
python3 -c "
from PIL import Image
i=[Image.open(f'/tmp/y40/lc{k}.png').convert('RGB') for k in (1,2,3)];o=Image.new('RGB',(1280,800));[o.paste(q,(k%2*640,k//2*400)) for k,q in enumerate(i)];o.save('/tmp/y40/lc.png')"
