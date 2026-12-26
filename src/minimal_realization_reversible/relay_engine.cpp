
// RELAY-001 engine: bit-sliced radius-2 second-order reversible CA + exact readout (rad2.Rule.readout, no wrap).
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <unordered_map>
typedef uint64_t W;
static inline W mux(W s,W a,W b){return a^(s&(a^b));}
extern "C" void evolve(uint8_t*p8,uint8_t*c8,long n,long T,uint32_t tab){
  long m=n/64; std::vector<W> P(m,0),B(m+2,0),Q(m+2,0);
  for(long i=0;i<n;i++){P[i>>6]|=(W)(p8[i]&1)<<(i&63);B[(i>>6)+1]|=(W)(c8[i]&1)<<(i&63);}
  W A[16],X[16]; for(int j=0;j<16;j++){W t0=(tab>>(2*j))&1,t1=(tab>>(2*j+1))&1;A[j]=0-t0;X[j]=0-(t0^t1);}
  W*pp=P.data(),*b=B.data(),*q=Q.data();
  for(long t=0;t<T;t++){
    b[0]=b[m];b[m+1]=b[1];
    #pragma GCC ivdep
    for(long i=0;i<m;i++){
      W c=b[i+1],l=b[i],r=b[i+2];
      W x1=(c<<1)|(l>>63),x2=(c<<2)|(l>>62),y1=(c>>1)|(r<<63),y2=(c>>2)|(r<<62);
      #define LF(j) (A[j]^(y2&X[j]))
      W a0=mux(y1,LF(0),LF(1)),a1=mux(y1,LF(2),LF(3)),a2=mux(y1,LF(4),LF(5)),a3=mux(y1,LF(6),LF(7));
      W a4=mux(y1,LF(8),LF(9)),a5=mux(y1,LF(10),LF(11)),a6=mux(y1,LF(12),LF(13)),a7=mux(y1,LF(14),LF(15));
      W d0=mux(c,a0,a1),d1=mux(c,a2,a3),d2=mux(c,a4,a5),d3=mux(c,a6,a7);
      q[i+1]=mux(x2,mux(x1,d0,d1),mux(x1,d2,d3))^pp[i];
    }
    memcpy(pp,b+1,m*8); W*s=b;b=q;q=s;
  }
  for(long i=0;i<n;i++){p8[i]=(pp[i>>6]>>(i&63))&1;c8[i]=(b[(i>>6)+1]>>(i&63))&1;}
}
struct Orb{int mover;int dir;uint64_t id;};
static std::unordered_map<std::string,Orb> cache;
extern "C" void reset_cache(){cache.clear();}
static uint64_t fnv(const std::string&s){uint64_t h=1469598103934665603ULL;for(unsigned char ch:s){h^=ch;h*=1099511628211ULL;}return h;}
static const int NO=1024,X0=400,PMAX=240;
static Orb orbit(const uint8_t*pat,int len,int ph,uint32_t tab,const uint8_t*V){
  static uint8_t p[NO+4],c[NO+4],f[NO]; Orb o={0,0,0};
  for(int i=0;i<NO;i++){p[i]=V[ph];c[i]=V[ph+1];}
  for(int j=0;j<len;j++){p[X0+j]^=pat[j]&1;c[X0+j]^=pat[j]>>1;}
  std::string k0,mn;int m0=0;
  for(int k=0;k<=PMAX;k++){
    if(k){for(int i=0;i<NO;i++){int x=(c[(i+NO-2)%NO]<<4)|(c[(i+NO-1)%NO]<<3)|(c[i]<<2)|(c[(i+1)%NO]<<1)|c[(i+2)%NO];f[i]=((tab>>x)&1)^p[i];}
      memcpy(p,c,NO);memcpy(c,f,NO);}
    int a=-1,b=-1;uint8_t v0=V[ph+k],v1=V[ph+k+1];
    for(int i=0;i<NO;i++)if(p[i]!=v0||c[i]!=v1){if(a<0)a=i;b=i;}
    if(a<0)return o;
    std::string s;s.push_back(v0);s.push_back(v1);for(int i=a;i<=b;i++)s.push_back((p[i]^v0)|((c[i]^v1)<<1));
    if(k==0){k0=s;m0=a;mn=s;}
    else{ if(s==k0){int sh=a-m0; if(sh){o.mover=1;o.dir=sh>0?1:-1;o.id=fnv(mn);} return o;} if(s<mn)mn=s; }
  }
  return o;
}
// code: two-layer deviation; returns number of movers
extern "C" int readout(uint8_t*code,long n,int ph,int r,uint32_t tab,const uint8_t*V,int maxm,uint64_t*id,int*dir,long*a_,long*b_){
  int gap=2*r+1,wm=16*r,mar=2*r,nm=0; std::vector<std::pair<long,long>> seg;
  for(long i=0;i<n;i++)if(code[i]){ if(!seg.empty()&&i-seg.back().second-1<gap)seg.back().second=i; else seg.push_back({i,i}); }
  for(auto&s:seg){ long w=s.second-s.first+1; if(w>wm)continue;
    std::string key((char*)code+s.first,w);key.push_back((char)ph);key.append((const char*)&tab,4);
    auto it=cache.find(key);Orb o; if(it==cache.end()){o=orbit(code+s.first,w,ph,tab,V);cache[key]=o;}else o=it->second;
    if(!o.mover)continue; if(nm>=maxm)return -1;
    id[nm]=o.id;dir[nm]=o.dir;a_[nm]=s.first;b_[nm]=s.second;nm++; }
  // the caller clears movers (with margin) and copies their cells through (a, b)
  return nm;
}
