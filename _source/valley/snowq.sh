cd /home/claude/ren
while pgrep -f full2.sh >/dev/null; do sleep 4; done
v/bin/python world.py f/v 100 12 wide snow 1 2>&1 | grep "RENDER\|Error"
LAYOUT=tall v/bin/python world.py f/v 100 12 tall snow 1 2>&1 | grep "RENDER\|Error"
echo SNOWDONE
