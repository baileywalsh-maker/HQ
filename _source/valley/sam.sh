cd /home/claude/ren; mkdir -p r2
v/bin/python world.py r2/v 100 20 habits day,gold,night,lamps 1
v/bin/python world.py r2/v 100 12 habits mask 1
BOX=0.5818,0.9082,0.6990,1.0000 v/bin/python world.py r2/v 85 20 wide day,gold,night,lamps,over 1
BOX=0.5818,0.9082,0.6990,1.0000 v/bin/python world.py r2/v 85 12 wide mask 1
BOX=0.5600,0.9050,0.7365,0.8625 LAYOUT=tall v/bin/python world.py r2/v 100 20 tall day,gold,night,lamps,over 1
BOX=0.5600,0.9050,0.7365,0.8625 LAYOUT=tall v/bin/python world.py r2/v 100 12 tall mask 1
echo SAMDONE
