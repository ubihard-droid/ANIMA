vec3 streetMV(vec3 o,vec3 d){
    float a;
    vec3 actor=route(travel,a);
    float t=d.y<0.?-o.y/d.y:1e4;
    vec3 p=o+t*d;
    vec3 col=vec3(.38,.63,.83);
    if(t<1e4){
        vec2 uv=p.xz;
        float curb=max(p.x+1.64,1.64-p.z);
        vec2 tile=uv*2.6;
        float seed=hash12(floor(tile));
        vec2 joints=abs(fract(tile)-.5);
        float seam=smoothstep(.465,.5,max(joints.x,joints.y));
        float grit=hash12(floor(uv*190.));
        float light=.82+.11*sin(uv.x*3.+uv.y)*sin(uv.y*5.-uv.x);
        col=vec3(.51,.40,.29)*(.71+.27*seed+.17*grit)*(1.-.48*seam);
        if(curb<0.)col=vec3(.075,.088,.107)*(.62+.48*grit);
        if(curb<0. && curb>-.10)col*=.36;
        if(curb>=0. && curb<.20)col=vec3(.54,.53,.49)*(.8+.2*grit);
        if(curb<-.55 && curb> -3.4 && mod(max(-p.x,p.z),7.)<1.8 && mod(curb,.6)<.32)col=vec3(.53);
        float wall=min(min(2.85-p.x,p.z+2.85),(2.85-p.x+p.z)*.707);
        col*=light*mix(.35,1.,smoothstep(0.,.36,wall));
        vec2 v=p.xz-actor.xz;
        col*=1.-.62*exp(-dot(v,v)*2.9);
        if(length(v)<3.5 || wall<2.0)col*=mix(.39,1.,visibility(p));
    }
    float m=1e5;
    int side=0;
    if(d.z<-.0001){
        float h=(-2.85-o.z)/d.z;
        if(h>0. && o.x+d.x*h<=0.){m=h;side=1;}
    }
    if(d.x>.0001){
        float h=(2.85-o.x)/d.x;
        if(h>0. && o.z+d.z*h>=0. && h<m){m=h;side=2;}
    }
    if(d.x>d.z+.0001){
        float h=(2.85-o.x+o.z)/(d.x-d.z);
        vec3 q=o+h*d;
        if(h>0. && q.x>=0. && q.z<=0. && h<m){m=h;side=3;}
    }
    if(m<t && side>0){
        vec3 q=o+m*d;
        float u=side==1?q.x:q.z;
        float y=q.y;
        float layer=mod(floor(u/8.)+1.,4.);
        vec2 st=vec2(fract(u/8.),fract(y/9.4));
        if(side==3){
            st=vec2(q.x/2.85,fract(y/6.1));
            layer=y<6.1?4.:2.;
        }
        vec3 paint=textureLod(maps,vec3(st,layer),max(0.,log2(m*.16))).rgb;
        col=pow(paint,vec3(2.2))*(side==1?vec3(1.05,.76,.55):vec3(.48,.58,.69));
        if(side==3)col=pow(paint,vec3(2.2))*vec3(1.11,.98,.86);
        col*=mix(.56,1.,smoothstep(0.,1.1,y));
        if(side!=3 && !(st.x>0.026 && st.x<0.324 && st.y>0.314 && st.y<0.377)){
            float trim=abs(fract(y/3.133)-.02);
            if(trim<.018)col=vec3(.66,.52,.38);
            if(trim>.018 && trim<.045)col*=.52;
        }
        t=m;
    }
    // Bandera en el frente de la calle de entrada.
    if(d.z<-.001){
        float tf=(-2.38-o.z)/d.z;
        vec3 flag=o+tf*d;
        float u=(flag.x+4.65)/1.65;
        float wave=sin(8.*u-view.z*3.);
        float v=(3.18-flag.y+.065*wave*u)/1.10;
        if(tf>0. && tf<t && u>=0. && u<1. && v>0. && v<1.){
            bool canton=u<.37 && v<.556;
            vec3 cloth=(canton || mod(floor(v*9.),2.)<.5) ? vec3(.9,.87,.8) : vec3(.018,.135,.47);
            vec2 delta=(vec2(u,v)-vec2(.185,.278))*vec2(1.5,1.);
            float theta=atan(delta.y,delta.x);
            if(length(delta)<.111+.084*pow(.5+.5*cos(16.*theta),2.))cloth=vec3(.96,.53,.034);
            col=cloth*(.82+.17*wave);t=tf;
        }
    }
    return mix(col,vec3(.57,.73,.86),smoothstep(6.,42.,t)*.77);
}
