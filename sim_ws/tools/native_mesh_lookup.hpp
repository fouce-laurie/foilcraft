#pragma once
#include <cmath>
#include <algorithm>
#include <vector>
#include <string>
#include <numeric>
// Compile the supplied exact STL clipping implementation verbatim, namespaced.
namespace v14_original_mesh {
#define mexFunction v14_exact_clip_entry
#include "../../accelerators/auv_exact_clip_mex.cpp"
#undef mexFunction
}
inline LookupValue v14_mesh_value(const mxArray* mesh,double p,double r,double z){
 const double phi=r*M_PI/180,theta=p*M_PI/180;
 mxArray* normal=mxCreateDoubleMatrix(3,1,mxREAL);double* n=mxGetPr(normal);
 n[0]=-std::sin(theta);n[1]=std::cos(theta)*std::sin(phi);n[2]=std::cos(theta)*std::cos(phi);
 mxArray* offset=mxCreateDoubleScalar(z);
 const mxArray* inputs[]={mxGetField(mesh,0,"a"),mxGetField(mesh,0,"b"),mxGetField(mesh,0,"c"),normal,offset,mxGetField(mesh,0,"orientation"),mxGetField(mesh,0,"full_volume"),mxGetField(mesh,0,"full_center_b"),mxGetField(mesh,0,"acceleration_token")};
 mxArray* outputs[3]{};
 v14_original_mesh::v14_exact_clip_entry(3,outputs,9,inputs);
 LookupValue value;value.volume=mxGetScalar(outputs[0]);
 if(value.volume>1e-12)for(int i=0;i<3;++i)value.moment[i]=value.volume*mxGetPr(outputs[1])[i];
 for(auto* a:outputs)mxDestroyArray(a);mxDestroyArray(normal);mxDestroyArray(offset);return value;
}
