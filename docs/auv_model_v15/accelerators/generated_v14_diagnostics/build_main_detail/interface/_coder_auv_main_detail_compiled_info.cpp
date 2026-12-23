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
      "789ced584b6fd340109ea002bdb4241724102071e086502aa53d70a24a9a889467d3f421"
      "02ae6b2fa9a95f716c378d7ae801891b45e2d29fc09f02892b425c41"
      "9c985ddbb163659588546e6579a36476e69bdd6fbc3bd9d11a728f9fe600601ebc96bfed"
      "c9b940f7e525186e713ce7cb99981eb4cb3e3217c34f7c2919ba4d7a",
      "b6a7e8a24606236543537451b7d70f4d0216e91aaa4b6486bc5554b2ae68a411559e514d"
      "ab46a0814221da2fef1169bfe16860ed75c308d5a832588fe3dce8e7"
      "9d81e1c65b8f93981eb4822feff8c02b5881d7508687d0822674011f157f5ba082020b50"
      "8245ec57d0da857db0c10013f5dfda97b5c3d35f6e0bfebeb9fbae05",
      "2238e08200128e32d81c326ab44ffd05fc8a38ab081a22366350a0cfbcc2b11afaca6853"
      "b1ef22f322c324fc501b61e329bf175d1b2dfac0eaf1b92c5e01fb0a"
      "5adb88d3586cd42436266412d1a6334f1a0fd55416bd8198c9343ae303d422fbc159ef49"
      "f7e316673ff2315c745c4113155de838a26c89b6631141323413d387",
      "255f10cfce94f15ce1c6e3215ddb72243be433a7ccc70f1cbe201fe7539a8fa3f2ae8316"
      "117d3c6f0725199b7f3b9cf5bd36e1fac765e83fcbe44df32b8392e2"
      "bbf7f1eafb24f982765e7c3dce7c93fe7fae73f8f2317c73b9d35bda58e8979ebf6c561a"
      "15b2e1baf57a258ce3c5189e717100474f6afe4f539e43a79cf98373",
      "a8989d4323cea11c8b5a423f9533eeacf2bc10d321e617e0b44e1e88ee707184f3ab8f5b"
      "53e6e511872f78de3fbe4c6f5e1e60cfe566605aebe0fda3d9ac0ec2"
      "d9d7c1d546535bdd961a564931564cb3d6abec168b591dccea604275f098b3fe93eecf0d"
      "cefee46338ab838ade16b0202966e4d6e8e349d543d970765512f23d",
      "9a323f0d0e5f909fdf7c7991f333b445ab1ccdb936f6e8bb093a93c9c9a464ef7f3f8d64"
      "ebdee71f85ef49f2052ded75afbebdb665565dbdbfb9bc54abf69f68"
      "e55a5f4a51ddcbde8b5eacf7a2d97deffff8b2fb5e76df4b822f6869af7b69bdeffd03c2"
      "807475",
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
          "ized\\auv_model_v15\\accelerators\\generated_v14_diagnostics\\auv_"
          "main_detail_compiled.m"));
  emlrtSetField(xEntryPoints, 0, "TimeStamp",
                emlrtMxCreateDoubleScalar(740298.84621527779));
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
