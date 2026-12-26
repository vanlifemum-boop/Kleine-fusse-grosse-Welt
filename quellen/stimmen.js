// Ton zu den Sprechblasen. Gibt es eine Aufnahme (assets/stimmen/{stadt}-{teil}.mp3), wird sie gespielt.
// Sonst liest eine deutsche Stimme vor, die auf dem Geraet installiert ist. Es geht kein Text an fremde Server.
export function stimmen(knopf){
  const sy=window.speechSynthesis,KLANG={Thadeo:[1.55,1],Mama:[1.08,.96],Bobo:[.55,.88]};let an=true,lauf=0,ton=null;try{an=localStorage.getItem('kfgw-ton')!=='0'}catch(e){}
  const eigene=()=>sy?sy.getVoices().filter(v=>/^de/i.test(v.lang)&&v.localService):[];eigene();
  const zeig=()=>{knopf.setAttribute('aria-pressed',an);knopf.setAttribute('aria-label',an?'Ton ist an':'Ton ist aus')};zeig();
  function halt(){lauf++;if(ton){ton.pause();ton=null}if(sy&&(sy.speaking||sy.pending))sy.cancel()}
  let letzte=null;knopf.addEventListener('click',()=>{an=!an;try{localStorage.setItem('kfgw-ton',an?1:0)}catch(e){}zeig();if(!an)halt();else if(letzte&&letzte.da())sprich(...letzte.a)});
  function sprich(ort,teil,text,wer,r){halt();letzte={a:[ort,teil,text,wer,r],da:()=>!document.querySelector('.kw-blase').hidden};if(!an)return;const m=lauf,gilt=()=>m===lauf;
    if(teil&&ort.ton&&ort.ton.includes(teil)){const a=ton=new Audio(`assets/stimmen/${ort.id}-${teil}.mp3`);a.addEventListener('playing',()=>gilt()&&r.los(isFinite(a.duration)?a.duration:0),{once:true});a.addEventListener('timeupdate',()=>gilt()&&!a.ended&&r.weiter());a.addEventListener('ended',()=>gilt()&&r.ende());a.play().catch(()=>{if(gilt())geraet(text,wer,r,gilt)});return}
    geraet(text,wer,r,gilt)}
  function geraet(text,wer,r,gilt){const L=eigene();if(!L.length)return;const u=new SpeechSynthesisUtterance(text),[h,t]=KLANG[wer]||[1,1],frau=/anna|petra|helena|katja|hedda|marlene|vicki|female|weiblich/i,mann=/markus|stefan|yannick|conrad|hans|male|männlich/i;u.voice=(wer==='Bobo'?L.find(v=>mann.test(v.name)&&!/female/i.test(v.name)):L.find(v=>frau.test(v.name)))||L[0];u.lang='de-DE';u.pitch=h;u.rate=t;
    let puls=0;u.onstart=()=>{if(!gilt())return;r.los(0);puls=setInterval(()=>gilt()?r.weiter():clearInterval(puls),200)};u.onend=u.onerror=()=>{clearInterval(puls);if(gilt())r.ende()};setTimeout(()=>gilt()&&sy.speak(u),60)}
  addEventListener('pagehide',halt);document.addEventListener('visibilitychange',()=>document.hidden&&halt());
  return{sprich,halt,get an(){return an}};
}
