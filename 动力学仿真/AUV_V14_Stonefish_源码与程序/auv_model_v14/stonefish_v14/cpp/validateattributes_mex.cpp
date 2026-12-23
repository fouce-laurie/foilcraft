// Keep all validations. Accelerate the common real dense double/logical case;
// unsupported attributes and failures use the unmodified Octave validator.
#include <mex.h>
#include <cmath>
#include <cstring>
#include <string>
static void reference(int nr,const mxArray** in){if(mexCallMATLAB(0,nullptr,nr,const_cast<mxArray**>(in),"v14_reference_validateattributes"))mexErrMsgTxt("Reference validation failed");}
static std::string text(const mxArray* a){if(!a||!mxIsChar(a))return "";char* s=mxArrayToString(a);std::string v=s;mxFree(s);return v;}
void mexFunction(int nl,mxArray**,int nr,const mxArray** in){if(nr!=3||nl||!mxIsCell(in[1])||!mxIsCell(in[2])||(!mxIsDouble(in[0])&&!mxIsLogical(in[0]))||mxIsComplex(in[0])||mxIsSparse(in[0])){reference(nr,in);return;}
 const mxArray* a=in[0];size_t n=mxGetNumberOfElements(a),dims=mxGetNumberOfDimensions(a);auto* shape=mxGetDimensions(a);bool accepted=mxGetNumberOfElements(in[1])==0;
 for(size_t i=0;i<mxGetNumberOfElements(in[1]);++i){auto c=text(mxGetCell(in[1],i));accepted|=c==mxGetClassName(a)||(mxIsDouble(a)&&(c=="numeric"||c=="float"));}if(!accepted){reference(nr,in);return;}
 auto get=[&](size_t i){return mxIsLogical(a)?double(mxGetLogicals(a)[i]):mxGetPr(a)[i];};
 for(size_t i=0;i<mxGetNumberOfElements(in[2]);++i){auto attr=text(mxGetCell(in[2],i));bool valid=true;
  if(attr=="real"||attr=="nonsparse")continue;
  if(attr=="scalar")valid=n==1;
  else if(attr=="vector")valid=dims==2&&(shape[0]==1||shape[1]==1);
  else if(attr=="row")valid=dims==2&&shape[0]==1;
  else if(attr=="column")valid=dims==2&&shape[1]==1;
  else if(attr=="nonempty")valid=n>0;
  else if(attr=="2d")valid=dims==2;
  else if(attr=="size"||attr=="numel"||attr==">"||attr==">="||attr=="<"||attr=="<="){
   if(++i>=mxGetNumberOfElements(in[2])){reference(nr,in);return;}auto* bound=mxGetCell(in[2],i);if(!mxIsDouble(bound)){reference(nr,in);return;}
   if(attr=="size"){if(mxGetM(bound)!=1){reference(nr,in);return;}valid=mxGetNumberOfElements(bound)==dims;for(size_t j=0;j<dims&&valid;++j){double wanted=mxGetPr(bound)[j];valid=std::isnan(wanted)||wanted==shape[j];}}
   else if(attr=="numel")valid=mxGetNumberOfElements(bound)==1&&mxGetScalar(bound)==n;
   else{if(mxGetNumberOfElements(bound)!=1){reference(nr,in);return;}double b=mxGetScalar(bound);for(size_t j=0;j<n&&valid;++j){double v=get(j);valid=attr==">"?v>b:attr==">="?v>=b:attr=="<"?v<b:v<=b;}}
  }else if(attr=="finite"||attr=="nonnan"||attr=="positive"||attr=="nonnegative"||attr=="nonzero"||attr=="integer"||attr=="binary"){
   for(size_t j=0;j<n&&valid;++j){double v=get(j);valid=attr=="finite"?std::isfinite(v):attr=="nonnan"?!std::isnan(v):attr=="positive"?v>0:attr=="nonnegative"?v>=0:attr=="nonzero"?v!=0:attr=="integer"?std::isfinite(v)&&std::floor(v)==v:(v==0||v==1);}
  }else{reference(nr,in);return;}
  if(!valid){reference(nr,in);return;}
 }
}
