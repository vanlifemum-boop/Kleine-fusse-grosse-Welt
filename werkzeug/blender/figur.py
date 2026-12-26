"""Baut aus den Modellblaettern eine 3D-Figur mit Skelett und Bewegungen und schreibt assets/figuren/{name}.glb und .blend.
Aufruf: python3 werkzeug/blender/figur.py thadeo|mama (Krakau) oder {stadt}-{person}, zum Beispiel genua-thadeo (siehe personen.py)   (braucht: pip install bpy scikit-image scipy opencv-python)"""
import bpy,bmesh,sys,os,math,cv2,numpy as np
from scipy import ndimage as nd
from skimage.measure import marching_cubes
from mathutils import Quaternion,Vector
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);from masse import F
from hand import hand,tuschen
WURZEL=os.path.dirname(os.path.dirname(H));A=WURZEL+'/assets/animation/avatare/krakau-altersstufe/';AUS=WURZEL+'/assets/figuren/';N=sys.argv[1];AUTO=N not in F;KIND=N.endswith('thadeo') or N.endswith('bobo');TMP=os.environ.get('ZWISCHEN','/tmp')
lese=lambda t:(np.array(sorted(t),float),np.array([t[k] for k in sorted(t)],float))
def tab(t,z,s=5):
    k,v=lese(t);r=lambda q:nd.gaussian_filter1d(np.interp(np.arange(-20,900),k,q),s)[np.clip(np.round(z).astype(int)+20,0,919)];return r(v) if v.ndim==1 else (r(v[:,0]),r(v[:,1]))
def maske(b,tol=15):
    h,w=b.shape[:2];L=cv2.cvtColor(b,cv2.COLOR_BGR2LAB).astype(np.float32);yy,xx=np.mgrid[:h,:w].astype(np.float32);yy/=h;xx/=w;X=np.stack([np.ones_like(xx),xx,yy,xx*yy,xx**2,yy**2],-1);g=np.abs(L-np.median(L[:8].reshape(-1,3),0)).sum(-1)<40
    for _ in range(5):
        s=np.flatnonzero(g.ravel())[::97];c=np.linalg.lstsq(X.reshape(-1,6)[s],L.reshape(-1,3)[s],rcond=None)[0];G=(X.reshape(-1,6)@c).reshape(h,w,3);g=np.sqrt((((L-G)*np.array([1,1.3,1.3]))**2).sum(-1))<tol
    da=np.sqrt(((L[...,1:]-G[...,1:])**2).sum(-1));z=(da<13)&(G[...,0]>L[...,0])&(G[...,0]-L[...,0]<75);z[:int(h*.9)]=0;g|=z;l,n=nd.label(g);q=nd.sum(g,l,range(1,n+1));bg=np.isin(l,[i+1 for i,v in enumerate(q) if v>150])
    # blaue Raender im Haar gehoeren zum Hintergrund
    u=G[...,1:]-128;v=L[...,1:]-128;co=(u*v).sum(-1)/np.maximum(np.linalg.norm(u,axis=-1)*np.linalg.norm(v,axis=-1),1e-3);bl=(co>.9)&(np.linalg.norm(v,axis=-1)>5)&(L[...,0]>105);bl[int(h*.45):]=0
    for _ in range(3): bg|=nd.binary_dilation(bg,iterations=10,mask=bl|bg)
    return nd.binary_opening(~bg,iterations=2)
def fuell(b,m,e=2):
    i=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=e),return_distances=False,return_indices=True);return b[i[0],i[1]].astype(np.float32)
# ---------- Vorlagen
if AUTO:
    from messen import messen
    B,mB,M=messen(*N.split('-'),WURZEL);M['schulter']=next(q for q in __import__('personen').PERSONEN[N.split('-')[0]] if q['wer']==N.split('-')[1]).get('schulter');M.update({k_:next(q for q in __import__('personen').PERSONEN[N.split('-')[0]] if q['wer']==N.split('-')[1]).get(k_) for k_ in('sauber','spiegel')});mund=None;K=2
else: M=F[N];B=cv2.imread(A+N+'-modellblatt.webp');mB=maske(B);mund=cv2.imread(A+'mundformen.webp');g=M['gesicht'];K=2
mF=mB.copy()
if 'haar' in M:
    # graublaue Reste zwischen den Straehnen durch Haarfarbe ersetzen
    q=B[:300].astype(int);w=(q[...,0]>q[...,2]-14)&(q.sum(-1)>210);yy,xx=np.mgrid[:300,:B.shape[1]];w&=(np.hypot((xx-M['cx'])/44,(yy-100)/62)>1)&((yy<190)|(np.abs(xx-M['cx'])>62))&(xx<900);mF[:300]&=~nd.binary_dilation(w,iterations=3)
bild=fuell(B,mF,6 if AUTO else 3);gross=cv2.resize(bild,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
def holm(x,z,sp=0):
    """Farbe aus dem Mundform-Blatt an Koerperstelle x, Zeile z"""
    mm=holm.b;u=(g['mx']+(x-g['x'])/g['s']+sp*mund.shape[1]/8).astype(np.float32);v=(g['mz']+(z-g['z'])/g['s']).astype(np.float32);return cv2.remap(mm,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).reshape(*x.shape,3)
holm.b=None if AUTO else (fuell(mund,maske(mund,14),6) if N=='thadeo' else mund.astype(np.float32))
nimm=lambda im,u,v:cv2.remap(im,(np.asarray(u)*K).astype(np.float32),(np.asarray(v)*K).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3)
glatt=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
HL=np.zeros(300);HR=np.zeros(300)
for q in range(300):
    s=np.flatnonzero(mB[q,:560])
    if len(s): HL[q]=M['cx']-s[0];HR[q]=s[-1]-M['cx']
HB=np.zeros(300)
for q in range(300):
    s=np.flatnonzero(mB[q,1330:1680])
    if len(s): HB[q]=min(M['cb']-1330-s[0],s[-1]+1330-M['cb'])
HL,HR=[nd.gaussian_filter1d(nd.minimum_filter1d(np.minimum(v,82),7),3) for v in(HL,HR)]
def mundbild(xx,zz,s):
    # Gezeichneter Mund: Kinn faehrt herunter, dazwischen Mundhoehle, Zaehne und Zunge
    mx,mz,mw=M['mund'];mx-=M['cx'];G=[0,9,4,2,12,6,3,7][s]*mw/18;d=np.clip(1-((xx-mx)/(mw*(.62 if s==4 else .8)))**2,0,1)**.5*G;un=zz-mz;fall=1-glatt(mw*.9,mw*1.9,un-d);q=np.where(un>d,zz-d*fall,np.where(un>0,mz,zz));c=nimm(gross,xx.ravel()+M['cx'],q.ravel()).reshape(*xx.shape,3);i=glatt(-.6,.6,un)*glatt(-.6,.6,d-un)*(d>.8);f=np.zeros_like(c)+np.array([34,24,92.]);za=(un<np.minimum(d*.42,4.2))&(s!=4);f[za]=(248,250,252);zu=(un>d*.62);f[zu]=(104,98,214);ra=np.minimum(np.abs(un),np.abs(d-un))<1.1;f[ra]=(30,24,48);return c*(1-i[...,None])+f*i[...,None]
def vorn(x,z):
    c=nimm(gross,x+M['cx'],z)
    if AUTO: return c
    if N=='thadeo': h=holm(x.reshape(-1,1),z.reshape(-1,1)).reshape(-1,3);w=1-glatt(M['kopf_neu']-6,M['kopf_neu']+6,z)
    else: h=holm(x.reshape(-1,1),z.reshape(-1,1)).reshape(-1,3);w=1-glatt(.72,1.,np.hypot(x/38,(z-102)/50))
    return c*(1-w[:,None])+h*w[:,None]
if not AUTO:
    # Krakau: eigener Kopf samt Haaren, Huelle aus Vorder-, Halb- und Seitenansicht des Modellblatts
    kopfmass=dict(thadeo=dict(unten=232,mund=(271,187,22,.33),mundh=(716,184,20,.32)),mama=dict(unten=288,mund=(273,119,18,0),mundh=(724,118,16,0)))[N]
    q=B.astype(int);rb=q[...,2]-q[...,0];zz=np.arange(B.shape[0])[:,None];MA=[]
    for a,e in((130,430),(540,840),(940,1240)):
        s=mB.copy();s[:,:a]=0;s[:,e:]=0
        if N=='thadeo': s&=~((rb<12)&(zz>196))
        else: s&=~(((zz>150)&((rb<42)|((zz>205)&(q[...,2]>200)&((rb>150)|(q[...,1]>196)))))|(rb<-4))
        s[kopfmass['unten']:]=0;s=nd.binary_opening(s,iterations=1);l,n=nd.label(s);w=nd.sum(s,l,range(1,n+1));s=np.isin(l,[i+1 for i,v in enumerate(w) if v>(2500 if N=='thadeo' else 260)]);k=s.copy();l,n=nd.label(nd.binary_fill_holes(s)&~s)
        for i in range(1,n+1): # nur Augen und Glanzpunkte schliessen, Luecken im Haar bleiben offen
            if np.argwhere(l==i)[:,0].mean()<(148 if N=='thadeo' else 93): k|=l==i
        l,n=nd.label(k);oben=np.unique(l[:150]);MA.append(np.isin(l,oben[oben>0]))
    zk=np.flatnonzero(MA[0].any(1)&MA[1].any(1)&MA[2].any(1));zk=np.arange(zk[0],zk[-1]+1);r_=np.array([[np.interp(zk,np.flatnonzero(m_.any(1)),[np.flatnonzero(m_[z])[k] for z in np.flatnonzero(m_.any(1))]) for k in(0,-1)] for m_ in MA]);g1=nd.gaussian_filter1d;th=math.radians(42)
    A_h=(r_[0,1]-r_[0,0])/2;xm=(r_[0,1]+r_[0,0])/2-M['cx'];B_h=(r_[2,1]-r_[2,0])/2;ym=(r_[2,1]+r_[2,0])/2;e=2.3/1.3;st=((A_h*np.cos(th))**e+(B_h*np.sin(th))**e)**(1/e);gm=xm*np.cos(th)+ym*np.sin(th);ob=zk<150;cq=float(np.median(((r_[1,0]+r_[1,1])/2-gm)[ob]));fe_=np.maximum(np.abs((r_[1,0]+r_[1,1])/2-cq-gm)+(r_[1,1]-r_[1,0])/2-st,0);fe_=g1(nd.maximum_filter1d(fe_,5),1.5)
    wm=lambda v:g1(nd.maximum_filter1d(v,9),2)+fe_*.9+9
    A_h,B_h=wm(A_h),wm(B_h)
    if N=='mama': B_h=B_h+18*glatt(150,200,zk);ym=ym+18*glatt(150,200,zk)
    zq=np.r_[zk[0]-8,zk,zk[-1]+8];er=lambda v,f=1:np.r_[v[0]*f,v,v[-1]*f];M['kopf']=dict(hw=dict(zip(zq.tolist(),er(A_h,.8))),xc=dict(zip(zq.tolist(),er(g1(xm,2)))),y={int(z):(float(c-b),float(c+b)) for z,c,b in zip(zq,er(g1(ym,2)),er(B_h,.8))},p=2.3);M['ohren']=[];M['nase']=None
    mb=B.astype(np.float32);M['kopfbild']=dict(z0=int(zk[0])-9,z1=int(zk[-1])+10,vorn=(B,MA[0],M['cx']),halb=(B,MA[1],cq),seite=(B,MA[2]),huelle=float(max(A_h.max(),B_h.max())),einseitig=0,**{k:kopfmass[k] for k in('mund','mundh')})
    M.pop('haar',None)
# ---------- Koerper als Feld (positiv = innen)
GX,GY=M.get('weit',(250,120));S=2.5 if GX*GY<45000 else 3.;xs=np.arange(-GX,GX+1,S);ys=np.arange(-GY,GY+1,S);zs=np.arange(-12,870,S);X,Y,Z=[q.astype(np.float32) for q in np.meshgrid(xs,ys,zs,indexing='ij')];row=M['sohle']-Z
def scheiben(d,xc=0.,rowz=None):
    if 'xc' in d: xc=tab(d['xc'],M['sohle']-zs,2.5)
    k=np.array(sorted(d['hw']));r=M['sohle']-zs;hw=np.maximum(tab(d['hw'],r,2.5),.5);y0,y1=tab(d['y'],r,2.5);yc=(y0+y1)/2-M['cy'];b=np.maximum((y1-y0)/2,.5);p=d.get('p',2.3)
    q=(np.abs((X-xc)/hw)**p+np.abs((Y-yc)/b)**p)**(1/p);f=(1-q)*np.minimum(hw,b);e=np.minimum(r-k[0],k[-1]-r);return np.minimum(f,e[None,None,:]+1).astype(np.float32)
def kette(L,sp=1):
    f=np.full(X.shape,-99,np.float32);T=np.zeros(X.shape,np.float32);P=[(sp*(x-M['cx']),M['sohle']-z,y-M['cy'],rx,ry) for x,z,y,rx,ry in L]
    for i,(a,b) in enumerate(zip(P,P[1:])):
        dx,dz=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dz);tt=((X-a[0])*dx+(Z-a[1])*dz)/l**2;t=np.clip(tt,0,1);qx=X-(a[0]+t*dx);qz=Z-(a[1]+t*dz);rx=a[3]+t*(b[3]-a[3]);ry=a[4]+t*(b[4]-a[4]);qy=Y-(a[2]+t*(b[2]-a[2]));v=(1-np.sqrt((qx**2+qz**2)/rx**2+qy**2/ry**2))*np.minimum(rx,ry);n=v>f;f=np.where(n,v,f);T=np.where(n,i+t,T)
    return f,T
def ei(x,z,y,rx,rz,ry): return ((1-np.sqrt(((X-x)/rx)**2+((Z-(M['sohle']-z))/rz)**2+((Y-(y-M['cy']))/ry)**2))*min(rx,rz,ry)).astype(np.float32)
P={};P['kopf']=scheiben(M['kopf']);P['kopf']=np.maximum(P['kopf'],ei(*M['nase'][:3],*M['nase'][3:])) if M['nase'] else P['kopf']
for x,z,y,rx,rz,ry in M['ohren']: P['kopf']=np.maximum(P['kopf'],np.maximum(ei(x,z,y,rx,rz,ry),ei(-x,z,y,rx,rz,ry)))
if 'haar' in M:
    P['haar']=scheiben(M['haar'])
    for sp in(1,-1): P['haar']=np.maximum(P['haar'],kette(M['straehne'],sp)[0])
P['hals']=scheiben(M['hals']);P['rumpf']=scheiben(M['rumpf']) if AUTO else np.maximum(scheiben(M['rumpf']),scheiben(M['becken']))
if 'maehne' in M: P['maehne']=scheiben(M['maehne'])
if 'rueck' in M: P['ruecken']=scheiben(M['rueck'])
b=M['beine'];r=M['sohle']-zs
for i,n in enumerate(('beinR','beinL')):
    li=np.zeros(len(r));re=np.zeros(len(r))
    if AUTO: li,re=[b['lr'][np.clip(np.round(r).astype(int),0,859),2*i+k] for k in(0,1)]
    else: a0,a1=b['spalten'][i]
    for j,q in enumerate(r if not AUTO else []):
        s=np.where(mB[int(np.clip(q,b['z'][0]+30,b['z'][1])),a0:a1])[0];li[j],re[j]=a0+s[0],a0+s[-1]
    li,re=[nd.gaussian_filter1d(v,1.6) for v in(li,re)];xc=(li+re)/2-M['cx'];hw=(re-li)/2;yc=tab(b['mitte'],r)-M['cy'];d=tab(b['tiefe'],r)
    if AUTO and M['wer']=='bobo': kf=np.sqrt(np.clip(1-(np.clip(b['z'][0]+95-r,0,94)/95)**2,.02,1));hw=hw*(.6+.4*kf);d=d*(.55+.45*kf)
    q=(np.abs((X-xc)/hw)**2.2+np.abs((Y-yc)/d)**2.2)**(1/2.2);P[n]=np.minimum((1-q)*np.minimum(hw,d),np.minimum(r-b['z'][0],b['z'][1]-r)+1).astype(np.float32);P[n]=P[n] if AUTO else np.maximum(P[n],scheiben(M['schuhe'],M['schuhe']['x'][i]-M['cx']))
BOBO=N.endswith('bobo');ARM0=list(M['arm']);AN=0
if AUTO and not BOBO:
    kz_=np.array(sorted(M['rumpf']['hw']));ka_=np.array([M['rumpf']['hw'][q] for q in kz_]);L_=[]
    for q,(x_,z_,y_,rx_,ry_) in enumerate(M['arm'][:6]):
        ab=max(0,ka_[np.abs(kz_-z_).argmin()]+rx_*.86-(M['cx']-x_)) if z_>M['achsel']-30 else 0;L_.append([x_-min(ab,15),z_,y_,rx_,ry_])
    for q in range(2): # gerader Verlauf ohne Knick
        for i_ in range(1,5): L_[i_][0]=min(L_[i_][0],(L_[i_-1][0]+L_[i_+1][0])/2+3) if q else L_[i_][0]*.5+(L_[i_-1][0]+L_[i_+1][0])/4
    q=bild[int(L_[3][1])-14:int(L_[3][1])+14,int(ARM0[3][0])-6:int(ARM0[3][0])+6].reshape(-1,3);q=np.median(q,0);AN=int(q[2]>q[0]+45 and q[2]>150)
    if AN: # blosse Arme: vom Ellbogen zum Handgelenk schmaler werdend
        ra=(L_[2][3]+L_[3][3])/2
        for i_,f_ in((2,.95),(3,1.0),(4,.84),(5,.66)): L_[i_][3]=ra*f_;L_[i_][4]=ra*f_*(1.08 if i_<4 else 1.)
    # ---------- Schulter: Kugelgelenk genau dort, wo die Zeichnung den Umriss der Schulter zeigt
    ki_=int(M['kinn']);rk_=max(L_[0][3],L_[1][3]*1.03)*(1.10 if KIND else 1.14)
    def oben_(x_): # Zeile, in der der Umriss der Schulter bei diesem Abstand von der Mitte beginnt (tiefere Seite: auf der anderen haengt oft Haar)
        e_=[]
        for sg in(-1,1): c_=mB[ki_-20:,int(np.clip(M['cx']+sg*x_,0,mB.shape[1]-1))];g_=np.flatnonzero(c_[:-14]&c_[14:]);e_.append(int(g_[0])+ki_-20 if len(g_) else 0)
        return max(e_)
    o1_,o2_=M['cx']-L_[1][0],M['cx']-L_[2][0];sl_=float(np.clip((o2_-o1_)/max(L_[2][1]-L_[1][1],1),.05,.42));cz_=L_[0][1];aus_=oben_(M['ws']*1.2)
    for _ in range(14): sx_=float(np.clip(o1_-sl_*max(L_[1][1]-cz_,0),M['ws']*1.0,M['ws']*1.2));cz_=.5*cz_+.5*(max(oben_(sx_),aus_-M['ws']*.22)+rk_-1)
    if M.get('schulter'): sx_,cz_=M['schulter']
    kz_=np.array(sorted(M['rumpf']['y']));my_=np.interp(cz_,kz_,[(M['rumpf']['y'][q][0]+M['rumpf']['y'][q][1])/2 for q in kz_]);L_[0]=[M['cx']-sx_,cz_,.5*L_[0][2]+.5*my_,rk_,rk_*1.14];L_[1][3]=max(L_[1][3],rk_*.90);L_[1][4]=max(L_[1][4],rk_*.98)
    f_=np.clip((L_[1][1]-cz_)/max(L_[2][1]-cz_,1),.3,.7);L_[1][0]=.5*L_[1][0]+.5*(L_[0][0]*(1-f_)+L_[2][0]*f_);L_[1][2]=L_[0][2]*(1-f_)+L_[2][2]*f_
    SCHL=(sx_,cz_,L_[0][2],rk_);M['gelenk']['schulter']=(M['cx']-sx_,cz_);print('Schulter',round(float(sx_)),round(float(cz_)),round(float(rk_)))
    M['arm']=[tuple(q) for q in L_]+M['arm'][6:]
    for k_,i_ in(('ellbogen',2),('hand',5)): M['gelenk'][k_]=M['arm'][i_][:2]
    if AN: # dicke schwarze Schattenflecken der Zeichnung unter der Achsel und am Aermelsaum durch den Stoff oder die Haut daneben ersetzen
        y0_,y1_=int(M['achsel'])-45,int(M['achsel'])+175;st_=bild[y0_:y1_].copy();dk=(st_.max(2)<88).astype(np.uint8);dk[:,int(M['cx']-M['ws']*.95):int(M['cx']+M['ws']*.95)]=0;dk[110:]=0;bl=cv2.morphologyEx(dk,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)));l_,k_=nd.label(cv2.dilate(bl,np.ones((5,5)))&dk)
        if bl.mean()<.09 and k_:
            q=cv2.dilate((l_>0).astype(np.uint8),np.ones((5,5)))>0;i_=nd.distance_transform_edt(q,return_distances=False,return_indices=True);n_=cv2.GaussianBlur(st_[i_[0],i_[1]],(0,0),3);w_=cv2.GaussianBlur(q.astype(np.float32),(0,0),1.)[...,None];cv2.imwrite(f'{TMP}/{N}-fleck.png',np.hstack([st_,st_*(1-w_)+n_*w_]));bild[y0_:y1_]=st_*(1-w_)+n_*w_;gross=cv2.resize(bild,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
        print('Schattenflecken',k_,round(float(bl.mean()),3))
    print('blosser Arm' if AN else 'Aermel')
ARM=M['arm'] if BOBO else M['arm'][:6];HW=ARM[-1]
if not BOBO: ARM=ARM[:-1]+[(HW[0],HW[1],HW[2],HW[3]*(1 if AN else .9),HW[4]*(1 if AN else .86))];HW=ARM[-1];fe_=.02 if AN else .18;ARM=ARM+[(HW[0]+(HW[0]-ARM[-2][0])*fe_,HW[1]+(HW[1]-ARM[-2][1])*fe_,HW[2],HW[3]*(.62 if AN else .8),HW[4]*(.62 if AN else .8))]
P['armR'],TR=kette(ARM);P['armL'],TL=kette(ARM,-1)
if AUTO and not BOBO: # Schulterlinie: vom Hals sanft abfallend bis auf das Kugelgelenk
    sx_,cz_,sy_,rk_=SCHL;ix_=M['ws']*.34;ab_=(sx_-ix_)*(.40 if KIND else .34);iz_=max(cz_-ab_,M['kinn']+8+rk_*.8);my_=np.interp(iz_,kz_,[(M['rumpf']['y'][q][0]+M['rumpf']['y'][q][1])/2 for q in kz_])
    for sp in(1,-1): P['rumpf']=np.maximum(P['rumpf'],kette([(M['cx']-ix_,iz_,my_,rk_*.82,rk_*1.05),(M['cx']-sx_,cz_,sy_,rk_*.97,rk_*1.10)],sp)[0])
    KA=2.5+9*(1-glatt(M['achsel']-62,M['achsel']-18,row)).astype(np.float32)
fe=np.full(X.shape,-99,np.float32)
for n,f in P.items():
    if n=='kopf' and not AUTO: continue
    # weich verschmelzen
    k=(2.5 if BOBO else KA) if AUTO and n[:3]=='arm' else 7. if n not in('beinR','beinL') or AUTO and n=='beinR' else 3.;h=np.clip(.5+.5*(f-fe)/k,0,1);fe=fe*(1-h)+f*h+k*h*(1-h)
if AUTO: # unter der Achsel Arm und Rumpf trennen, damit der Stoff beim Winken nicht mitzieht
    fa=np.maximum(P['armR'],P['armL']);fr=np.max([P[q] for q in P if q[:3]!='arm'],0);fe=np.where(row>M['achsel']-20,np.maximum(fa,np.minimum(fr,-(fa+3.5))),fe) if not BOBO else np.where(row>M['achsel']-28,np.minimum(fe,-(np.minimum(fa,fr)+4.)),fe)
fe=nd.gaussian_filter(fe,.75);v,t,_,_=marching_cubes(fe,0);nk=len(t)
if not AUTO: v2,t2,_,_=marching_cubes(nd.gaussian_filter(P['kopf'],.75),0);t=np.r_[t,t2+len(v)];v=np.r_[v,v2]
v=v*S+np.array([xs[0],ys[0],zs[0]])
# ---------- Blender: Netz vereinfachen und glaetten
bpy.ops.wm.read_factory_settings(use_empty=True);u=M['hoehe']/(M['sohle']-M['oben']);sc=bpy.context.scene;sc.render.fps=24
def netz(n,v,t): m=bpy.data.meshes.new(n);m.from_pydata((np.c_[v[:,0],-v[:,1],v[:,2]]*u).tolist(),[],t.tolist());m.update();o=bpy.data.objects.new(n,m);sc.collection.objects.link(o);return o
o=netz(N,v,t[:,::-1]);o.data.polygons.foreach_set('material_index',(np.arange(len(t))>=nk).astype(np.int32));o.data.materials.append(bpy.data.materials.new('a_'));o.data.materials.append(bpy.data.materials.new('b_'));bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
md=o.modifiers.new('g','SMOOTH');md.factor=.5;md.iterations=3;bpy.ops.object.modifier_apply(modifier='g');md=o.modifiers.new('d','DECIMATE');md.ratio=min(1,(9500 if not AUTO else 7600)/len(t));bpy.ops.object.modifier_apply(modifier='d');NB=len(o.data.vertices)
if not BOBO:
    # ---------- Haende: eigenes feines Netz mit Fingern, am Handgelenk angesetzt
    a_,b_=np.array(M['arm'][3][:3],float),np.array(M['arm'][5][:3],float);LH=(M['sohle']-M['oben'])*(.108 if KIND else .1);RI={}
    for sp in(1,-1):
        w0=np.array([sp*(HW[0]-M['cx']),HW[2]-M['cy'],M['sohle']-HW[1]]);d=np.array([sp*(b_[0]-a_[0]),0,-(b_[1]-a_[1])]);d=d/np.linalg.norm(d)*.75+np.array([0,.06,-1])*.35;d/=np.linalg.norm(d);f_=np.array([0,1.,0]);f_-=d*(f_@d);f_/=np.linalg.norm(f_);i_=np.cross(d,f_);i_*=np.sign(-w0[0]*i_[0]);RI[sp]=(w0,np.stack([d,f_,i_]))
        ar_=np.array([sp*(b_[0]-a_[0]),b_[2]-a_[2],-(b_[1]-a_[1])]);ar_/=np.linalg.norm(ar_);hv,ht,HTEILE=hand(LH,RI[sp][1]@ar_,HW[3],HW[4],AN,KIND);wv_=w0+hv@RI[sp][1];hn=netz('Hand',wv_,ht if np.linalg.det(RI[sp][1])>0 else ht[:,::-1]);bpy.context.view_layer.objects.active=hn;hn.select_set(True);o.select_set(False)
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
        q=hn.modifiers.new('g','SMOOTH');q.factor=.5;q.iterations=2;bpy.ops.object.modifier_apply(modifier='g');q=hn.modifiers.new('d','DECIMATE');q.ratio=min(1,3000/len(hn.data.polygons));bpy.ops.object.modifier_apply(modifier='d')
        if AN: # blosser Arm: das Handgelenk liegt genau auf dem Unterarm auf, so gibt es keine Stufe
            from mathutils.bvhtree import BVHTree
            if sp==1: BV_=BVHTree.FromPolygons([q.co[:] for q in o.data.vertices],[tuple(q.vertices) for q in o.data.polygons])
            pq_=np.array([q.co[:] for q in hn.data.vertices]);p_=np.c_[pq_[:,0],-pq_[:,1],pq_[:,2]]/u;D_=((p_-w0)@RI[sp][1][0])/LH;w_=1-glatt(-.10,.10,D_)
            for i_ in np.flatnonzero(w_>.001):
                c_,n_,_,_=BV_.find_nearest(Vector(pq_[i_]))
                if c_ is not None: z_=c_+n_*float(u*np.interp(D_[i_],[-.45,-.28,-.12,.1],[-2.,-.5,.45,.7]));hn.data.vertices[i_].co=Vector(pq_[i_]).lerp(z_,float(w_[i_]))
            hn.data.update()
        o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
bpy.ops.object.shade_smooth()
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.006,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
m=o.data;IH=None;V=np.array([q.co[:] for q in m.vertices]);NO=np.array([q.normal[:] for q in m.vertices]);V=np.c_[V[:,0],-V[:,1],V[:,2]]/u;NO=np.c_[NO[:,0],-NO[:,1],NO[:,2]];IH=np.arange(len(V))>=NB;m.calc_loop_triangles();LT=np.array([q.loops[:] for q in m.loop_triangles]);LV=np.array([l.vertex_index for l in m.loops]);UV=np.array([q.uv[:] for q in m.uv_layers[0].data])
wert=lambda f,p:nd.map_coordinates(f,((p-np.array([xs[0],ys[0],zs[0]]))/S).T,order=1,mode='nearest')
TEIL=list(P);WT=np.stack([wert(P[n],V) for n in TEIL],1);HK=np.zeros(len(V),bool)
if not AUTO:
    for q in m.polygons:
        if q.material_index: HK[list(q.vertices)]=1
    HK&=~IH;WT[HK]=-99;WT[HK,TEIL.index('kopf')]=99;WT[~HK,TEIL.index('kopf')]=-99
if IH.any():
    WT[IH]=-99
    for n_,sp in(('armR',1),('armL',-1)): WT[IH&(V[:,0]*(1 if RI[1][0][0]>0 else -1)*sp>0),TEIL.index(n_)]=99
m.materials.clear()
# ---------- Farbe backen
kachel=lambda q,u,v:nimm(gross,q[0]+np.abs((u%(2*(q[1]-q[0])))-(q[1]-q[0])),q[2]+np.abs((v%(2*(q[3]-q[2])))-(q[3]-q[2])))
if AUTO:
    cxi=int(M['cx']);wi=int(M['ws']*.8);ZM=np.median(bild[:,cxi-wi:cxi+wi],1).astype(np.float32);ZR=ZM;ZM=nd.median_filter(ZM,(111,1));kante=nd.maximum_filter1d((np.abs(np.diff(ZM,axis=0,prepend=ZM[:1])).sum(1)>40).astype(float),3);ZM=ZM*(1-.6*nd.gaussian_filter1d(kante,.7))[:,None];AZ=np.array([a[1] for a in M['arm']]);AX=np.array([M['cx']-a[0] for a in ARM0]);AXN=np.array([M['cx']-a[0] for a in(M['arm'][:6]+ARM0[6:])]);hx,hz_=M['gelenk']['hand'];HT=bild[int(hz_)+4:int(hz_)+30,int(hx)-9:int(hx)+9].reshape(-1,3);HT=np.median(HT[HT.sum(1)>=np.quantile(HT.sum(1),.6)],0)
FELL=cv2.imread(WURZEL+'/downloads/sticker-venedig.webp')[1200:1400,1278:1388].astype(np.float32) if N.endswith('bobo') else None # Lockenfell aus Bobos eigener Zeichnung
def teddy(x,z,Yb,n,te):
    """Bobo: helles Lockenfell rundum, gelbe Schnauze und Sohlen, keine Schleife"""
    y=Yb-M['cy'];h,w=FELL.shape[:2];ndr=lambda v,l:l-1-np.abs((v%(2*l))-l+.5)
    def hol(u,v,f):
        u=u+7*np.sin(v*.031+f);v=v+7*np.sin(u*.037+2*f);return cv2.remap(FELL,np.clip(ndr(u*.62+f*37,w),0,w-1).astype(np.float32),np.clip(ndr(v*.62+f*61,h),0,h-1).astype(np.float32),cv2.INTER_LINEAR).reshape(-1,3)
    def lage(u,v):
        k=glatt(-.25,.25,np.sin(u*.043+1.7*np.sin(v*.029))+np.sin(v*.051+u*.017))[:,None];return hol(u,v,1.)*(1-k)+hol(-u,v,2.6)*k
    g_=np.abs(n)**4;g_/=g_.sum(1,keepdims=True);c=lage(x,z)*g_[:,1:2]+lage(y+300,z)*g_[:,0:1]+lage(x+600,y)*g_[:,2:3];mi=np.median(FELL.reshape(-1,3),0);c=mi+(c-mi)*.62
    c=c*np.clip(.97+.07*n[:,2]+.03*n[:,1],.84,1.05)[:,None]*(1-.16*np.exp(-((z-300)/16.)**2)*(~np.isin(te,['armR','armL'])))[:,None]
    def male(c,w_,f): w_=w_[:,None];return c*(1-w_)+np.array(f,float)*w_
    kn=(z<150)&(n[:,1]>.1)&(x>90);c=male(c,kn*.85*(1-glatt(25.,33.,np.hypot(x-158,z-82))),(44,72,112));ko=np.isin(te,['kopf','hals'])&(z<306);vo=n[:,1]>.02;GE=(92,176,226);DU=(30,42,66)
    ell=lambda cx_,cz_,a_,b_:np.hypot((x-cx_)/a_,(z-cz_)/b_)
    ohr=(z<150)&(n[:,1]>.35)&(np.abs(x)>118);c=male(c,ohr*.75*(1-glatt(.8,1.05,ell(np.sign(x)*152,86,30,31))),(122,178,214))
    e=ell(0,217,64,55);sn=ko&vo;f_=sn*(1-glatt(.97,1.0,e));ton=np.clip(1.02-.10*np.maximum(0,(z-225)/50),.86,1.04);c=c*(1-f_[:,None])+np.array(GE)*ton[:,None]*f_[:,None];c=male(c,sn*(1-glatt(.012,.034,np.abs(e-1.))),DU)
    for sg in(-1,1): q=ell(sg*66,162,13.5,16);c=male(c,sn*(1-glatt(.92,1.06,q)),(24,28,38));c=male(c,sn*(1-glatt(.8,1.1,ell(sg*66-4,156,4.,5.))),(250,250,250))
    q=ell(0,192,23,16);c=male(c,sn*(1-glatt(.93,1.05,q)),(38,46,78));c=male(c,sn*.55*(1-glatt(.6,1.1,ell(-6,186,8,3.5))),(200,205,225))
    c=male(c,sn*(np.abs(x)<1.7)*(z>206)*(z<228),DU);m_=228+11*(1-(np.abs(x)/30)**2)-1;c=male(c,sn*(np.abs(x)<30)*(1-glatt(1.4,2.8,np.abs(z-m_))),DU)
    fu=np.isin(te,['beinR','beinL'])&(n[:,1]>.2)&(z>730);bx=(np.where(x<0,M['lr'][800,0]+M['lr'][800,1],M['lr'][800,2]+M['lr'][800,3]))/2-M['cx'];e=ell(bx,793,42,33);c=male(c,fu*(1-glatt(.95,1.,e)),GE);c=male(c,fu*.8*(1-glatt(.02,.05,np.abs(e-1.))),(60,90,130));return c
def farbe_auto(x,z,Yb,n,te,cv,cs):
    # Vorn aus der Vorderansicht, Seiten aus der Seitenansicht. Rueckseite: Kopf und Rucksack aus dem hinteren Streifen der Seitenansicht, Kleidung im Stoff der Vorderseite
    zi=np.clip(z.round().astype(int),0,859);h0,h1=M['y0'][zi],M['y1'][zi];bein=np.isin(te,['beinR','beinL']);arm=np.isin(te,['armR','armL']);kopf=(np.isin(te,['kopf','hals'])&(z<M['hals_z']))|(te=='maehne');rk=te=='ruecken';bobo=M['wer']=='bobo'
    ny,nx=n[:,1],np.abs(n[:,0]);cs=nimm(gross,np.clip(Yb,h0+7,h1-7),z);haar=(te=='maehne')|(kopf&(z>M['kinn']-20))|((te=='rumpf')&(z<M['haar_bis']+4*np.sin(x*.35)+3*np.sin(x*.9)))
    weit=np.where(rk,(M['vor'] or 0)-h0-8,np.minimum((h1-h0)*.34,46));st=nimm(gross,h0+8+np.clip((x+64)/128,0,1)*np.maximum(weit-8,2),z)
    hr_=(te=='rumpf')&haar&~kopf
    if hr_.any(): # Haare auf dem Ruecken: Straehnen in der gemessenen Haarfarbe, der Laenge nach
        zz_=np.arange(int(M['kinn'])-20,int(M['haar_bis'])-8);P_=np.concatenate([nimm(gross,M['y0'][zz_]+d_,zz_) for d_ in(8,14,20,26)]+[nimm(gross,zz_*0.+M['cx']+g_*d_,zz_) for d_ in(48,54,60) for g_ in(-1,1)]);P_=P_[(P_[:,2]>P_[:,0]+45)&(P_[:,1]>P_[:,0]+12)&(P_[:,2]>125)&(P_[:,1]>.42*P_[:,2])];HC=np.median(P_,0) if len(P_)>20 else np.array([70,120,180.]);q_=x*.42+1.6*np.sin(z*.05+x*.02);f_=.5+.5*np.sin(q_*1.)*np.cos(q_*.37+1);st=np.where(hr_[:,None],HC*(.74+.40*f_-.28*(np.abs(np.sin(q_*.5))<.10))[:,None],st)
    glattst=kachel(M['muster'],x+500,z) if M['muster'] else ZM[zi]
    if M['muster'] and M['hemd']: glattst=np.repeat(np.percentile(glattst,90,0)[None],len(x),0)
    if M['muster']: mt=np.median(bild[M['muster'][2]:M['muster'][3],M['muster'][0]:M['muster'][1]].reshape(-1,3),0);kn=(np.abs(ZM[zi]-mt).sum(1)>95)&(z>(M['hemd'] or M['muster'][3]));glattst=np.where(kn[:,None],ZM[zi] if not M['hemd'] else np.median(ZR[M['hemd']+15:M['hemd']+95],0),glattst)
    if not bobo: # Hals und Schultern: nie die schwarze Aussenlinie mitnehmen
        ob_=np.isin(te,['rumpf','hals','maehne'])&(z<M['achsel']-20);cv=np.where(ob_[:,None],nimm(gross,np.clip(x+M['cx'],M['rand'][zi,0]+9,M['rand'][zi,1]-9),z),cv)
        ax=np.interp(z,AZ,AX)*np.sign(x);axn=np.interp(z,AZ,AXN)*np.sign(x)
        falt=lambda u_,l_:l_*(2/np.pi)*np.arcsin(np.sin(u_*np.pi/(2*l_)))
        def rund(xm,hw,tief,ym):
            w=np.maximum(hw-7,8);v=x-(xm-M['cx']);yt=.55*tief;arc=np.maximum(0,ym+yt-Yb)*(np.abs(v)>.3*w);u=np.minimum(np.abs(v),.86*w);b=M['umlauf']*w;t_=((.86*w-u)+arc)%(2*b);t_=np.where(arc>0,np.where(t_>b,2*b-t_,t_),.86*w-u);return nimm(gross,xm+np.sign(v)*(.86*w-t_),z)
        ru=(te=='rumpf')&(z>=M['achsel']-20)&(z<M['saum']+6);tm=(h1-h0)/2;ymi=(h1+h0)/2
        if M['rk'] is not None: q_=(z>M['rk'][0])&(z<M['rk'][1]);tm=np.where(q_,(h1-M['vor'])/2,tm);ymi=np.where(q_,(h1+M['vor'])/2,ymi)
        hr_v=(M['rand'][zi,1]-M['rand'][zi,0])/2;hr=np.minimum(hr_v,M['ws']*.97);hr=hr+(hr_v-hr)*glatt(M['achsel']+8,M['achsel']+75,z);cr=rund((M['rand'][zi,0]+M['rand'][zi,1])/2,hr,tm,ymi);li_=np.where(x<0,M['lr'][zi,0],M['lr'][zi,2]);re_=np.where(x<0,M['lr'][zi,1],M['lr'][zi,3]);cl=rund((li_+re_)/2,(re_-li_)/2,tm*.8,ymi);lb=bein&(z<M['arm'][-1][1]+30)&(z>M['saum']+6)
        cs=np.where(ru[:,None],cr,np.where(lb[:,None],cl,cs));RU=ru|lb;zs_=np.median(cl[lb],0) if lb.any() else 0;cl=cl*.35+zs_*.65;ruv=np.where(ru[:,None],cr,cl)
        bx=np.where(x<0,M['lr'][zi,0]+M['lr'][zi,1],M['lr'][zi,2]+M['lr'][zi,3])/2-M['cx'];cv=np.where(arm[:,None],nimm(gross,ax+falt((x-axn)*.72+np.sign(x)*(M['arm'][2][2]-Yb)*.45,np.interp(z,AZ,np.array([a[3] for a in ARM0]))*.74)+M['cx'],z),np.where((bein&(z>M['saum']+10))[:,None],nimm(gross,bx+(x-bx)*.9+M['cx'],z),cv));cv=np.where(RU[:,None],ruv,cv)
    schuh=bein&(z>768);cb=np.where((rk|(kopf&~haar)|haar|schuh)[:,None],np.where(schuh[:,None],nimm(gross,h0+8+np.abs(x*0)+10+(x%17)*.4,z),st),np.where(bein[:,None],cv,glattst))
    hand=bein&(z<M['arm'][-1][1]+26);cs=np.where((hand if bobo else hand&~RU)[:,None],cv,cs)
    if bobo:
        return teddy(x,z,Yb,n,te)
    else:
        hell=cv.sum(1)/HT.sum();fern=glatt(.05,.09,np.abs(cv/np.maximum(cv.sum(1),1)[:,None]-HT/HT.sum()).sum(1));k=((arm&(z>hz_+6))*np.maximum(fern,1-glatt(.55,.85,hell)))[:,None];cv=cv*(1-k)+HT*.88*k
        if AN:
            fh=lambda c_:glatt(.05,.10,np.abs(c_/np.maximum(c_.sum(1),1)[:,None]-HT/HT.sum()).sum(1));zc=np.arange(860);hell_=lambda c_:(fh(c_)<.5)&(c_.sum(1)>.62*HT.sum())&(c_.sum(1)<1.25*HT.sum())
            hm=np.sum([hell_(nimm(gross,M['cx']+sg*np.interp(zc,AZ,AX)+d_,zc)) for sg in(-1,1) for d_ in(-7,0,7)],0)>=2;hm[:int(M['kinn'])+34]=0;hm=nd.binary_opening(hm,iterations=5);z0_=np.flatnonzero(hm)[0] if hm.any() else 900;z0_=z0_-40 if z0_<M['arm'][0][1]+34 else z0_;lue=nd.binary_closing(hm,iterations=9)
            band=nd.gaussian_filter1d((lue&~hm&(zc>z0_+12)&(zc>hz_-60)).astype(float),1.);w_=arm*glatt(z0_-2,z0_+5,z)*(1-np.interp(z,zc,band)*(z<hz_-2));ton=np.clip(.90+.12*ny+.06*np.abs(n[:,2])-.10*np.clip(-n[:,0]*np.sign(x),0,1),.72,1.04);cv=cv*(1-w_[:,None])+HT*ton[:,None]*w_[:,None]
            ob2=arm*(1-glatt(z0_-2,z0_+5,z));ar_=nimm(gross,ax*1.0+np.clip(x-axn,-14,14)*.6+np.sign(x)*4+M['cx'],z);cv=np.where((ob2>.5)[:,None],ar_,cv)
        lm=np.sum([(lambda c_:(np.abs(c_/np.maximum(c_.sum(1),1)[:,None]-HT/HT.sum()).sum(1)<.09)&(c_.sum(1)>.6*HT.sum()))(nimm(gross,(M['lr'][:860,k_]+M['lr'][:860,k_+1])/2,np.arange(860))) for k_ in(0,2)],0)>=1;lm=nd.binary_opening(nd.binary_closing(lm,iterations=11),iterations=5);lm[:int(M['saum'])]=0;lm[772:]=0;lm&=bool(lm[int(M['saum'])+20:760].mean()>.6)
        if lm.any(): # blosse Beine: Seiten und Rueckseite glatte Haut, vorn bleiben die Knie
            zl=np.arange(860);ws_=bein*np.interp(z,zl,nd.gaussian_filter1d(nd.binary_erosion(lm,iterations=2).astype(float),1.5));ton=np.clip(.93+.09*ny-.08*np.clip(-n[:,0]*np.sign(x),0,1),.74,1.03);hb=np.median(np.concatenate([nimm(gross,(M['lr'][:860,k_]+M['lr'][:860,k_+1])/2,zl)[lm] for k_ in(0,2)]),0);sk=hb*ton[:,None];w3=ws_*(1-glatt(.45,.9,ny));cv=cv*(1-w3[:,None])+sk*w3[:,None];cs=cs*(1-ws_[:,None])+sk*ws_[:,None];cb=cb*(1-ws_[:,None])+sk*ws_[:,None]
    if M.get('spiegel') and arm.any(): # Haare liegen auf einem Aermel: beide Aermel nach dem freien Arm faerben
        sm=M['spiegel'];q_=ax+falt((x-axn)*.72+np.sign(x)*(M['arm'][2][2]-Yb)*.45,np.interp(z,AZ,np.array([a[3] for a in ARM0]))*.74);w_=(arm&(x*sm<0))*(1-glatt(M['arm'][3][1]-30,M['arm'][3][1]+10,z));cv=cv*(1-w_[:,None])+nimm(gross,M['cx']-q_,z)*w_[:,None]
    if M.get('sauber') and (arm&(z<M['arm'][1][1]+46)).any(): # Aermel oben: nie Haare, Pelz oder den Rand der Zeichnung mitnehmen, sondern den Stoff darunter
        i_=np.flatnonzero(arm&(z<M['arm'][1][1]+46));zz_=z[i_];xx_=x[i_];cz_,cu_=M['arm'][0][1],M['arm'][1][1]+46
        def stoff(sg): # Farbe des Aermels eine Handbreit tiefer, Falten bleiben als leichte Schatten
            u_=cz_+30+np.abs(((zz_-cz_)*.8)%64-32);return nimm(gross,M['cx']+sg*(np.interp(u_,AZ,AX)+np.clip(np.abs(xx_)-np.interp(zz_,AZ,AXN),-12,12)*.6),u_)
        S1,S2=stoff(np.sign(xx_)),stoff(-np.sign(xx_));mt_=np.median(np.r_[S1,S2],0);ab_=lambda c_:np.abs(c_-mt_).sum(1);c0=cv[i_].copy()
        ab0=np.abs(c0-mt_).sum(1);hell_=glatt(60,130,c0.sum(1)-mt_.sum());ton_=c0/np.maximum(c0.sum(1),40)[:,None]-mt_/max(mt_.sum(),40);bunt=glatt(.16,.30,np.abs(ton_).sum(1))*glatt(120,200,c0.sum(1));w_=np.maximum(hell_,bunt)
        if not M['muster'] or M['wer']=='mama':
            ort_=np.stack([np.sign(xx_)*9999+xx_/9.,zz_/9.,Yb[i_]/9.],1);k_=np.round(ort_).astype(int);_,iv=np.unique(k_,axis=0,return_inverse=True);iv=iv.ravel();m_=np.bincount(iv,w_)/np.maximum(np.bincount(iv),1);w_=np.maximum(w_,glatt(.12,.4,m_[iv]))
        ers=np.where((ab_(S1)<ab_(S2)+20)[:,None],S1,S2);er2=glatt(110,220,ab_(ers))[:,None];ers=ers*(1-er2)+mt_*er2
        if M['wer']!='bobo' and not AN: cv[i_]=c0*(1-w_[:,None])+ers*w_[:,None]
    wv=glatt(.1,.5,ny);wb=glatt(.1,.6,-ny);ws=np.clip(1-wv-wb,0,1)
    a=glatt(*M['koerper_y'],Yb);wv=np.where(kopf,a*glatt(-.1,.25,ny),wv);wv=np.where(te=='maehne',glatt(.05,.45,ny),wv);ws=np.where(kopf,np.clip(1-wv-wb,0,1),ws)
    innen=bein&(np.sign(x)*n[:,0]<.1);oben=np.isin(te,['rumpf','hals'])&~kopf
    q=oben|innen;wv=np.where(q,glatt(-.3,.0,ny),wv);wb=np.where(q,1-wv,wb);ws=np.where(q,0,ws)
    wv=np.where(arm,1 if not bobo else glatt(.1,.5,ny),wv);wb=np.where(arm,0 if not bobo else 1-wv,wb);ws=np.where(arm,0,ws);wv=np.where(rk,0,wv)
    s=np.maximum(wv+wb+ws,1e-4);fa_=(cv*wv[:,None]+cb*wb[:,None]+cs*ws[:,None])/s[:,None]
    if AN: # unter dem blossen Arm nie die Aussenlinie der Zeichnung als schwarze Flaeche
        zc_=np.arange(int(M['achsel']),int(M['achsel'])+90);p_=np.concatenate([nimm(gross,M['cx']+q_*M['ws']+zc_*0.,zc_) for q_ in(-.5,-.3,-.1,.1,.3,.5)]);hl_=np.percentile(p_,62,0)
        k=(te=='rumpf')*glatt(M['achsel']-60,M['achsel']-40,z)*(1-glatt(M['achsel']+40,M['achsel']+70,z))*glatt(.62,.80,np.abs(x)/M['ws'])*(1-glatt(85,165,fa_.max(1)));fa_=fa_*(1-k[:,None])+hl_*.95*k[:,None] if hl_.sum()>330 else fa_
    return fa_
def farbe(p,n):
    x,y,z=p[:,0],p[:,1],M['sohle']-p[:,2];W=np.stack([wert(P[k],p) for k in TEIL],1);te=np.array(TEIL)[W.argmax(1)];Yb=y+M['cy']
    ha=te=='haar';xk=np.interp(z,[30,50,70,125,150,175],[0,40,50,48,40,0]);xv=np.where(ha,np.sign(x)*np.maximum(np.abs(x),xk),x);cv=vorn(xv,z);cs=nimm(gross,Yb,z);cb=nimm(gross,M['cb']-np.where(ha,x*.82,x),z);wv=np.clip(n[:,1],0,1)**3;wb=np.clip(-n[:,1],0,1)**3;ws=np.clip(np.abs(n[:,0]),0,1)**3
    kopf=np.isin(te,['kopf','hals'])&(z<M['hals_z']+16);a=glatt(*M['koerper_y'],Yb);h=1-glatt(*M['hinten_y'],Yb);wv=np.where(kopf,a,wv);wb=np.where(kopf,(1-a)*h,wb);ws=np.where(kopf,(1-a)*(1-h),ws)
    haar=te=='haar';gr=np.where(x<0,HL[np.clip(z.astype(int),0,299)],HR[np.clip(z.astype(int),0,299)]);wh=glatt(.0,.45,n[:,1])*glatt(1070,1092,Yb)*(1-glatt(gr-16,gr-5,np.abs(x)));zh=np.maximum(z*.93+8,46);hs=nimm(gross,M['cb']-np.sign(x)*np.minimum(HB[np.clip(zh.astype(int),0,299)]*.8,np.clip(6+(Yb-990)*.3+(80-np.abs(x))*.75,6,64)),zh);wr=glatt(.15,.6,-n[:,1])
    cs=np.where(ha[:,None],hs,cs);wv=np.where(haar,wh,wv);wb=np.where(haar,(1-wh)*wr,wb);ws=np.where(haar,(1-wh)*(1-wr),ws)
    if M['ohren']: wv=np.where(kopf&(np.abs(x)>49)&(z>122)&(z<174),np.maximum(wv,3*glatt(.05,.45,n[:,1])),wv)
    rk=te=='ruecken';ws=np.where(rk,1,ws);wv=np.where(rk,0,wv);wb=np.where(rk,0,wb);rumpf=np.isin(te,['rumpf'])|((te=='hals')&~kopf);ws=np.where(rumpf,0,ws);arm=np.isin(te,['armR','armL','beinR','beinL']);aus=(np.sign(x)*n[:,0]>.1)&np.isin(te,['beinR','beinL'])&(z>M['gelenk']['huefte'][1]+48);ws=np.where(arm&~aus,0,ws)
    q=rumpf|(arm&~aus);wv=np.where(q,glatt(-.35,.15,n[:,1]),wv);wb=np.where(q,1-glatt(-.35,.15,n[:,1]),wb);s=np.maximum(wv+wb+ws,1e-4);c=(cv*wv[:,None]+cb*wb[:,None]+cs*ws[:,None])/s[:,None]
    if not AUTO:
        jz=(520,775) if N=='thadeo' else (432,790);jm=(z>jz[0])&(z<jz[1])
        if jm.any():
            mv_=np.median(nimm(gross,np.repeat(np.array(M['beine']['spalten']).mean(1),200),np.tile(np.linspace(jz[0]+20,jz[1]-20,200),2)),0);ms_=np.median(nimm(gross,np.repeat(M['cy'],200),np.linspace(jz[0]+60,jz[1]-20,200)),0);cs=np.where(jm[:,None],cs*np.clip(mv_/np.maximum(ms_,1),.6,1.8),cs)
            w_=glatt(.0,.5,n[:,1])[:,None];gl_=mv_*(1+.10*n[:,1:2]);q_=(np.abs(n[:,0])**1.5)[:,None]*.75*jm[:,None];c=(cv*wv[:,None]+cb*wb[:,None]+cs*ws[:,None])/s[:,None];c=c*(1-q_)+gl_*q_
    if AUTO: return farbe_auto(x,z,Yb,n,te,cv,cs)
    if 'haar' in M:
        grau=1-glatt(26,52,c[:,2]-c[:,0]);ort=np.where(haar|(z<34),1,np.where(te=='kopf',glatt(36,42,np.abs(x))*(z<80),0));k=(grau*ort)[:,None];c=c*(1-k)+hs*k
    return c
HF=[];G=1024;tex=np.zeros((G,G,3),np.float32);da=np.zeros((G,G),bool);PP=[];NN=[];IJ=[]
for tr in LT:
    q=UV[tr]*G;q[:,1]=G-q[:,1];q-=.5;x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int);xx,yy=np.meshgrid(np.arange(max(x0,0),min(x1,G-1)+1),np.arange(max(y0,0),min(y1,G-1)+1));e=q[1]-q[0];f=q[2]-q[0];de=e[0]*f[1]-e[1]*f[0]
    if abs(de)<1e-9: continue
    a=((xx-q[0,0])*f[1]-(yy-q[0,1])*f[0])/de;bb=((yy-q[0,1])*e[0]-(xx-q[0,0])*e[1])/de;k=(a>-.02)&(bb>-.02)&(a+bb<1.02)
    if k.any(): w=np.stack([1-a[k]-bb[k],a[k],bb[k]],1);PP.append(w@V[LV[tr]]);HF.append(np.full(k.sum(),IH[LV[tr[0]]]));NN.append(w@NO[LV[tr]]);IJ.append(np.c_[yy[k],xx[k]])
PP,NN,IJ=map(np.concatenate,(PP,NN,IJ));NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9
C=np.concatenate([farbe(PP[i:i+30000],NN[i:i+30000]) for i in range(0,len(PP),30000)])
HF=np.concatenate(HF)
if IH.any():
    hx,hz_=M['gelenk']['hand'];HAUT_=[]
    for q in(hx,2*M['cx']-hx): HAUT_.append(bild[int(hz_)+8:int(hz_)+34,int(q)-9:int(q)+9].reshape(-1,3))
    HAUT_=np.concatenate(HAUT_);HAUT_=HAUT_[(HAUT_[:,2]>HAUT_[:,0]+30)&(HAUT_[:,2]>120)];HAUT_=np.median(HAUT_[HAUT_.sum(1)>=np.quantile(HAUT_.sum(1),.5)],0) if len(HAUT_)>40 else np.array([140,178,228.])
    print('Haut',HAUT_.round())
    for sp in(1,-1):
        w0,BA=RI[sp];q=np.flatnonzero(HF&(np.sign(PP[:,0])==np.sign(w0[0])));C[q]=tuschen((PP[q]-w0)@BA.T,NN[q]@BA.T,HTEILE,LH,HAUT_,.45 if AUTO else .36)
        # Unterarm: Hautton laeuft in die Hand ueber; beim Aermel reicht der Bund bis ans Ende
        ar_=np.array([sp*(M['arm'][5][0]-M['arm'][3][0]),M['arm'][5][2]-M['arm'][3][2],-(M['arm'][5][1]-M['arm'][3][1])],float);ar_*=np.sign(ar_[0]*w0[0])if ar_[0]*w0[0]<0 and 0 else 1;ar_/=np.linalg.norm(ar_);r_=PP-w0;t_=r_@ar_;ab_=np.linalg.norm(r_-t_[:,None]*ar_,axis=1);AT_=~HF&(ab_<max(HW[3],HW[4])*1.7)&(np.sign(PP[:,0])==np.sign(w0[0]))&(t_<LH*.4)
        if AN: k=np.flatnonzero(AT_&(t_>-1.5*LH));g_=glatt(-1.5*LH,-.45*LH,t_[k])[:,None];fh_=np.abs(C[k]/np.maximum(C[k].sum(1,keepdims=True),1)-HAUT_/HAUT_.sum()).sum(1);dk_=C[k].max(1)<HAUT_.max()*.55;bn_=np.round((t_[k]+2*LH)/(.05*LH)).astype(int);nz_=np.bincount(bn_,~dk_*1.);sk_=np.bincount(bn_,(~dk_&(fh_<.27))*1.);du_=dk_&(t_[k]>-.75*LH)&(sk_[:26].sum()>.6*nz_[:26].sum());g_=np.maximum(g_,du_[:,None]*1.)*np.maximum(np.maximum(1-glatt(.10,.20,fh_),du_*1.),glatt(-.45*LH,-.2*LH,t_[k]))[:,None];C[k]=C[k]*(1-g_)+HAUT_*g_
        else:
            nm=lambda c:c/np.maximum(c.sum(-1,keepdims=True),1);k=np.flatnonzero(AT_&(t_>-.62*LH));hs=(np.abs(nm(C[k])-nm(HAUT_)).sum(1)<.13)&(C[k].sum(1)>HAUT_.sum()*.42);b_c=k[~hs];gr_=float(t_[k].max()) if len(k) else 0;ob_=gr_
            while len(k) and gr_>-.6*LH: # vom Ende her, solange dort ringsum Haut zu sehen ist
                q_=(t_[k]<=gr_)&(t_[k]>gr_-2.)
                if q_.sum()>20 and hs[q_].mean()<.5: break
                gr_-=2.
            if hs.any() and len(b_c)>50 and ob_-gr_>4: gr_-=3.;b2=b_c[t_[b_c]<gr_+4];b2=b2 if len(b2)>50 else b_c;k2=k[t_[k]>gr_-1.5];C[k2]=np.median(C[b2[t_[b2]>np.quantile(t_[b2],.6)]],0)*(.93+.07*np.sin(t_[k2]*2.2))[:,None];print('Bund verlaengert',len(k2),round(float(gr_/LH),2))
tex[IJ[:,0],IJ[:,1]]=C;da[IJ[:,0],IJ[:,1]]=1;i=nd.distance_transform_edt(~da,return_distances=False,return_indices=True);tex=tex[i[0],i[1]].clip(0,255).astype(np.uint8);cv2.imwrite(f'{TMP}/{N}-haut.png',tex)
def stoff(n,datei,alpha=False):
    mt=bpy.data.materials.new(n);mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF'];im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(datei);im.image.pack();nt.links.new(im.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.85;bs.inputs['Metallic'].default_value=0
    if alpha: nt.links.new(im.outputs['Alpha'],bs.inputs['Alpha']);mt.surface_render_method='BLENDED'
    return mt
m.materials.append(stoff('Haut',f'{TMP}/{N}-haut.png'))
KB=M.get('kopfbild')
if KB:
    # Kopf: vorn, halb und Seite als Originalzeichnung nebeneinander, die Seite waehlt nach Blickrichtung aus (quellen/kopf.js)
    cy=M['cy']-M.get('wv',0);kw=float(math.ceil(KB['huelle']+abs(np.mean([sum(v)/2 for v in M['kopf']['y'].values()])-M['cy'])+14));z0,z1=KB['z0'],KB['z1'];z_naht=z1;mae=(WT.argmax(1)==TEIL.index('maehne')) if 'maehne' in TEIL else np.zeros(len(V),bool);zv=M['sohle']-V[:,2];z1=int(max(z1+24,zv[mae].max()+3 if mae.any() else 0));kw=max(kw,math.ceil(np.abs(V[mae][:,:2]).max()+4) if mae.any() else 0);th=math.radians(42);SK=2 if kw<150 else 1.7;TB=[]
    cq=KB['halb'][2]+cy*math.sin(th);MIT=[KB['vorn'][2],cq,cy]
    for (bi,ma),c in zip([KB['vorn'][:2],KB['halb'][:2],KB['seite'][:2]],MIT):
        ma=ma.copy();l,k=nd.label(ma);q=nd.sum(ma,l,range(1,k+1));ma=np.isin(l,[i+1 for i,v in enumerate(q) if v>400]);loch=nd.binary_fill_holes(ma)&~ma;l,k=nd.label(loch);q=nd.sum(loch,l,range(1,k+1));ma|=np.isin(l,[i+1 for i,v in enumerate(q) if v<60])
        ma=nd.binary_erosion(ma);fa=fuell(bi,ma,2);A_=np.float32([[SK,0,(kw-c)*SK],[0,SK,-z0*SK]]);gr=(int(2*kw*SK),int((z1-z0)*SK));f1=cv2.warpAffine(fa.astype(np.float32),A_,gr,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);a1=cv2.warpAffine(cv2.GaussianBlur(ma.astype(np.float32),(0,0),.8),A_,gr,flags=cv2.INTER_LINEAR);TB.append(np.dstack([f1.clip(0,255),a1*255]))
    cv2.imwrite(f'{TMP}/{N}-kopf.png',np.concatenate(TB,1).astype(np.uint8));mk=stoff('Kopf',f'{TMP}/{N}-kopf.png');m.materials.append(mk);KI=TEIL.index('kopf');ist=(WT.argmax(1)==KI)|mae if AUTO else HK
    ist=ist&~IH
    for q in m.polygons: q.material_index=1 if sum(ist[i] for i in q.vertices)>=2 else 0
    u1=m.uv_layers.new(name='ort1');u2=m.uv_layers.new(name='ort2');P1=np.clip(np.c_[(V[:,0]+kw)/(2*kw),1-(V[:,1]+kw)/(2*kw)],0,1);zz=np.clip((M['sohle']-V[:,2]-z0)/(z1-z0),0,1);u1.data.foreach_set('uv',P1[LV].ravel());u2.data.foreach_set('uv',np.c_[zz,zz*0][LV].ravel());m.uv_layers.active_index=0
    mf=lambda q,c:[(q[0]-c)/kw,(q[1]-z0)/(z1-z0),q[2]/kw,q[3]];import json;o['kopf']=json.dumps(dict(einseitig=KB['einseitig'],naht=(z_naht-z0)/(z1-z0),saum=min(1,(z_naht+22-z0)/(z1-z0)) if AUTO else 0,ver=kw/(z1-z0),yk=(float(np.mean([sum(v)/2 for v in M['kopf']['y'].values()]))-M['cy'])/kw,mund=[mf(KB['mund'],MIT[0]),mf(KB['mundh'],MIT[1])]))
MUND=not AUTO and not KB
if AUTO and MUND: g=dict(mund=(M['mund'][2]*1.75,M['mund'][2]*1.5),mund_z=M['mund'][1]+M['mund'][2]*.45);MX=M['mund'][0]-M['cx']
else: MX=0
if not MUND: g=dict(mund=(10,8),mund_z=M['hals_z']-20)
# ---------- Mund: kleines Netz vor dem Gesicht, acht Mundformen nebeneinander
mw,mh=g['mund'];mz=g['mund_z'];nx,nz=12,8;gx=np.linspace(-mw,mw,nx+1);gz=np.linspace(mz-mh,mz+mh,nz+1);MV=[];MU=[]
for q in gz:
    for p in gx:
        yy=np.arange(ys[-1]-3,-20,-.5);f=wert(fe,np.c_[np.full(len(yy),p+MX),yy,np.full(len(yy),M['sohle']-q)]);k=np.argmax(f>0);MV.append((p+MX,(yy[k] if f[k]>0 else -999)+.9,M['sohle']-q));MU.append(((p+mw)/(2*mw)/8,1-(q-mz+mh)/(2*mh)))
MV=np.array(MV);yg=MV[:,1].reshape(nz+1,nx+1);mitte=np.median(yg[nz//2]);yg=np.maximum(yg,yg.max(1,keepdims=True)-24);yg=np.maximum(yg,np.minimum(mitte,yg.max())-26);MV[:,1]=yg.ravel()
MT=[];w1=nx+1
for a in range(nz):
    for b_ in range(nx): i=a*w1+b_;MT+=[(i,i+1,i+w1+1),(i,i+w1+1,i+w1)]
fw,fh=128,int(128*mh/mw);xx,yy=np.meshgrid(np.linspace(-mw,mw,fw),np.linspace(mz-mh,mz+mh,fh));al=1-glatt(.62,.97,np.maximum(np.abs(xx)/mw,np.abs(yy-mz)/mh)**1.) ;al=np.minimum(al,1-glatt(.7,1.,np.hypot(xx/mw,(yy-mz)/mh)));strip=np.concatenate([np.dstack([mundbild(xx+MX,yy,s) if AUTO and MUND else holm(xx,yy,s) if MUND else np.zeros((fh,fw,3)),al*255]) for s in range(8)],1).clip(0,255).astype(np.uint8);cv2.imwrite(f'{TMP}/{N}-mund.png',strip)
mo=netz('Mund',np.array(MV),np.array(MT));ul=mo.data.uv_layers.new(name='UVMap')
for l in mo.data.loops: ul.data[l.index].uv=MU[l.vertex_index]
mo.data.materials.append(stoff('Mund',f'{TMP}/{N}-mund.png',True));[setattr(q,'use_smooth',True) for q in mo.data.polygons]
# ---------- Figur schlanker stellen (Breite und Tiefe je Hoehe), Kopf, Haende und Schuhe behalten ihre Form
SCHLANK={'mama':dict(z=[150,215,270,340,400,450,520,640,760,800,860],b=[1,.86,.83,.80,.78,.77,.78,.80,.84,.88,.90],t=[1,.88,.82,.78,.76,.76,.78,.82,.9,1,1])}.get(N)
def schlank(x,y,z): return (x,y) if not SCHLANK else (x*np.interp(z,SCHLANK['z'],SCHLANK['b']),y*np.interp(z,SCHLANK['z'],SCHLANK['t']))
if SCHLANK:
    zv_=M['sohle']-V[:,2];nx_,ny_=schlank(V[:,0],V[:,1],zv_);kz_=glatt(-6,6,WT[:,TEIL.index('kopf')]-np.max(np.delete(WT,TEIL.index('kopf'),1),1));nx_=nx_*(1-kz_)+V[:,0]*kz_;ny_=ny_*(1-kz_)+V[:,1]*kz_
    hx_,hz1_=M['gelenk']['hand'];hy1_=M['arm'][5][2]-M['cy']
    for sp in(1,-1):
        w_=sp*(hx_-M['cx']);q_=IH&(np.sign(V[:,0])==np.sign(w_));ax_,ay_=schlank(w_,hy1_,hz1_);nx_[q_]=V[q_,0]+ax_-w_;ny_[q_]=V[q_,1]+ay_-hy1_
    co_=np.zeros(len(V)*3);m.vertices.foreach_get('co',co_);co_=co_.reshape(-1,3);co_[:,0]+=(nx_-V[:,0])*np.sign((co_[:,0]*V[:,0]).sum())*np.abs(co_[:,0]).max()/np.abs(V[:,0]).max();co_[:,1]+=(ny_-V[:,1])*np.sign((co_[:,1]*V[:,1]).sum())*np.abs(co_[:,1]).max()/np.abs(V[:,1]).max();m.vertices.foreach_set('co',co_.ravel());m.update()
# ---------- Skelett
j=M['gelenk']
def pt(x,z,y=0): x,y=schlank(x,y,z);return Vector((float(x)*u,-float(y)*u,(M['sohle']-z)*u))
am=bpy.data.armatures.new('Skelett');ar=bpy.data.objects.new('Skelett',am);sc.collection.objects.link(ar);bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT');BO={}
def kn(n,a,b,e=None): q=am.edit_bones.new(n);q.head=a;q.tail=b;q.parent=BO.get(e);BO[n]=q
hz=j['huefte'][1];kn('Huefte',pt(0,hz-10),pt(0,M['taille_z']-20));kn('Bauch',pt(0,M['taille_z']-20),pt(0,M['brust_z']+20),'Huefte');kn('Brust',pt(0,M['brust_z']+20),pt(0,M['hals_z']+4),'Bauch');kn('Kopf',pt(0,M['hals_z']-4),pt(0,M['oben']),'Brust')
ay=M['arm'];sy=ay[0][2]-M['cy'];ey=ay[2][2]-M['cy'];hy=ay[5][2]-M['cy'];by=lambda z:tab(b['mitte'],np.array([z]))[0]-M['cy']
for s,sp in(('R',1),('L',-1)):
    q=lambda n,y:pt(sp*(j[n][0]-M['cx']),j[n][1],y);kn('Arm'+s,q('schulter',sy),q('ellbogen',ey),'Brust');kn('Unterarm'+s,q('ellbogen',ey),q('hand',hy),'Arm'+s);kn('Hand'+s,q('hand',hy),pt(sp*(ay[-1][0]-M['cx']),ay[-1][1],ay[-1][2]-M['cy']),'Unterarm'+s)
    kn('Bein'+s,q('huefte',by(hz)),q('knie',by(j['knie'][1])),'Huefte');kn('Unterschenkel'+s,q('knie',by(j['knie'][1])),q('knoechel',by(790)),'Bein'+s);kn('Fuss'+s,q('knoechel',by(790)),q('fuss',60),'Unterschenkel'+s)
bpy.ops.object.mode_set(mode='OBJECT')
# ---------- Gewichte
def gewichte(V,WT):
    z=M['sohle']-V[:,2];E=np.exp((WT-WT.max(1,keepdims=True))/5.);E/=E.sum(1,keepdims=True);G={b.name:np.zeros(len(V)) for b in am.bones};ta=M['taille_z'];br=M['brust_z']
    def rumpf(w): h=glatt(ta-45,ta+15,z);c=1-glatt(br-15,br+65,z);G['Huefte'][:]+=w*h;G['Brust'][:]+=w*c;G['Bauch'][:]+=w*np.clip(1-h-c,0,1)
    for i,n in enumerate(TEIL):
        w=E[:,i]
        if n=='kopf': G['Kopf']+=w
        elif n in('hals','haar','maehne'): k=1-glatt(M['hals_z']-(25 if n=='hals' else 45),M['hals_z']+(18 if n=='hals' else 65),z);G['Kopf']+=w*k;G['Brust']+=w*(1-k)
        elif n=='ruecken': G['Brust']+=w
        elif n=='rumpf':
            if AUTO: # Rock und kurze Hose gehen unten mit den Beinen mit
                k=glatt(hz+6,max(M['saum']+16,hz+50),z)*.62;l=glatt(-26,26,V[:,0]);G['BeinR']+=w*k*(1-l);G['BeinL']+=w*k*l;w=w*(1-k)
            rumpf(w)
        elif n[:3]=='arm':
            s=n[3];sp=1 if s=='R' else -1;pr=lambda a,b:(((V[:,0]-sp*(j[a][0]-M['cx']))*sp*(j[b][0]-j[a][0])+(M['sohle']-V[:,2]-j[a][1])*(j[b][1]-j[a][1]))/math.hypot(j[b][0]-j[a][0],j[b][1]-j[a][1]));d1=pr('schulter','ellbogen');d2=pr('ellbogen','hand');l1=math.dist(j['schulter'],j['ellbogen']);l2=math.dist(j['ellbogen'],j['hand']);a=glatt(-22,26,d1);a=a*np.maximum(glatt(M['ws']*.82,M['ws']*1.12,np.abs(V[:,0])),glatt(M['achsel']-22,M['achsel']+8,z)) if AUTO else a;el=glatt(-26,24,d2);ha=glatt(-9,9,d2-l2);G['Brust']+=w*(1-a);G['Arm'+s]+=w*a*(1-el);G['Unterarm'+s]+=w*a*el*(1-ha);G['Hand'+s]+=w*a*el*ha
        else:
            s=n[4];h=glatt(hz-30,hz+38,z);k=glatt(j['knie'][1]-22,j['knie'][1]+22,z);f=glatt(j['knoechel'][1]-14,j['knoechel'][1]+8,z);G['Huefte']+=w*(1-h);G['Bein'+s]+=w*h*(1-k);G['Unterschenkel'+s]+=w*h*k*(1-f);G['Fuss'+s]+=w*h*k*f
    # im Schritt sanft zwischen Becken und Beinen
    return G
for n,w in gewichte(V,WT).items():
    vg=o.vertex_groups.new(name=n);[vg.add([int(i)],float(w[i]),'REPLACE') for i in np.flatnonzero(w>.01)]
mo.vertex_groups.new(name='Kopf').add(list(range(len(MV))),1,'REPLACE')
if not MUND: bpy.data.objects.remove(mo);mo=None
kn_=None
if N.endswith('bobo'):
    # Knopf im linken Ohr wie in den Zeichnungen: grosser Goldknopf mit gelbem Faehnchen, beides ohne Schrift. Hinten sitzt der Gegenknopf
    from mathutils.bvhtree import BVHTree
    kx,kz=158.,82.;BV=BVHTree.FromPolygons(V.tolist(),[tuple(q.vertices) for q in m.polygons]);trifft=lambda x_,z_,s_:(lambda h_:None if h_[0] is None else float(h_[0][1]))(BV.ray_cast(Vector((x_,400*s_,M['sohle']-z_)),Vector((0,-s_,0))))
    ky,kh=trifft(kx,kz,1),trifft(kx,kz,-1);kn_=[];nk=32
    def teil(name,KV,KT,farbe,rau):
        q=netz(name,np.array(KV),np.array(KT));bm_=bmesh.new();bm_.from_mesh(q.data);bmesh.ops.remove_doubles(bm_,verts=bm_.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces);bm_.to_mesh(q.data);bm_.free();mt_=bpy.data.materials.new(name);mt_.use_nodes=True;bs_=mt_.node_tree.nodes['Principled BSDF'];bs_.inputs['Base Color'].default_value=(*farbe,1);bs_.inputs['Metallic'].default_value=0;bs_.inputs['Roughness'].default_value=rau;q.data.materials.append(mt_);[setattr(p_,'use_smooth',True) for p_ in q.data.polygons];q.vertex_groups.new(name='Kopf').add(list(range(len(q.data.vertices))),1,'REPLACE');kn_.append(q)
    KV=[];KT=[]
    for y0_,s_,g_ in((ky+7,1,1.),(kh,-1,.8)):
        n0=len(KV);RK=[(0,15),(8,14),(14,11),(18,7.6),(20,6.6),(22.5,8.2),(25,7.),(26,3.),(26,-12)]
        for r_,h_ in RK: KV+=[(kx+g_*r_*math.sin(w*2*math.pi/nk),y0_+s_*h_*g_,M['sohle']-(kz-g_*r_*math.cos(w*2*math.pi/nk))) for w in range(nk)]
        for a in range(len(RK)-1):
            for w in range(nk): i,j_=n0+a*nk+w,n0+a*nk+(w+1)%nk;KT+=[(i,i+nk,j_+nk),(i,j_+nk,j_)]
    teil('Knopf',KV,KT,(.80,.42,.04),.25)
    # Faehnchen: Stoffband, vom Knopf nach aussen ueber den Ohrrand, leicht gewellt
    KV=[];KT=[];na,nb=16,5;lang,hoch=86.,40.;wi=math.radians(14)
    for d_ in(0,3.2):
        for a in range(na+1):
            for w in range(nb+1):
                l_=a/na*lang-6;q_=(w/nb-.5)*hoch;x_=kx+l_*math.cos(wi)-q_*math.sin(wi);z_=kz+l_*math.sin(wi)+q_*math.cos(wi);KV.append((x_,ky+5.5+d_-max(0,l_-30)**1.5*.030+2.2*math.sin(l_*.10),M['sohle']-z_))
    n1=(na+1)*(nb+1);ix=lambda a,w:a*(nb+1)+w
    for a in range(na):
        for w in range(nb): f_=[ix(a,w),ix(a+1,w),ix(a+1,w+1),ix(a,w+1)];KT+=[(f_[0],f_[1],f_[2]),(f_[0],f_[2],f_[3]),(n1+f_[0],n1+f_[2],n1+f_[1]),(n1+f_[0],n1+f_[3],n1+f_[2])]
    rd=[ix(a,0) for a in range(na+1)]+[ix(na,w) for w in range(1,nb+1)]+[ix(a,nb) for a in range(na-1,-1,-1)]+[ix(0,w) for w in range(nb-1,0,-1)]
    for i,j_ in zip(rd,rd[1:]+rd[:1]): KT+=[(i,j_,n1+j_),(i,n1+j_,n1+i)]
    teil('Fahne',KV,KT,(1.,.62,.0),.7);print('Knopf',kx,round(ky,1),round(kh,1),kz)
for q in [q for q in(o,mo,*(kn_ or [])) if q]: q.parent=ar;md=q.modifiers.new('Skelett','ARMATURE');md.object=ar
# ---------- Bewegungen. Drehungen in Koerperachsen: x = nicken (minus = nach vorn), y = seitlich, z = drehen
ar.animation_data_create();RQ={b.name:b.matrix_local.to_quaternion() for b in am.bones};rad=math.radians
def dreh(x=0,y=0,z=0): return Quaternion((0,0,1),rad(z))@Quaternion((0,1,0),rad(y))@Quaternion((1,0,0),rad(x))
def bewegung(name,n,f,schritt=2):
    ac=bpy.data.actions.new(name);ar.animation_data.action=ac
    for fr in range(0,n+1,schritt):
        p=f(fr/n*2*math.pi);ort=p.pop('ort',(0,0,0))
        for b in ar.pose.bones:
            b.rotation_mode='QUATERNION';q=RQ[b.name];b.rotation_quaternion=q.inverted()@(lambda e_:e_ if isinstance(e_,Quaternion) else dreh(*e_))(p.get(b.name,(0,0,0)))@q;b.keyframe_insert('rotation_quaternion',frame=fr)
        b=ar.pose.bones['Huefte'];b.location=am.bones['Huefte'].matrix_local.to_3x3().inverted()@Vector(ort);b.keyframe_insert('location',frame=fr)
    tr=ar.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,0,ac);ar.animation_data.action=None
s,c=math.sin,math.cos;kind=KIND;h1=M['hoehe'];arm=22 if kind else 21
def seiten(R,L): return R
DICK=.6 if N=='sylt-thadeo' else 0. # dicke Winterjacke: Arme etwas weiter aussen, sonst steckt die Hand im Stoff
# Gehen und Rennen: Der Fuss tritt mit der Ferse auf, steht fest am Boden, rollt ueber die Zehen ab und schwingt durch. Huefte, Knie und Knoechel folgen dem Fuss, darum rutscht nichts
from scipy.interpolate import PchipInterpolator
BK={q.name:q.head_local.copy() for q in am.bones};FU={}
for k in 'RL':
    a_=BK['Fuss'+k];q=np.array([[v_.co.x,-v_.co.y,v_.co.z] for v_ in o.data.vertices]);q=q[(q[:,0]*a_.x>0)&(q[:,2]<h1*.05)];zb=q[:,2].min();q=q[q[:,2]<zb+h1*.012];FU[k]=(-a_.y-q[:,1].min(),q[:,1].max()+a_.y,a_.z-zb,zb)
def gang(name,n,S,D,rolle,halt,hub,paar=False,**w):
    """S = Weg je Doppelschritt in Beinlaengen, D = Anteil am Boden, rolle = Fussneigung (Grad, plus = Zehen hoch) ueber den Schritt, halt = (Auf und Ab der Huefte, Zeitpunkt des tiefsten Punkts), hub = Fuss beim Schwingen anheben"""
    LB=(BK['BeinR'].z-FU['R'][3]);S=S*LB;x_,y_=zip(*rolle);x_=np.array(x_);TH=PchipInterpolator(np.r_[x_-1,x_,x_+1],y_*3)
    def steht(p,k):
        lh,lt,ha,zb=FU[k];th=float(TH(p%1));a=rad(th);pf=-lh*.86 if th>=0 else lt*.9;xf=S*(D/2-p)+w.get('vor',.02)*LB;return np.array([xf+pf-pf*c(a)-ha*s(a),-pf*s(a)+ha*c(a)]),a
    def fuss(p,k):
        if p<=D: return steht(p,k)
        e=1e-3;u_=(p-D)/(1-D);P0,P1=steht(D,k)[0],steht(0,k)[0];m0=(P0-steht(D-e,k)[0])/e*(1-D);m1=(steht(e,k)[0]-P1)/e*(1-D);H=(2*u_**3-3*u_**2+1)*P0+(u_**3-2*u_**2+u_)*m0+(3*u_**2-2*u_**3)*P1+(u_**3-u_**2)*m1;H[1]+=hub*LB*s(math.pi*u_)**2
        lh,lt,ha,zb=FU[k];a=rad(float(TH(p)));unten=min(H[1]-ha*c(a)+min(-lh*s(a),lt*s(a)),9);frei=.012*LB*s(math.pi*u_);H[1]+=max(0,frei-unten);return H,a
    def pose(fr,z0):
        P={};t=fr/n;w1=2*math.pi*t;auf,tief=halt;st=max(0,s(math.pi*(1-((t%(1 if paar else .5))-(D if paar else D))/((1 if paar else .5)-D)))) if D<.5 and (t%(1 if paar else .5))>D else 0
        if D<.5: q=(t%(1 if paar else .5));per=1 if paar else .5;zz=auf*LB*(4*((q-D)/(per-D))*(1-(q-D)/(per-D)) if q>D else -halt[1]*s(math.pi*q/D)) # Flug und Abfedern
        else: zz=-auf*LB*c(2*w1-4*math.pi*tief)
        Wh=dreh(w.get('neig',3),0 if paar else w.get('kipp',2.5)*s(w1),0 if paar else -w.get('dreh',6)*c(w1-.3));ort=Vector((0 if paar else -w.get('seit',.02)*LB*s(w1+.25),0,z0+zz));P['Huefte']=Wh;P['ort']=ort;mx=0
        for k,ph in(('R',0),('L',0 if paar else .5)):
            H,a=fuss((t+ph)%1,k);zb=FU[k][3];hip=BK['Huefte']+ort+Wh@(BK['Bein'+k]-BK['Huefte']);A_=Vector((BK['Fuss'+k].x*w.get('spur',.92),BK['Fuss'+k].y-H[0],zb+H[1]));t0=BK['Unterschenkel'+k]-BK['Bein'+k];s0=BK['Fuss'+k]-BK['Unterschenkel'+k];d=A_-hip;r_=d.length;l1,l2=t0.length,s0.length;mx=max(mx,r_/(l1+l2));r_=min(r_,(l1+l2)*.999);d.normalize();b_=(l1*l1-l2*l2+r_*r_)/(2*r_);po=Vector((.10*(1 if hip.x>0 else -1),-1,0));po-=d*po.dot(d);po.normalize();K_=hip+d*b_+po*math.sqrt(max(0,l1*l1-b_*b_));Wt=t0.rotation_difference(K_-hip);Ws=s0.rotation_difference(hip+d*r_-K_);Wf=dreh(-math.degrees(a),0,0);P['Bein'+k]=Wh.inverted()@Wt;P['Unterschenkel'+k]=Wt.inverted()@Ws;P['Fuss'+k]=Ws.inverted()@Wf
        return P,mx
    lo,hi=-.35*LB,.02*LB
    for _ in range(22):
        z0=(lo+hi)/2
        if max(pose(fr,z0)[1] for fr in range(n))<w.get('streck',.985): lo=z0
        else: hi=z0
    z0=lo
    def f(t):
        fr=t/(2*math.pi)*n;P,_=pose(fr%n,z0);w1=t;ab=arm*w.get('ab',.5)*(1-DICK);b2=w.get('brust',7)
        P['Bauch']=dreh(w.get('bauch',1),-1.6*s(w1),0 if paar else b2*.7*c(w1-.25));P['Brust']=dreh(w.get('brustx',1),-1.6*s(w1),0 if paar else b2*c(w1-.15));Wb=P['Huefte']@P['Bauch']@P['Brust'];P['Kopf']=Wb.inverted()@dreh(w.get('kopf',-1)+w.get('nick',1.2)*c(2*w1+.6),1.2*s(w1-.4),0)
        for k,vz,ph in(('R',1,0),('L',-1,0 if paar else math.pi)):
            q=w1+ph;sw=c(q-.25) if not paar else c(q-1.2);vor=max(0,-sw);el=w.get('ell',24);P['Arm'+k]=(w['schwung']*sw+w.get('armx',-2),-vz*(ab+w.get('abw',0)*(1-sw)/2),0);P['Unterarm'+k]=(-el-w.get('ells',16)*(.5-.5*c(q-.25+.35-math.pi)*-1 if 0 else (.5-.5*c(q-.6))),-vz*4*(1-1.6*DICK),0);P['Hand'+k]=(-4+7*c(q-1.1),vz*3,0)
        return P
    T_=n/24.;ar[name.lower()]=round(S/T_,4);bewegung(name,n,f,1);print(name,'Schritt',round(S,3),'Tempo',round(S/T_,3),'Huefte',round(z0,3),'Bein',round(LB,3),'Fuss',[round(float(q),3) for q in FU['R']])
def ruhe(t,ar_=1):
    P={'Huefte':(0,1.2*s(t),1.5*s(t)),'Bauch':(.8*s(2*t),-1*s(t),0),'Brust':(-1.2*s(2*t),0,1.5*s(t+.5)),'Kopf':(1.5*s(2*t+.6),2.5*s(t),9*s(t+.3)),'ort':(0,0,-h1*.002*(1+s(2*t)))}
    for k,vz in(('R',1),('L',-1)): P['Arm'+k]=((5 if k=='R' else 1)+3*s(t+(0 if k=='R' else 2)),-vz*(arm*(.46 if k=='R' else .52)*(1-DICK)+1.6*s(2*t)),0);P['Unterarm'+k]=((-30 if k=='R' else -23)+5*s(t+(.6 if k=='R' else 2.8)),-vz*5*(1-1.6*DICK),0);P['Hand'+k]=(-5+4*s(2*t+(0 if k=='R' else 1.4)),vz*4,0);P['Bein'+k]=(0,-1.2*s(t),0)
    return P
DREH=float(os.environ.get('DREH','-85')) # Winken: Handflaeche nach vorn
def winken(t):
    P=ruhe(t);P['ArmR']=(-14,(66 if BOBO else 112)+4*s(3*t),0);P['UnterarmR']=(0,34+(16 if BOBO else 24)*s(3*t),0 if BOBO else DREH*.5);P['HandR']=(0,14*s(3*t-.6),0 if BOBO else DREH*.5);P['Kopf']=(-3+2*s(2*t),-6+2*s(t),0);P['Brust']=(0,-3,0);return P
def erzaehlen(t):
    P=ruhe(t);w=.5+.5*s(t);P['ArmR']=(-20-9*s(2*t),-arm*.55+13*w,0);P['UnterarmR']=(-88-15*s(2*t+.5),10,-14*s(t));P['HandR']=(-10+14*s(2*t+1),-12+16*s(2*t),0);P['ArmL']=(-14+8*s(2*t+1.4),arm*.6-10*(1-w),0);P['UnterarmL']=(-80+17*s(2*t+2),-10,12*s(t));P['HandL']=(-8+13*s(2*t+2.6),10,0);P['Kopf']=(3*s(2*t+.4),5*s(t),8*s(t+1));P['Brust']=(0,0,5*s(t));return P
def huepfen(t):
    f=max(0,s(t));d=max(0,-s(t))**1.5;P=ruhe(0);P['ort']=(0,0,h1*(.2*f-.09*d))
    for k,vz in(('R',1),('L',-1)): P['Bein'+k]=(-34*d+8*f,0,0);P['Unterschenkel'+k]=(68*d+16*f,0,0);P['Fuss'+k]=(-34*d+26*f,0,0);P['Arm'+k]=(20*d-10*f,-vz*arm+vz*(105*f),0);P['Unterarm'+k]=(-34*d-12*f,0,0)
    P['Bauch']=(8*d,0,0);P['Kopf']=(-10*f-4*d,0,0);return P
def hopsen(name,n,D,weit_,hoch,neig): # Bobo: kurze Stoffbeine, darum huepft er mit beiden Beinen. Am Boden rollt er ueber die Fuesse, dann fliegt er ein Stueck
    lb=BK['BeinR'].z-FU['R'][3];lh,lt=FU['R'][0]*.7,FU['R'][1]*.8;S=2*lb*s(rad(weit_))/D
    def f(t):
        q=(t/(2*math.pi))%1;P={}
        if q<=D: v=math.asin(s(rad(weit_))*(1-2*q/D));zz=lb*(c(v)-1)-.05*lb*s(math.pi*q/D)
        else: u_=(q-D)/(1-D);v=-rad(weit_)*c(math.pi*u_);zz=lb*(c(v)-1)+hoch*lb*4*u_*(1-u_)
        b=math.degrees(v);zz+=max(lh*s(max(v,0)),lt*s(max(-v,0)))*.55;P['ort']=(0,0,zz);lu=0 if q<=D else s(math.pi*(q-D)/(1-D));dr=0 if q>D else s(math.pi*q/D)
        P['Huefte']=(neig,0,0);P['Bauch']=(3*dr-2*lu,0,0);P['Brust']=(2*dr-3*lu,0,0);P['Kopf']=(-neig*.7+5*dr-4*lu,3*s(t),0)
        for k,vz in(('R',1),('L',-1)): P['Bein'+k]=(-b-neig,0,0);P['Unterschenkel'+k]=(10*lu,0,0);P['Fuss'+k]=(b*.45-8*lu,0,0);P['Arm'+k]=(10-46*lu,-vz*(24+34*lu),0);P['Unterarm'+k]=(-10-10*dr,0,0)
        return P
    ar[name.lower()]=round(S/(n/24.),4);bewegung(name,n,f,1);print(name,'Schritt',round(S,3),'Tempo',round(S/(n/24.),3))
if BOBO: hopsen('Gehen',28,.34,27,.55,5);hopsen('Laufen',28,.28,32,.95,9)
else:
    gang('Gehen',32,1.38,.60,((0,20),(.10,0),(.32,0),(.46,-16),(.60,-46),(.71,-36),(.86,8),(.95,21)),(.013 if kind else .011,.06),.02,vor=-.065,streck=.99,schwung=24 if kind else 20,ell=20 if kind else 16,ells=18,brust=6,dreh=5.5,neig=2.5)
    gang('Laufen',32,2.2 if kind else 2.05,.38,((0,8),(.07,0),(.20,0),(.38,-46),(.55,-64),(.75,-20),(.92,10)),(.075,.45),.13,schwung=34,ell=62,ells=26,brust=8,dreh=7,neig=8,armx=0,ab=.62,vor=-.09,streck=.985,kopf=0,seit=.012,spur=.8)
bewegung('Stehen',96,ruhe,4);bewegung('Winken',60,winken,2);bewegung('Erzaehlen',96,erzaehlen,3);bewegung('Huepfen',28,huepfen,1)
os.makedirs(AUS,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=f'{TMP}/{N}.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=AUS+N+'.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='WEBP',export_image_quality=82,export_yup=True,export_skins=True,export_extras=True,export_optimize_animation_size=True)
print(N,'fertig',len(m.polygons),'Flaechen',os.path.getsize(AUS+N+'.glb')//1024,'KB')
