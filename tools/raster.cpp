// Orthographic G-buffer for comparing the sculpt with the measured front view.
// Pixel centres at (x+.5, y+.5), y down, z towards the camera, all in pixels.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
using namespace std;
struct V {float x,y,z,nx,ny,nz,part;};
struct F {unsigned a,b,c;};
struct Pixel {float z=-1000,nx=0,ny=0,nz=0,part=0;};
int main(){
    int w,h,n,m;
    if(scanf("%d %d %d %d",&w,&h,&n,&m)!=4||getchar()!='\n')return 1;
    vector<V> p(n);vector<F> f(m);vector<Pixel> out(w*h);
    if(fread(p.data(),sizeof(V),n,stdin)!=size_t(n)||fread(f.data(),sizeof(F),m,stdin)!=size_t(m))return 2;
    for(auto t:f){
        auto a=p[t.a],b=p[t.b],c=p[t.c];
        float bx=b.x-a.x,by=b.y-a.y,cx=c.x-a.x,cy=c.y-a.y,det=bx*cy-by*cx;
        if(abs(det)<1e-8f)continue;
        int left=max(0,int(floor(min({a.x,b.x,c.x})))),right=min(w-1,int(ceil(max({a.x,b.x,c.x}))));
        int top=max(0,int(floor(min({a.y,b.y,c.y})))),bottom=min(h-1,int(ceil(max({a.y,b.y,c.y}))));
        for(int y=top;y<=bottom;y++)for(int x=left;x<=right;x++){
            float dx=x+.5f-a.x,dy=y+.5f-a.y;
            float u=(dx*cy-dy*cx)/det,v=(dy*bx-dx*by)/det,r=1-u-v;
            if(min({u,v,r})<-.00001f)continue;
            auto& q=out[w*y+x];float z=r*a.z+u*b.z+v*c.z;
            if(z<=q.z)continue;
            float i=r*a.nx+u*b.nx+v*c.nx,j=r*a.ny+u*b.ny+v*c.ny,k=r*a.nz+u*b.nz+v*c.nz;
            float l=copysignf(1/sqrtf(i*i+j*j+k*k+1e-10f),k);
            q={z,l*i,l*j,l*k,a.part};
        }
    }
    return fwrite(out.data(),sizeof(Pixel),w*h,stdout)==size_t(w*h)?0:3;
}
