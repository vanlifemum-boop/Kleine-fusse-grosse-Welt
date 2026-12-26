"""Rendert die Inselbilder. Aufruf: python dioramen.py ZIELORDNER [name ...]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; from bausteine import *; from orte import *; import buehne
A=lambda b,x,y,z=0,r=0,s=1: b.at(T((x,y,z))@R(0,0,r)@S(s))
def insel(b,c='#8cc47c',r=2.6,rand='#d9b98a',wasser=None):
    b.cyl(0,0,-.55,r*.82,r,.42,rand,48); b.cyl(0,0,-.16,r+.02,r,.16,c,48)
    if wasser: b.ball(0,0,-.17,r*1.55,r*1.3,.09,wasser,sub=4)
def th(b,x,y,r=20,s=.95,winkt=False): thadeo_ganz(A(b,x,y,0,r,s),winkt,14)
def genua(b):
    insel(b,'#f0dfbe'); [palazzo(A(b,x,.9+.1*abs(x),0,-x*7),c) for x,c in((-1.55,'#e9a07c'),(0,'#d9705a'),(1.55,'#f2c76a'))]; bus(A(b,-.35,-.75,0,8)); palme(A(b,2.1,-.5),1.6); palme(A(b,-2.15,-.3),1.35); th(b,1.35,-1.35,12)
def hafen(b): b.ball(0,0,-.17,3.0,2.3,.2,'#3f9ec2',sub=4); schiff(A(b,-.15,.2,-.05,14)); boot(A(b,1.5,-1.25,.02,-20),'#f2b632'); boot(A(b,-1.7,-1.2,.02,15),'#c8593c'); wolke(A(b,1.9,1.2,2.9),.7)
def pisa_(b): insel(b,'#8fca7f'); pisa(A(b,.55,.6)); busch(A(b,1.9,-.2)); zypresse(A(b,-1.7,.9),1.9); zypresse(A(b,-2.1,.3),1.5); haus(A(b,-1.0,1.2,0,8),1.1,.8,.75,'#fbf5e6',et=1); th(b,-.75,-1.1,20,1.05,True); [tulpen(A(b,1.4,-1.2),16,.9,.4)]
def paris(b): insel(b,'#9ed08a'); eiffel(A(b,.2,.5)); [laub(A(b,x,y),1.15,'#6fb07a',int(x*9)) for x,y in((-1.9,.6),(-1.6,1.4),(2.0,.8),(1.8,1.5))]; b.box(0,-1.2,-.005,4.2,.9,.02,'#f0dfbe',.0); th(b,-1.0,-1.3,18,1,True); laub(A(b,2.1,-.5),.9,'#7dbb83',5); [b.box(1.2,-1.2,.2,.8,.24,.05,'#a4673c',.02)]+[b.box(1.2+q,-1.2,0,.06,.2,.2,'#33475c',.01) for q in(-.3,.3)]
def rom(b): insel(b,'#a8cf86'); kolosseum(A(b,.15,.4,0,0,.98)); [pinie(A(b,x,y),h) for x,y,h in((-2.15,.2,1.7),(2.2,.5,1.9),(1.95,-.7,1.5))]; th(b,-.9,-1.75,14,.95)
def pinie(b,h=1.8): b.cyl(0,0,0,.07,.05,h*.75,'#8a5a3c',8); b.ball(0,0,h*.85,h*.30,h*.30,h*.12,'#4c8a63',rough=.25,sub=2); b.ball(.05,0,h*.95,h*.2,h*.2,h*.1,'#5b9a70',rough=.25,sub=2)
def venedig(b):
    b.ball(0,-.3,-.17,3.0,2.3,.2,'#4fb0c4',sub=4)
    for x,c,h in((-1.75,'#e9a07c',1.6),(-.88,'#f2c76a',1.9),(.9,'#e58a86',1.75),(1.78,'#f4e3c4',1.5)): venhaus(A(b,x,1.05,-.02),c,h=h)
    b.box(0,1.0,-.02,4.6,1.1,.1,'#e6d6b6',.02); bruecke(A(b,0,1.0,.0,90,.82)); gondel(A(b,.15,-.75,.0,-14,1.05)); [pfahl(A(b,x,y)) for x,y in((-1.7,-.05),(-1.45,-.0),(1.75,-.1),(2.0,-.2))]
def hamburg(b): b.ball(0,-.2,-.17,3.1,2.3,.2,'#4a93b8',sub=4); b.box(0,1.15,-.05,4.6,1.4,.2,'#c9bfae',.05); welle(A(b,-1.2,1.15,.14)); kran(A(b,1.2,1.1,.14,-30)); frachter(A(b,.15,-.55,.0,8,.92)); boot(A(b,-1.7,-1.35,.02,15),'#f2b632')
def sylt(b): insel(b,'#f0dcae',2.6,'#e0c48c','#5fb3cf'); leuchtturm(A(b,1.35,.8),2.5); reethaus(A(b,-.65,.8,0,8)); duene(A(b,-1.9,.1),.75,3); duene(A(b,1.95,-.1),.6,5); strandkorb(A(b,.35,-.95,0,-12),'#2f7fa6'); strandkorb(A(b,1.15,-1.05,0,14),'#c8393c'); th(b,-.75,-1.25,22)
def salzburg(b): insel(b,'#93c983'); festung(A(b,0,.7)); [haus(A(b,x,-.65,0,-x*6),.72,.6,.7,c,et=2,dh=.32) for x,c in((-1.75,'#f2c76a'),(-.95,'#e9a07c'),(1.0,'#b9d3a8'),(1.8,'#f4e3c4'))]; th(b,.05,-1.55,10,1,True); berg(A(b,2.2,1.6),1.4,4)
def camping(b): insel(b,'#c9a75a'); camper(A(b,-.6,.65,0,6,1.12)); zelt(A(b,1.45,.75,0,-20)); feuer(A(b,.75,-.75)); flamme(A(b,.75,-.75)); [laub(A(b,x,y),h,c,i) for i,(x,y,h,c) in enumerate(((-2.0,1.0,1.7,'#e08a2c'),(-1.1,1.8,2.0,'#d0552f'),(.5,1.9,1.8,'#edb23a'),(2.1,1.3,1.6,'#d0552f')))]; tanne(A(b,-2.2,.0),1.4); th(b,-.35,-1.2,38); mama(A(b,1.75,-.75,0,-40,.95),False)
def toskana(b):
    insel(b,'#b9cf74'); b.ball(1.2,1.2,-.1,1.5,.9,.62,'#c9d67c',rough=.1); b.ball(-1.2,1.3,-.1,1.3,.8,.48,'#a9c768',rough=.1); haus(A(b,1.2,1.1,.42),.95,.7,.6,'#f0cf9a',et=1); [zypresse(A(b,-2.1+.58*i,.55+.09*i,.12),1.7) for i in range(4)]
    b.box(0,-.6,-.005,4.7,.8,.02,'#ead2a0',0); camper(A(b,-.35,-.6,0,0,1.1)); [busch(A(b,.4+.4*i,-1.5),'#7a9c4a',.17,i) for i in range(4)]; th(b,1.55,-.9,-5,1,True)
def nuernberg(b): insel(b,'#f4f8fb',rand='#b9c9d6'); [haus(A(b,x,1.15,0,-x*6),.95,.75,1.15,c,'#e8eef3',2,'#a4553c',dh=.6) for x,c in((-1.6,'#f2c76a'),(-.5,'#e9a07c'),(.6,'#f4e3c4'),(1.65,'#d9705a'))]; markt(A(b,-1.25,-.35,0,12)); markt(A(b,1.2,-.35,0,-12),'#2e5d4e'); tanne(A(b,0,.1),2.1,'#2f6b57'); [b.ball(.38*math.cos(i*2.4)*(1-i/22),.1+.38*math.sin(i*2.4)*(1-i/22),.5+i*.075,.035,.035,.035,'#ffd98a',glow=True,sub=1) for i in range(18)]; th(b,-.2,-1.3,10); mama(A(b,.4,-1.2,0,-12,.95),False)
def kreta(b): insel(b,'#f4e3bd',2.3,'#e0c48c','#38a9c9'); [b.box(x,y,0,w,.7,h,'#ffffff',.05) for x,y,w,h in((-.9,.8,.9,.75),(-.2,1.1,.8,1.1),(.6,.8,.85,.7))]; [b.ball(x,y,z,.3,.3,.26,'#2f7fc0') for x,y,z in((-.2,1.1,1.1),(.6,.8,.7))]; [fenster(b,x,.44,.3,.16,.22,laden='#2f7fc0') for x in(-1.05,-.7,.45,.8)]; palme(A(b,1.55,.3),1.6); flugzeug(A(b,-.5,.2,2.35,14,.72)); strandkorb(A(b,-.1,-.8),'#f2b632'); th(b,.8,-1.1,-8,1,True); boot(A(b,2.2,-1.5,-.08,-20),'#2f7fa6')
def allgaeu(b): insel(b,'#f7fbfe',rand='#b9c9d6'); berg(A(b,-1.3,1.6),2.4,3); berg(A(b,.7,1.9),2.9,6); haus(A(b,1.35,.7,0,-8),1.15,.9,.7,'#a4673c','#f7fbfe',2,'#c8393c',dh=.5); [tanne(A(b,x,y),h,'#4f8a74') for x,y,h in((-2.0,.4,1.5),(-1.4,.7,1.2),(2.3,.2,1.3))]; schlitten(A(b,-.7,-.9,0,-14,1.1)); thadeo_ganz(A(b,.15,-1.25,0,20),True,10); mama(A(b,1.0,-1.0,0,-15,.95),False)
def bali(b): insel(b,'#86c46e',2.6,'#b98a5a'); terrassen(A(b,-.3,.7,0,0,.95)); [palme(A(b,x,y),h) for x,y,h in((-2.15,.0,1.7),(2.0,.4,2.0),(1.7,1.4,1.7))]; th(b,1.2,-1.35,6,1,True); [busch(A(b,x,-1.4),'#4d9a6a',.2,i) for i,x in enumerate((-1.3,-.9,2.0))]
def amsterdam(b): b.ball(0,-.6,-.17,3.0,2.0,.2,'#4fa3bf',sub=4); b.box(0,1.0,-.05,4.7,1.5,.17,'#c9a789',.04); [giebel(A(b,-1.65+.66*i,1.2,.1),c,h=1.45+.17*(i*7%4),k=i%3) for i,c in enumerate(('#a4553c','#33527a','#d9a05a','#7d3f34','#e9dcc4','#5d7a6a'))]; boot(A(b,-.6,-.75,.02,8,1.5),'#c8593c'); tulpen(A(b,-1.5,.48,.12),30,1.4,.16); tulpen(A(b,1.5,.48,.12),30,1.4,.16,4); bruecke(A(b,1.55,-.7,0,70,.62),c='#b06a52')
def zug_(b): insel(b,'#93c983',2.8); b.at(T((0,-.35,0))).__class__; gleis(A(b,0,-.4),5.4); zug(A(b,-.15,-.4,.06)); berg(A(b,-1.3,1.6),1.9,5); [tanne(A(b,x,y),1.3) for x,y in((.6,1.3),(1.3,1.5),(2.0,1.0),(-2.3,.7))]
def camper_(b): insel(b,'#8fca7f'); camper(A(b,0,-.1,0,16,1.6)); [tanne(A(b,x,y),h) for x,y,h in((-2.0,.9,1.7),(-1.3,1.6,2.0),(2.0,1.1,1.8))]; mama(A(b,-1.7,-.9,0,18)); th(b,-1.05,-1.35,14,1,True)
def flug_(b): flugzeug(A(b,0,0,1.0,-16,1.6)); wolke(A(b,-1.5,.9,-.1),1.1); wolke(A(b,1.4,.3,-.5),1.2); wolke(A(b,1.9,1.4,1.9),.7)
def auto_(b): insel(b,'#f0dcae',2.6,'#e0c48c'); b.box(0,-.45,-.005,4.7,1.1,.02,'#8f9aa5',0); [b.box(-1.8+.9*i,-.45,.012,.4,.06,.01,'#ffffff',0) for i in range(5)]; auto(A(b,0,-.45,.02,0,1.35)); palme(A(b,-1.8,.8),1.7); palme(A(b,1.9,.7),1.5); duene(A(b,.4,1.3),1.1,2); th(b,1.5,-1.55,5,.9,True)
def duo(b): thadeo_ganz(A(b,.32,-.1,0,10,1.35),True,10); mama(A(b,-.55,.15,0,16,1.28),True)
def buecher(b): b.cyl(0,.2,-.12,2.2,2.2,.12,'#c98d5a',48); [buch(A(b,-1.3+.62*i,.25,0,-14+i*2),c,.8,1.05+.1*(i%3)) for i,c in enumerate(('#d63b35','#2f7fa6','#33527a','#f2b632','#3f7d63'))]; th(b,-.5,-.85,20,.8); 
def fisch(b,c='#f2b632',s_=1):
    b=b.at(S(s_)); b.ball(0,0,0,.3,.13,.2,c); b.poly([(-.24,0),(-.5,.18),(-.42,0),(-.5,-.18)],.05,c); b.ball(.17,-.1,.05,.035,.02,.035,'#ffffff'); b.ball(.18,-.12,.05,.018,.01,.02,'#26303c'); b.poly([(-.08,.16),(.1,.17),(-.05,.32)],.04,c)
def aquarium(b):
    insel(b,'#f0dcae',2.6,'#c9a36a'); H='#4a86a8'
    q=A(b,.5,.7,1.75,8); q.ball(0,0,0,1.45,.42,.42,H); q.ball(.1,-.06,-.1,1.3,.38,.36,'#dbe9ef'); q.poly([(-.1,.3),(.35,.32),(-.12,.85)],.1,H); q.poly([(-1.3,0),(-1.85,.6),(-1.6,.02),(-1.8,-.35)],.09,H); q.ball(1.02,-.27,.1,.05,.03,.05,'#26303c'); q.ball(.25,-.5,-.2,.4,.14,.06,H,rot=R(0,20,30))
    for x,y,z,c,s_ in((-1.6,-.2,1.5,'#f2b632',.9),(-1.1,.3,2.2,'#e2573f',.7),(1.7,-.6,.75,'#f08a4b',.8),(-1.9,.5,.8,'#ffffff',.7),(.2,-.9,.95,'#f2b632',.55)): fisch(A(b,x,y,z),c,s_)
    for i,(x,y,c) in enumerate(((-2,.0,'#e0566a'),(-1.5,1,'#f08a4b'),(1.9,.8,'#c95f9d'),(2.1,-.1,'#e0566a'))):
        for k in range(7): a=k*.9; b.rohr((x,y,0),(x+.28*math.cos(a),y+.28*math.sin(a),.5+.1*(k%3)),.06,c,8,.045); b.ball(x+.28*math.cos(a),y+.28*math.sin(a),.5+.1*(k%3),.06,.06,.06,c,sub=2)
    th(b,-.75,-1.25,24,1.05,True); [b.ball(-.3+.13*i,-1.2,1.75+.28*i,.05+.012*i,.05+.012*i,.05+.012*i,'#e6f6fb',sub=2) for i in range(4)]
def boccadasse(b):
    insel(b,'#f2dfb2',2.75,'#c9a36a'); b.ball(.9,-1.35,-.05,1.75,1.0,.1,'#46a9cf',sub=4)
    for i,(x,y,c) in enumerate(((-1.85,.75,'#f2c76a'),(-.62,1.1,'#d9705a'),(.62,1.1,'#fff3dc'),(1.85,.75,'#e9a07c'))): palazzo(A(b,x,y,0,-6*(i-1.5),.92),c)
    bus(A(b,-1.55,-.75,0,8,.95)); boot(A(b,.7,-1.35,.03,14,1.0),'#c8393c'); boot(A(b,1.75,-1.1,.03,-16,.85),'#f2b632'); th(b,-.45,-1.35,14,1.0,True); wolke(A(b,1.9,.6,3.1),.7)
def ueberfahrt(b):
    b.ball(0,0,-.17,3.0,2.3,.2,'#3f93bb',sub=4); q=A(b,.1,.35,-.02,8,1.05); n=16
    for i in range(n): t=(i+.5)/n; w=.46*(1-max(0,(t-.7)/.32)**2)*(1-max(0,(.12-t)/.2)); q.box(-1.7+3.4*t,0,0,3.4/n+.01,max(.1,w*2),.62+.16*max(0,(t-.75)/.25),'#26303c',.02); q.box(-1.7+3.4*t,0,0,3.4/n+.012,max(.1,w*2)+.012,.16,'#c8393c',.01)
    q.box(-.1,0,.62,2.2,.7,.26,'#fffaf0',.03); q.box(-.15,0,.88,1.8,.6,.22,'#fffaf0',.03); [q.ball(-1.0+.2*i,-.355,.76,.045,.02,.045,'#ffd98a',glow=True,sub=2) for i in range(10)]
    for x in(-.75,-.1,.55): q.cyl(x,0,1.08,.17,.15,.62,'#f2b632',20,rot=R(0,-6)); q.cyl(x-.055,0,1.6,.155,.15,.12,'#26303c',20,rot=R(0,-6))
    for i in range(5): q.ball(-.9-.28*i,.05*i,1.95+.13*i,.15+.05*i,.14+.05*i,.12+.04*i,'#ffffff')
    for x in(-1.35,1.25): q.cyl(x,0,.62,.03,.02,1.4,'#8a5a3c',8)
    k=A(b,1.2,-1.55,-.02,-14); 
    for i,(w,h,c) in enumerate(((.62,.38,'#a4673c'),(.5,.32,'#7b4a3a'))): k.box(-.3+.62*i,0,.02,w,.26,h,c,.04); k.box(-.3+.62*i,0,.02+h,.16,.05,.05,'#e2a92f',.01)
D={k.strip('_'):v for k,v in dict(genua=genua,hafen=hafen,pisa_=pisa_,paris=paris,rom=rom,venedig=venedig,hamburg=hamburg,sylt=sylt,salzburg=salzburg,camping=camping,toskana=toskana,nuernberg=nuernberg,kreta=kreta,allgaeu=allgaeu,bali=bali,amsterdam=amsterdam,zug_=zug_,camper_=camper_,flug_=flug_,auto_=auto_,duo=duo,buecher=buecher,aquarium=aquarium,boccadasse=boccadasse,ueberfahrt=ueberfahrt).items()}
def malbild(n,out):
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); b=Bau(); D[n](b); o=b.fertig(n); sc=bpy.context.scene
    m=bpy.data.materials.new('w'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); u=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],u.inputs[0])
    for i in range(len(o.data.materials)): o.data.materials[i]=m
    buehne.szene(sc,(.6,-11.5,5),(0,.05,.95 if n!='paris' else 1.6),42 if n!='paris' else 36,1754,1240,4)
    sc.render.use_freestyle=True; vl=sc.view_layers[0]; fs=vl.freestyle_settings; fs.crease_angle=math.radians(128)
    ls=fs.linesets.new('l') if not fs.linesets else fs.linesets[0]; ls.select_silhouette=True; ls.select_crease=True; ls.select_border=True; ls.select_external_contour=True
    if ls.linestyle is None: ls.linestyle=bpy.data.linestyles.new('s')
    ls.linestyle.thickness=4; ls.linestyle.color=(0,0,0); sc.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); sc.world.node_tree.nodes['Background'].inputs[1].default_value=1
    sc.render.filepath=out; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    out=sys.argv[1]
    if len(sys.argv)>2 and sys.argv[2]=='malen':
        for n in sys.argv[3:]: malbild(n,os.path.join(out,'malbild-'+n+'.png'))
        sys.exit()
    for n in (sys.argv[2:] or D):
        bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); b=Bau(); D[n](b); b.fertig(n); sc=bpy.context.scene
        nacht=n=='camping'
        z=1.25 if n in('paris',) else .95 if n in('pisa','hafen','salzburg','allgaeu') else .72
        if n=='duo': z=1.0
        d=1.28 if n=='paris' else 1.0
        if n=='duo': d=.62
        cam=(0.6*d,-11.5*d,5.0*d)
        buehne.szene(sc,cam,(0,0.05,z),50,960,720,56,transparent=True,**(dict(himmel=(.12,.17,.38),hell=.9,sonne=.9,farbe=(.55,.65,1)) if nacht else dict(himmel=(.75,.87,1),hell=.85)))
        if nacht:
            l=bpy.data.lights.new('f','POINT'); l.energy=130; l.color=(1,.55,.2); l.shadow_soft_size=.25; o=bpy.data.objects.new('f',l); o.location=(.75,-.95,.75); sc.collection.objects.link(o)
        sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=os.path.join(out,n+'.png'); bpy.ops.render.render(write_still=True)
