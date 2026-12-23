function [tau,detail]=auv_force_template(state,command,P,time) %#ok<INUSD>
% 代表的力：新机构力与力矩的编写模板（无具体受力）。
% 包含内容：提供六维载荷与诊断输出的接口；复制后填写新机构受力公式及所需参数。
% 调用状态：模板未登记、不参与仿真，目前返回零载荷。
% 所需参数：在此列出本机构实际使用的P字段及单位；默认值只在auv_parameters.m设置。
% 所需参数：同一机构含多个部件时在本文件循环计算，detail中保留各部件六维载荷。
% 独立受力项模板：复制并改名后再登记；本模板不参与汇总。
% 输入：state为12维状态；command为操纵结构；P为参数；time为绝对时间[s]。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N与N*m。
% 本项力对应的作用点力矩和独立力偶也在本文件表达，避免其他文件重复计入。
% 若从作用点力F_b开始：M_O_b=cross(r_b,F_b)+M_couple_b。
% detail可记录作用点、分量及计算过程。
tau=zeros(6,1);
detail=struct('status','unmodeled');
end
