// Ausfluege: Die Familie steigt um, das Boot bleibt in der Bildmitte und die Welt zieht vorbei (Danzig -> Hel, Gondel durch Venedig).
// Texte und Dinge am Ziel stehen in werkzeug/tipp.py, Modelle in assets/figuren/fahrt.bin (werkzeug/blender/orte.py).
import * as THREE from 'three';
import {WELT,boden_art} from './rund.js';
const PI=Math.PI,zufall=s=>()=>{s=(s*16807)%2147483647;return s/2147483647},klemm=(a,b,x)=>Math.min(b,Math.max(a,x));
// Landschaft: [Modell, x, z, Groesse, Drehung, Wind, 1 = Haus, Farbe, Hoehe]. halte = wo unterwegs erzaehlt wird
const wald=(x0,x1,z,n,s,q)=>[...Array(n)].map((_,i)=>[['tanne','pinie','tanne','baum1'][Math.floor(q()*4)],x0+(x1-x0)*(i+q()*.8)/n,z-q()*2.4,s*(.8+q()*.5),q()*6,.012,0,0,.55]);
const PLAN={
 hel:{boot:'schiff',gr:.86,dx:-1.2,deck:.8,tief:-.02,breit:1.0,lang:3.5,tempo:4.6,vogel:'danzig',hut:['muetze',.8,1.0,.055],kiste:.34,platz:{Thadeo:[-.5,.34,0],Mama:[.55,.02,0],Bobo:[1.42,.14,0]},halte:[4,19,33,52,68,90],land:{z:-3.5,y:.13,boot:[80.6,-7.4]},
  L(){const q=zufall(41);return[['danzig',4,-6.4,1.05,0,0,1],['kai',4,-5.1,1.12,0,0,1],['ufer',-9,-6,1.2,0,0,0],['ufer',17,-6.4,1.15,0,0,0],['ufer',28,-7.6,1.1,0,0,0],['ufer',37,-6.6,1,0,0,0],
   ['werftkran',15.6,-8.2,1.25,.3,0,1,0,.25],['werftkran',19.2,-7.4,1.4,-.5,0,1,0,.25],['werftkran',22.8,-8.6,1.2,2.6,0,1,0,.25],['fischerboot',12.4,-3.6,.95,2.9,0,0],['westerplatte',34,-9.2,1.15,0,0,1,0,.4],...wald(26,31,-9.6,7,.9,q),...wald(37,41,-9,6,.95,q),
   ['boje',52.8,-3.0,.95,0,0,0],['boje',58,-6.5,.85,0,0,0],['molo',69,-9.5,1.05,0,0,1],['ufer',70,-19,1.6,0,0,0],['ufer',83,-23,1.5,0,0,0],...wald(63,78,-21,14,1.3,q),['kliff',78.5,-17,1.5,0,0,0],
   ['strand',91,-2.4,1.02,0,0,0],['strand',104,-5.4,1,.1,0,0],['kai',80.4,-9.6,.5,0,0,1,0,.02],['helturm',93.2,-9.0,.8,0,0,1,0,.66],...wald(84,90,-9.2,9,1.05,q),...wald(95.4,104,-8.6,10,1.05,q),['robbe',92.0,-3.75,.72,.25,0,0,0,.12],['robbe',93.0,-4.5,.6,2.9,0,0,0,.14],['robbe',91.9,-4.75,.42,-.4,0,0,0,.14],['neptun-hel',86.4,-5.0,.92,.25,0,1,0,.12],['greifstein',88.3,-5.2,.95,.2,0,1,0,.1],['boot-tuerkis',96.2,-4.9,.88,-.25,0,1,0,.12],['strandkorb',99,-5.6,.75,-.3,0,0,0,.16],
   ...[...Array(34)].map(()=>['gras',83.4+q()*17,-6.6-q()*1.5,1+q()*.8,q()*6,.3,0,'#b9b06a',.42])]},
  segel:[[45,-9,.9,.22],[56,-6.8,1.05,-.18],[50,-14,1.3,.2],[74,-10,1,-.22],[30,-4.2,.7,.12],[98,-17,1.1,.1]],
  dinge:{leuchtturm:['helturm',93.2,-9.0,.8,.66],robben:['robbe',92.0,-3.75,.72,.12],boot:['boot-tuerkis',96.2,-4.9,.88,.12],neptun:['neptun-hel',86.4,-5.0,.92,.12],stein:['greifstein',88.3,-5.2,.95,.1]}},
 gondel:{boot:'gondel-gross',gr:1,dx:.15,deck:.16,tief:-.02,breit:.62,lang:3.6,tempo:2.1,vogel:'venedig',hut:['strohhut',.72,1.0,.03],ruder:1,platz:{Thadeo:[1.0,.04,.45,.62],Mama:[-.08,-.02,.5,.62],Bobo:[-2.35,.0,0]},halte:[2,10,25.5,35,45,60.5],schwenk:[25.4,8,-1.0],land:{z:-4.35,y:.12,boot:[68.8,-2.4]},
  L(){const q=zufall(17),w=(x,f,z=2.9)=>['pfahl',x,z,.95+q()*.2,0,0,1];return[['palazzi',-9.2,-4.7,1.05,0,0,1],['venedig',3.6,-4.9,1.08,0,0,1],['palazzi',16.2,-4.7,1.05,0,0,1],['kanalbruecke',26,-.1,1.28,0,0,1],['palazzi',29,-4.6,1.1,0,0,1],['waesche',36.5,0,1.12,0,.02,0],['palazzi',42.3,-4.8,1.05,0,0,1],['waesche',44.6,0,1.12,0,.02,0],
   ['kai',54,-5.2,1.15,0,0,1,0,.1],['kai',66,-5.2,1.15,0,0,1,0,.1],['markusturm',55.2,-8.4,1.05,0,0,1],['dogenpalast',61,-5.9,1.22,0,0,1],['loewensaeule',56.9,-4.6,1.05,0,0,1,0,.1],['palazzi',71,-7.6,1.05,0,0,1],...[-3,-2.6,8.6,12.2,12.6,20,32,39.4,39.9,50,50.5].map(x=>w(x,1,-3.1)),...[57.9,58.4,63.6,64.1].map(x=>w(x,1,-3.0)),...[16,48].map(x=>w(x,1))]},
  segel:[[14,-2.6,1,.0,'gondel'],[39,-2.5,1,.1,'gondel'],[52.6,-2.7,1,-.05,'gondel'],[66,-2.5,1,.06,'gondel']],
  dinge:{palast:['dogenpalast',61,-5.9,1.22,0],loewe:['loewensaeule',56.9,-4.6,1.05,.1],turm:['markusturm',55.2,-8.4,1.05,0]}}};
// c = Werkzeuge aus kinderwelt.js
export function fahrt(id,c){
  const P=PLAN[id],J=c.texte,{G,sz,zeit,quer,ruhig}=c,g=new THREE.Group(),q0=P.halte[0],ziel=P.halte.at(-1),alt={jz:WELT.jz.value};let s=q0,v=0,i=0,redet=false,da=false,land=false,T0=0,gleit=null;sz.add(g);
  WELT.jz.value=Array.from({length:11},()=>new THREE.Vector2(0,0));
  // Punkt der Landschaft in der Szene
  const leg=(o,x,z,y=0)=>{const r=WELT.rho.value,a=(x-s)/r;o.position.set(Math.sin(a)*r,Math.cos(a)*r-r+y,z);return o};
  // Wasser bis zum Horizont, dieselbe Malweise wie auf dem kleinen Planeten
  {const zz=[];for(let k=0;k<=26;k++)zz.push(-82*(k/26)**2);const p=[],u=[],an=[],I=[],nx=60;zz.forEach((z,j)=>{for(let k=0;k<=nx;k++){const x=(k/nx*2-1)*(16-z*.9);p.push(x,0,z);u.push(0,0);an.push(x,1,2);if(j<zz.length-1&&k<nx){const a=j*(nx+1)+k,b=a+nx+1;I.push(a,a+1,b,a+1,b+1,b)}}});
    const w=new THREE.BufferGeometry();w.setAttribute('position',new THREE.Float32BufferAttribute(p,3));w.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));w.setAttribute('anker',new THREE.Float32BufferAttribute(an,3));w.setIndex(I);w.computeVertexNormals();const t=new THREE.DataTexture(new Uint8Array([90,140,170,0]),1,1);t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true;const m=new THREE.MeshLambertMaterial({map:t,side:THREE.DoubleSide});m.onBeforeCompile=f=>boden_art(f,zeit);const o=new THREE.Mesh(w,m);o.position.z=9;o.receiveShadow=true;o.frustumCulled=false;g.add(o)}
  g.add(c.stell(P.L(),true));
  const boot=new THREE.Mesh(G[P.boot],c.mt);boot.scale.setScalar(P.gr);boot.castShadow=boot.receiveShadow=true;const deck=new THREE.Group();deck.add(boot);boot.position.set(P.dx,P.tief,0);g.add(deck);
  const segel=(P.segel||[]).map(([x,z,gr,f,art],k)=>{const m=new THREE.Mesh(G[art||'segelboot'],c.mt);m.scale.setScalar(gr);if(f<0)m.scale.x*=-1;m.castShadow=true;g.add(m);return[m,x,z,f,k*1.7]});
  // Schaum am Rumpf und Kielwasser
  const welle=new THREE.Mesh(new THREE.PlaneGeometry(17,6.4),new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{zeit,v:{value:0},s:{value:0},b:{value:P.breit},l:{value:P.lang}},vertexShader:'varying vec2 q;void main(){q=vec2(position.x-3.,position.y);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying vec2 q;uniform float zeit,v,s,b,l;float zf(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float ra(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(zf(i),zf(i+vec2(1,0)),f.x),mix(zf(i+vec2(0,1)),zf(i+1.),f.x),f.y);}
    void main(){float t=q.x/l,w=b*(1.-pow(clamp(t,0.,1.),2.4)*.95),h=abs(q.y),f=0.;if(abs(t)<1.04)f=smoothstep(.1+.34*v,.0,abs(h-w))*(.35+.65*v);if(t<-.9){float a=(-.9-t)*l,br=b*.8+a*.2;f=max(f,(smoothstep(.34,.0,abs(h-br))*.9+smoothstep(br,.0,h)*.5)*exp(-a*.24)*v);}
    float n=ra(vec2((q.x+s)*2.2,q.y*4.+zeit*.5))*.6+ra(vec2((q.x+s)*5.,q.y*8.-zeit*.7))*.4;gl_FragColor=vec4(.93,.98,1.,f*smoothstep(.28,.62,n)*.92);}`}));welle.rotation.x=-PI/2;welle.position.set(P.dx+3,.035,0);welle.renderOrder=1;g.add(welle);
  // Bobo bekommt Hut und Ruder, wer in der Gondel sitzt eine Decke
  const FI=c.FI(),merk=FI.map(f=>f.o.position.clone()),extra=[],BO=FI.find(f=>f.gast);let ruder=null;const v3=new THREE.Vector3();
  if(BO){const kn=BO.o.getObjectByName('Kopf'),h=new THREE.Mesh(G[P.hut[0]],c.mt);h.castShadow=true;BO.o.updateMatrixWorld(true);kn.getWorldPosition(v3);const o=BO.o.worldToLocal(v3.clone()),z=BO.o.localToWorld(new THREE.Vector3(o.x,BO.h*P.hut[2]-.075+P.hut[3],o.z));kn.worldToLocal(z);h.position.copy(z);const w=BO.o.getWorldQuaternion(new THREE.Quaternion()),k=kn.getWorldQuaternion(new THREE.Quaternion()).invert();h.quaternion.copy(k.multiply(w));h.scale.setScalar(P.hut[1]/kn.getWorldScale(new THREE.Vector3()).x);kn.add(h);extra.push(h);if(P.kiste){const b=new THREE.Mesh(new THREE.BoxGeometry(.44,P.kiste,.36),new THREE.MeshLambertMaterial({color:'#a87a48'}));b.castShadow=b.receiveShadow=true;b.position.set(P.platz.Bobo[0],P.deck+P.kiste/2,P.platz.Bobo[1]);deck.add(b);extra.push(b)}}
  if(P.ruder){ruder=new THREE.Mesh(G.ruder,c.mt);ruder.castShadow=true;deck.add(ruder)}
  FI.forEach((f,k)=>{const p=P.platz[f.name]||[0,0,0];f.ort=p;f.dreh=f.ziel=p[2]||0;if(p[3]){const h=f.o.getObjectByName('Becken')||f.o.getObjectByName('Huefte');f.o.updateMatrixWorld(true);f.sitz=h?h.getWorldPosition(v3).y-f.o.position.y:f.h*.5;const d=new THREE.Mesh(G.decke,c.mt);d.castShadow=d.receiveShadow=true;d.scale.set(f.name==='Mama'?.82:.7,.9,.95);deck.add(d);d.position.set(p[0],p[3],p[1]);d.rotation.y=p[2];extra.push(d);if(f.name==='Thadeo'){const b=new THREE.Mesh(G.kiste||new THREE.BoxGeometry(.42,.3,.42),new THREE.MeshLambertMaterial({color:'#b3202c'}));b.position.set(p[0],.35,p[1]-.05);b.rotation.y=p[2];b.castShadow=true;deck.add(b);extra.push(b)}}else f.sitz=null});
  const rede=k=>{redet=true;c.rede(J.halte[k],`${id}-halt-${k+1}`,()=>{redet=false;i=k+1;if(i===P.halte.length)c.ankunft()})};
  return{id,dinge:()=>J.dinge.map(d=>({d,p:P.dinge[d[0]]})),leg,get s(){return s},get da(){return da},vogel:P.vogel,anteil:()=>da?1:klemm(0,1,(s-q0)/(ziel-q0)),land:P.land,
    spring(k){i=k;s=P.halte[k];redet=false;T0=1},aussteigen(){da=land=true;s=ziel;v=0;welle.visible=false;FI.forEach((f,k)=>{f.sitz=null;f.dreh=f.ziel=0;f.o.rotation.x=f.o.rotation.z=0;f.spiel('Stehen')})},
    // Am Ziel laeuft die Familie zu dem, was angetippt wurde
    zu(x,fn){const t=klemm(ziel-4,ziel+6,x);if(ruhig||Math.abs(t-s)<.3){if(ruhig)s=t;return fn()}gleit={t,fn};FI.forEach(f=>{f.ziel=Math.sign(t-s)*PI/2;f.schritt=.05;f.spiel('Gehen')})},get gleitet(){return!!gleit},
    takt(dt,T,kam,W,H){if(!T0)T0=T;const t=T-T0;let z;
      if(gleit){const d=gleit.t-s;z=klemm(-1.5,1.5,d*1.6);if(Math.abs(d)<.1){const f=gleit.fn;gleit=null;z=v=0;FI.forEach(q=>{q.ziel=0;q.spiel('Stehen')});f()}else FI.forEach(f=>{const q=Math.abs(v)/f.gang.Gehen;f.schritt=Math.min(1,Math.max(.05,Math.sqrt(q)));f.a.Gehen.timeScale=q/f.schritt})}
      else if(da)z=0;else{const h=P.halte[i];z=klemm(0,P.tempo,((redet?Math.min(h+3.2,ziel):h)-s)*.75+(redet||h===ziel?0:.4))*(t<1.6?0:1);if(redet)z=Math.min(z,P.tempo*.28);if(!redet&&t>1.8&&s>=h-1.4)rede(i)}
      if(ruhig&&!da&&!gleit){s=P.halte[Math.min(i,P.halte.length-1)];v=0}else{v+=(z-v)*(1-Math.exp(-dt*(land?6:1.5)));s+=v*dt}
      WELT.rho.value=600;WELT.kipp.value=0;WELT.weg.value=((s%WELT.lang.value)+WELT.lang.value)%WELT.lang.value;
      const tr=ruhig?0:T,see=id==='hel'?1:.45,ho=Math.sin(tr*1.15)*.035*see,ro=Math.sin(tr*.8)*.018*see,ni=Math.sin(tr*.63+1)*.014*see+v*.004;if(land)leg(deck,P.land.boot[0],P.land.boot[1],ho);else deck.position.set(0,ho,0);deck.rotation.set(ro,0,ni);deck.updateMatrixWorld(true);
      if(land)FI.forEach((f,k)=>f.o.position.set(merk[k].x,P.land.y,merk[k].z+P.land.z));else FI.forEach(f=>{const p=f.ort;v3.set(p[0],f.sitz===null?(f.gast&&P.ruder?.62:P.deck+(f.gast&&P.kiste||0)):p[3]+.03-f.sitz,p[1]);deck.localToWorld(v3);f.o.position.copy(v3);f.o.rotation.x=ro;f.o.rotation.z=ni;if(!f.rede&&p[2]!==undefined)f.ziel=p[2]});
      if(ruder){const a=tr*1.9,k=.35+.65*klemm(0,1,Math.abs(v)/P.tempo);ruder.position.set(-2.3+Math.cos(a)*.16*k,.52,.68);ruder.rotation.set(-.42+Math.sin(a)*.07*k,0,.3+Math.cos(a)*.2*k)}
      segel.forEach(([m,x,z,f,k])=>{leg(m,x+Math.sin(tr*.05+k)*f*22,z,Math.sin(tr*1.1+k)*.04);m.rotation.z=Math.sin(tr*.7+k)*.045;m.rotation.y=Math.sin(tr*.05+k)*.12});
      welle.material.uniforms.v.value=klemm(0,1,Math.abs(v)/P.tempo*1.15);welle.material.uniforms.s.value=s;
      const qu=W/H>.95;if(land){const w=ruhig?0:Math.sin(tr*.09)*.05,d=qu?10.4:10.8;kam.position.set(Math.sin(w)*d,qu?2.3:2.4,Math.cos(w)*d+P.land.z);v3.set(0,qu?1.42:1.95,P.land.z);kam.lookAt(v3);return}
      const an=ruhig?1:1-Math.exp(-t*.75),d=(qu?12:13.2)*(1+(1-an)*.7),sw=P.schwenk,w=-.55*(1-an)+(ruhig?0:Math.sin(tr*.09)*.13)+(sw?sw[2]*Math.exp(-(((s-sw[0])/sw[1])**4)):0);kam.position.set(Math.sin(w)*d,(qu?2.75:3.0)+(1-an)*2.4,Math.cos(w)*d);v3.set(0,qu?1.75:2.15,0);kam.lookAt(v3)},
    aus(){WELT.jz.value=alt.jz;FI.forEach((f,k)=>{f.o.position.copy(merk[k]);f.o.rotation.x=f.o.rotation.z=0;f.ziel=0;f.sitz=null});extra.forEach(o=>o.removeFromParent());sz.remove(g);g.traverse(o=>{if(o.isMesh&&o.geometry!==G[P.boot]&&!Object.values(G).includes(o.geometry))o.geometry.dispose()})}};
}
