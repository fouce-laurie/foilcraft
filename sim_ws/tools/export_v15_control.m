function export_v15_control(overrides_file,out)
root=fileparts(fileparts(fileparts(mfilename('fullpath'))));d=fullfile(root,'docs/auv_model_v15');addpath(d);
addpath(fullfile(root,'sim_ws/native/auv_model_v14/stonefish_v14/compat'),'-begin');auv_v15_prepare_paths();
addpath(fullfile(root,'sim_ws/src/v14_native_bridge/plant_v15'));
base=auv_parameters();K=v15_kernel_parameters(base);packed=auv_rhs_pack_parameters(K);
[fields,last]=layout(K,'',0);assert(last==1821);
candidate=nargin>0 && ~isempty(overrides_file);
if candidate
 assert(nargin==2,'Supply a separate output directory for a candidate profile.');
 P=auv_parameters(jsondecode(fileread(overrides_file)));
else
 P=base;
 if nargin<2,out=fullfile(root,'ros_ws/src/auv14_model/data');end
end
if ~isfolder(out),mkdir(out);end
profile=struct();
for field={'geom','mass','midwing','prop','fixed_prop','rudder','glide_tail','piston','fold'}
 name=field{1};profile.(name)=P.(name);
end
profile.native_v14=struct('enable',true,'model_version',15,'prediction_lead_s',.04);
if candidate
 C=v15_kernel_parameters(P);
 assert(auv_rhs_kernel_compatible(C),'Candidate must retain the V15 numerical ABI.');
 modified=auv_rhs_pack_parameters(C);
 % Encode dotted ABI keys literally, preserving their names in JSON.
 changes={};
 for j=1:numel(fields)
  item=fields{j};indices=item.offset+(1:item.count);
  if ~isequaln(packed(indices),modified(indices))
   assert(all(isfinite(modified(indices))),'A changed field is not finite: %s',item.path);
   changes{end+1}=sprintf('%s:%s',jsonencode(item.path),jsonencode(modified(indices)')); %#ok<AGROW>
  end
 end
else
 save('-mat7-binary',fullfile(out,'v15_native_parameters.mat'),'packed');
 f=fopen(fullfile(out,'v15_native_layout.json'),'w');fprintf(f,'%s',jsonencode(fields));fclose(f);
end
profile.ballast=struct('dry_mass',P.mass.declared_total);
profile.vbs=struct('front',struct('stroke_max',P.piston.stroke_max_m),...
 'rear',struct('stroke_max',P.piston.stroke_max_m));
profile.drainage=struct('capacity_m3',repmat(P.flood.capacity_m3/2,1,2),...
 'volumes_m3',repmat(P.flood.capacity_m3/2,1,2),...
 'centers_b_m',repmat(P.flood.geometry.center_b(:)',2,1),...
 'outlet_positions_b_m',P.flood.pumps.outlet_positions_b',...
 'outlet_directions_b',P.flood.pumps.outlet_directions_b',...
 'outlet_diameter_m',P.flood.pumps.outlet_diameters_m(:)',...
 'pump_flow_m3_s',P.flood.pumps.rated_flow_m3_s(:)',...
 'preserve_dry_cg',P.flood.preserve_dry_cg);
encoded=jsonencode(profile);
if candidate
 native=jsonencode(profile.native_v14);
 native=[native(1:end-1) ',"parameter_overrides":{' strjoin(changes,',') '}}'];
 encoded=strrep(encoded,['"native_v14":' jsonencode(profile.native_v14)],['"native_v14":' native]);
end
f=fopen(fullfile(out,'v15_nominal.json'),'w');fprintf(f,'%s\n',encoded);fclose(f);
end
function [fields,n]=layout(v,name,n)
fields={};
if isstruct(v)
 keys=fieldnames(v);
 for i=1:numel(keys)
  key=keys{i};path=key;if ~isempty(name),path=[name '.' key];end
  [part,n]=layout(v.(key),path,n);fields=[fields;part];
 end
else
 count=numel(v);if ischar(v) && endsWith(name,'main_wings.flap.input_mode'),count=17;end
 fields={struct('path',name,'offset',n,'count',count)};n=n+count;
end
end
