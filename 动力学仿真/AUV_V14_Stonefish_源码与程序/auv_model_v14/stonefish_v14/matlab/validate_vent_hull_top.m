function validate_vent_hull_top()
% Read-only checks on a frozen session; never address the live worker.
deploy=fileparts(fileparts(mfilename('fullpath')));
addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
s=jsondecode(fileread(fullfile(deploy,'results/vent_top_before_session.json')));
parameters=restore(s.parameters,auv_parameters());
if ischar(parameters.cabin_retained.model) && strcmp(parameters.cabin_retained.model,'v14_slosh_coupled_demo')
 parameters.cabin_retained.model=@v14_slosh_coupled_demo;
end
old_position=parameters.flood.vent.position_b;
parameters.flood.positions_user_override=false;P=auv_parameters(parameters);
expected=P.geom.hull.center_b(:)+[0;0;-P.geom.hull.H/2];
assert(isequal(P.flood.vent.position_b,expected));
assert(isequal(P.flood.pumps,s.parameters.flood.pumps));
command=auv_command(s.command);state=s.state(:);
old=P;old.flood.positions_user_override=true;old.flood.vent.position_b=old_position;
old=auv_parameters(old);
before=auv_flood_system(state,command,old,s.time);
after=auv_flood_system(state,command,P,s.time);
assert(before.vent_wet_fraction==1 && before.volume_rate_m3_s==0);
assert(after.vent_air_fraction==1 && after.volume_rate_m3_s<0);
assert(isequal(before.pump_flows_m3_s,after.pump_flows_m3_s));
assert(isequal(before.pump_wrenches_b,after.pump_wrenches_b));
assert(isequal(before.water,after.water));
% Internal equivalent-cabin dimensions must not move the external vent.
changed=P;changed.flood.geometry.dimensions_m(1)=1.2*P.flood.geometry.dimensions_m(1);
changed.flood.geometry.center_b=changed.flood.geometry.center_b+[.04;.01;.02];
changed=auv_parameters(changed);assert(isequal(changed.flood.vent.position_b,expected));
% Automatic placement follows the hull; explicit CAD/manual positions remain.
changed=P;changed.geom.hull.H=1.1*P.geom.hull.H;
changed.geom.hull.center_b=changed.geom.hull.center_b+[.02;0;-.01];
changed=auv_parameters(changed);
assert(isequal(changed.flood.vent.position_b,changed.geom.hull.center_b(:)+[0;0;-changed.geom.hull.H/2]));
changed.flood.positions_user_override=true;changed.flood.vent.position_b=[.12;.02;-.31];
manual=auv_parameters(changed);assert(isequal(manual.flood.vent.position_b,[.12;.02;-.31]));
% Dry, half exposed and submerged with nonzero pitch/roll use world depth.
boundary_cases=0;
for angles=[0,0;.05,-.08;-.04,.1]'
 x=state;x(4:5)=angles;
 n=[-sin(x(5));cos(x(5))*sin(x(4));cos(x(5))*cos(x(4))];
 width=max(P.flood.vent.boundary_width_m,P.flood.vent.diameter_m*sqrt(max(0,1-(n'*P.flood.vent.outward_normal_b)^2)));
 for fraction=[0,.5,1]
  x(3)=-n'*P.flood.vent.position_b+(fraction-.5)*2*width;
  f=auv_flood_system(x,command,P,s.time);
  assert(abs(f.vent_wet_fraction-fraction)<1e-12);
  boundary_cases=boundary_cases+1;
 end
end
% The packed native path must consume the changed vent coordinate as well.
assert(v14_surface_ready());
if numel(state)==16
 reference=@v14_compute_slosh_fast_batch;candidate=@v14_surface_slosh_fast_batch;
elseif isfield(s,'disturbance') && s.disturbance.enabled
 reference=@v14_compute_forced_fast_batch;candidate=@v14_surface_forced_fast_batch;
else
 reference=@v14_compute_fast_batch;candidate=@v14_surface_fast_batch;
end
args={state,command,s.dt,P,s.time,8};
if numel(state)==16 || (isfield(s,'disturbance') && s.disturbance.enabled),args{end+1}=s.disturbance;end
[a,da,sa]=reference(args{:});[b,db,sb]=candidate(args{:});
assert(isequal(typecast(a(:),'uint64'),typecast(b(:),'uint64')));
assert(isequaln(sa,sb));
assert(isequaln(da.flood,db.flood));
report=struct('passed',true,'live_model_advanced',false,'old_position_b',old_position,...
 'new_position_b',P.flood.vent.position_b,'raised_m',old_position(3)-expected(3),...
 'old_vent_depth_m',before.vent_depth_m,'new_vent_depth_m',after.vent_depth_m,...
 'old_net_water_rate_m3_s',before.volume_rate_m3_s,'new_net_water_rate_m3_s',after.volume_rate_m3_s,...
 'pump_flows_and_forces_unchanged',true,'water_mass_properties_unchanged_at_same_state',true,...
 'external_vent_independent_of_cabin_geometry',true,'manual_positions_preserved',true,...
 'boundary_cases',boundary_cases,'native_and_reference_states_bitwise_equal',true,'full_samples_equal',true);
fid=fopen(fullfile(deploy,'results/vent_top_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end

function value=restore(value,defaults)
if isa(defaults,'function_handle')
 assert(ischar(value) && strcmp(value,func2str(defaults)));value=defaults;
elseif isstruct(value) && isstruct(defaults)
 for k=1:numel(value)
  ref=defaults(min(k,numel(defaults)));names=fieldnames(value(k));
  for j=1:numel(names),n=names{j};if isfield(ref,n),value(k).(n)=restore(value(k).(n),ref.(n));end;end
 end
elseif (isnumeric(defaults)||islogical(defaults)) && (isnumeric(value)||islogical(value))
 if numel(value)==numel(defaults),value=reshape(value,size(defaults));end
 value=cast(value,class(defaults));
end
end
