#include <mex.h>
#include "auv_rhs_numeric_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"
#include "native_lookup.hpp"
#include "native_trace.hpp"
thread_local double v14_sample_trace[21];
thread_local bool v14_capture_enabled=false;
thread_local mxArray* v14_captured_snapshot=nullptr;
#include <array>
#include <algorithm>
#include <cmath>
#include <omp.h>
// Quaternion RK4 and prescribed folding match model/auv_integrate_rk4.m and
// model/auv_fold_motion.m. Only their execution language and boundary change.
using State=std::array<double,15>;
static double norm(const double* a,int n){double s=0;for(int i=0;i<n;++i)s+=a[i]*a[i];return std::sqrt(s);}
static void decode(const State& z,const double* reference,double* x){double q[4];double length=norm(&z[3],4);for(int i=0;i<4;++i)q[i]=z[3+i]/length;double w=q[0],a=q[1],b=q[2],c=q[3];double R00=1-2*(b*b+c*c),R10=2*(a*b+w*c),R20=2*(a*c-w*b),R21=2*(b*c+w*a),R22=1-2*(a*a+b*b),R01=2*(a*b-w*c),R11=1-2*(a*a+c*c);double theta=std::asin(std::clamp(-R20,-1.,1.));double angles[3];
 if(std::hypot(R00,R10)>1e-10){angles[0]=std::atan2(R21,R22);angles[1]=theta;angles[2]=std::atan2(R10,R00);}else{theta=std::copysign(M_PI/2,-R20);double yaw=reference[2],roll=std::atan2(R01,R11);roll=theta>0?roll+yaw:-roll-yaw;angles[0]=roll;angles[1]=theta;angles[2]=yaw;}
 double alternate[]={angles[0]+M_PI,M_PI-angles[1],angles[2]+M_PI},da[3],db[3];for(int i=0;i<3;++i){angles[i]+=2*M_PI*std::round((reference[i]-angles[i])/(2*M_PI));alternate[i]+=2*M_PI*std::round((reference[i]-alternate[i])/(2*M_PI));da[i]=angles[i]-reference[i];db[i]=alternate[i]-reference[i];}bool use=norm(db,3)<norm(da,3);for(int i=0;i<3;++i){x[i]=z[i];x[3+i]=use?alternate[i]:angles[i];}for(int i=0;i<6;++i)x[6+i]=z[7+i];x[12]=z[13];x[13]=z[14];
}
static void fold(double* values,const double* base,const double* p,double t){std::copy_n(base,27,values);double coeff[12];std::copy_n(p+7,12,coeff);double rates[]={base[23],base[24]},accel[]={base[25],base[26]},degrees[]={base[0],base[1]};if(p[6]){degrees[1]=degrees[0];rates[1]=rates[0];accel[1]=accel[0];for(int k=0;k<6;++k)coeff[1+2*k]=coeff[2*k];}
 for(int j=0;j<2;++j){double q0=std::clamp(degrees[j]*(M_PI/180),p[0],p[1]),v=std::clamp(rates[j],-p[2],p[2]),a=accel[j],q;
  if(p[3]){double at=std::clamp(p[4]+t,0.,p[5]);double powers[]={1,at,at*at,std::pow(at,3),std::pow(at,4),std::pow(at,5)},dv[]={0,1,2*at,3*at*at,4*std::pow(at,3),5*std::pow(at,4)},ddv[]={0,0,2,6*at,12*at*at,20*std::pow(at,3)};q=v=a=0;for(int k=0;k<6;++k){q+=coeff[j+2*k]*powers[k];v+=coeff[j+2*k]*dv[k];a+=coeff[j+2*k]*ddv[k];}if(at>=p[5])v=a=0;
  }else{q=q0+t*v+.5*t*t*a;double initial=v;v+=t*a;if(std::abs(v)>p[2]&&a!=0){double bound=std::copysign(p[2],v),hit=(bound-initial)/a;q=q0+initial*hit+.5*a*hit*hit+bound*(t-hit);v=bound;a=0;}}
  v=std::clamp(v,-p[2],p[2]);if(q<=p[0]){q=p[0];if(v<0||(v==0&&a<0))v=a=0;}else if(q>=p[1]){q=p[1];if(v>0||(v==0&&a>0))v=a=0;}values[j]=q*(180/M_PI);values[23+j]=v;values[25+j]=a;
 }
}
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 if((nr!=10&&nr!=11)||nl<1||nl>5)mexErrMsgTxt("V14 native step expects 10 inputs and one output");const size_t counts[]={14,27,1728,1,1,1,0,5,19,2};for(int i=0;i<10;++i)if(i!=6&&(!mxIsDouble(in[i])||mxIsComplex(in[i])||mxGetNumberOfElements(in[i])!=counts[i]))mexErrMsgTxt("V14 step ABI mismatch");
 static bool initialized=false;if(!initialized){mex_InitInfAndNan();omp_init_lock(&emlrtLockGlobal);omp_init_nest_lock(&auv_rhs_numeric_compiled_nestLockGlobal);initialized=true;}
 double input[14],base[27],motion[19];std::copy_n(mxGetPr(in[0]),14,input);std::copy_n(mxGetPr(in[1]),27,base);std::copy_n(mxGetPr(in[8]),19,motion);const double* parameters=mxGetPr(in[2]);const double* settings=mxGetPr(in[7]);const double* water=mxGetPr(in[9]);double absolute=mxGetScalar(in[3]),Ts=mxGetScalar(in[4]),maxstep=mxGetScalar(in[5]);if(!std::isfinite(Ts)||Ts<=0||maxstep<=0)mexErrMsgTxt("Invalid integration step");NativeLookup lookup(in[6]);
 int count=nr==11?int(mxGetScalar(in[10])):1;
 if(count<1||count>8||(nr==11&&mxGetScalar(in[10])!=count))mexErrMsgTxt("V14 batch count must be an integer from 1 to 8");
 v14_capture_enabled=false;
 if(v14_captured_snapshot){mxDestroyArray(v14_captured_snapshot);v14_captured_snapshot=nullptr;}
 out[0]=mxCreateDoubleMatrix(14,count,mxREAL);
 if(nl>1)out[1]=mxCreateDoubleMatrix(22,count,mxREAL);
 for(int sample=0;sample<count;++sample){
 State z{};std::copy_n(input,3,z.begin());double p=input[3]/2,t=input[4]/2,y=input[5]/2;z[3]=std::cos(p)*std::cos(t)*std::cos(y)+std::sin(p)*std::sin(t)*std::sin(y);z[4]=std::sin(p)*std::cos(t)*std::cos(y)-std::cos(p)*std::sin(t)*std::sin(y);z[5]=std::cos(p)*std::sin(t)*std::cos(y)+std::sin(p)*std::cos(t)*std::sin(y);z[6]=std::cos(p)*std::cos(t)*std::sin(y)-std::sin(p)*std::sin(t)*std::cos(y);for(int i=0;i<6;++i)z[7+i]=input[6+i];z[13]=input[12];z[14]=input[13];double reference[3];std::copy_n(input+3,3,reference);
 auto derivative=[&](const State& state,double time){double x[14],values[27],environment[7],f[14],tau[6],M[36];int32_T size[1];decode(state,reference,x);
  if(x[12]<-water[1]||x[12]>water[0]+water[1]||x[13]<-water[1])mexErrMsgTxt("V14 water/air state outside bounds");x[12]=std::clamp(x[12],0.,water[0]);x[13]=std::max(x[13],0.);
  fold(values,base,motion,time);lookup.environment(x,settings,environment);auv_rhs_numeric_compiled(x,values,parameters,absolute+time,environment,f,size,tau,M);if(size[0]!=14)mexErrMsgTxt("Native step requires 14 state RHS");State result;std::copy_n(f,3,result.begin());const double* q=&state[3];const double* w=&state[10];result[3]=.5*(-(q[1]*w[0]+q[2]*w[1]+q[3]*w[2]));result[4]=.5*(q[0]*w[0]+q[2]*w[2]-q[3]*w[1]);result[5]=.5*(q[0]*w[1]+q[3]*w[0]-q[1]*w[2]);result[6]=.5*(q[0]*w[2]+q[1]*w[1]-q[2]*w[0]);std::copy_n(f+6,6,result.begin()+7);result[13]=f[12];result[14]=f[13];return result;};
 int n=std::max(1,int(std::ceil(Ts/maxstep-1e-12)));double h=Ts/n;auto add=[](const State& a,const State& b,double scale){State result;for(int i=0;i<15;++i)result[i]=a[i]+scale*b[i];return result;};double decoded[14];
 for(int j=0;j<n;++j){double time=j*h;auto k1=derivative(z,time),k2=derivative(add(z,k1,h/2),time+h/2),k3=derivative(add(z,k2,h/2),time+h/2),k4=derivative(add(z,k3,h),time+h);for(int i=0;i<15;++i)z[i]+=h*(k1[i]+2*k2[i]+2*k3[i]+k4[i])/6;double length=norm(&z[3],4);for(int i=3;i<7;++i)z[i]/=length;decode(z,reference,decoded);std::copy_n(decoded+3,3,reference);}
 for(int i=0;i<14;++i)if(!std::isfinite(decoded[i]))mexErrMsgTxt("V14 non-finite integration state");
 if(decoded[12]<-water[1]||decoded[12]>water[0]+water[1]||decoded[13]<-water[1])mexErrMsgTxt("V14 water/air state outside bounds");
 decoded[12]=std::clamp(decoded[12],0.,water[0]);decoded[13]=std::max(decoded[13],0.);
 if(nl>1){double values[27],environment[7],f[14],tau[6],matrix[36];int32_T size[1];fold(values,base,motion,Ts);lookup.environment(decoded,settings,environment);
  v14_capture_enabled=nl>4&&sample==count-1;
  auv_rhs_numeric_compiled(decoded,values,parameters,absolute+Ts,environment,f,size,tau,matrix);
  v14_capture_enabled=false;
  std::copy_n(v14_sample_trace,21,mxGetPr(out[1])+22*sample);
  mxGetPr(out[1])[22*sample+21]=values[0];
 }
 std::copy_n(decoded,14,mxGetPr(out[0])+14*sample);
 double actual[27];fold(actual,base,motion,Ts);std::copy_n(actual,27,base);
 motion[4]+=Ts;absolute+=Ts;std::copy_n(decoded,14,input);
 }
 if(nl>2){out[2]=mxCreateDoubleMatrix(27,1,mxREAL);std::copy_n(base,27,mxGetPr(out[2]));}
 if(nl>3){out[3]=mxCreateDoubleMatrix(19,1,mxREAL);std::copy_n(motion,19,mxGetPr(out[3]));}
 if(nl>4){out[4]=v14_captured_snapshot;v14_captured_snapshot=nullptr;}
}
