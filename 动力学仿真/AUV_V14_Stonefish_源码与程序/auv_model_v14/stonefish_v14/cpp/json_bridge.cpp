// JSON process protocol, no dynamics or parameter calculations.
#include <mex.h>
#include <json-c/json.h>
#include <cmath>
#include <cstring>
#include <vector>
#include "json_stream.hpp"
static mxArray* decode(json_object* j){
 if(!j)return mxCreateDoubleScalar(mxGetNaN());
 switch(json_object_get_type(j)){
 case json_type_object:{std::vector<const char*> fields;json_object_object_foreach(j,k,v){fields.push_back(k);}auto* out=mxCreateStructMatrix(1,1,fields.size(),fields.data());for(auto* k:fields)mxSetField(out,0,k,decode(json_object_object_get(j,k)));return out;}
 case json_type_array:{size_t n=json_object_array_length(j);bool numbers=true,matrix=n>0;size_t cols=0;
  for(size_t i=0;i<n;++i){auto* item=json_object_array_get_idx(j,i);auto t=json_object_get_type(item);numbers &= t==json_type_double||t==json_type_int||t==json_type_boolean||t==json_type_null;matrix &= t==json_type_array;if(t==json_type_array){size_t c=json_object_array_length(item);if(i==0)cols=c;else matrix &= cols==c;for(size_t k=0;k<c;++k){auto tt=json_object_get_type(json_object_array_get_idx(item,k));matrix &= tt==json_type_double||tt==json_type_int||tt==json_type_boolean||tt==json_type_null;}}}
  if(numbers){auto* a=mxCreateDoubleMatrix(n,n?1:0,mxREAL);for(size_t i=0;i<n;++i)mxGetPr(a)[i]=(json_object_array_get_idx(j,i)?json_object_get_double(json_object_array_get_idx(j,i)):mxGetNaN());return a;}
  if(matrix){auto* a=mxCreateDoubleMatrix(n,cols,mxREAL);for(size_t i=0;i<n;++i)for(size_t k=0;k<cols;++k)mxGetPr(a)[i+n*k]=json_object_get_double(json_object_array_get_idx(json_object_array_get_idx(j,i),k));return a;}
  // Arrays of objects must be MATLAB struct arrays (force registry).
  if(n && json_object_get_type(json_object_array_get_idx(j,0))==json_type_object){auto* first=decode(json_object_array_get_idx(j,0));int nf=mxGetNumberOfFields(first);std::vector<const char*> fs;for(int k=0;k<nf;++k)fs.push_back(mxGetFieldNameByNumber(first,k));auto* a=mxCreateStructMatrix(n,1,nf,fs.data());for(size_t i=0;i<n;++i){auto* o=json_object_array_get_idx(j,i);for(int k=0;k<nf;++k)mxSetFieldByNumber(a,i,k,decode(json_object_object_get(o,fs[k])));}mxDestroyArray(first);return a;}
  auto* a=mxCreateCellMatrix(n,1);for(size_t i=0;i<n;++i)mxSetCell(a,i,decode(json_object_array_get_idx(j,i)));return a;}
 case json_type_string:return mxCreateString(json_object_get_string(j));
 case json_type_boolean:return mxCreateLogicalScalar(json_object_get_boolean(j));
 case json_type_int:case json_type_double:return mxCreateDoubleScalar(json_object_get_double(j));
 default:return mxCreateDoubleScalar(mxGetNaN());
 }
}
static json_object* encode(const mxArray* a){
 if(!a)return nullptr;size_t n=mxGetNumberOfElements(a);
 if(mxIsChar(a)){char* s=mxArrayToString(a);auto* out=json_object_new_string(s?s:"");mxFree(s);return out;}
 if(mxIsStruct(a)) {auto make=[&](size_t i){auto* o=json_object_new_object();for(int k=0;k<mxGetNumberOfFields(a);++k)json_object_object_add(o,mxGetFieldNameByNumber(a,k),encode(mxGetFieldByNumber(a,i,k)));return o;};if(n==1)return make(0);auto* out=json_object_new_array();for(size_t i=0;i<n;++i)json_object_array_add(out,make(i));return out;}
 if(mxIsCell(a)){auto* out=json_object_new_array();size_t rows=mxGetM(a),cols=mxGetN(a);if(rows>1&&cols>1){for(size_t i=0;i<rows;++i){auto* row=json_object_new_array();for(size_t k=0;k<cols;++k)json_object_array_add(row,encode(mxGetCell(a,i+rows*k)));json_object_array_add(out,row);}}else{for(size_t i=0;i<n;++i)json_object_array_add(out,encode(mxGetCell(a,i)));}return out;}
 if(mxIsNumeric(a)||mxIsLogical(a)){auto val=[&](size_t i)->json_object*{if(mxIsLogical(a))return json_object_new_boolean(mxGetLogicals(a)[i]);if(!mxIsDouble(a))mexErrMsgTxt("JSON requires double numeric arrays");double x=mxGetPr(a)[i];return std::isfinite(x)?json_object_new_double(x):nullptr;};if(n==1)return val(0);auto* out=json_object_new_array();size_t rows=mxGetM(a),cols=mxGetN(a);if(rows==1||cols==1){for(size_t i=0;i<n;++i)json_object_array_add(out,val(i));}else{for(size_t i=0;i<rows;++i){auto* row=json_object_new_array();for(size_t k=0;k<cols;++k)json_object_array_add(row,val(i+rows*k));json_object_array_add(out,row);}}return out;}
 mexErrMsgTxt("Unsupported JSON type");return nullptr;
}
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 if(nr!=1||nl>1)mexErrMsgTxt("One input required");
#ifdef V14_JSON_DECODE
 char* s=mxArrayToString(in[0]);auto* j=json_tokener_parse(s);mxFree(s);if(!j)mexErrMsgTxt("Invalid JSON");out[0]=decode(j);json_object_put(j);
#elif defined(V14_JSON_TREE_ENCODE)
 auto* j=encode(in[0]);out[0]=mxCreateString(json_object_to_json_string_ext(j,JSON_C_TO_STRING_PLAIN));json_object_put(j);
#else
 std::string serialized;serialized.reserve(192*1024);v14_json::write(serialized,in[0]);out[0]=mxCreateString(serialized.c_str());
#endif
}
