#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include "copilot.h"
double input_signal;
static int calls;
void handlerKeepRoverInCheck(void) { ++calls; }
int alarm_bit(double x) {
    calls = 0;
    input_signal = x;
    step();
    return calls;
}
__attribute__((noinline,noclone))
double position(double a, double b, double c) {
#ifdef EXPLICIT
    return fma(a,b,c);
#else
    return a*b+c;
#endif
}
int main(void) {
    double pool[30];
    int n=0, split=0, fused=0, diff=0, other=0;
    for(int k=1;k<=5;k++)
        for(int s=-1;s<=1;s+=2) {
            double x=s*k*0.5;
            pool[n++]=x;
            pool[n++]=nextafter(x,-INFINITY);
            pool[n++]=nextafter(x,INFINITY);
        }
    for(int i=0;i<n;i++) for(int j=0;j<n;j++) for(int k=0;k<n;k++) {
        double a=pool[i], b=pool[j], c=pool[k];
        volatile double p=a*b;
        double x=p+c, y=fma(a,b,c), z=position(a,b,c);
        int u=alarm_bit(x), v=alarm_bit(y), w=alarm_bit(z);
        if (u!=(fabs(x)>2.5)||v!=(fabs(y)>2.5)||w!=(fabs(z)>2.5)) return 2;
        if(u==v) continue;
        if(!diff++) printf("FIRST %a %a %a split=%a fused=%a actual=%a bits=%d%d%d\n",a,b,c,x,y,z,u,v,w);
        if(w==u) split++; else if(w==v) fused++; else other++;
    }
    printf("COUNT %d split=%d fused=%d other=%d\n",diff,split,fused,other);
    return !diff || other;
}
