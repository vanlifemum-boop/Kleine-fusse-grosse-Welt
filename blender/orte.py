"""Orte: groessere Kulissen, aus dem Baukasten zusammengesetzt."""
from bausteine import *
def eiffel(b,h=4.2,c='#9a7350'):
    prof=lambda t:.92*(1-t)**2.1+.055
    n=16
    for sx in(-1,1):
        for sy in(-1,1):
            for i in range(n):
                t0,t1=i/n,(i+1)/n; p=lambda t:Vector((sx*prof(t),sy*prof(t),t*h)); w=.10*(1-t0)+.03
                b.rohr(p(t0),p(t1),w,c,6,w*.95)
    for i in range(n):
        t0,t1=i/n,(i+1)/n; a,q=prof(t0),prof(t1); r=.022*(1-t0)+.012
        for k in range(4):
            m=b.at(R(0,0,90*k))
            if i>1: m.rohr((-a,-a,t0*h),(q,-q,t1*h),r,c,5); m.rohr((a,-a,t0*h),(-q,-q,t1*h),r,c,5)
    for t,e in((.2,.09),(.43,.06),(.9,.05)): s_=prof(t)+e; b.box(0,0,t*h-.05,2*s_,2*s_,.11,'#b98d63',.02)
    for k in range(4):
        m=b.at(R(0,0,90*k)); pr=None
        for i in range(13):
            a=math.pi*i/12; q=Vector((.62*math.cos(a),-.80+.13*math.sin(a),.12+.60*math.sin(a)))
            if pr: m.rohr(pr,q,.04,'#b98d63',6)
            pr=q
    b.cyl(0,0,.92*h,.06,.05,.14,c,10); b.cyl(0,0,.95*h,.02,.008,.3,c,6); b.ball(0,0,h*1.02,.04,.04,.04,'#ffe39a',glow=True)
def reethaus(b,w=1.5):
    b.box(0,0,0,w,.9,.6,'#fbf7ee',.03); b.poly([(-w/2-.16,-.02),(w/2+.16,-.02),(w/2-.12,.78),(-w/2+.12,.78)],.62,'#a88b62',T((0,0,.55)))
    for y in(-.34,.34): b.box(0,y,.62,w+.2,.5,.16,'#9b7f58',.07,rot=R(48 if y<0 else -48))
    b.box(0,0,1.3,w-.2,.16,.1,'#8a6f4c',.04)
    for x in(-.52,.52): fenster(b,x,-.455,.18,.2,.24,laden='#2f7fa6')
    b.box(0,-.455,0,.26,.05,.44,'#2f7fa6',.03); b.box(.45,.05,1.2,.16,.16,.32,'#c8593c',.02)
def duene(b,s_=1,seed=0):
    b.ball(0,0,0,1.0*s_,.6*s_,.34*s_,'#f0dcae',rough=.25,seed=seed)
    r=random.Random(seed)
    for i in range(26):
        x,y=r.uniform(-.7,.7)*s_,r.uniform(-.4,.35)*s_; z=.32*s_*max(0,1-(x/s_)**2-(y/(.6*s_))**2)**.5
        b.rohr((x,y,z-.04),(x+r.uniform(-.09,.09),y+r.uniform(-.05,.05),z+r.uniform(.12,.24)),.012,'#8fae72',4,.002)
def strandkorb(b,c='#2f7fa6'):
    b.box(0,0,.05,.56,.42,.2,'#fbf7ee',.04); b.box(0,.17,.2,.56,.1,.5,'#d8b57c',.04,rot=R(-12)); b.box(0,.04,.66,.6,.36,.07,'#d8b57c',.03)
    for x in(-.27,.27): b.box(x,.03,.2,.05,.34,.48,'#d8b57c',.02)
    for i in range(5): b.box(-.2+.1*i,.115,.26,.05,.02,.36,c if i%2==0 else '#ffffff',.005,rot=R(-12))
def kolosseum(b):
    n=36; W='#e8cfa0'
    b.cyl(0,0,0,1.75,1.72,.06,'#d8bd8a',40)
    for e in range(4):
        for i in range(n):
            a=i*math.tau/n
            if e>=2 and .15<a<2.1 : continue
            if e==3 and not(2.4<a<5.9): continue
            m=b.at(R(0,0,math.degrees(a)))
            m.box(1.52,0,.05+.42*e,.2,.115,.42,W,.015)
            m.box(1.52,.13,.05+.42*e+.29,.18,.17,.13,W,.01); m.box(1.55,.05,.05+.42*e+.40,.2,.29,.05,'#f3e2bd',.01)
            if i%2==0: m.box(1.36,.13,.05+.42*e,.02,.18,.3,'#8a6a45',.0)
    for k in range(3): b.ring(0,0,.1+.16*k,.8+.2*k,.09,'#d8bd8a',n=36)
    b.cyl(0,0,.05,.72,.72,.04,'#f0dcae',32)
def gondel(b):
    n=15
    for i in range(n):
        t=(i+.5)/n*2-1; x=1.05*t; w=.17*(1-abs(t)**2.4)+.02; z=.05+.42*abs(t)**4
        b.box(x,0,z,2.12/n,w*2,.13,'#26303c',.02,rot=R(0,-math.degrees(math.atan(1.68*t**3/1.05)) if abs(t)>.4 else 0))
    b.box(1.07,0,.5,.05,.05,.28,'#e2a92f',.01)
    for i in range(4): b.box(1.13,0,.52+.055*i,.09,.03,.03,'#e2a92f',.005)
    b.box(-.12,0,.16,.3,.24,.1,'#c8393c',.04); b.box(-.27,0,.2,.06,.26,.24,'#c8393c',.03)
    g=b.at(T((-.72,0,.24))@S(.78)); g.cyl(0,0,0,.09,.08,.42,'#26303c',12); g.cyl(0,0,.4,.13,.11,.34,'#ffffff',14)
    for i in range(3): g.cyl(0,0,.45+.1*i,.133-.006*i,.13-.006*i,.045,'#c8393c',14)
    g.ball(0,0,.86,.1,.1,.11,HAUT); g.cyl(0,0,.94,.17,.17,.02,STROH,18); g.cyl(0,0,.95,.1,.1,.06,STROH,16); g.cyl(0,0,.955,.103,.103,.025,'#c8393c',16)
    b.rohr((-.62,-.12,.8),(-.05,-.42,.0),.018,'#a77a4d')
def bruecke(b,L=2.6,c='#f4e8d0'):
    n=18
    for i in range(n):
        x=-L/2+L*(i+.5)/n; z=.72*math.cos(math.pi*x/L)**1.1; u=max(0,.52*(1-(x/(L*.32))**2)) if abs(x)<L*.32 else 0
        b.box(x,0,u,L/n+.01,.62,max(.08,z-u+.12),c,.01)
        for y in(-.3,.3): b.box(x,y,z+.1,L/n+.01,.05,.2,'#fffaf0',.01)
def venhaus(b,c,w=.82,h=1.7):
    b.box(0,0,0,w,.7,h,c,.02); b.box(0,0,h-.01,w+.1,.8,.07,'#f6ead2',.02); b.poly([(-w/2-.02,0),(w/2+.02,0),(0,.22)],.7,'#c8593c',T((0,0,h+.05)))
    for e in range(2):
        for x in(-.22,.22): fenster(b,x,-.355,.72+.5*e,.15,.28,'#fffaf0')
    b.box(0,-.36,0,.2,.04,.42,'#33527a',.05); b.box(0,-.44,.66,.62,.18,.04,'#fffaf0',.01)
    for i in range(6): b.ball(-.25+.1*i,-.5,.72,.05,.04,.05,'#e0566a' if i%2 else '#5f9c72',sub=1)
def pfahl(b,h=.8):
    for i in range(6): b.cyl(0,0,i*h/6,.035,.035,h/6+.002,'#c8393c' if i%2 else '#ffffff',10)
    b.ball(0,0,h+.03,.05,.05,.05,'#e2a92f',sub=2)
def kran(b,c='#f2b632'):
    for x in(-.42,.42):
        for y in(-.3,.3): b.box(x,y,0,.08,.08,1.25,c,.01)
    b.box(0,0,1.22,1.0,.76,.12,c,.02); b.box(-.15,0,1.34,.4,.42,.36,'#fff8ea',.04); b.box(-.15,-.215,1.45,.26,.02,.17,'#8fc7e4',.02)
    b.rohr((.05,0,1.5),(1.45,0,2.35),.05,c); b.rohr((-.1,0,1.7),(-.1,0,2.4),.045,c); b.rohr((-.1,0,2.4),(1.45,0,2.35),.014,'#33475c',5); b.rohr((1.45,0,2.35),(1.45,0,1.25),.01,'#33475c',5)
    b.box(1.45,0,.92,.56,.26,.28,'#c8593c',.02)
def frachter(b):
    n=12
    for i in range(n): t=(i+.5)/n; w=.42*(1-max(0,(t-.72)/.3)**2); b.box(-1.5+3*t,0,0,3/n+.01,max(.1,w*2),.42+.2*max(0,(t-.75)/.25),'#33527a',.02); b.box(-1.5+3*t,0,.0,3/n+.012,max(.1,w*2)+.012,.12,'#c8393c',.01)
    C=['#c8593c','#f2b632','#2f7fa6','#6aa86f','#ffffff']; r=random.Random(4)
    for i in range(4):
        for e in range(1+(i+1)%3+1):
            for y in(-.19,.19): b.box(-.62+.44*i,y,.42+.2*e,.41,.35,.19,r.choice(C),.012)
    b.box(-1.2,0,.42,.38,.72,.82,'#ffffff',.04); b.box(-1.0,0,1.0,.02,.6,.14,'#8fc7e4',.01); b.cyl(-1.32,0,1.22,.09,.08,.26,'#c8393c',14)
def welle(b):
    """Haus aus Wellen (Konzerthaus am Hafen)"""
    b.box(0,0,0,1.5,.95,.85,'#a4553c',.02)
    for e in range(3):
        for i in range(6): b.box(-.62+.25*i,-.48,.14+.24*e,.1,.02,.13,'#5a2f24',.0)
    for i in range(15):
        x=-.7+.1*i; h=.95+.30*abs(math.sin(x*2.6+.6))+.16*(x+.7); b.box(x,0,.9,.1,.93,h,'#bfe0ef' if i%2 else '#d9eef7',.004)
        for e in range(4):
            if (i*3+e*5)%4!=0: b.box(x,-.47,1.0+.21*e,.055,.02,.12,'#8fc7e4',.0)
        b.box(x,0,.9+h-.01,.104,.95,.03,'#ffffff',.0)
def festung(b):
    b.ball(0,.1,0,1.75,1.15,.95,'#8a9a86',rough=.32,seed=8); b.ball(0,-.1,0,1.9,1.3,.55,'#7fb07c',rough=.25,seed=2)
    m=b.at(T((0,0,.86))); W='#fbf5e8'
    m.box(0,0,0,1.75,.8,.42,W,.02); m.box(-.15,.1,.4,.95,.55,.5,W,.02); m.poly([(-.55,0),(.55,0),(.45,.24),(-.45,.24)],.62,'#7a5a4a',T((-.15,.1,.88)))
    for x,h in((-.85,.75),(.85,.68),(.42,1.05)): m.cyl(x,-.1,0,.2,.2,h,W,16); m.cyl(x,-.1,h,.25,.01,.3,'#7a5a4a',16)
    for i in range(6): m.box(-.65+.26*i,-.41,.2,.07,.02,.11,'#5a4a42',0)
    for i in range(12): m.box(-.82+.15*i,-.37,.41,.08,.07,.08,W,.005)
    for i in range(3): m.box(-.42+.27*i,-.185,.58,.1,.02,.16,'#ffd98a',.0,glow=True)
def markt(b,c='#c8393c'):
    b.box(0,0,.0,1.1,.55,.42,'#a4673c',.02)
    for i in range(8): b.box(-.54+.154*i,-.05,.98,.154,.86,.05,c if i%2 else '#ffffff',.005,rot=R(16))
    for x in(-.5,.5): b.box(x,-.3,.4,.05,.05,.52,'#7a5136',.01); b.box(x,.27,.4,.05,.05,.74,'#7a5136',.01)
    for i in range(6): b.ball(-.42+.168*i,-.14,.47,.065,.065,.065,['#e2a92f','#c8593c','#6aa86f'][i%3],sub=2)
    for i in range(9): b.ball(-.52+.13*i,-.46,.9-.035*math.sin(i*1.57)**2,.026,.026,.034,'#ffd98a',glow=True,sub=1)
def giebel(b,c,w=.62,h=1.6,k=0):
    b.box(0,0,0,w,.7,h,c,.015)
    if k==0: P=[(-w/2,0),(w/2,0),(w/2,.12),(w*.3,.12),(w*.3,.28),(w*.12,.28),(w*.12,.42),(-w*.12,.42),(-w*.12,.28),(-w*.3,.28),(-w*.3,.12),(-w/2,.12)]
    elif k==1: P=[(-w/2,0),(w/2,0),(w*.22,.2),(w*.2,.42),(0,.52),(-w*.2,.42),(-w*.22,.2)]
    else: P=[(-w/2,0),(w/2,0),(0,.46)]
    b.poly(P,.7,c,T((0,0,h-.01))); b.box(0,-.37,h+.02,.16,.03,.18,'#ffd98a',.01,glow=True)
    for e in range(3):
        for x in(-.16,.16): fenster(b,x,-.355,.52+.36*e,.14,.22)
    b.box(0,-.36,0,.18,.04,.36,'#2e5d4e',.02)
def tulpen(b,n=40,w=1.2,d=.4,seed=1):
    r=random.Random(seed)
    for i in range(n):
        x,y=r.uniform(-w/2,w/2),r.uniform(-d/2,d/2); b.rohr((x,y,0),(x,y,.17),.009,'#5f9c72',4); b.ball(x,y,.2,.036,.036,.05,r.choice(['#e0566a','#f2b632','#f08a4b','#c95f9d','#ffffff']),sub=1)
def schlitten(b):
    for y in(-.16,.16): b.rohr((-.45,y,.04),(.4,y,.04),.022,'#c8393c'); b.rohr((.4,y,.04),(.55,y,.2),.022,'#c8393c')
    for i in range(4): b.box(-.03,-.15+.1*i,.2,.85,.07,.03,'#d8a868',.01)
    for x in(-.3,.25):
        for y in(-.16,.16): b.rohr((x,y,.04),(x,y,.21),.016,'#c8393c')
def terrassen(b):
    for i in range(5): r=1.5-.27*i; b.cyl(.15*i,.12*i,.17*i,r,r-.02,.19,'#7cb866' if i%2 else '#96cc74',36); b.ring(.15*i,.12*i,.17*i+.185,r-.09,.03,'#8bcbe0',n=36,k=6)
def buch(b,c,w=.8,h=1.1,d=.16):
    b.box(0,0,0,w,d,h,c,.03); b.box(.025,0,.03,w-.03,d-.05,h-.02,'#fff8ea',.005); b.box(0,-d/2-.004,h*.58,w*.7,.012,h*.24,'#fff3d2',.02); b.ball(0,-d/2-.01,h*.33,w*.2,.02,w*.2,'#f2b632')
def kirschbaum(b,h=1.2,s_=0): laub(b,h,'#6aa86f',s_)
