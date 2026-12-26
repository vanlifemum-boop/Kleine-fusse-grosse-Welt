// Realistische Erde: Tag, Nachtlichter, Atmosphaere. Texturen: NASA Blue Marble / Black Marble (gemeinfrei), Kuesten Natural Earth.
import * as THREE from 'three';
export const R=5,KLEIN=matchMedia('(max-width:860px)').matches;
export const pos=(lon,lat,r=R)=>{const p=(90-lat)*Math.PI/180,t=(lon+180)*Math.PI/180;return new THREE.Vector3(-r*Math.sin(p)*Math.cos(t),r*Math.cos(p),r*Math.sin(p)*Math.sin(t))};
export async function erde(r,pfad='assets/erde/'){
  const m_=KLEIN?'-mittel':'',lade=async n=>{let t;try{const b=await createImageBitmap(await(await fetch(pfad+n)).blob(),{imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'});t=new THREE.Texture(b);t.flipY=false;t.needsUpdate=true}catch(f){t=await new THREE.TextureLoader().loadAsync(pfad+n)}t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=Math.min(KLEIN?8:16,r.capabilities.getMaxAnisotropy());return t};
  // Erst eine kleine Karte, damit sofort etwas da ist. Die scharfen Karten kommen gleich danach.
  const punkt=(...c)=>{const x=new THREE.DataTexture(new Uint8Array(c),1,1);x.needsUpdate=true;return x},tag=await lade('erde-tag-klein.webp'),leer=punkt(0,0,0,0),nacht=punkt(0,0,0,255);
  const g=new THREE.Group(),sonne=new THREE.Vector3(0,0,1),tages={value:1},comic={value:0};
  const m=new THREE.ShaderMaterial({uniforms:{tag:{value:tag},nacht:{value:nacht},eu:{value:leer},ceu:{value:leer},com:{value:leer},comic:comic,sonne:{value:sonne},hellt:tages},
    vertexShader:'varying vec2 u;varying vec3 n,w;void main(){u=uv;n=normalize(mat3(modelMatrix)*normal);vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader:`varying vec2 u;varying vec3 n,w;uniform sampler2D tag,nacht,eu,com,ceu;uniform vec3 sonne;uniform float hellt,comic;
      void main(){vec3 N=normalize(n),V=normalize(cameraPosition-w);vec3 c=texture2D(tag,u).rgb;vec2 q=vec2((u.x*360.-180.+16.)/48.,(u.y*180.-90.-32.)/30.);vec4 e=texture2D(eu,clamp(q,0.,1.));float in_=step(0.,q.x)*step(q.x,1.)*step(0.,q.y)*step(q.y,1.);vec4 ce=texture2D(ceu,clamp(q,0.,1.));vec3 z=mix(texture2D(com,u).rgb,ce.rgb,ce.a*in_);c=mix(c,e.rgb,e.a*in_);
      float d=dot(N,sonne),hell=mix(smoothstep(-.14,.3,d),1.,hellt),f=1.-max(dot(N,V),0.);
      float meer=smoothstep(.0,.09,c.b-c.r);vec3 o=c*(hell*mix(.32+1.5*max(d,0.),.66+.46*max(d,0.),hellt));o+=vec3(1.,.9,.72)*meer*pow(max(dot(reflect(-sonne,N),V),0.),26.)*.32*hell;
      float kante=N.y*.75+N.x*.45+.05*sin(N.x*23.)+.035*sin(N.z*41.)-(1.15-2.3*comic),gem=smoothstep(-.012,.012,kante);vec3 zo=z*(hell*mix(.5+.7*max(d,0.),.93+.17*max(d,0.),hellt))*1.04;o=mix(o,zo,gem);o=mix(o,vec3(.06,.14,.24),smoothstep(.035,.012,abs(kante))*step(.002,comic)*step(comic,.998)*.85);c=mix(c,z*.3,gem);o=mix(o,o*mix(vec3(.42,.5,.72),vec3(1.),hell),gem);
      vec3 l=texture2D(nacht,u).rgb;l*=smoothstep(.006,.05,l.r)*smoothstep(-.012,.008,l.r-l.b)*1.5;o+=pow(max(l-vec3(.012),0.),vec3(.92))*vec3(2.9,2.1,1.2)*(1.-hell);o+=(c*vec3(.22,.36,.6)+vec3(.004,.02,.06))*(1.-hell);
      o=mix(o,mix(vec3(.22,.5,.95)*(.12+hell),vec3(.62,.86,1.),hellt),pow(f,2.6)*mix(.62,.8,hellt));gl_FragColor=vec4(o,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`});
  g.add(new THREE.Mesh(new THREE.SphereGeometry(R,KLEIN?128:192,KLEIN?80:128),m));
  g.add(new THREE.Mesh(new THREE.SphereGeometry(R*1.045,96,64),new THREE.ShaderMaterial({uniforms:{sonne:{value:sonne}},transparent:true,side:THREE.BackSide,depthWrite:false,blending:THREE.AdditiveBlending,
    vertexShader:'varying vec3 n,w;void main(){n=normalize(mat3(modelMatrix)*normal);vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader:'varying vec3 n,w;uniform vec3 sonne;void main(){vec3 N=normalize(n),V=normalize(cameraPosition-w);float i=clamp(-dot(N,V)*3.1,0.,1.);i=i*i*i;float d=smoothstep(-.35,.45,dot(N,sonne));gl_FragColor=vec4(vec3(.22,.52,1.)*i*(.12+d),i);}'})));
  const a=new Float32Array(5400),z=i=>{const x=Math.sin(i*127.1)*43758.5453;return x-Math.floor(x)};for(let i=0;i<1800;i++){const t=z(i+1)*6.2832,h=z(i+3000)*2-1,s=Math.sqrt(1-h*h);a.set([s*Math.cos(t)*70,h*70,s*Math.sin(t)*70],i*3)}
  const sg=new THREE.BufferGeometry();sg.setAttribute('position',new THREE.BufferAttribute(a,3));const sterne=new THREE.Points(sg,new THREE.PointsMaterial({color:'#ffffff',size:1.6,sizeAttenuation:false,transparent:true,opacity:0}));g.add(sterne);
  // Texturen nacheinander nachreichen, jede wird vor dem Zeigen hochgeladen
  const setz=(k,n)=>lade(n).then(x=>{r.initTexture(x);m.uniforms[k].value=x}).catch(()=>{});
  const scharf=()=>setz('tag',KLEIN?'erde-tag-mittel.webp':'erde-tag.webp').then(()=>setz('eu','erde-europa.webp')),malerei=()=>Promise.all([setz('com',`comic${m_}.webp`),setz('ceu',`comic-europa${m_}.webp`)]);
  return{g,sonne,tages,sterne,comic,scharf,malerei};
}
// Heller Lichtsaum fuer Seiten, auf denen der Himmel hinter der Kugel durchscheint
export function dunst(g){const m=g.children[1].material;m.blending=THREE.NormalBlending;m.fragmentShader='varying vec3 n,w;void main(){float i=clamp(-dot(normalize(n),normalize(cameraPosition-w))*3.1,0.,1.);gl_FragColor=vec4(1.,1.,1.,i*i*.75);}';m.needsUpdate=true}
// Goldener Bogen zwischen zwei Orten, der sich zeichnen laesst
export function bogen(a,b,hoch=1){const A=pos(...a,1),B=pos(...b,1),w=Math.max(.001,A.angleTo(B)),p=[];for(let i=0;i<=40;i++){const t=i/40;p.push(A.clone().multiplyScalar(Math.sin((1-t)*w)).add(B.clone().multiplyScalar(Math.sin(t*w))).divideScalar(Math.sin(w)).multiplyScalar(R+.008+Math.sin(Math.PI*t)*w*.55*hoch))}
  const c=new THREE.CatmullRomCurve3(p),m=new THREE.Mesh(new THREE.TubeGeometry(c,90,.006,8),new THREE.MeshBasicMaterial({color:'#ff5a45',transparent:true}));m.userData={c,n:m.geometry.index.count};return m}

// Wolkenschleier, der langsam um die Erde zieht. dichte.value 0 bis 1, lauf.value verschiebt ihn
export function wolken(g,sonne){const lauf={value:0},dichte={value:0},m=new THREE.ShaderMaterial({uniforms:{w:{value:null},s:lauf,o:dichte,sonne:{value:sonne}},transparent:true,depthWrite:false,vertexShader:'varying vec2 u;varying vec3 n,p;void main(){u=uv;n=normalize(mat3(modelMatrix)*normal);vec4 q=modelMatrix*vec4(position,1.);p=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',fragmentShader:'varying vec2 u;varying vec3 n,p;uniform sampler2D w;uniform float s,o;uniform vec3 sonne;void main(){float a=texture2D(w,vec2(u.x+s,u.y)).r,b=texture2D(w,vec2(u.x+s+.004,u.y+.004)).r,d=max(dot(n,sonne),0.),r=max(dot(n,normalize(cameraPosition-p)),0.);gl_FragColor=vec4(mix(vec3(.72,.82,.92),vec3(1.),clamp(.55+d*.5+(a-b)*2.2,0.,1.)),a*o*smoothstep(.0,.35,r)*.9);}'}),k=new THREE.Mesh(new THREE.SphereGeometry(R*1.012,96,64),m);k.visible=false;g.add(k);
  new THREE.TextureLoader().load('assets/erde/wolken.webp',x=>{x.wrapS=THREE.RepeatWrapping;m.uniforms.w.value=x;k.visible=true});return{lauf,dichte,k}}
// Viele kleine Ortspunkte mit Namen. L: [Name,Laenge,Breite]. Namen erscheinen nur, wo Platz ist
export function punkte(g,L,farbe='#ffc83d'){
  const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d');x.beginPath();x.arc(32,32,29,0,7);x.fillStyle='#fff';x.fill();x.beginPath();x.arc(32,32,19,0,7);x.fillStyle=farbe;x.fill();x.lineWidth=4;x.strokeStyle='#143a57';x.beginPath();x.arc(32,32,29,0,7);x.stroke();
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const P=L.map(l=>pos(l[1],l[2],R*1.0015)),G=new THREE.BufferGeometry().setFromPoints(P),m=new THREE.PointsMaterial({map:t,size:11,sizeAttenuation:false,transparent:true,depthWrite:false,alphaTest:.05}),o=new THREE.Points(G,m);o.renderOrder=3;g.add(o);
  const S=L.map((l,i)=>{const k=document.createElement('canvas'),q=k.getContext('2d'),F='600 40px Hanken,"Segoe UI",sans-serif';q.font=F;const b=Math.ceil(q.measureText(l[0]).width)+28;k.width=b;k.height=58;q.font=F;q.textBaseline='middle';q.lineJoin='round';q.lineWidth=11;q.strokeStyle='#fff';q.strokeText(l[0],14,30);q.fillStyle='#143a57';q.fillText(l[0],14,30);const e=new THREE.CanvasTexture(k);e.colorSpace=THREE.SRGBColorSpace;e.generateMipmaps=false;e.minFilter=THREE.LinearFilter;const s=new THREE.Sprite(new THREE.SpriteMaterial({map:e,transparent:true,depthTest:false,sizeAttenuation:false,opacity:0}));s.position.copy(P[i]);s.center.set(-.02,.5);s.renderOrder=4;s.userData={b:b/58,n:P[i].clone().normalize(),a:0};g.add(s);return s});
  const v=new THREE.Vector3(),d=new THREE.Vector3();
  // zu: belegte Kaesten [x0,y0,x1,y1] in Bildpunkten. staerke 0 bis 1 blendet alle Namen
  return{o,S,P,stell(kam,W,H,dpr,gr,schrift,staerke,zu=[],vor=-1){m.size=gr*dpr;const bel=zu.slice(),e=2*Math.tan(kam.fov*Math.PI/360)*schrift/H;let ruhig=true;const reihe=S.map((_,i)=>i);if(vor>0)reihe.unshift(vor);reihe.forEach((i,nr)=>{if(nr&&i===vor)return;const s=S[i];v.copy(P[i]);const vorn=d.copy(kam.position).sub(v).dot(s.userData.n)>.25;v.project(kam);const X=(v.x+1)/2*W,Y=(1-v.y)/2*H,B=s.userData.b*schrift;let z=vorn&&staerke>.02&&X>4&&X+B<W&&Y>70&&Y<H-10?1:0;const k=[X-gr*.5,Y-schrift*.5,X+B+4,Y+schrift*.5];if(z&&bel.some(q=>k[0]<q[2]&&k[2]>q[0]&&k[1]<q[3]&&k[3]>q[1]))z=0;if(z)bel.push(k);z*=staerke;const u=s.userData;if(Math.abs(z-u.a)>.01){u.a+=(z-u.a)*.22;ruhig=false}else u.a=z;s.material.opacity=u.a;s.visible=u.a>.01;s.center.x=-gr*.62/B;s.scale.set(e*s.userData.b,e,1)});return ruhig}}}
