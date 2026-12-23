//
// _coder_auv_rhs_numeric_compiled_api.cpp
//
// Code generation for function '_coder_auv_rhs_numeric_compiled_api'
//

// Include files
#include "_coder_auv_rhs_numeric_compiled_api.h"
#include "auv_rhs_numeric_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"

// Function Declarations
static real_T (*b_emlrt_marshallIn(const mxArray *b_nullptr,
                                   const char_T *identifier))[27];

static real_T (*b_emlrt_marshallIn(const mxArray *u,
                                   const emlrtMsgIdentifier *parentId))[27];

static const mxArray *b_emlrt_marshallOut(real_T u[36]);

static real_T (*c_emlrt_marshallIn(const mxArray *b_nullptr,
                                   const char_T *identifier))[1728];

static real_T (*c_emlrt_marshallIn(const mxArray *u,
                                   const emlrtMsgIdentifier *parentId))[1728];

static real_T d_emlrt_marshallIn(const mxArray *b_nullptr,
                                 const char_T *identifier);

static real_T d_emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId);

static real_T (*e_emlrt_marshallIn(const mxArray *b_nullptr,
                                   const char_T *identifier))[7];

static real_T (*e_emlrt_marshallIn(const mxArray *u,
                                   const emlrtMsgIdentifier *parentId))[7];

static real_T (*emlrt_marshallIn(const mxArray *b_nullptr,
                                 const char_T *identifier))[14];

static real_T (*emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId))[14];

static const mxArray *emlrt_marshallOut(real_T u_data[], const int32_T &u_size);

static const mxArray *emlrt_marshallOut(real_T u[6]);

static real_T (*f_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[14];

static real_T (*g_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[27];

static real_T (*h_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[1728];

static real_T i_emlrt_marshallIn(const mxArray *src,
                                 const emlrtMsgIdentifier *msgId);

static real_T (*j_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[7];

// Function Definitions
static real_T (*b_emlrt_marshallIn(const mxArray *b_nullptr,
                                   const char_T *identifier))[27]
{
  emlrtMsgIdentifier thisId;
  real_T(*y)[27];
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  y = b_emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId);
  emlrtDestroyArray(&b_nullptr);
  return y;
}

static real_T (*b_emlrt_marshallIn(const mxArray *u,
                                   const emlrtMsgIdentifier *parentId))[27]
{
  real_T(*y)[27];
  y = g_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static const mxArray *b_emlrt_marshallOut(real_T u[36])
{
  static const int32_T b_iv[2]{0, 0};
  static const int32_T b_iv1[2]{6, 6};
  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateNumericArray(2, (const void *)&b_iv[0], mxDOUBLE_CLASS,
                              mxREAL);
  emlrtMxSetData((mxArray *)m, &u[0]);
  emlrtSetDimensions((mxArray *)m, &b_iv1[0], 2);
  emlrtAssign(&y, m);
  return y;
}

static real_T (*c_emlrt_marshallIn(const mxArray *b_nullptr,
                                   const char_T *identifier))[1728]
{
  emlrtMsgIdentifier thisId;
  real_T(*y)[1728];
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  y = c_emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId);
  emlrtDestroyArray(&b_nullptr);
  return y;
}

static real_T (*c_emlrt_marshallIn(const mxArray *u,
                                   const emlrtMsgIdentifier *parentId))[1728]
{
  real_T(*y)[1728];
  y = h_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static real_T d_emlrt_marshallIn(const mxArray *b_nullptr,
                                 const char_T *identifier)
{
  emlrtMsgIdentifier thisId;
  real_T y;
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  y = d_emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId);
  emlrtDestroyArray(&b_nullptr);
  return y;
}

static real_T d_emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId)
{
  real_T y;
  y = i_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static real_T (*e_emlrt_marshallIn(const mxArray *b_nullptr,
                                   const char_T *identifier))[7]
{
  emlrtMsgIdentifier thisId;
  real_T(*y)[7];
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  y = e_emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId);
  emlrtDestroyArray(&b_nullptr);
  return y;
}

static real_T (*e_emlrt_marshallIn(const mxArray *u,
                                   const emlrtMsgIdentifier *parentId))[7]
{
  real_T(*y)[7];
  y = j_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static real_T (*emlrt_marshallIn(const mxArray *b_nullptr,
                                 const char_T *identifier))[14]
{
  emlrtMsgIdentifier thisId;
  real_T(*y)[14];
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  y = emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId);
  emlrtDestroyArray(&b_nullptr);
  return y;
}

static real_T (*emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId))[14]
{
  real_T(*y)[14];
  y = f_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static const mxArray *emlrt_marshallOut(real_T u_data[], const int32_T &u_size)
{
  static const int32_T i{0};
  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i, mxDOUBLE_CLASS, mxREAL);
  emlrtMxSetData((mxArray *)m, &u_data[0]);
  emlrtSetDimensions((mxArray *)m, &u_size, 1);
  emlrtAssign(&y, m);
  return y;
}

static const mxArray *emlrt_marshallOut(real_T u[6])
{
  static const int32_T i{0};
  static const int32_T i1{6};
  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i, mxDOUBLE_CLASS, mxREAL);
  emlrtMxSetData((mxArray *)m, &u[0]);
  emlrtSetDimensions((mxArray *)m, &i1, 1);
  emlrtAssign(&y, m);
  return y;
}

static real_T (*f_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[14]
{
  static const int32_T dims{14};
  real_T(*ret)[14];
  int32_T i;
  boolean_T b{false};
  emlrtCheckVsBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 1U,
                            (const void *)&dims, &b, &i);
  ret = (real_T(*)[14])emlrtMxGetData(src);
  emlrtDestroyArray(&src);
  return ret;
}

static real_T (*g_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[27]
{
  static const int32_T dims{27};
  real_T(*ret)[27];
  int32_T i;
  boolean_T b{false};
  emlrtCheckVsBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 1U,
                            (const void *)&dims, &b, &i);
  ret = (real_T(*)[27])emlrtMxGetData(src);
  emlrtDestroyArray(&src);
  return ret;
}

static real_T (*h_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[1728]
{
  static const int32_T dims{1728};
  real_T(*ret)[1728];
  int32_T i;
  boolean_T b{false};
  emlrtCheckVsBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 1U,
                            (const void *)&dims, &b, &i);
  ret = (real_T(*)[1728])emlrtMxGetData(src);
  emlrtDestroyArray(&src);
  return ret;
}

static real_T i_emlrt_marshallIn(const mxArray *src,
                                 const emlrtMsgIdentifier *msgId)
{
  static const int32_T dims{0};
  real_T ret;
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 0U,
                          (const void *)&dims);
  ret = *static_cast<real_T *>(emlrtMxGetData(src));
  emlrtDestroyArray(&src);
  return ret;
}

static real_T (*j_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[7]
{
  static const int32_T dims{7};
  real_T(*ret)[7];
  int32_T i;
  boolean_T b{false};
  emlrtCheckVsBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 1U,
                            (const void *)&dims, &b, &i);
  ret = (real_T(*)[7])emlrtMxGetData(src);
  emlrtDestroyArray(&src);
  return ret;
}

void auv_rhs_numeric_compiled_api(const mxArray *const prhs[5], int32_T nlhs,
                                  const mxArray *plhs[3])
{
  real_T(*parameters)[1728];
  real_T(*M)[36];
  real_T(*values)[27];
  real_T(*f_data)[14];
  real_T(*state)[14];
  real_T(*geometric)[7];
  real_T(*tau)[6];
  real_T b_time;
  int32_T f_size;
  f_data = (real_T(*)[14])mxMalloc(sizeof(real_T[14]));
  tau = (real_T(*)[6])mxMalloc(sizeof(real_T[6]));
  M = (real_T(*)[36])mxMalloc(sizeof(real_T[36]));
  // Marshall function inputs
  state = emlrt_marshallIn(emlrtAlias(prhs[0]), "state");
  values = b_emlrt_marshallIn(emlrtAlias(prhs[1]), "values");
  parameters = c_emlrt_marshallIn(emlrtAlias(prhs[2]), "parameters");
  b_time = d_emlrt_marshallIn(emlrtAliasP(prhs[3]), "time");
  geometric = e_emlrt_marshallIn(emlrtAlias(prhs[4]), "geometric");
  // Invoke the target function
  auv_rhs_numeric_compiled(*state, *values, *parameters, b_time, *geometric,
                           *f_data, &f_size, *tau, *M);
  // Marshall function outputs
  plhs[0] = emlrt_marshallOut(*f_data, f_size);
  if (nlhs > 1) {
    plhs[1] = emlrt_marshallOut(*tau);
  }
  if (nlhs > 2) {
    plhs[2] = b_emlrt_marshallOut(*M);
  }
}

// End of code generation (_coder_auv_rhs_numeric_compiled_api.cpp)
