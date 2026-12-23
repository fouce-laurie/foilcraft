//
// _coder_auv_main_force_compiled_info.cpp
//
// Code generation for function 'auv_main_force_compiled'
//

// Include files
#include "_coder_auv_main_force_compiled_info.h"
#include "emlrt.h"
#include "tmwtypes.h"

// Function Declarations
static const mxArray *c_emlrtMexFcnResolvedFunctionsI();

// Function Definitions
static const mxArray *c_emlrtMexFcnResolvedFunctionsI()
{
  const mxArray *nameCaptureInfo;
  const char_T *data[7]{
      "789ced584b6fd340109ea002bdb4241724502f1cb821944aa1074e54491391f26c9a3e44"
      "c0b8f63631f52b7e358d7aa810123740e2d29fc09f02c11521ae204e"
      "ccaeedd8b1ba4a442a17a5de28999dfd76e61b8f271ead2177ff610e00e6c11f5f177c39"
      "17e8f9405e80e191c473819c49e8e1b818207309fc7d2025437748cf",
      "f1155dd4c8c052363445177567fdc0246011db503d2233645751c9baa291465c794435ad"
      "1a83060a85e8bcdc21d25ec3d5c0ead851846a5c19e4a3933bf97a67"
      "6078f0f2f19a938f42e827009ec10a3c8732dc851634c106bc54fc6d810a0a2c4209eee0"
      "bc82ab36ec81030698a8ffd23ead1d1cfff45af0e7c58d572d10c105",
      "0f0490d0ca603e64d4e89cee17f02ba2571134441cc6a0409fed8a6c35dc2be39a8a738f"
      "31534cc20f5d23cc9ef2fbd1b571451facfa7c9155e851441e1d67bb"
      "cc8e7aa2311a889888a8ccee366af1bc1f71f23a6ede173879cf2770d1f5044d5474a1eb"
      "8ab2253aae4504c9d04c2c13391ecfcb09e3b9c48dc7476cc7722527",
      "e23327acbbb71cbeb0eee6cf51dd757145c43dfe6e1725bf0247ddef2b63e63f29a3fdb3"
      "4c5e373f33282dbe9bef2ebf49932f1c67c5d7e3f81bf7ff7395c397"
      "4fe09bcbddded2c662bff4f869b3d2a8900dcfabd72b511c4f46f08c8a03387a5afe3f4c"
      "f81c3ae6f80f9f43c5ec3974c27328c7a296709fcab13bad3a2f2474",
      "48ec0b71da27f7456fb839c2d9f5c7ad09ebf290c3175eefef404e6f5deee3cce356e0b4"
      "f6c15b87b3591f84d3ef83ab8da6b6ba2d35ac9262ac9866ad57d929"
      "16b33e98f5c194fae01127ffe3de9f6b9cfb934fe0ac0f2a7a5bc086a498b1536380a7d5"
      "0f65c3dd5149c4776fc2fa34387c617d7e09e4ff5c9fd15abccbd19a",
      "6be3cc465fd493c9a9a474cf7f3f8c74fbdec7ef856f69f28563dafb5e7d7b6dcbac7a7a"
      "7f7379a956ed3fd0cab5be34457d2f7bff7936ef3fb373ddbff165e7"
      "baec5c97065f38a6bdbf4debb9ee2f8c056a08",
      ""};
  nameCaptureInfo = nullptr;
  emlrtNameCaptureMxArrayR2016a(&data[0], 7416U, &nameCaptureInfo);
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
                emlrtMxCreateString("auv_main_force_compiled"));
  emlrtSetField(xEntryPoints, 0, "NumberOfInputs",
                emlrtMxCreateDoubleScalar(5.0));
  emlrtSetField(xEntryPoints, 0, "NumberOfOutputs",
                emlrtMxCreateDoubleScalar(1.0));
  emlrtSetField(xEntryPoints, 0, "ConstantInputs", xInputs);
  emlrtSetField(
      xEntryPoints, 0, "ResolvedFilePath",
      emlrtMxCreateString(
          "C:"
          "\\Users\\li145\\Desktop\\\xe6\xb7\xb7\xe5\x8a\xa8\xe9\xa1\xb9\xe7"
          "\x9b\xae\\\xe5\xbb\xba\xe6\xa8\xa1\\auv_closed_loop_parameter"
          "ized\\auv_model_v14\\accelerators\\generated_v14\\auv_main_force_"
          "compiled.m"));
  emlrtSetField(xEntryPoints, 0, "TimeStamp",
                emlrtMxCreateDoubleScalar(740295.6378125));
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
                emlrtMxCreateString("tVzpou1Oniluzf5yUdIPjC"));
  emlrtSetField(xResult, 0, "EntryPoints", xEntryPoints);
  return xResult;
}

// End of code generation (_coder_auv_main_force_compiled_info.cpp)
