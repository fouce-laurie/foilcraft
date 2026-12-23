function validate_boundaries()
deploy=fileparts(fileparts(mfilename('fullpath')));root=fileparts(deploy);addpath(root);addpath(fullfile(deploy,'compat'),'-begin');addpath(fullfile(root,'tests'));
checks={'test_piston_boundaries','test_pump_boundaries','test_fold_boundaries','test_rudder_boundaries','test_fixed_main_wing_installation'};report=struct();
for j=1:numel(checks)
 fprintf('RUN %s\n',checks{j});report.(checks{j})=feval(checks{j});
end
fid=fopen(fullfile(deploy,'results','boundary_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);
end
