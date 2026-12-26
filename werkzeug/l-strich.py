"""Der Titelschrift Caprasimo fehlt das polnische L mit Strich (Lodz, Leba, Chlapowo). Dieses Werkzeug setzt es aus dem L der Schrift und einem Querstrich zusammen.
Aufruf im Hauptordner: python3 werkzeug/l-strich.py (braucht fontTools und brotli)"""
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.areaPen import AreaPen
S='assets/schrift/'
f=TTFont(S+'caprasimo.woff2');o=subset.Options();o.layout_features=[];s=subset.Subsetter(o);s.populate(text='Ll');s.subset(f)
gs=f.getGlyphSet();gl=f['glyf'];hm=f['hmtx'];cm={0x141:'L',0x142:'l'};u=f['head'].unitsPerEm;neu={}
for c,g in cm.items():
    b=gl[g];w=hm[g][0];rec=DecomposingRecordingPen(gs);gs[g].draw(rec);a=AreaPen(gs);gs[g].draw(a)
    if g=='l': cx=(b.xMin+b.xMax)/2;cy=b.yMax*.5;br=(b.xMax-b.xMin)*.62
    else: cx=b.xMin+(b.xMax-b.xMin)*.33;cy=b.yMax*.5;br=(b.xMax-b.xMin)*.40
    st=u*.075;st2=br*.52
    P=[(cx-br,cy-st2-st),(cx+br,cy+st2-st),(cx+br,cy+st2+st),(cx-br,cy-st2+st)]
    ar=sum(P[i][0]*P[(i+1)%4][1]-P[(i+1)%4][0]*P[i][1] for i in range(4))
    if (ar>0)!=(a.value>0): P.reverse()
    lo=min(0,min(x for x,_ in P)-10);p=TTGlyphPen(None)
    from fontTools.pens.transformPen import TransformPen
    rec.replay(TransformPen(p,(1,0,0,1,-lo,0)));p.moveTo((round(P[0][0]-lo),round(P[0][1])))
    for q in P[1:]: p.lineTo((round(q[0]-lo),round(q[1])))
    p.closePath();neu[g]=(p.glyph(),round(max(w-lo,max(x for x,_ in P)-lo+10)))
for g,(G,w) in neu.items(): gl[g]=G;G.recalcBounds(gl);hm[g]=(w,G.xMin)
for t in f['cmap'].tables: t.cmap={k:v for k,v in cm.items()}
f.flavor='woff2';f.save(S+'caprasimo-erweitert.woff2');print(TTFont(S+'caprasimo-erweitert.woff2').getBestCmap())
