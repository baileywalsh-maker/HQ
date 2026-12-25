cd /home/claude/ren; P=v/bin/python; run(){ "$@" 2>&1 | grep --line-buffered "RENDER\|Error\|EXR"; }
run $P world.py f/v 50 1 wide motion 1
CAPE=nobody BOX=0.58,0.86,0.06,0.90 run $P world.py f/p 100 14 habits day,gold,night 1
run $P world.py f/v 50 1 today,hq motion 1
CAPE=nobody run $P world.py f/v 60 1 habits motion 1
for k in goals journal library settings; do run $P world.py f/v 60 1 $k motion 1; done
LAYOUT=tall run $P world.py f/v 50 1 tall motion 1
for S in a b c; do UNL=$S run $P world.py f/$S 50 1 wide motion 1; done
for S in a b; do LAYOUT=tall UNL=$S run $P world.py f/$S 50 1 tall motion 1; done
CAPE=nobody BOX=0.58,0.86,0.06,0.90 run $P world.py f/p 100 12 habits lamps 1
echo MVDONE
run $P world.py f/v 50 1 wide motion 1; echo WIDE2
