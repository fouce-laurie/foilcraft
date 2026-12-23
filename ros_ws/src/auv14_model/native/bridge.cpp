#include "auv_rhs_numeric_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"
#include <omp.h>
#include <mutex>
#include <algorithm>
#include <numeric>
extern "C" int v14_rhs(const double* state,const double* command,const double* parameters,const double* geometric,double* derivative,double* tau,double* mass,char* error){
 static std::mutex gate;std::lock_guard<std::mutex> lock(gate);
 try {static bool ready=false;if(!ready){mex_InitInfAndNan();omp_init_lock(&emlrtLockGlobal);omp_init_nest_lock(&auv_rhs_numeric_compiled_nestLockGlobal);ready=true;}
 int32_T shape[1];auv_rhs_numeric_compiled(state,command,parameters,0.,geometric,derivative,shape,tau,mass);if(shape[0]!=14)throw std::runtime_error("V14 water-state ABI mismatch");return 0;
 }catch(const std::exception& e){std::snprintf(error,2048,"%s",e.what());return 1;}
}
namespace original_mesh {
#define mexFunction exact_clip
#include "original_exact_clip.cpp.inc"
#undef mexFunction
}
extern "C" int v14_clip(const double* a,const double* b,const double* c,int n,const double* normal,double depth,double orientation,double volume,const double* center,const char* token,double* result,char* error){
 try{mxArray* in[9];for(int j=0;j<3;++j){in[j]=mxCreateDoubleMatrix(n,3,mxREAL);std::copy_n(j==0?a:j==1?b:c,3*n,mxGetPr(in[j]));}
 in[3]=mxCreateDoubleMatrix(3,1,mxREAL);std::copy_n(normal,3,mxGetPr(in[3]));in[4]=mxCreateDoubleScalar(depth);in[5]=mxCreateDoubleScalar(orientation);in[6]=mxCreateDoubleScalar(volume);in[7]=mxCreateDoubleMatrix(3,1,mxREAL);std::copy_n(center,3,mxGetPr(in[7]));size_t dims[]={1,std::strlen(token)};in[8]=mxCreateCharArray(2,dims);for(size_t j=0;j<dims[1];++j)mxGetChars(in[8])[j]=token[j];
 const mxArray* inputs[9];std::copy_n(in,9,inputs);mxArray* out[3];original_mesh::exact_clip(3,out,9,inputs);result[0]=mxGetScalar(out[0]);std::copy_n(mxGetPr(out[1]),3,result+1);result[4]=mxGetScalar(out[2]);for(auto* p:in)mxDestroyArray(p);for(auto* p:out)mxDestroyArray(p);return 0;
 }catch(const std::exception& e){std::snprintf(error,2048,"%s",e.what());return 1;}
}
