function [tau,detail]=auv_force_external(state,command,P,time) %#ok<INUSD>
% 代表的力：用户指定的外部试验力与力矩。
% 包含内容：直接输入关于固定原点O的六维艇体系载荷[X;Y;Z;K;M;N]。
% 调用状态：已接入外部载荷汇总；默认零，不额外计算安装点力臂。
% V12外部试验载荷端口，默认全零。
% 参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
% 所需参数：P.test.external_wrench_b [N;N;N;N*m;N*m;N*m]，已关于固定原点O。
% 输入：state/command/time未使用。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。

tau=P.test.external_wrench_b(:);validateattributes(tau,{'numeric'},{'size',[6 1],'real','finite'});
detail=struct('source','V12_test_port','wrench_b',tau);
end
