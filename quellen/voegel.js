// Moewen, Stadttauben und Kraehen: kreisen, landen neben der Familie, laufen, nicken, picken und fliegen auf, wenn man sie antippt.
// Die Voegel sind in Blender gebaut (werkzeug/blender/voegel.py): Rumpf, Fluegel, stehender Koerper, Kopf und Bein einzeln, jede Feder gemalt
import * as THREE from 'three';
const PI=Math.PI,ART={moewe:{gr:.92,s:.82,takt:2.1,amp:.5,gleit:.75,kopf:[.1737,.263],h:.17,sch:[.045,.036,.045],tempo:.3},taube:{gr:.70,s:.52,takt:4.6,amp:.78,gleit:.25,kopf:[.1046,.1592],h:.125,sch:[.04,.028,.045],tempo:.24},kraehe:{gr:.86,s:.58,takt:2.9,amp:.62,gleit:.4,kopf:[.1144,.2159],h:.17,sch:[.045,.03,.045],tempo:.3}};
// je Stadt: [am Himmel, am Boden]
const WO={sylt:['mmm','mmm'],hamburg:['mm','mmtt'],danzig:['mm','mtt'],krakau:['tt','tttttk'],salzburg:['kk','kkt'],venedig:['mm','tttttm'],florenz:['tt','tttt'],rom:['mt','ttttt'],pisa:['tt','ttt'],genua:['mm','mttt'],paris:['tk','ttttk']},KURZ={m:'moewe',t:'taube',k:'kraehe'};
// Fluegel biegen sich weich: Winkel nimmt vom Koerper zur Spitze zu. fl = (Schulter, Hand, Spitze, Spannweite), pf = Pfeilung der Hand
const BIEGE=`uniform vec4 fl;uniform float pf;float wk(float q){return fl.x+fl.y*smoothstep(.16,.62,q)+fl.z*q*q;}`;
function fluegelstoff(map){const u={fl:{value:new THREE.Vector4(.1,0,0,1)},pf:{value:0}},m=stoff(map);m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.vertexShader=BIEGE+'\n'+s.vertexShader.replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
float q_=clamp(-position.z/fl.w,0.,1.),a_=wk(q_);{float c=cos(a_),t=sin(a_);objectNormal=vec3(objectNormal.x,objectNormal.y*c-objectNormal.z*t,objectNormal.y*t+objectNormal.z*c);}`).replace('#include <begin_vertex>',`vec3 transformed=vec3(position.x-pf*fl.w*max(0.,q_-.3)*q_,0.,0.);{float h=q_/10.,y=0.,o=0.;for(int i=0;i<10;i++){float w=wk((float(i)+.5)*h);y+=sin(w);o+=cos(w);}transformed.y=y*h*fl.w+position.y*cos(a_);transformed.z=-o*h*fl.w+position.y*sin(a_);}`)};m.customProgramCacheKey=()=>'fluegel';m.u=u;return m}
// weiche Federkanten ohne hellen Saum: Deckung der Leinwand bleibt erhalten
const stoff=map=>new THREE.MeshLambertMaterial({map,alphaTest:.42,alphaToCoverage:true,side:THREE.DoubleSide,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.ZeroFactor,blendSrcAlpha:THREE.OneFactor,blendDstAlpha:THREE.OneFactor});
// gepackte Zahlen in echte Masse zurueckrechnen (der Fluegelstoff rechnet in Metern)
function echt(o){o.updateMatrix();const g=o.geometry.clone(),p=g.attributes.position,q=new Float32Array(p.count*3),v=new THREE.Vector3();for(let i=0;i<p.count;i++)v.fromBufferAttribute(p,i).applyMatrix4(o.matrix).toArray(q,i*3);g.setAttribute('position',new THREE.BufferAttribute(q,3));o.geometry=g;o.position.set(0,0,0);o.quaternion.identity();o.scale.set(1,1,1)}
export function voegel(M,sz,setz,ruhig){
  const rnd=(a,b)=>a+Math.random()*(b-a),v=new THREE.Vector3(),d=new THREE.Vector3(),pool=[],N={},ST={};M.traverse(o=>{if(o.isMesh)N[o.name]=o});Object.keys(ART).forEach(a=>{const t=N[a+'-rumpf'].material.map;t.anisotropy=8;echt(N[a+'-fluegel']);ST[a]=stoff(t)});
  function neu(art,i){const A=ART[art],aus=new THREE.Group(),g=new THREE.Group(),flug=new THREE.Group(),st=new THREE.Group(),m=(k,o,s,mt=ST[art])=>{const n=N[k],q=new THREE.Mesh(n.geometry,mt);q.position.copy(n.position);q.quaternion.copy(n.quaternion);q.scale.copy(n.scale);q.castShadow=!!s;o.add(q);return q};aus.add(g);g.rotation.order='YZX';g.add(flug,st);g.scale.setScalar(A.gr);aus.visible=false;sz.add(aus);
    m(art+'-rumpf',flug,1);const fm=fluegelstoff(ST[art].map);fm.u.fl.value.w=A.s;const W=[-1,1].map(z=>{const a=new THREE.Group();a.position.set(A.sch[0],A.sch[1],z*A.sch[2]);a.scale.z=-z;const q=m(art+'-fluegel',a,0,fm);q.frustumCulled=false;flug.add(a);return a});
    const rumpf=new THREE.Group(),kopf=new THREE.Group();rumpf.position.y=A.h;const inn=new THREE.Group();m(art+'-steht',inn,1);inn.position.y=-A.h;rumpf.add(inn);kopf.position.set(A.kopf[0],A.kopf[1]-A.h,0);m(art+'-kopf',kopf,1);rumpf.add(kopf);st.add(rumpf);const bein=[-1,1].map(z=>{const b=new THREE.Group();m(art+'-bein',b,1);b.position.set(0,A.h-.045,z*.032);st.add(b);return b});
    const o={art,A,aus,g,flug,st,W,fm,rumpf,kopf,bein,modus:'weg',t:0,ph:i*1.7,p:new THREE.Vector3(),yaw:0,x:0,z:0,tat:'steh',tz:0,i,schlag:1};pool.push(o);return o}
  Object.keys(ART).forEach(a=>{for(let i=0;i<(a==='taube'?7:4);i++)neu(a,i)});
  let breit=3,ort='';
  // Freier Platz am Boden: seitlich neben oder vor der Familie, nicht mitten in den Fuessen
  const platz=o=>{for(let k=0;k<20;k++){const vorn=Math.random()<.45,x=vorn?rnd(-breit,breit):(Math.random()<.5?-1:1)*rnd(1.12,Math.max(1.2,breit)),z=vorn?rnd(1.5,2.15):rnd(-.5,1.9);if(!pool.some(q=>q!==o&&(q.modus==='boden'||q.modus==='an')&&Math.hypot(q.nx-x,q.nz-z)<.34))return[x,z]}return[rnd(-breit,breit),1.7]};
  const bahn=(o,a,b,c,e,dauer)=>{o.bz=[a,b,c,e];o.t=0;o.dauer=dauer};
  function landen(o,warte=0){const[x,z]=platz(o),s=Math.random()<.5?-1:1;o.nx=x;o.nz=z;o.modus='an';o.warte=warte;setz(o.aus,x,z);const y=o.aus.position.y;bahn(o,new THREE.Vector3(s*rnd(5,8),rnd(4.5,6),rnd(-4,1)),new THREE.Vector3(s*rnd(2.4,3.6),rnd(2.6,3.4),rnd(0,2.4)),new THREE.Vector3(x+s*.8,y+.75,z+rnd(-.2,.3)),new THREE.Vector3(x,y+.02,z),rnd(2.6,3.4))}
  function auf(o,wieder){if(o.modus!=='boden')return;if(ruhig){o.modus='weg';return}const s=o.x>=0?1:-1;o.modus='ab';o.wieder=wieder;o.warte=rnd(0,.25);v.copy(o.aus.position);bahn(o,v.clone(),new THREE.Vector3(v.x+s*.5,v.y+1.3,v.z+.1),new THREE.Vector3(s*rnd(2.4,4),rnd(3,4.4),rnd(-2,1)),new THREE.Vector3(s*rnd(8,11),rnd(5,7),rnd(-6,-1)),rnd(2.2,2.9))}
  function kreis(o,j){o.modus='kreis';o.k={r:rnd(4.2,6),h:rnd(3.7,4.7)+j*.35,z:rnd(-3.6,-2),v:rnd(.24,.34)*(j%2?-1:1),w:rnd(0,6)};o.t=0;o.geht=0}
  function stadt(id){if(id===ort)return;ort=id;const[h,b]=WO[id]||['',''];pool.forEach(o=>{if(o.modus==='kreis'){if(ruhig)o.modus='weg';else o.geht=1}else auf(o)});
    const frei=k=>pool.find(o=>o.art===KURZ[k]&&!o.vor&&(o.modus==='weg'||o.modus==='ab'))||pool.find(o=>o.art===KURZ[k]&&!o.vor&&o.modus==='kreis');pool.forEach(o=>o.vor=0);
    [...h].forEach((k,j)=>{const o=frei(k);if(o){o.vor=1;kreis(o,j)}});[...b].forEach((k,j)=>{const o=frei(k);if(o){o.vor=1;if(ruhig){const[x,z]=platz(o);o.nx=x;o.nz=z;boden(o);o.yaw=rnd(0,6)}else landen(o,.5+j*.32)}})}
  function boden(o){o.modus='boden';o.x=o.nx;o.z=o.nz;o.tat='steh';o.tz=rnd(.4,1.4);o.t=0}
  // Beim Losgehen fliegen alle am Boden auf
  const los=()=>pool.forEach(o=>auf(o));
  function schwingen(o,dt,kraft,glt){const A=o.A;o.schlag+=(glt-o.schlag)*Math.min(1,dt*3);o.ph+=dt*A.takt*2*PI*(.55+.45*o.schlag)*kraft;const a=A.amp*o.schlag*kraft,s=Math.sin(o.ph),c=Math.cos(o.ph),f=o.fm.u.fl.value;f.x=.10+.10*(1-o.schlag)+a*s;f.y=-.16-.12*(1-o.schlag)+a*.55*Math.sin(o.ph-.8);f.z=.10-a*.62*c;o.fm.u.pf.value=.10+.10*(1-o.schlag)+.30*o.schlag*Math.max(0,c);return -s*.02*a}
  function richten(o,r,roll,kipp=0){o.yaw=Math.atan2(-r.z,r.x);o.g.rotation.set(roll,o.yaw,Math.atan2(r.y,Math.hypot(r.x,r.z))*.7+kipp)}
  function fliegt(o,ja){o.flug.visible=ja;o.st.visible=!ja}
  const bez=(o,u,z,ab)=>{const[a,b,c,e]=o.bz,w=1-u;return ab?z.set(0,0,0).addScaledVector(a,-3*w*w).addScaledVector(b,3*w*w-6*w*u).addScaledVector(c,6*w*u-3*u*u).addScaledVector(e,3*u*u):z.set(0,0,0).addScaledVector(a,w*w*w).addScaledVector(b,3*w*w*u).addScaledVector(c,3*w*u*u).addScaledVector(e,u*u*u)};
  function takt(dt,T,id,laeuft,B,sichtbar){breit=B;if(!sichtbar){pool.forEach(o=>o.aus.visible=false);return}if(!laeuft)stadt(id);else if(ort){ort='';los()}
    for(const o of pool){if(o.modus==='weg'){o.aus.visible=false;continue}o.aus.visible=true;
      if(o.modus==='kreis'){const k=o.k;o.t+=dt;fliegt(o,true);const w=k.w+T*k.v,e=Math.max(0,1-o.t/3.2),ein=e*e*7,wb=1+.12*Math.sin(T*.21+o.i*2),y=k.h+Math.sin(T*.5+o.i*2.1)*.35;if(!laeuft||!o.geht)o.weit=Math.max(0,(o.weit||0)-dt*3);if(o.geht||laeuft)o.weit=(o.weit||0)+dt*5;if(o.geht&&o.weit>9){o.modus='weg';o.weit=0;continue}
        const px=Math.cos(w)*k.r*wb,pz=k.z+Math.sin(w)*2.3;o.aus.rotation.z=0;d.copy(o.aus.position);o.aus.position.set(px+(px<0?-1:1)*(ein+(o.weit||0)*.8),y+ein*.25+(o.weit||0)*.3,pz);const gl=.5+.5*Math.sin(T*.55+o.i*2.4)>1-o.A.gleit?.06:1,b=schwingen(o,dt,1,Math.max(gl,ein>.4?1:0));v.set(-Math.sin(w)*k.r*k.v,Math.cos(T*.5+o.i*2.1)*.17,Math.cos(w)*2.3*k.v);richten(o,v,-Math.sign(k.v)*.28);o.g.position.y=b;continue}
      if(o.modus==='an'||o.modus==='ab'){if(o.warte>0){o.warte-=dt;if(o.modus==='an')o.aus.visible=false;continue}fliegt(o,true);o.t+=dt/o.dauer;const an=o.modus==='an',u=Math.min(1,o.t),s=an?1-(1-u)**1.7:u**1.5;bez(o,s,o.aus.position);bez(o,Math.min(.985,Math.max(.015,s)),d,1);o.aus.rotation.z=0;const n=an?Math.max(0,(u-.62)/.38):Math.max(0,1-u/.25);o.g.position.y=schwingen(o,dt,1+n*.35,an&&u<.55&&o.art!=='taube'?.12:1);richten(o,d,0,n*(an?.75:.35));
        if(u>=1){if(an){const y=o.yaw;boden(o);o.yaw=y}else{o.modus='weg';if(o.wieder&&!laeuft)landen(o,rnd(.8,2.6))}}continue}
      // am Boden
      fliegt(o,false);setz(o.aus,o.x,o.z);o.g.position.y=0;o.t+=dt;let nick=0,vor=0,dreh=0,bein=0;const A=o.A;
      if(ruhig){o.g.rotation.set(0,o.yaw,0);continue}
      if(o.tat==='geh'){const dx=o.nx-o.x,dz=o.nz-o.z,l=Math.hypot(dx,dz),zi=Math.atan2(-dz,dx),q=((zi-o.yaw+PI)%(2*PI)+2*PI)%(2*PI)-PI;o.yaw+=q*Math.min(1,dt*6);const s=Math.min(l,A.tempo*dt*Math.max(0,Math.cos(q)));if(l>.001){o.x+=dx/l*s;o.z+=dz/l*s}const w=o.t*(o.art==='taube'?15:11);bein=Math.sin(w)*.55;const f=(w/PI)%1;vor=(f<.35?f/.35:1-(f-.35)/.65)*(o.art==='moewe'?.008:.026)-.008;if(l<.02)o.tz=0}
      else if(o.tat==='pick'){const f=(o.t*1.55)%1;nick=f<.22?f/.22:f<.34?1-.25*Math.sin((f-.22)/.12*PI):f<.6?1-(f-.34)/.26:0;if(o.art==='moewe')nick*=.92}
      else dreh=Math.round(Math.sin(o.t*1.3+o.i*2)*2)/2*.75;
      o.dk=(o.dk||0)+(dreh-(o.dk||0))*Math.min(1,dt*13);o.g.rotation.set(0,o.yaw,0);o.rumpf.rotation.z=-nick*.5;o.kopf.rotation.set(0,o.dk,-nick*.7);o.kopf.position.x=A.kopf[0]+vor;o.bein[0].rotation.z=bein;o.bein[1].rotation.z=-bein;
      o.tz-=dt;if(o.tz<=0){const w=Math.random();o.t=0;if(w<.42){o.tat='pick';o.tz=(1+Math.floor(rnd(1,4)))/1.55}else if(w<.85){o.tat='geh';const a=rnd(0,2*PI),l=rnd(.25,.9),x=o.x+Math.cos(a)*l,z=o.z+Math.sin(a)*l*.7;if(Math.abs(x)<breit&&z<2.2&&z>-.7&&(Math.abs(x)>1.08||z>1.45)&&!pool.some(q=>q!==o&&q.modus==='boden'&&Math.hypot(q.x-x,q.z-z)<.3)){o.nx=x;o.nz=z;o.tz=6}else{o.nx=o.x;o.nz=o.z;o.tat='steh';o.tz=.6}}else{o.tat='steh';o.tz=rnd(.8,2.4)}}}}
  // Antippen: der ganze Schwarm fliegt auf und kommt wieder
  function tippe(x,y,schirm){const o=pool.find(o=>o.modus==='boden'&&(([a,b])=>Math.hypot(a-x,b-y)<30)(schirm(o.aus.position.x,o.aus.position.y+.1,o.aus.position.z)));if(!o||ruhig)return false;pool.forEach(q=>auf(q,1));return true}
  return{takt,tippe,pool};
}
