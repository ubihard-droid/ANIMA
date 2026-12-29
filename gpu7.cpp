#include <windows.h>
#include <GL/gl.h>
#include <GL/glext.h>
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <cmath>
#include <fcntl.h>
#include <io.h>
using namespace std;
extern "C" { __declspec(dllexport) DWORD NvOptimusEnablement=1; }
#define GLPROC(name,T) auto name=(PFNGL##T##PROC)wglGetProcAddress("gl" #name); if(!name)throw runtime_error("OpenGL: " #name)
string readFile(const string& path){
    ifstream f(path);
    if(!f) throw runtime_error(path);
    return string(istreambuf_iterator<char>(f),{});
}
vector<float> floats(const string& path,int multiple,size_t limit){
    ifstream f(path,ios::binary|ios::ate);
    auto bytes=streamoff(f.tellg());
    if(bytes<=0 || bytes% (4*multiple) || size_t(bytes)>limit*4)throw runtime_error("Datos invalidos: "+path);
    vector<float> data(bytes/4);
    f.seekg(0);
    if(!f.read((char*)data.data(),bytes))throw runtime_error(path);
    return data;
}
int main(int argc,char**v) try {
    if(argc<10 || (argc-10)%2)throw runtime_error("Usar render.py");
    int w=stoi(v[2]),h=stoi(v[3]),frames=stoi(v[4]),fps=stoi(v[5]),start=stoi(v[6]);
    if(w<1||w>8192||h<1||h>8192||frames<1||fps<1||start<0)return 1;
    bool hdr=false;
    bool bmp=string(v[7])=="demo.raw" && string(v[1])=="demo.frag";
    if(bmp && (frames!=1 || w%4))return 1;
 HWND win=CreateWindowA("STATIC","ANIMA",WS_POPUP,0,0,16,16,0,0,GetModuleHandle(0),0);
 HDC dc=GetDC(win);
 PIXELFORMATDESCRIPTOR p={};p.nSize=sizeof p;p.nVersion=1;p.dwFlags=PFD_DRAW_TO_WINDOW|PFD_SUPPORT_OPENGL|PFD_DOUBLEBUFFER;p.cColorBits=32;
 int fmt=ChoosePixelFormat(dc,&p);
 if(!fmt||!SetPixelFormat(dc,fmt,&p)||!wglMakeCurrent(dc,wglCreateContext(dc)))return 2;
 cerr<<glGetString(GL_RENDERER)<<" / "<<glGetString(GL_VERSION)<<endl;
 GLPROC(CreateShader,CREATESHADER); GLPROC(ShaderSource,SHADERSOURCE);
 GLPROC(CompileShader,COMPILESHADER); GLPROC(GetShaderInfoLog,GETSHADERINFOLOG);
 GLPROC(CreateProgram,CREATEPROGRAM); GLPROC(AttachShader,ATTACHSHADER);
 GLPROC(LinkProgram,LINKPROGRAM); GLPROC(UseProgram,USEPROGRAM);
 GLPROC(GetUniformLocation,GETUNIFORMLOCATION); GLPROC(Uniform3f,UNIFORM3F);
 GLPROC(GetProgramiv,GETPROGRAMIV);

    GLPROC(GetShaderiv,GETSHADERIV); GLPROC(GetProgramInfoLog,GETPROGRAMINFOLOG);
    GLPROC(Uniform1i,UNIFORM1I); GLPROC(Uniform1f,UNIFORM1F);
    GLPROC(GenFramebuffers,GENFRAMEBUFFERS); GLPROC(BindFramebuffer,BINDFRAMEBUFFER);
    GLPROC(FramebufferTexture2D,FRAMEBUFFERTEXTURE2D); GLPROC(CheckFramebufferStatus,CHECKFRAMEBUFFERSTATUS);
    GLPROC(ActiveTexture,ACTIVETEXTURE); GLPROC(GenerateMipmap,GENERATEMIPMAP);
    if(string(v[1])=="--raster"){
#include "raster.inc"
    }
    string s=readFile(v[1]);
    string inc="#include \"common.glsl\"";
    auto pos=s.find(inc);
    if(pos!=string::npos)s.replace(pos,inc.size(),readFile("common.glsl"));
    auto src=s.c_str();
    auto sh=CreateShader(GL_FRAGMENT_SHADER); ShaderSource(sh,1,&src,0); CompileShader(sh);
    char log[8192]={}; int ok;
    GetShaderiv(sh,GL_COMPILE_STATUS,&ok);
    GetShaderInfoLog(sh,sizeof log,0,log); cerr<<log;
    if(!ok)return 5;
    auto prog=CreateProgram(); AttachShader(prog,sh); LinkProgram(prog);
    GetProgramiv(prog,GL_LINK_STATUS,&ok);
    if(!ok){GetProgramInfoLog(prog,sizeof log,0,log);cerr<<log;return 5;}
    UseProgram(prog);
    auto loc=[&](const char *key){ return GetUniformLocation(prog,key); };
    int u=loc("view");
    for(int i=10;i<argc;i+=2){
        float value=stof(v[i+1]);
        if(!isfinite(value))throw runtime_error(v[i]);
        if(string(v[i])=="linearOut")hdr=value!=0;
        int id=loc(v[i]);
        if(id<0)continue; // El compilador elimina funciones que la escena no usa.
        Uniform1f(id,value);
    }
    GLuint tex[3],fb; glGenTextures(3,tex);
    glBindTexture(GL_TEXTURE_2D,tex[0]);
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA32F,w,h,0,GL_RGBA,GL_FLOAT,nullptr);
    GenFramebuffers(1,&fb); BindFramebuffer(GL_FRAMEBUFFER,fb);
    FramebufferTexture2D(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_TEXTURE_2D,tex[0],0);
    glDrawBuffer(GL_COLOR_ATTACHMENT0);glReadBuffer(GL_COLOR_ATTACHMENT0);
    if(CheckFramebufferStatus(GL_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE)throw runtime_error("FBO");
    glBindTexture(GL_TEXTURE_2D,tex[1]);
    Uniform1i(loc("panorama"),0);
    if(string(v[7])!="-"){
        const int N=1024*512;
        auto a=floats(v[7],3*N,3*N);
        vector<float> rgb(3*N);
        for(int i=0;i<N;i++)for(int k=0;k<3;k++){
            float x=a[(k+2)%3*N+i];
            rgb[3*i+k]=isfinite(x)?max(0.f,x):0.f;
        }
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGB32F,1024,512,0,GL_RGB,GL_FLOAT,rgb.data());
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR);
        GenerateMipmap(GL_TEXTURE_2D);
        Uniform1f(loc("useEnv"),1);
    }
    if(loc("nodes")>=0){
        auto a=floats(v[8],4,1024*4096*4);
        size_t count=a.size()/4;
        a.resize(((count+1023)/1024)*4096);
        ActiveTexture(GL_TEXTURE1); glBindTexture(GL_TEXTURE_2D,tex[2]);
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA32F,1024,a.size()/4096,0,GL_RGBA,GL_FLOAT,a.data());
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);
        Uniform1i(loc("nodes"),1); Uniform1i(loc("endNode"),int(count));
        ActiveTexture(GL_TEXTURE0);
    }
    // 1K texture array. Each layer is RGB8, with the origin at bottom left.
    if(loc("maps")>=0){
        Uniform1i(loc("maps"),2);
        if(string(v[9])!="-"){
            GLPROC(TexImage3D,TEXIMAGE3D);
            constexpr int bytes=1024*1024*3;
            ifstream f(v[9],ios::binary|ios::ate);
            auto length=streamoff(f.tellg());
            if(length<=0 || length%bytes || length>bytes*16)throw runtime_error("Mapas invalidos");
            vector<unsigned char> raw(length); f.seekg(0);
            if(!f.read((char*)raw.data(),length))throw runtime_error("Mapa incompleto");
            GLuint arrayTex;
            glGenTextures(1,&arrayTex);
            ActiveTexture(GL_TEXTURE2);
            glBindTexture(GL_TEXTURE_2D_ARRAY,arrayTex);
            TexImage3D(GL_TEXTURE_2D_ARRAY,0,GL_RGB8,1024,1024,int(length/bytes),0,GL_RGB,GL_UNSIGNED_BYTE,raw.data());
            glTexParameteri(GL_TEXTURE_2D_ARRAY,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR);
            glTexParameteri(GL_TEXTURE_2D_ARRAY,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
            GenerateMipmap(GL_TEXTURE_2D_ARRAY);
            if(glGetError())throw runtime_error("Error cargando mapas PBR");
            ActiveTexture(GL_TEXTURE0);
        }
    }
    glViewport(0,0,w,h); glPixelStorei(GL_PACK_ALIGNMENT,1);
    _setmode(_fileno(stdout),_O_BINARY);
    size_t n=size_t(w)*h;
    if(bmp){
        BITMAPFILEHEADER file={};
        BITMAPINFOHEADER info={};
        file.bfType=0x4d42;
        file.bfOffBits=sizeof(file)+sizeof(info);
        file.bfSize=file.bfOffBits+3*n;
        info.biSize=sizeof(info);
        info.biWidth=w;
        info.biHeight=-h;
        info.biPlanes=1;
        info.biBitCount=24;
        fwrite(&file,sizeof(file),1,stdout);
        fwrite(&info,sizeof(info),1,stdout);
    }
    vector<unsigned char> pixels(hdr?0:n*3);
    vector<float> rgb(hdr?n*3:0),plane(hdr?n:0);
    // One row per requested frame, four vec3 per body (center + basis).
    GLPROC(Uniform3fv,UNIFORM3FV);
    int poseLoc=loc("gtPose[0]");
    ifstream poses;
    int countPose=0;
    if(poseLoc>=0){
        poses.open(string(v[1])+".poses",ios::binary);
        if(!poses.read((char*)&countPose,4) || countPose<1 || countPose>32)
            throw runtime_error("Falta la trayectoria de fisica");
    }
    vector<float> row(countPose*12);
    for(int i=0;i<frames;i++){
        if(countPose){
            if(!poses.read((char*)row.data(),row.size()*sizeof(float)))
                throw runtime_error("Trayectoria incompleta");
            Uniform3fv(poseLoc,countPose*4,row.data());
        }
        Uniform3f(u,w,h,(float(start)+i)/fps); glRectf(-1,-1,1,1);
        if(hdr){
            glReadPixels(0,0,w,h,GL_RGB,GL_FLOAT,rgb.data());
            for(int k:{1,2,0}){
                for(size_t j=0;j<n;j++)plane[j]=rgb[3*j+k];
                if(fwrite(plane.data(),4,n,stdout)!=n)return 6;
            }
        }else{
            glReadPixels(0,0,w,h,bmp?GL_BGR:GL_RGB,GL_UNSIGNED_BYTE,pixels.data());
            if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size())return 6;
        }
        if(glGetError())throw runtime_error("Error OpenGL");
    }
    cerr<<frames<<" frames OK\n";
    return fflush(stdout)!=0;
}catch(const exception& e){cerr<<e.what()<<endl;return 7;}
