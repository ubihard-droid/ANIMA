#version 330 compatibility
uniform vec3 view;
float H(float n){return fract(sin(n)*43758.5453);}
float N(vec3 p){
 vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 float n=dot(i,vec3(1,157,113));
 vec4 a=vec4(n,n+157.,n+113.,n+270.);
 vec4 v=mix(fract(sin(a)*43758.5453),fract(sin(a+1.)*43758.5453),f.x);
 return mix(mix(v.x,v.y,f.y),mix(v.z,v.w,f.y),f.z);
}
float F(vec3 p){
 float s=0.,a=.52;
 for(int i=0;i<5;i++){s+=a*N(p);p=p.yzx*2.06+17.3;a*=.49;}
 return s;
}
mat2 R(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float box(vec3 o,vec3 d,vec3 b){
 vec3 a=-o/d,k=abs(b/d),l=a-k,h=a+k;
 float t=max(l.x,max(l.y,l.z));
 return t<min(h.x,min(h.y,h.z))&&t>0.?t:1e4;
}
float grain(){return fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))+floor(view.z*24.)*.012));}
// Fictional VFX shot. Coordinates in meters, time in seconds.
void main(){
 vec2 uv=(gl_FragCoord.xy-view.xy*.5)/view.y; uv.y=-uv.y;
 float t=view.z-1.38,a=max(0.,t);
 float kick=step(0.,t)*exp(-a*2.7)+.32*exp(-abs(t-3.6)*2.);
 uv+=.009*kick*vec2(sin(t*54.),cos(t*43.));
 vec3 o=vec3(43.-view.z*.66,4.2,86.),z=normalize(vec3(0,25.-smoothstep(1.,5.,a)*6.,0)-o);
 vec3 x=normalize(cross(z,vec3(0,1,0))),y=cross(x,z);
 vec3 d=normalize(z*1.27+x*uv.x+y*uv.y);
 float j=fract(grain()+H(dot(floor(gl_FragCoord.xy),vec2(13.,75.))));
 vec3 sun=normalize(vec3(-.87,.34,-.36));
 float g=max(dot(d,sun),0.);
 vec3 sky=mix(vec3(.95,.78,.62),vec3(.18,.34,.49),smoothstep(.04,.62,d.y));
 float cloud=F(d*vec3(5,13,5)+vec3(.015*t,5,2));
 sky=mix(sky,vec3(.8,.72,.66),smoothstep(.42,.74,cloud)*.8)+vec3(1,.65,.31)*pow(g,13.)*.72;
 vec3 c=sky;
 float dist=1000.;
 for(int k=0;k<4;k++){
  float f=float(k),r=420.-f*86.,p=(d.x*r+o.x)/(19.+f*3.);
  float id=floor(p)+f*47.,h=10.+H(id+5.)*(72.-f*16.);
  float v=o.y+d.y*r;
  if(v<h&&abs(fract(p)-.5)<.43){
   float win=step(.27,fract(p*12.))*step(.42,fract(v*.32));
   c=mix(vec3(.17,.205,.23)*(1.-.48*win+.27*H(id)),sky,.84-.135*f);
   dist=r;
  }
 }
 if(d.y<0.){
  float r=-o.y/d.y;
  if(r<dist){
   vec3 p=o+d*r;dist=r;
   float wet=N(p*vec3(.3,1.,.76));
   c=mix(vec3(.135,.149,.16),sky*.54,wet*wet*.46)+.045*N(p*8.);
   c+=.12*step(.92,fract((p.x+.26*p.z)/11.))*step(.5,fract(p.z*.12));
  }
 }
 float flash=step(0.,t)*exp(-a*2.);
 vec3 center=vec3(-2,21,9);
 for(int i=0;i<17;i++){
  float m=float(i),fall=max(0.,t-.49-abs(m-6.)*.058);
  float drop=min(m*3.04+.85,4.9*fall*fall);
  vec3 b=vec3(13,1.65,9.5),pos=vec3(0,1.65+m*3.3,0);
  if(i>=15){b=i==15?vec3(7,1.5,5):vec3(.105,4,.105);pos.y=i==15?51.:56.;}
  pos.y-=drop; pos.x-=drop*.16;
  mat2 rot=R(-drop*(.004+.002*H(m)));
  vec3 q=o-pos,v=d;q.xy=rot*q.xy;v.xy=rot*v.xy;
  float r=box(q,v,b);
  if(r>=dist)continue;
  vec3 p=q+v*r;
  bool side=abs(p.x)>b.x-.002;
  float u=side?p.z:p.x;
  float l=fract((u+13.)/1.625);
  float id=floor((u+13.)/1.625)+m*37.;
  float h=p.y;
  if(t>0.&&length(vec2(u+2.,m*3.3-19.))<min(10.,t*36.)*(.62+.62*H(id))&&!side&&p.z>0.)continue;
  float stone=.61+.12*N(p*4.)+.08*N(p*vec3(7,.32,7));
  vec3 col=vec3(.81,.74,.65)*stone;
  if(i<15&&abs(h)<1.24&&l>.098){
   col=mix(vec3(.074,.13,.18),sky.zyx*.62,.12+.48*H(id+8.)+.2*smoothstep(-1.,1.,h));
   col*=.63+.37*smoothstep(-1.25,-.8,h);
   if(H(id+13.)>.945)col=vec3(.75,.52,.29);
   if(l<.15||abs(l-.55)<.019||abs(h-.62)<.038)col*=.24;
   if(l<.12||abs(h)>.123e1)col*=.6;
  }else{
   col*=.55+.45*smoothstep(-1.65,-1.48,h);
   if(abs(h-1.3)<.08||abs(h+1.26)<.055)col*=.38;
   if(i==15)col*=.7+.25*step(.5,fract(u*5.));
  }
  if(i==16&&h>3.6)col=vec3(1,.1,.02);
  c=col*(side?vec3(.46,.55,.64):vec3(1.11,1.,.88))*(.77+.23*smoothstep(0.,14.,pos.y));
  c+=vec3(1,.37,.08)*flash*5.*exp(-length(o+d*r-center)*.115);
  dist=r;
 }
 // Ballistic fragments and embers.
 if(t>0.)for(int i=0;i<390;i++){
  float k=float(i),s=H(k*3.1),u=a-H(k+45.)*.56;
  if(u<0.)continue;
  vec3 vel=vec3((s-.5)*49.,H(k+54.)*27.-9.,H(k+19.)*21.);
  vec3 p=center+vec3(s*12.-6.,H(k+83.)*9.-4.,0)+vel*u-vec3(0,4.905*u*u,0);
  float size=.038+.36*pow(H(k+143.),4.);
  vec3 w=p-o;
  if(p.y<0.||length(cross(w,d))>size*2.)continue;
  mat2 rot=R(u*(s*14.+1.)+k);
  vec3 q=-w,v=d;q.xy=rot*q.xy;v.xy=rot*v.xy;
  float r=box(q,v,size*vec3(1.35,.65,.44));
  if(r<dist){dist=r;c=vec3(.055,.048,.04)+.21*s*abs(cos(u*7.+k));if(k<95.&&u<1.6)c=vec3(3,1,.13);}
 }
 if(t>0.){
  float grow=1.-exp(-a*3.4),rad=3.+grow*10.+a*1.48;
  vec3 core=center+vec3(-2.2*a,4.6*a,3.*grow);
  vec3 sum=vec3(0);float tr=1.;
  float stepLen=1.06+min(a*.12,.5);
  for(int i=0;i<98;i++){
   float r=12.+(float(i)+j)*stepLen;if(r>dist||tr<.018)break;
   vec3 p=o+r*d;
   vec3 q=p-core;
   float fire=length(q*vec3(.92,1.07,1.13))/rad;
   float pl=length((p-vec3(0,10,0))*vec3(1,.68,1))/max(1.,min(24.,(a-.65)*8.));
   float dust=length(vec3(p.x+3.,p.y*3.2,p.z))/max(1.,min(62.,(a-1.)*13.));
   float field=min(fire,min(pl,dust));
   if(field>1.54)continue;
   float ash=smoothstep(-.36,.36,fire-min(pl,dust)); vec3 coord=(p-.48*core)*.19;
   coord.y-=a*.62;
   float n=F(coord+N(coord*.68+vec3(0,a*.52,0))*1.45);
   float den=1.-field+(n-.53)*1.88;
   if(den<0.)continue;
   float alpha=1.-exp(-den*stepLen*.92*grow);
   float light=clamp(.52+.5*dot(normalize(q),sun)-den*.64+(n-.5)*.8,.04,1.);
   vec3 smoke=mix(vec3(.076,.068,.07),vec3(.62,.54,.47),light);
   smoke=mix(smoke,mix(vec3(.25,.205,.175),vec3(.82,.735,.62),clamp(.78-den*.78,0.,1.)),ash);
   float heat=clamp(1.52-.93*fire-a*.54+(n-.55)*2.85,0.,1.);
   vec3 flame=mix(vec3(.88,.094,.006),vec3(1.62,.54,.035),smoothstep(.12,.68,heat));
   flame=mix(flame,vec3(1.74,1.31,.73),smoothstep(.64,1.,heat));
   sum+=tr*alpha*mix(smoke,flame,smoothstep(.04,.42,heat));tr*=1.-alpha;
  }
  c=c*tr+sum;
  float off=length(cross(core-o,d));
  c+=vec3(1,.44,.11)*exp(-off/(rad*1.3))*(flash*1.69+.18*exp(-a));
 }
 c=(c-.35)*1.1+.35;c*=1.-.26*dot(uv,uv);
 gl_FragColor=vec4(c+(j-.5)*.029,1);
}
