// Frozen QP-002 using edge labels e = (R_e, L_{e+1}). Occupation tensor, no exchange sign.
// A line stores eight directions for a sorted triple x <= y <= z. Sorted ties are 01.
// Single-edge outgoing coin n I - i mu X, both full unchanged. R/L stream +/- 1 edge.
// At a new node apply exp(i theta) exactly once per occupied L,R. No gate approximations.
#include <algorithm>
#include <array>
#include <cmath>
#include <complex>
#include <cstdint>
#include <vector>
#include <omp.h>
using Z=std::complex<double>;
using namespace std;
static inline double sq(Z a){return a.real()*a.real()+a.imag()*a.imag();}
struct Line {
    int lo=0, hi=0, pitch=0, off=0;
    vector<Z> a;
    void reset(){lo=hi=0;}
    void init(int l,int h) {
        lo=l;hi=h;off=l; pitch=((h-l+1)/2+3)&~3;
        a.resize(pitch*8);
    }
    Z* ptr(int j){return a.data()+pitch*j;}
    inline Z get(int j,int z)const{return (z<lo||z>=hi)?Z(0):a[j*pitch+(z-off)/2];}
    Z& at(int j,int z){return a[j*pitch+(z-off)/2];}
};
struct Wave {
 int N;double n,mu;Z phase; int first,last,odd=0;
 vector<Line> now,nxt;
 Wave(int N,double m,double h):N(N),n(sqrt(1-m*m)),mu(m),phase(polar(1.,h)),first(N),last(0),now(N*N),nxt(N*N){}
 inline void mix(Z&a,Z&b)const{
    Z x=a,y=b;
    a={n*x.real()+mu*y.imag(),n*x.imag()-mu*y.real()};
    b={n*y.real()+mu*x.imag(),n*y.imag()-mu*x.real()};
 }
 inline void coin(Z *u,int x,int y,int z)const{
    if(x==y){if(y!=z)mix(u[2],u[3]);return;}
    if(y==z){mix(u[1],u[5]);return;}
    mix(u[0],u[1]);mix(u[2],u[3]);mix(u[4],u[5]);mix(u[6],u[7]);
    mix(u[0],u[2]);mix(u[1],u[3]);mix(u[4],u[6]);mix(u[5],u[7]);
    mix(u[0],u[4]);mix(u[1],u[5]);mix(u[2],u[6]);mix(u[3],u[7]);
 }
 static inline bool legal(int x,int y,int z,int j) {
    return (x!=y||(j>>1)==1)&&(y!=z||(j&3)==1);
 }
 inline Z arrive(int x,int y,int z,int j)const{
    if(!legal(x,y,z,j))return 0.;
    int a=2*x-2+5*(j>>2),b=2*y-2+5*((j>>1)&1),c=2*z-2+5*(j&1);
    if(a>b)swap(a,b);
    if(b>c)swap(b,c);
    if(a>b)swap(a,b);
    if(a<0||c>=2*N)return 0.;
    Z r=now[(a>>1)*N+(b>>1)].get((a&1)*4+(b&1)*2+(c&1),c>>1);
    return ((y==x+1&&(j>>1)==2)||(z==y+1&&(j&3)==2))?phase*r:r;
 }
 static inline int slot(int e,int d){return 2*(e+d)+d;}
 // Initial product summed over all distinct slot assignments. P is the symmetric two-slot matrix.
 double prepare(const Z *a,const Z *b,const Z *c,const Z *P,int L,int H){
    first=L; last=H;
    double norm=0;
    #pragma omp parallel for reduction(+:norm) schedule(dynamic,1)
    for(int x=L;x<=H;x++) for(int y=x;y<=H;y++){
        int need=odd-(x&1)-(y&1);
        if(need<0||need>1)continue;
        int start=y+((y^need)&1);
        if(start>H)continue;
        auto& r=now[x*N+y];r.init(start,H+1-((H^need)&1));
        double w=0;
        for(int z=start;z<=H;z+=2){
            Z u[8]{};
            for(int j=0;j<8;j++)if(legal(x,y,z,j)){
                int i=slot(x,j>>2),k=slot(y,(j>>1)&1),l=slot(z,j&1);
                if(P)u[j]=a[i]*P[k*2*N+l]+a[k]*P[i*2*N+l]+a[l]*P[i*2*N+k];
                else u[j]=a[i]*(b[k]*c[l]+b[l]*c[k])+a[k]*(b[i]*c[l]+b[l]*c[i])+a[l]*(b[i]*c[k]+b[k]*c[i]);
                w+=sq(u[j]);
            }
            coin(u,x,y,z);
            for(int j=0;j<8;j++)r.at(j,z)=u[j];
        }
        norm+=w;
        if(!w){r.reset();vector<Z>().swap(r.a);}
    }
    return norm;
 }
 // Stream in sorted coordinates. Only first three z values can cross y.
 double step(double eps2){
    if(first<1||last>=N-2)return -1;
    --first;++last;
    double loss=0;
    odd=3-odd;
    // All three edges flip parity. For a fixed odd count and x,y, only one z parity exists.
    // Source min edge is within one of destination min. Retire old slabs after last use.
    int done=first;
    #pragma omp parallel reduction(+:loss) firstprivate(done)
    {
    for(int base=first;base<=last;base+=12){
    int stop=min(last+1,base+12);
    #pragma omp for schedule(dynamic,1)
    for(int x=base;x<stop;x++)for(int y=x;y<=last;y++){
        int need=odd-(x&1)-(y&1);
        if(need<0||need>1)continue;
        Line &r=nxt[x*N+y];r.reset();
        int lo=N,hi=0;
        const Line *src[4];int q[4];
        for(int h=0;h<4;h++){
            int a=2*x-2+5*(h>>1),b=2*y-2+5*(h&1);
            if(a>b)swap(a,b);
            auto &s=now[(a>>1)*N+(b>>1)];
            src[h]=&s;q[h]=4*(a&1)+2*(b&1);
            if((x!=y||h==1)&&s.hi>s.lo){
                lo=min(lo,s.lo-1);hi=max(hi,s.hi+1);
            }
        }
        // Crossing at the upper two indices can make a close triple from another row.
        // Cover all such arrivals, including ties.
        Z near[3][8]{}; bool any=false;
        for(int dz=(need^y)&1;dz<3&&y+dz<=last;dz+=2)for(int j=0;j<8;j++){
            Z w=arrive(x,y,y+dz,j);
            near[dz][j]=w;
            any |= w!=Z(0);
        }
        if(any){lo=y;hi=max(hi,min(y+3,last+1));}
        lo=max(y,lo);hi=min(last+1,hi);
        lo+=(lo^need)&1;hi-=(need^(hi-1))&1;
        if(hi<=lo)continue;
        r.init(lo,hi);
        int interior=max(lo,y+3);interior+=(interior^need)&1;
        for(int z=lo;z<min(interior,hi);z+=2){
            Z*u=near[z-y];coin(u,x,y,z);
            for(int j=0;j<8;j++)r.at(j,z)=u[j];
        }
        // Fill direct spans, then apply the separable coin in contiguous storage.
        if(interior<hi){
            int k=(interior-r.off)/2, len=(hi-interior+1)/2;
            for(int j=0;j<8;j++){
                int h=j>>1,delta=(j&1)?1:-1;
                Z*o=r.ptr(j)+k;
                auto &s=*src[h];
                int l=max(interior,s.lo-delta),t=min(hi,s.hi-delta);
                if((x==y&&h!=1)||t<=l){fill_n(o,len,Z(0));continue;}
                auto in=s.a.data()+(q[h]+(j&1))*s.pitch+(l+delta-s.off)/2;
                int i0=(l-interior)/2,sz=(t-l+1)/2;fill_n(o,i0,Z(0));fill(o+i0+sz,o+len,Z(0));
                if(y==x+1&&h==2)for(int i=0;i<sz;i++)o[i0+i]=phase*in[i];
                else copy_n(in,sz,o+i0);
            }
            if(x==y){for(int i=k;i<k+len;i++)mix(r.ptr(2)[i],r.ptr(3)[i]);}
            else {
               for(int i=k;i<k+len;i++){
                   Z u[8];for(int j=0;j<8;j++)u[j]=r.ptr(j)[i];
                   coin(u,0,1,2);
                   for(int j=0;j<8;j++)r.ptr(j)[i]=u[j];
               }
            }
        }
        // Account for every skipped amplitude. eps2=0 disables roundoff-tail pruning.
        auto mag=[&](int z){double sum=0;for(int j=0;j<8;j++)sum+=sq(r.at(j,z));return sum;};
        while(r.lo<r.hi){double w=mag(r.lo);if(w>eps2)break;loss+=w;r.lo+=2;}
        while(r.lo<r.hi){double w=mag(r.hi-1);if(w>eps2)break;loss+=w;r.hi-=2;}
        if(r.lo>=r.hi){r.reset();if(r.a.size()>256)vector<Z>().swap(r.a);}
    }
    int upto=stop==last+1?stop:stop-1;
    #pragma omp for schedule(static)
    for(int x=done;x<upto;x++)for(int y=x;y<=last;y++){
        int i=x*N+y;
        now[i]=std::move(nxt[i]); nxt[i].reset();
    }
    done=upto;
    }
    }
    return sqrt(loss);
 }
};
extern "C" {
Wave* build(int N,double m,double h,int threads){omp_set_num_threads(threads);return new Wave(N,m,h);}
void setodd(Wave*w,int n){w->odd=n;}
void destroy(Wave*w){delete w;}
double prepare(Wave*w,Z*a,Z*b,Z*c,Z*P,int L,int H){return w->prepare(a,b,c,P,L,H);}
double evolve(Wave*w,int t,double eps){double s=0;while(t--){auto u=w->step(eps*eps);if(u<0)return -1;s+=u;}return s;}
long bytes_used(Wave*w){
 long n=0;for(auto&v:w->now)n+=v.a.capacity();for(auto&v:w->nxt)n+=v.a.capacity();return n*sizeof(Z);
}
// Return the physical slot array at the time boundary by uncomputing the last edge coin.
// No backaction on w. Tiny test rings only. 3d ordered slot index.
void snapshot(Wave*w,Z*out){
 int n=2*w->N;
 for(int x=w->first;x<=w->last;x++)for(int y=x;y<=w->last;y++){
    Line&r=w->now[x*w->N+y];
    for(int z=r.lo;z<r.hi;z+=2){
        Z u[8];for(int j=0;j<8;j++)u[j]=conj(r.at(j,z));
        w->coin(u,x,y,z);
        for(int j=0;j<8;j++)if(w->legal(x,y,z,j)){
           int a=w->slot(x,j>>2),b=w->slot(y,(j>>1)&1),c=w->slot(z,j&1);
           if(a>b)swap(a,b);if(b>c)swap(b,c);if(a>b)swap(a,b);
           out[(a*n+b)*n+c]=conj(u[j]);
        }
    }
 }
}
// Each sorted triple contributes to exactly one spatial class. Pair data are collected
// in (spectator,relative orientation,anchor) order for a subsequent orthogonal transform.
// The three-free readout is nested inside the spatial split and never added twice.
void readout(Wave*w,int D,int G,int W,int X,int M,int f,int R,Z*pairs,Z*triple,double*result){
 int N=w->N,H=N/2,A=2*W+1,B=4*D+1,L=2*(2*f+1);
 double totals[12]={};
 #pragma omp parallel for schedule(dynamic,2) reduction(+:totals[:12])
 for(int x=w->first;x<=w->last;x++)for(int y=x;y<=w->last;y++){
    Line&r=w->now[x*N+y];
    double loc[12]={};
    for(int z=r.lo;z<r.hi;z+=2){
        Z u[8];for(int j=0;j<8;j++)u[j]=conj(r.at(j,z));
        w->coin(u,x,y,z);
        for(int j=0;j<8;j++)if(w->legal(x,y,z,j)){
           Z val=conj(u[j]); double v=sq(val);if(v==0)continue;
           int a=w->slot(x,j>>2),b=w->slot(y,(j>>1)&1),c=w->slot(z,j&1);
           if(a>b)swap(a,b);if(b>c)swap(b,c);if(a>b)swap(a,b);
           int l=a/2-H,m=b/2-H,h=c/2-H;
           int g=m-l,k=h-m;
           loc[0]+=v;
           if(((x^y)&1)||((y^z)&1))loc[1]+=v;
           loc[2]+=v*((x%2?-1:1)+(y%2?-1:1)+(z%2?-1:1));
           if(min(g,k)<=3)loc[3]+=v;
           if(min(g,k)>D)loc[4]+=v;
           else if(max(g,k)<G||g==k||l< -W||h>W)loc[5]+=v;
           else {
              int i=g<k?a:b,jj=g<k?b:c,s=g<k?c:a;
              int d=jj/2-i/2;int t=d==0?0:(4*d-3+2*(i%2)+(jj%2));
              long idx=((long)(s-2*(H-W))*B+t)*A+i/2-H+W;
              if(pairs)pairs[idx]=val;
              loc[6]+=v;
              if((abs(l+X)<=R&&abs(m+X)<=R&&abs(h-M)<=f)||
                 (abs(h-X)<=R&&abs(m-X)<=R&&abs(l+M)<=f))loc[7]+=v;
           }
           if(abs(l+M)<=f&&abs(m)<=f&&abs(h-M)<=f&&min(g,k)>=G){
              loc[8]+=v;
              if(triple)triple[((long)(2*(l+M+f)+a%2)*L+2*(m+f)+b%2)*L+2*(h-M+f)+c%2]=val;
           }
           if(abs(l+M)<=f&&abs(m)<=f&&abs(h-M)<=f)loc[9]+=v;
           if(min(g,k)<=D&&max(g,k)>=G&&g!=k&&(l< -W||h>W))loc[10]+=v;
           loc[11]+=v*(g+k);
        }
    }
    for(int j=0;j<12;j++)totals[j]+=loc[j];
 }
 for(int j=0;j<12;j++)result[j]=totals[j];
}
}
