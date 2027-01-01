cd /tmp/y19
for k in satelliteModern satelliteStoneLarge; do for v in "new src" "old src_old"; do set -- $v; rm -rf S_$1_$k; cp -r /tmp/v18/z S_$1_$k; (YVER=0.3.19.0 timeout 110 python3 $2/build40.py $k S_$1_$k furn > s_$1_$k.log 2>&1)& done; done; wait; tail -n 3 s_*.log
