vec4 recordAt(int i){return texelFetch(nodes,ivec2(i%1024,i/1024),0);}
void cadHit(Frame obj,int slot,int pivot,int id){
    vec3 info=recordAt((HAS_GLASS?1048576:0)+slot).xyz;
    int stride=int(info.z),best=0;vec3 bary=vec3(0);
    int first=int(info.x),end=int(info.y);
    vec3 lo=recordAt(first).xyz,hi=recordAt(first+1).xyz;
    vec3 shift=pivot==0?vec3(0):.5*(lo+hi);
    if(pivot>=2)shift.y=lo.y;
    if(pivot==3)obj.scale*=4./max(1e-8,length(hi-lo));
    vec3 o=(ro-obj.p)*obj.r/obj.scale+shift,d=rd*obj.r;
    vec3 inv=1./mix(d,vec3(1e-12),lessThan(abs(d),vec3(1e-12)));
    float eps=E/obj.scale,t=closest/obj.scale;
    vec3 normalHit=vec3(0);
    bool found=false;
    // Los saltos del BVH son relativos al comienzo de cada malla.
    for(int i=0;i<end;){
        vec4 a=recordAt(first+i),b=recordAt(first+i+1);
        vec3 v0=(a.xyz-o-eps)*inv,v1=(b.xyz-o+eps)*inv;
        vec3 low=min(v0,v1),high=max(v0,v1);
        if(max(max(low.x,low.y),max(low.z,eps))>min(min(high.x,high.y),min(high.z,t))){
            i=int(a.w);continue;
        }
        i+=2;
        for(int k=0;k<int(b.w);k++,i+=stride){
            vec3 p=recordAt(first+i).xyz,e=recordAt(first+i+1).xyz-p,f=recordAt(first+i+2).xyz-p;
            vec3 h=cross(d,f),s=o-p,q=cross(s,e);
            float det=dot(e,h);
            if(abs(det)<1e-12)continue;
            float u=dot(s,h)/det,v=dot(d,q)/det,z=dot(f,q)/det;
            if(u>=0. && v>=0. && u+v<=1. && z>eps && z<t){
                best=first+i;bary=vec3(1.-u-v,u,v);t=z;normalHit=normalize(cross(e,f));found=true;
            }
        }
    }
    if(found){
        hasUV=false;
        if(stride==9){
            vec4 n0=recordAt(best+3),n1=recordAt(best+4),n2=recordAt(best+5);
            vec3 smoothN=n0.xyz*bary.x+n1.xyz*bary.y+n2.xyz*bary.z;
            if(length(smoothN)>1e-6)normalHit=normalize(smoothN);
            meshColor=recordAt(best+6);
            meshLayers=ivec4(recordAt(best+7));
            meshParams=recordAt(best+8);
            hasUV=meshParams.y>.5;
            if(hasUV){
                vec4 a=recordAt(best),b=recordAt(best+1),c=recordAt(best+2);
                vec2 ta=vec2(a.w,n0.w),tb=vec2(b.w,n1.w),tc=vec2(c.w,n2.w);
                meshUV=ta*bary.x+tb*bary.y+tc*bary.z;
                vec2 x=tb-ta,y=tc-ta;
                float area=x.x*y.y-x.y*y.x;
                vec3 e=b.xyz-a.xyz,f=c.xyz-a.xyz;
                vec3 tangent=(y.y*e-x.y*f)*sign(area);
                tangent-=normalHit*dot(normalHit,tangent);
                validTangent=abs(area)>1e-10 && length(tangent)>1e-9;
                if(validTangent){
                    meshT=obj.r*normalize(tangent);
                    vec3 bt=cross(normalHit,normalize(tangent));
                    meshB=obj.r*bt*sign(dot(bt,(x.x*f-y.x*e)*sign(area)));
                }
            }
        }
        norm=obj.r*(dot(normalHit,d)>0.?-normalHit:normalHit);
        closest=t*obj.scale;
        objectPoint=o+t*d;objectBasis=obj.r;objectScale=obj.scale;
        radial=obj.r*((o+t*d-shift)*vec3(1,0,1))*obj.scale;
        toolAxis=obj.r[1];
        mat=id;
    }
}
