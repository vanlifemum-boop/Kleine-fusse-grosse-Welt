// Krakau: Foto -> Tuschezeichnung -> Farbe. Gesteuert vom Scrollen.
import * as THREE from 'three';
const el=document.querySelector('.krk'),ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches,PF='assets/krakau/';
const kl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),st=(a,b,x)=>{x=kl((x-a)/(b-a));return x*x*(3-2*x)};
async function start(){
  const b=el.querySelector('.krk-buehne'),lw=el.querySelector('canvas'),S=[...el.querySelectorAll('.krk-text')],N=S.length;
  const r=new THREE.WebGLRenderer({canvas:lw,antialias:true});r.outputColorSpace=THREE.LinearSRGBColorSpace;r.autoClear=false;r.setPixelRatio(Math.min(devicePixelRatio,2));
  const tl=new THREE.TextureLoader(),lade=async(n,mip)=>{const t=await tl.loadAsync(PF+n+'.webp');t.anisotropy=8;if(!mip){t.generateMipmaps=false;t.minFilter=THREE.LinearFilter}return t};
  const [foto,fotoH,bunt,buntH,eb]=await Promise.all(['foto','foto-hinten','bunt','bunt-hinten','ebenen'].map(n=>lade(n)));
  // ---- Buehne 1: das Foto in drei Ebenen
  const U={foto:{value:foto},fotoH:{value:fotoH},bunt:{value:bunt},buntH:{value:buntH},eb:{value:eb},mitte:{value:new THREE.Vector2()},sicht:{value:new THREE.Vector2(1,1)},maus:{value:new THREE.Vector2()},tinte:{value:0},farbe:{value:0},raus:{value:0},iris:{value:0},ort:{value:new THREE.Vector2()},asp:{value:1},br:{value:1},zeit:{value:0}};
  const ebene=art=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:{...U,art:{value:art}},transparent:true,depthTest:false,depthWrite:false,vertexShader:'varying vec2 s;void main(){s=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`varying vec2 s;uniform sampler2D foto,fotoH,bunt,buntH,eb;uniform vec2 mitte,sicht,maus,ort;uniform float zeit,br,tinte,farbe,raus,iris,asp,art;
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
      if(art<.5){vec3 sky=mix(vec3(.62,.84,.96),vec3(.2,.55,.86),smoothstep(.6,1.,u.y));vec2 cp=vec2(u.x*3.+zeit*.022,u.y*7.5);float cw=fb(cp)*.7+fb(cp*2.6+vec2(zeit*.012,3.))*.3,cs=fb(cp+vec2(-.07,.16))*.7+fb((cp+vec2(-.07,.16))*2.6+vec2(zeit*.012,3.))*.3;float cm=smoothstep(.53,.545,cw);sky=mix(sky,mix(vec3(.74,.84,.92),vec3(1.,.99,.96),smoothstep(-.02,.0,cw-cs+.012)),cm);sky=mix(sky,vec3(.1,.11,.2),.8*(1.-smoothstep(.0,.0045,abs(cw-.537)))*step(.42,n(cp*1.7)));o=mix(o,sky,C);}
      else{if(art<1.5)al=mix(1.,B.a,C);o=mix(o,B.rgb,C);}
      float ra=smoothstep(.0,.02,tinte*1.55-.22-a+.02)*(1.-smoothstep(.02,.045,tinte*1.55-.22-a+.02))*step(.001,tinte)*step(tinte,.999);o=mix(o,vec3(.08,.08,.13),ra*.9);
      float rc=smoothstep(0.,.03,farbe*1.55-.2-c+.05)*(1.-C)*step(.001,farbe);vec3 bu=.5+.5*cos(6.283*(atan(z.y,z.x)*.32+vec3(.0,.33,.67)));o=mix(o,mix(bu,vec3(1.),.3),rc*(.35+.65*ink));if(art<1.5&&art>.5)al=max(al,rc);
      if(art<.5&&rx>0.){o=vec3(.749,.902,.973);}float wr=smoothstep(-.011,-.0095,rx);if(art>.5&&rx<=0.){o=mix(o,vec3(1.),wr);al=max(al,wr);k=max(k,wr);}
      float ir=(1.-smoothstep(iris+.012,iris+.022,d))*step(.001,iris);o=mix(o,vec3(.1,.11,.2),ir);al=max(al*k,ir*k);
      gl_FragColor=vec4(o,al);}`}));m.frustumCulled=false;m.renderOrder=art*10;return m};
  const fs=new THREE.Scene(),fk=new THREE.OrthographicCamera(-1,1,1,-1,-1,1);[0,1,2].forEach(i=>fs.add(ebene(i)));
  // ---- Ablauf
  let W,H,hoch,rand=1;const mass=()=>{W=lw.clientWidth;H=lw.clientHeight;hoch=W/H<1.05;r.setSize(W,H,false);U.asp.value=W/H;rand=hoch?1:Math.min(1,(S[0].offsetLeft-26)/W)};mass();addEventListener('resize',mass);
  let ziel=0,p=0,jetzt=-1,sicht=true,mx=0,my=0,ax=0,ay=0,T=0,l0=performance.now();const lies=()=>{const q=el.getBoundingClientRect();ziel=kl(-q.top/(q.height-innerHeight))*(N-1)};addEventListener('scroll',lies,{passive:true});lies();p=ziel;
  addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5},{passive:true});new IntersectionObserver(e=>{sicht=e[0].isIntersecting;sicht&&requestAnimationFrame(bild)}).observe(el);
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=kl((t-l0)/1000,0,.05);l0=t;if(!ruhig)T+=dt;p+=(ziel-p)*(ruhig?1:1-Math.exp(-dt*6));const s=ruhig?T:T;ax+=(mx-ax)*Math.min(1,dt*3);ay+=(my-ay)*Math.min(1,dt*3);
    const n=Math.round(p);if(n!==jetzt){jetzt=n;S.forEach((x,i)=>{x.classList.toggle('an',i===n);x.inert=i!==n})}
    const tief=0,B=1600/1200,br=hoch?1:rand,a=W/H*br;U.br.value=br;let vx=a>B?1:a/B,vy=a>B?B/a:1;const zoom=1.04+.05*st(0,2,p)+tief*tief*1.5;vx/=zoom;vy/=zoom;
    const cx=kl(hoch?.44:.5,vx/2,1-vx/2),cy=kl(hoch?.6:.66,vy/2,1-vy/2),e=st(0,1,tief);U.sicht.value.set(vx,vy);U.mitte.value.set(kl(cx+(.875-cx)*e,vx/2,1-vx/2),kl(cy+(.61-cy)*e,vy/2,1-vy/2));U.ort.value.set(((.875-U.mitte.value.x)/vx+.5)*br,(.61-U.mitte.value.y)/vy+.5);
    U.maus.value.set(ax+Math.sin(s*.5)*.25,-ay+Math.cos(s*.4)*.15);U.tinte.value=st(.25,1.02,p);U.farbe.value=st(1.15,2,p);U.raus.value=tief;U.zeit.value=T;
    r.clear();
    r.render(fs,fk)}
  el.classList.add('bereit');requestAnimationFrame(bild);
}
if(el)start().catch(f=>{console.warn('3D nicht verfuegbar',f);el.classList.add('ohne3d');el.querySelectorAll('.krk-text').forEach(h=>h.inert=false)});
