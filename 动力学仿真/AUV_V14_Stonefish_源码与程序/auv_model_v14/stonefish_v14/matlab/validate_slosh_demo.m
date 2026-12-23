function validate_slosh_demo()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=v14_slosh_parameters(auv_parameters(),true);c=auv_command();c.pump_front=0;c.pump_rear=0;
x=[zeros(12,1);P.flood.capacity_m3*.5;P.flood.capacity_m3*.5;0;.25];x(3)=2;Q=v14_slosh_base_parameters(P);
[base,bd]=v14_fast_batch(x(1:14),c,.005,Q,0,1); %#ok<ASGLU>
[fast,fd]=v14_slosh_fast_batch(x,c,.005,P,0,1);
tic;[reference,rd]=auv_step(x,c,.005,P,0);reference_s=toc;
error=max(abs(fast-reference));assert(error<1e-7);
[~,same]=auv_dynamics_rhs(fast(1:14),fd.command,Q,.005);
assert(max(abs(fd.matrices.M(:)-same.matrices.M(:)))<1e-7);
assert(abs(fd.flood.water.mass_kg-P.env.rho*fast(13))<1e-10);
a=auv_flood_system(x,c,P,0);other=x;other(15:16)=[.1;.3];b=auv_flood_system(other,c,P,0);
assert(isequal(a.pump_flows_m3_s,b.pump_flows_m3_s) && a.volume_rate_m3_s==b.volume_rate_m3_s);
full=x;full(13)=P.flood.capacity_m3;full(14)=0;
[next,df]=v14_slosh_fast_batch(full,c,.02,P,0,1);assert(~df.cabin_retained.active && all(df.cabin_retained.wrench_b==0));assert(isequal(next(15:16),full(15:16)));
empty=x;empty(3)=-2;empty(13)=0;empty(14)=P.flood.capacity_m3;
[~,de]=v14_slosh_fast_batch(empty,c,.02,P,0,1);assert(~de.cabin_retained.active && all(de.cabin_retained.wrench_b==0));
t=0;peak=0;max_x=0;elapsed=0;rows=0;
for k=1:32
 tic;[x,d,s,P,t]=v14_slosh_fast_batch(x,c,.02,P,t,8);elapsed=elapsed+toc;
 assert(all(isfinite(x)) && numel(x)==16);
 for j=1:numel(s),assert(numel(s{j}.slosh)==28);assert(all(s{j}.slosh([2 4 6 12 14 16 18 28])==0));peak=max(peak,max(abs(s{j}.slosh(11:12))));max_x=max(max_x,abs(s{j}.state(1)));rows=rows+1;end
end
assert(peak>0 && max_x>1e-5);
report=struct('passed',true,'uncalibrated_demo',true,'native_reference_state_max_error',error,...
 'reference_single_step_s',reference_s,'water_mass_not_duplicated',true,'pump_flow_feedback_absent',true,...
 'empty_and_full_inactive',true,'samples',rows,'simulated_s',t,'compute_wall_s',elapsed,...
 'compute_realtime_factor',t/elapsed,'peak_wall_force_N',peak,'longitudinal_body_motion_m',max_x,'lateral_slosh_disabled',true);
names={'v14_slosh_step','v14_slosh_couple'};
for k=1:numel(names),fid=fopen(which(names{k}),'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);report.binary_sha256.(names{k})=hash('sha256',char(bytes'));end
fid=fopen(fullfile(deploy,'results/slosh_demo_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
