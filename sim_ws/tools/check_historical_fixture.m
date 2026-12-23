function check_historical_fixture()
deploy=fileparts(fileparts(which('v14_worker')));root=fileparts(deploy);addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
f=jsondecode(fileread(fullfile(deploy,'tests/matlab_fixture.json')));
P=auv_parameters();c=auv_command(f.command);Q=P;Q.model.compiled_kernels_enable=false;
[a,~]=auv_step(f.state,c,.02,P,0);[b,~]=auv_step(f.state,c,.02,Q,0);
report=struct('current_native_vs_original_m',max(abs(a-b)), 'historical_fixture_error',max(abs(b-f.expected)), 'current_paths_agree',max(abs(a-b))<1e-8,'historical_fixture_passed',max(abs(b-f.expected))<1e-8);
R=Q;R.geom.main_wing_installation_deg=zeros(4,1);[old_installation,~]=auv_step(f.state,c,.02,R,0);
report.zero_installation_fixture_error=max(abs(old_installation-f.expected));
assert(report.current_paths_agree && report.zero_installation_fixture_error<1e-8);
fid=fopen(fullfile(deploy,'results/historical_fixture_check.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
