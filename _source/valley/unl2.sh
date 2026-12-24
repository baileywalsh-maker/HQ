cd /home/claude/ren; mkdir -p r4
while pgrep -f all.sh >/dev/null; do sleep 5; done
NOBAN=1 UNL=1 BOX=0.4372,0.8393,0.4372,0.8000 v/bin/python world_x.py r4/a 85 16 wide day,gold,night,lamps,over 1
UNL=1 BOX=0.2219,0.5809,0.5500,1.0000 v/bin/python world_x.py r4/b 85 16 wide day,gold,night,lamps,over 1
UNL=1 BOX=0.2781,0.9945,0.5037,0.9060 LAYOUT=tall v/bin/python world_x.py r4/a 100 16 tall day,gold,night,lamps,over 1
echo UNLDONE
