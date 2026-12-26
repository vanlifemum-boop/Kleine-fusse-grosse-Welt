// Startseite: durch die Schiffstuer hinaus in die Welt. Gesteuert vom Scrollen.
import * as THREE from 'three';
import {erde,pos,bogen,R} from './erde.js';
const el=document.querySelector('.film'),ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches;
const kl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),st=(a,b,x)=>{x=kl((x-a)/(b-a));return x*x*(3-2*x)};
async function start(){
  const lw=el.querySelector('canvas'),b=el.querySelector('.film-buehne'),S=[...el.querySelectorAll('.halt')],P=[...el.querySelectorAll('.film-punkte a')],tuer=el.querySelector('.tuer'),aus=el.querySelector('.tuer-ausblick'),kind=el.querySelector('.tuer-kind'),schnur=el.querySelector('.schnur path'),tagF=new THREE.Color('#bfe6f8'),nachtF=new THREE.Color('#183f68'),him=new THREE.Color(),titel=el.querySelector('.film-titel'),nadel=el.querySelector('.nadel');
  const r=new THREE.WebGLRenderer({canvas:lw,antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.setClearColor('#bfe6f8');
  const sz=new THREE.Scene(),kam=new THREE.PerspectiveCamera(34,1,.05,200),{g,sonne,tages,sterne}=await erde(r);sz.add(g);
  const orte=S.map(s=>s.dataset.ort?s.dataset.ort.split(',').map(Number):null),N=S.length;
  // Kamerafahrt je Halt: Laenge, Breite, Abstand
  const K=orte.map((o,i)=>o?[o[0],o[1],o[2]||7.1]:i===0?[-38,24,19]:[18,40,13.5]),B=[];
  for(let i=2;i<N;i++)if(orte[i]&&orte[i-1]){const m=bogen(orte[i-1],orte[i]);g.add(m);B[i]=m}
  let W,H,breit;const mass=()=>{W=b.clientWidth;H=b.clientHeight;breit=W>860;r.setSize(W,H,false);kam.aspect=W/H;kam.updateProjectionMatrix()};mass();addEventListener('resize',mass);
  let ziel=0,p=0,jetzt=-1,sicht=true,mx=0,my=0,ax=0,ay=0;const lies=()=>{const q=el.getBoundingClientRect();ziel=kl(-q.top/(q.height-innerHeight))*(N-1)};addEventListener('scroll',lies,{passive:true});lies();p=ziel;
  addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5},{passive:true});
  P.forEach((a,i)=>a.addEventListener('click',e=>{e.preventDefault();const q=el.getBoundingClientRect();scrollTo({top:scrollY+q.top+(q.height-innerHeight)*i/(N-1),behavior:ruhig?'auto':'smooth'})}));
  new IntersectionObserver(e=>{sicht=e[0].isIntersecting;sicht&&requestAnimationFrame(bild)}).observe(el);
  const v=new THREE.Vector3(),u=new THREE.Vector3();let l0=performance.now();
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=Math.max(0,Math.min(.05,(t-l0)/1000));l0=t;p+=(ziel-p)*(ruhig?1:1-Math.exp(-dt*7));ax+=(mx-ax)*Math.min(1,dt*3);ay+=(my-ay)*Math.min(1,dt*3);
    const n=Math.round(p);if(n!==jetzt){jetzt=n;S.forEach((s,i)=>{s.classList.toggle('an',i===n);s.inert=i!==n});P.forEach((a,i)=>a.setAttribute('aria-current',i===n));b.dataset.halt=n}
    // Tuer: Kamera geht hindurch
    const z=ruhig?0:Math.pow(kl(p/.72),2.3),weg=ruhig?st(.35,.5,p):st(.5,.72,p),m=ruhig?0:1;tuer.style.visibility=weg<1?'visible':'hidden';
    if(weg<1){tuer.style.opacity=1-weg;tuer.style.transform=`scale(${1+z*5.4})`;aus.style.transform=`translate3d(${ax*-26*m}px,${ay*-16*m}px,0) scale(${1.06-z*.12})`;aus.style.opacity=1-st(.12,.34,p);kind.style.opacity=1-st(.2,.4,p);kind.style.transform=`translate3d(${ax*8*m}px,0,0) scale(${1+z*.8})`;}titel.style.opacity=1-st(.05,.26,p);titel.style.transform=`translate3d(${ax*14*m-60*st(0,.3,p)*m}px,${ay*8*m}px,0)`;titel.style.visibility=p<.3?'visible':'hidden';
    // Kamera zwischen den Halten
    const i=kl(Math.floor(p),0,N-2),f=p-i,e=st(.2,.8,f),A=K[i],C=K[i+1],h=Math.sin(Math.PI*e)*(i===0?0:i===N-2?1:.55),lon=A[0]+(C[0]-A[0])*e+ax*2,lat=A[1]+(C[1]-A[1])*e-ay*1.5,d=(A[2]+(C[2]-A[2])*e+h)*(breit?1:1.12);
    const nah=kl((12-d)/5);kam.position.copy(pos(lon,Math.max(-80,lat-nah*13),d));v.copy(pos(lon,lat,R*nah));kam.up.set(0,1,0);kam.lookAt(v);
    if(breit)kam.setViewOffset(W,H,W*.045*st(.6,1,p)*(1-st(N-1.6,N-1.1,p)),-H*.05*nah,W,H);else kam.setViewOffset(W,H,0,H*.165*st(.6,1,p),W,H);
    const nn=st(N-1.75,N-1.15,p);tages.value=1-nn;sterne.material.opacity=nn;him.copy(tagF).lerp(nachtF,nn);r.setClearColor(him);b.style.setProperty('--him','#'+him.getHexString());sonne.copy(pos(lon-46+nn*-128,24-nn*10,1)).normalize();
    B.forEach((m,k)=>{const q=st(k-.8,k-.2,p);m.visible=q>0&&p<N-1.3;m.geometry.setDrawRange(0,Math.floor(m.userData.n*q/3)*3);m.material.opacity=.95*(1-st(k+.6,k+1.3,p)*.65)});
    const o=orte[n];if(o){v.copy(pos(o[0],o[1]));u.copy(v).normalize();v.project(kam);nadel.style.transform=`translate(${(v.x+1)/2*W}px,${(1-v.y)/2*H}px)`;nadel.firstElementChild.textContent=S[n].dataset.name}const zeig=o&&Math.abs(p-n)<.3;nadel.style.opacity=zeig?1:0;const fg=zeig&&S[n].querySelector('figure');schnur.style.opacity=fg?1:0;if(fg){const q=fg.getBoundingClientRect(),c=b.getBoundingClientRect(),x1=(v.x+1)/2*W,y1=(1-v.y)/2*H,x2=breit?q.left-c.left+8:q.left-c.left+q.width/2,y2=breit?q.top-c.top+q.height*.3:q.bottom-c.top-6,h=Math.max(24,Math.abs(x2-x1)*.22);schnur.setAttribute('d',`M${x1} ${y1}Q${(x1+x2)/2} ${Math.max(y1,y2)+h} ${x2} ${y2}`)}
    if(p>.06)r.render(sz,kam)}
  el.classList.add('bereit');requestAnimationFrame(bild);
}
if(el)start().catch(f=>{console.warn('3D nicht verfuegbar',f);el.classList.add('ohne3d');el.querySelectorAll('.halt').forEach(h=>h.inert=false)});
