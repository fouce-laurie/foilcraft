//
// _coder_auv_main_detail_compiled_info.cpp
//
// Code generation for function 'auv_main_detail_compiled'
//

// Include files
#include "_coder_auv_main_detail_compiled_info.h"
#include "emlrt.h"
#include "tmwtypes.h"

// Function Declarations
static const mxArray *c_emlrtMexFcnResolvedFunctionsI();

// Function Definitions
static const mxArray *c_emlrtMexFcnResolvedFunctionsI()
{
  const mxArray *nameCaptureInfo;
  const char_T *data[7]{
      "789ced584b6fd340109ea002bdb4241724102071e086502a851e3851254d44cab369fa10"
      "01d7b5b7a9a95f716c378d7ae801891b45e2d29fc09f02892b425c41"
      "9c985ddbb163659588546e6579a36476e69bdd6fbc3bd9d11a724f9ee500601ebc96bfed"
      "c9b940f7e525186e713ce7cb99981eb4cb3e3217c34f7c2919ba4d7a",
      "b6a7e8a24606236543537451b7d70e4d0216e91aaa4b6486ec2a2a595334d2882acfa9a6"
      "5523d040a110ed97f788b4df7034b0f6ba61846a5419acc7716ef4f3"
      "cec070e3adc7494c0f5ac197777ce0352cc31b28c323684113ba808f8abf2d5041810528"
      "c143ec57d0da857db0c10013f5dfda97d5c3d35f6e0bfebebdfbae05",
      "2238e08200128e32d81c326ab44ffd05fc8a38ab081a22366350a0cfbcc2b11afaca6853"
      "b1ef32668a49f8a136c2c6537e2fba365af481d5e3f34609d857d0da"
      "469cc662a326b131219388369d79d278a8a6b2e80dc44ca6d1191fa016d90fce7a4fba1f"
      "b738fb918fe1a2e30a9aa8e842c711654bb41d8b0892a199983e2cf9",
      "8278b6a78ce70a371e0fe9da9623d9219f39653e7ee0f005f9389fd27c1c95771db488e8"
      "e3793b28c9d8fcdbe6acefb509d73f2e43ff59266f9a5f199414dfbd"
      "8f57df27c917b4f3e2eb71e69bf4ff739dc3978fe11b4b9ddee2fa42bff4e255b3d2a890"
      "75d7add72b611c2fc7f08c8b03387a52f37f9af21c3ae5cc1f9c43c5",
      "ec1c1a710ee558d412faa99c716795e785980e31bf00a775f24074878b239c5f7ddc9c32"
      "2f8f387cc1f3fef1657af3f2007b2e3703d35a07ef1fcd667510cebe"
      "0eae349adaca96d4b04a8ab16c9ab55e65a758ccea60560713aa83c79cf59f747f6e70f6"
      "271fc3591d54f4b68005493123b7461f4faa1eca86b3a39290eff194",
      "f96970f882fcfce6cb8b9c9fa12d5ae568ceb5b147df4dd0994c4e26257bfffb69245bf7"
      "3eff287c4f922f6869af7bf5add54db3eaeafd8da5c55ab5ff542bd7"
      "fa528aea5ef65ef462bd17cdee7bffc797ddf7b2fb5e127c414b7bdd4beb7def1f493074"
      "6d",
      ""};
  nameCaptureInfo = nullptr;
  emlrtNameCaptureMxArrayR2016a(&data[0], 7464U, &nameCaptureInfo);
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
  xInputs = emlrtCreateLogicalMatrix(1, 5);
  emlrtSetField(xEntryPoints, 0, "QualifiedName",
                emlrtMxCreateString("auv_main_detail_compiled"));
  emlrtSetField(xEntryPoints, 0, "NumberOfInputs",
                emlrtMxCreateDoubleScalar(5.0));
  emlrtSetField(xEntryPoints, 0, "NumberOfOutputs",
                emlrtMxCreateDoubleScalar(2.0));
  emlrtSetField(xEntryPoints, 0, "ConstantInputs", xInputs);
  emlrtSetField(
      xEntryPoints, 0, "ResolvedFilePath",
      emlrtMxCreateString(
          "C:"
          "\\Users\\li145\\Desktop\\\xe6\xb7\xb7\xe5\x8a\xa8\xe9\xa1\xb9\xe7"
          "\x9b\xae\\\xe5\xbb\xba\xe6\xa8\xa1\\auv_closed_loop_parameter"
          "ized\\auv_model_v14\\accelerators\\generated_v14_diagnostics\\auv_"
          "main_detail_compiled.m"));
  emlrtSetField(xEntryPoints, 0, "TimeStamp",
                emlrtMxCreateDoubleScalar(740295.63921296294));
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
                emlrtMxCreateString("1e8AOA3rbpURSxPmQow3oB"));
  emlrtSetField(xResult, 0, "EntryPoints", xEntryPoints);
  return xResult;
}

// End of code generation (_coder_auv_main_detail_compiled_info.cpp)
