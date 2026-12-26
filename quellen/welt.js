// Die kleine Welt: Thadeo laeuft oben, der Planet dreht sich beim Scrollen unter ihm.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
const N=7, SCHRITT=Math.PI*2/N, RAD=10;
const ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches;
// Himmel oben/unten, Sonne, Helligkeit, Nacht 0..1 - je Station
const ZEIT=[
 ['#8fd3f2','#fff3d6','#fff1d0',2.9,1.25,0],   // Morgen daheim
 ['#7cc9ee','#e6f6fb','#ffffff',3.1,1.35,0],   // Insel
 ['#86cdf0','#fde9ea','#fff6e6',3.0,1.3,0],    // Turm
 ['#6fc3ee','#fff0cf','#fff0cc',3.2,1.25,0],   // Stadt
 ['#5bb6de','#ffe2b0','#ffe0a6',3.0,1.15,0],   // Hafen, Nachmittag
 ['#f7a37b','#ffe0a0','#ffbe78',2.9,.95,.15],  // Abendrot
 ['#101a44','#3d3f7d','#93a6ff',.95,.62,1],    // Nacht am Feuer
 ['#8fd3f2','#fff3d6','#fff1d0',2.9,1.25,0]];
const C=h=>new THREE.Color(h);
const Z=ZEIT.map(z=>({o:C(z[0]),u:C(z[1]),s:C(z[2]),si:z[3],hi:z[4],n:z[5]}));
export async function start(el){
  const buehne=el.querySelector('.welt-buehne'), leinwand=el.querySelector('canvas'), himmel=el.querySelector('.welt-himmel');
  const etappen=[...el.querySelectorAll('.etappe')], punkte=[...el.querySelectorAll('.welt-punkte a')], titel=el.querySelector('.welt-titel');
  const r=new THREE.WebGLRenderer({canvas:leinwand,antialias:true,alpha:true,powerPreference:'high-performance'});
  const klein=()=>innerWidth<820;
  r.setPixelRatio(Math.min(devicePixelRatio,klein()?1.75:2)); r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFShadowMap;
  r.toneMapping=THREE.NoToneMapping;
  const sz=new THREE.Scene(), kam=new THREE.PerspectiveCamera(34,1,.5,80);
  const hemi=new THREE.HemisphereLight('#ffffff','#d9c39a',1.3), sonne=new THREE.DirectionalLight('#fff',3);
  sonne.position.set(-7,20,9); sonne.target.position.set(0,9.6,-1); sonne.castShadow=true; sonne.shadow.mapSize.set(klein()?1024:2048,klein()?1024:2048);
  Object.assign(sonne.shadow.camera,{left:-9,right:9,top:8,bottom:-7,near:1,far:32}); sonne.shadow.bias=-.0006; sonne.shadow.normalBias=.03; sonne.shadow.radius=5;
  sz.add(hemi,sonne,sonne.target);
  const planet=new THREE.Group(); sz.add(planet);
  const lade=new GLTFLoader(); lade.setMeshoptDecoder(MeshoptDecoder);
  const g=await lade.loadAsync(el.dataset.modell);
  const teil=n=>g.scene.getObjectByName(n), mats=new Set();
  g.scene.traverse(o=>{if(o.isMesh){o.castShadow=o.name!=='boden'&&!/wolke/.test(o.name);o.receiveShadow=true;mats.add(o.material);o.frustumCulled=false}});
  const glow=[...mats].filter(m=>/glow/.test(m.name));
  const thadeo=teil('thadeo'), wolken=[0,1,2].map(i=>teil('wolke'+i)); thadeo.removeFromParent(); wolken.forEach(w=>w.removeFromParent());
  planet.add(g.scene); sz.add(thadeo); thadeo.scale.setScalar(1.12);
  const pfad=-7*Math.PI/180; thadeo.position.set(0,RAD*Math.cos(pfad),-RAD*Math.sin(pfad));
  const gl={L:teil('beinL')||thadeo.getObjectByName('beinL'),R:thadeo.getObjectByName('beinR'),aL:thadeo.getObjectByName('armL'),aR:thadeo.getObjectByName('armR')};
  // Wolken als eigener, langsamer Ring
  const luft=new THREE.Group(); sz.add(luft);
  for(let i=0;i<11;i++){const w=wolken[i%3].clone(),a=i/11*Math.PI*2+.2,h=RAD+3.9+(i*7%5)*.42;w.position.set(Math.sin(a)*h,Math.cos(a)*h,-3.2-(i*3%4)*1.1);w.rotation.set(0,0,-a);w.scale.setScalar(.8+(i%3)*.16);luft.add(w)}
  // Sterne
  const sg=new THREE.BufferGeometry(),sp=[];for(let i=0;i<420;i++)sp.push((Math.random()-.5)*70,2+Math.random()*34,-26-Math.random()*12);sg.setAttribute('position',new THREE.Float32BufferAttribute(sp,3));
  const sm=new THREE.PointsMaterial({color:'#fff6d8',size:.16,transparent:true,opacity:0,depthWrite:false}); sz.add(new THREE.Points(sg,sm));
  // Moewen
  const mg=new THREE.BufferGeometry();mg.setAttribute('position',new THREE.Float32BufferAttribute([-.5,.12,0,0,0,.08,0,0,-.1,.5,.12,0,0,0,-.1,0,0,.08],3));
  const mm=new THREE.MeshBasicMaterial({color:'#fff',side:THREE.DoubleSide}),moewen=[...Array(5)].map(()=>{const m=new THREE.Mesh(mg,mm);sz.add(m);return m});
  // Lagerfeuer: Licht und Funken haengen an der Flamme
  const fl=teil('flamme'), feuer=new THREE.PointLight('#ff8b32',0,9,1.6); feuer.position.set(0,.9,0); fl.add(feuer);
  const fn=26,fp=new Float32Array(fn*3),fs=[...Array(fn)].map(()=>Math.random()),fg=new THREE.BufferGeometry();fg.setAttribute('position',new THREE.BufferAttribute(fp,3));
  const fm=new THREE.PointsMaterial({color:'#ffc05a',size:.07,transparent:true,depthWrite:false}),funken=new THREE.Points(fg,fm);funken.frustumCulled=false;fl.add(funken);
  const beweg={schiff:teil('schiff'),b1:teil('boot1'),b2:teil('boot2'),bus:teil('bus'),mama:teil('mama')};
  const ruhe=new Map(Object.values(beweg).map(o=>[o,{p:o.position.clone(),q:o.quaternion.clone()}]));
  let breite=0,hoehe=0;
  function mass(){breite=buehne.clientWidth;hoehe=buehne.clientHeight;r.setSize(breite,hoehe,false);kam.aspect=breite/hoehe;kam.updateProjectionMatrix()}
  mass(); addEventListener('resize',mass);
  let s=ziel(),akt=-1,phase=0,tempo=0,letzte=performance.now(),mx=0,my=0,zx=0,zy=0,sicht=true,sprung=0,dreh=0;
  addEventListener('pointermove',e=>{zx=e.clientX/innerWidth-.5;zy=e.clientY/innerHeight-.5},{passive:true});
  leinwand.addEventListener('click',()=>{sprung=1});
  new IntersectionObserver(e=>{sicht=e[0].isIntersecting;if(sicht){letzte=performance.now();requestAnimationFrame(bild)}}).observe(el);
  function ziel(){const b=el.getBoundingClientRect(),p=Math.min(1,Math.max(0,-b.top/(b.height-innerHeight)))*N,i=Math.floor(p),f=p-i,t=Math.min(1,Math.max(0,(f-.26)/.48));return i+t*t*(3-2*t)}
  const q=new THREE.Quaternion(),e=new THREE.Euler(),v=new THREE.Vector3(),fa=C('#fff'),fb=C('#fff');
  function bild(t){
    if(!sicht)return; requestAnimationFrame(bild);
    const dt=Math.max(0,Math.min(.05,(t-letzte)/1000)); letzte=t; const T=t/1000, alt=s, z=ziel();
    s+=(z-s)*(ruhig?1:1-Math.exp(-dt*5.5)); if(Math.abs(z-s)<1e-4)s=z;
    const v0=(s-alt)/Math.max(dt,.001); tempo+=(v0-tempo)*Math.min(1,dt*9);
    planet.rotation.z=s*SCHRITT; luft.rotation.z=s*SCHRITT*.55+(ruhig?0:T*.008);
    const i=Math.min(N-1,Math.floor(s)),f=s-i,A=Z[i],B=Z[i+1],unterwegs=Math.sin(Math.PI*f);
    // Licht und Himmel
    fa.lerpColors(A.o,B.o,f);fb.lerpColors(A.u,B.u,f);himmel.style.background=`linear-gradient(#${fa.getHexString()},#${fb.getHexString()} 78%)`;
    sonne.color.lerpColors(A.s,B.s,f);sonne.intensity=A.si+(B.si-A.si)*f;hemi.intensity=A.hi+(B.hi-A.hi)*f;const nacht=A.n+(B.n-A.n)*f;
    hemi.color.set('#ffffff').lerp(C('#8f9bff'),nacht);sm.opacity=Math.max(0,nacht*1.5-.5);glow.forEach(m=>m.emissiveIntensity=.12+nacht*1.5);
    feuer.intensity=nacht*(24+(ruhig?0:Math.sin(T*11)*3+Math.sin(T*23)*2.4)); fl.scale.set(1.15,1.15*(ruhig?1:1+.09*Math.sin(T*9)),1.15);
    for(let k=0;k<fn;k++){const u=(fs[k]+T*(.22+.2*fs[(k+7)%fn]))%1;fp[k*3]=Math.sin(k*9+T*1.3)*.24*u;fp[k*3+1]=.5+u*2.4;fp[k*3+2]=Math.cos(k*5+T)*.2*u}fg.attributes.position.needsUpdate=!ruhig;fm.opacity=nacht;
    // Thadeo
    const lauf=Math.min(1,Math.abs(tempo)*2.4),richtung=tempo<-.02?-1:1; phase+=dt*(6+lauf*6)*lauf;
    const soll=lauf>.06?richtung*1.32:.22+zx*.9; dreh+=(soll-dreh)*Math.min(1,dt*7); if(sprung>0)sprung=Math.max(0,sprung-dt*1.5);
    const hoch=sprung>0?Math.sin(Math.PI*(1-sprung))*.9:0, w=Math.sin(phase)*.78*lauf;
    thadeo.rotation.set(0,dreh+(sprung>0?(1-sprung)*Math.PI*2:0),0); thadeo.position.y=RAD*Math.cos(pfad)+hoch+Math.abs(Math.cos(phase))*.05*lauf+(ruhig?0:Math.sin(T*2)*.006);
    gl.L.rotation.x=w;gl.R.rotation.x=-w;gl.aL.rotation.set(-w*.8,0,-.3);const wink=lauf<.1?1:0;gl.aR.rotation.x=w*.8*(1-wink);gl.aR.rotation.z=wink&&(i===0&&f<.02||sprung>0)?2.55+Math.sin(T*6)*.22:.3;
    // Schiffe, Bus, Mama
    if(!ruhig){for(const[k,o]of Object.entries(beweg)){const u=ruhe.get(o);o.position.copy(u.p);o.quaternion.copy(u.q);
      if(k==='schiff'||k[0]==='b'&&k!=='bus'){v.copy(u.p).normalize();o.position.addScaledVector(v,Math.sin(T*1.1+k.length)*.06);q.setFromEuler(e.set(Math.sin(T*.8+k.length)*.035,0,Math.sin(T*.9)*.03));o.quaternion.multiply(q)}
      if(k==='bus'){v.copy(u.p).normalize();o.position.addScaledVector(v,Math.abs(Math.sin(T*13))*.012)}
      if(k==='mama'){q.setFromEuler(e.set(0,0,Math.sin(T*3)*.05));o.quaternion.multiply(q)}}}
    moewen.forEach((m,k)=>{const nah=Math.max(0,1-Math.min(Math.abs(s-1),Math.abs(s-4))*1.7);m.visible=nah>.02;const a=T*.35+k*1.3;m.position.set(Math.cos(a)*(4+k*.5),13.3+k*.35+Math.sin(T+k)*.2,-2+Math.sin(a)*2.4);m.rotation.set(0,-a,0);m.scale.set(.6*nah,.6*nah*(1+Math.sin(T*7+k)*1.6),.6*nah)});
    // Kamera
    mx+=(zx-mx)*Math.min(1,dt*3);my+=(zy-my)*Math.min(1,dt*3); const hk=breite/hoehe<.85, start=Math.max(0,1-s*3), ende=Math.max(0,1-(N-s)*3);
    const weit=(hk?21.5:13.6)+unterwegs*3.2+(hk?0:start*2.6); 
    kam.position.set(mx*(ruhig?0:2.2),RAD+(hk?3.6:3.1)+unterwegs*1.4-my*(ruhig?0:1),weit);
    kam.lookAt(0,RAD+(hk?-1.0:.95)-unterwegs*.4,0);
    const schub=hk?0:-.17*(1-start)*(1-ende*.0); kam.setViewOffset(breite,hoehe,schub*breite,(hk?0:-start*.075*hoehe),breite,hoehe);
    // Texte
    const n=Math.round(s); if(n!==akt){akt=n;etappen.forEach((x,k)=>{const an=k===n;x.classList.toggle('an',an);x.inert=!an});punkte.forEach((x,k)=>x.setAttribute('aria-current',k===n%N?'true':'false'));buehne.dataset.nacht=Z[n].n>.5?'1':'0'}
    titel.style.opacity=Math.max(0,1-s*3.4); titel.style.transform=`translateY(${-s*160}px)`;
    r.render(sz,kam);
  }
  el.classList.add('bereit'); requestAnimationFrame(bild);
  punkte.forEach((a,k)=>a.addEventListener('click',x=>{x.preventDefault();scrollTo({top:el.offsetTop+(el.offsetHeight-innerHeight)*k/N,behavior:ruhig?'auto':'smooth'})}));
}
const el=document.querySelector('.welt');
if(el)start(el).catch(f=>{console.warn('3D-Welt nicht verfuegbar',f);el.classList.add('ohne3d')});
