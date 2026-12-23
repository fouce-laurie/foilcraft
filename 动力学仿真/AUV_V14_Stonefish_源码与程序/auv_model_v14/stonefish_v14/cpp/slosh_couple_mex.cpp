#include <mex.h>
#include "slosh_demo.hpp"
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 const size_t sizes[]={16,12,3,36,6};if(nr!=5||nl<1||nl>3)mexErrMsgTxt("Slosh coupling expects five inputs");
 for(int i=0;i<5;++i)if(!mxIsDouble(in[i])||mxGetNumberOfElements(in[i])!=sizes[i])mexErrMsgTxt("Slosh coupling ABI mismatch");
 try{auto r=v14_slosh::evaluate(mxGetPr(in[0]),mxGetPr(in[1]),mxGetPr(in[2]),mxGetPr(in[3]),mxGetPr(in[4]));
 out[0]=mxCreateDoubleMatrix(6,1,mxREAL);std::copy(r.reaction.begin(),r.reaction.end(),mxGetPr(out[0]));
 if(nl>1){out[1]=mxCreateDoubleMatrix(2,1,mxREAL);if(r.active)mxGetPr(out[1])[0]=mxGetPr(in[0])[15];mxGetPr(out[1])[1]=r.qdd[0];}
 if(nl>2){auto row=v14_slosh::record(mxGetPr(in[0]),r);out[2]=mxCreateDoubleMatrix(28,1,mxREAL);std::copy(row.begin(),row.end(),mxGetPr(out[2]));}
 }catch(const std::exception& e){mexErrMsgTxt(e.what());}
}
