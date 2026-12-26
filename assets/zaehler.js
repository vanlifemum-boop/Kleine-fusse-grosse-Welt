/* Eigener Seitenzaehler. Sendet nur: welche Seite, ob der Besuch gerade beginnt, wie viele Sekunden sie sichtbar war.
   Keine Cookies, keine Kennung, nichts wird auf dem Geraet gespeichert. Leer lassen = aus. */
(function(){"use strict";
var ZIEL='zaehler/zaehler.php';
if(!ZIEL||location.protocol==='file:'||/\.github\.io$/.test(location.hostname)||!navigator.sendBeacon)return;
var s=location.pathname.split('/').pop()||'index.html',neu=1,t=document.visibilityState==='visible'?Date.now():0,summe=0;
try{if(document.referrer&&new URL(document.referrer).origin===location.origin)neu=0}catch(e){}
function sende(d){navigator.sendBeacon(ZIEL,new URLSearchParams(d))}
sende({s:s,a:1,n:neu});
function stopp(){if(!t)return;summe=Math.min(1800,Math.round((Date.now()-t)/1000));t=0;if(summe>0)sende({s:s,z:summe})}
document.addEventListener('visibilitychange',function(){if(document.visibilityState==='hidden')stopp();else if(!t)t=Date.now()});
addEventListener('pagehide',stopp);
})();
