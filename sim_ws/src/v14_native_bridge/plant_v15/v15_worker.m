function v15_worker(deploy)
% Reuse the Stonefish transport protocol with the reference V15 plant.
root=getenv('FOIL_V15_SOURCE');
addpath(root,fullfile(deploy,'matlab'),fullfile(deploy,'compat'));
auv_v15_prepare_paths();
addpath(fileparts(mfilename('fullpath')),fullfile(deploy,'compat/v15'),'-begin');
configuration=getenv('FOIL_V15_PLANT_CONFIG');
if isempty(configuration),P=auv_parameters();
else,P=auv_parameters(jsondecode(fileread(configuration)));end
command=auv_command();state=auv_flood_initialize([0;0;1;zeros(9,1)],P);
initial=state;initial_transition=P.transition;time=0;dt=P.model.sample_time;
[~,d]=auv_dynamics_rhs(state,command,P,0);
packed=[];last_dashboard_time=-inf;cached_dashboard=struct();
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
 oldP=P;oldstate=state;oldcommand=command;oldinitial=initial;oldtransition=initial_transition;oldtime=time;olddt=dt;oldd=d;
 request=struct('id',-1);
 try
  request=jsondecode(line);id=request.id;action=request.action;samples={};
  % Parameter edits, restores, propeller mounting and manual operations
  % invalidate the validated native pack. Never reuse it after a rollback.
  if ~strcmp(action,'advance') || isfield(request,'prop_pair_offset_b'),packed=[];end
  full_diagnostics=~strcmp(action,'advance') || time<last_dashboard_time || time-last_dashboard_time>=1.0;
  switch action
   case 'quit',break;
   case 'velocity_impulse'
    delta=request.delta(:);validateattributes(delta,{'numeric'},{'real','finite','numel',6});
    state(7:12)=state(7:12)+delta;
    [~,d]=auv_dynamics_rhs(state,command,P,time);
   case 'command'
    next=auv_command(request.command);
    if P.fold.synchronized,next.fold_rear_deg=next.fold_front_deg;end
    command=next;
    if isfield(request,'dt'),validateattributes(request.dt,{'numeric'},{'scalar','finite','>=',.001,'<=',1});dt=request.dt;end
    [~,d]=auv_dynamics_rhs(state,command,P,time);
   case {'step','advance'}
    count=1;if isfield(request,'count'),count=request.count;end
    validateattributes(count,{'numeric'},{'scalar','integer','>=',1,'<=',8});
    if strcmp(action,'advance') && isfield(request,'prop_pair_offset_b')
     validateattributes(request.prop_pair_offset_b,{'numeric'},{'real','finite','numel',3});
     P.geom.prop.offset_rear_tip_b=request.prop_pair_offset_b(:);
    end
    if strcmp(action,'advance'),dt=.02;[command,P]=v14_ros_command(command,request.command,P,dt*count);action='step';end
    [state,d,samples,P,time,packed]=v15_native_batch(state,command,dt,P,time,count,full_diagnostics,packed);
    command=d.command;
   case 'disturbance_on'
    P.test.vertical_disturbance.enable=true;
    [~,d]=auv_dynamics_rhs(state,command,P,time);
   case 'disturbance_off'
    P.test.vertical_disturbance.enable=false;
    [~,d]=auv_dynamics_rhs(state,command,P,time);
   case 'initial'
    next=auv_gui_initial_state(request.state(:),P);
    state=next;initial=next;time=0;P.transition=initial_transition;
    [~,d]=auv_dynamics_rhs(state,command,P,time);
   case 'reset'
    state=initial;time=0;P.transition=initial_transition;
    [~,d]=auv_dynamics_rhs(state,command,P,time);
   case 'environment'
    validateattributes(request.current_n_mps,{'numeric'},{'real','finite','numel',3});
    validateattributes(request.wrench_b,{'numeric'},{'real','finite','numel',6});
    assert(norm(request.current_n_mps)<=3 && all(abs(request.wrench_b(:))<=[500;500;500;100;100;100]));
    P.env.current_n=request.current_n_mps(:);P.test.external_wrench_b=request.wrench_b(:);
    [~,d]=auv_dynamics_rhs(state,command,P,time);
   case 'parameters'
    next=auv_parameters(parameters_from_request(request.parameters));P=next;initial_transition=P.transition;
    state=auv_flood_initialize(state,P);initial=auv_flood_initialize(initial,P);[~,d]=auv_dynamics_rhs(state,command,P,time);
   case 'restore'
    assert(isfield(request.parameters,'flood') && isfield(request.parameters.flood,'two_phase'),...
     'V15:SessionVersion','请使用原会话的水动力版本恢复，V15 会话需要两相泵参数。');
    nextP=auv_parameters(parameters_from_request(request.parameters));nextc=auv_command(request.command);
    nextstate=auv_flood_initialize(request.state(:),nextP);
    validateattributes(request.time,{'numeric'},{'scalar','finite','nonnegative'});
    validateattributes(request.dt,{'numeric'},{'scalar','finite','>=',.001,'<=',1});
    nextinitial=auv_flood_initialize(request.initial(:),nextP);
    P=nextP;command=nextc;state=nextstate;initial=nextinitial;time=request.time;dt=request.dt;
    initial_transition=rehydrate(request.initial_transition,P.transition);
    if isfield(request,'disturbance'),P.test.vertical_disturbance.enable=logical(request.disturbance.enabled);end
    [~,d]=auv_dynamics_rhs(state,command,P,time);
   case 'snapshot'
    [~,d]=auv_dynamics_rhs(state,command,P,time);
   otherwise,error('V14:Protocol','Unknown action');
  end
  reply(action,id,'');
 catch err
  packed=[];P=oldP;state=oldstate;command=oldcommand;initial=oldinitial;initial_transition=oldtransition;time=oldtime;dt=olddt;d=oldd;
  reply('error',request.id,err.message);
  for frame=err.stack',fprintf(2,'%s:%d\n',frame.file,frame.line);end
 end
end
 function reply(action,id,message)
  packet=struct('id',id,'action',action,'error',message,'time',time,'dt',dt,...
   'state',state,'initial',initial,'command',command,'diagnostics',d);
  packet.model_version=15;packet.diagnostics.model_version='V15';
  packet.native_rhs=isfield(d,'compute_optimization') && d.compute_optimization.native_rhs;
  packet.native_batch=packet.native_rhs;
  packet.native_step=packet.native_rhs;
  packet.visual=struct('glide_mount',auv_glide_tail_geometry(command,P,d.geometry));
  packet.environment=struct('current_n_mps',P.env.current_n,'wrench_b',P.test.external_wrench_b,'frame','FRD_about_O');
  if ~isfield(d,'compact_observation')
   cached_dashboard=v14_dashboard(state,command,P,d,time);last_dashboard_time=time;
   packet.dashboard=cached_dashboard;
  end
  packet.dashboard_time_s=last_dashboard_time;
  wave=P.test.vertical_disturbance;
  packet.disturbance=struct('enabled',wave.enable,'amplitude_N',wave.amplitude_N,'period_s',wave.period_s);
  if strcmp(action,'step'),packet.samples=samples;end
  if any(strcmp(action,{'ready','environment','parameters','snapshot','restore','disturbance_on','disturbance_off'})) || ...
     (exist('request','var') && isfield(request,'prop_pair_offset_b'))
   packet.parameters=clean(P);packet.initial_transition=initial_transition;
  end
  fprintf(1,'@V14@%s\n',jsonencode(packet));fflush(1);
 end
end

function value=parameters_from_request(value)
defaults=auv_parameters();
% Mesh and table paths bind the session to the current installation.
if isfield(value,'buoy')
 value.buoy.lookup_path=defaults.buoy.lookup_path;value.buoy.mesh_path=defaults.buoy.mesh_path;
end
value=rehydrate(value,defaults);
end

function value=rehydrate(value,defaults)
if isa(defaults,'function_handle')
 assert(ischar(value) && strcmp(value,func2str(defaults)),'V14:Callback','会话回调须与当前V14源码一致。');value=defaults;
elseif isstruct(value) && isstruct(defaults)
 if numel(value)==numel(defaults),value=reshape(value,size(defaults));end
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
