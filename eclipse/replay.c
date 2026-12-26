#include "fswAlgorithms/attDetermination/CSSEst/cssWlsEst.h"
#include "fswAlgorithms/attGuidance/sunSafePoint/sunSafePoint.h"
#include <stdio.h>
#include <stdlib.h>
void _bskError(BSKLogger*l,const char*s){abort();}
void _bskLog(BSKLogger*l,logLevel_t t,const char*s){abort();}
int main(void){
    CSSWLSConfig w={0};
    sunSafePointConfig g={0};
    CSSConfigMsg_C config={0};
    CSSArraySensorMsg_C css={0};
    NavAttMsg_C imu={0};
    AttGuidMsg_C sink={0};
    CSSConfigMsgPayload m={0};
    CSSArraySensorMsgPayload data={0};
    NavAttMsgPayload nav={0};
    m.nCSS=8;
    for(int i=0;i<8;i++){
        m.cssVals[i].CBias=1;
        for(int j=0;j<3;j++) if(scanf("%la",&m.cssVals[i].nHat_B[j])!=1)return 1;
    }
    CSSConfigMsg_C_init(&config);
    CSSArraySensorMsg_C_init(&css);
    NavAttMsg_C_init(&imu);
    CSSConfigMsg_C_subscribe(&w.cssConfigInMsg,&config);
    CSSArraySensorMsg_C_subscribe(&w.cssDataInMsg,&css);
    CSSConfigMsg_C_write(&m,&config,1,0);
    SelfInit_cssWlsEst(&w,2);
    NavAttMsg_C_subscribe(&g.sunDirectionInMsg,&w.navStateOutMsg);
    NavAttMsg_C_subscribe(&g.imuInMsg,&imu);
    g.sHatBdyCmd[2]=1.;
    SelfInit_sunSafePoint(&g,3);
    AttGuidMsg_C_subscribe(&sink,&g.attGuidanceOutMsg);
    Reset_cssWlsEst(&w,0,2);
    Reset_sunSafePoint(&g,0,3);
    for(int i=0;i<3601;i++){
        for(int j=0;j<8;j++)if(scanf("%la",&data.CosValue[j])!=1)return 2;
        for(int j=0;j<3;j++)if(scanf("%la",&nav.omega_BN_B[j])!=1)return 3;
        uint64_t t=1000000000ULL*i;
        CSSArraySensorMsg_C_write(&data,&css,1,t);
        NavAttMsg_C_write(&nav,&imu,1,t);
        Update_cssWlsEst(&w,t,2);
        Update_sunSafePoint(&g,t,3);
        AttGuidMsgPayload a=AttGuidMsg_C_read(&sink);
        double *s=w.navStateOutMsg.payload.vehSunPntBdy;
        printf("%a %a %a %a %a %a\n",s[0],s[1],s[2],a.sigma_BR[0],a.sigma_BR[1],a.sigma_BR[2]);
    }
}
