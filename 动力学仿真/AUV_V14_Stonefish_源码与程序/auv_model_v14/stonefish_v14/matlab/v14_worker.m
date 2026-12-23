function v14_worker()
% Process boundary only. Model, commands, water/air states and RK4 stay in V14.
deploy=fileparts(fileparts(mfilename('fullpath')));root=fileparts(deploy);
addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
if exist('OCTAVE_VERSION','builtin'),addpath(fullfile(deploy,'compat'),'-begin');end
P=auv_parameters();command=auv_command();state=auv_flood_initialize(zeros(12,1),P);
initial=state;initial_transition=P.transition;time=0;dt=P.model.sample_time;disturbance=v14_disturbance_default();
[~,d]=v14_disturbance_diagnostics(state,command,P,0,disturbance);
reply('ready',0,'');
ipc=getenv('V14_IPC_DIR');
while true
 if isempty(ipc)
  line=fgetl(0);if ~ischar(line),break;end
 else
  inbox=fullfile(ipc,'request.json');
  while ~exist(inbox,'file'),pause(.001);end
  line=fileread(inbox);delete(inbox);
 end
 oldP=P;oldstate=state;oldcommand=command;oldinitial=initial;oldtransition=initial_transition;oldtime=time;olddt=dt;oldd=d;old_disturbance=disturbance;
 request=struct('id',-1);
 try
  request=jsondecode(line);id=request.id;action=request.action;samples={};
  switch action
   case 'quit',break;
   case 'command'
    next=auv_command(request.command);
    if P.fold.synchronized,next.fold_rear_deg=next.fold_front_deg;end
    command=next;
    if isfield(request,'dt'),validateattributes(request.dt,{'numeric'},{'scalar','finite','>=',.001,'<=',1});dt=request.dt;end
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'step'
    count=1;if isfield(request,'count'),count=request.count;end
    validateattributes(count,{'numeric'},{'scalar','integer','>=',1,'<=',8});
    if v14_surface_ready()
     if v14_slosh_demo_active(P),[state,d,samples,P,time]=v14_surface_slosh_fast_batch(state,command,dt,P,time,count,disturbance);
     elseif disturbance.enabled,[state,d,samples,P,time]=v14_surface_forced_fast_batch(state,command,dt,P,time,count,disturbance);
     else,[state,d,samples,P,time]=v14_surface_fast_batch(state,command,dt,P,time,count);end
    elseif v14_reduction_ready()
     if v14_slosh_demo_active(P),[state,d,samples,P,time]=v14_reduce_slosh_fast_batch(state,command,dt,P,time,count,disturbance);
     elseif disturbance.enabled,[state,d,samples,P,time]=v14_reduce_forced_fast_batch(state,command,dt,P,time,count,disturbance);
     else,[state,d,samples,P,time]=v14_reduce_fast_batch(state,command,dt,P,time,count);end
    elseif v14_redundancy_ready()
     if v14_slosh_demo_active(P),[state,d,samples,P,time]=v14_redundancy_slosh_fast_batch(state,command,dt,P,time,count,disturbance);
     elseif disturbance.enabled,[state,d,samples,P,time]=v14_redundancy_forced_fast_batch(state,command,dt,P,time,count,disturbance);
     else,[state,d,samples,P,time]=v14_redundancy_fast_batch(state,command,dt,P,time,count);end
    elseif v14_diagnostics_ready()
     if v14_slosh_demo_active(P),[state,d,samples,P,time]=v14_diag_slosh_fast_batch(state,command,dt,P,time,count,disturbance);
     elseif disturbance.enabled,[state,d,samples,P,time]=v14_diag_forced_fast_batch(state,command,dt,P,time,count,disturbance);
     else,[state,d,samples,P,time]=v14_diag_fast_batch(state,command,dt,P,time,count);end
    elseif v14_compute_ready()
     if v14_slosh_demo_active(P),[state,d,samples,P,time]=v14_compute_slosh_fast_batch(state,command,dt,P,time,count,disturbance);
     elseif disturbance.enabled,[state,d,samples,P,time]=v14_compute_forced_fast_batch(state,command,dt,P,time,count,disturbance);
     else,[state,d,samples,P,time]=v14_compute_fast_batch(state,command,dt,P,time,count);end
    elseif v14_planar_water_ready()
     if v14_slosh_demo_active(P),[state,d,samples,P,time]=v14_planar_slosh_fast_batch(state,command,dt,P,time,count,disturbance);
     elseif disturbance.enabled,[state,d,samples,P,time]=v14_planar_forced_fast_batch(state,command,dt,P,time,count,disturbance);
     else,[state,d,samples,P,time]=v14_planar_fast_batch(state,command,dt,P,time,count);end
    elseif v14_slosh_demo_active(P),[state,d,samples,P,time]=v14_slosh_fast_batch(state,command,dt,P,time,count,disturbance);
    elseif disturbance.enabled,[state,d,samples,P,time]=v14_forced_fast_batch(state,command,dt,P,time,count,disturbance);
    else,[state,d,samples,P,time]=v14_fast_batch(state,command,dt,P,time,count);end
    command=d.command;
   case 'disturbance_on'
    assert(v14_vertical_disturbance_ready(),'垂向扰动模块尚未完成构建。');
    disturbance=v14_disturbance_default();disturbance.enabled=true;disturbance.origin_s=time;
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'disturbance_off'
    disturbance.enabled=false;[~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'slosh_on'
    assert(v14_slosh_ready(),'晃荡演示尚未通过校验。');
    P=v14_slosh_parameters(P,true);state=auv_flood_initialize(state,P);initial=auv_flood_initialize(initial,P);
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'slosh_off'
    P=v14_slosh_parameters(P,false);state=state(1:14);initial=initial(1:14);
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'slosh_kick'
    assert(v14_slosh_demo_active(P),'先启用晃荡演示。');state(16)=.25;
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'slosh_preview'
    assert(v14_slosh_ready(),'晃荡演示尚未通过校验。');
    P=v14_slosh_parameters(P,true);P.transition.fold_rate_f=0;P.transition.fold_rate_r=0;P.transition.fold_accel_f=0;P.transition.fold_accel_r=0;P.transition.fold_trajectory_enable=false;
    state=[zeros(12,1);P.flood.capacity_m3*.5;P.flood.capacity_m3*.5;0;.25];state(3)=2;
    initial=state;initial_transition=P.transition;time=0;disturbance.origin_s=0;command=auv_command();command.pump_front=0;command.pump_rear=0;
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'initial'
    next=auv_gui_initial_state(request.state(:),P);
    state=next;initial=next;time=0;P.transition=initial_transition;disturbance.origin_s=0;
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'reset'
    state=initial;time=0;P.transition=initial_transition;disturbance.origin_s=0;
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'parameters'
    next=auv_parameters(parameters_from_request(request.parameters));P=next;initial_transition=P.transition;
    state=auv_flood_initialize(state,P);[~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'restore'
    nextP=auv_parameters(parameters_from_request(request.parameters));nextc=auv_command(request.command);
    nextstate=auv_flood_initialize(request.state(:),nextP);
    validateattributes(request.time,{'numeric'},{'scalar','finite','nonnegative'});
    validateattributes(request.dt,{'numeric'},{'scalar','finite','>=',.001,'<=',1});
    nextinitial=auv_flood_initialize(request.initial(:),nextP);
    P=nextP;command=nextc;state=nextstate;initial=nextinitial;time=request.time;dt=request.dt;
    initial_transition=request.initial_transition;
    disturbance=v14_disturbance_default();if isfield(request,'disturbance'),disturbance=request.disturbance;v14_disturbance_config(disturbance);end
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'snapshot'
   otherwise,error('V14:Protocol','Unknown action');
  end
  reply(action,id,'');
 catch err
  P=oldP;state=oldstate;command=oldcommand;initial=oldinitial;initial_transition=oldtransition;time=oldtime;dt=olddt;d=oldd;disturbance=old_disturbance;
  reply('error',request.id,err.message);
 end
end
 function reply(action,id,message)
  packet=struct('id',id,'action',action,'error',message,'time',time,'dt',dt,...
   'state',state,'initial',initial,'command',command,'diagnostics',d);
  if strcmp(action,'step') && isfield(d,'compute_optimization')
   % The batch already prepared these exact parameters for this step.
   packet.native_rhs=d.compute_optimization.native_rhs;
  else
   if v14_slosh_demo_active(P),[~,execution]=auv_prepare_step_parameters(v14_slosh_base_parameters(P));
   else,[~,execution]=auv_prepare_step_parameters(P);end
   packet.native_rhs=~isempty(execution) && ~isempty(execution.rhs_parameters);
  end
  packet.visual=struct('glide_mount',auv_glide_tail_geometry(command,P,d.geometry));
  packet.dashboard=v14_dashboard(state,command,P,d,time);
  packet.disturbance=disturbance;[force_b,force_n]=v14_disturbance_force(state,time,disturbance);packet.disturbance.instant_N=force_n;packet.disturbance.force_b_N=force_b(1:3);packet.disturbance.frame='NED_down';
  packet.planar_water=struct('enabled',v14_planar_water_ready());if isfield(d,'water_geometry_execution'),packet.planar_water.execution=d.water_geometry_execution;end
  packet.compute_optimization=struct('enabled',v14_compute_ready());if isfield(d,'compute_optimization'),packet.compute_optimization.execution=d.compute_optimization;end
  packet.diagnostics_optimization=struct('enabled',v14_diagnostics_ready());
  packet.redundancy_optimization=struct('enabled',v14_redundancy_ready());
  packet.diagnostic_reduction=struct('enabled',v14_reduction_ready());
  packet.surface_quadrature=struct('enabled',v14_surface_ready());
  packet.slosh=v14_slosh_info(P);
  if v14_slosh_demo_active(P)
   if isfield(d,'cabin_retained') && isfield(d.cabin_retained,'record'),packet.slosh=d.cabin_retained;
   else
    [~,~,row]=v14_slosh_coupled_demo(state,command,P,time,state(15:16),d.flood.water);packet.slosh=v14_slosh_info(P,row);
   end
  end
  if strcmp(action,'step'),packet.samples=samples;end
  [~,fast]=v14_performance_entries();packet.native_step=fast;
  packet.native_batch=fast && ~strcmp(getenv('V14_DISABLE_BATCH'),'1') && ~strcmp(getenv('V14_DISABLE_FAST_STEP'),'1') && packet.native_rhs;
  if any(strcmp(action,{'ready','parameters','snapshot','restore','slosh_on','slosh_off','slosh_preview'}))
   packet.parameters=clean(P);packet.initial_transition=initial_transition;
  end
  fprintf(1,'@V14@%s\n',jsonencode(packet));fflush(1);
 end
end
function value=parameters_from_request(value)
value=rehydrate(value,auv_parameters());
% Only this deployment-owned callback may be restored in the optional slot.
if ischar(value.cabin_retained.model) && strcmp(value.cabin_retained.model,'v14_slosh_coupled_demo')
 assert(v14_slosh_ready(),'晃荡演示尚未通过校验。');
 value.cabin_retained.model=@v14_slosh_coupled_demo;
end
end
function value=rehydrate(value,defaults)
if isa(defaults,'function_handle')
 assert(ischar(value) && strcmp(value,func2str(defaults)),'V14:Callback','会话回调须与当前V14源码一致。');value=defaults;
elseif isstruct(value) && isstruct(defaults)
 for k=1:numel(value)
  reference=defaults(min(k,numel(defaults)));names=fieldnames(value(k));
  for j=1:numel(names)
   n=names{j};if isfield(reference,n),value(k).(n)=rehydrate(value(k).(n),reference.(n));end
  end
 end
elseif (isnumeric(defaults) || islogical(defaults)) && (isnumeric(value) || islogical(value))
 if numel(value)==numel(defaults),value=reshape(value,size(defaults));end
 value=cast(value,class(defaults));
end
end
function value=clean(value)
if isa(value,'function_handle'),value=func2str(value);
elseif isstruct(value)
 for k=1:numel(value)
  names=fieldnames(value(k));for j=1:numel(names),value(k).(names{j})=clean(value(k).(names{j}));end
 end
elseif iscell(value)
 for j=1:numel(value),value{j}=clean(value{j});end
end
end
