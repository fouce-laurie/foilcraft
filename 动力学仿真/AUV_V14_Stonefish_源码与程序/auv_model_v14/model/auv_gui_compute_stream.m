function report=auv_gui_compute_stream(state,command,dt,P,time,session,out,revision,context)
% Continuous process-owned RK4 loop. GUI rendering never gates the next step.
persistent prepared_context
if nargin<9,context=session;end
setup=tic;root=fileparts(fileparts(mfilename('fullpath')));
reused=isequal(prepared_context,context) && strcmpi(which('auv_step'),fullfile(root,'model','auv_step.m'));
if ~reused
 addpath(root);auv_v14_prepare_paths();prepared_context=context;
end
auv_prepare_step_parameters(P);
if P.buoy.lookup_enable,auv_load_buoyancy_lookup(P.buoy.lookup_path);end
in=parallel.pool.PollableDataQueue;
send(out,struct('kind','ready','session',session,'inbox',in,'setup_seconds',toc(setup),'cache_reused',reused));
anchor=tic;initial_time=time;sent=tic;states=zeros(numel(state),0);times=zeros(1,0);diagnostics=cell(1,0);compute_seconds=0;
steps=0;stopped=false;
while ~stopped
 message=poll(in);
 next_command=[];next_revision=revision;next_dt=dt;
 while ~isempty(message)
  if isfield(message,'stop') && message.stop,stopped=true;break;end
  if isfield(message,'command_values')
   next_command=message.command_values;next_revision=message.revision;
  elseif isfield(message,'command')
   next_command=auv_gui_command_values('pack',message.command);next_revision=message.revision;
  end
  if isfield(message,'dt'),next_dt=message.dt;end
  message=poll(in);
 end
 if stopped,break;end
 % Consume only the newest pending input at the next physical step. Samples
 % already computed retain the old revision; dragging cannot flood the GUI.
 if ~isempty(next_command) || next_dt~=dt
  flush_packet();
  if ~isempty(next_command),command=auv_gui_command_values('unpack',next_command);revision=next_revision;end
  dt=next_dt;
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
   'states',states,'times',times,'diagnostics',{diagnostics},'compute_seconds',compute_seconds));
  states=zeros(numel(state),0);times=zeros(1,0);diagnostics=cell(1,0);compute_seconds=0;sent=tic;
 end
end
