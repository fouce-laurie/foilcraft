#pragma once
#include "slosh_demo.hpp"
// cfg: enabled, peak N, period s, phase-origin simulation time s.
// A force through O, vertical in NED; rotate into body axes at every RK4 stage.
namespace v14_vertical {
inline std::array<double,6> wrench(const double* state,const double* cfg,double time){
 std::array<double,6> force{};if(!cfg[0])return force;
 const double value=cfg[1]*std::sin(2*3.14159265358979323846*(time-cfg[3])/cfg[2]);
 force[0]=-std::sin(state[4])*value;force[1]=std::cos(state[4])*std::sin(state[3])*value;force[2]=std::cos(state[4])*std::cos(state[3])*value;return force;
}
inline std::array<double,6> apply(const double* state,const double* cfg,double time,const double* matrix,double* acceleration){
 auto force=wrench(state,cfg,time);if(!cfg[0])return force;
 std::array<double,36> M;std::copy_n(matrix,36,M.begin());auto delta=v14_slosh::solve(M,force);for(int i=0;i<6;++i)acceleration[i]+=delta[i];return force;
}
}
