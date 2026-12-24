mkdir -p r3
CAPE=only BOX=0.58,0.86,0.06,0.90 v/bin/python world.py r3/c 100 16 habits day,gold,night 1
CAPE=hide v/bin/python world.py r3/v 100 16 habits day,gold,night,lamps 1
v/bin/python world.py r3/v 60 10 habits mask 1
BOX=0.5850,0.9100,0.6000,1.0000 v/bin/python world.py r3/v 85 16 wide day,gold,night,lamps,over 1
BOX=0.5850,0.9100,0.6000,1.0000 v/bin/python world.py r3/v 85 12 wide mask 1
BOX=0.5500,0.9100,0.7000,0.8650 LAYOUT=tall v/bin/python world.py r3/v 100 16 tall day,gold,night,lamps,over 1
BOX=0.5500,0.9100,0.7000,0.8650 LAYOUT=tall v/bin/python world.py r3/v 100 12 tall mask 1
echo ALLDONE
