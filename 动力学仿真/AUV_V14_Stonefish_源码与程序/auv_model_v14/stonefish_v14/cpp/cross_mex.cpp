#include <mex.h>
#include <cstring>
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 bool fast=nr==2&&nl<=1&&mxIsDouble(in[0])&&mxIsDouble(in[1])&&!mxIsComplex(in[0])&&!mxIsComplex(in[1])&&!mxIsSparse(in[0])&&!mxIsSparse(in[1])&&mxGetNumberOfElements(in[0])==3&&mxGetNumberOfElements(in[1])==3&&mxGetNumberOfDimensions(in[0])==2&&mxGetNumberOfDimensions(in[1])==2&&mxGetM(in[0])==mxGetM(in[1])&&mxGetN(in[0])==mxGetN(in[1]);
 if(!fast){if(mexCallMATLAB(nl,out,nr,const_cast<mxArray**>(in),"v14_reference_cross"))mexErrMsgTxt("Reference cross failed");return;}
 const double* a=mxGetPr(in[0]);const double* b=mxGetPr(in[1]);out[0]=mxCreateDoubleMatrix(mxGetM(in[0]),mxGetN(in[0]),mxREAL);double* c=mxGetPr(out[0]);c[0]=a[1]*b[2]-a[2]*b[1];c[1]=a[2]*b[0]-a[0]*b[2];c[2]=a[0]*b[1]-a[1]*b[0];
}
