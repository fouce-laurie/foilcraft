#pragma once
#include <mex.h>
#include <charconv>
#include <cmath>
#include <string>
// Stream the existing packet directly, avoiding one json-c heap object per
// scalar. Shortest-roundtrip decimal preserves every finite double, including
// negative zero. Shapes, field order, UTF-8 and nonfinite->null match the bridge.
namespace v14_json {
inline void text(std::string& out,const char* value){
 out.push_back('"');const char hex[]="0123456789abcdef";
 if(value)for(auto* p=reinterpret_cast<const unsigned char*>(value);*p;++p){
  if(*p=='"'||*p=='\\'){out.push_back('\\');out.push_back(char(*p));}
  else if(*p<32){out+="\\u00";out.push_back(hex[*p>>4]);out.push_back(hex[*p&15]);}
  else out.push_back(char(*p));
 }
 out.push_back('"');
}
inline void number(std::string& out,double value){
 if(!std::isfinite(value)){out+="null";return;}
 char bytes[64];auto result=std::to_chars(bytes,bytes+sizeof(bytes),value);
 if(result.ec!=std::errc())mexErrMsgTxt("JSON double conversion failed");
 out.append(bytes,result.ptr);bool floating=false;
 for(auto* p=bytes;p!=result.ptr;++p)floating|=*p=='.'||*p=='e'||*p=='E';
 if(!floating)out+=".0";
}
inline void write(std::string& out,const mxArray* value){
 if(!value){out+="null";return;}
 const size_t count=mxGetNumberOfElements(value);
 if(mxIsChar(value)){char* bytes=mxArrayToString(value);text(out,bytes?bytes:"");mxFree(bytes);return;}
 if(mxIsStruct(value)){
  auto object=[&](size_t i){out.push_back('{');const int fields=mxGetNumberOfFields(value);for(int k=0;k<fields;++k){if(k)out.push_back(',');text(out,mxGetFieldNameByNumber(value,k));out.push_back(':');write(out,mxGetFieldByNumber(value,i,k));}out.push_back('}');};
  if(count==1){object(0);return;}
  out.push_back('[');for(size_t i=0;i<count;++i){if(i)out.push_back(',');object(i);}out.push_back(']');return;
 }
 const bool cells=mxIsCell(value),logical=mxIsLogical(value);
 if(!cells&&!logical&&!mxIsNumeric(value))mexErrMsgTxt("Unsupported JSON type");
 if(!cells&&!logical&&!mxIsDouble(value))mexErrMsgTxt("JSON requires double numeric arrays");
 auto item=[&](size_t i){if(cells)write(out,mxGetCell(value,i));else if(logical)out+=mxGetLogicals(value)[i]?"true":"false";else number(out,mxGetPr(value)[i]);};
 if(!cells&&count==1){item(0);return;}
 const size_t rows=mxGetM(value),cols=mxGetN(value);out.push_back('[');
 if(rows>1&&cols>1){for(size_t i=0;i<rows;++i){if(i)out.push_back(',');out.push_back('[');for(size_t k=0;k<cols;++k){if(k)out.push_back(',');item(i+rows*k);}out.push_back(']');}}
 else for(size_t i=0;i<count;++i){if(i)out.push_back(',');item(i);}
 out.push_back(']');
}
}
