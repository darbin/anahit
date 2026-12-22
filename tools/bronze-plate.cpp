// Offline studio proof. Rasterise the glTF triangles with a key shadow,
// softboxes reflected in the alloy and a turned stone display mount.
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <cstdio>
#include <vector>
#include <cstdint>
using namespace std;
struct V {
 float x,y,z;
 V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};}
 V operator*(V a)const{return{x*a.x,y*a.y,z*a.z};}
 V operator*(float t)const{return{x*t,y*t,z*t};}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V cross(V a)const{return{y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 V unit()const{return *this*(1/sqrt(max(dot(*this),1.e-14f)));}
};
struct Vert {V p,n;float ao,k;};
struct F {unsigned i,j,k;};
struct Hit {float z=-1000,u=0,v=0;int face=-1;};
static vector<Vert> mesh;
static vector<F> faces;
struct Lens {
 int w,h; float scale; V aim,X,Y,Z;
 V proj(V p)const{auto v=p-aim;return {w*.5f+v.dot(X)*scale,h*.5f-v.dot(Y)*scale,v.dot(Z)};}
 Lens(int w,int h,V aim,V dir,float span):w(w),h(h),scale(h/span),aim(aim){
   Z=dir.unit();X=V{0,1,0}.cross(Z).unit();Y=Z.cross(X);
 }
 vector<Hit> frame()const{
   vector<Hit> out(w*h);vector<V> pp;
   for(auto v:mesh)pp.push_back(proj(v.p));
   for(int j=0;j<(int)faces.size();++j){
     auto t=faces[j];V a=pp[t.i],b=pp[t.j],c=pp[t.k];
     int l=max(0,(int)ceil(min({a.x,b.x,c.x}))),r=min(w-1,(int)floor(max({a.x,b.x,c.x})));
     int top=max(0,(int)ceil(min({a.y,b.y,c.y}))),bot=min(h-1,(int)floor(max({a.y,b.y,c.y})));
     if(l>r||top>bot)continue;
     b=b-a;c=c-a;float d=b.x*c.y-b.y*c.x;if(fabs(d)<1.e-10f)continue;
     for(int y=top;y<=bot;++y)for(int x=l;x<=r;++x){
       float u=((x-a.x)*c.y-(y-a.y)*c.x)/d,v=(b.x*(y-a.y)-b.y*(x-a.x))/d;
       if(u<0||v<0||u+v>1)continue;
       auto &p=out[y*w+x];float z=a.z+b.z*u+c.z*v;
       if(z>p.z)p={z,u,v,j};
     }
   }
   return out;
 }
};
float sat(float x){return clamp(x,0.f,1.f);}
float sq(float a){return a*a;}
float mixf(float a,float b,float t){return a+(b-a)*t;}
float noiseHash(unsigned x,unsigned y,unsigned z){
 uint32_t n=x*8583721u+y*17332197u+z*72134543u;
 n=(n^(n>>16))*0x7feb352du;n=(n^(n>>15))*0x846ca68bu;
 return float(n^(n>>16))/4294967296.f-.5f;
}
float noise(V p){
 int x=floor(p.x),y=floor(p.y),z=floor(p.z);
 float u=p.x-x,v=p.y-y,w=p.z-z;
 auto row=[&](int b,int c){return mixf(noiseHash(x,b,c),noiseHash(x+1,b,c),u);};
 return mixf(mixf(row(y,z),row(y+1,z),v),mixf(row(y,z+1),row(y+1,z+1),v),w);
}
float film(float x){
 x=max(x,0.f);
 return pow(sat((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f)),.454545f);
}
int main(int argc,char **argv){
 int w,h,n,m;V aim;float az,e,span;
 if(scanf("%d%d%d%d%f%f%f%f%f%f",&w,&h,&n,&m,&aim.x,&aim.y,&aim.z,&az,&e,&span)!=10||getchar()!='\n')return 1;
 mesh.resize(n);faces.resize(m);
 if(fread(mesh.data(),sizeof(Vert),n,stdin)!=size_t(n)||fread(faces.data(),sizeof(F),m,stdin)!=size_t(m))return 2;
 // A sequence of azimuths shares the same model, focal scale and light.
 vector<Lens> views;
 vector<vector<Hit>> frames;
 int count=max(1,argc-1);
 for(int i=0;i<count;++i){
   float angle=argc>1?strtof(argv[i+1],nullptr):az;
   views.emplace_back(w,h,aim,V{sin(angle)*cos(e),sin(e),cos(angle)*cos(e)},span);
   frames.emplace_back(views.back().frame());
 }
 Lens sun(3072,3072,{3,115,1},{-.62,.93,.74},276);
 auto depth=sun.frame();
 auto shadow=[&](V p,V N){
   auto a=sun.proj(p+N*.083f);
   if(a.x<16||a.y<16||a.x>sun.w-17||a.y>sun.h-17)return 1.f;
   float result=0;
   const float slope=1/max(.13f,N.dot(sun.Z));
   for(int j=0;j<18;++j){
     float angle=j*2.39996f,r=.74f*sqrtf(j);
     int x=int(a.x+.5f+cosf(angle)*r),y=int(a.y+.5f+sinf(angle)*r);
     result+=sat(1-(depth[y*sun.w+x].z-a.z-.13f-(.5f+r)*slope/sun.scale)*1.1f);
   }
   return result/18;
 };
 V rim=V{.93,.35,-.67}.unit(),cool=V{-.82,.12,-.71}.unit(),fill=V{.77,.49,.87}.unit();
 auto shade=[&](const Lens &cam,const Hit &hit,int x,int y){
   float u=hit.u,v=hit.v,t=1-u-v;
   if(hit.face<0){
     float dx=(x-.46f*w*count)/(w*count),dy=(y-.36f*h)/h;
     float glow=exp(-3.18f*dx*dx-2.43f*dy*dy);
     V c=V{.0037,.0045,.0053}+V{.032,.032,.029}*glow;
     return c*(1-.38f*sat(2*dx*dx+dy*dy));
   }
   auto f=faces[hit.face];
   const auto &a=mesh[f.i],&b=mesh[f.j],&c=mesh[f.k];
   V p=a.p*t+b.p*u+c.p*v;
   V N=(a.n*t+b.n*u+c.n*v).unit();
   if(N.dot(cam.Z)<0)N=N*(-1);
   float ao=a.ao*t+b.ao*u+c.ao*v;
   if(a.k==1)return V{.0014,.00087,.00049};
   float d=noise(p*.63f)*.57f+noise(p*2.57f)*.34f+noise(p*7.36f)*.24f+noise(p*31.7f)*.19f;
   V grain={noise(p*12),noise(p*12+V{2.47,3.16,0}),noise(p*12+V{0,3.71,2.6})};
   N=(N+grain*.053f).unit();
   V col=V{.294,.154,.075}*(.72f+.16f*noise(p*.19f)+.27f*d);
   if(a.k==2)col=col*V{.983,.925,.934};
   if(a.k==3)col=col*.81f;
   float ox=sat(1.1f*(.62f-ao)+.47f*d+.19f*noise(p*.2f));
   col=col*(1-ox)+V{.039,.082,.065}*ox;
   float nl=sat(N.dot(sun.Z)),fres=pow(1-sat(cam.Z.dot(N)),4.f);
   float key=nl>0?.1f+.9f*shadow(p,N):0;
   if(a.k==4)return V{.046,.044,.042}*((.34f+.8f*key*nl+.22f*sat(N.dot(fill)))*(1+.38f*d));
   V R=N*(2*N.dot(cam.Z))-cam.Z;
   auto spec=[&](V dir,float power){return pow(sat(dir.dot(R)),power);};
   float gloss=1.0f+.45f*d+.57f*ox;
   V warm=V{1,.94,.82},cold=V{.52,.71,1};
   if(a.k==2)gloss*=.65f;
   V reflected=warm*(.052f+.055f*N.y+.041f*sat(N.z)+.79f*nl*key)+cold*(.064f+.2f*sat(N.dot(fill)));
   reflected=reflected+warm*((a.k==2?.57f:1.f)*key*(2.56f*spec(sun.Z,24*gloss)+.49f*spec(sun.Z,5.1f)));
   reflected=reflected+cold*(.64f*spec(fill,18*gloss)+.79f*sat(N.dot(cool)));
   reflected=reflected+V{1,.85,.69}*(1.35f*sat(N.dot(rim))+.95f*spec(rim,12));
   reflected=reflected+V{.42,.52,.74}*(.09f*sat(-R.y));
   V base=col*reflected;
   base=base+(V{.28,.25,.20}*(a.k==2?.43f:1.f)*spec(sun.Z,43*gloss)*key+V{.14,.10,.061}*fres);
   if(a.k==5)base=base*V{1.42,1.55,1.42};
   return base*((.18f+.82f*ao*ao)*(.94f+.09f*d));
 };
 printf("P6\n%d %d\n255\n",count*w/2,h/2);
 for(int y=0;y<h;y+=2)for(int c=0;c<count;++c)for(int x=0;x<w;x+=2){
   V color{};
   for(int j=0;j<2;++j)for(int i=0;i<2;++i)color=color+shade(views[c],frames[c][(y+j)*w+x+i],x+i+c*w,y+j)*.25f;
   for(float c:{color.x,color.y,color.z})putchar(int(sat(film(c)+.009f*noiseHash(x,y,0))*255+.5f));
 }
}
