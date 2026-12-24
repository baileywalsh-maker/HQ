cd /home/claude/ren; mkdir -p r3
v/bin/python world.py r3/v 100 16 habits day,gold,night,lamps 1
BOX=0.5850,0.9100,0.6000,1.0000 v/bin/python world.py r3/v 85 20 wide day,gold,night,lamps,over 1
BOX=0.5500,0.9100,0.7000,0.8650 LAYOUT=tall v/bin/python world.py r3/v 100 20 tall day,gold,night,lamps,over 1
v/bin/python world.py r3/v 90 14 today,hq,journal,library,settings day,gold,night,lamps 1
for k in habits today,hq journal,library settings; do v/bin/python world.py r3/v 60 10 $k mask 1; done
BOX=0.5850,0.9100,0.6000,1.0000 v/bin/python world.py r3/v 85 12 wide mask 1
BOX=0.5500,0.9100,0.7000,0.8650 LAYOUT=tall v/bin/python world.py r3/v 100 12 tall mask 1
echo ALLDONE
