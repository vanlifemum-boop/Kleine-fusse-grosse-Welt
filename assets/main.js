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
var f=document.querySelector('.film'),h=document.querySelector('.kopf');if(f){var kopf=function(){h.classList.toggle('hell',f.getBoundingClientRect().bottom<80)};addEventListener('scroll',kopf,{passive:true});kopf()}
})();
