#pragma once
#include <cstddef>
// MATLAB uses ptrdiff_t-sized BLAS integers. Keep that ABI independent of the
// host LP64 BLAS and perform the original small matrix products in order.
inline double ddot(const ptrdiff_t* n,const double* a,const ptrdiff_t* ia,const double* b,const ptrdiff_t* ib){double s=0;for(ptrdiff_t i=0;i<*n;++i)s+=a[i**ia]*b[i**ib];return s;}
inline void dgemm(const char* ta,const char* tb,const ptrdiff_t* m,const ptrdiff_t* n,const ptrdiff_t* k,const double* alpha,const double* a,const ptrdiff_t* lda,const double* b,const ptrdiff_t* ldb,const double* beta,double* c,const ptrdiff_t* ldc){for(ptrdiff_t j=0;j<*n;++j)for(ptrdiff_t i=0;i<*m;++i){double s=0;for(ptrdiff_t l=0;l<*k;++l)s+=(ta[0]=='N'?a[i+l**lda]:a[l+i**lda])*(tb[0]=='N'?b[l+j**ldb]:b[j+l**ldb]);c[i+j**ldc]=*alpha*s+(*beta==0?0:*beta*c[i+j**ldc]);}}
inline void dgemv(const char* t,const ptrdiff_t* m,const ptrdiff_t* n,const double* alpha,const double* a,const ptrdiff_t* lda,const double* x,const ptrdiff_t* ix,const double* beta,double* y,const ptrdiff_t* iy){bool tr=t[0]!='N';ptrdiff_t rows=tr?*n:*m,cols=tr?*m:*n;for(ptrdiff_t i=0;i<rows;++i){double s=0;for(ptrdiff_t j=0;j<cols;++j)s+=(tr?a[j+i**lda]:a[i+j**lda])*x[j**ix];y[i**iy]=*alpha*s+(*beta==0?0:*beta*y[i**iy]);}}
