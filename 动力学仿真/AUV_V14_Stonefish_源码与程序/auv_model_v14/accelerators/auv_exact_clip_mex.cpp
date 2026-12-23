#include "mex.h"
#include <cmath>
#include <algorithm>
#include <vector>
#include <string>
#include <numeric>
struct V { double x,y,z; double at(int k)const{return k==0?x:k==1?y:z;} };
static V add(V a,V b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
static V sub(V a,V b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
static V mul(V a,double b){return {a.x*b,a.y*b,a.z*b};}
static double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V crossv(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static V row(const double* x,mwSize n,mwIndex i){return {x[i],x[i+n],x[i+2*n]};}
struct Tri{V a,b,c;};
struct Node{V lo,hi,normal,first;double volume=0,tensor[9]={};int begin,end,left=-1,right=-1;};
static std::vector<Tri> tris;static std::vector<int> order;static std::vector<Node> nodes;static std::string token;
static int build(int begin,int end){
 int id=(int)nodes.size();nodes.emplace_back();Node node;node.begin=begin;node.end=end;
 node.lo={INFINITY,INFINITY,INFINITY};node.hi={-INFINITY,-INFINITY,-INFINITY};node.normal={0,0,0};node.first={0,0,0};
 for(int j=begin;j<end;++j){const Tri& t=tris[order[j]];
  for(V p:{t.a,t.b,t.c}){node.lo={std::min(node.lo.x,p.x),std::min(node.lo.y,p.y),std::min(node.lo.z,p.z)};node.hi={std::max(node.hi.x,p.x),std::max(node.hi.y,p.y),std::max(node.hi.z,p.z)};}
  double v=dot(t.a,crossv(t.b,t.c))/6;V n=mul(crossv(sub(t.b,t.a),sub(t.c,t.a)),1.0/6),s=add(add(t.a,t.b),t.c);
  node.volume+=v;node.normal=add(node.normal,n);node.first=add(node.first,mul(s,v));
  for(int r=0;r<3;++r)for(int c=0;c<3;++c)node.tensor[3*r+c]+=s.at(r)*n.at(c);
 }
 if(end-begin>24){V size=sub(node.hi,node.lo);int axis=size.y>size.x?1:0;if(size.z>size.at(axis))axis=2;int mid=(begin+end)/2;
  std::nth_element(order.begin()+begin,order.begin()+mid,order.begin()+end,[axis](int a,int b){const Tri& x=tris[a];const Tri& y=tris[b];return x.a.at(axis)+x.b.at(axis)+x.c.at(axis)<y.a.at(axis)+y.b.at(axis)+y.c.at(axis);});
  node.left=build(begin,mid);node.right=build(mid,end);
 }
 nodes[id]=node;return id;
}
struct Integral{long double v=0,x=0,y=0,z=0;void append(double dv,V m){v+=dv;x+=m.x;y+=m.y;z+=m.z;}};
static void query(int id,V n,double h,V ref,Integral& out){
 const Node& node=nodes[id];V center=mul(add(node.lo,node.hi),.5),half=mul(sub(node.hi,node.lo),.5);
 double depth=dot(n,center)+h,radius=std::abs(n.x)*half.x+std::abs(n.y)*half.y+std::abs(n.z)*half.z;
 if(depth+radius<=0)return;
 if(depth-radius>=0){
  double dv=node.volume-dot(ref,node.normal);V tr={0,0,0};
  tr.x=node.tensor[0]*ref.x+node.tensor[1]*ref.y+node.tensor[2]*ref.z;
  tr.y=node.tensor[3]*ref.x+node.tensor[4]*ref.y+node.tensor[5]*ref.z;
  tr.z=node.tensor[6]*ref.x+node.tensor[7]*ref.y+node.tensor[8]*ref.z;
  out.append(dv,mul(sub(add(mul(ref,dv),node.first),tr),.25));return;
 }
 if(node.left>=0){query(node.left,n,h,ref,out);query(node.right,n,h,ref,out);return;}
 for(int j=node.begin;j<node.end;++j){const Tri& t=tris[order[j]];V tri[3]={t.a,t.b,t.c},poly[5];int count=0;V prev=tri[2];double dp=dot(n,prev)+h;
  for(int k=0;k<3;++k){V cur=tri[k];double dc=dot(n,cur)+h;if((dp>=0)!=(dc>=0))poly[count++]=add(prev,mul(sub(cur,prev),dp/(dp-dc)));if(dc>=0)poly[count++]=cur;prev=cur;dp=dc;}
  for(int k=1;k+1<count;++k){V a=sub(poly[0],ref),b=sub(poly[k],ref),c=sub(poly[k+1],ref);double dv=dot(a,crossv(b,c))/6;out.append(dv,mul(add(ref,add(add(poly[0],poly[k]),poly[k+1])),dv/4));}
 }
}
void mexFunction(int nlhs,mxArray* plhs[],int nrhs,const mxArray* prhs[]){
 if(nrhs!=9 || nlhs!=3)mexErrMsgIdAndTxt("V11:ExactClipArgs","Nine inputs and three outputs required.");
 for(int i=0;i<8;++i)if(!mxIsDouble(prhs[i])||mxIsComplex(prhs[i])||mxIsSparse(prhs[i]))mexErrMsgIdAndTxt("V11:ExactClipType","Real full doubles required.");
 mwSize n=mxGetM(prhs[0]);if(n==0)mexErrMsgIdAndTxt("V11:ExactClipShape","Empty mesh.");
 for(int i=0;i<3;++i)if(mxGetM(prhs[i])!=n||mxGetN(prhs[i])!=3)mexErrMsgIdAndTxt("V11:ExactClipShape","Triangle arrays must be N by 3.");
 if(mxGetNumberOfElements(prhs[3])!=3||mxGetNumberOfElements(prhs[4])!=1||mxGetNumberOfElements(prhs[5])!=1||mxGetNumberOfElements(prhs[6])!=1||mxGetNumberOfElements(prhs[7])!=3||!mxIsChar(prhs[8]))mexErrMsgIdAndTxt("V11:ExactClipShape","Invalid geometry metadata.");
 char* text=mxArrayToString(prhs[8]);std::string current=text?text:"";mxFree(text);
 if(current.empty()||current!=token||tris.size()!=n){
  tris.resize(n);order.resize(n);nodes.clear();nodes.reserve(2*n/24+64);std::iota(order.begin(),order.end(),0);
  const double* a=mxGetPr(prhs[0]);const double* b=mxGetPr(prhs[1]);const double* c=mxGetPr(prhs[2]);
  for(mwIndex j=0;j<n;++j)tris[j]={row(a,n,j),row(b,n,j),row(c,n,j)};build(0,(int)n);token=current;
 }
 const double* p=mxGetPr(prhs[3]);V normal={p[0],p[1],p[2]};double h=mxGetScalar(prhs[4]),orientation=mxGetScalar(prhs[5]),full=mxGetScalar(prhs[6]);V ref=mul(normal,-h),center={NAN,NAN,NAN};double v;
 V mid=mul(add(nodes[0].lo,nodes[0].hi),.5),half=mul(sub(nodes[0].hi,nodes[0].lo),.5);double d=dot(normal,mid)+h,rad=std::abs(normal.x)*half.x+std::abs(normal.y)*half.y+std::abs(normal.z)*half.z;
 if(d-rad>=0){v=full;const double* f=mxGetPr(prhs[7]);center={f[0],f[1],f[2]};}
 else if(d+rad<=0)v=0;
 else{Integral out;query(0,normal,h,ref,out);v=orientation*(double)out.v;
  if(!std::isfinite(v)||v < -1e-10||v>full+1e-9)mexErrMsgIdAndTxt("auv:SubmergedMeshIntegration","Exact clipped volume outside valid range.");
  v=std::max(0.0,std::min(v,full));if(v>1e-12)center={(double)(out.x/out.v),(double)(out.y/out.v),(double)(out.z/out.v)};
 }
 plhs[0]=mxCreateDoubleScalar(v);plhs[1]=mxCreateDoubleMatrix(3,1,mxREAL);double* out=mxGetPr(plhs[1]);out[0]=center.x;out[1]=center.y;out[2]=center.z;plhs[2]=mxCreateDoubleScalar(v/full);
}
