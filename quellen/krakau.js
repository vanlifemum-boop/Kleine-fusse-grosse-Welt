// Krakau: Foto -> Tuschezeichnung -> Farbe -> begehbare gezeichnete Welt. Gesteuert vom Scrollen.
import * as THREE from 'three';
const el=document.querySelector('.krk'),ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches,PF='assets/krakau/';
const kl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),st=(a,b,x)=>{x=kl((x-a)/(b-a));return x*x*(3-2*x)};
async function start(){
  const b=el.querySelector('.krk-buehne'),lw=el.querySelector('canvas'),S=[...el.querySelectorAll('.krk-text')],N=S.length;
  const r=new THREE.WebGLRenderer({canvas:lw,antialias:true});r.outputColorSpace=THREE.LinearSRGBColorSpace;r.autoClear=false;r.setPixelRatio(Math.min(devicePixelRatio,2));
  const tl=new THREE.TextureLoader(),lade=async(n,mip)=>{const t=await tl.loadAsync(PF+n+'.webp');t.anisotropy=8;if(!mip){t.generateMipmaps=false;t.minFilter=THREE.LinearFilter}return t};
  const [foto,fotoH,bunt,buntH,eb,hallen,kirche,turm,haus,kutsche,dackel,taube,blumen,brezel,laterne,ballon,wolke,baum]=await Promise.all(['foto','foto-hinten','bunt','bunt-hinten','ebenen'].map(n=>lade(n)).concat(['tuchhallen','marienkirche','rathausturm','haeuser','kutsche','dackel','taube','blumen','obwarzanek','laterne','ballon','wolke','baum'].map(n=>lade(n,1))));
  // ---- Buehne 1: das Foto in drei Ebenen
  const U={foto:{value:foto},fotoH:{value:fotoH},bunt:{value:bunt},buntH:{value:buntH},eb:{value:eb},mitte:{value:new THREE.Vector2()},sicht:{value:new THREE.Vector2(1,1)},maus:{value:new THREE.Vector2()},tinte:{value:0},farbe:{value:0},raus:{value:0},iris:{value:0},ort:{value:new THREE.Vector2()},asp:{value:1},br:{value:1}};
  const ebene=art=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:{...U,art:{value:art}},transparent:true,depthTest:false,depthWrite:false,vertexShader:'varying vec2 s;void main(){s=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`varying vec2 s;uniform sampler2D foto,fotoH,bunt,buntH,eb;uniform vec2 mitte,sicht,maus,ort;uniform float br,tinte,farbe,raus,iris,asp,art;
    float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    float fb(vec2 p){return n(p)*.55+n(p*2.3)*.28+n(p*5.1)*.17;}
    void main(){float rx=s.x-br+(br<.999?(fb(vec2(s.y*9.,2.))-.5)*.02:-1.);vec2 u=mitte+(vec2(s.x/br,s.y)-.5)*sicht,q=u;float k=1.;if(rx>0.&&art>.5)discard;
      vec2 e=(s-ort)*vec2(asp,1.);float d=length(e)+(fb(e*7.)-.5)*.09*step(.001,iris);if(iris>0.&&d<iris)discard;
      if(art>1.5){vec2 c=vec2(.42,.1);q=(u-c)/(1.+raus*.9)+c-maus*.011+vec2(raus*.62,raus*.2);}else q=u+maus*.006*(art<.5?1.6:1.);
      if(q.x<0.||q.x>1.||q.y<0.||q.y>1.){if(art>1.5)discard;q=clamp(q,0.,1.);}
      vec4 E=texture2D(eb,q),B=art>1.5?texture2D(bunt,q):texture2D(buntH,q);vec3 F=(art>1.5?texture2D(foto,q):texture2D(fotoH,q)).rgb;if(art>1.5)k=smoothstep(.12,.7,E.g);
      float ink=art>1.5?E.r:E.b;vec3 P=mix(vec3(.08,.08,.13),vec3(1.,.992,.965),smoothstep(.25,.7,ink));
      float w=fb(u*vec2(8.,6.)),a=u.x*.75+(1.-u.y)*.35+(w-.5)*.34,A=smoothstep(0.,.035,tinte*1.55-.22-a);
      vec2 z=(u-vec2(.56,.36))*vec2(1.333,1.);float c=length(z)+(w-.5)*.42,C=smoothstep(0.,.03,farbe*1.55-.2-c);
      float al=1.;vec3 o=mix(F,P,A);
      if(art<.5){vec3 sky=mix(vec3(.72,.92,1.),vec3(.25,.68,.95),smoothstep(.55,1.05,u.y));o=mix(o,sky,C);}
      else{if(art<1.5)al=mix(1.,B.a,C);o=mix(o,B.rgb,C);}
      float ra=smoothstep(.0,.02,tinte*1.55-.22-a+.02)*(1.-smoothstep(.02,.045,tinte*1.55-.22-a+.02))*step(.001,tinte)*step(tinte,.999);o=mix(o,vec3(.08,.08,.13),ra*.9);
      float rc=smoothstep(0.,.03,farbe*1.55-.2-c+.05)*(1.-C)*step(.001,farbe);vec3 bu=.5+.5*cos(6.283*(atan(z.y,z.x)*.32+vec3(.0,.33,.67)));o=mix(o,mix(bu,vec3(1.),.3),rc*(.35+.65*ink));if(art<1.5&&art>.5)al=max(al,rc);
      if(art<.5&&rx>0.){o=vec3(.749,.902,.973);}float wr=smoothstep(-.011,-.0095,rx);if(art>.5&&rx<=0.){o=mix(o,vec3(1.),wr);al=max(al,wr);k=max(k,wr);}
      float ir=(1.-smoothstep(iris+.012,iris+.022,d))*step(.001,iris);o=mix(o,vec3(.1,.11,.2),ir);al=max(al*k,ir*k);
      gl_FragColor=vec4(o,al);}`}));m.frustumCulled=false;m.renderOrder=art*10;return m};
  const fs=new THREE.Scene(),fk=new THREE.OrthographicCamera(-1,1,1,-1,-1,1);[0,1,2].forEach(i=>fs.add(ebene(i)));
  const bogenblatt=(t,sp,ze)=>{const c=t.clone();c.repeat.set(1/sp,1/ze);c.setze=i=>c.offset.set((i%sp)/sp,1-(Math.floor(i/sp)+1)/ze);c.needsUpdate=true;return c};
  const flug=[];const sprite=(t,o)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:t,transparent:true,depthTest:false,side:THREE.DoubleSide}));m.renderOrder=o.vorn?25:o.r||5;m.o=o;fs.add(m);flug.push(m);return m};
  [[.1,.93,.2,.006],[.45,.86,.15,.009],[.78,.95,.22,.005],[1.05,.84,.13,.011]].forEach(([x,y,g,v])=>sprite(wolke,{x,y,g,v,h:.57}));sprite(ballon,{x:.66,y:.86,g:.05,v:.004,h:1.3,schweb:1});
  [[.02,.78,.045,.07],[-.12,.84,.036,.062],[-.2,.74,.05,.075],[-.5,.8,.04,.066]].forEach(([x,y,g,v],i)=>sprite(bogenblatt(taube,4,2),{x,y,g,v,h:.8,r:15,fl:i*1.7}));
  [[-.5,.34,.15,.17],[-1.1,.52,.11,.15]].forEach(([x,y,g,v],i)=>sprite(bogenblatt(taube,4,2),{x,y,g,v,h:.8,vorn:1,fl:i*2.3}));
  // ---- Buehne 2: das gezeichnete Krakau
  const w=new THREE.Scene(),kam=new THREE.PerspectiveCamera(44,1,.1,200);
  const lein=(B,H,f)=>{const c=document.createElement('canvas');c.width=B;c.height=H;f(c.getContext('2d'));return new THREE.CanvasTexture(c)};
  w.background=lein(8,256,g=>{const v=g.createLinearGradient(0,0,0,256);v.addColorStop(0,'#46b3ef');v.addColorStop(.55,'#bfe9fb');v.addColorStop(.75,'#fff0c4');g.fillStyle=v;g.fillRect(0,0,8,256)});
  let z=7;const zu=()=>(z=(z*16807)%2147483647)/2147483647;
  const pfl=lein(512,512,g=>{g.fillStyle='#ffe2ad';g.fillRect(0,0,512,512);for(let j=0;j<8;j++)for(let i=0;i<8;i++){if(zu()<.22){g.fillStyle=['#ffd38f','#fbc9a0','#f6dfc4'][Math.floor(zu()*3)];g.fillRect(i*64+(j%2)*32,j*64,64,64)}}g.strokeStyle='#8a6a5a';g.lineCap='round';for(let j=0;j<8;j++){g.lineWidth=4;g.beginPath();for(let x=0;x<=512;x+=32)g.lineTo(x,j*64+(x%512?zu()*4:2));g.stroke();for(let i=0;i<8;i++){g.lineWidth=2.5+zu()*2;const x=i*64+(j%2)*32;g.beginPath();g.moveTo(x+zu()*3,j*64+6);g.lineTo(x+zu()*3,j*64+58);g.stroke()}}});
  pfl.wrapS=pfl.wrapT=THREE.RepeatWrapping;pfl.repeat.set(34,24);pfl.anisotropy=8;const bo=new THREE.Mesh(new THREE.PlaneGeometry(170,120),new THREE.MeshBasicMaterial({map:pfl}));bo.rotation.x=-Math.PI/2;w.add(bo);
  const sm=new THREE.MeshBasicMaterial({color:'#6b4a5e',transparent:true,opacity:.28,depthWrite:false}),schatten=(p,B,T)=>{const m=new THREE.Mesh(new THREE.CircleGeometry(1,40),sm);m.rotation.x=-Math.PI/2;m.scale.set(B,T,1);m.position.y=.02;p.add(m)};
  // Ausgeschnitten wie im Aufklappbuch: vorn bemalt, dahinter dicke Pappe
  const pappe=(t,B,x,z0,o={})=>{const H=B*t.image.height/t.image.width,g=new THREE.Group(),geo=new THREE.PlaneGeometry(B,H).translate(0,H/2,0),d=o.dick||.5,n=o.dick?18:7;
    const hi=new THREE.InstancedMesh(geo,new THREE.MeshBasicMaterial({map:t,color:o.kante||'#8b4a52',alphaTest:.5,side:THREE.DoubleSide}),n),M=new THREE.Matrix4();for(let i=0;i<n;i++)hi.setMatrixAt(i,M.makeTranslation(0,0,-d*(i+1)/n));hi.frustumCulled=false;g.add(hi);
    const v=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({map:t,alphaTest:.4}));g.add(v);g.position.set(x,(o.y||0),z0);g.rotation.y=o.dreh||0;if(!o.y)schatten(g,B*.54,o.tief||1.1);w.add(g);return g};
  pappe(hallen,34,-13,-7,{dreh:.52,dick:1,tief:3});pappe(kirche,13,13.5,-13,{dreh:-.28,dick:1.4,tief:3});pappe(turm,5,-27,8,{dreh:.8,dick:1.6,tief:2});pappe(haus,25,32,0,{dreh:-1.05,dick:1.6,tief:2});pappe(haus,30,0,-31,{dick:1});pappe(haus,30,34,-30,{dick:1,dreh:-.3});pappe(haus,30,-34,-26,{dick:1,dreh:.3});
  pappe(blumen,2.7,6.3,1.5,{dick:.3,dreh:-.2});pappe(blumen,2.5,9.6,.3,{dick:.3,dreh:-.35});pappe(brezel,2.4,-4.6,5.4,{dick:.3,dreh:.25});[[-8.5,3.2],[1.5,-4.5],[10.5,5.5],[4,-11]].forEach(([x,y])=>pappe(laterne,1.15,x,y,{dick:.15}));[[17.5,2.5],[20,-2],[-2,-18],[4,-20]].forEach(([x,y])=>pappe(baum,3.6,x,y,{dick:.3,kante:'#3b6b45'}));
  const frei=(t,B,H,x,y,z0)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(B,H),new THREE.MeshBasicMaterial({map:t,transparent:true,alphaTest:.08,side:THREE.DoubleSide}));m.position.set(x,y,z0);w.add(m);return m};
  const wo=[[-20,17,-24,9],[2,21,-26,11],[22,19,-24,10],[-6,24,-28,7]].map(([x,y,z0,g])=>frei(wolke,g,g*.57,x,y,z0)),bal=frei(ballon,3.2,4.16,1.5,13,-10);
  const kt=bogenblatt(kutsche,4,2),ku=frei(kt,7.6,3.26,-16,1.6,2.6);schatten(ku,3.4,.01);const dkt=bogenblatt(dackel,4,2),da=frei(dkt,1.7,.78,8,.38,6.2);
  const tb=[];for(let i=0;i<13;i++){const t=bogenblatt(taube,4,2),m=frei(t,.62,.5,0,.24,0);m.t=t;m.h=[-.6+Math.cos(i*2.4)*(.6+i*.17),7.4+Math.sin(i*2.4)*(.35+i*.1)];m.w=zu()*9;m.r=zu()<.5?-1:1;tb.push(m)}
  let auf=-99;lw.addEventListener('click',()=>{if(p>2.6)auf=T});
  // ---- Ablauf
  let W,H,hoch,rand=1;const mass=()=>{W=lw.clientWidth;H=lw.clientHeight;hoch=W/H<1.05;r.setSize(W,H,false);kam.aspect=W/H;kam.fov=hoch?56:44;kam.updateProjectionMatrix();U.asp.value=W/H;rand=hoch?1:Math.min(1,(S[0].offsetLeft-26)/W)};mass();addEventListener('resize',mass);
  let ziel=0,p=0,jetzt=-1,sicht=true,mx=0,my=0,ax=0,ay=0,T=0,war=false,l0=performance.now();const lies=()=>{const q=el.getBoundingClientRect();ziel=kl(-q.top/(q.height-innerHeight))*(N-1)};addEventListener('scroll',lies,{passive:true});lies();p=ziel;
  addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5},{passive:true});new IntersectionObserver(e=>{sicht=e[0].isIntersecting;sicht&&requestAnimationFrame(bild)}).observe(el);
  const K=[[-1,1.7,13,-6,3.2,-7],[-2.5,2,14.5,-4,4.2,-7],[2.5,2.1,14,6.5,6.4,-12],[0,3.6,22,.5,5.6,-9]],v=new THREE.Vector3();
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=kl((t-l0)/1000,0,.05);l0=t;if(!ruhig)T+=dt;p+=(ziel-p)*(ruhig?1:1-Math.exp(-dt*6));const s=ruhig?T:T;ax+=(mx-ax)*Math.min(1,dt*3);ay+=(my-ay)*Math.min(1,dt*3);
    const n=Math.round(p);if(n!==jetzt){jetzt=n;S.forEach((x,i)=>{x.classList.toggle('an',i===n);x.inert=i!==n})}
    const tief=st(2.3,3,p),B=1600/1200,br=hoch?1:rand+(1-rand)*st(2.1,2.45,p),a=W/H*br;U.br.value=br;let vx=a>B?1:a/B,vy=a>B?B/a:1;const zoom=1.04+.05*st(0,2,p)+tief*tief*1.5;vx/=zoom;vy/=zoom;
    const cx=kl(hoch?.44:.5,vx/2,1-vx/2),cy=kl(hoch?.6:.66,vy/2,1-vy/2),e=st(0,1,tief);U.sicht.value.set(vx,vy);U.mitte.value.set(kl(cx+(.875-cx)*e,vx/2,1-vx/2),kl(cy+(.61-cy)*e,vy/2,1-vy/2));U.ort.value.set(((.875-U.mitte.value.x)/vx+.5)*br,(.61-U.mitte.value.y)/vy+.5);
    U.maus.value.set(ax+Math.sin(s*.5)*.25,-ay+Math.cos(s*.4)*.15);U.tinte.value=st(.25,1.02,p);U.farbe.value=st(1.15,2,p);U.raus.value=tief;U.iris.value=Math.pow(st(2.3,2.95,p),1.5)*2.6;
    const da0=st(1.55,1.95,p)*(1-st(2.2,2.4,p));flug.forEach(m=>{const o=m.o,sp=1.5,x=((o.x+T*o.v+.25)%sp+sp)%sp-.25,y=o.y+(o.schweb?Math.sin(T*.7)*.012:o.fl!==undefined?Math.sin(T*1.3+o.fl)*.02:0);m.visible=da0>.01;m.position.set((((x-U.mitte.value.x)/vx+.5)*br)*2-1,((y-U.mitte.value.y)/vy)*2,0);m.scale.set(o.g/vx*2*br*da0,o.g*o.h*B/vy*2*da0,1);if(o.fl!==undefined)m.material.map.setze(4+Math.floor(T*11+o.fl*3)%4)});
    r.clear();
    if(U.iris.value>0){const q=kl((p-2.3)/(N-1-2.3))*(K.length-1),i=Math.min(K.length-2,Math.floor(q)),f=st(0,1,q-i),A=K[i],C=K[i+1],g=j=>A[j]+(C[j]-A[j])*f;kam.position.set(g(0)+ax*1.6,g(1)-ay*.7,g(2)+(hoch?3.5:0));kam.lookAt(v.set(g(3)+ax*.5,g(4),g(5)));
      const kx=(T*2.3+15)%50-25;ku.position.x=kx;ku.position.y=1.55+Math.abs(Math.sin(kx*1.3))*.03;kt.setze(Math.floor(((kx+50)*2.1)%8));const dx=22-(T*1.5+13)%44;da.position.x=dx;da.scale.x=-1;dkt.setze(Math.floor(((60-dx)*6)%8));
      wo.forEach((m,j)=>{m.position.x+=dt*(.25+j*.07);if(m.position.x>42)m.position.x=-42});bal.position.set(1.5+Math.sin(T*.13)*3,13+Math.sin(T*.6)*.4,-10);
      if(p>3.35!==war){war=p>3.35;if(war)auf=T}
      const F=T-auf;tb.forEach((m,j)=>{const u=kl((F-j*.05)/5.5);if(u>0&&u<1){const h=Math.sin(Math.PI*Math.min(1,u*1.05)),k=u*6.283;m.position.set(m.h[0]+Math.sin(k)*(5+j*.35)*h,.24+h*(4.5+(j%5)*.8),m.h[1]-3.5*h+Math.cos(k*1)*2*h);m.scale.setScalar(1.35);m.scale.x*=Math.cos(k)>0?1:-1;m.t.setze(4+Math.floor(T*13+j)%4)}else{const g2=Math.floor(T*2.4+m.w)%9;m.position.set(m.h[0],.24,m.h[1]);m.scale.set(m.r,1,1);m.t.setze(g2<4?[0,2,2,1][g2]:0)}});
      r.render(w,kam);r.clearDepth()}
    if(U.iris.value<2.55)r.render(fs,fk)}
  el.classList.add('bereit');requestAnimationFrame(bild);
}
if(el)start().catch(f=>{console.warn('3D nicht verfuegbar',f);el.classList.add('ohne3d');el.querySelectorAll('.krk-text').forEach(h=>h.inert=false)});
