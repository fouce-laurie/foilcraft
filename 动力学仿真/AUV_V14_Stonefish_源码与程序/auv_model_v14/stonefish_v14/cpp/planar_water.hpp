#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>

namespace v14_planar_water {
inline thread_local std::array<uint64_t,2> calls{};

// Moments of the SAME centred rectangular box intersected with n.r >= cut.
// Only an exactly zero transverse normal uses this path. No attitude rounding.
// The caller retains its existing empty/full/thin-layer branches and translates
// these moments, preserves the dry CG, and differences M exactly as before.
inline bool geometry(const double* d,const double* n,double volume,
                     double& V,double* first,double* second,double& cut){
 if(n[1]!=0||!std::isfinite(n[0])||!std::isfinite(n[2]))return false;
 for(int i=0;i<3;++i)if(!(d[i]>0)||!std::isfinite(d[i]))return false;
 const double box=d[0]*d[1]*d[2],fraction=volume/box;
 if(!(fraction>1e-5&&fraction<1-1e-5))return false;
 const double nx=std::abs(n[0]),nz=std::abs(n[2]);
 double a=nx*d[0],b=nz*d[2];if(a>b)std::swap(a,b);
 if(!(b>0)||!std::isfinite(b))return false;
 const double q=std::min(fraction,1-fraction);
 // Invert the CDF of two uniform intervals. Reflection handles > half-full.
 const double small=a==0?q*b:q<=a/(2*b)?std::sqrt(2*a*b*q):b*q+a/2;
 const double level=fraction<=.5?small:a+b-small;
 cut=(a+b)/2-level;

 struct Point{double x,z;};
 const Point rectangle[]={{0,0},{d[0],0},{d[0],d[2]},{0,d[2]}};
 std::array<Point,8> polygon{};size_t count=0;
 Point previous=rectangle[3];double previous_margin=level-nx*previous.x-nz*previous.z;
 for(const auto current:rectangle){
  const double margin=level-nx*current.x-nz*current.z;
  if((margin>=0)!=(previous_margin>=0)){
   const double f=previous_margin/(previous_margin-margin);
   polygon[count++]={previous.x+f*(current.x-previous.x),previous.z+f*(current.z-previous.z)};
  }
  if(margin>=0)polygon[count++]=current;
  previous=current;previous_margin=margin;
 }
 if(count<3)return false;
 // Triangle moments about a polygon vertex avoid subtracting large shoelace
 // terms when a small volume occupies a corner or a very narrow strip.
 const Point origin=polygon[0];double area=0,mx=0,mz=0,mxx=0,mzz=0,mxz=0;
 for(size_t i=1;i+1<count;++i){
  const Point u{polygon[i].x-origin.x,polygon[i].z-origin.z};
  const Point v{polygon[i+1].x-origin.x,polygon[i+1].z-origin.z};
  const double A=(u.x*v.z-u.z*v.x)/2;
  area+=A;mx+=A*(u.x+v.x)/3;mz+=A*(u.z+v.z)/3;
  mxx+=A*(u.x*u.x+u.x*v.x+v.x*v.x)/6;
  mzz+=A*(u.z*u.z+u.z*v.z+v.z*v.z)/6;
  mxz+=A*(2*u.x*u.z+u.x*v.z+v.x*u.z+2*v.x*v.z)/12;
 }
 if(!(area>0)||!std::isfinite(area))return false;
 const double sx=n[0]<0?-1:1,sz=n[2]<0?-1:1;
 const double cx=sx*(d[0]/2-origin.x),cz=sz*(d[2]/2-origin.z),width=d[1];
 V=width*area;
 first[0]=width*(cx*area-sx*mx);first[1]=0;first[2]=width*(cz*area-sz*mz);
 std::fill_n(second,9,0.);
 second[0]=width*(cx*cx*area-2*cx*sx*mx+mxx);
 second[4]=V*width*width/12;
 second[8]=width*(cz*cz*area-2*cz*sz*mz+mzz);
 second[2]=second[6]=width*(cx*cz*area-cx*sz*mz-cz*sx*mx+sx*sz*mxz);
 // Retain the original exact reflection identities on axis-aligned cuts.
 if(nx==0){first[0]=0;second[2]=second[6]=0;}
 if(nz==0){first[2]=0;second[2]=second[6]=0;}
 return true;
}
}
