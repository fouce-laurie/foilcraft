#include <mex.h>
#include "planar_water.hpp"
// Isolated geometry comparison adapter; reference handles unsupported inputs.
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 if(nr!=3||nl<1||nl>5)mexErrMsgTxt("Planar water geometry expects d, normal, volume");
 for(int i=0;i<3;++i)if(!mxIsDouble(in[i])||mxIsComplex(in[i])||mxGetNumberOfElements(in[i])!=(i==2?1:3))mexErrMsgTxt("Planar geometry ABI mismatch");
 double V,first[3],second[9],cut;
 const bool planar=v14_planar_water::geometry(mxGetPr(in[0]),mxGetPr(in[1]),mxGetScalar(in[2]),V,first,second,cut);
 if(planar){
  out[0]=mxCreateDoubleScalar(V);
  if(nl>1){out[1]=mxCreateDoubleMatrix(3,1,mxREAL);std::copy_n(first,3,mxGetPr(out[1]));}
  if(nl>2){out[2]=mxCreateDoubleMatrix(3,3,mxREAL);std::copy_n(second,9,mxGetPr(out[2]));}
  if(nl>3)out[3]=mxCreateDoubleScalar(cut);
 }else{
  mxArray* inputs[]={const_cast<mxArray*>(in[0]),const_cast<mxArray*>(in[1]),const_cast<mxArray*>(in[2])};
  if(mexCallMATLAB(std::min(nl,4),out,3,inputs,"v14_flood_geometry"))mexErrMsgTxt("Original geometry fallback failed");
 }
 if(nl>4)out[4]=mxCreateLogicalScalar(planar);
}
