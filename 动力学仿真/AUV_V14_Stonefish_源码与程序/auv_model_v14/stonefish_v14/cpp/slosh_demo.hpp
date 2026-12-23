#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <stdexcept>
// Uncalibrated small-angle, longitudinal-mode illustration. M already contains all
// cabin water: relative coordinates couple through B, never through a second
// water mass added to M. Rotational gyroscopic slosh terms and breaking waves
// are outside this model. Wall stiffness/damping and modal scale are demo data.
namespace v14_slosh {
struct Result {
 std::array<double,6> acceleration{},reaction{};
 std::array<double,2> qdd{},wall{},mass{},omega{},limit{};
 double energy=0;bool active=false;
};
inline std::array<double,6> solve(const std::array<double,36>& matrix,const std::array<double,6>& rhs){
 double a[6][7];for(int i=0;i<6;++i){for(int j=0;j<6;++j)a[i][j]=matrix[i+6*j];a[i][6]=rhs[i];}
 for(int k=0;k<6;++k){int pivot=k;for(int i=k+1;i<6;++i)if(std::abs(a[i][k])>std::abs(a[pivot][k]))pivot=i;
  if(!std::isfinite(a[pivot][k])||std::abs(a[pivot][k])<1e-12)throw std::runtime_error("Slosh demo coupling matrix is singular");
  if(pivot!=k)for(int j=k;j<=6;++j)std::swap(a[k][j],a[pivot][j]);
  for(int i=k+1;i<6;++i){double scale=a[i][k]/a[k][k];for(int j=k+1;j<=6;++j)a[i][j]-=scale*a[k][j];}
 }
 std::array<double,6> x{};for(int i=5;i>=0;--i){double v=a[i][6];for(int j=i+1;j<6;++j)v-=a[i][j]*x[j];x[i]=v/a[i][i];}return x;
}
// cfg: capacity,g,L,W,H,modal scale,zeta,stop fraction,wall omega,wall zeta,tol,rho.
inline Result evaluate(const double* state,const double* cfg,const double* center,const double* M,const double* base_acceleration){
 Result result;std::copy_n(base_acceleration,6,result.acceleration.begin());
 const double capacity=cfg[0],volume=std::clamp(state[12],0.,capacity),fill=volume/capacity;
 if(volume<=cfg[10]||(capacity-volume<=cfg[10]&&state[13]<=cfg[10]))return result;
 const double height=cfg[4]*fill,taper=std::clamp((1-fill)/.05,0.,1.);
 if(taper<=0)return result;
 const double G[2][6]={{1,0,0,0,center[2],-center[1]},{0,1,0,-center[2],0,center[0]}};
 std::array<double,36> effective;std::copy_n(M,36,effective.begin());std::array<double,6> rhs{};
 for(int i=0;i<6;++i)for(int j=0;j<6;++j)rhs[i]+=M[i+6*j]*base_acceleration[j];
 double forcing[2];
 for(int axis=0;axis<1;++axis){
  const double length=cfg[2+axis],k=3.14159265358979323846/length;
  const double omega=std::sqrt(cfg[1]*k*std::tanh(k*height));
  const double fraction=8*length*std::tanh(k*height)/(std::pow(3.14159265358979323846,3)*height);
  const double mass=cfg[11]*volume*cfg[5]*fraction*taper;
  const double q=state[14+axis],v=state[15+axis],limit=cfg[7]*length;
  double wall=0;const double penetration=std::abs(q)-limit;
  if(penetration>0){const double sign=std::copysign(1.,q);wall=-sign*mass*(cfg[8]*cfg[8]*penetration+2*cfg[9]*cfg[8]*std::max(0.,sign*v));}
  forcing[axis]=-omega*omega*q-2*cfg[6]*omega*v+wall/mass;
  result.mass[axis]=mass;result.omega[axis]=omega;result.limit[axis]=limit;result.wall[axis]=wall;
  result.energy+=.5*mass*(v*v+omega*omega*q*q)+.5*mass*cfg[8]*cfg[8]*std::max(0.,penetration)*std::max(0.,penetration);
  for(int i=0;i<6;++i){rhs[i]-=mass*G[axis][i]*forcing[axis];for(int j=0;j<6;++j)effective[i+6*j]-=mass*G[axis][i]*G[axis][j];}
 }
 result.acceleration=solve(effective,rhs);result.active=true;
 for(int axis=0;axis<1;++axis){double qdd=forcing[axis];for(int i=0;i<6;++i)qdd-=G[axis][i]*result.acceleration[i];result.qdd[axis]=qdd;for(int i=0;i<6;++i)result.reaction[i]-=result.mass[axis]*G[axis][i]*qdd;}
 return result;
}
inline std::array<double,28> record(const double* state,const Result& r){
 std::array<double,28> row{};row[0]=state[14];row[2]=state[15];std::copy(r.reaction.begin(),r.reaction.end(),row.begin()+4);std::copy(r.wall.begin(),r.wall.end(),row.begin()+10);std::copy(r.mass.begin(),r.mass.end(),row.begin()+12);std::copy(r.omega.begin(),r.omega.end(),row.begin()+14);std::copy(r.limit.begin(),r.limit.end(),row.begin()+16);row[18]=r.energy;row[19]=r.active;std::copy(r.acceleration.begin(),r.acceleration.end(),row.begin()+20);std::copy(r.qdd.begin(),r.qdd.end(),row.begin()+26);return row;
}
}
