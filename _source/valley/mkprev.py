import json,re
sp=json.load(open('/home/claude/ren/spots2.json'));H=['hq','today','habits','goals','journal','library','settings']
LB={'wide':dict(hq=(.405,.285),today=(.235,.855),habits=(.565,.865),goals=(.70,.295),journal=(.10,.86),library=(.066,.335),settings=(.912,.392)),
    'tall':dict(hq=(.395,.424),today=(.17,.846),habits=(.735,.862),goals=(.71,.363),journal=(.19,.78),library=(.155,.362),settings=(.87,.662))}
r3=lambda v:[round(x,3) for x in v]
MAP={k:dict(ar=sp[k]['ar'],lan=[r3(q) for q in sp[k]['lan']],gat=[[r3(a) for a in g] for g in sp[k]['gat']],can=r3(sp[k]['can']),house=[r3(q) for q in sp[k]['house']],sam=r3(sp[k]['sam']),peak=r3(sp[k]['peak']),poly=sp[k]['poly'],z=sp[k]['z'],lab=[list(LB[k][h]) for h in H]) for k in('wide','tall')}
s=open('/home/claude/hq/index.html').read()
a=s.index("/* ================= THE HALL: one rendered");b=s.index("\nconst commit=")
s=s[:a]+open('/home/claude/ren/valley.js').read().replace('__MAP__',json.dumps(MAP,separators=(',',':')))+s[b:]
c=s.index("/* ================= THE HALL ================= */");d=s.index(".peeks{position:absolute;z-index:4",c)
s=s[:c]+open('/home/claude/ren/grounds.css').read()+s[d:]
s=s.replace('<span class="lg">The </span>Hall</button>','Valley</button>')
s=re.sub(r"\n \.hbar\{bottom:calc\(84px.*?\.htag\{font-size:14px;padding:6px 13px\}\}","\n .nav{z-index:50}}",s,count=1,flags=re.S)
n=s.count("habits:pic('habits')");assert n==1
s=s.replace("habits:pic('habits')","habits:closeUp('habits')");i=s.index("goals:pic('goals_off')");j=s.index(",journal:pic(",i);s=s[:i]+"goals:closeUp('goals',1)"+s[j:]
open('/home/claude/hq/preview.html','w').write(s)
js=max(re.findall(r'<script>(.*?)</script>',s,re.S),key=len);open('/tmp/p.js','w').write(js)
