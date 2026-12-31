cd /tmp/so; K="${@:-satelliteModern satelliteStone}"
for k in $K; do YVER=0.3.14.0 python3 build40.py $k yard furn 2>&1 | tail -4 & done; wait
bash /tmp/fh/conv.sh yard $K | grep exit
for k in $K; do python3 test40.py $k yard furn & done; wait
