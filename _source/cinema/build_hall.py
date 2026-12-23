s=open('../../index.html').read();css=open('hall.css').read();js=open('hall.js').read()
def r(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
css+=".peeks .lg{margin-right:-4px}.hallb{display:flex;align-items:center;gap:8px;min-height:40px;padding:0 16px;border-radius:99px;border:1px solid #ff8a6066;background:#a83a1ad9;color:#fff;font:700 14px var(--round);cursor:pointer;transition:background .2s}.hallb:hover{background:#e4572e}.hallb svg{width:17px;height:17px}body.loadhall .hallb{opacity:.6}\n@media(max-width:700px){.hallb{min-height:36px;padding:0 13px;font-size:13px}.peeks .lg{display:none}.peeks button{text-transform:capitalize}.hallb{gap:6px}}\n"
i=s.index('</style>');s=s[:i]+css+s[i:]
r("\nconst commit=(msg)",js+"\nconst commit=(msg)")
r('<button class=\\"peek\\" type=\\"button\\"></button>' if '<button class=\\"peek\\"' in s else '<button class="peek" type="button"></button>','<div class="peeks"><button class="hallb" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7c4 1 14 1 18 0M5 11h14M7 8v13M17 8v13"/></svg><span class="lg">The </span>Hall</button><button class="peek" type="button"></button></div>')
r("if(!FULL&&WA<-60){fullView(true);WOK=false}","if(FULL&&WA<-60){WOK=false;HALL.open()}else if(!FULL&&WA<-60){fullView(true);WOK=false}")
r("else if(FULL&&dy<-50)fullView(false)","else if(FULL&&dy<-50)fullView(false);else if(FULL&&dy>75)HALL.open()")
r("addEventListener('keydown',e=>{if(/INPUT|TEXTAREA|SELECT/","addEventListener('keydown',e=>{if(HALL.on)return;if(/INPUT|TEXTAREA|SELECT/")
r("${on?'Back to page':'Full view'}","${on?'Back to page':'<span class=\"lg\">Full </span>view'}")
r(";HL=k}",";HL=k;if(HALL.on)HALL.info()}")
r("if('serviceWorker' in navigator&&","if(0&&")
open('../../preview.html','w').write(s)
