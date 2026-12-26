#include <algorithm>
#include <cmath>
#include <fstream>
#include <vector>
using namespace std;
struct V{
    double x,y,z;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator*(double a)const{return {x*a,y*a,z*a};}
    double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
};
const int N=1024;
const double R=.932,B=.223,H=2.75,eps=.00001;
double W;
vector<float> flux(N*N);
// Axial section of the light beam. x = down-light, z = transverse.
// Uniform grid on the table projected backwards onto a plane above the rim.
void photon(double x,double z,double slope,double energy){
    double k=1/sqrt(1+slope*slope);
    V p{x-3*slope,3,z},d{slope*k,-k,0};
    int m=0;
    const double ior[]={1,1.52,1.333};
    for(int j=0;j<18;j++){
        double t=1e6;
        V n{};int dest=0;
        auto side=[&](double r,double y0,bool inner){
            double a=1-d.y*d.y,b=d.x*p.x+d.z*p.z;
            double det=b*b-a*(p.x*p.x+p.z*p.z-r*r);
            if(det<=0||a<1e-10)return;
            double u=(-b-sqrt(det))/a;
            if(u<eps)u=(-b+sqrt(det))/a;
            V q=p+d*u;
            if(u<eps||u>=t||q.y<y0||q.y>H)return;
            t=u; n={q.x/r,0,q.z/r};
            dest=m==1?(inner&&q.y<W?2:0):1;
        };
        auto plane=[&](double y,double ri,double ro,int next){
            if(abs(d.y)<1e-8)return;
            double u=(y-p.y)/d.y;
            if(u<eps||u>=t)return;
            V q=p+d*u;
            double r=q.x*q.x+q.z*q.z;
            if(r<ri*ri||r>ro*ro)return;
            t=u;n={0,1,0};dest=next;
        };
        if(m!=2){side(1,.002,false);plane(H,R,1,m==1?0:1);plane(.002,0,1,m==1?0:1);}
        side(R,B,true);plane(B,0,R,m==1?(W>B?2:0):1);
        if(m!=1&&W>B)plane(W,0,R,m==0?2:0);
        if(t>1e5){
            if(d.y>=0||m!=0)return;
            V q=p+d*(-p.y/d.y);
            int a=int((q.x+1.5)*N/8),b=int((q.z+2)*N/4);
            if(a>=0&&a<N&&b>=0&&b<N)flux[a+b*N]+=energy;
            return;
        }
        p=p+d*t;
        if(d.dot(n)>0)n=n*(-1);
        double c=-d.dot(n),eta=ior[m]/ior[dest],disc=1-eta*eta*(1-c*c);
        if(disc<0){d=d+n*(2*c);continue;}
        double ct=sqrt(disc),rs=(eta*c-ct)/(eta*c+ct),rp=(c-eta*ct)/(c+eta*ct);
        energy*=1-.5*(rs*rs+rp*rp);
        d=d*eta+n*(eta*c-ct);m=dest;
    }
}
int main(int argc,char**argv){
    if(argc!=3)return 1;
    W=B+stod(argv[1])*(H-.05-B);
    for(int y=0;y<N*2;y++)for(int x=0;x<N*2;x++)
        photon((x+.5)*4/N-1.5,(y+.5)*2/N-2,1.42,.25);
    vector<float> tmp(N*N);
    for(int pass=0;pass<4;pass++){
        int r=pass%2?9:4;
        for(int y=0;y<N;y++)for(int x=0;x<N;x++){
            double sum=0;
            for(int k=-r;k<=r;k++){
                int i=pass%2?x+N*(y+k):x+k+N*y;
                sum+=i<0||i>=N*N?1:flux[i];
            }
            tmp[x+y*N]=sum/(2*r+1);
        }
        swap(tmp,flux);
    }
    ofstream f(argv[2],ios::binary);
    for(float v:flux){float rgba[]={v,0,0,1}; f.write((char*)rgba,16);}
    return !f;
}
