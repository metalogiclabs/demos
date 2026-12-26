#include "fswAlgorithms/attGuidance/sunSafePoint/sunSafePoint.h"
#include "architecture/utilities/linearAlgebra.h"
#include <math.h>
#include <stdlib.h>
#include <stdio.h>
void _bskError(BSKLogger *l,const char *s){abort();}
void _bskLog(BSKLogger *l,logLevel_t k,const char *s){abort();}
void guide(double *in, double *out){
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

    for(int i=0;i<3;i++) data.omega_BN_B[i]=in[i+3];
    NavAttMsg_C_write(&data,&imu,2,1);
    for(int i=0;i<3;i++) data.vehSunPntBdy[i]=in[i];
    NavAttMsg_C_write(&data,&sun,2,1);
    Update_sunSafePoint(&cfg,1,1);
    AttGuidMsgPayload g=AttGuidMsg_C_read(&sink);
    for(int i=0;i<3;i++){
        out[i]=g.sigma_BR[i];
        out[3+i]=g.omega_BR_B[i];
        out[6+i]=g.omega_RN_B[i];
    }
}
