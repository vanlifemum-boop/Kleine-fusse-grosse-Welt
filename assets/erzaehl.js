(function(){"use strict";
// Bilderbuch: Bild antippen, Geschichte hoeren. Erst eine eigene Aufnahme (assets/stimmen/...), sonst eine deutsche Stimme auf dem Geraet. Kein Text geht an fremde Server.
var B=[].slice.call(document.querySelectorAll('.moment-bild')),sy=window.speechSynthesis,jetzt=null,ton=null,lauf=0;if(!B.length)return;
function stimme(){var L=sy?sy.getVoices().filter(function(v){return/^de/i.test(v.lang)&&v.localService}):[];return L.filter(function(v){return/anna|petra|helena|katja|hedda|marlene|vicki|female|weiblich/i.test(v.name)})[0]||L[0]}
function pruef(){var da=!!stimme();document.querySelectorAll('.bilderbuch').forEach(function(b){b.classList.toggle('stumm',!da&&!b.querySelector('[data-ton]'))})}
pruef();if(sy&&sy.addEventListener)sy.addEventListener('voiceschanged',pruef);
function halt(){lauf++;if(ton){ton.pause();ton=null}if(sy)sy.cancel();if(jetzt){jetzt.setAttribute('aria-pressed','false');jetzt.closest('.moment').classList.remove('liest')}jetzt=null}
B.forEach(function(b){b.addEventListener('click',function(){if(jetzt===b)return halt();halt();jetzt=b;var m=lauf,f=b.closest('.moment'),aus=function(){if(m===lauf)halt()};b.setAttribute('aria-pressed','true');f.classList.add('liest');
if(b.dataset.ton){ton=new Audio(b.dataset.ton);ton.onended=ton.onerror=aus;ton.play().catch(aus);return}
var v=stimme();if(!v){setTimeout(aus,1600);return}var u=new SpeechSynthesisUtterance(f.querySelector('h3').textContent+'. '+f.querySelector('p').textContent);u.voice=v;u.lang='de-DE';u.rate=.94;u.pitch=1.06;u.onend=u.onerror=aus;setTimeout(function(){if(m===lauf)sy.speak(u)},60)})});
addEventListener('pagehide',halt);document.addEventListener('visibilitychange',function(){if(document.hidden)halt()});
})();
