// Thadeos Welt: Die echte Erde wird beim Scrollen zur gemalten Erde. Dann landet man auf einem kleinen Planeten,
// auf dem Mama und Thadeo (in Blender gebaut, werkzeug/blender) von Stadt zu Stadt laufen und erzaehlen.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {erde,dunst,pos,R as RE,KLEIN} from './erde.js';
import {orte} from './orte.js';
const ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches,R=15,PI=Math.PI,Z0=-8,Z1=5,glatt=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},zufall=s=>()=>{s=(s*16807)%2147483647;return s/2147483647};
// Hoehe des Bodens: rund um die Achse eine Kugel, nach hinten fast flach, nach vorn schliesst sie sich
const hoch=z=>z<3?R-z*z/90:Math.sqrt(Math.max(0,1-((z-3)/11)**2))*(R-.1);
async function start(el){
  const lw=el.querySelector('canvas'),D=JSON.parse(el.querySelector('script').textContent),n=D.length,W1=2*PI/n,r=new THREE.WebGLRenderer({canvas:lw,antialias:true,alpha:true,powerPreference:'high-performance'});
  r.setPixelRatio(Math.min(devicePixelRatio,KLEIN?1.6:2));r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFShadowMap;
  const lt=new THREE.TextureLoader(),gl=new GLTFLoader(),F='assets/figuren/',[G,boden,mama,thadeo,E]=await Promise.all([orte(F+'orte.bin'),lt.loadAsync(F+(KLEIN?'boden-mittel':'boden')+'.webp'),gl.loadAsync(F+'mama.glb'),gl.loadAsync(F+'thadeo.glb'),erde(r)]);
  E.malerei();if(!KLEIN)E.scharf();
  const szE=new THREE.Scene(),kE=new THREE.PerspectiveCamera(32,1,.05,200);szE.add(E.g);dunst(E.g);
  // ---------- Planet
  const sz=new THREE.Scene(),kam=new THREE.PerspectiveCamera(32,1,.1,260),welt=new THREE.Group(),zeit={value:0};welt.position.y=-R;sz.add(welt);sz.fog=new THREE.Fog('#d8effa',16,60);
  sz.add(new THREE.HemisphereLight('#ffffff','#d9e2c0',2));const so=new THREE.DirectionalLight('#fff0d2',2.1);so.position.set(-6,11,9);so.castShadow=true;so.shadow.mapSize.setScalar(KLEIN?1024:2048);Object.assign(so.shadow.camera,{left:-11,right:11,top:9,bottom:-7,near:1,far:34});so.shadow.bias=-.0006;so.shadow.normalBias=.03;so.shadow.radius=3;sz.add(so,so.target);
  boden.colorSpace=THREE.SRGBColorSpace;boden.wrapS=THREE.RepeatWrapping;boden.anisotropy=KLEIN?4:8;
  {const nu=KLEIN?220:330,zz=[];for(let i=0;i<=30;i++)zz.push(Z0-4+i*(15/30));for(let i=1;i<=16;i++)zz.push(3+11*Math.sin(i/16*PI/2));const p=[],u=[],I=[],nz=zz.length;
    for(let j=0;j<nz;j++)for(let i=0;i<=nu;i++){const a=i/nu*2*PI,h=hoch(zz[j]);p.push(Math.sin(a)*h,Math.cos(a)*h,zz[j]);u.push(i/nu,1-(Math.min(4.95,Math.max(-7.95,zz[j]))-Z0)/(Z1-Z0));if(j<nz-1&&i<nu){const k=j*(nu+1)+i,l=k+nu+1;I.push(k,l,k+1,k+1,l,l+1)}}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(I);g.computeVertexNormals();
    const m=new THREE.MeshLambertMaterial({map:boden});m.onBeforeCompile=s=>{s.uniforms.zeit=zeit;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 ort;varying vec2 vor;').replace('#include <begin_vertex>','#include <begin_vertex>\nvor=position.xy;ort=vec3(atan(position.x,position.y)*15.,length(position.xy),position.z);');
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
        varying vec3 ort;varying vec2 vor;uniform float zeit;float zf(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float ra(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(zf(i),zf(i+vec2(1,0)),f.x),mix(zf(i+vec2(0,1)),zf(i+1.),f.x),f.y);}`)
      .replace('#include <map_fragment>',`vec4 bo=texture2D(map,vMapUv);float wa=1.-bo.a;vec2 q=ort.z>3.05?vor*vec2(1.,1.4):vec2(ort.x,ort.z);bo.rgb*=.93+.14*ra(q*9.)*ra(q*2.3+4.);
        float t=zeit,w1=ra(q*vec2(1.1,2.6)+vec2(t*.35,t*.22)),w2=ra(q*vec2(1.7,3.9)-vec2(t*.28,-t*.3)+9.),we=w1*.6+w2*.4;
        vec3 me=mix(vec3(.018,.23,.46),vec3(.07,.46,.63),smoothstep(.25,.75,we));me=mix(me,vec3(.75,.93,.97),smoothstep(.05,.0,abs(w1-w2))*.2*ra(q*.7+t*.1));me+=vec3(1.)*smoothstep(.83,.93,we)*.4;
        float sa=smoothstep(.0,.5,wa)*smoothstep(1.,.62,wa);sa*=.65+.35*sin(t*1.4+ort.x*1.3+w1*5.);me=mix(me,vec3(.94,.99,1.),sa*.9);
        diffuseColor.rgb*=mix(bo.rgb,me,smoothstep(.2,.55,wa));`)};
    const b=new THREE.Mesh(g,m);b.receiveShadow=true;welt.add(b)}
  // Haeuser fest, Pflanzen im Wind
  const mt=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),mw=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),wind=s=>{s.uniforms.zeit=zeit;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 weh;uniform float zeit;').replace('#include <begin_vertex>','#include <begin_vertex>\nfloat bo_=.65+.35*sin(zeit*.5+position.x*.4);transformed.x+=weh.x*bo_*(sin(zeit*1.7+weh.y)+.35*sin(zeit*4.1+weh.y*2.+position.y*3.));transformed.z+=weh.x*.5*cos(zeit*1.3+weh.y);')};mw.onBeforeCompile=wind;
  const setz=(o,x,z,y=0)=>{const w=x/R,h=hoch(z)+y;o.position.set(Math.sin(w)*h,Math.cos(w)*h,z);o.rotation.set(0,0,-w);return o},V=new THREE.Vector3(),NM=new THREE.Matrix3();
  function pflanzen(L){let nv=0,ni=0;L.forEach(e=>{const g=G[e[0]];nv+=g.attributes.position.count;ni+=g.index.count});const p=new Float32Array(nv*3),no=new Float32Array(nv*3),c=new Float32Array(nv*3),w=new Float32Array(nv*2),I=new Uint32Array(ni),o=new THREE.Object3D(),lo=new THREE.Quaternion();let a=0,b=0;
    for(const[art,x,z,s,dr,ww]of L){const g=G[art],P=g.attributes.position,Q=g.attributes.normal,C=g.attributes.color,T=g.index;setz(o,x,z,-.03);o.quaternion.multiply(lo.setFromAxisAngle(V.set(0,1,0),dr));o.scale.setScalar(s);o.updateMatrix();NM.getNormalMatrix(o.matrix);for(let i=0;i<T.count;i++)I[b+i]=T.getX(i)+a;b+=T.count;
      for(let i=0;i<P.count;i++,a++){const h=P.getY(i);V.fromBufferAttribute(P,i).applyMatrix4(o.matrix).toArray(p,a*3);V.fromBufferAttribute(Q,i).applyMatrix3(NM).normalize().toArray(no,a*3);c[a*3]=C.getX(i);c[a*3+1]=C.getY(i);c[a*3+2]=C.getZ(i);w[a*2]=ww*h*h*s;w[a*2+1]=x*1.7+z*2.3}}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('normal',new THREE.BufferAttribute(no,3));g.setAttribute('color',new THREE.BufferAttribute(c,3));g.setAttribute('weh',new THREE.BufferAttribute(w,2));g.setIndex(new THREE.BufferAttribute(I,1));const m=new THREE.Mesh(g,mw);m.castShadow=true;m.receiveShadow=true;return m}
  const BAU={sylt:[1.25,-3.1],hamburg:[1.2,-5.1],danzig:[1.15,-4.5],krakau:[1.15,-3.4],salzburg:[1.2,-4.1],venedig:[1.2,-4.6],florenz:[1.1,-3.8],rom:[1.15,-4.6],pisa:[1.05,-2.9],genua:[1.15,-3.4],paris:[1,-4.2]},NATUR={sylt:['gras','gras','gras'],salzburg:['tanne','baum1','tanne'],florenz:['zypresse','baum2','zypresse'],rom:['zypresse','baum1','zypresse'],pisa:['baum2','zypresse','baum1'],genua:['baum2','busch','baum1']},SCHIFF=[];
  const sektor=D.map((d,i)=>{const s=new THREE.Group();s.rotation.z=-i*W1;welt.add(s);const add=(k,x,z,g=1,y=0,dr=0)=>{const m=new THREE.Mesh(G[k],mt);setz(m,x,z,y);m.rotateY(dr);m.scale.setScalar(g);m.castShadow=m.receiveShadow=true;s.add(m);return m},[g,z]=BAU[d.id];s.userData.bau=add(d.id,d.id==='pisa'?.15:0,z,g,-.05);s.userData.y0=s.userData.bau.scale.x;
    if(d.id==='venedig')SCHIFF.push([add('gondel',.2,-2.2,.95),.2,-2.2,1.7]);if(d.id==='hamburg')SCHIFF.push([add('barkasse',-.6,-2.4,1.15),-.6,-2.4,2.6]);if(d.id==='genua')SCHIFF.push([s.userData.bau,0,z,.25]);if(d.id==='danzig')SCHIFF.push([add('barkasse',2.4,-2.2,.8),2.4,-2.2,1.2]);if(d.id==='sylt'){add('strandkorb',-2.6,-1.75,.85,0,.35);add('strandkorb',2.7,-1.7,.85,0,-.3);add('strandkorb',.4,-4.6,.8,0,.1)}
    const q=zufall(77+i*131),L=[],NA=NATUR[d.id]||['baum1','baum2','busch'],rand=2*PI*R/n/2,nass=['hamburg','danzig','venedig','genua'].includes(d.id),platz=nass||d.id==='krakau';
    for(let k=0;k<(d.id==='sylt'?0:9);k++){const x=(k%2?1:-1)*(rand-.55+q()*.7)*(k<6?1:.94),z=-1.9-q()*4.6,a=NA[k%3];if(nass&&z>-3.5&&Math.abs(x)<4.1)continue;L.push([a,x,z,a==='busch'?1:.95+q()*.5,q()*6,a==='zypresse'?.012:a==='busch'?.05:.022])}
    for(let k=0;k<(d.id==='sylt'?34:15);k++){const v=q()<.5,x=(q()*2-1)*rand,z=v?1.75+q()*.95:-1.3-q()*(platz?.1:1.4);if(platz&&!v&&Math.abs(x)<3.3)continue;L.push(['gras',x,z,.8+q()*.8,q()*6,.32])}
    if(d.id!=='sylt')for(let k=0;k<17;k++){const v=q()<.62,x=(q()*2-1)*rand,z=v?1.65+q()*1:-1.35-q()*1.2;if(platz&&!v&&Math.abs(x)<3.4)continue;L.push(['blume'+(1+Math.floor(q()*4)),x,z,.75+q()*.5,q()*6,.3])}
    s.add(pflanzen(L));return s});
  // Berge am Horizont, bei Salzburg hoch und verschneit
  {const nu=396,ny=12,p=[],c=[],I=[],q=zufall(9),A=[...Array(9)].map(()=>[Math.floor(3+q()*38),q()*6.3,.25+q()*.5]),f=new THREE.Color(),f2=new THREE.Color();for(let i=0;i<=nu;i++){const a=i/nu*2*PI,al=Math.exp(-((((a-D.findIndex(d=>d.id==='salzburg')*W1+PI*3)%(2*PI)-PI)/.42)**2));let h=1.5;A.forEach(([k,ph,s])=>h+=Math.sin(a*k+ph)*s*.5);h=Math.max(.5,h)*(1+al*.5)+al*(2.1+1.15*Math.sin(a*17+1)+.62*Math.sin(a*31)+.3*Math.sin(a*67)+.16*Math.sin(a*113));for(let j=0;j<=ny;j++){const y=j/ny*h,rr=R-1.9+y;p.push(Math.sin(a)*rr,Math.cos(a)*rr,-11+j*.12-al*2);f.set('#a9cf9a').lerp(f2.set('#8fb3c4'),al*Math.min(1,y/1.6));if(al>.2)f.lerp(f2.set('#ffffff'),glatt(3.1+Math.sin(a*83)*.35,3.7+Math.sin(a*83)*.35,y));c.push(f.r,f.g,f.b);if(i<nu&&j<ny){const k=i*(ny+1)+j,l=k+ny+1;I.push(k,l,k+1,k+1,l,l+1)}}}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setIndex(I);g.computeVertexNormals();welt.add(new THREE.Mesh(g,mt))}
  const himmel=[],qh=zufall(5),wm=new THREE.MeshLambertMaterial({vertexColors:true,transparent:true,opacity:.95,emissive:'#dfeffa',emissiveIntensity:.35});for(let i=0;i<16;i++){const m=new THREE.Mesh(G.wolke,wm);m.scale.setScalar(.7+qh()*.9);m.userData={a:i/16*2*PI+qh()*.3,h:R+5.6+qh()*3.2,z:-9+qh()*3.5,v:.006+qh()*.008};welt.add(m);himmel.push(m)}
  // Flugzeug und Moewen
  const flug=new THREE.Group();flug.add(new THREE.Mesh(G.flugzeug,mt),new THREE.Mesh(G.fluegel,mt));flug.scale.setScalar(.62);sz.add(flug);
  const vogel=[0,1,2].map(i=>{const g=new THREE.Group();g.add(new THREE.Mesh(G.moewe,mt));g.userData=['moewe-l','moewe-r'].map(k=>{const m=new THREE.Mesh(G[k],mt);g.add(m);return m});g.scale.setScalar(.85);sz.add(g);return g});
  const camper=new THREE.Group();camper.add(new THREE.Mesh(G.camper,mt));const rad=[[-.72,.5],[.72,.5],[-.72,-.5],[.72,-.5]].map(([x,z])=>{const m=new THREE.Mesh(G.rad,mt);m.position.set(x,.27,z);camper.add(m);return m});camper.traverse(o=>o.castShadow=true);camper.scale.setScalar(0);camper.position.set(0,0,.3);sz.add(camper);
  // ---------- Figuren
  const FI=[[thadeo,'Thadeo',-.62,.5,1.15],[mama,'Mama',.62,.1,1.26]].map(([g,name,x,z,tempo])=>{const o=new THREE.Group();o.add(g.scene);o.position.set(x,0,z);sz.add(o);const f={o,name,x,tempo,m:new THREE.AnimationMixer(g.scene),a:{},rede:0,dreh:0,ziel:0,h:name==='Mama'?1.7:1.22};
    g.scene.traverse(q=>{q.frustumCulled=false;if(!q.isMesh)return;const alt=q.material;if(alt.name==='Mund'){f.mund=alt.map.clone();f.mund.needsUpdate=true;q.material=new THREE.MeshLambertMaterial({map:f.mund,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2})}else{q.material=new THREE.MeshLambertMaterial({map:alt.map});q.material.map.anisotropy=4;q.castShadow=true}});
    g.animations.forEach(c=>f.a[c.name]=f.m.clipAction(c));f.spiel=(k,einmal)=>{if(f.jetzt===k&&!einmal)return;const n=f.a[k],v=f.a[f.jetzt];n.reset();n.setLoop(einmal?THREE.LoopRepeat:THREE.LoopRepeat,einmal||Infinity);n.clampWhenFinished=true;n.play();if(v&&v!==n)n.crossFadeFrom(v,.28,false);f.jetzt=k};f.m.addEventListener('finished',()=>f.spiel(f.rede>0?'Erzaehlen':'Stehen'));f.spiel('Stehen');f.m.update(name==='Mama'?1.3:0);return f}),[TH,MA]=FI;
  // ---------- Sprechblase und Leiste
  const bl=el.querySelector('.kw-blase'),wer=bl.querySelector('small'),txt=bl.querySelector('p'),link=bl.querySelector('a'),wei=bl.querySelector('button.weiter'),chips=[...el.querySelectorAll('[data-ort]')];let i0=0,phi=0,von=0,nach=0,lauf=null,sprecher=null,kette=[],ruhe=0,p=0,T=0,seit=0;
  function sag(f,t,mehr){sprecher=f;FI.forEach(q=>q.rede=0);f.rede=Math.max(2.2,t.length*.062);f.spiel('Erzaehlen');wer.textContent=f.name;txt.textContent=t;link.hidden=!mehr;if(mehr){link.href=mehr[0];link.textContent=mehr[1]}wei.hidden=!kette.length;bl.hidden=false;bl.classList.remove('auf');void bl.offsetWidth;bl.classList.add('auf');ruhe=0;(f===TH?MA:TH).ziel=(f===TH?-1:1)*.35;f.ziel=0}
  function still(){sprecher=null;kette=[];bl.hidden=true;FI.forEach(f=>{f.rede=0;if(f.jetzt==='Erzaehlen')f.spiel('Stehen');f.ziel=0})}
  function weiter(){const k=kette.shift();k?k():still()}
  const jetzt=()=>D[i0],antwort=()=>{sag(MA,jetzt().antwort,[jetzt().link,jetzt().id==='sylt'?'Mehr von Sylt':'Mehr aus '+jetzt().name])};
  function tippe(f){if(lauf||p<.97)return;const d=jetzt();if(f===TH){if(sprecher===TH&&kette.length)return weiter();kette=[antwort];sag(TH,d.frage)}else{kette=[()=>{kette=[antwort];sag(TH,d.frage)}];sag(MA,d.satz)}}
  wei.addEventListener('click',weiter);bl.querySelector('.zu').addEventListener('click',still);
  function geh(k,sanft){k=(k%n+n)%n;if(lauf||k===i0&&!sanft)return;still();let d=((k-i0)%n+n)%n;if(d>n/2)d-=n;i0=k;chips.forEach((c,j)=>c.setAttribute('aria-current',j===k));const c=chips[k],lei=c.parentNode;lei.scrollTo({left:c.offsetLeft-lei.clientWidth/2+c.offsetWidth/2,behavior:'smooth'});von=phi;nach=phi+d*W1;const auto=Math.abs(d)>2,weg=Math.abs(d)*W1*R;lauf={t:0,auto,ri:Math.sign(d),dauer:ruhig?.01:auto?Math.min(5.5,1.6+weg/9):weg/2.15+.5};if(!auto)FI.forEach(f=>{f.ziel=lauf.ri*PI/2;f.spiel('Gehen')});ruhe=0}
  chips.forEach((c,j)=>c.addEventListener('click',()=>{if(j===i0&&!lauf){tippe(MA)}else geh(j)}));el.querySelectorAll('[data-weg]').forEach(b=>b.addEventListener('click',()=>geh(i0+ +b.dataset.weg)));
  let x0=null,y0=0;lw.addEventListener('pointerdown',e=>{x0=e.clientX;y0=e.clientY});lw.addEventListener('pointerup',e=>{if(x0===null)return;const dx=e.clientX-x0,dy=e.clientY-y0;x0=null;if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.4)return geh(i0+(dx<0?1:-1));if(Math.hypot(dx,dy)>12)return;
    const b=lw.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let best=null,bd=1;FI.forEach(f=>{const u=schirm(f.o.position.x,-.1,f.o.position.z),o=schirm(f.o.position.x,f.h+.1,f.o.position.z),h=u[1]-o[1],k=Math.max(Math.abs(x-u[0])/Math.max(26,h*.3),Math.abs(y-(u[1]+o[1])/2)/(h*.55));if(k<bd){bd=k;best=f}});if(best)tippe(best);else if(p>.97&&!lauf){const o=schirm(0,5.5,-3.5),u=schirm(0,.3,-3.5);if(y>o[1]&&y<u[1]&&Math.abs(x-u[0])<W*.4){huepf=1;tippe(MA)}}});
  let huepf=0,W=0,H=0,quer=true;const v3=new THREE.Vector3(),schirm=(x,y,z)=>{v3.set(x,y,z).project(kam);return[(v3.x+1)/2*W,(1-v3.y)/2*H]};
  const mass=()=>{W=lw.clientWidth;H=lw.clientHeight;r.setSize(W,H,false);quer=W/H>.95;kam.aspect=kE.aspect=W/H;kam.fov=quer?32:38;kE.fov=32;kam.updateProjectionMatrix();kE.updateProjectionMatrix();rollen()};
  const rollen=()=>{const b=el.getBoundingClientRect(),q=(el.offsetHeight-innerHeight)*.86;p=Math.min(1,Math.max(0,-b.top/q));el.classList.toggle('da',p>.95);el.style.setProperty('--nebel',Math.max(0,1-Math.abs(p-.56)/.1));el.style.setProperty('--titel1',glatt(.0,.03,p)*(1-glatt(.4,.48,p)));if(p<.9&&sprecher)still()};
  addEventListener('scroll',rollen,{passive:true});addEventListener('resize',mass);mass();
  let sicht=false,l0=0;new IntersectionObserver(e=>{const s=e[0].isIntersecting;if(s&&!sicht){sicht=true;l0=performance.now();requestAnimationFrame(bild)}sicht=s}).observe(el);
  const REDE=[1,3,4,0,1,5,2,4,1,0,3,1];
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=Math.min(.05,Math.max(0,(t-l0)/1000));l0=t;T+=dt;zeit.value=ruhig?0:T;
    if(p<.56){const a=glatt(0,.3,p),z=glatt(.3,.56,p),lon=-24+a*36+(ruhig?0:Math.sin(T*.12)*2*(1-z)),lat=26+z*20,d0=quer?25:Math.max(27,21/(W/H)),d=d0-z*(d0-5.9);E.comic.value=glatt(.08,.36,p);kE.position.copy(pos(lon,lat,d));kE.lookAt(0,0,0);kE.setViewOffset(W,H,0,-H*(quer?.13:.06)*(1-z),W,H);E.sonne.copy(pos(lon-40,34,1)).normalize();r.render(szE,kE);return}
    seit+=dt;
    if(lauf){lauf.t+=dt/lauf.dauer;const u=Math.min(1,lauf.t),k=lauf.auto?u*u*(3-2*u):u<.12?u*u/.24/.88:u>.88?1-(1-u)**2/.24/.88:(u-.06)/.88,alt=phi;phi=von+(nach-von)*k;const v=Math.abs(phi-alt)*R/Math.max(dt,.001);
      if(lauf.auto){const s=glatt(0,.12,u)*(1-glatt(.9,1,u));camper.scale.setScalar(s*1.15);camper.rotation.y=lauf.ri>0?0:PI;camper.position.y=Math.abs(Math.sin(T*13))*.025;rad.forEach(q=>q.rotation.z-=v*dt/.27);FI.forEach(f=>f.o.scale.setScalar(Math.max(.001,1-s)))}else FI.forEach(f=>f.a.Gehen.timeScale=Math.max(.35,v/f.tempo));
      if(u>=1){lauf=null;camper.scale.setScalar(0);FI.forEach((f,j)=>{f.o.scale.setScalar(1);f.ziel=0;f.spiel(j?'Winken':'Huepfen',j?1:2)})}}
    welt.rotation.z=phi;sektor.forEach((s,i)=>{let d=((i*W1-phi)%(2*PI)+3*PI)%(2*PI)-PI;s.visible=p<.9||Math.abs(d)<1.15});
    FI.forEach((f,j)=>{f.dreh+=(f.ziel-f.dreh)*(1-Math.exp(-dt*7));f.o.rotation.y=f.dreh+(f.ziel?0:-f.x*.22);if(f.rede>0){f.rede-=dt;f.mund.offset.x=REDE[Math.floor(T*8.5)%REDE.length]/8;if(f.rede<=0)f.spiel('Stehen')}else f.mund.offset.x=(f.jetzt==='Huepfen'||f.jetzt==='Winken'?(j?2:3):0)/8;f.m.update(ruhig?0:dt)});
    if(huepf>0){huepf-=dt*1.6;const b=sektor[i0].userData,k=1+Math.sin(Math.max(0,huepf)*PI*3)*.06*Math.max(0,huepf);b.bau.scale.set(b.y0/Math.sqrt(k),b.y0*k,b.y0/Math.sqrt(k))}
    // Ohne Zutun spazieren die beiden von allein weiter
    if(p>.97&&!lauf&&!sprecher&&!ruhig){ruhe+=dt;if(ruhe>11)geh(i0+1)}
    SCHIFF.forEach(([m,x,z,w],i)=>{const u=Math.sin(T*.16+i*2)*w;setz(m,x+u,z,.03+Math.sin(T*1.3+i)*.035-(w<1?.12:0));m.rotation.x=Math.sin(T*.9+i)*.02;if(w>1)m.scale.x=Math.abs(m.scale.y)*(Math.cos(T*.16+i*2)>=0?1:-1)});
    himmel.forEach(m=>{const d=m.userData,a=d.a+T*d.v;m.position.set(Math.sin(a)*d.h,Math.cos(a)*d.h,d.z);m.rotation.z=-a});
    {const u=(T*.055)%1,x=-19+38*u;flug.visible=u<.98;flug.position.set(x,5.9+Math.sin(u*PI)*1.1-x*x*.004,-7.5);flug.rotation.set(Math.sin(T*.8)*.08,0,-x*.02+.03)}
    vogel.forEach((g,i)=>{const w=T*.32+i*.75,f=Math.sin(T*7+i*2)*.5;g.position.set(Math.cos(w)*5.2,4.3+Math.sin(T*.6+i)*.5+i*.3,-3+Math.sin(w)*2.4);g.rotation.y=-w-PI/2;g.userData[0].rotation.x=-f;g.userData[1].rotation.x=f});
    const an=glatt(.56,.95,p),q=1-(1-an)**2,sch=quer?0:1,y1=quer?2.05:2.2,d1=quer?9.9:10.4,d0=quer?66:96;kam.position.set(Math.sin((1-q)*.7)*18,y1+(1-q)*13,d1+(d0-d1)*(1-q)**1.6);v3.set(0,(quer?1.72:1.95)-(1-q)*(R*.82),0);kam.lookAt(v3);kam.rotation.z+=(1-q)*.12;sz.fog.near=16+(1-q)*200;sz.fog.far=60+(1-q)*400;r.render(sz,kam);
    if(sprecher){const[x,y]=schirm(sprecher.o.position.x,sprecher.h+.12,sprecher.o.position.z),b=bl.offsetWidth,l=Math.min(W-b-12,Math.max(12,x-b/2)),o=Math.max(74,y-bl.offsetHeight-16);bl.style.transform=`translate(${l}px,${o}px)`;bl.style.setProperty('--zeiger',Math.min(b-34,Math.max(18,x-l-10))+'px')}
  }
  el.classList.add('bereit');chips[0].setAttribute('aria-current',true);el.welt={geh,tippe,TH,MA,r,spring:k=>{i0=k;phi=k*W1;ruhe=0}};
}
const el=document.querySelector('.kinderwelt');
if(el){const los=()=>start(el).catch(f=>{console.warn('Kinderwelt nicht verfuegbar',f);el.classList.add('ohne3d')});new IntersectionObserver((e,o)=>{if(e[0].isIntersecting){o.disconnect();los()}},{rootMargin:'90% 0px'}).observe(el)}
