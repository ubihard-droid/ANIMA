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
// ANIMA  /  CALLE DE LA BRUMA    world in metres, seconds
const float PI=3.14159265;
float t,phase,heading;
vec3 actor;
float sat(float v){return clamp(v,0.,1.);}
float sq(float a){return a*a;}
float bell(float x,float s){return exp(-sq(x/s));}
vec3 path(float s,out float angle){
 float r=1.85;
 angle=clamp(s/r,0.,PI*.5);
 return vec3(r*(1.-cos(angle))+max(0.,s-r*PI*.5),0.,r*(1.-sin(angle))-min(s,0.));
}
float ell(vec3 p,vec3 b){return (length(p/b)-1.)*min(b.x,min(b.y,b.z));}
float sd(vec3 p,vec3 b,float f){
 vec3 k=abs(p)-b;return length(max(k,0.))+min(max(max(k.x,k.y),k.z),0.)-f;
}
float cap(vec3 p,vec3 a,vec3 b,float r){
 vec3 v=b-a,q=p-a;return length(q-v*sat(dot(q,v)/dot(v,v)))-r;
}
float joinD(float a,float b,float k){float h=sat(.5+.5*(b-a)/k);return mix(b,a,h)-k*h*(1.-h);}
void put(inout vec2 best,float d,float id){if(d<best.x)best=vec2(d,id);}
vec3 localPos(vec3 p){p-=actor;p.xz=R(-heading)*p.xz;return p;}
vec3 sway(vec3 p){
 p.x-=.031*sin(phase)*smoothstep(.0,1.,p.y);
 p.y-=.015*cos(phase*2.)*smoothstep(.1,.9,p.y);
 p.z+=.05*max(0.,p.y-.91);p.xz=R(.071*sin(phase)*smoothstep(.7,1.38,p.y))*p.xz;
 return p;
}
// A silk kosode, layered collars, otaiko knot and traditional coiffure.
vec2 woman(vec3 pos){
 vec3 p=sway(pos);float h=p.y,w=sin(phase);
 vec2 res=vec2(3.,0.);
 if(h<.43){
  for(int j=0;j<2;j++){
   float side=j==0?-1.:1.,stride=side*sin(phase);
   float lift=max(0.,side*cos(phase));
   vec3 q=pos-vec3(side*.072,.041+.067*lift,-.23*stride);
   q.yz=R(-lift*.14)*q.yz;
   put(res,sd(q,vec3(.037,.018,.083),.018),8.);
   put(res,ell(q-vec3(0,.055,0),vec3(.046,.042,.11)),4.);
   put(res,cap(q,vec3(0,.057,.047),vec3(0,.275,.19*stride),.04),4.);
  }
 }
 float blend=1.-smoothstep(.09,.83,h);
 float hem=.158+.013*sin(phase*2.+p.x*16.)+.009*cos(p.x*42.);
 float folds=sin(atan(p.z,p.x)*11.+h*3.+.52*w)+.4*cos(p.x*60.+h*3.);
 vec2 wide=vec2(.165+.034*blend+.026*bell(h-.77,.19)+.007*folds,.141+(.059+.095*abs(w))*blend+.009*folds);
 float skirt=(length((p.xz-vec2(0,.025*blend))/wide)-1.)*.152;
 put(res,max(skirt,max(hem-h,h-1.014)),1.);
 vec3 u=p-vec3(0,1.18,0);
 float coat=ell(u,vec3(.218,.279,.146));
 coat=joinD(coat,ell(u-vec3(0,.146,0),vec3(.258,.084,.13)),.045);
 put(res,coat,1.);
 for(int j=0;j<2;j++){
  float side=j==0?-1.:1.;
  vec3 q=p-vec3(side*.251,1.056,.01+.10*w*side);
  q.xy=R(-side*.131)*q.xy;q.yz=R(.16+.22*w*side)*q.yz;
  float sleeve=sd(q-vec3(0,0,.025),vec3(.024,.245+.012*sin(q.z*22.),.116+.019*sin(h*12.)),.057);
  put(res,sleeve,1.);
  put(res,ell(p-vec3(side*.276,.783,-.146+.114*w*side),vec3(.033,.068,.033)),3.);
 }
 put(res,max(ell(vec3(p.x,0,p.z),vec3(.193,.3,.172)),abs(h-1.06)-.118),2.);
 put(res,sd(p-vec3(0,1.086,.181),vec3(.147,.119,.039),.039),2.);
 put(res,sd(p-vec3(0,1.195,.213),vec3(.163,.027,.043),.023),2.);
 put(res,sd(p-vec3(.014,.939,.183),vec3(.141,.032,.028),.015),2.);
 put(res,cap(p,vec3(0,1.328,-.016),vec3(0,1.548,-.017),.073),3.);
 put(res,ell(p-vec3(0,1.553,-.017),vec3(.108,.147,.113)),3.);
 for(int j=0;j<2;j++){
  float s=j==0?-1.:1.;
  put(res,cap(p,vec3(s*.087,1.433,-.05),vec3(s*.021,1.327,.123),.026),4.);
  put(res,cap(p,vec3(s*.117,1.40,-.045),vec3(s*.022,1.298,.128),.029),1.);
 }
 vec3 b=p-vec3(0,1.636,.013);
 float hair=ell(b,vec3(.141,.131,.143));
 hair=joinD(hair,ell(vec3(abs(b.x)-.102,b.y+.035,b.z-.028),vec3(.065,.081,.099)),.019);
 hair=joinD(hair,ell(b-vec3(0,-.023,.114),vec3(.123,.079,.065)),.019);
 hair=joinD(hair,ell(b-vec3(0,.071,.111),vec3(.102,.064,.089)),.015);
 put(res,hair,5.);
 put(res,cap(b,vec3(-.207,.112,.154),vec3(.13,.026,.149),.006),6.);
 put(res,cap(b,vec3(-.122,.052,.183),vec3(.195,.103,.123),.004),6.);
 for(int k=0;k<4;k++){
  float a=float(k)*1.57;
  vec3 f=b-vec3(-.139+.024*cos(a),.037+.026*sin(a),.127);
  put(res,length(f)-.023,k==1?4.:7.);
 }
 put(res,cap(b,vec3(-.083,.008,.161),vec3(.083,.008,.161),.011),7.);
 put(res,cap(b,vec3(-.156,.028,.126),vec3(-.16,-.093,.132+.014*w),.006),6.);
 put(res,length(b-vec3(-.16,-.094,.132+.014*w))-.011,7.);
 return res;
}
float bloom(vec2 q,float k){
 float a=atan(q.y,q.x);
 return 1.-smoothstep(.28,.34,length(q)-.072*cos(5.*a+k));
}
vec3 silk(vec3 p,float id){
 float h=p.y;
 vec2 u=vec2(p.x+.33*p.z,h); if(id==1.&&h<.90)u.x=.209*atan(p.x,p.z);
 float detail=N(p*155.);
 if(id==1.){
  float bands=sin(14.*h+8.*u.x+sin(u.x*13.));
  vec3 c=mix(vec3(.183,.008,.029),vec3(.696,.022,.046),.68+.25*bands);
  if(h<.163||abs(h-.79)<.014)c*=vec3(.44,.29,.38);
  for(int i=0;i<2;i++){
   float j=float(i);
   vec2 a=R(.55+j*.38)*u*(10.+j*9.)+j*5.;
   vec2 cell=floor(a);
   float k=H(dot(cell,vec2(17.,81.))+j*3.);
   vec2 q=fract(a)-.5;
   if(k<.42+.24*smoothstep(.6,1.,h)&&h>.34)continue;
   q+=.12*vec2(sin(k*91.),cos(k*75.));
   float pattern=bloom(q*(1.+.52*k),k*20.);
   vec3 flower=mix(vec3(.99,.54,.135),vec3(1.,.904,.72),step(.59,k));
   c=mix(c,flower,pattern*.92);
   c=mix(c,vec3(.67,.226,.04),1.-smoothstep(.038,.082,length(q)));
  }
  float seam=abs(h-.201-.015*cos(u.x*27.));
  if(seam<.006||abs(seam-.013)<.002)c=vec3(.83,.479,.115);
  c*=.82+.18*sin(77.*u.x+1.64*sin(3.94*h)+.3*sin(phase));
  return c*(.87+.2*detail);
 }
 if(id==2.){
  vec2 q=R(.785)*u*25.;
  float m=0.;
  vec3 c=vec3(.127,.072,.038);
  for(int i=0;i<2;i++){
   vec2 w=u*vec2(14.,14.)+float(i)*.5;
   float r=length(fract(w)-.5);
   if(r<.48)c=mix(vec3(.118,.059,.028),vec3(.892,.604,.217),smoothstep(.27,.83,.5+.5*cos(54.*r)));
  }
  if(abs(h-1.05)<.013)c=vec3(.99,.624,.14);
  if(abs(h-1.194)<.017||abs(h-1.004)<.012)c=vec3(.84,.115,.051);
  return c*(.79+.24*detail);
 }
 if(id==3.)return vec3(.94,.772,.653);
 if(id==4.)return vec3(1.,.965,.865);
 if(id==5.)return vec3(.029,.017,.022)*(.9+.42*detail+.29*sin(atan(p.z,p.x)*172.+h*20.));
 if(id==6.)return vec3(1.,.716,.225);
 if(id==7.)return vec3(.995,.073,.046);
 return vec3(.17,.074,.039);
}

vec3 amber=vec3(1.,.38,.101);
vec3 mist=vec3(.173,.324,.429);
vec3 horizon(vec3 d){
 return mix(vec3(.413,.572,.64),vec3(.061,.134,.253),smoothstep(.08,.83,d.y))+.065*F(d*vec3(5,15,5)+t*.01);
}
float bank(vec3 p){
 float w=smoothstep(4.15,9.28,p.x+.69*sin(p.z*1.5+t*.71)+1.53*F(p*.51+vec3(.21*t,.08*t,0)));
 return w;
}
vec3 fog(vec3 c,float r,vec3 p){
 float b=bank(p);
 float f=.037*r+b*(6.1+F(p*.68+vec3(0,.17*t,t*.11))*.75);
 float low=1.-smoothstep(-.1,1.32,p.y);
 f+=low*(.023*r+.47*b)*F(p*vec3(.46,1.45,.41)+vec3(.18*t,.1*t,.08*t));
 vec3 tint=mix(mist,vec3(.413,.572,.64),b);
 float flame=smoothstep(.82,1.47,c.r);
 f*=1.-flame*.73*exp(-r*.125);
 return mix(c,tint,1.-exp(-f));
}
float repeatdist(float x,float n){return abs(mod(x+n*.5,n)-n*.5);}
float crest(vec2 p){
 float r=length(p);
 float m=bell(r-.127,.008);
 for(int i=0;i<5;i++){
  vec2 s=R(1.256637*float(i))*p;
  m+=1.-smoothstep(.9,1.,length((s-vec2(.066,0))/vec2(.039,.026)));
 }
 return sat(m);
}
float best;vec3 rgb;vec3 glow;
void hit(float r,vec3 c){if(r>0.&&r<best){best=r;rgb=c;}}
vec3 timber(vec2 uv){
 float w=N(vec3(uv*vec2(24.,1.6),1.))*.35+N(vec3(uv*vec2(79.,5.),1.))*.22;
 return vec3(.13,.062,.035)*(.45+w);
}
void side(vec3 o,vec3 d,float start,float salt){
 // Surface is at local x=0, street on the positive side.
 if(d.x>=-.00005&&o.x>1.03)return;

 // Plants and small wood-framed andon lamps along the gutter.
 if(d.y<.13)for(int k=0;k<5;k++){
  float id=floor(max(o.z-start,0.)/3.55)+float(k-1)*(d.z>0.?1.:-1.);
  if(id<0.)continue;
  float key=H(id+salt);
  vec3 anchor=vec3(.444,0.,start+id*3.55+3.11);
  vec3 v=anchor-o;
  float rr=dot(d,v);
  if(rr>best+1.2||rr<-.4||length(cross(v,d))>1.88)continue;
  if(key>.54){
   vec3 q=o-anchor-vec3(0,.34,0);
   float dist=box(q,d,vec3(.155,.34,.155));
   if(dist<best){
    vec3 h=q+d*dist;
    float h0=max(abs(h.z),abs(h.x));
    float frame=min(abs(h.x),abs(h.z));
    vec2 a=vec2(h.z+h.x,h.y);
    vec3 paper=vec3(1.6,.877,.362)*(.68+.26*N(h*27.));
    if(frame>.129||abs(h.y)>.209||abs(h.y)<.012)paper=vec3(.131,.051,.021);
    hit(dist,paper);
   }
   hit(box(q-vec3(0,.322,0),d,vec3(.205,.038,.205)),vec3(.086,.046,.035));
   if(rr<best+.45)glow+=amber*.206*exp(-length(cross(d,v+vec3(0,.35,0)))*3.42);
  }else{
   vec3 q=o-anchor;
   hit(box(q-vec3(0,.151,0),d,vec3(.211,.151,.482)),vec3(.115,.071,.047));
   hit(box(q-vec3(0,.304,0),d,vec3(.229,.026,.506)),vec3(.23,.117,.061));
   for(int j=0;j<10;j++){
    float l=float(j),y0=.44+H(l+salt)*.57;
    vec3 center=vec3(.096*sin(l*12.),y0,.414*sin(2.65*l));
    vec3 b=center-q;
    float a=dot(b,d);
    if(a<0.||a>best+.23||length(b-d*a)>.294)continue;
    vec3 v=b-d*a;
    float n=N(v*56.+l);
    if(length(v)<.123+.156*n){
     hit(a-.12*n,vec3(.111,.219,.129)*(.16+.8*n+.25*y0)+vec3(.098,.034,.003)*max(0.,-v.y*7.));
    }
    float g=(center.x-q.x)/d.x;
    vec3 pt=q+d*g;
    if(g>0.&&g<best&&abs(pt.z-center.z)<.012&&pt.y<y0&&pt.y>.3)hit(g,vec3(.059,.049,.021));
   }
  }
 }
 float base=-o.x/d.x;
 if(base>0.&&base<best){
  vec3 p=o+d*base;
  float u=p.z-start,h=p.y;
  if(u>=0.&&h>-.01&&h<6.16){
   float id=floor(u/3.55)+salt;
   float q=mod(u,3.55);float z=min(q,3.55-q);
   float v=mod(h,3.03);
   vec3 c=timber(vec2(u,h));
   float k=H(id+38.);
   float b=.19+.95*pow(H(id+7.),1.45);
   if(h>3.)b=H(id-2.)<.39?.46:.055;
   if(v<.36)c=vec3(.088,.087,.095)*(.73+.36*N(p*13.));
   else if(v<2.63&&z>.135){
    vec2 a=vec2(q,v);
    float paper=.77+.21*N(vec3(a*3.,id))+.055*N(p*60.);
    float shadow=1.-.65*smoothstep(1.23,2.62,v);
    float lattice=min(repeatdist(q,.1479)-.014,repeatdist(v,.297)-.012);
    if(k>.62&&h<3.)lattice=min(repeatdist(q,.089)-.024,repeatdist(v,.72)-.018);
    vec3 light=b*mix(vec3(1.41,.594,.174),vec3(1.17,.87,.53),k*k)*paper*shadow;
    light*=.78+.22*cos(a.x*5.+id);light*=.26+.74*smoothstep(.25,1.42,v);
    if(lattice>0.&&repeatdist(q,.8875)>.037)c=mix(c,light,smoothstep(.0,.008,lattice));
    else c+=vec3(.068,.027,.008)*b; c=mix(c,light*.61,smoothstep(7.,21.,base)*.83);
   }
   if(h<2.57&&k<.32){
    float plank=repeatdist(q,.125);
    c=timber(vec2(q,h))*(.62+.37*step(.007,plank));
    if(h>1.03&&h<1.83&&z>.44&&plank>.019)c=vec3(.55,.225,.07)*(.6+.4*N(p*13.));
    if(h<.35)c*=.58;
   }
   if(z<.07||abs(v-2.65)<.08||abs(v-.33)<.042)c=timber(vec2(q,h))*.8;
   if(h>5.62)c*=.55;
   c+=amber*.23*exp(-1.75*length(vec2(q-.51,h-2.1)));
   hit(base,c);
  }
 }
 // Recessed doors, noren, projecting rafters and tiled eaves.
 for(int k=0;k<2;k++){
  float level=float(k)*3.04;
  float r=(level+2.84-.24*o.x-o.y)/(d.y+.24*d.x);
  vec3 p=o+r*d;
  float u=p.z-start;
  if(r>0.&&r<best&&p.x>-.07&&p.x<.91&&u>=0.){
   float seam=repeatdist(u,.174);
   vec3 tile=vec3(.113,.105,.105)*(.49+.42*seam/.087+.31*H(floor(u/.174)));
   if(d.y>0.)tile=timber(vec2(u,p.x))*(.65+.62*step(.025,seam));
   hit(r,tile);
  }
  r=(.916-o.x)/d.x;p=o+r*d;u=p.z-start;
  if(r>0.&&r<best&&u>=0.&&abs(p.y-level-2.64)<.103+.022*sin(36.*u)){
   vec3 eave=vec3(.069,.057,.056);
   if(p.y-level>2.70)eave+=vec3(.073,.098,.116)*(.4+.6*cos(36.*u));
   hit(r,eave);
  }
  r=(.13-o.x)/d.x;p=o+r*d;u=p.z-start;
  if(r>0.&&r<best&&u>=0.&&p.y>0.&&p.y<5.81&&repeatdist(u,3.55)<.085)hit(r,timber(p.zy)*1.55);
 }
 float r=(.231-o.x)/d.x;vec3 p=o+r*d;
 float u=p.z-start;float j=floor(u/3.55),q=mod(u,3.55);
 if(r>0.&&r<best&&u>=0.&&q>.82&&q<3.22&&mod(j+salt,3.)!=1.){
  float l=mod(q-.82,.6)-.3;
  float h=p.y+.041*sin(q*7.+t*1.24)*sat((2.5-p.y)*1.22);
  if(abs(l)<.293&&h>1.69&&h<2.51){
   vec3 cloth=mod(j+salt,4.)<2.?vec3(.044,.095,.131):vec3(.26,.027,.025);
   float mark=crest(vec2(l,h-2.08));
   vec3 c=mix(cloth,vec3(.898,.751,.546),mark);
   c*=.72+.21*sin(q*24.)+.09*N(p*105.);
   hit(r,c);
  }
 }
 // Lanterns attached to individual shop fronts.
 for(int i=0;i<7;i++){
  float index=floor(max(o.z-start,0.)/3.55)+float(i-1)*(d.z>0.?1.:-1.);
  if(index<0.)continue;
  float rnd=H(index*11.+salt);
  vec3 lamp=vec3(.696,2.12+.086*rnd,start+.48+index*3.55);
  vec3 w=lamp-o;float a=dot(w,d);
  if(a<=.0||a>best+1.)continue;
  float m=length(w-d*a);
  if(m>.99)continue;
  vec3 light=mix(vec3(1.,.186,.033),vec3(1.,.576,.209),smoothstep(.33,.69,rnd));
  if(a<best+.24){
   glow+=light*(.246*exp(-m*3.65)+.33*exp(-m*9.))*exp(-a*.063-3.2*bank(vec3(a*.78,0,0))*smoothstep(.0,1.,salt-27.));
  }
  vec3 b=vec3(.197,.311,.197);
  vec3 A=d/b,B=-w/b;
  float h=dot(A,B),den=dot(A,A),disc=h*h-den*(dot(B,B)-1.);
  if(disc>0.){
   float t0=(-h-sqrt(disc))/den;
   vec3 v=d*t0-w;
   float bands=.86+.14*sin(v.y*202.);
   vec3 lit=light*(1.42+.62*bell(v.y,.137))*bands;
   if(abs(v.y)>.251)lit=vec3(.09,.042,.027);
   if(abs(v.y)<.17){
    float k=crest(vec2(atan(v.z,v.x)*.16,v.y)*1.28);
    lit*=1.-.89*k;
   }
   hit(t0,lit);
  }
  r=box(o-lamp-vec3(0,.394,0),d,vec3(.01,.106,.01));
  hit(r,vec3(.105,.067,.055));
  r=box(o-lamp+vec3(0,.379,0),d,vec3(.015,.09,.015));
  hit(r,vec3(.51,.094,.018));
 }
}
void city(vec3 o,vec3 d){
 best=100.;rgb=horizon(d);glow=vec3(0);
 side(o+vec3(2.65,0,0),d,-2.77,12.);
 side(vec3(2.65-o.x,o.y,o.z),vec3(-d.x,d.y,d.z),2.77,19.);
 side(vec3(o.z+2.77,o.y,o.x),d.zyx,-2.65,29.);
 side(vec3(2.77-o.z,o.y,o.x),vec3(-d.z,d.y,d.x),2.65,37.);
}

vec3 figure(vec3 o,vec3 d,float limit,vec3 under,bool reflection){
 vec3 ro=localPos(o),rd=d;rd.xz=R(-heading)*rd.xz;
 float r=box(ro-vec3(0,.94,0),rd,vec3(.562,.937,.569));
 if(r>=limit)return under;
 float end=min(limit,r+1.75);
 for(int i=0;i<78;i++){
  vec3 p=ro+r*rd;
  vec2 value=woman(p);
  if(value.x<.00088+r*.0001){
   vec3 w=o+r*d;
   vec3 q=sway(p);
   vec3 c=silk(q,value.y);
   if(!reflection){
    vec2 e=vec2(.00145,0);
    vec3 n=normalize(vec3(woman(p+e.xyy).x-woman(p-e.xyy).x,woman(p+e.yxy).x-woman(p-e.yxy).x,woman(p+e.yyx).x-woman(p-e.yyx).x));
    vec3 L=normalize(vec3(-.86,.59,.32));
    float rim=pow(1.-sat(dot(n,-rd)),3.);
    float rough=.86+.14*N(p*96.);
    float lamp=.65+.35*cos(1.78*(t*1.14+.33));
    vec3 illum=vec3(.424,.394,.472)+vec3(1.04,.583,.274)*max(0.,dot(n,L))*lamp+vec3(.15,.24,.33)*sat(n.y);
    c*=illum*rough;
    c+=vec3(1,.506,.233)*rim*.308+vec3(.13,.13,.17)*pow(sat(dot(n,normalize(L-rd))),16.);
    if(value.y==5.)c+=vec3(.119,.117,.145)*pow(sat(dot(n,normalize(vec3(.19,1.,.48)-rd))),11.);
    if(value.y==6.)c+=vec3(.78,.48,.156)*pow(sat(dot(n,normalize(L-rd))),4.);
    c*=.65+.35*smoothstep(0.,.25,p.y);
   }else c*=.57;
   best=r;
   return mix(fog(c,r,w),under,smoothstep(6.8,9.,actor.x));
  }
  r+=max(.0009,value.x*.76);
  if(r>end)break;
 }
 return under;
}
vec3 street(vec3 o,vec3 d,float r){
 vec3 p=o+r*d;
 vec2 u=p.xz;
 if(p.x>2.5)u=p.zx;
 vec2 tile=u*vec2(1.55,2.61);
 tile.x+=.5*mod(floor(tile.y),2.);
 vec2 f=fract(tile),m=min(f,1.-f);
 float edge=smoothstep(.007,.042,min(m.x,m.y));
 float key=H(dot(floor(tile),vec2(17.,73.)));
 float a=F(p*5.);
 vec3 stone=vec3(.142,.147,.17)*(.62+.58*key)*(.52+.65*a+.38*N(p*118.))*mix(.36,1.,edge);
 float e=.007;
 vec2 g=vec2(N(p*28.+vec3(.28,0,0))-N(p*28.-vec3(.28,0,0)),N(p*28.+vec3(0,0,.28))-N(p*28.-vec3(0,0,.28)));
 vec3 n=normalize(vec3(g.x*.041,1.,g.y*.058)+vec3(.012*sin(p.x*17.),0,.018*sin(p.z*13.)));
 vec3 refl=reflect(d,n);
 city(p+vec3(0,.004,0),refl);
 vec3 c=best<99.?fog(rgb,best,p+best*refl):rgb;
 c+=glow;
 c=figure(p+vec3(0,.004,0),refl,best,c,true);
 float wet=smoothstep(.25,.69,F(p*1.28));
 float fr=.20+.56*pow(1.-sat(-d.y),3.);
 stone+=c*(.46+1.07*wet)*fr*(.39+.61*edge);
 vec2 pa=u*3.;
 vec2 pc=floor(pa);
 float seed=H(dot(pc,vec2(36.,23.)));
 vec2 petal=R(seed*76.)*(fract(pa)-.5);
 float radius=length(petal*vec2(.62,1.));
 if(seed<.08+.41*smoothstep(1.12,1.89,abs(u.x))&&radius<.041)stone+=vec3(.72,.369,.32)*(.4+.49*wet);
 float q=length((p-actor).xz*vec2(1.,.66));
 stone*=1.-.72*exp(-q*3.4);
 if(abs(u.x)>1.68&&abs(u.x)<1.81)stone*=.58+.21*step(.4,fract(u.y*8.));
 return fog(stone,r,p);
}
void main(){
 t=view.z;phase=5.45*t;
 float s=t*1.14-5.9;
 actor=path(s,heading);
 float camAngle,ignore;
 float stop=smoothstep(5.2,7.7,s);
 float track=s-3.27-.5*sq(clamp(s-5.25,0.,3.))/3.-max(0.,s-8.25);
 vec3 o=path(track,camAngle);
 vec3 right=vec3(cos(camAngle),0,sin(camAngle));
 o+=right*(-.22+.053*sin(4.93*t)*(1.-stop));
 o.y=1.44+.022*sin(9.86*t)*(1.-stop);
 vec3 target=path(s-.19,ignore);
 target.y=.954+.24*stop;
 vec3 z=normalize(target-o);
 vec3 x=normalize(cross(z,vec3(0,1,0))),y=cross(x,z);
 vec2 uv=(gl_FragCoord.xy-.5*view.xy)/view.y;uv.y=-uv.y;
 uv=R(.005*sin(4.93*t+.25)*(1.-stop))*uv;
 uv.x+=.047*sin(.61*t)+.078*sin(2.*camAngle);
 vec3 d=normalize(z*1.19+x*uv.x+y*uv.y);
 city(o,d);
 float dist=best;
 vec3 c=dist<99.?fog(rgb,dist,o+dist*d):mix(rgb,vec3(.413,.572,.64),smoothstep(.33,.95,d.x));
 vec3 halo=glow;
 float ground=d.y<-.0001?-o.y/d.y:1e4;
 if(ground<dist){dist=ground;c=street(o,d,dist);}
 best=dist;
 c=figure(o,d,dist,c,false);
 c+=halo*.79*mix(1.,.65,smoothstep(1.,5.,o.x));
 // Drifting petals against the passing buildings.
 for(int i=0;i<37;i++){
  float k=float(i),seed=H(k+54.);
  vec3 p=vec3(-2.+H(k+92.)*11.,mod(seed*6.-t*(.35+.2*seed),6.),-1.9+H(k+21.)*10.);
  p.x+=.77*sin(t*1.44+36.*seed)+.18*cos(k+t*2.4);
  p.z+=.47*sin(2.2*t+36.*seed);
  vec3 b=p-o;
  float a=dot(b,d);
  if(a<.35||a>best)continue;
  vec2 delta=R(t*2.4+k)*vec2(dot(b,x)-dot(d,x)*a,dot(b,y)-dot(d,y)*a);
  float q=length(delta*vec2(.68,1.29+.57*cos(t*4.+k)));
  c=mix(c,fog(vec3(.847,.552,.507),a,p),.88*(1.-smoothstep(.009,.014+a*.0014,q)));
 }
 float air=F(vec3(d.x*6.,d.y*8.,t*.122));
 c=mix(c,vec3(.42,.59,.69),.165*air*smoothstep(2.,7.,best));
 float dusk=smoothstep(1.,5.,o.x);
 c+=dusk*vec3(.061,.083,.097)*(F(vec3(uv.x*4.+t*.17,uv.y*8.,t*.093))-.48);
 c*=1.-.365*dot(uv,uv);
 c=pow(max(c,0.),vec3(.917,.932,.928));
 gl_FragColor=vec4(c+(grain()-.5)*.022,1.);
}
