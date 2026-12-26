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
// Offshore workboat. Wave components in m and s.
float t;
float swell(vec2 p){
 float a=dot(p,vec2(.29,.18))-1.83*t;
 float b=dot(p,vec2(-.16,.48))-2.23*t+1.4;
 float c=dot(p,vec2(.75,.39))-2.88*t;
 return .83*sin(a)+.48*sin(b)+.21*sin(c)-.14*cos(a*2.)-.083*cos(2.*b);
}
float sea(vec2 p){
 return swell(p)+.11*sin(dot(p,vec2(1.38,-.81))-3.96*t)+.056*sin(dot(p,vec2(2.34,2.83))-6.*t)
 +.31*(N(vec3(p*.67,t*.74))-.5);
}
float chop(vec2 p){
 return sea(p)+.13*N(vec3(p*2.7,t*1.13))+.052*N(vec3(p*6.3,t*1.6))+.023*N(vec3(p*17.,2.1*t));
}
vec3 light=normalize(vec3(-.47,.115,-1));
vec3 sky(vec3 d){
 float a=max(dot(light,d),0.);
 vec3 c=mix(vec3(.96,.72,.52),vec3(.16,.32,.48),smoothstep(-.03,.33,d.y));
 float f=F(vec3(d.x*5.+t*.015,d.y*17.,d.z*5.));
 c=mix(c,mix(vec3(.29,.32,.37),vec3(.93,.78,.67),(1.-smoothstep(.35,.7,f))),smoothstep(.35,.7,f)*smoothstep(0.,.11,d.y));
 return c+vec3(1.,.64,.25)*(.48*pow(a,26.)+.55*pow(a,340.)+2.*smoothstep(.99977,.99986,a));
}
vec3 O,D,col;
float nearD;
void part(vec3 center,vec3 b,vec3 paint){
 vec3 q=O-center;
 float r=box(q,D,b);
 if(r>=nearD)return;
 vec3 p=q+D*r;
 vec3 n=step(b-.0007,abs(p))*sign(p);
 col=paint*(.65+.32*n.y+.23*n.z-.33*n.x)*(.94+.11*N(p*12.));
 nearD=r;
}
void ship(){
 vec3 white=vec3(.89,.86,.77),navy=vec3(.044,.082,.115),red=vec3(.94,.24,.066);
 vec3 steel=vec3(.21,.24,.25),glass=vec3(.135,.22,.28);
 float r=box(O-vec3(0,.5,0),D,vec3(10.2,3.4,3.18));
 for(int i=0;i<48&&r<nearD;i++){
  vec3 p=O+D*r;
  float bow=smoothstep(3.,11.,p.x);
  float width=2.95-.34*smoothstep(6.,10.,-p.x)-2.85*bow;
  float edge=2.08+.94*bow;
  float b=max(max(abs(p.z)-width+.22*max(.6-p.y,0.),p.y-edge),max(max(p.x-9.1-.33*p.y,-9.6-p.x),-p.y-2.6));
  if(b<.008){
   float shade=.63+.3*smoothstep(-.6,2.2,p.y)-.23*bow;
   col=red*shade*(.84+.18*N(p*vec3(4,.35,3))+.08*N(p*9.));
   if(p.y<.07)col=navy;
   if(edge-p.y<.27)col=navy*.72;
   if(abs(edge-p.y-.57)<.07)col=white;
   if(abs(p.z)<width-.018&&edge-p.y<.03)col=steel;
   if(length(vec2(p.x-7.5,p.y-1.68))<.19)col=navy;
   nearD=r;break;
  }
  r+=b*.74;
 }
 part(vec3(-.5,2.77,0),vec3(3.3,.79,2.34),white);
 part(vec3(.12,3.64,0),vec3(3.28,.1,2.74),navy);
 part(vec3(.55,4.15,0),vec3(2.38,.55,2.07),white);
 part(vec3(.55,4.96,0),vec3(2.46,.48,2.15),glass);
 part(vec3(.55,5.56,0),vec3(2.79,.14,2.4),white);
 part(vec3(-2.62,4.56,-.55),vec3(.54,1.39,.59),red);
 part(vec3(-2.62,5.85,-.55),vec3(.58,.35,.62),navy);
 for(int i=0;i<7;i++){
  float x=float(i);
  if(i<5){
    float sx=-7.9+2.77*x;
    part(vec3(sx,1.94,2.98),vec3(.035,.77,.043),navy);
    float hit=(3.06-O.z)/D.z;
    vec2 uv=(O+hit*D).xy-vec2(sx,1.24);
    float tire=abs(length(uv)-.344);
    if(hit>0.&&hit<nearD&&tire<.142){nearD=hit;col=navy*(.53+.7*max(0.,uv.y)+.36*(1.-tire/.142));}
  }
  part(vec3(-1.84+x*.8,4.97,0),vec3(.041,.54,2.18),white);
  part(vec3(-3.08+x*.89,2.91,2.35),vec3(.235,.215,.035),navy);
  part(vec3(3.02,4.95,-2.1+x*.7),vec3(.043,.5,.044),white);
 }
 for(int i=0;i<2;i++){
  float s=i==0?1.:-1.;
  part(vec3(-2.,2.8,2.62*s),vec3(7.38,.034,.041),steel);
  for(int k=0;k<16;k++)part(vec3(-9.35+float(k)*.97,2.42,2.62*s),vec3(.028,.4,.028),steel);
  part(vec3(-6.,2.48,s*1.33),vec3(1.58,.42,.54),navy);
  part(vec3(-6.,2.94,s*1.33),vec3(1.62,.064,.57),red);
  part(vec3(-.9,6.77,s*1.84),vec3(.024,1.2,.024),steel);
 }
 part(vec3(.2,7.34,0),vec3(.092,1.78,.092),white);
 part(vec3(.2,7.54,0),vec3(.08,.073,1.48),steel);
 part(vec3(.2,9.59,0),vec3(.03,.73,.03),navy);
 part(vec3(.2,10.34,0),vec3(.09,.1,.09),vec3(2.,.16,.02));
 part(vec3(1.76,6.11,0),vec3(.12,.5,.1),navy);
 part(vec3(1.76,6.62,0),vec3(.52,.095,.13),white);
}
void main(){
 t=view.z;
 vec2 uv=(gl_FragCoord.xy-.5*view.xy)/view.y;uv.y=-uv.y;
 vec3 center=vec3(2.3*(t-4.),0.,0.);
 vec3 o=vec3(17.+1.39*(t-4.),4.6+.35*sin(1.7*t),29.-t*.41);
 vec3 z=normalize(vec3(center.x,2.2,0)-o);
 vec3 x=normalize(cross(z,vec3(0,1,0))),y=cross(x,z);
 vec3 d=normalize(z*1.5+x*uv.x+y*uv.y);
 col=sky(d);nearD=700.;
 float r=1.;
 if(d.y<0.){
  r=(o.y-2.2)/-d.y;
  for(int i=0;i<102&&r<330.;i++){
   vec3 p=o+r*d;
   float dist=p.y-sea(p.xz);
   if(dist<.006){nearD=r;break;}
   r+=max(.025,max(dist*.94,r*.008));
  }
 }
 vec2 a=center.xz;
 float h0=swell(a),h1=swell(a+vec2(6,0)),h2=swell(a-vec2(6,0));
 center.y=.34*h0+.33*(h1+h2);
 O=o-center;D=d;
 mat2 pitch=R(-atan((h1-h2)/12.)),roll=R(atan((swell(a+vec2(0,2))-swell(a-vec2(0,2)))*.115));
 O.xy=pitch*O.xy;D.xy=pitch*D.xy;O.yz=roll*O.yz;D.yz=roll*D.yz;
 float water=nearD;
 if(box(O-vec3(0,4,0),D,vec3(10.5,7.,3.5))<nearD)ship();
 if(nearD==water&&water<600.){
  vec3 p=o+d*water;
  vec2 u=p.xz;
  float e=.022+water*.00066;
  vec3 n=normalize(vec3(chop(u-vec2(e,0))-chop(u+vec2(e,0)),2.*e,chop(u-vec2(0,e))-chop(u+vec2(0,e))));
  vec3 refl=reflect(d,n);
  refl.y=abs(refl.y);
  float fr=pow(1.-clamp(dot(n,-d),0.,1.),4.);
  vec3 deep=mix(vec3(.008,.083,.126),vec3(.035,.405,.43),smoothstep(-1.6,1.6,p.y)*(.55+.45*n.y));
  col=mix(deep,sky(refl),.1+.75*fr);
  col+=vec3(1.,.72,.4)*pow(max(dot(refl,light),0.),280.)*.62;
  vec2 q=u-a;
  float f=F(vec3(u*2.1,t*.95));
  vec2 shadow=q-vec2(1.1,2.3);
  col*=1.-.54*(1.-smoothstep(.64,1.3,length(shadow/vec2(10.4,4.6))));
  float bowfoam=exp(-.35*pow(abs(q.x-8.3),2.)-.54*pow(abs(abs(q.y)-1.6),2.));
  float wake=abs(abs(q.y)-max(.0,(9.6-q.x)*.29));
  float trail=(1.-smoothstep(.1,2.6,wake))*smoothstep(-30.,-4.,q.x)*(1.-smoothstep(7.,10.,q.x));
  trail+=exp(-.076*dot(q*vec2(.5,1.),q*vec2(.5,1.)))*1.65;
  float foam=smoothstep(.63,.98,f+.68*bowfoam+.63*trail+.54*smoothstep(.78,1.6,p.y));
  col=mix(col,vec3(.89,.93,.91)*(.68+.38*f),foam);
  col=mix(col,sky(d),smoothstep(39.,220.,r)*.89);
 }
 col*=1.-.22*dot(uv,uv);
 gl_FragColor=vec4(col+.018*(grain()-.5),1.);
}
