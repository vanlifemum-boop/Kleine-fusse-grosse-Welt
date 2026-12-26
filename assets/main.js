(function(){"use strict";
var k=document.querySelector('.menue-knopf'),n=document.getElementById('menue'),m=document.querySelector('.mehr');
k.addEventListener('click',function(){k.setAttribute('aria-expanded',n.classList.toggle('auf'))});
m.querySelector('button').addEventListener('click',function(e){e.stopPropagation();this.setAttribute('aria-expanded',m.classList.toggle('auf'))});
function zu(){m.classList.remove('auf');m.querySelector('button').setAttribute('aria-expanded','false')}
document.addEventListener('click',function(e){if(!m.contains(e.target))zu()});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){zu();n.classList.remove('auf');k.setAttribute('aria-expanded','false')}});
// Booking-Links: Mit Partnernummer werden sie zu gekennzeichneten Werbelinks
window.bookingLink=function(ort){var a=(window.PARTNER||{}).booking;return'https://www.booking.com/searchresults.de.html?ss='+encodeURIComponent(ort)+(a?'&aid='+encodeURIComponent(a):'')};
window.bookingAn=function(w){w.querySelectorAll('[data-booking]').forEach(function(a){a.href=bookingLink(a.dataset.booking);if((window.PARTNER||{}).booking&&!/\*/.test(a.textContent)){a.textContent+=' *';a.rel='sponsored nofollow noopener';a.title='Werbung'}})};
bookingAn(document);
// Stempelpass fuer Kinder, bleibt nur auf diesem Geraet
var S;try{S=JSON.parse(localStorage.getItem('kfgw-stempel'))||[]}catch(e){S=[]}
var alle=document.querySelectorAll('[data-stempel]');
function male(){alle.forEach(function(x){var an=S.indexOf(x.dataset.stempel)>-1;x.classList.toggle('da',an);if(x.hasAttribute('data-holen'))x.setAttribute('aria-pressed',an);else x.setAttribute('aria-label',x.textContent.trim()+(an?', Stempel gesammelt':', noch kein Stempel'))});
document.querySelectorAll('[data-stempelzahl]').forEach(function(x){x.textContent=S.length+' von '+x.closest('.reisepass').querySelectorAll('[data-stempel]').length});
document.querySelectorAll('[data-stempeltext]').forEach(function(x){x.textContent=S.indexOf(x.closest('.stempel-holen').querySelector('[data-stempel]').dataset.stempel)>-1?'Gestempelt!':'Tippt auf den Stempel!'})}
alle.forEach(function(x){if(x.hasAttribute('data-holen'))x.addEventListener('click',function(){var i=S.indexOf(x.dataset.stempel);if(i<0)S.push(x.dataset.stempel);else S.splice(i,1);try{localStorage.setItem('kfgw-stempel',JSON.stringify(S))}catch(e){}male()})});
if(alle.length)male();
})();
