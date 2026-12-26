// Startseite: reagiert sofort auf das Scrollen. Die 3D-Welt (film3d.js) kommt dazu, sobald sie geladen ist.
const el=document.querySelector('.film'),ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches;
const kl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),st=(a,b,x)=>{x=kl((x-a)/(b-a));return x*x*(3-2*x)};
if(el){
  const b=el.querySelector('.film-buehne'),S=[...el.querySelectorAll('.halt')],P=[...el.querySelectorAll('.film-punkte a')],N=S.length,tuer=el.querySelector('.tuer'),aus=el.querySelector('.tuer-aus'),kind=el.querySelector('.tuer-kind'),titel=el.querySelector('.film-titel'),wisch=el.querySelector('.film-wisch'),ersatz=el.querySelector('.film-welt');
  const Z={el,b,S,N,ruhig,p:0,ax:0,ay:0};let ziel=0,jetzt=-1,sicht=true,mx=0,my=0,l0=performance.now(),welt=null,alt='';
  const lies=()=>{const q=el.getBoundingClientRect();ziel=kl(-q.top/Math.max(1,q.height-b.offsetHeight))*(N-1)};addEventListener('scroll',lies,{passive:true});addEventListener('resize',lies);lies();Z.p=ziel;
  if(matchMedia('(hover:hover)').matches)addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5},{passive:true});
  const geh=i=>{const q=el.getBoundingClientRect();scrollTo({top:scrollY+q.top+(q.height-b.offsetHeight)*i/(N-1),behavior:ruhig?'auto':'smooth'})};
  P.forEach((a,i)=>a.addEventListener('click',e=>{e.preventDefault();geh(i)}));wisch.addEventListener('click',()=>geh(1));
  const bilder=i=>S[i]&&S[i].querySelectorAll('img[data-src]').forEach(x=>{x.src=x.dataset.src;x.removeAttribute('data-src')});
  new IntersectionObserver(e=>{sicht=e[0].isIntersecting;if(sicht){alt='';requestAnimationFrame(bild)}}).observe(el);
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=kl((t-l0)/1000,0,.05);l0=t;Z.p+=(ziel-Z.p)*(ruhig?1:1-Math.exp(-dt*9));if(Math.abs(ziel-Z.p)<.0004)Z.p=ziel;Z.ax+=(mx-Z.ax)*Math.min(1,dt*3);Z.ay+=(my-Z.ay)*Math.min(1,dt*3);
    // Nur zeichnen, wenn sich etwas bewegt: schont das Handy
    const neu=[Z.p.toFixed(4),Z.ax.toFixed(3),Z.ay.toFixed(3),welt&&welt.stand()].join();if(neu===alt)return;alt=neu;const p=Z.p,ax=Z.ax,ay=Z.ay;
    const n=Math.round(p);if(n!==jetzt){jetzt=n;S.forEach((s,i)=>{s.classList.toggle('an',i===n);s.inert=i!==n});P.forEach((a,i)=>a.setAttribute('aria-current',i===n));b.dataset.halt=n;[n,n+1].forEach(bilder)}
    // Tuer: Kamera geht hindurch
    const m=ruhig?0:1,z=m*Math.pow(kl(p/.5),2),weg=st(.24,.46,p);tuer.style.visibility=weg<1?'visible':'hidden';
    if(weg<1){tuer.style.opacity=1-weg;tuer.style.transform=`scale(${1+z*4.6})`;aus.style.transform=`translate3d(${ax*-26*m}px,${ay*-16*m}px,0)`;aus.style.opacity=1-st(.05,.2,p);kind.style.opacity=1-st(.12,.28,p);kind.style.transform=`translate3d(${ax*8*m}px,0,0) scale(${1+z*.8})`}
    titel.style.opacity=1-st(.03,.17,p);titel.style.transform=`translate3d(${ax*14*m-60*st(0,.2,p)*m}px,${ay*8*m}px,0)`;titel.style.visibility=p<.18?'visible':'hidden';wisch.style.opacity=1-st(.01,.08,p);wisch.style.visibility=p<.08?'visible':'hidden';
    ersatz.style.transform=`translate(-50%,-50%) scale(${.8+.5*st(.1,1.2,p)}) rotate(${p*-6}deg)`;
    if(welt)welt.zeichne()}
  requestAnimationFrame(bild);el.classList.add('bereit');
  import('./film3d.js').then(m=>m.start(Z)).then(w=>{welt=w;alt='';requestAnimationFrame(()=>requestAnimationFrame(()=>el.classList.add('mit3d')))}).catch(f=>console.warn('3D nicht verfuegbar',f));
}
