function validate_batch_recovery()
deploy=fileparts(fileparts(which('v14_worker')));root=fileparts(deploy);
addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=2;
Q=P;Q.buoy.lookup_outside_policy='error';x(4)=deg2rad(19.99);x(10)=.2;
rejected=false;
try,v14_partial_native_batch(x,c,.02,Q,0,2);
catch err,rejected=~isempty(strfind(err.message,'超出浮力切片表范围'));end
assert(rejected);
x(4)=0;x(10)=0;[y,d]=v14_partial_native_batch(x,c,.02,P,0,2);assert(all(isfinite(y)) && d.native_partial_batch);
file=fullfile(deploy,'results/realtime_before_session.json');
if exist(file,'file'),s=jsondecode(fileread(file));
else,s=struct('command',c,'state',x,'time',0);s.state(5)=-23.;end
c=auv_command(s.command);x=s.state;Q=P;Q.model.compiled_kernels_enable=false;
[y,d]=v14_partial_native_batch(x,c,.02,P,s.time,2);z=x;time=s.time;
for k=1:2,[z,rd]=auv_step(z,c,.02,Q,time);c=rd.command;Q.transition=rd.transition_next;time=time+.02;end
error=max(abs(y-z));assert(error<1e-8 && d.native_partial_batch);
report=struct('passed',true,'crossing_error_policy_preserved',rejected,'recover_after_rejection',true,'saved_session_state_error',error,'saved_session_pitch_radians',x(5));
fid=fopen(fullfile(deploy,'results/batch_recovery_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
