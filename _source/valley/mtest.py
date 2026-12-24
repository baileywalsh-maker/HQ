import sys
from lib import *
bpy.ops.wm.open_mainfile(filepath='/home/claude/ren/monk_j.blend');world((.30,.38,.55),(.75,.62,.50),1.0)
obj('g',mesh('g',[(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[(0,1,2,3)]),plain('gg',(.09,.085,.08),.9));o=light('SUN',(0,0,0),4.2,(1,.78,.55),.03);o.rotation_euler=(math.radians(52),0,math.radians(48));o=light('AREA',(-1.7,1.6,1.8),60,(.5,.65,1),1);aim(o,(0,0,.5))
V=[((2.1,-2.5,1.25),(0,.15,.98),44),((.95,-1.15,1.62),(.02,-.05,1.38),52),((2.6,1.9,1.4),(0,.2,.95),40)]
V.append(((1.15,-.75,1.02),(.16,-.10,.92),58))
if '3' in sys.argv[1]:
    o=light('AREA',(.9,-1.3,1.2),14,(1,.9,.8),.5);aim(o,(0,-.14,.8)) # FACE
for i in [int(x) for x in sys.argv[1]]:cam(*V[i]);render(f'/tmp/m{i}.png',900,900,100,24,-.2)
