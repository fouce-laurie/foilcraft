function report=auv_gui_compute_stream_v15(state,command,dt,P,time,session,out,revision,context)
% Continuous process-owned RK4 loop. GUI rendering never gates the next step.
persistent prepared_context
if nargin<9,context=session;end
setup=tic;root=fileparts(fileparts(mfilename('fullpath')));
reused=isequal(prepared_context,context) && strcmpi(which('auv_step'),fullfile(root,'model','auv_step.m'));
if ~reused
 addpath(root);auv_v15_prepare_paths();prepared_context=context;
end
auv_prepare_step_parameters(P);
if P.buoy.lookup_enable,auv_load_buoyancy_lookup(P.buoy.lookup_path);end
in=parallel.pool.PollableDataQueue;
send(out,struct('kind','ready','session',session,'inbox',in,'setup_seconds',toc(setup),'cache_reused',reused));
anchor=tic;initial_time=time;sent=tic;states=zeros(numel(state),0);times=zeros(1,0);diagnostics=cell(1,0);compute_seconds=0;
steps=0;stopped=false;cg_revision=-1;
while ~stopped
 message=poll(in);
 next_command=[];next_revision=revision;next_dt=dt;next_cg=[];lowered=P.layout.prop_pair_lowered_enable;riser=P.flood.vent.riser_enable;
 while ~isempty(message)
  if isfield(message,'stop') && message.stop,stopped=true;break;end
  if isfield(message,'command_values')
   next_command=message.command_values;next_revision=message.revision;
  elseif isfield(message,'command')
   next_command=auv_gui_command_values('pack',message.command);next_revision=message.revision;
  end
  if isfield(message,'dt'),next_dt=message.dt;end
  if isfield(message,'prop_pair_lowered_enable'),lowered=message.prop_pair_lowered_enable;end
  if isfield(message,'vent_riser_enable'),riser=message.vent_riser_enable;end
  if isfield(message,'cg_target_b') && message.cg_revision>cg_revision,next_cg=message;end
  message=poll(in);
 end
 if stopped,break;end
 % Consume only the newest pending input at the next physical step. Samples
 % already computed retain the old revision; dragging cannot flood the GUI.
 if ~isempty(next_command) || next_dt~=dt || ~isempty(next_cg) || lowered~=P.layout.prop_pair_lowered_enable || riser~=P.flood.vent.riser_enable
  flush_packet();
  if ~isempty(next_command),command=auv_gui_command_values('unpack',next_command);revision=next_revision;end
  dt=next_dt;
  if lowered~=P.layout.prop_pair_lowered_enable
   P.layout.prop_pair_lowered_enable=lowered;P=auv_parameters(P);
  end
  if riser~=P.flood.vent.riser_enable
   P.flood.vent.riser_enable=riser;P=auv_parameters(P);
  end
  if ~isempty(next_cg)
   target=next_cg.cg_target_b;
   if isfield(next_cg,'cg_mask')
    [~,dry]=auv_rigid_body_matrix(auv_geometry(command,P),P);
    target=dry.center_of_gravity_b;target(next_cg.cg_mask)=next_cg.cg_target_b(next_cg.cg_mask);
   end
   P=auv_set_dry_cg(P,command,target);cg_revision=next_cg.cg_revision;
  end
 end
 target=initial_time+toc(anchor);
 if time+dt>target,pause(min(.005,time+dt-target));continue;end
 started=tic;[state,d]=auv_step(state,command,dt,P,time);compute_seconds=compute_seconds+toc(started);
 time=time+dt;command=d.command;P.transition=d.transition_next;steps=steps+1;
 states(:,end+1)=state;times(end+1)=time;diagnostics{end+1}=d; %#ok<AGROW>
 if numel(times)>=4 || toc(sent)>=.06
  flush_packet();
 end
end
flush_packet();
report=struct('steps',steps,'time',time);
 function flush_packet()
  if isempty(times),return;end
  send(out,struct('kind','samples','session',session,'revision',revision,...
   'cg_revision',cg_revision,'hull_cg_b',P.mass.hull_cg_b,...
   'prop_pair_lowered_enable',P.layout.prop_pair_lowered_enable,...
   'vent_riser_enable',P.flood.vent.riser_enable,...
   'states',states,'times',times,'diagnostics',{diagnostics},'compute_seconds',compute_seconds));
  states=zeros(numel(state),0);times=zeros(1,0);diagnostics=cell(1,0);compute_seconds=0;sent=tic;
 end
end
