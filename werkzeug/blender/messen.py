"""Misst Koerper aus Vorder- und Seitenansicht. Ergebnis: gemeinsames Blatt (vorn, Seite, Rueckseite) und Masse wie in masse.py"""
import cv2,numpy as np
from scipy import ndimage as nd
from blatt import figuren,HZ,SOHLE,OBEN
from personen import PERSONEN,ORDNER
g1=lambda v,s:nd.gaussian_filter1d(np.asarray(v,float),s)
def laeufe(z,mind=6):
    d=np.diff(np.r_[0,z.astype(int),0]);return [(a,b-1) for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)) if b-a>=mind]
def messen(ort,wer,wurzel):
    E,_=figuren(f'{wurzel}/assets/animation/orte/{ORDNER.get(ort,ort)}/avatar-modellblatt.webp');L=PERSONEN[ort];i=[p['wer'] for p in L].index(wer);p=L[i];(bv,mv,fv),(bh,mh,_f),(bs,ms,fs)=E[i];tv,ts=mv.copy(),ms.copy();mv=nd.binary_fill_holes(mv) if wer!='bobo' else mv
    rk=p.get('rueck')
    if p.get('links'):
        bs=bs[:,::-1].copy();ms=ms[:,::-1].copy();ts=ts[:,::-1].copy();bh=bh[:,::-1].copy();mh=mh[:,::-1].copy();hx=p['halb'];p=dict(p,halb=(bh.shape[1]-hx[0],hx[1],hx[2],-hx[3]))
        if rk: rk=(rk[0],rk[1],ms.shape[1]-rk[2])
    for im,q in((bv,tv),(bs,ts)): # Himmel zwischen den Haaren und Schatten unter den Schuhen nicht als Farbe verwenden
        c=im.astype(int);w=(np.abs(c-np.median(im[~q],0)).sum(-1)<110)&(c[...,0]-c[...,2]>45);w[(p['kinn']+130 if p['wer']=='mama' else 0):]=0;s=(c[...,0]-c[...,2]>75)&(c[...,0]>140);s[:795]=0;q&=~nd.binary_dilation(w|s,iterations=2);g=mv if im is bv else ms;k=g&~s;l,n=nd.label(nd.binary_opening(k,iterations=2));z=nd.sum(k,l,range(1,n+1));g[790:]&=np.isin(l,[j+1 for j,v in enumerate(z) if v>1500])[790:]
    # ---- Seite: hinten und vorn je Zeile
    y0=np.zeros(HZ);y1=np.zeros(HZ)
    for z in range(HZ):
        s=np.flatnonzero(ms[min(max(z,OBEN+1),SOHLE-2)]);y0[z],y1[z]=(s[0],s[-1]) if len(s) else (y0[z-1],y1[z-1])
    kinn=p['kinn'];mama=wer=='mama';bobo=wer=='bobo';schritt=640 if bobo else 505 if mama else 535
    # ---- Vorn: Mitte, Achsel, Hand, Schritt
    R=[laeufe(mv[z]) for z in range(HZ)];mitte=np.median([ (r[0][0]+r[-1][1])/2 for z,r in enumerate(R) if kinn+60<z<kinn+200 and r]);drei=[z for z in range(kinn+30,620) if len(R[z])>=3 and R[z][0][1]<mitte-20 and R[z][-1][0]>mitte+20 and any(a<mitte+25 and b>mitte-25 for a,b in R[z][1:-1])]
    # laengster zusammenhaengender Bereich
    G=np.split(drei,np.flatnonzero(np.diff(drei)>12)+1);G=max(G,key=len);za,zh=int(G[0]),int(max(z for z in range(G[0],640) if len(R[z])>=2 and (R[z][0][1]<mitte-60)))
    rum=lambda z:next((r for r in R[z] if r[0]<mitte+25 and r[1]>mitte-25),None)
    ob=[rum(z) for z in range(za,min(za+60,zh))];ob=[r for r in ob if r];ws=np.median([(b-a)/2 for a,b in ob]);cx=np.median([(a+b)/2 for a,b in ob]);ws=p.get('breite',ws);zp=p.get('achsel',za)
    zb=next(z for z in range(schritt-60,SOHLE) if all(len([r for r in R[q] if abs((r[0]+r[1])/2-cx)<max(ws,66)*1.1 and r[1]-r[0]>14])==2 for q in range(z,z+8)))
    bei=lambda z:[r for r in R[z] if abs((r[0]+r[1])/2-cx)<max(ws,66)*1.1 and r[1]-r[0]>14][:2]
    # ---- Kopf
    K=range(OBEN,kinn+10,5);kh={};kx={};ky={}
    y1n=np.minimum(y1,nd.minimum_filter1d(y1,27)+3) if not bobo else y1
    for z in K:
        r=R[max(z,OBEN+2)];a,b=(r[0][0],r[-1][1]) if r else (cx-3,cx+3);
        if z>kinn-34 and not bobo: # Kinn und Hals: nicht die Schultern oder den Kragen mitnehmen
            f=(z-kinn+34)/34;w=(b-a)/2;w=min(w,w0*(1-.18*f)) if z>kinn-30 else w
            w*=np.sqrt(max(.03,1-(max(0,z-kinn+14)/25)**2));a,b=(a+b)/2-w,(a+b)/2+w
        else: w0=(b-a)/2
        kh[z]=max((b-a)/2-2,2);kx[z]=(a+b)/2-cx;v=y1n if (p['mund'] and p['mund'][1]-58<z) else y1;t=max(0,z-kinn+14)/25;ky[z]=(y0[z]+2+t*t*26*(not bobo),v[z]-2-t*t*24*(not bobo))
    kopfbild=None
    if not bobo: # Kopf traegt die Zeichnungen selbst: Huelle so gross, dass vorn, halb und Seite hineinpassen
        zk=np.array(list(K));A=np.array([(kh[z] if z<kinn-30 else 0) for z in zk],float);A[zk>=kinn-30]=[max(4,min((R[z][-1][1]-R[z][0][0])/2 if R[z] else 4,w0)) for z in zk[zk>=kinn-30]]
        xm=np.array([kx[z] for z in zk]);a0=y0[zk];a1=np.minimum(y1[zk],np.max(y1[OBEN:kinn-12])+2);th=np.radians(42);yk=0
        B_=(a1-a0)/2;ym_=(a0+a1)/2;q=2.3/1.3;st=((A*np.cos(th))**q+(B_*np.sin(th))**q)**(1/q);gm=xm*np.cos(th)+ym_*np.sin(th);lh=np.array([np.flatnonzero(mh[max(z,OBEN+2)])[[0,-1]] for z in zk],float);ok=zk<kinn-32
        cq=float(np.median(((lh[:,0]+lh[:,1])/2-gm)[ok]));fehl=np.maximum(np.abs((lh[:,0]+lh[:,1])/2-cq-gm)+(lh[:,1]-lh[:,0])/2-st,0);fehl[~ok]=fehl[ok][-1];fehl=g1(nd.maximum_filter1d(fehl,3),1);A=g1(nd.maximum_filter1d(A,3),.8)+fehl*.9+14;B_=g1(nd.maximum_filter1d(B_,3),.8)+fehl*.9+14
        kh={int(z):float(v) for z,v in zip(zk,A)};kx={int(z):float(v) for z,v in zip(zk,g1(xm,1))};ky={int(z):(float(m-b),float(m+b)) for z,m,b in zip(zk,g1(ym_,1),B_)};kh[OBEN-7]=kh[OBEN]*.8;kx[OBEN-7]=kx[OBEN];ky[OBEN-7]=ky[OBEN]
        kopfbild=dict(z0=OBEN-8,z1=kinn+9,vorn=(bv,mv if wer!='mama' else tv,cx),halb=(bh,mh,cq),seite=(bs,ts),mund=p['mund'],mundh=p['halb'],einseitig=int(ort=='salzburg'),huelle=float(max(A.max(),B_.max())))
    # ---- Rumpf: so breit wie zwischen den Armen, darueber die Schultern
    uh={};ux={};uy={};zu=min(zb+10,SOHLE-120);vor=rk[2] if rk else None
    for z in range(kinn+4,zu+1,6):
        r=rum(z) or (cx-ws,cx+ws);h=(r[1]-r[0])/2;x=(r[0]+r[1])/2-cx
        if z<za: h=min(h,ws*1.02+(max(0,z-zp)/max(1,za-zp))*max(0,np.median([(b-a)/2 for a,b in ob])-ws));x*=.4
        if z>zb-4 and bei(z): r=bei(z);h=(r[-1][1]-r[0][0])/2;x=(r[-1][1]+r[0][0])/2-cx
        a,b=y0[z],y1[z]
        if rk and rk[0]-15<z<rk[1]+15: a=max(a,vor)
        k=np.sqrt(max(.05,1-(max(0,kinn+44-z)/42)**2));m=(a+b)/2;uh[z]=max((h-(4.5 if zp-50<z<zh and not bobo else 1.5))*(.45+.55*k),3);ux[z]=x;uy[z]=(m-(m-a-2)*k,m+(b-2-m)*k)
    q=sorted(uh);w=g1([uh[z] for z in q],2.);w4=g1([uh[z] for z in q],4.);uh.update({z:float(v) if z<zp else float(v4) if z<zb-24 and not bobo else uh[z] for z,v,v4 in zip(q,w,w4)})
    # ---- Beine und Schuhe je Zeile
    bz=np.arange(HZ);lr=np.zeros((HZ,4))
    for z in range(zb,SOHLE):
        q=bei(z);lr[z]=(q[0][0],q[0][1],q[1][0],q[1][1]) if len(q)==2 else lr[z-1]
    lr[:zb]=lr[zb+3];lr[SOHLE:]=lr[SOHLE-2]
    # ---- Arme: beide Seiten gemittelt
    ro=np.zeros(HZ);rw=np.zeros(HZ)
    for z in range(HZ):
        r=R[z]
        if za<=z<=zh and len(r)>=2 and r[0][1]<cx: A=[(cx-(r[0][0]+r[0][1])/2,(r[0][1]-r[0][0])/2)]+([((r[-1][0]+r[-1][1])/2-cx,(r[-1][1]-r[-1][0])/2)] if r[-1][0]>cx+ws*.8 else []);ro[z],rw[z]=np.mean(A,0)
        elif z>zh or z<za: ro[z]=np.nan
    ok=np.flatnonzero(~np.isnan(ro)&(rw>0));ro=np.interp(bz,ok,ro[ok]);rw=np.interp(bz,ok,rw[ok]);r0=np.median(rw[za+4:za+24]);ach=za+10
    for z in range(za+8,kinn,-1):
        r=rum(z);h=((r[1]-r[0])/2 if r else ws);ro[z]=min(h-r0,ro[za+9]+0);rw[z]=r0
    zs=next((z for z in range(kinn+8,za) if ro[z]>ws*.86-r0*.25),za-60);zs=max(min(zs,zp-60),zp-int(r0*4.4));zw=zh-(66 if not bobo else 60);ro+=4*np.clip((np.arange(HZ)-zp+30)/40,0,1)
    if not bobo: # Arm aus dem aeusseren Umriss: gleichmaessig schmaler werdend, ohne Dellen
        ka=np.array([np.mean([cx-r[0][0],r[-1][1]-cx]) if r else 0 for r in R]);ka=g1(nd.median_filter(ka,9),4);re_=max(np.median(rw[za+4:za+30]),ws*.24);rh=min(np.median(rw[zw-14:zw+4]),re_*.92);pr=np.interp(bz,[zs,(zs+zw)/2,zw],[max(re_,ws*.29),(re_+max(re_,ws*.29))/2*.96,rh]);k=slice(int(zs),int(zw)+1);ro[k]=np.maximum.accumulate((ka-pr)[k]);rw[k]=pr[k];ro[:int(zs)]=ro[int(zs)]
    ro=g1(ro,5);rw=g1(rw,4);ZZ=[zs,zs+(zw-zs)*.27,zs+(zw-zs)*.52,zs+(zw-zs)*.77,zw-14,zw+4,zw+32,zh-7];arm=[]
    my=lambda z:(max(y0[int(z)],vor if rk and rk[0]-15<z<rk[1]+15 else 0)+y1[int(z)])/2
    ym=np.mean([my(z) for z in range(za-20,za+60)])
    wv=bv.shape[1]
    for k,z in enumerate(ZZ):
        st=(ro[int(min(z+18,zh-8))]-ro[int(z-18)])/36;cs=1/np.hypot(1,st);r=max(rw[int(z)]*cs-1.5,6)
        if k==0: r=min(r,r0*cs)
        arm.append((cx-ro[int(z)],z,wv+ym+(8*k/7 if not bobo else 0),r,r*(1.12 if k<6 else 1.25) if k<7 else r*.9))
    # ---- Gemeinsames Blatt
    wsd=bs.shape[1];hin=cv2.GaussianBlur(cv2.inpaint(bv,np.uint8(~nd.binary_erosion(mv,iterations=5))*255,3,cv2.INPAINT_TELEA),(0,0),16);bl=np.concatenate([bv,bs,hin[:,::-1]],1);mm=np.concatenate([tv,ts,tv[:,::-1]],1);cyl=np.mean([my(z) for z in range(kinn+40,zb)]);tw=lambda d:{z:(v[0]+wv,v[1]+wv) for z,v in d.items()}
    nase=None
    if p['mund'] and not kopfbild:
        mz=p['mund'][1];zn=mz-44+int(np.argmax(g1(y1,1.5)[mz-44:mz-5]));nase=(p['mund'][0]-cx,zn,y1n[zn]+wv-6,11,12,max(8,y1[zn]-y1n[zn]+4))
    kk=np.array([ky[z] for z in K if (OBEN+60<z<kinn-10)]).mean(0)+wv
    bm=lambda z:(y0[z]+y1[z])/2+wv;M=dict(hoehe=p.get('hoehe') or (1.66 if mama else float(np.clip(1.66*next((E[k][0][2] for k,q in enumerate(L) if q['wer']=='mama'),fv*.73)/fv,1.12,1.3))),cx=cx,umlauf=p.get('umlauf',.30),cy=cyl+wv,cb=wv+wsd+(wv-1-cx),sohle=SOHLE,oben=OBEN,kopf=dict(hw=kh,xc=kx,y=tw(ky),p=2.3),nase=nase,ohren=[],hals=dict(hw={kinn-26:max(16,min(kh[max(kh)]*.7,40)),kinn+44:max(18,min(ws*.5,44))},y={kinn-26:(kk[0]*.55+kk[1]*.45-34,kk[0]*.45+kk[1]*.55+6),kinn+44:(cyl+wv-30,cyl+wv+26)},p=2),rumpf=dict(hw=uh,xc=ux,y=tw(uy),p=2.45),beine=dict(z=(zb-34,SOHLE-1),lr=lr,mitte={z:bm(z) for z in range(zb-40,SOHLE,8)},tiefe={z:max((y1[z]-y0[z])/2-2,8) for z in range(zb-40,SOHLE,8)}),arm=arm,
        gelenk=dict(schulter=(cx-ro[int(max(zs,zp-r0*2.3))],max(zs,zp-r0*2.3)),ellbogen=arm[2][:2],hand=arm[5][:2],huefte=(cx-ws*.48,schritt-(34 if not bobo else 60)),knie=(float(np.mean(lr[int((schritt+SOHLE)/2)][:2])),int((schritt+SOHLE)/2)-8),knoechel=(float(np.mean(lr[785][:2])),788),fuss=(float(np.mean(lr[825][:2])),828)),
        hals_z=kinn+8,brust_z=kinn+(92 if not bobo else 80),taille_z=schritt-(100 if not bobo else 130),koerper_y=(kk[0]+.6*(kk[1]-kk[0]),kk[0]+.75*(kk[1]-kk[0])),hinten_y=(-2e4,-1e4),saum=zb,mund=p['mund'],wer=wer,rand=np.array([(rum(z) or (cx-ws,cx+ws)) for z in range(HZ)],float),kopfbild=kopfbild,wv=wv,achsel=zp,hemd=p.get('hemd'),muster=p.get('muster'),haar_bis=p.get('haar_bis',0),vor=rk[2]+wv if rk else None,rk=rk,ws=ws,kinn=kinn,y0=g1(y0,1.2)+wv,y1=g1(y1,1.2)+wv,lr=lr,weit=(mv.shape[1]/2+20,(y1.max()-y0.min())/2+45))
    if rk:
        z0,z1,_=rk;M['rueck']=dict(hw={z:ws*.72*np.sqrt(max(.05,1-((z-(z0+z1)/2)/((z1-z0)/2+4))**4)) for z in range(z0,z1+1,6)},y={z:(y0[z]+2+wv,max(vor,y0[z]+12)+18+wv) for z in range(z0,z1+1,6)},p=3)
    if p.get('haar_bis') : # lange Haare neben und hinter dem Hals
        kz=np.arange(kinn-14,kinn+72,6);hh=[]
        for z in kz: r=R[z];a,b=(r[0][0],r[-1][1]) if z<kinn+10 else (rum(z) or (cx-50,cx+50));hh.append(((b-a)/2-2,(a+b)/2-cx))
        h=np.array(hh);h[:,0]=np.minimum(h[:,0],ws*1.08);e=np.sqrt(np.clip(1-((kz-kinn-1)/74)**4,.05,1));M['maehne']=dict(hw=dict(zip(kz,h[:,0]*(.6+.4*e))),xc=dict(zip(kz,g1(h[:,1],2))),y={int(z):(y0[z]+2+wv,y0[z]+2+wv+(70*q)) for z,q in zip(kz,e)},p=2.3)
    if bobo: # der Teddy ist rundlich: Kopf, Ohren und Arme von Hand gesetzt
        kz=np.arange(22,300,6);kr=np.sqrt(np.clip(1-((kz-160)/141)**2,.004,1));km=(ky[160][0]+ky[160][1])/2+wv-14
        M.update(kopf=dict(hw=dict(zip(kz,160*kr)),y=dict(zip(kz,[(km-132*k,km+132*k) for k in kr])),p=2.1),nase=(0,215,km+112,62,50,56),ohren=[(148,88,km-14,56,58,34)])
        M['arm']=[(cx-88,352,cyl+wv+6,46,50),(cx-128,388,cyl+wv+8,50,54),(cx-165,432,cyl+wv+12,53,56),(cx-196,478,cyl+wv+16,55,56),(cx-216,508,cyl+wv+18,54,56),(cx-222,520,cyl+wv+18,53,55),(cx-226,528,cyl+wv+18,50,52),(cx-228,534,cyl+wv+18,46,48)]
        for z in M['rumpf']['hw']: M['rumpf']['hw'][z]=float(np.interp(z,[272,280,288,298,312,330,420,520,600,660],[46,64,78,90,101,112,140,160,168,160]));M['rumpf']['xc'][z]=0;a,b=M['rumpf']['y'][z];M['rumpf']['y'][z]=(cyl+wv-np.interp(z,[272,280,288,298,312,330,560,660],[40,54,65,75,84,92,118,100]),cyl+wv+np.interp(z,[272,280,288,298,312,330,560,660],[40,55,67,78,88,96,126,96]))
        M['gelenk'].update(schulter=M['arm'][0][:2],ellbogen=M['arm'][2][:2],hand=M['arm'][5][:2])
    print(ort,wer,'Achsel',za,'Hand',zh,'Beine',zb,'Breite',round(ws),'Schulter',zs,'Hoehe',round(M['hoehe'],2));return bl,mm,M
