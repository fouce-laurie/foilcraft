#include "mex.h"
#include <cmath>
#include <algorithm>
// PCHIP along height, followed by positive bilinear angular weights.
static double signv(double x){return (x>0)-(x<0);}
static double slope(double a,double b,double ha,double hb){
 if(a==0||b==0||signv(a)!=signv(b))return 0;
 double w1=2*hb+ha,w2=hb+2*ha;return (w1+w2)/(w1/a+w2/b);
}
static double edge(double a,double b,double ha,double hb){
 double m=((2*ha+hb)*a-ha*b)/(ha+hb);
 if(signv(m)!=signv(a))return 0;
 if(signv(a)!=signv(b)&&std::abs(m)>3*std::abs(a))return 3*a;return m;
}
static mwSize lower(const double* x,mwSize n,double q){return std::min(n-2,(mwSize)std::max((ptrdiff_t)0,std::upper_bound(x,x+n,q)-x-1));}
static double curve(const double* values,mwSize base,mwSize stride,const double* axis,mwSize nh,mwSize k,double q){
 double h=axis[k+1]-axis[k],a=values[base+k*stride],b=values[base+(k+1)*stride],d=(b-a)/h,ma,mb;
 if(nh==2)return a+(q-axis[k])*d;
 if(k==0){double h1=axis[2]-axis[1],d1=(values[base+2*stride]-b)/h1;ma=edge(d,d1,h,h1);}
 else{double hm=axis[k]-axis[k-1],dm=(a-values[base+(k-1)*stride])/hm;ma=slope(dm,d,hm,h);}
 if(k+2==nh){double hm=axis[k]-axis[k-1],dm=(a-values[base+(k-1)*stride])/hm;mb=edge(d,dm,h,hm);}
 else{double hp=axis[k+2]-axis[k+1],dp=(values[base+(k+2)*stride]-b)/hp;mb=slope(d,dp,h,hp);}
 double s=(q-axis[k])/h,s2=s*s,s3=s2*s;
 return (2*s3-3*s2+1)*a+(s3-2*s2+s)*h*ma+(-2*s3+3*s2)*b+(s3-s2)*h*mb;
}
void mexFunction(int nlhs,mxArray* plhs[],int nrhs,const mxArray* prhs[]){
 if(nrhs!=9||nlhs!=2)mexErrMsgIdAndTxt("V14:CubicArgs","Nine inputs and two outputs required.");
 for(int j=0;j<9;++j)if(!mxIsDouble(prhs[j])||mxIsComplex(prhs[j])||mxIsSparse(prhs[j]))mexErrMsgIdAndTxt("V14:CubicType","Real full doubles required.");
 mwSize np=mxGetNumberOfElements(prhs[2]),nr=mxGetNumberOfElements(prhs[3]),nh=mxGetNumberOfElements(prhs[4]);
 if(np<2||nr<2||nh<2||mxGetNumberOfElements(prhs[0])!=np*nr*nh||mxGetNumberOfElements(prhs[1])!=np*nr*nh*3||mxGetNumberOfElements(prhs[8])!=np*nr)
  mexErrMsgIdAndTxt("V14:CubicShape","Invalid lookup grid shape.");
 for(int j=5;j<8;++j)if(mxGetNumberOfElements(prhs[j])!=1)mexErrMsgIdAndTxt("V14:CubicQuery","Scalar query required.");
 const double *pa=mxGetPr(prhs[2]),*ra=mxGetPr(prhs[3]),*ha=mxGetPr(prhs[4]);
 double p=mxGetScalar(prhs[5]),r=mxGetScalar(prhs[6]),h=mxGetScalar(prhs[7]);
 if(!std::isfinite(p)||!std::isfinite(r)||!std::isfinite(h)||p<pa[0]||p>pa[np-1]||r<ra[0]||r>ra[nr-1])
  mexErrMsgIdAndTxt("V14:CubicDomain","Query outside lookup domain.");
 mwSize i=lower(pa,np,p),j=lower(ra,nr,r),plane=np*nr*nh;
 double a=(p-pa[i])/(pa[i+1]-pa[i]),b=(r-ra[j])/(ra[j+1]-ra[j]);
 double weights[]={(1-a)*(1-b),a*(1-b),(1-a)*b,a*b};mwSize indices[]={i+np*j,i+1+np*j,i+np*(j+1),i+1+np*(j+1)};
 double result[4]={};
 for(int c=0;c<4;++c){const double* values=mxGetPr(prhs[c==0?0:1]);mwSize shift=c==0?0:(c-1)*plane;
  for(int q=0;q<4;++q){double depth=h+mxGetPr(prhs[8])[indices[q]],value;
   if(depth<=ha[0])value=values[indices[q]+shift];
   else if(depth>=ha[nh-1])value=values[indices[q]+shift+(nh-1)*np*nr];
   else value=curve(values,indices[q]+shift,np*nr,ha,nh,lower(ha,nh,depth),depth);
   result[c]+=weights[q]*value;
  }
 }
 plhs[0]=mxCreateDoubleScalar(result[0]);plhs[1]=mxCreateDoubleMatrix(3,1,mxREAL);std::copy(result+1,result+4,mxGetPr(plhs[1]));
}
