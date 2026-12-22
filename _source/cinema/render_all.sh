cd /home/claude/ren; mkdir -p f
go(){ [ -s f/$1.png ] || v/bin/python scenes.py $2 /home/claude/ren/f/$1.png 100 56 x "w=1600,h=900$3" 2>&1 | grep -E "RENDER|Error" | grep -v CUEW; }
go today_on today ",lit=8"; go hq hq ""; go goals_on goals ",lit=12"; go habits habits ""; go hq_hot hq ",hot=1.5,frac=1.2"; go today_off today ",lit=0"; go journal_on journal ""; go goals_off goals ",lit=0"; go library library ""; go settings settings ""; go journal_off journal ",lit=0"
echo ALLDONE
