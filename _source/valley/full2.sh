cd /home/claude/ren; mkdir -p f; P=v/bin/python
run(){ "$@" 2>&1 | grep --line-buffered "RENDER\|Error\|EXR\|BOX"; }
while pgrep -f "world.py f/v 100 16 wide" >/dev/null; do sleep 3; done
LAYOUT=tall run $P world.py f/v 100 14 tall day,night,lamps,gold,over 1
run $P world.py f/v 100 12 wide mask,snow 1
LAYOUT=tall run $P world.py f/v 100 12 tall mask,snow 1
for S in a b; do
UNL=$S BOX=$( [ $S = a ] && echo 0.44,0.86,0.38,0.88 || echo 0.29,0.70,0.54,0.83 ) run $P world.py f/$S 100 16 wide day,night,lamps,gold,over 1
done
echo VALLEYDONE
CAPE=only BOX=0.58,0.86,0.06,0.90 run $P world.py f/c 100 14 habits day,gold,night 1
CAPE=front BOX=0.58,0.86,0.06,0.90 run $P world.py f/m 100 14 habits day,gold,night 1
CAPE=hide run $P world.py f/v 100 12 habits day,gold,night,lamps 1
run $P world.py f/v 90 12 today,goals,journal,library,settings,hq day,night,lamps,gold 1
for k in habits,today goals,journal library,settings,hq; do run $P world.py f/v 60 8 $k mask,snow 1; done
echo CLOSEDONE
LAYOUT=tall UNL=a BOX=0.02,0.98,0.38,0.90 run $P world.py f/a 100 14 tall day,night,lamps,gold,over 1
LAYOUT=tall UNL=b BOX=0.25,0.75,0.55,0.93 run $P world.py f/b 100 14 tall day,night,lamps,gold,over 1
echo ALLDONE
