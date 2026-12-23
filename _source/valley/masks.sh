cd /home/claude/ren
while kill -0 1042 2>/dev/null; do sleep 5; done
v/bin/python world.py r/v 85 16 wide mask 1
LAYOUT=tall v/bin/python world.py r/v 100 16 tall mask 1
v/bin/python world.py r/v 90 16 habits mask 1
v/bin/python world.py r/v 90 16 goals mask 1
echo MASKSDONE
