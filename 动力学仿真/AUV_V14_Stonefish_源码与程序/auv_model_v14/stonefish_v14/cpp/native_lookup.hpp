#pragma once
#include <cstddef>
using std::ptrdiff_t;
// Reuse the supplied monotone height interpolation verbatim.
#define mexFunction v14_existing_cubic_entry
#include "auv_lookup_cubic_v14_mex.cpp"
#undef mexFunction
#include <vector>
#include <array>
struct LookupValue{double volume=0;std::array<double,3> moment{};};
class NativeLookup {
 const double *pa_,*ra_,*ha_,*v_,*m_,*contact_;size_t np_,nr_,nh_,plane_;
 double full_;std::array<double,3> center_;bool periodic_;std::vector<NativeLookup> refinements_;
 static const mxArray* get(const mxArray* a,const char* key){auto* x=mxGetField(a,0,key);if(!x)mexErrMsgIdAndTxt("V14:NativeLookup","Missing table field %s",key);return x;}
 static const double* data(const mxArray* a,const char* key){auto* x=get(a,key);if(!mxIsDouble(x))mexErrMsgTxt("Invalid table numeric type");return mxGetPr(x);}
 double angular(const double* grid,size_t i,size_t j,double a,double b)const{return (1-b)*((1-a)*grid[i+np_*j]+a*grid[i+1+np_*j])+b*((1-a)*grid[i+np_*(j+1)]+a*grid[i+1+np_*(j+1)]);}
 LookupValue table(double p,double r,double z,bool cubic=false)const {
  if(p<pa_[0]||p>pa_[np_-1]||r<ra_[0]||r>ra_[nr_-1])mexErrMsgTxt("V14 native lookup domain mismatch");
  size_t i=lower(pa_,np_,p),j=lower(ra_,nr_,r);double a=(p-pa_[i])/(pa_[i+1]-pa_[i]),b=(r-ra_[j])/(ra_[j+1]-ra_[j]);
  double h=z+angular(contact_,i,j,a,b);LookupValue out;
  if(!cubic){if(h<=ha_[0])return out;if(h>=ha_[nh_-1]){out.volume=full_;for(int c=0;c<3;++c)out.moment[c]=full_*center_[c];return out;}
   size_t k=lower(ha_,nh_,h);double t=(h-ha_[k])/(ha_[k+1]-ha_[k]);
   for(int c=0;c<4;++c){auto* grid=c?m_+(c-1)*plane_:v_;double value=(1-t)*angular(grid+k*np_*nr_,i,j,a,b)+t*angular(grid+(k+1)*np_*nr_,i,j,a,b);if(!c)out.volume=value;else out.moment[c-1]=value;}
  }else{
   const double weights[]={(1-a)*(1-b),a*(1-b),(1-a)*b,a*b};const size_t indices[]={i+np_*j,i+1+np_*j,i+np_*(j+1),i+1+np_*(j+1)};
   for(int c=0;c<4;++c){const double* values=c?m_+(c-1)*plane_:v_;double value=0;for(int q=0;q<4;++q){double depth=z+contact_[indices[q]],part;if(depth<=ha_[0])part=values[indices[q]];else if(depth>=ha_[nh_-1])part=values[indices[q]+(nh_-1)*np_*nr_];else part=curve(values,indices[q],np_*nr_,ha_,nh_,lower(ha_,nh_,depth),depth);value+=weights[q]*part;}if(!c)out.volume=value;else out.moment[c-1]=value;}
  }return out;
 }
 static LookupValue mix(const LookupValue& a,const LookupValue& b,double w){if(w>=1)return b;LookupValue out;out.volume=(1-w)*a.volume+w*b.volume;for(int c=0;c<3;++c)out.moment[c]=(1-w)*a.moment[c]+w*b.moment[c];return out;}
 LookupValue query(double p,double r,double z,double width)const{
  if(periodic_){if(p< -90||p>90){p=std::fmod(p+180,360);if(p<0)p+=360;p-=180;if(p>90){p=180-p;r+=180;}else if(p< -90){p=-180-p;r+=180;}}if(r< -180||r>180){r=std::fmod(r+180,360);if(r<0)r+=360;r-=180;}}
  if(p<pa_[0]||p>pa_[np_-1]||r<ra_[0]||r>ra_[nr_-1])mexErrMsgTxt("Native step requires lookup inside canonical attitude domain");
  if(refinements_.empty()||(std::abs(p)<=20&&std::abs(r)<=20))return table(p,r,z);
  auto result=table(p,r,z,true);const double limits[]={21.5,3.5},widths[]={1,.5};for(size_t j=0;j<refinements_.size();++j){double w=std::clamp((limits[j]-std::abs(p))/widths[j],0.,1.);if(w<=0)continue;w=w*w*(3-2*w);result=mix(result,refinements_[j].table(p,r,z,true),w);}
  double distance=std::max(std::abs(p)-20,std::abs(r)-20);if(width>0&&distance<width){double w=distance/width;w=w*w*(3-2*w);result=mix(table(std::clamp(p,-20.,20.),std::clamp(r,-20.,20.),z),result,w);}return result;
 }
public:
 explicit NativeLookup(const mxArray* a):pa_(data(a,"pitch_axis")),ra_(data(a,"roll_axis")),ha_(data(a,"height_axis")),v_(data(a,"volume_grid")),m_(data(a,"moment_body_grid")),contact_(data(a,"contact_max_body")) {
  np_=mxGetNumberOfElements(get(a,"pitch_axis"));nr_=mxGetNumberOfElements(get(a,"roll_axis"));nh_=mxGetNumberOfElements(get(a,"height_axis"));plane_=np_*nr_*nh_;full_=mxGetScalar(get(a,"full_volume"));std::copy_n(data(a,"full_center_b"),3,center_.begin());auto* flag=mxGetField(a,0,"periodic_full_attitude");periodic_=flag&&mxGetScalar(flag)!=0;
  if(np_<2||nr_<2||nh_<2||mxGetNumberOfElements(get(a,"volume_grid"))!=plane_||mxGetNumberOfElements(get(a,"moment_body_grid"))!=plane_*3)mexErrMsgTxt("Invalid native table shape");
  auto* refs=mxGetField(a,0,"refinements");if(refs){if(mxGetNumberOfElements(refs)>2)mexErrMsgTxt("Unsupported native refinement count");for(size_t i=0;i<mxGetNumberOfElements(refs);++i)refinements_.emplace_back(mxGetCell(refs,i));}
 }
 void environment(const double* x,const double* settings,double* out)const{auto a=query(x[4]*180/M_PI,x[3]*180/M_PI,x[2]-settings[2],settings[4]);
  if(settings[3]){auto b=query(x[4]*180/M_PI,-x[3]*180/M_PI,x[2]-settings[2],settings[4]);a.volume=(a.volume+b.volume)/2;for(int c=0;c<3;++c)a.moment[c]=(a.moment[c]+(c==1?-1:1)*b.moment[c])/2;}
  std::fill_n(out,7,0.);out[6]=a.volume/full_;if(a.volume<=1e-12)return;double cb[3];for(int c=0;c<3;++c)cb[c]=a.moment[c]/a.volume;
  double force=settings[0]*settings[1]*a.volume;if(force<=1e-12)return;out[0]=force*std::sin(x[4]);out[1]=-force*std::cos(x[4])*std::sin(x[3]);out[2]=-force*std::cos(x[4])*std::cos(x[3]);out[3]=cb[1]*out[2]-cb[2]*out[1];out[4]=cb[2]*out[0]-cb[0]*out[2];out[5]=cb[0]*out[1]-cb[1]*out[0];
 }
};
