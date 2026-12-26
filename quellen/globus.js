// Drehbarer Globus mit echten Kuesten, Reisezielen und Flugrouten.
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
const R=5,ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches;
const pos=(lon,lat,r=R)=>{const p=(90-lat)*Math.PI/180,t=(lon+180)*Math.PI/180;return new THREE.Vector3(-r*Math.sin(p)*Math.cos(t),r*Math.cos(p),r*Math.sin(p)*Math.sin(t))};
async function start(el){
  const lw=el.querySelector('canvas'),kn=[...document.querySelectorAll('[data-lon]')],ziele=kn.map(k=>({id:k.dataset.ziel,lon:+k.dataset.lon,lat:+k.dataset.lat,k}));
  const r=new THREE.WebGLRenderer({canvas:lw,antialias:true,alpha:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFShadowMap;
  const sz=new THREE.Scene(),kam=new THREE.PerspectiveCamera(32,1,.1,60),welt=new THREE.Group();sz.add(welt);
  sz.add(new THREE.HemisphereLight('#ffffff','#9fc6dc',1.55));const so=new THREE.DirectionalLight('#fff0d2',2.1);so.position.set(-4,6,9);so.castShadow=true;so.shadow.mapSize.set(2048,2048);Object.assign(so.shadow.camera,{left:-3,right:3,top:3,bottom:-3,near:1,far:20});so.shadow.bias=-.0008;so.shadow.normalBias=.01;sz.add(so);
  const tl=new THREE.TextureLoader(),[t1,t2,g]=await Promise.all([tl.loadAsync(el.dataset.welt),tl.loadAsync(el.dataset.europa),(()=>{const l=new GLTFLoader();l.setMeshoptDecoder(MeshoptDecoder);return l.loadAsync(el.dataset.symbole)})()]);
  for(const t of[t1,t2]){t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=r.capabilities.getMaxAnisotropy()}
  const m=x=>new THREE.MeshStandardMaterial({map:x,roughness:.8}),ku=new THREE.Mesh(new THREE.SphereGeometry(R,128,64),m(t1));ku.receiveShadow=true;welt.add(ku);
  const D=Math.PI/180,eu=new THREE.Mesh(new THREE.SphereGeometry(R+.004,96,64,(180-14)*D,44*D,(90-61)*D,28*D),Object.assign(m(t2),{transparent:true}));eu.receiveShadow=true;welt.add(eu);
  const at=new THREE.Mesh(new THREE.SphereGeometry(R*1.09,64,32),new THREE.ShaderMaterial({transparent:true,side:THREE.BackSide,depthWrite:false,vertexShader:'varying vec3 n;void main(){n=normalize(normalMatrix*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 n;void main(){float i=pow(max(0.,-n.z)*1.9,2.4);gl_FragColor=vec4(1.,1.,1.,clamp(i,0.,.75));}'}));sz.add(at);
  const hoch=new THREE.Vector3(0,1,0),marken=[];
  ziele.forEach(z=>{const o=g.scene.getObjectByName(z.id);if(!o)return;const b=new THREE.Box3().setFromObject(o),gr=b.getSize(new THREE.Vector3()),k=.21/Math.max(gr.y,gr.x*.8),h=new THREE.Group(),c=o.clone();c.position.set(0,0,0);c.scale.setScalar(k);h.add(c);const s=new THREE.Mesh(new THREE.CylinderGeometry(.075,.082,.016,28),new THREE.MeshStandardMaterial({color:'#fffaf0',roughness:.7}));s.position.y=.008;h.add(s);
    h.position.copy(pos(z.lon,z.lat));const n=h.position.clone().normalize();h.quaternion.setFromUnitVectors(hoch,n);const ost=new THREE.Vector3(0,1,0).cross(n).normalize(),loc=ost.clone().applyQuaternion(h.quaternion.clone().invert());h.rotateY(Math.atan2(-loc.z,loc.x));
    h.traverse(x=>{if(x.isMesh){x.castShadow=true;x.receiveShadow=true;if(/glow/.test(x.material.name)){x.material=x.material.clone();x.material.emissiveIntensity=.1}x.userData.z=z}});welt.add(h);z.h=h;z.n=n;marken.push(h)});
  // Route und Flieger
  const reihe=['sylt','hamburg','paris','genua','pisa','florenz','rom','venedig','salzburg'].map(i=>ziele.find(z=>z.id===i)).filter(z=>z&&z.n),kurven=[];
  reihe.forEach((a,i)=>{const b=reihe[(i+1)%reihe.length],w=a.n.angleTo(b.n),p=[];for(let k=0;k<=24;k++){const t=k/24;p.push(a.n.clone().multiplyScalar(Math.sin((1-t)*w)).add(b.n.clone().multiplyScalar(Math.sin(t*w))).divideScalar(Math.sin(w)).multiplyScalar(R+.06+Math.sin(Math.PI*t)*(.1+w*1.1)))}const c=new THREE.CatmullRomCurve3(p);kurven.push(c);
    const L=c.getLength(),n=Math.round(L/.06),im=new THREE.InstancedMesh(new THREE.SphereGeometry(.0085,8,6),new THREE.MeshBasicMaterial({color:'#e2573f'}),n),M=new THREE.Matrix4();for(let k=0;k<n;k++){const q=c.getPointAt((k+.5)/n);M.makeTranslation(q.x,q.y,q.z);im.setMatrixAt(k,M)}welt.add(im)});
  const fg=new THREE.Group(),fl=g.scene.getObjectByName('flieger').clone();fl.position.set(0,0,0);fl.rotation.set(0,-Math.PI/2,0);fl.scale.setScalar(.06);fg.add(fl);fl.traverse(x=>x.castShadow=true);welt.add(fg);
  let lon=9,lat=20,zl=9.5,zb=47,dist=26,zd=12.4,zieht=0,bx,by,wahl=null,ruhe=0,sicht=true,vl=0,vb=0;
  const waehle=(z,sp=true)=>{wahl=z;zl=z.lon+Math.round((lon-z.lon)/360)*360;zb=z.lat-3;zd=7.5;ziele.forEach(x=>x.k.setAttribute('aria-pressed',x===z));document.querySelectorAll('.ziel-karte').forEach(k=>k.hidden=k.dataset.fuer!==z.id);document.querySelector('.globus-hinweis').hidden=true};
  ziele.forEach(z=>z.k.addEventListener('click',()=>waehle(z)));
  const zeiger=new Map();let spanne=0,weg=0;
  lw.addEventListener('pointerdown',e=>{lw.setPointerCapture(e.pointerId);zeiger.set(e.pointerId,[e.clientX,e.clientY]);bx=e.clientX;by=e.clientY;zieht=1;weg=0;spanne=0});
  lw.addEventListener('pointermove',e=>{if(!zeiger.has(e.pointerId))return;zeiger.set(e.pointerId,[e.clientX,e.clientY]);if(zeiger.size===2){const[a,b]=[...zeiger.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(spanne)zd=Math.min(19,Math.max(7.2,zd*spanne/d));spanne=d;return}
    const f=.021*(dist-R);vl=-(e.clientX-bx)*f;vb=(e.clientY-by)*f;zl+=vl;zb=Math.max(-70,Math.min(80,zb+vb));weg+=Math.abs(e.clientX-bx)+Math.abs(e.clientY-by);bx=e.clientX;by=e.clientY});
  const los=e=>{zeiger.delete(e.pointerId);zieht=zeiger.size;if(weg<7&&e.type==='pointerup'){const b=lw.getBoundingClientRect(),rc=new THREE.Raycaster();rc.setFromCamera(new THREE.Vector2((e.clientX-b.left)/b.width*2-1,1-(e.clientY-b.top)/b.height*2),kam);const h=rc.intersectObjects([ku,...marken],true)[0];if(h&&h.object.userData.z)waehle(h.object.userData.z);else if(h){let best=null,bd=.32;const p=welt.worldToLocal(h.point.clone());marken.forEach((q,i)=>{const d=q.position.distanceTo(p);if(d<bd){bd=d;best=ziele.find(z=>z.h===q)}});best&&waehle(best)}}};
  lw.addEventListener('pointerup',los);lw.addEventListener('pointercancel',los);
  el.querySelectorAll('[data-zoom]').forEach(b=>b.addEventListener('click',()=>{zd=Math.min(19,Math.max(7.2,zd*(b.dataset.zoom==='+'?.78:1.28)))}));
  let W=0,H=0;const mass=()=>{W=lw.clientWidth;H=lw.clientHeight;r.setSize(W,H,false);kam.aspect=W/H;if(innerWidth>860)kam.setViewOffset(W,H,-W*.13,-H*.03,W,H);else kam.clearViewOffset();kam.updateProjectionMatrix()};mass();addEventListener('resize',mass);
  new IntersectionObserver(e=>{sicht=e[0].isIntersecting;sicht&&requestAnimationFrame(bild)}).observe(el);
  const v=new THREE.Vector3(),v2=new THREE.Vector3(),mt=new THREE.Matrix4();let l0=performance.now(),T=0;const sch=el.querySelector('.globus-schilder');ziele.forEach(z=>{if(!z.h)return;z.s=document.createElement('span');z.s.textContent=z.k.dataset.name;sch.append(z.s)});
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=Math.max(0,Math.min(.05,(t-l0)/1000));l0=t;T+=dt;
    const f=ruhig?1:1-Math.exp(-dt*3.2);lon+=(zl-lon)*f;lat+=(zb-lat)*f;dist+=((W/H<.8?zd*1.28:zd)-dist)*f;
    const sicht_=pos(lon,Math.max(-85,lat-Math.min(17,(19-dist)*1.7)),dist);kam.position.copy(sicht_);kam.up.set(0,1,0);v.copy(pos(lon,lat,R*Math.min(1,Math.max(0,(15-dist)/2.6))));kam.lookAt(v);
    const c=pos(lon-38,lat+22,12);so.position.copy(c);so.target.position.copy(pos(lon,lat,R));so.target.updateMatrixWorld();
    if(kurven.length&&!ruhig){const u=T*.16,i=Math.floor(u)%kurven.length,p=u%1,e=p*p*(3-2*p),c=kurven[i];c.getPointAt(e,fg.position);c.getTangentAt(e,v);v2.copy(fg.position).normalize();v.addScaledVector(v2,-v.dot(v2)).normalize();mt.lookAt(v2.set(0,0,0),v.clone().negate(),fg.position.clone().normalize());fg.quaternion.setFromRotationMatrix(mt)}
    const g=Math.min(1.7,Math.max(.62,dist/10)),belegt=[];
    [...ziele].sort((a,b)=>(b===wahl)-(a===wahl)).forEach(z=>{if(!z.h)return;const s=g*(z===wahl?1.3:1);z.h.scale.setScalar(z.h.scale.x+(s-z.h.scale.x)*Math.min(1,dt*6));v.copy(z.n).multiplyScalar(R);const vorn=v2.copy(kam.position).sub(v).dot(z.n)>.4;v.project(kam);const x=(v.x+1)/2*W,y=(1-v.y)/2*H,w=z.k.dataset.name.length*4.6+12;
      const frei=!belegt.some(q=>Math.abs(q[0]-x)<q[2]+w&&Math.abs(q[1]-y)<30),an=vorn&&frei&&dist<15;if(an)belegt.push([x,y,w]);z.s.style.transform=`translate(${x}px,${y}px) translate(-50%,10px)`;z.s.style.opacity=an?1:0;z.s.className=z===wahl?'an':''});
    r.render(sz,kam)}
  el.classList.add('bereit');requestAnimationFrame(bild);const h=location.hash.slice(1),z=ziele.find(x=>x.id===h);if(z)waehle(z);
}
const el=document.querySelector('.globus');if(el)start(el).catch(f=>{console.warn('Globus nicht verfuegbar',f);el.classList.add('ohne3d')});
