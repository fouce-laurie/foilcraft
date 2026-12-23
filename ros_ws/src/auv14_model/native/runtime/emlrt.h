#pragma once
// Octave runtime adapter for the supplied MATLAB Coder numerical source.
// Diagnostics and convex-hull callbacks execute in Octave, without changing
// generated numerical expressions or silently bypassing validation failures.
#include "tmwtypes.h"
#include <mex.h>
#include <cstring>
#include <limits>
#include <vector>
#include "../native_qhull.hpp"
using emlrtCTX=void*;using emlrtConstCTX=const void*;
struct emlrtMCInfo{int32_T line,col;const char* name;const char* path;};
struct emlrtRTEInfo{int32_T line,col;const char* name;const char* path;};
struct emlrtMsgIdentifier{const char* fIdentifier;const emlrtMsgIdentifier* fParent;bool bParentIsCell;};
struct emlrtContext{bool first,initialized;uint32_T version;void* error;const char* name;void* stack;bool debug;uint32_T signature[4];void* memory;};
using EmlrtLockeeFunction=void(*)(emlrtConstCTX,void*);
inline void emlrtCallLockeeFunction(EmlrtLockeeFunction f,emlrtConstCTX c,void* p){f(c,p);}
inline void* emlrtMallocMex(size_t n){return mxMalloc(n);}
inline void emlrtFreeMex(void* p){mxFree(p);}
inline void emlrtHeapAllocationErrorR2012b(emlrtRTEInfo*,emlrtConstCTX){mexErrMsgTxt("Native V14 allocation failed");}
inline uint32_T emlrtSizeMulR2012b(uint32_T a,uint32_T b,emlrtRTEInfo*,emlrtConstCTX){if(b && a>std::numeric_limits<uint32_T>::max()/b)mexErrMsgTxt("Native V14 array size overflow");return a*b;}
inline void emlrtHeapReferenceStackEnterFcnR2012b(emlrtCTX){}
inline void emlrtHeapReferenceStackLeaveFcnR2012b(emlrtCTX){}
inline void emlrtEnterParallelRegion(emlrtConstCTX,bool){}
inline int emlrtAllocRegionTLSs(emlrtConstCTX,bool,int,int){return 1;}
inline void emlrtExitParallelRegion(emlrtConstCTX,bool){}
inline const mxArray* emlrtCreateCharArray(int n,const int32_T* d){std::vector<mwSize> dims(d,d+n);return mxCreateCharArray(n,dims.data());}
inline void emlrtInitCharArrayR2013a(emlrtCTX,int n,const mxArray* a,const char* s){auto* p=mxGetChars(a);for(int i=0;i<n;++i)p[i]=s[i];}
inline void emlrtAssign(const mxArray** out,const mxArray* a){*out=a;}
inline const mxArray* emlrtCreateDoubleScalar(double x){return mxCreateDoubleScalar(x);}
inline const mxArray* emlrtCreateNumericArray(int n,const int32_T* d,mxClassID c,mxComplexity complex){std::vector<mwSize> dims(d,d+n);return mxCreateNumericArray(n,dims.data(),c,complex);}
inline double* emlrtMxGetPr(const mxArray* a){return mxGetPr(a);}
inline const mxArray* emlrtAlias(const mxArray* a){return mxDuplicateArray(a);}
inline void emlrtDestroyArray(const mxArray** a){mxDestroyArray(const_cast<mxArray*>(*a));*a=nullptr;}
inline const mxArray* emlrtCallMATLABR2012b(emlrtCTX,int nl,const mxArray** out,int nr,const mxArray** in,const char* name,bool,emlrtMCInfo*){if(nl==1&&nr==1&&std::strcmp(name,"convhulln")==0){out[0]=v14_qhull3(in[0]);return out[0];}std::vector<mxArray*> outputs(nl);std::vector<mxArray*> inputs;for(int i=0;i<nr;++i)inputs.push_back(const_cast<mxArray*>(in[i]));if(mexCallMATLAB(nl,outputs.data(),nr,inputs.data(),name))mexErrMsgTxt("Native V14 callback failed");for(int i=0;i<nl;++i)out[i]=outputs[i];return nl?out[0]:nullptr;}
inline void emlrtCheckVsBuiltInR2012b(emlrtCTX,const emlrtMsgIdentifier*,const mxArray* a,const char*,bool,unsigned n,const void* lim,const bool* variable,int32_T* dims){if(!mxIsDouble(a)||mxGetNumberOfDimensions(a)!=n)mexErrMsgTxt("Native V14 callback type mismatch");auto* bounds=static_cast<const int32_T*>(lim);auto* shape=mxGetDimensions(a);for(unsigned i=0;i<n;++i){if(shape[i]>mwSize(bounds[i])||(!variable[i]&&shape[i]!=mwSize(bounds[i])))mexErrMsgTxt("Native V14 callback shape mismatch");dims[i]=shape[i];}}
inline void emlrtImportArrayR2015b(emlrtCTX,const mxArray* a,void* data,int bytes,bool){std::memcpy(data,mxGetData(a),mxGetNumberOfElements(a)*bytes);}
