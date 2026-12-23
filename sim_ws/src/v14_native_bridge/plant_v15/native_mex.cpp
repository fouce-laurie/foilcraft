#include <mex.h>
#include <cmath>
#include <string>

extern "C" int v15_rhs(const double*, int, const double*, const double*, double,
                       const double*, double*, double*, double*, char*);
extern "C" int v15_buoyancy(const char*, const double*, double, double, int, double*, char*);

#include "rk4.hpp"
namespace {
const double* input(const mxArray* value, size_t size) {
    if (!mxIsDouble(value) || mxIsComplex(value) || mxIsSparse(value) ||
        mxGetNumberOfElements(value) != size) {
        mexErrMsgTxt("Invalid V15 numerical input dimensions or type");
    }
    return mxGetPr(value);
}
}

void mexFunction(int outputs, mxArray* out[], int count, const mxArray* in[]) {
    char error[2048]{};
    if (count==6 && outputs==1 && mxIsChar(in[4])) {
        const auto* cfg=input(in[3],6);
        const int steps=static_cast<int>(*input(in[5],1));
        if(steps<1 || steps>10000) mexErrMsgTxt("Invalid RK4 step count");
        const auto* state=input(in[0],22);
        const auto* commands=input(in[1],27*(2*steps+1));
        const auto* packed=input(in[2],1821);
        out[0]=mxCreateDoubleMatrix(22,1,mxREAL);
        std::copy_n(state,22,mxGetPr(out[0]));
        char* path=mxArrayToString(in[4]);
        integrate(mxGetPr(out[0]),commands,packed,cfg,path,steps);
        mxFree(path);
        return;
    }
    if (count != 5) mexErrMsgTxt("V15 native interface expects five inputs");
    if (mxIsChar(in[0])) {
        if (outputs != 1) mexErrMsgTxt("V15 buoyancy expects one output");
        const double* pose = input(in[1], 6);
        const auto waterline = *input(in[2], 1);
        const auto blend = *input(in[3], 1);
        const bool symmetric = mxIsLogicalScalarTrue(in[4]);
        char* name = mxArrayToString(in[0]);
        const std::string path(name);
        mxFree(name);
        out[0] = mxCreateDoubleMatrix(14, 1, mxREAL);
        if (v15_buoyancy(path.c_str(), pose, waterline, blend, symmetric, mxGetPr(out[0]), error)) {
            mexErrMsgTxt(error);
        }
        return;
    }
    if (outputs < 1 || outputs > 3) mexErrMsgTxt("V15 RHS expects one to three outputs");
    const int size = mxGetNumberOfElements(in[0]);
    const auto* state = input(in[0], size);
    const auto* command = input(in[1], 27);
    const auto* parameters = input(in[2], 1821);
    const auto time = *input(in[3], 1);
    const auto* buoyancy = input(in[4], 7);
    double wrench[6], mass[36];
    out[0] = mxCreateDoubleMatrix(size, 1, mxREAL);
    if (outputs > 1) out[1] = mxCreateDoubleMatrix(6, 1, mxREAL);
    if (outputs > 2) out[2] = mxCreateDoubleMatrix(6, 6, mxREAL);
    if (v15_rhs(state, size, command, parameters, time, buoyancy, mxGetPr(out[0]),
                outputs > 1 ? mxGetPr(out[1]) : wrench,
                outputs > 2 ? mxGetPr(out[2]) : mass, error)) {
        mexErrMsgTxt(error);
    }
}
