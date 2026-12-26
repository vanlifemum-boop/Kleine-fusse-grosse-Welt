/* Echte Fotos werden zur Zeichnung und dann bunt, sobald man sie sieht. Antippen spielt es noch einmal ab. */
(function(){"use strict";
var los=function(w){w.querySelectorAll('img[data-src]').forEach(function(i){i.src=i.dataset.src;i.removeAttribute('data-src')});
  Promise.all([].map.call(w.querySelectorAll('img'),function(i){return i.decode?i.decode().catch(function(){}):0})).then(function(){w.classList.add('los')})};
var io='IntersectionObserver'in window?new IntersectionObserver(function(L){L.forEach(function(e){if(e.isIntersecting){io.unobserve(e.target);los(e.target)}})},{threshold:.45}):null;
window.WANDEL=function(r){(r||document).querySelectorAll('.wandel').forEach(function(w){if(w.dataset.an||w.closest('.halt'))return;w.dataset.an=1;io?io.observe(w):los(w);
  if(!w.closest('a'))w.addEventListener('click',function(){w.classList.remove('los');void w.offsetWidth;setTimeout(function(){w.classList.add('los')},350)})})};
var tuer=document.querySelector('.tuer');function tuerAuf(){if(!tuer)return;var B=tuer.querySelectorAll('img[data-src]');B.forEach(function(i){i.src=i.dataset.src});Promise.all([].map.call(B,function(i){return i.decode().catch(function(){})})).then(function(){tuer.classList.add('los');setTimeout(function(){tuer.classList.add('fertig')},4200)})}
addEventListener('load',function(){setTimeout(tuerAuf,300)});
if(document.readyState==='complete')window.WANDEL();else addEventListener('load',function(){window.WANDEL()});
})();
