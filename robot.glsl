vec3 glass, wrist, elbow, palm;
float grip, lift, reach, tm;
vec3 ro,rd,norm,localPos;
int mat;
float closest;
const vec3 shoulder=vec3(-3.05,3.62,-4.65);
const vec3 rest=vec3(3.36,.655,-.92);
float ease(float a,float b,float t){float x=clamp((t-a)/(b-a),0.,1.);return x*x*x*(10.+x*(-15.+6.*x));}
void pose(float t){
    tm=t;
    reach=ease(.32,2.,t)-ease(8.,9.68,t);
    grip=ease(1.64,2.42,t)-ease(7.58,8.36,t);
    lift=ease(2.62,4.72,t)-ease(5.28,7.38,t);
    if(!ACTION){reach=0.;grip=0.;lift=0.;}
    glass=GLASS_POS+vec3(.44,3.04,-1.34)*lift;
    palm=(ACTION?glass:vec3(-1.5,0,.67))+vec3(-1.375-.21*(1.-grip),1.26,-.06)+vec3(-1.6,-.50,-1.12)*(1.-reach);
    palm.y+=.53*sin(3.14159265*reach);
    wrist=palm+vec3(-.38,.03,-.49);
    vec3 v=wrist-shoulder,axis=normalize(v),pole=vec3(-1.,-.85,-.15);
    elbow=shoulder+.5*v+normalize(pole-axis*dot(axis,pole))*sqrt(max(0.,3.66*3.66-.25*dot(v,v)));
}
bool nearBall(vec3 p,float r){
    vec3 a=p-ro;
    vec3 q=a-rd*max(0.,dot(a,rd));
    return dot(q,q)<r*r;
}
void oval(vec3 p,vec3 size,int id){
    vec3 a=(ro-p)/size,b=rd/size;
    float k=dot(a,b),l=dot(b,b),disc=k*k-l*(dot(a,a)-1.);
    if(disc<0.)return;
    float t=(-k-sqrt(disc))/l;
    if(t<E||t>closest)return;
    closest=t;localPos=a+t*b;norm=normalize(localPos/size);mat=id;
}
void ball(vec3 p,float r,int id){oval(p,vec3(r),id);}
void rod(vec3 a,vec3 b,float r,int id){
    vec3 ab=b-a,ao=ro-a;
    float l=dot(ab,ab),k=dot(ab,rd),h=dot(ab,ao);
    float A=l-k*k,Bb=l*dot(ao,rd)-k*h,C=l*(dot(ao,ao)-r*r)-h*h;
    float det=Bb*Bb-A*C;
    if(det<0.||A<1e-9)return;
    float t=(-Bb-sqrt(det))/A;
    float u=(h+t*k)/l;
    if(u<0.||u>1.){
        vec3 oc=ro-(u<0.?a:b);float m=dot(oc,rd),disc=m*m-dot(oc,oc)+r*r;
        if(disc<0.)return;
        t=-m-sqrt(disc);
    }
    if(t<E||t>=closest)return;
    closest=t;mat=id;norm=normalize(ao+t*rd-ab*clamp(u,0.,1.));localPos=vec3(u,norm.yz);
}
void limb(vec3 a,vec3 b,float r){
    rod(a,b,r*.58,2);
    rod(mix(a,b,.21),mix(a,b,.79),r*.76,3);
    rod(mix(a,b,.275),mix(a,b,.69),r,1);
    rod(mix(a,b,.59),mix(a,b,.73),r*.963,2);
    rod(mix(a,b,.63),mix(a,b,.71),r*.99,4);
    ball(a,r*1.12,2);ball(b,r*.88,2);
}
void grasp(){
    if(!nearBall(palm+vec3(.64,0,0),2.35))return;
    oval(palm,vec3(.355,.745,.60),1);
    oval(palm+vec3(-.21,0,0),vec3(.195,.56,.48),2);
    for(int k=0;k<5;k++){
        bool thumb=k==4;
        float y=thumb?.23:.525-float(k)*.346;
        float side=thumb?-1.:1.;
        vec3 center=palm+vec3(1.375,y,.06);
        float angle=.27;
        vec3 a=center+vec3(-1.16,0,side*.32);
        for(int i=0;i<3;i++){
            float stepAngle=(thumb?.52:.49)*(k==3?.92:1.);
            angle+=stepAngle;
            vec3 b=center+vec3(-1.19*cos(angle),0,side*1.19*sin(angle));
            b.z+=side*(1.-grip)*(.35+.21*float(i));
            b.x-= (1.-grip)*(.08+.22*float(i));
            float radius=thumb?.1500:.1544;
            rod(a,b,radius*.78,2);
            rod(mix(a,b,.17),mix(a,b,.83),radius,1);
            ball(a,radius*1.045,3);
            if(i==2)ball(b,radius,1);
            a=b;
        }
    }
}
void head(){
    vec3 center=vec3(.29-.18*lift,7.11+.11*lift,-4.43+.34*reach);
    if(!nearBall(center,2.96))return;
    vec3 saveO=ro,saveD=rd;
    float yaw=-.32+.04*lift,pitch=.31-.127*lift+.038*sin(tm*1.256637);
    vec3 f=vec3(sin(yaw)*cos(pitch),-sin(pitch),cos(yaw)*cos(pitch));
    vec3 r=normalize(cross(vec3(0,1,0),f)),u=cross(f,r);
    mat3 frame=mat3(r,u,f);
    ro=(ro-center)*frame;rd=rd*frame;
    float prev=closest;
    oval(vec3(0,.06,-.16),vec3(2.14,2.04,1.85),8);
    oval(vec3(0,-.48,.43),vec3(1.76,1.56,1.49),1);
    oval(vec3(0,.04,.84),vec3(2.025,1.435,1.394),2);
    oval(vec3(0,.035,.936),vec3(1.966,1.353,1.385),5);
    for(int i=-1;i<=1;i+=2){
        float s=float(i);
        oval(vec3(s*2.,-.05,-.08),vec3(.36,.89,.89),2);
        oval(vec3(s*2.24,-.05,-.08),vec3(.22,.74,.74),4);
        oval(vec3(s*2.32,-.05,-.08),vec3(.21,.64,.64),6);
        oval(vec3(s*2.42,-.05,-.08),vec3(.15,.49,.49),1);
        rod(vec3(s*1.55,-.84,.81),vec3(s*1.10,-1.53,.87),.15,3);
    }
    if(closest<prev)norm=frame*norm;
    ro=saveO;rd=saveD;
}
void robot(vec3 o,vec3 d,float limit){
    closest=limit;mat=0;ro=o;rd=d;
    head();
    // Respaldo y apoyos del asiento.
    oval(vec3(.18,1.25,-6.36),vec3(3.71,4.18,.61),9);
    oval(vec3(.18,1.27,-6.48),vec3(3.85,4.26,.59),3);
    rod(vec3(-3.21,-1.,-5.98),vec3(-3.21,2.82,-5.98),.19,2);
    rod(vec3(3.57,-1.,-5.98),vec3(3.57,2.82,-5.98),.19,2);
    if(nearBall(vec3(.16,2.25,-4.8),4.1)){
        rod(vec3(.19,3.84,-4.6),vec3(.19,5.91,-4.42),.79,3);
        for(int i=0;i<4;i++)ball(vec3(.19,4.25+.24*i,-4.49),.83,2);
        oval(vec3(.16,1.21,-5.),vec3(2.59,3.47,1.48),2);
        oval(vec3(.16,3.02,-4.85),vec3(3.02,1.43,1.42),1);
        oval(vec3(.16,2.9,-4.11),vec3(2.50,1.35,1.08),7);
        oval(vec3(.16,1.21,-4.29),vec3(1.97,1.03,.85),3);
        oval(vec3(.16,4.34,-4.52),vec3(1.33,.32,1.17),2);
    }
    limb(shoulder,elbow,.68);
    limb(elbow,wrist,.56);
    oval(shoulder+vec3(-.08,.16,0),vec3(.99,1.01,1.),1);
    ball(elbow+vec3(-.09,0,.36),.41,4);
    rod(wrist,palm,.34,3);grasp();
    vec3 s=vec3(3.32,3.62,-4.65),e=vec3(5.05,.82,-3.16);
    limb(s,e,.71);limb(e,rest,.57);
    oval(s+vec3(.05,.18,0),vec3(.98,1.,1.),1);
    oval(rest,vec3(.87,.48,.68),1);
    for(int k=0;k<4;k++){
        vec3 a=rest+vec3(.45-.34*k,-.055,.32);
        vec3 b=a+vec3(-.26,-.15,.62);
        rod(a,b,.154,1);ball(b,.16,2);rod(b,b+vec3(-.17,-.29,.32),.146,1);
    }
}
vec3 finishBot(vec3 p,vec3 d){
    vec3 n=norm,q=localPos,refl=reflect(d,n);
    vec3 l=normalize(vec3(-.76,1.,.62));
    float key=max(dot(l,n),0.),rim=pow(1.-max(0.,dot(-d,n)),3.);
    float occ=1.-.46*bell(length(p-vec3(.1,5.17,-3.1))/1.83);
    occ*=.57+.43*smoothstep(0.,.82,p.y);
    vec3 paint=@BOT_TINT@;
    if(mat==2||mat==5)paint=vec3(.009,.016,.028);
    if(mat==9)paint=vec3(.018,.041,.053)*(1.+.09*sin(q.y*95.));
    if(mat==3)paint=vec3(.089,.119,.15);
    if(mat==4)paint=vec3(.99,.238,.032);
    if(mat==6)return vec3(.02,1.65,2.8);
    if(mat==8&&abs(q.y-.39)<.014)paint*=.07;
    if(mat==1 && abs(q.z)<1.01)paint*=.96;
    if(mat==7){
        if(abs(q.y+.45-.38*abs(q.x))<.022)paint*=.07;
        float r=length((q.xy-vec2(0,.17))*vec2(1.85,1.));
        if(r<.31)paint=vec3(.013,.021,.03);
        if(r<.229&&r>.175)return vec3(.022,1.65,2.5);
        if(r<.132)paint=vec3(.14,.18,.21);
    }
    vec3 light=vec3(.10,.15,.20)+vec3(1.14,.99,.82)*key+vec3(.11,.27,.42)*max(0.,n.x);
    vec3 spec=skyLight(refl,1);
    vec3 c=paint*light*occ+min(spec,vec3(4.))*(mat==3?.24:mat==5?.055:.032)*(1.+2.*rim);
    c+=vec3(.36,.71,1.)*pow(max(0.,dot(n,normalize(vec3(.8,.51,-.85)))),4.)*.9;
    if(mat==7||mat==9){
        c*=1.-.55*bell(length((p-glass-vec3(.15,1.3,-2.63)).xy)/1.22)*lift;
        c*=.63+.37*smoothstep(3.55,5.,length(p-vec3(.25,7.,-4.4)));
    }
    if(mat==5){
        vec2 uv=q.xy*vec2(1.966,1.353);
        float blink=1.-.95*(bell((tm-2.2)/.086)+bell((tm-7.77)/.086));
        vec2 a=vec2(abs(uv.x+.075-.047*lift)-.702,uv.y+.185-.132*lift);
        a.y-=clamp(a.y,-.245*blink,.245*blink);
        float eye=length(a/vec2(.142,.133*blink));
        c*=.56;
        c+=vec3(.05,1.8,3.3)*(1.-smoothstep(.89,1.1,eye)) +vec3(.008,.145,.22)*exp(-.39*eye);
        c+=vec3(.015,.5,.7)*band(abs(uv.x)-1.58,.07,.015)*band(uv.y+.32,.014,.007);
    }
    return c;
}
