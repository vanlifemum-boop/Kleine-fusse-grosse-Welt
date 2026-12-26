// Thadeos Welt: Die echte Erde wird beim Scrollen zur gemalten Erde. Dann landet man auf einem kleinen Planeten,
// auf dem die Familie (in Blender gebaut, werkzeug/blender) von Stadt zu Stadt laeuft und erzaehlt.
// Jede Stadt hat eigene Figuren: Alter und Kleidung wie auf dieser Reise (D[k].figuren, siehe werkzeug/bauen.py).
import {kopf} from './kopf.js';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import {erde,dunst,pos,R as RE,KLEIN} from './erde.js';
import {orte} from './orte.js';
import {WELT,patch,boden_art} from './rund.js';
const ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches,PI=Math.PI,SEK=11.5,R=11*SEK/2/PI,FLACH=52,Z0=-8,Z1=5,glatt=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},zufall=s=>()=>{s=(s*16807)%2147483647;return s/2147483647};
// Hoehe des Bodens: rund um die Achse eine Kugel, nach hinten fast flach, nach vorn schliesst sie sich
const hoch=z=>z<3?R-z*z/90:Math.sqrt(Math.max(0,1-((z-3)/14)**2))*(R-.1);
async function start(el){
  const lw=el.querySelector('canvas'),D=JSON.parse(el.querySelector('script').textContent),n=D.length,W1=2*PI/n,r=new THREE.WebGLRenderer({canvas:lw,antialias:true,alpha:true,powerPreference:'high-performance'});
  r.setPixelRatio(Math.min(devicePixelRatio,KLEIN?1.85:2));r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFShadowMap;
  const lt=new THREE.TextureLoader(),gl=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),F='assets/figuren/',[G,boden,E]=await Promise.all([orte(F+'orte.bin'),lt.loadAsync(F+(KLEIN?'boden-mittel':'boden')+'.webp'),erde(r)]);
  E.malerei();if(!KLEIN)E.scharf();
  const szE=new THREE.Scene(),kE=new THREE.PerspectiveCamera(32,1,.05,200);szE.add(E.g);dunst(E.g);
  // ---------- Planet
  const sz=new THREE.Scene(),kam=new THREE.PerspectiveCamera(32,1,.1,260),welt=new THREE.Group(),zeit={value:0};sz.add(welt);sz.fog=new THREE.Fog('#d4ecf8',13,46);
  sz.add(new THREE.HemisphereLight('#ffffff','#d9e2c0',2));const so=new THREE.DirectionalLight('#fff0d2',2.1);so.position.set(-6,11,9);so.castShadow=true;so.shadow.mapSize.setScalar(KLEIN?1024:2048);Object.assign(so.shadow.camera,{left:-11,right:11,top:9,bottom:-7,near:1,far:34});so.shadow.bias=-.0006;so.shadow.normalBias=.03;so.shadow.radius=3;sz.add(so,so.target);
  boden.colorSpace=THREE.SRGBColorSpace;boden.wrapS=THREE.RepeatWrapping;boden.anisotropy=KLEIN?4:8;
  {const nu=KLEIN?240:340,zz=[];for(let i=0;i<=30;i++)zz.push(Z0-4+i*(15/30));for(let i=1;i<=16;i++)zz.push(3+14*Math.sin(i/16*PI/2));const p=[],u=[],I=[],an=[],nz=zz.length,L=2*PI*R;
    for(let j=0;j<nz;j++)for(let i=0;i<=nu;i++){const q=i/nu*2-1,x=L/2*(.35*q+.65*q*q*q);p.push(x,hoch(zz[j])-R,zz[j]);an.push(x,1,2);u.push(x/L,1-(Math.min(4.95,Math.max(-7.95,zz[j]))-Z0)/(Z1-Z0));if(j<nz-1&&i<nu){const k=j*(nu+1)+i,l=k+nu+1;I.push(k,l,k+1,k+1,l,l+1)}}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setAttribute('anker',new THREE.Float32BufferAttribute(an,3));g.setIndex(I);g.computeVertexNormals();
    const m=new THREE.MeshLambertMaterial({map:boden});m.onBeforeCompile=s=>{boden_art(s,zeit)};
    const b=new THREE.Mesh(g,m);b.receiveShadow=true;b.frustumCulled=false;welt.add(b)}
  // Haeuser fest, Pflanzen im Wind
  const mt=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),mw=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),mtief=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});mw.onBeforeCompile=s=>patch(s,zeit,true);mtief.onBeforeCompile=s=>patch(s,zeit,false);
  // Einzelne bewegte Dinge (Boote, Wolken) auf dieselbe Rundung setzen wie die Haeuser
  const setz=(o,x,z,y=0)=>{const a=x/WELT.rho.value,w=a*WELT.kipp.value,h=hoch(z)-R+y,q=WELT.rho.value;o.position.set(Math.sin(a)*q+Math.sin(w)*h,Math.cos(a)*q-q+Math.cos(w)*h,z);o.rotation.z=-w;return o},V=new THREE.Vector3(),NM=new THREE.Matrix3(),LW=2*PI*R,nahe=x=>((x-WELT.weg.value)%LW+1.5*LW)%LW-LW/2;
  // Alles, was auf dem Boden steht, je Stadt zu einem Netz verschmolzen: [Modell, x, z, Groesse, Drehung, Wind, Mitte der Stadt]. Jedes Haus behaelt seine eigene Mitte
  function stell(L){let nv=0,ni=0;L.forEach(e=>{const g=G[e[0]];nv+=g.attributes.position.count;ni+=g.index.count});const p=new Float32Array(nv*3),no=new Float32Array(nv*3),c=new Float32Array(nv*3),w=new Float32Array(nv*2),an=new Float32Array(nv*3),I=new Uint32Array(ni),o=new THREE.Object3D();let a=0,b=0;
    for(const[art,x,z,s,dr,ww,bau]of L){const g=G[art],P=g.attributes.position,Q=g.attributes.normal,C=g.attributes.color,T=g.index;o.rotation.set(0,dr,0);o.scale.setScalar(s);o.position.set(x,0,z);o.updateMatrix();NM.getNormalMatrix(o.matrix);for(let i=0;i<T.count;i++)I[b+i]=T.getX(i)+a;b+=T.count;const y0=hoch(z)-R-.03;
      for(let i=0;i<P.count;i++,a++){const h=P.getY(i);V.fromBufferAttribute(P,i).applyMatrix4(o.matrix);p[a*3]=V.x;p[a*3+1]=V.y+(bau?hoch(Math.min(3,V.z))-R:y0);p[a*3+2]=V.z;V.fromBufferAttribute(Q,i).applyMatrix3(NM).normalize().toArray(no,a*3);c[a*3]=C.getX(i);c[a*3+1]=C.getY(i);c[a*3+2]=C.getZ(i);w[a*2]=ww*h*h*s;w[a*2+1]=x*1.7+z*2.3;an[a*3]=x+g.mitte[i]/1000*s;an[a*3+1]=0;an[a*3+2]=g.art[i]+(bau?10:0)}}
    const g=new THREE.BufferGeometry();[['position',p,3],['normal',no,3],['color',c,3],['weh',w,2],['anker',an,3]].forEach(([k,d,n])=>g.setAttribute(k,new THREE.BufferAttribute(d,n)));g.setIndex(new THREE.BufferAttribute(I,1));const m=new THREE.Mesh(g,mw);m.customDepthMaterial=mtief;m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;return m}
  const BAU={sylt:[1.2,-3.1],hamburg:[1.12,-5.1],danzig:[1.05,-4.5],krakau:[1,-3.8],salzburg:[1.1,-4.1],venedig:[1.08,-4.6],florenz:[1.05,-3.9],rom:[1.08,-4.6],pisa:[.94,-3.6],genua:[1.1,-3.4],paris:[.86,-4.2]},NATUR={sylt:['busch','busch','busch'],salzburg:['tanne','baum1','tanne'],florenz:['zypresse','baum2','zypresse'],rom:['pinie','zypresse','pinie'],pisa:['pinie','zypresse','baum1'],genua:['pinie','busch','pinie'],venedig:['busch','baum2','busch']},SCHIFF=[];
  const sektor=D.map((d,i)=>{const s=new THREE.Group(),M=i*SEK;s.userData.m=M;welt.add(s);const add=(k,x,z,g=1)=>{const m=new THREE.Mesh(G[k],mt);m.scale.setScalar(g);m.castShadow=m.receiveShadow=true;s.add(m);return m},[g,z]=BAU[d.id],B=[],x0=d.id==='pisa'?.15:0;
    if(d.id==='genua'){B.push(['genua-stadt',M,-7.6,1,0,0,1]);SCHIFF.push([add('genua',0,z,g),M,z,.25])}else B.push([d.id,M+x0,z,g,0,0,1]);
    if(d.id==='venedig')SCHIFF.push([add('gondel',0,0,.95),M+.2,-2.2,1.7]);if(d.id==='hamburg')SCHIFF.push([add('barkasse',0,0,1.15),M-.6,-2.4,2.6]);if(d.id==='danzig')SCHIFF.push([add('barkasse',0,0,.8),M+2.4,-2.2,1.2]);
    if(d.id==='sylt')B.push(['strandkorb',M-2.7,-1.75,.85,.35,0],['strandkorb',M+2.8,-1.7,.85,-.3,0],['strandkorb',M+.3,-4.4,.8,.1,0],['strandkorb',M-4.3,-2.1,.8,.2,0],['duene',M-3.6,-4.6,1.1,.3,0],['duene',M+3.6,-5.2,1.3,-.2,0],['duene',M+.4,-6.4,1.2,0,0],['kliff',M-5.2,-8.6,1.5,.12,0]);
    const q=zufall(77+i*131),L=[],NA=NATUR[d.id]||['baum1','baum2','busch'],rand=SEK/2,nass=['hamburg','danzig','venedig','genua'].includes(d.id),platz=nass||d.id==='krakau';
    for(let k=0;k<(d.id==='sylt'?0:6);k++){const x=(k%2?1:-1)*(rand-.5+q()*.75),z=-1.7-q()*1.6-(k>3?3.5:0),a=NA[k%3];L.push([a,M+x,z,(a==='busch'?1:.78+q()*.3)*(z<-4?1.1:1),q()*6,a==='zypresse'?.012:a==='busch'?.05:.018])}
    // Ferne Baumreihe hinter den Haeusern
    if(d.id!=='sylt'&&d.id!=='genua')for(let k=0;k<9;k++)L.push([NA[k%3],M-rand+(k+q()*.8)*SEK/9,-8.6-q()*2,.95+q()*.5,q()*6,.012]);
    if(platz)[-3.3,3.3].forEach(x=>L.push(['busch',M+x,-1.25,.55,q()*6,.04]));
    for(let k=0;k<(d.id==='sylt'?60:24);k++){const v=q()<.5,x=(q()*2-1)*rand,z=v?1.75+q()*.95:-1.3-q()*(platz?.1:1.4);if(platz&&!v&&Math.abs(x)<4.4)continue;L.push(['gras',M+x,z,.8+q()*.8,q()*6,.32])}
    if(d.id==='sylt')for(let k=0;k<44;k++){const e=[[-3.6,-4.6,1.1],[3.6,-5.2,1.3],[.4,-6.4,1.2]][k%3];L.push(['gras',M+e[0]+(q()-.5)*3.6,e[1]+.4+q()*.7,1+q()*.8,q()*6,.3])}
    if(d.id!=='sylt')for(let k=0;k<24;k++){const v=q()<.66,x=(q()*2-1)*rand,z=v?1.65+q()*1:-1.35-q()*1.2;if(platz&&!v&&Math.abs(x)<4.4)continue;L.push(['blume'+(1+Math.floor(q()*4)),M+x,z,.55+q()*.4,q()*6,.3])}
    s.add(stell([...B,...L]));return s});
  // Berge am Horizont, bei Salzburg hoch und verschneit
  {const nu=396,ny=12,p=[],c=[],I=[],q=zufall(9),A=[...Array(9)].map(()=>[Math.floor(3+q()*38),q()*6.3,.25+q()*.5]),f=new THREE.Color(),f2=new THREE.Color();for(let i=0;i<=nu;i++){const a=i/nu*2*PI,al=Math.exp(-((((a-D.findIndex(d=>d.id==='salzburg')*W1+PI*3)%(2*PI)-PI)/.42)**2));let h=1.5;A.forEach(([k,ph,s])=>h+=Math.sin(a*k+ph)*s*.5);h=Math.max(.5,h)*(1+al*.5)+al*(2.1+1.15*Math.sin(a*17+1)+.62*Math.sin(a*31)+.3*Math.sin(a*67)+.16*Math.sin(a*113));for(let j=0;j<=ny;j++){const y=j/ny*h,rr=R-2.2+y;p.push(a*R,rr-R,-12.5+j*.12-al*2);f.set('#a9cf9a').lerp(f2.set('#8fb3c4'),al*Math.min(1,y/1.6));if(al>.2)f.lerp(f2.set('#ffffff'),glatt(3.1+Math.sin(a*83)*.35,3.7+Math.sin(a*83)*.35,y));c.push(f.r,f.g,f.b);if(i<nu&&j<ny){const k=i*(ny+1)+j,l=k+ny+1;I.push(k,l,k+1,k+1,l,l+1)}}}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setIndex(I);g.computeVertexNormals();const h=g.toNonIndexed(),hp=h.attributes.position,an=new Float32Array(hp.count*3);for(let i=0;i<hp.count;i++){an[i*3]=hp.getX(i-i%3);an[i*3+1]=1;an[i*3+2]=9}h.setAttribute('anker',new THREE.BufferAttribute(an,3));h.setAttribute('weh',new THREE.BufferAttribute(new Float32Array(hp.count*2),2));const m=new THREE.Mesh(h,mw);m.frustumCulled=false;welt.add(m)}
  const himmel=[],qh=zufall(5),wm=new THREE.MeshLambertMaterial({vertexColors:true,transparent:true,opacity:.95,emissive:'#dfeffa',emissiveIntensity:.35});for(let i=0;i<16;i++){const m=new THREE.Mesh(G.wolke,wm);m.scale.setScalar(.7+qh()*.9);m.userData={a:i/16*2*PI+qh()*.3,h:R+5.6+qh()*3.2,z:-9+qh()*3.5,v:.006+qh()*.008};welt.add(m);himmel.push(m)}
  // Flugzeug und Moewen
  const flug=new THREE.Group();flug.add(new THREE.Mesh(G.flugzeug,mt),new THREE.Mesh(G.fluegel,mt));flug.scale.setScalar(.62);sz.add(flug);
  const vogel=[0,1,2].map(i=>{const g=new THREE.Group();g.add(new THREE.Mesh(G.moewe,mt));g.userData=['moewe-l','moewe-r'].map(k=>{const m=new THREE.Mesh(G[k],mt);g.add(m);return m});g.scale.setScalar(.85);sz.add(g);return g});
  const camper=new THREE.Group();camper.add(new THREE.Mesh(G.camper,mt));const rad=[[-.72,.5],[.72,.5],[-.72,-.5],[.72,-.5]].map(([x,z])=>{const m=new THREE.Mesh(G.rad,mt);m.position.set(x,.27,z);camper.add(m);return m});camper.traverse(o=>o.castShadow=true);camper.scale.setScalar(0);camper.position.set(0,0,.3);sz.add(camper);
  // ---------- Figuren, je Stadt ein eigener Satz
  const WER={thadeo:['Thadeo',-.62,.5,1.15],mama:['Mama',.62,.1,1.26],bobo:['Bobo',.5,.75,.62]},satz=new Map(),AUS={name:'Mama antwortet',o:{position:new THREE.Vector3(.95,0,.1)},h:1.35,spiel(){}},AUS2={...AUS,name:'Thadeo fragt'};
  function figur(g,datei,zahl){const allein=zahl<2,wer=datei.split('-').pop(),[name,x,z,tempo]=wer==='bobo'&&zahl>2?['Bobo',.04,.95,.62]:WER[wer],o=new THREE.Group(),gr=allein?1.9:1,hoehe=new THREE.Box3().setFromObject(g.scene).max.y*gr;g.scene.scale.multiplyScalar(gr);o.add(g.scene);o.position.set(allein?0:x,0,allein?.4:z);o.visible=false;sz.add(o);const f={o,name,x:o.position.x,tempo:tempo*gr,m:new THREE.AnimationMixer(g.scene),a:{},rede:0,dreh:0,ziel:0,da:0,h:hoehe,gast:wer==='bobo'};
    const koepfe=[];g.scene.traverse(q=>{q.frustumCulled=false;if(!q.isMesh)return;const alt=q.material;if(alt.name==='Kopf'){koepfe.push(q);q.castShadow=true}else if(alt.name==='Mund'){f.mund=alt.map.clone();f.mund.needsUpdate=true;q.material=new THREE.MeshLambertMaterial({map:f.mund,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2})}else{q.material=new THREE.MeshLambertMaterial({map:alt.map});q.material.map.anisotropy=4;q.castShadow=true}});
    f.k=koepfe.map(q=>kopf(q,g.scene))[0];
    g.animations.forEach(c=>f.a[c.name]=f.m.clipAction(c));f.spiel=(k,einmal)=>{if(f.jetzt===k&&!einmal)return;const n=f.a[k],v=f.a[f.jetzt];n.reset();n.setLoop(THREE.LoopRepeat,einmal||Infinity);n.clampWhenFinished=true;n.play();if(v&&v!==n)n.crossFadeFrom(v,.28,false);f.jetzt=k};f.m.addEventListener('finished',()=>f.spiel(f.rede>0?'Erzaehlen':'Stehen'));f.spiel('Stehen');f.m.update(name==='Mama'?1.3:0);return f}
  const schl=k=>D[(k%n+n)%n].figuren.join('+');
  function lade(k){const s=schl(k);if(!satz.has(s)){const e={s,FI:null};e.w=Promise.all(D[(k%n+n)%n].figuren.map((d,_,L)=>gl.loadAsync(F+d+'.glb').then(g=>figur(g,d,L.length)))).then(L=>e.FI=L).catch(()=>satz.delete(s));satz.set(s,e)}return satz.get(s)}
  // Speicher sparen: Figuren weit entfernter Staedte wieder freigeben
  function raeum(){const nah=new Set([-2,-1,0,1,2].map(d=>schl(i0+d)));for(const[s,e]of satz)if(!nah.has(s)&&e.FI&&e.FI!==FI&&!alt.some(f=>e.FI.includes(f))){e.FI.forEach(f=>{sz.remove(f.o);f.m.stopAllAction();f.o.traverse(q=>{if(q.isMesh){q.geometry.dispose();q.material.map?.dispose();q.material.dispose();q.skeleton?.dispose()}})});satz.delete(s)}}
  let i0=0,FI=[],TH=null,MA=null,BO=null,alt=[];await lade(0).w;
  // Glitzer beim Verwandeln
  const NG=46,gp=new Float32Array(NG*3),gv=[...Array(NG)].map(()=>new THREE.Vector3()),gg=new THREE.BufferGeometry();gg.setAttribute('position',new THREE.BufferAttribute(gp,3));const gt=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d');x.translate(32,32);x.fillStyle='#fff';x.beginPath();for(let i=0;i<8;i++){const a=i*PI/4,q=i%2?7:30;x.lineTo(Math.cos(a)*q,Math.sin(a)*q)}x.fill();return new THREE.CanvasTexture(c)})(),gm=new THREE.PointsMaterial({map:gt,size:.3,transparent:true,opacity:0,depthWrite:false,color:'#ffd34d'}),glitzer=new THREE.Points(gg,gm);glitzer.frustumCulled=false;glitzer.visible=false;sz.add(glitzer);let gz=0;
  function funkeln(){if(ruhig)return;for(let i=0;i<NG;i++){const a=Math.random()*2*PI,q=.25+Math.random()*.7;gp[i*3]=(i%2?.6:-.6)+Math.cos(a)*q*.4;gp[i*3+1]=.2+Math.random()*1.5;gp[i*3+2]=.75+Math.sin(a)*q*.3;gv[i].set(Math.cos(a)*q*1.3,.5+Math.random()*1.1,Math.sin(a)*q*.5)}gz=1;glitzer.visible=true}
  // Figuren der Stadt k einwechseln. Die neuen uebernehmen Blickrichtung und Bewegung der alten
  function tausche(k,leise){const e=lade(k);if(!e.FI||e.FI===FI)return;const v=FI;alt=alt.filter(f=>!e.FI.includes(f)).concat(v);FI=e.FI;TH=FI.find(f=>f.name==='Thadeo');MA=FI.find(f=>f.name==='Mama');BO=FI.find(f=>f.gast);{const h=el.querySelector('.kw-hinweis');if(h)h.textContent=FI.length>2?'Tippt eine Figur an':'Tippt '+FI.map(f=>f.name).join(' oder ')+' an'}FI.forEach((f,j)=>{const w=v[j]||v[0];f.o.visible=true;f.rede=0;f.da=leise?1:0;if(w){f.dreh=w.dreh;f.ziel=w.ziel;f.spiel(w.jetzt==='Gehen'?'Gehen':'Stehen')}});if(!leise)funkeln()}
  tausche(0,true);
  // ---------- Sprechblase und Leiste
  const bl=el.querySelector('.kw-blase'),wer=bl.querySelector('small'),txt=bl.querySelector('p'),link=bl.querySelector('a'),wei=bl.querySelector('button.weiter'),chips=[...el.querySelectorAll('[data-ort]')];let phi=0,von=0,nach=0,lauf=null,sprecher=null,kette=[],ruhe=0,p=0,T=0,seit=0;
  function sag(f,t,mehr){sprecher=f;FI.forEach(q=>q.rede=0);f.rede=Math.max(2.2,t.length*.062);f.spiel('Erzaehlen');wer.textContent=f.name;txt.textContent=t;link.hidden=!mehr;if(mehr){link.href=mehr[0];link.textContent=mehr[1]}wei.hidden=!kette.length;bl.hidden=false;bl.classList.remove('auf');void bl.offsetWidth;bl.classList.add('auf');ruhe=0;const a=FI.find(q=>q!==f);if(a)a.ziel=(a.x<f.o.position.x?1:-1)*.35;f.ziel=0}
  function still(){sprecher=null;kette=[];bl.hidden=true;FI.forEach(f=>{f.rede=0;if(f.jetzt==='Erzaehlen')f.spiel('Stehen');f.ziel=0})}
  function weiter(){const k=kette.shift();k?k():still()}
  const jetzt=()=>D[i0],antwort=()=>{sag(MA||AUS,jetzt().antwort,[jetzt().link,jetzt().id==='sylt'?'Mehr von Sylt':'Mehr aus '+jetzt().name])};
  const frage=()=>{kette=[antwort];sag(TH||AUS2,jetzt().frage)};
  function tippe(f){if(lauf||p<.97||!FI.includes(f))return;if(f===MA){kette=[frage];return sag(MA,jetzt().satz)}if(f===BO)f.spiel('Huepfen',2);if((sprecher===TH||sprecher===AUS2)&&sprecher&&kette.length)return weiter();frage()}
  wei.addEventListener('click',weiter);bl.querySelector('.zu').addEventListener('click',still);
  function geh(k,sanft){k=(k%n+n)%n;if(lauf||k===i0&&!sanft)return;still();let d=((k-i0)%n+n)%n;if(d>n/2)d-=n;i0=k;[0,1,-1].forEach(d=>lade(k+d));chips.forEach((c,j)=>c.setAttribute('aria-current',j===k));const c=chips[k],lei=c.parentNode;lei.scrollTo({left:c.offsetLeft-lei.clientWidth/2+c.offsetWidth/2,behavior:'smooth'});von=phi;nach=phi+d*W1;const auto=Math.abs(d)>2,weg=Math.abs(d)*W1*R;lauf={t:0,auto,ri:Math.sign(d),dauer:ruhig?.01:auto?Math.min(5.5,1.6+weg/9):weg/2.5+.5};if(!auto)FI.forEach(f=>{f.ziel=lauf.ri*PI/2;f.spiel('Gehen')});ruhe=0}
  chips.forEach((c,j)=>c.addEventListener('click',()=>{if(j===i0&&!lauf){tippe(MA||FI[0])}else geh(j)}));el.querySelectorAll('[data-weg]').forEach(b=>b.addEventListener('click',()=>geh(i0+ +b.dataset.weg)));
  let x0=null,y0=0;lw.addEventListener('pointerdown',e=>{x0=e.clientX;y0=e.clientY});lw.addEventListener('pointerup',e=>{if(x0===null)return;const dx=e.clientX-x0,dy=e.clientY-y0;x0=null;if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.4)return geh(i0+(dx<0?1:-1));if(Math.hypot(dx,dy)>12)return;
    const b=lw.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let best=null,bd=1;FI.forEach(f=>{const u=schirm(f.o.position.x,-.1,f.o.position.z),o=schirm(f.o.position.x,f.h+.1,f.o.position.z),h=u[1]-o[1],k=Math.max(Math.abs(x-u[0])/Math.max(26,h*.3),Math.abs(y-(u[1]+o[1])/2)/(h*.55));if(k<bd){bd=k;best=f}});if(best)tippe(best);else if(p>.97&&!lauf){const o=schirm(0,5.5,-3.5),u=schirm(0,.3,-3.5);if(y>o[1]&&y<u[1]&&Math.abs(x-u[0])<W*.4){huepf=1;tippe(MA||FI[0])}}});
  let huepf=0,fahrt=1,W=0,H=0,quer=true;const v3=new THREE.Vector3(),schirm=(x,y,z)=>{v3.set(x,y,z).project(kam);return[(v3.x+1)/2*W,(1-v3.y)/2*H]};
  const mass=()=>{W=lw.clientWidth;H=lw.clientHeight;r.setSize(W,H,false);quer=W/H>.95;kam.aspect=kE.aspect=W/H;kam.fov=quer?32:38;kE.fov=32;kam.updateProjectionMatrix();kE.updateProjectionMatrix();rollen()};
  // Die Landung laeuft von allein, sobald man da ist. Niemand muss dafuer scrollen
  const rollen=()=>{el.classList.toggle('da',p>.95);el.style.setProperty('--nebel',Math.max(0,1-Math.abs(p-.56)/.1));el.style.setProperty('--titel1',glatt(.0,.03,p)*(1-glatt(.4,.48,p)));};
  let gesehen=false;new IntersectionObserver((e,o)=>{if(e.some(q=>q.intersectionRatio>.35)){gesehen=true;o.disconnect()}},{threshold:[.36,.5]}).observe(el);lw.addEventListener('pointerup',()=>{if(gesehen&&p<.56)p=.56});if(ruhig)p=1;addEventListener('resize',mass);mass();
  let sicht=false,l0=0,takt=16,bilder=0,fein=r.getPixelRatio();new IntersectionObserver(e=>{const s=e.at(-1).isIntersecting;if(s&&!sicht){sicht=true;l0=performance.now();requestAnimationFrame(bild)}sicht=s}).observe(el);
  const REDE=[1,3,4,0,1,5,2,4,1,0,3,1];
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const roh=t-l0,dt=Math.min(.05,Math.max(0,roh/1000));l0=t;
    // Zu langsam fuer das Geraet? Dann etwas groeber zeichnen, damit es fluessig bleibt
    if(p>=1&&roh>0&&roh<400){takt+=(roh-takt)*.04;if(++bilder>70&&takt>27&&fein>1.2){fein=Math.max(1.2,fein-.3);bilder=0;takt=16;r.setPixelRatio(fein);mass()}}T+=dt;zeit.value=ruhig?0:T;if(gesehen&&p<1){p=Math.min(1,p+dt*(p<.56?.24:.2));rollen()}
    if(p<.56){const a=glatt(0,.3,p),z=glatt(.3,.56,p),lon=-24+a*36+(ruhig?0:Math.sin(T*.12)*2*(1-z)),lat=26+z*20,d0=quer?25:Math.max(27,21/(W/H)),d=d0-z*(d0-5.9);E.comic.value=glatt(.08,.36,p);kE.position.copy(pos(lon,lat,d));kE.lookAt(0,0,0);kE.setViewOffset(W,H,0,-H*(quer?.13:.06)*(1-z),W,H);E.sonne.copy(pos(lon-40,34,1)).normalize();r.render(szE,kE);return}
    seit+=dt;
    if(lauf){lauf.t+=dt/lauf.dauer;const u=Math.min(1,lauf.t),k=lauf.auto?u*u*(3-2*u):u<.12?u*u/.24/.88:u>.88?1-(1-u)**2/.24/.88:(u-.06)/.88,alt=phi;phi=von+(nach-von)*k;const v=Math.abs(phi-alt)*R/Math.max(dt,.001);
      if(lauf.auto){const s=glatt(0,.12,u)*(1-glatt(.9,1,u));camper.scale.setScalar(s*1.15);camper.rotation.y=lauf.ri>0?0:PI;camper.position.y=Math.abs(Math.sin(T*13))*.025;rad.forEach(q=>q.rotation.z-=v*dt/.27);fahrt=1-s;if(s>.98)tausche(i0,true)}else{FI.forEach(f=>f.a.Gehen.timeScale=Math.min(2.6,Math.max(.35,v/f.tempo)));if(u>.42)tausche(i0)}
      if(u>=1){lauf=null;camper.scale.setScalar(0);fahrt=1;FI.forEach(f=>{f.ziel=0;f===MA?f.spiel('Winken',1):f.spiel('Huepfen',2)});raeum()}}else tausche(i0);
    WELT.weg.value=((phi*R)%LW+LW)%LW;{const f=glatt(.7,.97,p);WELT.rho.value=1/((1-f)/R+f/FLACH);WELT.kipp.value=1-f}sektor.forEach(s=>s.visible=p<.97||Math.abs(nahe(s.userData.m))<SEK*1.9);
    alt=alt.filter(f=>{f.da-=dt*(ruhig?99:9);f.m.update(ruhig?0:dt);if(f.da>0){f.o.scale.setScalar(Math.max(.001,f.da*fahrt));return true}f.da=0;f.o.visible=false;return false});
    if(gz>0){gz-=dt*1.1;for(let i=0;i<NG;i++){gp[i*3]+=gv[i].x*dt;gp[i*3+1]+=gv[i].y*dt;gp[i*3+2]+=gv[i].z*dt;gv[i].y-=dt*1.3}gg.attributes.position.needsUpdate=true;gm.opacity=Math.max(0,Math.min(1,gz*1.8));glitzer.visible=gz>0}
    FI.forEach((f,j)=>{f.da=Math.min(1,f.da+dt*(ruhig?99:3.2));{const q=f.da,b=q<1?1+2.4*(q-1)**3+1.4*(q-1)**2:1;f.o.scale.setScalar(Math.max(.001,b*fahrt))}f.dreh+=(f.ziel-f.dreh)*(1-Math.exp(-dt*7));f.o.rotation.y=f.dreh+(f.ziel?0:-f.x*.22);let mund=0;if(f.rede>0){f.rede-=dt;mund=REDE[Math.floor(T*8.5)%REDE.length];if(f.rede<=0)f.spiel('Stehen')}f.k?.mund(mund);f.m.update(ruhig?0:dt)});
    if(huepf>0){huepf-=dt*1.6;WELT.huepf.value=1+Math.sin(Math.max(0,huepf)*PI*3)*.06*Math.max(0,huepf)}
    // Ohne Zutun spazieren die beiden von allein weiter
    if(p>.97&&!lauf&&!sprecher&&!ruhig){ruhe+=dt;if(ruhe>11)geh(i0+1)}
    SCHIFF.forEach(([m,x,z,w],i)=>{const u=Math.sin(T*.16+i*2)*w;setz(m,nahe(x+u),z,.03+Math.sin(T*1.3+i)*.035-(w<1?.12:0));m.rotation.x=Math.sin(T*.9+i)*.02;if(w>1)m.scale.x=Math.abs(m.scale.y)*(Math.cos(T*.16+i*2)>=0?1:-1)});
    himmel.forEach(m=>{const d=m.userData,a=d.a+T*d.v;setz(m,nahe(a*R),d.z,d.h-hoch(d.z))});
    {const u=(T*.055)%1,x=-19+38*u;flug.visible=u<.98;flug.position.set(x,5.9+Math.sin(u*PI)*1.1-x*x*.004,-7.5);flug.rotation.set(Math.sin(T*.8)*.08,0,-x*.02+.03)}
    vogel.forEach((g,i)=>{const w=T*.32+i*.75,f=Math.sin(T*7+i*2)*.5;g.position.set(Math.cos(w)*5.2,4.3+Math.sin(T*.6+i)*.5+i*.3,-3+Math.sin(w)*2.4);g.rotation.y=-w-PI/2;g.userData[0].rotation.x=-f;g.userData[1].rotation.x=f});
    const an=glatt(.56,.95,p),q=1-(1-an)**2,sch=quer?0:1,y1=quer?2.05:2.2,d1=quer?9.9:10.4,d0=quer?88:128;kam.position.set(Math.sin((1-q)*.7)*24,y1+(1-q)*17,d1+(d0-d1)*(1-q)**1.6);v3.set(0,(quer?1.58:1.9)-(1-q)*(R*.82),0);kam.lookAt(v3);kam.rotation.z+=(1-q)*.12;for(const f of FI||[])f.k?.schau(kam,dt);for(const f of alt)f.k?.schau(kam,dt);sz.fog.near=13+(1-q)*200;sz.fog.far=46+(1-q)*400;r.render(sz,kam);
    if(sprecher){const[x,y]=schirm(sprecher.o.position.x,sprecher.h+.12,sprecher.o.position.z),b=bl.offsetWidth,l=Math.min(W-b-12,Math.max(12,x-b/2)),o=Math.max(12,y-bl.offsetHeight-16);bl.style.transform=`translate(${l}px,${o}px)`;bl.style.setProperty('--zeiger',Math.min(b-34,Math.max(18,x-l-10))+'px')}
  }
  el.classList.add('bereit');chips[0].setAttribute('aria-current',true);[1,-1].forEach(lade);el.welt={geh,tippe,get TH(){return TH||BO},get MA(){return MA||FI[1]||FI[0]},get FI(){return FI},satz,r,spring:k=>{i0=k;phi=k*W1;ruhe=0;lade(k)}};
}
const el=document.querySelector('.kinderwelt');
if(el){const los=()=>start(el).catch(f=>{console.warn('Kinderwelt nicht verfuegbar',f);el.classList.add('ohne3d')});new IntersectionObserver((e,o)=>{if(e.some(q=>q.isIntersecting)){o.disconnect();los()}},{rootMargin:'90% 0px'}).observe(el)}
