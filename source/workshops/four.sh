#!/bin/bash
# four.sh <yard> <key> <out> name=cam ... : previews side by side
Y=$1; K=$2; O=$3; shift 3; L=""
for v in "$@"; do n=${v%%=*}; timeout 100 python3 /tmp/fh/look40.py $Y key=$K out=/tmp/y40/${O}_$n.png furn=1 open=${OPEN:-1} lit=1 size=${SIZE:-640x400} spp=8 cam=${v#*=} power=${POWER:-45} >/tmp/y40/${O}_$n.log 2>&1 & L="$L /tmp/y40/${O}_$n.png"; done; wait
python3 - /tmp/y40/$O.png $L <<'P'
import sys; from PIL import Image
i=[Image.open(q).convert('RGB') for q in sys.argv[2:]];w,h=i[0].size
o=Image.new('RGB',(2*w,(len(i)+1)//2*h));[o.paste(q,((k%2)*w,k//2*h)) for k,q in enumerate(i)];o.save(sys.argv[1]);print(o.size)
P
