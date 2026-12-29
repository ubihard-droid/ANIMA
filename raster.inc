// Camino raster de ANIMA. Comparte con gpu7 la ventana, OpenGL y la validación de dimensiones.
// Contrato: triángulos (posición, normal, etiquetas), cámara por cuadro, capas RGBA.
GLPROC(GenBuffers,GENBUFFERS); GLPROC(BindBuffer,BINDBUFFER); GLPROC(BufferData,BUFFERDATA);
GLPROC(VertexAttribPointer,VERTEXATTRIBPOINTER); GLPROC(EnableVertexAttribArray,ENABLEVERTEXATTRIBARRAY);
GLPROC(BindAttribLocation,BINDATTRIBLOCATION); GLPROC(BlitFramebuffer,BLITFRAMEBUFFER);
GLPROC(TexImage2DMultisample,TEXIMAGE2DMULTISAMPLE);
GLPROC(Uniform4fv,UNIFORM4FV); GLPROC(Uniform2f,UNIFORM2F);
auto program=[&](const char* vert,const char* frag){
    GLuint id=CreateProgram();
    char log[8192]={}; int ok;
    for(auto kind:{GL_VERTEX_SHADER,GL_FRAGMENT_SHADER}){
        string source=readFile(kind==GL_VERTEX_SHADER?vert:frag);
        auto ptr=source.c_str(); auto shader=CreateShader(kind);
        ShaderSource(shader,1,&ptr,nullptr); CompileShader(shader);
        GetShaderiv(shader,GL_COMPILE_STATUS,&ok);
        if(!ok){GetShaderInfoLog(shader,sizeof log,nullptr,log);throw runtime_error(log);}
        AttachShader(id,shader);
    }
    BindAttribLocation(id,0,"pos");BindAttribLocation(id,1,"nor");BindAttribLocation(id,2,"tag");
    LinkProgram(id);GetProgramiv(id,GL_LINK_STATUS,&ok);
    if(!ok){GetProgramInfoLog(id,sizeof log,nullptr,log);throw runtime_error(log);}
    return id;
};
auto geo=program("modelo.vert","modelo.frag"),post=program("pantalla.vert","pantalla.frag");
auto mesh=floats("modelo.bin",27,54000000);
auto key=floats("tomas.bin",13,13*30000);
if(size_t(start)+frames>key.size()/13)throw runtime_error("Faltan cuadros");
GLuint buffer,fb[3],tex[6];GenBuffers(1,&buffer);BindBuffer(GL_ARRAY_BUFFER,buffer);
BufferData(GL_ARRAY_BUFFER,mesh.size()*4,mesh.data(),GL_STATIC_DRAW);
for(int k=0;k<3;k++){
    VertexAttribPointer(k,3,GL_FLOAT,GL_FALSE,36,(void*)(intptr_t)(12*k));
    EnableVertexAttribArray(k);
}
GenFramebuffers(3,fb);glGenTextures(6,tex);
auto texture=[&](int j,bool depth,bool ms){
    GLenum target=ms?GL_TEXTURE_2D_MULTISAMPLE:GL_TEXTURE_2D;
    GLenum format=depth?GL_DEPTH_COMPONENT24:GL_RGBA8;
    glBindTexture(target,tex[j]);
    if(ms)TexImage2DMultisample(target,2,format,w,h,GL_TRUE);
    else{
        glTexImage2D(target,0,format,w,h,0,depth?GL_DEPTH_COMPONENT:GL_RGBA,GL_UNSIGNED_BYTE,nullptr);
        for(auto k:{GL_TEXTURE_MIN_FILTER,GL_TEXTURE_MAG_FILTER})glTexParameteri(target,k,GL_LINEAR);
        for(auto k:{GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T})glTexParameteri(target,k,GL_CLAMP_TO_EDGE);
    }
    if(j!=5)FramebufferTexture2D(GL_FRAMEBUFFER,depth?GL_DEPTH_ATTACHMENT:GL_COLOR_ATTACHMENT0,target,tex[j],0);
};
for(int j=0;j<3;j++){
    BindFramebuffer(GL_FRAMEBUFFER,fb[j]);texture(2*j,false,j==0);
    if(j!=2)texture(2*j+1,true,j==0);
    if(CheckFramebufferStatus(GL_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE)throw runtime_error("Framebuffer incompleto");
}
texture(5,false,false);
glViewport(0,0,w,h);glPixelStorei(GL_PACK_ALIGNMENT,1);_setmode(_fileno(stdout),_O_BINARY);
vector<unsigned char> pixels(size_t(w)*h*3),hud(size_t(w)*h*4);
int previous=-1;
UseProgram(post);
Uniform1i(GetUniformLocation(post,"tex"),0);Uniform1i(GetUniformLocation(post,"depth"),1);
Uniform1i(GetUniformLocation(post,"hud"),2);
for(int j=0;j<frames;j++){
    const float* r=&key[13*(start+j)];
    for(int a=0;a<13;a++)if(!isfinite(r[a]))throw runtime_error("Uniforme no finito");
    auto set=[&](GLuint id){
        UseProgram(id);Uniform2f(GetUniformLocation(id,"size"),w,h);
        Uniform4fv(GetUniformLocation(id,"cam"),1,r);Uniform4fv(GetUniformLocation(id,"param"),1,r+4);
        Uniform1i(GetUniformLocation(id,"scene"),int(r[8]));
        Uniform2f(GetUniformLocation(id,"rpm"),r[10],r[11]);
        Uniform1f(GetUniformLocation(id,"flujo"),r[12]);
    };
    BindFramebuffer(GL_FRAMEBUFFER,fb[0]);glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
    glEnable(GL_DEPTH_TEST);set(geo);glDrawArrays(GL_TRIANGLES,0,mesh.size()/9);
    BindFramebuffer(GL_DRAW_FRAMEBUFFER,fb[1]);
    BlitFramebuffer(0,0,w,h,0,0,w,h,GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT,GL_NEAREST);
    BindFramebuffer(GL_FRAMEBUFFER,fb[2]);glDisable(GL_DEPTH_TEST);set(post);
    ActiveTexture(GL_TEXTURE0);glBindTexture(GL_TEXTURE_2D,tex[2]);
    ActiveTexture(GL_TEXTURE1);glBindTexture(GL_TEXTURE_2D,tex[3]);
    ActiveTexture(GL_TEXTURE2);glBindTexture(GL_TEXTURE_2D,tex[5]);
    int layer=int(r[9]);
    if(layer!=previous){
        ifstream f("capa"+to_string(layer)+".rgba",ios::binary);
        if(!f.read((char*)hud.data(),hud.size()))throw runtime_error("Capa incompleta");
        glTexSubImage2D(GL_TEXTURE_2D,0,0,0,w,h,GL_RGBA,GL_UNSIGNED_BYTE,hud.data());previous=layer;
    }
    glDrawArrays(GL_TRIANGLES,0,3);
    glReadPixels(0,0,w,h,GL_RGB,GL_UNSIGNED_BYTE,pixels.data());
    if(glGetError())throw runtime_error("Error OpenGL en raster");
    if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size())return 6;
}
cerr<<"ANIMA raster: "<<frames<<" cuadros, "<<mesh.size()/27<<" triangulos"<<endl;
return fflush(stdout)!=0;
