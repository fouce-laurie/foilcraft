// Quaternion RK4 with the same Euler branch selection as auv_integrate_rk4.m.
#include <array>
#include <algorithm>
namespace {
using Z=std::array<double,23>;
constexpr double pi=3.141592653589793;
void decode(const Z& z,const double* ref,double* x){
    std::copy_n(z.data(),3,x);
    std::copy(z.begin()+7,z.end(),x+6);
    double n=std::sqrt(z[3]*z[3]+z[4]*z[4]+z[5]*z[5]+z[6]*z[6]);
    double w=z[3]/n,a=z[4]/n,b=z[5]/n,c=z[6]/n;
    double u=1-2*(b*b+c*c),v=2*(a*b+w*c),s=2*(w*b-a*c);
    double r=atan2(2*(b*c+w*a),1-2*(a*a+b*b)),p=asin(std::clamp(s,-1.,1.)),y=atan2(v,u);
    if(hypot(u,v)<=1e-10){
        p=copysign(pi/2,s);y=ref[2];r=atan2(2*(a*b-w*c),1-2*(a*a+c*c));
        r=p>0?r+y:-r-y;
    }
    double first[]={r,p,y},second[]={r+pi,pi-p,y+pi},diff=0;
    for(int i=0;i<3;i++){
        first[i]+=2*pi*round((ref[i]-first[i])/(2*pi));
        second[i]+=2*pi*round((ref[i]-second[i])/(2*pi));
        diff+=pow(first[i]-ref[i],2)-pow(second[i]-ref[i],2);
    }
    std::copy_n(diff>0?second:first,3,x+3);
}
void integrate(double* x,const double* commands,const double* packed,const double* cfg,const char* path,int steps){
    double r=x[3]/2,p=x[4]/2,y=x[5]/2;
    Z z={x[0],x[1],x[2],cos(r)*cos(p)*cos(y)+sin(r)*sin(p)*sin(y),
         sin(r)*cos(p)*cos(y)-cos(r)*sin(p)*sin(y),
         cos(r)*sin(p)*cos(y)+sin(r)*cos(p)*sin(y),
         cos(r)*cos(p)*sin(y)-sin(r)*sin(p)*cos(y)};
    std::copy_n(x+6,16,z.begin()+7);
    double h=cfg[1]/steps;
    for(int j=0;j<steps;j++){
        Z k[4];
        for(int i=0;i<4;i++){
            int stage=2*j+(i+1)/2;
            Z q=z;
            if(i)for(int l=0;l<23;l++)q[l]+=k[i-1][l]*h*(i==3?1.:.5);
            double state[22],data[14],f[22],tau[6],mass[36];char err[2048]{};
            decode(q,x+3,state);
            if(v15_buoyancy(path,state,cfg[2],cfg[3],cfg[4]!=0,data,err))mexErrMsgTxt(err);
            double force=-cfg[5]*data[0],a=-force*sin(state[4]),
                   b=force*cos(state[4])*sin(state[3]),c=force*cos(state[4])*cos(state[3]);
            double env[]={a,b,c,data[2]*c-data[3]*b,data[3]*a-data[1]*c,data[1]*b-data[2]*a,data[4]};
            if(v15_rhs(state,22,commands+27*stage,packed,cfg[0]+stage*h/2,env,f,tau,mass,err))mexErrMsgTxt(err);
            auto& d=k[i];std::copy_n(f,3,d.begin());std::copy_n(f+6,16,d.begin()+7);
            double u=q[10],v=q[11],w=q[12];
            d[3]=-.5*(q[4]*u+q[5]*v+q[6]*w);
            d[4]=.5*(q[3]*u+q[5]*w-q[6]*v);
            d[5]=.5*(q[3]*v+q[6]*u-q[4]*w);
            d[6]=.5*(q[3]*w+q[4]*v-q[5]*u);
        }
        for(int i=0;i<23;i++)z[i]+=h*(k[0][i]+2*k[1][i]+2*k[2][i]+k[3][i])/6;
        double n=0;for(int i=3;i<=6;i++)n+=z[i]*z[i];
        for(int i=3;i<=6;i++)z[i]/=sqrt(n);
        decode(z,x+3,x);
    }
}
}
