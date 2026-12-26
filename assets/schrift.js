// Bewegte Schrift: Ueberschriften kommen Wort fuer Wort oder Buchstabe fuer Buchstabe herein, grosse winken ab und zu.
// Vorlesehilfen bekommen immer den ganzen Text (aria-label), und wer weniger Bewegung eingestellt hat, sieht ruhige Schrift.
(function(){"use strict";
var ruhig=matchMedia('(prefers-reduced-motion: reduce)').matches;if(!('IntersectionObserver'in window))return;
if(!ruhig){
var L=[].filter.call(document.querySelectorAll('main h1,main h2,main h3.gross,.fuss h2'),function(h){return!h.children.length&&h.textContent.trim()&&!h.closest('.kw-titel,.kw-liste,.globus-tafel,#ergebnis,.leser,[hidden],.kap-liste')});
var io=new IntersectionObserver(function(E){E.forEach(function(e){var h=e.target;if(e.isIntersecting)h.classList.add('da');h.classList.toggle('sicht',e.isIntersecting)})},{rootMargin:'0px 0px -9% 0px',threshold:.15});
L.forEach(function(h){var t=h.textContent,gross=h.classList.contains('gross')||h.tagName==='H1',n=0;h.setAttribute('aria-label',t.replace(/\u00ad/g,'').trim());if(!/^H\d$/.test(h.tagName))h.setAttribute('role','heading');
var a=document.createElement('span');a.setAttribute('aria-hidden','true');a.className='sw';
t.trim().split(/(\s+)/).forEach(function(w){if(!w.trim()){a.append(' ');return}var s=document.createElement('span');s.className='w';
if(gross&&w.length<13&&w.indexOf('\u00ad')<0){[].forEach.call(w,function(c){var b=document.createElement('span');b.className='b';b.textContent=c;b.style.setProperty('--n',n++);s.append(b)})}else{s.textContent=w;s.style.setProperty('--n',n);s.classList.add(w.length<13&&w.indexOf('\u00ad')<0?'fest':'lang');n+=gross?4:1}a.append(s)});
h.textContent='';h.append(a);h.style.setProperty('--alle',n);h.classList.add('schrift',gross?'schrift-gross':'schrift-klein');if(h.dataset.schrift)h.classList.add('art-'+h.dataset.schrift);io.observe(h);
if(gross)h.addEventListener('pointerdown',function(){h.classList.remove('stups');void h.offsetWidth;h.classList.add('stups')})});
}
// Schriftzug im Fuss: Datei holen und Buchstabe fuer Buchstabe hereinlassen, sobald er zu sehen ist
var f=document.querySelector('.fuss-karte img');if(f&&!ruhig&&window.fetch){new IntersectionObserver(function(E,o){if(!E.some(function(e){return e.isIntersecting}))return;o.disconnect();fetch(f.src).then(function(r){return r.text()}).then(function(t){var d=document.createElement('div');d.innerHTML=t;var s=d.querySelector('svg');if(!s)return;s.setAttribute('class','zug');s.setAttribute('width',860);s.setAttribute('height',464);f.replaceWith(s);leb(s)}).catch(function(){})},{rootMargin:'30% 0px'}).observe(f)}
function leb(s){new IntersectionObserver(function(E){E.forEach(function(e){if(e.isIntersecting)s.classList.add('da');s.classList.toggle('sicht',e.isIntersecting)})},{threshold:.3}).observe(s);s.addEventListener('pointerdown',function(){s.classList.remove('da');void s.getBoundingClientRect();s.classList.add('da')})}
if(!ruhig)document.querySelectorAll('.zug').forEach(leb);
// Laufbaender nur bewegen, wenn man sie sieht
var bo=new IntersectionObserver(function(E){E.forEach(function(e){e.target.classList.toggle('sicht',e.isIntersecting)})});document.querySelectorAll('.laufband').forEach(function(b){bo.observe(b)});
// Klapptafel wie am Bahnhof: nennt der Reihe nach unsere Staedte und fuehrt dorthin
var k=document.querySelector('.klapp');if(k){var Z=JSON.parse(k.dataset.ziele),i=Math.floor(Math.random()*Z.length),T=[].slice.call(k.querySelectorAll('i')),wo=k.querySelector('b'),an=false,uhr=0,ABC='ABCDEFGHIKLMNOPRSTUVZ';
var stelle=function(sofort){var z=Z[i],w=z[0].toUpperCase();k.href=z[1];k.setAttribute('aria-label','Kommt mit '+(z[0]==='Sylt'?'auf ':'nach ')+z[0]);wo.textContent=z[0]==='Sylt'?'Kommt mit auf':'Kommt mit nach';T.forEach(function(t,j){var c=w[j]||'',r=sofort||ruhig?0:2+j%3+Math.floor(j/2),dreh=function(){if(r-->0){t.textContent=ABC[Math.floor(Math.random()*ABC.length)];t.classList.remove('um');void t.offsetWidth;t.classList.add('um');setTimeout(dreh,95)}else{t.textContent=c;t.classList.remove('um');void t.offsetWidth;if(!ruhig&&!sofort)t.classList.add('um')}t.classList.toggle('leer',!t.textContent)};setTimeout(dreh,sofort?0:j*45)})};
stelle(true);new IntersectionObserver(function(E){an=E[E.length-1].isIntersecting;clearInterval(uhr);if(an&&!ruhig)uhr=setInterval(function(){if(k.matches(':hover,:focus'))return;i=(i+1)%Z.length;stelle()},3600)}).observe(k)}
})();
