import json
s=open('../../index.html').read();css=open('cine.css').read();js=open('cine.js').read().replace('__KJ__',json.dumps(json.load(open('k.json')),ensure_ascii=False,separators=(',',':')))
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a;s=s.replace(a,b,n)
r('</style>',css+'</style>');r('<main id="app"></main>','<section id="hero" aria-label="Overview"></section>\n<main id="app"></main>')
r("  chart();\n}\nfunction toast","  chart();film();\n}\nfunction toast")
r("const commit=(msg)",js+"\nconst commit=(msg)")
r("if('serviceWorker' in navigator&&","if(0&&")
i=s.index('<link href="https://fonts.googleapis.com');s=s[:i]+s[s.index('\n',i)+1:]
open('../../preview.html','w').write(s)
