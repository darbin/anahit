// Multi-direction visibility integration. A z-buffer pass also makes orthographic study plates.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
#include <cstdlib>
using namespace std;
struct V{
 float x,y,z;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(float t)const{return{x*t,y*t,z*t};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit()const{return *this*(1/sqrt(max(dot(*this),.00001f)));}
};
struct P{V p,n;};struct F{unsigned a,b,c;};
int main(int argc,char**argv){
 unsigned nv,nf;fread(&nv,4,1,stdin);fread(&nf,4,1,stdin);
 vector<P> v(nv); vector<F> f(nf);fread(v.data(),sizeof(P),nv,stdin);fread(f.data(),sizeof(F),nf,stdin);
 const bool preview=argc>1;
 int W=preview?atoi(argv[1]):1792,H=W;
 vector<float> z(W*H),vis(nv),wt(nv);vector<V> uv(nv),normal(W*H);
 int count=preview?24:42;
 for(int i=0;i<=count;i++){
   bool end=i==count;
   if(end&&!preview)break;
   float y=1-(2*i+1.f)/count,az=i*2.399963f;
   V center{0,119,0};float span=256;
   if(end){center={(float)atof(argv[2]),(float)atof(argv[3]),(float)atof(argv[4])};span=atof(argv[5]);az=atof(argv[6]);y=atof(argv[7]);}
   float r=sqrt(1-y*y);
   V Z{r*sinf(az),y,r*cosf(az)},X{cosf(az),0,-sinf(az)},Y=Z.cross(X);
   fill(z.begin(),z.end(),-1000);
   for(int j=0;j<nv;j++){
     V t=v[j].p-center;uv[j]={W*(.5f+t.dot(X)/span),H*(.5f-t.dot(Y)/span),t.dot(Z)};
   }
   vector<float> color(end?W*H:1);
   for(F l:f){
     V a=uv[l.a],b=uv[l.b],c=uv[l.c];
     int x0=max(0,(int)ceil(min({a.x,b.x,c.x}))),x1=min(W-1,(int)floor(max({a.x,b.x,c.x})));
     int y0=max(0,(int)ceil(min({a.y,b.y,c.y}))),y1=min(H-1,(int)floor(max({a.y,b.y,c.y})));
     if(x0>x1||y0>y1)continue;
     V d=b-a,e=c-a;float A=d.x*e.y-d.y*e.x;if(fabs(A)<1e-9)continue;
     for(int k=y0;k<=y1;k++)for(int x=x0;x<=x1;x++){
       float s=((x-a.x)*e.y-(k-a.y)*e.x)/A,t=((k-a.y)*d.x-(x-a.x)*d.y)/A;
       if(s<0||t<0||s+t>1)continue;
       int h=k*W+x;float depth=a.z+s*d.z+t*e.z;
       if(depth>z[h]){
         z[h]=depth;
         if(end){V n=(v[l.a].n*(1-s-t)+v[l.b].n*s+v[l.c].n*t).unit();
           if(n.dot(Z)<0)n=n*(-1);
           V L=(Z*.56f+Y*.69f-X*.53f).unit();
           auto light=[&](unsigned j){return vis[j]/max(1.f,wt[j]);};
           float ao=(1-s-t)*light(l.a)+s*light(l.b)+t*light(l.c);float lit=.16f+.72f*max(0.f,n.dot(L))+.22f*pow(max(0.f,n.dot(X)),3.f);
           color[h]=v[l.a].n.dot(v[l.a].n)<.01f?11:sqrt(lit*(.09f+.91f*ao))*215;
         }
       }
     }
   }
   if(end){printf("P6\n%d %d\n255\n",W,H);for(int j=0;j<W*H;j++){unsigned char c=z[j]<-999?31:min(255.f,color[j]);for(int k=0;k<3;k++)putchar(c);}return 0;}
   for(int j=0;j<nv;j++){float w=v[j].n.dot(Z);if(w<=0)continue;
     auto a=uv[j];int x=round(a.x),y=round(a.y);if(x<0||x>=W||y<0||y>=H)continue;
     wt[j]+=w;float dz=z[y*W+x]-a.z;vis[j]+=w*(dz<max(.12f,.66f*span/W)/w?1.f:.24f*min(1.f,dz/29));
   }
 }
 for(int j=0;j<nv;j++)putchar(min(255.f,42+225*vis[j]/max(1.f,wt[j])));
}
