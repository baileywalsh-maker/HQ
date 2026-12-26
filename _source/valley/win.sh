cd /home/claude/ren; P=v/bin/python; export SEASON=winter
run(){ "$@" 2>&1 | grep --line-buffered "RENDER\|Error\|EXR"; }
run $P world.py fw/v 100 16 wide day,night,lamps,gold,over 1
LAYOUT=tall run $P world.py fw/v 100 14 tall day,night,lamps,gold,over 1
CAPE=nobody run $P world.py fw/v 100 12 habits day,gold,night,lamps 1
run $P world.py fw/v 90 12 today,goals,settings,library,journal day,gold,night,lamps 1
run $P world.py fw/v 100 12 wide mask,snow 1
LAYOUT=tall run $P world.py fw/v 100 12 tall mask,snow 1
for k in habits,today goals,settings library,journal; do run $P world.py fw/v 60 8 $k mask,snow 1; done
run $P world.py fw/v 50 1 wide motion 1
LAYOUT=tall run $P world.py fw/v 50 1 tall motion 1
CAPE=nobody run $P world.py fw/v 60 1 habits motion 1
run $P world.py fw/v 60 1 today,goals,settings,library,journal motion 1
export SEASON=
run $P world.py f/v 50 12 wide season 1
LAYOUT=tall run $P world.py f/v 50 12 tall season 1
for k in today goals settings library journal; do run $P world.py f/v 60 12 $k season 1; done
echo WINDONE
