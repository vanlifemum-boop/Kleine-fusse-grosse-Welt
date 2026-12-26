(function(){"use strict";
// Bibliothek: nach Interesse hervorheben
var ch=document.querySelectorAll('[data-mag]');ch.forEach(function(c){c.addEventListener('click',function(){var an=c.getAttribute('aria-pressed')!=='true';ch.forEach(function(x){x.setAttribute('aria-pressed',x===c&&an)});document.querySelectorAll('[data-m]').forEach(function(b){b.classList.toggle('weg',an&&b.dataset.m.split(' ').indexOf(c.dataset.mag)<0)})})});
var L=document.querySelector('.leser');if(!L)return;var T=L.querySelector('.text'),b=function(t){return L.querySelector('[data-tu='+t+']')},merk=function(k,v){try{if(v===undefined)return localStorage.getItem('kfgw-'+k);localStorage.setItem('kfgw-'+k,v)}catch(e){}};
var g=+(merk('schrift')||1.26);function s(d){g=Math.min(2,Math.max(1,g+d));L.style.setProperty('--schrift',g+'rem');merk('schrift',g)}s(0);b('kleiner').onclick=function(){s(-.12)};b('groesser').onclick=function(){s(.12)};
function n(an){L.classList.toggle('nacht',an);b('nacht').setAttribute('aria-pressed',an);merk('nacht',an?1:0)}n(merk('nacht')==='1');b('nacht').onclick=function(){n(!L.classList.contains('nacht'))};
var i=L.querySelector('.leser-balken i');addEventListener('scroll',function(){var r=T.getBoundingClientRect();i.style.width=Math.max(0,Math.min(100,(innerHeight*.5-r.top)/r.height*100))+'%'},{passive:true});
var d=L.querySelector('details');d.addEventListener('click',function(e){if(e.target.tagName==='A')d.open=false});
// Vorlesen mit der Stimme des Geraets. Nur lokale Stimmen, damit kein Text an fremde Server geht.
var v=b('vorlesen'),sy=window.speechSynthesis,P=[].slice.call(T.querySelectorAll('h2,.kapitel>p:not(.kap-zeit),.factbox')),pos=0,an=false,lauf=0;
function stimme(){return sy.getVoices().filter(function(x){return /^de/i.test(x.lang)&&x.localService})[0]}
function pruef(){if(sy)v.hidden=!stimme()}if(!sy)v.hidden=true;else{pruef();sy.addEventListener&&sy.addEventListener('voiceschanged',pruef)}
function halt(){an=false;lauf++;sy.cancel();v.setAttribute('aria-pressed','false');v.textContent='Vorlesen lassen';P.forEach(function(p){p.classList.remove('liest')})}
function lies(){P.forEach(function(p){p.classList.remove('liest')});if(pos>=P.length){pos=0;return halt()}var p=P[pos],u=new SpeechSynthesisUtterance(p.textContent),m=lauf;u.voice=stimme();u.lang='de-DE';u.rate=.92;p.classList.add('liest');p.scrollIntoView({block:'center',behavior:'smooth'});u.onend=function(){if(m===lauf&&an){pos++;setTimeout(lies,p.tagName==='H2'?600:220)}};sy.speak(u)}
v.onclick=function(){if(an)return halt();pos=P.findIndex(function(p){return p.getBoundingClientRect().top>170});if(pos<0)pos=0;an=true;v.setAttribute('aria-pressed','true');v.textContent='Anhalten';lies()};addEventListener('pagehide',function(){sy&&sy.cancel()});
})();
