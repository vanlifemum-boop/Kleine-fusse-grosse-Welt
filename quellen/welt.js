// Thadeos Welt: Foto -> Tusche -> Farbe, danach bleibt alles gezeichnet. Gesteuert vom Scrollen.
import * as THREE from 'three';
const el=document.querySelector('.krk'),ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches;
const kl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),st=(a,b,x)=>{x=kl((x-a)/(b-a));return x*x*(3-2*x)};
async function start(){
  const b=el.querySelector('.krk-buehne'),lw=el.querySelector('canvas'),S=[...el.querySelectorAll('.krk-text')],N=S.length,Z=JSON.parse(el.dataset.szenen);
  let ziel=0,p=0,jetzt=-1;const lies=()=>{const q=el.getBoundingClientRect();ziel=kl(-q.top/Math.max(1,q.height-b.offsetHeight))*(N-1);const n=Math.round(ziel);if(n!==jetzt){jetzt=n;S.forEach((x,i)=>{x.classList.toggle('an',i===n);x.inert=i!==n})}};addEventListener('scroll',lies,{passive:true});lies();p=ziel;
  const r=new THREE.WebGLRenderer({canvas:lw,antialias:false});r.outputColorSpace=THREE.LinearSRGBColorSpace;r.setPixelRatio(Math.min(devicePixelRatio,innerWidth<=860?1.5:2));
  const tl=new THREE.TextureLoader(),lade=async n=>{const t=await tl.loadAsync('assets/welt/'+n+'.webp');t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;return t};
  const hol=async z=>{[z.t,z.b,z.f]=await Promise.all([lade(z.id+'-tusche'),lade(z.id+'-bunt'),z.foto?lade(z.id+'-foto'):null]);z.a=z.b.image.width/z.b.image.height;return z};
  await hol(Z[0]);Z.slice(1).reduce((p,z)=>p.then(()=>hol(z)),Promise.resolve()).catch(()=>{});
  const V2=()=>new THREE.Vector2(),U={};for(const k of ['A','B'])Object.assign(U,{['b'+k]:{value:Z[0].b},['t'+k]:{value:Z[0].t},['m'+k]:{value:V2()},['s'+k]:{value:V2()}});
  Object.assign(U,{foto:{value:Z[0].f},istFoto:{value:1},tinte:{value:0},farbe:{value:0},zeit:{value:0},br:{value:1},maus:{value:V2()}});
  const sz=new THREE.Scene(),kam=new THREE.OrthographicCamera(-1,1,1,-1,-1,1);sz.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:U,vertexShader:'varying vec2 s;void main(){s=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`varying vec2 s;uniform sampler2D bA,bB,tA,tB,foto;uniform vec2 mA,mB,sA,sB,maus;uniform float istFoto,tinte,farbe,zeit,br;
    float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    float fb(vec2 p){return n(p)*.55+n(p*2.3)*.28+n(p*5.1)*.17;}
    // Himmel zieht, Wasser schaukelt
    vec3 lebt(sampler2D b,vec4 t,vec2 u){vec2 w=vec2(sin(u.y*95.+zeit*1.7)+.6*sin(u.y*41.-zeit*1.1+u.x*18.),.35*sin(u.x*52.+zeit*1.3))*.0028*t.b*(.4+1.2*(1.-u.y));u+=w;vec3 c=texture2D(b,u).rgb;
      if(t.g>.01){float p1=fract(zeit*.035),p2=fract(zeit*.035+.5);vec2 v=vec2(.055,.006)*t.g;vec3 k1=texture2D(b,u-v*(p1-.5)).rgb,k2=texture2D(b,u-v*(p2-.5)).rgb;c=mix(k1,k2,abs(p1-.5)*2.);}return c;}
    void main(){float rx=s.x-br+(br<.999?(fb(vec2(s.y*9.,2.))-.5)*.02:-1.);if(rx>0.){gl_FragColor=vec4(.749,.902,.973,1.);return;}
      vec2 q=vec2(s.x/br,s.y)-.5,uA=mA+q*sA,uB=mB+q*sB;vec4 TA=texture2D(tA,uA),TB=texture2D(tB,uB);
      vec3 o=istFoto>.5?texture2D(foto,uA).rgb:lebt(bA,TA,uA);
      vec3 P=mix(vec3(.08,.08,.13),vec3(1.,.992,.965),smoothstep(.25,.7,TB.r));float w=fb(vec2(s.x/br*8.,s.y*6.));
      float a=s.x/br*.75+(1.-s.y)*.35+(w-.5)*.34,x=tinte*1.55-.22-a;o=mix(o,P,smoothstep(0.,.035,x));
      float an=step(.001,tinte)*step(tinte,.999);o=mix(o,vec3(.08,.08,.13),smoothstep(-.02,0.,x)*(1.-smoothstep(0.,.025,x))*an*.9);
      vec2 z=(vec2(s.x/br,s.y)-vec2(.5,.42))*vec2(1.2,1.);float c=length(z)+(w-.5)*.42,y=farbe*1.6-.2-c,C=smoothstep(0.,.03,y);
      if(farbe>.001)o=mix(o,lebt(bB,TB,uB),C);
      float rc=smoothstep(-.05,-.02,y)*(1.-C)*step(.001,farbe);vec3 bu=.5+.5*cos(6.283*(atan(z.y,z.x)*.32+vec3(.0,.33,.67)));o=mix(o,mix(bu,vec3(1.),.3),rc*(.35+.65*TB.r));
      o=mix(o,vec3(1.),smoothstep(-.011,-.0095,rx)*step(br,.999));gl_FragColor=vec4(o,1.);}`})));
  let W,H,hoch,rand=1;const mass=()=>{W=lw.clientWidth;H=lw.clientHeight;hoch=innerWidth<=860;r.setSize(W,H,false);rand=hoch?1:Math.min(1,(S[0].offsetLeft-26)/W)};mass();addEventListener('resize',mass);
  let sicht=true,mx=0,my=0,ax=0,ay=0,T=0,l0=performance.now();
  addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5},{passive:true});new IntersectionObserver(e=>{sicht=e[0].isIntersecting;sicht&&requestAnimationFrame(bild)}).observe(el);
  const setze=(k,z,zoom)=>{U['b'+k].value=z.b;U['t'+k].value=z.t;const a=W/H*rand;let vx=a>z.a?1:a/z.a,vy=a>z.a?z.a/a:1;vx/=zoom;vy/=zoom;U['s'+k].value.set(vx,vy);const mxr=ax*.022+Math.sin(T*.35)*.004,myr=ay*.016;U['m'+k].value.set(kl(z.m[0]+mxr,vx/2,1-vx/2),kl(1-z.m[1]-myr,vy/2,1-vy/2))};
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=kl((t-l0)/1000,0,.05);l0=t;if(!ruhig)T+=dt;p+=(ziel-p)*(ruhig?1:1-Math.exp(-dt*6));ax+=(mx-ax)*Math.min(1,dt*3);ay+=(my-ay)*Math.min(1,dt*3);
    U.zeit.value=T;U.br.value=rand;const zo=(z0,q)=>1.045+.05*kl(q);
    if(p<=2){setze('A',Z[0],zo(0,p/2));setze('B',Z[0],zo(0,p/2));U.istFoto.value=1;U.tinte.value=st(.2,1,p);U.farbe.value=st(1.12,1.95,p)}
    else{let i=Math.min(Z.length-1,Math.floor(p-2+.0001)),f=p-2-i;const A=Z[i],B=Z[i+1];U.istFoto.value=0;setze('A',A,zo(0,1)+.1*st(0,.6,f));if(B&&B.b&&B.t){setze('B',B,zo(0,f));U.tinte.value=st(.08,.55,f);U.farbe.value=st(.48,.92,f)}else{setze('B',A,zo(0,1));U.tinte.value=0;U.farbe.value=0}}
    r.render(sz,kam)}
  el.classList.add('bereit');requestAnimationFrame(bild);
}
if(el)start().catch(f=>{console.warn('3D nicht verfuegbar',f);el.classList.add('ohne3d');el.querySelectorAll('.krk-text').forEach(h=>h.inert=false)});
