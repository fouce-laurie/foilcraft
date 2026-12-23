function validate_water_roundoff_limits()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();old=getenv('V14_DISABLE_ROUNDOFF_SNAP');restore=onCleanup(@()setenv('V14_DISABLE_ROUNDOFF_SNAP',old));setenv('V14_DISABLE_ROUNDOFF_SNAP','0');
cases=0;
for capacity=[P.flood.capacity_m3,1e-6,1,100]
 Q=P;Q.flood.capacity_m3=capacity;unit=eps(capacity);
 for intervals=[0,1,2,16,32,33,64,1000]
  x=(1:14)';x(13)=capacity-intervals*unit;x(14)=1.234e-8;
  next=v14_resolve_full_water_roundoff(x,Q);
  expected=x;if intervals*unit<=min(32*unit,Q.flood.volume_tolerance_m3),expected(13)=capacity;end
  assert(isequal(typecast(next,'uint64'),typecast(expected,'uint64')));cases=cases+1;
 end
 % Overfull, genuinely unfilled and disabled-model inputs are not normalized.
 for volume=[capacity+unit,capacity*.5,0]
  x(13)=volume;assert(isequal(v14_resolve_full_water_roundoff(x,Q),x));cases=cases+1;
 end
 Q.flood.enable=false;x(13)=capacity-unit;assert(isequal(v14_resolve_full_water_roundoff(x,Q),x));cases=cases+1;
end
setenv('V14_DISABLE_ROUNDOFF_SNAP','1');x(13)=P.flood.capacity_m3-eps(P.flood.capacity_m3);assert(isequal(v14_resolve_full_water_roundoff(x,P),x));
report=struct('passed',true,'cases',cases+1,'maximum_full_volume_intervals',32,'air_and_other_states_unchanged',true,'beyond_tolerance_unchanged',true,'disable_switch_preserved',true);
fid=fopen(fullfile(deploy,'results/water_roundoff_limits.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
