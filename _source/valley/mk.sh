cd /home/claude/ren
v/bin/python -u ronin.py ${1:-30} ${3:-3200} > monk.log 2>&1; grep -vE "CUEW|Deprec|use_nodes" monk.log | tail -6
v/bin/python -u mjoin.py 2>&1 | tail -2; v/bin/python mtest.py ${2:-01} 2>&1 | grep -E "Error|error|RENDER"
python3 -c "
from PIL import Image
import sys
k='${2:-01}';s=Image.new('RGB',(900*min(2,len(k)),900*((len(k)+1)//2)))
[s.paste(Image.open(f'/tmp/m{c}.png').convert('RGB'),((i%2)*900,(i//2)*900)) for i,c in enumerate(k)];s.save('/tmp/m.png')"
