#pragma once
#include <mex.h>
extern "C" {
#include <libqhull/qhull_a.h>
}
#include <vector>
#include <cstdio>
// Same Qhull 8.0 "Qt" call and facet/vertex order as Octave 6.4 convhulln.
// This bypasses only the interpreter callback for the generated 3-D water hull.
inline mxArray* v14_qhull3(const mxArray* input){
 if(!mxIsDouble(input)||mxIsComplex(input)||mxGetN(input)!=3||mxGetM(input)<4)mexErrMsgTxt("V14 water convex hull ABI mismatch");
 int count=mxGetM(input);std::vector<double> points(count*3);const double* data=mxGetPr(input);for(int i=0;i<count;++i)for(int j=0;j<3;++j)points[i*3+j]=data[i+count*j];
 static FILE* quiet=std::fopen("/dev/null","w");char options[]="qhull Qt";
 int error=qh_new_qhull(3,count,points.data(),False,options,quiet,stderr);
 mxArray* result=nullptr;
 if(!error){int rows=qh num_facets;result=mxCreateDoubleMatrix(rows,3,mxREAL);int i=0;facetT* facet;
  FORALLfacets{setT* vertices=qh_facet3vertex(facet);vertexT* vertex;vertexT** vertexp;int j=0;
   FOREACHvertex_(vertices){if(j<3)mxGetPr(result)[i+rows*j]=1+qh_pointid(vertex->point);++j;}
   qh_settempfree(&vertices);if(j!=3){error=1;break;}++i;
  }
 }
 qh_freeqhull(!qh_ALL);int current,total;qh_memfreeshort(&current,&total);
 if(error){if(result)mxDestroyArray(result);mexErrMsgTxt("V14 water Qhull failed");}
 return result;
}
