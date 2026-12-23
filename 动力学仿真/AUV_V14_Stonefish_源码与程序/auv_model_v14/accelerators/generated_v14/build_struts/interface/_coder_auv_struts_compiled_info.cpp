//
// _coder_auv_struts_compiled_info.cpp
//
// Code generation for function 'auv_struts_compiled'
//

// Include files
#include "_coder_auv_struts_compiled_info.h"
#include "emlrt.h"
#include "tmwtypes.h"

// Function Declarations
static const mxArray *c_emlrtMexFcnResolvedFunctionsI();

// Function Definitions
static const mxArray *c_emlrtMexFcnResolvedFunctionsI()
{
  const mxArray *nameCaptureInfo;
  const char_T *data[6]{
      "789ced56cd6ed340101ea382b800e90184b8f102885685104e2869291c8a5aea8a4a04cc"
      "d6de346e77bd96bd36490f7d047ae511781a0e9ce0c08d335724c481"
      "d9b51d3b56ad4432324462a3647e77bed9f17827603cdd3200e02a24eb51ca5c49e5564a"
      "2fc0f42adb8d929f31ed0e1761696a5f663f4ba92d3c494732113cc2",
      "e964a723b8eb114f9a639f424043c162ea68cbc065d47439dd2d0acf94c41f174c134199"
      "14df1b52fb7837e2100cc33c43561426f578639c7fdea539eb715a51"
      "8fe594fe4ae94bd88057d08387d0873d08018f8abf7d60e0c20aacc13de4d7511bc23148"
      "10e0a3fc837f783e7eff3deec3cfd7b78ffa402082182cb07197d031",
      "1c9414affc2dfc128c4a80a3456a04174eb457be97a3af833a867cac9195cdc68fd251bd"
      "5fe127d91da2c69b6813bc7c571231444b80bc444ee52610c34764a6"
      "fdefa054acf7a8a29ef3d6fb4645bd5b253b89628b537b483c37e4161df9228c025a78ee"
      "35f3b854994762096510d932c77b50b3cf58055ed6679f53fa2ff759",
      "ae2bfa51c419a2ec619410650b3523c450c811c6a6ba87663db76b73d6b14c73ffcb9ade"
      "f4bf6a535378dfac9d2f4de265eb6fe1d57dffaf57e0b54af6b63926"
      "f7d7e4db75b2bad3ee3e396a079bf4a090c7f60c9c59794085dc54fcfff7c99fb94feaf6"
      "e3724986925f6657f36820985318457a35358f1c111db0c2fcbb5bb3",
      "7f0e2bf0b2f37e4ce9a2f5cf00754cc73faf6b9abb379b9e43b7de7d0a9ac4cbd6a2cea1"
      "79ff877656db623f22fbddeede78a5d3d932cd4dfb456ff1e7d06f5a"
      "622554",
      ""};
  nameCaptureInfo = nullptr;
  emlrtNameCaptureMxArrayR2016a(&data[0], 3672U, &nameCaptureInfo);
  return nameCaptureInfo;
}

mxArray *emlrtMexFcnProperties()
{
  mxArray *xEntryPoints;
  mxArray *xInputs;
  mxArray *xResult;
  const char_T *propFieldName[9]{"Version",
                                 "ResolvedFunctions",
                                 "Checksum",
                                 "EntryPoints",
                                 "CoverageInfo",
                                 "IsPolymorphic",
                                 "PropertyList",
                                 "UUID",
                                 "ClassEntryPointIsHandle"};
  const char_T *epFieldName[8]{
      "QualifiedName",    "NumberOfInputs", "NumberOfOutputs", "ConstantInputs",
      "ResolvedFilePath", "TimeStamp",      "Constructor",     "Visible"};
  xEntryPoints =
      emlrtCreateStructMatrix(1, 1, 8, (const char_T **)&epFieldName[0]);
  xInputs = emlrtCreateLogicalMatrix(1, 3);
  emlrtSetField(xEntryPoints, 0, "QualifiedName",
                emlrtMxCreateString("auv_struts_compiled"));
  emlrtSetField(xEntryPoints, 0, "NumberOfInputs",
                emlrtMxCreateDoubleScalar(3.0));
  emlrtSetField(xEntryPoints, 0, "NumberOfOutputs",
                emlrtMxCreateDoubleScalar(2.0));
  emlrtSetField(xEntryPoints, 0, "ConstantInputs", xInputs);
  emlrtSetField(
      xEntryPoints, 0, "ResolvedFilePath",
      emlrtMxCreateString(
          "C:"
          "\\Users\\li145\\Desktop\\\xe6\xb7\xb7\xe5\x8a\xa8\xe9\xa1\xb9\xe7"
          "\x9b\xae\\\xe5\xbb\xba\xe6\xa8\xa1\\auv_closed_loop_parameter"
          "ized\\auv_model_v14\\accelerators\\generated_v14\\auv_struts_"
          "compiled.m"));
  emlrtSetField(xEntryPoints, 0, "TimeStamp",
                emlrtMxCreateDoubleScalar(740295.63824074075));
  emlrtSetField(xEntryPoints, 0, "Constructor",
                emlrtMxCreateLogicalScalar(false));
  emlrtSetField(xEntryPoints, 0, "Visible", emlrtMxCreateLogicalScalar(true));
  xResult =
      emlrtCreateStructMatrix(1, 1, 9, (const char_T **)&propFieldName[0]);
  emlrtSetField(xResult, 0, "Version",
                emlrtMxCreateString("24.2.0.2712019 (R2024b)"));
  emlrtSetField(xResult, 0, "ResolvedFunctions",
                (mxArray *)c_emlrtMexFcnResolvedFunctionsI());
  emlrtSetField(xResult, 0, "Checksum",
                emlrtMxCreateString("dTKGPfOUQ8IaBZ81KLIccC"));
  emlrtSetField(xResult, 0, "EntryPoints", xEntryPoints);
  return xResult;
}

// End of code generation (_coder_auv_struts_compiled_info.cpp)
