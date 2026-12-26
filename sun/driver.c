#include "fswAlgorithms/attGuidance/sunSafePoint/sunSafePoint.h"
#include "architecture/utilities/linearAlgebra.h"
#include <math.h>
#include <stdlib.h>
#include <stdio.h>
void _bskError(BSKLogger *l,const char *s){abort();}
void _bskLog(BSKLogger *l,logLevel_t k,const char *s){abort();}
int main(void){
    sunSafePointConfig cfg={0};
    cfg.minUnitMag=.1;
    cfg.smallAngle=.01*M_PI/180.;
    cfg.sHatBdyCmd[2]=1.;
    cfg.omega_RN_B[2]=.1;
    NavAttMsg_C sun={0},imu={0};
    NavAttMsg_C_init(&sun); NavAttMsg_C_init(&imu);
    NavAttMsg_C_subscribe(&cfg.sunDirectionInMsg,&sun); NavAttMsg_C_subscribe(&cfg.imuInMsg,&imu);
    NavAttMsgPayload data={0};
    NavAttMsg_C_write(&data,&imu,2,0);
    SelfInit_sunSafePoint(&cfg,1);
    AttGuidMsg_C sink={0}; AttGuidMsg_C_subscribe(&sink,&cfg.attGuidanceOutMsg);
    Reset_sunSafePoint(&cfg,0,1);
    double *v=data.vehSunPntBdy;
    int n=0;
    while(scanf("%la%la%la",v,v+1,v+2)==3){
        double norm=v3Norm(v);
        ++n;
        NavAttMsg_C_write(&data,&sun,2,n);
        Update_sunSafePoint(&cfg,n,1);
        AttGuidMsgPayload out=AttGuidMsg_C_read(&sink);
        double z=out.omega_RN_B[2];
        if(AttGuidMsg_C_timeWritten(&sink)!=n || (z!=0 && z!=.1)) return 2;
        printf("%a %a %a %a %a\n",norm,z,out.sigma_BR[0],out.sigma_BR[1],out.sigma_BR[2]);
    }
    return !n;
}
