// Startseite: Alles laeuft ganz normal mit dem Finger nach unten, nichts wird festgehalten.
// Hinter Tuer und Karten liegt die 3D-Erde (film3d.js). Wer die Karten zur Seite wischt, fliegt von Ort zu Ort.
const el=document.querySelector('.film'),ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches;
const kl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
if(el){
  const b=el.querySelector('.film-himmel'),reise=el.querySelector('.reise'),reihe=el.querySelector('.reise-karten'),S=[...reihe.children],P=[...el.querySelectorAll('[data-weg]')],aus=el.querySelector('.tuer-ausblick');
  // e: 0 oben an der Tuer, 1 bei den Karten. i: welche Karte gerade vorn ist
  const Z={el,b,S,reise,ruhig,e:0,i:0,ax:0,T:0};let ze=0,zi=0,sicht=true,mx=0,l0=performance.now(),welt=null,alt='',takt=0;
  const lies=()=>{ze=kl(-el.getBoundingClientRect().top/Math.max(1,reise.offsetTop-62))},schritt=()=>S[1].offsetLeft-S[0].offsetLeft;
  const wisch=()=>{zi=kl(reihe.scrollLeft/schritt(),0,S.length-1);const n=Math.round(zi);P.forEach(k=>k.disabled=+k.dataset.weg<0?n===0:n===S.length-1)};
  addEventListener('scroll',lies,{passive:true});reihe.addEventListener('scroll',wisch,{passive:true});addEventListener('resize',()=>{lies();wisch();alt=''});lies();wisch();Z.e=ze;Z.i=zi;
  P.forEach(k=>k.addEventListener('click',()=>reihe.scrollTo({left:(Math.round(zi)+ +k.dataset.weg)*schritt(),behavior:ruhig?'auto':'smooth'})));
  if(matchMedia('(hover:hover)').matches)addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-.5},{passive:true});
  new IntersectionObserver(e=>{const s=e.at(-1).isIntersecting;if(s&&!sicht){alt='';l0=performance.now();requestAnimationFrame(bild)}sicht=s}).observe(el);
  function bild(t){if(!sicht)return;requestAnimationFrame(bild);const dt=kl((t-l0)/1000,0,.05);l0=t;const w=(z,j,k)=>{const n=z+(j-z)*(ruhig?1:1-Math.exp(-dt*k));return Math.abs(j-n)<.0005?j:n};Z.e=w(Z.e,ze,14);Z.i=w(Z.i,zi,9);Z.ax=w(Z.ax,mx,3);
    // Oben dreht sich die Erde langsam. Unten wird nur gezeichnet, wenn sich etwas bewegt: schont das Handy
    if(!ruhig&&Z.e<.75){Z.T+=dt;if(++takt%2&&Z.e===ze)return}
    const neu=[Z.e.toFixed(4),Z.i.toFixed(4),Z.ax.toFixed(3),Z.e<.75?Z.T:0,welt&&welt.stand()].join();if(neu===alt)return;alt=neu;
    aus.style.transform=`translate3d(${(Z.ax*-26+(ruhig?0:Math.sin(Z.T*.7)*7)).toFixed(1)}px,${(ruhig?0:Math.sin(Z.T*.9)*4).toFixed(1)}px,0) scale(1.07)`;
    if(welt)welt.zeichne()}
  requestAnimationFrame(bild);
  import('./film3d.js').then(m=>m.start(Z)).then(w=>{welt=w;alt='';requestAnimationFrame(()=>requestAnimationFrame(()=>el.classList.add('mit3d')))}).catch(f=>console.warn('3D nicht verfuegbar',f));
}
