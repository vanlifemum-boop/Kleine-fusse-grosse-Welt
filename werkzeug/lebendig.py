"""Macht aus eigenen Fotos kleine, nahtlose Videoschleifen: Nur Wasser, Wolken und Blaetter bewegen sich, Menschen bleiben unberuehrt.
Aufruf: python3 werkzeug/lebendig.py [name]   Ergebnis: assets/lebendig/{name}.mp4   (braucht ffmpeg, opencv)"""
import cv2,numpy as np,subprocess,sys,os
from concurrent.futures import ProcessPoolExecutor
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));FPS,N=20,120
# Flaechen in Anteilen von Breite und Hoehe. wasser: (Horizont, Staerke), wolken: Weg in Bildpunkten, laub: Staerke
D={'hamburg-am-hafen':[('wasser',[(.42,.515),(.5,.51),(.68,.52),(1,.535),(1,.79),(.8,.745),(.66,.725),(.645,.69),(.52,.645),(.49,.63),(.45,.6),(.425,.56)],(.47,3.2)),('wasser',[(.80,.825),(1,.88),(1,1),(.80,1)],(.47,3.2)),('wasser',[(0,.49),(.15,.49),(.165,.52),(.16,.6),(0,.57)],(.46,2.4)),('wolken',[(0,0),(1,0),(1,.25),(.66,.26),(.45,.2),(0,.2)],26)],
'paris-louvre':[('wolken',[(0,0),(1,0),(1,.095),(.71,.095),(.66,.115),(.58,.055),(.54,.065),(.26,.215),(.1,.22),(0,.26)],30),('wasser',[(0,.57),(.31,.585),(.29,.67),(0,.68)],(.5,3)),('wasser',[(.70,.565),(1,.565),(1,.78),(.73,.735)],(.5,3.2))],
'herbstreise-see-thadeo':[('wasser',[(0,.305),(.28,.29),(.42,.275),(.48,.3),(.43,.34),(.25,.375),(.1,.42),(.04,.49),(0,.53)],(.25,3.4)),('laub',[(0,0),(.5,0),(.52,.12),(.5,.27),(.15,.265),(.08,.18)],3.2),('laub',[(.12,.41),(.3,.375),(.49,.35),(.49,.41),(.4,.45),(.2,.49),(.12,.49)],2.6),('laub',[(.68,0),(1,0),(1,.3),(.72,.28)],2)],
'herbstreise-see-kuerbisbank':[('laub',[(0,0),(.3,0),(.29,.3),(.1,.33),(0,.36)],3.4),('laub',[(.42,0),(1,0),(1,.4),(.5,.42)],3),('laub',[(0,.4),(.22,.4),(.22,.5),(0,.6)],2.4),('blaetter',None,7)],
'salzburg-hellbrunn':[('laub',[(0,0),(1,0),(1,.35),(.84,.35),(.76,.27),(.6,.25),(.5,.24),(.48,.08),(.4,.075),(.3,.105),(.15,.105),(.14,.16),(.2,.26),(.17,.4),(0,.5)],4)],
'venedig-canal-grande':[('wasser',[(0,.775),(.25,.715),(.5,.655),(.7,.63),(.71,.66),(.62,.74),(.53,.755),(.515,.84),(.515,1),(0,1)],(.6,3.6))]}
def rausch(h,w,g,s): r=np.random.default_rng(s).standard_normal((h//g+3,w//g+3)).astype(np.float32);return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)
def machen(n):
    b=cv2.imread(f'{W}/assets/reisefotos/{n}.jpg');q=(960 if b.shape[1]>b.shape[0] else 720)/b.shape[1];w=int(b.shape[1]*q)//2*2;h=int(b.shape[0]*q)//2*2;b=cv2.resize(b,(w,h),interpolation=cv2.INTER_AREA);bf=b.astype(np.float32);X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));aus=f'{W}/assets/lebendig/{n}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','slow','-crf','27','-pix_fmt','yuv420p','-movflags','+faststart','-threads','1',aus],stdin=subprocess.PIPE);E=[]
    for i,(art,po,st) in enumerate(D[n]):
        if po is None: E.append((art,None,None,None,st));continue
        m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.int32(np.array(po)*[w,h])],255);m=cv2.copyMakeBorder(m,40,40,40,40,cv2.BORDER_REPLICATE);d=np.minimum(cv2.distanceTransform(m,cv2.DIST_L2,5)[40:-40,40:-40]/(14 if art!='wolken' else 34),1);d=d*d*(3-2*d);x0,y0,bw,bh=cv2.boundingRect(np.uint8(d>0));E.append((art,d.astype(np.float32),(slice(y0,y0+bh),slice(x0,x0+bw)),[rausch(h,w,g,i*9+k) for k,g in enumerate((60,18,9))],st))
    r=np.random.default_rng(3);bl=[(r.uniform(.1,.95),r.uniform(0,1),r.uniform(5,9),r.integers(1,3),r.uniform(0,6.28),[(40,95,190),(30,70,160),(50,130,215)][k%3]) for k in range(7)]
    for f in range(N):
        t=f/N;o=2*np.pi*t;a=bf.copy()
        for art,d,s,ra,st in E:
            if art=='blaetter':
                for x,y,g,k,ph,c in bl:
                    yy=((y+t)%1);px=(x+.05*np.sin(o*2+ph)-.06*yy)*w;py=(yy*1.1-.05)*h*.92;wi=o*3+ph;al=min(1,yy*6,(1-yy)*6);e=a.copy();cv2.ellipse(e,((float(px),float(py)),(g*1.7,max(1.5,g*abs(np.cos(wi)))),float(np.degrees(wi*.5))),c,-1,cv2.LINE_AA);a=a*(1-al)+e*al
                continue
            x,y,dd=X[s],Y[s],d[s]
            if art=='wasser':
                hz,k=st;z=np.maximum((y/h-hz)/(1-hz),.02);l=np.log(z)*17;q1,q2=ra[0][s],ra[1][s];dx=k*(.35+1.6*z)*(np.sin(l*2.1+x*.012/(z+.2)+q1*1.5-o*2)+.6*np.sin(l*4.3-x*.02/(z+.2)+q2-o*3));dy=k*.4*(.3+z)*np.sin(l*1.6+x*.03/(z+.2)+q1*2-o*2);v=cv2.remap(bf,x+dx*dd,y+dy*dd,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);v*=(1+.055*np.sin(l*3.3+q2*2+x*.03-o*3))[...,None]
            elif art=='laub':
                q0,q1,q2=[u[s] for u in ra];bo=.6+.4*np.sin(o+x*.006);dx=st*(np.sin(o+q0*1.3)*1.1+.55*bo*np.sin(3*o+q1*2)+.3*np.sin(5*o+q2*2.4));dy=st*(.35*np.sin(2*o+q1*1.7)+.25*bo*np.sin(4*o+q2*2));v=cv2.remap(bf,x+dx*dd,y+dy*dd,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            else:
                g=lambda u:cv2.remap(bf,x+(u-.5)*st*dd,y+(u-.5)*st*.12*dd,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);k=np.sin(np.pi*t)**2;v=g(t)*k+g((t+.5)%1)*(1-k)
            a[s]=a[s]*(1-dd[...,None])+v*dd[...,None]
        p.stdin.write(np.clip(a,0,255).astype(np.uint8).tobytes())
    p.stdin.close();p.wait();return n,os.path.getsize(aus)//1024
if __name__=='__main__':
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(4) as e:
        for r in e.map(machen,sys.argv[1:] or D): print(*r,'KB')
