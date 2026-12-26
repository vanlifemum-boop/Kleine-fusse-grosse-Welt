// Drehbare, realistische Erde mit allen Reisezielen.
import * as THREE from 'three';
import {erde,dunst,pos,bogen,R,KLEIN} from './erde.js';
import {orte} from './orte.js';
const ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches;
async function start(el){
  const lw=el.querySelector('canvas'),kn=[...document.querySelectorAll('[data-lon]')],ziele=kn.map(k=>{const z={id:k.dataset.ziel,lon:+k.dataset.lon,lat:+k.dataset.lat,k};z.n=pos(z.lon,z.lat,1);return z});
  const r=new THREE.WebGLRenderer({canvas:lw,antialias:true,alpha:true});r.setPixelRatio(Math.min(devicePixelRatio,KLEIN?1.5:2));r.setClearColor(0,0);
  const sz=new THREE.Scene(),kam=new THREE.PerspectiveCamera(32,1,.05,200),{g,sonne,scharf}=await erde(r);sz.add(g);dunst(g);scharf();
  // Wolkenschleier, der langsam um die Erde zieht und beim Heranfahren aufreisst
  const wo={value:0},wm=new THREE.ShaderMaterial({uniforms:{w:{value:null},s:wo,o:{value:0},sonne:{value:sonne}},transparent:true,depthWrite:false,vertexShader:'varying vec2 u;varying vec3 n,p;void main(){u=uv;n=normalize(mat3(modelMatrix)*normal);vec4 q=modelMatrix*vec4(position,1.);p=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',fragmentShader:'varying vec2 u;varying vec3 n,p;uniform sampler2D w;uniform float s,o;uniform vec3 sonne;void main(){float a=texture2D(w,vec2(u.x+s,u.y)).r,b=texture2D(w,vec2(u.x+s+.004,u.y+.004)).r,d=max(dot(n,sonne),0.),r=max(dot(n,normalize(cameraPosition-p)),0.);gl_FragColor=vec4(mix(vec3(.72,.82,.92),vec3(1.),clamp(.55+d*.5+(a-b)*2.2,0.,1.)),a*o*smoothstep(.0,.35,r)*.9);}'}),wolken=new THREE.Mesh(new THREE.SphereGeometry(R*1.012,96,64),wm);wolken.visible=false;g.add(wolken);
  new THREE.TextureLoader().load('assets/erde/wolken.webp',x=>{x.wrapS=THREE.RepeatWrapping;wm.uniforms.w.value=x;wolken.visible=true});const kugel=g.children[0];
  // Bruecken zwischen den Orten, dazu ein Lichtpunkt, der sie abfaehrt
  const reihe=['sylt','hamburg','danzig','salzburg','venedig','rom','florenz','pisa','genua','paris'].map(i=>ziele.find(z=>z.id===i)).filter(Boolean),B=reihe.map((a,i)=>{const b=reihe[(i+1)%reihe.length],m=bogen([a.lon,a.lat],[b.lon,b.lat]);m.material.opacity=.8;g.add(m);return m});
  const licht=new THREE.Mesh(new THREE.SphereGeometry(.018,16,12),new THREE.MeshBasicMaterial({color:'#ffffff'}));g.add(licht);
  // Das kleine Flugzeug aus Blender fliegt die Strecken ab
  const flieger=new THREE.Group();flieger.visible=false;g.add(flieger);if(!ruhig)orte().then(O=>{const m=new THREE.MeshLambertMaterial({vertexColors:true});flieger.add(new THREE.Mesh(O.flugzeug,m),new THREE.Mesh(O.fluegel,m));sz.add(new THREE.HemisphereLight('#fff','#b9d3e2',2.6));flieger.visible=true;licht.visible=false}).catch(()=>{});const va=new THREE.Vector3(),vo=new THREE.Vector3(),vs=new THREE.Vector3(),mx=new THREE.Matrix4();
  let lon=-30,lat=22,zl=10,zb=47,dist=27,zd=9.6,zieht=0,bx,by,wahl=null,sicht=true,vl=0,vb=0;const NAH=6.35;
  const waehle=z=>{wahl=z;zl=z.lon+Math.round((lon-z.lon)/360)*360;zb=z.lat;zd=6.9;vl=vb=0;ziele.forEach(x=>x.k.setAttribute('aria-pressed',x===z));document.querySelectorAll('.ziel-karte').forEach(k=>k.hidden=k.dataset.fuer!==z.id);document.querySelector('.globus-hinweis').hidden=true};
  ziele.forEach(z=>z.k.addEventListener('click',()=>waehle(z)));
  const zeiger=new Map();let spanne=0,weg=0;const v=new THREE.Vector3(),v2=new THREE.Vector3();
  lw.addEventListener('pointerdown',e=>{lw.setPointerCapture(e.pointerId);zeiger.set(e.pointerId,[e.clientX,e.clientY]);bx=e.clientX;by=e.clientY;zieht=1;weg=0;spanne=0;vl=vb=0});
  lw.addEventListener('pointermove',e=>{if(!zeiger.has(e.pointerId))return;zeiger.set(e.pointerId,[e.clientX,e.clientY]);if(zeiger.size===2){const[a,b]=[...zeiger.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(spanne)zd=Math.min(19,Math.max(NAH,zd*spanne/d));spanne=d;weg=99;return}
    const f=.022*(dist-R);vl=-(e.clientX-bx)*f;vb=(e.clientY-by)*f;zl+=vl;zb=Math.max(-70,Math.min(80,zb+vb));weg+=Math.abs(e.clientX-bx)+Math.abs(e.clientY-by);bx=e.clientX;by=e.clientY});
  const los=e=>{zeiger.delete(e.pointerId);zieht=zeiger.size;if(weg<7&&e.type==='pointerup'){vl=vb=0;const b=lw.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let best=null,bd=36;ziele.forEach(z=>{if(!z.vorn)return;const kl=z.s.classList.contains('klein'),d=Math.min(Math.hypot(z.x-x,z.y-y)+(kl?0:6),kl?99:Math.hypot(z.x+z.px-x,z.y+z.py+8-y));if(d<bd){bd=d;best=z}});best&&waehle(best)}};
  lw.addEventListener('pointerup',los);lw.addEventListener('pointercancel',los);
  el.querySelectorAll('[data-zoom]').forEach(b=>b.addEventListener('click',()=>{zd=Math.min(19,Math.max(NAH,R+(zd-R)*(b.dataset.zoom==='+'?.62:1.6)))}));
  let W=0,H=0;const mass=()=>{W=lw.clientWidth;H=lw.clientHeight;r.setSize(W,H,false);kam.aspect=W/H;if(innerWidth>860)kam.setViewOffset(W,H,-W*.14,-H*.05,W,H);else kam.setViewOffset(W,H,0,-H*.125,W,H);kam.updateProjectionMatrix()};mass();addEventListener('resize',mass);
  new IntersectionObserver(e=>{sicht=e.at(-1).isIntersecting;sicht&&requestAnimationFrame(bild)}).observe(el);
  // Wohin das Foto neben seinem Ort rueckt, damit sich nichts ueberdeckt
  const ORT={sylt:[-78,-52],hamburg:[-112,22],danzig:[70,-26],paris:[-84,14],salzburg:[88,-26],venedig:[112,16],florenz:[128,82],genua:[-98,44],pisa:[-66,112],rom:[28,108]};
  const sch=el.querySelector('.globus-schilder');ziele.forEach(z=>{z.s=document.createElement('span');const[ox,oy]=ORT[z.id]||[0,-50];z.ox=ox;z.oy=oy;z.g=document.createElement('i');z.u=document.createElement('u');z.i=new Image(58,58);z.i.alt='';z.i.src=z.k.dataset.bild;z.b=document.createElement('b');z.b.textContent=z.k.dataset.name;z.g.append(z.i,z.b);z.s.append(z.u,z.g);sch.append(z.s)});
  let l0=performance.now(),T=0;
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=Math.max(0,Math.min(.05,(t-l0)/1000));l0=t;T+=dt;
    if(!zieht&&!ruhig){zl+=vl;zb=Math.max(-70,Math.min(80,zb+vb));vl*=.93;vb*=.93}
    const f=ruhig?1:1-Math.exp(-dt*2.8);lon+=(zl-lon)*f;lat+=(zb-lat)*f;dist+=((W/H<.8?R+(zd-R)*1.35:zd)-dist)*f;
    const nah=Math.min(1,Math.max(0,(12-dist)/5));kam.position.copy(pos(lon,Math.max(-80,lat-nah*11),dist));kam.lookAt(v.copy(pos(lon,lat,R*nah)));
    sonne.copy(pos(lon-44,Math.min(60,lat*.4+12),1)).normalize();
    if(!ruhig){const u=T*.16,i=Math.floor(u)%B.length,p=u%1,k=p*p*(3-2*p),c=B[i].userData.c;c.getPointAt(k,licht.position);c.getTangentAt(k,va);vo.copy(licht.position).normalize();vs.crossVectors(va,vo).normalize();vo.crossVectors(vs,va);mx.makeBasis(va,vo,vs);flieger.quaternion.setFromRotationMatrix(mx);flieger.position.copy(licht.position).addScaledVector(vo,.03);flieger.scale.setScalar(Math.min(.13,(dist-R)*.022)*Math.min(1,p*9,(1-p)*9)+.0001);wo.value=-T*.0011}wm.uniforms.o.value+=((1-nah*.86)-wm.uniforms.o.value)*.04;licht.scale.setScalar(Math.min(1.6,(dist-R)/3));
    const m=W<700?.74:1;ziele.forEach(z=>{v.copy(z.n).multiplyScalar(R);z.vorn=v2.copy(kam.position).sub(v).dot(z.n)>.15;v.project(kam);z.x=(v.x+1)/2*W;z.y=(1-v.y)/2*H;
      z.s.style.transform=`translate(${z.x}px,${z.y}px)`;z.s.style.opacity=z.vorn&&z.y>70?1:0;z.s.className=(z===wahl?'an ':'')+(dist<13||z===wahl?'':'klein');if(z.m!==m){z.m=m;z.px=z.ox*m;z.py=z.oy*m;z.g.style.transform=`translate(${z.px}px,${z.py}px)`;z.u.style.width=Math.hypot(z.px,z.py)+'px';z.u.style.transform=`rotate(${Math.atan2(z.py,z.px)}rad)`}});
    r.render(sz,kam)}
  el.classList.add('bereit');requestAnimationFrame(bild);const z=ziele.find(x=>x.id===location.hash.slice(1));if(z)waehle(z);
}
const el=document.querySelector('.globus');if(el)start(el).catch(f=>{console.warn('Globus nicht verfuegbar',f);el.classList.add('ohne3d')});
