// Drehbare, realistische Erde mit allen Reisezielen.
import * as THREE from 'three';
import {erde,dunst,pos,bogen,wolken,punkte,R,KLEIN} from './erde.js';
import {orte} from './orte.js';
const ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches;
async function start(el){
  const lw=el.querySelector('canvas'),kn=[...document.querySelectorAll('[data-lon]')],ziele=kn.map(k=>{const z={id:k.dataset.ziel,lon:+k.dataset.lon,lat:+k.dataset.lat,k};z.n=pos(z.lon,z.lat,1);return z});
  const r=new THREE.WebGLRenderer({canvas:lw,antialias:true,alpha:true});r.setPixelRatio(Math.min(devicePixelRatio,KLEIN?2.2:2));r.setClearColor(0,0);
  const sz=new THREE.Scene(),kam=new THREE.PerspectiveCamera(32,1,.05,200),{g,sonne,scharf}=await erde(r);sz.add(g);dunst(g);scharf();
  const wo=wolken(g,sonne),wolk=wo.k;
  // Alle weiteren Orte, an denen die Familie war: kleine Punkte, die Namen kommen beim Naeherkommen
  const mehr=JSON.parse(el.querySelector('script[type="application/json"]').textContent),pk=punkte(g,mehr),mk=[...document.querySelectorAll('[data-besucht]')],mkarte=el.querySelector('.ziel-karte[data-fuer="mehr"]');
  let gew=-1;const zeigMehr=i=>{gew=i;const o=mehr[i];wahl=null;zl=o[1]+Math.round((lon-o[1])/360)*360;zb=o[2];zd=6.7;vl=vb=0;ziele.forEach(x=>x.k.setAttribute('aria-pressed',false));mk.forEach(k=>k.setAttribute('aria-pressed',+k.dataset.besucht===i));el.querySelectorAll('.ziel-karte').forEach(k=>k.hidden=k!==mkarte);mkarte.querySelector('h2').textContent=o[0];mkarte.querySelector('p').textContent=o[4]+'.';mkarte.querySelector('small').textContent=o[3];el.querySelector('.globus-hinweis').hidden=true};
  mk.forEach(k=>k.addEventListener('click',()=>{zeigMehr(+k.dataset.besucht);el.scrollIntoView({behavior:ruhig?'auto':'smooth'})}));
  // Bruecken zwischen den Orten, dazu ein Lichtpunkt, der sie abfaehrt
  const reihe=['sylt','carolinensiel','cuxhaven','hamburg','kiel','billund','ostsee','kaschubei','danzig','masuren','bialystok','warschau','krakau','szaflary','bielsko','energylandia','zabrze','breslau','dresden','leipzig','berlin','wolfsburg','wien','salzburg','bodensee','venedig','florenz','rom','pisa','genua','barcelona','paris','metz','drachenfels','koeln','muenchehagen'].map(i=>ziele.find(z=>z.id===i)).filter(Boolean),B=reihe.map((a,i)=>{const b=reihe[(i+1)%reihe.length],m=bogen([a.lon,a.lat],[b.lon,b.lat]);m.material.opacity=.8;g.add(m);return m});
  const licht=new THREE.Mesh(new THREE.SphereGeometry(.018,16,12),new THREE.MeshBasicMaterial({color:'#ffffff'}));g.add(licht);
  // Das kleine Flugzeug aus Blender fliegt die Strecken ab
  const flieger=new THREE.Group();flieger.visible=false;g.add(flieger);if(!ruhig)orte().then(O=>{const m=new THREE.MeshLambertMaterial({vertexColors:true});flieger.add(new THREE.Mesh(O.flugzeug,m),new THREE.Mesh(O.fluegel,m));sz.add(new THREE.HemisphereLight('#fff','#b9d3e2',2.6));flieger.visible=true;licht.visible=false}).catch(()=>{});const va=new THREE.Vector3(),vo=new THREE.Vector3(),vs=new THREE.Vector3(),mx=new THREE.Matrix4();
  let lon=-30,lat=22,zl=10,zb=47,dist=27,zd=9.6,zieht=0,bx,by,wahl=null,sicht=true,vl=0,vb=0;const NAH=6.35;
  const waehle=z=>{wahl=z;gew=-1;zl=z.lon+Math.round((lon-z.lon)/360)*360;zb=z.lat;zd=6.9;vl=vb=0;ziele.forEach(x=>x.k.setAttribute('aria-pressed',x===z));document.querySelectorAll('.ziel-karte').forEach(k=>k.hidden=k.dataset.fuer!==z.id);document.querySelector('.globus-hinweis').hidden=true;mk.forEach(k=>k.setAttribute('aria-pressed',false))};
  ziele.forEach(z=>z.k.addEventListener('click',()=>waehle(z)));
  const zeiger=new Map();let spanne=0,weg=0;const v=new THREE.Vector3(),v2=new THREE.Vector3();
  lw.addEventListener('pointerdown',e=>{lw.setPointerCapture(e.pointerId);zeiger.set(e.pointerId,[e.clientX,e.clientY]);bx=e.clientX;by=e.clientY;zieht=1;weg=0;spanne=0;vl=vb=0});
  lw.addEventListener('pointermove',e=>{if(!zeiger.has(e.pointerId))return;zeiger.set(e.pointerId,[e.clientX,e.clientY]);if(zeiger.size===2){const[a,b]=[...zeiger.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(spanne)zd=Math.min(19,Math.max(NAH,zd*spanne/d));spanne=d;weg=99;return}
    const f=.022*(dist-R);vl=-(e.clientX-bx)*f;vb=(e.clientY-by)*f;zl+=vl;zb=Math.max(-70,Math.min(80,zb+vb));weg+=Math.abs(e.clientX-bx)+Math.abs(e.clientY-by);bx=e.clientX;by=e.clientY});
  const los=e=>{zeiger.delete(e.pointerId);zieht=zeiger.size;if(weg<7&&e.type==='pointerup'){vl=vb=0;const b=lw.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let best=null,bd=36;ziele.forEach(z=>{if(!z.vorn)return;const kl=z.s.classList.contains('klein'),d=Math.min(Math.hypot(z.x-x,z.y-y)+(kl?0:6),kl?99:Math.hypot(z.x+z.px-x,z.y+z.py+8-y));if(d<bd){bd=d;best=z}});if(best)return waehle(best);let m=-1;bd=26;pk.P.forEach((q,i)=>{v.copy(q);if(v2.copy(kam.position).sub(v).dot(pk.S[i].userData.n)<.2)return;v.project(kam);const d=Math.hypot((v.x+1)/2*W-x,(1-v.y)/2*H-y);if(d<bd){bd=d;m=i}});if(m>=0)zeigMehr(m)}};
  lw.addEventListener('pointerup',los);lw.addEventListener('pointercancel',los);
  el.querySelectorAll('[data-zoom]').forEach(b=>b.addEventListener('click',()=>{zd=Math.min(19,Math.max(NAH,R+(zd-R)*(b.dataset.zoom==='+'?.62:1.6)))}));
  let W=0,H=0;const mass=()=>{W=lw.clientWidth;H=lw.clientHeight;r.setSize(W,H,false);kam.aspect=W/H;if(innerWidth>860)kam.setViewOffset(W,H,-W*.14,-H*.05,W,H);else kam.setViewOffset(W,H,0,-H*.125,W,H);kam.updateProjectionMatrix()};mass();addEventListener('resize',mass);
  new IntersectionObserver(e=>{sicht=e.at(-1).isIntersecting;sicht&&requestAnimationFrame(bild)}).observe(el);
  const sch=el.querySelector('.globus-schilder');ziele.forEach(z=>{z.s=document.createElement('span');z.px=0;z.py=-40;z.zx=0;z.zy=-40;z.eng=true;z.g=document.createElement('i');z.u=document.createElement('u');z.i=new Image(58,58);z.i.alt='';z.i.src=z.k.dataset.bild;z.b=document.createElement('b');z.b.textContent=z.k.dataset.name;z.g.append(z.i,z.b);z.s.append(z.u,z.g);sch.append(z.s)});
  // Jedes Foto sucht sich rund um seinen Ort einen freien Platz. Wo keiner ist, bleibt nur der Punkt, bis man naeher kommt
  const blick=(k,lo,la,d)=>{const nah=Math.min(1,Math.max(0,(12-d)/5));k.position.copy(pos(lo,Math.max(-80,la-nah*11),d));k.lookAt(v.copy(pos(lo,la,R*nah)));return nah};
  const kam2=kam.clone();let pl=null;const RADIEN=[1,1.4,1.85,2.35,2.9],schnitt=(a,b)=>Math.max(0,Math.min(a[2],b[2])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[1],b[1])),kreuzt=(a,b,c,d)=>{const o=(p,q,r)=>(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]);return o(a,b,c)*o(a,b,d)<0&&o(c,d,a)*o(c,d,b)<0};
  function platz(){const D=W/H<.8?R+(zd-R)*1.35:zd,n=[zl,zb,D,W,H,wahl&&wahl.id].join();if(pl){const q=(D-R)*.5;if(n===pl.n||(pl.W===W&&pl.H===H&&pl.wahl===wahl&&Math.abs(zl-pl.lo)<q&&Math.abs(zb-pl.la)<q&&Math.abs(D-pl.D)<(D-R)*.12))return}
    pl={n,lo:zl,la:zb,D,W,H,wahl};kam2.copy(kam);blick(kam2,zl,zb,D);kam2.updateMatrixWorld();
    const klein=W<700,rr=klein?25:32,b0=lw.getBoundingClientRect(),zu=[];
    for(const q of ['.globus-tafel','.globus-zoom']){const b=el.querySelector(q).getBoundingClientRect();if(b.width&&(q!=='.globus-tafel'||innerWidth>860))zu.push([b.left-b0.left-6,b.top-b0.top-6,b.right-b0.left+6,b.bottom-b0.top+6])}
    const L=ziele.filter(z=>{v.copy(z.n).multiplyScalar(R);const da=v2.copy(kam2.position).sub(v).dot(z.n)>.15;v.project(kam2);z.tx=(v.x+1)/2*W;z.ty=(1-v.y)/2*H;z.eng=true;return da&&z.tx>8&&z.tx<W-8&&z.ty>66&&z.ty<H-8}),P=L.map(z=>[z.tx-8,z.ty-8,z.tx+8,z.ty+8]),K=[],F=[];
    // zuerst der gewaehlte Ort, dann die mit dem meisten Platz ringsum
    const frei=z=>Math.min(...L.map(o=>o===z?999:Math.hypot(o.tx-z.tx,o.ty-z.ty)));L.sort((a,b)=>(b===wahl)-(a===wahl)||frei(b)-frei(a));
    const mx=L.reduce((a,z)=>a+z.tx,0)/(L.length||1),my=L.reduce((a,z)=>a+z.ty,0)/(L.length||1);
    for(const z of L){const g=z===wahl?1.35:1,r=rr*g,bw=z.bw=Math.max(r,(z.b.offsetWidth||60)/2+3),unten=r+(klein?17:25);let best=null,bk=1e9;const weg=Math.atan2(z.ty-my,z.tx-mx);
      for(const f of RADIEN)for(let i=0;i<20;i++){const w=i/20*6.283,ox=Math.cos(w)*rr*1.75*f*1.12,oy=Math.sin(w)*rr*1.75*f-8,X=z.tx+ox,Y=z.ty+oy,k=[X-bw,Y-r,X+bw,Y+unten];if(k[0]<4||k[2]>W-4||k[1]<70||k[3]>H-4)continue;
        if(K.some(o=>schnitt(o,k))||zu.some(o=>schnitt(o,k))||P.some(o=>schnitt(o,k)))continue;const a=[z.tx,z.ty],e=[X,Y];let q=f*46+(1-Math.cos(w-weg))*12+Math.hypot(ox-z.zx,oy-z.zy)*.05;for(const o of F)if(kreuzt(a,e,o[0],o[1]))q+=70;for(const o of L)if(o!==z){const lx=ox/(ox*ox+oy*oy),ly=oy/(ox*ox+oy*oy),t=Math.min(1,Math.max(0,(o.tx-z.tx)*lx+(o.ty-z.ty)*ly)),d=Math.hypot(z.tx+ox*t-o.tx,z.ty+oy*t-o.ty);if(t>.03&&d<13)q+=(13-d)*7}for(const o of K)if(kreuzt(a,e,[o[0],o[1]],[o[2],o[3]])||kreuzt(a,e,[o[0],o[3]],[o[2],o[1]]))q+=90;for(const o of F)if(kreuzt(o[0],o[1],[k[0],k[1]],[k[2],k[3]])||kreuzt(o[0],o[1],[k[0],k[3]],[k[2],k[1]]))q+=90;if(q<bk){bk=q;best=[ox,oy,k,a,e]}}
      if(best&&(bk<150||z===wahl)){z.eng=false;z.zx=best[0];z.zy=best[1];K.push(best[2]);F.push([best[3],best[4]])}}}

  let l0=performance.now(),T=0;
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=Math.max(0,Math.min(.05,(t-l0)/1000));l0=t;T+=dt;
    if(!zieht&&!ruhig){zl+=vl;zb=Math.max(-70,Math.min(80,zb+vb));vl*=.93;vb*=.93}
    const f=ruhig?1:1-Math.exp(-dt*2.8);lon+=(zl-lon)*f;lat+=(zb-lat)*f;dist+=((W/H<.8?R+(zd-R)*1.35:zd)-dist)*f;
    const nah=blick(kam,lon,lat,dist);if(!zieht&&Math.abs(vl)+Math.abs(vb)<.02||!pl)platz();const gl=ruhig?1:1-Math.exp(-dt*7);
    sonne.copy(pos(lon-44,Math.min(60,lat*.4+12),1)).normalize();
    if(!ruhig){const u=T*.16,i=Math.floor(u)%B.length,p=u%1,k=p*p*(3-2*p),c=B[i].userData.c;c.getPointAt(k,licht.position);c.getTangentAt(k,va);vo.copy(licht.position).normalize();vs.crossVectors(va,vo).normalize();vo.crossVectors(vs,va);mx.makeBasis(va,vo,vs);flieger.quaternion.setFromRotationMatrix(mx);flieger.position.copy(licht.position).addScaledVector(vo,.03);flieger.scale.setScalar(Math.min(.13,(dist-R)*.022)*Math.min(1,p*9,(1-p)*9)+.0001);wo.lauf.value=-T*.0011}wo.dichte.value+=((1-nah*.94)*.85-wo.dichte.value)*.04;licht.scale.setScalar(Math.min(1.6,(dist-R)/3));
    ziele.forEach(z=>{v.copy(z.n).multiplyScalar(R);z.vorn=v2.copy(kam.position).sub(v).dot(z.n)>.15;v.project(kam);z.x=(v.x+1)/2*W;z.y=(1-v.y)/2*H;z.auf=z===wahl||(dist<13&&!z.eng);
      z.s.style.transform=`translate(${z.x}px,${z.y}px)`;z.s.style.opacity=z.vorn&&z.y>70?1:0;const kl=(z===wahl?'an ':'')+(z.auf?'':'klein');if(kl!==z.kl)z.s.className=z.kl=kl;const dx=z.zx-z.px,dy=z.zy-z.py;if(Math.abs(dx)+Math.abs(dy)>.2||!z.fest){z.fest=1;z.px+=dx*gl;z.py+=dy*gl;z.g.style.transform=`translate(${z.px}px,${z.py}px)`;z.u.style.width=Math.hypot(z.px,z.py)+'px';z.u.style.transform=`rotate(${Math.atan2(z.py,z.px)}rad)`}});
    {const zu=[];ziele.forEach(z=>{if(!z.vorn)return;zu.push([z.x-9,z.y-9,z.x+9,z.y+9]);if(z.auf){const X=z.x+z.px,Y=z.y+z.py,kl=W<700,b=z.bw||40;zu.push([X-b,Y-(kl?25:32),X+b,Y+(kl?42:57)])}});pk.stell(kam,W,H,r.getPixelRatio(),W<700?10:12,W<700?19:21,Math.min(1,Math.max(0,(12.5-dist)/3)),zu,gew)}
    r.render(sz,kam)}
  el.classList.add('bereit');requestAnimationFrame(bild);const z=ziele.find(x=>x.id===location.hash.slice(1));if(z)waehle(z);
}
const el=document.querySelector('.globus');if(el)start(el).catch(f=>{console.warn('Globus nicht verfuegbar',f);el.classList.add('ohne3d')});
