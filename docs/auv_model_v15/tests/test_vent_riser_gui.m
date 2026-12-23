function report=test_vent_riser_gui()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','bounded_slosh_vent80');if ~exist(out,'dir'),mkdir(out);end
app=launch_v15_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
P=app.get_parameters();base=P.flood.vent.position_b;sw=findall(app.figure,'Tag','vent_riser_enable');
assert(isscalar(sw) && ~sw.Value);original=app.get_state();
sw.Value=true;feval(sw.ValueChangedFcn,sw,[]);Q=app.get_parameters();
assert(Q.flood.vent.riser_enable && norm(Q.flood.vent.position_b-base-[0;0;-.8])<1e-12);
assert(isequal(app.get_state(),original));marker=findall(app.figure,'Tag','top_vent_position');
assert(abs(marker.ZData-Q.flood.vent.position_b(3))<1e-12);
pipe=findall(app.figure,'Tag','top_vent_riser');assert(strcmp(pipe.Visible,'on') && abs(diff(pipe.ZData)+.8)<1e-12);
saved=fullfile(out,'riser_session.mat');app.save_session(saved);app.set_vent_riser(false);assert(~sw.Value);
app.load_session(saved);assert(sw.Value && app.get_parameters().flood.vent.riser_enable);
app.set_vent_riser(false);assert(norm(app.get_parameters().flood.vent.position_b-base)<1e-12);
% Existing sessions do not acquire a riser when the new fields are absent.
data=load(saved,'session');session=data.session;
session.parameters.flood.vent.position_b=base;
session.parameters.flood.vent=rmfield(session.parameters.flood.vent,{'riser_enable','riser_height_m','base_position_b','applied_riser_height_m'});
legacy=fullfile(out,'legacy_without_riser.mat');save(legacy,'session');app.load_session(legacy);
assert(~sw.Value && norm(app.get_parameters().flood.vent.position_b-base)<1e-12);
app.load_session(saved);c=auv_command();c.pump_front=1;c.pump_rear=1;app.set_command(c);
before=app.get_history();app.start();wait_time(.2,90);
app.set_vent_riser(false);wait_setting(false);app.set_vent_riser(true);wait_setting(true);app.pause();
H=app.get_history();assert(isequal(before.state,H.state(:,1:size(before.state,2))));
assert(max(abs(diff(H.time)-.02))<1e-9 && all(isfinite(H.state),'all'));
P=app.get_parameters();f=auv_flood_system(app.get_state(),app.get_command(),P,app.get_time());
tabs=findall(app.figure,'Tag','monitor_tabs');for k=1:numel(tabs.Children),if strcmp(tabs.Children(k).Title,'舱水与双泵'),tabs.SelectedTab=tabs.Children(k);end;end
app.set_command(app.get_command());drawnow;
table=findall(app.figure,'Tag','monitor_water');idx=find(strcmp(table.Data(:,1),'顶部口离水高度'));
assert(abs(str2double(table.Data{idx,2})+f.vent_depth_m)<1e-4);
exportapp(app.figure,fullfile(out,'gui_vent_riser.png'));
report=struct('passed',true,'riser_80cm_marker',true,'state_preserved',true,'live_switch',true,...
 'full_history_samples',true,'session_roundtrip',true,'legacy_default_off',true,'physical_clearance_monitor',true);disp(report);
save(fullfile(out,'gui_checks.mat'),'report');
 function wait_time(target,timeout)
  started=tic;while app.get_time()<target && toc(started)<timeout,pause(.02);end
  assert(app.get_time()>=target,'V15:RiserProgress','GUI did not advance.');
 end
 function wait_setting(enabled)
  n=numel(app.get_history().time);started=tic;found=false;
  while toc(started)<20
   pause(.02);h=app.get_history();found=numel(h.time)>n && any(h.vent_riser_enable(n+1:end)==enabled);
   if found,break;end
  end
  assert(found && strcmp(app.timer.Running,'on'),'V15:RiserLive','Riser change did not reach worker.');
 end
end
