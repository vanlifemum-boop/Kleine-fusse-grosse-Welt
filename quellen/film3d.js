// Die Weltkugel der Startseite. Gesteuert von film.js.
import * as THREE from 'three';
import {erde,pos,bogen,R,KLEIN} from './erde.js';
const kl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),st=(a,b,x)=>{x=kl((x-a)/(b-a));return x*x*(3-2*x)};
export async function start(Z){
  const{el,b,S,N}=Z,lw=el.querySelector('canvas'),schnur=el.querySelector('.schnur path'),nadel=el.querySelector('.nadel'),tagF=new THREE.Color('#bfe6f8'),nachtF=new THREE.Color('#183f68'),him=new THREE.Color();
  const r=new THREE.WebGLRenderer({canvas:lw,antialias:true,powerPreference:'high-performance'});r.setPixelRatio(Math.min(devicePixelRatio,KLEIN?1.5:2));r.setClearColor('#bfe6f8');
  const sz=new THREE.Scene(),kam=new THREE.PerspectiveCamera(34,1,.05,200),{g,sonne,tages,sterne,comic,nachts}=await erde(r);sz.add(g);
  const orte=S.map(s=>s.dataset.ort?s.dataset.ort.split(',').map(Number):null);
  // Kamerafahrt je Halt: Laenge, Breite, Abstand
  const K=orte.map((o,i)=>o?[o[0],o[1],o[2]||7.1]:i===0?[-38,24,19]:[18,40,13.5]),B=[];
  for(let i=2;i<N;i++)if(orte[i]&&orte[i-1]){const m=bogen(orte[i-1],orte[i]);g.add(m);B[i]=m}
  let W,H,breit,fertig=0,nz=0;const mass=()=>{const w=b.clientWidth,h=b.clientHeight;if(w===W&&h===H)return;W=w;H=h;breit=W>860;r.setSize(W,H,false);kam.aspect=W/H;kam.updateProjectionMatrix();fertig++};mass();addEventListener('resize',mass);
  const v=new THREE.Vector3(),u=new THREE.Vector3();
  function zeichne(){const{p,ax,ay}=Z,n=Math.round(p);
    if(!nz&&p>3){nz=1;nachts().then(()=>fertig++)}
    const i=kl(Math.floor(p),0,N-2),f=p-i,e=i===0?st(.3,.95,f):st(.2,.8,f),A=K[i],C=K[i+1],h=Math.sin(Math.PI*e)*(i===0?0:i===N-2?1:.55),lon=A[0]+(C[0]-A[0])*e+ax*2,lat=A[1]+(C[1]-A[1])*e-ay*1.5,d=(A[2]+(C[2]-A[2])*e+h)*(breit?1:1.12);
    const nah=kl((12-d)/5);kam.position.copy(pos(lon,Math.max(-80,lat-nah*13),d));v.copy(pos(lon,lat,R*nah));kam.up.set(0,1,0);kam.lookAt(v);
    if(breit)kam.setViewOffset(W,H,W*.045*st(.6,1,p)*(1-st(N-1.6,N-1.1,p)),-H*.05*nah,W,H);else kam.setViewOffset(W,H,0,H*.165*st(.6,1,p),W,H);
    // Die echte Erde wird im Vorbeifliegen zur gezeichneten
    comic.value=st(.38,.92,p);
    const nn=st(N-1.75,N-1.15,p);tages.value=1-nn;sterne.material.opacity=nn;him.copy(tagF).lerp(nachtF,nn);r.setClearColor(him);el.style.setProperty('--him','#'+him.getHexString());sonne.copy(pos(lon-46+nn*-128,24-nn*10,1)).normalize();
    B.forEach((m,k)=>{const q=st(k-.8,k-.2,p);m.visible=q>0&&p<N-1.3;m.geometry.setDrawRange(0,Math.floor(m.userData.n*q/3)*3);m.material.opacity=.95*(1-st(k+.6,k+1.3,p)*.65)});
    const o=orte[n];if(o){v.copy(pos(o[0],o[1]));u.copy(v).normalize();v.project(kam);nadel.style.transform=`translate(${(v.x+1)/2*W}px,${(1-v.y)/2*H}px)`;nadel.firstElementChild.textContent=S[n].dataset.name}const zeig=o&&Math.abs(p-n)<.3;nadel.style.opacity=zeig?1:0;const fg=zeig&&S[n].querySelector('figure');schnur.style.opacity=fg?1:0;if(fg){const q=fg.getBoundingClientRect(),c=b.getBoundingClientRect(),x1=(v.x+1)/2*W,y1=(1-v.y)/2*H,x2=breit?q.left-c.left+8:q.left-c.left+q.width/2,y2=breit?q.top-c.top+q.height*.3:q.bottom-c.top-6,h=Math.max(24,Math.abs(x2-x1)*.22);schnur.setAttribute('d',`M${x1} ${y1}Q${(x1+x2)/2} ${Math.max(y1,y2)+h} ${x2} ${y2}`)}
    r.render(sz,kam)}
  // Alles vorab uebersetzen und hochladen, damit beim ersten Scrollen nichts haengt
  await r.compileAsync(sz,kam).catch(()=>{});zeichne();
  let ruhe=0;addEventListener('scroll',()=>{clearTimeout(ruhe);ruhe=setTimeout(()=>fertig++,900)},{passive:true});
  return{zeichne,stand:()=>fertig}
}
