// Die Weltkugel der Startseite. Gesteuert von film.js.
import * as THREE from 'three';
import {erde,pos,bogen,R,KLEIN} from './erde.js';
const kl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),st=(a,b,x)=>{x=kl((x-a)/(b-a));return x*x*(3-2*x)},mi=(a,b,t)=>a+(b-a)*t;
export async function start(Z){
  const{el,b,S,reise}=Z,N=S.length,lw=b.querySelector('canvas'),schnur=b.querySelector('.schnur path'),nadel=b.querySelector('.nadel');
  const r=new THREE.WebGLRenderer({canvas:lw,antialias:true,powerPreference:'high-performance'});r.setPixelRatio(Math.min(devicePixelRatio,KLEIN?1.5:2));r.setClearColor('#bfe6f8');
  const sz=new THREE.Scene(),kam=new THREE.PerspectiveCamera(34,1,.05,200),{g,sonne,tages,sterne,scharf}=await erde(r);sz.add(g);tages.value=1;sterne.material.opacity=0;
  const O=S.map(s=>s.dataset.ort.split(',').map(Number)),B=[];
  for(let i=1;i<N;i++){const m=bogen(O[i-1],O[i]);g.add(m);B[i]=m}
  let W,H,breit,fertig=0;const mass=()=>{const w=b.clientWidth,h=b.clientHeight;if(w===W&&h===H)return;W=w;H=h;breit=W>860;r.setSize(W,H,false);kam.aspect=W/H;kam.updateProjectionMatrix();fertig++};mass();addEventListener('resize',mass);
  const v=new THREE.Vector3(),u=new THREE.Vector3(),tan=Math.tan(17*Math.PI/180);
  function zeichne(){const{e,i:q,ax,T}=Z,a=st(.05,1,e),i=kl(Math.floor(q),0,N-2),f=st(.15,.85,q-i),A=O[i],C=O[i+1];
    // oben: die ganze Erde wie ein Huegel unter der Tuer. unten: nah ueber dem Ort
    const weit=R/(tan*(breit?1.5:Math.max(.62,W/H*1.35)))*1.02,nah=(breit?7.3:7.9)+Math.sin(Math.PI*f)*.7,lon=mi(8+T*2.2,mi(A[0],C[0],f)+ax*2,a),lat=mi(30,mi(A[1],C[1],f),a),d=mi(weit,nah,a);
    kam.position.copy(pos(lon,Math.max(-80,lat-a*13),d));v.copy(pos(lon,lat,R*a));kam.up.set(0,1,0);kam.lookAt(v);
    kam.setViewOffset(W,H,0,H*mi(breit?-.95:-.47,breit?.1:.1,a),W,H);sonne.copy(pos(lon-46,24,1)).normalize();
    B.forEach((m,k)=>{const x=st(k-.85,k-.15,q)*st(.7,1,e);m.visible=x>0;m.geometry.setDrawRange(0,Math.floor(m.userData.n*x/3)*3);m.material.opacity=.95*(1-st(k+.6,k+1.3,q)*.6)});
    const n=Math.round(q),o=O[n],zeig=e>.8&&Math.abs(q-n)<.3;v.copy(pos(o[0],o[1]));v.project(kam);const x1=(v.x+1)/2*W,y1=(1-v.y)/2*H;nadel.style.transform=`translate(${x1}px,${y1}px)`;nadel.firstElementChild.textContent=S[n].dataset.name;nadel.style.opacity=zeig?1:0;schnur.style.opacity=zeig?1:0;
    if(zeig){const k=S[n].getBoundingClientRect(),c=b.getBoundingClientRect(),x2=k.left-c.left+k.width/2,y2=k.top-c.top;schnur.setAttribute('d',`M${x1} ${y1+12}Q${(x1+x2)/2+18} ${(y1+y2)/2} ${x2} ${y2}`)}
    r.render(sz,kam)}
  // Alles vorab uebersetzen und hochladen, damit beim ersten Scrollen nichts haengt
  await r.compileAsync(sz,kam).catch(()=>{});zeichne();
  scharf().then(()=>fertig++);
  let ruhe=0;addEventListener('scroll',()=>{clearTimeout(ruhe);ruhe=setTimeout(()=>fertig++,900)},{passive:true});
  return{zeichne,stand:()=>fertig}
}
