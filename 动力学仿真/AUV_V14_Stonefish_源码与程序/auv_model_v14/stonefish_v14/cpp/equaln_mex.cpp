// Exact cache-key equality for ordinary V14 numeric/struct/cell data.
// Unknown classes and cross-class numeric comparisons use Octave's reference.
#include <mex.h>
#include <cmath>
#include <cstring>
static bool reference(const mxArray* a,const mxArray* b){mxArray* result=nullptr;mxArray* in[]={const_cast<mxArray*>(a),const_cast<mxArray*>(b)};if(mexCallMATLAB(1,&result,2,in,mxIsClass(a,"function_handle")&&mxIsClass(b,"function_handle")?"eq":"v14_reference_isequaln"))mexErrMsgTxt("Reference equality failed");bool same=mxIsLogicalScalarTrue(result);mxDestroyArray(result);return same;}
static bool equal(const mxArray* a,const mxArray* b){
 if(!a||!b)return a==b;
 if(mxGetClassID(a)!=mxGetClassID(b)||mxIsSparse(a)||mxIsSparse(b)||mxIsComplex(a)||mxIsComplex(b))return reference(a,b);
 size_t dims=mxGetNumberOfDimensions(a);if(dims!=mxGetNumberOfDimensions(b))return false;for(size_t i=0;i<dims;++i)if(mxGetDimensions(a)[i]!=mxGetDimensions(b)[i])return false;
 size_t n=mxGetNumberOfElements(a);
 if(mxIsStruct(a)){int fields=mxGetNumberOfFields(a);if(fields!=mxGetNumberOfFields(b))return false;for(int j=0;j<fields;++j){int k=mxGetFieldNumber(b,mxGetFieldNameByNumber(a,j));if(k<0)return false;for(size_t i=0;i<n;++i)if(!equal(mxGetFieldByNumber(a,i,j),mxGetFieldByNumber(b,i,k)))return false;}return true;}
 if(mxIsCell(a)){for(size_t i=0;i<n;++i)if(!equal(mxGetCell(a,i),mxGetCell(b,i)))return false;return true;}
 if(mxIsDouble(a)){auto* x=mxGetPr(a);auto* y=mxGetPr(b);for(size_t i=0;i<n;++i)if(x[i]!=y[i]&&!(std::isnan(x[i])&&std::isnan(y[i])))return false;return true;}
 if(mxIsSingle(a)){auto* x=static_cast<float*>(mxGetData(a));auto* y=static_cast<float*>(mxGetData(b));for(size_t i=0;i<n;++i)if(x[i]!=y[i]&&!(std::isnan(x[i])&&std::isnan(y[i])))return false;return true;}
 if(mxIsNumeric(a)||mxIsChar(a)||mxIsLogical(a))return !n||std::memcmp(mxGetData(a),mxGetData(b),n*mxGetElementSize(a))==0;
 return reference(a,b);
}
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){if(nr<2||nl>1)mexErrMsgTxt("isequaln requires at least two inputs");bool same=true;for(int i=1;i<nr&&same;++i)same=equal(in[0],in[i]);out[0]=mxCreateLogicalScalar(same);}
