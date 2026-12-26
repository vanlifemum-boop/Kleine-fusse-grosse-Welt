// Startseite: reagiert sofort auf das Scrollen. Die 3D-Welt (film3d.js) kommt dazu, sobald sie geladen ist.
const el=document.querySelector('.film'),ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches;
const kl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),st=(a,b,x)=>{x=kl((x-a)/(b-a));return x*x*(3-2*x)};
if(el){
  const b=el.querySelector('.film-buehne'),S=[...el.querySelectorAll('.halt')],P=[...el.querySelectorAll('.film-punkte a')],N=S.length,tuer=el.querySelector('.tuer'),aus=el.querySelector('.tuer-ausblick'),kind=el.querySelector('.tuer-kind'),titel=el.querySelector('.film-titel'),ersatz=el.querySelector('.film-welt');
  const Z={el,b,S,N,ruhig,p:0,ax:0,ay:0};let ziel=0,jetzt=-1,sicht=true,mx=0,my=0,l0=performance.now(),welt=null,alt='';
  const lies=()=>{const q=el.getBoundingClientRect();ziel=kl(-q.top/Math.max(1,q.height-b.offsetHeight))*(N-1)};addEventListener('scroll',lies,{passive:true});addEventListener('resize',lies);lies();Z.p=ziel;
  if(matchMedia('(hover:hover)').matches)addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5},{passive:true});
  const geh=i=>{const q=el.getBoundingClientRect();scrollTo({top:scrollY+q.top+(q.height-b.offsetHeight)*i/(N-1),behavior:ruhig?'auto':'smooth'})};
  P.forEach((a,i)=>a.addEventListener('click',e=>{e.preventDefault();geh(i)}));
  new IntersectionObserver(e=>{sicht=e.at(-1).isIntersecting;if(sicht){alt='';requestAnimationFrame(bild)}}).observe(el);
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=kl((t-l0)/1000,0,.05);l0=t;Z.p+=(ziel-Z.p)*(ruhig?1:1-Math.exp(-dt*9));if(Math.abs(ziel-Z.p)<.0004)Z.p=ziel;Z.ax+=(mx-Z.ax)*Math.min(1,dt*3);Z.ay+=(my-Z.ay)*Math.min(1,dt*3);
    // Nur zeichnen, wenn sich etwas bewegt: schont das Handy
    const neu=[Z.p.toFixed(4),Z.ax.toFixed(3),Z.ay.toFixed(3),welt&&welt.stand()].join();if(neu===alt)return;alt=neu;const p=Z.p,ax=Z.ax,ay=Z.ay;
    const n=Math.round(p);if(n!==jetzt){jetzt=n;S.forEach((s,i)=>{s.classList.toggle('an',i===n);s.inert=i!==n});P.forEach((a,i)=>a.setAttribute('aria-current',i===n));b.dataset.halt=n}
    // Tuer: Kamera geht hindurch
    const z=ruhig?0:Math.pow(kl(p/.72),2.3),weg=ruhig?st(.35,.5,p):st(.5,.72,p),m=ruhig?0:1;tuer.style.visibility=weg<1?'visible':'hidden';
    if(weg<1){tuer.style.opacity=1-weg;tuer.style.transform=`scale(${1+z*5.4})`;aus.style.transform=`translate3d(${ax*-26*m}px,${ay*-16*m}px,0) scale(${1.06-z*.12})`;aus.style.opacity=1-st(.12,.34,p);kind.style.opacity=1-st(.2,.4,p);kind.style.transform=`translate3d(${ax*8*m}px,0,0) scale(${1+z*.8})`}
    titel.style.opacity=1-st(.05,.26,p);titel.style.transform=`translate3d(${ax*14*m-60*st(0,.3,p)*m}px,${ay*8*m}px,0)`;titel.style.visibility=p<.3?'visible':'hidden';
    ersatz.style.opacity=p>.06&&!welt?1:0;ersatz.style.transform=`translate(-50%,-50%) scale(${.92+.5*st(.1,1.2,p)}) rotate(${p*-6}deg)`;
    if(welt)welt.zeichne()}
  requestAnimationFrame(bild);el.classList.add('bereit');
  import('./film3d.js').then(m=>m.start(Z)).then(w=>{welt=w;alt='';requestAnimationFrame(()=>requestAnimationFrame(()=>el.classList.add('mit3d')))}).catch(f=>console.warn('3D nicht verfuegbar',f));
}
