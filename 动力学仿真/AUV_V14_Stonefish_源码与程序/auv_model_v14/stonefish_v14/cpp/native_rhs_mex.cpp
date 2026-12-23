#include <mex.h>
#include "auv_rhs_numeric_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"
#include <omp.h>
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 if(nr!=5||nl<1||nl>3)mexErrMsgTxt("V14 RHS expects five numeric inputs and one to three outputs");
 const size_t counts[5]={14,27,1728,1,7};for(int i=0;i<5;++i)if(!mxIsDouble(in[i])||mxIsComplex(in[i])||mxGetNumberOfElements(in[i])!=counts[i])mexErrMsgTxt("V14 RHS ABI mismatch");
 static bool initialized=false;if(!initialized){mex_InitInfAndNan();omp_init_lock(&emlrtLockGlobal);omp_init_nest_lock(&auv_rhs_numeric_compiled_nestLockGlobal);initialized=true;}
 double f[14],tau[6],M[36];int32_T shape[1];
 auv_rhs_numeric_compiled(mxGetPr(in[0]),mxGetPr(in[1]),mxGetPr(in[2]),mxGetScalar(in[3]),mxGetPr(in[4]),f,shape,tau,M);
 out[0]=mxCreateDoubleMatrix(shape[0],1,mxREAL);std::memcpy(mxGetPr(out[0]),f,shape[0]*sizeof(double));
 if(nl>1){out[1]=mxCreateDoubleMatrix(6,1,mxREAL);std::memcpy(mxGetPr(out[1]),tau,sizeof(tau));}
 if(nl>2){out[2]=mxCreateDoubleMatrix(6,6,mxREAL);std::memcpy(mxGetPr(out[2]),M,sizeof(M));}
}
