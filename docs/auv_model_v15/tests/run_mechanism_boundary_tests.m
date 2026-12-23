function report=run_mechanism_boundary_tests()
% 汇总执行各机构边界测试，逐项保留异常详情，不因首个失败丢失其他结果。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','mechanism_validation_20261107');if ~exist(out,'dir'),mkdir(out);end
names={'test_hydrostatic_accounting','test_piston_boundaries','test_propellers',...
 'test_passive_boundaries','test_side_wing_rotation','test_main_wings','test_main_wing_integration',...
 'test_flood_pumps','test_pump_boundaries','test_rudder_boundaries','test_cabin_residual',...
 'test_fold_boundaries','test_matrix_boundaries','test_retained_water','test_fixed_cg_water'};
labels={'STL浮力/舱水/干重记账','活塞半艇出水截止','上下双推进器浸水损失',...
 '艇体连杆水阻/空气阻力','左右侧翼转角/浸水','四片主翼近水面/深水',...
 '主翼逐区域积分','舱水流量质量与惯量','双泵独立启停/无水/通气','两种尾舵独立边界',...
 '舱内残水动态接口','同步收放/限位/轨迹','矩阵干湿及惯性项去重','外部滞留水原型','进排舱水保持干重心'};
passed=false(numel(names),1);details=cell(numel(names),1);seconds=zeros(numel(names),1);
for k=1:numel(names)
 timer=tic;
 try,feval(names{k});passed(k)=true;details{k}='PASS';
 catch ex,details{k}=getReport(ex,'extended','hyperlinks','off');end
 seconds(k)=toc(timer);fprintf('BOUNDARY %d/%d %s: %d\n',k,numel(names),names{k},passed(k));
end
report=table(names',labels',passed,seconds,details,'VariableNames',{'test','mechanism','passed','wall_seconds','details'});
writetable(report,fullfile(out,'boundary_checks.csv'));save(fullfile(out,'boundary_checks.mat'),'report');
fid=fopen(fullfile(out,'机构边界检查.md'),'w','n','UTF-8');closer=onCleanup(@()fclose(fid)); %#ok<NASGU>
fprintf(fid,'# V14 机构边界验证\n\n逐项调用模型并检查力、力矩、流量、质量矩阵或状态推进结果；不是仅检查开关字段存在。\n\n');
for k=1:numel(names),fprintf(fid,'- %s：%s\n',labels{k},details{k});end
fprintf(fid,'\n舱内晃荡/内壁冲击仅验证数据接口、共享水量与状态积分；默认关闭，未提供CFD辨识模型。外部滞留水只验证独立原型，不表示已接入主方程。自动模态决策器尚未实现；本表验证机构物理边界。\n');
assert(all(passed),'V14:BoundaryTests','部分机构边界验证失败，见输出报告。');
end
