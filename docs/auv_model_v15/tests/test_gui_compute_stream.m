function report=test_gui_compute_stream()
% Replay every worker sample through the original step entry, including edits.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;
x=auv_flood_initialize(zeros(12,1),P);x(3)=2;
out=parallel.pool.DataQueue;in=[];packets={};count=0;changed=false;
listener=afterEach(out,@receive);clean_listener=onCleanup(@()delete(listener)); %#ok<NASGU>
pool=gcp('nocreate');if isempty(pool),pool=parpool('Processes',1);end
session=tempname;future=parfeval(pool,@auv_gui_compute_stream_v15,1,x,c,.02,P,0,session,out,0);
cleanup=onCleanup(@()cancel(future));started=tic;
updated=c;updated.rudder_deg=3;updated.fixed_prop_rpm=1400;
updated.main_flap_deg=[.2;.2;.1;.1];updated.foil_incidence_deg=[.5;.5;0;0];
updated.side_wing_rotation_deg=[1;-1];updated.mode='underwater';
while count<36 && toc(started)<45
 pause(.01);
 if count>=12 && ~changed
  [~,dry]=auv_rigid_body_matrix(auv_geometry(updated,P),P);target=dry.center_of_gravity_b+[.02;-.01;.015];
  send(in,struct('command_values',auv_gui_command_values('pack',updated),'revision',1,'cg_target_b',target,'cg_revision',1,'prop_pair_lowered_enable',true,'vent_riser_enable',true));changed=true;
 end
 if strcmp(future.State,'finished'),fetchOutputs(future);error('V14:StreamEarlyStop','Worker stopped early.');end
end
assert(count>=36 && changed);send(in,struct('stop',true));fetchOutputs(future);drawnow;pause(.02);
Q=P;state=x;step=0;seen_changed=false;
for k=1:numel(packets)
 result=packets{k};command=c;
 if result.revision==1
  command=updated;
  if ~seen_changed,Q.layout.prop_pair_lowered_enable=true;Q.flood.vent.riser_enable=true;Q=auv_parameters(Q);Q=auv_set_dry_cg(Q,command,target);end
  seen_changed=true;assert(result.cg_revision==1);
 end
 assert(isequal(result.hull_cg_b,Q.mass.hull_cg_b));
 assert(result.prop_pair_lowered_enable==Q.layout.prop_pair_lowered_enable);
 assert(result.vent_riser_enable==Q.flood.vent.riser_enable);
 for j=1:numel(result.times)
  [state,d]=auv_step(state,command,.02,Q,step*.02);command=d.command;Q.transition=d.transition_next;step=step+1;
  assert(abs(result.times(j)-step*.02)<1e-10);
  assert_model_equivalent(result.states(:,j),state,1e-10,1e-10,'stream_state');
  assert_model_equivalent(result.diagnostics{j},d,1e-8,1e-10,'stream_diagnostics');
 end
end
assert(seen_changed);report=struct('passed',true,'samples_replayed',step,'live_command_update',true,'all_full_diagnostics',true);disp(report);
save(fullfile(root,'output','gui_speed_v14','stream_checks.mat'),'report');
 function receive(item)
  if strcmp(item.kind,'ready'),in=item.inbox;
  else,packets{end+1}=item;count=count+numel(item.times);end
 end
end
