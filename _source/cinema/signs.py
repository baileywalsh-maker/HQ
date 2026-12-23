# glyph outlines -> json of polygons, for the carved signs
import json,re
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import glob
f=instantiateVariableFont(TTFont('/home/claude/film/n.woff2'),{'wght':850});from fontTools.ttLib.removeOverlaps import removeOverlaps;removeOverlaps(f);cm=f.getBestCmap();g=f.getGlyphSet();U=f['head'].unitsPerEm
def poly(gs,name,u):
    p=DecomposingRecordingPen(gs);gs[name].draw(p);out=[];c=[]
    for op,a in p.value:
        if op=='moveTo':c=[a[0]]
        elif op=='lineTo':c.append(a[0])
        elif op=='qCurveTo':
            P=list(a);s=c[-1]
            for i in range(len(P)-1):
                q=P[i];e=P[i+1] if i==len(P)-2 else ((P[i][0]+P[i+1][0])/2,(P[i][1]+P[i+1][1])/2)
                for k in range(1,9):t=k/8;c.append(((1-t)**2*s[0]+2*t*(1-t)*q[0]+t*t*e[0],(1-t)**2*s[1]+2*t*(1-t)*q[1]+t*t*e[1]))
                s=e
        elif op in('closePath','endPath'):
            if len(c)>2:
                if abs(c[0][0]-c[-1][0])+abs(c[0][1]-c[-1][1])<1e-6:c=c[:-1]
                out.append([(x/u,y/u) for x,y in c])
    return out
G={}
for ch in set('HQTodayHabitsGoalsJournalLibrarySettings'):n=cm[ord(ch)];G[ch]=[poly(g,n,U),f['hmtx'][n][0]/U]
for ff in glob.glob('/home/claude/film/node_modules/@fontsource/zen-maru-gothic/files/*-700-normal.woff2'):
    t=TTFont(ff);c2=t.getBestCmap();gs=t.getGlyphSet()
    for ch in '本部今日習慣目標記書庫設定':
        if ord(ch) in c2 and ch not in G:G[ch]=[poly(gs,c2[ord(ch)],t['head'].unitsPerEm),1.0]
json.dump(G,open('glyphs.json','w'));print(len(G))
