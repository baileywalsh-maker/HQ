import os,post
from PIL import Image
for v in('day','gold','night','lamps'):
    f=f'f/p_habits_{v}.png'
    if not os.path.exists(f):print('no',v);continue
    a=Image.open(f'f/v_habits_{v}.png').convert('RGB');c=Image.open(f).convert('RGB');a.paste(c,(928,54));a.save(f'g/pl_habits_{v}.png')
    Image.open('f/v_habits_mask.png').save('g/pl_habits_mask.png');post.go('g/pl','habits',v).save(f'/home/claude/hq/art/x/habits_{v}.webp',quality=86,method=6);print(v)
