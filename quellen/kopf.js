// Koepfe zeigen immer die passende Originalzeichnung: vorn, halb oder Seite, je nachdem woher man schaut.
// So bleiben Gesichter scharf und unverzerrt. Der Mund wird beim Sprechen im Shader geoeffnet.
import * as THREE from 'three';
const q=new THREE.Quaternion(),v=new THREE.Vector3(),w=new THREE.Vector3(),WINKEL=[0,42*Math.PI/180,Math.PI/2],GRENZE=.42,G2=1.13,H=.09,OFFEN=[0,7,3,2,9,5,2.5,6],glatt=x=>x*x*(3-2*x);
export function kopf(netz,wurzel){
  const d=JSON.parse(netz.userData.kopf||netz.parent.userData.kopf),t=netz.material.map,m=new THREE.MeshBasicMaterial({map:t,transparent:true});t.anisotropy=8;
  const u={a:{value:new THREE.Vector4(1,0,0,1)},b:{value:new THREE.Vector4(1,0,0,1)},mi:{value:0},auf:{value:0},hell:{value:1},mund:{value:d.mund.map(k=>new THREE.Vector4(...k))},saum:{value:new THREE.Vector2(9,10)},kv:{value:new THREE.Vector2(d.ver,d.yk)}};
  m.customProgramCacheKey=()=>'kopf';m.onBeforeCompile=s=>{Object.assign(s.uniforms,{kA:u.a,kB:u.b,kMi:u.mi,kAuf:u.auf,kMund:u.mund,kV:u.kv,kSaum:u.saum,kHell:u.hell});
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 uv1;attribute vec2 uv2;varying vec3 kOrt;').replace('#include <begin_vertex>','#include <begin_vertex>\nkOrt=vec3(uv1*2.-1.,uv2.x);');
    s.fragmentShader=s.fragmentShader.replace('#include <map_pars_fragment>',`#include <map_pars_fragment>
      varying vec3 kOrt;uniform vec4 kA,kB,kMund[2];uniform float kMi,kAuf,kHell;uniform vec2 kV,kSaum;
      vec4 kTafel(float n,vec2 p){return texture2D(map,vec2((n+clamp(p.x*.5+.5,.004,.996))/3.,clamp(p.y,.004,.996)));}
      // k: cos, sin, Zeichnung (0 vorn, 1 halb, 2 Seite), Spiegelung
      vec4 kBild(vec4 k){vec2 p=vec2(kOrt.x*k.w*k.x+(kOrt.y-(k.z<.5?kV.y:0.))*k.y,kOrt.z);if(k.z>1.5||kAuf<.01)return kTafel(k.z,p);
        vec4 mu=k.z<.5?kMund[0]:kMund[1];float e=mu.z/18.,dx=p.x-mu.x,un=(p.y-mu.y)/kV.x-mu.w*dx,h=sqrt(clamp(1.-pow(dx/(mu.z*.8),2.),0.,1.))*kAuf*e,fall=1.-smoothstep(mu.z*.9,mu.z*1.9,un-h);
        float y=un>h?un-h*fall:un>0.?0.:un;vec4 c=kTafel(k.z,vec2(p.x,mu.y+(y+mu.w*dx)*kV.x));float s=e*.7,i=smoothstep(-s,s,un)*smoothstep(-s,s,h-un)*step(.8*e,h);
        vec3 f=vec3(.12,.008,.012);f=mix(f,vec3(.93,.95,.94),step(un,min(h*.42,4.2*e)));f=mix(f,vec3(.66,.12,.13),step(h*.66,un));return vec4(mix(c.rgb,f,i),c.a);}`)
    .replace('#include <map_fragment>','vec4 kc=mix(kBild(kA),kBild(kB),kMi);diffuseColor=vec4(kc.rgb*kHell,clamp((kc.a-.56)/max(fwidth(kc.a),.02)+.5,0.,1.)*(1.-smoothstep(kSaum.x,kSaum.y,kOrt.z)));if(diffuseColor.a<.02)discard;')};
  netz.material=m;
  // Uebergang am Hals: die Zeichnung laeuft weich in den Koerper aus, statt an einer Kante zu enden
  const haut=[];wurzel.traverse(o=>{if(o.isMesh&&o!==netz&&o.geometry.attributes.uv2)haut.push(o)});
  for(const h of haut){const g=h.geometry,z=g.attributes.uv2,ix=g.index,N=[];for(let i=0;i<ix.count;i+=3){const a=ix.getX(i),b=ix.getX(i+1),c=ix.getX(i+2);if(Math.min(z.getX(a),z.getX(b),z.getX(c))<d.saum)N.push(a,b,c)}
    if(!N.length)continue;const g2=new THREE.BufferGeometry();for(const k in g.attributes)g2.setAttribute(k,g.attributes[k]);g2.setIndex(N);const m2=m.clone();m2.onBeforeCompile=s=>{m.onBeforeCompile(s);s.uniforms.kSaum={value:new THREE.Vector2(d.naht,d.saum)}};m2.customProgramCacheKey=()=>'kopf';m2.depthWrite=false;m2.polygonOffset=true;m2.polygonOffsetFactor=m2.polygonOffsetUnits=-2;
    const e=new THREE.SkinnedMesh(g2,m2);e.name='Saum';e.frustumCulled=false;e.renderOrder=1;h.parent.add(e);e.position.copy(h.position);e.quaternion.copy(h.quaternion);e.scale.copy(h.scale);e.bind(h.skeleton,h.bindMatrix)}let kn=null;wurzel.traverse(o=>{if(o.isBone&&o.name==='Kopf')kn=o});wurzel.updateMatrixWorld(true);const ruh=kn.getWorldQuaternion(new THREE.Quaternion()).invert();let bild=-1,seite=1;
  const setz=(z,n,phi)=>{const al=Math.abs(phi),ps=al-(al-WINKEL[n])*.15,s=n?seite:1,vz=n?1:phi>0?-1:1;z.set(Math.cos(ps),Math.sin(ps)*vz,n,s)};
  return{kopf:kn,u,mund:k=>u.auf.value=OFFEN[k]||0,
    // jedes Bild aufrufen: waehlt die Zeichnung nach Blickrichtung, wechselt weich und ohne Flackern
    schau(kam,dt){kn.getWorldQuaternion(q).multiply(ruh).invert();kn.getWorldPosition(v);w.copy(kam.position).sub(v).applyQuaternion(q);const phi=Math.atan2(w.x,w.z),al=Math.abs(phi),G1=d.einseitig&&phi<0?.98:GRENZE;if(al>.2)seite=phi>0?-1:1;
      let n=bild<0?(al<G1?0:al<G2?1:2):bild;if(bild>=0){if(n===0&&al>G1+H)n=1;else if(n===1&&al<G1-H)n=0;else if(n===1&&al>G2+H)n=2;else if(n===2&&al<G2-H)n=1}
      if(n!==bild){if(bild>=0){u.alt=bild;u.mi.value=1}bild=n}if(u.mi.value>0){u.mi.value=Math.max(0,u.mi.value-(dt||1)*7);setz(u.b.value,u.alt,phi)}setz(u.a.value,bild,phi)}}
}
