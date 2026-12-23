#include <mex.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <vector>
using V=std::array<double,3>;
static const mxArray* field(const mxArray* a,const char* n){auto* v=mxGetField(a,0,n);if(!v)mexErrMsgIdAndTxt("V14:FoilABI","Missing %s",n);return v;}
static double val(const mxArray* a,const char* n){return mxGetScalar(field(a,n));}
static double clip(double x,double lo,double hi){return std::clamp(x,lo,hi);}
static double norm(V a){return std::sqrt(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]);}
static V cross(V a,V b){return {a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
static V read3(const mxArray* a){if(!mxIsDouble(a)||mxGetNumberOfElements(a)!=3)mexErrMsgTxt("V14 foil vector ABI");auto* x=mxGetPr(a);return {x[0],x[1],x[2]};}
static V rotate(const double* R,V x,bool transpose=false){V y{};for(int i=0;i<3;++i)for(int j=0;j<3;++j)y[i]+=R[transpose?j+3*i:i+3*j]*x[j];return y;}
struct Table{
 std::vector<double> axis,values;
 Table(const mxArray* p,const char* a,const char* v){auto* aa=field(p,a);auto* vv=field(p,v);size_t n=mxGetNumberOfElements(aa);if(n!=mxGetNumberOfElements(vv))mexErrMsgTxt("V14 foil table sizes");std::vector<size_t> indices(n);for(size_t i=0;i<n;++i)indices[i]=i;auto* x=mxGetPr(aa);auto* y=mxGetPr(vv);std::stable_sort(indices.begin(),indices.end(),[&](size_t i,size_t j){return x[i]<x[j];});for(auto i:indices){axis.push_back(x[i]);values.push_back(y[i]);}}
 double at(double q)const{auto i=std::upper_bound(axis.begin(),axis.end(),q);if(i==axis.begin())return NAN;if(i==axis.end())return values.back();size_t k=i-axis.begin()-1;double w=(q-axis[k])/(axis[k+1]-axis[k]);return values[k]+w*(values[k+1]-values[k]);}
 double limit()const{return std::min(axis.back(),-axis.front());}
};
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 if(nr!=12||nl<1||nl>3)mexErrMsgTxt("V14 foil point expects 12 inputs");
 V v=read3(in[0]),omega=read3(in[1]),r=read3(in[2]),rdot=read3(in[10]);
 if(!mxIsDouble(in[3])||mxGetNumberOfElements(in[3])!=9)mexErrMsgTxt("V14 foil rotation ABI");
 auto* R=mxGetPr(in[3]);auto* h=in[4];auto* foil=in[5];auto* P=in[8];auto* env=field(P,"env");auto* surface=field(P,"surface");auto* hydro=field(P,"hydro");auto* unified=field(P,"unified");
 double inc=mxGetScalar(in[6]),imm=mxGetScalar(in[7]),H=mxIsEmpty(in[9])?NAN:mxGetScalar(in[9]);bool has_depth=!mxIsEmpty(in[9]),distributed=mxGetScalar(in[11])!=0;
 double S=val(foil,"span")*val(foil,"chord");auto* override_area=mxGetField(foil,0,"area_each_user_override");if(override_area&&mxGetScalar(override_area))S=val(foil,"area_each");if(!std::isfinite(S)||S<0)mexErrMsgTxt("V14 foil area invalid");
 V velocity=cross(omega,r);for(int i=0;i<3;++i)velocity[i]+=v[i]+rdot[i];V local=rotate(R,velocity,true);double speed=norm(local),planar=std::hypot(local[0],local[2]);
 const char* names[]={"V","Vxz","q","S","immersion","alpha_rad","CL","CD","KL","KD","post_stall","speed_gate","lift_N","depth_H_m","mu"};
 double d[]={speed,planar,0,S,imm,0,0,0,0,0,0,0,0,NAN,NAN};double tau[6]{},aux[3]{};
 if(val(h,"enable")&&S>0&&speed>=1e-9&&imm>0){
  double rho=val(env,"rho");V force=rotate(R,{0,-.5*rho*S*imm*val(h,"Cy")*local[1]*std::abs(local[1]),0});V moment=cross(r,force);for(int i=0;i<3;++i){tau[i]=force[i];tau[3+i]=moment[i];}
  if(planar>=1e-9){
   double raw=val(h,"incidence")+inc+std::atan2(local[2],local[0]),alpha=std::atan2(std::sin(raw),std::abs(std::cos(raw))),adeg=alpha*180/M_PI;
   Table lift(hydro,"foil_alpha_deg","foil_CL"),drag(hydro,"foil_CD_alpha_deg","foil_CD"),cp(hydro,"foil_xcp_alpha_deg","foil_xcp_from_mac_m");
   bool use=val(hydro,"foil_table_enable")&&val(h,"use_common_table")&&lift.axis.size()>=2;
   bool sym=val(hydro,"foil_table_enforce_symmetry"),post=false;double acl,CL;
   auto sign=[](double x){return x<0?-1.:1.;};
   if(use){double limit=lift.limit(),q=clip(adeg,-limit,limit);CL=sym?sign(adeg)*.5*(lift.at(std::abs(q))-lift.at(-std::abs(q))):lift.at(q);if(sym&&std::abs(adeg)<std::numeric_limits<double>::epsilon())CL=0;acl=limit*(M_PI/180);}
   else{acl=val(h,"alpha_stall");CL=val(h,"CL_alpha")*clip(alpha,-acl,acl);}
   double clmax=val(h,"CL_max"),cd90=val(hydro,"foil_CD90");CL=clip(CL,-clmax,clmax);
   if(std::abs(alpha)>acl){double ss=std::sin(acl),cc=std::cos(acl),edge=std::abs(CL),a2=(edge-cd90*ss*cc)*ss/std::max(cc*cc,1e-9),a=std::abs(alpha);CL=sign(alpha)*(.5*cd90*std::sin(2*a)+a2*std::pow(std::cos(a),2)/std::max(std::sin(a),1e-9));CL=clip(CL,-clmax,clmax);post=true;}
   double acd,CD;
   if(use&&drag.axis.size()>=2){double limit=drag.limit(),q=clip(adeg,-limit,limit);CD=sym?.5*(drag.at(std::abs(q))+drag.at(-std::abs(q))):drag.at(q);CD=std::max(CD,0.);acd=limit*(M_PI/180);}
   else{acd=acl;double edge=clip(val(h,"CL_alpha")*acd,-clmax,clmax);CD=val(h,"CD0")+val(h,"K")*(std::abs(alpha)<=acd?CL*CL:edge*edge);}
   if(std::abs(alpha)>acd){double b2=(CD-cd90*std::pow(std::sin(acd),2))/std::max(std::cos(acd),1e-9);CD=std::max(cd90*std::pow(std::sin(std::abs(alpha)),2)+b2*std::cos(std::abs(alpha)),0.);post=true;}
   double xcp=cp.axis.size()>=2?cp.at(clip(adeg,cp.axis.front(),cp.axis.back())):NAN;
   double gate=clip((planar-val(hydro,"min_speed"))/std::max(val(hydro,"foil_speed_blend_width"),1e-6),0,1);gate=gate*gate*(3-2*gate);double q=.5*rho*planar*planar;
   has_depth=has_depth&&val(surface,"enable");double mu=NAN,KL=1,KD=1,near=0,chord=val(foil,"chord");
   if(has_depth){mu=std::max(H,0.)/std::max(chord,1e-6);double min=val(hydro,"glide_KL_min");KL=clip(1-(1-min)*std::exp(-mu/std::max(val(hydro,"glide_KL_depth"),1e-6)),min,1);KD=1+(val(hydro,"glide_KD_surface")-1)*std::exp(-mu/std::max(val(hydro,"glide_KD_depth"),1e-6));near=std::exp(-mu/std::max(val(unified,"near_surface_drag_depth"),1e-6));}
   if(distributed&&val(surface,"enable")&&val(surface,"foil_empirical_enable")&&has_depth){
    double depth=std::max(H,0.)/chord,Fr2=planar*planar/(val(env,"g")*chord),k=val(surface,"foil_depth_coefficient"),wave=val(surface,"foil_wave_drag_scale");
    double KB=(k*depth*depth+1)/(k*depth*depth+2),KF=1-std::exp(-.298-.433*std::sqrt(Fr2)-.544*depth),Ri=1+std::pow(1+depth/(.2+.14*val(foil,"span")/chord),-2);
    double CDi=std::min(std::max(val(h,"K"),0.)*CL*CL,std::max(CD-std::max(val(h,"CD0"),0.),0.));double t=clip((std::abs(alpha)-val(h,"alpha_stall"))/std::max(M_PI/2-val(h,"alpha_stall"),1e-6),0,1),attached=1-t*t*(3-2*t);KL=1+attached*(KB*KF-1);CD=std::max(CD+attached*CDi*(KL*KL*Ri-1),0.);
    double half=std::max(val(foil,"thickness")/2,1e-8*chord),s=clip((std::max(H,0.)-half)/half,0,1),wetgate=s*s*(3-2*s);if(Fr2>1e-14&&wetgate>0)CD+=wave*attached*wetgate*.5*std::pow(CL*KL,2)/Fr2*std::exp(-2*depth/Fr2);KD=1;
   }
   double underwater=val(hydro,"underwater_drag_enable"),weight=clip(underwater+(1-underwater)*near,0,1),D=weight*q*S*imm*CD*KD*gate,L=q*S*imm*CL*KL*gate;
   V f=rotate(R,{L*local[2]/planar-D*local[0]/planar,0,-L*local[0]/planar-D*local[2]/planar});V point=r;
   if(std::isfinite(xcp)&&val(h,"use_pressure_center_table")){double offset=val(field(hydro,"foil"),"mac_le_offset")+xcp;for(int i=0;i<3;++i)point[i]+=R[i]*offset;}
   V m=cross(point,f),couple=rotate(R,{0,q*S*imm*chord*val(h,"CM0")*gate,0});for(int i=0;i<3;++i){tau[i]+=f[i];tau[3+i]+=m[i]+couple[i];}aux[0]=L;aux[1]=D;aux[2]=alpha;
   d[2]=q;d[5]=alpha;d[6]=CL;d[7]=CD;d[8]=KL;d[9]=KD;d[10]=post;d[11]=gate;d[12]=L;d[13]=has_depth?H:NAN;d[14]=mu;
  }
 }
 out[0]=mxCreateDoubleMatrix(6,1,mxREAL);std::copy_n(tau,6,mxGetPr(out[0]));
 if(nl>1){out[1]=mxCreateDoubleMatrix(3,1,mxREAL);std::copy_n(aux,3,mxGetPr(out[1]));}
 if(nl>2){out[2]=mxCreateStructMatrix(1,1,15,names);for(int i=0;i<15;++i)mxSetField(out[2],0,names[i],i==10?mxCreateLogicalScalar(d[i]!=0):mxCreateDoubleScalar(d[i]));}
}
