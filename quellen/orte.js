// Liest die in Blender gebauten Wahrzeichen (werkzeug/blender/orte.py). Ergebnis: Name -> BufferGeometry, dazu mitte (Hausmitte in mm) und art (Oberflaeche)
import * as THREE from 'three';
export async function orte(pfad='assets/figuren/orte.bin'){
  const a=await fetch(pfad),b=await new Response(a.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),k=new DataView(b).getUint32(0,true),L=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,k))),E={};let o=4+k;
  // Werte liegen spaltenweise, weil sie sich so besser packen lassen
  const lies=(T,n)=>{const q=T.BYTES_PER_ELEMENT*n*3,s=new T(b.slice(o,o+q)),z=new T(n*3);o+=q;for(let i=0;i<n;i++)for(let j=0;j<3;j++)z[i*3+j]=s[j*n+i];return z};
  for(const[name,g,n,m]of L){const p=lies(Int16Array,n),q=new Float32Array(n*3),f=new THREE.Color(),c=new Float32Array(n*3);for(let i=0;i<n*3;i++)q[i]=p[i]/32767*g;const no=lies(Int8Array,n),r=lies(Uint8Array,n);for(let i=0;i<n;i++){f.setRGB(r[i*3]/255,r[i*3+1]/255,r[i*3+2]/255,THREE.SRGBColorSpace);c.set([f.r,f.g,f.b],i*3)}const mi=new Int16Array(b.slice(o,o+n*2));o+=n*2;const ar=new Uint8Array(b.slice(o,o+n));o+=n;
    const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.BufferAttribute(q,3));G.setAttribute('normal',new THREE.BufferAttribute(no,3,true));G.setAttribute('color',new THREE.BufferAttribute(c,3));G.mitte=mi;G.art=ar;G.setIndex(new THREE.BufferAttribute(new Uint16Array(b.slice(o,o+m*2)),1));o+=m*2;E[name]=G}
  return E;
}
