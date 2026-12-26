// Die Weltkugel der Startseite. Gesteuert von film.js.
// Oben steht sie gross und rund hinter Thadeos Tuer, beim Scrollen fliegt man auf sie zu und von Ort zu Ort.
import * as THREE from 'three';
import {erde,dunst,pos,bogen,wolken,punkte,R,KLEIN} from './erde.js';
const kl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),st=(a,b,x)=>{x=kl((x-a)/(b-a));return x*x*(3-2*x)},mi=(a,b,t)=>a+(b-a)*t;
export async function start(Z){
  const{el,b,S}=Z,N=S.length,lw=b.querySelector('canvas'),schnur=b.querySelector('.schnur path'),nadel=b.querySelector('.nadel'),tuer=el.querySelector('.tuer-fenster');
  const r=new THREE.WebGLRenderer({canvas:lw,antialias:true,alpha:true,powerPreference:'high-performance'});r.setPixelRatio(Math.min(devicePixelRatio,KLEIN?2.2:2));r.setClearColor(0,0);
  const sz=new THREE.Scene(),kam=new THREE.PerspectiveCamera(34,1,.05,200),{g,sonne,tages,sterne,scharf}=await erde(r);sz.add(g);dunst(g);tages.value=1;sterne.visible=false;const wo=wolken(g,sonne);
  const O=S.map(s=>s.dataset.ort.split(',').map(Number)),B=[],pk=punkte(g,JSON.parse(el.querySelector('script[type="application/json"]').textContent));
  for(let i=1;i<N;i++){const m=bogen(O[i-1],O[i]);g.add(m);B[i]=m}
  let W,H,breit,fertig=0;const mass=()=>{const w=b.clientWidth,h=b.clientHeight;if(w===W&&h===H)return;W=w;H=h;breit=W>860;r.setSize(W,H,false);kam.aspect=W/H;kam.updateProjectionMatrix();fertig++};mass();addEventListener('resize',mass);
  const v=new THREE.Vector3(),tan=Math.tan(17*Math.PI/180);
  function zeichne(){const{e,i:q,ax,T}=Z,a=st(.12,1,e),i=kl(Math.floor(q),0,N-2),f=st(.15,.85,q-i),A=O[i],C=O[i+1],bk=b.getBoundingClientRect(),tk=tuer.getBoundingClientRect();
    // Oben: Mittelpunkt und Groesse richten sich nach der Tuer, damit die Kugel immer hinter Thadeo steht
    const rp=tk.width*(breit?.6:.52),cx=tk.left-bk.left+tk.width*(.5+ax*.05),cy=tk.top-bk.top+(breit?tk.height*.47:tk.width*.6),weit=Math.sqrt(R*R+(R*H/2/(rp*tan))**2);
    const nah=(breit?7.3:7.9)+Math.sin(Math.PI*f)*.7,lon=mi(6+T*3.2,mi(A[0],C[0],f)+ax*2,a),lat=mi(27,mi(A[1],C[1],f),a),d=Math.exp(mi(Math.log(weit-R),Math.log(nah-R),a))+R;
    kam.position.copy(pos(lon,Math.max(-80,lat-a*13),d));v.copy(pos(lon,lat,R*a));kam.up.set(0,1,0);kam.lookAt(v);
    kam.setViewOffset(W,H,mi(W/2-cx,0,a),mi(H/2-cy,H*.1,a),W,H);sonne.copy(pos(lon-46,24,1)).normalize();wo.lauf.value=-T*.0016;wo.dichte.value=.9*(1-st(.35,.9,e));
    B.forEach((m,k)=>{const x=st(k-.85,k-.15,q)*st(.7,1,e);m.visible=x>0;m.geometry.setDrawRange(0,Math.floor(m.userData.n*x/3)*3);m.material.opacity=.95*(1-st(k+.6,k+1.3,q)*.6)});
    const n=Math.round(q),o=O[n],zeig=e>.8&&Math.abs(q-n)<.3;v.copy(pos(o[0],o[1]));v.project(kam);const x1=(v.x+1)/2*W,y1=(1-v.y)/2*H;nadel.style.transform=`translate(${x1}px,${y1}px)`;nadel.firstElementChild.textContent=S[n].dataset.name;nadel.style.opacity=zeig?1:0;schnur.style.opacity=zeig?1:0;
    if(zeig){const k=S[n].getBoundingClientRect(),x2=k.left-bk.left+k.width/2,y2=k.top-bk.top;schnur.setAttribute('d',`M${x1} ${y1+12}Q${(x1+x2)/2+18} ${(y1+y2)/2} ${x2} ${y2}`)}
    Z.wach=!pk.stell(kam,W,H,r.getPixelRatio(),mi(breit?7:5,breit?13:11,a),breit?21:19,st(.72,1,e),[[x1-14,y1-46,x1+S[n].dataset.name.length*11+40,y1+14]]);
    r.render(sz,kam)}
  // Alles vorab uebersetzen und hochladen, damit beim ersten Scrollen nichts haengt
  await r.compileAsync(sz,kam).catch(()=>{});zeichne();
  scharf().then(()=>fertig++);
  let ruhe=0;addEventListener('scroll',()=>{clearTimeout(ruhe);ruhe=setTimeout(()=>fertig++,900)},{passive:true});
  return{zeichne,stand:()=>fertig}
}
