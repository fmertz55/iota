#include <stdint.h>
#include <stdlib.h>
#include <string.h>
/* Second-order rule. State (p,c) = (x_{t-1}, x_t).
   forward : (p,c) -> (c, f(c) ^ p)
   backward: (p,c) -> (f(p) ^ c, p)
   f(l,c,r) = bit (4l+2c+r) of w; periodic ring of N cells. */
void evolve(uint8_t *p, uint8_t *c, int N, int steps, int w, int backward){
  uint8_t tab[8]; for(int i=0;i<8;i++) tab[i]=(uint8_t)((w>>i)&1);
  uint8_t *buf[3]; buf[0]=malloc(N); buf[1]=malloc(N); buf[2]=malloc(N);
  memcpy(buf[0],p,N); memcpy(buf[1],c,N);
  uint8_t *a=buf[0], *b=buf[1], *t=buf[2];
  for(int s=0;s<steps;s++){
    if(!backward){
      uint8_t *x=b;
      t[0]=tab[(x[N-1]<<2)|(x[0]<<1)|x[1]]^a[0];
      for(int i=1;i<N-1;i++) t[i]=tab[(x[i-1]<<2)|(x[i]<<1)|x[i+1]]^a[i];
      t[N-1]=tab[(x[N-2]<<2)|(x[N-1]<<1)|x[0]]^a[N-1];
      uint8_t *old=a; a=b; b=t; t=old;
    } else {
      uint8_t *x=a;
      t[0]=tab[(x[N-1]<<2)|(x[0]<<1)|x[1]]^b[0];
      for(int i=1;i<N-1;i++) t[i]=tab[(x[i-1]<<2)|(x[i]<<1)|x[i+1]]^b[i];
      t[N-1]=tab[(x[N-2]<<2)|(x[N-1]<<1)|x[0]]^b[N-1];
      uint8_t *old=b; b=a; a=t; t=old;
    }
  }
  memcpy(p,a,N); memcpy(c,b,N);
  free(buf[0]); free(buf[1]); free(buf[2]);
}
