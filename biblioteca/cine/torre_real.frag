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

// World-space urban dressing. Each hit participates in the same depth test as smoke.
void prop(vec3 o,vec3 d,vec3 pos,vec3 b,vec3 color,inout float dist,inout vec3 c){
 float r=box(o-pos,d,b);if(r>=dist)return;
 vec3 p=o+d*r-pos; vec3 n=step(b-.002,abs(p))*sign(p);
 c=color*(.75+.53*n.y-.31*n.x+.11*n.z);dist=r;
}
void urban(vec3 o,vec3 d,vec3 sky,float time,inout float dist,inout vec3 c){
 for(int k=0;k<27;k++){
  float f=float(k),id=71.+f;
  vec3 pos=vec3((mod(f,9.)-4.)*32.+H(id)*7.,0.,-39.-floor(f/9.)*51.);
  float h=(5.+floor(8.*H(f*2.+17.))+3.*floor(f/9.))*1.19;
  vec3 b=vec3(10.+4.*H(id+43.),h,10.+H(id+17.)*6.);
  pos.y=h;
  if(k==8)pos=vec3(69.,h,21.);
  if(k==0)pos=vec3(-83.,h,-10.);
  float r=box(o-pos,d,b);
  if(r<dist){
   dist=r;vec3 p=o+d*r-pos;
   bool side=abs(p.x)>b.x-.003;
   float u=side?p.z:p.x;
   float w=u/(1.43+H(id)*1.26),v=(p.y+h)/3.24;
   float wi=floor(w)*17.+floor(v)*93.+id;
   vec2 a=fract(vec2(w,v));
   vec3 wall=mix(vec3(.33,.29,.27),vec3(.69,.64,.56),H(f+4.));
   wall*=.81+.17*N(p*2.)+.08*N(p*vec3(4,.3,4));
   if(a.x>.18&&a.x<.84&&a.y>.19&&a.y<.86){
    wall=vec3(.15,.16,.17)*(.57+.8*H(wi));
    if(H(wi+777.)>.95)wall=vec3(.72,.55,.35);
    if(a.x<.225||a.y>.76||a.x>.79||abs(a.y-.62)<.03)wall*=.46;
   }
   if(a.y<.065||h-p.y<.35)wall*=.73;
   if(v<1.15)wall*=.52;
   c=mix(wall*(side?.53:.88),sky,min(.84,.14+(r-137.)*.0047));
  }
  prop(o,d,pos+vec3(0,h+.55,0),vec3(b.x*.49,.6,b.z*.44),vec3(.45,.42,.37),dist,c);
 }
 if(d.y>.055)return;
 if(d.y<0.){
  float r=-o.y/d.y;
  if(r<dist){
   dist=r;vec3 p=o+d*r;
   vec2 uv=p.xz;
   float s=abs(p.x-24.),a=abs(p.z-21.);
   float wet=F(vec3(uv*.36,3.));
   c=mix(vec3(.13,.135,.14),vec3(.44,.365,.28),wet*wet)+.076*N(p*14.);
   if(min(s,a)>8.){
    c+=.088;
    if(min(fract(p.x*.4),fract(p.z*.4))<.024)c*=.76;
   }
   if(abs(min(s,a)-8.)<.26)c+=.15;
   if((s<7.&&a>8.5&&fract(p.z*.2)<.61&&fract(s*.29)<.047)||(a<7.&&s>8.5&&fract(p.x*.2)<.61&&fract(a*.29)<.047))c+=.31;
   if(a<6.&&abs(s-10.)<1.5&&fract(p.z*.86)<.52)c+=.19;
   c*=.74+.26*smoothstep(9.,19.,max(abs(p.x),abs(p.z)));
   if(time>0.){
    float k=H(dot(floor(p.xz*1.2),vec2(11.,243.)));
    if(k>.78&&length(p.xz-vec2(-2,9))<min(time*22.,28.)*k&&length(fract(p.xz*1.2)-.5)<.11+.2*H(k*27.))c*=.23;
    c+=vec3(1,.42,.12)*exp(-length(p.xz-vec2(-3,14))*.054-time*1.05);
   }
  }
 }
 for(int i=0;i<18;i++){
  float k=float(i);vec3 p=vec3(-76.+k*9.,0,-15.);
  if(i<4)p=vec3(-22.+k*18.,0,29.);
  prop(o,d,p+vec3(0,3.7,0),vec3(.075,3.7,.075),vec3(.17,.158,.135),dist,c);
  prop(o,d,p+vec3(.97,7.4,0),vec3(1.05,.05,.05),vec3(.218),dist,c);
  prop(o,d,p+vec3(2,7.39,0),vec3(.42,.093,.17),vec3(.28),dist,c);
  if(i>=4){
   vec3 q=p+vec3(2,3.1,0)-o;
   float r=dot(q,d);
   float l=length(q-d*r);
   if(r<dist&&l<2.8){
    float n=F((o+d*r)*1.94);
    if(l<1.2+1.75*n){dist=r;c=vec3(.146,.158,.093)*(.3+n)+.045;}
   }
  }
 }
 for(int i=0;i<23;i++){
  float k=float(i);
  vec3 p=vec3(-63.+k*6.,0,-11.-H(37.*k)*4.);
  if(i<7)p=vec3(20.6,0,-55.+k*9.);
  if(i==7)p=vec3(-15.,0,28.);
  if(i==8)p=vec3(46.,0,7.);
  vec3 b=i<7?vec3(.92,.38,2.2):vec3(2.15,.38,.94);
  vec3 paint=mix(vec3(.085,.082,.08),vec3(.66,.65,.62),pow(H(k+19.),3.));
  prop(o,d,p+vec3(0,.27,0),b*vec3(.91,.57,.92),vec3(.06),dist,c);
  prop(o,d,p+vec3(0,.69,0),b,paint,dist,c);
  prop(o,d,p+vec3(0,1.19,0),b*vec3(.72,.7,.79),vec3(.107,.145,.17),dist,c);
  for(int l=0;l<2;l++){
    float signX=l==0?-1.:1.;
    prop(o,d,p+vec3(b.x*.69*signX,.31,0),vec3(.31,.31,b.z*1.02),vec3(.035),dist,c);
    prop(o,d,p+vec3(b.x*.88*signX,.78,b.z),vec3(.18,.069,.032),vec3(.73,.24,.12),dist,c);
  }
  prop(o,d,p+vec3(0,1.485,0),b*vec3(.71,.13,.76),paint,dist,c);
 }
}

void main(){
 vec2 uv=(gl_FragCoord.xy-view.xy*.5)/view.y; uv.y=-uv.y;
 float t=(view.z-1.02)*.695,a=max(0.,t);
 float kick=step(0.,t)*exp(-a*2.7)+.32*exp(-abs(t-3.6)*2.);
 uv+=.004*kick*vec2(sin(t*54.),cos(t*43.));
 vec3 o=vec3(57.-view.z*.49,5.6,112.),z=normalize(vec3(0,23.2-smoothstep(1.,5.,a)*6.,0)-o);
 vec3 x=normalize(cross(z,vec3(0,1,0))),y=cross(x,z);
 vec3 d=normalize(z*1.833+x*uv.x+y*uv.y);
 float j=fract(grain()+H(dot(floor(gl_FragCoord.xy),vec2(13.,75.))));
 vec3 sun=normalize(vec3(-.836,.297,-.535));
 float g=max(dot(d,sun),0.);
 vec3 sky=mix(vec3(.97,.821,.664),vec3(.148,.315,.487),smoothstep(.04,.62,d.y));
 float cloud=F(d*vec3(7,16,6)+vec3(.015*t,5,2))*.79+.21*F(d*vec3(43,55,65));
 sky=mix(sky,mix(vec3(.85,.775,.71),vec3(.42,.385,.355),smoothstep(.52,.74,cloud)),smoothstep(.37,.72,cloud)*.87)+vec3(1,.65,.31)*pow(g,29.)*.67;
 vec3 c=sky;
 float dist=1000.;
 urban(o,d,sky,a,dist,c);
 float flash=step(0.,t)*exp(-a*2.);
 vec3 center=vec3(-4,18,10);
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
  float impact=length(vec2(u+3.,m*3.3-17.));
  bool broken=t>0.&&impact<min(15.,t*45.)*(.67+.55*H(id))&&!side&&p.z>0.;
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
  col*=.78;
  if(abs(h)<1.24&&l>.098&&i<15){
    col*=vec3(.89,.78,.68);
    col+=vec3(.198,.124,.061)*smoothstep(.44,.82,H(floor(u*1.24)+37.))*smoothstep(-1.2,1.1,h);
    if(broken){
      col=vec3(.053,.036,.029)*(.51+N(p*8.));
      if(abs(l-.51+.35*sin(h+id))<.028||abs(h-.68*sin(l+id))<.04)col=vec3(.27,.194,.136);
      if(H(id)>.8&&l>.25+.15*N(p*5.))col+=vec3(.28,.117,.054)*H(id);
    }
  }
  if(broken&&abs(h)>1.22)col*=.45+.63*N(p*7.);
  if(i==16&&h>3.6)col=vec3(1,.1,.02);
  c=col*(side?vec3(.46,.55,.64):vec3(1.11,1.,.88))*(.77+.23*smoothstep(0.,14.,pos.y));
  c+=vec3(1,.37,.08)*exp(-a*1.62)*step(0.,t)*2.15*exp(-length(o+d*r-center)*.115);
  dist=r;
 }
 // Ballistic fragments and embers.
 if(t>0.)for(int i=0;i<640;i++){
  float k=float(i),s=H(k*3.1),u=a-H(k+45.)*.56;
  if(u<0.)continue;
  vec3 vel=vec3((s-.5)*49.,H(k+54.)*27.-9.,H(k+19.)*21.);
  vec3 p=center+vec3(s*12.-6.,H(k+83.)*9.-4.,0)+vel*u-vec3(0,4.905*u*u,0);
  float size=.031+.29*pow(H(k+143.),4.);
  vec3 w=p-o;
  if(p.y<0.)continue;
  float gap=length(cross(w,d));
  if(k<82.&&u<1.69&&gap<1.65&&dot(w,d)<dist){
    vec3 ab=w-d*dot(w,d),vv=vel-vec3(0,9.81*u,0);vv-=d*dot(vv,d);
    float lag=clamp(dot(ab,vv)/max(.01,dot(vv,vv)),0.,.075);
    float delta=length(ab-vv*lag);
    c+=vec3(1.7,.56,.059)*exp(-delta*11.-lag*37.)*min(1.,(1.69-u)*4.);
    c+=vec3(.65,.235,.045)*exp(-gap*3.3);
  }
  if(gap>size*2.)continue;
  mat2 rot=R(u*(s*14.+1.)+k);
  vec3 q=-w,v=d;q.xy=rot*q.xy;v.xy=rot*v.xy;
  float r=box(q,v,size*vec3(1.35,.65,.44));
  if(r<dist){dist=r;c=vec3(.055,.048,.04)+.21*s*abs(cos(u*7.+k));if(k<83.&&u<1.6)c=vec3(1.6,.625,.093);}
 }
 if(t>0.){
  float grow=1.-exp(-a*4.);
  vec3 core=center+vec3(-2.8*a,5.*a,6.*grow);
  vec3 sum=vec3(0);float tr=1.;
  float rr=42.+j*.68;
  for(int i=0;i<242;i++){
   float r=rr;if(r>dist||tr<.008)break;
   vec3 p=o+r*d;
   vec3 q=p-core;
   float dust=length((p-vec3(-3,0,5))*vec3(1.,3.9,1.))/max(.1,min(65.,a*11.));
   float plume=length((p-vec3(-3.*a,24.+6.*a,1.))*vec3(1.2,.58,1.))/max(.1,5.*grow+4.6*a);
   vec3 tail=p-vec3(1.+a*6.,28.+a*13.,-7.);
   tail.x-=.45*tail.y;
   plume=min(plume,length(tail*vec3(.94,.44,1.))/max(.1,6.*grow+3.9*a));
   float hs=length(q)/max(.3,grow*13.+a*2.);
   if(min(min(dust,plume),hs)>1.52){rr+=1.3;continue;}
   float ds=hs<1.46?.29:.73;
   rr+=ds;
   vec3 flow=p-vec3(-1.3*a,a*3.6,a);
   float n=F(flow*.32+N(flow*.145+vec3(0,.8*a,0))*.91);
   float fl=10.;
   if(hs<1.52){
    for(int k=0;k<10;k++){
     float l=float(k);
     vec3 offset=vec3(H(l*16.+15.)-.5,H(l*52.+19.)-.48,H(l+19.)-.42);
     float size=(2.85+H(l+13.)*3.18)*grow+1.13*a;
     float dd=length(q-offset*vec3(15.,22.,11.)*grow)/max(.03,size);
     fl=min(fl,dd);
    }
   }
   float py=1.-fl+(n-.52)*1.07;
   float ash=1.-plume+(n-.55)*1.65;
   float dirt=1.-dust+(F(p*.21-vec3(0,a*.55,a))-.52)*1.85;
   float den=max(py,max(ash,dirt));
   if(den<-.13)continue;
   float fine=F(flow*1.65+vec3(n*3.8));
   den+=(fine-.52)*.46;
   if(den<.0)continue;
   float alpha=1.-exp(-den*ds*(py>0.?2.3:1.1)*grow);
   float lit=clamp(.49+.32*dot(normalize(q),sun)-den*.57+(fine-.5)*.64,.035,1.);
   vec3 smoke=mix(vec3(.067,.059,.055),vec3(.57,.49,.43),lit);
   smoke=mix(smoke,mix(vec3(.24,.192,.15),vec3(.82,.72,.62),.36+.58*lit),smoothstep(-.15,.14,dirt-max(py,ash)));
   float heat=clamp(.59+py*.84-.415*a+(n-.5)*1.97+(fine-.5)*1.89-.12*fl,0.,1.);
   heat*=1.-smoothstep(1.26,1.59,fl);
   vec3 flame=mix(vec3(.31,.083,.021),vec3(1.13,.245,.013),smoothstep(.05,.49,heat));
   flame=mix(flame,vec3(1.43,.76,.165),smoothstep(.49,.84,heat));
   flame=mix(flame,vec3(1.8,1.28,.58),smoothstep(.81,1.,heat));
   smoke+=vec3(.52,.143,.02)*exp(-max(fl-.92,0.)*2.-a*.85);
   sum+=tr*alpha*mix(smoke,flame,smoothstep(.05,.39,heat));tr*=1.-alpha;
  }
  c=c*tr+sum;
  float off=length(cross(core-o,d));
  c+=vec3(1,.44,.11)*exp(-off/14.)*(flash*.73+.13*exp(-a));
 }
 c=(c-.35)*1.053+.35;c*=1.-.215*dot(uv,uv);
 c=mix(c,vec3(dot(c,vec3(.27,.63,.10))),.098);
 gl_FragColor=vec4(c+(j-.5)*.035,1);
}
