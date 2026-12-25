cd /home/claude/ren; while pgrep -f "bash mv.sh" >/dev/null; do sleep 2; done
P=v/bin/python; run(){ "$@" 2>&1 | grep --line-buffered "Error\|EXR"; }
CAPE=nobody run $P world.py f/v 60 1 habits motion 1
run $P world.py f/v 60 1 today,goals,journal,library,settings,hq motion 1
echo MV2DONE
