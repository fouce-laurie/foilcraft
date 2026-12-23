// Offline batching of the existing exact STL integral. MATLAB APIs run only
// on the calling thread; at most eight native workers read the same BVH.
#define mexFunction auv_exact_clip_entry
#include "auv_exact_clip_mex.cpp"
#undef mexFunction
#include <thread>
#include <atomic>

void mexFunction(int nlhs,mxArray* plhs[],int nrhs,const mxArray* prhs[]){
 if(nrhs!=12||nlhs!=2)mexErrMsgIdAndTxt("V14:SliceArgs","Twelve inputs and two outputs required.");
 for(int k=0;k<10;++k)if(!mxIsDouble(prhs[k])||mxIsComplex(prhs[k])||mxIsSparse(prhs[k]))
  mexErrMsgIdAndTxt("V14:SliceType","Real full double inputs required.");
 mwSize nr=mxGetN(prhs[3]),nh=mxGetNumberOfElements(prhs[6]);
 if(mxGetM(prhs[3])!=3||nr==0||nh==0||mxGetNumberOfElements(prhs[4])!=nr||mxGetNumberOfElements(prhs[5])!=nr||
    mxGetNumberOfElements(prhs[7])!=1||mxGetNumberOfElements(prhs[8])!=1||mxGetNumberOfElements(prhs[9])!=3||
    !mxIsChar(prhs[10])||!mxIsDouble(prhs[11])||mxGetNumberOfElements(prhs[11])!=1)
  mexErrMsgIdAndTxt("V14:SliceShape","Invalid plane grid or metadata.");
 const double* normals=mxGetPr(prhs[3]);const double* top=mxGetPr(prhs[4]);const double* bottom=mxGetPr(prhs[5]);
 const double* heights=mxGetPr(prhs[6]);double orientation=mxGetScalar(prhs[7]),full=mxGetScalar(prhs[8]);
 const double* fullcenter=mxGetPr(prhs[9]);double requested=mxGetScalar(prhs[11]);
 if(!std::isfinite(requested)||requested<1||requested>8||std::floor(requested)!=requested)
  mexErrMsgIdAndTxt("V14:SliceWorkers","Worker count must be 1 through 8.");
 // Initialize/reuse the original tree through its validated single-slice ABI.
 mxArray* normal=mxCreateDoubleMatrix(3,1,mxREAL);std::copy(normals,normals+3,mxGetPr(normal));
 mxArray* offset=mxCreateDoubleScalar(heights[0]-top[0]);
 const mxArray* initial[]={prhs[0],prhs[1],prhs[2],normal,offset,prhs[7],prhs[8],prhs[9],prhs[10]};
 mxArray* first[3];auv_exact_clip_entry(3,first,9,initial);
 for(auto p:first)mxDestroyArray(p);mxDestroyArray(normal);mxDestroyArray(offset);
 plhs[0]=mxCreateDoubleMatrix(nr,nh,mxREAL);mwSize dims[]={nr,nh,3};plhs[1]=mxCreateNumericArray(3,dims,mxDOUBLE_CLASS,mxREAL);
 double* volumes=mxGetPr(plhs[0]);double* moments=mxGetPr(plhs[1]);mwSize plane=nr*nh;
 std::atomic<bool> failed(false);int workers=std::min((int)nr,(int)requested);
 auto run=[&](int worker){
  for(mwSize j=worker;j<nr;j+=workers){
   V n={normals[3*j],normals[3*j+1],normals[3*j+2]};
   for(mwSize k=0;k<nh;++k){
    mwSize idx=j+nr*k;double h=heights[k];if(h==0)continue;
    if(h>=top[j]-bottom[j]+1e-12){volumes[idx]=full;for(int a=0;a<3;++a)moments[idx+a*plane]=full*fullcenter[a];continue;}
    double offset=h-top[j];V ref=mul(n,-offset);Integral out;query(0,n,offset,ref,out);double v=orientation*(double)out.v;
    if(!std::isfinite(v)||v < -1e-10||v>full+1e-9){failed.store(true);continue;}
    v=std::max(0.0,std::min(v,full));volumes[idx]=v;
    if(v>1e-12){moments[idx]=v*(double)(out.x/out.v);moments[idx+plane]=v*(double)(out.y/out.v);moments[idx+2*plane]=v*(double)(out.z/out.v);}
   }
  }
 };
 std::vector<std::thread> threads;for(int w=1;w<workers;++w)threads.emplace_back(run,w);run(0);
 for(auto& thread:threads)thread.join();
 if(failed.load())mexErrMsgIdAndTxt("V14:SliceIntegral","An exact sliced volume is outside the physical range.");
}
