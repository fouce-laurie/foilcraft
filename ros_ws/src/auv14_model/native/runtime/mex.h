#pragma once
// Minimal numeric-array ABI for the original Coder mathematics. No MATLAB or
// Octave runtime, interpreter, simulator process or network is used onboard.
#include <vector>
#include <string>
#include <stdexcept>
#include <cstring>
#include <cstdlib>
#include <cmath>
#include <limits>
#include <cstdarg>
#include <cstdio>
using mwSize=size_t;using mwIndex=size_t;using mxChar=unsigned short;
enum mxClassID {mxDOUBLE_CLASS,mxCHAR_CLASS};enum mxComplexity {mxREAL};
struct mxArray {std::vector<size_t> dims;std::vector<double> numbers;std::vector<mxChar> chars;bool character=false;};
inline size_t mxGetNumberOfElements(const mxArray* a){return a->character?a->chars.size():a->numbers.size();}
inline const size_t* mxGetDimensions(const mxArray* a){return a->dims.data();}
inline size_t mxGetNumberOfDimensions(const mxArray* a){return a->dims.size();}
inline size_t mxGetM(const mxArray* a){return a->dims[0];}
inline size_t mxGetN(const mxArray* a){return a->dims[1];}
inline bool mxIsDouble(const mxArray* a){return !a->character;}
inline bool mxIsChar(const mxArray* a){return a->character;}
inline bool mxIsComplex(const mxArray*){return false;}
inline bool mxIsSparse(const mxArray*){return false;}
inline double* mxGetPr(const mxArray* a){return const_cast<double*>(a->numbers.data());}
inline void* mxGetData(const mxArray* a){return mxGetPr(a);}
inline mxChar* mxGetChars(const mxArray* a){return const_cast<mxChar*>(a->chars.data());}
inline double mxGetScalar(const mxArray* a){return a->numbers.empty()?0:a->numbers[0];}
inline mxArray* mxCreateNumericArray(int n,const size_t* dims,mxClassID c,mxComplexity){auto* a=new mxArray;a->dims.assign(dims,dims+n);size_t count=1;for(int i=0;i<n;++i)count*=dims[i];a->character=c==mxCHAR_CLASS;if(a->character)a->chars.resize(count);else a->numbers.resize(count);return a;}
inline mxArray* mxCreateDoubleMatrix(size_t m,size_t n,mxComplexity c){size_t dims[]={m,n};return mxCreateNumericArray(2,dims,mxDOUBLE_CLASS,c);}
inline mxArray* mxCreateDoubleScalar(double x){auto* a=mxCreateDoubleMatrix(1,1,mxREAL);a->numbers[0]=x;return a;}
inline mxArray* mxCreateCharArray(int n,const size_t* dims){return mxCreateNumericArray(n,dims,mxCHAR_CLASS,mxREAL);}
inline mxArray* mxDuplicateArray(const mxArray* a){return new mxArray(*a);}
inline void mxDestroyArray(mxArray* a){delete a;}
inline void* mxMalloc(size_t n){void* p=std::malloc(n);if(!p)throw std::bad_alloc();return p;}
inline void mxFree(void* p){std::free(p);}
inline char* mxArrayToString(const mxArray* a){auto* p=static_cast<char*>(mxMalloc(a->chars.size()+1));for(size_t i=0;i<a->chars.size();++i)p[i]=char(a->chars[i]);p[a->chars.size()]=0;return p;}
inline double mxGetInf(){return std::numeric_limits<double>::infinity();}
inline double mxGetNaN(){return std::numeric_limits<double>::quiet_NaN();}
inline bool mxIsInf(double x){return std::isinf(x);}
inline bool mxIsNaN(double x){return std::isnan(x);}
[[noreturn]] inline void mexErrMsgTxt(const char* msg){throw std::runtime_error(msg);}
[[noreturn]] inline void mexErrMsgIdAndTxt(const char*,const char* fmt,...){char buffer[2048];va_list a;va_start(a,fmt);vsnprintf(buffer,sizeof(buffer),fmt,a);va_end(a);throw std::runtime_error(buffer);}
inline int mexCallMATLAB(int,mxArray**,int,mxArray**,const char*){throw std::runtime_error("Unsupported interpreter callback in V14 numeric core");}
