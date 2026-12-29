void decorMV(){
    primitive(Frame(vec3(-4.68,2.68,-2.38),mat3(1),1.),vec3(.023,1.37,0),2,34);
    for(int i=0;i<2;i++){
        float s=i==0?1.:-1.;
        vec3 b=i==0?vec3(-.27,0,-2.14):vec3(2.14,0,.27);
        primitive(Frame(b+vec3(0,.26,0),mat3(1),1.),vec3(.31,.52,0),2,31);
        primitive(Frame(b+vec3(0,.48,0),mat3(1),1.),vec3(.35,.09,0),2,31);
        primitive(Frame(b+vec3(0,.7,0),mat3(1),1.),vec3(.06,.56,0),2,31);
        for(int j=0;j<12;j++){
            vec3 q=b+vec3(.22*cos(2.4*j),.88+.032*j,.22*sin(2.4*j));
            primitive(Frame(q,mat3(1),1.),vec3(.24),0,32+j%2);
        }
        vec3 post=i==0?vec3(-6.9,0,-1.48):vec3(1.48,0,5.9);
        primitive(Frame(post+vec3(0,1.43,0),mat3(1),1.),vec3(.062,2.86,0),2,34);
        primitive(Frame(post+vec3(0,.31,0),mat3(1),1.),vec3(.14,.62,0),2,34);
        primitive(Frame(post+vec3(0,2.87,0),mat3(1),1.),vec3(.38,.07,.38),1,34);
        primitive(Frame(post+vec3(0,3.13,0),mat3(1),1.),vec3(.31,.48,.31),1,35);
        primitive(Frame(post+vec3(0,3.39,0),mat3(1),1.),vec3(.47,.08,.47),1,34);
        primitive(Frame(post+vec3(0,3.5,0),mat3(1),1.),vec3(.1),0,34);
    }
}
