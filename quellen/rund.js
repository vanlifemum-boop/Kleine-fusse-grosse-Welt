// Die runde Welt: Alles steht auf einem langen Band. Der Shader legt das Band zur Kugel (Anflug) oder zur sanften Rundung (am Boden).
// Jedes Haus dreht oder senkt sich dabei als Ganzes um seine eigene Mitte. So stehen alle Waende senkrecht und der Boden bleibt rund.
// anker = (Mitte des Hauses, 1 = biegt sich mit wie der Boden, Oberflaeche + 10 wenn Haus)
// hort = (Mitte, Umkreis) des Hauses, das nach dem Antippen huepft
export const WELT={weg:{value:0},rho:{value:20},kipp:{value:1},huepf:{value:1},hort:{value:[0,0]},lang:{value:126.5},jz:{value:null}};
// Jahreszeit je Stadt: jz[k] = (Winter, Herbst). Haeuser und Baeume gehoeren ganz zu ihrer Stadt, der Boden blendet ueber
const JZ=`uniform vec2 jz[11];uniform float lang;vec2 saison(float x){float u=mod(x/(lang/11.)+.5,11.);int i=int(u);return jz[i];}
vec2 saisonW(float x){float u=mod(x/(lang/11.),11.);int i=int(u);float f=smoothstep(.4,.6,fract(u));return mix(jz[i],jz[(i+1)%11],f);}
`;
const KOPF=`attribute vec3 anker;uniform float weg,rho,kipp,huepf,lang;uniform vec2 hort;
vec2 dreh_(vec2 v,float w){float s=sin(w),c=cos(w);return vec2(c*v.x+s*v.y,c*v.y-s*v.x);}
float weite_(){return anker.z>1.5&&anker.z<2.5&&anker.y>.5&&position.x==anker.x?anker.x:mod(anker.x-weg+lang*1.5,lang)-lang*.5;}
vec3 lege_(vec3 p,out float w){float d=weite_(),fest=p.x-anker.x,a=(d+fest*anker.y)/rho;w=a*kipp;float h=p.y;if(anker.z>9.5&&abs(mod(anker.x-hort.x+lang*1.5,lang)-lang*.5)<hort.y)h*=huepf;vec2 q=dreh_(vec2(fest*(1.-anker.y),h),w);return vec3(sin(a)*rho+q.x,cos(a)*rho-rho+q.y,p.z);}
`;
const uni=(s,zeit)=>{Object.assign(s.uniforms,WELT);s.uniforms.zeit=zeit};
export function patch(s,zeit,bunt){uni(s,zeit);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 weh;uniform float zeit;'+KOPF+(bunt?'varying vec3 ort_,nor_;varying float art_;varying vec2 jz_;'+JZ.replace('uniform float lang;',''):''))
  .replace('#include <begin_vertex>',`#include <begin_vertex>
    float bo_=.65+.35*sin(zeit*.5+position.x*.4),w_;transformed.x+=weh.x*bo_*(sin(zeit*1.7+weh.y)+.35*sin(zeit*4.1+weh.y*2.+position.y*3.));transformed.z+=weh.x*.5*cos(zeit*1.3+weh.y);transformed=lege_(transformed,w_);${bunt?'ort_=position;nor_=normal;art_=mod(anker.z,10.);jz_=saison(anker.x);':''}`);
  if(!bunt)return;
  s.vertexShader=s.vertexShader.replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\n{float w0_;lege_(position,w0_);objectNormal.xy=dreh_(objectNormal.xy,w0_);}');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
    varying vec3 ort_,nor_;varying float art_;varying vec2 jz_;
    float zu(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float ra(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(zu(i),zu(i+vec2(1,0)),f.x),mix(zu(i+vec2(0,1)),zu(i+1.),f.x),f.y);}
    // Steinreihen: Ton je Stein und Fuge, in der Ferne weich ausgeblendet
    vec2 stein(vec2 q,vec2 g,float fu){q/=g;float r=floor(q.y);q.x+=.5*mod(r,2.);vec2 i=vec2(floor(q.x),r),f=fract(q),b=fwidth(q)+1e-4;float s=clamp(1.-max(b.x,b.y)*1.6,0.,1.);vec2 k=smoothstep(vec2(0.),b*1.2+fu/g,f)*smoothstep(vec2(0.),b*1.2+fu/g,1.-f);return vec2((zu(i)-.5)*s,(1.-k.x*k.y)*s);}`)
  .replace('#include <color_fragment>',`#include <color_fragment>
    {vec3 n=normalize(nor_);float a=floor(art_+.5);float u=abs(n.x)>abs(n.z)?ort_.z:ort_.x;vec2 q=vec2(u,ort_.y);vec3 c=diffuseColor.rgb;
    float fl=ra(q*1.7)*.6+ra(q*5.1+3.)*.4;
    if(a>.5&&a<1.5){vec2 s=stein(q,vec2(.17,.062),.009);c*=.9+.2*fl+s.x*.42;c=mix(c,vec3(.62,.5,.42),s.y*.42);}
    else if(a>1.5&&a<2.5){float v=abs(n.x)>abs(n.z)?ort_.z:ort_.x;vec2 t=vec2(v,abs(n.y)>.96?ort_.z:ort_.y*1.15);vec2 s=stein(t,vec2(.1,.085),.0);float k=fract(t.y/.085),b=clamp(1.-fwidth(t.y/.085)*1.5,0.,1.),w=clamp(1.-fwidth(t.x/.1)*1.5,0.,1.);c*=.92+.16*fl+s.x*.38;c*=1.-.3*b*smoothstep(.35,.0,k);c*=1.+.16*w*sin(t.x/.1*6.283);}
    else if(a>2.5&&a<3.5){c*=.9+.17*fl;c*=1.-.1*smoothstep(.55,.95,ra(vec2(u*9.,ort_.y*1.3)));}
    else if(a>3.5&&a<4.5){vec2 s=stein(q,vec2(.34,.17),.006);c*=.92+.15*fl+s.x*.13;c*=1.-s.y*.2;}
    else if(a>4.5&&a<5.5){vec2 s=stein(q.yx,vec2(.9,.09),.004);c*=.9+.16*ra(vec2(u*40.,ort_.y*3.))+s.x*.25;c*=1.-s.y*.4;}
    else if(a>5.5&&a<6.5){vec3 o=ort_*7.;float b=ra(o.xy+o.z*.7)*.55+ra(o.zy*2.1+7.)*.45;c*=.68+.66*b;c+=vec3(.09,.11,.0)*smoothstep(.66,.85,b);}
    else if(a>6.5&&a<7.5){c*=.8+.38*ra(vec2(u*42.,ort_.y*4.));c*=1.-.14*smoothstep(.4,.0,fract(ort_.y/.24));}
    else if(a>7.5&&a<8.5){float g=ra(vec2(u*2.3+ort_.x*.7,ort_.y*1.6));c=mix(c,vec3(.5,.72,.86),.16+.5*smoothstep(.5,.8,g));}
    else if(a>8.5){c*=.86+.28*ra(ort_.xy*vec2(.9,1.6))*.6+.12*ra(ort_.xy*4.);}
    if(a>.5&&a<8.5&&a!=6.)c*=.8+.2*smoothstep(.0,.55,ort_.y+.25);
    // Schnee liegt auf allem, was nach oben zeigt, nicht auf Bergen (haben eigenen) und nicht auf Glas
    if(jz_.x>.01){float s=smoothstep(.22,.62,n.y+(ra(ort_.xz*3.1+ort_.y)-.5)*.5)*jz_.x;if(a<.5)s*=.4;if(a>8.5)s=smoothstep(.2,1.6,ort_.y+ra(ort_.xy*.8)*1.4)*.8*jz_.x;c=mix(c,vec3(.86,.92,.98)*(.94+.1*ra(ort_.xz*6.)),s);c=mix(c,c*vec3(.94,.98,1.05),jz_.x*.6);}
    if(jz_.y>.01&&a>8.5)c=mix(c,vec3(.62,.4,.13)*(.8+.5*ra(ort_.xy*1.3)),.55*jz_.y);
    diffuseColor.rgb=c;}`);
}
export function boden_art(s,zeit){uni(s,zeit);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 ort;varying vec2 vor;'+KOPF)
  .replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\n{float w0_;lege_(position,w0_);objectNormal.xy=dreh_(objectNormal.xy,position.x/rho);}')
  .replace('#include <begin_vertex>','#include <begin_vertex>\nfloat a_=position.x/rho;float r_=rho+position.y;transformed=vec3(sin(a_)*r_,cos(a_)*r_-rho,position.z);vor=vec2(sin(a_)*r_,r_*cos(a_));ort=vec3(position.x+weg,r_,position.z);')
  .replace('#include <uv_vertex>','#include <uv_vertex>\nvMapUv.x+=weg/lang;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
    varying vec3 ort;varying vec2 vor;uniform float zeit;${JZ}float zf(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float ra(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(zf(i),zf(i+vec2(1,0)),f.x),mix(zf(i+vec2(0,1)),zf(i+1.),f.x),f.y);}`)
  .replace('#include <map_fragment>',`vec4 bo=texture2D(map,vMapUv);float wa=1.-bo.a;vec2 q=ort.z>3.05?vor*vec2(1.,1.4)+vec2(ort.x-vor.x,0.):vec2(ort.x,ort.z);float fe=ra(q*19.);bo.rgb*=.86+.16*ra(q*9.)*ra(q*2.3+4.)+.2*fe*ra(q*4.+2.);
    {vec2 j=saisonW(ort.x+(ra(q*.8)-.5)*2.);float gr=smoothstep(-.02,.1,bo.g-bo.r);
    // Herbst: Gras wird golden, bunte Blaetter liegen herum
    if(j.y>.01){vec3 he=vec3(bo.g*1.0,bo.g*.74,bo.b*.55);bo.rgb=mix(bo.rgb,he,gr*.62*j.y);vec2 z=q*5.2+vec2(ra(q*2.),0.),i=floor(z),f=fract(z)-.5-vec2(zf(i)-.5,zf(i+7.)-.5)*.55;float w=zf(i+3.)*6.28;f=vec2(f.x*cos(w)-f.y*sin(w),f.x*sin(w)+f.y*cos(w));float bl=smoothstep(.17,.12,length(f*vec2(1.,1.9)))*step(zf(i+11.),.2+.3*ra(q*.6+3.)+.12*gr);float h=zf(i+5.);vec3 lf=h<.35?vec3(.72,.17,.03):h<.7?vec3(.85,.42,.05):vec3(.62,.3,.07);float nahb=clamp(1.3-fwidth(z.x)*2.,0.,1.);bo.rgb=mix(bo.rgb,lf,bl*j.y*nahb);bo.rgb=mix(bo.rgb,vec3(.68,.36,.08),(1.-nahb)*.18*j.y);}
    // Winter: Schnee auf der Wiese, auf dem Weg nur Reste
    if(j.x>.01){float s=ra(q*1.3+5.)*.6+ra(q*4.7)*.4,k=mix(smoothstep(.42,.68,s)*.62,smoothstep(.08,.4,s),gr);k=max(k,smoothstep(2.1,3.3,ort.z)*.95)*j.x;vec3 sn=vec3(.83,.9,.97)*(.93+.1*ra(q*7.));sn+=smoothstep(.93,.99,zf(floor(q*46.)))*.12;bo.rgb=mix(bo.rgb*mix(vec3(1.),vec3(.95,.97,1.02),j.x),sn,k);}}
    float t=zeit,w1=ra(q*vec2(1.1,2.6)+vec2(t*.35,t*.22)),w2=ra(q*vec2(1.7,3.9)-vec2(t*.28,-t*.3)+9.),we=w1*.6+w2*.4;
    vec3 me=mix(vec3(.018,.23,.46),vec3(.07,.46,.63),smoothstep(.25,.75,we));me=mix(me,vec3(.75,.93,.97),smoothstep(.05,.0,abs(w1-w2))*.2*ra(q*.7+t*.1));me+=vec3(1.)*smoothstep(.83,.93,we)*.4;
    float sa=smoothstep(.0,.5,wa)*smoothstep(1.,.62,wa);sa*=.65+.35*sin(t*1.4+ort.x*1.3+w1*5.);me=mix(me,vec3(.94,.99,1.),sa*.9);
    diffuseColor.rgb*=mix(bo.rgb,me,smoothstep(.2,.55,wa));`)}
