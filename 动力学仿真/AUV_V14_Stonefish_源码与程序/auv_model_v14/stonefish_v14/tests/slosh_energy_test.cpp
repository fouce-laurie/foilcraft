#include "slosh_demo.hpp"
#include <iostream>
using State=std::array<double,16>;
int main(){double cfg[]={.2,9.81,2.5,.35,.25,.15,.08,.12,18,.25,1e-8,1000},center[]={0,0,0};std::array<double,36>M{};for(int i=0;i<6;++i)M[i+6*i]=i<3?100:50;double a0[6]{};
State x{};x[12]=.1;x[13]=.1;x[15]=.65;auto first=v14_slosh::evaluate(x.data(),cfg,center,M.data(),a0);double mass=first.mass[0],momentum=mass*x[15];auto energy=[&](const State& state){auto r=v14_slosh::evaluate(state.data(),cfg,center,M.data(),a0);return 50*state[6]*state[6]+mass*state[6]*state[15]+r.energy;};double initial=energy(x),peak=initial,peakwall=0,maxerror=0;
auto f=[&](const State& state){auto r=v14_slosh::evaluate(state.data(),cfg,center,M.data(),a0);State out{};for(int i=0;i<6;++i)out[6+i]=r.acceleration[i];if(r.active){out[14]=state[15];out[15]=r.qdd[0];}peakwall=std::max(peakwall,std::abs(r.wall[0]));return out;};auto add=[](State a,const State& b,double scale){for(int i=0;i<16;++i)a[i]+=scale*b[i];return a;};
for(int j=0;j<10000;++j){double h=.001;auto k1=f(x),k2=f(add(x,k1,h/2)),k3=f(add(x,k2,h/2)),k4=f(add(x,k3,h));for(int i=0;i<16;++i)x[i]+=h*(k1[i]+2*k2[i]+2*k3[i]+k4[i])/6;maxerror=std::max(maxerror,std::abs(100*x[6]+mass*x[15]-momentum));peak=std::max(peak,energy(x));}
double final_energy=energy(x);if(peakwall<=0||maxerror>1e-8||peak>initial*1.001||final_energy>=initial*.5){std::cerr<<peakwall<<" "<<maxerror<<" "<<peak<<" "<<initial<<" "<<final_energy<<std::endl;return 1;}
x[12]=.2;x[13]=0;if(v14_slosh::evaluate(x.data(),cfg,center,M.data(),a0).active)return 2;x[12]=0;if(v14_slosh::evaluate(x.data(),cfg,center,M.data(),a0).active)return 3;
std::cout<<"{\"passed\":true,\"momentum_max_error\":"<<maxerror<<",\"energy_initial_J\":"<<initial<<",\"energy_final_J\":"<<final_energy<<",\"peak_wall_force_N\":"<<peakwall<<",\"empty_and_full_inactive\":true}"<<std::endl;
}
