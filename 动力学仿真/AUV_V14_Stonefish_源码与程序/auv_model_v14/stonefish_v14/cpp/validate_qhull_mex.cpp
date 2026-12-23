#include "native_qhull.hpp"
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){if(nl!=1||nr!=1)mexErrMsgTxt("One input/output required");out[0]=v14_qhull3(in[0]);}
