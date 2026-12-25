cd /home/claude/ren
while pgrep -f 'full2.sh|snowq.sh' >/dev/null; do sleep 4; done
UNL=c BOX=0.14,0.36,0.30,0.86 v/bin/python world.py f/c 100 16 wide day,night,lamps,gold,over 1 2>&1 | grep "RENDER\|Error"
UNL=a BOX=0.44,0.86,0.38,0.88 v/bin/python world.py f/a 100 16 wide day,night,lamps,gold,over 1 2>&1 | grep "RENDER\|Error"
echo SNOWDONE
