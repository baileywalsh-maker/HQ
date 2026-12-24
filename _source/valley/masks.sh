cd /home/claude/ren
while pgrep -f unl2.sh >/dev/null; do sleep 3; done
for k in habits,today,hq,journal,library,settings; do v/bin/python world.py r3/v 60 10 $k mask 1; done
BOX=0.5850,0.9100,0.6000,1.0000 v/bin/python world.py r3/v 85 12 wide mask 1
BOX=0.5500,0.9100,0.7000,0.8650 LAYOUT=tall v/bin/python world.py r3/v 100 12 tall mask 1
echo MASKSDONE
